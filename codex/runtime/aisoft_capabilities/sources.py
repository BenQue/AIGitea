"""Bounded fixed-object inventory. Never executes the target tree's code."""
from __future__ import annotations

from datetime import datetime, timezone
from contextlib import contextmanager
from pathlib import Path
import json
import os
import re
import subprocess
import selectors
import signal
import time
import sys
import hashlib
from bisect import bisect_right
import tempfile
from urllib.parse import unquote, urlsplit

from .permissions import Permission, QueryRefused, safe_label, safe_path
from aisoft_loop import contract as contract_module
from aisoft_loop.contract import (ContractError, resolve_documents, resolve_summary,
                                 resolve_required_documents)

SHA = re.compile(r'[0-9a-f]{40}')
FEATURE = re.compile(r'F-[A-Z]+-[0-9]+')
LINK = re.compile(r'\[([^\]\n]+)\]\(([^\s)]+)\)')
MAX_BYTES = 32 * 1024 * 1024
MAX_OBJECT = 4 * 1024 * 1024
MAX_ENTRIES = 30000
MAX_HISTORY = 4000
MAX_NAVIGATION = 300


class SourceGap(Exception):
    """Authorized source is incomplete; a safe partial answer is still possible."""
    def __init__(self, kind, path=None):
        self.kind, self.path = kind, path
        super().__init__(kind)



class GitSource:
    """An already authorized repository. CLI separately verifies its binding."""
    def __init__(self, repo: Path, at: str, repository: str, permission=None, *, instance=None):
        self.permission = permission or Permission()
        self.permission.require()
        if any(k.startswith('GIT_') and k not in ('GIT_PAGER', 'GIT_EDITOR') for k in os.environ):
            raise QueryRefused('ambient Git overrides are unsupported')
        if not isinstance(at, str) or not SHA.fullmatch(at):
            raise QueryRefused('invalid commit')
        self.repo, self.at, self.repository = Path(repo).resolve(), at, repository
        self.instance = instance
        self.used = 0
        self.cache = {}
        self.gaps = []
        self.incomplete = set()
        # Do not inherit caller-controlled alternate object stores or replace refs.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1',
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS='0',
                        GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='')
        try:
            if self.run('cat-file', '-t', at).strip() != 'commit':
                raise QueryRefused('invalid commit')
        except SourceGap as exc:
            raise QueryRefused('invalid commit') from exc
        self.entries = {}
        try:
            raw = self.run('ls-tree', '-rz', '--full-tree', at)
        except SourceGap as exc:
            self.gap(exc.kind, 'tree')
            raw = ''
        for entry in raw.split('\0'):
            if not entry:
                continue
            meta, path = entry.split('\t', 1)
            mode, kind, oid = meta.split()
            safe_path(path)
            if len(self.entries) == MAX_ENTRIES:
                self.gap('tree-limit', 'tree')
                break
            self.entries[path] = (mode, kind, oid)

    def gap(self, kind, category, **details):
        row = {'kind': kind, 'category': category, **details}
        if row not in self.gaps:
            self.gaps.append(row)
        self.incomplete.add(category)

    def run(self, *args):
        return self.process(['git', '--no-pager', '-c', 'core.fsmonitor=false',
                             '-c', 'core.hooksPath=/dev/null', '-c', 'protocol.allow=never', *args], failure_kind='missing-object')

    def process(self, argv, *, env=None, failure_kind='source-unavailable'):
        if self.used >= MAX_BYTES:
            raise SourceGap('read-limit')
        output = bytearray()
        try:
            with subprocess.Popen(argv, cwd=self.repo, env=env or self.env, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, start_new_session=(os.name == 'posix')) as proc:
                try:
                    deadline = time.monotonic() + 30
                    with selectors.DefaultSelector() as selector:
                        selector.register(proc.stdout, selectors.EVENT_READ)
                        while selector.get_map():
                            remaining = deadline - time.monotonic()
                            if remaining <= 0:
                                raise SourceGap('read-timeout')
                            for key, _ in selector.select(remaining):
                                chunk = os.read(key.fd, min(65536, MAX_BYTES + 1))
                                if not chunk:
                                    selector.unregister(key.fileobj)
                                    continue
                                self.used += len(chunk)
                                if self.used > MAX_BYTES:
                                    raise SourceGap('read-limit')
                                output.extend(chunk)
                    if proc.wait(timeout=max(0.001, deadline - time.monotonic())):
                        raise SourceGap(failure_kind)
                except BaseException:
                    try:
                        if os.name == 'posix':
                            os.killpg(proc.pid, signal.SIGKILL)
                        else:
                            proc.kill()
                    except ProcessLookupError:
                        pass
                    proc.wait()
                    raise
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise SourceGap('source-unavailable') from exc
        try:
            return output.decode('utf-8')
        except UnicodeError as exc:
            raise QueryRefused('unsupported source') from exc

    def read(self, path):
        self.permission.require()
        safe_path(path)
        if path not in self.cache:
            entry = self.entries.get(path)
            if not entry:
                raise SourceGap('missing-object', path)
            if entry[:2] not in (('100644', 'blob'), ('100755', 'blob')):
                raise QueryRefused('unsafe source')
            if int(self.run('cat-file', '-s', entry[2])) > MAX_OBJECT:
                raise SourceGap('object-limit', path)
            self.cache[path] = self.run('cat-file', 'blob', entry[2])
        return self.cache[path]

    def ref(self, path, line=1, end=None):
        safe_path(path)
        return {'repository': self.repository, 'commit': self.at, 'path': path,
                'line': line, 'end_line': end or line}


def local_link(source, origin, target):
    """Classify every observed link; never echo or follow an outside target."""
    outside = {'available': False, 'disposition': 'out-of-scope', 'reason': 'outside-fixed-tree'}
    u = urlsplit(target)
    if u.scheme or u.netloc or u.query:
        return outside
    raw = unquote(u.path)
    if raw.startswith('/') or '\\' in raw:
        return outside
    parts = list(Path(origin).parent.parts) if raw else []
    if raw:
        for part in raw.split('/'):
            if part == '..':
                if not parts:
                    return outside
                parts.pop()
            elif part not in ('', '.'):
                parts.append(part)
        path = '/'.join(parts)
    else:
        path = origin
    try:
        safe_path(path)
    except QueryRefused:
        return outside
    fragment = unquote(u.fragment)
    if fragment and safe_label(fragment, limit=1024) is None:
        return outside
    result = {'path': path, 'fragment': fragment, 'available': False,
              'line': None, 'disposition': 'missing'}
    if path not in source.entries:
        return {**result, 'reason': 'missing-file'}
    line, end = 1, 1
    if fragment:
        try:
            text = source.read(path)
        except SourceGap as exc:
            return {**result, 'reason': exc.kind}
        lm = re.fullmatch(r'L([1-9][0-9]*)(?:-L([1-9][0-9]*))?', fragment)
        if lm:
            line, end = int(lm[1]), int(lm[2] or lm[1])
            if end < line or end > len(text.splitlines()):
                return {**result, 'reason': 'missing-line'}
        else:
            line = None
            for n, row in enumerate(text.splitlines(), 1):
                heading = re.match(r'^#{1,6}\s+(.+?)\s*#*$', row)
                slug = re.sub(r'[^\w\- ]', '', heading[1].lower()).replace(' ', '-') if heading else None
                if slug == fragment or re.search(r'<a\s+id=[\"\']' + re.escape(fragment) + r'[\"\']', row):
                    line = n
                    break
            if line is None:
                return {**result, 'reason': 'missing-anchor'}
            end = line
    return {**result, 'available': True, 'line': line, 'end_line': end, 'disposition': 'located'}


def count(rows, *, complete=True, basis='fixed Git object set'):
    return {'seen': len(rows), 'denominator': len(rows) if complete else None,
            'complete': complete, 'basis': basis,
            'destinations': {d: sum(r['disposition'] == d for r in rows)
                             for d in sorted({r['disposition'] for r in rows})}}


def collection_coverage(scans, kind, repository, permission=None):
    """Reconcile already-authorized typed receipts, never fetch a collection.

    This seam accepts isolated material in T01. There is no CLI import switch,
    site connection or authorization inference from a receipt's contents.
    """
    (permission or Permission()).require()
    if kind not in ('issues', 'pulls') or not isinstance(scans, list) or len(scans) != 2:
        raise QueryRefused('unverifiable collection')
    sets, reasons, totals = [], set(), []
    for scan in scans:
        if scan.get('repository') != repository or scan.get('kind') != kind:
            raise QueryRefused('unverifiable collection')
        if scan.get('restricted'):
            raise QueryRefused('source unavailable for this channel')
        pages = scan.get('pages')
        if not isinstance(pages, list) or not pages or len(pages) > 1000:
            raise QueryRefused('unverifiable collection')
        total = scan.get('total')
        if total is not None and (type(total) is not int or total < 0):
            raise QueryRefused('unverifiable collection')
        totals.append(total)
        seen, empty = {}, False
        for n, page in enumerate(pages, 1):
            if page.get('page') != n:
                reasons.add('missing-page')
            objects = page.get('items')
            if not isinstance(objects, list):
                raise QueryRefused('unverifiable collection')
            if empty and objects:
                reasons.add('premature-empty-page')
            empty = not objects
            for obj in objects:
                number, native_id = obj.get('number'), obj.get('id')
                if type(number) is not int or type(native_id) is not int or min(number, native_id) <= 0:
                    raise QueryRefused('unverifiable collection')
                is_pull = bool(obj.get('pull_request')) or obj.get('type') == 'pull'
                if kind == 'issues' and is_pull:
                    reasons.add('wrong-object-type')
                    continue
                if kind == 'pulls' and not is_pull:
                    reasons.add('wrong-object-type')
                    continue
                if number in seen:
                    reasons.add('duplicate-object')
                # No arbitrary source fields (including body/URL/author) escape.
                seen[number] = (native_id, obj.get('updated_at'))
        if not empty:
            reasons.add('terminal-page-unproven')
        if scan.get('limit_reached'):
            reasons.add('scan-limit')
        if total is None:
            reasons.add('unknown-total')
        elif total != len(seen):
            reasons.add('count-mismatch')
        sets.append(seen)
    if sets[0] != sets[1] or totals[0] != totals[1]:
        reasons.add('collection-changed')
    denominator = totals[0] if totals[0] == totals[1] else None
    return {'kind': kind, 'seen': len(sets[-1]), 'denominator': denominator,
            'complete': not reasons, 'limitations': sorted(reasons),
            'objects': [{'repository': repository, 'kind': kind, 'number': n, 'id': v[0]}
                        for n, v in sorted(sets[-1].items())]}


def read_collection(fetch_receipt, kind, repository, permission):
    """Boundary seam for authorized receipts; the CLI has no site reader in T01."""
    permission.require()
    first = fetch_receipt()
    permission.require()
    second = fetch_receipt()
    permission.require()
    return collection_coverage([first, second], kind, repository, permission)


@contextmanager
def document_snapshot(source):
    """Feed the unchanged resolver byte-identical files and pinned legacy history.

    This private disposable directory is not a checkout or registered worktree.
    Only documentation and resolver data are materialized; target code and Git config never execute.
    """
    with tempfile.TemporaryDirectory(prefix='aisoft-capabilities-') as temp:
        root = Path(temp).resolve()
        objects = (source.repo / source.run('rev-parse', '--git-path', 'objects').strip()).resolve()
        (root / '.git/objects/info').mkdir(parents=True)
        (root / '.git/refs').mkdir()
        (root / '.git/HEAD').write_text(source.at + '\n')
        (root / '.git/objects/info/alternates').write_text(str(objects) + '\n')
        (root / '.git/config').write_text('[core]\nrepositoryformatversion = 0\nbare = false\n')
        for path, entry in source.entries.items():
            document = path.startswith('docs/changes/') and path.endswith('.md')
            metadata = (path == 'skills/aisoft-platform/references/route-policy.md'
                        or re.fullmatch(r'skills/[^/]+/SKILL.md', path)
                        or re.fullmatch(r'codex/vendor/[^/]+/[^/]+/manifest.json', path)
                        or path in ('codex/config/gitea-governance.json', '.aisoft/project.json'))
            if not document and not metadata:
                continue
            if entry[:2] not in (('100644', 'blob'), ('100755', 'blob')):
                continue
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                target.write_text(source.read(path), encoding='utf-8')
            except SourceGap as exc:
                source.gap(exc.kind, 'changes', source=path)
        yield root


def resolver_worker(root, compatible=True):
    """Private trusted worker: only data ROOT changes, never imported target code.

    Separate process prevents environment/global changes leaking into callers.
    The unchanged resolver reads fixed policy/skill/manifest bytes from root.
    """
    from aisoft_loop import route_policy
    from aisoft_loop.contract import parse_front_matter
    route_policy.ROOT = root
    rows = {}
    for directory in sorted((root / 'docs/changes').iterdir()):
        match = re.fullmatch(r'([1-9][0-9]*)(?:-[a-z0-9-]+)?', directory.name)
        if not match or not directory.is_dir():
            continue
        number = int(match[1])
        try:
            # Missing fixed policy/phase data is a reader limitation, not a
            # declaration defect. Do not let the resolver fall back to the host.
            candidates = list(directory.glob('summary-*.md')) + list(directory.glob('00-summary.md'))
            routed = any('route_provider' in parse_front_matter(p.read_text()) for p in candidates)
            if routed and (not compatible or
                           not (root / route_policy.POLICY_RELATIVE).is_file() or
                           not any((root / 'skills').glob('*/SKILL.md')) or
                           not (root / 'codex/config/gitea-governance.json').is_file()):
                rows[directory.name] = {'error': 'resolver-version-limited'}
                continue
            if routed:
                try:
                    policy_text = route_policy.policy_path().read_text()
                    for heading, width in (('## 推导表', 10), ('## Provider 映射', 3), ('## 细化规则', 3)):
                        route_policy._table(policy_text, heading, width)
                except ContractError:
                    rows[directory.name] = {'error': 'resolver-version-limited'}
                    continue
            mapped = resolve_documents(root, number)
            summary_path, summary = resolve_summary(root, number)
            obligations = resolve_required_documents(root, number)
            rows[directory.name] = {'mapped': mapped, 'summary': summary,
                                    'summary_path': summary_path.relative_to(root).as_posix(),
                                    'obligations': obligations}
        except (ContractError, OSError, ValueError, KeyError, TypeError, AssertionError):
            rows[directory.name] = {'error': 'mapping-unresolved'}
    print(json.dumps(rows, ensure_ascii=False))


def resolved_snapshot(source, snapshot):
    runtime = Path(contract_module.__file__).resolve().parents[1]
    dependencies = ('aisoft_loop/contract.py', 'aisoft_loop/route_policy.py',
                    'aisoft_loop/change_control.py', 'aisoft_loop/classification.py', 'aisoft_change_name.py')
    compatible = all('codex/runtime/' + p in source.entries and
                     source.read('codex/runtime/' + p).encode() == (runtime / p).read_bytes()
                     for p in dependencies)
    worker = ('import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); '
              'from aisoft_capabilities.sources import resolver_worker; '
              'resolver_worker(Path(sys.argv[2]),sys.argv[3] == \"1\")')
    env = {k: v for k, v in source.env.items() if not k.startswith('AISOFT_')}
    env['AISOFT_GOVERNANCE_MANIFEST'] = str(snapshot / 'codex/config/gitea-governance.json')
    env['GIT_PAGER'] = 'cat'
    env['GIT_CONFIG_COUNT'] = '3'
    for n, (key, value) in enumerate((('core.fsmonitor', 'false'), ('core.hooksPath', '/dev/null'),
                                    ('protocol.allow', 'never'))):
        env[f'GIT_CONFIG_KEY_{n}'] = key
        env[f'GIT_CONFIG_VALUE_{n}'] = value
    return json.loads(source.process([sys.executable, '-I', '-B', '-c', worker,
                                      str(runtime), str(snapshot), '1' if compatible else '0'], env=env))


def change_sources(source, path_features):
    directories = sorted({p.split('/')[2] for p in source.entries
                          if p.startswith('docs/changes/') and len(p.split('/')) > 3
                          and p.split('/')[2] != '_template'})
    rows = []
    if not directories:
        return rows
    with document_snapshot(source) as snapshot:
        try:
            resolved = resolved_snapshot(source, snapshot)
        except SourceGap as exc:
            source.gap(exc.kind, 'changes')
            resolved = {}
        for directory in directories:
            prefix = f'docs/changes/{directory}'
            row = {'path': prefix, 'features': [], 'documents': {},
                   'disposition': 'unclassified', 'verification': 'unknown',
                   'evidence': source.ref(prefix)}
            rows.append(row)
            match = re.fullmatch(r'([1-9][0-9]*)(?:-[a-z0-9-]+)?', directory)
            if not match:
                row['disposition'] = 'legacy-unresolved'
                continue
            number = int(match[1])
            row['issue'] = number
            try:
                data = resolved.get(directory, {'error': 'resolver-version-limited'})
                if 'error' in data:
                    row['disposition'] = data['error']
                    source.gap(data['error'], 'changes', source=prefix)
                    continue
                mapped, summary = data['mapped'], data['summary']
                summary_path, obligations = data['summary_path'], data['obligations']
                # Repository context is part of identity, not a title heuristic.
                issue_url = urlsplit(str(summary.get('gitea_url', '')))
                if issue_url.path != f'/{source.repository}/issues/{number}':
                    raise ContractError('repository mismatch')
                if source.instance and issue_url.scheme + '://' + issue_url.netloc != source.instance:
                    raise ContractError('instance mismatch')
                if summary.get('issue') not in (number, str(number)):
                    raise ContractError('issue mismatch')
                if summary.get('branch') != f'change/{directory}':
                    raise ContractError('branch mismatch')
                row['documents'] = {role: prefix + '/' + name for role, name in mapped.items()
                                    if prefix + '/' + name in source.entries}
                # A missing optional legacy role is not a failed obligation.
                row['verification'] = ('located' if 'verification' in row['documents'] else
                                       'missing' if 'verification' in obligations['required_docs'] else 'not-required')
                features = set()
                for path in row['documents'].values():
                    for n, text in enumerate(source.read(path).splitlines(), 1):
                        for _, target in LINK.findall(text):
                            link = local_link(source, path, target)
                            if link and link['available']:
                                features.update(path_features.get(link['path'], ()))
                row['features'] = sorted(features)
                row['disposition'] = 'linked' if features else 'unclassified'
                row['evidence'] = source.ref(summary_path)
                row['relation_basis'] = 'explicit local document links; semantics unverified'
            except ContractError:
                source.gap('mapping-unresolved', 'changes', source=prefix)
                # One parser problem stays one source problem. Do not echo text.
                row['disposition'] = 'mapping-unresolved'
                row['limitation'] = 'existing resolver rejected mapping; inspect fixed original'
    return rows


def reachable_paths(source, items):
    """Navigation relationships only; shared documents may belong to many IDs."""
    result = {}
    for item in items:
        queue = [(r['path'], r['line'], r.get('end_line', r['line'])) for r in item['evidence']]
        seen = set()
        while queue:
            path, start, end = queue.pop()
            if (path, start) in seen:
                continue
            seen.add((path, start))
            result.setdefault(path, set()).add(item['feature'])
            if len(seen) > MAX_NAVIGATION:
                source.gap('navigation-limit', 'navigation', origin=item['origin'])
                break
            # Follow a section, not adjacent unrelated sections. Non-Markdown
            # targets are terminal source objects, never executable instructions.
            if not path.endswith('.md') or path.startswith(('docs/changes/', 'archive/')):
                continue
            try:
                lines = source.read(path).splitlines()
            except SourceGap as exc:
                source.gap(exc.kind, 'navigation', source=path)
                continue
            heading = re.match(r'^(#{1,6})\s', lines[start-1]) if start <= len(lines) else None
            if heading is None and start <= len(lines) and re.search(r'<a\s+id=', lines[start-1]):
                # Explicit HTML anchor immediately preceding a heading.
                for candidate in lines[start:start+2]:
                    heading = re.match(r'^(#{1,6})\s', candidate)
                    if heading:
                        break
            entered_heading = False
            stop = len(lines) if heading else min(len(lines), end)
            for n in range(start-1, stop):
                next_heading = re.match(r'^(#{1,6})\s', lines[n])
                if heading and next_heading:
                    if entered_heading and len(next_heading[1]) <= len(heading[1]):
                        break
                    entered_heading = True
                for _, target in LINK.findall(lines[n]):
                    link = local_link(source, path, target)
                    if link and link['available']:
                        queue.append((link['path'], link['line'], link['end_line']))
    return result


def historical_entries(source, sha):
    """Safe names and exact old lines; no commit messages or author identities."""
    if sha is None:
        return {}
    raw = source.run('ls-tree', '-z', sha, '--', 'README.md')
    if not raw:
        return {}
    meta, path = raw.rstrip('\0').split('\t')
    mode, kind, oid = meta.split()
    if mode not in ('100644', '100755') or kind != 'blob':
        raise QueryRefused('unsafe historical navigation')
    if int(source.run('cat-file', '-s', oid)) > MAX_OBJECT:
        raise SourceGap('object-limit', path)
    text = source.run('cat-file', 'blob', oid)
    rows = {}
    for n, line in enumerate(text.splitlines(), 1):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 3 and FEATURE.fullmatch(cells[0]):
            if cells[0] in rows:
                source.gap('duplicate-feature', 'history', feature=cells[0], commit=sha,
                           origins=[{k: rows[cells[0]][k] for k in ('commit', 'path', 'line')},
                                    {'commit': sha, 'path': path, 'line': n}])
                continue
            rows[cells[0]] = {'name': safe_label(cells[1]), 'commit': sha, 'path': path, 'line': n,
                             '_name_key': hashlib.sha256(cells[1].encode()).hexdigest()}
    return rows


def history_sources(source, path_features):
    rows, entries_cache = [], {}

    def entries(sha):
        if sha not in entries_cache:
            entries_cache[sha] = historical_entries(source, sha)
        return entries_cache[sha]

    try:
        commits = source.run('rev-list', '--parents', source.at).splitlines()
    except SourceGap as exc:
        source.gap(exc.kind, 'history')
        return rows
    if len(commits) > MAX_HISTORY:
        source.gap('history-limit', 'history')
        commits = commits[:MAX_HISTORY]
    for line in commits:
        sha, *parents = line.split()
        args = ['diff-tree', '--no-ext-diff', '--no-textconv', '--root', '--no-commit-id', '-r', '-M', '--name-status', '-z']
        args += [parents[0], sha] if parents else [sha]
        try:
            tokens = iter(source.run(*args).rstrip('\0').split('\0'))
            changes, features = [], set()
            for status in tokens:
                if not status:
                    continue
                if not re.fullmatch(r'[ACDMRTUXB][0-9]*', status):
                    raise QueryRefused('unsupported history')
                path = safe_path(next(tokens))
                change = {'status': status, 'path': path}
                if status.startswith(('R', 'C')):
                    change = {'status': status, 'old_path': path, 'path': safe_path(next(tokens))}
                changes.append(change)
                for name in (change.get('old_path'), change['path']):
                    features.update(path_features.get(name, ()))
            paths = [c['path'] for c in changes]
            entry_changes = []
            if 'README.md' in paths:
                before, after = entries(parents[0] if parents else None), entries(sha)
                for fid in sorted(before.keys() | after.keys()):
                    kind = ('added' if fid not in before else 'removed' if fid not in after else
                            'renamed' if before[fid]['_name_key'] != after[fid]['_name_key'] else None)
                    if kind:
                        clean = lambda x: {k: v for k, v in x.items() if not k.startswith('_')} if x else None
                        entry_changes.append({'feature': fid, 'kind': kind,
                                              'before': clean(before.get(fid)), 'after': clean(after.get(fid))})
            rows.append({'commit': sha, 'parents': parents, 'merge': len(parents) > 1,
                         'changes': changes, 'features': sorted(features), 'entry_changes': entry_changes,
                         'kind': 'empty' if not paths else 'documentation-only' if all(p.endswith('.md') for p in paths) else 'mixed-or-code',
                         'relation_basis': 'changed paths overlap explicit navigation; semantics unverified',
                         'disposition': 'linked' if features else 'unclassified'})
        except SourceGap as exc:
            source.gap(exc.kind, 'history', commit=sha)
            if exc.kind == 'read-limit':
                break
    return rows


def json_key_lines(text):
    """Locate each JSON key by structural path, including repeated source names."""
    decoder, result = json.JSONDecoder(), {}
    newlines = [n for n, c in enumerate(text) if c == '\n']

    def space(i):
        while i < len(text) and text[i].isspace():
            i += 1
        return i

    def visit(i, path, depth=0):
        if depth > 100:
            raise QueryRefused('invalid publication structure')
        i = space(i)
        if text[i] == '{':
            i = space(i + 1)
            while text[i] != '}':
                start = i
                key, i = decoder.raw_decode(text, i)
                if not isinstance(key, str) or path + (key,) in result:
                    raise QueryRefused('ambiguous publication')
                result[path + (key,)] = bisect_right(newlines, start) + 1
                i = space(i)
                if text[i] != ':':
                    raise QueryRefused('invalid publication')
                i = space(visit(i + 1, path + (key,), depth + 1))
                if text[i] != ',':
                    break
                i = space(i + 1)
            return i + 1
        if text[i] == '[':
            i, n = space(i + 1), 0
            while text[i] != ']':
                i = space(visit(i, path + (n,), depth + 1))
                n += 1
                if text[i] != ',':
                    break
                i = space(i + 1)
            return i + 1
        return decoder.raw_decode(text, i)[1]

    visit(0, ())
    return result


def publication_sources(source, path_features):
    text = source.read('usage/bundle.json')
    bundle, lines = json.loads(text), json_key_lines(text)
    if not isinstance(bundle.get('members'), list) or not isinstance(bundle.get('releases'), list) or not bundle['releases']:
        raise QueryRefused('invalid publication')
    publication, releases = {}, {}

    def member(row):
        path = safe_path(row['source'])
        target = safe_path(row['target']) if 'target' in row else None
        mode = safe_label(row['mode'])
        if mode is None:
            raise QueryRefused('invalid publication identity')
        return path, target, mode

    for n, m in enumerate(bundle['members']):
        key = member(m)
        path, target, mode = key
        evidence = source.ref('usage/bundle.json', lines['members', n, 'source'])
        if key in publication:
            publication[key]['origins'].append(evidence)
            continue
        publication[key] = {'source': path, 'target': target, 'mode': mode,
                            'features': sorted(path_features.get(path, ())),
                            'evidence': evidence, 'origins': [evidence],
                            'disposition': 'located' if path in source.entries else 'missing'}
        if path not in source.entries:
            source.gap('missing-publication', 'publication', source=path, origin=evidence)
    for n, release in enumerate(bundle['releases']):
        version = safe_label(release['version'])
        if version is None:
            raise QueryRefused('invalid publication identity')
        for m, row in enumerate(release['members']):
            path, target, mode = member(row)
            key = (version, path, target, mode)
            evidence = source.ref('usage/bundle.json', lines['releases', n, 'members', m, 'source'])
            if key in releases:
                releases[key]['origins'].append(evidence)
                continue
            releases[key] = {'version': version, 'source': path, 'target': target, 'mode': mode,
                             'features': sorted(path_features.get(path, ())),
                             'evidence': evidence, 'origins': [evidence],
                             'disposition': 'historical-declaration', 'hash_verification': 'not-run'}
    return list(publication.values()), list(releases.values()), bundle


def inventory(source, *, observed_at=None):
    source.permission.require()
    items, navigation, deferred = [], {}, []
    ids = {}
    try:
        readme = source.read('README.md')
    except SourceGap as exc:
        source.gap(exc.kind, 'entries', source='README.md')
        source.incomplete.update(('navigation', 'deferred'))
        readme = ''
    in_deferred, deferred_header = False, False
    for n, row in enumerate(readme.splitlines(), 1):
        cells = [c.strip() for c in row.strip().strip('|').split('|')]
        heading = re.match(r'^##\s+(.+)', row)
        if heading:
            in_deferred = bool(re.search(r'未实施|延期|待实施', heading[1]))
            deferred_header = False
        if in_deferred and row.startswith('|') and not re.match(r'^\|[ :|-]+$', row):
            if not deferred_header:
                deferred_header = True
            else:
                deferred.append({'title': safe_label(cells[0]), 'origin': source.ref('README.md', n),
                                 'disposition': 'deferred', 'features': [], 'status': 'not-implemented-or-unverified'})
        feature_row = len(cells) >= 3 and FEATURE.fullmatch(cells[0])
        refs = []
        for _, target in LINK.findall(row):
            link = local_link(source, 'README.md', target)
            key = (link.get('path'), link.get('fragment')) if 'path' in link else ('outside', target)
            origin = source.ref('README.md', n)
            if key not in navigation:
                navigation[key] = {**link, 'origins': []}
            navigation[key]['origins'].append(origin)
            if link['available']:
                refs.append(source.ref(link['path'], link['line'], link['end_line']))
        if feature_row:
            if cells[0] in ids:
                source.gap('duplicate-feature', 'entries', feature=cells[0],
                           origins=[ids[cells[0]], source.ref('README.md', n)])
                continue
            ids[cells[0]] = source.ref('README.md', n)
            items.append({'feature': cells[0], 'name': safe_label(cells[1]),
                          'depth': 'located' if refs else 'missing-navigation',
                          'status': 'unknown', 'evidence': refs, 'origin': ids[cells[0]],
                          'limitations': ['navigation does not prove behavior'],
                          'next': '核对规则、实现、测试与实际执行原件'})
            if not refs:
                source.gap('missing-entry', 'entries', feature=cells[0], origin=ids[cells[0]])
    navigation = list(navigation.values())
    for link in navigation:
        if link['disposition'] == 'missing':
            source.gap('missing-navigation', 'navigation', source=link['path'],
                       fragment=link['fragment'], reason=link['reason'], origins=link['origins'])
    if not items:
        source.gap('missing-formal-entries', 'entries', source='README.md')
    path_features = reachable_paths(source, items)
    try:
        changes = change_sources(source, path_features)
    except SourceGap as exc:
        source.gap(exc.kind, 'changes')
        directories = sorted({p.split('/')[2] for p in source.entries if p.startswith('docs/changes/')
                              and len(p.split('/')) > 3 and p.split('/')[2] != '_template'})
        changes = [{'path': 'docs/changes/' + p, 'disposition': 'not-read', 'documents': {}, 'features': []}
                   for p in directories]
    for change in changes:
        for path in change['documents'].values():
            path_features.setdefault(path, set()).update(change['features'])
    for link in navigation:
        link['features'] = sorted(path_features.get(link.get('path'), ()))
        link['attribution'] = 'linked' if link['features'] else 'unclassified'
    publication, release_members, bundle = [], [], None
    try:
        publication, release_members, bundle = publication_sources(source, path_features)
    except SourceGap as exc:
        source.gap(exc.kind, 'publication', source='usage/bundle.json')
        source.incomplete.add('release_members')
    history = history_sources(source, path_features)
    for change in changes:
        change['candidate_history'] = [r['commit'] for r in history
                                       if any(c['path'].startswith(change['path'] + '/') for c in r['changes'])]
    source_files = [{'path': p, 'object': meta[2], 'mode': meta[0],
                     'features': sorted(path_features.get(p, ())),
                     'disposition': 'linked' if path_features.get(p) else 'unclassified'}
                    for p, meta in sorted(source.entries.items())
                    if p.startswith(('skills/', 'codex/tools/', 'codex/runtime/', 'usage/'))
                    or ('/' not in p and p.endswith('.md'))]
    for item in items:
        fid = item['feature']
        item['related_sources'] = {
            'paths': sorted(p for p, features in path_features.items() if fid in features),
            'changes': [r['path'] for r in changes if fid in r['features']],
            'history': [r['commit'] for r in history if fid in r['features']],
            'publication': [r['source'] for r in publication if fid in r['features']]}
    try:
        if source.run('rev-parse', '--is-shallow-repository').strip() == 'true':
            source.gap('shallow-history', 'history')
    except SourceGap as exc:
        source.gap(exc.kind, 'history')
    complete = lambda name: name not in source.incomplete and 'tree' not in source.incomplete
    rows = {'navigation': navigation, 'changes': changes, 'history': history,
            'publication': publication, 'source_files': source_files,
            'release_members': release_members, 'deferred': deferred}
    coverage = {name: count(value, complete=complete(name)) for name, value in rows.items()}
    coverage.update({'entries': {'seen': len(items), 'denominator': len(items) if complete('entries') else None,
                                 'complete': complete('entries')},
                     'tree': {'seen': len(source.entries), 'denominator': len(source.entries) if complete('tree') else None,
                              'complete': complete('tree')},
                     'source_attribution': {'linked_changes': sum(bool(r['features']) for r in changes),
                                            'unclassified_changes': sum(not r['features'] for r in changes)},
                     'deep_review': {'reviewed': 0, 'denominator': len(items) if complete('entries') else None},
                     'behavior_verification': {'denominator': None, 'verified': 0}})
    coverage['navigation']['relations'] = sum(len(r['origins']) for r in navigation)
    coverage['publication'].update(declarations=len(bundle['members']) if bundle else None,
                                   source_objects=len({m['source'] for m in publication}))
    coverage['release_members']['declarations'] = sum(len(r['members']) for r in bundle['releases']) if bundle else None
    runtime = Path(contract_module.__file__).resolve().parents[1]
    fingerprints = {p: hashlib.sha256((runtime / p).read_bytes()).hexdigest()
                    for p in ('aisoft_loop/contract.py', 'aisoft_loop/route_policy.py', 'aisoft_loop/change_control.py',
                              'aisoft_loop/classification.py', 'aisoft_change_name.py')}
    result = {'scope': {'repository': source.repository, 'commit': source.at, 'instance': source.instance,
                        'source': 'git', 'observed_at': observed_at or datetime.now(timezone.utc).isoformat(),
                        'publication_version': safe_label(bundle['releases'][-1]['version']) if bundle else None,
                        'history_scope': 'all commits reachable from target; each diff against first parent',
                        'resolver': {'implementation_sha256': fingerprints, 'data': 'fixed Git snapshot; isolated worker; no host manifest'},
                        'protected_main_verified': False},
              'coverage': coverage, 'items': items, 'sources': rows, 'gaps': source.gaps,
              'limits': {'read_bytes': source.used, 'read_budget': MAX_BYTES, 'object_bytes': MAX_OBJECT,
                         'tree_entries': MAX_ENTRIES, 'history_commits': MAX_HISTORY,
                         'navigation_nodes_per_entry': MAX_NAVIGATION},
              'limitations': ['仅定位固定 Git 对象；未请求动态来源或现场，未证明下游生效。',
                              '可信当前解析器的实现版本与目标数据分开标识；未执行目标树代码。']}
    source.permission.require()
    return result, int(bool(source.gaps))
