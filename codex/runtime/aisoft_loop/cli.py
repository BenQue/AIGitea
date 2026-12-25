"""Command-line entrypoints for the provider-neutral Loop runtime."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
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
    ContractError, committed_contract, committed_summary, parse_front_matter, resolve_documents,
    resolve_required_documents, validate_acceptance, worktree_summary,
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
        check.add_argument("--upstream", type=Path,
                           help="JSON with the facts of upstream; whoever hands them over gets a diagnosis")
        check.add_argument("--site", type=Path, help="defaults to the installed site directory")
        check.add_argument("--registry", type=Path, help="test only; the result is diagnostic")

    # The public, read-only commands (`aisoft acceptance ...`). There is no way to hand them
    # upstream facts: those are read now. Whatever names another source is diagnostic.
    public = subparsers.add_parser(
        "acceptance", help="show, ready or result of one Issue's independent acceptance (read only)")
    public.add_argument("what", choices=("show", "ready", "result"))
    public.add_argument("issue", type=int, nargs="?")
    public.add_argument("--repo", required=True, type=Path)
    public.add_argument("--tools", required=True, type=Path, help=argparse.SUPPRESS)
    public.add_argument("--json", action="store_true", help="the full structure instead of short lines")
    public.add_argument("--records", type=Path, help="read this record store, for example a restored copy")
    public.add_argument("--sample", help="judge one bundled sample instead")
    public.add_argument("--site", type=Path, help=argparse.SUPPRESS)
    public.add_argument("--registry", type=Path, help=argparse.SUPPRESS)
    public.add_argument("--broker", type=Path, help=argparse.SUPPRESS)  # for tests; the result is diagnostic

    terminal = subparsers.add_parser(
        "acceptance-complete", help="what the terminal tool has to do with one Issue, read now")
    terminal.add_argument("issue", type=int)
    terminal.add_argument("--repo", required=True, type=Path)
    terminal.add_argument("--tools", required=True, type=Path)
    terminal.add_argument("--writes-to", help="address of the repository whose label the caller would write")
    terminal.add_argument("--writes-project", help="the project the caller would write for: its id at the site "
                                                   "entry, or owner/name at the entry of the project itself")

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
    if args.command == "acceptance":
        from .acceptance_records import RecordsUnavailable, printable
        try:
            return _acceptance_public(args)
        except (ValueError, RecordsUnavailable, OSError) as exc:  # InputError and GitError are ValueErrors
            print("acceptance: " + printable(exc), file=sys.stderr)
            return 2
    if args.command == "acceptance-complete":
        print(json.dumps(terminal_gate(args.repo, args.issue, args.tools, writes_to=args.writes_to,
                                       writes_project=args.writes_project), ensure_ascii=False, sort_keys=True))
        return 0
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
    as, never a name that a caller passes, and the main line is the one of that repository.
    """

    def __init__(self, repo: Path, issue: int, target_ref: str, registry: Optional[Path] = None) -> None:
        from .acceptance_records import repository_address
        from .route_policy import ROOT
        self._open(repo, issue, target_ref)
        self.registry_overridden = registry is not None
        target = _access_target(self.repository.repo, ROOT / "codex/tools", registry)
        self.project, self.address = target["project"], target["repository"]
        if repository_address(self.repository.text("remote", "get-url", target_ref.split("/")[2])) != self.address:
            raise ContractError("--target-ref belongs to a remote of another repository")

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


# The project id, the source that serves it, the remote it is reached through, the entry of
# a project that declares itself and the address of the repository, from the same library
# every other tool uses. Where the site registration matches, the declaration is not even
# read: it is a file in the worktree and must not rename a registered project or stop its
# records.
_TARGET_SCRIPT = r"""
source "$1"; tools="$2"; repo="$3"; remote=""; source_name=site; entry=""
if aisoft_resolve_site_target "$tools" "$repo" ""; then
  while IFS= read -r name; do
    url="$(aisoft_project_target_normalize_url "$(git -C "$repo" remote get-url "$name" 2>/dev/null)")"
    if [ "$url" = "$AISOFT_PROJECT_TARGET_URL" ]; then remote="$name"; break; fi
  done < <(git -C "$repo" remote)
else
  [ -n "$AISOFT_PROJECT_TARGET_MISS" ] && aisoft_resolve_project_target "$tools" "$repo" "" || exit 2
  source_name="$AISOFT_ACCESS_SOURCE"; entry="$AISOFT_ACCESS_ENTRY"
  declared="$(aisoft_project_declared_repository "$repo")" || exit 2
  remote="${declared#*$'\t'}"; remote="${remote%%$'\t'*}"
  AISOFT_PROJECT_TARGET_URL="$(aisoft_project_target_normalize_url "$(git -C "$repo" remote get-url "$remote")")"
fi
printf '%s\n' "$AISOFT_PROJECT_ID" "$source_name" "$remote" "$entry" "$AISOFT_PROJECT_TARGET_URL"
"""


def _access_target(repo: Path, tools: Path, registry: Optional[Path],
                   broker: Optional[Path] = None) -> dict[str, str]:
    """Who this repository is, or a ContractError when nothing names exactly one project.

    The registration and the entry of the site are the installed ones. `registry` and
    `broker` name others for tests; whoever uses them has to report the result as diagnostic.
    """
    from .acceptance_records import repository_address
    from .route_policy import ROOT
    # Nothing is inherited: a caller's variables could name another registration, another
    # tool or a shell start-up file. git_environment() is a fixed set of its own.
    from aisoft_main_integration import git_environment
    directory = INSTALLED_REGISTRY if registry is None else registry
    environment = {**git_environment(),
                   "AISOFT_ACCESS_MANIFEST": str(directory / "host-access-broker.json"),
                   "AISOFT_GOVERNANCE_MANIFEST": str(directory / "gitea-governance.json")}
    try:
        result = subprocess.run(
            ("/bin/bash", "--noprofile", "--norc", "-c", _TARGET_SCRIPT, "aisoft-acceptance",
             str(ROOT / "codex/agent/aisoft-project-target.sh"), str(tools), str(repo)),
            capture_output=True, text=True, env=environment, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ContractError("the project registration cannot be read") from exc
    lines = result.stdout.split("\n")
    if result.returncode != 0 or len(lines) < 5 or not lines[0] or not lines[4]:
        raise ContractError("the repository is not registered as exactly one project")
    target = dict(zip(("project", "source", "remote", "entry", "repository"), lines))
    target["repository"] = repository_address(target["repository"])
    return target if target["source"] == "project" else {**target, "entry": str(broker or SITE_BROKER)}


def _acceptance_site(records, directory: Optional[Path]):
    directory = directory or records.SITE_DIRECTORY
    site = records.load_site(directory)
    if site is None:
        raise records.RecordsUnavailable(f"这台主机没有站点配置: {directory}")
    return site, records.GitStore(site.records, site.heads)


def _applies(records, registered: str, contract, chain, repo: Path, issue: int):
    """What the site, the commit and the records say, and that the worktree does not say
    something else: a declaration in one place only is no proof that there is none."""
    applies = records.applicability(registered, contract, chain)
    if applies.status != "project-not-enabled" and _declaration(repo, issue, True) != _declaration(repo, issue, False):
        return records.Applicability("stopped", "提交里和工作树里的声明不同，先让两处一致")
    return applies


def _level(records, site, project: str, chain, overridden: bool) -> tuple[str, tuple[str, ...]]:
    """Formal or diagnostic. Whatever was named by the caller is diagnostic, whatever else holds."""
    level, missing = records.judge_level(records.observe_source(
        site, project, chain, _bundle_version(), overridden=overridden))
    return ("diagnostic", tuple(dict.fromkeys(("site-source", *missing)))) if overridden else (level, missing)


def _acceptance_read(args: argparse.Namespace, records) -> dict[str, object]:
    site, store = _acceptance_site(records, args.site)
    checkout = AcceptanceCheckout(args.repo, args.issue, args.target_ref, args.registry)
    registered = records.registration(site, checkout.project, checkout.address)
    chain = records.read_chain(store, checkout.project, args.issue, site.signers)
    contract = checkout.contract(None)
    applies = _applies(records, registered, contract, chain, args.repo, args.issue)
    level, missing = _level(records, site, checkout.project, chain, checkout.registry_overridden)
    return {"level": level, "missing": list(missing), "applicability": applies.status,
            "applicability_detail": applies.detail, **records.view(chain, contract, records.system_clock())}


def _acceptance_append(args: argparse.Namespace, records) -> dict[str, object]:
    site, store = _acceptance_site(records, args.site)
    seal = records.ssh_signer(args.seal_key, records.SEAL_NAMESPACE)
    if args.registry is not None or site.directory != records.SITE_DIRECTORY:
        records.require_test_store(site)
        records.require_test_key(seal)
    data = args.submission.read_bytes()
    value = records.read_submission(data, args.source)
    checkout = AcceptanceCheckout(args.repo, value["issue"], args.target_ref, args.registry)
    records.registration(site, checkout.project, checkout.address)  # raises for another repository of that name
    receipt = records.append(
        store, site.signers, data, source=args.source, seal=seal, checkout=checkout)
    return {"seq": receipt.seq, "sha256": receipt.sha256, "added": receipt.added}


def _acceptance_check(args: argparse.Namespace, stage: str):
    """Judge one Issue, or one sample, at one of the two points in time."""
    from . import acceptance_records as records, independent_acceptance as checks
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
    registered = records.registration(site, checkout.project, checkout.address)
    chain = records.read_chain(store, checkout.project, args.issue, site.signers)
    contract = checkout.contract(None)
    applies = _applies(records, registered, contract, chain, args.repo, args.issue)
    declared = contract is not None and contract["declaration"] is not None
    if applies.status == "not-declared" or (applies.status == "project-not-enabled" and not declared):
        raise records.InputError(f"这张票没有启用独立验收: {applies.detail}")
    if applies.status == "stopped":
        raise records.InputError(f"证明不了这张票有没有启用独立验收，停下: {applies.detail}")
    upstream = records.strict_json(args.upstream.read_bytes())
    # The facts were handed over in a file, so nobody knows where they come from.
    level, missing = _level(records, site, checkout.project, chain, overridden=True)
    return judge(records.derive(chain), checkout, upstream, records.system_clock(), level=level, missing=missing)


# --- live reading --------------------------------------------------------------------

SITE_BROKER = Path("/usr/local/libexec/aisoft/host-access-broker")


def _live_environment() -> dict[str, str]:
    """What the controlled entry is started with; nothing of the caller's reaches it."""
    return {"HOME": pwd.getpwuid(os.geteuid()).pw_dir, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
            "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
            "PYTHONDONTWRITEBYTECODE": "1"}


def _access_call(target: dict[str, str], repo: Path):
    """Read operations through the source that serves this project, and no other.

    The site is read through its installed entry, started in a directory that only root
    writes to: its Python would look for modules where it is started. The entry of a
    project that declares itself finds the project by the directory, so it starts there.
    """
    site = target["source"] != "project"
    prefix = [target["entry"], "--project", target["project"]] if site else [target["entry"]]

    def call(operation: str, *arguments: str):
        try:
            result = subprocess.run([*prefix, "--operation", operation, *arguments], cwd="/" if site else repo,
                                    env=_live_environment(), capture_output=True, text=True,
                                    timeout=120, check=False)
            return json.loads(result.stdout) if result.returncode == 0 else None
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return None

    return call


def _upstream_originals(candidate) -> tuple[None, dict[str, str]]:
    """The progress log and the originals a candidate names.

    Nothing upstream offers a controlled way to read them yet (#464 and its broker
    counterpart), so they are a gap. A local file is never taken in their place.
    """
    return None, {}


def _commit_id(repo: Path, name: str) -> str:
    """The full id behind a name, read without the caller's Git settings."""
    from aisoft_main_integration import git_environment
    found = subprocess.run(("git", "-C", str(repo), "rev-parse", "--verify", "--end-of-options", name + "^{commit}"),
                           capture_output=True, text=True, env=git_environment(), timeout=60, check=False)
    return found.stdout.strip()


def _manual_evidence(repo: Path, target_ref: str, address: str) -> Optional[dict[str, object]]:
    """What a self-declared project registered about its required checks, as it stands
    on the main line: a file that was only changed in a worktree says nothing. What the
    project source refuses in that file is no evidence here either, and it has to be about
    the repository at `address`."""
    from .contract import committed_bytes
    try:
        commit = _commit_id(repo, target_ref)
        data = committed_bytes(repo, commit, ".aisoft/project.json")
        value = json.loads(data)
        checks, issue, named = value["status_check_contexts"], value["protection_evidence"], value["repository"]
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        return None
    if type(issue) is not int or issue < 1 or type(checks) is not list or not checks \
            or not all(type(name) is str and name and name.strip() == name for name in checks) \
            or len(set(checks)) != len(checks):
        return None
    if type(named) is not str or not re.fullmatch(r"[^/]+/[^/]+", named) or not address.endswith("/" + named.lower()):
        return None
    return {"checks": checks, "original": {
        "location": f".aisoft/project.json@{commit} protection_evidence #{issue}",
        "sha256": hashlib.sha256(data).hexdigest(), "readers": "项目成员", "recovery": "Git 历史"}}


def _bundle_version() -> str:
    from .route_policy import ROOT
    return json.loads((ROOT / "usage" / "bundle.json").read_text(encoding="utf-8"))["releases"][-1]["version"]


def _summary_front(repo: Path, issue: int, committed: bool) -> Optional[dict[str, object]]:
    """The Summary header of the Issue at HEAD or in the worktree; None when unreadable."""
    try:
        return parse_front_matter((committed_summary(repo, issue, _commit_id(repo, "HEAD")) if committed
                                   else worktree_summary(repo, issue))[1])
    except (OSError, ValueError, subprocess.TimeoutExpired):  # ContractError is a ValueError
        return None


def _declares(repo: Path, issue: int) -> bool:
    return any("acceptance" in (_summary_front(repo, issue, committed) or {}) for committed in (True, False))


def _declaration(repo: Path, issue: int, committed: bool) -> object:
    """What one of the two places declares: the mapping, None for nothing, or that nobody can tell."""
    front = _summary_front(repo, issue, committed)
    try:
        return "unreadable" if front is None else validate_acceptance(front)
    except ContractError:
        return "unreadable"


# --- the public commands -------------------------------------------------------------

def _acceptance_public(args: argparse.Namespace) -> int:
    from . import acceptance_records as records, independent_acceptance as checks
    repo, what = args.repo, args.what
    stage = "ready" if what == "ready" else "result"
    judge = checks.check_ready if what == "ready" else checks.check_result
    if args.sample is not None:
        if args.issue is not None or any(
                item is not None for item in (args.records, args.site, args.registry, args.broker)):
            raise records.InputError("--sample 自带记录、上游事实和时间，不和票号、--records 一起用")
        with checks.open_sample(args.sample, stage) as sample:
            chain = records.read_chain(sample, sample.project, sample.issue, sample.signers)
            checkout = SampleCheckout(sample)
            if what == "show":
                applies = records.applicability("registered", checkout.contract(None), chain)
                return _shown(args, records.view(chain, checkout.contract(None), sample.now),
                              "diagnostic", ("site-source",), applies)
            report = judge(records.derive(chain), checkout, sample.upstream, sample.now, level="formal")
            return _reported(args, report.downgraded("site-source"))
    if args.issue is None:
        raise records.InputError("要给出票号，或者用 --sample")
    overridden = any(item is not None for item in (args.records, args.site, args.registry, args.broker))
    site = records.load_site(args.site or records.SITE_DIRECTORY)
    if site is None:
        declared = "；它写了声明，只能出诊断，但这台主机没有签名人名单，读不了记录" if _declares(repo, args.issue) else ""
        raise records.InputError("这张票没有启用独立验收: 这台主机没有站点配置" + declared)
    target = _access_target(repo, args.tools, args.registry, args.broker)
    registered = records.registration(site, target["project"], target["repository"])
    store = records.GitStore(args.records or site.records, site.heads)
    chain = records.read_chain(store, target["project"], args.issue, site.signers)
    state = records.derive(chain)
    if not target["remote"]:
        raise records.InputError("找不到指向这个项目的 Git 远端")
    branch = "main" if state.approval is None else state.approval.body["target_branch"]
    target_ref = f"refs/remotes/{target['remote']}/{branch}"
    checkout = AcceptanceCheckout(repo, args.issue, target_ref, args.registry)
    contract = checkout.contract(None)
    applies = _applies(records, registered, contract, chain, repo, args.issue)
    declared = _declares(repo, args.issue)
    if applies.status == "not-declared" or (applies.status == "project-not-enabled" and not declared):
        raise records.InputError(f"这张票没有启用独立验收: {applies.detail}")
    level, missing = _level(records, site, checkout.project, chain, overridden)
    if what == "show":
        return _shown(args, records.view(chain, contract, records.system_clock()), level, missing, applies)
    if applies.status == "stopped":
        raise records.InputError(f"证明不了这张票有没有启用独立验收，停下: {applies.detail}")
    candidate = state.candidate
    upstream = checks.live_upstream(
        _access_call(target, repo),
        None if candidate is None else candidate.body["pr_number"],
        None if candidate is None else candidate.body["final_commit"],
        _manual_evidence(repo, target_ref, target["repository"]) if target["source"] == "project" else None,
        _upstream_originals(candidate))
    return _reported(args, judge(state, checkout, upstream, records.system_clock(), level=level, missing=missing))


def _reported(args: argparse.Namespace, report) -> int:
    value = report.as_dict()
    if args.json:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True))
    else:
        missing = f" (缺 {', '.join(value['missing'])})" if value["missing"] else ""
        print(f"acceptance {args.what} #{value['issue']} · {value['project']}")
        print(f"level: {value['level']}{missing}")
        own = value["run_verdict"]
        print(f"verdict: {value['verdict'] or '-'}"
              + (f" · 那次运行自己的结论: {own}" if own not in (None, value["verdict"]) else "")
              + f" · 现在能签收: {'是' if value['signable'] else '否'}")
        print("current: " + ("成立" if not value["current"] else f"{len(value['current'])} 项不成立"))
        for item in value["current"]:
            where = "-" if item["position"] is None else f"第 {item['position']} 条"
            print(f"  {item['code']} 对象 {item['object']} · 记录 {where} · 由 {item['by']} 补: {item['detail']}")
    return report.exit_code


def _shown(args: argparse.Namespace, view: dict, level: str, missing, applies) -> int:
    from .acceptance_records import printable
    value = {**view, "level": level, "missing": list(missing), "applicability": applies.status,
             "applicability_detail": applies.detail}
    if args.json:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True))
        return 0
    approval, candidate, decision = value["approval"], value["candidate"], value["decision"]
    rounds = value["rounds"]
    lines = [
        f"acceptance show #{value['issue']} · {value['project']}",
        f"level: {level}" + (f" (缺 {', '.join(missing)})" if missing else ""),
        f"启用: {applies.status} — {applies.detail}",
        "批准: " + ("没有" if approval is None else f"{approval['id']} 于 {approval['at']}"
                    + (f"，已撤销 {', '.join(value['revoked'])}" if value["revoked"] else "")),
        f"返修轮次: 已用 {rounds['used']} / {rounds['max']}，打开中 {', '.join(rounds['open']) or '无'}",
        "判据: " + ("没有" if value["criteria"] is None else value["criteria"]["id"]),
        "候选: " + ("没有" if candidate is None else
                    f"{candidate['id']} 最终提交 {candidate['body']['final_commit']} PR {value['pr_number'] or '-'}"),
        "运行: " + (", ".join(f"{run['id']}={run['verdict']}" for run in value["runs"]) or "没有"),
        f"首错: {value['first_failure'] or '无'}",
        "本人决定: " + ("没有" if decision is None else f"{decision['body']['outcome']} ({decision['id']})"),
    ]
    lines += [f"结果未明: {item['id']} {item['description']} — {item['advice']}" for item in value["unfinished"]]
    lines += [f"矛盾: {item['detail']}" for item in value["conflicts"]]
    lines += [f"缺口: {item['code']} 由 {item['by']} 补: {item['detail']}" for item in value["findings"]]
    print("\n".join(printable(line, 600) for line in lines))
    return 0


# --- the terminal tool ---------------------------------------------------------------

def terminal_gate(repo: Path, issue: int, tools: Path, *, writes_to: Optional[str] = None,
                  writes_project: Optional[str] = None, site_directory: Optional[Path] = None,
                  registry: Optional[Path] = None, broker: Optional[Path] = None, observe=None,
                  now: Optional[str] = None) -> dict[str, object]:
    """What `aisoft complete` has to do with one Issue: nothing new, write, or skip.

    "none" means the project or the Issue is clearly not enabled. Whatever cannot be
    proven either way is a skip. `writes_to` is the repository whose label the caller would
    write, `writes_project` the name it gives to the entry it writes through; both have to be
    what is judged here, unless nothing that is enabled is concerned. Every other answer names
    the source it was read from (`target`), so that the caller writes through the same one.
    The remaining arguments are for tests only; the command line takes the installed
    configuration and the local clock.
    """
    from . import acceptance_records as records, independent_acceptance as checks
    declared, target = _declares(repo, issue), None

    def answer(gate: str, reason: Optional[str] = None, detail: str = "") -> dict[str, object]:
        value: dict[str, object] = {"gate": gate, "declared": declared}
        if reason is not None:
            value.update(reason=reason, detail=records.printable(detail, 600))
            if target is not None:
                value["target"] = {name: target[name] for name in ("source", "project", "repository", "entry")}
        return value

    def not_enabled(why: str) -> dict[str, object]:
        if not declared:
            return answer("none")
        return answer("skip", "acceptance-diagnostic-only", f"{why}；有声明的票在没启用的项目里只能出诊断，不能写终态")

    try:
        site = records.load_site(site_directory or records.SITE_DIRECTORY)
    except records.RecordsUnavailable as exc:
        return answer("skip", "acceptance-records-unavailable", f"读不出启用登记: {exc}")
    if site is None:
        return not_enabled("这台主机没有站点配置")
    try:
        found = _access_target(repo, tools, registry, broker)
        project = found["project"]
        registered = records.registration(site, project, found["repository"])
    except ContractError as exc:
        return answer("skip", "acceptance-records-unavailable", f"认不出这个仓库是哪个项目: {exc}")
    except records.InputError as exc:
        return answer("skip", "acceptance-records-unavailable", f"证明不了这个项目有没有登记: {exc}")
    try:
        destination = records.repository_address(writes_to or "")
    except records.InputError:
        destination = None
    if destination != found["repository"] and (
            registered == "registered" or destination is None
            or any(records.same_name(entry["repository"], destination) for entry in site.projects.values())):
        return answer("skip", "acceptance-records-unavailable",
                      f"标签要写到 {destination or '认不出的仓库'}，核对的是 {found['repository']}，不是同一个仓库")
    named = (writes_project or "").lower()
    # The entry of a project that declares itself takes no id, so there the caller names owner/name.
    same = found["repository"].endswith("/" + named) if "/" in named else writes_project == project
    if not same and (registered == "registered" or not named or named in {name.lower() for name in site.projects}):
        return answer("skip", "acceptance-records-unavailable",
                      f"标签要写给项目 {writes_project or '（没有说明）'}，核对的是 {project}，不是同一个项目")
    if registered != "registered":
        return not_enabled("项目没有登记启用")
    target = found
    declaration = _declaration(repo, issue, True)
    if declaration != _declaration(repo, issue, False):
        return answer("skip", "acceptance-declaration-changed", "提交里和工作树里的声明不同，先让两处一致")
    contract = None if declaration == "unreadable" else {"declaration": declaration}
    try:
        chain = records.read_chain(records.GitStore(site.records, site.heads), project, issue, site.signers)
    except (records.RecordsUnavailable, OSError, ValueError) as exc:
        return answer("skip", "acceptance-records-unavailable", f"记录库读不到: {exc}")
    applies = records.applicability("registered", contract, chain)
    if applies.status == "not-declared":
        return answer("none")
    if chain.findings:
        return answer("skip", "acceptance-records-unavailable",
                      "记录库不可信: " + "；".join(f"{item.code} {item.detail}" for item in chain.findings))
    state = records.derive(chain)
    level, missing = records.judge_level((observe or records.observe_source)(
        site, project, chain, _bundle_version(),
        overridden=any(item is not None for item in (site_directory, registry, broker))))
    if level != "formal":
        return answer("skip", "acceptance-diagnostic-only", "缺 " + "、".join(missing))
    approval, front = state.approval, _summary_front(repo, issue, True) or {}
    branch = front.get("branch") if approval is None else approval.branch
    main = "main" if approval is None else approval.body["target_branch"]
    # Without a candidate the Summary still names the pull request the owner may settle.
    number = None if state.candidate is None else state.candidate.body["pr_number"]
    if number is None:
        named = re.search(r"/pulls/([1-9][0-9]*)$", str(front.get("pr_url") or ""))
        number = None if named is None else int(named[1])
    merged = None if number is None else checks.read_merged(_access_call(target, repo), number)
    if merged is None or not target["remote"] or merged["branch"] != branch or merged["target_branch"] != main:
        if approval is None and number is None:
            return answer("skip", "acceptance-undecided", "没有批准，也没有登记过候选")
        return answer("skip", "acceptance-merge-unread", "读不到这张票的 PR 的合并结果")
    target_ref = f"refs/remotes/{target['remote']}/{main}"
    try:
        checkout = AcceptanceCheckout(repo, issue, target_ref, registry)
        tree = checkout.repository.commit(merged["commit"]).tree
    except (ContractError, ValueError, OSError) as exc:
        return answer("skip", "acceptance-merge-unread", f"本地读不到合并提交，先取回主干: {exc}")
    # A declaration that was removed or changed after the approval is the owner's to judge.
    if approval is None:
        reason, detail = "acceptance-undecided", "没有批准"
    elif contract is None or contract["declaration"] != approval.body["declaration"]:
        reason, detail = "acceptance-declaration-changed", "当前提交里的声明和批准时不同"
    else:
        try:
            report = checks.check_complete(chain, checkout, merged, now or records.system_clock(),
                                           level=level, missing=missing,
                                           originals=_upstream_originals(state.candidate))
        except (records.RecordsUnavailable, OSError, ValueError) as exc:
            return answer("skip", "acceptance-records-unavailable", f"核对没有做完: {exc}")
        reason = checks.terminal_reason(report)
        detail = "；".join(f"{item.code} {item.detail}" for item in report.findings)
    if reason is None:
        return answer("complete", "acceptance-accepted",
                      f"负责人接受的版本由普通合并提交 {merged['commit']} 合入，文件树与接受的相同")
    if reason in ("acceptance-undecided", "acceptance-tree-mismatch", "acceptance-declaration-changed"):
        settled = checks.settlement_for(state, merged["commit"], tree, merged["head"])
        if settled is not None:
            return answer("complete", "acceptance-settlement",
                          f"按负责人的合并后处置 {settled.id} 写入，这不是验收通过（原本应当跳过: {reason}）")
    return answer("skip", reason, detail)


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
