"""Concrete provider routes, read from the one governed Markdown policy (#427).

This is a bounded interpreter of that table, not another classifier or scheduler.
Unsupported policy syntax fails instead of quietly keeping obsolete decisions.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from typing import Mapping
from urllib.parse import urlsplit

from .classification import Classification
from .contract import ContractError

ROOT = Path(__file__).resolve().parents[3]
POLICY_RELATIVE = Path('skills/aisoft-platform/references/route-policy.md')
LEGACY_PROVIDERS = ('codex', 'claude', 'cursor')
PROVIDERS = (*LEGACY_PROVIDERS, 'antigravity', 'kimi')
# Only this archived transition preserves all three existing routes. A change
# in grammar, obligations or review policy needs its own compatibility proof.
THREE_TOOL_POLICY = 'b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef'
FIVE_TOOL_POLICY = '476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d'
ROLE_KEYS = frozenset({'planner', 'implementer'})
LEGACY_ROLE_KEYS = ROLE_KEYS | {'plan_reviewer', 'code_reviewer'}
LEGACY_REVIEWS = ('cross-provider', 'cross-provider+security')


def policy_path() -> Path:
    source = ROOT / POLICY_RELATIVE
    if source.is_file():
        return source
    # Project bundle: the same source has three provider landings. Never read HOME
    # or choose an execution provider by whichever plugin happens to be installed.
    project = ROOT.parent.parent
    paths = [project / tool / POLICY_RELATIVE for tool in ('.agents', '.claude', '.cursor')]
    paths = [p for p in paths if p.is_file()]
    if not paths or len({p.read_bytes() for p in paths}) != 1:
        raise ContractError('route policy missing or provider copies disagree')
    return paths[0]


def _codes(text: str) -> list[str]:
    return re.findall(r'`([^`]+)`', text)


def _table(text: str, heading: str, width: int) -> list[list[str]]:
    try:
        section = text.split(heading + '\n', 1)[1].split('\n## ', 1)[0]
    except IndexError as exc:
        raise ContractError(f'route policy missing {heading}') from exc
    rows = [[c.strip() for c in line.strip().strip('|').split('|')]
            for line in section.splitlines() if line.startswith('|') and not line.startswith('|---')]
    if len(rows) < 2 or any(len(row) != width for row in rows):
        raise ContractError(f'route policy invalid table {heading}')
    return rows[1:]


def known_skills() -> set[str]:
    names = {p.parent.name for p in (ROOT / 'skills').glob('*/SKILL.md')}
    for manifest in (ROOT / 'codex/vendor').glob('*/*/manifest.json'):
        names.update(s['name'] for s in json.loads(manifest.read_text())['skills'])
    if not names:
        project = ROOT.parent.parent
        for tool in ('.agents', '.claude', '.cursor'):
            names.update(p.parent.name for p in (project / tool / 'skills').glob('*/SKILL.md'))
        # Claude's official plugins are intentionally not copied into its project
        # landing. The released policy declares their required route vocabulary;
        # verify its shipped digest rather than inspecting HOME or mistaking a
        # missing project copy for an unknown plugin. This proves source names,
        # never installation or actual invocation. Extra skills still need a
        # visible SKILL.md or the source vendor manifest.
        history = ROOT / 'usage/bundle.json'
        if not history.is_file():
            raise ContractError('released route vocabulary unavailable')
        bundle = json.loads(history.read_text())
        released = next((m for m in bundle['releases'][-1]['members']
                         if m['source'] == str(POLICY_RELATIVE)), None)
        path = policy_path()
        if not released or hashlib.sha256(path.read_bytes()).hexdigest() != released['sha256']:
            raise ContractError('exported policy differs from its released source digest')
        text = path.read_text()
        for row in _table(text, '## 推导表', 10):
            names.update(s for s in _codes(row[-1]) if not s.startswith('@'))
        for row in _table(text, '## Provider 映射', 3):
            names.update(_codes(' '.join(row[1:])))
        for row in _table(text, '## 细化规则', 3):
            if row[2].startswith('skills '):
                names.update(_codes(row[2]))
    return names


def concrete_skills(value: object) -> list[str]:
    if not isinstance(value, str):
        raise ContractError('route.skills must be a string of concrete skills')
    skills = [s.strip() for s in value.split(',')]
    if not skills or len(set(skills)) != len(skills) or any(not re.fullmatch(r'[a-z0-9][a-z0-9-]*', s) for s in skills):
        raise ContractError('route.skills contains empty, duplicate or unexpanded skills')
    unknown = set(skills) - known_skills()
    if unknown:
        raise ContractError('route.skills unknown: ' + ', '.join(sorted(unknown)))
    return skills


def _risky(text: str, classification: Classification, high_risk: set[str]) -> bool:
    type_rule = re.search(r'`change_type` 为 (.*?) 视同含高风险 flag', text, re.S)
    if type_rule is None or not _codes(type_rule[1]):
        raise ContractError('unsupported policy risk type definition')
    return bool(set(classification.risk_flags) & high_risk) or classification.change_type in _codes(type_rule[1])


def _row_index(effective: str | None, change_control: str, risky: bool) -> int:
    """Index into R1..R5, first match from the top."""
    return (0 if effective is None else 1 if effective == 'complex' and change_control == 'development'
            else 2 if effective == 'complex' and risky else 3 if effective == 'complex' else 4)


# The 文档义务 table (#436). Its conditions are pinned like the route rows: a prose
# edit to their meaning needs an interpreter update, never a silent pass.
DOCUMENT_ROWS = [('D1', 'R1'), ('D2', 'R2 且含高风险 flag'), ('D3', 'R2'), ('D4', 'R3 或 R4'),
                 ('D5', 'R5 且 `change_control: development`'), ('D6', 'R5')]


def document_obligations(classification: Classification, *, change_control: str = 'production',
                         policy: Path | None = None) -> dict:
    """Which spec form and whether a plan this classification owes, read from the policy."""
    if change_control not in ('production', 'development'):
        raise ContractError('unsupported change_control')
    text = (policy or policy_path()).read_text(encoding='utf-8')
    rows = _table(text, '## 文档义务', 4)
    if [(r[0], r[1]) for r in rows] != DOCUMENT_ROWS:
        raise ContractError('unsupported document obligation rows; revalidate interpreter')
    values = [(_codes(r[2]), _codes(r[3])) for r in rows]
    if any(spec not in (['none'], ['lite'], ['full']) or plan not in (['none'], ['required'])
           for spec, plan in values):
        raise ContractError('invalid document obligation values')
    try:
        high_risk = set(_codes(text.split('**高风险 flag**：', 1)[1].split('。', 1)[0]))
    except IndexError as exc:
        raise ContractError('missing policy risk definitions') from exc
    effective = classification.route(change_control=change_control).effective_complexity
    risky = _risky(text, classification, high_risk)
    index = _row_index(effective, change_control, risky)
    # #486: only a development-phase small stops at D5; any other small owes a plan (D6).
    row = (0, 1 if risky else 2, 3, 3, 4 if change_control == 'development' else 5)[index]
    spec, plan = values[row][0][0], values[row][1][0]
    from .contract import _required_roles
    declared = _required_roles(list(classification.required_docs))
    roles = ['summary'] + (['spec'] if spec != 'none' else []) + (['plan'] if plan == 'required' else [])
    if 'verification' in declared:
        roles.append('verification')
    return {'row': rows[row][0], 'spec': spec, 'plan': plan, 'required_docs': roles}


def approved_without_plan(summary: Mapping[str, object], obligations: Mapping[str, object]) -> bool:
    """An approved contract that never declared a plan its row started to require.

    #444 (D3) and #486 (D6) are not retroactive, and the platform holds no
    verifiable approval time, so the approved summary's own fields decide. A new
    contract is stopped earlier: confirmation point 1's document preflight reports
    the missing plan before approval. D2 and D4 stay strict (#436). A D6 contract
    whose PR is already open was approved before it, so it stays exempt; D3 keeps
    the #444 reading, approved only.
    """
    from .contract import PR_BEARING_STATUSES, _required_roles
    statuses = {'D3': {'approved'}, 'D6': {'approved'} | PR_BEARING_STATUSES}
    return (summary.get('status') in statuses.get(obligations['row'], ())
            and 'plan' not in _required_roles(summary.get('required_docs')))


def declared_documents(summary: Mapping[str, object], documents: Mapping[str, str]) -> dict:
    """The documents a change really carries.

    An explicit `documents` mapping is taken as written. A legacy summary has no
    mapping and the resolver infers all four fixed basenames, so only its declared
    required_docs count; otherwise an optional legacy plan would look present.
    """
    if isinstance(summary.get('documents'), Mapping):
        return dict(documents)
    from .contract import _required_roles
    roles = _required_roles(summary.get('required_docs'))
    return {role: name for role, name in documents.items() if role in roles}


def checked_scope(text: str, prefix: str, parsed: dict):
    """Use the same literal projection as the Git reader, without claiming site authority."""
    from aisoft_main_integration import GitError, SCOPE_LIMIT, scope_projection
    try:
        return scope_projection(text.split('\n---\n', 1)[0], prefix, parsed=parsed)
    except GitError as exc:
        raise ContractError(f'spec 范围预检 {exc.code}：{exc}。逐表核对精确路径、顺序和上限 {SCOPE_LIMIT}') from exc


def document_preflight(repo: Path, number: int) -> list[str]:
    """Confirmation point 1 check of the mapped documents (#436); returns the gaps.

    It answers early what the typed push answers last: the spec exists, is bound to
    this change and carries a git_scope that covers every mapped document.
    """
    from .contract import (_classification_from_front_matter, _required_roles, parse_front_matter,
                           resolve_documents, resolve_summary)
    try:
        summary_path, summary = resolve_summary(repo, number)
    except (ContractError, OSError, ValueError) as error:
        return [f'映射文档不完整：{error}；创建 summary documents 里声明的文件，或改正映射']
    try:
        phase, _ = repository_context(summary, repo)
        obligations = document_obligations(_classification_from_front_matter(summary), change_control=phase)
        declared = _required_roles(summary.get('required_docs'))
    except (ContractError, OSError, ValueError) as error:
        return [f'summary 读不出判级或文档声明：{error}']
    if obligations['spec'] == 'none':
        return ['判级未决（文档义务 D1），先完成判级再写 spec']
    missing = [role for role in obligations['required_docs'] if role not in declared]
    if missing:
        return [f'summary required_docs 缺 {role}：在 required_docs 与 documents 里加上它并创建 '
                f'{role}-<slug>-<YYMMDD>.md（文档义务 {obligations["row"]}）' for role in missing]
    try:
        documents = declared_documents(summary, resolve_documents(repo, number))
    except ContractError as error:
        return [f'映射文档不完整：{error}']
    directory = summary_path.parent
    from aisoft_change_name import ChangeName, ChangeNameError
    try:
        expected = ChangeName.parse_directory(directory.name, issue_number=number).branch
    except ChangeNameError as error:
        return [f'change 目录名不合法：{error}']
    try:
        text = (directory / documents['spec']).read_text(encoding='utf-8')
        spec = parse_front_matter(text)
    except (ContractError, OSError, KeyError, UnicodeError) as error:
        return [f'spec 读不出 front matter：{error}']
    gaps = []
    if summary.get('branch') != expected:
        gaps.append(f'summary 的 branch 必须是 {expected}')
    if str(spec.get('issue')) != str(number) or spec.get('branch') != expected:
        gaps.append(f'spec 的 issue/branch 必须是 {number} 与 {expected}')
    scope = spec.get('git_scope')
    if not isinstance(scope, list) or not scope:
        gaps.append('spec 缺 git_scope：在 spec front matter 写 git_scope 列表，列出全部映射文档与将提交的文件')
    else:
        prefix = directory.resolve().relative_to(Path(repo).resolve()).as_posix() + '/'
        try:
            checked_scope(text, prefix, spec)
        except ContractError as exc:
            gaps.append(str(exc))
        absent = sorted(prefix + name for name in documents.values() if prefix + name not in scope)
        gaps.extend(f'spec 的 git_scope 漏了映射文档 {path}' for path in absent)
    return gaps


def resolve_route(classification: Classification, *, provider: str,
                  change_control: str = 'production', platform_repo: bool = True,
                  splits_into_issues: bool = False, policy: Path | None = None) -> dict:
    if change_control not in ('production', 'development'):
        raise ContractError('unsupported change_control')
    path = policy or policy_path()
    data = path.read_bytes()
    policy_digest = hashlib.sha256(data).hexdigest()
    supported = LEGACY_PROVIDERS if policy_digest == THREE_TOOL_POLICY else PROVIDERS
    if provider not in supported:
        raise ContractError('route_provider must explicitly be one of: ' + ', '.join(supported))
    text = data.decode('utf-8')
    rows = _table(text, '## 推导表', 10)
    mappings = _table(text, '## Provider 映射', 3)
    refinements = _table(text, '## 细化规则', 3)
    if [r[0] for r in rows] != ['R1', 'R2', 'R3', 'R4', 'R5'] or [r[0] for r in refinements] != ['M1','V1','G1','C1']:
        raise ContractError('unsupported route policy row/rule order')
    if [m[0] for m in mappings] != list(supported):
        raise ContractError('unsupported provider mapping')
    # Conditions are a small, explicit grammar. Prose edits to their semantics
    # require an interpreter update; no unknown condition silently passes.
    row_conditions = [
        '无 `effective_complexity`、`contract_effect: unclear` 或 `confidence: low`',
        'complex 且 `change_control: development`',
        'complex，`production`，含高风险 flag', 'complex，`production`，无高风险 flag', 'small',
    ]
    rule_conditions = ['R5 且 `change_type: bugfix`', 'R4 且 `required_docs` 含 `verification`',
                       'R3 或 R4，且（`change_type: feature` 或 `contract_effect: add` 或一个阶段要拆成多个 Issue）',
                       '`change_control: development`']
    if [r[1] for r in rows] != row_conditions or [r[1] for r in refinements] != rule_conditions:
        raise ContractError('unsupported route policy condition; revalidate interpreter')
    try:
        high_risk = set(_codes(text.split('**高风险 flag**：',1)[1].split('。',1)[0]))
    except IndexError as exc:
        raise ContractError('missing policy risk definitions') from exc
    effective = classification.route(change_control=change_control).effective_complexity
    risky = _risky(text, classification, high_risk)
    row_index = _row_index(effective, change_control, risky)
    row = rows[row_index]
    cells = [_codes(c) for c in row[2:]]
    if any(len(c) != 1 for c in cells[:-1]) or not cells[-1]:
        raise ContractError('invalid policy route values')
    values = [c[0] for c in cells[:-1]]
    route = dict(zip(('process','tier','effort','method','verify'), values[:5]))
    route['review'] = values[5 if platform_repo else 6]
    mapping = mappings[supported.index(provider)]
    if any(len(_codes(c)) != 1 for c in mapping[1:]):
        raise ContractError('invalid concrete provider mapping')
    obligations = dict(zip(('@plan','@completion'), [_codes(c)[0] for c in mapping[1:]]))
    skills = [obligations.get(s, s) for s in cells[-1]]
    rules = [row[0]]
    actions = [re.sub(r'`[^`]+`', 'VALUE', r[2]) for r in refinements]
    if actions != ['method 改为 VALUE', 'verify 改为 VALUE', 'skills 最前面加 VALUE', 'confirm 改为 VALUE']:
        raise ContractError('unsupported policy modifier action')
    from .contract import _required_roles, ROUTE_VALUES
    roles = _required_roles(list(classification.required_docs))
    closed = {r[0]: frozenset(_codes(r[1])) for r in _table(text, '## 取值闭集', 2)}
    if closed != ROUTE_VALUES:
        raise ContractError('unsupported policy closed sets; update contract validator')
    modifiers = {r[0]: _codes(r[2]) for r in refinements}
    if any(len(v) != 1 for v in modifiers.values()):
        raise ContractError('invalid policy modifier values')
    confirm = '2'
    for key, applies, field in (
        ('M1', row_index == 4 and classification.change_type == 'bugfix', 'method'),
        ('V1', row_index == 3 and 'verification' in roles, 'verify'),
        ('G1', row_index in (2,3) and (classification.change_type == 'feature' or classification.contract_effect == 'add' or splits_into_issues), 'prepend'),
        # #440: the development phase (before the first production release) keeps
        # only confirmation point 1.
        ('C1', change_control == 'development', 'confirm'),
    ):
        if applies:
            value = modifiers[key][0]
            if field == 'confirm': confirm = value
            elif field == 'prepend': skills.insert(0, value)
            else: route[field] = value
            rules.append(key)
    if route['review'] != ('none' if row_index == 0 else 'human-merge') or 'code-review' in skills:
        raise ContractError('unsupported review obligation in active route policy')
    route['skills'] = ', '.join(concrete_skills(', '.join(skills)))
    route['confirm'] = confirm
    from .contract import validate_route
    validate_route({'route': route, 'effective_complexity': effective,
                    'contract_effect': classification.contract_effect, 'confidence': classification.confidence})
    documents = document_obligations(classification, change_control=change_control, policy=path)
    return {'route_provider': provider, 'route': route, 'matched_rules': rules, 'documents': documents,
            'policy_sha256': policy_digest, 'policy_path': str(path)}


def repository_context(summary: Mapping[str, object], repo: Path | None = None) -> tuple[str, bool]:
    from .change_control import declared_change_control, resolve_change_control
    path = urlsplit(str(summary.get('gitea_url', ''))).path.strip('/').split('/')
    if len(path) < 4 or path[-2] != 'issues':
        raise ContractError('route context requires an exact repository Issue URL')
    owner, name = path[-4:-2]
    # A project-declared checkout carries its own change_control (#434).
    declared = declared_change_control(repo, f'{owner}/{name}') if repo is not None else None
    phase = declared if declared is not None else resolve_change_control(name)
    return phase, (owner, name) == ('admin', 'aisoft-platform')


def execution_entry(route: Mapping[str, str], provider: str) -> str:
    """Required skills and the provider's execution default are different facts."""
    mappings = _table(policy_path().read_text(), '## Provider 映射', 3)
    engines = {_codes(row[1])[0] for row in mappings}
    selected = set(concrete_skills(route['skills'])) & engines
    if len(selected) > 1:
        raise ContractError('execution entry is ambiguous; concrete route contains multiple plan engines')
    if selected:
        return selected.pop()
    return _codes(next(row[1] for row in mappings if row[0] == provider))[0]


def _validate_roles(summary: Mapping[str, object]) -> None:
    roles = summary['roles']
    if not isinstance(roles, dict) or set(roles) not in (ROLE_KEYS, LEGACY_ROLE_KEYS):
        raise ContractError('roles rule 2: expected planner and implementer, optionally both legacy reviewer keys')
    for key, value in roles.items():
        allowed = PROVIDERS if key in ROLE_KEYS else (*LEGACY_PROVIDERS, 'none')
        if value not in allowed:
            raise ContractError(f'roles rule 3: {key} must be one of ' + ', '.join(allowed))
    if roles['implementer'] != summary['route_provider']:
        raise ContractError('roles rule 4: implementer must match route_provider')


def _execution_card(stored: dict, policy: dict) -> dict:
    """Keep approved overrides, with retired review fields confined to the stored card and differences."""
    active = dict(stored)
    if active.get('review') in LEGACY_REVIEWS:
        active['review'] = policy['review']
    # Older projects may lack a local copy of the retired skill. Remove it
    # before vocabulary lookup, but still reject duplicates and empty lists.
    if not isinstance(active.get('skills'), str):
        raise ContractError('route.skills must be a string of concrete skills')
    skills = [s.strip() for s in active['skills'].split(',')]
    if 'code-review' in skills:
        if skills.count('code-review') != 1:
            raise ContractError('duplicate code-review in historical skills')
        skills.remove('code-review')
        active['skills'] = ', '.join(skills)
    return active


def validate_provider_route(summary: Mapping[str, object], *, change_control: str | None = None,
                            platform_repo: bool | None = None, repo: Path | None = None) -> None:
    """Provider-aware cards are strict; historical cards remain read-only compatible."""
    if 'route_provider' not in summary:
        return
    provider = summary['route_provider']
    if provider not in PROVIDERS or not isinstance(summary.get('route'), dict):
        raise ContractError('route_provider requires a concrete provider and route card')
    from .contract import _classification_from_front_matter
    if change_control is None or platform_repo is None:
        change_control, platform_repo = repository_context(summary, repo)
    actual = summary['route']
    if 'roles' in summary:
        _validate_roles(summary)
    expected = resolve_route(_classification_from_front_matter(summary), provider=provider,
                             change_control=change_control, platform_repo=platform_repo)['route']
    concrete_skills(_execution_card(actual, expected)['skills'])
    differences = [key for key in expected if actual.get(key) != expected[key]]
    # #507: only the former defaults are compatible without a named override.
    # Leave every other difference (including provider, skills and proof) intact.
    if platform_repo and expected['process'] == 'complex-production' and actual.get('review') in LEGACY_REVIEWS:
        differences.remove('review')
    if (not platform_repo and expected['verify'] == 'full+reverse-proof'
            and actual['skills'] == expected['skills'] + ', code-review'):
        differences.remove('skills')
    # #440: a card written before C1 keeps confirm 2 where the policy now says 1.
    # Two confirmation points are strictly more than the policy asks, so the
    # stored card stays valid and resolve-route reports the difference instead.
    if actual.get('confirm') == '2' and expected.get('confirm') == '1':
        differences = [key for key in differences if key != 'confirm']
    reason = str(summary.get('override_reason') or '')
    # A stale classification override is not blanket authority to change skills.
    if differences and any(not re.search(r'\b' + key + r'\b', reason) for key in differences):
        raise ContractError('route contradicts provider/policy; explicit override_reason must name: ' + ', '.join(differences))


def resolve_issue_route(repo: Path, number: int, provider: str) -> dict:
    from .contract import resolve_summary, _classification_from_front_matter
    _, summary = resolve_summary(repo, number)
    if 'route_provider' in summary and summary['route_provider'] != provider:
        raise ContractError('explicit provider conflicts with summary.route_provider')
    phase, platform = repository_context(summary, repo)
    result = resolve_route(_classification_from_front_matter(summary), provider=provider,
                           change_control=phase, platform_repo=platform)
    existing = summary.get('route') or {}
    result['differences'] = {k: {'stored': existing.get(k), 'resolved': v}
                             for k,v in result['route'].items() if existing.get(k) != v}
    if 'route_provider' in summary:
        result['policy_route'] = result['route']
        result['route'] = _execution_card(existing, result['policy_route'])
        result['override_reason'] = summary.get('override_reason', '')
    result['historical_card'] = 'route_provider' not in summary
    # #442: say which phase the route was resolved under (project.json first).
    result['change_control'] = phase
    result['issue'] = number
    return result
