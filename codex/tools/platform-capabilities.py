#!/usr/bin/env python3
"""Maintenance-only read query. T01 delivers list; other intents are not enabled."""
from pathlib import Path
import argparse
import html
import json
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'codex/runtime'))
from aisoft_capabilities.permissions import QueryRefused, safe_label
from aisoft_capabilities.sources import GitSource, inventory, FEATURE, MAX_BYTES


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise QueryRefused('invalid query')


def repository_identity(repo):
    """Only the governed platform checkout or one of its associated worktrees."""
    if any(k.startswith('GIT_') and k not in ('GIT_PAGER', 'GIT_EDITOR') for k in os.environ):
        raise QueryRefused('unsupported environment')
    broker = json.loads((ROOT / 'codex/config/host-access-broker.json').read_text())
    governance = json.loads((ROOT / 'codex/config/gitea-governance.json').read_text())
    canonical = Path(broker['site']['platform_checkout_mac']).resolve()
    matches = [p for p in broker['projects'] if isinstance(p.get('mac_checkout'), str)
               and Path(p['mac_checkout']).resolve() == canonical]
    if len(matches) != 1:
        raise QueryRefused('untrusted source')
    project = matches[0]
    identity = governance['owner'] + '/' + project['repository']
    expected = broker['site']['gitea_url'].rstrip('/') + '/' + identity + '.git'

    def git(directory, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        p = subprocess.run(['git', '--no-pager', '-c', 'core.fsmonitor=false', *args], cwd=directory,
                           capture_output=True, text=True, timeout=10, env=env)
        if p.returncode:
            raise QueryRefused('untrusted source')
        return p.stdout.strip()

    if Path(git(repo, 'rev-parse', '--show-toplevel')).resolve() != repo:
        raise QueryRefused('untrusted source')
    common = lambda p: (p / git(p, 'rev-parse', '--git-common-dir')).resolve()
    if common(repo) != common(canonical) or common(ROOT) != common(canonical):
        raise QueryRefused('untrusted source')
    remote = project.get('git_remote_name', 'origin')
    if git(repo, 'remote', 'get-url', '--all', remote) != expected:
        raise QueryRefused('untrusted source')
    return identity, broker['site']['gitea_url'].rstrip('/')


def main(argv=None):
    try:
        parser = Parser(description='平台固定 Git 版本的正式入口与历史定位（只读）')
        parser.add_argument('intent', choices=['list'])
        parser.add_argument('--at', required=True)
        parser.add_argument('--source', choices=['git'], default='git')
        parser.add_argument('--format', choices=['json', 'markdown'], default='markdown')
        parser.add_argument('--feature')
        for name in ('project', 'provider', 'environment'):
            parser.add_argument('--' + name)
        args = parser.parse_args(argv)
        if args.feature and not FEATURE.fullmatch(args.feature):
            raise QueryRefused('invalid query')
        filters = {name: getattr(args, name) for name in ('project', 'provider', 'environment')
                   if getattr(args, name) is not None}
        if any(not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', v) or not safe_label(v)
               for v in filters.values()):
            raise QueryRefused('invalid query')
        repo = Path.cwd().resolve()
        identity, instance = repository_identity(repo)
        source = GitSource(repo, args.at, identity, instance=instance)
        result, code = inventory(source)
        result['scope']['filters'] = filters
        if filters:
            for item in result['items']:
                item['applicability'] = 'unknown'
            result['limitations'].append('筛选条件不是项目存在性或授权依据；Git 导航未证明该场景当前适用。')
        if args.feature:
            result['items'] = [r for r in result['items'] if r['feature'] == args.feature]
            result['scope']['feature_filter'] = args.feature
            if not result['items']:
                code = 1
                result['gaps'].append({'kind': 'no-visible-match'})
        if args.format == 'json':
            output = json.dumps(result, ensure_ascii=False, indent=2)
        else:
            # T01 only: a compact list, not the later multi-intent report layer.
            lines = [f'平台入口 · {args.at}', '', '仅定位；未证明实际行为或下游生效。', '']
            for item in result['items']:
                name = safe_label(item['name']) or '名称未展示'
                name = re.sub(r'([\[\]*_`])', r'\\\1', html.escape(name))
                lines.append(f'- {item["feature"]} · {name} · {item["depth"]}')
                for ref in item['evidence']:
                    path = re.sub(r'([\[\]*_`])', r'\\\1', html.escape(ref['path']))
                    lines.append(f'  {path}:{ref["line"]} @ {ref["commit"]}')
            lines.extend(['', '分来源完整度：', json.dumps(result['coverage'], ensure_ascii=False),
                          '', '完整来源去向请使用 --format json。'])
            output = '\n'.join(lines)
        if len(output.encode('utf-8')) > MAX_BYTES:
            raise QueryRefused('output limit exceeded')
        source.permission.require()
        if repository_identity(repo) != (identity, instance):
            raise QueryRefused('source identity changed')
        print(output)
        return code
    except (QueryRefused, OSError, ValueError, KeyError, TypeError, StopIteration,
            subprocess.SubprocessError, IndexError, AttributeError, AssertionError, RecursionError):
        print('查询无法安全完成：参数、来源或必要对象不可核实。', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
