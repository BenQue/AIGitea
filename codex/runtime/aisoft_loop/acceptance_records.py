"""Records and authorization of independent acceptance (#478).

The contract is skills/aisoft-platform/references/independent-acceptance.md,
sections 2 to 6. This module reads, verifies and appends records, and decides from
the records alone whether an action is allowed. It never executes anything a record
says. Of candidates, runs and previews it checks the shape only; what they prove is
judged in independent_acceptance.py.

It is installed on its own for the keeper account, so it uses only the standard
library, Git and ssh-keygen, imports nothing from this package, and has to run on
Python 3.9. Facts about the project repository come from the caller (`checkout`).
"""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import stat
import subprocess
import tempfile
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Tuple
import unicodedata


RECORD_SCHEMA = "aisoft-acceptance-record/v1"
HEAD_SCHEMA = "aisoft-acceptance-head/v1"
SITE_SCHEMA = "aisoft-acceptance-site/v1"
SITE_DIRECTORY = Path("/usr/local/etc/aisoft/acceptance")
OWNER_NAMESPACE = "aisoft-acceptance-owner"
SEAL_NAMESPACE = "aisoft-acceptance-seal"
# Principals in allowed_signers.
OWNER, KEEPER, DEVELOPER = "owner", "keeper", "developer"
MAX_INTEGER = 2 ** 53 - 1
MAX_RECORD_BYTES = 256 * 1024
CLOCK_TOLERANCE = timedelta(minutes=5)
ATTEMPTS = 50

# Reason code -> who has to act.
REASONS = {
    "RECORD_BROKEN": KEEPER,
    "SIGNATURE_INVALID": KEEPER,
    "TAIL_UNCONFIRMED": KEEPER,
    "NO_APPROVAL": OWNER,
    "CONTRACT_CHANGED": OWNER,
    "NOT_GRANTED": OWNER,
    "PATH_OUTSIDE_GRANT": DEVELOPER,
    "REVOKED": OWNER,
    "EXPIRED": OWNER,
    "LIMIT_REACHED": OWNER,
    "LIMIT_UNKNOWN": OWNER,
    "ROUND_REQUIRED": DEVELOPER,
    "WRITES_FROZEN": OWNER,
    "CLOCK_UNTRUSTED": KEEPER,
    # Upstream facts and the candidate.
    "H0_UNVERIFIED": DEVELOPER,
    "BACKFILL_INVALID": DEVELOPER,
    "PUSH_UNPROVEN": DEVELOPER,
    "PR_MISMATCH": DEVELOPER,
    "PR_UNPROVEN": DEVELOPER,
    "UNATTRIBUTED_COMMIT": DEVELOPER,
    "CI_MISSING": DEVELOPER,
    "BASE_MOVED": DEVELOPER,
    "MERGE_TREE_MISMATCH": DEVELOPER,
    "INTEGRATION_NEEDED": DEVELOPER,
    "OBJECT_MISSING": DEVELOPER,
    # Artifact, instance and preview.
    "ARTIFACT_MISMATCH": KEEPER,
    "INSTANCE_MISMATCH": KEEPER,
    "PREVIEW_MISMATCH": KEEPER,
    # Criteria, calibration and run. Only the owner can change or relax the criteria.
    "CRITERIA_CHANGED": OWNER,
    "CRITERIA_NOT_INDEPENDENT": OWNER,
    "SCENARIO_REMOVED": OWNER,
    "CALIBRATION_MISSING": KEEPER,
    "CALIBRATION_STALE": KEEPER,
    "DEFECT_NOT_CAUGHT": KEEPER,
    "ASSERTION_UNPROVEN": KEEPER,
    "SELF_REPORTED": KEEPER,
    "RUN_STALE": KEEPER,
    "CASE_MISSING": KEEPER,
    "CASE_DUPLICATE": KEEPER,
    "CASE_FAILED": OWNER,
    "CASE_INCONCLUSIVE": KEEPER,
    "FIRST_FAILURE_LOST": KEEPER,
    "VERDICT_MISMATCH": KEEPER,
    "EXCEPTION_INVALID": OWNER,
    # The owner's decision.
    "DECISION_MISSING": OWNER,
    "DECISION_STALE": OWNER,
    # After the merge.
    "MERGE_MISMATCH": OWNER,
}


def printable(text: Any, limit: int = 300) -> str:
    """One bounded line for people: no control or invisible characters."""
    cleaned = "".join(" " if unicodedata.category(char)[0] == "C" else char for char in str(text))
    return cleaned if len(cleaned) <= limit else cleaned[:limit] + "…"


class InputError(ValueError):
    """The input is not a valid submission. Nothing was recorded.

    Messages name fields of the type table, never keys that came with the input.
    """

    def __init__(self, message: str) -> None:
        super().__init__(printable(message))


class RecordsUnavailable(RuntimeError):
    """The store, the site configuration or a tool cannot be read."""


@dataclass(frozen=True)
class Finding:
    code: str
    detail: str
    position: Optional[int] = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "detail", printable(self.detail))

    def as_dict(self) -> Dict[str, Any]:
        return {"code": self.code, "detail": self.detail, "position": self.position,
                "by": REASONS[self.code]}


class Refused(RuntimeError):
    """A valid input that the records do not allow. Nothing was recorded."""

    def __init__(self, findings) -> None:
        self.findings = tuple(findings)
        super().__init__("; ".join(f"{item.code}: {item.detail}" for item in self.findings))


# --- canonical bytes ---------------------------------------------------------

_KEY = re.compile(r"[a-z0-9_]+")


def canonical(value: Any) -> bytes:
    """The one allowed spelling: a line of UTF-8 JSON with a final newline."""
    try:
        _check_canonical(value)
        text = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        return (text + "\n").encode("utf-8")
    except (UnicodeError, RecursionError) as exc:
        raise InputError("内容没有规范写法") from exc


def _check_canonical(value: Any) -> None:
    if value is None or type(value) is bool:
        return
    if type(value) is int:
        if abs(value) > MAX_INTEGER:
            raise InputError("整数超出范围")
    elif type(value) is str:
        if unicodedata.normalize("NFC", value) != value:
            raise InputError("字符串不是 NFC")
    elif type(value) is list:
        for item in value:
            _check_canonical(item)
    elif type(value) is dict:
        for key, item in value.items():
            if type(key) is not str or not _KEY.fullmatch(key):
                raise InputError("键名只能用小写字母、数字和下划线")
            _check_canonical(item)
    else:
        raise InputError(f"不支持的类型: {type(value).__name__}")


def _unique(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise InputError("有重复的键")
    return result


def strict_json(data: bytes) -> Any:
    def reject(text: str) -> None:
        raise InputError("不许使用浮点数、NaN 和无穷大")

    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_unique, parse_float=reject,
                          parse_constant=reject)
    except InputError:
        raise
    except (ValueError, RecursionError) as exc:
        raise InputError("不是合法的 UTF-8 JSON") from exc


def parse(data: bytes) -> Any:
    """Read canonical bytes; every other spelling of the same value is refused."""
    if len(data) > MAX_RECORD_BYTES:
        raise InputError("内容太大")
    value = strict_json(data)
    if canonical(value) != data:
        raise InputError("不是规范字节")
    return value


# --- type table --------------------------------------------------------------
#
# How to read an entry:
#   "name"                 a named type from TYPES
#   "any"                  any value except null, for a body whose kind is not known yet
#   {"key": T, "key?": T}  exactly these keys; a trailing ? marks an optional one
#   [T]                    a list of T
#   ("some", T)            a list with at least one T
#   ("null", T)            T or null
#   ("map", K, V)          an object with keys of type K and values of type V
#   ("by", "key", {...})   the value of "key" selects one of several objects

ACTIONS = ("develop", "rework", "verify", "preview")
DECISIONS = ("accept", "return", "defer", "terminate")
VERDICTS = ("pass", "fail", "incomplete")
# Why a case has no result: it did not get that far, or it got somewhere else.
UNFINISHED = ("not-run", "data-missing", "version-mismatch", "permission-denied", "script-crashed")
INCONCLUSIVE = UNFINISHED + ("other-assertion-failed", "defect-absent")


def _is_time(value: Any) -> bool:
    if type(value) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        return False
    try:
        _moment(value)
    except ValueError:
        return False
    return True


def _is_text(value: Any) -> bool:
    return (type(value) is str and 0 < len(value) <= 500 and bool(value.strip())
            and not any(unicodedata.category(char) == "Cc" for char in value))


def _is_path(value: Any) -> bool:
    return (_is_text(value) and "\\" not in value
            and all(part not in ("", ".", "..") for part in value.split("/")))


def _is_scope(value: Any) -> bool:
    return type(value) is str and _is_path(value[:-1] if value.endswith("/") else value)


def _is_scalar(value: Any) -> bool:
    return (value is None or type(value) is bool or _is_text(value)
            or (type(value) is int and abs(value) <= MAX_INTEGER))


def _is_value(value: Any) -> bool:
    """A short business value: one scalar, or one flat list or object of scalars."""
    if type(value) is dict:
        return len(value) <= 100 and all(type(key) is str and _KEY.fullmatch(key) and _is_scalar(item)
                                         for key, item in value.items())
    if type(value) is list:
        return len(value) <= 100 and all(map(_is_scalar, value))
    return _is_scalar(value)


# Named types: a pattern, a closed set of strings, or a predicate.
TYPES: Dict[str, Any] = {
    "record-schema": (RECORD_SCHEMA,),
    "head-schema": (HEAD_SCHEMA,),
    "site-schema": (SITE_SCHEMA,),
    "mode": ("independent",),
    "writer": (OWNER, KEEPER, DEVELOPER),
    "action": ACTIONS,
    "revocable": ("all",) + ACTIONS,
    "decision": DECISIONS,
    "verdict": VERDICTS,
    "case-status": ("executed",) + INCONCLUSIVE[:-1],
    "observed": ("present", "absent") + UNFINISHED,
    "id": re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}"),
    # A project that declares itself is known by its repository name, capitals included.
    "project": re.compile(r"(?!.*\.lock$)[A-Za-z0-9]+(?:[._-][A-Za-z0-9]+)*"),
    "branch": re.compile(r"change/[1-9][0-9]*(?:-[a-z0-9]+)*"),
    "target": re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*"),
    "account": re.compile(r"[A-Za-z_][A-Za-z0-9_.-]{0,63}"),
    "name": re.compile(r"[a-z0-9_]{1,64}"),
    "version": re.compile(r"[0-9]+\.[0-9]+\.[0-9]+"),
    "sha256": re.compile(r"[0-9a-f]{64}"),
    "object": re.compile(r"[0-9a-f]{40}"),
    "armor": re.compile(r"-----BEGIN SSH SIGNATURE-----\n[A-Za-z0-9+/=\n]{1,8000}\n-----END SSH SIGNATURE-----\n"),
    "absolute": re.compile(r"(?:/[^/\x00-\x1f]+)+"),
    "time": _is_time,
    "text": _is_text,
    # Where something is kept. What a place may not carry is checked when a record comes in;
    # an older record stays readable and is only shown without it.
    "location": _is_text,
    "repository": re.compile(r"https?://[A-Za-z0-9.-]+(?::[0-9]{1,5})?(?:/[A-Za-z0-9._-]+)+/?"),
    "path": _is_path,
    "scope": _is_scope,
    "value": _is_value,
    # Only for files that are read next to the records, never inside one.
    "line": lambda value: type(value) is str and len(value) <= 2000 and "\n" not in value,
    "document": lambda value: type(value) is str and len(value) <= 1024 * 1024,
    "bool": lambda value: type(value) is bool,
    "count": lambda value: type(value) is int and value >= 0,
    "number": lambda value: type(value) is int and value >= 1,
}

# Something kept outside the records: where it is, who may read it, how to get it back.
ORIGINAL = {"location": "location", "sha256": "sha256", "readers": "text", "recovery": "text"}
# One push: the number upstream gave the call, and the receipt it returned.
RECEIPT = {"call": "id", "original": ORIGINAL}
CONFIG = {"name": "text", "sha256": "sha256"}
DATABASE = {"name": "text", "identity": "text"}
ASSUMPTION = {"name": "name", "value": "value"}
# In the order in which they ran. It failed when the two values differ.
ASSERTION = {"id": "id", "expected": "value", "actual": "value", "classification": ("null", "id")}
# What was saved when the instance was started, and what was read from the running process.
_SEEN = {"instance": "id", "account": "account", "started_at": "time"}
INSTANCE = {"launch": {**_SEEN, "original": ORIGINAL},
            "process": {**_SEEN, "artifact_sha256": "sha256", "config_sha256": "sha256"}}

# Every record kind: who may write it and what its body holds.
KINDS: Dict[str, Dict[str, Any]] = {
    "approval": {"writers": (OWNER,), "body": {
        "spec_sha256": "sha256",
        "plan_semantic_sha256": ("null", "sha256"),
        "route_policy_sha256": "sha256",
        "declaration": {"mode": "mode", "criteria": "path"},
        "target_branch": "target",
        "risks": ["text"],
        "required_checks": ["text"],
        "expires_at": "time",
        "grants": ("map", "action", {"expires_at": ("null", "time")}),
        "paths": ["scope"],
        "limits": ("map", "action", ("map", "name", "count")),
        "retain_until": "time",
    }},
    "criteria": {"writers": (OWNER,), "body": {
        "commit": "object",
        "criteria_path": "path",
        "criteria_sha256": "sha256",
        "driver_path": "path",
        "driver_sha256": "sha256",
        "approver": "text",
        "approver_provider": "text",
        "exception": ("null", "text"),
        "removed": [{"scenario": "id", "case": ("null", "id"), "reason": "text"}],
    }},
    "revocation": {"writers": (OWNER,), "body": {
        "approval": "id",
        "actions": ("some", "revocable"),
        "reason": "text",
    }},
    "exception": {"writers": (OWNER,), "body": {
        "criteria_sha256": "sha256",
        "final_commit": "object",
        "scenario": "id",
        "case": "id",
        "assertions": ("some", "id"),
        "reason": "text",
        "expires_at": "time",
    }},
    "decision": {"writers": (OWNER,), "body": {
        "outcome": "decision",
        "final_commit": "object",
        "merge_tree": "object",
        "artifact_sha256": "sha256",
        "run": "id",
    }},
    "settlement": {"writers": (OWNER,), "body": {
        "merge_commit": "object",
        "merge_tree": "object",
        "original_commit": "object",
        "reason": "text",
        "allow_terminal": "bool",
        "candidate?": "id",
    }},
    "candidate": {"writers": (DEVELOPER,), "body": {
        "first_push_commit": "object",
        "first_push_evidence": {"round": "number", "original": ORIGINAL},
        "backfill_commit": "object",
        "pr_number": "number",
        "pr_url": "location",
        # Every attempt, oldest first. The last one counts.
        "push_receipts": {"first": ("some", RECEIPT), "backfill": ("some", RECEIPT)},
        "base_commit": "object",
        "final_commit": "object",
        "merge_tree": "object",
        "later_commits": [{"commit": "object", "reason": "text", "basis": "text", "receipt": RECEIPT}],
        "round?": "id",
        "intent?": "id",
    }},
    "artifact": {"writers": (KEEPER,), "body": {
        "artifact_sha256": "sha256",
        "source_commit": "object",
        "source_tree": "object",
        "inputs": [{"path": "path", "sha256": "sha256"}],
        "builder_account": "account",
        "intent?": "id",
    }},
    "calibration": {"writers": (KEEPER,), "body": {
        "criteria_sha256": "sha256",
        "driver_sha256": "sha256",
        "executor_sha256": "sha256",
        "sample_sha256": "sha256",
        "environment_sha256": "sha256",
        "assumptions": [ASSUMPTION],
        "case": "id",
        "observed_defect": {"status": "observed", "observation": "id", "detail": "text"},
        "assertions": [ASSERTION],
        "evidence": ORIGINAL,
        "intent?": "id",
    }},
    "run": {"writers": (KEEPER,), "body": {
        "candidate": "id",
        "artifact_sha256": "sha256",
        "criteria_sha256": "sha256",
        "driver_sha256": "sha256",
        "executor_sha256": "sha256",
        "sample_sha256": "sha256",
        "environment_sha256": "sha256",
        "instance": {**INSTANCE, "database": DATABASE, "assumptions": [ASSUMPTION]},
        "results": [{"scenario": "id", "case": "id", "status": "case-status", "actual": "value",
                     "refusal": ("null", "id"), "returned": ["text"], "assertions": [ASSERTION],
                     "exception?": "id", "original": ORIGINAL}],
        "first_failure": ("null", "id"),
        "verdict": "verdict",
        "started_at": "time",
        "finished_at": "time",
        "intent?": "id",
    }},
    "preview": {"writers": (KEEPER,), "body": {
        "artifact_sha256": "sha256",
        "candidate": "id",
        "criteria_sha256": "sha256",
        "config": CONFIG,
        "instance": INSTANCE,
        "data_target": DATABASE,
        "reset_basis": {"method": "text", "original": ORIGINAL},
        "expires_at": "time",
        "intent?": "id",
    }},
    "round": {"writers": (KEEPER,), "body": ("by", "event", {
        "open": {"event": "name", "reason": "text", "approval": "id", "pr_number": "number",
                 "candidate": "id", "start_commit": "object", "intent?": "id"},
        "close": {"event": "name", "opened": "id", "end_commit": "object", "result": "text"},
    })},
    "intent": {"writers": (DEVELOPER, KEEPER), "body": {
        "action": "action",
        "description": "text",
    }},
    "correction": {"writers": (OWNER, KEEPER, DEVELOPER), "body": {
        "target_kind": "name",
        "target_id": "id",
        "note": "text",
    }},
}

# Which records can be the result of an announced action. The result comes from the
# writer who announced it. Closing a round has no intent key, so it never counts.
RESULTS: Dict[str, Tuple[str, ...]] = {
    "develop": ("candidate",),
    "rework": ("round",),
    "verify": ("artifact", "calibration", "run"),
    "preview": ("preview",),
}

SUBMISSION = {"schema": "record-schema", "project": "project", "issue": "number", "branch": "branch",
              "kind": "name", "id": "id", "writer": "writer", "body": "any", "signature": ("null", "armor")}
RECORD = {**SUBMISSION, "seq": "number", "prev": ("null", "sha256"), "at": "time", "seal": ("null", "armor")}
HEAD = {"schema": "head-schema", "project": "project", "issue": "number", "seq": "count",
        "sha256": ("null", "sha256")}
SITE = {"schema": "site-schema", "keeper_account": "account", "records": "absolute", "heads": "absolute",
        "projects": [{"project": "project", "repository": "repository", "evidence": "text",
                      "bundle_versions": ("some", "version")}]}


def check(spec: Any, value: Any, where: str) -> None:
    """Check one value against one entry of the type table."""
    if spec == "any":
        if value is None:
            raise InputError(f"{where} 不能是 null")
    elif isinstance(spec, str):
        rule = TYPES[spec]
        if isinstance(rule, tuple):
            valid = type(value) is str and value in rule
        elif callable(rule):
            valid = rule(value)
        else:
            valid = type(value) is str and rule.fullmatch(value) is not None
        if not valid:
            allowed = "，只能是 " + "、".join(rule) if isinstance(rule, tuple) else ""
            raise InputError(f"{where} 不是合法的 {spec}{allowed}")
    elif isinstance(spec, dict):
        if type(value) is not dict:
            raise InputError(f"{where} 必须是对象")
        entries = {key.rstrip("?"): item for key, item in spec.items()}
        missing = {key for key in spec if not key.endswith("?")} - set(value)
        unknown = set(value) - set(entries)
        if missing or unknown:
            raise InputError(f"{where} 的键不对: 缺 {sorted(missing)}，另有 {len(unknown)} 个不认识的键")
        for key, item in value.items():
            check(entries[key], item, f"{where}.{key}")
    elif isinstance(spec, list) or spec[0] == "some":
        if type(value) is not list or (not isinstance(spec, list) and not value):
            raise InputError(f"{where} 必须是{'' if isinstance(spec, list) else '非空'}列表")
        for index, item in enumerate(value):
            check(spec[0] if isinstance(spec, list) else spec[1], item, f"{where}[{index}]")
    elif spec[0] == "null":
        if value is not None:
            check(spec[1], value, where)
    elif spec[0] == "map":
        if type(value) is not dict:
            raise InputError(f"{where} 必须是对象")
        for key, item in value.items():
            check(spec[1], key, f"{where} 的键")
            # A key from a closed set is ours; any other is input and is not repeated.
            check(spec[2], item, f"{where}.{key}" if isinstance(TYPES[spec[1]], tuple) else f"{where} 的一项")
    elif spec[0] == "by":
        selected = value.get(spec[1]) if type(value) is dict else None
        if type(selected) is not str or selected not in spec[2]:
            raise InputError(f"{where}.{spec[1]} 只能是 {'、'.join(spec[2])}")
        check(spec[2][selected], value, where)
    else:  # pragma: no cover - a mistake in the table itself
        raise AssertionError(f"unknown type entry: {spec!r}")


def check_content(value: Dict[str, Any]) -> None:
    """The rules a submission and a stored record share."""
    kind = value["kind"]
    if kind not in KINDS:
        raise InputError("没有这种记录类型")
    if value["writer"] not in KINDS[kind]["writers"]:
        raise InputError(f"{kind} 的写入方不能是 {value['writer']}")
    if not re.fullmatch(rf"change/{value['issue']}(?:-.+)?", value["branch"]):
        raise InputError("工作分支和 Issue 不符")
    if value["writer"] != OWNER and value["signature"] is not None:
        raise InputError("只有负责人的记录带本人签名")
    check(KINDS[kind]["body"], value["body"], kind)
    if kind == "intent" and not any(value["writer"] in KINDS[result]["writers"]
                                    for result in RESULTS[value["body"]["action"]]):
        raise InputError(f"{value['writer']} 写不了动作 {value['body']['action']} 的结果，不能登记它")


# --- what a submission may not say ---------------------------------------------
#
# These rules are for the entrance only. A record that is already in the store keeps its
# number and its digest, so breaking one of them there is judged or left out of the output.

# A user name or password: in front of the host of an address, or of a host on its own.
_USER = re.compile(r"(^[A-Za-z][A-Za-z0-9+.:-]*:/+|^|//)[^/]*@")


def plain_location(text: str) -> str:
    """A place without the user name, password, query and fragment it may carry.

    A backslash ends the host for one reader and belongs to the user name for another, so
    nothing of such a place is given. Control characters never get here: no text has them.
    """
    if "\\" in text:
        return "（里面有不能显示的内容）"
    return re.split(r"[?#]", _USER.sub(r"\1", text), maxsplit=1)[0]


def _with_places(spec: Any, value: Any, where: str, change: Callable[[str, str], str]) -> Any:
    """A copy of a checked value; `change` gets the name and the text of every place in it."""
    if spec == "location":
        return change(where, value)
    if isinstance(spec, dict):
        entries = {key.rstrip("?"): item for key, item in spec.items()}
        return {key: _with_places(entries[key], item, f"{where}.{key}", change) for key, item in value.items()}
    if isinstance(spec, list) or (isinstance(spec, tuple) and spec[0] == "some"):
        inner = spec[0] if isinstance(spec, list) else spec[1]
        return [_with_places(inner, item, f"{where}[{index}]", change) for index, item in enumerate(value)]
    if isinstance(spec, tuple) and spec[0] == "by":
        return _with_places(spec[2][value[spec[1]]], value, where, change)
    return value  # maps and values that may be null hold no place


def shown(data: Dict[str, Any]) -> Dict[str, Any]:
    """A record for output: the places in it say where, never how to get in."""
    return {**data, "body": _with_places(KINDS[data["kind"]]["body"], data["body"], data["kind"],
                                         lambda where, text: plain_location(text))}


def equivocal(assumptions: List[Dict[str, Any]]) -> List[str]:
    """Names of assumptions that are given with more than one value."""
    values: Dict[str, set] = {}
    for item in assumptions:
        values.setdefault(item["name"], set()).add(canonical(item["value"]))
    return sorted(name for name, found in values.items() if len(found) > 1)


def timing_problems(kind: str, body: Dict[str, Any], at: str) -> List[str]:
    """Times of a run or a preview that cannot all be true; `at` is when it was recorded.

    All of them are UTC in one fixed notation, so they compare as text.
    """
    if kind not in ("run", "preview"):
        return []
    started = max(body["instance"][part]["started_at"] for part in ("launch", "process"))
    steps = [("实例启动", started), ("入库", at)]
    if kind == "run":
        steps[1:1] = [("开始运行", body["started_at"]), ("运行结束", body["finished_at"])]
    problems = [f"时间说不通: {later} {second} 早于{earlier} {first}"
                for (earlier, first), (later, second) in zip(steps, steps[1:]) if second < first]
    if kind == "preview" and body["expires_at"] <= started:
        problems.append(f"时间说不通: 期限 {body['expires_at']} 不晚于实例启动 {started}")
    return problems


def _check_entrance(value: Dict[str, Any]) -> None:
    def refuse(where: str, text: str) -> str:
        if plain_location(text) != text:
            raise InputError(f"{where} 里不许带用户名、密码、查询参数、片段和反斜杠")
        return text

    kind, body = value["kind"], value["body"]
    _with_places(KINDS[kind]["body"], body, kind, refuse)
    holder = body if kind == "calibration" else body["instance"] if kind == "run" else {"assumptions": []}
    names = equivocal(holder["assumptions"])
    if names:
        raise InputError(f"{kind} 的适用假设里同一个名字有两个值: " + "、".join(names))


# --- signatures --------------------------------------------------------------

# What the owner signs. Without the Issue number a signature could be moved.
SIGNED_FIELDS = ("schema", "project", "issue", "branch", "kind", "id", "body")
SUBMITTED_FIELDS = SIGNED_FIELDS + ("writer",)


def signed_content(value: Dict[str, Any]) -> bytes:
    return canonical({name: value[name] for name in SIGNED_FIELDS})


def sealed_content(value: Dict[str, Any]) -> bytes:
    return canonical({name: item for name, item in value.items() if name != "seal"})


def _environment() -> Dict[str, str]:
    return {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"}


def _tool(arguments: List[str], data: bytes, environment: Dict[str, str]) -> "subprocess.CompletedProcess[bytes]":
    try:
        # A session of its own has no terminal, so a tool fails instead of asking.
        return subprocess.run(arguments, input=data, capture_output=True, env=environment, timeout=60,
                              check=False, start_new_session=True)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RecordsUnavailable(f"{arguments[0]} 不可用") from exc


def ssh_signer(key: Path, namespace: str) -> Callable[[bytes], str]:
    """A function that signs bytes with one private key file."""
    def sign(data: bytes) -> str:
        result = _tool(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", namespace], data, _environment())
        if result.returncode != 0:
            raise RecordsUnavailable("签名失败，核对密钥文件")
        return result.stdout.decode("ascii")
    return sign


def signature_holds(signers: Path, principal: str, namespace: str, data: bytes, signature: str, at: str) -> bool:
    """Verify with the keys that were valid at the time of the record."""
    try:
        with open(signers, "rb"):
            pass
    except OSError as exc:
        raise RecordsUnavailable(f"读不到签名人名单: {signers}") from exc
    with tempfile.TemporaryDirectory(prefix="aisoft-acceptance-") as directory:
        path = Path(directory) / "signature"
        path.write_text(signature, encoding="ascii")
        moment = re.sub(r"[-:T]", "", at)
        result = _tool(["ssh-keygen", "-Y", "verify", "-f", str(signers), "-I", principal, "-n", namespace,
                        "-s", str(path), "-O", f"verify-time={moment}"], data, _environment())
    return result.returncode == 0


def _seal_holds(value: Dict[str, Any], signers: Path) -> bool:
    return signature_holds(signers, KEEPER, SEAL_NAMESPACE, sealed_content(value), value["seal"], value["at"])


def _owner_holds(value: Dict[str, Any], signers: Path, at: str) -> bool:
    return value["signature"] is not None and signature_holds(
        signers, OWNER, OWNER_NAMESPACE, signed_content(value), value["signature"], at)


# --- time --------------------------------------------------------------------

def _moment(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def system_clock() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- the store: the only place records are read from or written to ------------

@dataclass(frozen=True)
class Entry:
    commit: str
    name: str = ""
    data: bytes = b""
    problem: str = ""


@dataclass(frozen=True)
class Stored:
    """What the store holds for one Issue, before any check."""

    tip: Optional[str]
    entries: Tuple[Entry, ...]
    head: Any  # "absent", "unreadable" or (seq, sha256)


def record_name(seq: int) -> str:
    return f"{seq:06d}.json"


def git_environment() -> Dict[str, str]:
    """No caller, user or system Git settings reach the store."""
    return {**_environment(), "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_TERMINAL_PROMPT": "0",
            "GIT_OPTIONAL_LOCKS": "0"}


# What `git init --bare` writes on its own. Any other setting, an include or a remote
# makes the repository something else than a plain record store.
STORE_CONFIG = {
    "core.repositoryformatversion": ("0",),
    "core.bare": ("true",),
    "core.filemode": ("true", "false"),
    "core.ignorecase": ("true", "false"),
    "core.precomposeunicode": ("true", "false"),
    "core.symlinks": ("true", "false"),
}
# Files that would make Git take objects, parents or settings from somewhere else.
STORE_FOREIGN = ("commondir", "gitdir", "config.worktree", "shallow", "info/grafts",
                 "objects/info/alternates", "objects/info/http-alternates")


class GitStore:
    """A bare Git repository plus a directory with one latest-position file per Issue."""

    def __init__(self, records: Path, heads: Path) -> None:
        self.records = Path(records).resolve()
        self.heads = Path(heads).resolve()
        self._plain = False

    # reading

    def load(self, project: str, issue: int) -> Stored:
        # The position first: a writer that finishes in between then shows as a
        # position that is behind, never as one that is ahead.
        head = self._read_head(project, issue)
        tip = self.tip(project, issue)
        if head == "absent" and tip is not None:
            # The first record of the Issue may have arrived in between. Position 0 is
            # always saved before it, so a second look settles it.
            head, tip = self._read_head(project, issue), self.tip(project, issue)
        return Stored(tip, () if tip is None else self._entries(tip), head)

    def tip(self, project: str, issue: int) -> Optional[str]:
        reference = self._reference(project, issue)
        result = self._git("for-each-ref", "--format=%(objectname) %(refname) %(symref)", reference)
        if result.stderr:
            raise RecordsUnavailable(f"记录库读不到 {reference}: {self.records}")
        for line in result.stdout.decode().splitlines():
            commit, name, target = line.split(" ", 2)
            if name == reference:
                if target:
                    raise RecordsUnavailable(f"{reference} 是符号引用，不是记录: {self.records}")
                return commit
        return None

    def _entries(self, tip: str) -> Tuple[Entry, ...]:
        commits = self._git("rev-list", "--first-parent", "--reverse", tip).stdout.decode().split()
        headers = [self._header(data) for data in self._objects(commits, "commit")]
        trees = [self._tree(data) for data in self._objects([tree for tree, _ in headers], "tree")]
        entries, added, before = [], [], {}
        for commit, (_, parents), after in zip(commits, headers, trees):
            if after is None:
                entries.append(Entry(commit, problem="文件清单有重复的名字或读不出"))
                break  # nothing after it can be used
            new = {name: item for name, item in after.items() if before.get(name) != item}
            problem = ""
            if len(parents) > 1:
                problem = "出现合并提交"
            elif len(new) != 1 or set(before) - set(after) or set(new) & set(before) \
                    or next(iter(new.values()))[0] != "100644":
                problem = "提交不是只新增一个记录文件"
            if problem:
                entries.append(Entry(commit, problem=problem))
            else:
                name, (_, blob) = next(iter(new.items()))
                added.append((len(entries), blob))
                entries.append(Entry(commit, name))
            before = after
        for (index, _), data in zip(added, self._objects([blob for _, blob in added], "blob")):
            entries[index] = Entry(entries[index].commit, entries[index].name, data)
        return tuple(entries)

    @staticmethod
    def _header(data: bytes) -> Tuple[str, List[str]]:
        lines = data.split(b"\n\n", 1)[0].decode("utf-8", errors="replace").splitlines()
        return (next(line[5:] for line in lines if line.startswith("tree ")),
                [line[7:] for line in lines if line.startswith("parent ")])

    @staticmethod
    def _tree(data: bytes) -> Optional[Dict[str, Tuple[str, str]]]:
        """Entries by name, or None when a name repeats or the object is malformed."""
        entries: Dict[str, Tuple[str, str]] = {}
        at = 0
        while at < len(data):
            end = data.find(b"\0", at)
            mode, separator, name = data[at:end].partition(b" ")
            text = name.decode("utf-8", errors="surrogateescape")
            if end < 0 or not separator or end + 21 > len(data) or text in entries:
                return None
            entries[text] = (mode.decode("ascii", errors="replace"), data[end + 1:end + 21].hex())
            at = end + 21
        return entries

    def _objects(self, names: List[str], kind: str) -> List[bytes]:
        if not names:
            return []
        output = self._git("cat-file", "--batch", data="".join(name + "\n" for name in names).encode()).stdout
        result, at = [], 0
        for name in names:
            end = output.index(b"\n", at)
            header = output[at:end].decode().split(" ")
            if len(header) != 3 or header[1] != kind:
                raise RecordsUnavailable(f"记录库缺对象 {name}: {self.records}")
            size = int(header[2])
            result.append(output[end + 1:end + 1 + size])
            at = end + 2 + size
        return result

    def _read_head(self, project: str, issue: int) -> Any:
        try:
            # Without the directory itself nothing says whether a position is missing.
            with os.scandir(self.heads):
                pass
        except OSError as exc:
            raise RecordsUnavailable(f"最新位置的目录不在或读不到: {self.heads}") from exc
        try:
            data = self._head_path(project, issue).read_bytes()
        except FileNotFoundError:
            return "absent"
        except OSError:
            return "unreadable"
        try:
            value = parse(data)
            check(HEAD, value, "最新位置")
        except InputError:
            return "unreadable"
        if (value["project"], value["issue"]) != (project, issue) or (value["seq"] == 0) != (value["sha256"] is None):
            return "unreadable"
        return value["seq"], value["sha256"]

    # writing

    def write(self, tip: Optional[str], name: str, data: bytes) -> str:
        """Create a commit that adds one record. No reference moves yet."""
        blob = self._git("hash-object", "-w", "--stdin", data=data).stdout.decode().strip()
        listing = b"" if tip is None else self._git("ls-tree", tip).stdout
        listing += f"100644 blob {blob}\t{name}\n".encode()
        tree = self._git("mktree", data=listing).stdout.decode().strip()
        parents = () if tip is None else ("-p", tip)
        return self._git("-c", "user.name=aisoft-acceptance", "-c", "user.email=acceptance@example.invalid",
                         "commit-tree", tree, *parents, "-m", name).stdout.decode().strip()

    def swap(self, project: str, issue: int, new: str, old: Optional[str], approve: Callable[[], None]) -> bool:
        """Move the reference if it still has the value that was judged and approve agrees.

        `approve` runs while Git holds the lock on the reference: nobody can write in
        between, and only the commit follows. It refuses by raising. False means that
        somebody else was faster.
        """
        update = f"update {self._reference(project, issue)} {new} {old or '0' * 40}"
        self._check_plain()
        try:
            process = subprocess.Popen(self.command("update-ref", "--stdin"), stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                       env=self._git_environment(), start_new_session=True)
        except OSError as exc:
            raise RecordsUnavailable("git 不可用") from exc
        assert process.stdin is not None and process.stdout is not None
        watchdog = threading.Timer(300, process.terminate)
        watchdog.start()

        def answers(request: str, expected: bytes) -> bool:
            try:
                process.stdin.write(request.encode("ascii"))
                process.stdin.flush()
            except BrokenPipeError:
                return False
            return process.stdout.readline() == expected

        try:
            if not (answers("start\n", b"start: ok\n")
                    and answers(f"option no-deref\n{update}\nprepare\n", b"prepare: ok\n")):
                return False
            approve()
            return answers("commit\n", b"commit: ok\n")
        finally:
            # Without a commit the end of the input makes Git abort and drop its lock.
            try:
                process.stdin.close()
            except BrokenPipeError:
                pass
            process.wait()
            process.stdout.close()
            watchdog.cancel()

    def write_head(self, project: str, issue: int, seq: int, digest: Optional[str]) -> None:
        path = self._head_path(project, issue)
        data = canonical({"schema": HEAD_SCHEMA, "project": project, "issue": issue, "seq": seq, "sha256": digest})
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".head-", delete=False) as stream:
            try:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                os.fchmod(stream.fileno(), 0o644)
                os.replace(stream.name, path)
            except BaseException:
                os.unlink(stream.name)
                raise

    def lock(self, project: str, issue: int) -> Any:
        """Serialize updates of one latest position; released when the file is closed."""
        path = self._head_path(project, issue)
        path.parent.mkdir(parents=True, exist_ok=True)
        stream = open(path.with_name(path.name + ".lock"), "a", encoding="ascii")
        fcntl.flock(stream, fcntl.LOCK_EX)
        return stream

    # helpers

    @staticmethod
    def _reference(project: str, issue: int) -> str:
        check("project", project, "项目")
        check("number", issue, "Issue")
        return f"refs/heads/{project}/{issue}"

    def _head_path(self, project: str, issue: int) -> Path:
        self._reference(project, issue)
        return self.heads / project / str(issue)

    def command(self, *arguments: str) -> List[str]:
        # The owner check is lifted for this one path, for this one command.
        return ["git", "-c", f"safe.directory={self.records}", "-c", "core.hooksPath=/dev/null",
                "-c", "core.fsmonitor=false", "-c", "gc.auto=0", "-c", "core.filesRefLockTimeout=60000",
                "-C", str(self.records), *arguments]

    def _git_environment(self) -> Dict[str, str]:
        # The ceiling keeps Git from finding some other repository above it.
        return {**git_environment(), "GIT_CEILING_DIRECTORIES": str(self.records.parent)}

    def _check_plain(self) -> None:
        if not self._plain:
            self._require_plain()
            self._plain = True

    def _git(self, *arguments: str, data: bytes = b"",
             allowed: Optional[Tuple[int, ...]] = (0,)) -> "subprocess.CompletedProcess[bytes]":
        self._check_plain()
        result = _tool(self.command(*arguments), data, self._git_environment())
        if allowed is not None and result.returncode not in allowed:
            raise RecordsUnavailable(f"记录库读不到或写不了: {self.records}")
        return result

    def _require_plain(self) -> None:
        """The given path is itself the Git directory of a plain bare repository.

        The settings are read as a file, before any command would act on them.
        """
        environment = self._git_environment()
        settings = _tool(["git", "-C", "/", "config", "--file", str(self.records / "config"), "--no-includes",
                          "--null", "--list"], b"", environment)
        if settings.returncode != 0:
            raise RecordsUnavailable(f"路径不是记录库: {self.records}")
        seen = {}
        for line in settings.stdout.decode("utf-8", errors="replace").split("\0"):
            if line:
                name, _, value = line.partition("\n")
                if name in seen or value not in STORE_CONFIG.get(name, ()):
                    raise RecordsUnavailable(f"记录库的 Git 配置不是初始的样子: {self.records}")
                seen[name] = value
        foreign = [name for name in STORE_FOREIGN if os.path.lexists(self.records / name)]
        linked = [name for name in ("HEAD", "config", "objects", "refs") if (self.records / name).is_symlink()]
        if seen.get("core.bare") != "true" or foreign or linked:
            raise RecordsUnavailable(f"路径不是单独的裸仓库: {self.records}")
        located = _tool(self.command("rev-parse", "--absolute-git-dir"), b"", environment)
        if located.returncode != 0 or located.stdout.decode(errors="replace").rstrip("\n") != str(self.records):
            raise RecordsUnavailable(f"路径不是裸仓库的 Git 目录: {self.records}")


# --- verification ------------------------------------------------------------

@dataclass(frozen=True)
class Record:
    data: Dict[str, Any]
    digest: str

    def __getattr__(self, name: str) -> Any:
        try:
            return self.__dict__["data"][name]
        except KeyError:
            raise AttributeError(name) from None


@dataclass(frozen=True)
class Chain:
    """The usable records of one Issue and what is wrong with the rest."""

    project: str
    issue: int
    tip: Optional[str]
    records: Tuple[Record, ...]
    findings: Tuple[Finding, ...]
    tail: str  # "confirmed", "behind" or "conflict"


def read_chain(store: GitStore, project: str, issue: int, signers: Path) -> Chain:
    """Read and verify. Records after the first problem are not returned."""
    stored = store.load(project, issue)
    usable: List[Record] = []
    findings: List[Finding] = []
    for position, entry in enumerate(stored.entries, 1):
        problem, record = _verify_entry(entry, position, usable, project, issue, signers)
        if problem is not None:
            findings.append(problem)
            break
        usable.append(record)
    tail = _tail(stored.head, usable)
    if not findings and tail != "confirmed":
        findings.append(Finding("TAIL_UNCONFIRMED", "最后一条和另存的最新位置不同，或读不到最新位置", len(usable)))
    return Chain(project, issue, stored.tip, tuple(usable), tuple(findings), tail)


def _verify_entry(entry: Entry, position: int, before: List[Record], project: str, issue: int,
                  signers: Path) -> Tuple[Optional[Finding], Optional[Record]]:
    def broken(detail: str) -> Tuple[Finding, None]:
        return Finding("RECORD_BROKEN", f"第 {position} 条，提交 {entry.commit}: {detail}", position), None

    def invalid(detail: str) -> Tuple[Finding, None]:
        return Finding("SIGNATURE_INVALID", f"第 {position} 条，提交 {entry.commit}: {detail}", position), None

    if entry.problem:
        return broken(entry.problem)
    try:
        value = parse(entry.data)
        check(RECORD, value, "记录")
        check_content(value)
    except InputError as exc:
        return broken(str(exc))
    if (value["project"], value["issue"]) != (project, issue) or entry.name != record_name(value["seq"]):
        return broken("记录不属于这个位置")
    if value["seq"] != position:
        return broken(f"编号是 {value['seq']}，应当是 {position}")
    if value["prev"] != (before[-1].digest if before else None):
        return broken("上一条摘要接不上")
    if value["seal"] is None:
        return invalid("没有保管账户的加封")
    if not _seal_holds(value, signers):
        return invalid("保管账户的加封不成立")
    if value["writer"] == OWNER and not _owner_holds(value, signers, value["at"]):
        return invalid("负责人的签名不成立")
    return None, Record(value, hashlib.sha256(entry.data).hexdigest())


def _tail(head: Any, usable: List[Record]) -> str:
    """Compare the saved latest position with the verified records."""
    if head == "absent":
        return "confirmed" if not usable else "conflict"
    if head == "unreadable":
        return "conflict"
    seq, digest = head
    if seq > len(usable) or (seq > 0 and usable[seq - 1].digest != digest):
        return "conflict"
    return "confirmed" if seq == len(usable) else "behind"


def advance_head(store: GitStore, project: str, issue: int, signers: Path) -> None:
    """Bring the latest position forward to the end of a fully verified chain.

    Only a position that is an exact earlier part of the chain moves. It never moves
    back and a conflicting position is never overwritten.
    """
    with store.lock(project, issue):
        chain = read_chain(store, project, issue, signers)
        if chain.tail == "behind" and not [item for item in chain.findings if item.code != "TAIL_UNCONFIRMED"]:
            store.write_head(project, issue, len(chain.records), chain.records[-1].digest)
        elif chain.findings or chain.tail != "confirmed":
            raise Refused(chain.findings or [Finding("TAIL_UNCONFIRMED", "最新位置和记录链冲突")])


# --- what the records say ----------------------------------------------------

@dataclass(frozen=True)
class State:
    findings: Tuple[Finding, ...]
    records: Tuple[Record, ...]
    approval: Optional[Record]
    revoked: frozenset
    rounds_used: int
    open_rounds: Tuple[str, ...]
    decision: Optional[Record]
    first_failure: Optional[Record]
    pr_number: Optional[int]
    unfinished: Tuple[Record, ...]
    conflicts: Tuple[Dict[str, Any], ...]
    unclear: Dict[str, str]  # older candidates with contradicting content, by id

    def kind(self, kind: str) -> List[Record]:
        return [record for record in self.records if record.kind == kind]

    def find(self, kind: str, identifier: str) -> Optional[Record]:
        return next((record for record in self.kind(kind) if record.id == identifier), None)

    @property
    def candidate(self) -> Optional[Record]:
        """The newest candidate, leaving out those that name another pull request."""
        return _newest_candidate(self.records, self.pr_number)

    @property
    def frozen(self) -> bool:
        return self.decision is not None and self.decision.body["outcome"] != "return"


def _newest_candidate(records: Tuple[Record, ...], pr_number: Optional[int]) -> Optional[Record]:
    return next((record for record in reversed(records) if record.kind == "candidate"
                 and pr_number in (None, record.body["pr_number"])), None)


def _submitted(value: Dict[str, Any]) -> bytes:
    """What was submitted, as bytes. Comparing values would take true and 1 for the same."""
    return canonical({name: value[name] for name in SUBMITTED_FIELDS})


def concludes(record: Record, intent: Record) -> bool:
    return record.kind in RESULTS[intent.body["action"]] and record.writer == intent.writer


def derive(chain: Chain) -> State:
    """Everything later decisions need, computed from the usable records alone."""
    records = chain.records
    latest: Dict[str, Record] = {record.kind: record for record in records}
    approval = latest.get("approval")
    revoked = {action for record in records if record.kind == "revocation" and approval is not None
               and record.body["approval"] == approval.id for action in record.body["actions"]}
    opened = [record for record in records if record.kind == "round" and record.body["event"] == "open"]
    closed: Dict[str, Record] = {}
    seen: Dict[Tuple[str, str], Record] = {}
    finished: Dict[str, Record] = {}
    unclear: Dict[str, str] = {}
    conflicts = []

    def conflict(detail: str, first: Record, second: Record, code: Optional[str] = None,
                 actions: Tuple[str, ...] = ()) -> None:
        # With a code the contradiction takes away the ground of these actions.
        # Without one it is only reported.
        conflicts.append({"records": [first.seq, second.seq], "code": code, "actions": list(actions),
                          "detail": f"第 {first.seq} 条和第 {second.seq} 条矛盾: {detail}"})

    candidates: Dict[str, Record] = {}
    for record in records:
        if record.kind == "candidate":
            candidates.setdefault(record.id, record)
    runs = [record for record in records if record.kind == "run"]
    # A run is written by the keeper after the candidate passed its checks, so the
    # first one that was tested fixes the pull request. Before that the number is a claim.
    # What counts is the candidate as it stood then; a later double changes nothing.
    fixing = next((run for run in runs if run.body["candidate"] in candidates
                   and candidates[run.body["candidate"]].seq < run.seq), None)
    pr_number = None if fixing is None else candidates[fixing.body["candidate"]].body["pr_number"]
    current = _newest_candidate(records, pr_number)
    intents = {record.id: record for record in records if record.kind == "intent"}
    for record in records:
        first = seen.setdefault((record.kind, record.id), record)
        if first is not record and _submitted(first.data) != _submitted(record.data):
            detail = f"{record.kind} {record.id} 有两份不同的内容"
            if record.kind == "approval" and record.id == approval.id:
                conflict(detail, first, record, "NO_APPROVAL", ACTIONS)
            elif record.kind == "round":
                conflict(detail, first, record, "LIMIT_UNKNOWN", ("rework",))
            elif record.kind == "candidate" and current is not None and record.id == current.id:
                # What is being tested is unclear. Registering a new candidate stays possible.
                conflict(detail, first, record, "CONTRACT_CHANGED", ("rework", "verify", "preview"))
            elif record.kind == "candidate":
                conflict(detail, first, record)
                unclear[record.id] = conflicts[-1]["detail"]
            else:
                conflict(detail, first, record)
        if record.kind == "round" and record.body["event"] == "close":
            first = closed.setdefault(record.body["opened"], record)
            if canonical(first.body) != canonical(record.body):
                conflict(f"轮次 {record.body['opened']} 关闭了两次，内容不同", first, record,
                         "LIMIT_UNKNOWN", ("rework",))
        if "intent" in record.body and record.body["intent"] in intents:
            intent = intents[record.body["intent"]]
            if not concludes(record, intent):
                conflict(f"{record.kind} {record.id} 不是动作 {intent.id} 的结果", intent, record)
            else:
                first = finished.setdefault(intent.id, record)
                if first.id != record.id:
                    conflict(f"动作 {intent.id} 有两个结果", first, record)
        if fixing is not None and record.seq > fixing.seq:
            named = candidates.get(record.body.get("candidate", ""), record if record.kind == "candidate" else None)
            if named is not None and named.body["pr_number"] != pr_number:
                conflict("PR 编号和第一条验收运行定下的不同", fixing, record, "PR_MISMATCH", ACTIONS)
    return State(
        findings=chain.findings,
        records=records,
        approval=approval,
        revoked=frozenset(revoked),
        rounds_used=len({record.id for record in opened}),
        open_rounds=tuple(dict.fromkeys(record.id for record in opened if record.id not in closed)),
        decision=latest.get("decision"),
        first_failure=next((run for run in runs if run.body["verdict"] == "fail"), None),
        pr_number=pr_number,
        unfinished=tuple(record for record in records if record.kind == "intent" and record.id not in finished),
        conflicts=tuple(conflicts),
        unclear=unclear,
    )


# --- authorization -----------------------------------------------------------

# Uses the program can count. A hard limit with any other name stops its action.
USAGE: Dict[Tuple[str, str], Callable[[State], int]] = {
    ("rework", "rounds"): lambda state: state.rounds_used,
}


def _clock_findings(state: State, now: str) -> List[Finding]:
    if state.records and _moment(state.records[-1].at) - _moment(now) >= CLOCK_TOLERANCE:
        return [Finding("CLOCK_UNTRUSTED", f"本机时间 {now} 比最后一条记录 {state.records[-1].at} 早五分钟以上",
                        state.records[-1].seq)]
    return []


def contract_changes(approval: Record, contract: Optional[Dict[str, Any]]) -> List[str]:
    """Names of the bound facts that differ from the approval."""
    if contract is None:
        return ["contract"]
    bound = {name: approval.body[name] for name in ("spec_sha256", "plan_semantic_sha256", "route_policy_sha256",
                                                    "declaration", "target_branch")}
    bound.update(project=approval.project, branch=approval.branch)
    return [name for name, value in bound.items() if contract.get(name) != value]


def authorize(state: State, action: str, contract: Optional[Dict[str, Any]], now: str,
              *, opening: bool = True) -> List[Finding]:
    """Why an action may not start now; empty when it may.

    `opening` is false for work inside a round that already took its place.
    """
    if state.findings:
        return list(state.findings)
    found = _clock_findings(state, now)
    if found:
        return found
    approval = state.approval
    if approval is None:
        return [Finding("NO_APPROVAL", "没有批准")]
    seq = approval.seq
    disputed = [Finding(item["code"], item["detail"], item["records"][1])
                for item in state.conflicts if action in item["actions"]]
    if any(item.code == "NO_APPROVAL" for item in disputed):
        return disputed
    found.extend(disputed)
    changed = contract_changes(approval, contract)
    if contract is None:
        found.append(Finding("CONTRACT_CHANGED", "读不出当前合同，无法和批准比较", seq))
    elif changed:
        found.append(Finding("CONTRACT_CHANGED", "和批准时不同: " + ", ".join(changed), seq))
    grant = approval.body["grants"].get(action)
    if state.revoked & {"all", action}:
        found.append(Finding("REVOKED", f"{action} 已撤销", seq))
    elif grant is None:
        found.append(Finding("NOT_GRANTED", f"没有批准 {action}", seq))
    else:
        limit = min(filter(None, (approval.body["expires_at"], grant["expires_at"])))
        if _moment(now) >= _moment(limit):
            found.append(Finding("EXPIRED", f"{action} 的期限是 {limit}", seq))
        found.extend(_limit_findings(state, action, opening))
    if state.frozen:
        found.append(Finding("WRITES_FROZEN", f"本人决定是 {state.decision.body['outcome']}", state.decision.seq))
    return found


def _limit_findings(state: State, action: str, opening: bool) -> List[Finding]:
    approval, found = state.approval, []
    limits = approval.body["limits"].get(action, {})
    for name in sorted(set(limits) | {name for kind, name in USAGE if kind == action}):
        usage = USAGE.get((action, name))
        if usage is None:
            found.append(Finding("LIMIT_UNKNOWN", f"读不到 {action} 的 {name} 用了多少", approval.seq))
        elif not opening:
            continue
        elif name not in limits:
            found.append(Finding("LIMIT_UNKNOWN", f"批准没有写 {action} 的 {name} 上限", approval.seq))
        elif usage(state) >= limits[name]:
            found.append(Finding("LIMIT_REACHED", f"{action} 的 {name} 已用 {usage(state)}，上限 {limits[name]}",
                                 approval.seq))
    return found


def inside(path: str, scopes: List[str]) -> bool:
    return any(path == scope or (scope.endswith("/") and path.startswith(scope)) for scope in scopes)


# The actions a new record needs. Kinds that are missing here are the owner's own
# records, closing a round and corrections, which are always allowed.
def _demands(kind: str, body: Dict[str, Any]) -> List[Tuple[str, bool]]:
    if kind == "candidate":
        return [("develop", False)] + ([("rework", False)] if "round" in body else [])
    if kind in ("artifact", "calibration", "run"):
        return [("verify", True)]
    if kind == "preview":
        return [("preview", True)]
    if kind == "round" and body["event"] == "open":
        return [("rework", True)]
    if kind == "intent":
        return [(body["action"], False)]
    return []


# Always allowed by the authorization table. They are held against the registered project
# and the approval, not against what the repository says now: nothing the developer
# commits may keep the owner from revoking, or an open round from being closed.
ALWAYS_ALLOWED = ("revocation", "decision", "settlement", "correction", "round")


@dataclass(frozen=True)
class Facts:
    """What the project repository says about one submission."""

    project: str  # as registered, never as claimed
    contract: Optional[Dict[str, Any]] = None  # None when it cannot be read
    changed_paths: Tuple[str, ...] = ()
    integration: str = "none"  # "clean", "altered" or "none"


def _facts(value: Dict[str, Any], state: State, checkout: Any) -> Facts:
    if checkout is None:
        raise InputError("要和项目仓库的登记和合同比较，没有给出项目仓库")
    if value["kind"] != "candidate":
        return Facts(checkout.project, checkout.contract(_subject_commit(value, state)))
    previous = None if state.candidate is None else state.candidate.body["final_commit"]
    final = value["body"]["final_commit"]
    contract = checkout.contract(final)
    if contract is None or state.approval is None:
        return Facts(checkout.project, contract)
    return Facts(checkout.project, contract, tuple(checkout.changed_paths(final)),
                 "none" if previous is None else checkout.integration(previous, final))


def _subject_commit(value: Dict[str, Any], state: State) -> Optional[str]:
    """The commit whose contract counts for a record: the one it speaks about.

    None stands for the current commit of the repository. An approval speaks about that
    one, never about an older candidate. A round is held against its starting point, so
    that work under a newly approved contract can begin.
    """
    kind, body = value["kind"], value["body"]
    for name in ("start_commit", "source_commit", "commit", "final_commit"):
        if name in body:
            return body[name]
    if kind == "approval" or (kind == "intent" and body["action"] in ("develop", "rework")):
        return None
    named = state.find("candidate", body["candidate"]) if "candidate" in body else None
    candidate = named or state.candidate
    return None if candidate is None else candidate.body["final_commit"]


def _identity_findings(value: Dict[str, Any], state: State, facts: Facts) -> List[Finding]:
    """The submission, the approval and the repository name one project and one branch."""
    known = [("登记的项目", {"project": facts.project})]
    if state.approval is not None and value["kind"] != "approval":
        known.append(("批准", state.approval.data))
    if state.approval is None or value["kind"] not in ALWAYS_ALLOWED:
        if facts.contract is not None:
            known.append(("仓库里的合同", facts.contract))
        elif not _demands(value["kind"], value["body"]):
            return [Finding("CONTRACT_CHANGED", "读不出当前合同，无法核对项目和分支")]
    differing = [f"{name} 和{source}" for source, facts_ in known for name in ("project", "branch")
                 if name in facts_ and facts_[name] != value[name]]
    return [Finding("CONTRACT_CHANGED", "提交写的不同: " + "，".join(differing))] if differing else []


def _judge(value: Dict[str, Any], state: State, facts: Facts, now: str) -> List[Finding]:
    """Every reason why this submission may not be recorded now."""
    kind, body = value["kind"], value["body"]
    found = _clock_findings(state, now) or _identity_findings(value, state, facts)
    if found:
        return found
    for action, opening in _demands(kind, body):
        found.extend(item for item in authorize(state, action, facts.contract, now, opening=opening)
                     if item not in found)
    if kind == "candidate" and state.approval is not None:
        found.extend(_candidate_findings(body, state, facts))
    named = state.find("candidate", body["candidate"]) if "candidate" in body else None
    if named is not None and named.id in state.unclear:
        found.append(Finding("CONTRACT_CHANGED", state.unclear[named.id], named.seq))
    number = body["pr_number"] if kind == "candidate" else None if named is None else named.body["pr_number"]
    if number is not None and state.pr_number not in (None, number):
        found.append(Finding("PR_MISMATCH", f"第一条验收运行已经把 PR 编号定为 {state.pr_number}"))
    return found


def _candidate_findings(body: Dict[str, Any], state: State, facts: Facts) -> List[Finding]:
    found = []
    outside = [path for path in facts.changed_paths if not inside(path, state.approval.body["paths"])]
    if outside:
        found.append(Finding("PATH_OUTSIDE_GRANT", "超出批准范围: " + ", ".join(outside[:20]), state.approval.seq))
    if "round" in body:
        opened = state.find("round", body["round"])
        if opened is None or body["round"] not in state.open_rounds:
            found.append(Finding("ROUND_REQUIRED", f"轮次 {body['round']} 没有打开"))
        elif opened.body["pr_number"] != body["pr_number"] and state.pr_number in (None, body["pr_number"]):
            found.append(Finding("PR_MISMATCH", f"轮次 {opened.id} 属于 PR {opened.body['pr_number']}", opened.seq))
    elif state.kind("run"):
        if facts.integration == "altered":
            found.append(Finding("ROUND_REQUIRED", "整合主干时夹带了别的改动，或合进来的不是主干"))
        elif facts.integration != "clean":
            found.append(Finding("ROUND_REQUIRED", "第一条验收运行之后的新候选没有引用已打开的轮次"))
    return found


def _check_references(value: Dict[str, Any], state: State) -> None:
    """A record may only point at records that exist and still accept it."""
    kind, body = value["kind"], value["body"]

    def existing(target: str, identifier: str) -> Record:
        record = state.find(target, identifier)
        if record is None:
            raise InputError(f"引用的记录不存在: {target} {identifier}")
        return record

    if kind == "revocation":
        existing("approval", body["approval"])
    elif kind in ("run", "preview") or (kind == "settlement" and "candidate" in body):
        existing("candidate", body["candidate"])
    elif kind == "decision":
        existing("run", body["run"])
    elif kind == "correction":
        if existing(body["target_kind"], body["target_id"]).writer != value["writer"]:
            raise InputError("更正的写入方必须是原记录的写入方")
    elif kind == "round" and body["event"] == "open":
        if state.approval is None or body["approval"] != state.approval.id:
            raise InputError(f"轮次要引用当前的批准，不是 {body['approval']}")
        if existing("candidate", body["candidate"]).body["pr_number"] != body["pr_number"]:
            raise InputError("轮次的原 PR 和受试候选不同")
    elif kind == "round":
        if state.find("round", body["opened"]) is None or body["opened"] not in state.open_rounds:
            closing = next((record.id for record in state.kind("round")
                            if record.body.get("opened") == body["opened"]), None)
            raise InputError(f"轮次 {body['opened']} " + (f"已由 {closing} 关闭" if closing else "没有打开"))
    if "intent" in body:
        intent = existing("intent", body["intent"])
        if kind not in RESULTS[intent.body["action"]] or value["writer"] != intent.writer:
            raise InputError(f"{kind} 不能当作动作 {intent.id} 的结果，或写入方不是登记的一方")
        if body["intent"] not in [record.id for record in state.unfinished]:
            raise InputError(f"动作 {body['intent']} 已经有结果")


def _check_times(value: Dict[str, Any], state: State, now: str) -> None:
    """What the times of a new record already show. `now` becomes the time it was recorded."""
    kind, body = value["kind"], value["body"]
    problems = timing_problems(kind, body, now)
    if kind == "decision" and now < state.find("run", body["run"]).at:
        problems.append("时间说不通: 决定早于那次运行入库，核对本机时间后再试")
    if problems:
        raise InputError("；".join(problems))


# --- appending ---------------------------------------------------------------

@dataclass(frozen=True)
class Receipt:
    seq: int
    sha256: str
    added: bool


def read_submission(data: bytes, source: str) -> Dict[str, Any]:
    """Check one submission. `source` is the channel it came through, not a claim."""
    value = parse(data)
    check(SUBMISSION, value, "提交内容")
    check_content(value)
    _check_entrance(value)
    if value["writer"] != OWNER and value["writer"] != source:
        raise InputError(f"写入方写成 {value['writer']}，实际来自 {source}")
    return value


def append(store: GitStore, signers: Path, data: bytes, *, source: str, seal: Callable[[bytes], str],
           clock: Callable[[], str] = system_clock, checkout: Any = None) -> Receipt:
    """Record one submission, or return the number it already has.

    Checking the authorization, taking a round and writing the record are one update:
    everything is judged against one tip, and the reference only moves if it still has
    that tip. While it is locked the contract is read again, then the time, and everything
    is judged once more. Whoever is overtaken starts over.
    """
    value = read_submission(data, source)
    project, issue = value["project"], value["issue"]
    for _ in range(ATTEMPTS):
        chain = read_chain(store, project, issue, signers)
        if chain.tail == "behind":
            advance_head(store, project, issue, signers)
            continue
        if chain.findings:
            raise Refused(chain.findings)
        state, now = derive(chain), clock()
        existing = state.find(value["kind"], value["id"])
        if (value["writer"] == OWNER and (existing is None or existing.signature != value["signature"])
                and not _owner_holds(value, signers, now)):
            raise Refused([Finding("SIGNATURE_INVALID", "负责人的签名不成立")])
        if existing is not None and _submitted(existing.data) != _submitted(value):
            raise InputError(f"{value['kind']} {value['id']} 已经记录为第 {existing.seq} 条，内容不同")
        if existing is not None:
            return Receipt(existing.seq, existing.digest, False)
        facts = _facts(value, state, checkout)
        _refuse(_judge(value, state, facts, now))
        _check_references(value, state)
        _check_times(value, state, now)

        record = {**value, "seq": len(chain.records) + 1, "at": now,
                  "prev": chain.records[-1].digest if chain.records else None}
        record["seal"] = seal(sealed_content(record))
        check(RECORD, record, "记录")
        if not _seal_holds(record, signers):
            raise Refused([Finding("SIGNATURE_INVALID", "加封用的密钥不是现在有效的保管账户密钥")])
        written = canonical(record)
        if len(written) > MAX_RECORD_BYTES:
            raise InputError("内容太大")
        if not chain.records:
            _start_head(store, project, issue)
        commit = store.write(chain.tip, record_name(record["seq"]), written)

        def approve() -> None:
            facts_now = _facts(value, state, checkout)
            _refuse(_judge(value, state, facts_now, clock()))

        if not store.swap(project, issue, commit, chain.tip, approve):
            time.sleep(0.02)
            continue
        try:
            advance_head(store, project, issue, signers)
        except (OSError, Refused, RecordsUnavailable) as exc:
            raise RecordsUnavailable(f"第 {record['seq']} 条已经写入，最新位置没有更新，"
                                     "下一次追加会先核对再补上") from exc
        return Receipt(record["seq"], hashlib.sha256(written).hexdigest(), True)
    raise RecordsUnavailable("一直被别的写入抢先，没有写入")


def _refuse(findings: List[Finding]) -> None:
    if findings:
        raise Refused(findings)


def _start_head(store: GitStore, project: str, issue: int) -> None:
    """Save position 0 before the first record.

    An interrupted first append can then be completed, and a position that is missing
    next to existing records stays a loss that nobody repairs by guessing.
    """
    with store.lock(project, issue):
        stored = store.load(project, issue)
        if stored.tip is None and stored.head == "absent":
            store.write_head(project, issue, 0, None)


# --- declaration, approval and registration -----------------------------------

@dataclass(frozen=True)
class Applicability:
    status: str  # "project-not-enabled", "not-declared", "enabled" or "stopped"
    detail: str
    findings: Tuple[Finding, ...] = field(default=())


def applicability(registered: str, contract: Optional[Dict[str, Any]], chain: Optional[Chain]) -> Applicability:
    """Compare the three places that say whether an Issue uses independent acceptance.

    `registered` comes from registration(). `contract` is None when the current contract
    cannot be read, `chain` is None when the store cannot be read. Whatever cannot be
    proven to be not enabled stops. A declaration that differs from the approval is
    caught by contract_changes.
    """
    if registered == "unreadable":
        return Applicability("stopped", "读不出项目有没有登记启用")
    if registered == "absent":
        return Applicability("project-not-enabled", "项目没有登记启用")
    if chain is None:
        return Applicability("stopped", "项目已启用，记录库读不到")
    if contract is None:
        return Applicability("stopped", "读不出当前合同和声明", (
            Finding("CONTRACT_CHANGED", "读不出当前合同，无法和批准比较"),))
    if contract["declaration"] is not None:
        return Applicability("enabled", "项目已启用，票有声明")
    if chain.findings:
        return Applicability("stopped", "记录库不可信，证明不了这张票没有批准", chain.findings)
    state = derive(chain)
    if state.approval is not None and "all" not in state.revoked:
        return Applicability("stopped", "批准还在，声明没有了", (
            Finding("CONTRACT_CHANGED", "和批准时不同: declaration", state.approval.seq),))
    return Applicability("not-declared", "项目已启用，这张票没有声明，也没有还没撤销的批准")


@dataclass(frozen=True)
class Site:
    directory: Path
    signers: Path
    keeper_account: str
    records: Path
    heads: Path
    projects: Dict[str, Dict[str, Any]]


def load_site(directory: Path = SITE_DIRECTORY) -> Optional[Site]:
    """The site configuration, or None when this host has none.

    A directory that exists but does not hold a valid configuration is an error, not
    a host without one.
    """
    try:
        os.lstat(directory)
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise RecordsUnavailable(f"读不到站点配置: {directory}") from exc
    path = Path(directory) / "site.json"
    try:
        value = strict_json(path.read_bytes())
        check(SITE, value, "site.json")
        projects = {item["project"]: {**item, "repository": repository_address(item["repository"])}
                    for item in value["projects"]}
    except (OSError, InputError) as exc:
        raise RecordsUnavailable(f"站点配置不能用: {path}: {exc}") from exc
    if not len({name.lower() for name in projects}) == len({item["repository"] for item in projects.values()}) \
            == len(value["projects"]):
        raise RecordsUnavailable(f"站点配置不能用: {path}: 同一项目登记了两次")
    return Site(Path(directory), Path(directory) / "allowed_signers", value["keeper_account"],
                Path(value["records"]), Path(value["heads"]), projects)


def require_test_store(site: Site) -> None:
    """Refuse a site whose records could end up in the installed store.

    For every append that does not go by the installed configuration alone. The locations
    themselves are compared, whatever the two configurations are called. An installed
    configuration that exists but cannot be read refuses as well: it is not the same as none.
    """
    installed = load_site(SITE_DIRECTORY)
    try:
        if any(stat.S_ISLNK(os.lstat(path).st_mode) for root in (site.records, site.heads)
               for path in _tree_paths(root.resolve())):
            raise InputError("测试配置只能用里面没有链接的测试记录库")
        shared = installed is not None and any(
            _overlap(own.resolve(), other.resolve())
            for own in (site.records, site.heads) for other in (installed.records, installed.heads))
    except OSError as exc:
        raise RecordsUnavailable("核对不了测试记录库和正式记录库是不是分开的") from exc
    if shared:
        raise InputError("测试配置不能写正式记录库，要指向另外的 records 和 heads")


def require_test_key(seal: Callable[[bytes], str]) -> None:
    """Refuse a key that the installed list of signers takes for the keeper's.

    Nothing in a record says which configuration it was written with. Sealed with that key,
    it would count as formal once it lies in the installed store. A key that is listed at all
    is refused, whenever it is valid: it could become valid before the record is written.
    """
    installed = load_site(SITE_DIRECTORY)
    if installed is not None:
        probe = canonical({"purpose": "test-key-check"})
        signature = seal(probe)
        # An SSH signature starts with 6 bytes of magic, 4 of version and the length of its public key.
        raw = base64.b64decode("".join(signature.splitlines()[1:-1]))
        key = base64.b64encode(raw[14:14 + int.from_bytes(raw[10:14], "big")])
        if signature_holds(installed.signers, KEEPER, SEAL_NAMESPACE, probe, signature, system_clock()) \
                or key in installed.signers.read_bytes().split():
            raise InputError("测试配置不能用正式的加封密钥，要另外生成一把")


def _overlap(one: Path, other: Path) -> bool:
    """Whether two resolved paths are the same directory or one lies inside the other.

    Directories are also compared by device and inode, because one directory can have
    several names, for example where the file system ignores case.
    """
    def identities(path: Path) -> List[Tuple[int, int]]:
        found = []
        for item in (path, *path.parents):
            try:
                info = os.stat(item)
            except FileNotFoundError:
                continue
            found.append((info.st_dev, info.st_ino))
        return found

    if one == other or one in other.parents or other in one.parents:
        return True
    return any(inner.exists() and identities(inner)[0] in identities(outer)
               for inner, outer in ((one, other), (other, one)))


_ADDRESS = re.compile(r"(https?)://([a-z0-9.-]+?)\.?(?::0*([0-9]{1,5}))?((?:/[a-z0-9._-]+)+)")


def repository_address(url: str) -> str:
    """One spelling for all the ways to write the address of one repository.

    Hosts, owners and repository names are not case sensitive, and the usual port can be
    left out. An address that has no such spelling cannot be compared, so it is refused and
    never taken for some other repository.
    """
    text = re.sub(r"/$", "", re.sub(r"\.git$", "", re.sub(r"/$", "", url.lower())))
    found = _ADDRESS.fullmatch(text)
    if found is None or {".", ".."} & set(found[4].split("/")):
        raise InputError("仓库地址不是普通的 http(s) 地址，核对不了是哪个仓库")
    scheme, host, port, path = found.groups()
    return f"{scheme}://{host}" + ("" if port in (None, {"http": "80", "https": "443"}[scheme]) else ":" + port) + path


def same_name(one: str, other: str) -> bool:
    """Whether two addresses end in the same owner and repository. A host can have several
    names and ports, so nobody can tell from the addresses that these are two repositories."""
    return one.split("/")[-2:] == other.split("/")[-2:]


def registration(site: Optional[Site], project: str, repository: str) -> str:
    """Whether the project is registered: "registered" or "absent".

    `repository` comes from repository_address(). A name alone is not a project: another
    owner or host can use the same one. When the site knows the name with another address,
    the address by another name or spelling, or the same owner and repository on another
    host, nothing can be said about this repository.
    A caller that got RecordsUnavailable from load_site passes "unreadable" on.
    """
    projects = {} if site is None else site.projects
    if project in projects and projects[project]["repository"] == repository:
        return "registered"
    for name, entry in projects.items():
        if entry["repository"] == repository:
            raise InputError(f"站点配置把这个仓库的地址登记成了 {name}，不是 {project}")
        if name.lower() == project.lower():
            raise InputError(f"站点配置里 {name} 的仓库地址是 {entry['repository']}，和这个仓库的远端地址不同")
        if same_name(entry["repository"], repository):
            raise InputError(f"站点配置里 {name} 的仓库地址是 {entry['repository']}，owner 和仓库名与这个仓库相同，"
                             "主机或端口不同，核对不了是不是同一个仓库")
    return "absent"


# --- formal or diagnostic ----------------------------------------------------

@dataclass(frozen=True)
class SourceFacts:
    """Plain facts about where the records came from; the judgement adds nothing."""

    from_site: bool
    site_owned_by_root: bool
    store_owned_by_keeper: bool
    reader_is_separate: bool
    chain_verified: bool
    registered: bool
    version_registered: bool


def judge_level(facts: SourceFacts) -> Tuple[str, Tuple[str, ...]]:
    """("formal", ()) or ("diagnostic", names of the conditions that are missing)."""
    conditions = (
        ("site-source", facts.from_site),
        ("account-separation", facts.site_owned_by_root and facts.store_owned_by_keeper and facts.reader_is_separate),
        ("sealed-chain", facts.chain_verified),
        ("enabled-version", facts.registered and facts.version_registered),
    )
    missing = tuple(name for name, holds in conditions if not holds)
    return ("diagnostic" if missing else "formal"), missing


def observe_source(site: Site, project: str, chain: Chain, bundle_version: str,
                   *, overridden: bool = False) -> SourceFacts:
    """Read the facts for judge_level. `overridden` marks samples, given paths and given times."""
    entry = site.projects.get(project)
    stores = [site.records, site.heads]
    try:
        keeper = pwd.getpwnam(site.keeper_account).pw_uid
    except KeyError:
        keeper = None
    reader = os.geteuid()
    return SourceFacts(
        from_site=not overridden and site.directory == SITE_DIRECTORY,
        site_owned_by_root=all(_owned_by_root(path) for path in
                               (site.directory, site.directory / "site.json", site.signers)),
        store_owned_by_keeper=keeper is not None and all(
            info.st_uid == keeper and not stat.S_ISLNK(info.st_mode) for info in _walk(stores)),
        reader_is_separate=reader not in (0, keeper) and not any(_writable(path) for path in stores),
        chain_verified=not chain.findings,
        registered=entry is not None,
        version_registered=entry is not None and bundle_version in entry["bundle_versions"],
    )


def _owned_by_root(path: Path) -> bool:
    """The path and everything above it belong to root and nobody else can write there."""
    try:
        infos = [os.lstat(item) for item in (path, *path.parents)]
    except OSError:
        return False
    return all(info.st_uid == 0 and not info.st_mode & 0o022 and not stat.S_ISLNK(info.st_mode) for info in infos)


def _tree_paths(root: Path) -> List[Path]:
    def stop(error: OSError) -> None:
        raise error

    paths = [root]
    for directory, names, files in os.walk(root, onerror=stop):
        paths.extend(Path(directory) / name for name in names + files)
    return paths


def _walk(roots: List[Path]) -> List[os.stat_result]:
    try:
        return [os.lstat(path) for root in roots for path in _tree_paths(root)]
    except OSError:
        return [os.lstat("/")]  # belongs to root, so the ownership condition fails


def _writable(root: Path) -> bool:
    """Whether this account could change the store, or swap it out from above."""
    try:
        return any(os.access(path, os.W_OK) for path in [*_tree_paths(root), *root.parents])
    except OSError:
        return True


# --- reading back ------------------------------------------------------------

def view(chain: Chain, contract: Optional[Dict[str, Any]], now: str) -> Dict[str, Any]:
    """Everything a new session needs, from the records alone."""
    state = derive(chain)
    limits = {} if state.approval is None else state.approval.body["limits"].get("rework", {})
    listed = [shown(record.data) for record in state.records]
    latest = {data["kind"]: data for data in listed}
    return {
        "project": chain.project,
        "issue": chain.issue,
        "findings": [item.as_dict() for item in chain.findings],
        "approval": latest.get("approval"),
        "revoked": sorted(state.revoked),
        "actions": {action: [item.as_dict() for item in authorize(state, action, contract, now)]
                    for action in ACTIONS},
        "rounds": {"used": state.rounds_used, "max": limits.get("rounds"), "open": list(state.open_rounds)},
        "criteria": latest.get("criteria"),
        "candidate": None if state.candidate is None else shown(state.candidate.data),
        "pr_number": state.pr_number,
        "runs": [{"seq": run.seq, "id": run.id, "candidate": run.body["candidate"], "verdict": run.body["verdict"]}
                 for run in state.kind("run")],
        "first_failure": None if state.first_failure is None else state.first_failure.id,
        "decision": latest.get("decision"),
        "frozen": state.frozen,
        "unfinished": [{"seq": record.seq, "id": record.id, **record.body, "advice": "结果未明，先读回，不重做"}
                       for record in state.unfinished],
        "conflicts": list(state.conflicts),
        "records": listed,
    }
