import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from aisoft_loop.contract import (
    COMPLEXITY_LABELS,
    LIFECYCLE_LABELS,
    TRIAGE_LABELS,
    TYPE_LABELS,
    ContractError,
    load_contract,
    resolve_documents,
)


LABEL_MANIFEST = (
    Path(__file__).parents[2] / "config" / "gitea-labels.json"
)


SUMMARY = """---
issue: {number}
gitea_url: http://gitea.test/owner/repo/issues/{number}
change_type: {change_type}
requested_complexity: auto
assessed_complexity: {complexity}
effective_complexity: {complexity}
contract_effect: {effect}
reason: contract evidence
risk_flags: {risk_flags}
required_docs:
{required_docs}
confidence: high
override_reason: ''
status: analyzed
branch: {branch}
pr_url:
created: 2026-07-16
updated: 2026-07-16
---

## 问题/需求总结

Bounded change.
"""

SPEC = """---
issue: {number}
change_type: feature
effective_complexity: {complexity}
branch: change/{number}
---

# Spec

## Acceptance criteria

- [ ] AC-1 Observable result is verified by a command.

## 未决问题

无。
"""

PLAN = """---
issue: {number}
change_type: feature
effective_complexity: {complexity}
branch: change/{number}
---

# Implementation plan

## 任务分解

1. Make the bounded change.

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | `python3 -m unittest` |
"""

NEW_SUMMARY = """---
issue: {number}
gitea_url: http://gitea.test/owner/repo/issues/{number}
change_type: {change_type}
requested_complexity: auto
assessed_complexity: {complexity}
effective_complexity: {complexity}
contract_effect: {effect}
reason: contract evidence
risk_flags: {risk_flags}
required_docs:
{required_docs}
documents:
{documents}
confidence: high
override_reason: ''
status: analyzed
branch: {branch}
pr_url:
created: 2026-08-08
updated: 2026-08-08
---

## 问题/需求总结

Bounded change.
"""


class LabelTaxonomyParityTests(unittest.TestCase):
    """The manifest and the runtime must describe one closed taxonomy.

    The manifest is what gets provisioned into a repository; these frozensets
    are what the Loop and the label projector accept. When they disagree, a
    label exists in Gitea, an author applies it, and the Loop then refuses the
    Issue for having no type label at all — a failure whose message points
    nowhere near the manifest that caused it (#108).
    """

    def canonical(self) -> set[str]:
        manifest = json.loads(LABEL_MANIFEST.read_text(encoding="utf-8"))
        return {entry["name"] for entry in manifest["canonical"]}

    def test_type_labels_match_the_manifest(self) -> None:
        canonical = self.canonical()
        self.assertEqual(
            TYPE_LABELS,
            {name for name in canonical if name.startswith("type/")},
        )

    def test_every_managed_dimension_matches_the_manifest(self) -> None:
        canonical = self.canonical()
        self.assertEqual(
            COMPLEXITY_LABELS,
            {name for name in canonical if name.startswith("complexity/")},
        )
        self.assertEqual(
            TRIAGE_LABELS,
            {name for name in canonical if name.startswith("triage/")},
        )
        self.assertEqual(
            LIFECYCLE_LABELS,
            {name for name in canonical if "/" not in name},
        )

    def test_retired_values_are_not_accepted_by_the_runtime(self) -> None:
        manifest = json.loads(LABEL_MANIFEST.read_text(encoding="utf-8"))
        retired = {entry["name"] for entry in manifest["retired"]}
        self.assertTrue(retired, "the retired declaration is the point of this test")
        accepted = TYPE_LABELS | COMPLEXITY_LABELS | LIFECYCLE_LABELS | TRIAGE_LABELS
        self.assertEqual(retired & accepted, set())


class ContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.repo = Path(self.tempdir.name)
        subprocess.run(("git", "init", "-q", "-b", "main"), cwd=self.repo, check=True)
        subprocess.run(("git", "config", "user.name", "AISoft Test"), cwd=self.repo, check=True)
        subprocess.run(("git", "config", "user.email", "test@example.invalid"), cwd=self.repo, check=True)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def issue(self, number: int = 12, *, labels: list[str] | None = None, body: str | None = None) -> dict:
        return {
            "number": number,
            "state": "open",
            "title": "Bounded test change",
            "body": body
            or "## Acceptance criteria\n\n- [ ] Existing behavior is restored and the regression test passes.",
            "labels": labels
            or ["type/bugfix", "complexity/small", "approved"],
        }

    def write_contract(
        self,
        *,
        number: int = 12,
        complexity: str = "small",
        change_type: str = "bugfix",
        effect: str = "restore",
        risk_flags: str = "[]",
        branch: str | None = None,
        spec: bool = True,
        plan: bool = False,
        depends_on: str | None = None,
        development: bool = False,
    ) -> Path:
        directory = self.repo / "docs" / "changes" / str(number)
        directory.mkdir(parents=True)
        # #436: every route owes the spec; #444: every complex, development included, owes the plan;
        # #486: so does a production small, which is what these small fixtures are.
        required = ["  - 00-summary.md", "  - 01-spec.md"]
        plan = plan or complexity == "small"
        if complexity == "complex" or plan:
            required.append("  - 02-plan.md")
        summary = SUMMARY.format(
                number=number,
                complexity=complexity,
                change_type=change_type,
                effect=effect,
                risk_flags=risk_flags,
                required_docs="\n".join(required),
                branch=branch or f"change/{number}",
            )
        if depends_on is not None:
            summary = summary.replace(
                "status: analyzed", f"depends_on: {depends_on}\nstatus: analyzed"
            )
        directory.joinpath("00-summary.md").write_text(summary)
        if spec:
            directory.joinpath("01-spec.md").write_text(SPEC.format(number=number, complexity=complexity))
        if plan:
            directory.joinpath("02-plan.md").write_text(PLAN.format(number=number, complexity=complexity))
        subprocess.run(("git", "add", directory.relative_to(self.repo)), cwd=self.repo, check=True)
        subprocess.run(
            ("git", "commit", "-q", "-m", f"test: legacy Issue {number} evidence"),
            cwd=self.repo,
            check=True,
        )
        return directory

    def test_untracked_numeric_directory_is_not_legacy_evidence(self) -> None:
        directory = self.repo / "docs" / "changes" / "12"
        directory.mkdir(parents=True)
        directory.joinpath("00-summary.md").write_text(
            SUMMARY.format(
                number=12,
                complexity="small",
                change_type="bugfix",
                effect="restore",
                risk_flags="[]",
                required_docs="  - 00-summary.md",
                branch="change/12",
            )
        )
        with self.assertRaisesRegex(ContractError, "history evidence"):
            load_contract(self.repo, self.issue())

    def write_new_contract(
        self,
        *,
        number: int = 57,
        complexity: str = "small",
        change_type: str = "bugfix",
        effect: str = "restore",
        slug: str = "bounded-fix",
        spec: bool = True,
        plan: bool = False,
        route: str | None = None,
    ) -> Path:
        directory = self.repo / "docs" / "changes" / f"{number}-{slug}"
        directory.mkdir(parents=True)
        summary_name = f"summary-{slug}-260808.md"
        required = ["  - summary", "  - spec"]
        documents = [f"  summary: {summary_name}", f"  spec: spec-{slug}-260808.md"]
        plan = plan or complexity == "small"
        if complexity == "complex" or plan:
            required.append("  - plan")
            documents.append(f"  plan: plan-{slug}-260808.md")
        directory.joinpath(summary_name).write_text(
            NEW_SUMMARY.format(
                number=number,
                complexity=complexity,
                change_type=change_type,
                effect=effect,
                risk_flags="[]",
                required_docs="\n".join(required),
                documents="\n".join(documents) + ("" if route is None else "\n" + route),
                branch=f"change/{number}-{slug}",
            )
        )
        if spec:
            directory.joinpath(f"spec-{slug}-260808.md").write_text(
                SPEC.format(number=number, complexity=complexity)
                .replace(f"branch: change/{number}", f"branch: change/{number}-{slug}")
                .replace("---\n\n# Spec", "created: 2026-08-08\n---\n\n# Spec")
            )
        if plan:
            directory.joinpath(f"plan-{slug}-260808.md").write_text(
                PLAN.format(number=number, complexity=complexity)
                .replace(f"branch: change/{number}", f"branch: change/{number}-{slug}")
                .replace(
                    "---\n\n# Implementation plan",
                    "created: 2026-08-08\n---\n\n# Implementation plan",
                )
            )
        return directory

    def test_small_contract_is_accepted(self) -> None:
        self.write_contract()
        contract = load_contract(self.repo, self.issue())
        self.assertEqual(contract.issue_number, 12)
        self.assertEqual(contract.effective_complexity, "small")
        self.assertEqual(contract.required_docs, ("00-summary.md", "01-spec.md", "02-plan.md"))
        self.assertEqual(contract.dependencies, ())

    def drop_plan(self, *, status: str) -> None:
        directory = self.repo / "docs/changes/57-bounded-fix"
        summary = directory / "summary-bounded-fix-260808.md"
        summary.write_text(summary.read_text().replace("  - plan\n", "")
                           .replace("  plan: plan-bounded-fix-260808.md\n", "")
                           .replace("status: analyzed", f"status: {status}"))
        directory.joinpath("plan-bounded-fix-260808.md").unlink()

    def test_486_s08_approved_small_without_a_plan_still_loads(self) -> None:
        self.write_new_contract()
        self.drop_plan(status="approved")
        summary = self.repo / "docs/changes/57-bounded-fix/summary-bounded-fix-260808.md"
        approved = summary.read_text()
        for status in ("approved", "pr-open", "completed"):
            with self.subTest(status=status):
                summary.write_text(approved.replace("status: approved", f"status: {status}"))
                contract = load_contract(self.repo, self.issue(number=57))
                self.assertEqual(contract.required_docs,
                                 ("summary-bounded-fix-260808.md", "spec-bounded-fix-260808.md"))

    def test_unapproved_production_small_without_a_plan_is_rejected(self) -> None:
        self.write_new_contract()
        self.drop_plan(status="analyzed")
        with self.assertRaisesRegex(ContractError, "route minimum roles: plan"):
            load_contract(self.repo, self.issue(number=57))
        # The development phase owes none, whatever the status.
        contract = load_contract(self.repo, self.issue(number=57), change_control="development")
        self.assertEqual(contract.required_docs,
                         ("summary-bounded-fix-260808.md", "spec-bounded-fix-260808.md"))

    def test_486_development_complex_without_a_plan_is_still_refused(self) -> None:
        """#486 exempts D6 here and nothing else: D3 reads as it did before."""
        self.write_new_contract(complexity="complex", change_type="feature", effect="add", plan=True)
        self.drop_plan(status="approved")
        summary = self.repo / "docs/changes/57-bounded-fix/summary-bounded-fix-260808.md"
        approved = summary.read_text()
        issue = self.issue(number=57, labels=["type/feature", "complexity/complex", "approved"])
        for status in ("approved", "pr-open", "completed"):
            with self.subTest(status=status):
                summary.write_text(approved.replace("status: approved", f"status: {status}"))
                with self.assertRaisesRegex(ContractError, "^summary required_docs omits route minimum roles: plan$"):
                    load_contract(self.repo, issue, change_control="development")

    def test_new_named_small_contract_is_resolved_from_explicit_mapping(self) -> None:
        self.write_new_contract()
        self.assertEqual(
            resolve_documents(self.repo, 57),
            {"summary": "summary-bounded-fix-260808.md", "spec": "spec-bounded-fix-260808.md",
             "plan": "plan-bounded-fix-260808.md"},
        )
        contract = load_contract(self.repo, self.issue(number=57))
        self.assertEqual(contract.required_docs,
                         ("summary-bounded-fix-260808.md", "spec-bounded-fix-260808.md",
                          "plan-bounded-fix-260808.md"))

    def test_new_named_complex_contract_is_resolved_from_explicit_mapping(self) -> None:
        self.write_new_contract(
            complexity="complex",
            change_type="feature",
            effect="add",
            spec=True,
            plan=True,
        )
        issue = self.issue(
            number=57,
            labels=["type/feature", "complexity/complex", "approved"],
        )
        contract = load_contract(self.repo, issue)
        self.assertEqual(
            contract.required_docs,
            (
                "summary-bounded-fix-260808.md",
                "spec-bounded-fix-260808.md",
                "plan-bounded-fix-260808.md",
            ),
        )

    SMALL_ROUTE = (
        "route:\n  process: small-direct\n  tier: standard\n  effort: medium\n"
        "  skills: verification-before-completion\n  method: debug-first\n"
        "  verify: targeted\n  review: human-merge\n  confirm: 2"
    )

    def test_route_block_is_accepted_and_validated(self) -> None:
        self.write_new_contract(route=self.SMALL_ROUTE)
        self.assertEqual(
            resolve_documents(self.repo, 57),
            {"summary": "summary-bounded-fix-260808.md", "spec": "spec-bounded-fix-260808.md",
             "plan": "plan-bounded-fix-260808.md"},
        )
        contract = load_contract(self.repo, self.issue(number=57))
        self.assertEqual(contract.effective_complexity, "small")

    def test_roles_are_a_top_level_scalar_mapping(self) -> None:
        from aisoft_loop.contract import parse_front_matter
        binding = ("roles:\n  planner: claude\n  plan_reviewer: codex\n"
                   "  implementer: codex\n  code_reviewer: claude")
        fields = parse_front_matter("---\nroute_provider: codex\n" + binding + "\n---\n")
        self.assertEqual(fields["roles"], {"planner": "claude", "plan_reviewer": "codex",
                                           "implementer": "codex", "code_reviewer": "claude"})
        with self.assertRaisesRegex(ContractError, "duplicate roles key"):
            parse_front_matter("---\n" + binding + "\n  planner: cursor\n---\n")
        with self.assertRaisesRegex(ContractError, "roles must be a mapping"):
            parse_front_matter("---\nroles:\n  - codex\n---\n")

    def test_route_block_rejects_values_outside_the_closed_sets(self) -> None:
        cases = (
            ("tier: standard", "tier: huge", "route.tier"),
            ("effort: medium", "effort: low", "route.effort"),
            ("method: debug-first", "method: vibes", "route.method"),
            ("verify: targeted", "verify: some", "route.verify"),
            ("review: human-merge", "review: self", "route.review"),
            ("confirm: 2", "confirm: 3", "route.confirm"),
            ("  confirm: 2", "  confirm: 2\n  engine: daemon", "route keys"),
            ("  confirm: 2", "", "route keys"),
            ("skills: verification-before-completion", "skills: ''", "route.skills"),
            ("process: small-direct", "process: complex-production", "effective_complexity"),
        )
        for index, (old, new, needle) in enumerate(cases):
            with self.subTest(new=new):
                number = 60 + index
                self.write_new_contract(number=number, route=self.SMALL_ROUTE.replace(old, new))
                with self.assertRaisesRegex(ContractError, needle):
                    resolve_documents(self.repo, number)

    def test_route_confirm_one_is_the_development_phase_only(self) -> None:
        # #440: confirm 1 (development, C1) is legal for small/development routes;
        # a production complex card must keep both confirmation points.
        from aisoft_loop.contract import validate_route
        small = {"effective_complexity": "small", "contract_effect": "restore", "confidence": "high",
                 "route": {"process": "small-direct", "tier": "standard", "effort": "medium",
                           "skills": "verification-before-completion", "method": "implement-only",
                           "verify": "targeted", "review": "human-merge", "confirm": "1"}}
        validate_route(small)
        production = {**small, "effective_complexity": "complex",
                      "route": {**small["route"], "process": "complex-production"}}
        with self.assertRaisesRegex(ContractError, "complex-production"):
            validate_route(production)
        validate_route({**production, "route": {**production["route"], "confirm": "2"}})

    def test_route_process_follows_the_unresolved_row_first(self) -> None:
        # R1 wins over the complexity: a low-confidence or unclear summary routes
        # to awaiting-triage even when it still carries effective_complexity.
        self.write_new_contract(number=80, route=self.SMALL_ROUTE)
        summary = self.repo / "docs/changes/80-bounded-fix/summary-bounded-fix-260808.md"
        summary.write_text(summary.read_text().replace("confidence: high", "confidence: low"))
        with self.assertRaisesRegex(ContractError, "awaiting-triage"):
            resolve_documents(self.repo, 80)
        triage = (self.SMALL_ROUTE.replace("process: small-direct", "process: awaiting-triage")
                  .replace("method: debug-first", "method: none").replace("verify: targeted", "verify: none")
                  .replace("review: human-merge", "review: none"))
        summary.write_text(summary.read_text().replace(self.SMALL_ROUTE, triage))
        resolve_documents(self.repo, 80)

    def test_route_must_be_a_mapping(self) -> None:
        self.write_new_contract(route="route: small-direct")
        with self.assertRaisesRegex(ContractError, "route must be a mapping"):
            resolve_documents(self.repo, 57)

    # The independent acceptance declaration (#478, spec section 1).
    DECLARATION = "acceptance:\n  mode: independent\n  criteria: acceptance/criteria.json"

    def declare(self, number: int, declaration: str, *, criteria: bool = True) -> None:
        self.write_new_contract(number=number, route=self.SMALL_ROUTE + "\n" + declaration)
        if criteria:
            target = self.repo / "acceptance" / "criteria.json"
            target.parent.mkdir(exist_ok=True)
            target.write_text("{}\n")

    def test_acceptance_declaration_is_read_back(self) -> None:
        from aisoft_loop.contract import resolve_summary
        self.declare(57, self.DECLARATION)
        _, summary = resolve_summary(self.repo, 57)
        self.assertEqual(summary["acceptance"],
                         {"mode": "independent", "criteria": "acceptance/criteria.json"})

    def test_malformed_acceptance_declaration_fails_the_document_preflight(self) -> None:
        cases = (
            ("acceptance:", "acceptance must be a mapping"),
            ("acceptance: independent", "acceptance must be a mapping"),
            ("acceptance: []", "acceptance must be a mapping"),
            ("acceptance:\n  - independent", "acceptance must be a mapping"),
            ("acceptance:\n  mode: independent", "exactly criteria, mode"),
            ("acceptance:\n  criteria: acceptance/criteria.json", "exactly criteria, mode"),
            (self.DECLARATION + "\n  rounds: 5", "exactly criteria, mode"),
            (self.DECLARATION.replace("mode: independent", "mode:"), "empty acceptance value"),
            (self.DECLARATION.replace("mode: independent", "mode: ''"), "acceptance.mode"),
            (self.DECLARATION.replace("mode: independent", "mode: self"), "acceptance.mode"),
            (self.DECLARATION.replace("criteria: acceptance", "criteria: /acceptance"), "acceptance.criteria"),
            (self.DECLARATION.replace("criteria: acceptance", "criteria: ../acceptance"), "acceptance.criteria"),
            (self.DECLARATION.replace("criteria: acceptance", "criteria: acceptance/../acceptance"),
             "acceptance.criteria"),
            (self.DECLARATION.replace("criteria.json", "criteria.yaml"), "acceptance.criteria"),
        )
        for index, (declaration, needle) in enumerate(cases):
            with self.subTest(declaration=declaration):
                self.declare(100 + index, declaration)
                with self.assertRaisesRegex(ContractError, needle):
                    resolve_documents(self.repo, 100 + index)

    def test_acceptance_criteria_must_be_a_plain_json_file_in_the_repository(self) -> None:
        self.declare(57, self.DECLARATION, criteria=False)
        with self.assertRaisesRegex(ContractError, "regular file"):
            resolve_documents(self.repo, 57)
        outside = self.repo.parent / (self.repo.name + "-outside")
        outside.mkdir()
        self.addCleanup(outside.rmdir)
        self.addCleanup((outside / "criteria.json").unlink)
        (outside / "criteria.json").write_text("{}\n")
        directory = self.repo / "acceptance"
        directory.symlink_to(outside)
        with self.assertRaisesRegex(ContractError, "symlink"):
            resolve_documents(self.repo, 57)
        directory.unlink()
        directory.mkdir()
        (directory / "criteria.json").symlink_to(outside / "criteria.json")
        with self.assertRaisesRegex(ContractError, "symlink"):
            resolve_documents(self.repo, 57)
        (directory / "criteria.json").unlink()
        for text in ("mode: yaml\n", '{"a": NaN}\n', '{"a": -Infinity}\n'):
            (directory / "criteria.json").write_text(text)
            with self.assertRaisesRegex(ContractError, "JSON"):
                resolve_documents(self.repo, 57)
        (directory / "criteria.json").write_text("{}\n")
        resolve_documents(self.repo, 57)

    def test_committed_contract_reads_the_commit_and_not_the_worktree(self) -> None:
        import hashlib
        from aisoft_loop.contract import committed_contract
        self.declare(57, self.DECLARATION)
        # #486: a small may lack a plan only as a contract approved without declaring one.
        self.drop_plan(status="approved")
        directory = self.repo / "docs/changes/57-bounded-fix"
        spec = directory / "spec-bounded-fix-260808.md"
        subprocess.run(("git", "add", "."), cwd=self.repo, check=True)
        subprocess.run(("git", "commit", "-qm", "contract"), cwd=self.repo, check=True)
        head = subprocess.run(("git", "rev-parse", "HEAD"), cwd=self.repo, check=True,
                              capture_output=True, text=True).stdout.strip()
        committed = spec.read_bytes()
        spec.write_text("changed in the worktree only\n")
        facts = committed_contract(self.repo, 57, head)
        self.assertEqual(facts["branch"], "change/57-bounded-fix")
        self.assertEqual(facts["declaration"],
                         {"mode": "independent", "criteria": "acceptance/criteria.json"})
        self.assertEqual(facts["spec_sha256"], hashlib.sha256(committed).hexdigest())
        self.assertIsNone(facts["plan_semantic_sha256"])
        self.assertRegex(facts["route_policy_sha256"], r"^[0-9a-f]{64}$")
        with self.assertRaisesRegex(ContractError, "58"):
            committed_contract(self.repo, 58, head)
        with self.assertRaises(ContractError) as missing:
            committed_contract(self.repo, 57, "0" * 40)
        self.assertTrue(str(missing.exception).isprintable())
        self.assertLessEqual(len(str(missing.exception)), 300)
        # Neither a replace reference nor the caller's Git settings change what is read.
        subprocess.run(("git", "commit", "-qam", "changed"), cwd=self.repo, check=True)
        subprocess.run(("git", "replace", head, "HEAD"), cwd=self.repo, check=True)
        with patch.dict(os.environ, {"GIT_DIR": str(self.repo / "nowhere")}):
            self.assertEqual(committed_contract(self.repo, 57, head), facts)

    def test_new_named_contract_rejects_slug_and_created_date_drift(self) -> None:
        directory = self.write_new_contract()
        summary = directory.joinpath("summary-bounded-fix-260808.md")
        original = summary.read_text()
        mutations = (
            ("summary-bounded-fix-260808.md", "summary-other-fix-260808.md"),
            ("created: 2026-08-08", "created: 2026-08-09"),
        )
        for old, new in mutations:
            with self.subTest(new=new):
                summary.write_text(original.replace(old, new))
                with self.assertRaises(ContractError):
                    load_contract(self.repo, self.issue(number=57))
        summary.write_text(original)

    def test_new_named_contract_rejects_ambiguous_summary(self) -> None:
        directory = self.write_new_contract()
        directory.joinpath("summary-second-copy-260808.md").write_text(
            directory.joinpath("summary-bounded-fix-260808.md").read_text()
        )
        with self.assertRaisesRegex(ContractError, "exactly one new summary"):
            load_contract(self.repo, self.issue(number=57))

    def test_legacy_and_readable_directories_for_same_issue_are_a_conflict(self) -> None:
        self.write_contract(number=57)
        self.write_new_contract(number=57)
        with self.assertRaisesRegex(ContractError, "CHANGE_NAME_CONFLICT"):
            load_contract(self.repo, self.issue(number=57))

    def test_dependencies_are_parsed_and_ordered(self) -> None:
        self.write_contract(depends_on="\n  - 3\n  - 7")
        contract = load_contract(self.repo, self.issue())
        self.assertEqual(contract.dependencies, (3, 7))

    def test_dependencies_reject_invalid_self_and_duplicates(self) -> None:
        directory = self.write_contract()
        base = directory.joinpath("00-summary.md").read_text()
        for depends_on in ("\n  - 0", "\n  - nope", "\n  - 12", "\n  - 3\n  - 3"):
            with self.subTest(depends_on=depends_on):
                directory.joinpath("00-summary.md").write_text(
                    base.replace(
                        "status: analyzed",
                        f"depends_on: {depends_on}\nstatus: analyzed",
                    )
                )
                with self.assertRaisesRegex(ContractError, "depends_on"):
                    load_contract(self.repo, self.issue())

    def test_small_contract_requires_measurable_acceptance(self) -> None:
        """#436: the acceptance criteria come from the lite spec, not the Issue body."""
        directory = self.write_contract()
        directory.joinpath("01-spec.md").write_text(
            SPEC.format(number=12, complexity="small").split("## Acceptance criteria")[0]
        )
        with self.assertRaisesRegex(ContractError, "acceptance criteria") as caught:
            load_contract(self.repo, self.issue())
        self.assertEqual(caught.exception.terminal_state, "NEEDS_HUMAN_DECISION")

    def test_small_contract_requires_a_spec(self) -> None:
        """#436 AC-3: a small change without a spec has no git_scope source."""
        self.write_contract(spec=False)
        with self.assertRaisesRegex(ContractError, "01-spec.md"):
            load_contract(self.repo, self.issue())

    def test_small_spec_must_declare_its_own_complexity(self) -> None:
        directory = self.write_contract()
        directory.joinpath("01-spec.md").write_text(SPEC.format(number=12, complexity="complex"))
        with self.assertRaisesRegex(ContractError, "effective_complexity: small"):
            load_contract(self.repo, self.issue())

    def test_complex_contract_requires_spec_and_plan(self) -> None:
        self.write_contract(complexity="complex", change_type="feature", effect="add", spec=False)
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        for missing in ("01-spec.md", "02-plan.md"):
            with self.subTest(missing=missing), self.assertRaisesRegex(ContractError, missing):
                load_contract(self.repo, issue)

    def test_development_phase_complex_contract_needs_spec_and_plan(self) -> None:
        """#444 D3：无高风险 flag 的 development complex 也要 plan。"""
        self.write_contract(complexity="complex", change_type="feature", effect="add", development=True,
                            plan=True)
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        contract = load_contract(self.repo, issue, change_control="development")
        self.assertEqual(contract.effective_complexity, "complex")
        self.assertEqual(contract.required_docs, ("00-summary.md", "01-spec.md", "02-plan.md"))
        self.assertEqual(contract.change_control, "development")

    def test_development_phase_complex_without_plan_declaration_is_rejected(self) -> None:
        """#444 D3：summary 不声明 plan 时报 route minimum。"""
        directory = self.write_contract(complexity="complex", change_type="feature", effect="add",
                                        development=True)
        summary = directory / "00-summary.md"
        summary.write_text(summary.read_text().replace("  - 02-plan.md\n", "", 1))
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        with self.assertRaisesRegex(ContractError, "route minimum roles: plan"):
            load_contract(self.repo, issue, change_control="development")

    def test_development_phase_complex_without_spec_is_rejected(self) -> None:
        self.write_contract(complexity="complex", change_type="feature", effect="add",
                            development=True, spec=False)
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        with self.assertRaisesRegex(ContractError, "01-spec.md"):
            load_contract(self.repo, issue, change_control="development")

    def test_high_risk_development_complex_requires_a_plan(self) -> None:
        """#436 D2（负责人选 A）：含高风险 flag 的 development complex 必须有 plan。"""
        self.write_contract(complexity="complex", change_type="feature", effect="add",
                            risk_flags="\n  - deployment", development=True)
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        with self.assertRaisesRegex(ContractError, "02-plan.md"):
            load_contract(self.repo, issue, change_control="development")

    def test_high_risk_development_complex_with_plan_is_accepted(self) -> None:
        self.write_contract(complexity="complex", change_type="feature", effect="add",
                            risk_flags="\n  - deployment", development=True, plan=True)
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        contract = load_contract(self.repo, issue, change_control="development")
        self.assertEqual(contract.required_docs, ("00-summary.md", "01-spec.md", "02-plan.md"))

    def test_development_phase_still_requires_measurable_acceptance(self) -> None:
        """验收标准来自 spec（#436），门槛不随阶段放宽。"""
        directory = self.write_contract(complexity="complex", change_type="feature", effect="add",
                                        development=True, plan=True)
        directory.joinpath("01-spec.md").write_text(
            SPEC.format(number=12, complexity="complex").split("## Acceptance criteria")[0]
        )
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        with self.assertRaisesRegex(ContractError, "acceptance criteria"):
            load_contract(self.repo, issue, change_control="development")

    def test_production_phase_still_rejects_missing_spec_and_plan(self) -> None:
        """AC4 的对照：production 的行为完全不变，缺省亦然。"""
        self.write_contract(complexity="complex", change_type="feature", effect="add", spec=False)
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        for missing in ("01-spec.md", "02-plan.md"):
            with self.subTest(missing=missing):
                with self.assertRaisesRegex(ContractError, missing):
                    load_contract(self.repo, issue, change_control="production")
                with self.assertRaisesRegex(ContractError, missing):
                    load_contract(self.repo, issue)

    def test_contract_defaults_to_production_change_control(self) -> None:
        self.write_contract()
        contract = load_contract(self.repo, self.issue())
        self.assertEqual(contract.change_control, "production")

    def test_complete_complex_contract_is_accepted(self) -> None:
        self.write_contract(
            complexity="complex", change_type="feature", effect="add", spec=True, plan=True
        )
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        contract = load_contract(self.repo, issue)
        self.assertEqual(contract.effective_complexity, "complex")
        self.assertEqual(
            contract.required_docs,
            ("00-summary.md", "01-spec.md", "02-plan.md"),
        )

    def test_complex_contract_rejects_unresolved_questions(self) -> None:
        directory = self.write_contract(
            complexity="complex", change_type="feature", effect="add", spec=True, plan=True
        )
        directory.joinpath("01-spec.md").write_text(
            SPEC.format(number=12, complexity="complex").replace("无。", "需要决定是否改变 public API。")
        )
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        with self.assertRaisesRegex(ContractError, "未决问题"):
            load_contract(self.repo, issue)

    def test_issue_must_be_open_and_approved(self) -> None:
        self.write_contract()
        closed = self.issue()
        closed["state"] = "closed"
        without_approved = self.issue(labels=["type/bugfix", "complexity/small"])
        for issue in (closed, without_approved):
            with self.subTest(issue=issue), self.assertRaises(ContractError):
                load_contract(self.repo, issue)

    def test_type_and_complexity_labels_are_mutually_consistent(self) -> None:
        self.write_contract()
        cases = (
            ["type/bugfix", "type/docs", "complexity/small", "approved"],
            ["type/bugfix", "complexity/small", "complexity/complex", "approved"],
            ["type/docs", "complexity/small", "approved"],
            ["type/bugfix", "complexity/complex", "approved"],
        )
        for labels in cases:
            with self.subTest(labels=labels), self.assertRaises(ContractError):
                load_contract(self.repo, self.issue(labels=list(labels)))

    def test_summary_issue_and_branch_must_match(self) -> None:
        self.write_contract(number=99, branch="change/12")
        with self.assertRaisesRegex(ContractError, "summary"):
            load_contract(self.repo, self.issue(number=99))

    def test_forced_complex_risk_cannot_run_as_small(self) -> None:
        self.write_contract(risk_flags="\n  - security")
        with self.assertRaisesRegex(ContractError, "forced complex"):
            load_contract(self.repo, self.issue())

    def test_governing_agents_self_modification_is_rejected(self) -> None:
        self.write_contract()
        body = (
            "## Acceptance criteria\n\n"
            "- [ ] The running implementation worker edits its governing AGENTS.md directly."
        )
        with self.assertRaisesRegex(ContractError, "governing AGENTS.md"):
            load_contract(self.repo, self.issue(body=body))

    def test_safe_governing_agents_prohibition_is_not_a_self_mod_request(self) -> None:
        directory = self.write_contract(
            complexity="complex", change_type="feature", effect="add", spec=True, plan=True
        )
        directory.joinpath("01-spec.md").write_text(
            SPEC.format(number=12, complexity="complex")
            + "\n普通 implementation worker 永远不得编辑本运行 governing `AGENTS.md`。\n"
        )
        issue = self.issue(labels=["type/feature", "complexity/complex", "approved"])
        contract = load_contract(self.repo, issue)
        self.assertEqual(contract.effective_complexity, "complex")

    def test_missing_repository_is_external_blocker(self) -> None:
        missing = self.repo / "missing"
        with self.assertRaises(ContractError) as caught:
            load_contract(missing, self.issue())
        self.assertEqual(caught.exception.terminal_state, "BLOCKED_EXTERNAL")



class FlowListHintTests(unittest.TestCase):
    """#442: route.skills written as [a, b] stays rejected, with the supported spelling."""

    def test_nested_flow_list_names_the_comma_separated_form(self) -> None:
        from aisoft_loop.contract import parse_front_matter
        with self.assertRaisesRegex(ContractError, r"flow list.*skills: to-spec, executing-plans"):
            parse_front_matter("---\nissue: 1\nroute:\n  skills: [to-spec, executing-plans]\n---\n")

    def test_top_level_flow_list_is_rejected_with_the_hint(self) -> None:
        from aisoft_loop.contract import parse_front_matter
        with self.assertRaisesRegex(ContractError, r"flow list"):
            parse_front_matter("---\nissue: 1\nrisk_flags: [shared-core]\n---\n")
        self.assertEqual(parse_front_matter("---\nrisk_flags: []\n---\n")["risk_flags"], [])

    def test_other_unsafe_scalars_keep_the_original_message(self) -> None:
        from aisoft_loop.contract import parse_front_matter
        with self.assertRaises(ContractError) as caught:
            parse_front_matter("---\nreason: &anchor value\n---\n")
        self.assertIn("unsafe YAML scalar at line 2", str(caught.exception))
        self.assertNotIn("flow list", str(caught.exception))

if __name__ == "__main__":
    unittest.main()
