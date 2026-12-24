"""Command-line entrypoints for the provider-neutral Loop runtime."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Optional

from aisoft_change_name import ChangeName, ChangeNameError
from aisoft_worktree_owner import (
    SESSION_ENV, WorktreeOwnerError, caller_session, claim as claim_worktree,
)

from .analysis import AnalysisError, AnalysisResult, analyze_route, route_labels
from .change_audit import audit_change_documents
from .change_control import resolve_change_control
from .contract import (
    ContractError, committed_contract, resolve_documents, resolve_required_documents,
)
from .documents import backfill_pr_url, publish_plan, publish_spec
from .gitea import GiteaClient, GiteaError
from .worktree import (
    WorktreeError, require_branch, resolve_git_dir, scan_change_worktrees,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aisoft-loop")
    subparsers = parser.add_subparsers(dest="command", required=True)

    change_name = subparsers.add_parser(
        "change-name", help="validate and print one new readable change branch"
    )
    change_name.add_argument("issue", type=int)
    change_name.add_argument("slug")

    get_issue = subparsers.add_parser("get-issue", help="write one Issue JSON privately")
    get_issue.add_argument("issue", type=int)
    get_issue.add_argument("output", type=Path)

    list_issues = subparsers.add_parser("list-issues", help="list open Issue numbers by label")
    list_issues.add_argument("label")

    apply_analysis = subparsers.add_parser(
        "apply-analysis", help="apply analyzer labels and audit comment"
    )
    apply_analysis.add_argument("issue", type=int)
    apply_analysis.add_argument("result_json", type=Path)
    apply_analysis.add_argument("summary_url")

    resolve_document_names = subparsers.add_parser(
        "resolve-documents", help="resolve one Issue's active change document names"
    )
    resolve_document_names.add_argument("issue", type=int)
    resolve_document_names.add_argument("--repo", required=True, type=Path)

    resolve_routes = subparsers.add_parser("resolve-route", help="resolve concrete provider skills from the policy")
    resolve_routes.add_argument("issue", type=int)
    resolve_routes.add_argument("--repo", required=True, type=Path)
    resolve_routes.add_argument("--provider", required=True, choices=("codex", "claude", "cursor"))

    prepare = subparsers.add_parser("prepare-ticket", help="prepare or resume an exact Txx execution view")
    prepare.add_argument("issue", type=int)
    prepare.add_argument("ticket")
    prepare.add_argument("--repo", required=True, type=Path)
    prepare.add_argument("--provider", required=True, choices=("codex", "claude", "cursor"))
    prepare.add_argument("--resume", action="store_true")

    candidate = subparsers.add_parser("review-candidate", help="inspect a fixed local ticket review candidate")
    candidate.add_argument("issue", type=int)
    candidate.add_argument("ticket")
    candidate.add_argument("--repo", required=True, type=Path)
    candidate.add_argument("--head", required=True)
    candidate.add_argument("--necessary-ignored", action="append", default=[])

    required_document_names = subparsers.add_parser(
        "resolve-required-documents", help="read validated required roles and mapped filenames"
    )
    required_document_names.add_argument("issue", type=int)
    required_document_names.add_argument("--repo", required=True, type=Path)

    backfill = subparsers.add_parser(
        "backfill-pr-url", help="write one change's PR URL into its summary front matter"
    )
    backfill.add_argument("issue", type=int)
    backfill.add_argument("--repo", required=True, type=Path)
    backfill.add_argument("--pr-url", required=True, dest="pr_url")

    check_documents = subparsers.add_parser(
        "check-change-documents",
        help="assert the change document front matter contract across one checkout",
        allow_abbrev=False,
    )
    check_documents.add_argument("--repo", required=True, type=Path)
    check_documents.add_argument("--issue", action="append")
    check_documents.add_argument("--evidence", action="count", default=0)
    check_documents.add_argument("--ac", action="append")
    check_documents.add_argument(
        "--porcelain",
        action="store_true",
        help="emit name<TAB>status<TAB>detail for tools instead of PASS/GAP lines",
    )

    claim = subparsers.add_parser(
        "claim-worktree",
        help="bind one change worktree to the single session that may write it",
    )
    claim.add_argument("--branch", required=True)
    claim.add_argument(
        "--session",
        help=f"owning session id; defaults to ${SESSION_ENV}",
    )
    claim.add_argument(
        "--worktree",
        type=Path,
        default=Path.cwd(),
        help="the change worktree to claim (default: the current directory)",
    )
    claim.add_argument(
        "--takeover",
        action="store_true",
        help="claim a worktree another session already owns; only after it handed it back",
    )

    scan = subparsers.add_parser(
        "scan-worktrees",
        help="read-only: report every change worktree whose HEAD left its last push",
    )
    scan.add_argument("--repo", required=True, type=Path)
    scan.add_argument(
        "--porcelain",
        action="store_true",
        help="emit branch<TAB>status<TAB>reason<TAB>detail for tools instead of PASS/GAP lines",
    )

    # Internal entries of independent acceptance (#478). Anything but the installed
    # site directory is a test configuration and reads as diagnostic.
    read_records = subparsers.add_parser(
        "acceptance-read", help="read one Issue's acceptance records and what they allow")
    read_records.add_argument("issue", type=int)
    append_record = subparsers.add_parser(
        "acceptance-append", help="keeper account only: check, seal and record one submission")
    append_record.add_argument("--submission", required=True, type=Path)
    append_record.add_argument("--source", required=True, choices=("developer", "keeper"),
                               help="the channel this submission really came through")
    append_record.add_argument("--seal-key", required=True, type=Path)
    for entry in (read_records, append_record):
        entry.add_argument("--repo", required=True, type=Path)
        entry.add_argument("--target-ref", required=True,
                           help="the fetched main line, refs/remotes/<remote>/<branch>")
        entry.add_argument("--site", type=Path, help="defaults to the installed site directory")
        entry.add_argument("--registry", type=Path,
                           help="test only: a directory with other project registrations; the result is diagnostic")

    # The two checks the public commands build on. The caller has read the pull request,
    # CI and the upstream originals; a sample brings all of that along.
    for stage, help_text in (("ready", "may the independent run start"),
                             ("result", "is there a passing run for this version, and was it accepted")):
        check = subparsers.add_parser("acceptance-" + stage, help=help_text)
        check.add_argument("issue", type=int, nargs="?")
        check.add_argument("--sample", help="judge one bundled sample instead; always diagnostic")
        check.add_argument("--repo", type=Path)
        check.add_argument("--target-ref", help="the fetched main line, refs/remotes/<remote>/<branch>")
        check.add_argument("--upstream", type=Path, help="JSON with the facts read from upstream just now")
        check.add_argument("--site", type=Path, help="defaults to the installed site directory")
        check.add_argument("--registry", type=Path, help="test only; the result is diagnostic")

    for command, help_text in (
        ("publish-spec", "publish to the Issue's mapped spec path"),
        ("publish-plan", "publish to the Issue's mapped plan path"),
    ):
        publish = subparsers.add_parser(command, help=help_text)
        publish.add_argument("issue", type=int)
        publish.add_argument("body", type=Path)
        publish.add_argument("--repo", required=True, type=Path)

    args = parser.parse_args(argv)
    if args.command == "change-name":
        return _change_name(args.issue, args.slug)
    if args.command == "get-issue":
        return _get_issue(args.issue, args.output)
    if args.command == "list-issues":
        return _list_issues(args.label)
    if args.command == "apply-analysis":
        return _apply_analysis(args.issue, args.result_json, args.summary_url)
    if args.command == "resolve-documents":
        return _resolve_documents(args.repo, args.issue)
    if args.command == "review-candidate":
        from .review_candidate import review_candidate
        try:
            result = review_candidate(args.repo, args.issue, args.ticket, args.head,
                                      necessary_ignored=tuple(args.necessary_ignored))
        except (ContractError, WorktreeOwnerError, WorktreeError, OSError, ValueError) as exc:
            print(f"review candidate refused: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    if args.command == "prepare-ticket":
        from .ticket_execution import prepare_ticket
        try:
            result = prepare_ticket(args.repo, args.issue, args.ticket, args.provider, resume=args.resume)
        except (ContractError, WorktreeOwnerError, WorktreeError, OSError, ValueError) as exc:
            print(f"ticket preparation refused: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    if args.command == "resolve-route":
        from .route_policy import resolve_issue_route
        try:
            result = resolve_issue_route(args.repo, args.issue, args.provider)
        except (ContractError, OSError, ValueError) as exc:
            print(f"route resolution failed: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    if args.command == "resolve-required-documents":
        try:
            resolved = resolve_required_documents(args.repo, args.issue)
        except (ContractError, ChangeNameError, OSError, UnicodeError) as exc:
            print(f"required document resolution failed: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(resolved, ensure_ascii=False, sort_keys=True))
        return 0
    if args.command in ("acceptance-read", "acceptance-append"):
        from aisoft_main_integration import GitError
        from . import acceptance_records
        run = _acceptance_read if args.command == "acceptance-read" else _acceptance_append
        try:
            result = run(args, acceptance_records)
        except acceptance_records.Refused as exc:
            print(json.dumps([item.as_dict() for item in exc.findings], ensure_ascii=False), file=sys.stderr)
            return 1
        except (acceptance_records.InputError, acceptance_records.RecordsUnavailable, ContractError,
                GitError, OSError) as exc:
            print("acceptance records: " + acceptance_records.printable(exc), file=sys.stderr)
            return 2
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    if args.command in ("acceptance-ready", "acceptance-result"):
        given = [args.issue, args.repo, args.target_ref, args.upstream]
        if (None in given) if args.sample is None else any(
                item is not None for item in given + [args.site, args.registry]):
            subparsers.choices[args.command].error(
                "expected N --repo --target-ref --upstream, or --sample NAME alone")
        from .acceptance_records import RecordsUnavailable, printable
        try:
            report = _acceptance_check(args, args.command.split("-")[1])
        except (ValueError, RecordsUnavailable, OSError) as exc:  # GitError and ContractError are ValueErrors
            print("acceptance: " + printable(exc), file=sys.stderr)
            return 2
        print(json.dumps(report.as_dict(), ensure_ascii=False, sort_keys=True))
        return report.exit_code
    if args.command == "backfill-pr-url":
        return _backfill_pr_url(args.repo, args.issue, args.pr_url)
    if args.command == "check-change-documents":
        if args.issue or args.evidence or args.ac:
            if (len(args.issue or []) != 1 or args.evidence != 1
                    or len(args.ac or []) > 1 or args.porcelain):
                check_documents.error("expected --issue N --evidence [--ac AC-n] without --porcelain")
            from .acceptance_evidence import InputError, diagnose
            try:
                report, blocked = diagnose(args.repo, args.issue[0], args.ac[0] if args.ac else None)
            except (OSError, ValueError, RecursionError) as exc:
                # Never echo document contents, malformed fields or absolute paths.
                reason = str(exc) if isinstance(exc, InputError) else "合同或输入无效"
                print(f"evidence: {reason}", file=sys.stderr)
                return 2
            print(report)
            return int(blocked)
        return _check_change_documents(args.repo, args.porcelain)
    if args.command == "scan-worktrees":
        return _scan_worktrees(args.repo, args.porcelain)
    if args.command == "claim-worktree":
        return _claim_worktree(
            args.worktree, args.branch, args.session, args.takeover
        )
    if args.command == "publish-spec":
        return _publish_document(args.repo, args.issue, args.body, "spec")
    if args.command == "publish-plan":
        return _publish_document(args.repo, args.issue, args.body, "plan")
    parser.error(f"unknown command: {args.command}")
    return 2


class AcceptanceCheckout:
    """What a project repository says about a commit, for the acceptance records.

    Everything is read from Git objects. The main line is the fetched reference, never
    a commit that a submission names. The project is the one the repository is registered
    as, never a name that a caller passes.
    """

    def __init__(self, repo: Path, issue: int, target_ref: str, registry: Optional[Path] = None) -> None:
        self._open(repo, issue, target_ref)
        self.registry_overridden = registry is not None
        self.project = _registered_project(self.repository.repo, registry)

    def _open(self, repo: Path, issue: int, target_ref: str) -> None:
        parts = target_ref.split("/", 3)
        if parts[:2] != ["refs", "remotes"] or len(parts) != 4:
            raise ContractError("--target-ref must be refs/remotes/<remote>/<branch>")
        from aisoft_main_integration import GitRepository
        self.repository = GitRepository(repo)
        # Refuses replaced or grafted objects and configuration that runs commands.
        self.repository.assert_supported()
        self.issue, self.target_ref, self.target_branch = issue, target_ref, parts[3]

    def _commit(self, name: str) -> str:
        return self.repository.text("rev-parse", "--verify", "--end-of-options", name + "^{commit}")

    def main(self) -> str:
        """The main line as it was fetched last."""
        return self._commit(self.target_ref)

    def contract(self, commit: Optional[str]) -> Optional[dict[str, object]]:
        """The bound facts at a commit, or None when they cannot be read there."""
        try:
            return {**committed_contract(self.repository.repo, self.issue, commit or self._commit("HEAD")),
                    "project": self.project, "target_branch": self.target_branch}
        except (OSError, ValueError):  # ContractError, GitError and undecodable text are ValueErrors
            return None

    def changed_paths(self, final: str, main: Optional[str] = None) -> tuple[str, ...]:
        base = self.repository.text("merge-base", main or self.main(), final)
        changed = self.repository.run("diff-tree", "-r", "--no-renames", "--ignore-submodules=none",
                                      "--name-only", "-z", base, final, "--").stdout
        return tuple(path for path in changed.split("\0") if path)

    def integration(self, previous: str, final: str) -> str:
        """"clean" when final only merges the main line into previous, "altered" when it
        merges something else or something more, "none" when it is not such a merge."""
        commit = self.repository.commit(final)
        if len(commit.parents) != 2 or commit.parents[0] != previous:
            return "none"
        main = commit.parents[1]
        if not self.repository.ancestor(main, self._commit(self.target_ref)):
            return "altered"
        from aisoft_main_integration import GitError
        try:
            return "clean" if self.repository.merge_tree(previous, main) == commit.tree else "altered"
        except GitError as exc:
            if exc.code == "MERGE_CONFLICT":
                return "altered"
            raise


class SampleCheckout(AcceptanceCheckout):
    """The repository a bundled sample brings along. It states its own project and routing table."""

    def __init__(self, sample) -> None:
        self._open(sample.repository, sample.issue, sample.target_ref)
        self.registry_overridden = True
        self.project, self.route_policy_sha256 = sample.project, sample.route_policy_sha256

    def contract(self, commit: Optional[str]) -> Optional[dict[str, object]]:
        found = super().contract(commit)
        return found and {**found, "route_policy_sha256": self.route_policy_sha256}


INSTALLED_REGISTRY = Path("/usr/local/share/aisoft")


def _registered_project(repo: Path, registry: Optional[Path]) -> str:
    """The project id this repository is registered as, from the one shared resolver.

    It matches the Git remote against the site registration, or against the project's
    own declaration, and fails when neither names exactly one project. Where the site
    registration matches, the declaration is not even read: it is a file in the worktree
    and must not rename a registered project or stop its records.

    The registration is the installed one. `registry` names another directory for tests;
    whoever uses it has to report the result as diagnostic.
    """
    from .route_policy import ROOT
    script = ('source "$1"; if ! aisoft_resolve_site_target "$2" "$3" ""; then '
              '[ -n "$AISOFT_PROJECT_TARGET_MISS" ] && aisoft_resolve_project_target "$2" "$3" "" || exit 2; fi; '
              'printf "%s" "$AISOFT_PROJECT_ID"')
    # Nothing is inherited: a caller's variables could name another registration, another
    # tool or a shell start-up file. git_environment() is a fixed set of its own.
    from aisoft_main_integration import git_environment
    directory = INSTALLED_REGISTRY if registry is None else registry
    environment = {**git_environment(),
                   "AISOFT_ACCESS_MANIFEST": str(directory / "host-access-broker.json"),
                   "AISOFT_GOVERNANCE_MANIFEST": str(directory / "gitea-governance.json")}
    try:
        result = subprocess.run(
            ("/bin/bash", "--noprofile", "--norc", "-c", script, "aisoft-acceptance",
             str(ROOT / "codex/agent/aisoft-project-target.sh"),
             str(ROOT / "codex/tools"), str(repo)),
            capture_output=True, text=True, env=environment, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ContractError("the project registration cannot be read") from exc
    if result.returncode != 0 or not result.stdout:
        raise ContractError("the repository is not registered as exactly one project")
    return result.stdout


def _acceptance_site(records, directory: Optional[Path]):
    directory = directory or records.SITE_DIRECTORY
    site = records.load_site(directory)
    if site is None:
        raise records.RecordsUnavailable(f"这台主机没有站点配置: {directory}")
    return site, records.GitStore(site.records, site.heads)


def _acceptance_read(args: argparse.Namespace, records) -> dict[str, object]:
    from .route_policy import ROOT
    site, store = _acceptance_site(records, args.site)
    checkout = AcceptanceCheckout(args.repo, args.issue, args.target_ref, args.registry)
    chain = records.read_chain(store, checkout.project, args.issue, site.signers)
    bundle = json.loads((ROOT / "usage" / "bundle.json").read_text(encoding="utf-8"))
    contract = checkout.contract(None)
    applies = records.applicability(records.registration(site, checkout.project), contract, chain)
    level, missing = records.judge_level(records.observe_source(
        site, checkout.project, chain, bundle["releases"][-1]["version"],
        overridden=checkout.registry_overridden))
    return {"level": level, "missing": list(missing), "applicability": applies.status,
            "applicability_detail": applies.detail, **records.view(chain, contract, records.system_clock())}


def _acceptance_append(args: argparse.Namespace, records) -> dict[str, object]:
    site, store = _acceptance_site(records, args.site)
    if args.registry is not None:
        records.require_test_store(site)
    data = args.submission.read_bytes()
    value = records.read_submission(data, args.source)
    receipt = records.append(
        store, site.signers, data, source=args.source,
        seal=records.ssh_signer(args.seal_key, records.SEAL_NAMESPACE),
        checkout=AcceptanceCheckout(args.repo, value["issue"], args.target_ref, args.registry))
    return {"seq": receipt.seq, "sha256": receipt.sha256, "added": receipt.added}


def _acceptance_check(args: argparse.Namespace, stage: str):
    """Judge one Issue, or one sample, at one of the two points in time."""
    from . import acceptance_records as records, independent_acceptance as checks
    from .route_policy import ROOT
    judge = checks.check_ready if stage == "ready" else checks.check_result
    if args.sample is not None:
        with checks.open_sample(args.sample, stage) as sample:
            chain = records.read_chain(sample, sample.project, sample.issue, sample.signers)
            # The rules are shown the way they work on formal records. The answer itself is
            # never formal, because a sample proves nothing about where it came from.
            return judge(records.derive(chain), SampleCheckout(sample), sample.upstream, sample.now,
                         level="formal").downgraded("site-source")
    site, store = _acceptance_site(records, args.site)
    checkout = AcceptanceCheckout(args.repo, args.issue, args.target_ref, args.registry)
    chain = records.read_chain(store, checkout.project, args.issue, site.signers)
    contract = checkout.contract(None)
    applies = records.applicability(records.registration(site, checkout.project), contract, chain)
    declared = contract is not None and contract["declaration"] is not None
    if applies.status == "not-declared" or (applies.status == "project-not-enabled" and not declared):
        raise records.InputError(f"这张票没有启用独立验收: {applies.detail}")
    if applies.status == "stopped":
        raise records.InputError(f"证明不了这张票有没有启用独立验收，停下: {applies.detail}")
    upstream = records.strict_json(args.upstream.read_bytes())
    bundle = json.loads((ROOT / "usage" / "bundle.json").read_text(encoding="utf-8"))
    level, missing = records.judge_level(records.observe_source(
        site, checkout.project, chain, bundle["releases"][-1]["version"], overridden=checkout.registry_overridden))
    return judge(records.derive(chain), checkout, upstream, records.system_clock(), level=level, missing=missing)


def _backfill_pr_url(repo: Path, issue: int, pr_url: str) -> int:
    try:
        summary_path, changed = backfill_pr_url(repo, issue, pr_url)
    except (ContractError, ChangeNameError, OSError, UnicodeError) as exc:
        print(f"pr_url backfill refused: {exc}", file=sys.stderr)
        return 2
    print(f"{'changed' if changed else 'unchanged'} {summary_path}")
    return 0


def _claim_worktree(
    worktree: Path, branch: str, session: Optional[str], takeover: bool
) -> int:
    resolved_session = (session or caller_session()).strip()
    if not resolved_session:
        print(
            f"claim refused: pass --session or set ${SESSION_ENV}",
            file=sys.stderr,
        )
        return 2
    try:
        require_branch(worktree, branch)
        git_dir = resolve_git_dir(worktree)
        marker, result = claim_worktree(
            git_dir,
            branch=branch,
            session=resolved_session,
            worktree=worktree,
            takeover=takeover,
        )
    except (WorktreeOwnerError, WorktreeError, OSError) as exc:
        code = exc.code if isinstance(exc, WorktreeOwnerError) else "CLAIM_FAILED"
        print(f"claim refused: {code}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "branch": marker.branch,
        "issue": marker.issue,
        "last_push_head": marker.last_push_head,
        "result": result,
        "session": marker.session,
        "worktree": marker.worktree,
    }, ensure_ascii=False, sort_keys=True))
    return 0


def _scan_worktrees(repo: Path, porcelain: bool) -> int:
    try:
        entries = scan_change_worktrees(repo)
    except (WorktreeError, OSError) as exc:
        print(f"worktree scan failed: {exc}", file=sys.stderr)
        return 2
    for entry in entries:
        status = "PASS" if entry.ok else "GAP"
        if porcelain:
            print(f"{entry.branch}\t{status}\t{entry.reason}\t{entry.detail}")
        else:
            print(
                f"{status}: {entry.branch} [{entry.reason}] {entry.worktree}\n"
                f"      head={entry.head or '-'} "
                f"last_push={entry.last_push_head or '-'} "
                f"session={entry.session or '-'}\n"
                f"      {entry.detail}"
            )
    gaps = sum(1 for entry in entries if not entry.ok)
    if not porcelain:
        print(
            f"result: worktrees={len(entries)} pass={len(entries) - gaps} gap={gaps}"
        )
    return 0 if gaps == 0 else 1


def _check_change_documents(repo: Path, porcelain: bool) -> int:
    try:
        report = audit_change_documents(repo)
    except OSError as exc:
        print(f"change document audit failed: {exc}", file=sys.stderr)
        return 2
    for check in report.checks:
        detail = "; ".join(check.problems)
        if porcelain:
            # Tab separated so aisoft-project-check.sh can split it without
            # guessing where a Chinese-punctuated detail string ends.
            print(f"{check.name}\t{'PASS' if check.ok else 'GAP'}\t{detail}")
        elif check.ok:
            print(f"PASS: {check.name}")
        else:
            print(f"GAP: {check.name} — {detail}")
        if check.legacy:
            # Registered history (#409): reported, never counted as a gap.
            registered = f"登记 {len(check.legacy)} 项：" + "; ".join(check.legacy)
            if porcelain:
                print(f"{check.name}\tLEGACY\t{registered}")
            else:
                print(f"LEGACY: {check.name} — {registered}")
    if not porcelain:
        gaps = sum(1 for check in report.checks if not check.ok)
        print(
            f"result: changes={report.change_count} "
            f"pass={len(report.checks) - gaps} gap={gaps}"
        )
    return 0 if report.ok else 1


def _change_name(issue_number: int, slug: str) -> int:
    try:
        print(ChangeName.new(issue_number, slug).branch)
    except ChangeNameError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


def _get_issue(issue_number: int, output_path: Path) -> int:
    try:
        gitea = _gitea_from_env()
        issue = gitea.get_issue(issue_number)
        # #180: the raw Issue object's `comments` is only a count. The analyzer
        # reads this file as its whole view of the Issue, so the thread rides
        # along under its own key; the count stays untouched for consumers
        # that already read it. Same read-only project-agent token, one more
        # GET per 50 comments — no new credential path and no write.
        issue["issue_comments"] = gitea.list_issue_comments(issue_number)
        output_path.write_text(
            json.dumps(issue, ensure_ascii=False, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.chmod(output_path, 0o600)
        return 0
    except (GiteaError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


def _list_issues(label: str) -> int:
    try:
        issues = _gitea_from_env().list_issues(label)
    except GiteaError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    for issue in issues:
        number = issue.get("number")
        if isinstance(number, int):
            print(number)
    return 0


def _apply_analysis(issue_number: int, result_path: Path, summary_url: str) -> int:
    try:
        gitea = _gitea_from_env()
        issue = gitea.get_issue(issue_number)
        result = AnalysisResult.from_json(result_path.read_text(encoding="utf-8"))
        route = analyze_route(
            issue,
            result,
            change_control=resolve_change_control(_required_env("GITEA_REPO")),
        )
        labels = route_labels(result, route)
        gitea.set_labels(issue_number, labels)
        effective = route.effective_complexity or "needs-human-decision"
        gitea.comment(
            issue_number,
            "🤖 **AI 判级完成**\n\n"
            f"- effective complexity: `{effective}`\n"
            f"- lifecycle: `{route.lifecycle_label}`\n"
            f"- summary: {summary_url}\n\n"
            "最终 PR 仍须人工审核与合并。",
        )
        return 0
    except (GiteaError, OSError, UnicodeError, AnalysisError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


def _resolve_documents(repo: Path, issue_number: int) -> int:
    try:
        print(
            json.dumps(
                resolve_documents(repo, issue_number),
                ensure_ascii=False,
                sort_keys=True,
            )
        )
        return 0
    except (OSError, UnicodeError, ContractError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


def _publish_document(repo: Path, issue_number: int, body_path: Path, role: str) -> int:
    try:
        issue = _gitea_from_env().get_issue(issue_number)
        body = body_path.read_text(encoding="utf-8")
        destination = (
            publish_spec(repo, issue, body)
            if role == "spec"
            else publish_plan(repo, issue, body)
        )
        print(destination)
        return 0
    except (GiteaError, OSError, UnicodeError, ContractError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


def _gitea_from_env() -> GiteaClient:
    return GiteaClient(
        _required_env("GITEA_URL"),
        _required_env("GITEA_OWNER"),
        _required_env("GITEA_REPO"),
        _required_env("GITEA_TOKEN"),
    )


def _required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"missing required environment: {name}")
    return value


if __name__ == "__main__":
    raise SystemExit(main())
