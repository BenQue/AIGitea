"""Candidate, artifact, criteria, run, preview and decision of independent acceptance (#478 T02).

Samples S17 to S32 of the plan, the expectations of the four sample files, and the two
internal entries. The repository, the merges and the commits are real. Pushes, the pull
request and CI are samples: nothing here talks to a real remote, builds or starts anything.

Verifying signatures belongs to T01, so most stories hand their records over unsigned.
Three places go the whole way with throwaway keys: S17, the sample files and the entries.
"""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from aisoft_loop import acceptance_records as records
from aisoft_loop import cli
from aisoft_loop import independent_acceptance as checks
from aisoft_loop.documents import backfill_pr_url
from tests import independent_acceptance_fixture as fixture
from tests.independent_acceptance_fixture import (
    ARTIFACT, BRANCH, CRITERIA_PATH, DRIVER_PATH, FACTS, ISSUE, PR_NUMBER, PR_URL, PROJECT, REPOSITORY_URL, ROOT,
    SAMPLE_DIRECTORY, SAMPLE_FACTS, SUBMISSIONS, SUMMARY_PATH, Repository, Story, assertion, criteria_content,
    defect_case, normal_case, pretty, sha,
)

CONVENTION = ROOT / "skills/aisoft-platform/references/independent-acceptance.md"
repository = None
templates = {}
_module_dir = None


def setUpModule():
    global repository, _module_dir
    _module_dir = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(_module_dir.cleanup)
    templates.clear()
    repository = Repository(Path(_module_dir.name) / "repository")


class Flow(unittest.TestCase):
    """Starts from a normal story; every sample changes one thing in it."""

    maxDiff = None

    def story(self, facts=SAMPLE_FACTS, **options):
        """Commits only, for a test that changes them before the records are written."""
        return Story(repository, facts, **options)

    def completed(self, facts=SAMPLE_FACTS, step="complete"):
        """The whole normal flow, up to the owner's acceptance."""
        key = len(facts), step
        if key not in templates:
            templates[key] = getattr(Story(repository, facts), step)()
        return templates[key].copy()

    def ready(self, story, level="formal"):
        """The check before the first run, with only the records that exist by then."""
        return checks.check_ready(story.state(story.before()), story.checkout(), story.upstream, story.now,
                                  level=level)

    def result(self, story, level="formal"):
        return checks.check_result(story.state(), story.checkout(), story.upstream, story.now, level=level)

    @staticmethod
    def codes(report):
        return sorted({finding.code for finding in report.findings})

    def assert_codes(self, report, *expected):
        self.assertEqual(self.codes(report), sorted(expected), [finding.as_dict() for finding in report.findings])

    def both(self, story, *expected):
        """The same reason codes before the run and in the result."""
        reports = self.ready(story), self.result(story)
        for stage, report in zip(("ready", "result"), reports):
            with self.subTest(stage):
                self.assert_codes(report, *expected)
        return reports

    def undecided(self, story, *expected):
        """The result of a story whose owner has not decided yet."""
        report = self.result(story)
        self.assert_codes(report, "DECISION_MISSING", *expected)
        return report

    def assert_names(self, report, code, *words):
        """One finding of that code says which item it is about."""
        texts = [f"{finding.subject} {finding.detail}" for finding in report.findings if finding.code == code]
        for word in words:
            self.assertTrue(any(word in text for text in texts), (code, word, texts))

    def run_story(self, facts=SAMPLE_FACTS):
        """Everything before the run, so that a test writes the run itself."""
        return self.completed(facts, "prepare")

    def cases(self, report):
        return {item["case"]: item for item in report.as_dict()["cases"]}


class S17Normal(Flow):
    def test_neither_check_has_a_reason_code(self):
        story = self.completed(FACTS)
        ready, result = self.both(story)
        self.assertEqual((ready.exit_code, result.exit_code, result.verdict), (0, 0, "pass"))
        self.assertEqual(result.as_dict()["current"], [])
        self.assertEqual({item["outcome"] for item in result.as_dict()["cases"]}, {"passed"})
        self.assertEqual([item["outcome"] for item in result.as_dict()["pushes"]], ["published", "published"])

    def test_the_records_accept_the_whole_flow_and_nothing_is_added_twice(self):
        story = self.completed()
        with tempfile.TemporaryDirectory() as directory:
            _, data, receipts = fixture.signed(story, directory)
            self.assertEqual([receipt.added for receipt in receipts], [True] * len(story.submissions))
            self.assertEqual([item["id"] for item in data], [item["id"] for item in story.submissions])
            store = records.GitStore(Path(directory) / "records.git", Path(directory) / "heads")
            again = {**next(item for item in story.submissions if item["kind"] == "candidate"), "signature": None}
            receipt = records.append(
                store, Path(directory).resolve() / "allowed_signers", records.canonical(again), source="developer",
                seal=records.ssh_signer(Path(directory) / "keeper", records.SEAL_NAMESPACE),
                clock=lambda: story.now, checkout=story.checkout())
            self.assertEqual((receipt.seq, receipt.added), (3, False))
            chain = records.read_chain(store, PROJECT, ISSUE, Path(directory).resolve() / "allowed_signers")
            self.assertEqual((len(chain.records), chain.findings), (len(story.submissions), ()))
            self.assert_codes(checks.check_result(records.derive(chain), story.checkout(), story.upstream, story.now,
                                                  level="formal"))

    def test_a_repeated_backfill_makes_no_commit(self):
        story = self.story(bound=False)
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory).resolve() / "work"
            repository.git("worktree", "add", "-q", "--detach", str(work), story.first)
            self.addCleanup(repository.git, "worktree", "prune")
            path, changed = backfill_pr_url(work, ISSUE, PR_URL)
            self.assertEqual((changed, path.read_text()), (True, repository.text(story.backfill, SUMMARY_PATH)))
            self.assertEqual(backfill_pr_url(work, ISSUE, PR_URL), (path, False))


class AuthorizationWhenEvidenceIsUsed(Flow):
    """AC-4: the authorization is judged again before the run and before the decision counts."""

    def test_after_the_decision_no_new_run_may_start(self):
        story = self.completed()
        report = checks.check_ready(story.state(), story.checkout(), story.upstream, story.now, level="formal")
        self.assert_codes(report, "WRITES_FROZEN")

    def test_without_an_approval(self):
        story = self.completed()
        story.drop("approval-1")
        self.both(story, "NO_APPROVAL")

    def test_an_approval_that_ran_out(self):
        story = self.completed()
        story.body("approval-1")["expires_at"] = "2026-12-24T17:00:00Z"
        self.both(story, "EXPIRED")

    def test_a_narrower_approval_covers_no_file_outside_it(self):
        story = self.completed()
        story.body("approval-1")["paths"].remove("migrations/")
        ready, result = self.ready(story), self.result(story)
        self.assert_codes(ready, "PATH_OUTSIDE_GRANT")
        self.assert_codes(result, "PATH_OUTSIDE_GRANT", "DECISION_STALE")  # accepted under it as well
        for report in (ready, result):
            self.assert_names(report, "PATH_OUTSIDE_GRANT", "migrations/001_receipt.sql")
        self.assert_names(result, "DECISION_STALE", "migrations/001_receipt.sql")

    def test_a_contract_that_changed_after_the_approval(self):
        story = self.completed()
        story.body("approval-1")["spec_sha256"] = sha("another spec")
        self.assert_codes(self.ready(story), "CONTRACT_CHANGED")
        self.assert_codes(self.result(story), "CONTRACT_CHANGED", "DECISION_STALE")  # accepted under it as well

    def test_a_clock_that_runs_behind_judges_nothing(self):
        story = self.completed()
        story.now = "2026-12-24T10:00:00Z"
        for report in self.both(story, "CLOCK_UNTRUSTED"):
            self.assertEqual(report.exit_code, 2)

    def test_a_diagnostic_level_is_never_a_pass(self):
        story = self.completed()
        report = self.ready(story, level="diagnostic")
        self.assert_codes(report)
        self.assertEqual((report.level, report.exit_code), ("diagnostic", 1))

    def test_no_candidate_at_all(self):
        story = self.story()
        story.approve()
        story.freeze()
        self.assert_codes(self.ready(story), "H0_UNVERIFIED", "ARTIFACT_MISMATCH", "CALIBRATION_MISSING")

    def test_two_contents_of_one_record_are_not_guessed_at(self):
        """T01 names both records. A record that contradicts itself is no evidence either."""
        cases = {"criteria-1": ("CRITERIA_CHANGED", {"approver": "someone else"}),
                 "artifact-1": ("ARTIFACT_MISMATCH", {"builder_account": "other"}),
                 "calibration-remaining": ("CALIBRATION_STALE", {"evidence": fixture.kept("other.json")}),
                 "run-1": ("RUN_STALE", {"started_at": "2026-12-24T12:01:00Z"}),
                 "preview-1": ("PREVIEW_MISMATCH", {"expires_at": "2026-12-30T00:00:00Z"})}
        for identifier, (code, change) in cases.items():
            with self.subTest(identifier):
                story = self.run_story()
                story.verify(verdict="incomplete" if identifier.startswith("calibration") else "pass")
                story.show()
                item = next(item for item in story.submissions if item["id"] == identifier)
                double = copy.deepcopy(item)
                double["body"].update(change)
                story.submissions.insert(story.submissions.index(item) + 1, double)
                report = self.undecided(story, code)
                self.assert_names(report, code, "矛盾")


class S18FirstPushEvidence(Flow):
    def test_the_original_is_missing(self):
        story = self.completed()
        del story.upstream["originals"][SUBMISSIONS + "candidate-1.json"]
        self.both(story, "H0_UNVERIFIED")

    def test_the_original_is_not_the_registered_one(self):
        story = self.completed()
        story.upstream["originals"][SUBMISSIONS + "candidate-1.json"] += "\n"
        self.both(story, "H0_UNVERIFIED")

    def test_the_verification_was_withdrawn(self):
        story = self.completed()
        story.log("withdraw_candidate", "done", round=1, reason="审查结论被推翻")
        for report in self.both(story, "H0_UNVERIFIED"):
            self.assert_names(report, "H0_UNVERIFIED", "撤回")

    def test_another_legal_commit_was_pushed(self):
        """Upstream verified H0, but both the argument and the commit of the push are X."""
        story = self.story()
        story.evidence_commit = story.first
        story.first = repository.commit(
            {**fixture.FIRST_FILES, "receiving/summary.py": "def pending(packages):\n    return 0\n"},
            [story.contract], "另一个合法提交")
        story.backfill = story.final = story.backfill_of(story.first)
        story.complete()
        for report in self.both(story, "H0_UNVERIFIED"):
            self.assert_names(report, "H0_UNVERIFIED", story.evidence_commit, story.first)

    def test_a_later_round_had_replaced_it_before_the_push(self):
        story = self.completed()
        progress = story.upstream["progress"]
        story.log("pin_candidate", "done", round=2)
        progress.insert(1, progress.pop())
        story.renumber()
        self.both(story, "H0_UNVERIFIED")

    def test_a_second_round_after_a_push_that_wrote_nothing(self):
        """The first attempt was refused, so upstream pinned again and pushed the new round."""
        story = self.completed()
        progress, body = story.upstream["progress"], story.body("candidate-1")
        before = len(progress)
        story.pin(1, story.contract)
        refused = story.failed_push("first_push", "push-0", story.first, None, possible_write=False,
                                    write_status="NOT_ATTEMPTED", observed_remote_head=None)
        progress[:0] = [progress.pop(before) for _ in range(len(progress) - before)]
        progress[3]["round"] = progress[4]["round"] = 2
        body["first_push_evidence"] = {"round": 2, "original": story.pin(2, story.first)}
        progress.pop()
        body["push_receipts"]["first"].insert(0, refused)
        story.renumber()
        self.assertEqual([(line["step"], line["outcome"], line.get("round")) for line in progress[:6]], [
            ("pin_candidate", "done", 1), ("first_push", "started", 1), ("first_push", "failed", None),
            ("pin_candidate", "done", 2), ("first_push", "started", 2), ("first_push", "done", None)])
        self.both(story)

    def test_the_log_tells_another_story_about_the_round(self):
        for line, change in ((0, {"outcome": "failed"}), (1, {"round": 2})):
            with self.subTest(change):
                story = self.completed()
                story.upstream["progress"][line].update(change)
                self.both(story, "H0_UNVERIFIED")

    def test_the_writer_changed_between_the_verification_and_the_push(self):
        """Upstream voids the round then; the receipt of the new writer is still genuine."""
        for change in ({"session": "session-before"}, {"session": None}, {}):
            with self.subTest(change):
                story = self.completed()
                evidence = json.loads(story.upstream["originals"][SUBMISSIONS + "candidate-1.json"])
                del evidence["session"]
                story.body("candidate-1")["first_push_evidence"]["original"] = story.keep(
                    "candidate-1.json", {**evidence, **change})
                self.both(story, "H0_UNVERIFIED")

    def test_main_moved_between_the_verification_and_the_push(self):
        for main in ("1" * 40, None):
            with self.subTest(main):
                story = self.completed()
                evidence = json.loads(story.upstream["originals"][SUBMISSIONS + "candidate-1.json"])
                story.body("candidate-1")["first_push_evidence"]["original"] = story.keep(
                    "candidate-1.json", {**evidence, "main": main})
                self.both(story, "H0_UNVERIFIED")
        # Neither original says which main it was: that is no agreement.
        story.push("first_push", "push-3", story.first, None, main=None)
        story.upstream["progress"][-2]["round"] = 1
        story.body("candidate-1")["push_receipts"]["first"] = [
            {"call": "push-3", "original": story.keep("receipt-push-3.json", story.receipt(story.first, None, main=None))}]
        self.both(story, "H0_UNVERIFIED")

    def test_the_original_belongs_to_another_issue_branch_or_repository(self):
        for name, value in (("issue", 8), ("branch", "change/7-other"), ("round", 2),
                            ("repository", "http://gitea.example.test/owner/else")):
            with self.subTest(name):
                story = self.completed()
                location = SUBMISSIONS + "candidate-1.json"
                evidence = {**json.loads(story.upstream["originals"][location]), name: value}
                story.body("candidate-1")["first_push_evidence"]["original"] = story.keep("candidate-1.json", evidence)
                self.both(story, "H0_UNVERIFIED")


class S19Pushes(Flow):
    def replace(self, stage, receipts, story):
        story.body("candidate-1")["push_receipts"][stage] = receipts
        return story

    def test_an_ordinary_transfer(self):
        self.both(self.completed())

    def test_no_transfer_with_the_earlier_original(self):
        story = self.completed()
        for stage, step, commit in (("first", "first_push", story.first), ("backfill", "backfill_push", story.backfill)):
            story.body("candidate-1")["push_receipts"][stage].append(story.no_transfer(step, "again-" + stage, commit))
        _, result = self.both(story)
        self.assertEqual([item["outcome"] for item in result.as_dict()["pushes"]],
                         ["published", "no-transfer"] * 2)

    def test_no_transfer_without_an_earlier_original(self):
        story = self.completed()
        self.both(self.replace("first", [story.no_transfer("first_push", "push-3", story.first)], story),
                  "PUSH_UNPROVEN")

    def test_the_remote_has_the_commit_but_nothing_proves_the_transfer(self):
        story = self.completed()
        self.both(self.replace("backfill", [story.failed_push(
            "backfill_push", "push-3", story.backfill, story.first)], story), "PUSH_UNPROVEN")

    def test_a_failed_push_is_not_repaired_by_a_later_push_without_transfer(self):
        story = self.completed()
        self.both(self.replace("first", [
            story.failed_push("first_push", "push-3", story.first, None, write_status="PUBLISHED",
                              first_error={"stage": "readback", "code": "BASE_ADVANCED_AFTER_PUSH"}),
            story.no_transfer("first_push", "push-4", story.first)], story), "PUSH_UNPROVEN")

    def test_the_facts_of_a_push_that_stops_are_shown_apart(self):
        """AC-15: each fact is what its own source said, and nobody is told to push again."""
        def lost(story):
            reference = story.push("backfill_push", "push-3", story.backfill, story.first)
            del story.upstream["originals"][reference["original"]["location"]]
            return reference

        def failed(**push):
            return lambda story: story.failed_push("backfill_push", "push-3", story.backfill, story.first, **push)

        cases = {
            "the receipt is lost": (lost, (None, None, None, None)),
            "the same version without a proof": (failed(), (
                "UNKNOWN", "final", "RECORDED", "REMOTE_BRANCH_MOVED")),
            "written, a later check failed": (failed(
                write_status="PUBLISHED", first_error={"stage": "readback", "code": "BASE_ADVANCED_AFTER_PUSH"}), (
                "PUBLISHED", "final", "RECORDED", "BASE_ADVANCED_AFTER_PUSH")),
            "transport and ledger both failed": (failed(
                ledger={"status": "FAILED", "code": "LEDGER_WRITE_FAILED"}), (
                "UNKNOWN", "final", "FAILED", "REMOTE_BRANCH_MOVED")),
        }
        for label, (make, (transport, remote, ledger, error)) in cases.items():
            with self.subTest(label):
                story = self.completed()
                self.replace("backfill", [make(story)], story)
                for report in self.both(story, "PUSH_UNPROVEN"):
                    seen = report.as_dict()["pushes"][-1]
                    self.assertEqual((seen["call"], seen["outcome"]), ("push-3", "unproven"))
                    self.assertEqual(seen["transport"], transport)
                    self.assertEqual(seen["remote"], story.backfill if remote else None)
                    self.assertEqual((seen["ledger"] or {}).get("status"), ledger)
                    self.assertEqual((seen["first_error"] or {}).get("code"), error)
                    text = json.dumps(report.as_dict(), ensure_ascii=False)
                    for advice in ("重推", "重新推", "重建", "补签"):
                        self.assertNotIn(advice, text)

    def test_a_receipt_of_something_else(self):
        """Call, project, entry, branch, writer and every commit have to be those of this push."""
        def changed(**change):
            return lambda story: story.push("backfill_push", "push-3", story.backfill, story.first, **change)

        def logged(**change):
            def make(story):
                reference = story.push("backfill_push", "push-3", story.backfill, story.first)
                story.upstream["progress"][-2].update(change)
                return reference
            return make

        def returned(**change):
            def make(story):
                reference = story.push("backfill_push", "push-3", story.backfill, story.first)
                story.upstream["progress"][-1].update(change)
                return reference
            return make

        def borrowed(story):
            return {**story.push("backfill_push", "push-3", story.backfill, story.first), "call": "push-1"}

        cases = {
            "another project": changed(project="other"), "the old entry": changed(operation="git.push.change"),
            "another branch": changed(branch="change/7-other"), "another writer": changed(session="session-x"),
            "another expected commit": changed(expected_head="1" * 40),
            "another pushed commit": changed(pushed_head="1" * 40), "another remote": changed(observed_remote_head="1" * 40),
            "status and code differ": changed(write_status="NOOP"), "no guard": changed(guard_executed=False),
            "another previous commit": changed(previous_head="1" * 40), "a failed status": changed(status="FAILED"),
            "announced for another branch": logged(branch="change/7-other"),
            "announced through another entry": logged(entry="git.push.change"),
            "announced for another project": logged(project="other"),
            "announced for another commit": logged(expected_head="1" * 40),
            "announced on top of something else": logged(previous_head="1" * 40),
            "announced as another step": logged(step="later_push"), "the receipt of another call": borrowed,
            "returned as a failure": returned(outcome="failed"), "returned in another step": returned(step="first_push"),
        }
        for label, make in cases.items():
            with self.subTest(label):
                story = self.completed()
                self.replace("backfill", [make(story)], story)
                self.assert_codes(self.ready(story), "PUSH_UNPROVEN")

    def test_a_backfill_that_did_not_follow_the_first_push_on_the_remote(self):
        story = self.completed()
        older = story.push("backfill_push", "push-3", story.backfill, story.contract)
        self.both(self.replace("backfill", [older], story), "PUSH_UNPROVEN")

    def test_without_the_upstream_log(self):
        """Section 13: this is what a host without the push receipts reports."""
        story = self.completed()
        story.upstream["progress"], story.upstream["originals"] = None, {}
        self.both(story, "H0_UNVERIFIED", "PUSH_UNPROVEN", "PR_UNPROVEN")

    def test_a_log_with_a_gap_proves_nothing(self):
        """What is missing could be the line that withdraws the verification."""
        story = self.completed()
        story.log("withdraw_candidate", "done", round=1)
        story.log("later_push", "started", call="push-9")
        story.upstream["progress"].pop(-2)
        self.both(story, "H0_UNVERIFIED", "PUSH_UNPROVEN", "PR_UNPROVEN")


class S20RequiredChecks(Flow):
    def test_only_the_first_push_has_a_passing_check(self):
        story = self.completed()
        story.upstream["checks"] = [item for item in story.upstream["checks"] if item["commit"] == story.first]
        for report in self.both(story, "CI_MISSING"):
            self.assert_names(report, "CI_MISSING", "ci / verify")

    def test_a_check_that_passed_and_then_failed(self):
        story = self.completed()
        story.check(story.final, "failure")
        self.both(story, "CI_MISSING")

    def test_a_check_that_failed_and_then_passed(self):
        story = self.completed()
        story.check(story.final, "failure")
        story.check(story.final, "success")
        self.both(story)

    def test_the_repository_now_requires_one_more(self):
        story = self.completed()
        story.upstream["required_checks"]["repository"].append("ci / audit")
        for report in self.both(story, "CI_MISSING"):
            self.assert_names(report, "CI_MISSING", "ci / audit")

    def test_the_approval_requires_one_that_the_repository_does_not(self):
        story = self.completed()
        story.body("approval-1")["required_checks"].append("ci / audit")
        self.both(story, "CI_MISSING")

    def test_the_requirement_cannot_be_read_and_nobody_wrote_it_down(self):
        story = self.completed()
        story.upstream["required_checks"]["repository"] = None
        self.both(story, "CI_MISSING")

    def test_the_requirement_was_read_by_a_person(self):
        story = self.completed()
        manual = {"checks": ["ci / verify"], "original": fixture.kept("required-checks.json")}
        story.upstream["required_checks"] = {"repository": None, "manual": manual}
        self.both(story)
        story.upstream["required_checks"] = {"repository": ["ci / verify", "ci / audit"], "manual": manual}
        story.check(story.final, name="ci / audit")
        for report in self.both(story, "CI_MISSING"):
            self.assert_names(report, "CI_MISSING", "冲突")

    def test_a_person_who_read_nothing_is_no_evidence(self):
        story = self.completed()
        story.upstream["required_checks"] = {"repository": None, "manual": {
            "checks": [], "original": fixture.kept("protection.png")}}
        with self.assertRaisesRegex(records.InputError, "上游事实"):
            self.result(story)

    def test_the_checks_cannot_be_read(self):
        story = self.completed()
        story.upstream["checks"] = None
        self.both(story, "CI_MISSING")


class S21Backfill(Flow):
    def backfilled(self, **options):
        story = self.story()
        story.backfill = story.final = story.backfill_of(story.first, **options)
        return story.complete()

    def test_another_file_was_smuggled_in(self):
        story = self.backfilled(files={"receiving/summary.py": "def pending(packages):\n    return 0\n"})
        for report in self.both(story, "BACKFILL_INVALID"):
            self.assert_names(report, "BACKFILL_INVALID", "receiving/summary.py")

    def test_the_address_is_not_this_pull_request(self):
        self.both(self.backfilled(url=f"{REPOSITORY_URL}/pulls/42"), "BACKFILL_INVALID")

    def test_the_status_did_not_become_pr_open(self):
        self.both(self.backfilled(status="approved"), "BACKFILL_INVALID")

    def test_another_line_of_the_summary_changed(self):
        story = self.story()
        text = fixture.backfilled(repository.text(story.first, SUMMARY_PATH)).replace("roles:\n", "confidence: low\nroles:\n")
        story.backfill = story.final = repository.commit({SUMMARY_PATH: text}, [story.first], "回填 PR 地址")
        self.both(story.complete(), "BACKFILL_INVALID")

    def test_a_line_of_the_text_changed(self):
        for line in ("None: None", "status: pr-open", "# 别的标题"):
            with self.subTest(line):
                story = self.story()
                text = fixture.backfilled(repository.text(story.first, SUMMARY_PATH))
                story.backfill = story.final = repository.commit(
                    {SUMMARY_PATH: text.replace("# 分包到货的收货显示", line)}, [story.first], "回填 PR 地址")
                self.both(story.complete(), "BACKFILL_INVALID")

    def test_a_line_separator_hides_no_other_field(self):
        """The front matter is read with every separator Python knows, not only with newlines."""
        for separator in ("\x0c", "\x85", "\u2028"):
            with self.subTest(repr(separator)):
                self.both(self.backfilled(status=f"pr-open{separator}confidence: low"), "BACKFILL_INVALID")

    def test_the_backfill_does_not_follow_the_first_push(self):
        story = self.story()
        between = repository.commit({"receiving/summary.py": "x = 1\n"}, [story.first], "中间的提交")
        story.backfill = story.final = story.backfill_of(between)
        self.both(story.complete(), "BACKFILL_INVALID")

    def test_an_unregistered_commit_after_the_backfill(self):
        story = self.story()
        story.final = repository.commit({"receiving/summary.py": "x = 1\n"}, [story.backfill], "没登记的提交")
        story.complete()
        for report in self.both(story, "UNATTRIBUTED_COMMIT"):
            self.assert_names(report, "UNATTRIBUTED_COMMIT", story.final)

    def test_registered_commits_after_the_backfill(self):
        story = self.story()
        fixed = repository.commit({"receiving/summary.py": "x = 1\n"}, [story.backfill], "修正")
        story.main = story.fetched_main = repository.commit({"README.md": "第二版\n"}, [story.main], "主干前进")
        story.final = repository.merge(fixed, story.main)
        story.add_later(fixed)
        story.add_later(story.final, "push-4", reason="整合主干")
        self.both(story.complete())

    def test_a_registered_commit_without_a_valid_receipt(self):
        story = self.story()
        story.final = repository.commit({"receiving/summary.py": "x = 1\n"}, [story.backfill], "修正")
        story.add_later(story.final)["receipt"] = story.failed_push(
            "later_push", "push-4", story.final, story.backfill)
        self.both(story.complete(), "UNATTRIBUTED_COMMIT")

    def test_a_merge_that_brings_in_something_other_than_main(self):
        story = self.story()
        foreign = repository.commit({"receiving/extra.py": "x = 1\n"}, [story.main], "别处的提交")
        story.final = repository.merge(story.backfill, foreign)
        story.add_later(story.final)
        for report in self.both(story.complete(), "UNATTRIBUTED_COMMIT"):
            self.assert_names(report, "UNATTRIBUTED_COMMIT", foreign)


class S22PullRequest(Flow):
    def test_the_pull_request_is_not_the_recorded_one(self):
        cases = {"another final commit": {"head_commit": "1" * 40}, "closed": {"state": "closed"},
                 "merged": {"state": "closed", "merged": True}, "another number": {"number": 42},
                 "another branch": {"branch": "change/7-other"}, "another target": {"target_branch": "release"}}
        for label, change in cases.items():
            with self.subTest(label):
                story = self.completed()
                story.upstream["pull_request"].update(change)
                self.both(story, "PR_MISMATCH")

    def test_the_pull_request_cannot_be_read(self):
        story = self.completed()
        story.upstream["pull_request"] = None
        self.both(story, "PR_MISMATCH")

    def test_nothing_proves_that_it_is_the_only_one(self):
        def forget(progress):
            progress[:] = [line for line in progress if line["step"] != "create_pull"]

        def unfinished(progress):
            progress[:] = [line for line in progress if (line["step"], line["outcome"]) != ("create_pull", "done")]

        def twice(progress):
            line = next(line for line in progress if (line["step"], line["outcome"]) == ("create_pull", "done"))
            progress.append({**line, "seq": len(progress) + 1, "pr_number": 42})

        for change in (forget, unfinished, twice):
            with self.subTest(change.__name__):
                story = self.completed()
                change(story.upstream["progress"])
                story.renumber()
                self.both(story, "PR_UNPROVEN")


class S23MainAndMerge(Flow):
    def test_main_moved_on(self):
        moved = repository.commit({"README.md": "第二版\n"}, [repository.main], "主干前进")
        for label, fetched, seen in (("everywhere", moved, moved), ("not fetched yet", None, moved),
                                     ("not in the pull request", moved, None)):
            with self.subTest(label):
                story = self.completed()
                story.fetched_main = fetched or story.main
                story.upstream["pull_request"]["base_commit"] = seen or story.main
                self.both(story, "BASE_MOVED")

    def test_main_was_integrated_but_not_fetched_here(self):
        """The commits of main are not mistaken for commits nobody registered."""
        story = self.story()
        story.main = repository.commit({"README.md": "第二版\n"}, [story.main], "主干前进")
        story.final = repository.merge(story.backfill, story.main)
        story.add_later(story.final, reason="整合主干")
        self.both(story.complete(), "BASE_MOVED")

    def test_the_merge_has_a_conflict(self):
        story = self.story()
        story.main = story.fetched_main = repository.commit(
            {"receiving/summary.py": "def pending(packages):\n    return None\n"}, [story.main], "主干改了同一处")
        story.recorded_tree = repository.tree(story.final)
        for report in self.both(story.complete(), "INTEGRATION_NEEDED"):
            self.assert_names(report, "INTEGRATION_NEEDED", "冲突")

    def test_the_merge_gives_another_tree_than_the_final_commit(self):
        story = self.story()
        story.main = story.fetched_main = repository.commit({"README.md": "第二版\n"}, [story.main], "主干前进")
        self.both(story.complete(), "INTEGRATION_NEEDED")

    def test_the_recorded_tree_is_wrong(self):
        story = self.completed()
        story.body("candidate-1")["merge_tree"] = repository.tree(story.main)
        self.both(story, "MERGE_TREE_MISMATCH")

    def test_a_git_object_is_not_there(self):
        with tempfile.TemporaryDirectory() as directory:
            own = Repository(Path(directory) / "repository")
            story = Story(own, SAMPLE_FACTS).complete()
            blob = own.git("rev-parse", f"{story.first}:receiving/summary.py")
            (own.path / ".git/objects" / blob[:2] / blob[2:]).unlink()
            for report in self.both(story, "OBJECT_MISSING"):
                self.assert_names(report, "OBJECT_MISSING", blob)

    def test_a_commit_was_never_fetched(self):
        story = self.completed()
        story.body("candidate-1")["base_commit"] = "1" * 40
        self.both(story, "BASE_MOVED", "OBJECT_MISSING")


class S24ArtifactAndInstance(Flow):
    def test_each_fact_of_the_artifact(self):
        def source(story, body):
            body["source_commit"] = story.first
            return "来源提交"

        def tree(story, body):
            body["source_tree"] = repository.tree(story.main)
            return "源码树"

        def given(path):
            def change(story, body):
                next(item for item in body["inputs"] if item["path"] == path)["sha256"] = sha("changed")
                return path
            return change

        for change in (source, tree, given("deploy/build.sh"), given("requirements.lock"),
                       given("migrations/001_receipt.sql")):
            story = self.completed()
            name = change(story, story.body("artifact-1"))
            with self.subTest(name):
                for report in self.both(story, "ARTIFACT_MISMATCH"):
                    self.assert_names(report, "ARTIFACT_MISMATCH", name)

    def test_an_input_that_was_not_registered(self):
        story = self.completed()
        story.body("artifact-1")["inputs"].pop()
        for report in self.both(story, "ARTIFACT_MISMATCH"):
            self.assert_names(report, "ARTIFACT_MISMATCH", "migrations/001_receipt.sql")

    def test_no_artifact_record(self):
        story = self.story()
        story.approve()
        story.freeze()
        story.propose()
        for fact in story.facts:
            story.calibrate(fact)
        self.assert_codes(self.ready(story), "ARTIFACT_MISMATCH")

    def instance(self, part, name, value, word):
        story = self.completed()
        story.body("run-1")["instance"][part][name] = value
        self.assert_codes(self.ready(story))
        report = self.result(story)
        self.assert_codes(report, "INSTANCE_MISMATCH")
        self.assert_names(report, "INSTANCE_MISMATCH", word)

    def test_the_artifact_inside_the_instance(self):
        self.instance("process", "artifact_sha256", sha("another artifact"), "制品摘要")

    def test_the_account_of_the_instance(self):
        self.instance("process", "account", "somebody", "运行账户")

    def test_the_start_time_of_the_instance(self):
        self.instance("launch", "started_at", "2026-12-24T11:59:00Z", "启动时间")

    def test_the_identity_of_the_instance(self):
        self.instance("process", "instance", "acceptance-2", "实例标识")

    def test_the_times_of_the_run(self):
        """Started, then run, then finished, then recorded."""
        for label, change in {
                "the instance started after the first case": lambda body: [
                    part.update(started_at=fixture.clock("12:06"))
                    for part in (body["instance"]["launch"], body["instance"]["process"])],
                "it ended before it began": lambda body: body.update(finished_at=fixture.clock("12:04")),
                "it was recorded before it ended": lambda body: body.update(finished_at=fixture.clock("12:26"))}.items():
            with self.subTest(label):
                story = self.run_story()
                story.verify()
                change(story.body("run-1"))
                story.show()
                self.assert_names(self.undecided(story, "INSTANCE_MISMATCH"), "INSTANCE_MISMATCH", "时间")

    def test_the_configuration_of_the_instance(self):
        self.instance("process", "config_sha256", fixture.PREVIEW_CONFIG["sha256"], "配置")


class S25WeakEvidence(Flow):
    def test_a_passing_ci_alone(self):
        story = self.story()
        story.approve()
        story.freeze()
        story.propose()
        ready, result = self.ready(story), self.result(story)
        self.assert_codes(ready, "ARTIFACT_MISMATCH", "CALIBRATION_MISSING")
        self.assert_codes(result, "ARTIFACT_MISMATCH", "CALIBRATION_MISSING", "CASE_MISSING", "PREVIEW_MISMATCH",
                          "DECISION_MISSING")
        self.assertEqual((ready.exit_code, result.exit_code, result.verdict), (1, 1, "incomplete"))
        for fact in story.facts:
            self.assert_names(result, "CALIBRATION_MISSING", defect_case(fact))
            self.assert_names(result, "CASE_MISSING", normal_case(fact))

    def test_a_version_the_application_reports_or_a_screenshot_is_no_instance(self):
        for instance in ({"reported_version": "1.4.0"}, {"screenshot": fixture.kept("page.png")}):
            story = self.run_story()
            story.verify(instance=instance)
            with self.subTest(instance=sorted(instance)), self.assertRaisesRegex(records.InputError, "run.instance"):
                story.records_at()


class S26Criteria(Flow):
    def changed(self, files):
        story = self.story()
        story.first = repository.commit({**fixture.FIRST_FILES, **files}, [story.contract], "首推版本")
        story.backfill = story.final = story.backfill_of(story.first)
        return story.complete()

    def test_the_candidate_changed_the_criteria(self):
        easier = criteria_content(SAMPLE_FACTS)
        easier["scenarios"][0]["cases"][0]["expected"] = {"pending": 55}
        for report in self.both(self.changed({CRITERIA_PATH: pretty(easier)}), "CRITERIA_CHANGED"):
            self.assert_names(report, "CRITERIA_CHANGED", CRITERIA_PATH)

    def test_the_candidate_changed_the_driver(self):
        for report in self.both(self.changed({DRIVER_PATH: "print('ok')\n"}), "CRITERIA_CHANGED"):
            self.assert_names(report, "CRITERIA_CHANGED", DRIVER_PATH)

    def test_nothing_was_frozen(self):
        story = self.story()
        story.approve()
        story.propose()
        story.build()
        self.assert_codes(self.ready(story), "CRITERIA_CHANGED")

    def approved_by(self, provider, roles, exception=None, **options):
        story = self.story(roles=roles, **options)
        story.approver = {"approver": "session-review-1", "approver_provider": provider, "exception": exception}
        return story.complete()

    def test_approved_by_the_provider_that_implemented(self):
        self.both(self.approved_by("claude", ("codex", "claude")), "CRITERIA_NOT_INDEPENDENT")

    def test_approved_by_the_provider_that_planned(self):
        self.both(self.approved_by("codex", ("codex", "claude")), "CRITERIA_NOT_INDEPENDENT")

    def test_development_entry_does_not_grant_approval(self):
        for tool in ("antigravity", "kimi"):
            with self.subTest(tool=tool):
                self.both(self.approved_by(tool, ("codex", "cursor")), "CRITERIA_NOT_INDEPENDENT")
                self.both(self.approved_by("codex", (tool, "codex")), "CRITERIA_NOT_INDEPENDENT")
                self.both(self.approved_by("cursor", (tool, tool)))

    def test_both_providers_took_part_and_the_owner_approved_as_an_exception(self):
        self.both(self.approved_by("owner", ("codex", "claude"), "两家都参与过，由负责人本人核定"))

    def test_the_owner_approved_without_saying_that_it_is_an_exception(self):
        self.both(self.approved_by("owner", ("codex", "claude")), "CRITERIA_NOT_INDEPENDENT")

    def test_the_exception_needs_both_providers(self):
        self.both(self.approved_by("owner", ("claude", "claude"), "图省事"), "CRITERIA_NOT_INDEPENDENT")

    def test_another_spelling_is_no_other_provider(self):
        for provider in ("Claude", " claude ", "someone"):
            with self.subTest(provider):
                self.both(self.approved_by(provider, ("claude", "claude")), "CRITERIA_NOT_INDEPENDENT")

    def test_without_bound_roles_nobody_can_tell_who_planned(self):
        self.both(self.approved_by("codex", ("claude", "claude"), bound=False), "CRITERIA_NOT_INDEPENDENT")

    def test_a_role_in_another_spelling_hides_no_participant(self):
        for planner in ("Codex", "someone"):
            with self.subTest(planner):
                self.both(self.approved_by("codex", (planner, "claude")), "CRITERIA_NOT_INDEPENDENT")

    def test_the_implementer_changed_after_the_criteria_were_frozen(self):
        story = self.changed({SUMMARY_PATH: fixture.summary_text("claude", "codex")})
        self.both(story, "CRITERIA_NOT_INDEPENDENT")

    def with_older(self, removed, *, between=False, older=None):
        """The criteria used to hold all seven scenarios; now there are three."""
        story = self.story()
        older = repository.commit({CRITERIA_PATH: older or pretty(criteria_content(FACTS))}, [story.contract], "较早的判据")
        story.complete()
        story.body("criteria-1")["removed"] = removed
        story.freeze("criteria-0", commit=older)
        story.submissions.insert(1, story.submissions.pop())
        if between:
            story.freeze("criteria-between")
            story.submissions.insert(2, story.submissions.pop())
        return story

    GONE = [fact["id"] for fact in FACTS if fact not in SAMPLE_FACTS]

    def test_a_scenario_disappeared_without_a_word(self):
        for report in self.both(self.with_older([]), "SCENARIO_REMOVED"):
            self.assert_names(report, "SCENARIO_REMOVED", *self.GONE)

    def test_every_removal_is_explained(self):
        removed = [{"scenario": name, "case": None, "reason": "移到另一张票"} for name in self.GONE]
        self.both(self.with_older(removed))
        by_case = [{"scenario": fact["id"], "case": case(fact), "reason": "移到另一张票"}
                   for fact in FACTS if fact not in SAMPLE_FACTS for case in (normal_case, defect_case)]
        self.both(self.with_older(by_case))

    def test_one_removal_is_not_explained(self):
        removed = [{"scenario": name, "case": None, "reason": "移到另一张票"} for name in self.GONE[1:]]
        for report in self.both(self.with_older(removed), "SCENARIO_REMOVED"):
            self.assert_names(report, "SCENARIO_REMOVED", self.GONE[0])

    def test_an_older_file_that_was_never_usable_blocks_nothing(self):
        self.both(self.with_older([], older='{"schema": "aisoft-acceptance-criteria/v1"}\n'))

    def test_a_version_in_between_hides_no_removal(self):
        self.both(self.with_older([], between=True), "SCENARIO_REMOVED")


class CriteriaFile(Flow):
    """Section 9: what a criteria file has to look like before anything is judged by it."""

    def refused(self, change):
        value = criteria_content(SAMPLE_FACTS)
        change(value)
        with self.assertRaisesRegex(records.InputError, "判据"):
            checks.parse_criteria(pretty(value).encode())

    def test_the_fixture_is_valid(self):
        self.assertEqual(len(checks.parse_criteria(pretty(criteria_content()).encode())["scenarios"]), 7)

    def test_what_is_refused(self):
        first = lambda value: value["scenarios"][0]["cases"]
        cases = {
            "another schema": lambda value: value.update(schema="aisoft-acceptance-criteria/v2"),
            "a key nobody knows": lambda value: value.update(note="x"),
            "no scenario": lambda value: value.update(scenarios=[]),
            "a scenario without a defect": lambda value: first(value).pop(),
            "a scenario with nothing but defects": lambda value: first(value).pop(0),
            "the same case twice": lambda value: first(value)[1].update(id=normal_case(FACTS[0])),
            "the same scenario twice": lambda value: value["scenarios"].append(value["scenarios"][0]),
            "a defect that only its own assertion can see":
                lambda value: first(value)[1]["observation"].update(id=assertion(FACTS[0])),
            "a defect without a frozen expectation": lambda value: first(value)[1].pop("expected"),
            "a refusal without its reason": lambda value: value["scenarios"][-1]["cases"][0].pop("refusal"),
            "a number with a fraction": lambda value: first(value)[0].update(expected=0.5),
        }
        for label, change in cases.items():
            with self.subTest(label):
                self.refused(change)

    def test_a_malformed_file_is_no_result(self):
        broken = criteria_content(SAMPLE_FACTS)
        broken["scenarios"][0]["cases"].pop()
        story = self.story(criteria=broken).complete()
        with self.assertRaisesRegex(records.InputError, "判据"):
            self.ready(story)

    def test_free_exploration_needs_both_limits(self):
        both = {"exploration_runs": 3, "exploration_minutes": 30}
        for extra, expected in ((both, {"runs": 3, "minutes": 30}), ({}, None), ({"exploration_runs": 3}, None),
                                ({"exploration_minutes": 30}, None)):
            with self.subTest(sorted(extra)):
                story = self.story(criteria=criteria_content(SAMPLE_FACTS, **extra)).complete()
                for report in self.both(story):
                    self.assertEqual(report.as_dict()["exploration"], expected)


class S27Run(Flow):
    def judged(self, *expected, verdict, change=None, **run):
        story = self.run_story()
        story.verify(verdict=verdict, **run)
        story.show()
        if change:
            change(story, story.body("run-1"))
        return self.undecided(story, *expected)

    def test_one_case_is_missing(self):
        report = self.judged("CASE_MISSING", verdict="incomplete", change=lambda story, run: run["results"].pop(1))
        self.assert_names(report, "CASE_MISSING", normal_case(SAMPLE_FACTS[1]))
        self.assertEqual(report.verdict, "incomplete")

    def test_one_case_is_there_twice(self):
        report = self.judged("CASE_DUPLICATE", verdict="incomplete",
                             change=lambda story, run: run["results"].append(run["results"][0]))
        self.assert_names(report, "CASE_DUPLICATE", normal_case(SAMPLE_FACTS[0]))

    def test_a_double_takes_the_place_of_another_case(self):
        def change(story, run):
            run["results"][1] = run["results"][0]
        self.judged("CASE_DUPLICATE", "CASE_MISSING", verdict="incomplete", change=change)

    def test_a_double_does_not_hide_a_failure(self):
        fact = SAMPLE_FACTS[0]
        self.judged("CASE_DUPLICATE", "CASE_FAILED", verdict="fail", change=lambda story, run: run["results"].append(
            story.result(fact, actual=fact["wrong"])))

    def test_a_failure_before_its_double_is_kept_as_well(self):
        fact = SAMPLE_FACTS[0]
        report = self.judged("CASE_DUPLICATE", "CASE_FAILED", verdict="fail", change=lambda story, run: run["results"].insert(
            0, story.result(fact, actual=fact["wrong"])))
        self.assertEqual(self.cases(report)[normal_case(fact)]["failed"], [assertion(fact)])

    def test_a_case_that_the_criteria_do_not_know(self):
        self.judged("CASE_INCONCLUSIVE", verdict="incomplete", change=lambda story, run: run["results"].append(
            {**run["results"][0], "case": "invented"}))

    def test_another_version_of_the_driver(self):
        report = self.judged("RUN_STALE", verdict="pass", driver_sha256=sha("older driver"))
        self.assert_names(report, "RUN_STALE", "驱动")
        self.assertEqual(report.verdict, "incomplete")

    def test_another_artifact_or_other_criteria(self):
        story = self.run_story()
        story.verify(criteria_sha256=sha("older"))
        story.show(criteria_sha256=sha("older"))
        accepted = story.copy()
        accepted.decide()
        self.assertNotIn("没有通过", " ".join(finding.detail for finding in self.result(accepted).findings))
        report = self.undecided(story, "RUN_STALE")
        self.assert_names(report, "RUN_STALE", "判据", "没有重算，记录写的是 pass")
        self.assertEqual((report.verdict, report.as_dict()["run_verdict"]), ("incomplete", None))
        story = self.run_story()
        story.verify(artifact=sha("older artifact"))
        story.show(artifact=sha("older artifact"))
        report = self.undecided(story, "RUN_STALE")
        self.assert_names(report, "RUN_STALE", "制品", "自己的结论是 pass")
        self.assertEqual((report.verdict, report.as_dict()["run_verdict"]), ("incomplete", "pass"))

    def test_a_run_the_developer_wrote(self):
        story = self.run_story()
        story.verify()
        story.submissions[-1]["writer"] = "developer"
        story.show()
        self.assertEqual(self.undecided(story, "SELF_REPORTED").verdict, "incomplete")

    def test_an_exit_code_without_results(self):
        report = self.judged("CASE_MISSING", verdict="incomplete", results=[])
        for fact in SAMPLE_FACTS:
            self.assert_names(report, "CASE_MISSING", normal_case(fact))

    def test_the_recorded_verdict_is_another_one(self):
        self.judged("VERDICT_MISMATCH", verdict="fail")

    def test_a_failure_recorded_as_a_pass(self):
        fact = SAMPLE_FACTS[0]
        self.judged("CASE_FAILED", "VERDICT_MISMATCH", verdict="pass", change=lambda story, run: run["results"].__setitem__(
            0, story.result(fact, actual=fact["wrong"])))

    def second_run(self, first_verdict, first_failure):
        story = self.run_story()
        fact = SAMPLE_FACTS[0]
        story.verify("run-1", first_verdict, results=[
            story.result(fact, actual=fact["wrong"])] + [story.result(other) for other in SAMPLE_FACTS[1:]])
        story.verify("run-2", "pass", first_failure=first_failure)
        story.show()
        return story

    def test_the_first_failure_was_left_out(self):
        report = self.undecided(self.second_run("fail", None), "FIRST_FAILURE_LOST")
        self.assert_names(report, "FIRST_FAILURE_LOST", "run-1")

    def test_the_first_failure_was_kept(self):
        self.assertEqual(self.undecided(self.second_run("fail", "run-1")).verdict, "pass")

    def test_a_first_failure_that_is_not_in_the_records(self):
        report = self.judged("FIRST_FAILURE_LOST", verdict="pass", first_failure="run-0")
        self.assert_names(report, "FIRST_FAILURE_LOST", "run-0")

    def test_a_first_failure_that_was_recorded_as_a_pass(self):
        self.undecided(self.second_run("pass", None), "FIRST_FAILURE_LOST")

    # -- exceptions: only the listed failure of this version, scenario and case --------

    NOTE = {"id": "a-remaining-note", "expected": "shown", "actual": "hidden", "classification": "note-hidden"}

    def excepted(self, *expected, verdict, change=None, results=None, **exception):
        fact = SAMPLE_FACTS[0]
        story = self.run_story()
        story.add("exception", "exception-1", {
            "criteria_sha256": story.digests()["criteria_sha256"], "final_commit": story.final,
            "scenario": fact["id"], "case": normal_case(fact), "assertions": [self.NOTE["id"]],
            "reason": "已知限制，下一版处理", "expires_at": "2027-01-15T00:00:00Z", **exception})
        first = story.result(fact, exception="exception-1")
        first["assertions"].append(self.NOTE)
        story.verify(verdict=verdict, results=[first] + [story.result(other) for other in SAMPLE_FACTS[1:]])
        story.show()
        if change:
            change(story, story.body("run-1"))
        report = self.undecided(story, *expected)
        return report

    def test_only_the_excepted_assertion_failed(self):
        report = self.excepted(verdict="pass")
        self.assertEqual(report.verdict, "pass")
        case = self.cases(report)[normal_case(SAMPLE_FACTS[0])]
        self.assertEqual((case["outcome"], case["exempted"], case["failed"], case["exception"]),
                         ("exempted", ["a-remaining-note"], [], "exception-1"))
        self.assertEqual(report.as_dict()["exceptions"], ["exception-1"])

    def test_another_assertion_failed_as_well(self):
        def change(story, run):
            run["results"][0]["assertions"].append({**self.NOTE, "id": "a-remaining-total"})
        report = self.excepted("CASE_FAILED", verdict="fail", change=change)
        case = self.cases(report)[normal_case(SAMPLE_FACTS[0])]
        self.assertEqual((case["exempted"], case["failed"]), (["a-remaining-note"], ["a-remaining-total"]))

    def test_the_excepted_case_was_not_executed(self):
        self.excepted("CASE_MISSING", verdict="incomplete", change=lambda story, run: run["results"].pop(0))

    def test_an_exception_cannot_stand_in_for_the_assertion_that_catches_the_defect(self):
        """An assertion that fails on the normal version proves nothing about the defect."""
        fact = SAMPLE_FACTS[0]
        self.excepted("ASSERTION_UNPROVEN", verdict="incomplete", assertions=[assertion(fact), self.NOTE["id"]],
                      change=lambda story, run: run["results"][0]["assertions"][0].update(actual=fact["wrong"]))

    def test_an_exempted_assertion_that_passes_only_in_its_own_words_is_no_control(self):
        """The driver's assertion compares two right values, but the case did not get that result."""
        fact = SAMPLE_FACTS[0]
        self.excepted("ASSERTION_UNPROVEN", verdict="incomplete", assertions=[assertion(fact), self.NOTE["id"]],
                      change=lambda story, run: run["results"][0].update(actual=fact["wrong"]))

    def test_an_exception_that_ran_out(self):
        report = self.excepted("EXCEPTION_INVALID", "CASE_FAILED", verdict="fail", expires_at="2026-12-24T17:00:00Z")
        self.assert_names(report, "EXCEPTION_INVALID", "exception-1", "过期")

    def test_an_exception_used_for_something_it_does_not_name(self):
        for change in ({"scenario": SAMPLE_FACTS[1]["id"]}, {"case": normal_case(SAMPLE_FACTS[1])},
                       {"final_commit": "1" * 40}, {"criteria_sha256": sha("older")}):
            with self.subTest(sorted(change)):
                self.excepted("EXCEPTION_INVALID", "CASE_FAILED", verdict="fail", **change)

    def test_an_exception_nobody_signed(self):
        self.excepted("EXCEPTION_INVALID", "CASE_FAILED", verdict="fail",
                      change=lambda story, run: run["results"][0].update(exception="exception-9"))


class S28BusinessFacts(Flow):
    """Seven facts of the receiving desk, one right and one wrong version of each."""

    def test_the_right_versions_pass(self):
        story = self.completed(FACTS)
        report = self.result(story)
        self.assert_codes(report)
        self.assertEqual({case: item["outcome"] for case, item in self.cases(report).items()},
                         {normal_case(fact): "passed" for fact in FACTS})

    def test_each_wrong_version_is_caught_by_the_named_assertion(self):
        for fact in FACTS:
            with self.subTest(fact["id"]):
                story = self.run_story(FACTS)
                self.assert_codes(self.ready(story))  # the calibration caught the defect
                wrong = story.result(fact, actual=fact["wrong"], assertions=[{
                    "id": assertion(fact), "expected": fact["right"], "actual": fact["wrong"],
                    "classification": fact["classification"]}])
                story.verify(verdict="fail", results=[
                    wrong if other is fact else story.result(other) for other in FACTS])
                story.show()
                report = self.undecided(story, "CASE_FAILED")
                self.assert_names(report, "CASE_FAILED", normal_case(fact), assertion(fact))
                self.assertEqual({case: item["failed"] for case, item in self.cases(report).items() if item["failed"]},
                                 {normal_case(fact): [assertion(fact)]})

    def failing(self, number, **changes):
        story = self.run_story()
        story.verify(verdict="fail")
        story.body("run-1")["results"][number].update(changes)
        story.show()
        report = self.undecided(story, "CASE_FAILED")
        self.assertEqual(report.verdict, "fail")
        return report

    def test_a_right_operation_that_fails(self):
        self.assert_names(self.failing(0, refusal="not-allowed"), "CASE_FAILED", normal_case(SAMPLE_FACTS[0]))
        self.failing(0, actual=None)

    def test_a_refusal_that_gives_details_away(self):
        report = self.failing(2, returned=["message", "quantity"])
        self.assert_names(report, "CASE_FAILED", normal_case(SAMPLE_FACTS[2]), "quantity")

    def test_a_refusal_for_another_reason_or_none_at_all(self):
        self.failing(2, refusal="server-error")
        self.failing(2, refusal=None)

    def test_a_promise_that_only_the_text_of_the_spec_makes(self):
        self.assertIn("Spec 正文「标签和换料」", {fact["source"] for fact in FACTS})


class S29Calibration(Flow):
    FACT = SAMPLE_FACTS[0]

    def calibrated(self, *expected, ready=None, verdict="incomplete", **changes):
        """One calibration differs. `ready` names the codes before the run when they are others."""
        story = self.run_story()
        body = story.body("calibration-" + self.FACT["id"])
        body.update(changes)
        before = self.ready(story)
        self.assert_codes(before, *(expected if ready is None else ready))
        story.verify(verdict=verdict)
        story.show()
        report = self.undecided(story, *expected)
        for code in expected:
            self.assert_names(report, code, defect_case(self.FACT))
        return report

    def assertion(self, **changes):
        return {"id": assertion(self.FACT), "expected": self.FACT["right"], "actual": self.FACT["wrong"],
                "classification": self.FACT["classification"], **changes}

    def test_one_calibration_is_missing(self):
        story = self.run_story()
        story.drop("calibration-" + self.FACT["id"])
        self.assert_codes(self.ready(story), "CALIBRATION_MISSING")
        story.verify(verdict="incomplete")
        story.show()
        self.assert_names(self.undecided(story, "CALIBRATION_MISSING"), "CALIBRATION_MISSING", defect_case(self.FACT))

    def test_the_executor_the_sample_data_or_the_environment_changed(self):
        """Before the run only the criteria and the driver can be compared."""
        for name, word in (("executor", "执行器"), ("sample", "样本数据"), ("environment", "环境")):
            with self.subTest(name):
                report = self.calibrated("CALIBRATION_STALE", ready=(), **{name + "_sha256": sha("older " + name)})
                self.assert_names(report, "CALIBRATION_STALE", word)

    def test_the_criteria_or_the_driver_changed(self):
        for name in ("criteria", "driver"):
            with self.subTest(name):
                self.calibrated("CALIBRATION_STALE", **{name + "_sha256": sha("older " + name)})

    def test_an_assumption_no_longer_holds(self):
        report = self.calibrated("CALIBRATION_STALE", ready=(),
                                 assumptions=[{"name": "unit_conversion", "value": "on"}])
        self.assert_names(report, "CALIBRATION_STALE", "unit_conversion")

    def test_an_assumption_with_two_values(self):
        off, on = ({"name": "unit_conversion", "value": value} for value in ("off", "on"))
        for order in ([off, on], [on, off]):
            with self.subTest(run=order):
                story = self.run_story()
                story.verify(verdict="incomplete")
                story.body("run-1")["instance"]["assumptions"] = order
                story.show()
                self.assert_names(self.undecided(story, "CALIBRATION_STALE"), "CALIBRATION_STALE", "unit_conversion")
        report = self.calibrated("CALIBRATION_STALE", assumptions=[off, on])
        self.assert_names(report, "CALIBRATION_STALE", "unit_conversion")
        # Saying the same twice contradicts nothing, and neither does something else the run holds.
        self.calibrated(verdict="pass", assumptions=[off, off])

    def test_the_named_assertion_did_not_fail(self):
        self.calibrated("DEFECT_NOT_CAUGHT", assertions=[self.assertion(actual=self.FACT["right"], classification=None)])
        self.calibrated("DEFECT_NOT_CAUGHT", assertions=[])

    def test_the_failure_has_another_classification(self):
        self.calibrated("DEFECT_NOT_CAUGHT", assertions=[self.assertion(classification="timeout")])

    def test_a_calibration_with_another_expectation_than_the_frozen_one(self):
        """The right value fails against a made-up expectation, and nothing was caught."""
        self.calibrated("DEFECT_NOT_CAUGHT", assertions=[self.assertion(expected={"pending": 0},
                                                                        actual=self.FACT["right"])])

    def test_an_expectation_computed_during_the_normal_run(self):
        """An assertion that compares the system with itself passes on every version."""
        story = self.run_story()
        story.verify(verdict="incomplete")
        story.body("run-1")["results"][0]["assertions"] = [
            self.assertion(expected={"pending": 1}, actual={"pending": 1}, classification=None)]
        story.show()
        self.assert_names(self.undecided(story, "ASSERTION_UNPROVEN"), "ASSERTION_UNPROVEN", assertion(self.FACT))

    def test_the_named_assertion_ran_only_inside_another_case(self):
        """There it has no frozen expectation, so its pass says nothing."""
        story = self.run_story()
        story.verify(verdict="incomplete")
        results = story.body("run-1")["results"]
        results[1]["assertions"] += results[0]["assertions"]
        results[0]["assertions"] = []
        story.show()
        self.assert_names(self.undecided(story, "ASSERTION_UNPROVEN"), "ASSERTION_UNPROVEN", assertion(self.FACT))

    def test_the_named_assertion_never_ran_on_the_normal_version(self):
        story = self.run_story()
        story.verify(verdict="incomplete")
        story.body("run-1")["results"][0]["assertions"] = []
        story.show()
        report = self.undecided(story, "ASSERTION_UNPROVEN")
        self.assert_names(report, "ASSERTION_UNPROVEN", assertion(self.FACT))
        self.assertEqual(self.cases(report)[normal_case(self.FACT)]["outcome"], "passed")

    def test_the_newest_calibration_counts(self):
        story = self.run_story()
        stale = copy.deepcopy(story.body("calibration-" + self.FACT["id"]))
        stale["driver_sha256"] = sha("older driver")
        story.add("calibration", "calibration-again", stale)
        self.assert_codes(self.ready(story), "CALIBRATION_STALE")
        story.submissions.insert(3, story.submissions.pop())
        self.assert_codes(self.ready(story))


class S30Inconclusive(Flow):
    FACT = SAMPLE_FACTS[0]

    def calibration(self, reason, **changes):
        story = self.run_story()
        story.body("calibration-" + self.FACT["id"]).update(changes)
        report = self.ready(story)
        self.assert_codes(report, "CASE_INCONCLUSIVE")
        self.assert_names(report, "CASE_INCONCLUSIVE", defect_case(self.FACT), reason)

    def observed(self, status):
        return {"status": status, "observation": "o-" + self.FACT["id"], "detail": "见原件"}

    def failed(self, identifier):
        return {"id": identifier, "expected": 1, "actual": 2, "classification": self.FACT["classification"]}

    def test_a_calibration_that_did_not_get_that_far(self):
        for reason in ("not-run", "data-missing", "version-mismatch", "permission-denied", "script-crashed"):
            with self.subTest(reason):
                self.calibration(reason, observed_defect=self.observed(reason), assertions=[])

    def test_another_assertion_failed_first(self):
        named = self.failed(assertion(self.FACT))
        self.calibration("other-assertion-failed", assertions=[self.failed("a-page-title"), named])
        self.calibration("other-assertion-failed", assertions=[self.failed("a-page-title")])

    def test_the_named_assertion_failed_but_the_defect_was_not_there(self):
        self.calibration("defect-absent", observed_defect=self.observed("absent"))

    def test_the_defect_was_seen_in_another_way_than_agreed(self):
        self.calibration("defect-absent", observed_defect={**self.observed("present"),
                                                           "observation": assertion(self.FACT)})

    def test_a_case_of_the_run_without_a_result(self):
        for reason in ("not-run", "data-missing", "version-mismatch", "permission-denied", "script-crashed",
                       "other-assertion-failed"):
            with self.subTest(reason):
                story = self.run_story()
                story.verify(verdict="incomplete")
                story.body("run-1")["results"][0].update(status=reason, actual=None, assertions=[])
                story.show()
                report = self.undecided(story, "CASE_INCONCLUSIVE")
                self.assert_names(report, "CASE_INCONCLUSIVE", normal_case(self.FACT), reason)
                self.assertEqual(report.verdict, "incomplete")

    def test_a_failure_next_to_cases_without_a_result(self):
        story = self.run_story(FACTS)
        story.verify(verdict="fail")
        results = story.body("run-1")["results"]
        results[0].update(actual=FACTS[0]["wrong"])
        for number, reason in ((1, "script-crashed"), (2, "data-missing")):
            results[number].update(status=reason, actual=None, assertions=[])
        story.show()
        report = self.undecided(story, "CASE_FAILED", "CASE_INCONCLUSIVE")
        self.assertEqual(report.verdict, "fail")
        seen = {case: (item["outcome"], item["reason"]) for case, item in self.cases(report).items()}
        self.assertEqual([seen[normal_case(fact)] for fact in FACTS[1:4]],
                         [("inconclusive", "script-crashed"), ("inconclusive", "data-missing"), ("passed", None)])
        self.assertEqual(seen[normal_case(FACTS[0])][0], "failed")


class S31Preview(Flow):
    def preview(self, *expected, words=(), change=None):
        story = self.completed()
        if change:
            change(story.body("preview-1"))
        self.assert_codes(self.ready(story))
        report = self.result(story)
        self.assert_codes(report, *expected)
        for code in expected:
            self.assert_names(report, code, *words)

    def test_the_same_artifact_with_its_own_data(self):
        self.preview()

    def test_another_instance(self):
        self.preview("PREVIEW_MISMATCH", words=["实例标识"],
                     change=lambda body: body["instance"]["process"].update(instance="preview-9"))

    def test_another_version(self):
        self.preview("PREVIEW_MISMATCH", words=["制品"],
                     change=lambda body: body["instance"]["process"].update(artifact_sha256=sha("other")))
        self.preview("PREVIEW_MISMATCH", words=["制品"], change=lambda body: body.update(artifact_sha256=sha("other")))
        self.preview("PREVIEW_MISMATCH", words=["判据"], change=lambda body: body.update(criteria_sha256=sha("other")))

    def test_another_configuration_than_the_registered_one(self):
        other = fixture.ACCEPTANCE_CONFIG
        self.preview("PREVIEW_MISMATCH", words=["配置"], change=lambda body: body.update(config=other))
        self.preview("PREVIEW_MISMATCH", words=["配置"],
                     change=lambda body: body["instance"]["process"].update(config_sha256=other["sha256"]))

    def test_another_name_for_the_same_database(self):
        self.preview("PREVIEW_MISMATCH", words=["数据"],
                     change=lambda body: body["data_target"].update(identity="cluster-7001/16384"))

    def test_the_times_of_the_preview(self):
        def started(at):
            def change(body):
                for part in (body["instance"]["launch"], body["instance"]["process"]):
                    part["started_at"] = fixture.clock(at)
            return change
        self.preview("PREVIEW_MISMATCH", words=["时间", "期限"],
                     change=lambda body: body.update(expires_at=fixture.clock("12:29")))
        self.preview("PREVIEW_MISMATCH", words=["期限"], change=lambda body: body.update(expires_at=fixture.clock("12:30")))
        self.preview("PREVIEW_MISMATCH", words=["时间", "入库"], change=started("12:36"))

    def test_no_preview_at_all(self):
        story = self.run_story()
        story.verify()
        self.undecided(story, "PREVIEW_MISMATCH")

    def test_a_new_version_makes_the_old_results_stale(self):
        story = fixture.wrong_version_story(repository)
        report = self.result(story)
        self.assert_codes(report, "RUN_STALE", "DECISION_STALE")
        self.assert_names(report, "RUN_STALE", "候选", "制品")
        self.assert_names(report, "DECISION_STALE", "不是当前版本")
        self.assertNotIn("没有通过", " ".join(finding.detail for finding in report.findings))
        # The version of now has no result, and what the old run showed stays visible.
        self.assertEqual((report.verdict, report.as_dict()["run_verdict"]), ("incomplete", "pass"))
        self.assert_names(report, "RUN_STALE", "自己的结论是 pass")
        # The new version itself may be accepted again, with every case run once more.
        story.drop("decision-1")
        ready = checks.check_ready(story.state(), story.checkout(), story.upstream, story.now, level="formal")
        self.assert_codes(ready)
        story.received.update({"run-2": "14:30", "preview-2": "14:40", "decision-1": "15:00"})
        story.verify("run-2", artifact=sha("artifact 2"), candidate="candidate-2", start="14:00")
        story.show("preview-2", artifact=sha("artifact 2"), candidate="candidate-2", start="14:35")
        story.decide(run="run-2", artifact_sha256=sha("artifact 2"))
        self.assert_codes(self.result(story))


class S32Decision(Flow):
    def test_no_decision(self):
        story = self.run_story()
        story.verify()
        story.show()
        report = self.undecided(story)
        self.assertEqual((report.exit_code, report.as_dict()["signable"]), (1, True))

    def test_only_a_deferral(self):
        story = self.run_story()
        story.verify()
        story.show()
        story.decide(outcome="defer")
        self.assert_codes(self.result(story), "DECISION_MISSING")

    def test_a_failed_run_was_accepted(self):
        story = self.run_story()
        story.verify(verdict="fail")
        story.body("run-1")["results"][0]["actual"] = SAMPLE_FACTS[0]["wrong"]
        story.show()
        story.decide()
        report = self.result(story)
        self.assert_codes(report, "CASE_FAILED", "DECISION_STALE")
        self.assertFalse(report.as_dict()["signable"])

    def test_a_diagnostic_conclusion_was_accepted(self):
        self.assert_codes(self.result(self.completed(), level="diagnostic"), "DECISION_STALE")

    def test_returned_after_the_acceptance(self):
        for outcome in ("return", "defer", "terminate"):
            with self.subTest(outcome):
                story = self.completed()
                story.decide("decision-2", outcome)
                self.assert_codes(self.result(story), "DECISION_STALE")

    def test_revoked_after_the_acceptance(self):
        story = self.completed()
        story.add("revocation", "revocation-1", {"approval": "approval-1", "actions": ["all"], "reason": "停止"})
        self.assert_codes(self.result(story), "DECISION_STALE", "REVOKED")

    def test_a_new_approval_does_not_bring_a_revoked_acceptance_back(self):
        for actions in (["all"], ["verify"]):
            with self.subTest(actions):
                story = self.completed()
                story.add("revocation", "revocation-1",
                          {"approval": "approval-1", "actions": actions, "reason": "停止"})
                story.approve("approval-2")
                self.assert_codes(self.result(story), "DECISION_STALE")

    def test_closing_the_preview_afterwards_changes_nothing(self):
        story = self.completed()
        story.add("revocation", "revocation-1", {"approval": "approval-1", "actions": ["preview"], "reason": "试用结束"})
        self.assert_codes(self.result(story))

    def test_the_decision_names_something_else(self):
        for name, value in (("final_commit", "1" * 40), ("merge_tree", "1" * 40), ("artifact_sha256", sha("other"))):
            with self.subTest(name):
                story = self.completed()
                story.body("decision-1")[name] = value
                self.assert_codes(self.result(story), "DECISION_STALE")

    def test_accepted_before_the_run_was_recorded(self):
        """A minute earlier is within what the clock may drift, so only this comparison sees it."""
        story = self.run_story()
        story.verify()
        story.show(start="12:20")
        story.decide()
        story.received.update({"preview-1": "12:26", "decision-1": "12:24"})
        report = self.result(story)
        self.assert_codes(report, "DECISION_STALE")
        self.assert_names(report, "DECISION_STALE", "入库")
        self.assertNotIn("授权不成立", " ".join(finding.detail for finding in report.findings))

    def test_an_older_run_was_accepted(self):
        story = self.run_story()
        story.verify()
        story.verify("run-2")
        story.show()
        story.decide(run="run-1")
        self.assert_codes(self.result(story), "DECISION_STALE")


class InnerStructure(Flow):
    """What used to be open in the type table of T01 now has a fixed shape."""

    PLACES = (
        ("candidate-1", ("first_push_evidence",)), ("candidate-1", ("first_push_evidence", "original")),
        ("candidate-1", ("push_receipts",)), ("candidate-1", ("push_receipts", "first", 0)),
        ("candidate-1", ("later_commits", 0)), ("artifact-1", ("inputs", 0)),
        ("calibration-remaining", ("assumptions", 0)), ("calibration-remaining", ("observed_defect",)),
        ("calibration-remaining", ("assertions", 0)), ("calibration-remaining", ("evidence",)),
        ("run-1", ("instance",)), ("run-1", ("instance", "launch")), ("run-1", ("instance", "process")),
        ("run-1", ("instance", "database")), ("run-1", ("results", 0)), ("run-1", ("results", 0, "assertions", 0)),
        ("preview-1", ("config",)), ("preview-1", ("instance",)), ("preview-1", ("data_target",)),
        ("preview-1", ("reset_basis",)),
    )

    def complete(self):
        story = self.story()
        story.final = repository.commit({"receiving/summary.py": "x = 1\n"}, [story.backfill], "修正")
        story.add_later(story.final)
        return story.complete()

    def test_an_unknown_key_is_refused_everywhere(self):
        story = self.complete()
        story.records_at()
        for identifier, path in self.PLACES:
            with self.subTest(identifier=identifier, path=path):
                body = copy.deepcopy(story.body(identifier))
                place = body
                for step in path:
                    place = place[step]
                place["note"] = "x"
                kind = identifier.split("-")[0]
                with self.assertRaisesRegex(records.InputError, kind + "." + path[0]):
                    records.check(records.KINDS[kind]["body"], body, kind)

    def test_nothing_is_left_open(self):
        def entries(spec):
            if isinstance(spec, str):
                yield spec
            elif isinstance(spec, dict):
                for item in spec.values():
                    yield from entries(item)
            else:
                for item in (spec[2].values() if spec[0] == "by" else spec):
                    if not isinstance(item, str) or item not in ("null", "some", "map"):
                        yield from entries(item)

        for kind, entry in records.KINDS.items():
            with self.subTest(kind):
                self.assertNotIn("any", set(entries(entry["body"])))

    def test_a_business_value_is_short_and_flat(self):
        for value in (None, True, 5, "1003", ["1003", 5], {"pending": 50, "note": None}):
            with self.subTest(good=value):
                records.check("value", value, "x")
        for value in (1.5, "x" * 501, [["1003"]], {"a": {"b": 1}}, {"A": 1}, ["x"] * 101):
            with self.subTest(bad=str(value)[:20]), self.assertRaises(records.InputError):
                records.check("value", value, "x")


class Samples(Flow):
    """The four sample files. This table was written before the checks existed."""

    EXPECTED = {
        # name: (ready, result, verdict)
        "normal": ((), (), "pass"),
        "wrong-version": ((), ("RUN_STALE", "DECISION_STALE"), "incomplete"),
        "missing": (("PUSH_UNPROVEN", "CI_MISSING", "ARTIFACT_MISMATCH", "CALIBRATION_MISSING"),
                    ("PUSH_UNPROVEN", "CI_MISSING", "ARTIFACT_MISMATCH", "CALIBRATION_MISSING", "CASE_MISSING",
                     "PREVIEW_MISMATCH", "DECISION_MISSING"), "incomplete"),
        "compound-failure": (("PUSH_UNPROVEN",), ("PUSH_UNPROVEN", "CASE_FAILED", "CASE_INCONCLUSIVE",
                                                  "PREVIEW_MISMATCH", "DECISION_MISSING"), "fail"),
    }

    def test_the_names(self):
        self.assertEqual(set(checks.SAMPLES), set(self.EXPECTED))
        self.assertEqual({path.stem for path in SAMPLE_DIRECTORY.glob("*.json")}, set(self.EXPECTED))

    def entry(self, *arguments, cwd):
        return subprocess.run((sys.executable, "-B", "-m", "aisoft_loop.cli", *arguments), cwd=cwd, capture_output=True,
                              text=True, env={"PATH": os.environ["PATH"], "PYTHONPATH": str(ROOT / "codex/runtime")})

    def test_each_sample_leads_to_its_conclusion(self):
        for name, (ready, result, verdict) in self.EXPECTED.items():
            for stage, codes in (("ready", ready), ("result", result)):
                with self.subTest(name, stage=stage), tempfile.TemporaryDirectory() as directory:
                    seen = self.entry("acceptance-" + stage, "--sample", name, cwd=directory)
                    self.assertEqual((seen.returncode, seen.stderr), (1, ""))
                    value = json.loads(seen.stdout)
                    self.assertEqual(sorted({item["code"] for item in value["current"]}), sorted(codes))
                    self.assertEqual((value["level"], value["missing"]), ("diagnostic", ["site-source"]))
                    self.assertEqual(value["verdict"], verdict if stage == "result" else None)
                    self.assertEqual(list(Path(directory).iterdir()), [])

    def test_the_compound_failure_keeps_its_facts_apart(self):
        with tempfile.TemporaryDirectory() as directory:
            value = json.loads(self.entry("acceptance-result", "--sample", "compound-failure", cwd=directory).stdout)
        last = value["pushes"][-1]
        self.assertEqual((last["transport"], last["ledger"]["status"], last["first_error"]["stage"]),
                         ("UNKNOWN", "FAILED", "transport"))
        self.assertEqual([item["outcome"] for item in value["cases"]], ["failed", "passed", "inconclusive"])

    def test_the_files_are_what_the_fixture_describes(self):
        """Keys, signatures and the digests behind them are new every time; nothing else is."""
        for name in self.EXPECTED:
            with self.subTest(name):
                stored = json.loads((SAMPLE_DIRECTORY / f"{name}.json").read_text(encoding="utf-8"))
                with tempfile.TemporaryDirectory() as directory:
                    story, value = fixture.sample_value(name, Repository(Path(directory) / "repository"))
                self.assertEqual({key: stored[key] for key in stored if key not in ("records", "signers")}, value)
                plain = [{key: item[key] for key in item if key not in ("signature", "seal", "prev")}
                         for item in stored["records"]]
                self.assertEqual(plain, [{key: record.data[key] for key in record.data
                                          if key not in ("signature", "seal", "prev")} for record in story.records_at()])

    def test_a_damaged_sample_is_refused(self):
        value = json.loads((SAMPLE_DIRECTORY / "normal.json").read_text(encoding="utf-8"))
        changes = {
            "a record": lambda copied: copied["records"][2]["body"].update(pr_number=99),
            "a file of a commit": lambda copied: copied["repository"]["commits"][0]["files"].update({"README.md": ["x"]}),
            "a key": lambda copied: copied.update(note="x"),
        }
        for label, change in changes.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as directory:
                copied = copy.deepcopy(value)
                change(copied)
                (Path(directory) / "normal.json").write_text(pretty(copied), encoding="utf-8")
                with patch.object(checks, "SAMPLE_DIRECTORY", Path(directory)):
                    if label == "a record":
                        with checks.open_sample("normal", "result") as sample:
                            chain = records.read_chain(sample, sample.project, sample.issue, sample.signers)
                        self.assertEqual([item.code for item in chain.findings], ["SIGNATURE_INVALID"])
                    else:
                        with self.assertRaisesRegex(records.InputError, "样例"), checks.open_sample("normal", "result"):
                            pass

    def test_a_sample_is_chosen_by_name_only(self):
        for name in ("../independent-acceptance/normal", "other"):
            with self.subTest(name), tempfile.TemporaryDirectory() as directory:
                self.assertEqual(self.entry("acceptance-ready", "--sample", name, cwd=directory).returncode, 2)


class Entries(Flow):
    """The two internal entries against a real store, up to the owner's decision."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        own = Repository(self.root / "repository")
        story = self.flow = Story(own, SAMPLE_FACTS)
        story.policy = sha((ROOT / "skills/aisoft-platform/references/route-policy.md").read_bytes())
        story.approve(expires_at="2999-01-01T00:00:00Z")
        story.freeze()
        story.propose()
        story.build()
        for fact in story.facts:
            story.calibrate(fact)
        story.verify()
        story.show()
        fixture.signed(story, self.root)
        own.show(story.final)
        own.git("remote", "add", "origin", REPOSITORY_URL + ".git")
        own.git("update-ref", "refs/remotes/origin/main", story.main)
        self.site = self.root / "site"
        self.site.mkdir()
        (self.root / "allowed_signers").rename(self.site / "allowed_signers")
        self.write("site/site.json", {
            "schema": records.SITE_SCHEMA, "keeper_account": "nobody", "records": str(self.root / "records.git"),
            "heads": str(self.root / "heads"),
            "projects": [{"project": PROJECT, "repository": REPOSITORY_URL, "evidence": "site/check-1",
                          "bundle_versions": ["1.0.0"]}]})
        self.write("host-access-broker.json", {"projects": [{"project_id": PROJECT, "repository": "goods-receipt"}]})
        self.write("gitea-governance.json", {"base_url": "http://gitea.example.test", "owner": "owner"})
        self.write("upstream.json", story.upstream)

    def write(self, name, value):
        (self.root / name).write_text(pretty(value), encoding="utf-8")

    def entry(self, stage):
        result = Samples.entry(
            self, "acceptance-" + stage, str(ISSUE), "--repo", str(self.flow.repository.path), "--target-ref",
            "refs/remotes/origin/main", "--site", str(self.site), "--registry", str(self.root), "--upstream",
            str(self.root / "upstream.json"), cwd=self.root)
        return result.returncode, json.loads(result.stdout) if result.stdout else None, result.stderr

    def test_the_result_waits_for_the_decision(self):
        code, value, error = self.entry("result")
        self.assertEqual((code, error), (1, ""))
        self.assertEqual([item["code"] for item in value["current"]], ["DECISION_MISSING"])
        self.assertEqual((value["level"], value["verdict"], value["stage"]), ("diagnostic", "pass", "result"))
        self.assertEqual(value["current"][0]["by"], "owner")
        code, value, error = self.entry("ready")
        self.assertEqual((code, value["current"], value["level"], error), (1, [], "diagnostic", ""))

    def test_upstream_facts_that_changed_change_the_answer(self):
        self.flow.upstream["pull_request"]["state"] = "closed"
        self.write("upstream.json", self.flow.upstream)
        code, value, _ = self.entry("ready")
        self.assertEqual((code, [item["code"] for item in value["current"]]), (1, ["PR_MISMATCH"]))

    def test_what_cannot_be_judged_ends_with_2(self):
        spoil = {
            "upstream facts nobody can read": lambda: self.write("upstream.json", {"schema": "x"}),
            "no upstream facts": (self.root / "upstream.json").unlink,
        }
        for label, change in spoil.items():
            with self.subTest(label):
                change()
                code, value, error = self.entry("ready")
                self.assertEqual((code, value), (2, None))
                self.assertIn("acceptance", error)

    def test_a_store_that_cannot_be_trusted_ends_with_2(self):
        (self.root / "heads" / PROJECT / str(ISSUE)).write_text("{}\n")
        code, value, _ = self.entry("result")
        self.assertEqual((code, [item["code"] for item in value["current"]]), (2, ["TAIL_UNCONFIRMED"]))

    def test_a_declared_issue_in_a_project_that_is_not_enabled_gets_a_diagnosis(self):
        site = json.loads((self.site / "site.json").read_text())
        self.write("site/site.json", {**site, "projects": []})
        code, value, error = self.entry("ready")
        self.assertEqual((code, value["current"], value["level"], error), (1, [], "diagnostic", ""))
        self.assertIn("enabled-version", value["missing"])

    def test_an_issue_without_a_declaration_is_not_enabled(self):
        plain = fixture.summary_text().replace("acceptance:\n  mode: independent\n  criteria: acceptance/criteria.json\n", "")
        own = self.flow.repository
        own.show(own.commit({SUMMARY_PATH: plain}, [self.flow.final], "去掉声明"))
        (self.root / "heads" / PROJECT / str(ISSUE)).unlink()
        own_store = self.root / "records.git"
        subprocess.run(("git", "-C", str(own_store), "update-ref", "-d", f"refs/heads/{PROJECT}/{ISSUE}"), check=True)
        code, value, error = self.entry("ready")
        self.assertEqual((code, value), (2, None))
        self.assertIn("没有启用", error)


class Merged(Flow):
    """The third point in time: the owner accepted, and the pull request was merged."""

    def accepted(self, **options):
        return self.completed(**options)

    def merge_commit(self, story, parents=None, files=None, tree=None):
        parents = [story.main, story.final] if parents is None else parents
        merged = story.repository.commit(files or {}, parents, "合并 PR 41", tree=tree or story.merged())
        story.fetched_main = merged
        return merged

    def complete(self, story, merge, level="formal", now="2026-12-24T20:00:00Z", originals=None, **pull):
        chain = records.Chain(PROJECT, ISSUE, None, story.records_at(), (), "confirmed")
        originals = originals or (story.upstream["progress"], story.upstream["originals"])
        merged = {"number": PR_NUMBER, "commit": merge, "head": story.final, "branch": BRANCH, "target_branch": "main",
                  **pull}
        return checks.check_complete(chain, story.checkout(), merged, now, level=level, originals=originals)


class S39Merge(Merged):
    def test_an_ordinary_merge_commit(self):
        story = self.accepted()
        report = self.complete(story, self.merge_commit(story))
        self.assert_codes(report)
        self.assertEqual(report.verdict, "pass")
        self.assertIsNone(checks.terminal_reason(report))

    def test_every_other_way_to_merge(self):
        story = self.accepted()
        moved = story.repository.commit({"NOTES.md": "主干另一笔\n"}, [story.main], "主干")
        squash = self.merge_commit(story, [story.main])
        ways = {
            "parents in the other order": [story.final, story.main],
            "another first parent": [moved, story.final],
            "squash or rebase": None,
            "fast forward": "final",
        }
        for label, parents in ways.items():
            with self.subTest(label):
                merge = squash if parents is None else story.final if parents == "final" \
                    else self.merge_commit(story, parents)
                report = self.complete(story, merge)
                self.assert_codes(report, "MERGE_MISMATCH")
                self.assertEqual(checks.terminal_reason(report), "acceptance-tree-mismatch")

    def test_the_merged_tree_is_another_one(self):
        story = self.accepted()
        merge = self.merge_commit(story, files={"receiving/extra.py": "x = 1\n"})
        report = self.complete(story, merge)
        self.assert_codes(report, "MERGE_MISMATCH")
        self.assertIn("文件树", " ".join(finding.detail for finding in report.findings))

    def test_an_approval_that_ran_out_afterwards(self):
        story = self.accepted()
        story.body("approval-1")["expires_at"] = "2026-12-25T00:00:00Z"
        self.assert_codes(self.complete(story, self.merge_commit(story), now="2027-03-01T00:00:00Z"))

    def test_an_approval_that_had_run_out_at_the_decision(self):
        story = self.accepted()
        story.body("approval-1")["expires_at"] = "2026-12-24T09:00:00Z"
        report = self.complete(story, self.merge_commit(story))
        self.assertIn("EXPIRED", self.codes(report))
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_revoked_after_the_merge(self):
        for actions in (["all"], ["verify"]):
            with self.subTest(actions):
                story = self.accepted()
                story.add("revocation", "revocation-1",
                          {"approval": "approval-1", "actions": actions, "reason": "停止"})
                report = self.complete(story, self.merge_commit(story))
                self.assert_codes(report, "REVOKED", "DECISION_STALE")
                self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_closing_the_preview_afterwards_changes_nothing(self):
        story = self.accepted()
        story.add("revocation", "revocation-1", {"approval": "approval-1", "actions": ["preview"], "reason": "试用结束"})
        self.assert_codes(self.complete(story, self.merge_commit(story)))

    def test_revoked_and_then_approved_again(self):
        story = self.accepted()
        story.add("revocation", "revocation-1", {"approval": "approval-1", "actions": ["all"], "reason": "停止"})
        story.approve("approval-2")
        report = self.complete(story, self.merge_commit(story))
        self.assert_codes(report, "DECISION_STALE")
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_a_commit_after_the_backfill_that_nobody_accounts_for(self):
        story = self.story()
        story.final = story.repository.commit({"receiving/extra.py": "x = 1\n"}, [story.backfill], "没登记的一笔")
        report = self.complete(story.complete(), self.merge_commit(story))
        self.assert_codes(report, "UNATTRIBUTED_COMMIT")
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_without_the_originals_nothing_shows_what_was_pushed(self):
        story = self.accepted()
        report = self.complete(story, self.merge_commit(story), originals=(None, {}))
        self.assert_codes(report, "H0_UNVERIFIED", "PUSH_UNPROVEN", "PR_UNPROVEN")
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_what_was_merged_is_not_the_pull_request_of_the_candidate(self):
        story = self.accepted()
        merge = self.merge_commit(story)
        for label, change in {"编号": {"number": PR_NUMBER + 1}, "分支": {"branch": "change/7-other"},
                              "最终提交": {"head": story.first}, "目标分支": {"target_branch": "release"}}.items():
            with self.subTest(label):
                report = self.complete(story, merge, **change)
                self.assert_codes(report, "PR_MISMATCH")
                self.assert_names(report, "PR_MISMATCH", label)
                self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_a_second_pull_request_was_created(self):
        """Reading one by its number never shows that there is another one."""
        story = self.accepted()
        story.log("create_pull", "started", call="pull-2")
        story.log("create_pull", "done", call="pull-2", pr_number=PR_NUMBER + 1)
        self.assert_codes(self.result(story), "PR_UNPROVEN")
        report = self.complete(story, self.merge_commit(story))
        self.assert_codes(report, "PR_UNPROVEN")
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_without_an_acceptance(self):
        story = self.accepted()
        story.drop("decision-1")
        report = self.complete(story, self.merge_commit(story))
        self.assert_codes(report, "DECISION_MISSING")
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")
        story.decide(outcome="defer")
        self.assert_codes(self.complete(story, self.merge_commit(story)), "DECISION_MISSING")

    def test_returned_after_the_acceptance(self):
        story = self.accepted()
        story.decide("decision-2", "return")
        report = self.complete(story, self.merge_commit(story))
        self.assert_codes(report, "DECISION_STALE")
        self.assertEqual(checks.terminal_reason(report), "acceptance-undecided")

    def test_the_contract_is_another_one(self):
        story = self.accepted()
        story.body("approval-1")["spec_sha256"] = sha("another spec")
        report = self.complete(story, self.merge_commit(story))
        self.assertIn("CONTRACT_CHANGED", self.codes(report))
        self.assertEqual(checks.terminal_reason(report), "acceptance-declaration-changed")

    def test_a_merge_commit_that_is_not_there(self):
        story = self.accepted()
        report = self.complete(story, "1" * 40)
        self.assert_codes(report, "OBJECT_MISSING")

    def test_the_clock_is_behind_the_records(self):
        story = self.accepted()
        report = self.complete(story, self.merge_commit(story), now="2026-12-24T09:00:00Z")
        self.assert_codes(report, "CLOCK_UNTRUSTED")
        self.assertEqual(checks.terminal_reason(report), "acceptance-records-unavailable")


class S39OneJudgement(Merged):
    """Whether an acceptance counts does not depend on who asks: the result before the merge
    and the check after it agree on what the owner approved, withdrew and approved again."""

    def revoke(self, story, approval="approval-1", *actions):
        count = sum(item["kind"] == "revocation" for item in story.submissions)
        story.add("revocation", f"revocation-{count + 1}", {
            "approval": approval, "actions": list(actions or ("all",)), "reason": "停止"})

    def judged(self, story):
        """(codes of the result, codes after the merge), in this order: merging moves the main line."""
        result = self.result(story)
        return self.codes(result), self.codes(self.complete(story, self.merge_commit(story)))

    def test_an_acceptance_that_ended_stays_ended(self):
        def later_one_revoked(story):
            story.approve("approval-2")
            self.revoke(story, "approval-2")
            story.approve("approval-3")

        def later_verify_revoked(story):
            story.approve("approval-2")
            self.revoke(story, "approval-2", "verify")
            story.approve("approval-3")

        def older_one_revoked(story):
            story.approve("approval-2")
            self.revoke(story, "approval-1")

        def same_one_revoked(story):
            self.revoke(story)
            story.approve("approval-2")

        for change in (later_one_revoked, later_verify_revoked, older_one_revoked, same_one_revoked):
            with self.subTest(change.__name__):
                story = self.accepted()
                change(story)
                self.assertEqual(self.judged(story), (["DECISION_STALE"], ["DECISION_STALE"]))

    def test_accepted_without_a_valid_approval(self):
        def revoked(story):
            self.revoke(story)

        def verify_revoked(story):
            self.revoke(story, "approval-1", "verify")

        def ran_out(story):
            story.body("approval-1")["expires_at"] = fixture.clock("12:50")

        def verify_ran_out(story):
            story.body("approval-1")["grants"]["verify"]["expires_at"] = fixture.clock("12:50")

        for change in (revoked, verify_revoked, ran_out, verify_ran_out):
            with self.subTest(change.__name__):
                story = self.accepted()
                story.drop("decision-1")
                change(story)
                story.decide()
                story.approve("approval-2")
                result, complete = self.judged(story)
                self.assertEqual(result, ["DECISION_STALE"])
                self.assertIn("DECISION_STALE", complete)

    def test_accepted_under_an_approval_that_does_not_cover_the_candidate(self):
        """Another approval that fits comes later. It allows new work, not the old decision."""
        for label, changes, code in (
                ("another contract", {"spec_sha256": sha("another spec")}, "CONTRACT_CHANGED"),
                ("fewer files", {"paths": ["acceptance/", "deploy/", "receiving/", fixture.DOCS]},
                 "PATH_OUTSIDE_GRANT")):
            with self.subTest(label):
                story = self.accepted()
                story.drop("decision-1")
                story.approve("approval-2", **changes)
                story.decide()
                story.approve("approval-3")
                self.assertEqual(self.judged(story), (["DECISION_STALE"], sorted(["DECISION_STALE", code])))

    def test_creations_that_do_not_pair_up(self):
        """Every creation has a call of its own: it starts, it is done, in one session."""
        def created(progress):
            return [line for line in progress if line["step"] == "create_pull"]

        def another_session_with_the_same_call(progress):
            progress.append({**created(progress)[0], "session": "session-dev-2"})

        def no_call_at_all(progress):
            progress.append({**created(progress)[0], "session": "session-dev-2"})
            for line in created(progress):
                del line["call"]

        def done_before_it_started(progress):
            first = progress.index(created(progress)[0])
            progress[first:first + 2] = reversed(progress[first:first + 2])

        def finished_by_another_session(progress):
            created(progress)[1]["session"] = "session-dev-2"

        def done_twice(progress):
            progress.append(dict(created(progress)[1]))

        def the_call_of_a_push(progress):
            for line in created(progress):
                line["call"] = "push-1"

        for change in (another_session_with_the_same_call, no_call_at_all, done_before_it_started,
                       finished_by_another_session, done_twice, the_call_of_a_push):
            with self.subTest(change.__name__):
                story = self.accepted()
                change(story.upstream["progress"])
                story.renumber()
                self.assertEqual(self.judged(story), (["PR_UNPROVEN"], ["PR_UNPROVEN"]))

    def test_an_acceptance_that_still_counts(self):
        def approved_again(story):
            story.approve("approval-2")

        def preview_closed(story):
            self.revoke(story, "approval-1", "preview")

        def accepted_again(story):
            self.revoke(story)
            story.approve("approval-2")
            story.decide("decision-2")

        def approved_wrongly_in_between(story):
            story.drop("decision-1")
            story.approve("approval-2", spec_sha256=sha("another spec"))
            story.approve("approval-3")
            story.decide()

        for change in (approved_again, preview_closed, accepted_again, approved_wrongly_in_between):
            with self.subTest(change.__name__):
                story = self.accepted()
                change(story)
                self.assertEqual(self.judged(story), ([], []))


class S35Terminal(Merged):
    """What the terminal tool makes of the check, and the owner's way out."""

    def test_a_diagnostic_conclusion_is_never_accepted(self):
        story = self.accepted()
        report = self.complete(story, self.merge_commit(story), level="diagnostic")
        self.assertEqual(checks.terminal_reason(report), "acceptance-diagnostic-only")

    def settle(self, story, merge, **changes):
        story.add("settlement", "settlement-1", {
            "merge_commit": merge, "merge_tree": story.repository.tree(merge), "original_commit": story.final,
            "reason": "负责人处置", "allow_terminal": True, **changes})
        return records.derive(records.Chain(PROJECT, ISSUE, None, story.records_at(), (), "confirmed"))

    def settled(self, state, story, merge):
        return checks.settlement_for(state, merge, story.repository.tree(merge), story.final)

    def test_a_settlement_that_allows_the_terminal_label(self):
        story = self.accepted()
        merge = self.merge_commit(story, [story.main])
        state = self.settle(story, merge)
        self.assertEqual(self.settled(state, story, merge).id, "settlement-1")

    def test_a_settlement_that_does_not_allow_it_or_names_something_else(self):
        story = self.accepted()
        merge = self.merge_commit(story, [story.main])
        for changes in ({"allow_terminal": False}, {"merge_commit": "1" * 40}, {"merge_tree": "1" * 40},
                        {"original_commit": "1" * 40}):
            with self.subTest(changes):
                copy_ = story.copy()
                self.assertIsNone(self.settled(self.settle(copy_, merge, **changes), copy_, merge))

    def test_the_newest_settlement_counts(self):
        story = self.accepted()
        merge = self.merge_commit(story, [story.main])
        self.settle(story, merge)
        story.add("settlement", "settlement-2", {
            "merge_commit": merge, "merge_tree": story.repository.tree(merge), "original_commit": story.final,
            "reason": "改主意", "allow_terminal": False})
        state = records.derive(records.Chain(PROJECT, ISSUE, None, story.records_at(), (), "confirmed"))
        self.assertIsNone(self.settled(state, story, merge))


class LiveAnswers:
    """What the site broker and the project access entry would answer, as files a mock serves."""

    OPERATIONS = ("gitea.pull.read", "gitea.commit.status.read", "gitea.protection.read")

    @staticmethod
    def pull(story, **changes):
        return {"number": PR_NUMBER, "html_url": PR_URL, "state": "open", "merged": False,
                "merge_commit_sha": None, "head": {"ref": BRANCH, "sha": story.final},
                "base": {"ref": "main", "sha": story.main}, **changes}

    @staticmethod
    def status(story, state="success", **changes):
        return {"sha": story.final, "total_count": 1, "statuses": [
            {"id": 7, "context": fixture.CHECK, "status": state, "updated_at": "2026-12-24T19:00:00+08:00"}],
            **changes}

    @staticmethod
    def protection(**changes):
        return {"enable_status_check": True, "status_check_contexts": [fixture.CHECK], **changes}


class World:
    """One signed normal story, built once; a test gets its own copy of everything."""

    DECIDED = True
    REGISTERED = {"project": PROJECT, "repository": REPOSITORY_URL, "evidence": "site/check-1",
                  "bundle_versions": ["1.0.0"]}

    @classmethod
    def setUpClass(cls):
        cls._directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._directory.cleanup)
        cls.template = Path(cls._directory.name).resolve() / "template"
        cls.template.mkdir()
        own = Repository(cls.template / "repository")
        story = cls.story = Story(own, SAMPLE_FACTS)
        story.policy = sha((ROOT / "skills/aisoft-platform/references/route-policy.md").read_bytes())
        story.approve(expires_at="2999-01-01T00:00:00Z")
        story.freeze()
        story.propose()
        story.build()
        for fact in story.facts:
            story.calibrate(fact)
        story.verify()
        story.show()
        if cls.DECIDED:
            story.decide()
        fixture.signed(story, cls.template)
        own.show(story.final)
        own.git("remote", "add", "origin", REPOSITORY_URL + ".git")
        own.git("update-ref", "refs/remotes/origin/main", story.main)

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / "world"
        shutil.copytree(self.template, self.root, symlinks=True)
        self.repo = self.root / "repository"
        self.site = self.root / "site"
        self.site.mkdir()
        (self.root / "allowed_signers").rename(self.site / "allowed_signers")
        self.write_site([self.REGISTERED])
        self.write("host-access-broker.json", {"projects": [{"project_id": PROJECT, "repository": "goods-receipt"}]})
        self.write("gitea-governance.json", {"base_url": "http://gitea.example.test", "owner": "owner"})
        self.tools = self.root / "tools"
        self.answers = self.root / "answers"
        self.tools.mkdir()
        self.answers.mkdir()
        self.broker = self.root / "installed-broker"
        for path in (self.tools / "host-access-broker.sh", self.tools / "aisoft-access", self.broker):
            path.write_text(
                "#!/bin/sh\n"
                f"printf '%s\\n' \"{path.name} $*\" >>'{self.root}/broker.log'\n"
                f"{{ env; echo \"started in $(pwd -P)\"; }} >>'{self.root}/env.log'\n"
                "while [ $# -gt 0 ]; do [ \"$1\" = --operation ] && operation=$2; shift; done\n"
                f"cat \"{self.answers}/$operation.json\"\n")
            path.chmod(0o755)
        self.answer(pull=LiveAnswers.pull(self.story), status=LiveAnswers.status(self.story),
                    protection=LiveAnswers.protection())

    def own(self):
        """The project checkout of this test."""
        own = Repository.__new__(Repository)
        own.path, own.contracts, own.references = self.repo, {}, 0
        return own

    def write(self, name, value):
        (self.root / name).write_text(pretty(value), encoding="utf-8")

    def write_site(self, projects):
        self.write("site/site.json", {
            "schema": records.SITE_SCHEMA, "keeper_account": "nobody", "records": str(self.root / "records.git"),
            "heads": str(self.root / "heads"), "projects": projects})

    def answer(self, **values):
        names = {"pull": "gitea.pull.read", "status": "gitea.commit.status.read",
                 "protection": "gitea.protection.read", "labels": "gitea.issue.labels.read"}
        for key, value in values.items():
            path = self.answers / (names[key] + ".json")
            if value is None:
                path.unlink(missing_ok=True)
            else:
                path.write_text(json.dumps(value) + "\n", encoding="utf-8")

    def drop_store(self):
        shutil.rmtree(self.root / "records.git")

    def log(self):
        path = self.root / "broker.log"
        return path.read_text().splitlines() if path.exists() else []

    def originals(self, _candidate):
        """What upstream would keep once it offers a way to read it."""
        return self.story.upstream["progress"], self.story.upstream["originals"]


class Public(World, unittest.TestCase):
    """`aisoft acceptance show|ready|result`, in the process of the command line entry."""

    maxDiff = None

    def command(self, *arguments, site=True, originals=True):
        options = ["--repo", str(self.repo), "--tools", str(self.tools), "--json"]
        if site:
            options += ["--site", str(self.site), "--registry", str(self.root), "--broker", str(self.broker)]
        given = ([] if "--sample" in arguments else [str(ISSUE)])
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                patch.object(cli, "_upstream_originals", self.originals if originals else cli._upstream_originals):
            code = cli.main(["acceptance", arguments[0], *given, *arguments[1:], *options])
        value = out.getvalue()
        return code, json.loads(value) if value else None, err.getvalue()

    @staticmethod
    def codes(value):
        return sorted({item["code"] for item in value["current"]})


class S34Live(Public):
    """The facts of the pull request and CI, read now through the controlled entry."""

    DECIDED = False  # once accepted, no further run may start

    def test_normal_answers_leave_nothing_to_report(self):
        for stage, codes in (("ready", []), ("result", ["DECISION_MISSING"])):
            with self.subTest(stage):
                code, value, error = self.command(stage)
                self.assertEqual((code, self.codes(value), error), (1, codes, ""))
                self.assertEqual(value["level"], "diagnostic")
        self.assertTrue(all("--project goods-receipt" in line for line in self.log()))

    def test_the_site_is_read_through_the_installed_entry_only(self):
        """A script next to the tools or a file in the project cannot stand in for it."""
        self.command("ready")
        self.assertEqual({line.split()[0] for line in self.log()}, {"installed-broker"})
        self.assertEqual(set(re.findall(r"(?m)^started in (.*)$", (self.root / "env.log").read_text())), {"/"})

    def test_until_upstream_keeps_originals_they_are_a_gap(self):
        code, value, _ = self.command("ready", originals=False)
        self.assertEqual((code, self.codes(value)), (1, ["H0_UNVERIFIED", "PR_UNPROVEN", "PUSH_UNPROVEN"]))

    def test_each_reading_that_goes_wrong_gives_its_own_code(self):
        closed = LiveAnswers.pull(self.story, state="closed")
        cases = {
            "the pull request was closed": ({"pull": closed}, ["PR_MISMATCH"]),
            "the pull request cannot be read": ({"pull": None}, ["PR_MISMATCH"]),
            "the pull request has another shape": ({"pull": {"number": PR_NUMBER}}, ["PR_MISMATCH"]),
            "CI failed": ({"status": LiveAnswers.status(self.story, "failure")}, ["CI_MISSING"]),
            "CI cannot be read": ({"status": None}, ["CI_MISSING"]),
            "CI is cut off": ({"status": LiveAnswers.status(self.story, total_count=30)}, ["CI_MISSING"]),
            "CI is of another commit": ({"status": LiveAnswers.status(self.story, sha=self.story.main)},
                                        ["CI_MISSING"]),
            "the requirements cannot be read": ({"protection": None}, ["CI_MISSING"]),
            "nobody can tell whether checks are required": (
                {"protection": LiveAnswers.protection(enable_status_check=None)}, ["CI_MISSING"]),
            "the switch is a word": (
                {"protection": LiveAnswers.protection(enable_status_check="false")}, ["CI_MISSING"]),
            "the switch is missing": ({"protection": {"status_check_contexts": [fixture.CHECK]}}, ["CI_MISSING"]),
            "the list of required checks is null": (
                {"protection": LiveAnswers.protection(status_check_contexts=None)}, ["CI_MISSING"]),
            "the list of required checks is missing": ({"protection": {"enable_status_check": True}}, ["CI_MISSING"]),
            "the list is missing next to a switch that is off": (
                {"protection": {"enable_status_check": False}}, ["CI_MISSING"]),
            "a required check has no name": (
                {"protection": LiveAnswers.protection(status_check_contexts=[fixture.CHECK, None])}, ["CI_MISSING"]),
            "the results are null": ({"status": LiveAnswers.status(self.story, statuses=None, total_count=0)},
                                     ["CI_MISSING"]),
        }
        normal = {"pull": LiveAnswers.pull(self.story), "status": LiveAnswers.status(self.story),
                  "protection": LiveAnswers.protection()}
        for label, (answers, codes) in cases.items():
            with self.subTest(label):
                self.answer(**{**normal, **answers})
                code, value, _ = self.command("ready")
                self.assertEqual((code, self.codes(value)), (1, codes), value["current"])

    def test_the_caller_cannot_steer_what_is_read(self):
        with patch.dict(os.environ, {"AISOFT_ACCESS_MANIFEST": "/nowhere", "BASH_ENV": "/nowhere",
                                     "GIT_DIR": "/nowhere", "HTTPS_PROXY": "http://evil.invalid",
                                     "PYTHONPATH": "/nowhere"}):
            code, value, _ = self.command("ready")
        self.assertEqual((code, self.codes(value)), (1, []))
        seen = (self.root / "env.log").read_text()
        for name in ("AISOFT_ACCESS_MANIFEST", "BASH_ENV", "GIT_DIR", "HTTPS_PROXY", "PYTHONPATH"):
            self.assertNotRegex(seen, rf"(?m)^{name}=")

    def test_a_project_that_declares_itself_is_read_through_its_own_entry(self):
        empty = self.root / "empty-registry"
        empty.mkdir()
        (self.repo / ".aisoft").mkdir()
        (self.repo / ".aisoft/project.json").write_text(json.dumps(
            {"repository": "owner/goods-receipt", "git_remote_name": "origin", "status_check_contexts": [fixture.CHECK],
             "protection_evidence": 3}), encoding="utf-8")
        self.answer(protection=None)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), patch.object(cli, "_upstream_originals", self.originals):
            code = cli.main(["acceptance", "ready", str(ISSUE), "--repo", str(self.repo), "--tools", str(self.tools),
                             "--json", "--site", str(self.site), "--registry", str(empty),
                             "--broker", str(self.broker)])
        value = json.loads(out.getvalue())
        # The requirements cannot be read there; the registered manual evidence has to be
        # committed on the main line, so a file that was only dropped in the worktree is not it.
        self.assertEqual((code, self.codes(value)), (1, ["CI_MISSING"]))
        self.assertEqual({line.split()[0] for line in self.log()}, {"aisoft-access"})
        self.assertNotIn("--project", " ".join(self.log()))

    def test_required_checks_that_were_read(self):
        def read(**changes):
            return checks.read_required(lambda operation: LiveAnswers.protection(**changes))
        self.assertEqual(read(), [fixture.CHECK])
        self.assertEqual(read(enable_status_check=False), [])
        for changes in ({"enable_status_check": None}, {"enable_status_check": 1}, {"status_check_contexts": None},
                        {"status_check_contexts": fixture.CHECK}, {"status_check_contexts": [""]}):
            with self.subTest(changes):
                self.assertIsNone(read(**changes))

    def test_results_that_were_read(self):
        def read(**changes):
            return checks.read_checks(lambda operation, *arguments: LiveAnswers.status(self.story, **changes),
                                      self.story.final)
        self.assertEqual([item["name"] for item in read()], [fixture.CHECK])
        self.assertEqual(read(statuses=[], total_count=0), [])
        for changes in ({"statuses": None, "total_count": 0}, {"statuses": {}, "total_count": 0},
                        {"total_count": True}, {"total_count": None}, {"total_count": 2}):
            with self.subTest(changes):
                self.assertIsNone(read(**changes))

    def test_manual_evidence_has_to_be_what_the_project_registers(self):
        declaration = {"repository": "owner/goods-receipt", "status_check_contexts": [fixture.CHECK],
                       "protection_evidence": 3}
        for label, changes in {
                "no number": {"protection_evidence": 0}, "a negative number": {"protection_evidence": -3},
                "true": {"protection_evidence": True}, "no check": {"status_check_contexts": []},
                "a blank check": {"status_check_contexts": [" "]},
                "a check twice": {"status_check_contexts": [fixture.CHECK, "ci / lint", fixture.CHECK]}, "no list": {"status_check_contexts": fixture.CHECK},
                "another owner": {"repository": "else/goods-receipt"}, "no repository": {"repository": None}}.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as directory:
                own = Repository(Path(directory) / "own")
                own.git("update-ref", "refs/remotes/origin/main", own.commit(
                    {".aisoft/project.json": json.dumps({**declaration, **changes}) + "\n"}, [own.main], "声明"))
                self.assertIsNone(cli._manual_evidence(own.path, "refs/remotes/origin/main", REPOSITORY_URL))

    def test_manual_evidence_of_a_self_declared_project_is_read_from_the_main_line(self):
        own = Repository(self.root / "own")
        declaration = json.dumps({"repository": "owner/goods-receipt", "status_check_contexts": [fixture.CHECK],
                                  "protection_evidence": 3}) + "\n"
        main = own.commit({".aisoft/project.json": declaration}, [own.main], "声明")
        own.git("update-ref", "refs/remotes/origin/main", main)
        manual = cli._manual_evidence(own.path, "refs/remotes/origin/main", REPOSITORY_URL)
        self.assertEqual(manual["checks"], [fixture.CHECK])
        self.assertIn("#3", manual["original"]["location"])
        self.assertIsNone(cli._manual_evidence(own.path, "refs/remotes/origin/nowhere", REPOSITORY_URL))
        self.assertIsNone(cli._manual_evidence(own.path, "refs/remotes/origin/main", REPOSITORY_URL + "-2"))

    def test_the_answer_in_short_lines(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(["acceptance", "result", "--sample", "compound-failure", "--repo", str(self.repo),
                             "--tools", str(self.tools)])
        text = out.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("level: diagnostic", text)
        self.assertIn("verdict: fail", text)
        self.assertRegex(text, r"(?m)^  PUSH_UNPROVEN .*由 developer")


class S34Downgraded(Public):
    """Whatever did not come from the installed configuration is diagnostic, even when
    every inner judgement says formal."""

    def formal_inside(self):
        return (patch.object(records, "observe_source", lambda *args, **kwargs: records.SourceFacts(*[True] * 7)),
                patch.object(records, "SITE_DIRECTORY", self.site),
                patch.multiple(cli, INSTALLED_REGISTRY=self.root, SITE_BROKER=self.broker))

    def test_the_installed_way_is_formal_here(self):
        """The baseline of this class: without any override the inner answer is formal."""
        first, second, third = self.formal_inside()
        with first, second, third:
            code, value, _ = self.command("result", site=False)
        self.assertEqual((code, value["level"], value["current"], value["verdict"]), (0, "formal", [], "pass"))

    def test_every_override_is_diagnostic(self):
        copy_of_records = self.root / "restored.git"
        shutil.copytree(self.root / "records.git", copy_of_records)
        first, second, third = self.formal_inside()
        overrides = {
            "given records": ("--records", str(copy_of_records)),
            "a named site": ("--site", str(self.site)),
            "a named registration": ("--registry", str(self.root)),
            "a named entry of the site": ("--broker", str(self.broker)),
        }
        self.write("upstream.json", self.story.upstream)
        for stage in ("ready", "result"):
            with self.subTest("given upstream facts", stage=stage), first, second, third:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = cli.main(["acceptance-" + stage, str(ISSUE), "--repo", str(self.repo), "--target-ref",
                                     "refs/remotes/origin/main", "--upstream", str(self.root / "upstream.json")])
                value = json.loads(out.getvalue())
                self.assertEqual((code, value["level"], value["missing"], value["signable"]),
                                 (1, "diagnostic", ["site-source"], False))
        for label, options in overrides.items():
            with self.subTest(label), first, second, third:
                for stage, expected in (("ready", 1), ("result", 1), ("show", 0)):
                    code, value, _ = self.command(stage, *options, site=False)
                    self.assertEqual((code, value["level"]), (expected, "diagnostic"), (stage, value))
                    self.assertIn("site-source", value["missing"])
        with first, second, third:
            for name in checks.SAMPLES:
                code, value, _ = self.command("result", "--sample", name, site=False)
                self.assertEqual((code, value["level"]), (1, "diagnostic"), name)


class S34Show(Public):
    def test_what_a_new_session_reads_back(self):
        code, value, error = self.command("show")
        self.assertEqual((code, error), (0, ""))
        self.assertEqual((value["level"], value["applicability"]), ("diagnostic", "enabled"))
        self.assertEqual(value["pr_number"], PR_NUMBER)
        self.assertEqual(value["decision"]["body"]["outcome"], "accept")

    def test_a_sample_can_be_shown(self):
        code, value, _ = self.command("show", "--sample", "normal", site=False)
        self.assertEqual((code, value["level"], value["issue"]), (0, "diagnostic", ISSUE))


class S37NotEnabled(Public):
    DECIDED = False

    def test_an_issue_without_a_declaration_is_said_to_be_not_enabled(self):
        self.remove_declaration()
        for stage in ("show", "ready", "result"):
            with self.subTest(stage):
                code, value, error = self.command(stage)
                self.assertEqual((code, value), (2, None))
                self.assertIn("没有启用", error)
        self.assertEqual(self.log(), [])

    def remove_declaration(self):
        plain = fixture.summary_text().replace(
            "acceptance:\n  mode: independent\n  criteria: acceptance/criteria.json\n", "")
        own = self.own()
        own.show(own.commit({SUMMARY_PATH: plain}, [self.story.final], "去掉声明"))
        (self.root / "heads" / PROJECT / str(ISSUE)).unlink()
        own.git("--git-dir", str(self.root / "records.git"), "update-ref", "-d", f"refs/heads/{PROJECT}/{ISSUE}")

    def test_a_declaration_that_was_never_committed_stops(self):
        self.remove_declaration()
        (self.repo / SUMMARY_PATH).write_text(fixture.summary_text(), encoding="utf-8")
        for stage in ("ready", "result"):
            code, value, error = self.command(stage)
            self.assertEqual((code, value), (2, None))
            self.assertNotIn("这张票没有启用", error)
            self.assertIn("工作树", error)
        code, value, _ = self.command("show")
        self.assertEqual((code, value["applicability"]), (0, "stopped"))

    def test_a_host_without_a_site_configuration(self):
        shutil.rmtree(self.site)
        code, value, error = self.command("ready")
        self.assertEqual((code, value), (2, None))
        self.assertIn("没有启用", error)
        self.assertEqual(self.log(), [])

    def test_a_declared_issue_in_a_project_that_is_not_enabled_gets_a_diagnosis(self):
        self.write_site([])
        code, value, _ = self.command("ready")
        self.assertEqual((code, value["level"]), (1, "diagnostic"))
        self.assertIn("enabled-version", value["missing"])
        self.assertEqual(self.command("show")[0], 0)

    def test_another_repository_with_the_same_name_stops(self):
        """Another owner or host, or the same place under another name: not this project."""
        for label, registered in {
                "another owner": {"repository": "http://gitea.example.test/else/goods-receipt"},
                "another host": {"repository": "http://other.example.test/owner/goods-receipt"},
                "another host and another name": {
                    "project": "receiving", "repository": "http://10.0.0.5:3000/owner/goods-receipt"},
                "another name for this address": {"project": "receiving"}}.items():
            self.write_site([{**self.REGISTERED, **registered}])
            for stage in ("show", "ready", "result"):
                with self.subTest(label, stage=stage):
                    code, value, error = self.command(stage)
                    self.assertEqual((code, value), (2, None))
                    self.assertIn("地址", error)
        self.assertEqual(self.log(), [])

    def test_a_project_that_cannot_be_recognized_stops(self):
        self.write("host-access-broker.json", {"projects": []})
        code, value, error = self.command("ready")
        self.assertEqual((code, value), (2, None))
        self.assertNotIn("没有启用", error)


class S35Gate(World, unittest.TestCase):
    """What `aisoft complete` does with a declared Issue, with the check itself mocked formal."""

    maxDiff = None

    def formal(self, *arguments, **options):
        return records.SourceFacts(*[True] * 7)

    def merge(self, parents=None, files=None):
        story, own = self.story, self.own()
        parents = [story.main, story.final] if parents is None else parents
        merged = own.commit(files or {}, parents, "合并 PR 41", tree=own.merged_tree(story.main, story.final))
        own.git("update-ref", "refs/remotes/origin/main", merged)
        own.show(merged)
        self.answer(pull=LiveAnswers.pull(story, state="closed", merged=True, merge_commit_sha=merged,
                                          base={"ref": "main", "sha": merged}))
        return merged

    def gate(self, observe=None, originals=True, **options):
        reader = self.originals if originals else cli._upstream_originals
        with patch.object(cli, "_upstream_originals", reader):
            return cli.terminal_gate(self.repo, ISSUE, self.tools, **{
                "writes_to": REPOSITORY_URL + ".git", "writes_project": PROJECT, "site_directory": self.site, "registry": self.root,
                "broker": self.broker, "observe": observe or self.formal, **options})

    def outcome(self, **options):
        value = self.gate(**options)
        return value["gate"], value.get("reason")

    def test_a_formal_acceptance_and_the_same_tree(self):
        self.merge()
        value = self.gate()
        self.assertEqual((value["gate"], value["reason"], value["declared"]), ("complete", "acceptance-accepted", True))
        self.assertEqual({line.split()[0] for line in self.log()}, {"installed-broker"})
        # The caller writes through what was read from here, and to this repository.
        self.assertEqual(value["target"], {"source": "site", "project": PROJECT, "repository": REPOSITORY_URL,
                                           "entry": str(self.broker)})

    def test_a_project_that_declares_itself_is_written_by_its_repository(self):
        """The entry of such a project takes no project name, so the caller names the repository."""
        self.merge()
        for named in ("owner/goods-receipt", "Owner/Goods-Receipt"):
            self.assertEqual(self.outcome(writes_project=named), ("complete", "acceptance-accepted"))
        for named in ("else/goods-receipt", "owner/receipt", "/goods-receipt"):
            with self.subTest(named):
                self.assertEqual(self.outcome(writes_project=named), ("skip", "acceptance-records-unavailable"))

    def test_the_label_would_go_to_another_repository(self):
        self.merge()
        for label, address in {"another owner": "http://gitea.example.test/else/goods-receipt",
                               "another host": "http://other.example.test/owner/goods-receipt", "nobody says": None,
                               "with a password": "http://reader:hunter2@gitea.example.test/owner/goods-receipt"}.items():
            with self.subTest(label):
                value = self.gate(writes_to=address)
                self.assertEqual((value["gate"], value["reason"]), ("skip", "acceptance-records-unavailable"))
                self.assertIn("不是同一个仓库", value["detail"])
                self.assertNotIn("hunter2", value["detail"])
        self.assertEqual(self.log(), [])

    def test_until_upstream_keeps_originals_the_owner_has_to_settle(self):
        self.merge()
        self.assertEqual(self.outcome(originals=False), ("skip", "acceptance-undecided"))

    def test_only_a_diagnostic_conclusion(self):
        self.merge()
        self.assertEqual(self.outcome(observe=records.observe_source), ("skip", "acceptance-diagnostic-only"))

    def test_no_decision(self):
        self.merge()
        subprocess.run(("git", "-C", str(self.root / "records.git"), "update-ref", f"refs/heads/{PROJECT}/{ISSUE}",
                        f"refs/heads/{PROJECT}/{ISSUE}~1"), check=True)
        head = self.root / "heads" / PROJECT / str(ISSUE)
        chain = records.read_chain(records.GitStore(self.root / "records.git", self.root / "heads"),
                                   PROJECT, ISSUE, self.site / "allowed_signers")
        value = json.loads(head.read_text())
        head.write_bytes(records.canonical({**value, "seq": len(chain.records), "sha256": chain.records[-1].digest}))
        self.assertEqual(self.outcome(), ("skip", "acceptance-undecided"))

    def test_a_declared_issue_that_was_never_approved(self):
        self.merge()
        (self.root / "heads" / PROJECT / str(ISSUE)).unlink()
        subprocess.run(("git", "-C", str(self.root / "records.git"), "update-ref", "-d",
                        f"refs/heads/{PROJECT}/{ISSUE}"), check=True)
        self.assertEqual(self.outcome(), ("skip", "acceptance-undecided"))

    def test_the_records_cannot_be_read(self):
        self.merge()
        self.drop_store()
        self.assertEqual(self.outcome(), ("skip", "acceptance-records-unavailable"))

    def test_the_merged_pull_request_held_another_commit(self):
        merged = self.merge()
        self.answer(pull=LiveAnswers.pull(self.story, state="closed", merged=True, merge_commit_sha=merged,
                                          head={"ref": BRANCH, "sha": self.story.first}))
        value = self.gate()
        self.assertEqual((value["gate"], value["reason"]), ("skip", "acceptance-undecided"))
        self.assertIn("PR_MISMATCH", value["detail"])

    def test_the_merge_result_was_not_read_back(self):
        merged = self.merge()
        answers = {
            "the pull request cannot be read": None,
            "it is not merged": LiveAnswers.pull(self.story),
            "the merge commit is not here": LiveAnswers.pull(
                self.story, state="closed", merged=True, merge_commit_sha="1" * 40),
            "another pull request was answered": LiveAnswers.pull(
                self.story, number=PR_NUMBER + 1, state="closed", merged=True, merge_commit_sha=merged),
            "it is another branch": LiveAnswers.pull(
                self.story, state="closed", merged=True, merge_commit_sha=self.story.final,
                head={"ref": "change/8-other", "sha": self.story.final}),
        }
        for label, answer in answers.items():
            with self.subTest(label):
                self.answer(pull=answer)
                self.assertEqual(self.outcome(), ("skip", "acceptance-merge-unread"))

    def test_a_squash_is_another_tree(self):
        self.merge([self.story.main])
        self.assertEqual(self.outcome(), ("skip", "acceptance-tree-mismatch"))

    def test_the_worktree_says_something_else_than_the_commit(self):
        self.merge()
        path = self.repo / SUMMARY_PATH
        path.write_text(path.read_text(encoding="utf-8").replace("criteria.json", "other.json"), encoding="utf-8")
        self.assertEqual(self.outcome(), ("skip", "acceptance-declaration-changed"))

    def test_the_declaration_is_gone_while_the_approval_stays(self):
        plain = fixture.summary_text().replace(
            "acceptance:\n  mode: independent\n  criteria: acceptance/criteria.json\n", "")
        merged = self.merge(files={SUMMARY_PATH: plain})
        self.assertIsNotNone(merged)
        value = self.gate()
        self.assertEqual((value["gate"], value["reason"]), ("skip", "acceptance-declaration-changed"))

    def settle(self, merge, **changes):
        own, story = self.own(), self.story.copy()
        story.add("settlement", "settlement-1", {
            "merge_commit": merge, "merge_tree": own.tree(merge), "original_commit": story.final,
            "reason": "负责人处置", "allow_terminal": True, **changes})
        value = {**story.submissions[-1], "signature": None}
        value["signature"] = records.ssh_signer(self.root / "owner", records.OWNER_NAMESPACE)(
            records.signed_content(value))
        records.append(records.GitStore(self.root / "records.git", self.root / "heads"), self.site / "allowed_signers",
                       records.canonical(value), source="keeper",
                       seal=records.ssh_signer(self.root / "keeper", records.SEAL_NAMESPACE),
                       clock=lambda: story.times()[-1], checkout=_RegisteredCheckout(self))

    def test_the_owner_settles_it(self):
        merge = self.merge([self.story.main])
        self.settle(merge)
        value = self.gate()
        self.assertEqual((value["gate"], value["reason"]), ("complete", "acceptance-settlement"))
        self.assertIn("不是验收通过", value["detail"])

    def test_a_settlement_that_does_not_allow_it(self):
        merge = self.merge([self.story.main])
        self.settle(merge, allow_terminal=False)
        self.assertEqual(self.outcome(), ("skip", "acceptance-tree-mismatch"))

    def test_a_settlement_is_no_use_without_formal_records(self):
        merge = self.merge([self.story.main])
        self.settle(merge)
        self.assertEqual(self.outcome(observe=records.observe_source), ("skip", "acceptance-diagnostic-only"))


class _RegisteredCheckout(cli.AcceptanceCheckout):
    def __init__(self, world):
        super().__init__(world.repo, ISSUE, "refs/remotes/origin/main", world.root)


class S36Undeclared(World, unittest.TestCase):
    """A project that is enabled, and an Issue that does not declare anything."""

    def undeclared(self):
        plain = fixture.summary_text().replace(
            "acceptance:\n  mode: independent\n  criteria: acceptance/criteria.json\n", "")
        own = self.own()
        own.show(own.commit({SUMMARY_PATH: plain}, [self.story.final], "没有声明"))

    def gate(self):
        return cli.terminal_gate(self.repo, ISSUE, self.tools, writes_to=REPOSITORY_URL, writes_project=PROJECT,
                                 site_directory=self.site, registry=self.root, broker=self.broker)

    def test_records_without_an_approval_leave_it_as_before(self):
        self.undeclared()
        (self.root / "heads" / PROJECT / str(ISSUE)).unlink()
        subprocess.run(("git", "-C", str(self.root / "records.git"), "update-ref", "-d",
                        f"refs/heads/{PROJECT}/{ISSUE}"), check=True)
        self.assertEqual(self.gate(), {"gate": "none", "declared": False})

    def nothing_recorded(self):
        (self.root / "heads" / PROJECT / str(ISSUE)).unlink()
        subprocess.run(("git", "-C", str(self.root / "records.git"), "update-ref", "-d",
                        f"refs/heads/{PROJECT}/{ISSUE}"), check=True)

    def test_a_declaration_that_was_never_committed(self):
        self.undeclared()
        self.nothing_recorded()
        (self.repo / SUMMARY_PATH).write_text(fixture.summary_text(), encoding="utf-8")
        value = self.gate()
        self.assertEqual((value["gate"], value.get("reason"), value["declared"]),
                         ("skip", "acceptance-declaration-changed", True))

    def test_the_directory_of_the_latest_positions_is_gone(self):
        """Nothing shows then that there are no records of this Issue."""
        self.undeclared()
        self.nothing_recorded()
        shutil.rmtree(self.root / "heads")
        value = self.gate()
        self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))

    def test_records_that_cannot_be_read_are_reported(self):
        self.undeclared()
        self.drop_store()
        value = self.gate()
        self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))


class S37Gate(World, unittest.TestCase):
    """A project that is not enabled goes the old way, whatever the Issue says."""

    def gate(self, site=None, writes_to=REPOSITORY_URL, writes_project=PROJECT):
        return cli.terminal_gate(self.repo, ISSUE, self.tools, writes_to=writes_to, writes_project=writes_project,
                                 site_directory=site or self.site, registry=self.root, broker=self.broker)

    def test_no_site_configuration_and_no_declaration(self):
        self.assertEqual(self.gate(self.root / "nowhere")["gate"], "skip")  # declared: diagnostic only
        S36Undeclared.undeclared(self)
        self.assertEqual(self.gate(self.root / "nowhere"), {"gate": "none", "declared": False})

    def test_a_project_that_is_not_registered(self):
        self.write_site([])
        value = self.gate()
        self.assertEqual((value["gate"], value["reason"]), ("skip", "acceptance-diagnostic-only"))
        S36Undeclared.undeclared(self)
        self.assertEqual(self.gate(), {"gate": "none", "declared": False})
        # Not being registered settles it without looking at the records.
        self.drop_store()
        self.assertEqual(self.gate(), {"gate": "none", "declared": False})

    def test_another_spelling_does_not_leave_the_registration(self):
        """Host, owner and repository are not case sensitive, so this is still the enabled project."""
        S36Undeclared.undeclared(self)
        empty = self.root / "empty-registry"
        empty.mkdir()
        address = "http://Gitea.example.test:80/Owner/Goods-Receipt.git"
        self.own().git("remote", "set-url", "origin", address)
        (self.repo / ".aisoft").mkdir()
        (self.repo / ".aisoft/project.json").write_text(json.dumps({"repository": "Owner/Goods-Receipt"}))
        for name in (PROJECT, "receiving"):  # the site may know it by a name of its own
            with self.subTest(name):
                self.write_site([{**self.REGISTERED, "project": name}])
                value = cli.terminal_gate(self.repo, ISSUE, self.tools, writes_to=address,
                                          writes_project="Owner/Goods-Receipt", site_directory=self.site,
                                          registry=empty, broker=self.broker)
                self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))

    def test_a_project_that_is_not_registered_would_write_into_one_that_is(self):
        """The judgement is about one repository and the label would land in another."""
        S36Undeclared.undeclared(self)
        elsewhere = "http://gitea.example.test/owner/enabled"
        self.write_site([{**self.REGISTERED, "project": "enabled", "repository": elsewhere}])
        self.assertEqual(self.gate(), {"gate": "none", "declared": False})
        self.assertEqual(self.gate(writes_to="http://gitea.example.test/owner/third"), {"gate": "none", "declared": False})
        for address in (elsewhere, elsewhere.upper(), "git@gitea.example.test:owner/enabled.git", None):
            with self.subTest(address):
                value = self.gate(writes_to=address)
                self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))

    def test_the_same_repository_name_on_another_host_stops(self):
        """The site knows the repository by another host name and another project name."""
        S36Undeclared.undeclared(self)
        self.write_site([{**self.REGISTERED, "project": "receiving",
                          "repository": "http://10.0.0.5:3000/owner/goods-receipt"}])
        value = self.gate()
        self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))
        self.assertIn("是不是同一个仓库", value["detail"])
        # Judged is a repository that is not registered, written would be to such an alias.
        elsewhere = "http://gitea.example.test/owner/enabled"
        self.write_site([{**self.REGISTERED, "project": "enabled", "repository": elsewhere}])
        value = self.gate(writes_to="http://10.0.0.5:3000/owner/enabled")
        self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))

    def test_the_label_would_be_written_for_another_project(self):
        """The addresses agree, but the entry of the caller is told the name of another project."""
        S36Undeclared.undeclared(self)
        enabled = {**self.REGISTERED, "project": "site-b", "repository": "http://gitea.example.test/owner/enabled"}
        self.write_site([enabled])
        self.assertEqual(self.gate(writes_project=PROJECT), {"gate": "none", "declared": False})
        self.assertEqual(self.gate(writes_project="third"), {"gate": "none", "declared": False})
        for named in ("site-b", "SITE-B", "", None):
            with self.subTest(named):
                value = self.gate(writes_project=named)
                self.assertEqual((value["gate"], value.get("reason")), ("skip", "acceptance-records-unavailable"))
                self.assertIn("不是同一个项目", value["detail"])
        # The other way round: this one is enabled, the label would be written for one that is not.
        self.write_site([self.REGISTERED])
        self.assertEqual(self.gate(writes_project="third")["reason"], "acceptance-records-unavailable")
        self.assertEqual(self.log(), [])

    def test_a_registration_that_cannot_be_read_stops_everything(self):
        S36Undeclared.undeclared(self)
        (self.site / "site.json").write_text("{}\n")
        self.assertEqual(self.gate()["reason"], "acceptance-records-unavailable")

    def test_a_project_that_cannot_be_recognized_stops(self):
        S36Undeclared.undeclared(self)
        self.write("host-access-broker.json", {"projects": []})
        self.assertEqual(self.gate()["reason"], "acceptance-records-unavailable")


class S38Facts(Flow):
    """What `aisoft acceptance result` prints when a push cannot be proven."""

    ADVICE = ("重推", "重新推", "重建", "补签")

    def printed(self, story):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli._reported(argparse.Namespace(what="result", json=False), self.result(story))
        return code, out.getvalue()

    def failed(self, story, **push):
        story.body("candidate-1")["push_receipts"]["backfill"] = [story.failed_push(
            "backfill_push", "push-3", story.backfill, story.first, **push)]
        return story

    def test_a_place_is_shown_without_what_it_carries(self):
        """A record from before the rule can still name such a place in a reason."""
        story = self.completed()
        body = story.body("candidate-1")
        body["push_receipts"]["first"][0]["original"]["location"] = "https://reader:hunter2@files.test/push.json?hunter2"
        body["pr_url"] = PR_URL.replace("://", "://reader:hunter2@") + "#hunter2"
        code, text = self.printed(story)
        self.assertEqual(code, 1)
        self.assertNotIn("hunter2", text)
        self.assertIn("读不到原件 https://files.test/push.json", text)
        self.assertRegex(text, f"PR_MISMATCH .*{re.escape(PR_URL)}")
        complete = checks.check_complete(
            records.Chain(PROJECT, ISSUE, None, story.records_at(), (), "confirmed"), story.checkout(),
            {"number": PR_NUMBER, "commit": story.final, "head": story.final, "branch": BRANCH, "target_branch": "main"},
            story.now, level="formal", originals=(story.upstream["progress"], story.upstream["originals"]))
        self.assertNotIn("hunter2", json.dumps(complete.as_dict()))

    def test_a_place_with_a_backslash_is_not_shown_at_all(self):
        story = self.completed()
        body = story.body("candidate-1")
        body["push_receipts"]["first"][0]["original"]["location"] = "https://DOMAIN\\reader:hunter2@files.test/push.json"
        body["pr_url"] = PR_URL.replace("://", "://DOMAIN\\reader:hunter2@")
        code, text = self.printed(story)
        self.assertEqual(code, 1)
        for part in ("hunter2", "DOMAIN", "files.test"):
            self.assertNotIn(part, text)
        self.assertRegex(text, "PUSH_UNPROVEN .*读不到原件 .*不能显示")
        self.assertRegex(text, "PR_MISMATCH .*不能显示")

    def test_every_receipt_is_lost(self):
        story = self.completed()
        story.upstream["originals"] = {}
        code, text = self.printed(story)
        self.assertEqual(code, 1)
        for part in ("H0_UNVERIFIED", "读不到原件 7-partial-receipt/receipt-push-1.json",
                     "读不到原件 7-partial-receipt/receipt-push-2.json"):
            self.assertIn(part, text)
        self.assertEqual(text.count("PUSH_UNPROVEN"), 2)
        self.assertFalse([word for word in self.ADVICE if word in text], text)

    def test_each_way_a_push_stops_shows_its_own_facts(self):
        cases = {
            "the same version without a proof": ({}, ("远端已是这个版本，但没有本次传输的证明",)),
            "written, a later check failed": (
                {"write_status": "PUBLISHED",
                 "first_error": {"stage": "readback", "code": "BASE_ADVANCED_AFTER_PUSH"}},
                ("已经写入，之后的检查失败", "BASE_ADVANCED_AFTER_PUSH")),
            "transport and ledger both failed": (
                {"ledger": {"status": "FAILED", "code": "LEDGER_WRITE_FAILED"}},
                ("REMOTE_BRANCH_MOVED", "写者记账也没有成功", "远端已是这个版本")),
        }
        for label, (push, facts) in cases.items():
            with self.subTest(label):
                code, text = self.printed(self.failed(self.completed(), **push))
                self.assertEqual(code, 1)
                for part in ("PUSH_UNPROVEN", *facts):
                    self.assertIn(part, text)
                self.assertFalse([word for word in self.ADVICE if word in text], text)


class ReasonCodes(unittest.TestCase):
    """Every reason code of sections 7 to 10 is really produced by a named sample."""

    HIT_BY = {
        "H0_UNVERIFIED": (S18FirstPushEvidence, "test_the_original_is_missing"),
        "BACKFILL_INVALID": (S21Backfill, "test_the_status_did_not_become_pr_open"),
        "PUSH_UNPROVEN": (S19Pushes, "test_no_transfer_without_an_earlier_original"),
        "PR_MISMATCH": (S22PullRequest, "test_the_pull_request_cannot_be_read"),
        "PR_UNPROVEN": (S22PullRequest, "test_nothing_proves_that_it_is_the_only_one"),
        "UNATTRIBUTED_COMMIT": (S21Backfill, "test_an_unregistered_commit_after_the_backfill"),
        "CI_MISSING": (S20RequiredChecks, "test_the_checks_cannot_be_read"),
        "BASE_MOVED": (S23MainAndMerge, "test_main_moved_on"),
        "MERGE_TREE_MISMATCH": (S23MainAndMerge, "test_the_recorded_tree_is_wrong"),
        "INTEGRATION_NEEDED": (S23MainAndMerge, "test_the_merge_has_a_conflict"),
        "OBJECT_MISSING": (S23MainAndMerge, "test_a_git_object_is_not_there"),
        "ARTIFACT_MISMATCH": (S24ArtifactAndInstance, "test_no_artifact_record"),
        "INSTANCE_MISMATCH": (S24ArtifactAndInstance, "test_the_account_of_the_instance"),
        "PREVIEW_MISMATCH": (S31Preview, "test_no_preview_at_all"),
        "CRITERIA_CHANGED": (S26Criteria, "test_nothing_was_frozen"),
        "CRITERIA_NOT_INDEPENDENT": (S26Criteria, "test_approved_by_the_provider_that_implemented"),
        "SCENARIO_REMOVED": (S26Criteria, "test_a_scenario_disappeared_without_a_word"),
        "CALIBRATION_MISSING": (S29Calibration, "test_one_calibration_is_missing"),
        "CALIBRATION_STALE": (S29Calibration, "test_the_criteria_or_the_driver_changed"),
        "DEFECT_NOT_CAUGHT": (S29Calibration, "test_the_named_assertion_did_not_fail"),
        "ASSERTION_UNPROVEN": (S29Calibration, "test_the_named_assertion_never_ran_on_the_normal_version"),
        "SELF_REPORTED": (S27Run, "test_a_run_the_developer_wrote"),
        "RUN_STALE": (S27Run, "test_another_version_of_the_driver"),
        "CASE_MISSING": (S27Run, "test_one_case_is_missing"),
        "CASE_DUPLICATE": (S27Run, "test_one_case_is_there_twice"),
        "CASE_FAILED": (S28BusinessFacts, "test_a_right_operation_that_fails"),
        "CASE_INCONCLUSIVE": (S30Inconclusive, "test_a_calibration_that_did_not_get_that_far"),
        "FIRST_FAILURE_LOST": (S27Run, "test_the_first_failure_was_left_out"),
        "VERDICT_MISMATCH": (S27Run, "test_the_recorded_verdict_is_another_one"),
        "EXCEPTION_INVALID": (S27Run, "test_an_exception_that_ran_out"),
        "DECISION_MISSING": (S32Decision, "test_no_decision"),
        "DECISION_STALE": (S32Decision, "test_returned_after_the_acceptance"),
        "MERGE_MISMATCH": (S39Merge, "test_every_other_way_to_merge"),
    }

    def test_the_codes_match_the_convention(self):
        text = CONVENTION.read_text(encoding="utf-8")
        sections = text.split("## 7 上游事实和候选")[1].split("## 11 ")[0]
        documented = set(re.findall(r"`([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)`", sections))
        self.assertEqual(documented, set(self.HIT_BY))
        self.assertLessEqual(set(self.HIT_BY), set(records.REASONS))

    def test_each_code_is_produced_by_its_sample(self):
        original = checks.Finding
        for code, (sample, name) in self.HIT_BY.items():
            with self.subTest(code):
                seen, result = set(), unittest.TestResult()

                def finding(code, *arguments, **options):
                    seen.add(code)
                    return original(code, *arguments, **options)

                with patch.object(checks, "Finding", finding):
                    sample(name).run(result)
                self.assertEqual((result.testsRun, result.errors, result.failures), (1, [], []))
                self.assertIn(code, seen)


if __name__ == "__main__":
    unittest.main()
