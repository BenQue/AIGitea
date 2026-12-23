"""T01 source/permission boundary tests; expectations come from fixture objects."""
from pathlib import Path
import json
import os
import copy
import shutil
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from aisoft_capabilities.sources import GitSource, inventory, collection_coverage, read_collection
from aisoft_capabilities.permissions import Permission, QueryRefused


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
            with self.subTest(field=field), patch('subprocess.run') as run:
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
        with self.assertRaises(QueryRefused):
            self.query(self.git('rev-parse', 'HEAD').strip())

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
        self.write('codex/config/host-access-broker.json', json.dumps({
            'site': {'platform_checkout_mac': str(self.repo), 'gitea_url': 'http://fixture.invalid'},
            'projects': [{'repository': 'unused', 'mac_checkout': None},
                         {'repository': 'platform', 'mac_checkout': str(self.repo)}]}))
        self.write('codex/config/gitea-governance.json', json.dumps({'owner': 'fixture'}))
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
        self.assertEqual(report['items'][0]['depth'], 'unreadable')
        self.assertTrue(any(c['path'] == 'code.py' for row in report['sources']['history'] for c in row['changes']))

    def test_source_limit_and_unreadable_objects_cannot_be_empty_success(self):
        with patch('aisoft_capabilities.sources.MAX_OBJECT', 8):
            with self.assertRaises(QueryRefused):
                self.query()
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
            with self.assertRaises(QueryRefused):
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


    def test_declared_mapping_collision_cannot_hide_a_second_directory(self):
        self.change()
        self.change(slug='other-rule')
        self.commit('same number two directories')
        report, _ = self.query(self.git('rev-parse', 'HEAD').strip())
        self.assertEqual(report['coverage']['changes']['seen'], 2)
        self.assertEqual([r['disposition'] for r in report['sources']['changes']], ['mapping-unresolved'] * 2)


if __name__ == '__main__':
    unittest.main()
