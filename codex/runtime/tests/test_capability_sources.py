"""T01 source/permission boundary tests; expectations come from fixture objects."""
from pathlib import Path
import json
import os
import copy
import re
import shutil
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from aisoft_capabilities.sources import GitSource, inventory, collection_coverage, read_collection, SourceGap
from aisoft_capabilities.permissions import Permission, QueryRefused

OTHER_GIT_VARIABLES = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY',
                       'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_CONFIG_COUNT', 'GIT_SSH_COMMAND')


class CapabilitySourcesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.write('README.md', '# Platform\n\n## 功能地图\n\n'
                   '| ID | 功能 | 主要知识入口 |\n|---|---|---|\n'
                   '| F-DEV-001 | 开发 | [规则](rules.md#开发) |\n')
        self.write('rules.md', '# 规则\n\n## 开发\n\n[实现](code.py)\n')
        self.write('code.py', 'value = 1\n')
        self.write('usage/bundle.json', json.dumps({'members': [
            {'source': 'code.py', 'target': '.aisoft/code.py', 'mode': 'exact'}],
            'releases': [{'version': '1.0.0', 'members': []}]}))
        self.commit('initial fixture')
        self.at = self.git('rev-parse', 'HEAD').strip()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo, text=True)

    def write(self, name, text):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def manifest_fixture(self, name, **overrides):
        # Read the shared synthetic input, then stage a test-specific copy in
        # the temporary checkout layout. Never read the live configuration.
        fixtures = Path(__file__).resolve().parents[2] / 'tests/fixtures/manifests'
        fixture = fixtures / name
        data = json.loads(fixture.read_text())
        data.update(overrides)
        self.write(Path('codex') / 'config' / fixture.name, json.dumps(data))

    def commit(self, message):
        self.git('add', '.')
        self.git('commit', '-qm', message)

    def query(self, at=None):
        return inventory(GitSource(self.repo, at or self.at, 'fixture/platform'), observed_at='fixed')

    def test_fixed_tree_ignores_dirty_worktree_and_preserves_scope(self):
        self.write('README.md', 'unrelated dirty contents\n')
        report, code = self.query()
        self.assertEqual(code, 0)
        self.assertEqual([i['feature'] for i in report['items']], ['F-DEV-001'])
        self.assertEqual(report['scope']['commit'], self.at)
        self.assertEqual(report['items'][0]['depth'], 'located')
        self.assertIsNone(report['coverage']['behavior_verification']['denominator'])
        self.assertEqual(report['coverage']['changes']['seen'], 0)
        self.assertEqual(report['coverage']['history']['seen'], 1)
        self.assertEqual(report['coverage']['publication']['seen'], 1)

    def change(self, number=7, slug='new-rule', verification=False):
        directory = f'docs/changes/{number}-{slug}'
        roles = ['summary', 'spec'] + (['verification'] if verification else [])
        names = {r: f'{r}-{slug}-261223.md' for r in roles}
        common = f'issue: {number}\nbranch: change/{number}-{slug}\ncreated: 2026-12-23\n'
        summary = ('---\n' + common + f'gitea_url: http://fixture.invalid/fixture/platform/issues/{number}\n'
                   + 'required_docs:\n' + ''.join(f'  - {r}\n' for r in roles)
                   + 'documents:\n' + ''.join(f'  {r}: {names[r]}\n' for r in roles)
                   + 'status: approved\npr_url: \'\'\n---\n')
        self.write(f'{directory}/{names["summary"]}', summary)
        for role in roles[1:]:
            self.write(f'{directory}/{names[role]}', '---\n' + common + '---\n[规则](../../../rules.md)\n')
        return directory, names

    def test_existing_resolver_reports_declared_and_optional_documents(self):
        directory, names = self.change()
        self.commit('add change')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 0)
        changes = report['sources']['changes']
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]['documents']['spec'], f'{directory}/{names["spec"]}')
        self.assertEqual(changes[0]['verification'], 'not-required')
        self.assertEqual(changes[0]['features'], ['F-DEV-001'])

    def test_rename_retirement_document_only_and_orphan_changes_are_not_lost(self):
        self.git('mv', 'code.py', 'renamed.py')
        self.write('orphan.py', 'isolated = True\n')
        self.commit('rename implementation without issue number')
        renamed = self.git('rev-parse', 'HEAD').strip()
        self.git('rm', '-q', 'renamed.py')
        self.write('notes.md', 'documentation only\n')
        self.commit('retire implementation')
        self.write('notes.md', 'documentation changed\n')
        self.commit('documentation only')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        history = report['sources']['history']
        self.assertEqual(len(history), 4)
        move = next(r for r in history if r['commit'] == renamed)
        self.assertIn({'status': 'R100', 'old_path': 'code.py', 'path': 'renamed.py'}, move['changes'])
        self.assertTrue(any(c['path'] == 'orphan.py' for c in move['changes']))
        self.assertEqual(history[0]['kind'], 'documentation-only')
        self.assertTrue(any(c['status'] == 'D' for r in history for c in r['changes']))
        self.assertEqual(sum(report['coverage']['history']['destinations'].values()), 4)

    def test_missing_required_file_is_one_gap_and_not_a_pass(self):
        directory, names = self.change(verification=True)
        (self.repo / directory / names['verification']).unlink()
        self.commit('missing declared evidence')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        rows = report['sources']['changes']
        self.assertEqual(rows[0]['disposition'], 'mapping-unresolved')
        self.assertEqual(len([g for g in report['gaps'] if g['kind'] == 'mapping-unresolved']), 1)

    def test_legacy_directory_uses_pinned_history(self):
        self.write('docs/changes/3/00-summary.md', '---\nissue: 3\nbranch: change/3\n'
                   'gitea_url: http://fixture.invalid/fixture/platform/issues/3\n'
                   'required_docs:\n  - 00-summary.md\n---\n')
        self.commit('legacy source')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(report['sources']['changes'][0]['verification'], 'not-required')
        self.assertEqual(report['sources']['changes'][0]['documents'], {'summary': 'docs/changes/3/00-summary.md'})

    def test_conflicting_mapping_and_other_repository_number_do_not_join(self):
        directory, names = self.change()
        p = self.repo / directory / names['summary']
        p.write_text(p.read_text().replace('fixture/platform/issues', 'other/platform/issues'))
        self.commit('foreign repository metadata')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(report['sources']['changes'][0]['disposition'], 'mapping-unresolved')
        self.assertEqual(report['sources']['changes'][0]['documents'], {})

    def test_one_source_can_link_two_features_without_duplicate_source_count(self):
        p = self.repo / 'README.md'
        p.write_text(p.read_text() + '| F-DEV-002 | 复用 | [规则](rules.md#开发) |\n')
        self.change()
        self.commit('many to many')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(report['coverage']['changes']['seen'], 1)
        self.assertEqual(report['sources']['changes'][0]['features'], ['F-DEV-001', 'F-DEV-002'])

    def test_permission_denied_before_any_git_read(self):
        for field in ('read', 'model', 'retain', 'disclose'):
            with self.subTest(field=field), patch('subprocess.Popen') as run:
                with self.assertRaises(QueryRefused):
                    GitSource(self.repo, self.at, 'fixture/platform', Permission(**{field: False}))
                run.assert_not_called()

    def test_symlink_and_external_links_are_not_followed(self):
        p = self.repo / 'rules.md'
        p.write_text(p.read_text() + '[outside](https://evil.invalid/steal)\n[escape](../private.md)\n')
        self.commit('untrusted links are data')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertNotIn('evil.invalid', json.dumps(report))
        p.unlink()
        p.symlink_to('/etc/passwd')
        self.commit('unsafe target')
        with self.assertRaises(QueryRefused):
            self.query(self.git('rev-parse', 'HEAD').strip())

    def test_collection_counts_are_typed_deduplicated_and_require_independent_total(self):
        receipt = {'repository': 'fixture/platform', 'kind': 'issues', 'total': 1,
                   'pages': [{'page': 1, 'items': [{'number': 7, 'id': 70}]},
                             {'page': 2, 'items': []}], 'limit_reached': False}
        result = collection_coverage([receipt, receipt], 'issues', 'fixture/platform')
        self.assertTrue(result['complete'])
        self.assertEqual(result['seen'], 1)
        unknown = {**receipt, 'total': None}
        self.assertFalse(collection_coverage([unknown, unknown], 'issues', 'fixture/platform')['complete'])
        self.assertIsNone(collection_coverage([unknown, unknown], 'issues', 'fixture/platform')['denominator'])

    def test_collection_missing_page_limit_change_and_wrong_type_are_not_complete(self):
        base = {'repository': 'fixture/platform', 'kind': 'issues', 'total': 1,
                'pages': [{'page': 1, 'items': [{'number': 7, 'id': 70}]},
                          {'page': 2, 'items': []}], 'limit_reached': False}
        cases = []
        missing = copy.deepcopy(base); missing['pages'][-1]['page'] = 3
        cases.append((missing, 'missing-page'))
        limit = copy.deepcopy(base); limit['limit_reached'] = True
        cases.append((limit, 'scan-limit'))
        changed = copy.deepcopy(base); changed['pages'][0]['items'][0]['id'] = 71
        cases.append((changed, 'collection-changed'))
        wrong = copy.deepcopy(base); wrong['pages'][0]['items'][0]['pull_request'] = {'url': 'https://foreign.invalid'}
        cases.append((wrong, 'wrong-object-type'))
        for candidate, reason in cases:
            with self.subTest(reason=reason):
                result = collection_coverage([base, candidate], 'issues', 'fixture/platform')
                self.assertFalse(result['complete'])
                self.assertIn(reason, result['limitations'])
                self.assertNotIn('foreign.invalid', json.dumps(result))
        with self.assertRaises(QueryRefused):
            collection_coverage([{**base, 'restricted': True}, base], 'issues', 'fixture/platform')
        with self.assertRaises(QueryRefused):
            collection_coverage([base, {**base, 'repository': 'other/platform'}], 'issues', 'fixture/platform')
        pull = copy.deepcopy(base); pull['kind'] = 'pulls'; pull['pages'][0]['items'][0]['type'] = 'pull'
        self.assertTrue(collection_coverage([pull, pull], 'pulls', 'fixture/platform')['complete'])

    def test_rebuild_is_identical_and_never_changes_repository(self):
        before = self.git('status', '--porcelain=v1', '--ignored')
        one, c1 = self.query(); two, c2 = self.query()
        self.assertEqual((one, c1), (two, c2))
        self.assertEqual(self.git('status', '--porcelain=v1', '--ignored'), before)
        self.assertEqual(self.git('rev-parse', 'HEAD').strip(), self.at)

    def test_git_override_and_duplicate_feature_are_rejected(self):
        with patch.dict(os.environ, {'GIT_DIR': str(self.repo / '.git')}):
            with self.assertRaises(QueryRefused):
                self.query()
        p = self.repo / 'README.md'; p.write_text(p.read_text() + '| F-DEV-001 | 冲突 | [规则](rules.md) |\n')
        self.commit('duplicate ID')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        self.assertIn('duplicate-feature', {g['kind'] for g in report['gaps']})

    def test_git_editor_is_ignored_by_the_source_and_changes_nothing(self):
        with patch.dict(os.environ):
            os.environ.pop('GIT_EDITOR', None)
            without = json.dumps(self.query(), sort_keys=True)
            os.environ['GIT_EDITOR'] = 'true'
            self.assertEqual(json.dumps(self.query(), sort_keys=True), without)

    def test_other_git_variables_stay_rejected_with_or_without_git_editor(self):
        for name in OTHER_GIT_VARIABLES:
            for editor in ({}, {'GIT_EDITOR': 'true'}):
                with self.subTest(name=name, editor=bool(editor)), patch.dict(os.environ):
                    os.environ.pop('GIT_EDITOR', None)
                    os.environ.update({name: '1', **editor})
                    with self.assertRaises(QueryRefused) as refused:
                        GitSource(self.repo, self.at, 'fixture/platform')
                    self.assertEqual(str(refused.exception), 'ambient Git overrides are unsupported')

    def test_skill_member_without_target_and_duplicate_members_reconcile(self):
        b = json.loads((self.repo / 'usage/bundle.json').read_text())
        b['members'] = [{'source': 'code.py', 'mode': 'skill'}] * 2
        self.write('usage/bundle.json', json.dumps(b)); self.commit('native skill shape')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 0)
        self.assertEqual(report['coverage']['publication']['seen'], 1)
        self.assertEqual(report['coverage']['publication']['declarations'], 2)

    def test_feature_rename_and_retirement_remain_locatable_from_history(self):
        p = self.repo / 'README.md'
        p.write_text(p.read_text().replace('| 开发 |', '| 新名字 |'))
        self.commit('rename entry')
        renamed = self.git('rev-parse', 'HEAD').strip()
        p.write_text(p.read_text().replace('F-DEV-001', 'F-DEV-002'))
        self.commit('retire old ID without reusing it')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        rename = next(r for r in report['sources']['history'] if r['commit'] == renamed)
        self.assertEqual(rename['entry_changes'][0]['kind'], 'renamed')
        retired = report['sources']['history'][0]['entry_changes']
        self.assertIn(('F-DEV-001', 'removed'), [(r['feature'], r['kind']) for r in retired])
        self.assertIn(('F-DEV-002', 'added'), [(r['feature'], r['kind']) for r in retired])

    def cli(self, *args, extra_env=None):
        runtime = Path(__file__).resolve().parents[1]
        tool = runtime.parent / 'tools/platform-capabilities.py'
        dest = self.repo / 'codex/tools/platform-capabilities.py'
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tool, dest)
        for name in ('__init__.py', 'sources.py', 'permissions.py'):
            p = self.repo / 'codex/runtime/aisoft_capabilities' / name
            p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(runtime / 'aisoft_capabilities' / name, p)
        self.manifest_fixture('host-access-broker.json',
            site={'platform_checkout_mac': str(self.repo), 'gitea_url': 'http://fixture.invalid'},
            projects=[{'repository': 'unused', 'mac_checkout': None},
                      {'repository': 'platform', 'mac_checkout': str(self.repo)}])
        self.manifest_fixture('gitea-governance.json', owner='fixture')
        if not self.git('remote').strip():
            self.git('remote', 'add', 'origin', 'http://fixture.invalid/fixture/platform.git')
        env = dict(os.environ, PYTHONPATH=str(runtime), **(extra_env or {}))
        return subprocess.run([sys.executable, '-B', str(dest), *args], cwd=self.repo,
                              env=env, capture_output=True, text=True, timeout=30)

    def test_cli_fixed_query_and_unknown_feature_exit_semantics(self):
        result = self.cli('list', '--at', self.at, '--source', 'git', '--format', 'json')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['items'][0]['feature'], 'F-DEV-001')
        self.assertEqual(report['scope']['instance'], 'http://fixture.invalid')
        unknown = self.cli('list', '--at', self.at, '--feature', 'F-DEV-999', '--format', 'json')
        self.assertEqual(unknown.returncode, 1)
        self.assertEqual(json.loads(unknown.stdout)['items'], [])

    def test_cli_unsafe_unknown_and_forged_authority_have_same_safe_error(self):
        cases = [(['list', '--at', 'HEAD'], None),
                 (['list', '--at', '0' * 40], None),
                 (['list', '--at', self.at, '--source', 'site'], None),
                 (['list', '--at', self.at, '--allow-private', 'sensitive-value'], None),
                 (['list', '--at', self.at], {'GIT_DIR': '/private/sensitive'})]
        errors = set()
        for args, env in cases:
            result = self.cli(*args, extra_env=env)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('sensitive', result.stderr)
            errors.add(result.stderr)
        self.assertEqual(len(errors), 1)

    def test_cli_git_editor_changes_no_output_and_never_reaches_git(self):
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        tools = Path(outside.name)
        editor, calls, editor_ran = tools / 'editor', tools / 'git-calls', tools / 'editor-ran'
        editor.write_text(f'#!/bin/sh\ntouch "{editor_ran}"\n')
        # Read-only Git never starts an editor, so also record what Git receives.
        (tools / 'git').write_text(f'#!/bin/sh\necho "${{GIT_EDITOR+leaked}} $*" >> "{calls}"\n'
                                   f'exec "{shutil.which("git")}" "$@"\n')
        for script in (editor, tools / 'git'):
            script.chmod(0o755)
        path = {'PATH': f'{tools}{os.pathsep}{os.environ["PATH"]}'}
        with patch.dict(os.environ):
            os.environ.pop('GIT_EDITOR', None)
            for output_format in ('markdown', 'json'):
                args = ('list', '--at', self.at, '--format', output_format)
                without = self.cli(*args, extra_env=path)
                calls.unlink()
                with_editor = self.cli(*args, extra_env={**path, 'GIT_EDITOR': str(editor)})
                self.assertEqual(without.returncode, 0, without.stderr)
                self.assertEqual((with_editor.returncode, with_editor.stderr),
                                 (without.returncode, without.stderr))
                if output_format == 'json':
                    # The only wall-clock field; it differs between any two runs.
                    stamp = r'"observed_at": "[^"]+"'
                    self.assertEqual(re.sub(stamp, '', with_editor.stdout), re.sub(stamp, '', without.stdout))
                else:
                    self.assertEqual(with_editor.stdout, without.stdout)
                received = calls.read_text().splitlines()
                self.assertTrue(received, 'the recording git was not used')
                self.assertEqual([line for line in received if line.startswith('leaked')], [])
        self.assertFalse(editor_ran.exists(), 'the query ran GIT_EDITOR')

    def test_cli_other_git_variables_stay_rejected_with_or_without_git_editor(self):
        with patch.dict(os.environ):
            os.environ.pop('GIT_EDITOR', None)
            control = self.cli('list', '--at', self.at, extra_env={'GIT_EDITOR': 'true'})
            self.assertEqual(control.returncode, 0, control.stderr)
            for name in OTHER_GIT_VARIABLES:
                for editor in ({}, {'GIT_EDITOR': 'true'}):
                    with self.subTest(name=name, editor=bool(editor)):
                        result = self.cli('list', '--at', self.at, extra_env={name: '1', **editor})
                        self.assertEqual((result.returncode, result.stdout, result.stderr),
                                         (2, '', '查询无法安全完成：参数、来源或必要对象不可核实。\n'))

    def test_cli_project_filter_cannot_claim_current_effectiveness(self):
        result = self.cli('list', '--at', self.at, '--project', 'example', '--format', 'json')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(all(r['applicability'] == 'unknown' and r['status'] == 'unknown' for r in report['items']))
        self.assertFalse(report['scope']['protected_main_verified'])

    def test_unapproved_full_response_is_rejected_before_fetch(self):
        with patch('builtins.print') as output:
            with patch('subprocess.run') as fetch:
                with self.assertRaises(QueryRefused):
                    read_collection(fetch, 'issues', 'fixture/platform', Permission(model=False))
                fetch.assert_not_called()
            output.assert_not_called()

    def test_missing_navigation_preserves_independent_implementation_history(self):
        self.write('README.md', '# Platform\n| F-DEV-001 | 开发 | 无链接 |\n')
        self.commit('remove navigation')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        self.assertEqual(report['items'][0]['depth'], 'missing-navigation')
        self.assertTrue(any(c['path'] == 'code.py' for row in report['sources']['history'] for c in row['changes']))

    def test_source_limit_and_unreadable_objects_cannot_be_empty_success(self):
        with patch('aisoft_capabilities.sources.MAX_OBJECT', 8):
            report, code = self.query()
            self.assertEqual(code, 1)
            self.assertIn('object-limit', {g['kind'] for g in report['gaps']})
        with self.assertRaises(QueryRefused):
            GitSource(self.repo, 'f' * 40, 'fixture/platform')

    def test_empty_collection_is_known_empty_only_with_stable_total(self):
        empty = {'repository': 'fixture/platform', 'kind': 'issues', 'total': 0,
                 'pages': [{'page': 1, 'items': []}]}
        result = read_collection(lambda: empty, 'issues', 'fixture/platform', Permission())
        self.assertEqual((result['seen'], result['denominator'], result['complete']), (0, 0, True))
        unknown = dict(empty, total=None)
        result = read_collection(lambda: unknown, 'issues', 'fixture/platform', Permission())
        self.assertEqual((result['seen'], result['denominator'], result['complete']), (0, None, False))

    def test_missing_current_publication_is_partial_not_query_success(self):
        b = json.loads((self.repo / 'usage/bundle.json').read_text())
        b['members'].append({'source': 'missing.py', 'mode': 'skill'})
        self.write('usage/bundle.json', json.dumps(b)); self.commit('missing required member')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        self.assertIn('missing-publication', {g['kind'] for g in report['gaps']})

    def test_stream_budget_stops_large_output(self):
        source = GitSource(self.repo, self.at, 'fixture/platform')
        with patch('aisoft_capabilities.sources.MAX_BYTES', source.used + 8):
            with self.assertRaises(SourceGap):
                source.run('cat-file', 'blob', source.entries['README.md'][2])


    def test_nested_merge_history_is_not_limited_to_first_parent(self):
        self.git('checkout', '-qb', 'outer')
        self.git('checkout', '-qb', 'inner')
        self.write('nested.py', 'nested = True\n'); self.commit('nested work')
        inner = self.git('rev-parse', 'HEAD').strip()
        self.git('checkout', '-q', 'outer')
        self.git('merge', '--no-ff', '-qm', 'inner merge', 'inner')
        nested_merge = self.git('rev-parse', 'HEAD').strip()
        self.git('checkout', '-q', 'main')
        self.git('merge', '--no-ff', '-qm', 'outer merge', 'outer')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        ids = {r['commit'] for r in report['sources']['history']}
        self.assertIn(nested_merge, ids)
        self.assertIn(inner, ids)
        self.assertEqual(sum(r['merge'] for r in report['sources']['history']), 2)

    def test_historical_release_members_survive_removed_current_declaration(self):
        b = json.loads((self.repo / 'usage/bundle.json').read_text())
        b['releases'][0]['members'] = [{'source': 'retired.py', 'mode': 'exact',
                                      'target': '.aisoft/retired.py', 'sha256': 'a' * 64}]
        self.write('usage/bundle.json', json.dumps(b)); self.commit('historical publication')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        row = report['sources']['release_members'][0]
        self.assertEqual(row['source'], 'retired.py')
        self.assertEqual(row['version'], '1.0.0')
        self.assertEqual(row['disposition'], 'historical-declaration')
        self.assertEqual(report['coverage']['release_members']['seen'], 1)


    def test_missing_required_roots_and_limits_preserve_partial_inventory(self):
        self.git('rm', 'usage/bundle.json'); self.commit('no bundle')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        self.assertEqual(len(report['items']), 1)
        self.assertFalse(report['coverage']['publication']['complete'])
        with patch('aisoft_capabilities.sources.MAX_HISTORY', 1):
            report, code = self.query(self.git('rev-parse', 'HEAD').strip())
            self.assertEqual(code, 1)
            self.assertEqual(len(report['sources']['history']), 1)
            self.assertIsNone(report['coverage']['history']['denominator'])
        with patch('aisoft_capabilities.sources.MAX_ENTRIES', 1):
            report, code = self.query()
            self.assertEqual(code, 1)
            self.assertIn('tree-limit', {g['kind'] for g in report['gaps']})
        with patch('aisoft_capabilities.sources.MAX_NAVIGATION', 1):
            report, code = self.query()
            self.assertEqual(code, 1)
            self.assertIn('navigation-limit', {g['kind'] for g in report['gaps']})

    def test_navigation_objects_deduplicate_and_preserve_broken_origins(self):
        self.write('README.md', '| F-DEV-001 | 开发 | [a](rules.md#absent) |\n'
                   '[b](rules.md#absent)\n[external](https://private.invalid/secret)\n')
        self.commit('duplicate broken navigation')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        local = [r for r in report['sources']['navigation'] if r.get('path') == 'rules.md']
        self.assertEqual(len(local), 1)
        self.assertEqual(len(local[0]['origins']), 2)
        gaps = [g for g in report['gaps'] if g['kind'] == 'missing-navigation']
        self.assertEqual(len(gaps), 1)
        self.assertEqual(gaps[0]['reason'], 'missing-anchor')
        self.assertNotIn('private.invalid', json.dumps(report))
        self.assertIn('out-of-scope', report['coverage']['navigation']['destinations'])

    def test_deferred_rows_and_line_targets_do_not_absorb_unrelated_sections(self):
        self.write('rules.md', '# One\n[target](code.py)\n## Unrelated\n[other](other.py)\n')
        self.write('other.py', 'other = 1\n')
        self.write('README.md', '| F-DEV-001 | 开发 | [规则](rules.md#L2) |\n'
                   '## 未实施清单\n| 事项 | 承载 |\n|---|---|\n| 待办一 | 无 |\n| 待办二 | 无 |\n')
        self.commit('deferred and line reference')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(report['coverage']['deferred']['seen'], 2)
        self.assertEqual(report['sources']['deferred'][0]['origin']['line'], 5)
        self.assertNotIn('other.py', report['items'][0]['related_sources']['paths'])

    def test_empty_release_array_and_markdown_output_are_safe(self):
        b = json.loads((self.repo / 'usage/bundle.json').read_text()); b['releases'] = []
        self.write('usage/bundle.json', json.dumps(b)); self.commit('malformed publication')
        result = self.cli('list', '--at', self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertNotIn('Traceback', result.stderr)
        result = self.cli('list', '--at', self.at)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('F-DEV-001', result.stdout)
        self.assertIn('未证明', result.stdout)

    def test_routed_resolver_uses_fixed_inputs_not_host_or_dirty_policy(self):
        from aisoft_loop import contract, route_policy
        runtime = Path(contract.__file__).resolve().parents[1]
        root = runtime.parents[1]
        for name in ('aisoft_loop/contract.py', 'aisoft_loop/route_policy.py',
                     'aisoft_loop/change_control.py', 'aisoft_loop/classification.py', 'aisoft_change_name.py'):
            self.write('codex/runtime/' + name, (runtime / name).read_text())
        policy = 'skills/aisoft-platform/references/route-policy.md'
        self.write(policy, (root / policy).read_text())
        for marker in (root / 'skills').glob('*/SKILL.md'):
            self.write(marker.relative_to(root).as_posix(), marker.read_text())
        for marker in (root / 'codex/vendor').glob('*/*/manifest.json'):
            self.write(marker.relative_to(root).as_posix(), marker.read_text())
        self.manifest_fixture('gitea-governance.json', owner='fixture',
            repositories=[{'name': 'platform', 'change_control': 'production'}])
        directory, names = self.change()
        summary = self.repo / directory / names['summary']
        metadata = {'change_type': 'feature', 'requested_complexity': 'auto', 'assessed_complexity': 'complex',
                    'effective_complexity': 'complex', 'contract_effect': 'add', 'reason': 'fixed policy fixture',
                    'required_docs': ['summary', 'spec', 'plan'], 'override_reason': '',
                    'confidence': 'high', 'risk_flags': ['functional-change']}
        route = route_policy.resolve_route(contract._classification_from_front_matter(metadata),
                    provider='codex', change_control='production', platform_repo=False)['route']
        fields = ('change_type: feature\nrequested_complexity: auto\nassessed_complexity: complex\n'
                  'reason: fixed policy fixture\noverride_reason: \"\"\n'
                  'effective_complexity: complex\ncontract_effect: add\nconfidence: high\n'
                  'risk_flags:\n  - functional-change\nroute_provider: codex\nroute:\n'
                  + ''.join('  ' + k + ': ' + str(v) + '\n' for k, v in route.items()))
        summary.write_text(summary.read_text().replace('status: approved\n', fields + 'status: approved\n')
                           .replace('  - spec\n', '  - spec\n  - plan\n')
                           .replace('documents:\n', 'documents:\n  plan: plan-new-rule-261223.md\n'))
        self.write(directory + '/plan-new-rule-261223.md', '---\nissue: 7\nbranch: change/7-new-rule\ncreated: 2026-12-23\n---\n')
        self.commit('fixed routed contract')
        at = self.git('rev-parse', 'HEAD').strip()
        before, code = self.query(at)
        self.assertEqual(code, 0, before['gaps'])
        self.write('host-manifest.json', json.dumps({'repositories': [{'name': 'platform', 'change_control': 'development'}]}))
        self.write(policy, 'dirty unsupported policy\n')
        with patch.dict(os.environ, {'AISOFT_GOVERNANCE_MANIFEST': str(self.repo / 'host-manifest.json')}):
            after, code = self.query(at)
        self.assertEqual(code, 0)
        self.assertEqual(before, after)
        self.commit('historical incompatible policy')
        limited, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        self.assertIn('resolver-version-limited', {g['kind'] for g in limited['gaps']})


    def test_missing_blob_and_historical_duplicate_remain_partial(self):
        self.write('README.md', (self.repo / 'README.md').read_text() +
                   '| F-DEV-001 | 重复 | [规则](rules.md) |\n')
        self.commit('historical duplicate')
        self.git('checkout', self.at, '--', 'README.md'); self.commit('remove duplicate')
        report, code = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(code, 1)
        self.assertTrue(any(g['kind'] == 'duplicate-feature' and g['category'] == 'history' for g in report['gaps']))
        blob = self.git('rev-parse', self.at + ':rules.md').strip()
        (self.repo / '.git/objects' / blob[:2] / blob[2:]).unlink()
        report, code = self.query()
        self.assertEqual(code, 1)
        self.assertTrue(any(g.get('reason') == 'missing-object' for g in report['gaps']))

    def test_read_budget_preserves_already_authorized_tree_and_marks_unknown(self):
        source = GitSource(self.repo, self.at, 'fixture/platform')
        with patch('aisoft_capabilities.sources.MAX_BYTES', source.used + 80):
            report, code = inventory(source, observed_at='fixed')
        self.assertEqual(code, 1)
        self.assertIn('read-limit', {g['kind'] for g in report['gaps']})
        self.assertTrue(report['coverage']['tree']['complete'])
        self.assertFalse(report['coverage']['history']['complete'])

    def test_shallow_history_does_not_claim_complete_denominator(self):
        clone = self.repo.parent / (self.repo.name + '-shallow')
        self.addCleanup(lambda: shutil.rmtree(clone, ignore_errors=True))
        subprocess.run(['git', 'clone', '-q', '--depth', '1', self.repo.as_uri(), str(clone)], check=True)
        report, code = inventory(GitSource(clone, self.at, 'fixture/platform'), observed_at='fixed')
        self.assertEqual(code, 1)
        self.assertIsNone(report['coverage']['history']['denominator'])
        self.assertIn('shallow-history', {g['kind'] for g in report['gaps']})


    def test_unicode_display_controls_are_rejected(self):
        from aisoft_capabilities.permissions import safe_label, safe_path
        for char in ('\x7f', '\x85', '\u202e'):
            self.assertIsNone(safe_label('name' + char))
            with self.assertRaises(QueryRefused):
                safe_path('file' + char + '.md')


    def test_declared_mapping_collision_cannot_hide_a_second_directory(self):
        self.change()
        self.change(slug='other-rule')
        self.commit('same number two directories')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(report['coverage']['changes']['seen'], 2)
        self.assertEqual([r['disposition'] for r in report['sources']['changes']], ['mapping-unresolved'] * 2)


if __name__ == '__main__':
    unittest.main()
