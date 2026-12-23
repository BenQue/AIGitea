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
import time
import tempfile
from urllib.parse import unquote, urlsplit

from .permissions import Permission, QueryRefused, safe_label, safe_path
from aisoft_loop.contract import (ContractError, resolve_documents, resolve_summary,
                                 resolve_required_documents)

SHA = re.compile(r'[0-9a-f]{40}')
FEATURE = re.compile(r'F-[A-Z]+-[0-9]+')
LINK = re.compile(r'\[([^\]\n]+)\]\(([^\s)]+)\)')
MAX_BYTES = 32 * 1024 * 1024
MAX_OBJECT = 4 * 1024 * 1024
MAX_ENTRIES = 30000
MAX_HISTORY = 4000


class GitSource:
    """An already authorized repository. CLI separately verifies its binding."""
    def __init__(self, repo: Path, at: str, repository: str, permission=None, *, instance=None):
        self.permission = permission or Permission()
        self.permission.require()
        if any(k.startswith('GIT_') and k != 'GIT_PAGER' for k in os.environ):
            raise QueryRefused('ambient Git overrides are unsupported')
        if not isinstance(at, str) or not SHA.fullmatch(at):
            raise QueryRefused('invalid commit')
        self.repo, self.at, self.repository = Path(repo).resolve(), at, repository
        self.instance = instance
        self.used = 0
        self.cache = {}
        # Do not inherit caller-controlled alternate object stores or replace refs.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1',
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS='0',
                        GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='')
        if self.run('cat-file', '-t', at).strip() != 'commit':
            raise QueryRefused('invalid commit')
        raw = self.run('ls-tree', '-rz', '--full-tree', at)
        self.entries = {}
        for entry in raw.split('\0'):
            if not entry:
                continue
            meta, path = entry.split('\t', 1)
            mode, kind, oid = meta.split()
            safe_path(path)
            self.entries[path] = (mode, kind, oid)
        if len(self.entries) > MAX_ENTRIES:
            raise QueryRefused('source limit exceeded')

    def run(self, *args):
        output = bytearray()
        try:
            with subprocess.Popen(['git', '--no-pager', '-c', 'core.fsmonitor=false',
                                   '-c', 'core.hooksPath=/dev/null', '-c', 'protocol.allow=never', *args],
                                  cwd=self.repo, env=self.env, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL) as proc:
                try:
                    deadline = time.monotonic() + 30
                    with selectors.DefaultSelector() as selector:
                        selector.register(proc.stdout, selectors.EVENT_READ)
                        while selector.get_map():
                            remaining = deadline - time.monotonic()
                            if remaining <= 0:
                                raise QueryRefused('source timeout')
                            for key, _ in selector.select(remaining):
                                chunk = os.read(key.fd, min(65536, MAX_BYTES + 1))
                                if not chunk:
                                    selector.unregister(key.fileobj)
                                    continue
                                self.used += len(chunk)
                                if self.used > MAX_BYTES:
                                    raise QueryRefused('source limit exceeded')
                                output.extend(chunk)
                    if proc.wait(timeout=max(0.001, deadline - time.monotonic())):
                        raise QueryRefused('source unavailable')
                except BaseException:
                    proc.kill()
                    proc.wait()
                    raise
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise QueryRefused('source unavailable') from exc
        try:
            return output.decode('utf-8')
        except UnicodeError as exc:
            raise QueryRefused('unsupported source') from exc

    def read(self, path):
        self.permission.require()
        safe_path(path)
        if path not in self.cache:
            entry = self.entries.get(path)
            if not entry or entry[:2] not in (('100644', 'blob'), ('100755', 'blob')):
                raise QueryRefused('source unavailable')
            if int(self.run('cat-file', '-s', entry[2])) > MAX_OBJECT:
                raise QueryRefused('source limit exceeded')
            self.cache[path] = self.run('cat-file', 'blob', entry[2])
        return self.cache[path]

    def ref(self, path, line=1, end=None):
        safe_path(path)
        return {'repository': self.repository, 'commit': self.at, 'path': path,
                'line': line, 'end_line': end or line}


def local_link(source, origin, target):
    """Resolve data links without fetching or reading outside the fixed tree."""
    u = urlsplit(target)
    if u.scheme or u.netloc or u.query:
        return None
    raw = unquote(u.path)
    if raw.startswith('/') or '\\' in raw:
        return None
    parts = list(Path(origin).parent.parts) if raw else []
    if raw:
        for part in raw.split('/'):
            if part == '..':
                if not parts:
                    return None
                parts.pop()
            elif part not in ('', '.'):
                parts.append(part)
        path = '/'.join(parts)
    else:
        path = origin
    try:
        safe_path(path)
    except QueryRefused:
        return None
    if path not in source.entries:
        return {'path': path, 'available': False, 'line': None}
    line = 1
    if u.fragment:
        text = source.read(path)
        fragment = unquote(u.fragment)
        lm = re.fullmatch(r'L([1-9][0-9]*)(?:-L([1-9][0-9]*))?', fragment)
        if lm:
            line = int(lm[1])
            if line > len(text.splitlines()):
                return {'path': path, 'available': False, 'line': None}
        else:
            line = None
            for n, row in enumerate(text.splitlines(), 1):
                heading = re.match(r'^#{1,6}\s+(.+?)\s*#*$', row)
                slug = re.sub(r'[^\w\- ]', '', heading[1].lower()).replace(' ', '-') if heading else None
                if slug == fragment or re.search(r'<a\s+id=[\"\']' + re.escape(fragment) + r'[\"\']', row):
                    line = n
                    break
            if line is None:
                return {'path': path, 'available': False, 'line': None}
    return {'path': path, 'available': True, 'line': line}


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
    Only documentation is materialized; no target code, hooks or config executes.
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
            if not path.startswith('docs/changes/') or not path.endswith('.md'):
                continue
            if entry[:2] not in (('100644', 'blob'), ('100755', 'blob')):
                continue
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source.read(path), encoding='utf-8')
        yield root


def change_sources(source, path_features):
    directories = sorted({p.split('/')[2] for p in source.entries
                          if p.startswith('docs/changes/') and len(p.split('/')) > 3
                          and p.split('/')[2] != '_template'})
    rows = []
    with document_snapshot(source) as snapshot:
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
                mapped = resolve_documents(snapshot, number)
                summary_path, summary = resolve_summary(snapshot, number)
                obligations = resolve_required_documents(snapshot, number)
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
                row['evidence'] = source.ref(str(summary_path.relative_to(snapshot)))
                row['relation_basis'] = 'explicit local document links; semantics unverified'
            except ContractError:
                # One parser problem stays one source problem. Do not echo text.
                row['disposition'] = 'mapping-unresolved'
                row['limitation'] = 'existing resolver rejected mapping; inspect fixed original'
    return rows


def reachable_paths(source, items):
    """Navigation relationships only; shared documents may belong to many IDs."""
    result = {}
    for item in items:
        queue = [(r['path'], r['line']) for r in item['evidence']]
        seen = set()
        while queue:
            path, start = queue.pop()
            if (path, start) in seen:
                continue
            seen.add((path, start))
            result.setdefault(path, set()).add(item['feature'])
            if len(seen) > 300:
                raise QueryRefused('navigation limit exceeded')
            # Follow a section, not adjacent unrelated sections. Non-Markdown
            # targets are terminal source objects, never executable instructions.
            if not path.endswith('.md') or path.startswith(('docs/changes/', 'archive/')):
                continue
            lines = source.read(path).splitlines()
            heading = re.match(r'^(#{1,6})\s', lines[start-1]) if start <= len(lines) else None
            if heading is None and start <= len(lines):
                # Explicit HTML anchor immediately preceding a heading.
                for candidate in lines[start:start+2]:
                    heading = re.match(r'^(#{1,6})\s', candidate)
                    if heading:
                        break
            entered_heading = False
            for n in range(start-1, len(lines)):
                next_heading = re.match(r'^(#{1,6})\s', lines[n])
                if heading and next_heading:
                    if entered_heading and len(next_heading[1]) <= len(heading[1]):
                        break
                    entered_heading = True
                for _, target in LINK.findall(lines[n]):
                    link = local_link(source, path, target)
                    if link and link['available']:
                        queue.append((link['path'], link['line']))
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
        raise QueryRefused('source limit exceeded')
    text = source.run('cat-file', 'blob', oid)
    rows = {}
    for n, line in enumerate(text.splitlines(), 1):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 3 and FEATURE.fullmatch(cells[0]):
            if cells[0] in rows:
                raise QueryRefused('ambiguous historical navigation')
            rows[cells[0]] = {'name': safe_label(cells[1]), 'commit': sha, 'path': path, 'line': n}
    return rows


def history_sources(source, path_features):
    rows = []
    entries_cache = {}

    def entries(sha):
        if sha not in entries_cache:
            entries_cache[sha] = historical_entries(source, sha)
        return entries_cache[sha]
    commits = source.run('rev-list', '--parents', source.at).splitlines()
    if len(commits) > MAX_HISTORY:
        raise QueryRefused('history limit exceeded')
    for line in commits:
        sha, *parents = line.split()
        args = ['diff-tree', '--no-ext-diff', '--no-textconv', '--root', '--no-commit-id', '-r', '-M', '--name-status', '-z']
        args += [parents[0], sha] if parents else [sha]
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
                        'renamed' if before[fid]['name'] != after[fid]['name'] else None)
                if kind:
                    entry_changes.append({'feature': fid, 'kind': kind,
                                          'before': before.get(fid), 'after': after.get(fid)})
        rows.append({'commit': sha, 'parents': parents, 'merge': len(parents) > 1,
                     'changes': changes, 'features': sorted(features),
                     'entry_changes': entry_changes,
                     'kind': 'documentation-only' if paths and all(p.endswith('.md') for p in paths) else 'mixed-or-code',
                     'relation_basis': 'changed paths overlap explicit navigation; semantics unverified',
                     'disposition': 'linked' if features else 'unclassified'})
    return rows


def inventory(source, *, observed_at=None):
    source.permission.require()
    readme = source.read('README.md')
    items, navigation, gaps = [], [], []
    ids = set()
    for n, row in enumerate(readme.splitlines(), 1):
        cells = [s.strip() for s in row.strip().strip('|').split('|')]
        if len(cells) >= 3 and FEATURE.fullmatch(cells[0]):
            if cells[0] in ids:
                raise QueryRefused('ambiguous navigation')
            ids.add(cells[0])
            refs = []
            for _, target in LINK.findall(row):
                link = local_link(source, 'README.md', target)
                if link and link['available']:
                    refs.append(source.ref(link['path'], link['line']))
            items.append({'feature': cells[0], 'name': safe_label(cells[1]),
                          'depth': 'located' if refs else 'unreadable',
                          'status': 'unknown', 'evidence': refs,
                          'origin': source.ref('README.md', n),
                          'limitations': ['navigation does not prove behavior'],
                          'next': '核对规则、实现、测试与实际执行原件'})
            if not refs:
                gaps.append({'kind': 'missing-entry', 'feature': cells[0]})
        for _, target in LINK.findall(row):
            link = local_link(source, 'README.md', target)
            if link:
                navigation.append({'origin': source.ref('README.md', n), **link,
                                   'disposition': 'located' if link['available'] else 'missing'})
    for link in navigation:
        if not link['available']:
            gaps.append({'kind': 'missing-navigation', 'source': link['path']})
    if not items:
        raise QueryRefused('formal navigation unavailable')
    path_features = reachable_paths(source, items)
    changes = change_sources(source, path_features)
    for row in changes:
        if row['disposition'].endswith('unresolved'):
            gaps.append({'kind': row['disposition'], 'source': row['path']})
    for change in changes:
        for path in change['documents'].values():
            path_features.setdefault(path, set()).update(change['features'])
    bundle_text = source.read('usage/bundle.json')
    bundle = json.loads(bundle_text)
    publication = []
    member_keys = set()
    source_lines = {}
    for n, line in enumerate(bundle_text.splitlines(), 1):
        for match in re.finditer(r'"source"\s*:\s*("(?:[^"\\]|\\.)*")', line):
            source_lines.setdefault(json.loads(match[1]), n)
    for m in bundle['members']:
        path = safe_path(m['source'])
        target = safe_path(m['target']) if 'target' in m else None
        mode = safe_label(m['mode'])
        if mode is None:
            raise QueryRefused('invalid publication identity')
        key = (path, target, mode)
        if key in member_keys:
            continue
        member_keys.add(key)
        publication.append({'source': path, 'target': target,
                            'mode': mode,
                            'features': sorted(path_features.get(path, ())),
                            'evidence': source.ref('usage/bundle.json', source_lines[path]),
                            'disposition': 'located' if path in source.entries else 'missing'})
    for member in publication:
        if member['disposition'] == 'missing':
            gaps.append({'kind': 'missing-publication', 'source': member['source']})
    # Preserve historical membership even after removal from the current bundle.
    # These are publication declarations, not verified installations or hashes.
    release_members, release_keys = [], set()
    version_lines = {}
    for n, line in enumerate(bundle_text.splitlines(), 1):
        for match in re.finditer(r'"version"\s*:\s*("(?:[^"\\]|\\.)*")', line):
            version_lines.setdefault(json.loads(match[1]), n)
    for release in bundle['releases']:
        version = safe_label(release['version'])
        if version is None:
            raise QueryRefused('invalid publication identity')
        for member in release['members']:
            path = safe_path(member['source'])
            target = safe_path(member['target']) if 'target' in member else None
            mode = safe_label(member['mode'])
            if mode is None:
                raise QueryRefused('invalid publication identity')
            key = (version, path, target, mode)
            if key in release_keys:
                continue
            release_keys.add(key)
            release_members.append({'version': version, 'source': path, 'target': target,
                                    'mode': mode, 'features': sorted(path_features.get(path, ())),
                                    'evidence': source.ref('usage/bundle.json', version_lines[version]),
                                    'disposition': 'historical-declaration',
                                    'hash_verification': 'not-run'})
    history = history_sources(source, path_features)
    # Co-change is a candidate relationship, never proof of semantic ownership.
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
            'changes': [r['path'] for r in changes if fid in r['features']],
            'history': [r['commit'] for r in history if fid in r['features']],
            'publication': [r['source'] for r in publication if fid in r['features']]}
    shallow = source.run('rev-parse', '--is-shallow-repository').strip() == 'true'
    result = {'scope': {'repository': source.repository, 'commit': source.at,
                        'instance': source.instance,
                        'source': 'git', 'observed_at': observed_at or datetime.now(timezone.utc).isoformat(),
                        'publication_version': safe_label(bundle['releases'][-1]['version']),
                        'history_scope': 'all commits reachable from target; each diff against first parent',
                        'protected_main_verified': False},
              'coverage': {'entries': {'seen': len(items), 'denominator': len(items), 'complete': True},
                           'navigation': count(navigation), 'changes': count(changes),
                           'history': count(history, complete=not shallow),
                           'publication': {**count(publication), 'declarations': len(bundle['members']),
                                           'source_objects': len({m['source'] for m in publication})},
                           'source_files': count(source_files),
                           'release_members': {**count(release_members), 'declarations': sum(len(r['members']) for r in bundle['releases'])},
                           'source_attribution': {'linked_changes': sum(bool(r['features']) for r in changes),
                                                  'unclassified_changes': sum(not r['features'] for r in changes)},
                           'deep_review': {'reviewed': 0, 'denominator': len(items)},
                           'behavior_verification': {'denominator': None, 'verified': 0}},
              'items': items, 'sources': {'navigation': navigation, 'changes': changes,
                                        'history': history, 'publication': publication,
                                        'source_files': source_files, 'release_members': release_members},
              'gaps': gaps, 'limitations': ['仅定位固定 Git 对象；未请求动态来源或现场，未证明下游生效。']}
    source.permission.require()
    # Known original defects are findings, not transport errors. Enumeration
    # may be complete even while attribution, mapping or behavior is unknown.
    return result, int(bool(gaps) or shallow)
