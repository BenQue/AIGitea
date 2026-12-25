"""Load and revalidate Issue contracts before a Development Loop starts."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from typing import Mapping, Optional

from aisoft_change_name import ChangeName, ChangeNameError, SLUG_PATTERN, select_change_name

from aisoft_host_access.dependencies import Dependency, DependencyError, parse_dependencies

from .classification import CHANGE_TYPES, Classification, ClassificationError


DOCUMENT_ROLES = ("summary", "spec", "plan", "verification")
# Lifecycle states that assert a pull request already exists. Read from the
# repository rather than from Gitea on purpose (#142 spec §5.1): it keeps the
# change document audit offline and credential-free, and "status: pr-open with
# an empty pr_url" is a contradiction that needs no network to detect.
PR_BEARING_STATUSES = frozenset({"pr-open", "completed", "deployed"})
LEGACY_DOCUMENTS = {
    "summary": "00-summary.md",
    "spec": "01-spec.md",
    "plan": "02-plan.md",
    "verification": "03-verification.md",
}
NEW_DOCUMENT_RE = re.compile(
    r"^(summary|spec|plan|verification)-"
    rf"({SLUG_PATTERN})-(\d{{6}})\.md$"
)


# The executable half of the closed taxonomy, derived from the analyzer's
# CHANGE_TYPES so the two can never be edited apart. A type label that is
# canonical in the manifest but missing here makes the Loop refuse the Issue
# with "must have exactly one type label", and makes the label projector reject
# it as unknown — a failure whose message points nowhere near its cause.
# test_contract.py pins this set to codex/config/gitea-labels.json (#108).
TYPE_LABELS = frozenset(f"type/{name}" for name in CHANGE_TYPES)
COMPLEXITY_LABELS = frozenset({"complexity/small", "complexity/complex"})
LIFECYCLE_LABELS = frozenset(
    {
        "needs-analysis",
        "awaiting-triage",
        "spec-drafting",
        "spec-review",
        "approved",
        "pr-open",
        "completed",
        "deployed",
    }
)
DELIVERY_TERMINAL_LABELS = frozenset({"completed", "deployed"})
TRIAGE_CATEGORY_LABELS = frozenset({"triage/bug", "triage/enhancement"})
TRIAGE_STATE_LABELS = frozenset(
    {
        "triage/needs-triage",
        "triage/needs-info",
        "triage/ready-for-agent",
        "triage/ready-for-human",
        "triage/wontfix",
    }
)
TRIAGE_LABELS = TRIAGE_CATEGORY_LABELS | TRIAGE_STATE_LABELS


class ContractError(ValueError):
    """A contract cannot safely start or continue a Loop."""

    def __init__(
        self,
        *reasons: str,
        terminal_state: str = "NEEDS_HUMAN_DECISION",
        lifecycle_label: str = "awaiting-triage",
    ) -> None:
        self.reasons = tuple(reasons)
        self.terminal_state = terminal_state
        self.lifecycle_label = lifecycle_label
        super().__init__("; ".join(reasons))


@dataclass(frozen=True)
class Contract:
    issue_number: int
    title: str
    change_type: str
    effective_complexity: str
    contract_effect: str
    risk_flags: tuple[str, ...]
    branch: str
    document_directory: Path
    required_docs: tuple[str, ...]
    acceptance_criteria: tuple[str, ...]
    dependencies: tuple[Dependency, ...]
    change_control: str = "production"


def resolve_documents(repo: Path | str, issue_number: int) -> dict[str, str]:
    """Resolve one Issue's active document roles without requiring Loop readiness."""
    repo_path = Path(repo).resolve()
    if not repo_path.is_dir():
        raise ContractError(f"repository is unavailable: {repo_path}")
    if not isinstance(issue_number, int) or issue_number <= 0:
        raise ContractError("Issue number must be a positive integer")
    _, _, _, documents = _document_context(repo_path, issue_number)
    return documents


def resolve_summary(repo: Path | str, issue_number: int) -> tuple[Path, dict[str, object]]:
    """Resolve one Issue's active summary path and its parsed front matter.

    The public half of _document_context, added so callers that need the summary
    itself — rather than the documents mapping resolve_documents returns — do not
    reach into a private function. Every structural check resolve_documents makes
    still runs, so a caller cannot use this to read a summary the contract would
    have rejected.
    """
    repo_path = Path(repo).resolve()
    _, summary_path, summary, _ = _document_context(repo_path, issue_number)
    return summary_path, summary


def resolve_required_documents(repo: Path | str, issue_number: int) -> dict[str, object]:
    """Return the same validated declaration used by audit, Loop and terminal readers."""
    _, _, summary, documents = _document_context(Path(repo).resolve(), issue_number)
    return {"required_docs": list(_required_roles(summary.get("required_docs"))),
            "documents": documents}


def resolve_change_name(repo: Path | str, issue_number: int) -> ChangeName:
    """Resolve the one evidence-backed legacy or readable change tuple."""
    repo_path = Path(repo).resolve()
    if not repo_path.is_dir():
        raise ContractError(f"repository is unavailable: {repo_path}")
    return _change_directory(repo_path, issue_number)[0]


def load_contract(
    repo: Path | str,
    issue: Mapping[str, object],
    *,
    allowed_lifecycle: tuple[str, ...] = ("approved",),
    change_control: str = "production",
    repository_identity: tuple[str, str] | None = None,
) -> Contract:
    repo_path = Path(repo).resolve()
    if not repo_path.is_dir():
        raise ContractError(
            f"repository is unavailable: {repo_path}",
            terminal_state="BLOCKED_EXTERNAL",
            lifecycle_label="approved",
        )

    number = issue.get("number")
    if not isinstance(number, int) or number <= 0:
        raise ContractError("Issue number must be a positive integer")
    if issue.get("state") != "open":
        raise ContractError("Issue must be open before starting the Loop")

    labels = _label_names(issue.get("labels"))
    type_labels = sorted(labels & TYPE_LABELS)
    complexity_labels = sorted(labels & COMPLEXITY_LABELS)
    lifecycle_labels = sorted(labels & LIFECYCLE_LABELS)
    if len(type_labels) != 1:
        raise ContractError(f"Issue must have exactly one type label, got {type_labels}")
    if len(complexity_labels) != 1:
        raise ContractError(
            f"Issue must have exactly one effective complexity label, got {complexity_labels}"
        )
    if len(lifecycle_labels) != 1 or lifecycle_labels[0] not in allowed_lifecycle:
        raise ContractError(
            f"Issue lifecycle must be one of {allowed_lifecycle}, got {lifecycle_labels}",
            lifecycle_label=lifecycle_labels[0] if len(lifecycle_labels) == 1 else "awaiting-triage",
        )

    directory, summary_path, summary, documents = _document_context(repo_path, number)
    try:
        change_name = ChangeName.parse_directory(directory.name, issue_number=number)
    except ChangeNameError as exc:
        raise ContractError(str(exc)) from exc
    summary_text = summary_path.read_text(encoding="utf-8")
    dependencies = _dependencies(summary.get("depends_on", []), number, repository_identity)
    expected_branch = change_name.branch
    if _as_int(summary.get("issue")) != number:
        raise ContractError("summary issue does not match the Gitea Issue number")
    if summary.get("branch") != expected_branch:
        raise ContractError("summary branch must be " + expected_branch)

    try:
        classification = _classification_from_front_matter(summary)
        route = classification.route(change_control=change_control)
    except ClassificationError as exc:
        raise ContractError(f"summary classification is invalid: {exc}") from exc
    if route.effective_complexity is None:
        raise ContractError(
            "classification is unresolved",
            lifecycle_label="awaiting-triage",
        )

    expected_type_label = f"type/{classification.change_type}"
    if type_labels != [expected_type_label]:
        raise ContractError(
            f"type label {type_labels[0]} conflicts with summary {expected_type_label}"
        )
    expected_complexity_label = f"complexity/{route.effective_complexity}"
    if complexity_labels != [expected_complexity_label]:
        forced = " forced complex" if route.effective_complexity == "complex" else ""
        raise ContractError(
            f"complexity label {complexity_labels[0]} conflicts with{forced} route {expected_complexity_label}",
            lifecycle_label="spec-drafting" if route.effective_complexity == "complex" else "awaiting-triage",
        )

    declared_roles = _required_roles(summary.get("required_docs"))
    # The 文档义务 table owns the minimum (#436): every route owes a spec; every
    # complex (#444) and every production small (#486) also owes a plan. Only a small
    # approved without declaring one is let through here; D3 stays strict.
    from .route_policy import approved_without_plan, document_obligations

    try:
        obligations = document_obligations(classification, change_control=change_control)
    except ClassificationError as exc:
        raise ContractError(f"summary classification is invalid: {exc}") from exc
    legacy_small = obligations["row"] == "D6" and approved_without_plan(summary, obligations)
    owes_plan = obligations["plan"] == "required" and not legacy_small
    minimum_roles = tuple(role for role in obligations["required_docs"] if role != "plan" or owes_plan)
    missing_roles = [role for role in minimum_roles if role not in declared_roles]
    if missing_roles:
        raise ContractError(
            "summary required_docs omits route minimum roles: " + ", ".join(missing_roles),
            lifecycle_label="spec-drafting" if route.effective_complexity == "complex" else "awaiting-triage",
        )
    required_docs = _required_document_names(declared_roles, documents)

    body = str(issue.get("body") or "")
    _reject_governing_self_modification(body)
    # Acceptance criteria come from the mapped spec on every route (#436); the full
    # form also clears its open questions, and a required plan maps every AC.
    spec_name = documents["spec"]
    spec_text = directory.joinpath(spec_name).read_text(encoding="utf-8")
    _validate_change_document_front_matter(
        spec_text, number, expected_branch, spec_name, route.effective_complexity
    )
    criteria = _acceptance_criteria(spec_text)
    if not criteria:
        raise ContractError(f"{spec_name} requires measurable acceptance criteria")
    governed_text = spec_text
    if obligations["spec"] == "full":
        unresolved = _section(spec_text, "未决问题")
        if not unresolved or not re.match(r"^(无|没有|none\b)", unresolved.strip(), re.IGNORECASE):
            raise ContractError(f"{spec_name} 未决问题 must be resolved before approved")
    if owes_plan:
        plan_name = documents["plan"]
        plan_text = directory.joinpath(plan_name).read_text(encoding="utf-8")
        _validate_change_document_front_matter(
            plan_text, number, expected_branch, plan_name, route.effective_complexity
        )
        if not re.search(r"\|\s*AC-\d+\s*\|", plan_text, re.IGNORECASE):
            raise ContractError(f"{plan_name} must map each AC to a verification command or review")
        governed_text += "\n" + plan_text
    _reject_governing_self_modification(governed_text)

    return Contract(
        issue_number=number,
        title=str(issue.get("title") or ""),
        change_type=classification.change_type,
        effective_complexity=route.effective_complexity,
        contract_effect=classification.contract_effect,
        risk_flags=classification.risk_flags,
        branch=expected_branch,
        document_directory=directory,
        required_docs=required_docs,
        acceptance_criteria=criteria,
        dependencies=dependencies,
        change_control=change_control,
    )


# Front matter fields written as a two-space indented mapping of scalars.
MAPPING_FIELDS = frozenset({"documents", "route", "roles", "acceptance"})

# The route card (ADR 0002 D1). The closed sets are copied from
# skills/aisoft-platform/references/route-policy.md, the single routing table;
# test_route_policy.py fails when the two drift apart.
ROUTE_VALUES = {
    "process": frozenset({"small-direct", "complex-development", "complex-production", "awaiting-triage"}),
    "tier": frozenset({"standard", "frontier", "max"}),
    "effort": frozenset({"medium", "high", "max"}),
    "method": frozenset({"implement-only", "debug-first", "tdd", "spec-plan", "prototype-first", "none"}),
    "verify": frozenset({"targeted", "full", "full+verification", "full+reverse-proof", "none"}),
    "review": frozenset({"human-merge", "cross-provider", "cross-provider+security", "none"}),
    "confirm": frozenset({"1", "2"}),
}
ROUTE_KEYS = frozenset(ROUTE_VALUES) | {"skills"}
ROUTE_PROCESSES = {
    "small": frozenset({"small-direct"}),
    "complex": frozenset({"complex-development", "complex-production"}),
    "": frozenset({"awaiting-triage"}),
}


def validate_route(front_matter: Mapping[str, object], repo: Path | None = None) -> None:
    """Check an optional summary route card against the routing table's closed sets."""
    bound = "roles" in front_matter
    if bound and (not front_matter.get("route_provider") or not isinstance(front_matter.get("route"), dict)):
        raise ContractError("roles rule 1: roles require route_provider and a route card")
    if "route" not in front_matter:
        if "route_provider" in front_matter:
            raise ContractError("route_provider requires a route card")
        return
    route = front_matter["route"]
    if not isinstance(route, dict):
        raise ContractError("route must be a mapping")
    if set(route) != ROUTE_KEYS:
        raise ContractError("route keys must be exactly " + ", ".join(sorted(ROUTE_KEYS)))
    for name, allowed in ROUTE_VALUES.items():
        if route[name] not in allowed:
            raise ContractError(f"route.{name}={route[name]!r} is outside " + ", ".join(sorted(allowed)))
    skills = [item.strip() for item in str(route["skills"]).split(",")]
    if not all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", item) for item in skills):
        raise ContractError("route.skills must be a comma-separated list of skill names")
    complexity = str(front_matter.get("effective_complexity") or "")
    # Row R1 of the routing table is checked first: an unclear or low-confidence
    # classification is awaiting-triage whatever complexity it still carries.
    if front_matter.get("contract_effect") == "unclear" or front_matter.get("confidence") == "low":
        complexity = ""
    if bound and (not complexity or route["process"] == "awaiting-triage"):
        raise ContractError("roles rule 1: roles cannot be bound while classification is awaiting-triage")
    expected = ROUTE_PROCESSES.get(complexity, frozenset())
    if route["process"] not in expected:
        raise ContractError(
            f"route.process={route['process']} contradicts the classification"
            f" (effective_complexity={complexity or 'unresolved'}); expected " + ", ".join(sorted(expected))
        )
    # #440: confirm 1 is the development phase (rule C1); production complex keeps both points.
    if route["process"] == "complex-production" and route["confirm"] != "2":
        raise ContractError("route.confirm must be 2 for complex-production")

    if "route_provider" in front_matter:
        from .route_policy import validate_provider_route
        validate_provider_route(front_matter, repo=repo)


def validate_acceptance(front_matter: Mapping[str, object], repo: Path | None = None) -> dict[str, str] | None:
    """Return the independent acceptance declaration, or None when there is none (#478).

    With a repository the declared criteria must also be an ordinary JSON file in
    it. The format of that file belongs to the acceptance checks, not to this one.
    """
    if "acceptance" not in front_matter:
        return None
    declared = front_matter["acceptance"]
    if not isinstance(declared, dict):
        raise ContractError("acceptance must be a mapping")
    if set(declared) != {"mode", "criteria"}:
        raise ContractError("acceptance keys must be exactly criteria, mode")
    if declared["mode"] != "independent":
        raise ContractError(f"acceptance.mode={declared['mode']!r} must be independent")
    criteria = declared["criteria"]
    parts = PurePosixPath(criteria).parts
    if (not criteria.endswith(".json") or criteria.startswith("/") or "\\" in criteria
            or ".." in parts or criteria != "/".join(parts)):
        raise ContractError("acceptance.criteria must be a .json path inside the repository")
    if repo is not None:
        cursor = repo
        for part in parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise ContractError("acceptance.criteria must not pass through a symlink: " + criteria)
        if not cursor.is_file():
            raise ContractError("acceptance.criteria must be a regular file: " + criteria)
        _require_json(cursor.read_bytes(), criteria)
    return {"mode": declared["mode"], "criteria": criteria}


def _require_json(data: bytes, name: str) -> None:
    def reject(constant: str) -> None:
        raise ValueError("NaN and infinity are not JSON")

    try:
        json.loads(data, parse_constant=reject)
    except (ValueError, RecursionError) as exc:
        raise ContractError("acceptance.criteria is not JSON: " + name) from exc


def committed_summary(repo: Path | str, issue_number: int, commit: str) -> tuple[str, str]:
    """Path and text of the Issue's one mapped summary in a commit (#478)."""
    directories = []
    for _, kind, path in _tree_entries(repo, commit, "docs/changes/"):
        try:
            ChangeName.parse_directory(path.rsplit("/", 1)[-1], issue_number=issue_number)
        except ChangeNameError:
            continue
        if kind == "tree":
            directories.append(path)
    if len(directories) != 1:
        raise ContractError(f"commit {commit} must hold exactly one change directory for Issue {issue_number}")
    directory = directories[0]
    names = [path.rsplit("/", 1)[-1] for _, _, path in _tree_entries(repo, commit, directory + "/")]
    summaries = [name for name in names if name == LEGACY_DOCUMENTS["summary"]
                 or (NEW_DOCUMENT_RE.fullmatch(name) and name.startswith("summary-"))]
    if len(summaries) != 1:
        raise ContractError(f"{directory}: exactly one summary document is required")
    path = f"{directory}/{summaries[0]}"
    return path, _committed_text(repo, commit, path)


def worktree_summary(repo: Path | str, issue_number: int) -> tuple[Path, str]:
    """The same for the files as they are now, and no stricter, so that the two compare (#478)."""
    _, directory = _change_directory(Path(repo).resolve(), issue_number)
    path = _find_summary(directory)
    return path, _read_document(directory, path, "summary")


def committed_contract(repo: Path | str, issue_number: int, commit: str) -> dict[str, object]:
    """What an approval binds, read from one commit and never from the worktree (#478)."""
    from .route_policy import policy_path
    from .ticket_execution import parse_plan

    path, text = committed_summary(repo, issue_number, commit)
    directory = path.rsplit("/", 1)[0]
    summary = parse_front_matter(text)
    if _as_int(summary.get("issue")) != issue_number:
        raise ContractError(f"{directory}: summary issue does not match")
    documents = summary.get("documents")
    if not isinstance(documents, dict):
        names = {name.rsplit("/", 1)[-1] for _, _, name in _tree_entries(repo, commit, directory + "/")}
        documents = {role: name for role, name in LEGACY_DOCUMENTS.items() if name in names}
    if "spec" not in documents:
        raise ContractError(f"{directory}: a mapped spec is required")
    declaration = validate_acceptance(summary)
    if declaration is not None:
        _require_json(committed_bytes(repo, commit, declaration["criteria"]), declaration["criteria"])
    plan = documents.get("plan")
    return {
        "branch": summary.get("branch"),
        "declaration": declaration,
        "spec_sha256": hashlib.sha256(
            committed_bytes(repo, commit, f"{directory}/{documents['spec']}")).hexdigest(),
        "plan_semantic_sha256": None if plan is None else parse_plan(
            _committed_text(repo, commit, f"{directory}/{plan}"))["semantic_hash"],
        "route_policy_sha256": hashlib.sha256(policy_path().read_bytes()).hexdigest(),
    }


def _git_output(repo: Path | str, *arguments: str) -> bytes:
    # The repository under review and the caller's environment decide nothing here:
    # no replace references, no inherited GIT_* variables, no user configuration.
    from aisoft_main_integration import git_environment
    try:
        result = subprocess.run(("git", "-C", str(repo), *arguments), check=False, capture_output=True,
                                env=git_environment(), timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ContractError("Git read failed: git is unavailable") from exc
    if result.returncode != 0:
        reason = re.sub(r"[^\x20-\x7e]+", " ", result.stderr.decode(errors="replace"))
        raise ContractError("Git read failed: " + reason.strip()[:200])
    return result.stdout


def _tree_entries(repo: Path | str, commit: str, path: str) -> list[tuple[str, str, str]]:
    """(mode, type, path) of the entries at path; a trailing slash lists a directory."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ContractError("commit must be a full 40-character id")
    raw = _git_output(repo, "--literal-pathspecs", "ls-tree", "-z", "--full-tree", commit, "--", path)
    entries = []
    for line in raw.decode("utf-8", errors="surrogateescape").split("\0"):
        if line:
            meta, name = line.split("\t", 1)
            mode, kind, _ = meta.split(" ")
            entries.append((mode, kind, name))
    return entries


def committed_bytes(repo: Path | str, commit: str, path: str) -> bytes:
    """One regular file of a commit or tree, byte for byte."""
    entries = _tree_entries(repo, commit, path)
    if len(entries) != 1 or entries[0][0] not in ("100644", "100755") or entries[0][2] != path:
        raise ContractError(f"commit {commit} has no regular file {path}")
    return _git_output(repo, "cat-file", "blob", f"{commit}:{path}")


def _committed_text(repo: Path | str, commit: str, path: str) -> str:
    try:
        return committed_bytes(repo, commit, path).decode("utf-8")
    except UnicodeError as exc:
        raise ContractError(f"{path}: cannot read document") from exc


def parse_front_matter(text: str) -> dict[str, object]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ContractError("document must start with YAML front matter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ContractError("document front matter is not closed") from exc

    values: dict[str, object] = {}
    active: Optional[str] = None
    for line_number, raw_line in enumerate(lines[1:end], start=2):
        if not raw_line.strip():
            continue
        if "\t" in raw_line:
            raise ContractError(f"tabs are forbidden in front matter line {line_number}")
        if raw_line.startswith("  - "):
            if active is None:
                raise ContractError(f"list item without field at front matter line {line_number}")
            if active in MAPPING_FIELDS:
                raise ContractError(f"{active} must be a mapping at front matter line {line_number}")
            if not isinstance(values[active], list):
                if values[active] != "":
                    raise ContractError(f"invalid list field at front matter line {line_number}")
                values[active] = []
            item = _safe_scalar(raw_line[4:].strip(), line_number)
            assert isinstance(values[active], list)
            values[active].append(item)
            continue
        if raw_line.startswith("  "):
            if active not in MAPPING_FIELDS or ":" not in raw_line[2:]:
                raise ContractError(f"unsupported front matter syntax at line {line_number}")
            name, raw_value = raw_line[2:].split(":", 1)
            if not re.fullmatch(r"[a-z_]+", name):
                raise ContractError(f"invalid {active} key at line {line_number}")
            if not isinstance(values[active], dict):
                if values[active] != "":
                    raise ContractError(f"{active} must be a mapping at front matter line {line_number}")
                values[active] = {}
            mapping = values[active]
            assert isinstance(mapping, dict)
            if name in mapping:
                raise ContractError(f"duplicate {active} key {name}")
            value = raw_value.strip()
            if not value:
                raise ContractError(f"empty {active} value at line {line_number}")
            mapping[name] = _safe_scalar(value, line_number)
            continue
        if raw_line[0].isspace() or ":" not in raw_line:
            raise ContractError(f"unsupported front matter syntax at line {line_number}")
        name, raw_value = raw_line.split(":", 1)
        if name in values:
            raise ContractError(f"duplicate front matter field {name}")
        value = raw_value.strip()
        active = name if not value else None
        if value == "[]":
            values[name] = []
        elif value:
            values[name] = _safe_scalar(value, line_number)
        else:
            values[name] = ""
    return values


def _find_summary(directory: Path) -> Path:
    legacy = directory / LEGACY_DOCUMENTS["summary"]
    candidates = sorted(
        path
        for path in directory.iterdir()
        if path.is_file() and NEW_DOCUMENT_RE.fullmatch(path.name)
        and path.name.startswith("summary-")
    ) if directory.is_dir() else []
    if legacy.is_file() and candidates:
        raise ContractError("both legacy and new summary documents exist")
    if legacy.is_file():
        return legacy
    if len(candidates) != 1:
        raise ContractError("exactly one new summary document is required")
    return candidates[0]


def _document_context(
    repo: Path, issue_number: int
) -> tuple[Path, Path, dict[str, object], dict[str, str]]:
    context = _document_declarations(repo, issue_number)
    directory, summary_path, summary, documents = context
    try:
        required = _required_roles(summary.get("required_docs"))
        _required_document_names(required, documents)
        # All explicit mappings are obligations. Legacy optional mappings were
        # inferred, so only their actually declared requirements are obligations.
        roles = documents if summary_path.name != LEGACY_DOCUMENTS["summary"] else required
        missing = [f"documents.{role}={documents[role]}" for role in roles
                   if not (directory / documents[role]).is_file()]
        # A dangling symlink is still a symlink, not an ordinary missing file.
        for role in roles:
            if (directory / documents[role]).is_symlink():
                _read_document(directory, directory / documents[role], role)
        if missing:
            raise ContractError("missing required contract documents: " + ", ".join(missing))
        for role in roles:
            path = directory / documents[role]
            text = _read_document(directory, path, role)
            parse_front_matter(text)
        validate_route(summary, directory.parent.parent.parent)
        validate_acceptance(summary, directory.parent.parent.parent)
    except ContractError as exc:
        raise ContractError(f"change {directory.name}: {exc}") from exc
    return context


def _document_declarations(
    repo: Path, issue_number: int
) -> tuple[Path, Path, dict[str, object], dict[str, str]]:
    """Internal preparation seam for the bounded spec/plan publisher only.

    Validate declarations, existing files and path safety, permitting absent
    files so the writer can create its own mapped target. Public readers always
    enter _document_context and enforce every file obligation.
    """
    change_name, directory = _change_directory(repo, issue_number)
    summary_path = _find_summary(directory)
    summary = parse_front_matter(_read_document(directory, summary_path, "summary"))
    documents = _resolve_documents(directory, summary_path, summary, change_name)
    return directory, summary_path, summary, documents


def _read_document(directory: Path, path: Path, role: str) -> str:
    if path.is_symlink() or path.parent.resolve() != directory.resolve():
        raise ContractError(f"documents.{role}={path.name}: change document paths must not be symlinks or escape their directory")
    if not path.is_file():
        raise ContractError(f"missing required contract documents: documents.{role}={path.name}")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ContractError(f"documents.{role}={path.name}: cannot read document ({exc})") from exc


def _required_roles(raw: object) -> tuple[str, ...]:
    """Normalize the restricted front matter list without re-parsing YAML."""
    if not isinstance(raw, list) or not raw or not all(isinstance(item, str) for item in raw):
        raise ContractError("summary required_docs must be a non-empty list")
    if raw[0] not in {"summary", LEGACY_DOCUMENTS["summary"]}:
        raise ContractError("required_docs must start with summary")
    legacy_roles = {name: role for role, name in LEGACY_DOCUMENTS.items()}
    allowed = set(DOCUMENT_ROLES) | set(legacy_roles)
    if set(raw) - allowed:
        raise ContractError("unsupported required_docs: " + ", ".join(sorted(set(raw) - allowed)))
    if len(set(raw)) != len(raw):
        raise ContractError("required_docs must not contain duplicates")
    if any(item in DOCUMENT_ROLES for item in raw) and any(item in legacy_roles for item in raw):
        raise ContractError("required_docs must not mix document roles and legacy filenames")
    return tuple(legacy_roles.get(item, item) for item in raw)


def _change_directory(repo: Path, issue_number: int) -> tuple[ChangeName, Path]:
    root = repo / "docs" / "changes"
    if root.is_symlink() or root.parent.is_symlink():
        raise ContractError("change document paths must not be symlinks")
    candidates: list[tuple[ChangeName, Path]] = []
    if root.is_dir():
        for path in root.iterdir():
            if not path.is_dir():
                continue
            try:
                name = ChangeName.parse_directory(path.name, issue_number=issue_number)
            except ChangeNameError:
                continue
            candidates.append((name, path))
    try:
        selected = select_change_name(issue_number, (name for name, _ in candidates))
    except ChangeNameError as exc:
        raise ContractError(str(exc)) from exc
    assert selected is not None
    if selected.is_legacy:
        relative = Path("docs") / "changes" / selected.directory_name
        result = subprocess.run(
            ("git", "log", "-1", "--format=%H", "--", relative.as_posix()),
            cwd=repo,
            check=False,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 or not result.stdout.strip():
            raise ContractError(
                "legacy change directory requires repository history evidence"
            )
    for name, path in candidates:
        if name == selected:
            if path.is_symlink():
                raise ContractError("change document paths must not be symlinks")
            return name, path
    raise AssertionError("selected change directory is unavailable")


def _resolve_documents(
    directory: Path,
    summary_path: Path,
    summary: Mapping[str, object],
    change_name: ChangeName,
) -> dict[str, str]:
    raw = summary.get("documents")
    if summary_path.name == LEGACY_DOCUMENTS["summary"]:
        if raw not in (None, ""):
            raise ContractError("legacy summary must not declare documents mapping")
        return dict(LEGACY_DOCUMENTS)
    if not isinstance(raw, Mapping) or not raw:
        raise ContractError("new summary requires a documents mapping")
    unknown = set(raw) - set(DOCUMENT_ROLES)
    if unknown:
        raise ContractError(f"unknown document roles: {sorted(unknown)}")
    documents: dict[str, str] = {}
    slugs: set[str] = set()
    for role, value in raw.items():
        if not isinstance(value, str) or Path(value).name != value or len(value) > 64:
            raise ContractError(f"documents.{role} must be a safe basename of at most 64 characters")
        match = NEW_DOCUMENT_RE.fullmatch(value)
        if not match or match.group(1) != role:
            raise ContractError(f"documents.{role} has an invalid role, slug, or date")
        slug = match.group(2)
        if len(slug) > 32:
            raise ContractError(f"documents.{role} slug exceeds 32 characters")
        slugs.add(slug)
        documents[str(role)] = value
    if len(slugs) != 1:
        raise ContractError("all new change documents must use the same slug")
    if change_name.slug is not None and slugs != {change_name.slug}:
        raise ContractError("document slug must match the readable change directory")
    if documents.get("summary") != summary_path.name:
        raise ContractError("documents.summary must reference the active summary")
    declared_names = set(documents.values())
    present_names = {
        path.name
        for path in directory.iterdir()
        if path.is_file() and NEW_DOCUMENT_RE.fullmatch(path.name)
    }
    undeclared = present_names - declared_names
    if undeclared:
        raise ContractError("new change documents are not declared: " + ", ".join(sorted(undeclared)))
    for role, name in documents.items():
        path = directory / name
        if path.is_symlink():
            raise ContractError(f"documents.{role}={name}: change document paths must not be symlinks")
        if not path.is_file():
            continue
        front_matter = summary if path == summary_path else parse_front_matter(
            _read_document(directory, path, role)
        )
        created = front_matter.get("created")
        match = NEW_DOCUMENT_RE.fullmatch(name)
        assert match is not None
        if not isinstance(created, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", created):
            raise ContractError(f"documents.{role} requires created: YYYY-MM-DD")
        if created[2:4] + created[5:7] + created[8:10] != match.group(3):
            raise ContractError(f"documents.{role} date must match its created field")
    return documents


def _required_document_names(
    required: tuple[str, ...], documents: Mapping[str, str]
) -> tuple[str, ...]:
    role_based = required and required[0] == "summary"
    if role_based:
        missing_roles = [role for role in required if role not in documents]
        if missing_roles:
            raise ContractError("documents mapping is missing required roles: " + ", ".join(missing_roles))
        return tuple(documents[role] for role in required)
    if any(name not in LEGACY_DOCUMENTS.values() for name in required):
        raise ContractError("legacy required_docs contains unsupported filenames")
    return required


def _classification_from_front_matter(front_matter: Mapping[str, object]) -> Classification:
    fields = [
        "change_type",
        "requested_complexity",
        "assessed_complexity",
    ]
    if "effective_complexity" in front_matter:
        fields.append("effective_complexity")
    fields.extend(
        (
            "contract_effect",
            "reason",
            "risk_flags",
            "required_docs",
            "confidence",
            "override_reason",
        )
    )
    output: list[str] = []
    for name in fields:
        if name not in front_matter:
            raise ClassificationError(f"missing summary field {name}")
        value = front_matter[name]
        if isinstance(value, list):
            if not value:
                output.append(f"{name}: []")
            else:
                output.append(f"{name}:")
                output.extend(f"  - {item}" for item in value)
        else:
            scalar = str(value)
            rendered = scalar if scalar else "''"
            output.append(f"{name}: {rendered}")
    return Classification.from_yaml("\n".join(output) + "\n")


def _validate_change_document_front_matter(
    text: str, number: int, branch: str, filename: str, complexity: str
) -> None:
    front_matter = parse_front_matter(text)
    if _as_int(front_matter.get("issue")) != number:
        raise ContractError(f"{filename} issue does not match")
    if front_matter.get("branch") != branch:
        raise ContractError(f"{filename} branch must be {branch}")
    if front_matter.get("effective_complexity") != complexity:
        raise ContractError(f"{filename} must declare effective_complexity: {complexity}")


def _label_names(raw_labels: object) -> set[str]:
    if not isinstance(raw_labels, list):
        return set()
    names: set[str] = set()
    for item in raw_labels:
        if isinstance(item, str):
            names.add(item)
        elif isinstance(item, Mapping) and isinstance(item.get("name"), str):
            names.add(str(item["name"]))
    return names


def _acceptance_criteria(text: str) -> tuple[str, ...]:
    match = re.search(
        r"^##\s+(?:Acceptance criteria|验收标准|验收条件)\s*$([\s\S]*?)(?=^##\s+|\Z)",
        text,
        re.IGNORECASE | re.MULTILINE,
    )
    if not match:
        return ()
    criteria: list[str] = []
    for line in match.group(1).splitlines():
        item = re.match(r"^\s*[-*]\s+(?:\[[ xX]\]\s*)?(.+?)\s*$", line)
        if not item:
            continue
        value = item.group(1).strip()
        if value and not re.search(r"待填写|placeholder|以后补", value, re.IGNORECASE):
            criteria.append(value)
    return tuple(criteria)


def _section(text: str, heading: str) -> str:
    match = re.search(
        rf"^##\s+{re.escape(heading)}\s*$([\s\S]*?)(?=^##\s+|\Z)",
        text,
        re.MULTILINE,
    )
    return match.group(1).strip() if match else ""


def _reject_governing_self_modification(text: str) -> None:
    if "AGENTS.md" not in text:
        return
    candidate = re.sub(
        r"[^。.!?\n]*(?:must\s+not|never|不得|永远不)[^。.!?\n]*AGENTS\.md[^。.!?\n]*[。.!?]?",
        "",
        text,
        flags=re.IGNORECASE,
    )
    direct_self_mod = re.search(
        r"(?:running|current|governing|本次运行|当前运行).{0,50}"
        r"(?:edit|modify|write|修改|编辑|写入).{0,30}AGENTS\.md"
        r"|(?:edit|modify|write|修改|编辑|写入).{0,50}"
        r"(?:running|current|governing|本次运行|当前运行).{0,30}AGENTS\.md",
        candidate,
        re.IGNORECASE | re.DOTALL,
    )
    if direct_self_mod:
        raise ContractError(
            "ordinary worker must not edit the governing AGENTS.md for its current run"
        )


def _safe_scalar(value: str, line_number: int) -> str:
    if value.startswith("["):
        # #442: name the supported spelling instead of a bare refusal.
        raise ContractError(
            f"unsafe YAML scalar at line {line_number}: YAML flow lists are not supported; "
            "use a block list, and write route.skills as one comma-separated line, "
            "e.g. 'skills: to-spec, executing-plans'"
        )
    if any(marker in value for marker in ("&", "*", "!", "{", "}", "[", "]")):
        raise ContractError(f"unsafe YAML scalar at line {line_number}")
    if value.startswith(("'", '"')):
        if len(value) < 2 or value[-1] != value[0]:
            raise ContractError(f"unterminated quoted scalar at line {line_number}")
        value = value[1:-1]
    return value


def _as_int(value: object) -> Optional[int]:
    try:
        return int(str(value))
    except (TypeError, ValueError):
        return None


def _dependencies(
    value: object, issue_number: int, source: tuple[str, str] | None = None,
) -> tuple[Dependency, ...]:
    try:
        return parse_dependencies(value, issue_number, source)
    except DependencyError as exc:
        raise ContractError(f"summary {exc}") from exc
