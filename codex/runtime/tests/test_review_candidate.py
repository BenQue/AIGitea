"""Real-Git candidate completeness and stale-review regressions."""
import unittest
from aisoft_loop.review_candidate import review_candidate
from .test_ticket_execution import GitFixture


class CandidateTests(GitFixture):
    def test_ticket_without_own_commit_is_rejected(self):
        from aisoft_loop.contract import ContractError
        self.commit('previous ticket')
        self.prepare()
        with self.assertRaises(ContractError):
            review_candidate(self.repo, 57, 'T01', self.run_git('rev-parse','HEAD').strip(), issue=self.issue)

import json
from aisoft_loop.contract import ContractError
from aisoft_loop.review_candidate import validate_reviews
from aisoft_loop.ticket_execution import digest, records
from .test_ticket_execution import CARD, PLAN, SmallFixture


class RangeTests(GitFixture):
    def setUp(self):
        super().setUp()
        self.write_evidence({'change_base': self.base, 'tickets': {}})
        self.run_git('add', str(self.verification.relative_to(self.repo)))
        self.run_git('commit', '-m', 'record change base')
        self.base = self.run_git('rev-parse', 'HEAD').strip()

    def write_evidence(self, data):
        header = self.verification.read_text().split('# Verification')[0]
        self.verification.write_text(header + '# Verification\n```aisoft-execution\n' + json.dumps(data) + '\n```\n')

    def candidate(self, tid='T01', head=None, **kw):
        return review_candidate(self.repo,57,tid,head or self.run_git('rev-parse','HEAD').strip(),issue=self.issue,**kw)

    def test_range_covers_multiple_commits_and_is_not_semantic_pass(self):
        self.prepare()
        first = self.commit('first slice')
        second = self.commit('second slice')
        package = self.candidate()
        self.assertEqual(package['ticket_range']['commits'], [first, second])
        self.assertEqual(package['ticket_range']['base'], self.base)
        self.assertEqual(package['semantic_scope_review'], 'NOT REVIEWED')
        self.assertEqual(package['unsaved_editor_content'], 'UNKNOWN')
        self.assertEqual(package['review_verdict'], 'NOT REVIEWED')
        self.assertEqual(package['review_axes'], [])
        self.assert_only_empty_reviews_accepted(package)

    def test_empty_net_diff_and_missing_or_nonancestor_base_reject(self):
        r = self.prepare()
        self.commit('temporary')
        self.commit('baseline\n')
        with self.assertRaisesRegex(ContractError, 'empty net diff'):
            self.candidate()
        receipt = self.repo/r['receipt']
        data = json.loads(receipt.read_text())
        data['ticket_base'] = '0'*40
        receipt.write_text(json.dumps(data))
        with self.assertRaisesRegex(ContractError,'ancestor'):
            self.candidate()
        receipt.unlink()
        with self.assertRaisesRegex(ContractError,'receipt missing'):
            self.candidate()

    def test_staged_unstaged_and_untracked_omissions_refuse(self):
        self.prepare()
        self.commit()
        (self.repo/'src.txt').write_text('uncommitted')
        with self.assertRaisesRegex(ContractError,'omitted'):
            self.candidate()
        self.run_git('add','src.txt')
        with self.assertRaisesRegex(ContractError,'omitted'):
            self.candidate()
        self.run_git('commit','-m','fixture finish')
        (self.repo/'new-result.txt').write_text('result')
        with self.assertRaisesRegex(ContractError,'ownership unclear'):
            self.candidate()

    def test_initial_unrelated_dirt_preserved_but_further_change_refused(self):
        note = self.repo/'notes.txt'; note.write_text('user original')
        self.prepare()
        self.commit()
        self.candidate()
        self.assertEqual(note.read_text(),'user original')
        note.write_text('user plus agent')
        with self.assertRaises(ContractError):
            self.candidate()
        self.assertEqual(note.read_text(),'user plus agent')

    def test_initial_dirty_contract_file_requires_disposition_even_when_committed(self):
        (self.repo/'src.txt').write_text('preexisting user change')
        self.prepare()
        self.commit('includes preexisting change')
        with self.assertRaisesRegex(ContractError,'explicit disposition'):
            self.candidate()

    def test_intermediate_violation_is_not_erased_by_revert(self):
        from aisoft_loop.review_candidate import in_scope
        self.prepare()
        other = self.repo / "outside"
        other.write_text("not granted")
        self.run_git("add", "outside")
        self.run_git("commit", "-m", "outside")
        self.run_git("rm", "outside")
        self.run_git("commit", "-m", "revert")
        self.commit()
        with self.assertRaisesRegex(ContractError, "outside authorized"):
            self.candidate()
        self.assertFalse(in_scope("src/file", ["src/*"]))

    def test_later_expansion_cannot_cover_earlier_commit(self):
        start = self.prepare()
        (self.repo / "later.txt").write_text("too early")
        self.run_git("add", "later.txt")
        self.run_git("commit", "-qm", "before expansion")
        old = start["scope"]
        spec = self.directory / "spec-ticket-adapter-261023.md"
        spec.write_text(spec.read_text().replace("  - src.txt\n", "  - src.txt\n  - later.txt\n"))
        self.write_evidence({"change_base": self.base, "tickets": {}, "scope_amendments": [
            dict(from_scope=old, to_scope=old[:1] + ["later.txt"] + old[1:], authorization="later")]})
        self.run_git("add", "docs")
        self.run_git("commit", "-qm", "late expansion")
        with self.assertRaisesRegex(ContractError, "outside authorized"):
            self.candidate()

    def test_committed_outside_scope_rejected(self):
        self.prepare(); self.commit()
        (self.repo/'unapproved.txt').write_text('not authorized')
        self.run_git('add','unapproved.txt'); self.run_git('commit','-m','fixture forbidden path')
        with self.assertRaisesRegex(ContractError,'outside authorized'):
            self.candidate()

    def test_moved_head_invalidates_candidate_even_without_reviews(self):
        self.prepare(); self.commit()
        package = self.candidate()
        self.commit('second change')
        with self.assertRaisesRegex(ContractError, 'exact current'):
            validate_reviews(self.repo, package, [], issue=self.issue)
        with self.assertRaises(ContractError):
            self.candidate(head='HEAD')

    def test_three_tool_start_survives_resume_candidate_and_next_ticket(self):
        from unittest.mock import patch
        from aisoft_loop.route_policy import ROOT, THREE_TOOL_POLICY, FIVE_TOOL_POLICY
        old = ROOT / 'codex/policy-history' / THREE_TOOL_POLICY / 'route-policy.md'
        with patch('aisoft_loop.route_policy.policy_path', return_value=old):
            with self.assertRaises(ContractError):
                self.prepare(provider='antigravity')
            start = self.prepare(provider='cursor')
        receipt = self.repo / start['receipt']
        original = receipt.read_bytes()
        self.assertEqual(start['policy_sha256'], THREE_TOOL_POLICY)
        self.assertEqual(self.prepare(provider='cursor', resume=True)['ticket_base'], self.base)
        self.commit()
        package = self.candidate()
        self.assertEqual(package['policy_sha256'], THREE_TOOL_POLICY)
        self.assertEqual(package['route'], start['route'])
        entry = self.completion()
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        self.evidence(entry)
        self.assertEqual(self.prepare('T02', provider='cursor')['policy_sha256'], FIVE_TOOL_POLICY)
        self.assertEqual(receipt.read_bytes(), original)
        entry['start']['route']['effort'] = 'medium'
        self.evidence(entry)
        with self.assertRaises(ContractError):
            self.prepare('T02', provider='cursor', resume=True)

    def test_previous_policy_receipt_is_not_reused(self):
        start = self.prepare()
        self.commit()
        receipt = self.repo / start['receipt']
        saved = json.loads(receipt.read_text())
        saved['policy_sha256'] = '69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c'
        receipt.write_text(json.dumps(saved))
        before = receipt.read_bytes()
        with self.assertRaisesRegex(ContractError, 'resume identity'):
            self.prepare(resume=True)
        with self.assertRaisesRegex(ContractError, 'no longer matches'):
            self.candidate()
        self.assertEqual(receipt.read_bytes(), before)

    def test_necessary_ignored_not_automatically_exempt(self):
        self.prepare(); self.commit()
        (self.repo/'result.ignored').write_text('necessary result')
        with self.assertRaisesRegex(ContractError,'ignored result'):
            self.candidate(necessary_ignored=('result.ignored',))
        data=records(self.verification.read_text())
        data['tickets']['T01']={'necessary_ignored': {'result.ignored': {'sha256': digest('necessary result'), 'disposition':'archived-in-verification'}}}
        self.write_evidence(data)
        self.run_git('add',str(self.verification.relative_to(self.repo)))
        self.run_git('commit','-m','archive necessary result digest and disposition')
        self.assertEqual(self.candidate()['mechanical_checks'],'PASS')

    def test_final_change_range_contains_first_ticket(self):
        self.prepare(); first = self.commit('first ticket')
        self.evidence(self.completion())
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        self.run_git('add',str(self.directory.relative_to(self.repo))); self.run_git('commit','-m','record first ticket evidence')
        self.prepare('T02'); last=self.commit('second ticket')
        package=self.candidate('T02')
        self.assertIn(first,package['change_range']['commits'])
        self.assertNotIn(first,package['ticket_range']['commits'])
        data=records(self.verification.read_text()); data['change_base']=package['ticket_range']['base']
        self.write_evidence(data);self.run_git('add',str(self.verification.relative_to(self.repo)));self.run_git('commit','-m','fixture wrong batch base')
        with self.assertRaisesRegex(ContractError,'earlier ticket'):
            self.candidate('T02')

    def check_production_roles(self, provider, skills, roles):
        from aisoft_loop.route_policy import document_preflight
        card = (f'route_provider: {provider}\nroute:\n  process: complex-production\n  tier: frontier\n'
                f'  effort: max\n  skills: grill-me, to-spec, to-tickets, {skills}\n  method: spec-plan\n'
                '  verify: full+reverse-proof\n  review: human-merge\n  confirm: 2\n'
                f'roles:\n  planner: {provider}\n  implementer: {provider}\n{roles}')
        self.summary.write_text(self.summary.read_text().replace('risk_flags: []',
                                card + 'risk_flags:\n  - authorization'))
        self.run_git('add', str(self.directory))
        self.run_git('commit', '-m', 'fixture approved roles')
        self.write_evidence({'change_base': self.run_git('rev-parse', 'HEAD').strip(), 'tickets': {}})
        self.run_git('add', str(self.verification))
        self.run_git('commit', '-m', 'fixture role baseline')
        self.assertEqual(document_preflight(self.repo, 57), [])
        self.prepare(provider=provider)
        self.commit()
        package = self.candidate()
        self.assertEqual(package['review_axes'], [])
        self.assertEqual(package['review_verdict'], 'NOT REVIEWED')
        self.assertEqual(package['route']['verify'], 'full+reverse-proof')
        self.assertEqual(package['resolved_execution_entry'], skills.split(', ')[0])

    def test_two_role_keys_allow_same_provider_candidate(self):
        self.check_production_roles('cursor', 'executing-plans, verification-before-completion', '')

    def test_four_role_keys_allow_candidate_without_reviewers(self):
        self.check_production_roles('codex', 'implement, issue-session-flow',
                                    '  plan_reviewer: none\n  code_reviewer: none\n')

    def test_sp_route_does_not_gain_matt_axes(self):
        self.prepare(provider='claude');self.commit()
        package=self.candidate()
        self.assertEqual(package['review_axes'],[])
        validate_reviews(self.repo, package, [], issue=self.issue)

    def test_supplied_package_tampering_cannot_keep_old_digest(self):
        self.prepare(); self.commit(); package=self.candidate()
        altered=json.loads(json.dumps(package)); altered['review_verdict']='PASS'
        with self.assertRaises(ContractError):
            validate_reviews(self.repo,altered,[],issue=self.issue)
        altered=json.loads(json.dumps(package)); altered['ticket_range']['base']='0'*40
        with self.assertRaises(ContractError):
            validate_reviews(self.repo,altered,[],issue=self.issue)

        # Recomputing an old package digest cannot make it a current candidate.
        historical = {**package, 'review_axes': ['Standards', 'Spec']}
        del historical['package_sha256']
        historical['package_sha256'] = digest(json.dumps(historical, ensure_ascii=False, sort_keys=True))
        with self.assertRaisesRegex(ContractError, 'candidate package changed'):
            validate_reviews(self.repo, historical, [], issue=self.issue)

    def test_high_risk_project_keeps_reverse_proof_for_sp_execution(self):
        self.summary.write_text(self.summary.read_text().replace('risk_flags: []','risk_flags:\n  - security'))
        self.run_git('add',str(self.summary.relative_to(self.repo)));self.run_git('commit','-m','fixture approved high risk')
        self.write_evidence({'change_base': self.run_git('rev-parse','HEAD').strip(), 'tickets': {}})
        self.run_git('add',str(self.verification.relative_to(self.repo)));self.run_git('commit','-m','fixture new change base')
        self.prepare(provider='claude');self.commit()
        package = self.candidate()
        self.assertEqual(package['route']['verify'], 'full+reverse-proof')
        self.assertEqual(package['review_axes'], [])
        self.assert_only_empty_reviews_accepted(package)

    def test_missing_completed_dependency_cannot_truncate_batch_range(self):
        self.prepare();self.commit('first')
        self.evidence(self.completion());self.plan.write_text(PLAN.replace('| - | pending |','| - | done |'))
        self.run_git('add',str(self.directory.relative_to(self.repo)));self.run_git('commit','-m','first completed')
        start=self.prepare('T02');self.commit('second')
        self.write_evidence({'change_base':start['ticket_base'],'tickets':{}})
        self.run_git('add',str(self.verification.relative_to(self.repo)));self.run_git('commit','-m','fixture erased first evidence')
        with self.assertRaises(ContractError):
            self.candidate('T02')

    def test_development_required_set_does_not_erase_execution_default(self):
        from aisoft_loop.route_policy import execution_entry
        self.assertEqual(execution_entry({'skills':'issue-session-flow'}, 'codex'),'implement')
        self.assertEqual(execution_entry({'skills':'verification-before-completion'}, 'claude'),'executing-plans')
        self.assertEqual(execution_entry({'skills':'executing-plans, verification-before-completion'}, 'codex'),'executing-plans')

    def test_approved_scope_expansion_keeps_historical_base_and_candidate(self):
        receipt = self.prepare()
        original = (self.repo / receipt['receipt']).read_bytes()
        self.commit('first implementation')
        entry = self.completion()
        spec = self.directory / 'spec-ticket-adapter-261023.md'
        extra = 'additional.txt'
        old_scope = entry['start']['scope']
        new_scope = old_scope[:1] + [extra] + old_scope[1:]
        spec.write_text(spec.read_text().replace('  - src.txt\n', '  - src.txt\n  - '+extra+'\n'))
        self.plan.write_text(PLAN.replace('| - | pending |', '| - | done |'))
        data = {'change_base': self.base, 'tickets': {'T01': entry}, 'scope_amendments': [
            {'from_scope': old_scope, 'to_scope': new_scope, 'authorization': 'fixture user approved exact scope addition'}]}
        self.write_evidence(data)
        self.run_git('add', '.')
        self.run_git('commit', '-m', 'record approved scope addition and completion')
        package = self.candidate()
        self.assertEqual(package['ticket_range']['base'], receipt['ticket_base'])
        self.assertEqual((self.repo / receipt['receipt']).read_bytes(), original)
        self.assertEqual(self.prepare('T02')['ticket_base'], self.run_git('rev-parse', 'HEAD').strip())
        data.pop('scope_amendments')
        self.write_evidence(data)
        with self.assertRaisesRegex(ContractError, 'scope no longer matches'):
            self.candidate()

    def declare_development(self, summary_lines=''):
        project = self.repo / '.aisoft/project.json'
        project.parent.mkdir()
        project.write_text(json.dumps({'repository': 'admin/fixture', 'change_control': 'development'}))
        if summary_lines:
            self.summary.write_text(self.summary.read_text().replace('override_reason: ""\n', summary_lines))
        self.run_git('add', '.aisoft/project.json', str(self.summary.relative_to(self.repo)))
        self.run_git('commit', '-m', 'fixture development phase')
        self.write_evidence({'change_base': self.run_git('rev-parse', 'HEAD').strip(), 'tickets': {}})
        self.run_git('add', str(self.verification.relative_to(self.repo)))
        self.run_git('commit', '-m', 'fixture new change base')

    def assert_only_empty_reviews_accepted(self, package):
        validate_reviews(self.repo, package, [], issue=self.issue)
        fabricated = [{'axis': 'Standards', 'base': package['ticket_range']['base'],
                       'head': package['ticket_range']['head'], 'package_sha256': package['package_sha256'],
                       'verdict': 'PASS', 'reviewer': 'fixture Standards', 'evidence': 'fixture only'}]
        with self.assertRaisesRegex(ContractError, 'review receipts'):
            validate_reviews(self.repo, package, fabricated, issue=self.issue)

    def test_development_implement_entry_lists_no_review_axes(self):
        self.declare_development()
        self.prepare(); self.commit()
        package = self.candidate()
        self.assertEqual(package['route']['process'], 'complex-development')
        self.assertEqual(package['resolved_execution_entry'], 'implement')
        self.assertEqual(package['review_axes'], [])
        self.assertEqual(package['mechanical_checks'], 'PASS')
        self.assert_only_empty_reviews_accepted(package)
        (self.repo/'src.txt').write_text('uncommitted')
        with self.assertRaisesRegex(ContractError, 'omitted'):
            self.candidate()

    def test_production_implement_entry_needs_no_receipts(self):
        self.prepare(); self.commit()
        package = self.candidate()
        self.assertEqual(package['route']['process'], 'complex-production')
        self.assertEqual(package['resolved_execution_entry'], 'implement')
        self.assertEqual(package['review_axes'], [])
        self.assertEqual(package['review_verdict'], 'NOT REVIEWED')

    def test_development_route_with_code_review_lists_no_review_axes(self):
        self.declare_development(
            "override_reason: 'fixture owner asked for per-ticket review; skills adds code-review'\n"
            'route_provider: claude\nroute:\n  process: complex-development\n  tier: frontier\n'
            '  effort: high\n  skills: verification-before-completion, code-review\n  method: tdd\n'
            '  verify: full\n  review: human-merge\n  confirm: 1\n')
        self.prepare(provider='claude'); self.commit()
        package = self.candidate()
        self.assertEqual(package['route']['process'], 'complex-development')
        self.assertEqual(package['route']['skills'], 'verification-before-completion')
        self.assertEqual(package['resolved_execution_entry'], 'executing-plans')
        self.assertEqual(package['review_axes'], [])
        self.assert_only_empty_reviews_accepted(package)


class ProductionSmallCandidateTests(SmallFixture):
    """#486 S06: a production small starts from its plan and still lists no review axes."""

    def package(self, provider, **kw):
        self.small(**kw)
        self.record_in_summary({'change_base': self.base, 'tickets': {}})
        self.save('record change base')
        self.prepare(provider=provider)
        self.commit('fixed by ' + provider)
        package = review_candidate(self.repo, 57, 'T01', self.run_git('rev-parse', 'HEAD').strip(), issue=self.issue)
        self.assertEqual((package['route']['process'], package['mechanical_checks']), ('small-direct', 'PASS'))
        return package

    def test_486_s06_codex_candidate_lists_no_review_axes(self):
        package = self.package('codex')
        self.assertEqual(package['resolved_execution_entry'], 'implement')
        self.assertEqual(package['review_axes'], [])
        validate_reviews(self.repo, package, [], issue=self.issue)

    def test_486_s06_claude_candidate_lists_no_review_axes(self):
        package = self.package('claude')
        self.assertEqual(package['resolved_execution_entry'], 'executing-plans')
        self.assertEqual(package['review_axes'], [])

    def named_code_review(self, provider, skills):
        package = self.package(provider, card=(provider, {**CARD, 'skills': skills + ', code-review'}),
                               override='skills 加 code-review，负责人要求')
        self.assertEqual(package['review_axes'], [])
        self.assertEqual(package['review_verdict'], 'NOT REVIEWED')
        self.assertEqual(package['route']['skills'], skills)

    def test_legacy_claude_small_card_requires_no_receipts(self):
        self.named_code_review('claude', 'verification-before-completion')

    def test_legacy_codex_small_card_requires_no_receipts(self):
        self.named_code_review('codex', 'issue-session-flow')
