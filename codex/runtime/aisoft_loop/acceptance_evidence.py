"""Single-change snapshot. No owner, live Issue, task cache or completion side effects."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
from typing import Literal
from urllib.parse import urlsplit

from aisoft_change_name import ChangeName
from .change_audit import NUMBERED_DIRECTORY_RE
from .contract import (ContractError, LEGACY_DOCUMENTS, NEW_DOCUMENT_RE,
                       _classification_from_front_matter, parse_front_matter, resolve_summary)
from .route_policy import declared_documents, document_obligations, repository_context
from .ticket_execution import (SHA, _acceptance_ids, _pre_444_d3, digest, markdown_lines,
                               parse_plan, records, scope_matches)


class InputError(ValueError):
    """Safe, bounded diagnostics only. Never propagate raw parser messages."""


def _regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise InputError("拒绝链接或非常规文件")


def _version(repo, inputs):
    # Compare only the bytes we actually read. No status/diff filters, index
    # refresh, lazy object fetch, or scan of unrelated working files.
    stamp = "快照@" + digest(b"".join(inputs.values()))[:8]
    if not (repo / ".git").exists():
        return stamp

    def git(*args):
        return subprocess.run(["git", "-c", "core.fsmonitor=false", *args],
                              cwd=repo, env={"GIT_ALLOW_PROTOCOL": "", "GIT_OPTIONAL_LOCKS": "0",
                                             "GIT_NO_LAZY_FETCH": "1"},
                              capture_output=True, check=True).stdout.decode().strip()

    try:
        head = git("rev-parse", "--verify", "HEAD")
        files = git("ls-tree", head, "--", *inputs)
    except (subprocess.CalledProcessError, OSError):
        return stamp + " HEAD不可核"
    blobs = {}
    for line in files.splitlines():
        meta, name = line.split("\t")
        blobs[name] = meta.split()[-1]
    for path, data in inputs.items():
        blob = b"blob %d\0" % len(data) + data
        if blobs.get(path) != hashlib.sha1(blob).hexdigest():
            return f"{stamp} 工作区≠{head[:10]}"
    return f"{stamp} 本票=HEAD:{head[:10]}"


@dataclass
class Snapshot:
    path: str
    version: str
    summary: dict
    names: dict
    texts: dict
    evidence: str
    exempt: str


def _snapshot(repo, number):
    # Check links (including hard links) before the shared resolver opens
    # any document. Only enumerate names of sibling Issues.
    repo = repo.resolve()
    root = repo / "docs/changes"
    if root.parent.is_symlink() or root.is_symlink() or not root.is_dir():
        raise InputError("docs/changes 不可读取")
    matches = [p for p in root.iterdir()
               if (m := NUMBERED_DIRECTORY_RE.match(p.name)) and int(m[1]) == number]
    if len(matches) != 1 or matches[0].is_symlink() or not matches[0].is_dir():
        raise InputError("docs/changes 单票目录缺失、链接或歧义")
    directory = matches[0]
    change = ChangeName.parse_directory(directory.name, issue_number=number)
    for path in directory.iterdir():
        if NEW_DOCUMENT_RE.fullmatch(path.name) or path.name in LEGACY_DOCUMENTS.values():
            _regular(path)
    project = repo / ".aisoft/project.json"
    if project.parent.is_symlink() or project.is_symlink():
        raise InputError(".aisoft 项目声明越界")
    if project.exists():
        _regular(project)
    try:
        summary_path, summary = resolve_summary(repo, number)
    except ContractError as exc:
        role = re.search(r"documents\.(summary|spec|plan|verification)\b", str(exc))
        location = role[1] if role else "summary"
        raise InputError(f"#{number} {location} 映射、文件或合同无效") from exc
    names = declared_documents(summary, summary.get("documents") or LEGACY_DOCUMENTS)
    if "spec" not in names:
        raise InputError("缺少 spec")
    inputs, texts = {}, {}
    for role in LEGACY_DOCUMENTS:
        if role not in names:
            continue
        path = directory / names[role]
        _regular(path)
        data = path.read_bytes()
        inputs[path.relative_to(repo).as_posix()] = data
        text = texts[role] = data.decode("utf-8").replace("\r\n", "\n")
        info = parse_front_matter(text)
        if (info.get("issue") != str(number) or info.get("branch") != change.branch
                or info.get("gitea_url", summary.get("gitea_url")) != summary.get("gitea_url")
                or (role == "summary" and (info != summary or path != summary_path))):
            raise InputError(f"#{number} {role} 身份不符")
    url = urlsplit(str(summary.get("gitea_url", "")))
    if url.path and not url.path.rstrip("/").endswith(f"/issues/{number}"):
        raise InputError("summary Issue 地址不符")
    exempt = ""
    if "plan" not in names:
        if "effective_complexity" not in summary and not summary.get("route"):
            exempt = "旧合同"
        else:
            phase, _ = repository_context(summary, repo)
            obligations = document_obligations(_classification_from_front_matter(summary), change_control=phase)
            if obligations["plan"] == "required" and not _pre_444_d3(summary, obligations):
                raise InputError("缺少必需 plan")
            exempt = obligations["row"]
    relative = str(number) + ("/" if change.is_legacy else "-*/")
    return Snapshot(relative, _version(repo, inputs), summary, names, texts,
                    "V" if "verification" in names else "M", exempt)


def _quote(text):
    """Short excerpts only, from explicitly selected public fields. Fall back to location."""
    if (len(text) > 48 or re.search(r"地址|账号|密钥|口令|密码|凭据|邮箱|电话|姓名|路径|日志|令牌|私有|住址|联系人|手机|个人", text)
            or not re.fullmatch(r"[\u4e00-\u9fffA-Za-z0-9_ 、，。；（）()/]+", text)
            or re.search(r"(?<! )/|/(?! )|\d{4}", text)):
        return ""
    words = re.findall(r"[A-Za-z_0-9]+", text)
    if any(not re.fullmatch(r"(?:PR|CI|NOT|RUN|PASS|FAIL|head|required|verify|pull_request|Txx|[A-Z]?\d{1,3})", w)
           for w in words):
        return ""
    return text


PASSED = {"PASS", "通过"}
PARTIAL = {"部分", "部分通过"}
INCOMPLETE = PARTIAL | {"NOT RUN", "FAIL", "未运行", "失败", "未通过"}


def _verdict(status):
    # Strip presentation, not qualifiers such as 有条件通过 or 部分条件满足.
    value = re.sub(r"^\*\*(.+)\*\*$", r"\1", status).strip()
    lead = re.split("[，,；。]", value, maxsplit=1)[0].strip()
    return lead if lead in INCOMPLETE else value


def _outcome(status, evidence, detail):
    # A short quote never substitutes for the rest of the source. Include
    # only the final sentence for a partial result, where it describes the gap.
    value = _verdict(status)
    parts = [_quote(status) or _quote(value)]
    if value in PARTIAL:
        sentences = re.split("[。；]", evidence.rstrip("。；"))
        last = _quote(sentences[-1].strip())
        if last:
            parts.append(("…" if len(sentences) > 1 else "") + last)
    elif detail and value not in PASSED:
        parts.append(_quote(evidence))
    return " ".join(filter(None, parts))


def _stage_header(cells):
    layers = {"合同测试与核对", "受控反例或历史样本", "真实通信", "完整现场交付"}
    return {"验收", "当前结论", "完整现场交付"} <= set(cells) and len(layers.intersection(cells)) >= 2


def _result_header(cells):
    return set(cells) == {"AC", "结论", "证据"}


def _method_header(cells):
    return len(cells) == 2 and cells[0] in {"Acceptance criterion", "AC", "验收", "验收标准", "验收条件"}


def _select_table(candidates):
    """Keep unbound material visible without letting it vote on local rows."""
    local = [(s, columns) for s, columns, source in candidates if source.kind == "local"]
    table = _table(*local[0]) if len(local) == 1 else None
    # A malformed or repeated formal table needs review too. Keep only
    # bounded source positions, never untrusted heading text.
    lines = [s.line for s, _, source in candidates if source.kind == "unbound"
             or (table is None and source.kind == "local")]
    return table, lines


def _sites(label, lines):
    if not lines:
        return ""
    rest = f" 另{len(lines) - 3}处" if len(lines) > 3 else ""
    return f" {label}{_span(lines[:3])}{rest}"


def _result_table(sections):
    matches = []
    for s, source in sections:
        if not s.table_level():
            continue
        if s.title.lower() in RESULT_HEADINGS:
            columns = _result_header
        elif STAGE_HEADING.fullmatch(s.title):
            columns = _stage_header
        else:
            continue
        matches.append((s, columns, source))
    table, uncertain = _select_table(matches)
    if table is None:
        return None, uncertain
    columns, rows = table
    keys = ("AC", "结论", "证据") if "AC" in columns else ("验收", "当前结论", "完整现场交付")
    results = {}
    for n, cells in rows:
        ac, status, evidence = (cells[columns.index(key)] for key in keys)
        if ac in results or not re.fullmatch(r"AC-[1-9][0-9]{0,5}", ac):
            return None, [n]
        results[ac] = (n, status, evidence)
    return results, uncertain


def _custom_results(sections):
    # A plausible but noncanonical result table is unknown, not proof of
    # missing evidence. Do not consume its cells as current conclusions.
    for section, source in sections:
        if source.kind == "reference":
            continue
        for _, line in section.rows:
            cells = {c.strip() for c in line.split("|")}
            if (("AC" in cells and cells & {"结论", "状态"} and cells & {"证据", "依据"})
                    or _stage_header(cells)):
                return True
    return False


def _excluded_headers(sections):
    """Show where to check excluded AC comparisons and scenario tables."""
    for section, source in sections:
        for n, raw in section.rows:
            cells = [c.strip() for c in raw.split("|")]
            if len(cells) < 4 or cells[0] or cells[-1]:
                continue
            if cells[1] == "AC" or cells[1].startswith("场景"):
                name = cells[2] if cells[1] == "AC" else cells[1]
                line = source.line if source.kind == "reference" else section.line
                yield f"{line}/{n}{_quote(name)}"


def _receipt_index(text):
    """Use the execution reader for semantics. Index only keys of that same JSON."""
    data = records(text)
    if not data:
        return {}, {}
    match = re.search(r"^```aisoft-execution\n(.*?)\n```\s*$", text, re.M | re.S)
    raw = match[1]
    first = text.count("\n", 0, match.start(1)) + 1
    decoder = json.JSONDecoder()
    positions = {}

    def visit(pos, path):
        # JSON is already validated. Descend only into objects whose keys
        # are useful for locating tasks and AC verdicts, never logs or arrays.
        pos += 1
        while True:
            pos = re.compile(r"[\s,]*").match(raw, pos).end()
            if raw[pos] == "}":
                if len(path) == 2:
                    positions[(*path, None)] = first + raw.count("\n", 0, pos)
                return
            key, end = decoder.raw_decode(raw, pos)
            here = (*path, key)
            if here in positions:
                raise ContractError("duplicate receipt key")
            positions[here] = first + raw.count("\n", 0, pos)
            pos = re.compile(r"\s*:\s*").match(raw, end).end()
            if raw[pos] == "{" and len(path) < 3:
                visit(pos, here)
            _, pos = decoder.raw_decode(raw, pos)

    visit(len(raw) - len(raw.lstrip()), ())
    return data, positions


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _check_claim(snapshot, plan, data, tid, entry):
    """Offline subset of completed(). A different checkout/HEAD proves nothing."""
    task = plan["tickets"][tid]
    start = _mapping(entry.get("start"))
    if not start:
        return "缺回执"
    identity = _mapping(start.get("identity"))
    summary = snapshot.summary
    expected = {"issue": int(summary["issue"]), "branch": summary["branch"],
                "plan_path": f"docs/changes/{summary['branch'].split('/')[1]}/{snapshot.names['plan']}"}
    if "route_provider" in summary:
        expected["provider"] = summary["route_provider"]
    if start.get("ticket") != tid or any(identity.get(k) != v for k, v in expected.items()):
        return "回执身份冲突"
    base, head = entry.get("base"), entry.get("head")
    if (not all(isinstance(ref, str) and SHA.fullmatch(ref) for ref in (base, head))
            or base != start.get("ticket_base") or base == head):
        return "回执范围冲突"
    scope = parse_front_matter(snapshot.texts["spec"]).get("git_scope")
    if isinstance(scope, list) and not scope_matches({"scope": scope, "evidence": data}, start):
        return "回执范围冲突"
    if identity.get("semantic_hash") != entry.get("semantic_hash"):
        return "回执语义冲突"
    checks = entry.get("checks")
    if not isinstance(checks, list) or not checks:
        return "缺验证记录"
    for item in checks:
        check = _mapping(item)
        if (check.get("result") != "PASS" or not isinstance(check.get("command"), str)
                or not check["command"].strip() or not check.get("evidence")):
            return "验证缺失或失败"
    if (entry.get("semantic_hash") != plan["semantic_hash"]
            or entry.get("validation_sha256") != digest(task["validation"])):
        return None  # applicability across revisions must be checked separately
    if set(task["commands"]) - {c["command"] for c in checks}:
        return "缺必测"
    return ""


def _number(ac):
    return int(ac[3:])


def _span(values, prefix=""):
    """Lossless, ordered ranges of source lines or AC numbers."""
    groups = []
    for n in sorted(set(values)):
        if groups and n == groups[-1][1] + 1:
            groups[-1][1] = n
        else:
            groups.append([n, n])
    def interval(a, b):
        if a == b:
            return f"{prefix}{a}"
        separator = ("、" if b == a + 1 else "–") if prefix else "-"
        return f"{prefix}{a}{separator}{prefix}{b}"

    return ",".join(interval(a, b) for a, b in groups)


TASK_HEADING = re.compile(r"^(T[0-9]+)(?=[:：\s]|$)")
RESULT_HEADINGS = {"acceptance criteria 结果", "验收标准结果", "验收结果"}
STAGE_HEADING = re.compile(r"(T[0-9]+)[ ·]*分阶段验收")
MAPPING_HEADING = "测试与验收映射"
ISSUE_NUMBER = re.compile(r"#([1-9][0-9]*)")

# Read the legacy source fields as a whole. An edition, the review scope
# (03 §7), and the record type may be combined. Spaces within a field do
# not give e.g. an isolated English word authority over the surrounding text.
EDITION = re.compile(r"(?:(?:第?[一二三四五六七八九十百零〇两0-9]+|首|末|上|本|前|下)(?:轮|次)|[^\d]+-\d+)")
REVIEW_SCOPE = re.compile(r"(?:整批|逐票|方案|代码|独立|交叉|外部)+")
EXCERPT = re.compile(r"(?:审[核查]|复审)(?:原文(?:[节摘]录)?|[节摘]录)")
EXAMPLE = re.compile(r"(?:引用|受控|隔离|历史)?(?:[示反]例|examples?)(?:结果)?", re.I)
ANNOTATION = re.compile(r"（[^（）]*）|\([^()]*\)|【[^【】]*】|\[[^\[\]]*\]")


def _caption(title: str) -> str:
    return TASK_HEADING.sub("", title).lstrip(" \t·:：")


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _source_label(field: str) -> bool:
    # The issue key is metadata at either edge of a source field. Never
    # strip an embedded number out of a business name to create a label.
    number = ISSUE_NUMBER.match(field)
    if number:
        field = field[number.end():]
    end = field.rfind("#")
    if end >= 0 and ISSUE_NUMBER.fullmatch(field, end):
        field = field[:end]
    label = field.rstrip("0123456789").removesuffix("记录")
    edition = EDITION.match(label)
    if edition:
        label = label[edition.end():]
    if label in {"历史映射", "历史回放", "引用", "引文"} or EXAMPLE.fullmatch(label):
        return True
    scope = REVIEW_SCOPE.match(label)
    start = scope.end() if scope else 0
    if scope and not edition:
        # The scope and edition are independent fields in a review heading.
        after = EDITION.match(label, start)
        if after:
            start = after.end()
    return bool(EXCERPT.fullmatch(label, start))


@dataclass
class Section:
    title: str
    line: int
    depth: int = 0
    rows: list = field(default_factory=list)
    parents: tuple[Section, ...] = ()

    @property
    def task(self) -> str | None:
        match = TASK_HEADING.match(self.title)
        return match[1] if match else None

    def path(self):
        return (*self.parents, self)

    def table_level(self) -> bool:
        """Below the normal H2/H3 levels require a connected subsection."""
        return self.depth in (2, 3) or bool(
            self.parents and self.parents[-1].depth == self.depth - 1
            and self.parents[-1].table_level())

    def subtree(self, sections):
        """The same hierarchical boundaries used by the contract readers."""
        for part in sections:
            if part.line < self.line:
                continue
            if part is not self and part.depth <= self.depth:
                break
            yield part

    def body(self, sections):
        for part in self.subtree(sections):
            yield from part.rows


def _spec_reference(section: Section) -> bool:
    # An AC group is part of the declared set unless its principal heading
    # is itself a source. Topic names, annotations and issue numbers are free.
    for group in section.path():
        caption = group.title
        number = ISSUE_NUMBER.match(caption)
        if number:
            caption = caption[number.end():].lstrip(" \t·:：")
        primary = re.split(r"[·:：]", ANNOTATION.sub("", caption), maxsplit=1)[0]
        if _source_label(_compact(primary)):
            return True
    return False


def _criterion_rows(section, sections):
    for part in section.subtree(sections):
        quoted = _spec_reference(part)
        for line, text in part.rows:
            yield quoted, line, text


@dataclass(frozen=True)
class Source:
    kind: Literal["local", "reference", "unbound"]
    line: int


def _task_context(caption: str, name: str) -> str:
    """Remove only the declared field, never part of another source label."""
    if not name:
        return caption
    declared = _compact(name)
    label = _compact(caption)
    if label == declared:
        return ""
    # Check the full designation before accepting a shorter task name.
    # E.g. "审核" is not the subject of "审核 原文".
    if _source_label(label) or not label.startswith(declared):
        return caption
    # Locate the end in the original text, retaining the field separator.
    remaining = len(declared)
    for offset, char in enumerate(caption, 1):
        if not char.isspace():
            remaining -= 1
        if not remaining:
            break
    rest = caption[offset:]
    if not re.match(r"[\s·:：（(【\[#]", rest) and label != declared + "结果":
        return caption
    tail = rest.lstrip(" \t·:：")
    note = ANNOTATION.match(tail)
    if note:
        # A separate parenthesized purpose after the declared name.
        return note[0][1:-1] + "·" + tail[note.end():]
    return tail


def _field_source(field: str) -> Literal["reference", "mixed", "unbound", "local"]:
    # A coordinated caption cannot identify either subject on its own.
    subjects = [part for part in re.split(r"[与及和、]", field) if part]
    citations = [_source_label(part) for part in subjects]
    if any(citations):
        return "reference" if all(citations) else "mixed"
    if any(part.startswith("附录") or (part.startswith("历史") and
           part.endswith(("对照", "核对", "复核", "结果"))) for part in subjects):
        return "unbound"
    return "local"


def _evidence_source(path: tuple[Section, ...], issue: int, tasks: dict[str, str],
                     *, receipt: bool = False) -> Source:
    """Keep separate evidence containers independent across peer headings."""
    source = Source("local", 0)
    for group in path:
        stage = STAGE_HEADING.fullmatch(group.title)
        tid = stage[1] if stage else group.task
        name = tasks.get(tid, "") if tid else ""
        title = _task_context(_caption(group.title), name)
        leading = ISSUE_NUMBER.match(title)
        if leading:
            if leading[1] != str(issue):
                return Source("reference", group.line)
            if group.depth == 1:
                continue
            title = title[leading.end():].lstrip(" \t·:：")
        if ((tid and tasks and tid not in tasks)
                or any(n != str(issue) for n in ISSUE_NUMBER.findall(title))):
            source = Source("unbound", group.line)

        # Parse independent fields outside annotations. A typed record has
        # its own identity in a child of a mixed section. A table does not.
        for part in re.split(r"[·:：]", _compact(ANNOTATION.sub("", title))):
            role = _field_source(part)
            if role == "reference":
                return Source("reference", group.line)
            if role == "unbound" or (role == "mixed" and (not receipt or group is path[-1])):
                source = Source("unbound", group.line)
    return source


def _method_source(section: Section, issue: int) -> Source:
    # parse_plan owns the task declarations regardless of their captions.
    parents = tuple(p for p in section.parents if not (p.depth == 2 and p.task))
    return _evidence_source(parents, issue, {})


def _strip_comments(line: str, inside: bool) -> tuple[str, bool]:
    """A comment marker in an inline code span is literal Markdown."""
    if inside:
        _, end, line = line.partition("-->")
        if not end:
            return "", True
    if "<!--" not in line:
        return line, False
    # Respect paired backtick runs of the same length. An unclosed comment
    # extends to the following line, without consuming text before it.
    pieces, pos = [], 0
    for token in re.finditer(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)|<!--", line):
        if token.start() < pos or token[1]:
            continue
        pieces.append(line[pos:token.start()])
        end = line.find("-->", token.end())
        if end == -1:
            return "".join(pieces), True
        pos = end + 3
    return "".join(pieces) + line[pos:], False


def _markup(text: str) -> tuple[list[Section], list[tuple[Section, int, list[str]]]]:
    # Markdown headings and rows outside fences, blockquotes, HTML comments
    # and indented code. Preserve source line numbers, including front matter.
    lines, fences = markdown_lines(text)
    raw = text.splitlines(keepends=True)
    end = -1
    if lines and lines[0].rstrip() == "---":
        end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), -1)
    comment = False
    section = Section("", 0)
    sections = []
    claims = []
    parents = [section]
    opening = True
    for n, line in enumerate(lines, 1):
        if n <= end + 1 or (not comment and re.match(r"^(\s*>|    |\t)", line)):
            continue
        line, comment = _strip_comments(line, comment)
        if comment and not line.strip():
            continue
        title = re.match(r"^ {0,3}(#{1,6})\s+(.+)", line)
        if title:
            depth = len(title[1])
            while parents[-1].depth >= depth:
                parents.pop()
            section = Section(title[2].strip(), n, depth, parents=tuple(parents[1:]))
            # Summary already identified the document. Its opening title
            # names it. Later H1s (even the first H1 after a body) open scopes.
            if not (opening and depth == 1):
                parents.append(section)
            else:
                section = parents[0]
            if depth >= 2:
                sections.append(section)
        elif not comment and n in fences and raw[n - 1].rstrip() == "```aisoft-execution":
            claims.append((section, n, raw[n - 1:fences[n]]))
        elif line.strip():
            section.rows.append((n, line.rstrip()))
        if line.strip() or n in fences:
            opening = False
    return sections, claims


def _execution_text(claims, issue, titles):
    """Preserve the original rows and leave uniqueness and typing to records()."""
    typed = []
    uncertain = {}
    for group, line, block in claims:
        if _evidence_source(group.path(), issue, titles, receipt=True).kind == "local":
            typed.extend(["\n"] * (line - 1 - len(typed)))
            typed.extend(block)
            continue
        # A nonlocal record is neither a completion nor proof of absence.
        try:
            for tid, entry in records("".join(block)).get("tickets", {}).items():
                start = _mapping(_mapping(entry).get("start"))
                if _mapping(start.get("identity")).get("issue") == issue:
                    uncertain.setdefault(tid, line)
        except ContractError:
            pass  # Malformed example, no reliable ticket attribution.
    return "".join(typed), uncertain


def _table(section, columns):
    """Only interpret a single contiguous table with a real header and rule."""
    rows = [(n, [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])])
            for n, line in section.rows if line.startswith("|") and line.endswith("|")]
    if len(rows) < 2:
        return None
    header = rows[0][1]
    if (len(set(header)) != len(header) or not columns(header)
            or not all(re.fullmatch(r":?-{2,}:?", cell) for cell in rows[1][1])
            or any(n != rows[0][0] + i or len(cells) != len(header)
                   for i, (n, cells) in enumerate(rows))):
        return None
    return header, rows[2:]


def _task_lines(sections, tid):
    graph = next(s for s in sections if s.depth == 2 and s.title == "Ticket graph")
    task = next(s for s in sections if s.depth == 2 and s.task == tid)
    # parse_plan has already validated these fields. Match its level-two
    # boundaries even if an intermediate group happens to be named 示例.
    rows = graph.body(sections)
    fields = list(task.body(sections))
    row = next(n for n, line in rows if re.match(r"\|\s*" + tid + r"\s*\|", line))
    ac = next(n for n, line in fields if re.match(r"^- \*\*AC\*\*[:：]", line))
    check = next(n for n, line in fields if re.match(r"^- \*\*(验证|validation)\*\*[:：]", line))
    return row, ac, check


EMPTY_METHODS = {"", "-", "—", "待填写"}


class Report:
    def __init__(self, snapshot, selected):
        self.source = snapshot
        self.selected = selected
        self.lines = [f"{snapshot.path} {snapshot.version}"]
        self.problems = []
        self.spec = {}
        self.reference_lines = {}
        self.issue = int(snapshot.summary["issue"])
        self.tasks = {}
        self.titles = {}
        self.locations = {}
        self.methods = defaultdict(list)
        self.method_rows = []
        self.plan = {}
        self.results = {}
        self.entries = {}
        self.positions = {}
        self.dense = False
        self.complete = False
        self.blocked = False

    def applies(self, ac):
        return not self.selected or ac == self.selected

    def note(self, severity, reason, ac=None):
        if ac is not None and not self.applies(ac):
            return
        self.blocked |= severity == "BLOCK"
        self.problems.append((ac, severity, reason))

    def requirements(self):
        sections, _ = _markup(self.source.texts["spec"])
        criteria = [s for s in sections if s.depth in (2, 3)
                    and s.title.lower() in ("acceptance criteria", "验收标准", "验收条件")
                    and not _spec_reference(s)]
        if len(criteria) != 1:
            self.note("REVIEW", "S验收区缺失或歧义")
            return False
        unknown = []
        for reference, line, raw in _criterion_rows(criteria[0], sections):
            bullet = re.match(r"^\s*[-*]\s+(?:\[[ xX]\]\s*)?(.+)", raw)
            if not bullet:
                continue
            m = re.fullmatch(r"(AC-[1-9][0-9]{0,5})(?:\s*[:：.、-]\s*|\s+)(.+)", bullet[1])
            if reference:
                if m:
                    self.reference_lines.setdefault(m[1], line)
                continue
            if not m:
                unknown.append(line)
                continue
            if m[1] in self.spec:
                self.note("BLOCK", f"S{self.spec[m[1]][0]},{line}重复定义", m[1])
            else:
                self.spec[m[1]] = (line, m[2])
        # Keep an excluded identifier's location without treating a quotation
        # as a live requirement or suppressing unrelated unknown references.
        for ac in self.spec:
            self.reference_lines.pop(ac, None)
        refs = [line for ac, line in self.reference_lines.items() if self.applies(ac)]
        if refs:
            self.note("REVIEW", f"S{_span(refs)}引用区编号待核")
        if unknown or not self.spec:
            self.note("REVIEW", f"S{_span(unknown) or criteria[0].line}未覆盖无编号或未知格式")
        return bool(self.spec) and not unknown

    def coverage(self, known):
        if self.source.exempt:
            self.note("REVIEW", self.source.exempt + "免Plan，按S核对")
            return
        raw = self.source.texts["plan"]
        sections, _ = _markup(raw)
        try:
            self.plan = parse_plan(raw)
            self.tasks = self.plan["tickets"]
        except ContractError:
            self.note("REVIEW", "P任务格式未覆盖")
        if self.tasks:
            self.titles = {s.task: _caption(s.title) for s in sections
                           if s.depth == 2 and s.task in self.tasks}
            self.complete = all(t["status"] == "done" for t in self.tasks.values())
            assigned = set()
            for tid, task in self.tasks.items():
                try:
                    self.locations[tid] = _task_lines(sections, tid)
                except StopIteration:
                    # Location is not authority. Keep the validated graph,
                    # even when one source span cannot be reconstructed.
                    self.locations[tid] = ("?", "?", None)
                    if not self.selected or self.selected in task["ac"]:
                        self.note("REVIEW", f"P {tid} 行号待核")
                assigned.update(task["ac"])
                if known:
                    for ac in set(task["ac"]) - self.spec.keys() - self.reference_lines.keys():
                        self.note("BLOCK", f"P{self.locations[tid][1]}未知任务引用", ac)
            for ac in self.spec.keys() - assigned:
                self.note("BLOCK", f"S{self.spec[ac][0]}缺任务", ac)

        maps = [(s, _method_header, _method_source(s, self.issue)) for s in sections
                if s.table_level() and s.title == MAPPING_HEADING]
        table, unbound = _select_table(maps)
        if table is None:
            self.note("REVIEW", "P方法表缺失或歧义" + _sites("P", unbound))
            return
        if unbound:
            self.note("REVIEW", "P另有归属歧义的方法表" + _sites("P", unbound))
        uncertain = False
        for n, (ids, method) in table[1]:
            self.method_rows.append((n, ids, method))
            try:
                refs = _acceptance_ids(ids)
            except ContractError:
                uncertain = True
                self.note("REVIEW", f"P{n}映射格式未覆盖")
                continue
            for ac in refs:
                if known and ac not in self.spec and ac not in self.reference_lines:
                    self.note("BLOCK", f"P{n}未知映射", ac)
                if method in EMPTY_METHODS:
                    self.note("BLOCK", f"P{n}空方法", ac)
                self.methods[ac].append((n, method))
        if not uncertain:
            for ac in self.spec.keys() - self.methods.keys():
                self.note("BLOCK", f"S{self.spec[ac][0]}缺方法", ac)

    def owners(self, ac):
        return [tid for tid, task in self.tasks.items() if ac in task["ac"]]

    def task_line(self, tid, ac=None):
        row, ac_line, _ = self.locations[tid]
        return f"P{row} {tid} {self.tasks[tid]['status']} P{ac_line}" + (f" {ac}" if ac else "")

    def method_groups(self):
        # One line per original cell, preserving numeric suffixes and grouping
        # exactly. Only expose plain, nonempty lists, never notes or methods.
        rows = self.method_rows
        if not 1 <= len(rows) <= 16:
            return False
        ids_only = re.compile(r"AC-[1-9]\d{0,5}(?:\s*[、，,；;/]\s*AC-[1-9]\d{0,5})*")
        if any(n != rows[0][0] + i or not ids_only.fullmatch(ids)
               or method in EMPTY_METHODS for i, (n, ids, method) in enumerate(rows)):
            return False
        cells = [ids.replace("AC-", "") for _, ids, _ in rows]
        # Limit this optional excerpt to ten characters per display slot
        # on average, falling back to the indexed overview for longer lists.
        if sum(map(len, cells)) > 16 * 10:
            return False
        self.lines.append(f"P{_span(n for n, _, _ in rows)} 非空方法{len(rows)}行 AC-后缀")
        self.lines.extend(cells)
        return True

    def summary(self):
        count = len(self.spec)
        assigned = {ac for t in self.tasks.values() for ac in t["ac"]}
        if self.dense:
            self.lines.append(f"{count}项")
        elif not self.results and self.tasks and self.spec:
            ids = sorted(self.spec, key=_number)
            refs = _span(map(_number, ids), "AC-")
            self.lines.append(f"{count}项 S{_span(n for n, _ in self.spec.values())} {refs}")
            for tid, task in sorted(self.tasks.items())[:12]:
                self.lines.append(f"{self.task_line(tid)} {_span(map(_number, task['ac']), 'AC-')}")
            if len(self.tasks) > 12:
                self.lines.append(f"另{len(self.tasks) - 12}票，用 --ac AC-n 查询")
            if self.method_groups():
                return
            rows = {n for items in self.methods.values() for n, _ in items}
            coverage = "全" if self.methods.keys() == self.spec.keys() and not self.blocked else "待核"
            self.lines.append(f"方法{len(rows)}行P{_span(rows)}{coverage}")
        elif (count and not self.blocked and all(row[1] for row in self.results.values())
              and self.spec.keys() == assigned == self.methods.keys() == self.results.keys()):
            self.lines.append(f"{count}项 任务方法结论齐")
        else:
            self.lines.append(f"{count}项 任务{len(assigned)} 方法{len(self.methods)} 结论{len(self.results)}")

    def dense_results(self):
        # In a dense, consecutive table the line and ID both advance by one.
        # Keep every verdict in order within the normal 16-row display cap.
        # Only switch when at least half the rows would need separate notices
        # and a pending owner's start needs to be shown alongside them.
        if (self.selected or self.blocked or self.results.keys() != self.spec.keys()
                or not 1 <= len(self.results) <= 16):
            return False
        if list(self.results) != [f"AC-{n + 1}" for n in range(len(self.results))]:
            return False
        first = next(iter(self.results.values()))[0]
        if any(row[0] != first + i for i, row in enumerate(self.results.values())):
            return False
        quotes, pending, partial = [], set(), []
        restricted = 0
        for ac, (_, status, evidence) in self.results.items():
            if not _quote(status) or _verdict(status) in INCOMPLETE - PARTIAL:
                return False
            if _verdict(status) in PARTIAL:
                if len(self.owners(ac)) != 1 or not _quote(evidence):
                    return False
                tid = self.owners(ac)[0]
                if self.tasks[tid]["status"] != "in-progress" or set(_mapping(self.entries.get(tid))) != {"start"}:
                    return False
                pending.add(tid)
                partial.append(_number(ac))
                restricted += 1
            elif status not in PASSED:
                restricted += 1
            quotes.append(_outcome(status, evidence, False))
        if restricted * 2 < len(self.results) or not pending:
            return False
        for tid in sorted(pending):
            self.lines.append(f"{self.task_line(tid)} {self.receipt_location(tid)}仅start")
        last = first + len(quotes) - 1
        self.lines.append(f"{self.source.evidence}{first}-{last} 按AC\n" + "\n".join(quotes))
        self.dense = True
        if restricted > len(partial):
            self.note("REVIEW", "限定")
        self.note("PENDING", ",".join(map(str, partial)))
        return True

    def receipts(self, typed, uncertain):
        if not self.tasks:
            return
        try:
            data, self.positions = _receipt_index(typed)
        except ContractError:
            self.note("REVIEW", self.source.evidence + "回执歧义")
            return
        self.entries = data.get("tickets", {})
        if self.entries.keys() - self.tasks.keys():
            self.note("BLOCK", self.source.evidence + "回执任务未知")
        unmarked = []
        review = False
        for tid, task in sorted(self.tasks.items()):
            if self.selected and tid not in self.owners(self.selected):
                continue
            if not task["commands"]:
                unmarked.append(self.locations[tid][2])
            entry = _mapping(self.entries.get(tid))
            anchor = self.receipt_location(tid)
            if not typed.strip() and tid in uncertain:
                self.note("REVIEW", f"{self.source.evidence}{uncertain[tid]} {tid} 回执范围待核")
                continue
            if entry:
                review = True
            if task["status"] != "done":
                if entry.keys() & {"base", "head", "ac", "checks"}:
                    self.note("BLOCK", f"{self.task_line(tid)} {anchor}提前完成")
                elif tid in self.entries and (not _mapping(entry.get("start")) or task["status"] != "in-progress"):
                    self.note("REVIEW", f"{tid} {anchor}开始回执待核")
                continue
            problem = _check_claim(self.source, self.plan, data, tid, entry)
            if problem:
                if tid not in self.entries:
                    anchor = f"P{self.locations[tid][0]}"
                self.note("BLOCK", f"{tid} {anchor}{problem}")
                continue
            acs = _mapping(entry.get("ac"))
            if problem is None:
                self.note("REVIEW", f"{tid} {anchor}适用版本未定")
            elif acs.keys() - set(task["ac"]):
                self.note("BLOCK", f"{tid} {anchor}回执错项")
            for ac in task["ac"]:
                # Drift cannot make an explicit failure in the receipt pass.
                if acs.get(ac) != "PASS" and (problem is not None or ac in acs):
                    self.note("BLOCK", f"{tid} {self.receipt_location(tid, ac)}缺通过回执", ac)
        warnings = []
        if review:
            warnings.append("版本")
        if unmarked:
            where = "" if len(unmarked) == len(self.tasks) or None in unmarked else "P" + _span(unmarked)
            warnings.append(where + "观察?")
        if warnings:
            self.note("REVIEW", " ".join(warnings))

    def receipt_location(self, tid, ac=None):
        key = ("tickets", tid)
        line = self.positions.get(key, "")
        if ac is None and set(_mapping(self.entries.get(tid))) == {"start"}:
            end = self.positions.get((*key, None))
            if end and end != line:
                line = f"{line}-{end}"
        result = self.positions.get((*key, "ac", ac))
        return f"{self.source.evidence}{line}" + (f"/{result}" if result else "")

    def conclusions(self):
        source = self.source
        label = source.evidence
        raw = source.texts.get("verification", source.texts["summary"])
        groups, claims = _markup(raw)
        self.receipts(*_execution_text(claims, self.issue, self.titles))
        sections = [(g, _evidence_source(g.path(), self.issue, self.titles)) for g in groups]
        formal, ambiguous = _result_table(sections)
        if ambiguous:
            self.note("REVIEW", label + "结果区歧义" + _sites(label, ambiguous))
            if formal is None:
                return
        self.results = formal or {}
        missing = [ac for ac in self.spec if self.applies(ac)
                   and (ac not in self.results or not self.results[ac][1])]
        if missing:
            ids = _span(_number(a) for a in missing)
            excluded = ""
            if not self.results and not self.selected:
                headers = list(_excluded_headers(sections))[:3]
                if headers:
                    excluded = " 排除" + " ".join(headers)
            unknown = formal is None and _custom_results(sections)
            required = self.complete and label == "V" and not unknown
            if len(missing) == len(self.spec) and not self.selected:
                ids = ""
            note = "，自定义表待核" if unknown else "，免Verification" if label == "M" else ""
            self.note("BLOCK" if required else "REVIEW",
                      f"{label}1-{len(raw.splitlines())}缺正式结论{ids}{excluded}{note}")
        if not missing and self.dense_results():
            return
        for ac, (line, status, evidence) in self.results.items():
            if not self.applies(ac):
                continue
            owners = self.owners(ac)
            pending = any(self.tasks[t]["status"] != "done" for t in owners)
            prefix = f"{label}{line}"
            quote = _outcome(status, evidence, self.selected is not None)
            message = f"{prefix} {quote}".rstrip()
            if ac not in self.spec:
                self.note("REVIEW", f"{prefix}未知结果", ac)
            elif _verdict(status) in INCOMPLETE:
                severity = "PENDING" if pending else "REVIEW"
                if len(owners) == 1:
                    tid = owners[0]
                    entry = _mapping(self.entries.get(tid))
                    if not pending and _mapping(entry.get("ac")).get(ac) == "PASS":
                        severity = "BLOCK"
                        message += f" ↔ {self.receipt_location(tid, ac)} PASS"
                    elif set(entry) == {"start"}:
                        message += f" {self.receipt_location(tid)}仅start"
                    if not self.selected:
                        message += " " + self.task_line(tid, ac if pending else None)
                self.note(severity, message, ac)
            elif _verdict(status) not in PASSED:
                if status:
                    self.note("REVIEW", message, ac)
            elif self.selected:
                self.lines.append(message)

    def render(self):
        if self.selected:
            ac = self.selected
            if ac in self.spec:
                line, requirement = self.spec[ac]
            else:
                line, requirement = self.reference_lines[ac], ""
            # Prefer a self-contained obligation when the whole field is long.
            clauses = re.split("[，。；及]", requirement)
            obligation = next((c for c in clauses if re.search(r"必须|应当|\brequired\b", c)), requirement)
            owners = self.owners(ac)
            self.lines.insert(1, ("" if owners else ac + " ") + f"S{line} {_quote(obligation)}".rstrip())
            self.lines.extend(self.task_line(tid, ac) for tid in owners)
            if self.methods[ac]:
                self.lines.append("方法P" + _span(n for n, _ in self.methods[ac]))
        else:
            self.summary()
        problems = sorted(self.problems, key=lambda x: _number(x[0]) if x[0] else 0)
        previous = None
        for ac, severity, message in problems[:16]:
            self.lines.append(" ".join(filter(None, (severity if previous != severity else "",
                                                      ac if not self.selected and ac and not message.endswith(" " + ac) else "", message))))
            previous = severity
        if len(problems) > 16:
            self.lines.append(f"另{len(problems) - 16}条，用 --ac AC-n 查询")
        if self.blocked and not any(p[1] == "BLOCK" for p in problems[:16]):
            self.lines.append("BLOCK 详见单项")
        return "\n".join(self.lines), self.blocked


def diagnose(repo: Path, issue: str, ac: str | None) -> tuple[str, bool]:
    if not re.fullmatch(r"[1-9][0-9]*", issue):
        raise InputError("需要规范正整数 Issue")
    report = Report(_snapshot(repo, int(issue)), ac)
    known = report.requirements()
    report.coverage(known)
    if ac is not None and ac not in report.spec:
        if ac not in report.reference_lines or not (report.owners(ac) or ac in report.methods):
            raise InputError("AC 编号无效或不存在")
    report.conclusions()
    return report.render()
