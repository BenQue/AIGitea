"""Public, offline evidence queries against isolated Issue contracts."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from aisoft_loop.cli import main
from tests.test_ticket_execution import GitFixture, PLAN


MAPPING = """
## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | 检查列表 |
| AC-2 | 校对总计 |
"""
TABLE = """
## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | 已核对 |
| AC-2 | 部分 | 远端未运行 |
"""

STAGED = """
### T02 分阶段验收
| 真实通信 | 完整现场交付 | 当前结论 | 验收 | 合同测试与核对 |
|---|---|---|---|---|
| 已验 | — | PASS | AC-1 | 有 |
| 已验 | — | PASS | AC-2 | 有 |
"""


class EvidenceTests(GitFixture):
    def setUp(self):
        super().setUp()
        self.spec = self.directory / 'spec-ticket-adapter-261023.md'
        self.append(self.spec, '\n## 验收条件\n- [ ] AC-1：列表完整\n- AC-2：总计正确\n')
        self.plan.write_text(PLAN + MAPPING)
        self.append(self.verification, TABLE)

    @staticmethod
    def append(path, value):
        path.write_text(path.read_text() + value)

    def query(self, *args, code=0, options=('--issue', '57', '--evidence')):
        out = StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            try:
                result = main(['check-change-documents', '--repo', str(self.repo), *options, *args])
            except SystemExit as exc:
                result = exc.code
        self.assertEqual(result, code, out.getvalue())
        return out.getvalue()

    def test_explicit_selection_and_no_fallback(self):
        other = self.directory.parent / '58-other-change'
        other.mkdir()
        (other / '00-summary.md').write_bytes(b'\xff')
        for bad in (('--issue', '57'), ('--evidence',), ('--ac', 'AC-1'),
                    ('--issue', '057', '--evidence'), ('--issue', '57', '--evi'),
                    ('--issue', '58', '--evidence'), ('--issue', '59', '--evidence')):
            with self.subTest(bad=bad):
                self.assertNotIn('change-pr-url', self.query(options=bad, code=2))
        for bad in (('--ac', ''), ('--ac', 'AC-01'), ('--ac', 'AC-9'), ('--issue', '57'), ('--evidence',),
                    ('--ac', 'AC-1', '--ac', 'AC-2'), ('--porcelain',)):
            self.query(*bad, code=2)
        self.assertIn('工作区', self.query())

    def test_task_union_and_methods(self):
        self.assertIn('2项', self.query())
        for ids in ('AC-1、AC-2', 'AC-1–AC-2', 'AC-1/AC-2'):
            self.plan.write_text(PLAN.replace('**AC**: AC-1', '**AC**: AC-1、AC-2')
                                 + MAPPING.split('| AC-1 |')[0] + f'| {ids} | 检查列表 |\n')
            with self.subTest(ids=ids):
                self.assertNotIn('BLOCK', self.query('--ac', 'AC-2'))
                self.assertIn('T01', self.query('--ac', 'AC-2'))
                self.assertIn('T02', self.query('--ac', 'AC-2'))
        for plan, problem in (
            (PLAN.replace('AC-2', 'AC-1') + MAPPING, '缺任务'),
            (PLAN + MAPPING.replace('AC-2', 'AC-3'), '未知'),
            (PLAN + MAPPING.replace('校对总计', ''), '空方法'),
            (PLAN + MAPPING.split('| AC-2')[0], '缺方法'),
        ):
            self.plan.write_text(plan)
            with self.subTest(problem=problem):
                self.assertIn(problem, self.query(code=1))
                self.assertNotIn('BLOCK', self.query('--ac', 'AC-1'))
        self.plan.write_text(PLAN + MAPPING)
        self.append(self.spec, '- AC-2：再次定义\n')
        self.assertIn('重复', self.query('--ac', 'AC-2', code=1))
        self.query('--ac', 'AC-1')

    def test_results_are_local_and_unambiguous(self):
        status = self.query('--ac', 'AC-2')
        self.assertIn('PENDING', status)
        self.assertIn('远端未运行', status)
        self.assertNotIn('AC-1', status)
        self.assertIn('S15', status)
        self.assertIn('P', status)
        for sample in (
            TABLE.replace('Acceptance criteria 结果', '历史回放 #900'),
            '\n'.join('> ' + row for row in TABLE.splitlines()),
            '~~~\n' + TABLE + '\n~~~\n',
            '<!--\n' + TABLE + '\n-->\n',
            TABLE.replace('Acceptance criteria 结果', '示例'),
            TABLE.replace('Acceptance criteria 结果', '自定结论'),
            TABLE + TABLE, TABLE + '| AC-1 | PASS | 重复 |\n',
        ):
            self.verification.write_text(self.verification.read_text().split('# Verification')[0]
                                         + '# Verification\n' + sample)
            with self.subTest(sample=sample[:32]):
                out = self.query('--ac', 'AC-1')
                self.assertNotIn('PASS', out)
                self.assertIn('REVIEW', out)
        self.verification.write_text(self.verification.read_text().split('# Verification')[0]
                                     + TABLE.replace('PASS', '有条件通过').replace('已核对', '仅本地'))
        self.assertIn('有条件通过', self.query('--ac', 'AC-1'))
        self.assertIn('仅本地', self.query('--ac', 'AC-1'))

    def test_stage_table_uses_columns_not_positions(self):
        self.append(self.verification, """
### T02 分阶段验收
| 真实通信 | 完整现场交付 | 当前结论 | 验收 | 合同测试与核对 |
|---|---|---|---|---|
| 通过 | — | 规则核对通过 | AC-1 | 有 |
| — | 合并 NOT RUN | 部分 | AC-2 | 有 |
""")
        self.assertIn('歧义', self.query('--ac', 'AC-2'))
        self.verification.write_text(self.verification.read_text().replace(TABLE, ''))
        self.assertIn('规则核对通过', self.query('--ac', 'AC-1'))
        self.assertIn('合并 NOT RUN', self.query('--ac', 'AC-2'))

    def finish_first(self):
        self.prepare()
        self.commit()
        self.plan.write_text(self.plan.read_text().replace('| - | pending |', '| - | done |'))
        entry = self.completion()
        self.install(entry)
        return entry

    def install(self, entry, table=TABLE):
        self.evidence(entry)
        self.append(self.verification, table)

    def test_partial_cannot_be_cancelled_by_prose(self):
        entry = self.finish_first()
        table = TABLE.replace('| PASS | 已核对', '| 部分 | 仅本地通过')
        self.install(entry, table)
        out = self.query('--ac', 'AC-1', code=1)
        self.assertIn('BLOCK', out)
        self.assertIn('PASS', out)
        self.assertIn('部分', out)
        self.assertNotIn('BLOCK', self.query('--ac', 'AC-2'))
        self.plan.write_text(self.plan.read_text().replace('done', 'in-progress'))
        self.install({'start': entry['start']}, table)
        self.assertIn('PENDING', self.query('--ac', 'AC-1'))
        self.install(entry, table)
        self.assertIn('BLOCK', self.query(code=1))

    def test_shared_pending_and_missing_results(self):
        self.plan.write_text(self.plan.read_text().replace('**AC**: AC-2', '**AC**: AC-1、AC-2'))
        entry = self.finish_first()
        self.install(entry, TABLE.replace('PASS', '部分'))
        self.assertIn('PENDING', self.query('--ac', 'AC-1'))
        self.install(entry, '')
        self.assertIn('缺正式结论', self.query())
        self.prepare('T02')
        self.commit('second')
        self.plan.write_text(self.plan.read_text().replace('pending', 'done'))
        data = {'tickets': {'T01': entry, 'T02': self.completion('T02',
                base=json.loads((self.repo / '.superpowers/aisoft/57/T02.json').read_text())['ticket_base'])}}
        self.verification.write_text(self.verification.read_text().split('```')[0]
                                     + '```aisoft-execution\n' + json.dumps(data) + '\n```\n')
        self.assertIn('缺正式结论', self.query(code=1))
        self.append(self.verification, TABLE.replace('PASS', '部分').replace('| 部分 | 远端未运行', '| PASS | 已核对'))
        self.assertIn('REVIEW', self.query('--ac', 'AC-1'))

    def test_matching_duplicates_do_not_prove_an_approved_scope(self):
        entry = self.finish_first()
        self.spec.write_text(self.spec.read_text().replace("  - src.txt\n", "  - src.txt\n  - src.txt\n"))
        entry["start"]["scope"].insert(0, "src.txt")
        self.install(entry)
        self.assertIn("BLOCK", self.query("--ac", "AC-1", code=1))

    def test_done_checks_bind_exact_scope(self):
        original = self.finish_first()
        self.assertIn('REVIEW', self.query('--ac', 'AC-1'))
        for key in ('missing', 'FAIL', 'NOT RUN', 'identity', 'scope', 'base', 'head', 'ac', 'tid'):
            entry = json.loads(json.dumps(original))
            if key == 'missing':
                entry['checks'][0]['command'] = 'other'
            elif key in ('FAIL', 'NOT RUN'):
                entry['checks'][0]['result'] = key
            elif key == 'identity':
                entry['start']['identity']['issue'] = 99
            elif key == 'scope':
                entry['start']['scope'] = ['elsewhere']
            elif key == 'base':
                entry['base'] = entry['head']
            elif key == 'head':
                entry['head'] = 'bad'
            elif key == 'ac':
                entry['ac'] = {'AC-2': 'PASS'}
            else:
                entry['start']['ticket'] = 'T02'
            self.install(entry)
            with self.subTest(key=key):
                self.assertIn('BLOCK', self.query('--ac', 'AC-1', code=1))
                self.assertNotIn('BLOCK', self.query('--ac', 'AC-2'))
        original['head'] = 'c' * 40
        original['start']['identity']['worktree'] = '/private/old/checkout'
        self.install(original)
        self.assertIn('REVIEW', self.query())
        self.assertNotIn('/private', self.query())

    def test_missing_required_command_with_same_validation_after_rename(self):
        entry = self.finish_first()
        entry['checks'][0]['command'] = 'other'
        self.install(entry)
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01: Renamed'))
        for args in ((), ('--ac', 'AC-1')):
            with self.subTest(args=args):
                out = self.query(*args, code=1)
                self.assertIn('缺必测', out)
                self.assertIn('适用版本未定', out)
        self.plan.write_text(self.plan.read_text().replace('unittest first', 'unittest different'))
        out = self.query('--ac', 'AC-1')
        self.assertIn('验证范围无法对应', out)
        self.assertNotIn('缺必测', out)

    def test_observation_is_not_a_missing_command(self):
        self.plan.write_text(self.plan.read_text().replace('`python3 -m unittest first`', '观察总数'))
        entry = self.finish_first()
        entry['checks'] = [{'command': '观察', 'result': 'PASS', 'evidence': '两项'}]
        self.install(entry)
        self.assertIn('观察', self.query('--ac', 'AC-1'))

    def test_review_links_follow_the_affected_receipt_and_validation_field(self):
        raw = PLAN.replace('`python3 -m unittest first`', '观察总数')
        self.plan.write_text(raw + MAPPING)
        claim = self.finish_first()
        claim['checks'] = [{'command': '观察', 'result': 'PASS', 'evidence': '两项'}]
        for done in (False, True):
            with self.subTest(done=done):
                self.install(claim if done else {'start': claim['start']}, TABLE.replace('PASS', '部分'))
                status = 'done' if done else 'in-progress'
                self.plan.write_text((raw + MAPPING).replace('| - | pending |', f'| - | {status} |'))
                for args in ((), ('--ac', 'AC-1')):
                    out = self.query(*args, code=int(done))
                    self.assertIn('BLOCK' if done else 'PENDING', out)
                    self.assertIn('REVIEW V8版本 P23 观察', out)
                    self.assertNotIn('P32', out)
                other = self.query('--ac', 'AC-2')
                self.assertNotIn('版本', other)
                self.assertNotIn('观察', other)
        self.plan.write_text(self.plan.read_text().replace('`python3 -m unittest second`', '比对原件'))
        self.assertIn('P23 32 观察', self.query(code=1))
        self.assertEqual(self.query('--ac', 'AC-1', code=1).count('版本'), 1)
        self.assertIn('P32 观察', self.query('--ac', 'AC-2'))

    def test_receipt_scope_maps_to_original_json_not_the_table(self):
        base, block = self.finish_both()
        records = json.loads(block.splitlines()[2])
        records['tickets']['T02'] = {'start': records['tickets']['T02']['start']}
        self.plan.write_text(self.plan.read_text().replace('T01 | done', 'T01 | in-progress'))
        data = base.replace(block.splitlines()[2], json.dumps(records, indent=2))
        self.verification.write_text(data + TABLE.replace('PASS', '有条件通过'))
        rows = self.verification.read_text().splitlines()

        def at(key):
            return next(i for i, row in enumerate(rows, 1) if row.strip().startswith(f'"{key}":'))

        whole = self.query()
        self.assertIn(f'V{at("tickets")}版本', whole)
        self.assertRegex(whole, rf'REVIEW [^\n]*\n?V{len(rows)-1}-{len(rows)} .*限定')
        for ac, owner, other in [('AC-1', 'T01', 'T02'), ('AC-2', 'T02', 'T01')]:
            with self.subTest(ac=ac):
                out = self.query('--ac', ac)
                self.assertIn(f'V{at(owner)}版本', out)
                self.assertNotIn(f'V{at(other)}版本', out)
        self.append(self.verification, block)
        self.assertRegex(self.query(), rf'V回执歧义 V8,{len(rows)+2}\b')

    def test_review_points_to_checked_document_when_section_is_missing(self):
        self.spec.write_text(self.spec.read_text().replace('验收条件', '其他事项'))
        self.plan.write_text(PLAN)
        out = self.query()
        self.assertIn('S验收区缺失或歧义 S1-15', out)
        self.assertIn('P方法表缺失或歧义 P1-34', out)
        self.plan.write_text(PLAN.replace('## Ticket graph', '## Other'))
        self.assertIn('P任务格式未覆盖 P1-34', self.query())

    def test_observation_list_is_bounded_and_ac_selection_can_reach_the_tail(self):
        graph, tasks = PLAN.split('## T01:', 1)
        graph = graph.split('| T01 |')[0]
        task = '## T01:' + tasks.split('## T02:', 1)[0]
        task = task.replace('`python3 -m unittest first`', '复核原文')
        for n in range(1, 21):
            graph += f'| T{n:02} | slice | - | pending |\n'
        parts = [task.replace('T01', f'T{n:02}').replace('AC-1', f'AC-{n}') for n in range(1, 21)]
        self.plan.write_text(graph + '\n' + ''.join(parts) + MAPPING +
                             ''.join(f'| AC-{n} | 核实 |\n' for n in range(3, 21)))
        self.append(self.spec, ''.join(f'- AC-{n}：核实\n' for n in range(3, 21)))
        out = self.query()
        self.assertIn('另4处', out)
        self.assertIn('--ac AC-n', out)
        last = self.plan.read_text().splitlines().index('## T20: First') + 6
        self.assertIn(f'P{last} 观察?', self.query('--ac', 'AC-20'))

    def test_unsafe_qualified_status_has_reason_without_quoting_it(self):
        self.verification.write_text(self.verification.read_text().replace('PASS', '私有结果'))
        out = self.query('--ac', 'AC-1')
        self.assertIn('REVIEW V12 结论待核', out)
        self.assertNotIn('私有', out)

    def test_numbered_method_and_result_positions(self):
        self.assertIn('列表完整', self.query('--ac', 'AC-1'))
        self.assertIn('方法P40', self.query('--ac', 'AC-1'))
        self.assertIn('V12', self.query('--ac', 'AC-1'))
        self.assertIn('任务', self.query())
        self.assertIn('方法', self.query())
        self.verification.write_text(self.verification.read_text().replace(TABLE, ''))
        out = self.query()
        self.assertIn('AC-1', out)
        self.assertIn('AC-2', out)
        self.assertIn('2行', out)
        self.assertIn('缺正式结论', out)

    def test_sparse_conclusions_have_no_interpolated_locations(self):
        self.verification.write_text(self.verification.read_text().replace(TABLE, TABLE.split('| AC-2')[0]))
        self.assertIn('缺正式结论', self.query('--ac', 'AC-2'))
        self.assertNotIn('缺正式结论', self.query('--ac', 'AC-1'))
        self.assertNotIn('AC-2', self.query('--ac', 'AC-1'))

    def omit(self, role, path):
        self.summary.write_text(self.summary.read_text().replace(f'  - {role}\n', '')
                                .replace(f'  {role}: {path.name}\n', ''))
        path.unlink()

    def test_legitimate_plan_exemptions(self):
        self.plan.unlink()
        self.query(code=2)
        self.plan.write_text(PLAN)
        self.omit('plan', self.plan)
        self.query(code=2)
        self.summary.write_text(self.summary.read_text().replace(': complex', ': small')
                                .replace('feature', 'bugfix').replace('effect: add', 'effect: restore'))
        self.assertRegex(self.query(), r'REVIEW M1-\d+ D6')
        self.summary.write_text(self.summary.read_text().replace(': small', ': complex').replace('bugfix', 'feature')
                                .replace('effect: restore', 'effect: add'))
        project = self.repo / '.aisoft/project.json'
        project.parent.mkdir()
        project.write_text(json.dumps({'repository': 'admin/fixture', 'change_control': 'development'}))
        self.assertIn('D3', self.query())
        self.summary.write_text(self.summary.read_text().replace('approved', 'spec-drafting'))
        self.query(code=2)

    def test_486_s08_approved_small_without_a_plan_is_checked_against_its_spec(self):
        self.omit('plan', self.plan)
        self.summary.write_text(self.summary.read_text().replace(': complex', ': small')
                                .replace('feature', 'bugfix').replace('effect: add', 'effect: restore'))
        approved = self.summary.read_text()
        # Opening the PR does not turn a contract approved without a plan into a gap.
        for status in ('approved', 'pr-open', 'completed'):
            with self.subTest(status=status):
                self.summary.write_text(approved.replace('status: approved', f'status: {status}'))
                self.assertRegex(self.query(), r'REVIEW M1-\d+ D6免Plan，按S核对')
        self.summary.write_text(approved.replace('status: approved', 'status: analyzed'))
        self.assertIn('缺少必需 plan', self.query(code=2))
        # The development phase still owes none, whatever the status.
        project = self.repo / '.aisoft/project.json'
        project.parent.mkdir()
        project.write_text(json.dumps({'repository': 'admin/fixture', 'change_control': 'development'}))
        self.assertRegex(self.query(), r'REVIEW M1-\d+ D5免Plan，按S核对')

    def test_486_s08_mapped_but_undeclared_plan_is_not_read(self):
        text = self.summary.read_text()
        self.assertEqual(text.count('  - plan\n'), 1)
        self.summary.write_text(text.replace('  - plan\n', ''))
        declared_complex = self.query()
        self.assertNotIn('免Plan', declared_complex)
        self.summary.write_text(self.summary.read_text().replace(': complex', ': small')
                                .replace('feature', 'bugfix').replace('effect: add', 'effect: restore'))
        approved = self.summary.read_text()
        for plan in (PLAN, PLAN.split('## Ticket graph')[0]):
            self.plan.write_text(plan)
            for status in ('approved', 'pr-open', 'completed'):
                with self.subTest(status=status, legal=plan == PLAN):
                    self.summary.write_text(approved.replace('status: approved', f'status: {status}'))
                    self.assertRegex(self.query(), r'REVIEW M1-\d+ D6免Plan，按S核对')

    def test_summary_results_and_pr_backfill(self):
        self.omit('verification', self.verification)
        self.append(self.summary, TABLE)
        self.assertRegex(self.query('--ac', 'AC-1'), r'M\d+ PASS')
        self.summary.write_text(self.summary.read_text().replace('status: approved',
                                'status: pr-open\npr_url: http://fixture.invalid/admin/fixture/pulls/75'))
        out = self.query('--ac', 'AC-2')
        self.assertIn('PENDING', out)
        self.assertNotIn('pulls', out)
        self.assertNotIn('现场通过', out)

    def test_legacy_requires_git_evidence(self):
        self.summary.write_text(self.summary.read_text().split('documents:')[0] + '---\n')
        for i, path in enumerate([self.summary, self.spec, self.plan, self.verification]):
            name = path.name.split('-')[0]
            (self.directory / f'0{i}-{name}.md').write_text(path.read_text().replace('change/57-ticket-adapter', 'change/57'))
            path.unlink()
        self.directory.rename(self.directory.with_name('57'))
        self.query(code=2)
        self.run_git('add', 'docs')
        self.commit()
        self.assertIn('2项', self.query())
        (self.directory.with_name('57') / '02-plan.md').unlink()
        self.query(code=2)

    def test_safety_and_output_minimization(self):
        self.append(self.spec, '- AC-3：联系 person@example.invalid\n')
        self.verification.write_text(self.verification.read_text().replace(
            '部分 | 远端未运行', '有条件通过 | 地址 person@example.invalid /Users/user/secret'))
        self.plan.write_text(self.plan.read_text().replace('python3 -m unittest first',
                            'touch unsafe-file'))
        with patch('socket.socket', side_effect=AssertionError('network')):
            for query in ((), ('--ac', 'AC-2'), ('--ac', 'AC-3')):
                out = self.query(*query, code=1 if 'AC-2' not in query else 0)
                for secret in ('person', 'secret', 'unsafe-file', 'fixture-owner', '/Users/'):
                    self.assertNotIn(secret, out)
        self.assertFalse((self.repo / 'unsafe-file').exists())
        bad = self.repo / 'outside'
        self.spec.rename(bad)
        self.spec.symlink_to(bad)
        self.query(code=2)
        self.spec.unlink()
        self.spec.hardlink_to(bad)
        self.query(code=2)
        self.spec.unlink()
        bad.rename(self.spec)
        self.summary.write_text(self.summary.read_text().replace(self.spec.name, '../outside'))
        self.query(code=2)

    def test_summary_is_bounded_and_numbered(self):
        self.append(self.spec, ''.join(f'- AC-{n}：附加条件\n' for n in range(3, 72)))
        out = self.query(code=1)
        self.assertLess(len(out), 1300)
        self.assertIn('--ac AC-n', out)
        self.assertLess(out.index('AC-3 '), out.index('AC-9 '))
        self.assertIn('AC-71', self.query('--ac', 'AC-71', code=1))

    def test_canonical_numeric_order_and_no_hidden_task_gap(self):
        self.append(self.spec, ''.join(f'- AC-{n}：检查\n' for n in (10, 9, 3)))
        out = self.query(code=1)
        self.assertLess(out.index('AC-3 '), out.index('AC-9 '))
        self.assertLess(out.index('AC-9 '), out.index('AC-10 '))
        self.plan.write_text(PLAN.replace('AC-1', 'AC-1、AC-4') + MAPPING)
        self.assertIn('未知任务引用', self.query(code=1))
        self.assertNotIn('AC-4', self.query('--ac', 'AC-2'))

    def test_clean_bytes_and_unrelated_checkout(self):
        self.run_git('add', 'docs')
        self.commit()
        index = self.repo / '.git/index'
        before = index.read_bytes()
        out = self.query()
        self.assertIn('本票=HEAD', out)
        self.assertEqual(index.read_bytes(), before)
        self.append(self.plan, '\n')
        self.assertIn('工作区', self.query())
        self.assertEqual(index.read_bytes(), before)
        self.summary.write_text(self.summary.read_text().replace('issue: 57', 'issue: 58'))
        self.query(code=2)

    def test_ambiguous_directory_and_linked_ancestors(self):
        other = self.directory.parent / '57-also-mine'
        other.mkdir()
        self.query(code=2)
        other.rmdir()
        docs = self.repo / 'docs'
        docs.rename(self.repo / 'other')
        docs.symlink_to(self.repo / 'other', target_is_directory=True)
        self.query(code=2)

    def test_no_numbering_and_unsupported_format(self):
        self.spec.write_text(self.spec.read_text().replace('AC-1：', '').replace('AC-2：', ''))
        self.assertIn('未覆盖', self.query())
        self.query('--ac', 'AC-1', code=2)

    def test_shell_and_python_query_agree(self):
        command = ['bash', str(Path(__file__).resolve().parents[2] / 'tools/aisoft'),
                   'check-change-documents', '--repo', str(self.repo), '--issue', '57', '--evidence']
        for options, code in [((), 0), (('--ac', 'AC-1'), 0), (('--porcelain',), 2)]:
            result = subprocess.run([*command, *options], capture_output=True, text=True)
            self.assertEqual(result.returncode, code)
            if not code:
                self.assertEqual(result.stdout, self.query(*options))
                self.assertEqual(result.stderr, '')

    def test_embedded_receipts_cannot_create_completion_claims(self):
        fake = '```aisoft-execution\n{"tickets":{"T01":{"head":"bad"}}}\n```\n'
        for left, right in [('<!--\n', '-->\n'), ('~~~~\n', '~~~~\n'), ('## 反例\n', '')]:
            original = self.verification.read_text()
            self.append(self.verification, '\n' + left + fake + right)
            with self.subTest(left=left):
                self.assertNotIn('提前完成', self.query())
            self.verification.write_text(original)

    def test_unknown_and_repeated_headings_are_not_completions(self):
        self.verification.write_text(self.verification.read_text().replace(TABLE, '')
                                     + '\n## 示例\n' + TABLE.replace('## ', '### '))
        self.assertNotIn('PASS', self.query('--ac', 'AC-1'))
        self.verification.write_text(self.verification.read_text().split('## 示例')[0]
                                     + TABLE.replace('PASS', '通过') + TABLE)
        self.assertIn('歧义', self.query())

    def test_obvious_receipt_conflicts_do_not_disappear_with_version_drift(self):
        entry = self.finish_first()
        entry['head'] = 'd' * 40
        entry['checks'][0]['result'] = 'NOT RUN'
        self.install(entry)
        self.assertIn('BLOCK', self.query(code=1))

    def test_typed_fence_in_mixed_section_after_subheading(self):
        entry = self.finish_first()
        self.install(entry, TABLE.replace('PASS', '部分'))
        self.verification.write_text(self.verification.read_text().replace(
            '# Verification', '## 观察与反例\n### 本轮结果\n~~~~\n模拟\n~~~~'))
        self.assertRegex(self.query(code=1), r'BLOCK AC-1 .*PASS')

    def test_inline_comments_preserve_visible_content_and_lines(self):
        self.append(self.spec, '\n<!-- first\n- AC-3：不属于本票\n-->\n')
        self.spec.write_text(self.spec.read_text().replace('总计正确', '总计正确 <!-- 说明 -->'))
        self.assertIn('S15', self.query('--ac', 'AC-2'))
        self.assertNotIn('说明', self.query())

    def test_partial_with_markup_still_conflicts(self):
        entry = self.finish_first()
        for outcome in ('部分', '**部分**', '部分，待复核'):
            row = TABLE.replace('PASS | 已核对 |', outcome + ' | 已核对 <!-- 说明 --> |')
            self.install(entry, row)
            with self.subTest(outcome=outcome):
                self.assertIn('BLOCK', self.query('--ac', 'AC-1', code=1))

    def test_foreign_nested_results_are_not_local(self):
        original = self.verification.read_text().replace(TABLE, '')
        for heading in ('#123 历史回放', 'T02 · 历史映射', '外部审核原文', '引用示例'):
            self.verification.write_text(original + '\n## ' + heading + '\n' + TABLE.replace('## ', '### '))
            with self.subTest(heading=heading):
                self.assertNotIn('PASS', self.query('--ac', 'AC-1'))

    def test_issue_key_position_does_not_change_a_reference(self):
        base, _ = self.finish_both()
        passing = TABLE.replace('部分', 'PASS')
        for label in ('#123 历史回放', '历史回放 #123', '历史回放#123', '审查摘录 #123'):
            self.verification.write_text(base + passing.replace('Acceptance criteria 结果', label))
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(label=label, args=args):
                    out = self.query(*args, code=1)
                    self.assertIn('缺正式结论', out)
                    self.assertNotIn('自定义表', out)
            self.check_quoted_results(base, label, passing.replace('## ', '### '))

    def finish_both(self):
        first = self.finish_first()
        self.prepare('T02')
        self.commit('finish second')
        self.plan.write_text(self.plan.read_text().replace('pending', 'done'))
        start = json.loads((self.repo / '.superpowers/aisoft/57/T02.json').read_text())
        records = {'tickets': {'T01': first, 'T02': self.completion('T02', base=start['ticket_base'])}}
        block = '\n```aisoft-execution\n' + json.dumps(records) + '\n```\n'
        self.verification.write_text(self.verification.read_text().split('```')[0] + block)
        return self.verification.read_text(), block

    def check_quoted_results(self, base, label, quoted):
        passing = TABLE.replace('部分', 'PASS')
        partial = passing.replace('PASS', '部分', 1)
        ref = '## ' + label + '\n' + quoted
        for args in ((), ('--ac', 'AC-1')):
            for local, reason in (('', '缺正式结论'), (partial, '部分')):
                with self.subTest(label=label, args=args, reason=reason):
                    self.verification.write_text(base + local + ref)
                    out = self.query(*args, code=1)
                    self.assertIn('BLOCK', out)
                    self.assertIn(reason, out)
                    self.assertNotIn('歧义', out)
                    if local:
                        self.assertRegex(out, r'部分 .*PASS')
        with self.subTest(label=label, next_peer=True):
            self.verification.write_text(base + ref + passing)
            self.assertIn('任务方法结论齐', self.query())
            for ac in ('AC-1', 'AC-2'):
                self.assertNotIn('歧义', self.query('--ac', ac))

    def test_quoted_results_cannot_fill_a_gap_or_mask_a_done_conflict(self):
        base, _ = self.finish_both()
        quoted = TABLE.replace('部分', 'PASS').replace('## Acceptance criteria 结果', '### 验收结果')
        for label in ('审核原文', '代码-2 审核原文', '反例记录'):
            self.check_quoted_results(base, label, quoted)

    def test_source_fields_are_independent_of_spacing_and_table_layout(self):
        base, _ = self.finish_both()
        nested = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        for label in ('第 5 轮审核原文', '整批审核原文', '审查摘录', '代码审查原文',
                      '交叉审核原文', '首轮审核原文节录', '隔离反例', '示例结果',
                      '整批第 5 轮审核原文', '第 5 轮整批审核原文'):
            for table in (nested, STAGED):
                self.check_quoted_results(base, label, table)

    def test_record_purpose_survives_attribution_and_parentheses(self):
        base, _ = self.finish_both()
        plan = self.plan.read_text().split('## 测试与验收映射')[0]
        mapping = MAPPING.replace('## ', '### ')
        for parent in ('历史对照表', '阶段审查原文', '历史审核原文',
                       '复核（审核原文）', '核对 (受控反例)', '方案-3【审核原文】'):
            with self.subTest(parent=parent):
                self.plan.write_text(plan + '## ' + parent + '\n' + mapping + MAPPING.replace('校对总计', ''))
                self.assertIn('空方法', self.query('--ac', 'AC-2', code=1))
                self.plan.write_text(plan + MAPPING)
                for table in (TABLE.replace('## ', '### ').replace('部分', 'PASS'), STAGED):
                    self.check_quoted_results(base, parent, table)

    def test_round_and_excerpt_remain_a_reference_across_documents(self):
        base, block = self.finish_both()
        passing = TABLE.replace('部分', 'PASS')
        original = self.spec.read_text()
        plan = self.plan.read_text()
        for caption in ('代码-2 审核原文', '代码-2 甲方 审核原文', '甲方 代码-2 审核原文',
                        '甲方 · 代码-2 审核原文', '代码-2 审核原文 甲方', '甲方 代码-2审核原文',
                        '甲方 第 5 轮 审核原文', '方案-3 · 乙方 审查摘录', '方案-3（乙方 审查摘录）',
                        '整批第 5 轮 乙方 审查摘录', '代码-2\n### 甲方 审核原文',
                        '代码-2 交叉审查\n### 甲方 审核原文', '代码-2 · 交叉审查\n### 甲方 审核原文',
                        '交叉审查 代码-2\n### 甲方 审核原文', '交叉代码-2审查\n### 甲方 审核原文',
                        '第 5 轮 交叉审查\n### 甲方 审核原文', '交叉审查第5轮\n### 甲方 审核原文',
                        '甲 方 代码-2 审核 原文', '代码-2 审核 原文 甲 方'):
            section = '## ' + caption + '\n'
            depth = '#### ' if '\n' in caption else '### '
            with self.subTest(caption=caption):
                self.spec.write_text(original + '#' + section.replace('\n### ', '\n#### ') + '- AC-3：旧值\n')
                self.verification.write_text(base + passing)
                self.assertIn('引用区编号', self.query())
                self.assertIn('不存在', self.query('--ac', 'AC-3', code=2))
                self.spec.write_text(original)
                mapping = section + MAPPING.replace('## ', depth)
                self.plan.write_text(plan.replace(MAPPING, mapping))
                for args in ((), ('--ac', 'AC-1')):
                    self.assertIn('方法表缺失', self.query(*args))
                self.plan.write_text(plan.replace(MAPPING, mapping + MAPPING.replace('校对总计', '')))
                self.assertIn('空方法', self.query('--ac', 'AC-2', code=1))
                self.plan.write_text(plan)
                self.verification.write_text(base + section + passing.replace('## ', depth))
                self.assertIn('缺正式结论', self.query('--ac', 'AC-1', code=1))
                self.verification.write_text(base + passing.replace('PASS', '部分', 1) + section + block)
                out = self.query(code=1)
                self.assertIn('V9/9 PASS', out)
                self.assertNotIn('回执范围待核', out)

    def test_task_binding_preserves_ancestor_round_only_on_its_own_path(self):
        base, block = self.finish_both()
        passing = TABLE.replace('部分', 'PASS')
        conflict = passing.replace('PASS', '部分', 1)
        for parent in ('第 5 轮 复审', '第5轮复审', '代码-2', '方案-3',
                       '方案-3 整批审核', '逐票代码-2 独立复审'):
            for task in ('T01: First', 'T01 First 验收'):
                path = f'## {parent}\n### {task}\n#### 甲组 审核原文\n'
                for args in ((), ('--ac', 'AC-1')):
                    with self.subTest(parent=parent, task=task, args=args):
                        self.verification.write_text(base + path + passing.replace('## ', '##### '))
                        out = self.query(*args, code=1)
                        self.assertIn('缺正式结论', out)
                        self.assertNotRegex(out, '来源待核|候选行')
                        self.verification.write_text(base + conflict + path + block)
                        out = self.query(*args, code=1)
                        self.assertIn('V9/9 PASS', out)
                        self.assertNotRegex(out, '回执歧义|回执范围待核')

        for sibling in ('', '## 代码-2\n', '## 代码-2 交叉审查\n'):
            path = sibling + '## T01: First\n### 甲组 审核原文\n'
            self.verification.write_text(base + path + passing.replace('## ', '#### '))
            for args in ((), ('--ac', 'AC-1')):
                out = self.query(*args)
                self.assertIn('来源待核', out)
                self.assertIn('候选行', out)
                self.assertNotIn('缺正式结论', out)

    def test_business_modifiers_cannot_supply_review_provenance(self):
        self.check_business_groups(('保存审核原文（本次新增）', '首次导出审核原文', '首次 导出审核原文',
                                    '保存审核原文（本次）', '第二次生成审核原文', '代码-2功能导出审核原文'))

    def test_spacing_in_a_business_group_cannot_change_provenance(self):
        patterns = ('保存 本次审核{}原文', '保存审核原文（本轮{}新增）', '首轮{}导出审核原文',
                    '上轮{}更新审查摘录', '本轮{}导出审核原文')
        self.check_business_groups(pattern.format(space) for pattern in patterns for space in ('', ' '))

    def check_business_groups(self, titles):
        base, _ = self.finish_both()
        spec, plan = self.spec.read_text(), self.plan.read_text()
        gap = plan.replace('**AC**: AC-2', '**AC**: AC-1').replace('| AC-2 | 校对总计 |', '')
        passing = TABLE.replace('部分', 'PASS')
        empty = MAPPING.replace('## ', '### ').replace('校对总计', '')
        for title in titles:
            group = '## ' + title + '\n'
            with self.subTest(title=title, document='spec'):
                self.verification.write_text(base + passing)
                self.spec.write_text(spec.replace('- AC-2', '#' + group + '- AC-2'))
                self.plan.write_text(gap)
                for args in ((), ('--ac', 'AC-2')):
                    out = self.query(*args, code=1)
                    self.assertIn('S16缺任务', out)
                    self.assertIn('S16缺方法', out)
                    self.assertNotIn('引用区编号', out)
            self.spec.write_text(spec)
            with self.subTest(title=title, document='plan'):
                self.plan.write_text(plan.replace(MAPPING, group + empty))
                self.assertIn('P42空方法', self.query('--ac', 'AC-2', code=1))
            self.plan.write_text(plan)
            with self.subTest(title=title, document='verification'):
                self.verification.write_text(base + group + passing.replace('## ', '### '))
                for args in ((), ('--ac', 'AC-1')):
                    out = self.query(*args)
                    self.assertIn('来源待核 V11', out)
                    self.assertIn('V17 候选行', out)
                    self.assertNotRegex(out, '缺正式结论|PASS|任务方法结论齐')

    def test_only_an_independent_round_qualifies_another_field_or_descendant(self):
        base, _ = self.finish_both()
        passing = TABLE.replace('部分', 'PASS')
        for note in ('本轮', '本轮 新增', '第 5 轮 新增', '本轮 交叉审查',
                     '第 5 轮 交叉', '代码-2 交叉审查 导出', '交叉审查 第 5 轮 新增'):
            with self.subTest(note=note):
                path = f'## 核对（{note}）\n### T01: First\n#### 甲组 审核原文\n'
                self.verification.write_text(base + path + passing.replace('## ', '##### '))
                out = self.query('--ac', 'AC-1')
                self.assertIn('来源待核 V13', out)
                self.assertIn('V19 候选行', out)
        # No meaning is inferred from the word between the number and the excerpt.
        plan = self.plan.read_text()
        for name in ('第 5 轮 甲组 审核原文', '第二轮 保存审核原文'):
            with self.subTest(name=name):
                self.plan.write_text(plan)
                self.verification.write_text(base + f'## {name}\n' + passing.replace('## ', '### '))
                self.assertIn('缺正式结论', self.query(code=1))
                self.plan.write_text(plan.replace('T01: First', 'T01: ' + name))
                self.verification.write_text(base + f'## T01: {name}\n' + passing.replace('## ', '### '))
                self.assertIn('任务方法结论齐', self.query())

    def test_attribution_alone_does_not_decide_which_results_are_formal(self):
        base, _ = self.finish_both()
        plan = self.plan.read_text()
        passing = TABLE.replace('部分', 'PASS')
        partial = passing.replace('PASS', '部分', 1)
        for name in ('甲方 审核原文', 'QA-Team 审查摘录'):
            wrapper = '## ' + name + '\n'
            nested = MAPPING.replace('## ', '### ')
            self.plan.write_text(plan.replace(MAPPING, wrapper + nested + MAPPING.replace('校对总计', '')))
            with self.subTest(name=name, mapping=True):
                self.assertIn('空方法', self.query('--ac', 'AC-2', code=1))
            self.plan.write_text(plan)
            for table in (passing.replace('## ', '### '), STAGED):
                extra = wrapper + table
                for before, after in (('', ''), (partial, ''), ('', passing)):
                    doc = base + before + extra + after
                    self.verification.write_text(doc)
                    scopes = [(), ('--ac', 'AC-1')]
                    if after:
                        scopes.append(('--ac', 'AC-2'))
                    for args in scopes:
                        with self.subTest(name=name, staged=table == STAGED, args=args,
                                          conflict=bool(before), successor=bool(after)):
                            out = self.query(*args, code=int(bool(before)))
                            self.assertIn('REVIEW', out)
                            self.assertIn('来源待核', out)
                            self.assertNotRegex(out, '缺回执|缺正式结论')
                            for ac in ('AC-1', 'AC-2'):
                                n = next(i for i, s in enumerate(doc.splitlines(), 1)
                                         if i > len((base + before).splitlines()) and '| ' + ac + ' |' in s)
                                self.assertEqual('V' + str(n) in out, not args or ac in args)
                            if before:
                                self.assertRegex(out, r'BLOCK .*部分 .*V9/9 PASS')
                            elif after:
                                self.assertIn('PASS' if args else '任务方法结论齐', out)
                            else:
                                self.assertNotRegex(out, 'PASS|任务方法结论齐')

    def test_cross_review_does_not_authorize_arbitrary_child_tables(self):
        base, _ = self.finish_both()
        for child in ('审阅甲组', '验收', 'T02 First'):
            extra = '## 交叉审查\n### ' + child + '\n' + TABLE.replace('## ', '#### ').replace('部分', 'PASS')
            self.verification.write_text(base + extra)
            out = self.query()
            self.assertIn('结果区歧义', out)
            self.assertNotIn('任务方法结论齐', out)
            self.verification.write_text(base + TABLE.replace('PASS', '部分') + extra)
            self.assertIn('BLOCK AC-1', self.query(code=1))
        self.verification.write_text(base + '## 交叉审查\n' + STAGED)
        self.assertIn('任务方法结论齐', self.query())

    def test_task_prefix_and_independent_source_apply_separately(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01: 审核'))
        base, _ = self.finish_both()
        nested = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        self.check_quoted_results(base, 'T01 审核原文', nested)
        for separator in (' · ', '：', ' '):
            data = base + '## T01 审核' + separator + '历史对照\n' + nested
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(separator=separator, args=args):
                    self.verification.write_text(data)
                    out = self.query(*args)
                    self.assertIn('结果区歧义', out)
                    self.assertNotIn('PASS', out)
                    self.verification.write_text(data + TABLE.replace('PASS', '部分'))
                    self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')

    def test_compound_references_do_not_count_as_current_results(self):
        base, _ = self.finish_both()
        nested = TABLE.replace('部分', 'PASS').replace('## Acceptance criteria 结果', '### 验收结果')
        for title, table in (('T02 首轮审核原文', nested), ('T01 受控反例', nested),
                             ('首轮审核原文', STAGED), ('T02：上次审查原文（节录）', STAGED),
                             ('复审·受控反例记录', nested), ('T01 代码-2审核原文', STAGED)):
            self.check_quoted_results(base, title, table)

    def check_business_titles(self, base, *, conflict):
        """Only the opening title and a bound task name are neutral to attribution."""
        plan = self.plan.read_text()
        table = TABLE.replace('部分', 'PASS')
        if conflict:
            table = table.replace('PASS', '部分', 1)
        nested = table.replace('## Acceptance criteria 结果', '### 验收结果')
        for document, task, parent in (
                ('Verification', 'First', ''),
                ('Verification', '历史映射兼容', 'T01 历史映射兼容'),
                ('历史数据迁移 · 验证记录', 'First', ''),
                ('承接 #451 的修正', 'First', ''),
                ('示例数据导出 · 验证记录', 'First', ''),
                ('Verification', 'First', '索引文件核对'),
                ('Verification', 'First', '违反例外核对'),
                ('Verification', 'First', '更新文档引用'),
                ('Verification', 'First', '更新 API 引用'),
                ('Verification', 'First', '更新 examples 目录'),
                ('Verification', 'First', '核对 Plan 引用'),
                ('Verification', '历史映射兼容', 'T01 历史映射兼容验证'),
                ('Verification', '导出示例数据', 'T01 导出示例数据验证'),
                ('Verification', '补充受控反例', 'T01 补充受控反例（复验）'),
                ('Verification', 'First', '保存审核原文'),
                ('Verification', '#77 历史对照', 'T01：#77 历史对照 · 再核'),
                ('Verification', '示例', 'T01 示例验收')):
            self.plan.write_text(plan.replace('T01: First', 'T01：' + task))
            header = '# ' + document + ('\n## ' + parent if parent else '')
            doc = base.replace('# Verification', header) + (nested if parent else table)
            self.verification.write_text(doc)
            line = next(i for i, row in enumerate(doc.splitlines(), 1) if row.startswith('| AC-1 |'))
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(document=document, parent=parent, args=args):
                    if parent and not parent.startswith(('T01 ', 'T01：')):
                        out = self.query(*args)
                        self.assertIn('结果区歧义', out)
                        self.assertIn('来源', out)
                        self.assertIn(f'V{line}', out)
                        self.assertNotRegex(out, '缺回执|缺正式结论|任务方法结论齐|BLOCK')
                        if conflict:
                            self.assertRegex(out, r'可能.*冲突')
                        else:
                            self.assertNotIn('PASS', out)
                        continue
                    out = self.query(*args, code=int(conflict))
                    if conflict:
                        self.assertRegex(out, rf'BLOCK .*V{line} 部分 .*PASS')
                    else:
                        self.assertIn(f'V{line} PASS' if args else '任务方法结论齐', out)
                    self.assertNotRegex(out, '范围待核|缺回执|缺正式结论|歧义')

    def test_renaming_does_not_hide_a_single_owner_conflict(self):
        self.finish_first()
        self.check_business_titles(self.verification.read_text().split(TABLE)[0], conflict=True)

    def test_renaming_does_not_block_or_drop_complete_evidence(self):
        base, _ = self.finish_both()
        self.check_business_titles(base, conflict=False)

    def test_declared_task_does_not_own_its_quoted_appendix(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01：补充受控反例'))
        base, block = self.finish_both()
        name = 'T01 补充受控反例'
        nested = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        for suffix in (' · 审核原文', '：首轮审查原文（节录）', ' · 受控反例记录'):
            with self.subTest(suffix=suffix):
                self.check_quoted_results(base, name + suffix, nested)
                self.verification.write_text(base + TABLE.replace('PASS', '部分')
                                             + '## ' + name + suffix + '\n' + block)
                self.assertIn('BLOCK AC-1', self.query(code=1))

    def test_mixed_material_cannot_establish_absence_or_override_a_known_conflict(self):
        base, _ = self.finish_both()
        for title in ('受控反例与本票验收', '本票验收与受控反例', '审核原文及本轮结果'):
            for table in (STAGED, TABLE.replace('## ', '### ').replace('部分', 'PASS')):
                mixed = '\n## ' + title + '\n' + table
                for args in ((), ('--ac', 'AC-1')):
                    with self.subTest(title=title, args=args, stage=table == STAGED):
                        self.verification.write_text(base + mixed)
                        out = self.query(*args)
                        self.assertIn('结果区歧义', out)
                        self.assertNotRegex(out, '缺正式结论|PASS|任务方法结论齐')
                        self.verification.write_text(base + mixed + TABLE.replace('PASS', '部分'))
                        self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')

    def test_mixed_purpose_cannot_prove_an_exclusive_pair_of_readings(self):
        table = TABLE.replace('## ', '### ').replace('PASS', '部分')
        base = self.finish_first()
        for args in ((), ('--ac', 'AC-1')):
            self.install(base, '\n## 受控反例与本票验收\n' + table)
            out = self.query(*args)
            self.assertIn('混合', out)
            self.assertNotIn('PASS', out)

    def test_mixed_purpose_is_not_exhaustive_even_when_all_done(self):
        complete, _ = self.finish_both()
        table = TABLE.replace('## ', '### ').replace('PASS', '部分')
        self.verification.write_text(complete + '## 本票验收及受控反例\n' + table)
        self.assertIn('混合', self.query('--ac', 'AC-1'))

    def test_first_heading_after_body_is_not_the_document_title(self):
        base, _ = self.finish_both()
        base = base.replace('# Verification\n', '')
        self.verification.write_text(base + '# 代码-3 审核原文\n' + TABLE.replace('部分', 'PASS'))
        self.assertIn('缺正式结论', self.query(code=1))

    def test_foreign_mapping_does_not_fill_a_local_method_under_a_business_caption(self):
        mapping = MAPPING.replace('## ', '### ')
        foreign = '\n## 上次审查原文（节录）\n' + mapping
        for name in ('索引文件核对', '导出示例数据', '更新文档引用', '更新 README 示例', '更新 API 引用',
                     '保存 审核原文', '导出 PDF 审核原文', '保存 Claude 审核原文'):
            self.plan.write_text(PLAN + foreign + '\n## ' + name + '\n' + mapping.replace('校对总计', ''))
            for args in ((), ('--ac', 'AC-2')):
                with self.subTest(name=name, args=args):
                    self.assertIn('空方法', self.query(*args, code=1))

    def test_plan_locations_cannot_erase_an_independent_completion_claim(self):
        first = self.finish_first()
        self.install(first, TABLE.replace('PASS', '部分'))
        plan = self.plan.read_text()
        # Only the heading can be indented in the canonical graph.
        self.plan.write_text(plan.replace('| T02 |', '  | T02 |'))
        self.assertIn('P任务格式未覆盖', self.query())
        self.plan.write_text(plan.replace('## Ticket graph', '  ## Ticket graph'))
        self.assertIn('P16 T02 pending', self.query('--ac', 'AC-2'))
        # parse_plan reads through to the next H2, while the outline may
        # lose a position at an intervening H1. Keep the validated facts.
        self.plan.write_text(plan.replace('| T02 |', '# Notes\n| T02 |'))
        for args in ((), ('--ac', 'AC-1')):
            with self.subTest(args=args):
                self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')

    def test_declared_name_uses_the_same_visible_text_as_the_evidence(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01: 受控反例 <!-- 说明 -->'))
        first = self.finish_first()
        nested = TABLE.replace('## ', '### ').replace('PASS', '部分')
        self.install(first, '\n## T01 受控反例\n' + nested)
        self.assertIn('BLOCK AC-1', self.query(code=1))

    def test_typed_claim_keeps_its_identity_under_a_task_description(self):
        entry = self.finish_first()
        for suffix in ('执行证据', '执行回执', '本轮记录'):
            for failed in (False, True):
                entry['checks'][0]['result'] = 'FAIL' if failed else 'PASS'
                self.install(entry, TABLE.replace('部分', 'PASS') if failed else TABLE.replace('PASS', '部分'))
                original = self.verification.read_text()
                marker = '```aisoft-execution'
                self.verification.write_text(original.replace(marker, '## T01 First ' + suffix + '\n' + marker))
                for args in ((), ('--ac', 'AC-1')):
                    with self.subTest(suffix=suffix, failed=failed, args=args):
                        out = self.query(*args, code=1)
                        self.assertIn('T01 V9验证缺失或失败' if failed else 'V9/9 PASS', out)
                        if not failed:
                            self.assertIn('V16 部分', out)

    def test_receipt_copy_cannot_prove_completion_or_hide_local_defects(self):
        base, block = self.finish_both()
        passing = TABLE.replace('部分', 'PASS')
        partial = passing.replace('PASS', '部分', 1)
        root = base.removesuffix(block)
        copy = '## 甲组 审查摘录\n' + block
        failed = block.replace('"result": "PASS"', '"result": "FAIL"', 1)
        for args in ((), ('--ac', 'AC-1')):
            self.verification.write_text(root + passing + copy)
            out = self.query(*args)
            self.assertIn('V14', out)
            self.assertIn('V16 T01 回执范围待核', out)
            self.assertNotIn('缺回执', out)
            for local, table, reason in ((block, partial, '部分'), (failed, passing, '验证缺失或失败'),
                                         (block, passing, '版本')):
                for first in (True, False):
                    prefix = root + (copy + '## 执行\n' if first else '')
                    doc = prefix + local + table + ('' if first else copy)
                    with self.subTest(args=args, reason=reason, first=first):
                        self.verification.write_text(doc)
                        out = self.query(*args, code=int(reason != '版本'))
                        self.assertIn('回执范围待核', out)
                        self.assertNotIn('回执歧义', out)
                        self.assertIn(reason, out)
                        line = len(prefix.splitlines()) + 3
                        if reason == '部分':
                            self.assertIn(f'V{line}/{line} PASS', out)
                        if reason == '验证缺失或失败':
                            self.assertIn(f'T01 V{line}验证缺失或失败', out)
            # Both records have local authority. Neither can win by order or content.
            self.verification.write_text(base + '## 执行\n' + block + passing)
            self.assertIn('回执歧义', self.query(*args))

    def test_unverified_record_and_result_can_only_suggest_a_conflict(self):
        base, block = self.finish_both()
        caption = '## 甲组 审核原文\n'
        result = TABLE.replace('## ', '### ').replace('PASS', '部分')
        for ac_pass in (True, False):
            claim = block if ac_pass else block.replace('"AC-1": "PASS"', '"AC-1": "FAIL"')
            self.verification.write_text(base.removesuffix(block) + caption + claim + result)
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(args=args, ac_pass=ac_pass):
                    out = self.query(*args)
                    self.assertIn('回执范围待核', out)
                    # AC-2 also has an incomplete result and always has a
                    # matching candidate. It must only appear in the whole query.
                    self.assertEqual(ac_pass, '可能冲突 P15 T01' in out)
                    self.assertEqual(not args, '可能冲突 P16 T02' in out)
                    self.assertEqual(int(ac_pass) + int(not args), out.count('可能冲突'))
                    self.assertNotRegex(out, 'PASS|BLOCK|缺正式结论|缺回执')

    def test_receipt_reviews_do_not_displace_every_blocking_location(self):
        base, block = self.finish_both()
        body = base + TABLE.replace('PASS', '部分') + ('## 甲组 审查摘录\n' + block) * 9
        self.verification.write_text(body)
        out = self.query(code=1)
        self.assertIn('BLOCK AC-1 V16 部分', out)
        self.assertIn('--ac AC-n', out)
        self.assertNotIn('详见单项', out)

    def test_mixed_section_does_not_create_a_typed_claim(self):
        base, block = self.finish_both()
        for name in ('本票验收与受控反例', '首轮审核原文及验收'):
            with self.subTest(name=name):
                self.verification.write_text(base.replace(block, '') + '## ' + name + '\n' + block
                                             + TABLE.replace('部分', 'PASS'))
                out = self.query('--ac', 'AC-1')
                self.assertIn('回执范围待核', out)
                self.assertNotIn('缺回执', out)

    def test_shared_task_prefix_cannot_swallow_a_reference(self):
        base, _ = self.finish_both()
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01: 核对'))
        table = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        for title in ('核对 · 代码-2审核原文', '核对（受控反例）', '核对 #123 历史回放'):
            self.check_quoted_results(base, 'T01 ' + title, table)

    def test_an_annotation_does_not_swallow_the_next_source_or_subject(self):
        base, _ = self.finish_both()
        table = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        for name in ('T01 First（复核） · 历史回放', '审核原文记录', '第 3 轮（节录）· 审查原文'):
            self.check_quoted_results(base, name, table)
        data = base + '## 审核原文（甲与乙）及本次结果\n' + table
        self.verification.write_text(data)
        for args in ((), ('--ac', 'AC-1')):
            self.assertIn('结果区歧义', self.query(*args))

    def test_formatting_a_declared_name_cannot_rebind_its_subsections(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01: 第 5 轮审核原文'))
        base, _ = self.finish_both()
        row = TABLE.replace('## ', '#### ').replace('PASS', '部分')
        for title in ('第5轮审核原文', '第 5 轮审核原文'):
            self.verification.write_text(base + '## T01 ' + title + '\n### 核对\n' + row)
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(title=title, args=args):
                    self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')
            self.check_quoted_results(base, 'T01 ' + title + ' · 首轮审核原文', STAGED)
        self.verification.write_text(base + '## 核对\n' + row)
        self.assertIn('自定义表待核', self.query())
        self.verification.write_text(base + '## 核对\n' + row + TABLE.replace('PASS', '部分'))
        self.assertRegex(self.query(code=1), r'BLOCK .*部分 .*PASS')

    def test_reference_annotations_cannot_change_a_sections_purpose(self):
        base, _ = self.finish_both()
        passing = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        # Neither annotations nor the requested table layout change the
        # scope of an explicit source. Check both orders with a real peer.
        for label in ('代码-2 审核原文（规范与验收）', '引用：甲及乙', '反例1', '示例：正例和边界'):
            for table in (passing, STAGED):
                with self.subTest(label=label, stage=table == STAGED):
                    self.check_quoted_results(base, label, table)

    def test_named_evidence_containers_and_method_maps(self):
        entry = self.finish_first()
        ordinary = TABLE.replace('## Acceptance criteria 结果', '### 验收结果')
        for parent in ('验证结果', '验收', '本次执行与核对', '执行证据', '执行结果'):
            for table in (ordinary, STAGED):
                self.install(entry, '\n## ' + parent + '\n' + table.replace('PASS', '部分', 1))
                for args in ((), ('--ac', 'AC-1')):
                    with self.subTest(parent=parent, args=args, stage=table == STAGED):
                        self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')
        # Keep the original business parent as a negative control. The
        # same nested layout alone does not establish a formal source.
        for table in (ordinary, STAGED):
            self.install(entry, '\n## 历史数据迁移\n' + table.replace('PASS', '部分', 1))
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(args=args, stage=table == STAGED):
                    out = self.query(*args)
                    self.assertIn('来源待核', out)
                    self.assertIn('可能与', out)
        self.install(entry)
        plan = self.plan.read_text().split('## 测试与验收映射')[0]
        nested = MAPPING.replace('## 测试', '### 测试')
        for parent in ('验证方案', '本次执行与核对'):
            self.plan.write_text(plan + '## ' + parent + '\n' + nested.replace('校对总计', ''))
            for args in ((), ('--ac', 'AC-2')):
                with self.subTest(parent=parent, args=args):
                    self.assertIn('空方法', self.query(*args, code=1))

    def test_only_local_method_tables_can_cover_a_gap(self):
        nested = MAPPING.replace('## 测试', '### 测试')
        for title in ('首轮审核原文', '受控反例', '#123 其他任务', '历史回放 #123'):
            ref = '\n## ' + title + '\n' + nested
            for args in ((), ('--ac', 'AC-2')):
                with self.subTest(title=title, args=args):
                    self.plan.write_text(PLAN + ref)
                    self.assertIn('P方法表缺失或歧义', self.query(*args))
                    self.plan.write_text(PLAN + ref + '\n## 验证方案\n' + nested.split('| AC-2')[0])
                    out = self.query(*args, code=1)
                    self.assertIn('缺方法', out)
                    self.assertNotIn('歧义', out)

    def test_bound_task_result_caption_and_peer_have_separate_scopes(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01：历史数据迁移'))
        entry = self.finish_first()
        nested = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('PASS', '部分')
        self.install(entry, '\n## 受控反例\n### T01：历史数据迁移\n' + nested.replace('### ', '#### ')
                     + '\n## T01 历史数据迁移结果\n' + nested)
        for args in ((), ('--ac', 'AC-1')):
            with self.subTest(args=args):
                self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')

    def test_unbound_staged_table_does_not_vote_against_a_formal_conflict(self):
        first = self.finish_first()
        for title in ('附录', '历史对照', '另外的 #123 资料'):
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(title=title, args=args):
                    extra = '\n## ' + title + '\n' + STAGED
                    self.install(first, extra)
                    out = self.query(*args)
                    self.assertIn('结果区歧义', out)
                    self.assertNotIn('PASS', out)
                    self.install(first, extra + TABLE.replace('PASS', '部分', 1))
                    self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')

    def test_ambiguous_tables_locate_headings_without_copying_their_text(self):
        base, _ = self.finish_both()
        plan = self.plan.read_text()
        v = base + '## 附录\n' + STAGED
        p = plan + '\n## 附录\n' + MAPPING.replace('## ', '### ')
        self.verification.write_text(v)
        self.plan.write_text(p)
        for args in ((), ('--ac', 'AC-1')):
            with self.subTest(args=args):
                out = self.query(*args)
                self.assertIn('结果区歧义 V' + str(v.splitlines().index('### T02 分阶段验收') + 1), out)
                self.assertIn('归属歧义的方法表 P' + str(p.splitlines().index('### 测试与验收映射') + 1), out)
                self.assertNotIn('附录', out)

    def test_quotation_ancestors_are_distinct_from_task_and_document_titles(self):
        base, _ = self.finish_both()
        for wrapper in ('## 引文', '## 引用：旧版', '# 首轮审核原文', '## 附录\n### 首轮审核原文'):
            level = len(wrapper.splitlines()[-1].split()[0]) + 1
            row = TABLE.replace('## ', '#' * level + ' ').replace('部分', 'PASS')
            self.verification.write_text(base + wrapper + '\n' + row)
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(wrapper=wrapper, args=args):
                    self.assertIn('缺正式结论', self.query(*args, code=1))
        self.verification.write_text(base + '# #57 · 受控反例\n' + TABLE.replace('PASS', '部分'))
        self.assertRegex(self.query(code=1), r'BLOCK .*部分 .*PASS')

    def test_foreign_quotation_does_not_make_a_requirement_duplicate(self):
        self.append(self.spec, '\n### #123 首轮审核原文\n- AC-1：旧值\n')
        self.append(self.spec, '\n### QA 团队 审核 原文\n- AC-1：旧值\n')
        self.append(self.spec, '\n### 首轮审核原文 #123\n- AC-1：旧值\n')
        for args in ((), ('--ac', 'AC-1')):
            with self.subTest(args=args):
                out = self.query(*args)
                self.assertNotIn('旧值', out)
                self.assertRegex(out, r'REVIEW .*S21.*可能重复')
        self.append(self.spec, '\n### #123 兼容性\n- AC-1：重复\n')
        self.assertIn('重复定义', self.query('--ac', 'AC-1', code=1))

    def test_done_unknown_result_section_and_exempt_verification(self):
        base, block = self.finish_both()
        self.assertIn('缺正式结论', self.query(code=1))
        local = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('部分', 'PASS')
        self.verification.write_text(base + '## T01 历史数据迁移\n' + local)
        self.assertIn('结果区歧义', self.query())
        self.assertNotIn('任务方法结论齐', self.query())
        self.verification.write_text(base + '## #123 历史数据迁移\n' + local)
        self.assertIn('缺正式结论', self.query(code=1))
        custom = TABLE.replace('Acceptance criteria 结果', '自定结论')
        for case in (custom, custom.replace('结论 | 证据', '状态 | 依据'),
                     custom.replace('## 自定', '#### 自定'), TABLE.replace('## ', '#### ')):
            with self.subTest(case=case):
                self.verification.write_text(base + case)
                self.assertIn('自定义表待核', self.query())
        self.verification.write_text(base + '## 历史示例\n' + custom.replace('## ', '#### '))
        self.assertIn('缺正式结论', self.query(code=1))
        self.omit('verification', self.verification)
        self.append(self.summary, block)
        with self.subTest(case='exempt'):
            self.assertIn('REVIEW', self.query())

    def test_missing_receipt_and_explicit_failure_across_drift(self):
        first = self.finish_first()
        self.install({})
        with self.subTest(case='missing'):
            self.assertIn('缺回执', self.query(code=1))
        first['semantic_hash'] = first['start']['identity']['semantic_hash'] = 'e' * 64
        self.install(first)
        self.assertIn('适用版本未定', self.query())
        first['ac']['AC-1'] = 'FAIL'
        self.install(first)
        self.assertIn('BLOCK', self.query('--ac', 'AC-1', code=1))

    def test_mapping_keeps_literal_groups_when_results_are_missing(self):
        self.verification.write_text(self.verification.read_text().replace(TABLE, ''))
        self.plan.write_text(PLAN + MAPPING.split('| AC-1 |')[0] + '| AC-1、AC-2 | 合并核对 |\n')
        out = self.query()
        self.assertRegex(out, r'非空方法1行 AC-后缀\n1、2\n')
        self.assertNotIn('合并核对', out)

    def test_task_titles_never_hide_coverage_or_a_done_conflict(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01：历史数据迁移')
                             .replace('T02: Second', 'T02: 示例导出'))
        original = self.plan.read_text()
        for ac, expected in [('AC-1', '缺任务'), ('AC-2、AC-3', '未知任务引用')]:
            with self.subTest(ac=ac):
                self.plan.write_text(original.replace('**AC**: AC-2', '**AC**: ' + ac))
                self.assertIn(expected, self.query(code=1))
        self.plan.write_text(original)
        claim = self.finish_first()
        self.install(claim, TABLE.replace('PASS', '部分'))
        out = self.query('--ac', 'AC-1', code=1)
        self.assertIn('T01 done', out)
        self.assertRegex(out, r'BLOCK V\d+ 部分 .*PASS')
        self.assertIn('T02 pending', self.query('--ac', 'AC-2'))

    def test_task_fields_below_subheadings_keep_their_locations(self):
        self.plan.write_text(self.plan.read_text().replace('## T01: First', '## T01: First\n### 说明'))
        self.assertIn('T01 pending P23 AC-1', self.query('--ac', 'AC-1'))

    def test_acceptance_groups_are_not_classified_by_words_in_the_name(self):
        original = self.spec.read_text()
        for title in ('反例与边界', '历史记录', '导出历史结果', '修复 #99 回归', '#99 兼容性', '保存审核原文',
                      '兼容性（历史映射）', '更新 API 引用', '更新 README 示例', '更新 examples 目录',
                      '更新 UTF-8 示例', '补充 AC-3 反例', '修订 X-21 受控反例',
                      '保存 审核原文', '保存 Claude 审核原文', '导出 PDF 审核原文', '保留 Claude 审核原文'):
            with self.subTest(title=title):
                self.spec.write_text(original.replace('- AC-2', '### ' + title + '\n- AC-2'))
                self.plan.write_text(PLAN + MAPPING)
                self.assertIn('2项 任务方法结论齐', self.query())
                self.assertIn('S16 总计正确', self.query('--ac', 'AC-2'))
                self.plan.write_text(PLAN.replace('**AC**: AC-2', '**AC**: AC-1')
                                     + MAPPING.replace('| AC-2 | 校对总计 |', ''))
                self.assertIn('S16缺任务', self.query(code=1))
                out = self.query('--ac', 'AC-2', code=1)
                self.assertIn('S16缺任务', out)
                self.assertIn('S16缺方法', out)

    def test_reference_only_requirement_is_neither_confirmed_nor_an_unknown_reference(self):
        text = self.spec.read_text().replace('- AC-2', '### 示例\n- AC-2')
        self.spec.write_text(text + '\n- AC-8：仅示例\n')
        for args in ((), ('--ac', 'AC-2')):
            with self.subTest(args=args):
                out = self.query(*args)
                self.assertIn('REVIEW', out)
                self.assertIn('S16', out)
                self.assertNotIn('总计正确', out)
                self.assertNotIn('未知任务引用', out)
        self.query('--ac', 'AC-8', code=2)
        self.plan.write_text(PLAN.replace('**AC**: AC-2', '**AC**: AC-2、AC-9') + MAPPING)
        self.assertIn('未知任务引用', self.query(code=1))
        self.assertNotIn('未知任务引用', self.query('--ac', 'AC-2'))

    def test_actual_task_titles_take_precedence_over_reference_labels(self):
        self.finish_first()
        text = self.verification.read_text()
        plan = self.plan.read_text()
        nested = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('PASS', '部分')
        for title in ('T01 反例覆盖', 'T01：导出历史记录', 'T01：修复 #99 回归', 'T01 · 历史映射',
                      'T01: 示例', 'T01: #123 升级', 'T01: 审核原文', 'T01：代码-2 审核原文',
                      'T01：反例记录', 'T01：历史对照', 'T01：#123 历史映射',
                      'T01: 受控反例', 'T01：首轮审核原文', 'T01：附录'):
            with self.subTest(title=title):
                self.plan.write_text(plan.replace('T01: First', title))
                self.verification.write_text(text.replace(TABLE, '\n## ' + title + '\n' + nested))
                self.assertIn('BLOCK AC-1', self.query(code=1))
                self.assertRegex(self.query('--ac', 'AC-1', code=1), r'BLOCK V\d+ 部分 .*PASS')
                self.assertNotIn('BLOCK', self.query('--ac', 'AC-2'))

    def test_explicit_example_sections_keep_their_scope_until_the_next_peer(self):
        claim = self.finish_first()
        example = TABLE.replace('## ', '### ').replace('PASS', '部分')
        for title in ('反例 1', '示例（外部）', '历史映射 · 仅回放', '示例：条件', 'Examples: original'):
            with self.subTest(title=title):
                self.install(claim, '\n## ' + title + '\n' + example + TABLE)
                out = self.query('--ac', 'AC-1')
                self.assertIn('PASS', out)
                self.assertNotIn('歧义', out)

    def test_real_plan_and_receipt_precede_matching_reference_like_task(self):
        title = 'T01：反例 1'
        self.plan.write_text(self.plan.read_text().replace('T01: First', title))
        entry = self.finish_first()
        row = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('PASS', '部分')
        self.install(entry, '\n## ' + title + '\n' + row)
        self.assertRegex(self.query('--ac', 'AC-1', code=1), r'BLOCK V\d+ 部分 .*PASS')

    def test_reference_ancestors_are_not_cancelled_by_a_matching_child_name(self):
        claim = self.finish_first()
        self.install(claim, '\n## 示例\n### T01: First\n' + TABLE.replace('## ', '#### '))
        self.assertIn('缺正式结论', self.query())
        self.assertNotIn('PASS', self.query('--ac', 'AC-1'))
        for title in ('#123 反例与边界', 'T01 · 历史映射', '审核原文', '示例：反例覆盖'):
            with self.subTest(title=title):
                nested = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('PASS', '部分')
                self.install(claim, TABLE + '\n## ' + title + '\n' + nested)
                self.assertIn('PASS', self.query('--ac', 'AC-1'))

    def test_unmatched_external_reference_in_task_name_is_not_proof_of_absence(self):
        self.finish_first()
        self.prepare('T02')
        self.commit('finish second')
        self.plan.write_text(self.plan.read_text().replace('pending', 'done'))
        base = self.verification.read_text().split('```')[0]
        records = {'tickets': {t: self.completion(t, base=json.loads(
            (self.repo / f'.superpowers/aisoft/57/{t}.json').read_text())['ticket_base'])
            for t in ('T01', 'T02')}}
        block = '\n```aisoft-execution\n' + json.dumps(records) + '\n```\n'
        row = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('部分', 'PASS')
        original = self.plan.read_text()
        for title in ('T01 反例覆盖', 'T01：导出历史记录', 'T01 集成 #99 后复验'):
            with self.subTest(title=title):
                self.plan.write_text(original.replace('T01: First', title))
                self.verification.write_text(base + block + '## ' + title + '\n' + row)
                self.assertIn('2项 任务方法结论齐', self.query())
        self.plan.write_text(original)
        self.assertIn('结果区歧义', self.query())
        self.assertNotIn('PASS', self.query('--ac', 'AC-1'))

    def test_requirements_under_subheadings_keep_original_locations(self):
        text = self.spec.read_text()
        grouped = text.replace('- AC-2', '### 兼容性\n- AC-2')
        for variant in (grouped, grouped.replace('- [ ] AC-1', '### 基础\n- [ ] AC-1'),
                        text.replace('- AC-2', '### 历史兼容\n#### 分组\n- AC-2')):
            with self.subTest(variant=variant):
                self.spec.write_text(variant + '\n### 示例\n#### 子例\n- AC-3：忽略\n## 其他\n- AC-4：忽略\n')
                line = variant.splitlines().index('- AC-2：总计正确') + 1
                self.assertIn('2项', self.query())
                self.assertIn(f'S{line} 总计正确', self.query('--ac', 'AC-2'))
                self.assertNotIn('AC-3', self.query())

    def test_grouped_spec_still_detects_missing_and_unknown_tasks(self):
        self.spec.write_text(self.spec.read_text().replace('- [ ] AC-1', '### 分组\n- [ ] AC-1'))
        for ac, reason in (('AC-1', '缺任务'), ('AC-2、AC-3', '未知任务引用')):
            with self.subTest(ac=ac):
                self.plan.write_text(PLAN.replace('**AC**: AC-2', '**AC**: ' + ac) + MAPPING)
                self.assertIn(reason, self.query(code=1))

    def test_graph_and_mapping_below_subheadings(self):
        self.plan.write_text(PLAN.replace('## Ticket graph', '## Ticket graph\n### 分工') + MAPPING)
        with self.subTest(area='graph'):
            self.assertIn('P16 T01 pending', self.query('--ac', 'AC-1'))
        nested = MAPPING.replace('## 测试', '### 测试')
        self.plan.write_text(PLAN + nested.replace('校对总计', ''))
        self.assertIn('空方法', self.query(code=1))

    def test_unmatched_task_captions_are_not_proof_of_a_conflict(self):
        first = self.finish_first()
        row = TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('PASS', '部分')
        for title in ('T01 历史数据迁移', 'T01：示例导出', 'T01 历史记录导出', 'T01 示例表格导出'):
            with self.subTest(title=title):
                self.install(first, '\n## ' + title + '\n' + row)
                out = self.query('--ac', 'AC-1')
                self.assertRegex(out, r'可能.*冲突')
                self.assertIn('来源', out)
                self.assertNotIn('缺正式结论', out)
        for title in ('#123 T01 历史数据迁移', 'T01 #123历史数据迁移', 'T01 历史回放', 'T01 · 历史映射', '引用示例'):
            with self.subTest(title=title):
                self.install(first, '\n## ' + title + '\n' + row)
                self.assertIn('缺正式结论', self.query('--ac', 'AC-1'))

    def test_typed_receipt_does_not_bind_a_nonstandard_result(self):
        entry = self.finish_first()
        self.install(entry, TABLE.replace('## Acceptance criteria 结果', '### 验收结果').replace('PASS', '部分'))
        fence = '```aisoft-execution'
        self.verification.write_text(self.verification.read_text().replace(fence, '## T01 历史数据迁移\n' + fence))
        out = self.query('--ac', 'AC-1')
        self.assertIn('T01 done', out)
        self.assertRegex(out, r'V\d+.*部分.*V\d+/\d+ PASS')
        self.assertNotIn('缺回执', out)

    def test_unattributed_historical_section_is_not_promoted_to_a_local_claim(self):
        wrapper = '\n## 历史数据核对\n' + TABLE.replace('## ', '### ')
        self.verification.write_text(self.verification.read_text().replace(TABLE, wrapper))
        self.assertIn('结果区歧义', self.query('--ac', 'AC-1'))

    def test_unbound_results_do_not_replace_or_invalidate_authoritative_rows(self):
        base, _ = self.finish_both()
        passing = TABLE.replace('部分', 'PASS')
        nested = passing.replace('## Acceptance criteria 结果', '### 验收结果')
        for title in ('历史结果', 'T01 历史对照', 'T01 集成 #99 后复验', '附录'):
            unknown = '## ' + title + '\n' + nested
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(title=title, args=args, local=False):
                    self.verification.write_text(base + unknown)
                    out = self.query(*args)
                    self.assertIn('结果区歧义', out)
                    self.assertNotIn('PASS', out)
                    self.assertNotIn('任务方法结论齐', out)
                for table, reason in ((passing.replace('PASS', '部分', 1), '部分'),
                                      (passing.replace('| AC-1 | PASS | 已核对 |\n', ''), '缺正式结论')):
                    with self.subTest(title=title, args=args, reason=reason):
                        self.verification.write_text(base + unknown + table)
                        out = self.query(*args, code=1)
                        self.assertIn('结果区歧义', out)
                        self.assertIn('BLOCK', out)
                        self.assertIn(reason, out)

    def test_version_drift_requires_independent_completion_evidence(self):
        base, _ = self.finish_both()
        current = self.plan.read_text().replace('T01: First', 'T01: First revised')
        self.plan.write_text(current)
        partial = TABLE.replace('部分', 'PASS').replace('PASS', '部分', 1)
        nested = partial.replace('## Acceptance criteria 结果', '### 验收结果')
        for parent, table, code in (('', partial, 1), ('引用', nested, 1), ('业务分组', nested, 1),
                                    ('业务分组', nested.replace('部分', 'PASS'), 0)):
            self.verification.write_text(base + ('## ' + parent + '\n' if parent else '') + table)
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(parent=parent, code=code, args=args):
                    out = self.query(*args, code=code)
                    self.assertIn('适用版本未定', out)
                    if parent == '业务分组':
                        self.assertIn('来源待核', out)
                        if code:
                            self.assertRegex(out, r'BLOCK .*若正式.*V9/9 PASS.*冲突.*若为引用.*缺')
                        else:
                            self.assertNotRegex(out, 'BLOCK|PASS|任务方法结论齐')
                    else:
                        self.assertIn('缺正式结论' if parent else 'V16 部分', out)
        self.verification.write_text(base + '## 业务分组\n' + nested)
        self.plan.write_text(current.replace('unittest first', 'unittest replacement'))
        for args in ((), ('--ac', 'AC-1')):
            with self.subTest(scope='changed validation', args=args):
                out = self.query(*args)
                self.assertIn('适用版本未定', out)
                self.assertIn('验证范围', out)
                self.assertIn('可能与', out)
                self.assertNotIn('若正式', out)

    def test_unbound_partial_needs_two_independent_proofs(self):
        base, _ = self.finish_both()
        candidate = '\n## 业务分组\n' + TABLE.replace('## ', '### ').replace('PASS', '部分')
        self.verification.write_text(base + candidate)
        for args in ((), ('--ac', 'AC-1')):
            out = self.query(*args, code=1)
            self.assertIn('来源', out)
            self.assertRegex(out, 'BLOCK .*若.*冲突.*若.*缺')
            self.assertNotIn('任务方法结论齐', out)
        # A second possible source could supply a valid conclusion.
        self.verification.write_text(base + candidate + candidate.replace('部分', 'PASS'))
        self.assertIn('结果区歧义', self.query('--ac', 'AC-1'))
        self.verification.write_text(base + candidate + TABLE.replace('部分', 'PASS'))
        self.assertIn('PASS', self.query('--ac', 'AC-1'))
        self.verification.write_text(base + candidate + TABLE.replace('PASS', '部分'))
        self.assertIn('BLOCK AC-1', self.query(code=1))

    def test_unknown_parent_cannot_supply_an_absent_row_in_either_reading(self):
        base, _ = self.finish_both()
        rows = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        for gap in (rows.replace('| AC-1 | PASS | 已核对 |\n', ''),
                    rows.replace('| AC-1 | PASS', '| AC-1 | ')):
            self.verification.write_text(base + '## 业务分组\n' + gap)
            for args in ((), ('--ac', 'AC-1')):
                out = self.query(*args, code=1)
                self.assertRegex(out, '来源待核')
                self.assertRegex(out, 'BLOCK .*若.*缺.*若.*缺')
            self.assertNotIn('BLOCK', self.query('--ac', 'AC-2'))
            # Another plausible table prevents the proof. A known formal
            # conflict is independently decisive in either case.
            custom = TABLE.replace('Acceptance criteria 结果', '自定义').replace('证据', '备注')
            self.append(self.verification, custom)
            self.assertIn('自定义表待核', self.query('--ac', 'AC-1'))
            self.append(self.verification, TABLE.replace('PASS', '部分'))
            self.assertRegex(self.query('--ac', 'AC-1', code=1), r'部分 .*PASS')

    def test_only_start_and_the_candidate_source_are_separate_questions(self):
        entry = self.finish_first()
        self.plan.write_text(self.plan.read_text().replace('done', 'in-progress'))
        data = '## 新的业务分组\n' + TABLE.replace('## ', '### ').replace('PASS', '部分')
        self.install({'start': entry['start']}, data)
        for args in ((), ('--ac', 'AC-1')):
            out = self.query(*args)
            self.assertIn('来源', out)
            self.assertIn('仅start', out)
            self.assertIn('PENDING', out)
            self.assertNotIn('缺正式结论', out)

    def test_task_name_and_source_interpretations_can_overlap(self):
        self.plan.write_text(self.plan.read_text().replace('T01: First', 'T01: 示例'))
        base, _ = self.finish_both()
        row = TABLE.replace('## ', '### ').replace('部分', 'PASS')
        for name in ('T01 示例结果', 'T01 示例 结果'):
            self.verification.write_text(base + '## ' + name + '\n' + row)
            self.assertIn('结果区歧义', self.query())
            self.assertNotIn('PASS', self.query('--ac', 'AC-1'))

    def test_two_formal_results_remain_ambiguous_even_alongside_an_example(self):
        entry = self.finish_first()
        quote = '\n## 复审 · 审核原文\n' + TABLE.replace('## ', '### ')
        for args in ((), ('--ac', 'AC-1')):
            self.install(entry, TABLE.replace('PASS', '部分') + quote + TABLE)
            out = self.query(*args)
            self.assertIn('结果区歧义', out)
            self.assertNotIn('BLOCK', out)
            self.assertNotIn('PASS', out)

    def test_review_scope_includes_staged_and_deeply_nested_material_only_until_a_peer(self):
        base, _ = self.finish_both()
        nested = '\n## 执行结果\n' + TABLE.replace('## ', '### ').replace('PASS', '部分')
        for ref in ('## 代码-2 审核原文\n' + STAGED,
                    '## 反例记录\n### T01: First\n' + TABLE.replace('## ', '#### '),
                    '## 交叉审查\n### 作者 · 审查原文\n' + TABLE.replace('## ', '#### ')):
            for args in ((), ('--ac', 'AC-1')):
                with self.subTest(args=args, case=ref[:26]):
                    self.verification.write_text(base + ref)
                    self.assertIn('缺正式结论', self.query(*args, code=1))
                    self.verification.write_text(base + ref + nested)
                    self.assertRegex(self.query(*args, code=1), r'BLOCK .*部分 .*PASS')
                    self.verification.write_text(base + ref + '\n## 交叉审查\n' + STAGED)
                    self.assertNotIn('歧义', self.query(*args))

    def test_task_locations_follow_the_authoritative_plan_even_in_named_groups(self):
        self.plan.write_text(PLAN.replace('## T01: First', '## T01: First\n### 示例') + MAPPING)
        self.assertIn('P15 T01 pending P23', self.query('--ac', 'AC-1'))

    def test_excluded_foreign_receipt_cannot_hide_a_missing_local_receipt(self):
        entry = self.finish_first()
        entry['start']['identity']['issue'] = 99
        self.install(entry)
        fence = '```aisoft-execution'
        self.verification.write_text(self.verification.read_text().replace(fence, '## 历史回放\n' + fence))
        self.assertIn('缺回执', self.query('--ac', 'AC-1', code=1))

    def test_example_mappings_do_not_replace_plan_methods(self):
        self.append(self.plan, '\n## 历史示例\n' + MAPPING.replace('## ', '### '))
        self.assertIn('方法P40', self.query('--ac', 'AC-1'))

    def test_mapping_scope_keeps_empty_and_missing_methods_visible(self):
        nested = MAPPING.replace('## 测试', '### 测试')
        empty = MAPPING.replace('校对总计', '')
        missing = MAPPING.split('| AC-2')[0]
        for heading, ambiguous in (('#123 历史映射', False), ('#123历史回放', False),
                                   ('代码-3 审核原文', False), ('附录', True)):
            extra = '\n## ' + heading + '\n' + nested
            for args in ((), ('--ac', 'AC-2')):
                for local, error in ((empty, '空方法'), (missing, '缺方法')):
                    with self.subTest(heading=heading, args=args, error=error):
                        self.plan.write_text(PLAN + local + extra)
                        out = self.query(*args, code=1)
                        self.assertIn(error, out)
                        self.assertEqual('歧义' in out, ambiguous)
                        self.assertNotIn('BLOCK', self.query('--ac', 'AC-1'))
            with self.subTest(heading=heading, only_reference=True):
                self.plan.write_text(PLAN + extra)
                out = self.query('--ac', 'AC-2')
                self.assertIn('REVIEW', out)
                self.assertNotIn('方法P', out)
        self.plan.write_text(PLAN + empty + MAPPING)
        self.assertIn('歧义', self.query('--ac', 'AC-2'))

    def test_numbered_reference_and_local_group_are_distinct_in_formal_criteria(self):
        self.append(self.spec, '\n### #123 历史回放\n- AC-1：旧值\n#### 子节\n- AC-2：旧值\n')
        self.assertIn('2项 任务方法结论齐', self.query())
        self.assertIn('S15 总计正确', self.query('--ac', 'AC-2'))
        self.append(self.spec, '\n### #123 兼容性\n- AC-1：本票重复项\n')
        self.assertIn('重复定义', self.query('--ac', 'AC-1', code=1))

    def test_excluded_receipt_is_ambiguous_not_missing_or_proof(self):
        self.finish_first()
        original = self.verification.read_text()
        label = '```aisoft-execution'
        self.verification.write_text(original.replace(label, '### T01 历史兼容复核\n' + label))
        out = self.query('--ac', 'AC-1')
        self.assertRegex(out, r'REVIEW V\d+.*回执')
        self.assertNotIn('缺回执', out)
        # An excluded example cannot suppress a real, independently located conflict.
        extra = '\n## 历史示例\n```aisoft-execution\n{"tickets":{}}\n```\n'
        self.verification.write_text(original.replace('| PASS |', '| 部分 |') + extra)
        self.assertIn('BLOCK', self.query('--ac', 'AC-1', code=1))
        # No active T01 receipt. An old example alongside an unambiguous
        # current record must not turn a current omission into a warning.
        current = '```aisoft-execution\n{"tickets":{}}\n```\n'
        self.verification.write_text(original.split(label)[0] + current + TABLE
                                     + '\n## 历史回放\n' + label + original.split(label)[1].split(TABLE)[0])
        self.assertIn('缺回执', self.query(code=1))

    def test_literal_comment_markers_do_not_swallow_later_evidence(self):
        claim = self.finish_first()
        self.install(claim, TABLE.replace('PASS', '部分'))
        original = self.verification.read_text()
        for marker in ('`<!--`', '``包含 ` <!-- 符号``', '`<!--` <!-- 注释 -->'):
            with self.subTest(marker=marker):
                self.verification.write_text(original.replace('# Verification', '# Verification\n示意 ' + marker))
                self.assertRegex(self.query('--ac', 'AC-1', code=1), r'BLOCK V\d+ 部分 .*PASS')
