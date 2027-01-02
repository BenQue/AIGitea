"""What the records of independent acceptance prove about one candidate (#478).

The contract is skills/aisoft-platform/references/independent-acceptance.md, sections
7 to 10. acceptance_records.py says which records are genuine and what they allow; this
module compares them with the project repository and with the facts upstream reports:
candidate, artifact, criteria, calibration, run, preview and the owner's decision.

Two points in time are judged here, before the first run (`check_ready`) and around the
decision (`check_result`). Nothing is written, and nothing a record, a criteria file or
an upstream original says is executed. The caller reads the pull request and CI; every
field the developer filled in stays a claim until an original or Git confirms it.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from aisoft_main_integration import GitError, git_environment

from . import acceptance_records as records
from .contract import ContractError, committed_bytes, committed_summary, parse_front_matter
from .route_policy import PROVIDERS, ROOT

# Admission to a development tool is not authority to approve criteria.
CRITERIA_APPROVERS = frozenset({"codex", "claude", "cursor"})
CRITERIA_SCHEMA = "aisoft-acceptance-criteria/v1"
UPSTREAM_SCHEMA = "aisoft-acceptance-upstream/v1"
SAMPLE_SCHEMA = "aisoft-acceptance-sample/v1"
# The only push whose receipt names the commit it was asked to send.
PUSH_OPERATION = "git.push.change.expected"
SAMPLE_DIRECTORY = ROOT / "usage/samples/independent-acceptance"
SAMPLES = ("normal", "wrong-version", "missing", "compound-failure")
# Every commit of a sample has this author and time, so its id follows from its content.
SAMPLE_AUTHOR = "Sample <sample@example.invalid> 1798102800 +0000"

# With one of these nothing else can be judged.
UNJUDGED = frozenset({"RECORD_BROKEN", "SIGNATURE_INVALID", "TAIL_UNCONFIRMED", "CLOCK_UNTRUSTED"})


# --- shapes of what is read, in the notation of the type table -----------------

_PLAN = {"id": "id", "kind": "name", "initial": "text", "operation": "text", "assertion": "id"}
CRITERIA = {
    "schema": "text", "driver": "path", "build_inputs": ("some", "path"),
    "acceptance_config": records.CONFIG, "preview_config": records.CONFIG,
    "exploration_runs?": "number", "exploration_minutes?": "number",
    "scenarios": ("some", {
        "id": "id", "promise": "text", "source": "text", "cases": ("some", ("by", "kind", {
            "pass": {**_PLAN, "expected": "value"},
            "refusal": {**_PLAN, "expected": "value", "refusal": "id", "forbidden": ("some", "text")},
            # `expected` is what the named assertion expects; the defect makes it fail.
            "defect": {**_PLAN, "expected": "value", "defect": "text", "observation": {"id": "id", "how": "text"},
                       "classification": "id"},
        }))}),
}
# The log upstream keeps about pinning, pushing and opening the pull request. What the
# upstream tools write is translated into this shape by whoever reads it.
PROGRESS = {
    "seq": "number", "at": "time", "session": "text", "step": "name", "outcome": "name", "round?": "number",
    "call?": "id", "entry?": "text", "project?": "text", "branch?": "text", "expected_head?": "object",
    "previous_head?": ("null", "object"), "receipt_sha256?": "sha256", "pr_number?": "number", "reason?": "text",
}
# null means that it could not be read. Originals are the exact text, by location.
UPSTREAM = {
    "schema": "text",
    "pull_request": ("null", {
        "number": "number", "url": "text", "state": "name", "merged": "bool", "branch": "text",
        "head_commit": "object", "target_branch": "text", "base_commit": "object"}),
    "required_checks": {"repository": ("null", ["text"]),
                        "manual": ("null", {"checks": ("some", "text"), "original": records.ORIGINAL})},
    "checks": ("null", [{"id": "number", "commit": "object", "name": "text", "state": "name", "at": "time"}]),
    "progress": ("null", [PROGRESS]),
    "originals": ("map", "text", "document"),
}
# What reading a merged pull request gives, compared with the accepted candidate.
MERGED = {"number": "number", "commit": "object", "head": "object", "branch": "text", "target_branch": "text"}
SAMPLE = {
    "schema": "text", "title": "text", "about": "text", "project": "project", "issue": "number",
    "target_branch": "target", "now": "time", "route_policy_sha256": "sha256", "ready_records": "number",
    "repository": {"main": "object", "head": "object", "commits": ("some", {
        "id": "object", "parents": ["object"], "message": "text",
        "files": ("map", "path", ("null", ["line"]))})},
    "upstream": UPSTREAM, "signers": ("some", "text"), "records": ("some", "any"),
}


def _typed(spec: Dict[str, Any], schema: str, value: Any, name: str) -> Any:
    try:
        records.check(spec, value, name)
        if value["schema"] != schema:
            raise records.InputError(f"schema 不是 {schema}")
    except records.InputError as exc:
        raise records.InputError(f"{name}不合格式: {exc}") from exc
    return value


def parse_criteria(data: bytes) -> Dict[str, Any]:
    """The frozen criteria, or an InputError that says why nothing can be judged by them."""
    try:
        value = records.strict_json(data)
    except records.InputError as exc:
        raise records.InputError(f"判据文件不合格式: {exc}") from exc
    _typed(CRITERIA, CRITERIA_SCHEMA, value, "判据文件")
    scenarios, cases = set(), set()
    for scenario in value["scenarios"]:
        kinds = {case["kind"] for case in scenario["cases"]}
        problem = None
        if scenario["id"] in scenarios:
            problem = "场景编号重复"
        elif "defect" not in kinds or not kinds & {"pass", "refusal"}:
            problem = "每个场景至少要有一个 pass 或 refusal，和一个 defect"
        scenarios.add(scenario["id"])
        for case in scenario["cases"]:
            if case["id"] in cases:
                problem = f"用例编号重复: {case['id']}"
            elif case["kind"] == "defect" and case["observation"]["id"] == case["assertion"]:
                problem = f"{case['id']} 的错误不能只靠指定断言观察到"
            records.canonical(case["expected"])  # it is compared as canonical bytes
            cases.add(case["id"])
        if problem:
            raise records.InputError(f"判据文件不合格式: 场景 {scenario['id']}: {problem}")
    return value


def _cases(content: Dict[str, Any], *kinds: str) -> Iterator[Tuple[Dict[str, Any], Dict[str, Any]]]:
    for scenario in content["scenarios"]:
        for case in scenario["cases"]:
            if case["kind"] in kinds:
                yield scenario, case


def _held(content: Dict[str, Any]) -> set:
    """Every case of a version, by scenario and case."""
    return {(scenario["id"], case["id"]) for scenario, case in _cases(content, "pass", "refusal", "defect")}


# --- findings and report -------------------------------------------------------

@dataclass(frozen=True)
class Finding(records.Finding):
    """A reason code with the object it is about: a commit, a path, a case or a record."""

    subject: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return {**super().as_dict(), "object": records.printable(self.subject)}


@dataclass(frozen=True)
class Report:
    """The three outputs of section 3, plus what they rest on."""

    stage: str  # "ready" or "result"
    level: str
    missing: Tuple[str, ...]
    findings: Tuple[Finding, ...]
    verdict: Optional[str]  # of the current version; what an outdated run itself showed is in the details
    details: Dict[str, Any] = field(default_factory=dict)

    @property
    def signable(self) -> bool:
        """Whether the owner could accept now. The decision itself is left out."""
        return (self.stage == "result" and self.level == "formal" and self.verdict == "pass"
                and {item.code for item in self.findings} <= {"DECISION_MISSING", "DECISION_STALE"})

    @property
    def exit_code(self) -> int:
        if UNJUDGED & {item.code for item in self.findings}:
            return 2
        passed = self.level == "formal" and not self.findings and (self.stage == "ready" or self.verdict == "pass")
        return 0 if passed else 1

    def downgraded(self, *missing: str) -> "Report":
        """The same answer from a source that can never be formal."""
        return replace(self, level="diagnostic", missing=tuple(dict.fromkeys((*missing, *self.missing))))

    def as_dict(self) -> Dict[str, Any]:
        return {"stage": self.stage, "level": self.level, "missing": list(self.missing),
                "current": [item.as_dict() for item in self.findings], "verdict": self.verdict,
                "signable": self.signable, **self.details}


def check_ready(state: records.State, checkout: Any, upstream: Dict[str, Any], now: str, *,
                level: str = "diagnostic", missing: Tuple[str, ...] = ()) -> Report:
    """May an independent run start: pull request, authorization, candidate, artifact, criteria."""
    check = _Check(state, checkout, upstream, now, level)
    if check.authorized(decided=False):
        check.common()
        if check.content is not None:
            check.calibrations(None)
    return check.report("ready", missing)


def check_result(state: records.State, checkout: Any, upstream: Dict[str, Any], now: str, *,
                 level: str = "diagnostic", missing: Tuple[str, ...] = ()) -> Report:
    """Does a formal pass exist for exactly this version, and did the owner accept it."""
    check = _Check(state, checkout, upstream, now, level)
    if check.authorized(decided=True):
        check.common()
        check.judge_run()
        check.preview()
        check.decision()
    return check.report("result", missing)


# --- reading what is live ----------------------------------------------------------

# `call(operation, *arguments)` goes through the controlled entry of the project's own
# source and returns the decoded answer, or None when nothing usable came back. What
# cannot be read stays a gap: no other source and no local file stands in for it.
Call = Callable[..., Any]


def _fits(spec: Any, value: Any) -> Any:
    """`value` when it has the shape that is read from upstream, else None."""
    try:
        records.check(spec, value, "上游事实")
    except records.InputError:
        return None
    return value


def _pull(call: Call, number: int) -> Any:
    """The answer about one pull request; None when it is about another one."""
    value = call("gitea.pull.read", "--number", str(number))
    named = value.get("number") if isinstance(value, dict) else None
    return value if type(named) is int and named == number else None


def read_pull(call: Call, number: int) -> Optional[Dict[str, Any]]:
    value = _pull(call, number)
    try:
        pull = {"number": value["number"], "url": value["html_url"], "state": value["state"],
                "merged": value["merged"], "branch": value["head"]["ref"], "head_commit": value["head"]["sha"],
                # Gitea answers with the target branch as it is now, not as it was at creation.
                "target_branch": value["base"]["ref"], "base_commit": value["base"]["sha"]}
    except (KeyError, TypeError):
        return None
    return _fits(UPSTREAM["pull_request"], pull)


def read_merged(call: Call, number: int) -> Optional[Dict[str, Any]]:
    """What merging the pull request left behind; None while nothing says it is merged."""
    value = _pull(call, number)
    try:
        if value["merged"] is not True:
            return None
        merged = {"number": value["number"], "commit": value["merge_commit_sha"], "head": value["head"]["sha"],
                  "branch": value["head"]["ref"], "target_branch": value["base"]["ref"]}
    except (KeyError, TypeError):
        return None
    return _fits(MERGED, merged)


def _utc(value: str) -> str:
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_checks(call: Call, commit: str) -> Optional[List[Dict[str, Any]]]:
    """The newest result of every check on one commit, or None when the list is not whole."""
    value = call("gitea.commit.status.read", "--sha", commit)
    try:
        statuses = value["statuses"]
        if type(statuses) is not list or type(value["total_count"]) is not int \
                or value["sha"] != commit or value["total_count"] != len(statuses):
            return None
        found = [{"id": item["id"], "commit": commit, "name": item["context"], "state": item["status"],
                  "at": _utc(item["updated_at"])} for item in statuses]
    except (KeyError, TypeError, ValueError, AttributeError):
        return None
    return _fits(UPSTREAM["checks"], found)


def read_required(call: Call) -> Optional[List[str]]:
    """The checks the repository requires now; None when that cannot be read.

    A switch that is not true or false, or a list that is not there, says nothing about
    the requirements. Taking it for "none are required" would drop them.
    """
    value = call("gitea.protection.read")
    answer = _fits({"enable_status_check": "bool", "status_check_contexts": ["text"]}, {
        name: value.get(name) for name in ("enable_status_check", "status_check_contexts")
    } if isinstance(value, dict) else None)
    if answer is None:
        return None
    return sorted(answer["status_check_contexts"]) if answer["enable_status_check"] else []


def live_upstream(call: Call, number: Optional[int], final: Optional[str], manual: Optional[Dict[str, Any]],
                  originals: Tuple[Optional[List[Dict[str, Any]]], Dict[str, str]]) -> Dict[str, Any]:
    """The facts for one judgement. `originals` is the upstream progress log and its files."""
    progress, documents = originals
    return {"schema": UPSTREAM_SCHEMA, "pull_request": None if number is None else read_pull(call, number),
            "required_checks": {"repository": read_required(call), "manual": manual},
            "checks": None if final is None else read_checks(call, final), "progress": progress,
            "originals": documents}


# --- after the merge --------------------------------------------------------------

def lapsed(state: records.State, decision: records.Record, contract: Optional[Dict[str, Any]],
           changed: Sequence[str]) -> List[str]:
    """Why an acceptance does not count, from everything recorded before and after it.

    The result before the merge and the check after it both ask this, with all records, so
    they cannot disagree. A valid approval must have been in force when the owner accepted,
    for the `contract` of the candidate's final commit and for every file it `changed`.
    Taking back a whole approval or its `verify` afterwards ends the acceptance for good,
    whichever approval that names: a new approval allows new work, not the old decision.
    """
    before = records.derive(records.Chain("", 0, None, state.records[:decision.seq - 1], (), "confirmed"))
    # A contract that cannot be read is reported on its own, at both points in time.
    aside = ("WRITES_FROZEN",) if contract is not None else ("WRITES_FROZEN", "CONTRACT_CHANGED")
    problems = ["接受当时的授权不成立: " + item.detail
                for item in records.authorize(before, "verify", contract, decision.at) if item.code not in aside]
    outside = _outside(changed, before.approval)
    if outside:
        problems.append("接受当时的批准不含这些文件: " + ", ".join(outside[:20]))
    later = state.records[decision.seq:]
    if any(record.kind == "revocation" and set(record.body["actions"]) & {"all", "verify"} for record in later):
        problems.append("接受之后撤销过批准，重新批准也不恢复")
    if None in (before.candidate, state.candidate) or before.candidate.id != state.candidate.id:
        problems.append("接受当时没有候选，或之后又登记了别的候选")
    return problems


def check_complete(chain: records.Chain, checkout: Any, merged: Dict[str, Any], now: str, *,
                   level: str = "diagnostic", missing: Tuple[str, ...] = (),
                   originals: Tuple[Optional[List[Dict[str, Any]]], Dict[str, str]] = (None, {})) -> Report:
    """Did the accepted version, and nothing else, reach the main line. `merged` is what
    read_merged gave.

    The accepted conclusion is judged again as it stood when the owner accepted: an
    approval or an exception that ran out later changes nothing. Whatever was written
    afterwards is looked at for a withdrawal. The pull request, CI and the main line of
    that moment are gone and were conditions of the decision. What upstream keeps about
    pinning and pushing (`originals`) is read again, like the records and Git.
    """
    state = records.derive(chain)
    accepted = state.decision
    upstream = {"schema": UPSTREAM_SCHEMA, "pull_request": None,
                "required_checks": {"repository": None, "manual": None}, "checks": None,
                "progress": originals[0], "originals": originals[1]}
    if state.findings:
        check = _Check(state, checkout, upstream, now, level)
        check.findings.extend(Finding(item.code, item.detail, item.position, "记录库") for item in state.findings)
        return check.report("complete", missing)
    late = records._clock_findings(state, now)
    if accepted is None or accepted.body["outcome"] != "accept":
        check = _Check(state, checkout, upstream, now, level)
        code = "DECISION_STALE" if any(item.body["outcome"] == "accept" for item in state.kind("decision")) \
            else "DECISION_MISSING"
        check.stop(code, "本人决定", "合并后没有合法的接受决定", accepted)
        return check.report("complete", missing)
    then = records.derive(records.Chain(chain.project, chain.issue, chain.tip, chain.records[:accepted.seq],
                                        (), "confirmed"))
    check = _Check(then, checkout, upstream, accepted.at, level)
    check.whole = state
    check.findings.extend(Finding(item.code, item.detail, item.position, "授权") for item in late)
    check.history(merged)
    if state.revoked & {"all", "verify"} and "REVOKED" not in {item.code for item in check.findings}:
        check.stop("REVOKED", "批准", "现在的批准已经撤销")
    return check.report("complete", missing)


def terminal_reason(report: Report) -> Optional[str]:
    """Why the terminal tool skips an Issue; None when it may write completed."""
    codes = {finding.code for finding in report.findings}
    if codes & UNJUDGED:
        return "acceptance-records-unavailable"
    if report.level != "formal":
        return "acceptance-diagnostic-only"
    if "CONTRACT_CHANGED" in codes:  # makes the acceptance stale as well, but says more
        return "acceptance-declaration-changed"
    if codes & {"DECISION_MISSING", "DECISION_STALE"}:
        return "acceptance-undecided"
    if "MERGE_MISMATCH" in codes:
        return "acceptance-tree-mismatch"
    return "acceptance-undecided" if codes or report.verdict != "pass" else None


def settlement_for(state: records.State, merge_commit: str, merge_tree: str,
                   original_commit: str) -> Optional[records.Record]:
    """The owner's newest settlement, when it names exactly this merge and allows the label."""
    found = state.kind("settlement")
    if not found:
        return None
    body = found[-1].body
    named = (body["merge_commit"], body["merge_tree"], body["original_commit"])
    return found[-1] if named == (merge_commit, merge_tree, original_commit) and body["allow_terminal"] else None


# --- small comparisons -----------------------------------------------------------

def _outside(changed: Sequence[str], approval: Optional[records.Record]) -> List[str]:
    """The changed files that an approval does not cover."""
    return [] if approval is None else [
        path for path in changed if not records.inside(path, approval.body["paths"])]


def _same(one: Any, other: Any) -> bool:
    """Equal as recorded; Python would take true and 1 for the same."""
    return records.canonical(one) == records.canonical(other)


def _failed(assertion: Dict[str, Any]) -> bool:
    return not _same(assertion["expected"], assertion["actual"])


def _short(value: Any) -> Any:
    """A field of an upstream original, bounded for output. Anything else is left out."""
    if value is None or type(value) in (bool, int):
        return value
    return records.printable(value, 80) if type(value) is str else None


def _place(value: Any) -> Any:
    """An address for output, without what it may carry to get in."""
    return records.plain_location(value) if type(value) is str else value


def _part(value: Any, *names: str) -> Optional[Dict[str, Any]]:
    return {name: _short(value.get(name)) for name in names} if isinstance(value, dict) else None


# What identifies a running instance, and what the parts of a result rest on.
SEEN = {"instance": "实例标识", "account": "运行账户", "started_at": "启动时间"}
BASIS = {"criteria_sha256": "判据", "driver_sha256": "驱动", "executor_sha256": "执行器",
         "sample_sha256": "样本数据", "environment_sha256": "环境"}


@dataclass
class _Judged:
    """The cases of one run, judged against the frozen expectations."""

    findings: List[Finding]
    cases: List[Dict[str, Any]]

    @property
    def outcomes(self) -> set:
        return {entry["outcome"] for entry in self.cases}


class _Check:
    """Collects what does not hold. Each method judges one group of facts."""

    def __init__(self, state: records.State, checkout: Any, upstream: Dict[str, Any], now: str, level: str) -> None:
        self.state, self.checkout, self.now, self.level = state, checkout, now, level
        self.whole = state  # after the merge, everything recorded since the decision as well
        self.upstream = _typed(UPSTREAM, UPSTREAM_SCHEMA, upstream, "上游事实")
        self.repository, self.path = checkout.repository, checkout.repository.repo
        self.main = checkout.main()  # read once, so that every comparison means the same commit
        # A log with a gap could lack the very line that withdraws something, so it counts as unread.
        progress = self.upstream["progress"]
        whole = progress is not None and [line["seq"] for line in progress] == list(range(1, len(progress) + 1))
        self.progress: Optional[List[Dict[str, Any]]] = progress if whole else None
        self.findings: List[Finding] = []
        self.pushes: List[Dict[str, Any]] = []
        self.cases: List[Dict[str, Any]] = []
        self.verdict: Optional[str] = None
        self.run_verdict: Optional[str] = None  # what the run itself showed, whatever version it tested
        self.candidate = state.candidate
        self.absent: List[str] = []  # Git objects the candidate needs and this repository lacks
        self.contract: Optional[Dict[str, Any]] = None  # at the candidate's final commit
        self.changed: Sequence[str] = ()  # files of the candidate, once they could be listed
        self.tree: Optional[str] = None  # what merging the candidate gives, computed here
        self.versions: List[Tuple[records.Record, Optional[Dict[str, Any]]]] = []
        self.frozen: Optional[records.Record] = None
        self.content: Optional[Dict[str, Any]] = None
        self.artifact: Optional[records.Record] = None
        self.run: Optional[records.Record] = None
        self.registered_base: Optional[str] = None  # set after the merge, when main holds the candidate

    def stop(self, code: str, subject: str, detail: str, record: Optional[records.Record] = None) -> None:
        self.findings.append(Finding(code, detail, None if record is None else record.seq, subject))

    def report(self, stage: str, missing: Tuple[str, ...]) -> Report:
        content = self.content or {}
        limits = content.get("exploration_runs"), content.get("exploration_minutes")
        return Report(stage, self.level, tuple(missing), tuple(self.findings), self.verdict, {
            "project": self.checkout.project, "issue": self.checkout.issue,
            "candidate": self.candidate and self.candidate.id, "artifact": self.artifact and self.artifact.id,
            "criteria": self.frozen and self.frozen.id, "run": self.run and self.run.id,
            "run_verdict": self.run_verdict,
            "decision": self.state.decision and self.state.decision.body["outcome"],
            "pushes": self.pushes, "cases": self.cases,
            "exceptions": sorted({entry["exception"] for entry in self.cases if entry["exempted"]}),
            # Exploring is allowed only while both limits are written down.
            "exploration": None if None in limits else {"runs": limits[0], "minutes": limits[1]}})

    def latest(self, kind: str, code: str) -> Optional[records.Record]:
        """The newest record of a kind. One that contradicts another record is no evidence."""
        found = self.state.kind(kind)
        if not found:
            return None
        self.undisputed(found[-1], code)
        return found[-1]

    def undisputed(self, record: records.Record, code: str) -> None:
        for conflict in self.state.conflicts:
            if conflict["code"] is None and record.seq in conflict["records"]:
                self.stop(code, f"{record.kind} {record.id}", conflict["detail"], record)

    # -- authorization ------------------------------------------------------------

    def authorized(self, *, decided: bool) -> bool:
        """Whether the rest can be judged. What is not allowed any more is reported."""
        final = None
        if self.candidate is not None:
            body = self.candidate.body
            final = body["final_commit"]
            self.absent = self.absent_objects(
                body["first_push_commit"], body["backfill_commit"], body["base_commit"], final,
                *(item["commit"] for item in body["later_commits"]))
        contract = self.contract = self.checkout.contract(final)
        for item in records.authorize(self.state, "verify", contract, self.now):
            if decided and item.code == "WRITES_FROZEN":
                continue  # the decision freezes new runs, not reading the result
            if item.code == "CONTRACT_CHANGED" and contract is None and self.absent:
                continue  # it could not be read because of the objects that are reported below
            self.findings.append(Finding(item.code, item.detail, item.position, "授权"))
        return not (UNJUDGED | {"NO_APPROVAL"}) & {item.code for item in self.findings}

    def absent_objects(self, *commits: str) -> List[str]:
        present, absent = [], []
        for commit in dict.fromkeys(commits):
            found = self.repository.run("cat-file", "-e", commit + "^{commit}", allowed=(0, 1, 128))
            (absent if found.returncode else present).append(commit)
        if present:
            listed = self.repository.run("rev-list", "--objects", "--no-walk", "--no-object-names",
                                         "--missing=print", *present, allowed=(0, 128))
            absent.extend(line[1:] for line in listed.stdout.split() if line.startswith("?"))
            if listed.returncode and not absent:
                absent.append("Git 列不出这些提交的全部对象")
        return absent

    def common(self) -> None:
        self.read_criteria()
        self.judge_candidate()
        self.judge_criteria()
        self.judge_artifact()

    def history(self, merged: Dict[str, Any]) -> None:
        """The accepted version judged from records and Git, then the commit that merged it."""
        final, merge_commit = None, merged["commit"]
        if self.candidate is not None:
            body = self.candidate.body
            final, self.registered_base = body["final_commit"], body["base_commit"]
            self.absent = self.absent_objects(
                body["first_push_commit"], body["backfill_commit"], body["base_commit"], final, merge_commit,
                *(item["commit"] for item in body["later_commits"]))
        self.contract = self.checkout.contract(final)
        for item in records.authorize(self.state, "verify", self.contract, self.now):
            if item.code != "WRITES_FROZEN":  # the decision freezes writing, not the history
                self.findings.append(Finding(item.code, item.detail, item.position, "授权"))
        if (UNJUDGED | {"NO_APPROVAL"}) & {item.code for item in self.findings}:
            return
        self.read_criteria()
        for name in self.absent:
            self.stop("OBJECT_MISSING", name, "本地没有这个 Git 对象")
        if self.candidate is None:
            self.stop("DECISION_STALE", "候选", "没有登记过候选")
        else:
            self.transfers()
            self.first_push()
            self.merged_pull(merged)
            self.only_pull()
            if not self.absent:
                self.granted_paths()
                self.backfill()
                self.later_commits()
                self.integration()
        self.judge_criteria()
        self.judge_artifact()
        self.judge_run()
        self.preview()
        self.decision()
        if not self.absent:
            self.merge(merge_commit)

    def merged_pull(self, merged: Dict[str, Any]) -> None:
        """What was merged is the pull request of the accepted candidate, at its final commit."""
        body = self.candidate.body
        facts = {"编号": (merged["number"], body["pr_number"]), "分支": (merged["branch"], self.candidate.branch),
                 "最终提交": (merged["head"], body["final_commit"]),
                 "目标分支": (merged["target_branch"], self.state.approval.body["target_branch"])}
        problems = [f"{label}是 {seen}，应当是 {item}" for label, (seen, item) in facts.items() if seen != item]
        if problems:
            self.stop("PR_MISMATCH", f"PR {body['pr_number']}", "合并的不是候选: " + "；".join(problems), self.candidate)

    def merge(self, merge_commit: str) -> None:
        """An ordinary merge commit: the registered main line first, then the accepted commit."""
        commit = self.repository.commit(merge_commit)
        body = self.candidate.body if self.candidate is not None else None
        parents = None if body is None else (body["base_commit"], body["final_commit"])
        problems = []
        if commit.parents != parents:
            problems.append("两个父提交应当依次是登记的主干和最终提交，只能用普通合并提交合入")
        if commit.tree != self.state.decision.body["merge_tree"]:
            problems.append("文件树和接受的合并结果树不同")
        if problems:
            self.stop("MERGE_MISMATCH", merge_commit, "；".join(problems), self.state.decision)

    # -- upstream facts and the candidate -------------------------------------------

    def judge_candidate(self) -> None:
        if self.candidate is None:
            self.stop("H0_UNVERIFIED", "候选", "没有登记候选，首推、回填和 PR 都没有依据")
            return
        self.transfers()
        self.first_push()
        self.pull_request()
        self.only_pull()
        self.required_checks()
        self.base()
        for name in self.absent:
            self.stop("OBJECT_MISSING", name, "本地没有这个 Git 对象")
        if self.absent:
            return
        try:
            self.granted_paths()
            self.backfill()
            self.later_commits()
            self.integration()
        except GitError as exc:
            if exc.code != "GIT_OBJECT_DENIED":
                raise
            self.stop("OBJECT_MISSING", self.candidate.body["final_commit"], f"核对需要的 Git 对象读不全: {exc}")

    def original(self, reference: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], str]:
        """The content of an upstream original, or None and why it cannot be used."""
        location = _place(reference["location"])
        text = self.upstream["originals"].get(reference["location"])
        if text is None:
            return None, f"读不到原件 {location}"
        data = text.encode("utf-8")
        if hashlib.sha256(data).hexdigest() != reference["sha256"]:
            return None, f"原件 {location} 和登记的摘要不同"
        try:
            value = records.strict_json(data)
        except records.InputError:
            value = None
        return (value, "") if isinstance(value, dict) else (None, f"原件 {location} 不是 JSON 对象")

    def first_push(self) -> None:
        """Upstream verified exactly the commit that was pushed first, and never took it back."""
        body = self.candidate.body
        evidence, first = body["first_push_evidence"], body["first_push_commit"]
        value, problem = self.original(evidence["original"])
        problems = [problem] if value is None else []
        if value is not None:
            if value.get("commit") != first:
                problems.append(f"核验的是 {_short(value.get('commit'))}，首推的是 {first}")
            expected = {"issue": self.candidate.issue, "branch": self.candidate.branch, "round": evidence["round"]}
            problems.extend(f"原件里的 {name} 对不上" for name, item in expected.items()
                            if type(value.get(name)) is not type(item) or value[name] != item)
            if body["pr_url"] != f"{value.get('repository')}/pulls/{body['pr_number']}":
                problems.append("原件里的 repository 对不上")
        problems.extend(self.outdated(evidence["round"], value))
        if problems:
            self.stop("H0_UNVERIFIED", first, "；".join(problems), self.candidate)

    def outdated(self, number: int, value: Optional[Dict[str, Any]]) -> List[str]:
        """The round was the newest one when its commit was pushed, and it was never withdrawn.

        A new writer or a main line that moved in between ends a round. An earlier push may
        have ended without writing anything; what counts is the call that made the transfer.
        """
        if self.progress is None:
            return ["读不到完整的上游进度记录，证明不了首推时有效、之后没有撤回"]
        problems = []
        if any(line["step"] == "withdraw_candidate" and line.get("round") == number for line in self.progress):
            problems.append(f"第 {number} 轮核验已经撤回")
        calls = [fact for fact in self.pushes if fact["step"] == "first_push"]
        push = next((fact for fact in calls if fact["outcome"] == "published"), calls[-1])
        index = next((index for index, line in enumerate(self.progress)
                      if (line.get("call"), line["outcome"]) == (push["call"], "started")), None)
        if index is None:
            return problems  # reported with the receipt: upstream never announced this call
        rounds = [line.get("round") for line in self.progress[:index]
                  if (line["step"], line["outcome"]) == ("pin_candidate", "done")]
        if self.progress[index].get("round") != number or not rounds or rounds[-1] != number:
            problems.append(f"第 {number} 轮不是首推时最新的一轮")
        if value is not None and value.get("session") != self.progress[index]["session"]:
            problems.append("核验和首推的写者不同，这一轮作废")
        if value is not None and push["outcome"] == "published" and (
                push["main"] is None or value.get("main") != push["main"]):
            problems.append("核验和首推时的主干不同，这一轮作废")
        return problems

    def transfers(self) -> None:
        body = self.candidate.body
        first, backfill = body["first_push_commit"], body["backfill_commit"]
        for label, key, commit, previous in (("首推", "first", first, None), ("回填", "backfill", backfill, first)):
            problem = self.pushed(key + "_push", body["push_receipts"][key], commit, previous)
            if problem:
                self.stop("PUSH_UNPROVEN", f"{label} {commit}", problem, self.candidate)

    def pushed(self, step: str, attempts: List[Dict[str, Any]], commit: str, previous: Optional[str] = None) -> str:
        """Why the attempts do not prove that this commit was transferred; empty when they do.

        The last attempt counts. When it transferred nothing because the remote already had
        the commit, an earlier original has to prove the transfer. `previous` is what the
        remote must have held before, when that is known.
        """
        facts = [self.receipt(step, attempt, commit, previous) for attempt in attempts]
        self.pushes.extend(facts)
        proven = any(fact["outcome"] == "published" for fact in facts)
        if facts[-1]["outcome"] == "published" or (facts[-1]["outcome"] == "no-transfer" and proven):
            return ""
        return facts[-1]["problem"] or "这次没有传输，也没有之前那次传输的原件"

    def receipt(self, step: str, reference: Dict[str, Any], commit: str, previous: Optional[str]) -> Dict[str, Any]:
        """One receipt and the facts it states, each kept apart from the others."""
        fact: Dict[str, Any] = {
            "call": reference["call"], "step": step, "commit": commit, "outcome": "unproven", "problem": "",
            "code": None, "transport": None, "possible_write": None, "remote_known": None, "remote": None,
            "main": None, "ledger": None, "first_error": None}
        value, problem = self.original(reference["original"])
        if value is None:
            return {**fact, "problem": records.printable(problem)}
        push = value.get("push")
        stated = push if isinstance(push, dict) else value
        fact.update(code=_short(value.get("code")), transport=_short(stated.get("write_status")),
                    possible_write=_short(stated.get("possible_write")), remote=_short(stated.get("observed_remote_head")),
                    remote_known=_short(stated.get("remote_known", "observed_remote_head" in stated)),
                    main=_short(value.get("main")), ledger=_part(stated.get("ledger"), "status", "code"),
                    first_error=_part(stated.get("first_error"), "stage", "code"))
        announced, problems = self.call(step, reference, commit, value.get("status") == "PASS")
        if value.get("status") != "PASS":
            problems.append(self.failure(fact))
        elif announced is not None:
            problems.extend(self.mismatches(value, announced, commit))
            if previous is not None and value.get("code") == "PUBLISHED" and value.get("previous_head") != previous:
                problems.append(f"推之前的远端版本不是 {previous}")
        if problems:
            return {**fact, "problem": records.printable("；".join(problems))}
        return {**fact, "outcome": "published" if value["code"] == "PUBLISHED" else "no-transfer"}

    def call(self, step: str, reference: Dict[str, Any], commit: str,
             succeeded: bool) -> Tuple[Optional[Dict[str, Any]], List[str]]:
        """What upstream announced before this call, and whether the receipt came from it."""
        if self.progress is None:
            return None, ["读不到完整的上游进度记录，证明不了回执属于这次调用"]
        lines = [line for line in self.progress if line.get("call") == reference["call"]]
        announced = next((line for line in lines if line["outcome"] == "started"), None)
        if announced is None:
            return None, ["上游没有登记过这次调用"]
        expected = {"step": step, "entry": PUSH_OPERATION, "project": self.checkout.project,
                    "branch": self.candidate.branch, "expected_head": commit}
        problems = [f"登记的调用里 {name} 对不上" for name, item in expected.items() if announced.get(name) != item]
        returned = "done" if succeeded else "failed"
        if not any((line["step"], line["outcome"], line.get("receipt_sha256"))
                   == (step, returned, reference["original"]["sha256"]) for line in lines):
            problems.append("回执不是上游记下的这次调用的结果")
        return announced, problems

    @staticmethod
    def failure(fact: Dict[str, Any]) -> str:
        """A push that ended with an error, in words that suggest nothing."""
        ledger = (fact["ledger"] or {}).get("status")
        parts = ["推送没有以成功结束"]
        if fact["first_error"]:
            parts.append(f"第一个错误在 {fact['first_error']['stage']}，是 {fact['first_error']['code']}")
        if fact["transport"] == "PUBLISHED":
            parts.append("已经写入，之后的检查失败")
        elif fact["remote"] == fact["commit"]:
            parts.append("远端已是这个版本，但没有本次传输的证明")
        if ledger in ("FAILED", "UNKNOWN"):
            parts.append(f"写者记账也没有成功，状态 {ledger}")
        return "，".join(parts)

    def mismatches(self, value: Dict[str, Any], announced: Dict[str, Any], commit: str) -> List[str]:
        """Fields of a successful receipt that do not belong to the announced push."""
        transferred = value.get("code") == "PUBLISHED"
        expected = {
            "operation": PUSH_OPERATION, "project": self.checkout.project, "branch": self.candidate.branch,
            "session": announced["session"], "expected_head": commit, "head": commit, "pushed_head": commit,
            "observed_remote_head": commit, "code": "PUBLISHED" if transferred else "NOOP",
            "write_status": "PUBLISHED" if transferred else "NOOP", "possible_write": transferred,
            "guard_executed": transferred,
            "previous_head": announced.get("previous_head") if transferred else commit}
        return [f"回执的 {name} 对不上" for name, item in expected.items()
                if type(value.get(name)) is not type(item) or value.get(name) != item]

    def pull_request(self) -> None:
        body, pull = self.candidate.body, self.upstream["pull_request"]
        name = f"PR {body['pr_number']}"
        if pull is None:
            self.stop("PR_MISMATCH", name, "现场读不到这个 PR", self.candidate)
        else:
            facts = {
                "编号": (pull["number"], body["pr_number"]), "地址": (pull["url"], body["pr_url"]),
                "分支": (pull["branch"], self.candidate.branch), "最终提交": (pull["head_commit"], body["final_commit"]),
                "目标分支": (pull["target_branch"], self.state.approval.body["target_branch"]),
                "状态": ("merged" if pull["merged"] else pull["state"], "open")}
            problems = [f"{label}是 {_place(seen)}，应当是 {_place(item)}"
                        for label, (seen, item) in facts.items() if seen != item]
            if problems:
                self.stop("PR_MISMATCH", name, "；".join(problems), self.candidate)

    def only_pull(self) -> None:
        """Reading a pull request by its number shows that it exists, not that it is the only one.

        So every creation upstream wrote down has to be accounted for: a call of its own, that
        started, then was done in the same session, and gave this number.
        """
        body = self.candidate.body
        calls: Dict[Optional[str], List[Dict[str, Any]]] = {}
        for line in self.progress or ():  # in the order it was written
            calls.setdefault(line.get("call"), []).append(line)
        creations = {call: lines for call, lines in calls.items()
                     if any(line["step"] == "create_pull" for line in lines)}
        if not creations or None in creations or not all(
                [(line["step"], line["outcome"], line["session"]) for line in lines]
                == [("create_pull", outcome, lines[0]["session"]) for outcome in ("started", "done")]
                and lines[1].get("pr_number") == body["pr_number"] for lines in creations.values()):
            self.stop("PR_UNPROVEN", f"PR {body['pr_number']}", "上游的创建记录证明不了这是唯一的 PR", self.candidate)

    def required_checks(self) -> None:
        """The newest result of every required check on the final commit is a success."""
        final = self.candidate.body["final_commit"]
        repository, manual = (self.upstream["required_checks"][name] for name in ("repository", "manual"))
        if repository is None and manual is None:
            self.stop("CI_MISSING", "必需检查", "读不到仓库现在的要求，也没有登记的人工读回证据")
        elif None not in (repository, manual) and set(repository) != set(manual["checks"]):
            self.stop("CI_MISSING", "必需检查", "仓库现在的要求和登记的人工读回证据冲突")
        required = {*self.state.approval.body["required_checks"], *(repository or ()),
                    *(manual["checks"] if manual else ())}
        if self.upstream["checks"] is None:
            self.stop("CI_MISSING", final, "读不到检查结果")
            return
        for name in sorted(required):
            results = [item for item in self.upstream["checks"] if (item["commit"], item["name"]) == (final, name)]
            newest = max(results, key=lambda item: (item["at"], item["id"]), default=None)
            if newest is None:
                self.stop("CI_MISSING", name, f"在最终提交 {final} 上没有结果")
            elif newest["state"] != "success":
                self.stop("CI_MISSING", name, f"在最终提交 {final} 上最新一次是 {newest['state']}")

    def base(self) -> None:
        base, pull = self.candidate.body["base_commit"], self.upstream["pull_request"]
        seen = {"本地已取回的主干": self.main}
        if pull is not None:
            seen["PR 现场的 base"] = pull["base_commit"]
        problems = [f"{name}是 {commit}" for name, commit in seen.items() if commit != base]
        if problems:
            self.stop("BASE_MOVED", base, "候选登记的主干不是现在的主干: " + "，".join(problems), self.candidate)

    @property
    def integrated_main(self) -> str:
        """The main line whose own commits are not the candidate's: the registered one when
        the live pull request confirms it, else the one that was fetched here. After the
        merge only the registered one says what the candidate brought."""
        if self.registered_base is not None:
            return self.registered_base
        base, pull = self.candidate.body["base_commit"], self.upstream["pull_request"]
        return base if pull is not None and pull["base_commit"] == base else self.main

    def granted_paths(self) -> None:
        self.changed = self.checkout.changed_paths(self.candidate.body["final_commit"], self.integrated_main)
        outside = _outside(self.changed, self.state.approval)
        if outside:
            self.stop("PATH_OUTSIDE_GRANT", self.candidate.body["final_commit"],
                      "超出批准范围: " + ", ".join(outside[:20]), self.state.approval)

    def backfill(self) -> None:
        """Only the address and the status of the Summary change between first push and backfill."""
        body = self.candidate.body
        first, backfill = body["first_push_commit"], body["backfill_commit"]
        problems = []
        if self.repository.commit(backfill).parents != (first,):
            problems.append("唯一的父提交不是首推版本")
        else:
            problems.extend(self.backfill_changes(first, backfill))
        if not self.repository.ancestor(backfill, body["final_commit"]):
            problems.append("最终提交的历史里没有它")
        if problems:
            self.stop("BACKFILL_INVALID", backfill, "；".join(problems), self.candidate)

    def backfill_changes(self, first: str, backfill: str) -> List[str]:
        issue, pull = self.candidate.issue, self.upstream["pull_request"]
        try:
            path, before = committed_summary(self.path, issue, first)
            _, after = committed_summary(self.path, issue, backfill)
            was, now = parse_front_matter(before), parse_front_matter(after)
        except ContractError:
            return ["读不出这张票的 Summary"]
        raw = self.repository.run("diff-tree", "-r", "-z", "--raw", "--no-renames", "--no-commit-id",
                                  first, backfill, "--").stdout.split("\0")
        changed = {name: meta[1:].split(" ") for meta, name in zip(raw[0::2], raw[1::2])}
        problems = []
        others = sorted(set(changed) - {path})
        if others:
            problems.append("还改了 " + ", ".join(others[:5]))
        if path in changed and (changed[path][0] != changed[path][1] or changed[path][4] != "M"):
            problems.append("Summary 的文件类型变了")
        if was.get("pr_url") or now.get("pr_url") != (pull["url"] if pull else self.candidate.body["pr_url"]):
            problems.append("PR 地址不是这个 PR 的")
        if (was.get("status"), now.get("status")) != ("approved", "pr-open"):
            problems.append("状态没有由 approved 变成 pr-open")
        old, new = before.split("\n"), after.split("\n")
        front = old.index("---", 1)
        fields = {number: match[1] for number, line in enumerate(old[:front])
                  if (match := re.match(r"(pr_url|status):", line))}
        # A changed line holds its field and nothing else. The parser also breaks lines at
        # separators that this comparison would not see.
        if len(old) != len(new) or any(
                number not in fields or line != f"{fields[number]}: {now.get(fields[number])}"
                for number, line in enumerate(new) if line != old[number]):
            problems.append("Summary 改了别的内容")
        return problems

    def later_commits(self) -> None:
        """Every commit after the backfill that did not come from main has a reason and a receipt."""
        body = self.candidate.body
        actual = self.repository.text("rev-list", "--topo-order", "--reverse", body["final_commit"],
                                      "^" + body["backfill_commit"], "^" + self.integrated_main).splitlines()
        registered = {item["commit"]: item for item in body["later_commits"]}
        for commit in actual:
            if commit not in registered:
                self.stop("UNATTRIBUTED_COMMIT", commit, "回填之后的这笔提交没有登记来由", self.candidate)
        for commit, item in registered.items():
            announced = next((line for line in self.progress or ()
                              if line.get("call") == item["receipt"]["call"] and line["outcome"] == "started"), {})
            # One push can carry several commits; its receipt names the last of them.
            head = announced.get("expected_head")
            if commit not in actual:
                problem = "登记的提交不在回填之后的历史里"
            elif head in registered and self.repository.ancestor(commit, head):
                problem = self.pushed("later_push", [item["receipt"]], head)
            else:
                problem = self.pushed("later_push", [item["receipt"]], commit)
            if problem:
                self.stop("UNATTRIBUTED_COMMIT", commit, problem, self.candidate)

    def integration(self) -> None:
        body = self.candidate.body
        final, base = body["final_commit"], body["base_commit"]
        try:
            self.tree = self.repository.merge_tree(final, base)
        except GitError as exc:
            if exc.code != "MERGE_CONFLICT":
                raise
            self.stop("INTEGRATION_NEEDED", final, f"和主干 {base} 合并有冲突", self.candidate)
            return
        if self.tree != body["merge_tree"]:
            self.stop("MERGE_TREE_MISMATCH", body["merge_tree"], f"重新算出的合并结果树是 {self.tree}", self.candidate)
        if self.tree != self.repository.commit(final).tree:
            self.stop("INTEGRATION_NEEDED", final, f"合并结果树 {self.tree} 和最终提交的树不同", self.candidate)

    # -- criteria --------------------------------------------------------------------

    def file_digest(self, commit: str, path: str) -> Optional[str]:
        try:
            return hashlib.sha256(committed_bytes(self.path, commit, path)).hexdigest()
        except ContractError:
            return None

    def read_criteria(self) -> None:
        """Every frozen version, read from the commit the owner signed."""
        found = self.state.kind("criteria")
        for record in found:
            content, body = None, record.body
            try:
                data = committed_bytes(self.path, body["commit"], body["criteria_path"])
                if hashlib.sha256(data).hexdigest() == body["criteria_sha256"]:
                    content = parse_criteria(data)
            except ContractError:
                if self.absent_objects(body["commit"]):
                    self.stop("OBJECT_MISSING", body["commit"], "读不到冻结判据的提交", record)
            except records.InputError:
                # Nothing was ever judged by an older file that cannot be read.
                if record is found[-1]:
                    raise
            self.versions.append((record, content))
        if self.versions:
            self.frozen, self.content = self.versions[-1]

    def judge_criteria(self) -> None:
        if self.frozen is None:
            self.stop("CRITERIA_CHANGED", "判据", "没有冻结的判据")
            return
        self.undisputed(self.frozen, "CRITERIA_CHANGED")
        body = self.frozen.body
        declared = self.state.approval.body["declaration"]["criteria"]
        if body["criteria_path"] != declared:
            self.stop("CRITERIA_CHANGED", body["criteria_path"], f"批准的声明写的是 {declared}", self.frozen)
        if self.content is None:
            self.stop("CRITERIA_CHANGED", body["criteria_path"], "冻结的提交里读不出摘要相同的判据", self.frozen)
        elif self.content["driver"] != body["driver_path"]:
            self.stop("CRITERIA_CHANGED", body["driver_path"], f"判据写的驱动是 {self.content['driver']}", self.frozen)
        if self.candidate is not None:
            for path, digest in ((body["criteria_path"], body["criteria_sha256"]),
                                 (body["driver_path"], body["driver_sha256"])):
                if self.file_digest(self.candidate.body["final_commit"], path) != digest:
                    self.stop("CRITERIA_CHANGED", path, "最终提交里的内容和冻结的摘要不同", self.frozen)
        self.independence()
        self.removals()

    def independence(self) -> None:
        """Whoever approved the criteria took no part in the design or the implementation.

        Who took part is read where the criteria were frozen and again in the final commit,
        so neither an old binding nor a later change of roles can hide a participant.
        """
        body, planners, implementers = self.frozen.body, set(), set()
        commits = [body["commit"]] + ([] if self.candidate is None else [self.candidate.body["final_commit"]])
        problems = []
        for commit in dict.fromkeys(commits):
            roles = self.roles(commit)
            if roles is None:
                problems.append(f"提交 {commit} 的 Summary 没有绑定认得出的 roles，证明不了谁出的方案")
            else:
                planners.add(roles["planner"])
                implementers.add(roles["implementer"])
        approver = body["approver_provider"].strip().lower()
        if approver == records.OWNER:
            if not body["exception"] or len(planners | implementers) < 2:
                problems.append("负责人本人核定只用于两家都参与过的情形，而且要写明是例外")
        elif approver not in CRITERIA_APPROVERS:
            problems.append(f"认不出核定方的提供方 {approver}")
        if approver in implementers:
            problems.append(f"核定方 {approver} 就是实现方")
        if approver in planners:
            problems.append(f"核定方 {approver} 就是出方案方")
        if problems:
            self.stop("CRITERIA_NOT_INDEPENDENT", f"criteria {self.frozen.id}", "；".join(problems), self.frozen)

    def roles(self, commit: str) -> Optional[Dict[str, str]]:
        try:
            _, text = committed_summary(self.path, self.checkout.issue, commit)
            roles = parse_front_matter(text).get("roles")
        except ContractError:
            return None
        # Another spelling of a provider would not be recognized as the same one.
        known = isinstance(roles, dict) and all(roles.get(name) in PROVIDERS for name in ("planner", "implementer"))
        return roles if known else None

    def removals(self) -> None:
        """Whatever an earlier version held and the current one does not was named by the owner."""
        if self.content is None:
            return
        for index, (record, older) in enumerate(self.versions[:-1]):
            if older is None:
                continue
            named = {(item["scenario"], item["case"]) for later, _ in self.versions[index + 1:]
                     for item in later.body["removed"]}
            for scenario, case in sorted(_held(older) - _held(self.content)):
                subject = f"{scenario} {case}"
                if not {(scenario, None), (scenario, case)} & named \
                        and subject not in {item.subject for item in self.findings}:
                    self.stop("SCENARIO_REMOVED", subject, f"criteria {record.id} 里有，现在没有，也没有写明原因",
                              self.frozen)

    # -- artifact, instance and preview ------------------------------------------------

    def judge_artifact(self) -> None:
        self.artifact = self.latest("artifact", "ARTIFACT_MISMATCH")
        if self.artifact is None:
            self.stop("ARTIFACT_MISMATCH", "制品", "没有制品记录")
            return
        if self.candidate is None:
            return
        name, body = f"artifact {self.artifact.id}", self.artifact.body
        final = self.candidate.body["final_commit"]
        if body["source_commit"] != final:
            self.stop("ARTIFACT_MISMATCH", name, f"来源提交是 {body['source_commit']}，应当是 {final}", self.artifact)
        if self.tree is not None and body["source_tree"] != self.tree:
            self.stop("ARTIFACT_MISMATCH", name, f"源码树是 {body['source_tree']}，应当是 {self.tree}", self.artifact)
        if self.absent:
            return  # the files below could not be read for that reason
        for item in body["inputs"]:
            if self.file_digest(final, item["path"]) != item["sha256"]:
                self.stop("ARTIFACT_MISMATCH", item["path"], "登记的摘要和源码树里的内容不同", self.artifact)
        for path in (self.content or {}).get("build_inputs", ()):
            if path not in {item["path"] for item in body["inputs"]}:
                self.stop("ARTIFACT_MISMATCH", path, "判据登记了这个构建输入，制品记录里没有", self.artifact)

    def commit_of(self, record: records.Record) -> Optional[str]:
        """The final commit of the candidate a run or a preview belongs to."""
        named = self.state.find("candidate", record.body["candidate"])
        return None if named is None else named.body["final_commit"]

    def content_of(self, digest: str) -> Dict[str, Any]:
        """The criteria a record was made with; the current ones when those are unknown."""
        return next((content for record, content in reversed(self.versions)
                     if content is not None and record.body["criteria_sha256"] == digest), self.content or {})

    def instance_problems(self, instance: Dict[str, Any], artifact: str, config: Optional[Dict[str, Any]]) -> List[str]:
        """The running process is the one that was launched, with this artifact and configuration."""
        launch, process = instance["launch"], instance["process"]
        problems = [f"{label}和启动记录不同" for name, label in SEEN.items() if launch[name] != process[name]]
        if process["artifact_sha256"] != artifact:
            problems.append("实例里的制品摘要和制品记录不同")
        if config is not None and process["config_sha256"] != config["sha256"]:
            problems.append("实例的配置不是判据登记的那份")
        return problems

    def preview(self) -> None:
        preview = self.latest("preview", "PREVIEW_MISMATCH")
        if preview is None:
            self.stop("PREVIEW_MISMATCH", "预览", "没有预览记录")
            return
        body, problems = preview.body, []
        config = self.content_of(body["criteria_sha256"]).get("preview_config")
        problems.extend(self.instance_problems(body["instance"], body["artifact_sha256"], config))
        if config is not None and body["config"]["sha256"] != config["sha256"]:
            problems.append("预览的配置不是判据登记的那份")
        if self.run is not None:
            seen = {body["artifact_sha256"], body["instance"]["process"]["artifact_sha256"]}
            if seen != {self.run.body["artifact_sha256"]}:
                problems.append("制品和验收运行的不同")
            if self.commit_of(preview) != self.commit_of(self.run):
                problems.append("候选和验收运行的不同")
            if body["criteria_sha256"] != self.run.body["criteria_sha256"]:
                problems.append("判据和验收运行的不同")
            if body["data_target"]["identity"] == self.run.body["instance"]["database"]["identity"]:
                problems.append("数据目标和验收用的是同一个数据库")
        problems.extend(records.timing_problems("preview", body, preview.at))
        for problem in problems:
            self.stop("PREVIEW_MISMATCH", f"preview {preview.id}", problem, preview)

    # -- calibration and run --------------------------------------------------------------

    def calibrations(self, run: Optional[records.Record]) -> None:
        """Each named defect really appeared, and the named assertion caught it.

        Before a run only the criteria and the driver can be compared.
        """
        for _, case in _cases(self.content, "defect"):
            found = [record for record in self.state.kind("calibration") if record.body["case"] == case["id"]]
            if not found:
                self.stop("CALIBRATION_MISSING", case["id"], "这个 defect 没有校准")
                continue
            self.undisputed(found[-1], "CALIBRATION_STALE")
            self.calibration(found[-1], case, run)

    def calibration(self, record: records.Record, case: Dict[str, Any], run: Optional[records.Record]) -> None:
        body = record.body
        current = {name: self.frozen.body[name] for name in ("criteria_sha256", "driver_sha256")}
        stale = []
        if run is not None:
            current.update({name: run.body[name] for name in BASIS if name not in current})
            held = run.body["instance"]["assumptions"]
            # With two values for one name nothing holds; looking for one of them would find it.
            stale = [f"适用假设 {name} 在运行里有两个值" for name in records.equivocal(held)]
            values = {item["name"]: item["value"] for item in held}
            stale += ["适用假设 " + item["name"] for item in body["assumptions"]
                      if item["name"] not in values or not _same(values[item["name"]], item["value"])]
        stale += [f"适用假设 {name} 在校准里有两个值" for name in records.equivocal(body["assumptions"])]
        stale = [BASIS[name] for name, digest in current.items() if body[name] != digest] + stale
        if stale:
            self.stop("CALIBRATION_STALE", case["id"], "校准以后变了: " + "、".join(stale), record)
            return
        seen, assertions = body["observed_defect"], body["assertions"]
        named = next((index for index, item in enumerate(assertions) if item["id"] == case["assertion"]), len(assertions))
        reason = None
        if seen["status"] in records.UNFINISHED:
            reason = seen["status"]
        elif seen["status"] == "absent" or seen["observation"] != case["observation"]["id"]:
            reason = "defect-absent"
        elif any(map(_failed, assertions[:named])):
            reason = "other-assertion-failed"
        if reason:
            self.stop("CASE_INCONCLUSIVE", case["id"], f"{reason}: 不算抓到错误", record)
        elif named == len(assertions) or not _failed(assertions[named]):
            self.stop("DEFECT_NOT_CAUGHT", case["id"], f"错误出现了，指定断言 {case['assertion']} 没有失败", record)
        elif not _same(assertions[named]["expected"], case["expected"]):
            self.stop("DEFECT_NOT_CAUGHT", case["id"], f"断言 {case['assertion']} 用的预期值不是冻结的那个", record)
        elif assertions[named]["classification"] != case["classification"]:
            self.stop("DEFECT_NOT_CAUGHT", case["id"], f"失败分类是 {assertions[named]['classification']}，"
                      f"应当是 {case['classification']}", record)

    def judge_run(self) -> None:
        run = self.latest("run", "RUN_STALE")
        self.verdict = "incomplete"
        if run is not None and run.writer != records.KEEPER:
            self.stop("SELF_REPORTED", f"run {run.id}", "不是保管账户写入的，只算自测", run)
            return
        if run is None:
            if self.content is not None:
                for _, case in _cases(self.content, "pass", "refusal"):
                    self.stop("CASE_MISSING", case["id"], "没有验收运行")
                self.calibrations(None)
            return
        self.run = run
        body, stale = run.body, []
        if self.candidate is not None and self.commit_of(run) != self.candidate.body["final_commit"]:
            stale.append("候选")
        if self.artifact is not None and body["artifact_sha256"] != self.artifact.body["artifact_sha256"]:
            stale.append("制品")
        frozen = self.frozen.body if self.frozen is not None else body
        other_criteria = [BASIS[name] for name in ("criteria_sha256", "driver_sha256") if body[name] != frozen[name]]
        config = self.content_of(body["criteria_sha256"]).get("acceptance_config")
        for problem in (self.instance_problems(body["instance"], body["artifact_sha256"], config)
                        + records.timing_problems("run", body, run.at)):
            self.stop("INSTANCE_MISMATCH", f"run {run.id}", problem, run)
        if self.content is not None and not other_criteria:
            self.run_verdict = self.conclusion(run)
        if stale or other_criteria:
            # What it showed stays visible, but it is no conclusion about the current version.
            own = f"那次运行自己的结论是 {self.run_verdict}" if self.run_verdict \
                else f"它不是按冻结的判据和驱动跑的，没有重算，记录写的是 {body['verdict']}"
            self.stop("RUN_STALE", f"run {run.id}",
                      "不是当前版本: " + "、".join(stale + other_criteria) + "；" + own, run)
        else:
            self.verdict = self.run_verdict or "incomplete"

    def conclusion(self, run: records.Record) -> str:
        """The verdict of one run by the frozen criteria, compared with the one it recorded."""
        judged = self.judge_cases(run, self.now)
        self.findings.extend(judged.findings)
        self.cases = judged.cases
        before = len(self.findings)
        self.calibrations(run)
        self.proven(run, judged)
        verdict = "incomplete"
        if "failed" in judged.outcomes:
            verdict = "fail"
        elif len(self.findings) == before and judged.outcomes <= {"passed", "exempted"}:
            verdict = "pass"
        self.first_failure(run)
        if verdict != run.body["verdict"]:
            self.stop("VERDICT_MISMATCH", f"run {run.id}", f"记录写的是 {run.body['verdict']}，重算是 {verdict}", run)
        return verdict

    def judge_cases(self, run: records.Record, now: str) -> _Judged:
        """Compare the results of a run with the expectations, never with its own verdict."""
        judged, known = _Judged([], []), set()
        for scenario, case in _cases(self.content, "pass", "refusal"):
            known.add(case["id"])
            entry = {"scenario": scenario["id"], "case": case["id"], "outcome": "missing", "reason": None,
                     "failed": [], "exempted": [], "exception": None}
            judged.cases.append(entry)
            items = [item for item in run.body["results"] if item["case"] == case["id"]]
            if not items:
                judged.findings.append(Finding("CASE_MISSING", "运行里没有这个用例的结果", run.seq, case["id"]))
                continue
            outcomes = {self.judge_item(run, scenario, case, item, entry, judged.findings, now) for item in items}
            entry["outcome"] = next(name for name in ("failed", "inconclusive", "exempted", "passed") if name in outcomes)
            if len(items) > 1:
                judged.findings.append(Finding("CASE_DUPLICATE", f"出现了 {len(items)} 次", run.seq, case["id"]))
                if entry["outcome"] in ("exempted", "passed"):
                    entry["outcome"] = "duplicate"
        for item in run.body["results"]:
            if item["case"] not in known:
                judged.findings.append(Finding(
                    "CASE_INCONCLUSIVE", "version-mismatch: 判据里没有这个用例", run.seq, item["case"]))
                judged.cases.append({"scenario": item["scenario"], "case": item["case"], "outcome": "inconclusive",
                                     "reason": "version-mismatch", "failed": [], "exempted": [], "exception": None})
        return judged

    def judge_item(self, run: records.Record, scenario: Dict[str, Any], case: Dict[str, Any], item: Dict[str, Any],
                   entry: Dict[str, Any], findings: List[Finding], now: str) -> str:
        """One result: "passed", "failed", "exempted" or "inconclusive"."""
        reason = item["status"] if item["scenario"] == scenario["id"] else "version-mismatch"
        if reason != "executed":
            entry["reason"] = reason
            findings.append(Finding("CASE_INCONCLUSIVE", f"{reason}: 没有得出结果", run.seq, case["id"]))
            return "inconclusive"
        wrong = self.wrong(case, item)
        failed = [assertion["id"] for assertion in item["assertions"] if _failed(assertion)]
        if wrong and case["assertion"] not in failed:
            failed.append(case["assertion"])
        exempted: List[str] = []
        if "exception" in item:
            entry["exception"] = item["exception"]
            exempted = self.exempted(run, scenario, case, item["exception"], findings, now)
        remaining = [name for name in failed if name not in exempted]
        # A case can be there twice; what an earlier double showed stays visible.
        entry["failed"].extend(name for name in remaining if name not in entry["failed"])
        entry["exempted"].extend(name for name in failed if name in exempted and name not in entry["exempted"])
        if remaining:
            detail = f"断言 {'、'.join(remaining)} 没有通过" + (": " + "，".join(wrong) if wrong else "")
            findings.append(Finding("CASE_FAILED", detail, run.seq, case["id"]))
            return "failed"
        return "exempted" if len(remaining) != len(failed) else "passed"

    @staticmethod
    def wrong(case: Dict[str, Any], item: Dict[str, Any]) -> List[str]:
        """What the business result shows, whatever the driver's own assertions say."""
        problems = []
        if case["kind"] == "refusal":
            if item["refusal"] != case["refusal"]:
                problems.append(f"应当以 {case['refusal']} 拒绝，实际是 {item['refusal'] or '没有拒绝'}")
            leaked = sorted(set(item["returned"]) & set(case["forbidden"]))
            if leaked:
                problems.append("拒绝了却带出 " + "、".join(leaked))
        elif item["refusal"] is not None:
            problems.append(f"正确操作被拒绝: {item['refusal']}")
        if not _same(item["actual"], case["expected"]):
            problems.append("结果和预期值不同")
        return problems

    def exempted(self, run: records.Record, scenario: Dict[str, Any], case: Dict[str, Any], identifier: str,
                 findings: List[Finding], now: str) -> List[str]:
        """The assertions an exception covers here; none when it does not hold for this case."""
        exception = self.state.find("exception", identifier)
        if exception is None:
            problems = ["没有这份例外"]
        else:
            body = exception.body
            expected = {"criteria_sha256": run.body["criteria_sha256"], "final_commit": self.commit_of(run),
                        "scenario": scenario["id"], "case": case["id"]}
            problems = [f"写明的 {name} 不是这里的" for name, item in expected.items() if body[name] != item]
            if now >= body["expires_at"]:  # both are UTC in one fixed notation
                problems.append(f"已经过期，期限是 {body['expires_at']}")
            problems.extend(conflict["detail"] for conflict in self.state.conflicts
                            if exception.seq in conflict["records"])
        if problems:
            findings.append(Finding("EXCEPTION_INVALID", f"用于 {case['id']}: " + "；".join(problems), run.seq,
                                    f"exception {identifier}"))
            return []
        return exception.body["assertions"]

    def proven(self, run: records.Record, judged: _Judged) -> None:
        """An assertion that never passes on the normal version proves nothing when it fails.

        It passes when the case got the frozen result, not when the driver says so, and an
        exception for it lets the case go but does not make it pass.

        A case that is already reported says why its assertion has no pass; it is not
        reported a second time here.
        """
        cases = {case["id"]: case for _, case in _cases(self.content, "pass", "refusal")}
        passed, doubtful = set(), set()
        for item in run.body["results"]:
            case = cases.get(item["case"])
            for assertion in item["assertions"] if case is not None and item["status"] == "executed" else ():
                # Only the case that owns the assertion froze its expectation. One that was
                # computed on the spot compares the system with itself.
                if assertion["id"] == case["assertion"] and _same(assertion["expected"], case["expected"]) \
                        and not _failed(assertion) and not self.wrong(case, item):
                    passed.add(assertion["id"])
                elif assertion["id"] == case["assertion"] or _failed(assertion):
                    doubtful.add(assertion["id"])
        reported = {name for entry in judged.cases for name in entry["failed"]} | {
            cases[entry["case"]]["assertion"] for entry in judged.cases
            if entry["outcome"] in ("missing", "inconclusive") and entry["case"] in cases}
        for _, case in _cases(self.content, "defect"):
            if case["assertion"] not in (passed - doubtful) | reported:
                self.stop("ASSERTION_UNPROVEN", case["id"],
                          f"指定断言 {case['assertion']} 没有在本次正常运行里执行并通过", run)

    def first_failure(self, run: records.Record) -> None:
        """A later run of the same version names the first one that failed."""
        named = run.body["first_failure"]
        if named is not None and not any(item.id == named and item.seq < run.seq for item in self.state.kind("run")):
            self.stop("FIRST_FAILURE_LOST", f"run {run.id}", f"写明的第一次失败 {named} 不在记录里", run)
            return
        for earlier in self.state.kind("run"):
            if earlier is run or earlier.seq > run.seq or earlier.writer != records.KEEPER \
                    or self.commit_of(earlier) != self.commit_of(run):
                continue
            same = all(earlier.body[name] == run.body[name] for name in ("criteria_sha256", "driver_sha256"))
            if earlier.body["verdict"] == "fail" or (
                    same and "failed" in self.judge_cases(earlier, earlier.at).outcomes):
                if run.body["first_failure"] != earlier.id:
                    self.stop("FIRST_FAILURE_LOST", f"run {run.id}", f"没有写明第一次失败的运行 {earlier.id}", run)
                return

    # -- the owner's decision ---------------------------------------------------------------

    def decision(self) -> None:
        """Only the newest decision counts, and only for the version and run it names."""
        decision = self.state.decision
        if not any(record.body["outcome"] == "accept" for record in self.state.kind("decision")):
            self.stop("DECISION_MISSING", "本人决定", "还没有接受决定")
            return
        body, name = decision.body, f"decision {decision.id}"
        self.undisputed(decision, "DECISION_STALE")
        if body["outcome"] != "accept":
            self.stop("DECISION_STALE", name, f"接受之后又决定 {body['outcome']}", decision)
            return
        problems = []
        if self.candidate is not None:
            if body["final_commit"] != self.candidate.body["final_commit"]:
                problems.append("最终提交不是当前候选的")
            if body["merge_tree"] != (self.tree or self.candidate.body["merge_tree"]):
                problems.append("合并结果树不是当前候选的")
        if self.run is None or body["run"] != self.run.id:
            problems.append(f"指向的 {body['run']} 不是当前的验收运行")
        elif body["artifact_sha256"] != self.run.body["artifact_sha256"]:
            problems.append("制品不是验收运行用的那份")
        elif decision.at < self.run.at:
            problems.append(f"时间说不通: 接受在 {decision.at}，那次运行在 {self.run.at} 才入库")
        stale = "RUN_STALE" in {item.code for item in self.findings}
        if stale:
            problems.append("那次运行不是当前版本")
        if self.run_verdict != "pass" and (self.run_verdict or not stale):
            problems.append("那次运行没有通过")
        if self.level != "formal":
            problems.append("那次运行的结论只是诊断")
        problems.extend(lapsed(self.whole, decision, self.contract, self.changed))
        if problems:
            self.stop("DECISION_STALE", name, "；".join(problems), decision)


# --- samples -------------------------------------------------------------------------------

@dataclass(frozen=True)
class Sample:
    """A sample file, opened: its records, repository, upstream facts and time."""

    project: str
    issue: int
    target_branch: str
    route_policy_sha256: str
    now: str
    upstream: Dict[str, Any]
    records: Tuple[Any, ...]
    signers: Path
    repository: Path
    target_ref: str = "refs/remotes/origin/main"

    def load(self, project: str, issue: int) -> records.Stored:
        """What a record store answers. Every record still has to verify."""
        if (project, issue) != (self.project, self.issue):
            return records.Stored(None, (), "absent")
        data = [records.canonical(item) for item in self.records]
        digests = [hashlib.sha256(item).hexdigest() for item in data]
        entries = tuple(records.Entry(digest[:40], records.record_name(number), item)
                        for number, (digest, item) in enumerate(zip(digests, data), 1))
        return records.Stored(entries[-1].commit, entries, (len(entries), digests[-1]))


@contextlib.contextmanager
def open_sample(name: str, stage: str) -> Iterator[Sample]:
    """Open one of the bundled samples for as long as the block lasts.

    Its commits are rebuilt in a temporary directory, so the same Git code judges a sample
    and a real repository. For `ready` only the records exist that came before the run.
    """
    if name not in SAMPLES:
        raise records.InputError("没有这个样例，只有 " + "、".join(SAMPLES))
    try:
        data = (SAMPLE_DIRECTORY / f"{name}.json").read_bytes()
    except OSError as exc:
        raise records.RecordsUnavailable(f"读不到样例 {name}") from exc
    try:
        value = records.strict_json(data)
    except records.InputError as exc:
        raise records.InputError(f"样例不合格式: {exc}") from exc
    _typed(SAMPLE, SAMPLE_SCHEMA, value, "样例")
    with tempfile.TemporaryDirectory(prefix="aisoft-acceptance-") as directory:
        root = Path(directory).resolve()
        (root / "allowed_signers").write_text("".join(line + "\n" for line in value["signers"]), encoding="utf-8")
        _rebuild(root / "repository", value["repository"])
        yield Sample(
            value["project"], value["issue"], value["target_branch"], value["route_policy_sha256"], value["now"],
            value["upstream"], tuple(value["records"][:value["ready_records"] if stage == "ready" else None]),
            root / "allowed_signers", root / "repository")


def _rebuild(path: Path, value: Dict[str, Any]) -> None:
    """Write the commits of a sample into a new repository. Their ids prove the content."""
    def data(text: str) -> List[bytes]:
        return [b"data %d\n" % len(text.encode()), text.encode(), b"\n"]

    stream: List[bytes] = []
    marks: Dict[str, str] = {}
    for number, commit in enumerate(value["commits"], 1):
        if any(parent not in marks for parent in commit["parents"]):
            raise records.InputError("样例里的提交缺父提交，或次序不对")
        marks[commit["id"]] = f":{number}"
        header = [f"commit refs/samples/{number}", f"mark :{number}", f"author {SAMPLE_AUTHOR}",
                  f"committer {SAMPLE_AUTHOR}"]
        stream += ["\n".join(header + [""]).encode(), *data(commit["message"] + "\n")]
        stream += [f"{'merge' if index else 'from'} {marks[parent]}\n".encode()
                   for index, parent in enumerate(commit["parents"])]
        for name, lines in commit["files"].items():
            if lines is None:
                stream.append(f"D {name}\n".encode())
            else:
                stream += [f"M 100644 inline {name}\n".encode(), *data("".join(line + "\n" for line in lines))]
        stream.append(b"\n")

    def git(*arguments: str, given: bytes = b"") -> str:
        try:
            result = subprocess.run(("git", *arguments), input=given, capture_output=True, env=git_environment(),
                                    timeout=60, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise records.RecordsUnavailable("git 不可用") from exc
        if result.returncode != 0:
            raise records.InputError("样例里的提交重建不出来")
        return result.stdout.decode()

    git("init", "-q", str(path))
    git("-C", str(path), "fast-import", "--quiet", "--date-format=raw", given=b"".join(stream))
    built = git("-C", str(path), "for-each-ref", "--format=%(objectname)", "refs/samples").split()
    if set(built) != set(marks) or not {value["main"], value["head"]} <= set(built):
        raise records.InputError("样例里的提交和写明的提交号对不上")
    git("-C", str(path), "update-ref", "refs/remotes/origin/main", value["main"])
    git("-C", str(path), "update-ref", "HEAD", value["head"])
