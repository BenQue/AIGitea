"""Real-Git execution adapter fixtures; all writes stay in a temporary checkout."""
import unittest

from aisoft_loop.ticket_execution import parse_plan


class PlanTests(unittest.TestCase):
    def test_rejects_no_ticket_graph(self):
        from aisoft_loop.contract import ContractError
        with self.assertRaises(ContractError):
            parse_plan('# No executable plan')


if __name__ == '__main__':
    unittest.main()

import json
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch
from aisoft_loop.contract import ContractError, resolve_documents
from aisoft_loop.ticket_execution import (prepare_ticket, digest, records, ROOT, START, END)
from aisoft_worktree_owner import claim

PLAN = '''---
issue: 57
branch: change/57-ticket-adapter
created: 2026-10-23
updated: 2026-10-23
---

# Plan
Global constraint: preserve unrelated user files; stop on scope change.

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | first slice | - | pending |
| T02 | second slice | T01 | pending |

## T01: First

- **blocked_by**: none
- **scope**: src.txt
- **AC**: AC-1
- **validation**: `python3 -m unittest first`
- **Expected**: first passes
- **constraints**: no network writes

## T02: Second

- **blocked_by**: T01
- **scope**: src.txt
- **AC**: AC-2
- **validation**: `python3 -m unittest second`
- **Expected**: second passes
- **constraints**: preserve first
'''


class GitFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name).resolve()
        self.run_git('init', '-b', 'change/57-ticket-adapter')
        self.run_git('config', 'user.name', 'Fixture')
        self.run_git('config', 'user.email', 'fixture@example.invalid')
        self.directory = self.repo / 'docs/changes/57-ticket-adapter'
        self.directory.mkdir(parents=True)
        self.summary = self.directory / 'summary-ticket-adapter-261023.md'
        self.plan = self.directory / 'plan-ticket-adapter-261023.md'
        self.verification = self.directory / 'verification-ticket-adapter-261023.md'
        self.summary.write_text('''---
issue: 57
gitea_url: http://fixture.invalid/admin/fixture/issues/57
branch: change/57-ticket-adapter
created: 2026-10-23
status: approved
change_type: feature
requested_complexity: complex
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
reason: fixture new feature
override_reason: ""
risk_flags: []
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-ticket-adapter-261023.md
  spec: spec-ticket-adapter-261023.md
  plan: plan-ticket-adapter-261023.md
  verification: verification-ticket-adapter-261023.md
---
''')
        (self.directory / 'spec-ticket-adapter-261023.md').write_text('---\nissue: 57\nbranch: change/57-ticket-adapter\ncreated: 2026-10-23\ngit_scope:\n  - src.txt\n  - docs/changes/57-ticket-adapter/summary-ticket-adapter-261023.md\n  - docs/changes/57-ticket-adapter/spec-ticket-adapter-261023.md\n  - docs/changes/57-ticket-adapter/plan-ticket-adapter-261023.md\n  - docs/changes/57-ticket-adapter/verification-ticket-adapter-261023.md\n---\n')
        self.plan.write_text(PLAN)
        self.verification.write_text('---\nissue: 57\nbranch: change/57-ticket-adapter\ncreated: 2026-10-23\n---\n# Verification\n')
        (self.repo / '.gitignore').write_text('.superpowers/\n*.ignored\n')
        (self.repo / 'src.txt').write_text('baseline\n')
        self.run_git('add', '.')
        self.run_git('commit', '-m', 'baseline')
        self.base = self.run_git('rev-parse', 'HEAD').strip()
        claim(self.repo / '.git', branch='change/57-ticket-adapter', session='fixture-owner', worktree=self.repo)
        self.env = patch.dict(os.environ, {'AISOFT_SESSION_ID': 'fixture-owner', 'HOME': str(self.repo / 'home')})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.issue = {'number': 57, 'state': 'open', 'labels': [{'name': 'approved'}],
                      'html_url': 'http://fixture.invalid/admin/fixture/issues/57',
                      'body': '## Acceptance criteria\n- AC-1: works\n'}

    def run_git(self, *args):
        return subprocess.run(['git', '-C', str(self.repo), *args], check=True, text=True, capture_output=True).stdout

    def prepare(self, tid='T01', **kw):
        return prepare_ticket(self.repo, 57, tid, kw.pop('provider', 'codex'), issue=self.issue, **kw)

    def commit(self, text='implemented'):
        (self.repo / 'src.txt').write_text(text)
        self.run_git('add', 'src.txt')
        self.run_git('commit', '-m', text)
        return self.run_git('rev-parse', 'HEAD').strip()

    def completion(self, tid='T01', base=None, head=None):
        parsed = parse_plan(self.plan.read_text())
        task = parsed['tickets'][tid]
        return {'base': base or self.base, 'head': head or self.run_git('rev-parse', 'HEAD').strip(),
                'start': json.loads((self.repo/'.superpowers/aisoft/57'/f'{tid}.json').read_text()),
                'semantic_hash': parsed['semantic_hash'], 'validation_sha256': digest(task['validation']),
                'ac': {ac: 'PASS' for ac in task['ac']},
                'checks': [{'command': c, 'result': 'PASS', 'evidence': 'fixture observed exit 0'} for c in task['commands']]}

    def evidence(self, entry):
        self.verification.write_text('---\nissue: 57\nbranch: change/57-ticket-adapter\ncreated: 2026-10-23\n---\n# Verification\n```aisoft-execution\n' + json.dumps({'change_base': self.base, 'tickets': {'T01': entry}}) + '\n```\n')


class ParserTests(unittest.TestCase):
    def test_preserves_contract_and_ignores_only_bounded_audit_changes(self):
        p = parse_plan(PLAN)
        updated = PLAN.replace('updated: 2026-10-23', 'updated: 2026-10-24').replace('| - | pending |', '| - | done |')
        updated += '\n## 执行证据\n' + START + '\n```aisoft-execution\n{"tickets": {}}\n```\n' + END + '\n'
        # The intentionally added blank lines remain semantic; use the same envelope.
        original = PLAN + '\n## 执行证据\n\n'
        self.assertEqual(parse_plan(original)['semantic_hash'], parse_plan(updated)['semantic_hash'])
        self.assertNotEqual(p['raw_hash'], parse_plan(updated)['raw_hash'])
        for old, new in [('AC-1', 'AC-99'), ('first passes', 'different expected'), ('no network writes', 'network allowed')]:
            self.assertNotEqual(p['semantic_hash'], parse_plan(PLAN.replace(old, new))['semantic_hash'])

    def test_rejects_bad_graphs_and_fenced_body_substitutions(self):
        cases = [PLAN.replace('T02', 'T01'), PLAN.replace('| T01 | pending |', '| T99 | pending |'),
                 PLAN.replace('## T01:', '## T010:'), PLAN.replace('## T01:', '```md\n## T01:').replace('## T02:', '```\n## T02:'),
                 PLAN.replace('| - | pending |', '| T02 | pending |').replace('**blocked_by**: none', '**blocked_by**: T02'),
                 PLAN.replace('**Expected**:', '**Whatever**:')]
        for case in cases:
            with self.subTest(case=case[:90]), self.assertRaises(ContractError):
                parse_plan(case)

    def test_evidence_markers_cannot_hide_contract(self):
        for value in [START+PLAN+END, PLAN+START, PLAN+END+START, PLAN+START+START+END+END]:
            with self.assertRaises(ContractError):
                parse_plan(value)


class ExecutionTests(GitFixture):
    def test_retired_review_rules_are_visible_without_rewriting_approved_cards(self):
        from aisoft_loop.route_policy import resolve_issue_route
        template = self.summary.read_text().replace('risk_flags: []', 'risk_flags:\n  - authorization')
        skills = 'grill-me, to-spec, to-tickets, implement, issue-session-flow'
        for platform, review in ((False, 'human-merge'), (True, 'cross-provider+security'),
                                 (True, 'cross-provider')):
            with self.subTest(platform=platform, review=review):
                stored_skills = skills if platform else skills + ', code-review'
                text = template.replace('fixture/issues', 'aisoft-platform/issues') if platform else template
                card = (f"route_provider: codex\nroute:\n  process: complex-production\n  tier: frontier\n"
                        f"  effort: high\n  skills: {stored_skills}\n  method: spec-plan\n"
                        f"  verify: full+reverse-proof\n  review: {review}\n  confirm: 2\n"
                        "override_reason: 'effort fixed by owner'")
                text = text.replace('override_reason: ""', card)
                self.summary.write_text(text)
                result = resolve_issue_route(self.repo, 57, 'codex')
                field = 'review' if platform else 'skills'
                self.assertEqual(result['differences'][field], {
                    'stored': review if platform else stored_skills,
                    'resolved': 'human-merge' if platform else skills})
                self.assertEqual(result['route']['skills'], skills)
                self.assertEqual(result['route']['review'], 'human-merge')
                self.assertEqual(result['route']['effort'], 'high')
                self.assertEqual(result['policy_route']['effort'], 'max')
                self.assertEqual(self.summary.read_text(), text)
                for bad in (text.replace('full+reverse-proof', 'full'),
                            text.replace('implement, issue-session-flow', 'executing-plans, issue-session-flow'),
                            text.replace('issue-session-flow', 'issue-session-flow, unknown')):
                    self.summary.write_text(bad)
                    with self.assertRaises(ContractError):
                        resolve_issue_route(self.repo, 57, 'codex')

    def test_upstream_task_start_to_brief_preserves_all_contract_text(self):
        receipt = self.prepare(provider='claude')
        self.assertEqual(receipt['ticket_base'], self.base)
        before = self.plan.read_bytes()
        script = ROOT / 'codex/vendor/superpowers/v7.0.0/skills/executing-plans/scripts/task-start'
        out = subprocess.run(['bash', str(script), str(self.repo / receipt['derived_plan']), '1'],
                             cwd=self.repo, env=dict(os.environ), capture_output=True, text=True, check=True).stdout
        brief = Path(next(l[7:] for l in out.splitlines() if l.startswith('brief: '))).read_text()
        for text in ['Task 1: T01', 'Global constraint:', 'AC-1', 'first passes', 'no network writes', 'python3 -m unittest first']:
            self.assertIn(text, brief)
        self.assertNotIn('Task 2:', brief)
        self.assertEqual(before, self.plan.read_bytes())
        self.assertEqual(self.run_git('status', '--porcelain'), '')

    def test_frontier_and_commit_validation_required(self):
        with self.assertRaises(ContractError):
            self.prepare('T02')
        self.prepare()
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        with self.assertRaises(ContractError):
            self.prepare('T02')
        self.commit()
        entry = self.completion()
        self.evidence(entry)
        self.assertEqual(self.prepare('T02')['ticket_base'], entry['head'])
        self.assertEqual(self.prepare(resume=True)['status'], 'done-evidence-verified')
        for result in ['FAIL', 'NOT RUN']:
            entry['checks'][0]['result'] = result
            self.evidence(entry)
            with self.assertRaises(ContractError):
                self.prepare(resume=True)

    def test_resume_rejects_identity_semantics_missing_base_and_fake_complete(self):
        r = self.prepare()
        receipt = self.repo / r['receipt']
        original = receipt.read_text()
        for key, value in [('ticket_base', '0'*40), ('ticket', 'T02')]:
            changed = json.loads(original); changed[key] = value
            receipt.write_text(json.dumps(changed))
            with self.assertRaises(ContractError):
                self.prepare(resume=True)
        receipt.write_text(original)
        self.plan.write_text(PLAN.replace('first passes', 'changed acceptance'))
        with self.assertRaises(ContractError):
            self.prepare(resume=True)
        self.plan.write_text(PLAN)
        with patch.dict(os.environ, {'AISOFT_SESSION_ID': 'someone-else'}), self.assertRaises(ContractError):
            self.prepare(resume=True)
        self.assertEqual(self.prepare(resume=True)['ticket_base'], self.base)

    def test_cache_and_scratch_foreign_symlink_isolation(self):
        r = self.prepare()
        scratch = self.repo / r['scratch']
        (scratch / 'plan-path').write_text('foreign-plan.md')
        with self.assertRaises(ContractError):
            self.prepare(resume=True)
        (scratch / 'plan-path').write_text(r['derived_plan']+'\n')
        (scratch / 'task-1-brief.md').symlink_to(self.repo / 'src.txt')
        with self.assertRaises(ContractError):
            self.prepare(resume=True)
        self.assertEqual((self.repo/'src.txt').read_text(), 'baseline\n')

    def test_existing_user_dirt_is_recorded_and_preserved(self):
        (self.repo/'notes.txt').write_text('user notes')
        r = self.prepare()
        self.assertIn('notes.txt', r['initial_state']['untracked'])
        self.assertEqual((self.repo/'notes.txt').read_text(), 'user notes')
        self.assertEqual(self.run_git('diff', '--cached'), '')

    def test_small_rejected_and_development_uses_spec_without_plan(self):
        """#436/#444: a D3 contract approved before #444 without a plan keeps the synthetic T01 on the spec AC."""
        spec = self.directory / 'spec-ticket-adapter-261023.md'
        with patch('aisoft_loop.ticket_execution.repository_context', return_value=('development', False)):
            self.summary.write_text(self.summary.read_text().replace('  - plan\n', '').replace('  plan: plan-ticket-adapter-261023.md\n', ''))
            self.plan.unlink()
            spec.write_text(spec.read_text() + '\n## Acceptance criteria\n\n- [ ] AC-1: spec works\n')
            r = self.prepare()
            self.assertEqual(r['identity']['plan_path'], 'spec:docs/changes/57-ticket-adapter/spec-ticket-adapter-261023.md')
            derived = (self.repo/r['derived_plan']).read_text()
            self.assertIn('AC-1: spec works', derived)
            self.assertNotIn('AC-1: works', derived)
        with patch('aisoft_loop.ticket_execution.resolve_issue_route', return_value={'route': {'process': 'small'}}), self.assertRaises(ContractError):
            self.prepare()

    def test_pre_444_compat_reads_only_the_approved_summary_fields(self):
        """#444 R2 (owner chose option 1): status and required_docs decide; no date cutoff."""
        from aisoft_loop.route_policy import approved_without_plan
        old = {'status': 'approved', 'required_docs': ['summary', 'spec'], 'created': '2027-01-01'}
        # #486 extends the same judgement to the production small, D6.
        for row in ('D3', 'D6'):
            with self.subTest(row=row):
                self.assertTrue(approved_without_plan(old, {'row': row}))
            for change in ({'status': 'analyzed'}, {'required_docs': ['summary', 'spec', 'plan']},
                           {'status': 'pr-open', 'required_docs': ['summary', 'spec', 'plan']}):
                with self.subTest(row=row, change=change):
                    self.assertFalse(approved_without_plan({**old, **change}, {'row': row}))
        # A status that follows an open PR was approved before it; D3 keeps its #444 reading.
        for status in ('pr-open', 'completed', 'deployed'):
            with self.subTest(status=status):
                self.assertTrue(approved_without_plan({**old, 'status': status}, {'row': 'D6'}))
                self.assertFalse(approved_without_plan({**old, 'status': status}, {'row': 'D3'}))
        for row in ('D1', 'D2', 'D4', 'D5'):
            with self.subTest(row=row):
                self.assertFalse(approved_without_plan(old, {'row': row}))

    def test_d3_contract_declaring_a_plan_never_falls_back_to_t01(self):
        """#444: only a summary that never declared the plan keeps the synthetic T01."""
        with patch('aisoft_loop.ticket_execution.repository_context', return_value=('development', False)):
            self.summary.write_text(self.summary.read_text().replace('  plan: plan-ticket-adapter-261023.md\n', ''))
            self.plan.unlink()
            with self.assertRaisesRegex(ContractError, 'missing required roles: plan'):
                self.prepare()

    def test_development_with_a_plan_executes_its_tickets(self):
        """#436 D2: a high-risk development complex carries a plan, and the plan wins."""
        with patch('aisoft_loop.ticket_execution.repository_context', return_value=('development', False)):
            r = self.prepare()
        self.assertEqual(r['identity']['plan_path'], 'docs/changes/57-ticket-adapter/plan-ticket-adapter-261023.md')

    def test_high_risk_development_without_a_plan_is_not_synthesized(self):
        """#436 D2 on the execution entry: a high-risk development complex owes its plan."""
        with patch('aisoft_loop.ticket_execution.repository_context', return_value=('development', False)):
            self.summary.write_text(self.summary.read_text()
                                    .replace('risk_flags: []', 'risk_flags:\n  - deployment')
                                    .replace('  - plan\n', '').replace('  plan: plan-ticket-adapter-261023.md\n', ''))
            self.plan.unlink()
            with self.assertRaisesRegex(ContractError, 'requires a mapped plan .文档义务 D2'):
                self.prepare()

    def test_development_without_spec_ac_is_rejected(self):
        with patch('aisoft_loop.ticket_execution.repository_context', return_value=('development', False)):
            self.summary.write_text(self.summary.read_text().replace('  - plan\n', '').replace('  plan: plan-ticket-adapter-261023.md\n', ''))
            self.plan.unlink()
            with self.assertRaisesRegex(ContractError, 'spec acceptance criteria'):
                self.prepare()


class CompletionBindingTests(GitFixture):
    def test_prior_ticket_range_cannot_complete_current_ticket(self):
        old_base = self.base
        prior_head = self.commit('prior ticket')
        self.prepare()
        entry = self.completion(base=old_base, head=prior_head)
        self.evidence(entry)
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        with self.assertRaisesRegex(ContractError, 'BASE is not this ticket start'):
            self.prepare('T02')
        entry['base'] = prior_head
        self.evidence(entry)
        with self.assertRaisesRegex(ContractError, 'invalid completion commit range'):
            self.prepare('T02')

    def test_missing_or_wrong_start_receipt_never_unlocks_frontier(self):
        self.prepare()
        self.commit()
        original = self.completion()
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        for key in ['start', 'checks']:
            entry = dict(original); entry.pop(key)
            self.evidence(entry)
            with self.assertRaises(ContractError):
                self.prepare('T02')
        original['start']['identity']['owner'] = 'another-owner'
        self.evidence(original)
        with self.assertRaises(ContractError):
            self.prepare('T02')

    def test_canonical_markers_allow_plain_audit_updates(self):
        canonical = PLAN + '\n## 执行证据\n\n' + START + '\nNOT RUN; see verification\n' + END + '\n'
        self.plan.write_text(canonical)
        self.prepare()
        self.plan.write_text(canonical.replace('NOT RUN;', 'PASS;'))
        self.assertEqual(self.prepare(resume=True)['ticket_base'], self.base)
        wrapped = PLAN.replace('Global constraint:', START+'\nGlobal constraint:').replace('## Ticket graph', END+'\n## Ticket graph')
        with self.assertRaises(ContractError):
            parse_plan(wrapped)

class HandoffTests(GitFixture):
    def test_claimed_successor_keeps_prior_owner_evidence_but_cannot_resume_old_ticket(self):
        self.prepare()
        self.commit()
        self.evidence(self.completion())
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        claim(self.repo / '.git', branch='change/57-ticket-adapter', session='successor', worktree=self.repo, takeover=True)
        with patch.dict(os.environ, {'AISOFT_SESSION_ID': 'successor'}):
            next_ticket = self.prepare('T02')
            self.assertEqual(next_ticket['identity']['owner'], 'successor')
            with self.assertRaises(ContractError):
                self.prepare(resume=True)
        self.assertEqual(records(self.verification.read_text())['tickets']['T01']['start']['identity']['owner'], 'fixture-owner')


class ScopeAmendmentTests(GitFixture):
    def test_nine_versions_preserve_order_and_require_every_direct_proof(self):
        from aisoft_loop.ticket_execution import scope_matches
        versions = [[f"src/{i}" for i in range(n)] for n in (298, 330, 334, 335, 336, 341, 357, 358, 371)]
        records = [dict(from_scope=a, to_scope=b, authorization=f"fixture-{i}")
                   for i, b in enumerate(versions) for a in versions[:i]]
        self.assertEqual(len(records), 36)
        self.assertEqual(sum(len(b) - len(a) for a, b in zip(versions, versions[1:])), 73)

        def matches(old, amendments):
            return scope_matches({"scope": versions[-1], "evidence": {"scope_amendments": amendments}},
                                 {"scope": old})

        for v in versions:
            self.assertTrue(matches(v, records))
        for index in (0, 15, 28, 35):
            self.assertFalse(matches(versions[0], records[:index] + records[index+1:]))
            self.assertFalse(matches(versions[0], records[:index] + [dict(records[index], authorization=" ")]
                                     + records[index+1:]))
        for bad in (versions[0][::-1], versions[0] * 2, [], ["../x"]):
            self.assertFalse(matches(bad, [dict(records[28], from_scope=bad)]))

    def test_history_capacity_checked_on_start_and_resume(self):
        spec = self.directory / "spec-ticket-adapter-261023.md"
        prefix = spec.read_text().split("\n---\n")[0] + "\ngit_history_paths:\n"
        block = prefix + "".join(f"  - previous/{i}\n" for i in range(512))
        for resume in (False, True):
            spec.write_text(block + "  - extra\n---\n")
            with self.assertRaises(ContractError):
                self.prepare(resume=resume)
            spec.write_text(block + "---\n")
            self.assertEqual(self.prepare(resume=resume)["ticket_base"], self.base)

    def test_expansion_requires_explicit_exact_audit_and_preserves_start(self):
        receipt = self.prepare()
        cache = self.repo / receipt['receipt']
        original = cache.read_bytes()
        spec = self.directory / 'spec-ticket-adapter-261023.md'
        spec.write_text(spec.read_text().replace('  - src.txt\n', '  - src.txt\n  - added.txt\n'))
        with self.assertRaises(ContractError):
            self.prepare(resume=True)
        old_scope = json.loads(original)['scope']
        new_scope = old_scope[:1] + ['added.txt'] + old_scope[1:]
        amendment = {'from_scope': old_scope, 'to_scope': new_scope,
                     'authorization': 'fixture user explicitly approved added.txt only'}
        def evidence(value):
            self.verification.write_text('---\nissue: 57\nbranch: change/57-ticket-adapter\ncreated: 2026-10-23\n---\n# Verification\n```aisoft-execution\n'+json.dumps({'tickets': {}, 'scope_amendments': [value]})+'\n```\n')
        evidence(amendment)
        self.assertEqual(self.prepare(resume=True)['ticket_base'], self.base)
        self.assertEqual(cache.read_bytes(), original)
        for invalid in [dict(amendment, authorization=''), dict(amendment, to_scope=old_scope),
                        dict(amendment, from_scope=['wrong.txt'])]:
            evidence(invalid)
            with self.assertRaises(ContractError):
                self.prepare(resume=True)
        spec.write_text(spec.read_text().replace('  - src.txt\n', ''))
        evidence(dict(amendment, to_scope=new_scope[1:]))
        with self.assertRaises(ContractError):
            self.prepare(resume=True)

STRUCTURE = '(exactly one canonical AC field|incomplete field header|non-canonical field header|field label names AC|AC label outside the AC field).*ticket line'


class AcceptanceRangeTests(unittest.TestCase):
    def test_acceptance_range_keeps_middle_criteria_and_rejects_bad_ranges(self):
        for dash in ('-', '–', '—'):
            plan = PLAN.replace('**AC**: AC-1', '**AC**: AC-5'+dash+'AC-8')
            self.assertEqual(parse_plan(plan)['tickets']['T01']['ac'], ['AC-5','AC-6','AC-7','AC-8'])
        for value in ('AC-8–AC-5', 'AC-1–AC-999999999999'):
            with self.assertRaises(ContractError):
                parse_plan(PLAN.replace('**AC**: AC-1', '**AC**: '+value))

    def ac(self, value):
        return parse_plan(PLAN.replace('**AC**: AC-1', '**AC**: '+value))['tickets']['T01']['ac']

    def refused(self, values, pattern='AC-a–AC-b'):
        for value in values:
            with self.subTest(value=value), self.assertRaisesRegex(ContractError, pattern):
                self.ac(value)

    def test_issue_454_silent_forms_fail_loudly(self):
        # #454: each of these used to parse as a subset, silently.
        self.refused(('AC-1 至 AC-8', 'AC-1至AC-8', 'AC-1 到 AC-8', 'AC-1到AC-8、AC-9', 'AC-1 ~ AC-8',
                      'AC-1～AC-8', 'AC-1〜AC-8', 'AC-1..AC-8', 'AC-1…AC-8', 'AC-1 to AC-8',
                      'AC-1 through AC-8', 'AC-1−AC-8', 'AC-1 ‒ AC-8', 'AC-1―AC-8', 'AC-1–AC-3–AC-5',
                      'AC-1–8', 'AC-1-8', 'AC-1 至 8', 'AC-1, 2', 'AC-1、2、3',
                      'ac-1', 'Ac-1、AC-2', 'AC1', 'AC- 1', 'AC-1、ac-2', 'AC1–AC8', 'AC-１', 'AC‑1', 'AC-01'))

    def test_review_counterexamples_fail_loudly(self):
        # Codex R1 and R2 (gpt-6.2-astra xhigh) counterexamples against the blacklist parser.
        self.refused(('AC-1....8', 'AC-1  –  8', 'AC-1–\n 8', '1 至 AC-8', 'AC-1、AC-  8', 'AC-1、AC-\n8',
                      '`AC-1` 至 `AC-8`', '**AC-1** ~ **AC-8**', 'AC-1 ．． AC-8', 'AC-1 → AC-8',
                      '「AC-1」至「AC-8」', 'AC-1（起点）至8', 'AC-1 toAC-8', 'AC-1、AC_8', '①AC-1、ac-1–8',
                      'AC-1、ＡＣ-8', 'AC-1、AC 8', 'AC-1 TO AC-8', 'AC-1 一直到 AC-8'))

    def test_identifiers_or_digits_in_prose_and_notes_fail_loudly(self):
        self.refused(('AC-1和AC-2', 'AC-5，以及AC-7的发布部分', '覆盖AC-3–AC-4的部分', 'AC-1；配合 AC-6/AC-7。',
                      'AC-1（2 个样例）、AC-3', 'AC-1 至少验证一项，另验 AC-2', 'AC-1. Also check AC-2.',
                      'AC-1；2FA 另验', 'AC-1；见 ① 项', 'AC-1²', 'AC-1、AC-2（T02 部分）'))

    def test_r3_counterexamples_fail_loudly(self):
        # Codex R3: decimal-only \d missed other Unicode digits; ranges and huge numbers lacked an offset.
        self.refused(('AC-1、AC-❽', 'AC-1 至 AC-፰', 'AC-1（第❽项）', 'AC-1、AC-1234567'))
        self.refused(('AC-8–AC-1', 'AC-1–AC-1002'), 'offset 0 .*AC-a–AC-b')
        self.refused(('AC-' + '1' * 4301,))

    def test_ac_field_structure_fails_loudly(self):
        # Codex R3/R4: a second, spaced or misspelled AC header, or a continuation line,
        # must not let the generic field reader cut criteria off silently.
        for extra in ('\n- **AC**: AC-2–AC-8', '\n- **AC** ：AC-2–AC-8', '\n- **ac**：AC-2', '\n* **AC**: AC-2',
                      '\n- **验收 AC**：AC-2', '\n- **ＡＣ**：AC-2', '\n- **AC（*.py）**：AC-40–AC-45',
                      '\n- **ıAC**：AC-2', '\n- __AC__：AC-2–AC-8', '\n1. **AC**：AC-2–AC-8', '\nAC: AC-2',
                      '\n- **AC**\uff1aAC-2', '\n- **AC-007**：AC-2–AC-8', '\n- **AC - 2**：AC-2–AC-8',
                      '\n- **AC–2**：AC-2–AC-8', '\n- **AC-1234567**：AC-2–AC-8'):
            with self.subTest(extra=extra), self.assertRaisesRegex(ContractError, STRUCTURE):
                parse_plan(PLAN.replace('**AC**: AC-1', '**AC**: AC-1' + extra))
        with self.assertRaisesRegex(ContractError, 'continuation at ticket line'):
            self.ac('AC-1、\n  AC-2')
        for extra in ('\n- **AC** AC-2–AC-8', '\n- **AC-2–AC-8**'):
            with self.subTest(extra=extra), self.assertRaisesRegex(ContractError, STRUCTURE + '|continuation'):
                parse_plan(PLAN.replace('**AC**: AC-1', '**AC**: AC-1' + extra))
        with self.assertRaisesRegex(ContractError, 'continuation at ticket line 6'):
            parse_plan(PLAN.replace('**AC**: AC-1', '**AC**: AC-1\n~~~\nAC-2–AC-8\n~~~'))
        self.assertEqual(parse_plan(PLAN.replace('- **AC**: AC-1', '- **AC**：AC-1\n- **备注**：请对照 AC-8，spec AC-7', 1))['tickets']['T01']['ac'], ['AC-1'])
        # Codex R7: range labels before or after the header, blank labels, code spans in labels.
        for before, after in (('- **AC-2–AC-8**\n', ''), ('', '\n- **AC-2–AC-8**：x'), ('', '\n- ** **：AC-2–AC-8'),
                              ('', '\n- **\u3000**：AC-2–AC-8'), ('- **验收：`**` AC**：AC-2–AC-8\n', '')):
            with self.subTest(before=before, after=after), self.assertRaisesRegex(ContractError, STRUCTURE):
                parse_plan(PLAN.replace('- **AC**: AC-1', before + '- **AC**: AC-1' + after, 1))
        # Codex R8: code spans with "**:" in a label, zero-width characters, list items with an AC word,
        # a header written with a non-ASCII space.
        for line in ('- **验收 `**:` AC**：AC-2–AC-8', '- **A\u200bC**：AC-2–AC-8', '- [ ] **AC** AC-2–AC-8',
                     '- 本票另需 AC = AC-2–AC-8', '-\u3000**备注**：请对照 AC-8'):
            for before in (True, False):
                with self.subTest(line=line, before=before), self.assertRaisesRegex(ContractError, STRUCTURE):
                    parse_plan(PLAN.replace('- **AC**: AC-1', (line + '\n- **AC**: AC-1') if before
                                            else ('- **AC**: AC-1\n- **备注**：x\n' + line), 1))
        # Codex R9: code-formatted AC in a label; unreadable code spans fail loudly.
        for line in ('- **补充 `AC`**：AC-2–AC-8', '- **补充 ``AC``**：AC-2–AC-8', '- **补充 `AC**：AC-2–AC-8',
                     '- **验收 ` ``` **: ` AC**：AC-2–AC-8', '- **补充 `x```**：AC-2–AC-8'):
            for before in (True, False):
                with self.subTest(line=line, before=before), self.assertRaisesRegex(ContractError, STRUCTURE):
                    parse_plan(PLAN.replace('- **AC**: AC-1', (line + '\n- **AC**: AC-1') if before
                                            else ('- **AC**: AC-1\n- **备注**：x\n' + line), 1))
        for note in ('- **编译（`*.py`）**：请对照 AC-8', '- **备注**：请对照 __AC-8__', '- **备注**：请对照 **AC-8**',
                     '- **`pytest`**：运行单测', '- **验收 `**:` 说明**：x', '- **验收 ` ``` ` 说明**：x'):
            with self.subTest(note=note):
                self.assertEqual(parse_plan(PLAN.replace('- **AC**: AC-1', '- **AC**: AC-1\n' + note, 1))['tickets']['T01']['ac'], ['AC-1'])
        scope = PLAN.replace('- **AC**: AC-1', '- **AC**: AC-1', 1)
        first = scope.index('- **AC**: AC-1')
        prose = scope[:first] + '  AC 是验收标准的简称。\n' + scope[first:]
        self.assertEqual(parse_plan(prose)['tickets']['T01']['ac'], ['AC-1'])
        for prefix in ('\n- __AC__：AC-2–AC-8\n', '\n1. **AC**：AC-2–AC-8\n'):
            with self.subTest(prefix=prefix), self.assertRaisesRegex(ContractError, STRUCTURE):
                parse_plan(PLAN.replace('- **AC**: AC-1', prefix.strip() + '\n- **AC**: AC-1', 1))
        # References to criteria inside other fields are not headers.
        self.assertEqual(parse_plan(PLAN.replace('- **AC**: AC-1', '- **AC**：AC-1\n- **备注**：覆盖 spec AC-3 的场景', 1))['tickets']['T01']['ac'], ['AC-1'])
        for value in ('AC-1（验收清单\n- **冒烟**\n）、AC-2', 'AC-1、\n  AC-2'):
            with self.subTest(value=value), self.assertRaisesRegex(ContractError, 'single line|unclosed bracket|' + STRUCTURE):
                self.ac(value)
        with self.assertRaisesRegex(ContractError, 'empty AC field at offset 0'):
            self.ac('')

    def test_invisible_format_characters_fail_loudly(self):
        self.refused(('AC-1、A​C-8', 'AC-1​至AC-8', 'AC-1⁠、AC-2', '﻿AC-1'), 'invisible.*AC-a–AC-b')

    def test_refusal_reports_offset_not_field_text(self):
        with self.assertRaises(ContractError) as caught:
            self.ac('AC-1、ac-2 SAMPLE_MARKER_42')
        self.assertNotIn('SAMPLE_MARKER_42', str(caught.exception))
        self.assertIn('offset 8', str(caught.exception))

    def test_list_grammar_parses_items_ranges_notes_and_prose(self):
        self.assertEqual(self.ac('AC-1、AC-6、AC-7；此票是治理切片，不宣称新 runtime 可用。'), ['AC-1', 'AC-6', 'AC-7'])
        self.assertEqual(self.ac('AC-1, AC-2。'), ['AC-1', 'AC-2'])
        self.assertEqual(self.ac('AC-1 AC-2'), ['AC-1', 'AC-2'])
        self.assertEqual(self.ac('AC-6/AC-7'), ['AC-6', 'AC-7'])
        self.assertEqual(self.ac('AC-2（反向部分）、AC-3。'), ['AC-2', 'AC-3'])
        self.assertEqual(self.ac('AC-1(table) AC-3 – AC-4'), ['AC-1', 'AC-3', 'AC-4'])
        self.assertEqual(self.ac('AC-1（覆盖…分支）、AC-3'), ['AC-1', 'AC-3'])
        self.assertEqual(self.ac('AC-5–AC-8，闭合所有 AC。'), ['AC-5', 'AC-6', 'AC-7', 'AC-8'])
        self.assertEqual(self.ac('AC-1 -AC-3、AC-10'), ['AC-1', 'AC-10', 'AC-2', 'AC-3'])
        self.assertEqual(self.ac('AC-1 — 表本身'), ['AC-1'])
        self.assertEqual(self.ac('AC-12；复核全部 AC。'), ['AC-12'])
        self.assertEqual(self.ac('AC-1（检查 print()）、AC-2'), ['AC-1', 'AC-2'])
        self.assertEqual(self.ac('AC-1、AC-2（检查 print()）'), ['AC-1', 'AC-2'])
        self.assertEqual(self.ac('AC-1（外层（内层）注释）、AC-3'), ['AC-1', 'AC-3'])
        self.assertEqual(self.ac('AC-999999'), ['AC-999999'])

class NestedFenceTests(unittest.TestCase):
    def test_pinned_brief_rejects_mixed_and_nonclosing_inner_delimiters(self):
        from aisoft_loop.ticket_execution import _render
        for example in ('~~~md\n```\nexample instructions\n```\n~~~\n',
                        '```md\n~~~\nexample instructions\n~~~\n```\n',
                        '~~~~md\n~~~\nexample instructions\n~~~\n~~~~\n'):
            with self.subTest(example=example):
                parsed = parse_plan(PLAN.replace('Global constraint:', example+'\nGlobal constraint:'))
                with self.assertRaisesRegex(ContractError, 'fence form unsupported'):
                    _render({'plan': parsed})
        for example in ('~~~md\nexample instructions\n~~~\n', '```md\nexample instructions\n```\n'):
            parsed = parse_plan(PLAN.replace('Global constraint:', example+'\nGlobal constraint:'))
            self.assertIn('```md\nexample instructions\n```', _render({'plan': parsed}))


SMALL_PLAN = PLAN.split('| T02 |')[0] + '\n## T01: First' + PLAN.split('## T01: First')[1].split('## T02: Second')[0]
SMALL_PLAN = SMALL_PLAN.replace('branch: change/57-ticket-adapter\n',
                                'branch: change/57-ticket-adapter\neffective_complexity: small\n')
CARD = {'process': 'small-direct', 'tier': 'standard', 'effort': 'medium', 'method': 'debug-first',
        'verify': 'targeted', 'review': 'human-merge', 'skills': 'verification-before-completion', 'confirm': '2'}

# What the session commands printed for a development small at the change base (13d9fc89).
DEVELOPMENT_SMALL = {
    'issue': 57, 'change_control': 'development', 'route_provider': 'claude', 'historical_card': True,
    'matched_rules': ['R5', 'M1', 'C1'], 'route': {**CARD, 'confirm': '1'},
    'differences': {k: {'stored': None, 'resolved': v} for k, v in {**CARD, 'confirm': '1'}.items()},
    'documents': {'row': 'D5', 'spec': 'lite', 'plan': 'none', 'required_docs': ['summary', 'spec']},
}
DEVELOPMENT_SMALL_CARD = (
    '路由 #57: small-direct · standard/medium · debug-first · verify targeted · review human-merge'
    ' · skills verification-before-completion · confirm 1\n文档预检 #57: OK\n')
DEVELOPMENT_SMALL_TICKET = (
    2, '', 'ticket preparation refused: ticket adapter only applies to resolved complex execution; '
           'small stays small-direct\n')


class SmallFixture(GitFixture):
    """A small contract in a chosen phase (#486). No verification: receipts live in the summary."""

    def small(self, *, phase='production', plan: str | None = SMALL_PLAN, status='approved', card=None,
              override='', complexity='small'):
        roles = ['summary', 'spec'] + (['plan'] if plan is not None else [])
        restores = complexity == 'small'
        text = ('---\nissue: 57\ngitea_url: http://fixture.invalid/admin/fixture/issues/57\n'
                f'branch: change/57-ticket-adapter\ncreated: 2026-10-23\nstatus: {status}\n'
                f'change_type: {"bugfix" if restores else "feature"}\nrequested_complexity: auto\n'
                f'assessed_complexity: {complexity}\neffective_complexity: {complexity}\n'
                f'contract_effect: {"restore" if restores else "add"}\nconfidence: high\nreason: fixture small\n'
                f"override_reason: '{override}'\nrisk_flags: []\nrequired_docs:\n"
                + ''.join(f'  - {role}\n' for role in roles) + 'documents:\n'
                + ''.join(f'  {role}: {role}-ticket-adapter-261023.md\n' for role in roles))
        if card:
            text += f'route_provider: {card[0]}\nroute:\n' + ''.join(f'  {k}: {v}\n' for k, v in card[1].items())
        self.summary.write_text(text + '---\n')
        scope = ['src.txt'] + [f'docs/changes/57-ticket-adapter/{role}-ticket-adapter-261023.md' for role in roles]
        (self.directory / 'spec-ticket-adapter-261023.md').write_text(
            '---\nissue: 57\nbranch: change/57-ticket-adapter\neffective_complexity: small\ncreated: 2026-10-23\n'
            'git_scope:\n' + ''.join(f'  - {path}\n' for path in scope)
            + '---\n\n## Acceptance criteria\n\n- [ ] AC-1: works\n')
        self.verification.unlink(missing_ok=True)
        if plan is None:
            self.plan.unlink(missing_ok=True)
        else:
            self.plan.write_text(plan)
        self.phase(phase)
        self.base = self.save('small contract')

    def phase(self, value):
        """A declared phase, a declaration without one (''), or no declaration at all (None)."""
        project = self.repo / '.aisoft/project.json'
        if value is None:
            project.unlink(missing_ok=True)
            return
        project.parent.mkdir(exist_ok=True)
        project.write_text(json.dumps({'repository': 'admin/fixture', **({'change_control': value} if value else {})}))

    def save(self, message):
        self.run_git('add', '-A')
        self.run_git('commit', '--allow-empty', '-m', message)
        return self.run_git('rev-parse', 'HEAD').strip()

    def record_in_summary(self, data):
        front = self.summary.read_text().split('\n```aisoft-execution\n')[0]
        self.summary.write_text(front + '\n```aisoft-execution\n' + json.dumps(data) + '\n```\n')

    def tool(self, *args):
        """The real session command, offline: no Issue answer is available to it."""
        return subprocess.run([str(ROOT / 'codex/tools/aisoft'), '--repo', str(self.repo), *args],
                              capture_output=True, text=True)


class ProductionSmallTests(SmallFixture):
    """#486 samples: a production small needs an approved plan before work starts."""

    def resolved(self, provider='claude'):
        run = self.tool('resolve-route', '57', '--provider', provider)
        self.assertEqual((run.returncode, run.stderr), (0, ''))
        return json.loads(run.stdout)

    def gaps(self):
        from aisoft_loop.route_policy import document_preflight
        return document_preflight(self.repo, 57)

    def assert_owes_a_plan(self):
        for provider, skills in (('claude', 'verification-before-completion'), ('codex', 'issue-session-flow'),
                                 ('cursor', 'verification-before-completion')):
            with self.subTest(provider=provider):
                result = self.resolved(provider)
                self.assertEqual(result['documents'], {'row': 'D6', 'spec': 'lite', 'plan': 'required',
                                                       'required_docs': ['summary', 'spec', 'plan']})
                # The route card itself is untouched: all eight keys as before #486.
                self.assertEqual(result['route'], {**CARD, 'skills': skills})
                self.assertEqual(result['change_control'], 'production')

    def test_486_s01_declared_production_small_owes_a_plan(self):
        self.small()
        self.assert_owes_a_plan()

    def test_486_s02_declaration_without_a_phase_counts_as_production(self):
        self.small(phase='')
        self.assert_owes_a_plan()

    def test_486_s02_repository_unknown_to_the_site_manifest_counts_as_production(self):
        manifest = Path(self.tmp.name) / 'home-manifest.json'
        manifest.write_text(json.dumps({'repositories': [{'name': 'another', 'change_control': 'development'}]}))
        self.small(phase=None)
        with patch.dict(os.environ, {'AISOFT_GOVERNANCE_MANIFEST': str(manifest)}):
            self.assert_owes_a_plan()

    def test_486_s03_preflight_names_the_missing_plan(self):
        self.small(plan=None, status='analyzed')
        self.assertEqual(self.gaps(), ['summary required_docs 缺 plan：在 required_docs 与 documents 里加上它并创建 '
                                       'plan-<slug>-<YYMMDD>.md（文档义务 D6）'])
        run = self.tool('classify', '57')
        self.assertIn('文档预检 #57: GAP\n  - summary required_docs 缺 plan', run.stdout)

    def test_486_s04_declared_plan_must_exist_and_carry_a_ticket_graph(self):
        self.small()
        self.plan.unlink()
        self.assertEqual(len(self.gaps()), 1)
        self.assertIn('plan-ticket-adapter-261023.md', self.gaps()[0])
        for plan, message in ((SMALL_PLAN.split('## Ticket graph')[0], 'exactly one Ticket graph'),
                              (SMALL_PLAN.replace('- **Expected**: first passes\n', ''), 'missing field: Expected')):
            self.plan.write_text(plan)
            self.assertEqual(self.gaps(), [])
            with self.subTest(message=message), self.assertRaisesRegex(ContractError, message):
                self.prepare()
        self.plan.write_text(SMALL_PLAN)
        self.assertEqual(self.gaps(), [])
        self.assertEqual(self.prepare()['status'], 'prepared')

    def test_486_s05_approval_is_checked_before_the_plan(self):
        for plan in (SMALL_PLAN, None):
            with self.subTest(plan=plan is not None):
                self.small(plan=plan, status='analyzed')
                with self.assertRaisesRegex(ContractError, '^approved summary and exact Issue URL must agree$'):
                    self.prepare()
                self.small(plan=plan)
                for change in ({'labels': [{'name': 'triage/ready-for-agent'}]}, {'state': 'closed'}):
                    with patch.dict(self.issue, change), self.assertRaisesRegex(
                            ContractError, '^open approved Issue required; triage is not startup approval$'):
                        self.prepare()

    def runs_its_only_ticket(self, provider):
        from aisoft_loop.route_policy import policy_path
        self.small()
        r = self.prepare(provider=provider)
        self.assertEqual(r['identity'], {
            'issue': 57, 'branch': 'change/57-ticket-adapter', 'owner': 'fixture-owner',
            'worktree': str(self.repo), 'provider': provider,
            'plan_path': 'docs/changes/57-ticket-adapter/plan-ticket-adapter-261023.md',
            'semantic_hash': parse_plan(SMALL_PLAN)['semantic_hash']})
        self.assertEqual((r['policy_sha256'], r['ticket_base'], r['status']),
                         (digest(policy_path().read_bytes()), self.base, 'prepared'))
        # An interrupted session picks the same receipt up again.
        self.assertEqual(self.prepare(provider=provider, resume=True)['ticket_base'], self.base)
        self.commit('fixed by ' + provider)
        record = {'change_base': self.base, 'tickets': {'T01': self.completion()}}
        done = SMALL_PLAN.replace('| - | pending |', '| - | done |')
        # A receipt kept in the plan is never read.
        self.plan.write_text(done + '\n## 执行证据\n' + START + '\n```aisoft-execution\n'
                             + json.dumps(record) + '\n```\n' + END + '\n')
        with self.assertRaisesRegex(ContractError, 'completion requires commit and validation evidence'):
            self.prepare(provider=provider, resume=True)
        self.plan.write_text(done)
        self.record_in_summary(record)
        self.assertEqual(self.prepare(provider=provider, resume=True)['status'], 'done-evidence-verified')
        self.assertEqual({t['status'] for t in parse_plan(self.plan.read_text())['tickets'].values()}, {'done'})

    def test_486_s06_claude_runs_the_only_ticket_of_a_production_small(self):
        self.runs_its_only_ticket('claude')

    def test_486_s06_codex_runs_the_only_ticket_of_a_production_small(self):
        self.runs_its_only_ticket('codex')

    def test_486_s07_second_ticket_waits_for_the_first(self):
        self.small(plan=PLAN)
        with self.assertRaisesRegex(ContractError, '^dependency is not complete: T01$'):
            self.prepare('T02')
        self.assertEqual(self.prepare()['status'], 'prepared')

    def test_486_s08_approved_small_without_a_plan_is_done_from_its_spec(self):
        self.small(plan=None)
        for provider in ('claude', 'codex'):
            with self.subTest(provider=provider), self.assertRaises(ContractError) as caught:
                self.prepare(provider=provider)
            self.assertEqual(str(caught.exception),
                             'legacy contract (文档义务 D6, #486): this approved production small never declared '
                             'a plan; implement it directly from its spec, prepare-ticket does not apply')
        self.assertFalse((self.repo / '.superpowers').exists())

    def undeclare_plan(self):
        """Keep the documents mapping and the plan file; required_docs stops naming the plan."""
        text = self.summary.read_text()
        self.assertEqual(text.count('  - plan\n'), 1)
        self.summary.write_text(text.replace('  - plan\n', ''))
        self.save('plan mapped, not declared')

    def test_486_s08_mapped_but_undeclared_plan_is_still_a_legacy_contract(self):
        # required_docs alone decides: neither a legal plan nor a broken one is read.
        for plan in (SMALL_PLAN, SMALL_PLAN.split('## Ticket graph')[0]):
            self.small(plan=plan)
            self.undeclare_plan()
            self.assertIn('plan', resolve_documents(self.repo, 57))
            self.assertIn('（文档义务 D6）', self.gaps()[0])
            for provider in ('claude', 'codex'):
                with self.subTest(provider=provider, legal=plan == SMALL_PLAN), \
                        self.assertRaisesRegex(ContractError, r'^legacy contract \(文档义务 D6, #486\)'):
                    self.prepare(provider=provider)
        self.assertFalse((self.repo / '.superpowers').exists())

    def test_486_development_complex_with_a_mapped_undeclared_plan_keeps_its_tickets(self):
        # D3 as before #486: the mapped plan is executed, not a synthetic T01.
        self.small(phase='development', complexity='complex')
        self.undeclare_plan()
        self.assertEqual(self.prepare()['identity']['plan_path'],
                         'docs/changes/57-ticket-adapter/plan-ticket-adapter-261023.md')

    # Literal outputs of the commands at the change base; only the policy digest and path may differ.
    def test_486_s10_development_small_resolves_as_before(self):
        self.small(phase='development', plan=None)
        result = self.resolved()
        for key in ('policy_sha256', 'policy_path'):
            result.pop(key)
        self.assertEqual(result, DEVELOPMENT_SMALL)

    def test_486_s10_development_small_preflight_as_before(self):
        self.small(phase='development', plan=None, status='analyzed',
                   card=('claude', {**CARD, 'confirm': '1'}))
        self.assertEqual(self.tool('classify', '57').stdout, DEVELOPMENT_SMALL_CARD)

    def test_486_s10_development_small_never_gets_a_ticket(self):
        # Approved and carrying a legal plan: only the phase refuses it.
        self.small(phase='development')
        for provider in ('claude', 'codex'):
            with self.subTest(provider=provider):
                with self.assertRaises(ContractError) as caught:
                    self.prepare(provider=provider)
                self.assertEqual(f'ticket preparation refused: {caught.exception}\n', DEVELOPMENT_SMALL_TICKET[2])
        run = self.tool('prepare-ticket', '57', 'T01', '--provider', 'claude')
        self.assertEqual((run.returncode, run.stdout, run.stderr), DEVELOPMENT_SMALL_TICKET)

    def test_486_s11_phase_switch_rereads_the_confirmations(self):
        development = {**CARD, 'confirm': '1'}
        complex_card = {**development, 'process': 'complex-development', 'tier': 'frontier', 'effort': 'high',
                        'method': 'tdd', 'verify': 'full'}
        for complexity, card, named in (('small', development, 'confirm'),
                                        ('complex', complex_card, 'process, method, skills, confirm')):
            with self.subTest(complexity=complexity):
                self.small(phase='development', card=('claude', card), complexity=complexity)
                self.resolved()
                self.phase('production')
                with self.assertRaises(ContractError) as caught:
                    self.prepare(provider='claude')
                self.assertTrue(str(caught.exception).endswith(
                    'route contradicts provider/policy; explicit override_reason must name: ' + named),
                    str(caught.exception))

    def test_486_s11_small_naming_the_confirm_override_is_the_exception(self):
        """Not a gap: the owner decides card by card at the switch whether to keep such a card."""
        self.small(phase='development', card=('claude', {**CARD, 'confirm': '1'}),
                   override='confirm 由负责人保留为一次')
        self.phase('production')
        result = self.resolved()
        self.assertEqual((result['route']['confirm'], result['documents']['row']), ('1', 'D6'))
        self.assertEqual(result['differences'], {'confirm': {'stored': '1', 'resolved': '2'}})
        self.save('switched to production')
        self.assertEqual(self.prepare(provider='claude')['route']['confirm'], '1')
