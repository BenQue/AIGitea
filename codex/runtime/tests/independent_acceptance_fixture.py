"""A goods receipt that goes through independent acceptance (#478 T02).

A small real repository, the facts upstream reports about it and the records of a
normal flow. Every test starts from that flow and changes one thing. The four sample
files that ship with the usage bundle are written from here as well:

    PYTHONPATH=codex/runtime python3 -B -m tests.independent_acceptance_fixture

Writing them signs the records with keys that are thrown away afterwards, so only do it
when a sample has to change. What each sample must lead to is not decided here: the
expectations live in test_independent_acceptance.py.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from aisoft_main_integration import GitRepository
from aisoft_loop import acceptance_records as records
from aisoft_loop import cli

ROOT = Path(__file__).resolve().parents[3]
SAMPLE_DIRECTORY = ROOT / "usage/samples/independent-acceptance"
PROJECT = "goods-receipt"
ISSUE = 7
BRANCH = "change/7-partial-receipt"
REPOSITORY_URL = "http://gitea.example.test/owner/goods-receipt"
PR_NUMBER = 41
PR_URL = f"{REPOSITORY_URL}/pulls/{PR_NUMBER}"
SESSION = "session-dev-1"
NOW = "2026-12-24T18:00:00Z"
CHECK = "ci / verify"
PUSH_OPERATION = "git.push.change.expected"
DOCS = "docs/changes/7-partial-receipt/"
SUMMARY_PATH = DOCS + "summary-partial-receipt-261224.md"
SPEC_PATH = DOCS + "spec-partial-receipt-261224.md"
PLAN_PATH = DOCS + "plan-partial-receipt-261224.md"
CRITERIA_PATH = "acceptance/criteria.json"
DRIVER_PATH = "acceptance/driver.py"
BUILD_INPUTS = ("deploy/build.sh", "requirements.lock", "migrations/001_receipt.sql")
SUBMISSIONS = "7-partial-receipt/"
# 2026-12-24T09:00:00Z. With a fixed author and time the same content gives the same commit.
COMMIT_TIME = "1798102800 +0000"
COMMIT_NAME, COMMIT_MAIL = "Sample", "sample@example.invalid"
# When the keeper receives each kind of record in a normal flow on that day. The first push
# and the pull request happen from 10:00 on, the run from 12:05 to 12:20.
RECEIVED = {"approval": "09:10", "criteria": "09:20", "candidate": "10:30", "artifact": "11:00",
            "calibration": "11:20", "run": "12:25", "preview": "12:35", "decision": "13:00"}


def minutes(text):
    return int(text[:2]) * 60 + int(text[3:])


def clock(value):
    """A time of that day, from "12:05" or from minutes after midnight."""
    value = minutes(value) if isinstance(value, str) else value
    return f"2026-12-24T{value // 60:02d}:{value % 60:02d}:00Z"


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode()).hexdigest()


def pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


# The routing table of a sample is its own; the platform's may change at any time.
ROUTE_POLICY = sha("route policy")
ARTIFACT = sha("artifact 1")
ACCEPTANCE_CONFIG = {"name": "acceptance", "sha256": sha("acceptance config")}
PREVIEW_CONFIG = {"name": "preview", "sha256": sha("preview config")}


def summary_text(planner="claude", implementer="claude", roles=True):
    """Roles come with a route card; without them the document checks ask for neither."""
    bound = f"""route_provider: {implementer}
roles:
  planner: {planner}
  plan_reviewer: codex
  implementer: {implementer}
  code_reviewer: codex
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full
  review: human-merge
  confirm: 2
"""
    return f"""---
issue: {ISSUE}
gitea_url: {REPOSITORY_URL}/issues/{ISSUE}
branch: {BRANCH}
required_docs:
  - summary
  - spec
  - plan
documents:
  summary: summary-partial-receipt-261224.md
  spec: spec-partial-receipt-261224.md
  plan: plan-partial-receipt-261224.md
{bound if roles else ""}acceptance:
  mode: independent
  criteria: {CRITERIA_PATH}
status: approved
pr_url:
created: 2026-12-24
---

# 分包到货的收货显示
"""


SPEC = """---
issue: 7
branch: change/7-partial-receipt
created: 2026-12-24
---

# 分包到货的收货显示

- AC-1：行余、待收和已收差额分开显示。
- AC-2：指明没到的是哪几包。
- AC-3：没有读取权限时拒绝，不带出明细。

标签和换料：旧版标签的情况照实显示，作废的数量按单位分开列。
"""
PLAN = """---
issue: 7
branch: change/7-partial-receipt
created: 2026-12-24
---

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 收货汇总 | - | pending |

## T01: 收货汇总

- **blocked_by**: none
- **scope**: receiving
- **AC**: AC-1
- **validation**: `true`
- **Expected**: passes
- **constraints**: none
"""
DRIVER = '"""收货验收驱动：逐个执行判据里的用例，写出每条断言的预期值和实际值。"""\n'
MAIN_FILES = {
    "README.md": "收货演示\n",
    "receiving/summary.py": "def pending(packages):\n    raise NotImplementedError\n",
    "deploy/build.sh": "#!/bin/sh\npython3 -m build --wheel\n",
    "requirements.lock": "build==1.2.2\n",
}
FIRST_FILES = {
    "receiving/summary.py": "def pending(packages):\n    return sum(p.registered for p in packages if not p.arrived)\n",
    "migrations/001_receipt.sql": "ALTER TABLE receipt ADD COLUMN registered INTEGER;\n",
}


# --- seven facts of the receiving desk ----------------------------------------
#
# `right` is what a correct version shows, `wrong` what the version with the named
# defect shows. `kind` is the normal case: an operation that succeeds, or a refusal.

FACTS = (
    {"id": "remaining", "kind": "pass", "source": "AC-1",
     "promise": "首车收完以后，行余、待收和已收差额分开显示",
     "initial": "订单行 100 件，分四包，每包登记 25 件", "operation": "首车收前两包，实收 25 件和 20 件",
     "right": {"line_remaining": 55, "pending": 50, "received_short": 5},
     "wrong": {"line_remaining": 55, "pending": 55, "received_short": 5},
     "defect": "把行余 55 当成待收", "how": "直接查库里两个没到的包，登记数合计 50", "classification": "pending-overstated"},
    {"id": "missing-packages", "kind": "pass", "source": "AC-2",
     "promise": "指明没到的是哪两包",
     "initial": "四包的尾号是 1001 到 1004", "operation": "首车收 1001 和 1002",
     "right": ["1003", "1004"], "wrong": ["1002", "1004"],
     "defect": "换成同样数量的另外两包", "how": "直接查库里没有到货时间的包", "classification": "wrong-package"},
    {"id": "old-label", "kind": "pass", "source": "Spec 正文「标签和换料」",
     "promise": "旧版标签没有打印过，和新版的实际结果都看得见",
     "initial": "旧版标签没有打印，新版登记 25 件", "operation": "按新版标签收 20 件",
     "right": {"old_label": "not-printed", "received": 20, "registered": 25},
     "wrong": {"old_label": None, "received": 20, "registered": 25},
     "defect": "把旧版标签藏起来", "how": "直接查库里旧版标签的打印记录", "classification": "old-label-hidden"},
    {"id": "foreign-code", "kind": "pass", "source": "Spec 正文「标签和换料」",
     "promise": "作废外来码时，只说系统里没有打印记录",
     "initial": "扫到一个不是本系统打印的码", "operation": "作废这个码",
     "right": "no-print-record-in-system", "wrong": "no-label-on-site",
     "defect": "说成现场没有标签", "how": "直接查作废记录里存的原因", "classification": "claims-site-fact"},
    {"id": "same-difference", "kind": "pass", "source": "Spec 正文「标签和换料」",
     "promise": "同样差 5 件，汇总用中性说法，明细写真实原因",
     "initial": "两包各差 5 件，一包标签印错，一包少装", "operation": "打开差异明细",
     "right": {"first_reason": "label-misprint", "second_reason": "short-packed", "summary": "difference-5"},
     "wrong": {"first_reason": "short-packed", "second_reason": "short-packed", "summary": "difference-5"},
     "defect": "把标签印错记成少装", "how": "直接查两包各自登记的差异原因", "classification": "reason-mixed-up"},
    {"id": "second-change", "kind": "pass", "source": "Spec 正文「标签和换料」",
     "promise": "第二次换料时，作废的 10 PC 和 5 KG 分开列",
     "initial": "第一次换料已经作废 10 PC", "operation": "第二次换料作废 5 KG",
     "right": {"void_kg": 5, "void_pc": 10}, "wrong": {"void_total": 15},
     "defect": "把两种单位加在一起", "how": "直接查两条作废记录的单位和数量", "classification": "units-added"},
    {"id": "no-permission", "kind": "refusal", "source": "AC-3",
     "promise": "没有读取权限时拒绝，不带出明细",
     "initial": "账号没有收货明细的读取权限", "operation": "请求收货明细",
     "right": {"detail_rows": 0}, "wrong": {"detail_rows": 2},
     "defect": "没有权限也返回了明细", "how": "直接看响应正文有几行明细", "classification": "details-leaked",
     "refusal": "no-read-permission", "forbidden": ["quantity", "packages"]},
)
SAMPLE_FACTS = tuple(fact for fact in FACTS if fact["id"] in ("remaining", "missing-packages", "no-permission"))


def normal_case(fact):
    return fact["id"] + ("-ok" if fact["kind"] == "pass" else "-refused")


def defect_case(fact):
    return fact["id"] + "-defect"


def assertion(fact):
    return "a-" + fact["id"]


def criteria_content(facts=FACTS, **extra):
    scenarios = []
    for fact in facts:
        plan = {"initial": fact["initial"], "operation": fact["operation"], "assertion": assertion(fact)}
        normal = {"id": normal_case(fact), "kind": fact["kind"], **plan, "expected": fact["right"]}
        if fact["kind"] == "refusal":
            normal.update(refusal=fact["refusal"], forbidden=fact["forbidden"])
        defect = {"id": defect_case(fact), "kind": "defect", **plan, "expected": fact["right"], "defect": fact["defect"],
                  "observation": {"id": "o-" + fact["id"], "how": fact["how"]},
                  "classification": fact["classification"]}
        scenarios.append({"id": fact["id"], "promise": fact["promise"], "source": fact["source"],
                          "cases": [normal, defect]})
    return {"schema": "aisoft-acceptance-criteria/v1", "driver": DRIVER_PATH, "build_inputs": list(BUILD_INPUTS),
            "acceptance_config": ACCEPTANCE_CONFIG, "preview_config": PREVIEW_CONFIG, "scenarios": scenarios, **extra}


# --- the repository ------------------------------------------------------------

class Repository:
    """Real commits, written with plumbing. They only add objects, so tests can share one."""

    def __init__(self, path):
        self.path = Path(path).resolve()
        self.path.mkdir(parents=True)
        self.git("init", "-q", "-b", "scratch")
        self.references, self.contracts = 0, {}
        self.main = self.commit(MAIN_FILES, [], "主干")

    def git(self, *arguments, data=None, env=None, allowed=(0,)):
        environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        environment.update({
            "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": COMMIT_NAME, "GIT_AUTHOR_EMAIL": COMMIT_MAIL, "GIT_AUTHOR_DATE": COMMIT_TIME,
            "GIT_COMMITTER_NAME": COMMIT_NAME, "GIT_COMMITTER_EMAIL": COMMIT_MAIL,
            "GIT_COMMITTER_DATE": COMMIT_TIME, **(env or {})})
        result = subprocess.run(("git", "-C", str(self.path), *arguments), capture_output=True, env=environment,
                                input=None if data is None else data.encode())
        if result.returncode not in allowed:
            raise AssertionError(f"git {arguments}: {result.stderr.decode()}")
        return result.stdout.decode().rstrip("\n")

    def commit(self, files, parents, message, tree=None):
        """Change files (None removes one) on top of parents[0], or on top of a given tree."""
        with tempfile.TemporaryDirectory() as directory:
            env = {"GIT_INDEX_FILE": directory + "/index"}
            if tree or parents:
                self.git("read-tree", tree or parents[0], env=env)
            for name, text in files.items():
                if text is None:
                    self.git("update-index", "--force-remove", name, env=env)
                    continue
                blob = self.git("hash-object", "-w", "--stdin", data=text)
                self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}", env=env)
            written = self.git("write-tree", env=env)
        arguments = [item for parent in parents for item in ("-p", parent)]
        return self.git("commit-tree", written, *arguments, data=message + "\n")

    def merged_tree(self, first, second):
        return self.git("merge-tree", "--write-tree", "--no-messages", first, second)

    def merge(self, first, second, message="整合主干", files=None):
        return self.commit(files or {}, [first, second], message, tree=self.merged_tree(first, second))

    def tree(self, commit):
        return self.git("rev-parse", commit + "^{tree}")

    def show(self, commit):
        """Make a commit the current one, in the worktree as well."""
        self.git("update-ref", "HEAD", commit)
        self.git("reset", "-q", "--hard")

    def text(self, commit, path):
        return self.git("cat-file", "blob", f"{commit}:{path}") + "\n"

    def reference(self):
        self.references += 1
        return f"refs/remotes/story-{self.references}/main"

    def export(self, tips):
        """Every commit behind the tips, with the lines of each file it changes."""
        exported = []
        for commit in self.git("rev-list", "--topo-order", "--reverse", *tips).splitlines():
            parents = self.git("rev-list", "--no-walk", "--parents", commit).split()[1:]
            compared = ("--root", commit) if not parents else (parents[0], commit)
            changed = self.git("diff-tree", "-r", "--no-commit-id", "--no-renames", "--name-status", *compared)
            files = {}
            for line in changed.splitlines():
                status, path = line.split("\t")
                files[path] = None if status == "D" else self.text(commit, path).split("\n")[:-1]
            exported.append({"id": commit, "parents": parents,
                             "message": self.git("log", "-1", "--format=%s", commit), "files": files})
        return exported


class Checkout(cli.AcceptanceCheckout):
    """The real reader of Git facts, with the project and routing table of the fixture."""

    def __init__(self, path, target_ref, policy=ROUTE_POLICY, contracts=None):
        self.repository, self.policy = GitRepository(path), policy
        self.contracts = {} if contracts is None else contracts
        self.project, self.issue = PROJECT, ISSUE
        self.target_ref, self.target_branch = target_ref, "main"
        self.registry_overridden = True

    def contract(self, commit):
        # A commit always says the same, so the many stories of one repository share the answer.
        commit = commit or self._commit("HEAD")
        if commit not in self.contracts:
            self.contracts[commit] = super().contract(commit)
        found = self.contracts[commit]
        return found and {**found, "route_policy_sha256": self.policy}


# --- one Issue -------------------------------------------------------------------

def original(location, content):
    return {"location": location, "sha256": sha(content), "readers": "负责人和平台维护者",
            "recovery": "从每日备份取回同名文件"}


def kept(location):
    """An original on the keeper's side; its content never travels with the records."""
    return original("keeper/7/" + location, location)


def backfilled(text, url=PR_URL, status="pr-open"):
    text = re.sub(r"(?m)^pr_url:.*$", f"pr_url: {url}", text, count=1)
    return re.sub(r"(?m)^status:.*$", f"status: {status}", text, count=1)


class Story:
    """Commits, upstream facts and records of one Issue, all open to change.

    Building it only writes the commits. `complete` adds everything a normal flow leaves
    behind; the single steps can also be called one by one.
    """

    def __init__(self, repository, facts=FACTS, roles=("claude", "claude"), bound=True, criteria=None):
        self.repository, self.facts = repository, facts
        self.criteria = criteria or criteria_content(facts)
        self.main = self.fetched_main = repository.main
        self.contract = repository.commit({
            SUMMARY_PATH: summary_text(*roles, roles=bound), SPEC_PATH: SPEC, PLAN_PATH: PLAN,
            CRITERIA_PATH: pretty(self.criteria), DRIVER_PATH: DRIVER}, [self.main], "合同、判据和驱动")
        self.first = repository.commit(FIRST_FILES, [self.contract], "首推版本")
        self.evidence_commit = None  # the commit that upstream verified, when it is not the first push
        self.recorded_tree = None  # what the records say the merge gives, when Git cannot tell
        self.backfill = self.backfill_of(self.first)
        self.final = self.backfill
        self.later = []
        self.submissions = []
        self.upstream = {
            "schema": "aisoft-acceptance-upstream/v1", "pull_request": None,
            "required_checks": {"repository": [CHECK], "manual": None}, "checks": [], "progress": [], "originals": {}}
        self.target_ref = repository.reference()
        self.approver = {"approver": "session-review-1", "approver_provider": "codex", "exception": None}
        self.now, self.policy = NOW, ROUTE_POLICY
        self.upstream_minute = minutes("10:00")  # each line upstream writes takes one
        self.received = {}  # by record id, where the usual time of the kind does not fit

    def copy(self):
        """Another story on the same commits, free to change."""
        other = copy.copy(self)
        for name in ("submissions", "upstream", "later", "approver", "received"):
            setattr(other, name, copy.deepcopy(getattr(self, name)))
        return other

    def backfill_of(self, first, files=None, **changes):
        text = backfilled(self.repository.text(first, SUMMARY_PATH), **changes)
        return self.repository.commit({SUMMARY_PATH: text, **(files or {})}, [first], "回填 PR 地址")

    # -- records ------------------------------------------------------------------

    def add(self, kind, identifier, body, writer=None):
        self.submissions.append({
            "schema": records.RECORD_SCHEMA, "project": PROJECT, "issue": ISSUE, "branch": BRANCH, "kind": kind,
            "id": identifier, "writer": writer or records.KINDS[kind]["writers"][0], "body": body})
        return body

    def body(self, identifier):
        return next(item["body"] for item in self.submissions if item["id"] == identifier)

    def drop(self, identifier):
        self.submissions = [item for item in self.submissions if item["id"] != identifier]

    def approve(self, identifier="approval-1", **changes):
        contract = self.checkout().contract(self.contract)
        return self.add("approval", identifier, {
            **{name: contract[name] for name in ("spec_sha256", "plan_semantic_sha256", "route_policy_sha256",
                                                 "declaration", "target_branch")},
            "risks": ["shared-core"], "required_checks": [CHECK], "expires_at": "2027-01-31T00:00:00Z",
            "grants": {action: {"expires_at": None} for action in records.ACTIONS},
            "paths": ["acceptance/", "deploy/", "migrations/", "receiving/", DOCS],
            "limits": {"rework": {"rounds": 3}}, "retain_until": "2027-06-30T00:00:00Z", **changes})

    def freeze(self, identifier="criteria-1", commit=None, **changes):
        commit = commit or self.contract
        return self.add("criteria", identifier, {
            "commit": commit, "criteria_path": CRITERIA_PATH,
            "criteria_sha256": sha(self.repository.text(commit, CRITERIA_PATH)), "driver_path": DRIVER_PATH,
            "driver_sha256": sha(self.repository.text(commit, DRIVER_PATH)), **self.approver, "removed": [], **changes})

    def propose(self, identifier="candidate-1", push_backfill=None, **changes):
        """What the developer registers after the first push, the pull request and the backfill."""
        push_backfill = push_backfill or (lambda: self.push("backfill_push", "push-2", self.backfill, self.first))
        evidence = self.pin(1, self.evidence_commit or self.first)
        receipts = {"first": [self.push("first_push", "push-1", self.first, None)]}
        self.open_pull()
        receipts["backfill"] = [push_backfill()]
        for commit in dict.fromkeys((self.first, self.backfill, self.final)):
            self.check(commit)
        return self.add("candidate", identifier, {
            "first_push_commit": self.first, "first_push_evidence": {"round": 1, "original": evidence},
            "backfill_commit": self.backfill, "pr_number": PR_NUMBER, "pr_url": PR_URL, "push_receipts": receipts,
            "base_commit": self.main, "final_commit": self.final, "merge_tree": self.merged(),
            "later_commits": list(self.later), **changes})

    def merged(self):
        return self.recorded_tree or self.repository.merged_tree(self.main, self.final)

    def build(self, identifier="artifact-1", artifact=ARTIFACT, **changes):
        return self.add("artifact", identifier, {
            "artifact_sha256": artifact, "source_commit": self.final, "source_tree": self.merged(),
            "inputs": [{"path": path, "sha256": sha(self.repository.text(self.final, path))}
                       for path in self.criteria["build_inputs"]],
            "builder_account": "builder", **changes})

    def digests(self):
        frozen = next(item["body"] for item in reversed(self.submissions) if item["kind"] == "criteria")
        return {"criteria_sha256": frozen["criteria_sha256"], "driver_sha256": frozen["driver_sha256"],
                "executor_sha256": sha("executor"), "sample_sha256": sha("sample data"),
                "environment_sha256": sha("environment")}

    def calibrate(self, fact, **changes):
        return self.add("calibration", "calibration-" + fact["id"], {
            **self.digests(), "assumptions": [{"name": "unit_conversion", "value": "off"}],
            "case": defect_case(fact),
            "observed_defect": {"status": "present", "observation": "o-" + fact["id"], "detail": fact["defect"]},
            "assertions": [{"id": assertion(fact), "expected": fact["right"], "actual": fact["wrong"],
                            "classification": fact["classification"]}],
            "evidence": kept(f"calibration/{fact['id']}.json"), **changes})

    def result(self, fact, **changes):
        refused = fact["kind"] == "refusal"
        return {"scenario": fact["id"], "case": normal_case(fact), "status": "executed", "actual": fact["right"],
                "refusal": fact["refusal"] if refused else None, "returned": ["message"] if refused else [],
                "assertions": [{"id": assertion(fact), "expected": fact["right"], "actual": fact["right"],
                                "classification": None}],
                "original": kept(f"run/{fact['id']}.json"), **changes}

    @staticmethod
    def instance(name, config, artifact, start):
        seen = {"instance": name + "-1", "account": name + "-runner", "started_at": clock(start)}
        return {"launch": {**seen, "original": kept(f"{name}/launch.json")},
                "process": {**seen, "artifact_sha256": artifact, "config_sha256": config["sha256"]}}

    def verify(self, identifier="run-1", verdict="pass", artifact=ARTIFACT, candidate="candidate-1", start="12:00",
               **changes):
        """The verdict is always written by the test, never computed here. `start` is when the
        instance starts; the cases begin five minutes later and take a quarter of an hour."""
        instance = {**self.instance("acceptance", ACCEPTANCE_CONFIG, artifact, start),
                    "database": {"name": "receipt_acceptance", "identity": "cluster-7001/16384"},
                    "assumptions": [{"name": "unit_conversion", "value": "off"}]}
        return self.add("run", identifier, {
            "candidate": candidate, "artifact_sha256": artifact, **self.digests(), "instance": instance,
            "results": [self.result(fact) for fact in self.facts], "first_failure": None, "verdict": verdict,
            "started_at": clock(minutes(start) + 5), "finished_at": clock(minutes(start) + 20), **changes})

    def show(self, identifier="preview-1", artifact=ARTIFACT, candidate="candidate-1", start="12:30", **changes):
        return self.add("preview", identifier, {
            "artifact_sha256": artifact, "candidate": candidate, "criteria_sha256": self.digests()["criteria_sha256"],
            "config": PREVIEW_CONFIG, "instance": self.instance("preview", PREVIEW_CONFIG, artifact, start),
            "data_target": {"name": "receipt_preview", "identity": "cluster-7002/16384"},
            "reset_basis": {"method": "从固定基线重新装入", "original": kept("preview/baseline.sql")},
            "expires_at": "2026-12-31T00:00:00Z", **changes})

    def decide(self, identifier="decision-1", outcome="accept", run="run-1", **changes):
        return self.add("decision", identifier, {
            "outcome": outcome, "final_commit": self.final, "merge_tree": self.merged(),
            "artifact_sha256": ARTIFACT, "run": run, **changes})

    def prepare(self):
        """Up to the point where an independent run may start."""
        self.approve()
        self.freeze()
        self.propose()
        self.build()
        for fact in self.facts:
            self.calibrate(fact)
        return self

    def complete(self):
        self.prepare()
        self.verify()
        self.show()
        self.decide()
        return self

    # -- what upstream leaves behind ------------------------------------------------

    def keep(self, name, value):
        location = SUBMISSIONS + name
        self.upstream["originals"][location] = text = json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n"
        return original(location, text)

    def renumber(self):
        """After a test took lines out of the log or moved them, as if it had been written so."""
        for number, line in enumerate(self.upstream["progress"], 1):
            line["seq"] = number

    def tick(self):
        """The time of the next thing that happens upstream."""
        self.upstream_minute += 1
        return clock(self.upstream_minute - 1)

    def log(self, step, outcome, **extra):
        progress = self.upstream["progress"]
        progress.append({"seq": len(progress) + 1, "at": self.tick(), "session": SESSION, "step": step,
                         "outcome": outcome, **extra})

    def pin(self, number, commit):
        reference = self.keep(f"candidate-{number}.json", {
            "round": number, "repository": REPOSITORY_URL, "issue": ISSUE, "branch": BRANCH, "session": SESSION,
            "commit": commit, "main": self.main, "reviewed_commit": commit, "pending": [],
            "tool_version": "1.32.0", "at": clock(self.upstream_minute)})
        self.log("pin_candidate", "done", round=number)
        return reference

    def receipt(self, commit, previous, **changes):
        return {"status": "PASS", "project": PROJECT, "operation": PUSH_OPERATION, "session": SESSION,
                "branch": BRANCH, "code": "PUBLISHED", "write_status": "PUBLISHED", "possible_write": True,
                "guard_executed": True, "expected_head": commit, "head": commit, "pushed_head": commit,
                "observed_remote_head": commit, "previous_head": previous, "main": self.main, **changes}

    def push(self, step, call, commit, previous, value=None, **changes):
        extra = {"round": 1} if step == "first_push" else {}
        self.log(step, "started", call=call, entry=PUSH_OPERATION, project=PROJECT, branch=BRANCH,
                 expected_head=commit, previous_head=previous, **extra)
        reference = self.keep(f"receipt-{call}.json", value or self.receipt(commit, previous, **changes))
        self.log(step, "done" if value is None else "failed", call=call, receipt_sha256=reference["sha256"])
        return {"call": call, "original": reference}

    def no_transfer(self, step, call, commit):
        return self.push(step, call, commit, commit, code="NOOP", write_status="NOOP", possible_write=False,
                         guard_executed=False)

    def failed_push(self, step, call, commit, previous, **push):
        """A push that ended with an error, in the shape the broker reports it."""
        facts = {"operation": PUSH_OPERATION, "branch": BRANCH, "expected_head": commit,
                 "first_error": {"stage": "transport", "code": "REMOTE_BRANCH_MOVED"}, "possible_write": True,
                 "write_status": "UNKNOWN", "remote_known": True, "observed_remote_head": commit,
                 "ledger": {"status": "RECORDED", "code": None}, **push}
        return self.push(step, call, commit, previous, value={
            "status": "BLOCKED_EXTERNAL", "code": facts["first_error"]["code"], "message": "push did not finish",
            "push": facts})

    def open_pull(self):
        self.log("create_pull", "started", call="pull-1")
        self.log("create_pull", "done", call="pull-1", pr_number=PR_NUMBER)
        self.upstream["pull_request"] = {
            "number": PR_NUMBER, "url": PR_URL, "state": "open", "merged": False, "branch": BRANCH,
            "head_commit": self.final, "target_branch": "main", "base_commit": self.main}

    def check(self, commit, state="success", name=CHECK):
        checks = self.upstream["checks"]
        checks.append({"id": len(checks) + 1, "commit": commit, "name": name, "state": state, "at": self.tick()})

    def add_later(self, commit, call="push-3", step="later_push", reason="修正 CI 环境", **changes):
        """Register one commit after the backfill, with its own receipt."""
        entry = {"commit": commit, "reason": reason, "basis": "verification 的执行结果",
                 "receipt": self.push(step, call, commit, self.backfill), **changes}
        self.later.append(entry)
        return entry

    # -- reading --------------------------------------------------------------------

    def checkout(self):
        self.repository.git("update-ref", self.target_ref, self.fetched_main)
        self.repository.git("update-ref", "HEAD", self.final)
        return Checkout(self.repository.path, self.target_ref, self.policy, self.repository.contracts)

    def times(self):
        """When each record is received: at the usual time of its kind, never before the last one."""
        found = [0]
        for item in self.submissions:
            usual = minutes(RECEIVED.get(item["kind"], "00:00"))
            named = self.received.get(item["id"])
            found.append(max(usual, found[-1] + 5) if named is None else minutes(named))
        return [clock(value) for value in found[1:]]

    def records_at(self, count=None):
        """Records with numbers and times, but unsigned: verifying a chain is not this ticket."""
        listed, previous = [], None
        for number, (item, at) in enumerate(zip(self.submissions[:count], self.times()), 1):
            data = {**copy.deepcopy(item), "signature": None, "seal": None, "seq": number, "prev": previous,
                    "at": at}
            records.check(records.RECORD, data, "记录")
            records.check(records.KINDS[data["kind"]]["body"], data["body"], data["kind"])
            previous = sha(records.canonical(data))
            listed.append(records.Record(data, previous))
        return tuple(listed)

    def state(self, count=None):
        return records.derive(records.Chain(PROJECT, ISSUE, None, self.records_at(count), (), "confirmed"))

    def before(self, kind="run"):
        """How many records exist when the first one of a kind is about to be written."""
        return next((index for index, item in enumerate(self.submissions) if item["kind"] == kind),
                    len(self.submissions))


# --- the four samples --------------------------------------------------------------

def normal_story(repository):
    return Story(repository, SAMPLE_FACTS).complete()


def wrong_version_story(repository):
    """After the run and the preview the main line moved on and was integrated."""
    story = Story(repository, SAMPLE_FACTS)
    story.prepare()
    story.verify()
    story.show()
    accepted = {"final_commit": story.final, "merge_tree": story.merged()}
    story.upstream_minute = minutes("13:00")
    story.received = {"candidate-2": "13:20", "artifact-2": "13:40", "decision-1": "14:00"}
    story.main = story.fetched_main = repository.commit({"README.md": "收货演示，第二版\n"}, [story.main], "主干前进")
    story.final = repository.merge(story.backfill, story.main)
    story.add_later(story.final, reason="整合主干")
    story.check(story.final)
    story.upstream["pull_request"].update(head_commit=story.final, base_commit=story.main)
    first = story.body("candidate-1")
    story.add("candidate", "candidate-2", {
        **first, "base_commit": story.main, "final_commit": story.final, "merge_tree": story.merged(),
        "later_commits": list(story.later)})
    story.build("artifact-2", artifact=sha("artifact 2"))
    story.decide(**accepted)
    return story


def missing_story(repository):
    """The first receipt is lost, CI only ran on the first push, and nothing was built."""
    story = Story(repository, SAMPLE_FACTS)
    story.approve()
    story.freeze()
    story.propose()
    del story.upstream["originals"][SUBMISSIONS + "receipt-push-1.json"]
    story.upstream["checks"] = [item for item in story.upstream["checks"] if item["commit"] == story.first]
    for fact in story.facts[1:]:
        story.calibrate(fact)
    return story


def compound_failure_story(repository):
    """The backfill push ended with two errors; the run has a failure and a case without a result."""
    story = Story(repository, SAMPLE_FACTS)
    story.approve()
    story.freeze()
    story.propose(push_backfill=lambda: story.failed_push(
        "backfill_push", "push-2", story.backfill, story.first,
        ledger={"status": "FAILED", "code": "LEDGER_WRITE_FAILED"}))
    story.build()
    for fact in story.facts:
        story.calibrate(fact)
    remaining, packages, permission = story.facts
    story.verify(verdict="fail", results=[
        story.result(remaining, actual=remaining["wrong"], assertions=[{
            "id": assertion(remaining), "expected": remaining["right"], "actual": remaining["wrong"],
            "classification": remaining["classification"]}]),
        story.result(packages),
        story.result(permission, status="data-missing", actual=None, refusal=None, returned=[], assertions=[]),
    ])
    return story


# Name -> (title, what happened, story). The texts state facts and leave the conclusion open.
SAMPLES = {
    "normal": ("正常", "首推、回填、制品、校准、验收和预览都走了一遍，负责人签了接受。", normal_story),
    "wrong-version": ("错版", "验收和预览做完以后主干前进，整合主干产生了新版本并重新构建，"
                      "负责人随后签的接受写的是旧版本。", wrong_version_story),
    "missing": ("缺件", "首推的回执丢了，CI 只在首推版本上跑过，制品没有登记，有一条校准没做，验收还没开始。",
                missing_story),
    "compound-failure": ("复合故障", "推回填版本时传输报错，写者记账也没成功，读回时远端已是目标版本。"
                         "之后仍跑了一次验收，一个用例的结果不对，另一个用例缺数据。", compound_failure_story),
}


def sample_value(name, repository):
    """One sample without signatures: records as submitted, with number and time."""
    title, about, build = SAMPLES[name]
    story = build(repository)
    return story, {
        "schema": "aisoft-acceptance-sample/v1", "title": title, "about": about, "project": PROJECT, "issue": ISSUE,
        "target_branch": "main", "now": story.now, "route_policy_sha256": ROUTE_POLICY,
        "ready_records": story.before() if name != "wrong-version" else story.before("decision"),
        "repository": {"main": story.fetched_main, "head": story.final,
                       "commits": repository.export(dict.fromkeys((story.fetched_main, story.final)))},
        "upstream": story.upstream,
    }


def signed(story, root):
    """Send the story through the real append program, with keys that are thrown away.

    The store, its latest positions and the list of signers stay below `root`.
    """
    root = Path(root).resolve()
    for name in ("owner", "keeper"):
        subprocess.run(("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "", "-f", str(root / name)), check=True)
    lines = [name + " " + " ".join((root / (name + ".pub")).read_text().split()[:2]) for name in ("owner", "keeper")]
    (root / "allowed_signers").write_text("".join(line + "\n" for line in lines))
    subprocess.run(("git", "init", "-q", "--bare", str(root / "records.git")), check=True)
    (root / "heads").mkdir()
    store = records.GitStore(root / "records.git", root / "heads")
    receipts = []
    for item, at in zip(story.submissions, story.times()):
        value = {**item, "signature": None}
        if value["writer"] == "owner":
            value["signature"] = records.ssh_signer(root / "owner", records.OWNER_NAMESPACE)(
                records.signed_content(value))
        receipts.append(records.append(
            store, root / "allowed_signers", records.canonical(value),
            source="keeper" if value["writer"] == "owner" else value["writer"],
            seal=records.ssh_signer(root / "keeper", records.SEAL_NAMESPACE),
            clock=lambda: at, checkout=story.checkout()))
    chain = records.read_chain(store, PROJECT, ISSUE, root / "allowed_signers")
    return lines, [record.data for record in chain.records], receipts


def main():
    SAMPLE_DIRECTORY.mkdir(parents=True, exist_ok=True)
    for name in SAMPLES:
        with tempfile.TemporaryDirectory() as directory:
            story, value = sample_value(name, Repository(Path(directory) / "repository"))
            value["signers"], value["records"], _ = signed(story, directory)
        (SAMPLE_DIRECTORY / f"{name}.json").write_text(pretty(value), encoding="utf-8")
        print(f"{name}: {len(value['records'])} records")


if __name__ == "__main__":
    main()
