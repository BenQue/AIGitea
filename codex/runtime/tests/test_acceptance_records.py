"""Records, declaration and authorization of independent acceptance (#478 T01).

Samples S01 to S16 of the plan. Everything runs against real Git repositories and
throwaway ssh keys in temporary directories. Only the first test layer lives here:
the internal judgement of the four formal conditions. Public commands and terminal
state are a later ticket, and nothing here proves real account separation.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from aisoft_main_integration import GitError
from aisoft_loop import acceptance_records as records
from aisoft_loop import cli
from aisoft_loop.contract import ContractError, resolve_required_documents
from tests.independent_acceptance_fixture import kept as original

ROOT = Path(__file__).resolve().parents[3]
CONVENTION = ROOT / "skills/aisoft-platform/references/independent-acceptance.md"
PROJECT = "sample-project"
ISSUE = 7
BRANCH = "change/7-sample-ticket"
MAIN_REF = "refs/remotes/origin/main"
ADDRESS = "http://gitea.test/owner/sample"
DECLARATION = {"mode": "independent", "criteria": "acceptance/criteria.json"}
START = "2026-12-24T13:00:00Z"
SHA = {name: hashlib.sha256(name.encode()).hexdigest() for name in
       ("artifact", "criteria", "driver", "executor", "sample", "environment")}

SUMMARY = f"""---
issue: 7
gitea_url: http://gitea.test/owner/sample/issues/7
branch: {BRANCH}
documents:
  summary: summary-sample-ticket-261224.md
  spec: spec-sample-ticket-261224.md
  plan: plan-sample-ticket-261224.md
acceptance:
  mode: independent
  criteria: acceptance/criteria.json
---
"""
SPEC = "---\nissue: 7\n---\n\n# Spec\n"
PLAN = """---
issue: 7
---

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | slice | - | pending |

## T01: Slice

- **blocked_by**: none
- **scope**: src
- **AC**: AC-1
- **validation**: `true`
- **Expected**: passes
- **constraints**: none
"""
DOCS = "docs/changes/7-sample-ticket/"
OTHER_DOCS = "docs/changes/8-sample-ticket/"
OTHER_BRANCH = "change/8-sample-ticket"

keys = None
project = None
registry = None
checkouts = {}
_module_dir = None


class ProjectRepository:
    """A real project checkout. Commits are made with plumbing and never move a branch."""

    def __init__(self, root):
        self.path = Path(root).resolve() / "project"
        self.path.mkdir()
        self.git("init", "-q", "-b", BRANCH)
        other = {name: text.replace("issue: 7", "issue: 8").replace("issues/7", "issues/8")
                 .replace(BRANCH, OTHER_BRANCH) for name, text in
                 (("summary", SUMMARY), ("spec", SPEC), ("plan", PLAN))}
        self.main = self.commit({
            "README.md": "main\n", "src/app.txt": "one\ntwo\nthree\n", "acceptance/criteria.json": "{}\n",
            **{f"{OTHER_DOCS}{name}-sample-ticket-261224.md": text for name, text in other.items()},
        }, [])
        self.git("update-ref", MAIN_REF, self.main)
        self.git("remote", "add", "origin", "http://gitea.test/owner/sample.git")
        self.contract = self.commit({
            DOCS + "summary-sample-ticket-261224.md": SUMMARY,
            DOCS + "spec-sample-ticket-261224.md": SPEC,
            DOCS + "plan-sample-ticket-261224.md": PLAN,
        }, [self.main])
        self.first = self.commit({"src/app.txt": "ONE\ntwo\nthree\n"}, [self.contract])
        self.git("update-ref", "refs/heads/" + BRANCH, self.first)
        self.git("reset", "-q", "--hard")

    def git(self, *arguments, data=None, env=None):
        result = subprocess.run(
            ("git", "-C", str(self.path), *arguments), input=data, capture_output=True, text=True,
            env={**os.environ, "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                 "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.invalid", **(env or {})})
        if result.returncode:
            raise AssertionError(f"git {arguments}: {result.stderr}")
        return result.stdout.strip()

    def commit(self, files, parents, tree=None):
        """Commit on top of parents[0], or on top of an explicit tree."""
        with tempfile.TemporaryDirectory() as directory:
            env = {"GIT_INDEX_FILE": directory + "/index"}
            if tree or parents:
                self.git("read-tree", tree or parents[0], env=env)
            for name, text in files.items():
                blob = self.git("hash-object", "-w", "--stdin", data=text)
                self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}", env=env)
            written = self.git("write-tree", env=env)
        arguments = [item for parent in parents for item in ("-p", parent)]
        return self.git("commit-tree", written, *arguments, "-m", "fixture")

    def merge(self, first, second, files=None):
        tree = self.git("merge-tree", "--write-tree", "--no-messages", first, second)
        return self.commit(files or {}, [first, second], tree=tree)

    def tree(self, commit):
        return self.git("rev-parse", commit + "^{tree}")


def setUpModule():
    global keys, project, registry, _module_dir
    _module_dir = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(_module_dir.cleanup)
    root = Path(_module_dir.name).resolve()
    keys = {}
    for name in ("owner", "keeper", "keeper_next", "stranger"):
        path = root / name
        subprocess.run(("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "", "-f", str(path)), check=True)
        keys[name] = path
    # The project identity comes from the site registration and the Git remote. The tests
    # name their own registration; without that only the installed one is read.
    registered = {"host-access-broker.json": {"projects": [
        {"project_id": PROJECT, "repository": "sample"}, {"project_id": "other-project", "repository": "other"}]},
        "gitea-governance.json": {"base_url": "http://gitea.test", "owner": "owner"}}
    for name, value in registered.items():
        (root / name).write_text(json.dumps(value))
    registry = root
    unittest.addModuleCleanup(checkouts.clear)
    project = ProjectRepository(root)


def public(name):
    return " ".join((keys[name].parent / (name + ".pub")).read_text().split()[:2])


def owner_sign(value, key="owner", namespace=records.OWNER_NAMESPACE):
    return records.ssh_signer(keys[key], namespace)(records.signed_content(value))


def push(call):
    return {"call": call, "original": original("upstream/" + call)}


def later_commit(reason):
    return {"commit": project.first, "reason": reason, "basis": "verification", "receipt": push("push-3")}


def candidate_body(final=None, *, round_id=None, base=None, pr_number=41):
    final = final or project.first
    body = {
        "first_push_commit": final, "first_push_evidence": {"round": 1, "original": original("upstream/1")},
        "backfill_commit": final, "pr_number": pr_number,
        "pr_url": f"http://gitea.test/owner/sample/pulls/{pr_number}",
        "push_receipts": {"first": [push("push-1")], "backfill": [push("push-2")]},
        "base_commit": base or project.main,
        "final_commit": final, "merge_tree": project.tree(final), "later_commits": [],
    }
    if round_id:
        body["round"] = round_id
    return body


def digests(*names):
    return {name + "_sha256": SHA[name] for name in names}


def instance():
    seen = {"instance": "i-1", "account": "runner", "started_at": START}
    return {"launch": {**seen, "original": original("launch.json")},
            "process": {**seen, "artifact_sha256": SHA["artifact"], "config_sha256": SHA["environment"]}}


def result(actual):
    return {"scenario": "s1", "case": "c1", "status": "executed", "actual": actual, "refusal": None, "returned": [],
            "assertions": [], "original": original("run.json")}


def calibration_body():
    return {**digests("criteria", "driver", "executor", "sample", "environment"), "assumptions": [], "case": "c1",
            "observed_defect": {"status": "present", "observation": "o1", "detail": "x"}, "assertions": [],
            "evidence": original("calibration.json")}


def preview_body(candidate):
    return {"artifact_sha256": SHA["artifact"], "candidate": candidate, "criteria_sha256": SHA["criteria"],
            "config": {"name": "preview", "sha256": SHA["environment"]}, "instance": instance(),
            "data_target": {"name": "preview", "identity": "db-2"},
            "reset_basis": {"method": "x", "original": original("baseline.sql")}, "expires_at": "2027-01-01T00:00:00Z"}


def run_body(verdict="pass", candidate="candidate-1", **extra):
    return {"candidate": candidate, "results": [], "first_failure": None,
            "instance": {**instance(), "database": {"name": "acceptance", "identity": "db-1"}, "assumptions": []},
            "verdict": verdict, "started_at": START, "finished_at": START,
            **digests("artifact", "criteria", "driver", "executor", "sample", "environment"), **extra}


def round_body(**extra):
    return {"event": "open", "reason": "验收没有通过", "approval": "approval-1", "pr_number": 41,
            "candidate": "candidate-1", "start_commit": project.first, **extra}


def decision_body(outcome):
    return {"outcome": outcome, "final_commit": project.first, "merge_tree": project.tree(project.first),
            "artifact_sha256": SHA["artifact"], "run": "run-1"}


class Clock:
    def __init__(self, now=START):
        self.now = now

    def __call__(self):
        return self.now


class World(unittest.TestCase):
    """One record store with its own keys, clock and heads directory."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.site = self.root / "site"
        self.site.mkdir()
        self.signers = self.site / "allowed_signers"
        self.trust(f"owner {public('owner')}", f"keeper {public('keeper')}")
        subprocess.run(("git", "init", "-q", "--bare", str(self.root / "records.git")), check=True)
        (self.root / "heads").mkdir()
        self.store = records.GitStore(self.root / "records.git", self.root / "heads")
        self.clock = Clock()
        self.seal = records.ssh_signer(keys["keeper"], records.SEAL_NAMESPACE)
        # Finding the registered project runs the shared resolver once per Issue.
        self.checkout = self.shared_checkout(ISSUE)
        self.contract = self.checkout.contract(project.first)

    def trust(self, *lines):
        self.signers.write_text("".join(line + "\n" for line in lines))

    @staticmethod
    def shared_checkout(issue):
        if issue not in checkouts:
            checkouts[issue] = cli.AcceptanceCheckout(project.path, issue, MAIN_REF, registry)
        return checkouts[issue]

    def checkout_for(self, issue=ISSUE):
        return cli.AcceptanceCheckout(project.path, issue, MAIN_REF, registry)

    # -- submissions ------------------------------------------------------

    def approval_body(self, rounds=3, **extra):
        body = {
            "spec_sha256": self.contract["spec_sha256"],
            "plan_semantic_sha256": self.contract["plan_semantic_sha256"],
            "route_policy_sha256": self.contract["route_policy_sha256"],
            "declaration": DECLARATION, "target_branch": "main", "risks": ["authorization"],
            "required_checks": ["ci / verify"], "expires_at": "2027-01-31T00:00:00Z",
            "grants": {action: {"expires_at": None} for action in records.ACTIONS},
            "paths": ["acceptance/criteria.json", DOCS, "src/"],
            "limits": {"rework": {"rounds": rounds}}, "retain_until": "2027-06-30T00:00:00Z",
        }
        body.update(extra)
        return body

    def submission(self, kind, body, identifier=None, *, writer=None, issue=ISSUE, branch=BRANCH, sign=True):
        writer = writer or records.KINDS[kind]["writers"][0]
        value = {"schema": records.RECORD_SCHEMA, "project": PROJECT, "issue": issue, "branch": branch,
                 "kind": kind, "id": identifier or kind + "-1", "writer": writer, "body": body,
                 "signature": None}
        if writer == "owner" and sign:
            value["signature"] = owner_sign(value)
        return value

    def send(self, value, *, store=None, source=None, seal=None, checkout=None):
        data = value if isinstance(value, bytes) else records.canonical(value)
        if source is None:
            source = "keeper" if isinstance(value, bytes) or value["writer"] == "owner" else value["writer"]
        if checkout is None:
            issue = ISSUE if isinstance(value, bytes) else value["issue"]
            checkout = self.checkout if issue == ISSUE else self.shared_checkout(issue)
        return records.append(
            store or self.store, self.signers, data, source=source, seal=seal or self.seal,
            clock=self.clock, checkout=checkout)

    def add(self, kind, body, identifier=None, *, store=None, **options):
        return self.send(self.submission(kind, body, identifier, **options), store=store)

    def approve(self, identifier="approval-1", **extra):
        return self.add("approval", self.approval_body(**extra), identifier)

    def with_a_run(self, verdict="fail", **approval):
        """An approved Issue with one candidate and its first acceptance run."""
        self.approve(**approval)
        self.add("candidate", candidate_body())
        self.add("run", run_body(verdict))

    def refused(self, *codes):
        return _Refused(self, codes)

    # -- reading ----------------------------------------------------------

    def chain(self, issue=ISSUE):
        return records.read_chain(self.store, PROJECT, issue, self.signers)

    def blocked(self, action, *, contract=None, now=None):
        """Reason codes that stop one action now."""
        state = records.derive(self.chain())
        return [finding.code for finding in records.authorize(
            state, action, self.contract if contract is None else contract, now or self.clock())]

    def view(self):
        return records.view(self.chain(), self.contract, self.clock())

    # -- rebuilding a chain behind the program's back ---------------------

    def raw(self):
        return [json.loads(json.dumps(record.data)) for record in self.chain().records]

    def reseal(self, value, key="keeper"):
        content = {name: value[name] for name in value if name != "seal"}
        value["seal"] = records.ssh_signer(keys[key], records.SEAL_NAMESPACE)(records.canonical(content))
        return value

    def relink(self, values, start=1):
        for index in range(start, len(values)):
            values[index]["prev"] = hashlib.sha256(records.canonical(values[index - 1])).hexdigest()
        return values

    def bare(self, *arguments, data=None):
        result = subprocess.run(
            ("git", "-C", str(self.root / "records.git"), "-c", "user.name=T",
             "-c", "user.email=t@example.invalid", *arguments), input=data, capture_output=True)
        if result.returncode:
            raise AssertionError(result.stderr.decode())
        return result.stdout.decode().strip()

    def rewrite(self, values, *, head=True):
        """Replace the whole chain, one commit per record, and optionally its saved head."""
        parent, listing = None, ""
        for value in values:
            data = value if isinstance(value, bytes) else records.canonical(value)
            blob = self.bare("hash-object", "-w", "--stdin", data=data)
            name = records.record_name(json.loads(data)["seq"])
            listing += f"100644 blob {blob}\t{name}\n"
            tree = self.bare("mktree", data=listing.encode())
            parents = ("-p", parent) if parent else ()
            parent = self.bare("commit-tree", tree, *parents, "-m", "raw")
        self.bare("update-ref", f"refs/heads/{PROJECT}/{ISSUE}", parent)
        if head:
            self.save_head(len(values), hashlib.sha256(records.canonical(values[-1])).hexdigest())

    def merge_tip(self):
        """Replace the tip with a merge commit that carries the same files."""
        reference = f"refs/heads/{PROJECT}/{ISSUE}"
        tip = self.bare("rev-parse", reference)
        parent = self.bare("rev-parse", tip + "^")
        side = self.bare("commit-tree", parent + "^{tree}", "-p", parent, "-m", "side")
        merge = self.bare("commit-tree", tip + "^{tree}", "-p", parent, "-p", side, "-m", "merge")
        self.bare("update-ref", reference, merge)

    def head_file(self):
        return self.root / "heads" / PROJECT / str(ISSUE)

    def save_head(self, seq, digest):
        self.head_file().write_bytes(records.canonical(
            {"schema": records.HEAD_SCHEMA, "project": PROJECT, "issue": ISSUE, "seq": seq, "sha256": digest}))

    def only_finding(self, chain, code, position):
        self.assertEqual([(finding.code, finding.position) for finding in chain.findings], [(code, position)])
        self.assertEqual(len(chain.records), position - 1)


class _Refused:
    """Assert a refusal by its reason codes, and that nothing was recorded."""

    def __init__(self, world, codes):
        self.world, self.codes = world, list(codes)

    def __enter__(self):
        self.before = self.world.store.load(PROJECT, ISSUE).tip
        return self

    def __exit__(self, kind, error, trace):
        if kind is None:
            self.world.fail(f"accepted, expected {self.codes}")
        if not issubclass(kind, records.Refused):
            return False
        self.world.assertEqual([finding.code for finding in error.findings], self.codes)
        self.world.assertEqual(self.world.store.load(PROJECT, ISSUE).tip, self.before)
        self.findings = error.findings
        return True


class S01ReadBack(World):
    def test_every_field_of_every_kind_is_read_back(self):
        sent = []

        def add(kind, body, identifier, **options):
            value = self.submission(kind, body, identifier, **options)
            self.assertEqual(self.send(value).seq, len(sent) + 1)
            sent.append(value)

        final = project.first
        add("approval", self.approval_body(), "approval-1")
        add("criteria", {"commit": final, "criteria_path": "acceptance/criteria.json",
                         "criteria_sha256": SHA["criteria"], "driver_path": "acceptance/driver.py",
                         "driver_sha256": SHA["driver"], "approver": "session-1", "approver_provider": "codex",
                         "exception": None,
                         "removed": [{"scenario": "s1", "case": None, "reason": "不再适用"}]}, "criteria-1")
        add("candidate", candidate_body(), "candidate-1")
        add("artifact", {"artifact_sha256": SHA["artifact"], "source_commit": final,
                         "source_tree": project.tree(final), "inputs": [], "builder_account": "builder"},
            "artifact-1")
        add("calibration", calibration_body(), "calibration-1")
        add("intent", {"action": "verify", "description": "启动验收实例"}, "intent-1", writer="keeper")
        add("run", run_body("fail", intent="intent-1"), "run-1")
        add("correction", {"target_kind": "run", "target_id": "run-1", "note": "附件位置写错了"},
            "correction-1", writer="keeper")
        add("round", round_body(), "round-1")
        add("candidate", candidate_body(round_id="round-1"), "candidate-2")
        add("round", {"event": "close", "opened": "round-1", "end_commit": final, "result": "已修复"},
            "round-1-close")
        add("exception", {"criteria_sha256": SHA["criteria"], "final_commit": final, "scenario": "s1",
                          "case": "c1", "assertions": ["a1"], "reason": "已知限制",
                          "expires_at": "2027-01-01T00:00:00Z"}, "exception-1")
        add("run", run_body("pass", "candidate-2", first_failure="run-1"), "run-2")
        add("preview", preview_body("candidate-2"), "preview-1")
        add("decision", {**decision_body("accept"), "run": "run-2"}, "decision-1")
        add("revocation", {"approval": "approval-1", "actions": ["preview"], "reason": "试用结束"},
            "revocation-1")
        add("settlement", {"merge_commit": final, "merge_tree": project.tree(final), "original_commit": final,
                           "candidate": "candidate-2", "reason": "合并的树不同", "allow_terminal": True},
            "settlement-1")

        self.assertEqual({value["kind"] for value in sent}, set(records.KINDS))
        chain = self.chain()
        self.assertEqual(chain.findings, ())
        previous = None
        for number, (value, record) in enumerate(zip(sent, chain.records), 1):
            with self.subTest(kind=value["kind"], seq=number):
                data = dict(record.data)
                self.assertTrue(data.pop("seal").startswith("-----BEGIN SSH SIGNATURE-----"))
                self.assertEqual(data, {**value, "seq": number, "prev": previous, "at": START})
                previous = hashlib.sha256(records.canonical(record.data)).hexdigest()
        self.assertEqual(self.view()["records"], [record.data for record in chain.records])

    def test_approval_reads_back_what_was_approved(self):
        self.approve()
        approval = self.view()["approval"]
        self.assertEqual((approval["project"], approval["issue"], approval["branch"]), (PROJECT, ISSUE, BRANCH))
        self.assertEqual(approval["body"], self.approval_body())

    def test_the_first_tested_candidate_fixes_the_pull_request(self):
        self.approve()
        self.add("candidate", candidate_body(pr_number=40), "candidate-0")
        self.add("candidate", candidate_body(), "candidate-1")
        self.assertIsNone(self.view()["pr_number"])
        self.add("run", run_body("fail"))
        self.assertEqual(self.view()["pr_number"], 41)
        self.add("round", round_body())
        with self.refused("PR_MISMATCH"):
            self.add("candidate", candidate_body(round_id="round-1", pr_number=42), "candidate-2")

    def test_a_candidate_cannot_borrow_the_round_of_another_pull_request(self):
        self.approve()
        self.add("candidate", candidate_body(pr_number=42), "candidate-42")
        self.add("round", round_body(candidate="candidate-42", pr_number=42), "round-42")
        with self.refused("PR_MISMATCH"):
            self.add("candidate", candidate_body(round_id="round-42"), "candidate-1")
        self.add("candidate", candidate_body(), "candidate-1")
        self.add("run", run_body("fail"))
        with self.refused("PR_MISMATCH"):
            self.add("candidate", candidate_body(round_id="round-42"), "candidate-2")

    def test_a_later_double_cannot_change_the_fixed_pull_request(self):
        self.with_a_run()
        S13Recovery.contradict(self, "candidate", "candidate-1", pr_number=42)
        self.assertEqual(self.view()["pr_number"], 41)
        self.assertIn([3, 4], [item["records"] for item in self.view()["conflicts"]])
        self.assertIn([2, 4], [item["records"] for item in self.view()["conflicts"]])
        for action in records.ACTIONS:
            self.assertIn("PR_MISMATCH", self.blocked(action))
        self.assertEqual(self.blocked("develop"), ["PR_MISMATCH"])

    def test_nothing_may_use_a_candidate_with_another_pull_request(self):
        self.approve()
        self.add("candidate", candidate_body(), "candidate-1")
        self.add("candidate", candidate_body(pr_number=42), "candidate-42")
        self.add("run", run_body("pass"))
        self.assertEqual(self.view()["conflicts"], [], "it was registered before the number was fixed")
        self.assertEqual(self.view()["candidate"]["id"], "candidate-1")
        settlement = {"merge_commit": project.first, "merge_tree": project.tree(project.first),
                      "original_commit": project.first, "candidate": "candidate-42", "reason": "x",
                      "allow_terminal": False}
        for kind, body in (("run", run_body(candidate="candidate-42")), ("preview", preview_body("candidate-42")),
                           ("round", round_body(candidate="candidate-42", pr_number=42)),
                           ("settlement", settlement)):
            with self.subTest(kind=kind), self.refused("PR_MISMATCH"):
                self.add(kind, body, kind + "-42")


class S02LimitComesFromTheApproval(World):
    def test_numbers_in_the_candidate_and_the_pull_request_change_nothing(self):
        final = project.commit({"src/limits.json": '{"max_rounds": 5}\n',
                                DOCS + "notes.md": "PR: 最多返修五轮\n"}, [project.first])
        self.approve(rounds=3)
        with self.assertRaises(records.InputError):
            self.add("candidate", {**candidate_body(final), "max_rounds": 5})
        self.add("candidate", candidate_body(final))
        self.add("run", run_body("fail"))
        for number in (1, 2, 3):
            self.add("round", round_body(), f"round-{number}")
        with self.refused("LIMIT_REACHED"):
            self.add("round", round_body(), "round-4")
        self.assertEqual(self.view()["rounds"]["used"], 3)
        self.assertEqual(self.view()["rounds"]["max"], 3)


class S03SameIdentifier(World):
    def test_same_content_returns_the_original_number(self):
        first = self.approve()
        self.add("candidate", candidate_body())
        again = self.approve()
        self.assertEqual((first.seq, first.added), (1, True))
        self.assertEqual((again.seq, again.added), (1, False))
        # The same content signed again is still the same record, but it must be signed.
        self.trust(f"owner {public('owner')}", f"owner {public('keeper_next')}", f"keeper {public('keeper')}")
        value = self.submission("approval", self.approval_body())
        value["signature"] = owner_sign(value, "keeper_next")
        self.assertEqual((self.send(value).seq, self.send(value).added), (1, False))
        value["signature"] = owner_sign(value, "stranger")
        with self.refused("SIGNATURE_INVALID"):
            self.send(value)
        self.assertEqual(len(self.chain().records), 2)

    def test_different_content_is_refused(self):
        self.approve()
        with self.assertRaisesRegex(records.InputError, "approval-1"):
            self.approve(rounds=5)
        self.assertEqual(len(self.chain().records), 1)

    def test_values_python_calls_equal_are_still_different(self):
        self.approve()
        self.add("candidate", candidate_body())
        self.add("run", run_body(results=[result(True)]))
        with self.assertRaisesRegex(records.InputError, "run-1"):
            self.add("run", run_body(results=[result(1)]))
        values = self.raw()
        double = json.loads(json.dumps(values[2]))
        double["seq"], double["body"]["results"] = 4, [result(1)]
        values = self.relink(values + [double], 3)
        self.reseal(values[3])
        self.rewrite(values)
        self.assertEqual([item["records"] for item in self.view()["conflicts"]], [[3, 4]])

    def test_two_issues_keep_their_own_record(self):
        self.approve()
        other = self.submission("approval", self.approval_body(), issue=8, branch=OTHER_BRANCH)
        self.assertEqual(self.send(other).seq, 1)
        self.assertEqual([len(self.chain(issue).records) for issue in (7, 8)], [1, 1])


class RacingStore(records.GitStore):
    """Six requests compete for one reference.

    Without `locked` all six meet right before any of them asks for the lock. With it the
    request that gets the lock first holds it, before its last check, until the other
    five have reached the reference as well; then the action runs, still under the lock.
    """

    def __init__(self, store, action, *, locked):
        super().__init__(store.records, store.heads)
        self.action, self.locked, self.seen = action, locked, threading.local()
        self.together = threading.Barrier(6, action=action)
        self.arrived = threading.Semaphore(0)
        self.first = threading.Lock()
        self.held_for_all = False

    def swap(self, project, issue, new, old, approve):
        if not getattr(self.seen, "waited", False):
            self.seen.waited = True
            if self.locked:
                self.arrived.release()
            else:
                self.together.wait(60)

        def held():
            if self.locked and self.first.acquire(blocking=False):
                self.held_for_all = all(self.arrived.acquire(timeout=60) for _ in range(6))
                if self.action:
                    self.action()
            approve()

        return super().swap(project, issue, new, old, held)


class S04SixRequestsForTheLastRound(World):
    def setUp(self):
        super().setUp()
        self.with_a_run(rounds=1)

    def race(self, where, *, action=None, approval="approval-1"):
        """Six requests meet; the action runs while they are held at that place.

        "sealing" lies between reading and writing, "reference" right before the lock on
        the reference is taken, "locked" after it is taken and before the commit.
        """
        barrier = threading.Barrier(6, action=action)
        waited = threading.local()

        def sealing(data):
            if where == "sealing" and not getattr(waited, "done", False):
                waited.done = True
                barrier.wait(60)
            return self.seal(data)

        store = self.store if where == "sealing" else RacingStore(self.store, action, locked=where == "locked")
        outcomes = [None] * 6

        def request(number):
            value = self.submission("round", round_body(reason=f"请求 {number}", approval=approval),
                                    f"{approval}-round-{number}")
            try:
                self.send(value, store=store, seal=sealing)
                outcomes[number] = "added"
            except records.Refused as error:
                outcomes[number] = ",".join(finding.code for finding in error.findings)
            except Exception as error:  # reported through the comparison below
                outcomes[number] = repr(error)

        threads = [threading.Thread(target=request, args=(number,)) for number in range(6)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(120)
        if where == "locked":
            self.assertTrue(store.held_for_all, "the lock was not held until all six were there")
        return sorted(outcomes), records.derive(self.chain()).rounds_used

    def revoke(self, approval="approval-1"):
        self.add("revocation", {"approval": approval, "actions": ["all"], "reason": "暂停"})

    def test_only_one_request_gets_the_last_round(self):
        self.assertEqual(self.race("locked"), (["LIMIT_REACHED"] * 5 + ["added"], 1))
        # A revocation may overtake just as late: everyone reads and judges again.
        self.approve("approval-2", rounds=2)
        self.assertEqual(self.race("reference", action=lambda: self.revoke("approval-2"),
                                   approval="approval-2"), (["REVOKED"] * 6, 1))
        self.assertEqual(self.chain().findings, ())

    def test_a_revocation_inserted_in_between_stops_all_six(self):
        self.assertEqual(self.race("sealing", action=self.revoke), (["REVOKED"] * 6, 0))

    def test_a_permission_that_expires_in_between_stops_all_six(self):
        before = self.store.load(PROJECT, ISSUE).tip

        def expire():
            self.clock.now = "2027-01-31T00:00:00Z"

        for where in ("sealing", "reference", "locked"):
            self.clock.now = START
            with self.subTest(where):
                self.assertEqual(self.race(where, action=expire), (["EXPIRED"] * 6, 0))
                self.assertEqual(self.store.load(PROJECT, ISSUE).tip, before)


class S04LastCheckBeforeWriting(World):
    """Four places between the first judgement and the moment the reference moves."""

    PLACES = ("before sealing", "after the commit is written", "while the contract is read again",
              "while the reference is locked")

    def happening(self, place, happen):
        """Store, seal and checkout that let something happen once at one place."""
        pending = [happen]

        def fire():
            if pending:
                pending.pop()()

        class Store(records.GitStore):
            def write(self, *arguments):
                commit = super().write(*arguments)
                fire()
                return commit

        class Locked(records.GitStore):
            def swap(self, project, issue, new, old, approve):
                def held():
                    fire()
                    approve()
                return super().swap(project, issue, new, old, held)

        class Checkout(cli.AcceptanceCheckout):
            reads = 0

            def contract(self, commit):
                self.reads += 1
                if self.reads == 2:
                    fire()
                return super().contract(commit)

        def seal(data):
            fire()
            return self.seal(data)

        options = {}
        if place == self.PLACES[0]:
            options["seal"] = seal
        elif place == self.PLACES[1]:
            options["store"] = Store(self.store.records, self.store.heads)
        elif place == self.PLACES[3]:
            options["store"] = Locked(self.store.records, self.store.heads)
        else:
            options["checkout"] = Checkout(project.path, ISSUE, MAIN_REF, registry)
        return options

    def request(self, place, happen):
        value = self.submission("intent", {"action": "develop", "description": "推送"}, writer="developer")
        self.send(value, **self.happening(place, happen))

    def test_a_permission_that_expires(self):
        self.approve()
        for place in self.PLACES:
            self.clock.now = START
            with self.subTest(place), self.refused("EXPIRED"):
                self.request(place, lambda: setattr(self.clock, "now", "2027-01-31T00:00:00Z"))

    def test_a_contract_that_changes(self):
        self.approve()
        changed = project.commit({DOCS + "spec-sample-ticket-261224.md": SPEC + "\n改了\n"}, [project.first])
        branch = "refs/heads/" + BRANCH
        self.addCleanup(project.git, "update-ref", branch, project.first)
        for place in self.PLACES:
            project.git("update-ref", branch, project.first)
            with self.subTest(place), self.refused("CONTRACT_CHANGED"):
                self.request(place, lambda: project.git("update-ref", branch, changed))

    def test_a_refusal_under_the_lock_leaves_no_trace(self):
        self.approve()
        tip = self.store.load(PROJECT, ISSUE).tip
        new = self.bare("commit-tree", tip + "^{tree}", "-p", tip, "-m", "new")

        def refuse():
            self.assertTrue((self.root / f"records.git/refs/heads/{PROJECT}/{ISSUE}.lock").exists())
            raise records.Refused([records.Finding("EXPIRED", "x")])

        with self.assertRaises(records.Refused):
            self.store.swap(PROJECT, ISSUE, new, tip, refuse)
        self.assertEqual(self.store.tip(PROJECT, ISSUE), tip)
        self.assertEqual(list((self.root / "records.git").rglob("*.lock")), [])
        self.assertFalse(self.store.swap(PROJECT, ISSUE, new, new, lambda: None), "the old value is another one")
        self.assertTrue(self.store.swap(PROJECT, ISSUE, new, tip, lambda: None))


class S05SealBroken(World):
    def setUp(self):
        super().setUp()
        self.with_a_run()
        self.add("round", round_body())
        self.values = self.raw()

    def test_a_changed_middle_record(self):
        self.values[1]["body"]["pr_number"] = 99
        self.rewrite(self.values)
        self.only_finding(self.chain(), "SIGNATURE_INVALID", 2)

    def test_a_changed_middle_record_with_every_digest_recomputed(self):
        self.values[1]["body"]["pr_number"] = 99
        self.rewrite(self.relink(self.values, 2))
        self.only_finding(self.chain(), "SIGNATURE_INVALID", 2)

    def test_a_changed_last_record(self):
        self.values[3]["body"]["reason"] = "改过的事由"
        self.rewrite(self.values)
        self.only_finding(self.chain(), "SIGNATURE_INVALID", 4)

    def test_a_record_sealed_with_another_key(self):
        self.values[2]["body"]["verdict"] = "pass"
        self.reseal(self.values[2], "stranger")
        self.rewrite(self.values[:3])
        self.only_finding(self.chain(), "SIGNATURE_INVALID", 3)

    def test_a_signature_in_place_of_the_seal(self):
        for key in ("keeper", "owner"):
            with self.subTest(key=key):
                values = json.loads(json.dumps(self.values))
                content = {name: values[3][name] for name in values[3] if name != "seal"}
                values[3]["seal"] = records.ssh_signer(keys[key], records.OWNER_NAMESPACE)(
                    records.canonical(content))
                self.rewrite(values)
                self.only_finding(self.chain(), "SIGNATURE_INVALID", 4)


class S06ChainBroken(World):
    def setUp(self):
        super().setUp()
        self.with_a_run()

    def test_a_gap_in_the_numbers_alone(self):
        values = self.raw()
        values[2]["seq"] = 4
        self.reseal(values[2])
        self.rewrite(values, head=False)
        self.save_head(3, hashlib.sha256(records.canonical(values[2])).hexdigest())
        self.only_finding(self.chain(), "RECORD_BROKEN", 3)

    def test_a_wrong_previous_digest_alone(self):
        values = self.raw()
        values[2]["prev"] = "0" * 64
        self.reseal(values[2])
        self.rewrite(values)
        self.only_finding(self.chain(), "RECORD_BROKEN", 3)

    def test_a_merge_commit(self):
        self.merge_tip()
        self.only_finding(self.chain(), "RECORD_BROKEN", 3)
        for action in records.ACTIONS:
            self.assertEqual(self.blocked(action), ["RECORD_BROKEN"])

    def test_a_commit_that_does_more_than_add_one_record(self):
        reference = f"refs/heads/{PROJECT}/{ISSUE}"
        empty = self.bare("commit-tree", reference + "^{tree}", "-p", reference, "-m", "empty")
        self.bare("update-ref", reference, empty)
        self.only_finding(self.chain(), "RECORD_BROKEN", 4)

    def test_a_tree_that_names_a_file_twice(self):
        reference = f"refs/heads/{PROJECT}/{ISSUE}"
        tree = subprocess.run(("git", "-C", str(self.root / "records.git"), "cat-file", "tree", reference + "^{tree}"),
                              check=True, capture_output=True).stdout
        double = self.bare("hash-object", "-t", "tree", "-w", "--stdin", "--literally", data=tree + tree[-39:])
        self.bare("update-ref", reference, self.bare("commit-tree", double, "-p", reference + "^", "-m", "double"))
        self.only_finding(self.chain(), "RECORD_BROKEN", 3)

    def test_bytes_that_are_not_canonical(self):
        values = self.raw()
        self.rewrite(values[:2] + [records.canonical(values[2]).replace(b'{"at"', b'{ "at"')], head=False)
        self.only_finding(self.chain(), "RECORD_BROKEN", 3)


class S07LatestPosition(World):
    def setUp(self):
        super().setUp()
        self.with_a_run()

    def assert_unconfirmed(self):
        chain = self.chain()
        self.assertEqual([finding.code for finding in chain.findings], ["TAIL_UNCONFIRMED"])
        for action in records.ACTIONS:
            self.assertEqual(self.blocked(action), ["TAIL_UNCONFIRMED"])

    def test_the_last_revocation_is_cut_off(self):
        tip = self.store.load(PROJECT, ISSUE).tip
        self.add("revocation", {"approval": "approval-1", "actions": ["all"], "reason": "停止"})
        self.bare("update-ref", f"refs/heads/{PROJECT}/{ISSUE}", tip)
        self.assert_unconfirmed()
        with self.refused("TAIL_UNCONFIRMED"):
            self.add("round", round_body())

    def test_an_old_copy_replaces_the_store(self):
        old = self.root / "old.git"
        shutil.copytree(self.root / "records.git", old)
        self.add("round", round_body())
        self.store = records.GitStore(old, self.root / "heads")
        self.assert_unconfirmed()

    def test_the_whole_chain_is_gone(self):
        self.bare("update-ref", "-d", f"refs/heads/{PROJECT}/{ISSUE}")
        self.assert_unconfirmed()

    def test_the_latest_position_cannot_be_read(self):
        for label, spoil in (("missing", self.head_file().unlink),
                             ("not a position", lambda: self.head_file().write_text("{}\n"))):
            with self.subTest(label):
                spoil()
                self.assert_unconfirmed()
                with self.refused("TAIL_UNCONFIRMED"):
                    self.add("round", round_body())

    def test_the_directory_of_the_latest_positions_cannot_be_read(self):
        """That is an unreadable store, not an Issue without records."""
        heads = self.root / "heads"

        def unreadable():
            for issue in (ISSUE, 8):  # 8 has no record at all
                with self.assertRaises(records.RecordsUnavailable):
                    self.chain(issue)
            with self.assertRaises(records.RecordsUnavailable):
                self.add("round", round_body())

        heads.rename(self.root / "aside")
        with self.subTest("it is gone"):
            unreadable()
            self.assertFalse(heads.exists(), "an append must not start a new one")
        heads.write_text("")
        with self.subTest("it is a file"):
            unreadable()
        if os.geteuid() != 0:
            heads.unlink()
            heads.mkdir(mode=0)
            self.addCleanup(heads.chmod, 0o755)
            with self.subTest("nobody may look into it"):
                unreadable()

    def test_an_interrupted_append_is_completed_by_the_next_one(self):
        saved = self.head_file().read_bytes()
        self.add("round", round_body())
        self.head_file().write_bytes(saved)
        self.assert_unconfirmed()
        self.assertEqual(self.head_file().read_bytes(), saved, "a reader must not repair")
        self.add("candidate", candidate_body(round_id="round-1"), "candidate-2")
        self.assertEqual(self.chain().findings, ())
        self.assertEqual(len(self.chain().records), 5)

    def test_a_position_that_cannot_be_saved_is_reported_as_written(self):
        class FullDisk(records.GitStore):
            def write_head(self, *arguments):
                raise OSError("no space left")

        with self.assertRaisesRegex(records.RecordsUnavailable, "第 4 条已经写入"):
            self.add("round", round_body(), store=FullDisk(self.store.records, self.store.heads))
        self.assert_unconfirmed()
        self.add("candidate", candidate_body(round_id="round-1"), "candidate-2")
        self.assertEqual(self.chain().findings, ())
        self.assertEqual([record.kind for record in self.chain().records][3:], ["round", "candidate"])

    def test_an_append_interrupted_at_the_first_record_is_completed(self):
        value = self.submission("approval", self.approval_body(), issue=8, branch=OTHER_BRANCH)
        self.send(value)
        path = self.root / "heads" / PROJECT / "8"
        path.write_bytes(records.canonical({"schema": records.HEAD_SCHEMA, "project": PROJECT, "issue": 8,
                                            "seq": 0, "sha256": None}))
        self.assertEqual([finding.code for finding in self.chain(8).findings], ["TAIL_UNCONFIRMED"])
        self.send(self.submission("approval", self.approval_body(), "approval-2", issue=8,
                                  branch=OTHER_BRANCH))
        self.assertEqual(self.chain(8).findings, ())
        self.assertEqual(len(self.chain(8).records), 2)

    def test_a_position_on_another_chain_is_never_overwritten(self):
        for seq in (2, 3, 9):
            with self.subTest(seq=seq):
                self.save_head(seq, "f" * 64)
                conflicting = self.head_file().read_bytes()
                self.assert_unconfirmed()
                with self.refused("TAIL_UNCONFIRMED"):
                    self.add("round", round_body())
                self.assertEqual(self.head_file().read_bytes(), conflicting)

    def test_a_broken_record_behind_the_position_is_not_repaired(self):
        values = self.raw()
        self.add("round", round_body())
        last = records.canonical(self.raw()[3]).replace(b'{"at"', b'{ "at"')
        self.rewrite(values + [last], head=False)
        self.save_head(3, hashlib.sha256(records.canonical(values[2])).hexdigest())
        saved = self.head_file().read_bytes()
        with self.assertRaises(records.Refused):
            self.add("candidate", candidate_body(round_id="round-1"), "candidate-2")
        self.assertEqual(self.head_file().read_bytes(), saved)


class S08OwnerSignature(World):
    def test_without_an_approval(self):
        with self.refused("NO_APPROVAL"):
            self.add("candidate", candidate_body())

    def test_a_proper_signature_is_accepted(self):
        self.assertTrue(self.approve().added)

    def test_no_signature(self):
        with self.refused("SIGNATURE_INVALID"):
            self.send(self.submission("approval", self.approval_body(), sign=False))

    def test_a_signer_who_is_not_listed(self):
        value = self.submission("approval", self.approval_body(), sign=False)
        value["signature"] = owner_sign(value, "stranger")
        with self.refused("SIGNATURE_INVALID"):
            self.send(value)

    def test_a_signature_moved_from_another_issue(self):
        # Only the Issue number differs, so nothing but the signed number can catch it.
        value = self.submission("approval", self.approval_body(), sign=False)
        value["signature"] = owner_sign({**value, "issue": 8})
        with self.refused("SIGNATURE_INVALID"):
            self.send(value)

    def test_content_changed_after_signing(self):
        other = {"project": "other-project", "branch": "change/7-other-ticket", "id": "approval-2",
                 "kind": "approval", "body": self.approval_body(rounds=9)}
        for name, changed in other.items():
            if name == "kind":
                continue
            with self.subTest(name):
                value = self.submission("approval", self.approval_body())
                value[name] = changed
                with self.refused("SIGNATURE_INVALID"):
                    self.send(value, checkout=self.checkout)
        revocation = {"approval": "approval-1", "actions": ["all"], "reason": "停止"}
        value = self.submission("revocation", revocation, "same", sign=False)
        value["signature"] = owner_sign({**value, "kind": "decision"})
        self.approve()
        with self.refused("SIGNATURE_INVALID"):
            self.send(value)

    def test_a_seal_in_place_of_the_signature(self):
        value = self.submission("approval", self.approval_body(), sign=False)
        for key in ("keeper", "owner"):
            with self.subTest(key=key):
                value["signature"] = owner_sign(value, key, records.SEAL_NAMESPACE)
                with self.refused("SIGNATURE_INVALID"):
                    self.send(value)

    def test_a_sealed_record_still_needs_the_owner(self):
        self.approve()
        values = self.raw()
        values[0]["body"]["limits"] = {"rework": {"rounds": 9}}
        self.reseal(values[0])
        self.rewrite(values)
        self.only_finding(self.chain(), "SIGNATURE_INVALID", 1)

    def test_a_sealing_key_with_a_passphrase_fails_instead_of_asking(self):
        locked = self.root / "locked"
        subprocess.run(("ssh-keygen", "-q", "-t", "ed25519", "-N", "secret", "-C", "", "-f", str(locked)), check=True)
        with self.assertRaises(records.RecordsUnavailable):
            self.send(self.submission("approval", self.approval_body()),
                      seal=records.ssh_signer(locked, records.SEAL_NAMESPACE))
        self.assertEqual(self.chain().records, ())

    def test_a_wrong_sealing_key_never_reaches_the_store(self):
        value = self.submission("approval", self.approval_body())
        with self.refused("SIGNATURE_INVALID"):
            self.send(value, seal=records.ssh_signer(keys["stranger"], records.SEAL_NAMESPACE))


class S09Revocation(World):
    def setUp(self):
        super().setUp()
        self.with_a_run("pass")
        self.add("round", round_body())

    def revoke(self, *actions):
        self.add("revocation", {"approval": "approval-1", "actions": list(actions), "reason": "暂停"})

    def test_a_whole_revocation_stops_every_action_and_keeps_the_results(self):
        self.revoke("all")
        for action in records.ACTIONS:
            self.assertEqual(self.blocked(action), ["REVOKED"])
        with self.refused("REVOKED"):
            self.add("run", run_body(), "run-2")
        self.assertEqual([(run["id"], run["verdict"]) for run in self.view()["runs"]], [("run-1", "pass")])

    def test_sending_the_old_approval_again_does_not_restore_it(self):
        self.revoke("all")
        self.approve()
        for action in records.ACTIONS:
            self.assertEqual(self.blocked(action), ["REVOKED"])

    def test_one_action_is_revoked(self):
        self.revoke("rework")
        self.assertEqual({action: self.blocked(action) for action in records.ACTIONS},
                         {"develop": [], "rework": ["REVOKED"], "verify": [], "preview": []})

    def test_a_new_approval_restores_the_work_but_not_the_rounds(self):
        self.revoke("all")
        self.approve("approval-2", rounds=1)
        self.assertEqual(self.blocked("develop"), [])
        self.assertEqual(self.blocked("rework"), ["LIMIT_REACHED"])
        self.approve("approval-3", rounds=2)
        self.assertEqual(self.blocked("rework"), [])
        self.assertEqual(self.view()["rounds"]["used"], 1)

    def test_only_the_newest_approval_counts(self):
        self.approve("approval-2", grants={"verify": {"expires_at": None}})
        self.assertEqual(self.blocked("develop"), ["NOT_GRANTED"])
        self.revoke("all")
        self.assertEqual(self.blocked("verify"), [])


class S10Refusals(World):
    def test_expired(self):
        self.approve(grants={"develop": {"expires_at": "2026-12-25T00:00:00Z"}, "verify": {"expires_at": None}})
        self.assertEqual(self.blocked("develop", now="2026-12-24T23:59:59Z"), [])
        self.assertEqual(self.blocked("develop", now="2026-12-25T00:00:00Z"), ["EXPIRED"])
        self.assertEqual(self.blocked("verify", now="2026-12-25T00:00:00Z"), [])
        self.assertEqual(self.blocked("verify", now="2027-01-31T00:00:00Z"), ["EXPIRED"])
        self.clock.now = "2026-12-25T00:00:00Z"
        with self.refused("EXPIRED"):
            self.add("candidate", candidate_body())

    def test_a_missing_upper_limit(self):
        self.with_a_run(limits={})
        with self.refused("LIMIT_UNKNOWN"):
            self.add("round", round_body())
        self.assertEqual(self.blocked("develop"), [])

    def test_a_hard_limit_whose_use_cannot_be_read(self):
        self.approve(limits={"rework": {"rounds": 3}, "verify": {"tokens": 1000}})
        self.add("candidate", candidate_body())
        with self.refused("LIMIT_UNKNOWN"):
            self.add("run", run_body())
        self.assertEqual(self.blocked("rework"), [])

    def test_the_clock_runs_backwards(self):
        self.approve()
        self.clock.now = "2026-12-24T12:55:01Z"
        self.assertEqual(self.blocked("develop"), [])
        self.clock.now = "2026-12-24T12:55:00Z"
        for action in records.ACTIONS:
            self.assertEqual(self.blocked(action), ["CLOCK_UNTRUSTED"])
        with self.refused("CLOCK_UNTRUSTED"):
            self.add("candidate", candidate_body())

    def test_the_contract_changed(self):
        self.approve()
        changes = {
            DOCS + "spec-sample-ticket-261224.md": SPEC + "\n另一条要求\n",
            DOCS + "plan-sample-ticket-261224.md": PLAN.replace("**scope**: src", "**scope**: everything"),
        }
        for name, text in changes.items():
            with self.subTest(name):
                final = project.commit({name: text}, [project.first])
                with self.refused("CONTRACT_CHANGED") as refusal:
                    self.add("candidate", candidate_body(final))
                self.assertIn("spec" if "spec" in name else "plan", refusal.findings[0].detail)
        self.assertEqual(self.blocked("develop", contract={**self.contract, "route_policy_sha256": "0" * 64}),
                         ["CONTRACT_CHANGED"])
        status = PLAN.replace("| pending |", "| done |")
        self.add("candidate", candidate_body(
            project.commit({DOCS + "plan-sample-ticket-261224.md": status}, [project.first])))

    def test_each_record_is_judged_by_the_commit_it_speaks_about(self):
        self.with_a_run()
        amended = project.commit({DOCS + "spec-sample-ticket-261224.md": SPEC + "\n改了\n"}, [project.first])
        self.approve("approval-2", spec_sha256=self.checkout.contract(amended)["spec_sha256"])
        # The old candidate still carries the old contract.
        with self.refused("CONTRACT_CHANGED"):
            self.add("run", run_body(), "run-2")
        old = {"approval": "approval-2"}
        with self.refused("CONTRACT_CHANGED"):
            self.add("round", round_body(**old))
        # Work under the new contract can start from a commit that has it.
        self.add("round", round_body(start_commit=amended, **old))
        self.add("candidate", candidate_body(amended, round_id="round-1"), "candidate-2")
        with self.refused("CONTRACT_CHANGED"):
            self.add("run", run_body(), "run-2")
        self.assertTrue(self.add("run", run_body(candidate="candidate-2"), "run-2").added)

    def test_an_action_that_was_not_granted(self):
        self.approve(grants={"develop": {"expires_at": None}})
        self.add("candidate", candidate_body())
        with self.refused("NOT_GRANTED"):
            self.add("run", run_body())
        with self.refused("NOT_GRANTED"):
            self.add("intent", {"action": "preview", "description": "启动预览"}, writer="keeper")

    def test_a_file_outside_the_granted_paths(self):
        self.approve()
        final = project.commit({"deploy/run.sh": "x\n"}, [project.first])
        with self.refused("PATH_OUTSIDE_GRANT") as refusal:
            self.add("candidate", candidate_body(final))
        self.assertIn("deploy/run.sh", refusal.findings[0].detail)

    def test_repository_settings_cannot_hide_a_path(self):
        self.approve()
        with tempfile.TemporaryDirectory() as directory:
            index = {"GIT_INDEX_FILE": directory + "/index"}
            project.git("read-tree", project.first, env=index)
            project.git("update-index", "--add", "--cacheinfo", f"160000,{project.main},vendor", env=index)
            tree = project.git("write-tree", env=index)
        final = project.commit({}, [project.first], tree=tree)
        project.git("config", "diff.ignoreSubmodules", "all")
        self.addCleanup(project.git, "config", "--unset", "diff.ignoreSubmodules")
        with self.refused("PATH_OUTSIDE_GRANT"):
            self.add("candidate", candidate_body(final))

    def test_a_repository_that_replaces_objects_is_not_read(self):
        project.git("replace", project.first, project.main)
        self.addCleanup(project.git, "replace", "-d", project.first)
        with self.assertRaisesRegex(GitError, "replace"):
            self.checkout_for()

    def test_a_claimed_base_cannot_hide_a_file(self):
        self.approve()
        hidden = project.commit({"deploy/run.sh": "x\n"}, [project.first])
        final = project.commit({"src/app.txt": "ONE\nTWO\nthree\n"}, [hidden])
        with self.refused("PATH_OUTSIDE_GRANT"):
            self.add("candidate", candidate_body(final, base=hidden))


class S11Frozen(World):
    def setUp(self):
        super().setUp()
        self.with_a_run("pass")
        self.add("round", round_body())

    def test_accept_defer_and_terminate_freeze_writing(self):
        for number, outcome in enumerate(("accept", "defer", "terminate")):
            with self.subTest(outcome):
                self.add("decision", decision_body(outcome), f"decision-{number}")
                for action in records.ACTIONS:
                    self.assertEqual(self.blocked(action), ["WRITES_FROZEN"])
                with self.refused("WRITES_FROZEN"):
                    self.add("candidate", candidate_body(round_id="round-1"), "candidate-2")
                with self.refused("WRITES_FROZEN"):
                    self.add("round", round_body(), "round-2")

    def test_a_return_allows_a_round_again(self):
        self.add("decision", decision_body("accept"), "decision-1")
        self.add("decision", decision_body("return"), "decision-2")
        self.assertTrue(self.add("round", round_body(), "round-2").added)

    def test_a_return_does_not_skip_the_authorization(self):
        self.add("decision", decision_body("return"))
        self.add("revocation", {"approval": "approval-1", "actions": ["rework"], "reason": "停止返修"})
        with self.refused("REVOKED"):
            self.add("round", round_body(), "round-2")

    def test_an_open_round_can_still_be_closed(self):
        self.add("decision", decision_body("accept"))
        close = {"event": "close", "opened": "round-1", "end_commit": project.first, "result": "停止"}
        self.assertTrue(self.add("round", close, "round-1-close").added)


class S12RoundForANewCandidate(World):
    def setUp(self):
        super().setUp()
        self.with_a_run()
        self.fixed = project.commit({"src/app.txt": "ONE\nTWO\nthree\n"}, [project.first])

    def advance_main(self):
        """Main moves on with an unrelated file; restored after the test."""
        moved = project.commit({"README.md": "main moved\n"}, [project.main])
        project.git("update-ref", MAIN_REF, moved)
        self.addCleanup(project.git, "update-ref", MAIN_REF, project.main)
        return moved

    def test_a_new_candidate_without_a_round(self):
        with self.refused("ROUND_REQUIRED"):
            self.add("candidate", candidate_body(self.fixed), "candidate-2")

    def test_a_candidate_in_an_open_round_and_a_retry_in_the_same_round(self):
        self.add("round", round_body())
        self.add("candidate", candidate_body(self.fixed, round_id="round-1"), "candidate-2")
        again = project.commit({"src/app.txt": "ONE\nTWO\nTHREE\n"}, [self.fixed])
        self.add("candidate", candidate_body(again, round_id="round-1"), "candidate-3")
        self.assertEqual(self.view()["rounds"]["used"], 1)

    def test_a_retry_is_not_stopped_by_a_used_up_limit(self):
        self.approve("approval-2", rounds=1)
        self.add("round", round_body(approval="approval-2"))
        self.assertEqual(self.blocked("rework"), ["LIMIT_REACHED"])
        self.assertTrue(self.add("candidate", candidate_body(self.fixed, round_id="round-1"), "candidate-2").added)

    def test_a_round_that_is_unknown_or_closed(self):
        with self.refused("ROUND_REQUIRED"):
            self.add("candidate", candidate_body(self.fixed, round_id="round-9"), "candidate-2")
        self.add("round", round_body())
        self.add("round", {"event": "close", "opened": "round-1", "end_commit": self.fixed, "result": "完成"},
                 "round-1-close")
        with self.refused("ROUND_REQUIRED"):
            self.add("candidate", candidate_body(self.fixed, round_id="round-1"), "candidate-2")

    def test_integrating_main_alone_needs_no_round(self):
        moved = self.advance_main()
        merged = project.merge(project.first, moved)
        self.assertTrue(self.add("candidate", candidate_body(merged, base=moved), "candidate-2").added)
        self.assertEqual(self.view()["rounds"]["used"], 0)

    def test_a_change_smuggled_into_the_integration(self):
        moved = self.advance_main()
        merged = project.merge(project.first, moved, {"src/app.txt": "ONE\nTWO\nthree\n"})
        with self.refused("ROUND_REQUIRED") as refusal:
            self.add("candidate", candidate_body(merged, base=moved), "candidate-2")
        self.assertIn("夹带", refusal.findings[0].detail)

    def test_a_merge_of_something_that_is_not_main(self):
        self.advance_main()
        fake = project.commit({"src/extra.txt": "x\n"}, [project.main])
        merged = project.merge(project.first, fake)
        with self.refused("ROUND_REQUIRED") as refusal:
            self.add("candidate", candidate_body(merged, base=fake), "candidate-2")
        self.assertIn("夹带", refusal.findings[0].detail)


class S13Recovery(World):
    def write_site(self, **extra):
        value = {"schema": records.SITE_SCHEMA, "keeper_account": "nobody",
                 "records": str(self.root / "records.git"), "heads": str(self.root / "heads"),
                 "projects": [{"project": PROJECT, "repository": ADDRESS, "evidence": "site/check-1",
                               "bundle_versions": ["1.0.0"]}],
                 **extra}
        (self.site / "site.json").write_text(json.dumps(value))

    def command(self, *arguments, cwd):
        return subprocess.run(
            (sys.executable, "-B", "-m", "aisoft_loop.cli", *arguments), cwd=str(cwd), capture_output=True,
            text=True, env={"PATH": os.environ["PATH"], "HOME": str(cwd), "PYTHONPATH": str(ROOT / "codex/runtime")})

    def read(self, cwd):
        return self.command("acceptance-read", str(ISSUE), "--repo", str(project.path),
                            "--target-ref", MAIN_REF, "--site", str(self.site), "--registry", str(registry), cwd=cwd)

    def test_a_fresh_directory_reads_the_same_content(self):
        self.write_site()
        self.with_a_run()
        self.add("round", round_body())
        seen = []
        for name in ("first", "second"):
            directory = self.root / name
            directory.mkdir()
            result = self.read(directory)
            self.assertEqual((result.returncode, result.stderr), (0, ""))
            self.assertEqual(list(directory.iterdir()), [])
            seen.append(json.loads(result.stdout))
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(seen[0]["records"], [record.data for record in self.chain().records])
        self.assertEqual(seen[0]["approval"]["id"], "approval-1")
        self.assertEqual(seen[0]["first_failure"], "run-1")
        self.assertEqual(seen[0]["rounds"], {"used": 1, "max": 3, "open": ["round-1"]})
        self.assertEqual(seen[0]["level"], "diagnostic")
        self.assertEqual(seen[0]["applicability"], "enabled")

    def test_the_first_failure_survives_later_runs_and_approvals(self):
        self.with_a_run("fail")
        self.approve("approval-2")
        self.add("run", run_body("pass", first_failure="run-1"), "run-2")
        self.assertEqual(self.view()["first_failure"], "run-1")

    def test_an_action_without_a_result_is_reported_first(self):
        self.approve()
        self.add("candidate", candidate_body())
        self.add("intent", {"action": "verify", "description": "启动验收实例"}, "intent-1", writer="keeper")
        unfinished = self.view()["unfinished"]
        self.assertEqual([(item["seq"], item["id"]) for item in unfinished], [(3, "intent-1")])
        self.assertIn("先读回", unfinished[0]["advice"])
        self.add("run", run_body(intent="intent-1"))
        self.assertEqual(self.view()["unfinished"], [])

    def test_only_the_matching_result_of_the_same_writer_ends_an_action(self):
        self.approve()
        self.add("candidate", candidate_body())
        for action in ("verify", "preview", "rework"):
            self.add("intent", {"action": action, "description": "动作"}, action, writer="keeper")
        self.add("intent", {"action": "develop", "description": "推送"}, "develop", writer="developer")
        wrong = (("candidate", {**candidate_body(), "intent": "verify"}), ("run", run_body(intent="develop")),
                 ("run", run_body(intent="preview")), ("run", run_body(intent="rework")),
                 ("round", round_body(intent="verify")))
        for kind, body in wrong:
            with self.subTest(kind=kind, intent=body["intent"]), self.assertRaisesRegex(records.InputError, "动作"):
                self.add(kind, body, kind + "-x")
        self.assertEqual(len(self.view()["unfinished"]), 4)
        self.add("candidate", {**candidate_body(), "intent": "develop"}, "candidate-2")
        self.add("run", run_body(intent="verify"))
        self.add("round", round_body(intent="rework"))
        self.assertEqual([item["id"] for item in self.view()["unfinished"]], ["preview"])

    def test_nobody_announces_an_action_whose_result_they_cannot_write(self):
        self.approve()
        for writer, action in (("developer", "verify"), ("developer", "rework"), ("keeper", "develop")):
            with self.subTest(writer=writer), self.assertRaisesRegex(records.InputError, "动作"):
                self.add("intent", {"action": action, "description": "动作"}, writer=writer)

    def test_a_mismatched_result_in_the_chain_does_not_hide_the_action(self):
        self.approve()
        self.add("candidate", candidate_body())
        self.add("intent", {"action": "verify", "description": "启动"}, "intent-1", writer="keeper")
        values = self.raw()
        value = self.submission("candidate", {**candidate_body(), "intent": "intent-1"}, "candidate-2")
        value.update({"seq": 4, "prev": None, "at": START, "seal": None})
        values = self.relink(values + [value], 3)
        self.reseal(values[3])
        self.rewrite(values)
        self.assertEqual([item["id"] for item in self.view()["unfinished"]], ["intent-1"])
        self.assertEqual([item["records"] for item in self.view()["conflicts"]], [[3, 4]])

    def test_a_note_can_explain_an_action_that_was_revoked_halfway(self):
        self.approve()
        self.add("candidate", candidate_body())
        self.add("intent", {"action": "verify", "description": "启动"}, "intent-1", writer="keeper")
        self.add("revocation", {"approval": "approval-1", "actions": ["all"], "reason": "停止"})
        with self.refused("REVOKED"):
            self.add("run", run_body(intent="intent-1"))
        self.add("correction", {"target_kind": "intent", "target_id": "intent-1", "note": "已停，原件在 keeper/7/1"},
                 writer="keeper")
        self.assertEqual([item["id"] for item in self.view()["unfinished"]], ["intent-1"])
        self.assertEqual(self.view()["runs"], [])

    def contradict(self, kind, identifier, **changes):
        """Seal a second record with the same identifier and another content."""
        values = self.raw()
        double = json.loads(json.dumps(next(item for item in values if (item["kind"], item["id"]) == (kind, identifier))))
        double["seq"] = len(values) + 1
        double["body"].update(changes)
        if double["writer"] == "owner":
            double["signature"] = owner_sign(double)
        values = self.relink(values + [double], len(values))
        self.rewrite(values[:-1] + [self.reseal(values[-1])])

    def test_a_contradiction_about_the_authorization_stops_its_actions(self):
        self.with_a_run()
        self.add("round", round_body())
        base = self.raw()
        everything = {action: "NO_APPROVAL" for action in records.ACTIONS}
        cases = (
            ("approval", "approval-1", {"risks": []}, everything),
            ("round", "round-1", {"reason": "另一个事由"}, {"rework": "LIMIT_UNKNOWN"}),
            ("candidate", "candidate-1", {"later_commits": [later_commit("改了")]},
             {"rework": "CONTRACT_CHANGED", "verify": "CONTRACT_CHANGED", "preview": "CONTRACT_CHANGED"}),
            ("run", "run-1", {"verdict": "pass"}, {}),
        )
        for kind, identifier, changes, stopped in cases:
            with self.subTest(kind=kind):
                self.rewrite(base)
                self.contradict(kind, identifier, **changes)
                self.assertEqual({action: self.blocked(action) for action in records.ACTIONS},
                                 {action: [stopped[action]] if action in stopped else [] for action in records.ACTIONS})
                if stopped:
                    detail = records.authorize(records.derive(self.chain()), "rework", self.contract, START)[0].detail
                    self.assertIn("第 5 条", detail)

    def test_an_older_contradicting_candidate_cannot_be_tested(self):
        self.approve()
        self.add("candidate", candidate_body())
        self.contradict("candidate", "candidate-1", later_commits=[later_commit("改了")])
        self.add("candidate", candidate_body(), "candidate-2")
        self.assertEqual(self.blocked("verify"), [])
        with self.refused("CONTRACT_CHANGED") as refusal:
            self.add("run", run_body())
        self.assertIn("第 2 条和第 3 条", refusal.findings[0].detail)
        self.assertTrue(self.add("run", run_body(candidate="candidate-2")).added)

    def test_a_contradicting_pull_request_stops_the_work(self):
        self.with_a_run()
        values = self.raw()
        value = self.submission("candidate", candidate_body(pr_number=42), "candidate-42")
        value.update({"seq": 4, "prev": None, "at": START, "seal": None})
        values = self.relink(values + [value], 3)
        self.reseal(values[3])
        self.rewrite(values)
        for action in records.ACTIONS:
            self.assertEqual(self.blocked(action), ["PR_MISMATCH"])

    def test_a_new_approval_ends_a_contradiction_about_the_old_one(self):
        self.approve()
        self.contradict("approval", "approval-1", risks=[])
        self.approve("approval-2")
        self.assertEqual(self.blocked("develop"), [])
        self.assertEqual(len(self.view()["conflicts"]), 1)

    def test_two_contradicting_records_are_named(self):
        self.with_a_run()
        values = self.raw()
        double = json.loads(json.dumps(values[2]))
        double["seq"], double["body"]["verdict"] = 4, "pass"
        values = self.relink(values + [double], 3)
        self.reseal(values[3])
        self.rewrite(values)
        self.assertEqual(self.chain().findings, ())
        self.assertEqual([item["records"] for item in self.view()["conflicts"]], [[3, 4]])

    def test_a_round_closed_twice_is_named(self):
        self.with_a_run()
        self.add("round", round_body())
        close = {"event": "close", "opened": "round-1", "end_commit": project.first, "result": "完成"}
        self.add("round", close, "close-1")
        with self.assertRaisesRegex(records.InputError, "close-1"):
            self.add("round", {**close, "result": "没有完成"}, "close-2")
        values = self.raw()
        double = json.loads(json.dumps(values[4]))
        double["seq"], double["id"], double["body"]["result"] = 6, "close-2", "没有完成"
        values = self.relink(values + [double], 5)
        self.reseal(values[5])
        self.rewrite(values)
        self.assertEqual([item["records"] for item in self.view()["conflicts"]], [[5, 6]])

    def test_a_missing_store_is_named(self):
        self.write_site()
        self.with_a_run()
        shutil.rmtree(self.root / "records.git")
        with self.assertRaisesRegex(records.RecordsUnavailable, "records.git"):
            self.chain()
        result = self.read(self.root)
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("records.git", result.stderr)

    def test_old_records_stay_valid_after_the_keys_change(self):
        self.approve()
        self.trust(f"owner {public('owner')}",
                   f'keeper valid-before="20261224140000Z" {public("keeper")}',
                   f'keeper valid-after="20261224140000Z" {public("keeper_next")}')
        self.clock.now = "2026-12-24T15:00:00Z"
        with self.refused("SIGNATURE_INVALID"):
            self.add("candidate", candidate_body())
        self.seal = records.ssh_signer(keys["keeper_next"], records.SEAL_NAMESPACE)
        self.add("candidate", candidate_body())
        self.assertEqual(self.chain().findings, ())
        self.assertEqual(len(self.chain().records), 2)

    def test_a_store_owned_by_another_account_is_opened_for_this_path_only(self):
        self.approve()
        real = records.git_environment
        self.addCleanup(setattr, records, "git_environment", real)
        records.git_environment = lambda: {**real(), "GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"}
        refused = subprocess.run(("git", "-C", str(self.root / "records.git"), "for-each-ref"),
                                 env=records.git_environment(), capture_output=True)
        self.assertNotEqual(refused.returncode, 0, "the control must be stopped by the owner check")
        self.assertEqual(len(self.chain().records), 1)
        # The very same command line is stopped at any other repository.
        other = self.root / "other.git"
        subprocess.run(("git", "init", "-q", "--bare", str(other)), check=True)
        for path, allowed in ((self.store.records, True), (other, False)):
            command = [str(path) if part == str(self.store.records) else part
                       for part in self.store.command("for-each-ref")]
            result = subprocess.run(command, env=records.git_environment(), capture_output=True)
            self.assertEqual(result.returncode == 0, allowed, path)

    def test_only_a_plain_bare_repository_is_a_store(self):
        self.approve()
        heads = self.root / "heads"
        for path in (project.path, project.path / ".git", self.root):
            with self.subTest(path=path.name), self.assertRaises(records.RecordsUnavailable):
                records.GitStore(path, heads).load(PROJECT, ISSUE)
        self.assertEqual(len(self.chain().records), 1)
        for name, value in (("core.sshCommand", "touch /tmp/x"), ("include.path", "/dev/null"),
                            ("core.bare", "false"), ("extensions.worktreeConfig", "true")):
            with self.subTest(name):
                copy = self.root / (name + ".git")
                shutil.copytree(self.root / "records.git", copy)
                subprocess.run(("git", "config", "--file", str(copy / "config"), name, value), check=True)
                with self.assertRaises(records.RecordsUnavailable):
                    records.GitStore(copy, heads).load(PROJECT, ISSUE)
        alternates = self.root / "alternates.git"
        shutil.copytree(self.root / "records.git", alternates)
        (alternates / "objects/info/alternates").write_text(str(project.path / ".git/objects") + "\n")
        with self.assertRaises(records.RecordsUnavailable):
            records.GitStore(alternates, heads).load(PROJECT, ISSUE)
        for name in ("objects", "refs"):
            with self.subTest(linked=name):
                linked = self.root / ("linked-" + name + ".git")
                shutil.copytree(self.root / "records.git", linked)
                shutil.move(str(linked / name), str(self.root / ("moved-" + name)))
                (linked / name).symlink_to(self.root / ("moved-" + name))
                with self.assertRaises(records.RecordsUnavailable):
                    records.GitStore(linked, heads).load(PROJECT, ISSUE)

    def test_a_symbolic_reference_is_neither_read_nor_followed(self):
        self.approve()
        tip = self.store.load(PROJECT, ISSUE).tip
        reference, elsewhere = f"refs/heads/{PROJECT}/{ISSUE}", "refs/heads/elsewhere"
        self.bare("update-ref", elsewhere, tip)
        self.bare("symbolic-ref", reference, elsewhere)
        with self.assertRaises(records.RecordsUnavailable):
            self.chain()
        new = self.bare("commit-tree", tip + "^{tree}", "-p", tip, "-m", "new")
        self.store.swap(PROJECT, ISSUE, new, tip, lambda: None)
        self.assertEqual(self.bare("rev-parse", elsewhere), tip)

    def test_the_append_entry_writes_and_reads_back(self):
        self.write_site()
        # The entry uses the machine clock, so this approval must not expire.
        body = self.approval_body(expires_at="2999-01-01T00:00:00Z", retain_until="2999-01-01T00:00:00Z")
        path = self.root / "submission.json"
        path.write_bytes(records.canonical(self.submission("approval", body)))
        arguments = ("acceptance-append", "--repo", str(project.path), "--target-ref", MAIN_REF,
                     "--site", str(self.site), "--registry", str(registry), "--source", "keeper", "--seal-key", str(keys["keeper"]),
                     "--submission", str(path))
        result = self.command(*arguments, cwd=self.root)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual({name: json.loads(result.stdout)[name] for name in ("seq", "added")},
                         {"seq": 1, "added": True})
        path.write_bytes(records.canonical(self.submission("artifact", {
            "artifact_sha256": SHA["artifact"], "source_commit": project.first,
            "source_tree": project.tree(project.first), "inputs": [], "builder_account": "builder"})))
        self.assertEqual(self.command(*arguments, cwd=self.root).returncode, 0)
        path.write_bytes(records.canonical(self.submission("round", round_body(approval="approval-9"))))
        result = self.command(*arguments, cwd=self.root)
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        path.write_bytes(records.canonical(self.submission("candidate", candidate_body(project.contract))))
        result = self.command(*arguments, cwd=self.root)
        self.assertEqual((result.returncode, result.stdout), (2, ""), "the channel is keeper, not developer")
        path.write_bytes(records.canonical(self.submission("revocation", {
            "approval": "approval-1", "actions": ["all"], "reason": "停止"})))
        self.assertEqual(self.command(*arguments, cwd=self.root).returncode, 0)
        path.write_bytes(records.canonical(self.submission("calibration", calibration_body())))
        result = self.command(*arguments, cwd=self.root)
        self.assertEqual((result.returncode, result.stdout), (1, ""))
        self.assertIn("REVOKED", result.stderr)


    def test_the_entries_report_a_contract_they_cannot_read(self):
        self.write_site()
        body = self.approval_body(expires_at="2999-01-01T00:00:00Z")
        self.clock.now = records.system_clock()
        self.add("approval", body)
        project.git("update-ref", "refs/heads/" + BRANCH, project.main)  # no change directory there
        self.addCleanup(project.git, "update-ref", "refs/heads/" + BRANCH, project.first)
        path = self.root / "submission.json"

        def send(value, source):
            path.write_bytes(records.canonical(value))
            return self.command(
                "acceptance-append", "--repo", str(project.path), "--target-ref", MAIN_REF, "--site", str(self.site),
                "--registry", str(registry), "--source", source, "--seal-key", str(keys["keeper"]), "--submission", str(path), cwd=self.root)

        intent = self.submission("intent", {"action": "develop", "description": "推送"}, writer="developer")
        for value, source in ((intent, "developer"), (self.submission("approval", body, "approval-2"), "keeper")):
            result = send(value, source)
            self.assertEqual((result.returncode, result.stdout), (1, ""), result.stderr)
            self.assertEqual([item["code"] for item in json.loads(result.stderr)], ["CONTRACT_CHANGED"])
        result = self.read(self.root)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        seen = json.loads(result.stdout)
        self.assertEqual({action: [item["code"] for item in found] for action, found in seen["actions"].items()},
                         {action: ["CONTRACT_CHANGED"] for action in records.ACTIONS})
        self.assertEqual(seen["applicability"], "stopped")
        # The owner can always stop the work.
        revocation = {"approval": "approval-1", "actions": ["all"], "reason": "停止"}
        self.assertEqual(send(self.submission("revocation", revocation), "keeper").returncode, 0)


class S14FormalLevel(World):
    """The internal judgement only. Real account separation is not proven here."""

    CONDITIONS = {
        "site-source": ("from_site",),
        "account-separation": ("site_owned_by_root", "store_owned_by_keeper", "reader_is_separate"),
        "sealed-chain": ("chain_verified",),
        "enabled-version": ("registered", "version_registered"),
    }

    def judge(self, **changes):
        facts = {name: True for names in self.CONDITIONS.values() for name in names}
        return records.judge_level(records.SourceFacts(**{**facts, **changes}))

    def test_all_four_conditions_make_it_formal(self):
        self.assertEqual(self.judge(), ("formal", ()))

    def missing(self, condition):
        for name in self.CONDITIONS[condition]:
            with self.subTest(name):
                self.assertEqual(self.judge(**{name: False}), ("diagnostic", (condition,)))

    def test_without_the_site_source(self):
        self.missing("site-source")

    def test_without_account_separation(self):
        self.missing("account-separation")

    def test_without_a_sealed_chain(self):
        self.missing("sealed-chain")

    def test_without_registration_and_version(self):
        self.missing("enabled-version")

    def test_an_unsealed_record_moved_into_the_store(self):
        self.approve()
        values = self.raw()
        value = self.submission("candidate", candidate_body())
        value.update({"seq": 2, "prev": None, "at": START, "seal": None})
        self.rewrite(self.relink(values + [value]))
        self.only_finding(self.chain(), "SIGNATURE_INVALID", 2)

    def test_what_was_sealed_for_a_test_stays_diagnostic_in_the_installed_store(self):
        """Nothing in a record says which configuration it was written with, so a test may not
        seal with a key that the installed list of signers takes for the keeper's."""
        S13Recovery.write_site(self)
        formal = self.root / "formal"
        formal.mkdir()
        (formal / "site.json").write_text((self.site / "site.json").read_text().replace(
            str(self.root), str(self.root / "elsewhere")))
        signers = formal / "allowed_signers"
        installed_list = f"owner {public('owner')}\nkeeper {public('keeper')}\n"
        path = self.root / "submission.json"
        path.write_bytes(records.canonical(self.submission("approval", self.approval_body(
            expires_at="2999-01-01T00:00:00Z"))))

        def append(key, *given):
            errors = io.StringIO()
            with patch.object(records, "SITE_DIRECTORY", formal), patch.object(cli, "INSTALLED_REGISTRY", registry), \
                    contextlib.redirect_stderr(errors), contextlib.redirect_stdout(io.StringIO()):
                code = cli.main([
                    "acceptance-append", "--repo", str(project.path), "--target-ref", MAIN_REF, "--source", "keeper",
                    "--site", str(self.site), *given, "--seal-key", str(keys[key]), "--submission", str(path)])
            return code, errors.getvalue()

        for given in ((), ("--registry", str(registry))):
            for label, content, word in (("the installed key", installed_list, "加封密钥"),
                                         # It could become valid between this check and the record.
                                         ("a key that is not valid yet", installed_list.replace(
                                             "keeper ", 'keeper valid-after="29990101" '), "加封密钥"),
                                         ("a key that ran out", installed_list.replace(
                                             "keeper ", 'keeper valid-before="20200101" '), "加封密钥"),
                                         ("a list that cannot be read", None, "签名人名单")):
                with self.subTest(label, given=given):
                    signers.unlink(missing_ok=True)
                    if content is not None:
                        signers.write_text(content)
                    code, error = append("keeper", *given)
                    self.assertEqual(code, 2)
                    self.assertIn(word, error)
                    self.assertEqual(self.chain().records, ())
        signers.write_text(installed_list)
        self.trust(f"owner {public('owner')}", f"keeper {public('keeper_next')}")
        self.assertEqual(append("keeper_next"), (0, ""))
        self.assertEqual(len(self.chain().records), 1)
        self.only_finding(records.read_chain(self.store, PROJECT, ISSUE, signers), "SIGNATURE_INVALID", 1)

    def test_a_test_site_is_never_formal(self):
        S13Recovery.write_site(self)
        self.approve()
        site = records.load_site(self.site)
        facts = records.observe_source(site, PROJECT, self.chain(), "1.0.0")
        self.assertFalse(facts.from_site)
        self.assertFalse(facts.site_owned_by_root)
        self.assertFalse(facts.reader_is_separate)
        self.assertTrue(facts.chain_verified and facts.registered and facts.version_registered)
        self.assertEqual(records.judge_level(facts)[0], "diagnostic")
        self.assertFalse(records.observe_source(site, PROJECT, self.chain(), "9.9.9").version_registered)


class S15Declaration(World):
    REVOKE_ALL = {"approval": "approval-1", "actions": ["all"], "reason": "停止"}

    def status(self, registration="registered", declaration=DECLARATION, chain="read"):
        contract = None if declaration == "unreadable" else {**self.contract, "declaration": declaration}
        result = records.applicability(registration, contract, self.chain() if chain == "read" else None)
        return result.status, [finding.code for finding in result.findings]

    def test_a_project_that_is_not_registered(self):
        self.approve()
        for declaration in (DECLARATION, None):
            self.assertEqual(self.status("absent", declaration), ("project-not-enabled", []))

    def test_an_unreadable_registration_stops(self):
        for declaration in (DECLARATION, None):
            self.assertEqual(self.status("unreadable", declaration), ("stopped", []))

    def test_the_same_declaration_passes(self):
        self.approve()
        self.assertEqual(self.status(), ("enabled", []))
        self.assertEqual(self.blocked("develop"), [])

    def test_a_removed_declaration_stops(self):
        self.approve()
        self.assertEqual(self.status(declaration=None), ("stopped", ["CONTRACT_CHANGED"]))
        # Revoking one action is not revoking the approval.
        self.add("revocation", {**self.REVOKE_ALL, "actions": list(records.ACTIONS)})
        self.assertEqual(self.status(declaration=None), ("stopped", ["CONTRACT_CHANGED"]))

    def test_an_unreadable_declaration_stops(self):
        self.assertEqual(self.status(declaration="unreadable"), ("stopped", ["CONTRACT_CHANGED"]))

    def test_every_record_belongs_to_the_registered_project_and_the_whole_branch(self):
        self.assertEqual(self.checkout.project, PROJECT)
        other = "change/7-other-ticket"
        with self.refused("CONTRACT_CHANGED"):
            self.add("approval", self.approval_body(), branch=other)
        stranger = self.submission("approval", self.approval_body(), sign=False)
        stranger["project"] = "other-project"
        stranger["signature"] = owner_sign(stranger)
        with self.refused("CONTRACT_CHANGED"):
            self.send(stranger)
        self.approve()
        for kind, body, options in (("candidate", candidate_body(), {}), ("revocation", self.REVOKE_ALL, {}),
                                    ("correction", {"target_kind": "approval", "target_id": "approval-1",
                                                    "note": "x"}, {"writer": "owner"})):
            with self.subTest(kind), self.refused("CONTRACT_CHANGED"):
                self.add(kind, body, branch=other, **options)

    def test_the_environment_cannot_choose_the_registration(self):
        other = self.root / "other-registry"
        shutil.copytree(registry, other, ignore=lambda directory, names: [
            name for name in names if not name.endswith(".json")])
        access = json.loads((other / "host-access-broker.json").read_text())
        access["projects"][0]["project_id"] = "chosen-by-caller"
        (other / "host-access-broker.json").write_text(json.dumps(access))
        (other / "gitea-governance.json").write_text('{"base_url": "http://elsewhere.test", "owner": "owner"}')
        startup = self.root / "startup.sh"
        startup.write_text("source() { :; }\naisoft_resolve_site_target() { AISOFT_PROJECT_ID=chosen-by-caller; }\n")
        tools = self.root / "tools"
        tools.mkdir()
        (tools / "jq").write_text("#!/bin/sh\necho broken; exit 1\n")
        (tools / "jq").chmod(0o755)
        cases = {
            "AISOFT_ACCESS_MANIFEST": str(other / "host-access-broker.json"),
            "AISOFT_GOVERNANCE_MANIFEST": str(other / "gitea-governance.json"),
            "BASH_ENV": str(startup),
            "PATH": f"{tools}:{os.environ['PATH']}",
            "BASH_FUNC_source%%": "() { AISOFT_PROJECT_ID=chosen-by-caller; }",
            "GIT_DIR": str(self.root / "nowhere"),
        }
        for name, value in cases.items():
            with self.subTest(name), patch.dict(os.environ, {name: value}):
                self.assertEqual(self.checkout_for().project, PROJECT)

    def test_without_a_named_registration_only_the_installed_one_is_read(self):
        chosen = {"AISOFT_ACCESS_MANIFEST": str(registry / "host-access-broker.json"),
                  "AISOFT_GOVERNANCE_MANIFEST": str(registry / "gitea-governance.json")}
        self.assertEqual(cli.INSTALLED_REGISTRY, Path("/usr/local/share/aisoft"))
        with patch.dict(os.environ, chosen), patch.object(cli, "INSTALLED_REGISTRY", self.root / "not-installed"):
            with self.assertRaises(ContractError):
                cli.AcceptanceCheckout(project.path, ISSUE, MAIN_REF)

    def test_a_named_registration_is_never_formal(self):
        S13Recovery.write_site(self)
        site = records.load_site(self.site)
        with patch.object(records, "SITE_DIRECTORY", self.site):
            facts = {named: records.observe_source(site, PROJECT, self.chain(), "1.0.0", overridden=named)
                     for named in (False, True)}
        self.assertTrue(facts[False].from_site)
        self.assertFalse(facts[True].from_site)
        self.assertTrue(self.checkout.registry_overridden)
        with patch.object(cli, "INSTALLED_REGISTRY", registry):
            self.assertFalse(cli.AcceptanceCheckout(project.path, ISSUE, MAIN_REF).registry_overridden)

    def test_the_entries_mark_a_named_registration(self):
        S13Recovery.write_site(self)
        with patch.object(records, "SITE_DIRECTORY", self.site), patch.object(cli, "INSTALLED_REGISTRY", registry):
            arguments = ["acceptance-read", str(ISSUE), "--repo", str(project.path), "--target-ref", MAIN_REF]
            seen = {}
            for name, extra in (("installed", []), ("named", ["--registry", str(registry)])):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    self.assertEqual(cli.main(arguments + extra), 0)
                seen[name] = json.loads(output.getvalue())["missing"]
            self.assertNotIn("site-source", seen["installed"])
            self.assertIn("site-source", seen["named"])
            # Records of the installed store are never judged by a named registration.
            path = self.root / "submission.json"
            path.write_bytes(records.canonical(self.submission("approval", self.approval_body())))
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(cli.main([
                    "acceptance-append", "--repo", str(project.path), "--target-ref", MAIN_REF, "--source", "keeper",
                    "--registry", str(registry), "--seal-key", str(keys["keeper"]), "--submission", str(path)]), 2)
            self.assertIn("测试配置", errors.getvalue())
        self.assertEqual(self.chain().records, ())

    def test_a_named_registration_never_writes_into_the_installed_store(self):
        formal = self.root / "formal"
        (formal / "site").mkdir(parents=True)
        subprocess.run(("git", "init", "-q", "--bare", str(formal / "records.git")), check=True)
        (formal / "heads" / PROJECT).mkdir(parents=True)
        S13Recovery.write_site(self, records=str(formal / "records.git"), heads=str(formal / "heads"))
        shutil.copy(self.site / "site.json", formal / "site")
        # The installed keeper has another key, so what is refused here is refused for its place.
        (formal / "site/allowed_signers").write_text(f"owner {public('owner')}\nkeeper {public('keeper_next')}\n")
        own = {"records": str(self.root / "records.git"), "heads": str(self.root / "heads")}
        installed = {"records": str(formal / "records.git"), "heads": str(formal / "heads")}
        for name, target in installed.items():
            (self.root / ("link-" + name)).symlink_to(target)
        subprocess.run(("git", "init", "-q", "--bare", str(formal / "records.git/inner.git")), check=True)
        nested = self.root / "nested-heads"
        nested.mkdir()
        (nested / PROJECT).symlink_to(formal / "heads" / PROJECT)
        linked = self.root / "linked.git"
        subprocess.run(("git", "init", "-q", "--bare", str(linked)), check=True)
        (linked / "refs/heads").rmdir()
        (linked / "refs/heads").symlink_to(formal / "records.git/refs/heads")
        cases = {
            "both the same": installed,
            "the same records": {**own, "records": installed["records"]},
            "the same heads": {**own, "heads": installed["heads"]},
            "records through a link": {**own, "records": str(self.root / "link-records")},
            "heads through a link": {**own, "heads": str(self.root / "link-heads")},
            "records inside the installed ones": {**own, "records": str(formal / "records.git/inner.git")},
            "heads inside the installed records": {**own, "heads": str(formal / "records.git/objects")},
            "heads around the installed ones": {**own, "heads": str(formal)},
            "a link inside the heads": {**own, "heads": str(nested)},
            "a link inside the records": {**own, "records": str(linked)},
        }
        capitals = formal / "RECORDS.GIT"
        if capitals.exists():  # a file system that ignores case knows the store by two names
            cases["another spelling of the same directory"] = {**own, "records": str(capitals)}
        path = self.root / "submission.json"
        path.write_bytes(records.canonical(self.submission("approval", self.approval_body(
            expires_at="2999-01-01T00:00:00Z"))))

        def append(site, given=("--site", str(self.site), "--registry", str(registry))):
            errors = io.StringIO()
            with patch.object(records, "SITE_DIRECTORY", site), patch.object(cli, "INSTALLED_REGISTRY", registry), \
                    contextlib.redirect_stderr(errors), contextlib.redirect_stdout(io.StringIO()):
                code = cli.main([
                    "acceptance-append", "--repo", str(project.path), "--target-ref", MAIN_REF, "--source", "keeper",
                    *given, "--seal-key", str(keys["keeper"]), "--submission", str(path)])
            return code, errors.getvalue()

        def contents():
            return sorted(str(item) for item in formal.rglob("*"))

        before = contents()
        for label, stores in cases.items():
            with self.subTest(label):
                S13Recovery.write_site(self, **stores)
                # Another site is a test configuration whether or not the registration is one too.
                for given in (("--site", str(self.site), "--registry", str(registry)), ("--site", str(self.site))):
                    code, error = append(formal / "site", given)
                    self.assertEqual(code, 2, given)
                    self.assertIn("测试配置", error)
                    self.assertEqual(contents(), before)
        S13Recovery.write_site(self)
        installed_configuration = (formal / "site/site.json").read_text()
        for label, spoil in (("broken", lambda: (formal / "site/site.json").write_text("{")),
                             ("missing", (formal / "site/site.json").unlink)):
            with self.subTest(installed_configuration=label):
                spoil()
                self.assertEqual(append(formal / "site")[0], 2)
        self.assertEqual(self.chain().records, ())
        # Separate stores are fine, and so is a host that has no installed site at all.
        (formal / "site/site.json").write_text(installed_configuration)
        self.assertEqual(append(formal / "site"), (0, ""))
        self.assertEqual(len(self.chain().records), 1)
        self.assertEqual(append(self.root / "no-site"), (0, ""))
        # The installed configuration itself is what the store is for.
        shutil.copy(self.signers, formal / "site")
        self.assertEqual(append(formal / "site", ()), (0, ""))
        self.assertNotEqual(contents(), before)

    def test_a_file_in_the_worktree_cannot_rename_a_registered_project(self):
        declaration = project.path / ".aisoft/project.json"
        declaration.parent.mkdir()
        self.addCleanup(declaration.parent.rmdir)
        self.addCleanup(declaration.unlink)
        for text in (json.dumps({"repository": "owner/sample"}), json.dumps({"repository": "owner/else"}), "broken"):
            with self.subTest(text):
                declaration.write_text(text)
                self.assertEqual(self.checkout_for().project, PROJECT)

    def test_a_changed_branch_in_the_repository_cannot_stop_a_revocation(self):
        self.approve()
        name = DOCS + "summary-sample-ticket-261224.md"
        changed = project.commit({name: SUMMARY.replace(BRANCH, "change/7-other-ticket")}, [project.first])
        project.git("update-ref", "refs/heads/" + BRANCH, changed)
        self.addCleanup(project.git, "update-ref", "refs/heads/" + BRANCH, project.first)
        with self.refused("CONTRACT_CHANGED"):
            self.add("intent", {"action": "develop", "description": "推送"}, writer="developer")
        self.assertTrue(self.add("revocation", self.REVOKE_ALL).added)

    def test_an_approval_is_held_against_the_current_commit_and_an_exception_against_its_own(self):
        self.with_a_run()  # the candidate's own commit stays readable throughout
        exception = {"criteria_sha256": SHA["criteria"], "final_commit": project.first, "scenario": "s1",
                     "case": "c1", "assertions": ["a1"], "reason": "x", "expires_at": "2027-01-01T00:00:00Z"}
        for commit in (project.main, "0" * 40):
            with self.subTest(exception=commit), self.refused("CONTRACT_CHANGED"):
                self.add("exception", {**exception, "final_commit": commit})
        project.git("update-ref", "refs/heads/" + BRANCH, project.main)
        self.addCleanup(project.git, "update-ref", "refs/heads/" + BRANCH, project.first)
        with self.refused("CONTRACT_CHANGED"):
            self.approve("approval-2")
        self.assertTrue(self.add("exception", exception).added)
        project.git("update-ref", "refs/heads/" + BRANCH, project.first)
        self.assertTrue(self.approve("approval-2").added)

    def test_a_repository_that_is_not_registered_has_no_identity(self):
        project.git("remote", "set-url", "origin", "http://gitea.test/owner/unknown.git")
        self.addCleanup(project.git, "remote", "set-url", "origin", "http://gitea.test/owner/sample.git")
        with self.assertRaises(ContractError):
            self.checkout_for()

    def test_another_repository_with_the_same_name_is_not_written_for(self):
        """The store is chosen by the name of the project, so the address has to agree."""
        S13Recovery.write_site(self, projects=[{
            "project": PROJECT, "repository": "http://gitea.test/else/sample", "evidence": "x",
            "bundle_versions": ["1.0.0"]}])
        path = self.root / "submission.json"
        path.write_bytes(records.canonical(self.submission("approval", self.approval_body(
            expires_at="2999-01-01T00:00:00Z"))))
        common = ["--repo", str(project.path), "--target-ref", MAIN_REF, "--site", str(self.site),
                  "--registry", str(registry)]
        for arguments in (["acceptance-append", *common, "--source", "keeper", "--seal-key", str(keys["keeper"]),
                           "--submission", str(path)], ["acceptance-read", str(ISSUE), *common]):
            with self.subTest(arguments[0]), contextlib.redirect_stderr(io.StringIO()) as errors, \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(arguments), 2)
                self.assertIn("地址", errors.getvalue())
        self.assertEqual(self.chain().records, ())

    def test_the_same_owner_and_name_on_another_host_is_not_a_project_of_its_own(self):
        """A host can have several names and ports, so this may be the registered repository."""
        site = lambda *projects: SimpleNamespace(projects=dict(projects))
        known = ("receiving", {"repository": "http://gitea.test:3000/owner/sample"})
        for address in ("http://10.0.0.5:3000/owner/sample", "http://gitea.test:3001/owner/sample",
                        "https://gitea.test/owner/sample", "http://gitea.test/git/owner/sample"):
            with self.subTest(address), self.assertRaisesRegex(records.InputError, "是不是同一个仓库"):
                records.registration(site(known), PROJECT, address)
        for address in ("http://10.0.0.5:3000/else/sample", "http://10.0.0.5:3000/owner/other"):
            with self.subTest(address):
                self.assertEqual(records.registration(site(known), PROJECT, address), "absent")
        # Both are registered: then each is what the site says it is.
        both = site(known, (PROJECT, {"repository": ADDRESS}))
        self.assertEqual(records.registration(both, PROJECT, ADDRESS), "registered")

    def test_one_spelling_for_every_address_of_a_repository(self):
        for url, address in {
                "http://gitea.test/owner/sample": ADDRESS, "http://gitea.test/owner/sample.git/": ADDRESS,
                "HTTP://Gitea.Test.:080/Owner/SAMPLE.git": ADDRESS, "https://gitea.test:443/o/r": "https://gitea.test/o/r",
                "http://gitea.test:3000/o/r": "http://gitea.test:3000/o/r", "https://gitea.test/o/r": "https://gitea.test/o/r",
                }.items():
            with self.subTest(url):
                self.assertEqual(records.repository_address(url), address)
        for url in ("git@gitea.test:owner/sample.git", "ssh://gitea.test/owner/sample", "/srv/sample.git", "",
                    "http://reader:hunter2@gitea.test/owner/sample", "http://gitea.test/owner/%73ample",
                    "http://gitea.test//owner/sample", "http://gitea.test/else/../owner/sample", "http://gitea.test"):
            with self.subTest(url), self.assertRaises(records.InputError) as seen:
                records.repository_address(url)
            self.assertNotIn("hunter2", str(seen.exception))

    def test_the_main_line_belongs_to_the_same_repository(self):
        project.git("remote", "add", "elsewhere", "http://gitea.test/else/sample.git")
        self.addCleanup(project.git, "remote", "remove", "elsewhere")
        project.git("update-ref", "refs/remotes/elsewhere/main", project.main)
        with self.assertRaisesRegex(ContractError, "another repository"):
            cli.AcceptanceCheckout(project.path, ISSUE, "refs/remotes/elsewhere/main", registry)

    def test_work_without_the_declaration_is_stopped(self):
        self.approve()
        self.assertEqual(self.blocked("develop", contract={**self.contract, "declaration": None}),
                         ["CONTRACT_CHANGED"])

    def test_another_criteria_path_stops(self):
        self.approve()
        moved = {**DECLARATION, "criteria": "acceptance/other.json"}
        self.assertEqual(self.blocked("develop", contract={**self.contract, "declaration": moved}),
                         ["CONTRACT_CHANGED"])

    def test_another_project_branch_or_target_stops(self):
        self.approve()
        for name, value in (("project", "other-project"), ("branch", "change/7-other-ticket"),
                            ("target_branch", "release")):
            with self.subTest(name):
                self.assertEqual(self.blocked("develop", contract={**self.contract, name: value}),
                                 ["CONTRACT_CHANGED"])

    def test_an_unreadable_store_stops(self):
        for declaration in (DECLARATION, None):
            self.assertEqual(self.status(declaration=declaration, chain="unreadable"), ("stopped", []))

    def test_a_store_that_cannot_be_trusted_stops(self):
        self.approve()
        self.add("revocation", self.REVOKE_ALL)
        self.merge_tip()
        self.assertEqual(self.status(declaration=None), ("stopped", ["RECORD_BROKEN"]))

    def test_neither_declared_nor_approved_stays_as_before(self):
        self.assertEqual(self.status(declaration=None), ("not-declared", []))

    def test_a_whole_revocation_and_a_removed_declaration_stay_as_before(self):
        self.approve()
        self.add("revocation", self.REVOKE_ALL)
        self.assertEqual(self.status(declaration=None), ("not-declared", []))

    def test_the_site_configuration_is_read_strictly(self):
        self.assertIsNone(records.load_site(self.root / "nowhere"))
        self.assertEqual(records.registration(None, PROJECT, ADDRESS), "absent")
        with self.assertRaises(records.RecordsUnavailable):
            records.load_site(self.site)  # the directory exists, site.json does not
        S13Recovery.write_site(self)
        site = records.load_site(self.site)
        self.assertEqual(records.registration(site, PROJECT, ADDRESS), "registered")
        self.assertEqual(records.registration(site, "other-project", "http://gitea.test/owner/other"), "absent")
        for project_id, address in ((PROJECT, "http://gitea.test/else/sample"), (PROJECT, "http://else.test/owner/sample"),
                                    ("other-project", ADDRESS)):
            with self.subTest(project_id, address=address), self.assertRaisesRegex(records.InputError, "地址"):
                records.registration(site, project_id, address)
        # Spelled differently it is still the same name or the same place, and never "not registered".
        for project_id, address in (("Sample-Project", "http://gitea.test/else/sample"),
                                    ("Sample-Project", ADDRESS), ("other-project", "HTTP://GITEA.test:80/Owner/Sample.git")):
            with self.subTest(project_id, address=address), self.assertRaisesRegex(records.InputError, "地址"):
                records.registration(site, project_id, records.repository_address(address))
        entry = {"project": PROJECT, "repository": ADDRESS, "evidence": "site/check-1", "bundle_versions": ["1.0.0"]}
        for spelling in (ADDRESS + ".git", ADDRESS + "/", "http://Gitea.TEST:80/Owner/Sample.GIT"):
            S13Recovery.write_site(self, projects=[{**entry, "repository": spelling}])
            self.assertEqual(records.load_site(self.site).projects[PROJECT]["repository"], ADDRESS)
        for label, extra in (("extra key", {"note": "x"}), ("relative path", {"records": "records.git"}),
                             ("listed twice", {"projects": [entry, entry]}),
                             ("one address for two projects", {"projects": [entry, {
                                 **entry, "project": "other", "repository": ADDRESS + ".git"}]}),
                             ("one name in two spellings", {"projects": [entry, {
                                 **entry, "project": PROJECT.upper(), "repository": "http://gitea.test/owner/other"}]}),
                             ("no address", {"projects": [{key: entry[key] for key in entry if key != "repository"}]}),
                             ("an address with a password", {"projects": [{
                                 **entry, "repository": "http://reader:secret@gitea.test/owner/sample"}]}),
                             ("only owner and name", {"projects": [{**entry, "repository": "owner/sample"}]}),
                             ("no version", {"projects": [{**entry, "bundle_versions": []}]})):
            with self.subTest(label):
                S13Recovery.write_site(self, **extra)
                with self.assertRaises(records.RecordsUnavailable):
                    records.load_site(self.site)

    def test_a_malformed_declaration_fails_the_preflight(self):
        # The full list is in test_contract; here only the three shapes named by the sample.
        for declaration in ("acceptance:", "acceptance: independent",
                            "acceptance:\n  mode: independent\n  criteria: acceptance/criteria.json\n  rounds: 5"):
            with self.subTest(declaration=declaration), tempfile.TemporaryDirectory() as directory:
                repo = Path(directory).resolve()
                (repo / DOCS).mkdir(parents=True)
                (repo / "acceptance").mkdir()
                (repo / "acceptance/criteria.json").write_text("{}\n")
                summary = SUMMARY.split("documents:")[0] + (
                    "required_docs:\n  - summary\n  - spec\ncreated: 2026-12-24\ndocuments:\n"
                    "  summary: summary-sample-ticket-261224.md\n  spec: spec-sample-ticket-261224.md\n")
                (repo / DOCS / "spec-sample-ticket-261224.md").write_text(
                    "---\nissue: 7\ncreated: 2026-12-24\n---\n")
                path = repo / DOCS / "summary-sample-ticket-261224.md"
                path.write_text(summary + "---\n")
                resolve_required_documents(repo, ISSUE)
                path.write_text(summary + declaration + "\n---\n")
                with self.assertRaisesRegex(ContractError, "acceptance"):
                    resolve_required_documents(repo, ISSUE)


class S16CanonicalBytes(World):
    VECTORS = (
        (r'{"a":"收货 \"20\"\\\n\t\u0001","n":[1,true,-5],"z":null}', 59,
         "c1430dbf412a402edff8af667d944dedf2b70087445f0b240ea00e6982d7780e"),
        ('{"max":9007199254740991,"min":-9007199254740991}', 49,
         "a3326da8c3507c0a7d1b6be26601d6dcf8b98a4d32452aed4620ff17ced4fd23"),
        (r'{"s":"\b\f\n\r\t\u001f/é"}', 28,
         "1493ab9ccdbd3ae77eca7bf82124404cd124e62e92f01f213ffbbe1b1217d528"),
        ('{"body":{},"branch":"change/7-example","id":"a1","issue":7,"kind":"approval",'
         '"project":"example","schema":"aisoft-acceptance-record/v1"}', 137,
         "cfe0d394a6ab36ce4077297794d46a8b9c9613025275d40cd1bef8f2888b51d5"),
    )
    REFUSED = (
        '{"a":1,"a":1}\n', '{"a":1.0}\n', '{"a":9007199254740992}\n', '{"b":1,"a":1}\n', '{"a":"\\u6536"}\n',
        '{"a": 1}\n', '{"a":1}', '{"A":1}\n', '{"a":"\\u000a"}\n', '{"a":"\\u001F"}\n', '{"a":"\\/"}\n',
        '{"a":"e\u0301"}\n', '{"a":1e3}\n', '{"a":NaN}\n', '{"a":-0}\n', '{"a":"\\ud800"}\n', '{"a":1}\n\n',
        '\ufeff{"a":1}\n', '[' * 100000 + ']' * 100000 + '\n',
    )

    def test_the_vectors_of_the_convention(self):
        text = CONVENTION.read_text(encoding="utf-8")
        for line, size, digest in self.VECTORS:
            with self.subTest(line=line):
                data = (line + "\n").encode()
                self.assertEqual((len(data), hashlib.sha256(data).hexdigest()), (size, digest))
                self.assertEqual(records.canonical(records.parse(data)), data)
                self.assertIn(line + "\n", text)
                self.assertIn(digest, text)

    def test_every_other_spelling_is_refused(self):
        for line in self.REFUSED:
            with self.subTest(line=line[:40]):
                with self.assertRaises(records.InputError):
                    records.parse(line.encode())
        with self.assertRaises(records.InputError):
            records.parse(b'{"a":"\xff"}\n')

    def test_values_that_have_no_canonical_form(self):
        for value in (1.5, {"A": 1}, {1: 2}, "e\u0301", 2 ** 53, {"a": (1, 2)}, "\ud800"):
            with self.subTest(value=repr(value)), self.assertRaises(records.InputError):
                records.canonical(value)

    def test_a_submission_must_already_be_canonical(self):
        data = records.canonical(self.submission("approval", self.approval_body()))
        spellings = (data.replace(b'{"body"', b'{ "body"'), data[:-1], data.replace(b'"issue":7', b'"issue":7.0'),
                     data.replace(b'"issue":7', b'"issue":7,"issue":7'))
        for spelling in spellings:
            with self.subTest(spelling=spelling[:20]), self.assertRaises(records.InputError):
                self.send(spelling)
        self.assertEqual(self.chain().records, ())
        self.assertTrue(self.send(data).added)

    def test_a_correction_carries_a_note_and_nothing_else(self):
        self.with_a_run()
        body = {"target_kind": "run", "target_id": "run-1", "note": "说明"}
        for extra in ({"rounds": 5}, {"verdict": "pass"}, {"first_failure": None}):
            with self.subTest(extra=extra), self.assertRaises(records.InputError):
                self.add("correction", {**body, **extra}, writer="keeper")
        with self.assertRaisesRegex(records.InputError, "写入方"):
            self.add("correction", body, writer="developer")
        self.add("correction", body, writer="keeper")
        self.assertEqual((self.view()["rounds"]["used"], self.view()["first_failure"]), (0, "run-1"))

    def turned_away(self, kind, body, word, **options):
        before = len(self.chain().records)
        with self.assertRaisesRegex(records.InputError, word):
            self.add(kind, body, kind + "-x", **options)
        self.assertEqual(len(self.chain().records), before)

    def test_an_assumption_has_one_value(self):
        self.with_a_run()
        off, on = ({"name": "unit_conversion", "value": value} for value in ("off", "on"))
        run = run_body()
        run["instance"]["assumptions"] = [off, on]
        self.turned_away("run", run, "unit_conversion")
        self.turned_away("calibration", {**calibration_body(), "assumptions": [on, off]}, "unit_conversion")
        self.add("calibration", {**calibration_body(), "assumptions": [off, off, {"name": "other", "value": 1}]})

    def test_times_that_cannot_be_true(self):
        """What the record itself shows is turned away; the rest is judged when it is read."""
        self.with_a_run()
        early, late = "2026-12-24T12:59:00Z", "2026-12-24T13:01:00Z"

        def started(body, at):
            for part in (body["instance"]["launch"], body["instance"]["process"]):
                part["started_at"] = at
            return body

        self.turned_away("run", run_body(finished_at=late), "时间")
        self.turned_away("run", run_body(finished_at=early), "时间")
        self.turned_away("run", started(run_body(), late), "时间")
        self.turned_away("run", started(run_body(started_at=early), START), "时间")
        self.turned_away("preview", started(preview_body("candidate-1"), late), "时间")
        self.turned_away("preview", {**preview_body("candidate-1"), "expires_at": START}, "时间")
        self.clock.now = early  # within the tolerance of the clock, but before the run was recorded
        self.turned_away("decision", decision_body("accept"), "时间")
        self.clock.now = START
        self.add("preview", preview_body("candidate-1"))
        self.assertTrue(self.add("decision", decision_body("accept")).added)

    SECRET = "hunter2"
    LOCATIONS = (
        "https://reader:hunter2@files.test/run.json", "https://hunter2@files.test/run.json",
        "files.test/run.json?token=hunter2", "https://files.test/run.json?hunter2", "https://files.test/run.json#hunter2",
        "reader:hunter2@files.test:/run.json", "//hunter2@files.test/run.json", "HTTPS://hunter2@files.test")

    def located(self, location):
        """One body of every kind that says where something is kept, with that place in it."""
        place = {**original("x"), "location": location}
        pushed = {"call": "push-1", "original": place}
        candidate, run, preview = candidate_body(), run_body(), preview_body("candidate-1")
        yield "candidate", {**candidate, "first_push_evidence": {"round": 1, "original": place}}
        yield "candidate", {**candidate, "push_receipts": {"first": [pushed], "backfill": [push("push-2")]}}
        yield "candidate", {**candidate, "later_commits": [{**later_commit("x"), "receipt": pushed}]}
        yield "candidate", {**candidate, "pr_url": location}
        yield "calibration", {**calibration_body(), "evidence": place}
        yield "run", {**run, "results": [{**result(1), "original": place}]}
        yield "run", {**run, "instance": {**run["instance"], "launch": {**run["instance"]["launch"], "original": place}}}
        yield "preview", {**preview, "reset_basis": {"method": "x", "original": place}}

    def test_a_place_that_carries_access_is_turned_away(self):
        for location in self.LOCATIONS:
            for number, (kind, body) in enumerate(self.located(location)):
                with self.subTest(location, kind=kind, number=number), \
                        self.assertRaisesRegex(records.InputError, "用户名、密码") as seen:
                    value = self.submission(kind, body)
                    records.read_submission(records.canonical(value), value["writer"])
                self.assertNotIn(self.SECRET, str(seen.exception))
        self.with_a_run()
        self.turned_away("calibration", dict(self.located(self.LOCATIONS[2]))["calibration"], "用户名、密码")

    def test_an_old_record_with_such_a_place_is_shown_without_it(self):
        """It was sealed before the rule, so it stays readable; only the output leaves the part out."""
        self.with_a_run()
        values = self.raw()
        for number, location in enumerate(self.LOCATIONS):
            kind, body = list(self.located(location))[number]
            values.append({**self.submission(kind, body, f"old-{number}"), "seq": len(values) + 1, "prev": None,
                           "at": START, "seal": None})
            self.reseal(self.relink(values)[-1])
        self.rewrite(values)
        self.assertEqual(self.chain().findings, ())
        self.assertIn(self.SECRET, json.dumps(self.raw()))
        view = self.view()
        self.assertNotIn(self.SECRET, json.dumps(view))
        self.assertEqual([item["id"] for item in view["records"][3:]], [f"old-{number}" for number in range(8)])
        self.assertEqual(view["records"][3]["body"]["first_push_evidence"]["original"]["location"],
                         "https://files.test/run.json")
        self.assertEqual(view["records"][5]["body"]["later_commits"][0]["receipt"]["original"]["location"],
                         "files.test/run.json")

    # A backslash ends the host for one reader and belongs to the user name for another.
    BACKSLASHES = (
        "https://DOMAIN\\reader:hunter2@files.test/run.json", "https:\\\\hunter2@files.test/run.json",
        "https:/\\hunter2@files.test/run.json", "DOMAIN\\reader:hunter2@files.test:/run.json", "hunter2\\run.json")

    def test_a_place_that_can_be_read_in_two_ways_is_turned_away(self):
        for location in (*self.BACKSLASHES, "https://files.test/\thunter2", "https:/\n/hunter2@files.test/x",
                         "https://files.test/\x7fhunter2"):
            for number, (kind, body) in enumerate(self.located(location)):
                with self.subTest(location, kind=kind, number=number):
                    value = self.submission(kind, body)
                    with self.assertRaises(records.InputError) as seen:
                        records.read_submission(records.canonical(value), value["writer"])
                    self.assertNotIn(self.SECRET, str(seen.exception))

    def test_an_old_record_with_a_backslash_in_a_place_shows_nothing_of_it(self):
        self.with_a_run()
        values = self.raw()
        for number, location in enumerate(self.BACKSLASHES):
            kind, body = list(self.located(location))[3 if number == 1 else 4]
            values.append({**self.submission(kind, body, f"old-{number}"), "seq": len(values) + 1, "prev": None,
                           "at": START, "seal": None})
            self.reseal(self.relink(values)[-1])
        self.rewrite(values)
        self.assertEqual(self.chain().findings, ())
        view = self.view()
        for part in (self.SECRET, "DOMAIN", "files.test"):
            self.assertNotIn(part, json.dumps(view["records"][3:]))
        self.assertIn("不能显示", view["records"][3]["body"]["evidence"]["location"])
        self.assertIn("不能显示", view["records"][4]["body"]["pr_url"])

    def test_an_ordinary_place_stays_as_it_is(self):
        self.with_a_run()
        for location in ("keeper/7/run.json", "https://files.test/a@b/run.json", "/srv/records/run.json",
                         "Verification 的执行结果"):
            with self.subTest(location):
                identifier = f"calibration-{len(self.chain().records)}"
                self.add("calibration", {**calibration_body(), "evidence": {**original("x"), "location": location}},
                         identifier)
                self.assertEqual(self.view()["records"][-1]["body"]["evidence"]["location"], location)

    def test_a_developer_cannot_write_for_the_owner_or_the_keeper(self):
        self.approve()
        self.add("candidate", candidate_body())
        bodies = {"approval": self.approval_body(), "decision": decision_body("defer"), "run": run_body(),
                  "round": round_body()}
        for kind, body in bodies.items():
            with self.subTest(kind=kind, claim="developer"), self.assertRaises(records.InputError):
                self.add(kind, body, kind + "-x", writer="developer")
        # Claiming to be the keeper does not help: the channel is known to the program.
        with self.assertRaisesRegex(records.InputError, "写入方"):
            self.send(self.submission("run", run_body()), source="developer")
        with self.assertRaisesRegex(records.InputError, "写入方"):
            self.send(self.submission("candidate", candidate_body(), "candidate-2"), source="keeper")

    def test_the_body_follows_the_type_table(self):
        good = self.approval_body()
        wrong = {
            "missing key": {name: good[name] for name in good if name != "paths"},
            "unknown action": {**good, "grants": {"deploy": {"expires_at": None}}},
            "time without seconds": {**good, "expires_at": "2027-01-31T00:00Z"},
            "impossible date": {**good, "expires_at": "2027-02-30T00:00:00Z"},
            "local time": {**good, "expires_at": "2027-01-31T00:00:00+08:00"},
            "short digest": {**good, "spec_sha256": "abc"},
            "boolean as number": {**good, "limits": {"rework": {"rounds": True}}},
            "negative number": {**good, "limits": {"rework": {"rounds": -1}}},
            "path leaves the repository": {**good, "paths": ["../other/"]},
            "null": {**good, "target_branch": None},
        }
        for label, body in wrong.items():
            with self.subTest(label), self.assertRaises(records.InputError):
                self.add("approval", body)
        for outcome in records.DECISIONS:
            for name in ("final_commit", "merge_tree", "artifact_sha256", "run"):
                with self.subTest(outcome=outcome, null=name), self.assertRaises(records.InputError):
                    self.add("decision", {**decision_body(outcome), name: None})
        settlement = {"merge_commit": project.first, "merge_tree": project.tree(project.first),
                      "original_commit": project.first, "reason": "x", "allow_terminal": False}
        for body in ({**settlement, "original_commit": None}, {**settlement, "candidate": None},
                     {name: settlement[name] for name in settlement if name != "original_commit"}):
            with self.subTest(settlement=sorted(body)), self.assertRaises(records.InputError):
                self.add("settlement", body)
        self.approve()
        self.assertTrue(self.add("settlement", settlement).added)

    def test_messages_stay_short_and_do_not_repeat_the_input(self):
        body = {**self.approval_body(), "hunter2_token": "x"}
        with self.assertRaises(records.InputError) as unknown:
            self.add("approval", body)
        with self.assertRaises(records.InputError) as spelled:
            records.parse(b'{"Hunter2":1}\n')
        with self.assertRaises(records.InputError) as nested:
            self.add("approval", {**self.approval_body(), "limits": {"verify": {"hunter2_budget": -1}}})
        for error in (unknown.exception, spelled.exception, nested.exception):
            self.assertNotIn("unter2", str(error))
        finding = records.Finding("PATH_OUTSIDE_GRANT", "a\x1b[31m\nb" + "长" * 5000)
        self.assertLessEqual(len(finding.detail), 301)
        self.assertTrue(finding.detail.isprintable())

    def test_a_reference_must_exist(self):
        self.approve()
        self.add("candidate", candidate_body())
        missing = (
            ("run", run_body(candidate="candidate-9")), ("run", run_body(intent="intent-9")),
            ("round", round_body(approval="approval-9")), ("round", round_body(candidate="candidate-9")),
            ("round", round_body(pr_number=99)),
            ("round", {"event": "close", "opened": "round-9", "end_commit": project.first, "result": "x"}),
            ("revocation", {"approval": "approval-9", "actions": ["all"], "reason": "x"}),
            ("decision", {**decision_body("accept"), "run": "run-9"}),
            ("correction", {"target_kind": "run", "target_id": "run-9", "note": "x"}),
        )
        for kind, body in missing:
            with self.subTest(kind=kind, body=str(body)[:60]), self.assertRaises(records.InputError):
                self.add(kind, body)
        self.assertEqual(len(self.chain().records), 2)

    def test_the_module_works_alone_with_the_standard_library(self):
        with tempfile.TemporaryDirectory() as directory:
            shutil.copy(records.__file__, directory)
            program = ("import sys; sys.path.insert(0, sys.argv[1]); import acceptance_records as a\n"
                       "data = sys.stdin.buffer.read(); assert a.canonical(a.parse(data)) == data\n"
                       "print(a.RECORD_SCHEMA)")
            result = subprocess.run((sys.executable, "-I", "-B", "-c", program, directory),
                                    input=(self.VECTORS[0][0] + "\n").encode(), capture_output=True)
        self.assertEqual((result.returncode, result.stdout.decode().strip()),
                         (0, "aisoft-acceptance-record/v1"), result.stderr.decode())


class ReasonCodes(unittest.TestCase):
    """Every reason code of sections 4 and 6 is really produced by a named sample."""

    HIT_BY = {
        "RECORD_BROKEN": (S06ChainBroken, "test_a_merge_commit"),
        "SIGNATURE_INVALID": (S08OwnerSignature, "test_no_signature"),
        "TAIL_UNCONFIRMED": (S07LatestPosition, "test_the_whole_chain_is_gone"),
        "NO_APPROVAL": (S08OwnerSignature, "test_without_an_approval"),
        "CONTRACT_CHANGED": (S15Declaration, "test_another_criteria_path_stops"),
        "NOT_GRANTED": (S10Refusals, "test_an_action_that_was_not_granted"),
        "PATH_OUTSIDE_GRANT": (S10Refusals, "test_a_file_outside_the_granted_paths"),
        "REVOKED": (S11Frozen, "test_a_return_does_not_skip_the_authorization"),
        "EXPIRED": (S10Refusals, "test_expired"),
        "LIMIT_REACHED": (S02LimitComesFromTheApproval,
                          "test_numbers_in_the_candidate_and_the_pull_request_change_nothing"),
        "LIMIT_UNKNOWN": (S10Refusals, "test_a_missing_upper_limit"),
        "ROUND_REQUIRED": (S12RoundForANewCandidate, "test_a_round_that_is_unknown_or_closed"),
        "WRITES_FROZEN": (S11Frozen, "test_accept_defer_and_terminate_freeze_writing"),
        "CLOCK_UNTRUSTED": (S10Refusals, "test_the_clock_runs_backwards"),
    }

    def test_the_codes_match_the_convention(self):
        text = CONVENTION.read_text(encoding="utf-8")
        sections = text.split("## 4 记录格式")[1].split("## 5 ")[0] + text.split("## 6 授权")[1].split("## 7 ")[0]
        documented = set(re.findall(r"`([A-Z]+(?:_[A-Z]+)*)`",
                                    "\n".join(re.findall(r"^\| (`[A-Z_`、]+) \|", sections, re.M))))
        self.assertEqual(documented, set(self.HIT_BY))
        self.assertLessEqual(documented, set(records.REASONS))

    def test_each_code_is_produced_by_its_sample(self):
        original = records.Finding
        for code, (sample, name) in self.HIT_BY.items():
            with self.subTest(code):
                seen, result = set(), unittest.TestResult()

                def finding(code, *arguments, **options):
                    seen.add(code)
                    return original(code, *arguments, **options)

                with patch.object(records, "Finding", finding):
                    sample(name).run(result)
                self.assertEqual((result.testsRun, result.errors, result.failures), (1, [], []))
                self.assertIn(code, seen)


if __name__ == "__main__":
    unittest.main()
