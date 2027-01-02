"""The routing table in route-policy.md is the single source of the route card (#395).

These tests read the Markdown table itself, so the five classifier cases of
08 §7.1 and the closed sets enforced by contract.validate_route can never drift
from what the skill tells a session to look up.
"""

from dataclasses import asdict
from pathlib import Path
import re
import unittest

from aisoft_loop.classification import Classification
from aisoft_loop.contract import ContractError, ROUTE_KEYS, ROUTE_VALUES, validate_route

POLICY = Path(__file__).parents[3] / "skills" / "aisoft-platform" / "references" / "route-policy.md"
COLUMNS = (
    "process", "tier", "effort", "method", "verify",
    "review_platform", "review_project", "skills",
)


def _section(text: str, heading: str) -> list[str]:
    lines = text.splitlines()
    start = lines.index(heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return [line for line in lines[start:end] if line.startswith("| ") and not line.startswith("|---")]


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _codes(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def load_policy() -> tuple[dict[str, dict[str, object]], dict[str, str], dict[str, frozenset[str]]]:
    text = POLICY.read_text(encoding="utf-8")
    rows: dict[str, dict[str, object]] = {}
    for line in _section(text, "## 推导表")[1:]:
        cells = _cells(line)
        values = [_codes(cell) for cell in cells[2:]]
        row: dict[str, object] = {name: value[0] for name, value in zip(COLUMNS[:-1], values[:-1])}
        row["skills"] = values[-1]
        rows[cells[0]] = row
    rules = {_cells(line)[0]: _cells(line)[2] for line in _section(text, "## 细化规则")[1:]}
    closed = {
        _cells(line)[0]: frozenset(_codes(_cells(line)[1]))
        for line in _section(text, "## 取值闭集")[1:]
    }
    return rows, rules, closed


def lookup(classification, *, change_control="production", platform_repo=True,
           splits_into_issues=False, provider="claude"):
    from aisoft_loop.route_policy import resolve_route
    result = resolve_route(classification, provider=provider, change_control=change_control,
                           platform_repo=platform_repo, splits_into_issues=splits_into_issues)
    return {**result["route"], "row": result["matched_rules"][0]}


def classified(**overrides: str) -> Classification:
    values = {
        "change_type": "bugfix",
        "requested_complexity": "auto",
        "assessed_complexity": "small",
        "effective_complexity": "small",
        "contract_effect": "restore",
        "reason": "routing case",
        "risk_flags": "[]",
        "required_docs": "\n  - summary",
        "confidence": "high",
        "override_reason": "''",
    }
    values.update(overrides)
    fields = [name for name in values if not (name == "effective_complexity" and values[name] is None)]
    return Classification.from_yaml("\n".join(f"{name}: {values[name]}" for name in fields) + "\n")


COMPLEX_DOCS = "\n  - summary\n  - spec\n  - plan"
PRODUCTION_SKILLS = "to-spec, to-tickets, executing-plans, verification-before-completion"


class RoutePolicyTests(unittest.TestCase):
    def test_policy_has_five_rows_four_rules_and_the_closed_sets(self) -> None:
        rows, rules, closed = load_policy()
        self.assertEqual(sorted(rows), ["R1", "R2", "R3", "R4", "R5"])
        self.assertEqual(sorted(rules), ["C1", "G1", "M1", "V1"])
        self.assertEqual(set(closed), ROUTE_KEYS - {"skills"})

    def test_contract_closed_sets_are_the_policy_closed_sets(self) -> None:
        _, _, closed = load_policy()
        self.assertEqual({name: frozenset(values) for name, values in ROUTE_VALUES.items()}, closed)

    def test_every_table_cell_is_inside_its_closed_set(self) -> None:
        rows, rules, closed = load_policy()
        for key, row in rows.items():
            for name in ("process", "tier", "effort", "method", "verify"):
                self.assertIn(row[name], closed[name], f"{key}.{name}")
            for name in ("review_platform", "review_project"):
                self.assertIn(row[name], closed["review"], f"{key}.{name}")
        self.assertIn(_codes(rules["M1"])[0], closed["method"])
        self.assertIn(_codes(rules["V1"])[0], closed["verify"])

    def test_the_five_classifier_cases_of_08_section_7_1(self) -> None:
        cases = {
            "bugfix/small": (classified(), {
                "row": "R5", "process": "small-direct", "tier": "standard", "effort": "medium",
                "method": "debug-first", "verify": "targeted", "review": "human-merge",
                "skills": "verification-before-completion",
            }),
            "feature/complex": (classified(
                change_type="feature", assessed_complexity="complex", effective_complexity="complex",
                contract_effect="add", required_docs=COMPLEX_DOCS,
            ), {
                "row": "R4", "process": "complex-production", "tier": "frontier", "effort": "high",
                "method": "spec-plan", "verify": "full", "review": "human-merge",
                "skills": "grill-me, " + PRODUCTION_SKILLS,
            }),
            "explicit-small override": (classified(
                requested_complexity="small", assessed_complexity="complex",
                effective_complexity="complex", contract_effect="change",
                risk_flags="\n  - functional-change", required_docs=COMPLEX_DOCS,
                override_reason="'forced complex: functional-change'",
            ), {
                "row": "R4", "process": "complex-production", "tier": "frontier", "effort": "high",
                "method": "spec-plan", "verify": "full", "review": "human-merge",
                "skills": PRODUCTION_SKILLS,
            }),
            "explicit-complex preservation": (classified(
                requested_complexity="complex", assessed_complexity="small",
                effective_complexity="complex", required_docs=COMPLEX_DOCS,
            ), {
                "row": "R4", "process": "complex-production", "tier": "frontier", "effort": "high",
                "method": "spec-plan", "verify": "full", "review": "human-merge",
                "skills": PRODUCTION_SKILLS,
            }),
            "unclear/awaiting-triage": (classified(
                assessed_complexity="needs-human-decision", effective_complexity=None,
                contract_effect="unclear", confidence="low",
            ), {
                "row": "R1", "process": "awaiting-triage", "tier": "frontier", "effort": "high",
                "method": "none", "verify": "none", "review": "none", "skills": "triage",
            }),
        }
        for name, (classification, expected) in cases.items():
            with self.subTest(case=name):
                route = lookup(classification)
                self.assertEqual({key: route[key] for key in expected}, expected)
                self.assertEqual(route["confirm"], "2")

    def test_codex_concrete_default(self):
        route = lookup(classified(requested_complexity="complex", effective_complexity="complex",
                                  required_docs=COMPLEX_DOCS), provider="codex")
        self.assertEqual(route["skills"], "to-spec, to-tickets, implement, issue-session-flow")

    def test_refinements_and_the_other_rows(self) -> None:
        risky = dict(
            change_type="platform", assessed_complexity="complex", effective_complexity="complex",
            contract_effect="change", required_docs=COMPLEX_DOCS + "\n  - verification",
        )
        governance = classified(risk_flags="\n  - platform-governance\n  - shared-core", **risky)
        self.assertEqual(
            {k: lookup(governance)[k] for k in ("row", "effort", "verify", "review", "skills")},
            {"row": "R3", "effort": "max", "verify": "full+reverse-proof",
             "review": "human-merge", "skills": PRODUCTION_SKILLS},
        )
        self.assertEqual(
            lookup(classified(risk_flags="\n  - authorization", **risky))["verify"],
            "full+reverse-proof",
        )
        project = lookup(governance, platform_repo=False)
        self.assertEqual((project["review"], project["skills"]),
                         ("human-merge", PRODUCTION_SKILLS))
        self.assertEqual(lookup(governance, change_control="development")["row"], "R2")
        # #440 C1: the development phase keeps only confirmation point 1.
        self.assertEqual(lookup(governance, change_control="development")["confirm"], "1")
        self.assertEqual(lookup(classified(), change_control="development")["confirm"], "1")
        self.assertEqual(lookup(classified())["confirm"], "2")
        owed = classified(
            change_type="maintenance", requested_complexity="complex", effective_complexity="complex",
            required_docs=COMPLEX_DOCS + "\n  - verification",
        )
        self.assertEqual((lookup(owed)["row"], lookup(owed)["verify"]), ("R4", "full+verification"))
        self.assertEqual(lookup(classified(change_type="docs"))["method"], "implement-only")
        stage = lookup(governance, splits_into_issues=True)
        self.assertEqual(stage["skills"], "grill-me, " + PRODUCTION_SKILLS)
        self.assertEqual(lookup(owed, splits_into_issues=True)["skills"].split(", ")[0], "grill-me")
        self.assertEqual(lookup(classified(), splits_into_issues=True)["skills"],
                         "verification-before-completion")


class ExecutableRouteTests(unittest.TestCase):
    def test_provider_matrix_retains_priority_and_obligations(self):
        from aisoft_loop.route_policy import ROOT, THREE_TOOL_POLICY, resolve_route
        previous = ROOT / 'codex/policy-history' / THREE_TOOL_POLICY / 'route-policy.md'
        samples = [classified(), classified(assessed_complexity="needs-human-decision", effective_complexity=None, contract_effect="unclear", confidence="low"),
                   classified(requested_complexity="complex", effective_complexity="complex", required_docs=COMPLEX_DOCS),
                   classified(change_type="security", requested_complexity="complex", effective_complexity="complex", required_docs=COMPLEX_DOCS)]
        for provider in ('codex', 'claude', 'cursor', 'antigravity', 'kimi'):
            matt = provider in ('codex', 'antigravity', 'kimi')
            for phase in ('production', 'development'):
                for platform in (True, False):
                    for c in samples:
                        with self.subTest(provider=provider, phase=phase, platform=platform, type=c.change_type):
                            r = resolve_route(c, provider=provider, change_control=phase, platform_repo=platform)
                            if provider in ('codex', 'claude', 'cursor'):
                                old = resolve_route(c, provider=provider, change_control=phase,
                                                    platform_repo=platform, policy=previous)
                                for key in ('route', 'documents', 'matched_rules'):
                                    self.assertEqual(r[key], old[key])
                            skills = r['route']['skills'].split(', ')
                            self.assertEqual(r['route']['confirm'], '1' if phase == 'development' else '2')
                            self.assertEqual('C1' in r['matched_rules'], phase == 'development')
                            self.assertNotIn('@', r['route']['skills'])
                            self.assertNotIn('code-review', skills)
                            self.assertEqual(r['route']['review'], 'none' if c.effective_complexity is None else 'human-merge')
                            if phase == 'production' and c.change_type == 'security':
                                self.assertEqual(r['matched_rules'], ['R3'])
                                self.assertEqual((r['route']['verify'], r['route']['effort']), ('full+reverse-proof', 'max'))
                            if r['matched_rules'][0] == 'R1':
                                self.assertEqual(skills, ['triage'])
                                continue
                            self.assertIn('issue-session-flow' if matt else 'verification-before-completion', skills)
                            if r['matched_rules'][0] in ('R3', 'R4'):
                                self.assertIn('implement' if matt else 'executing-plans', skills)
                            else:
                                self.assertNotIn('implement', skills)
                                self.assertNotIn('executing-plans', skills)
                            if phase == 'development' and c.effective_complexity == 'complex':
                                self.assertEqual(r['matched_rules'][0], 'R2')

    def test_provider_required_no_fallback(self):
        from aisoft_loop.route_policy import resolve_route
        from aisoft_loop.contract import ContractError
        for provider in ('', None, 'other'):
            with self.subTest(provider=provider), self.assertRaises(ContractError):
                resolve_route(classified(), provider=provider)

    def test_policy_values_drive_runtime_and_digest(self):
        from aisoft_loop.route_policy import resolve_route
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'policy.md'
            p.write_text(POLICY.read_text().replace('| codex | `implement` | `issue-session-flow` |',
                                                   '| codex | `implement` | `verification-before-completion` |'))
            original = resolve_route(classified(), provider='codex')
            altered = resolve_route(classified(), provider='codex', policy=p)
            self.assertEqual(altered['route']['skills'], 'verification-before-completion')
            self.assertNotEqual(original['policy_sha256'], altered['policy_sha256'])
            p.write_text(p.read_text().replace('complex 且 `change_control: development`', 'unknown condition'))
            from aisoft_loop.contract import ContractError
            with self.assertRaisesRegex(ContractError, 'condition'):
                resolve_route(classified(), provider='codex', policy=p)

    def test_retired_review_values_cannot_drive_the_active_table(self):
        import tempfile
        from aisoft_loop.route_policy import resolve_route
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'policy.md'
            for replacement in ('`cross-provider` | `human-merge` | `@completion`',
                                '`human-merge` | `human-merge` | `@completion`, `code-review`'):
                with self.subTest(replacement=replacement):
                    path.write_text(POLICY.read_text().replace(
                        '`human-merge` | `human-merge` | `@completion`', replacement))
                    with self.assertRaisesRegex(ContractError, 'review obligation'):
                        resolve_route(classified(), provider='codex', policy=path)

    def test_legacy_verification_obligation_survives_resolution(self):
        for provider in ('codex', 'claude', 'cursor'):
            c = classified(change_type='maintenance', requested_complexity='complex', effective_complexity='complex',
                required_docs='\n  - 00-summary.md\n  - 01-spec.md\n  - 02-plan.md\n  - 03-verification.md')
            self.assertEqual(lookup(c, provider=provider)['verify'], 'full+verification')

    def test_cli_preserves_legacy_verification(self):
        import subprocess, json
        from tests.test_contract import ContractTests
        fixture = ContractTests(); fixture.setUp()
        try:
            directory = fixture.write_contract(complexity='complex', change_type='maintenance', spec=True, plan=True)
            summary = directory / '00-summary.md'
            summary.write_text(summary.read_text().replace('  - 02-plan.md', '  - 02-plan.md\n  - 03-verification.md'))
            (directory / '03-verification.md').write_text('---\nissue: 12\n---\n')
            before = summary.read_bytes()
            for provider in ('codex', 'claude', 'cursor', 'antigravity', 'kimi'):
                run = subprocess.run([str(POLICY.parents[3] / 'codex/tools/aisoft'), 'resolve-route', '12',
                                      '--provider', provider, '--repo', str(fixture.repo)], capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(json.loads(run.stdout)['route']['verify'], 'full+verification')
            self.assertEqual(summary.read_bytes(), before)
        finally:
            fixture.tearDown()

    def test_unknown_modifier_action_fails_and_risk_types_are_read(self):
        from aisoft_loop.route_policy import resolve_route
        from aisoft_loop.contract import ContractError
        import tempfile
        c = classified(change_type='reliability', requested_complexity='complex', effective_complexity='complex', required_docs=COMPLEX_DOCS)
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'policy.md'
            p.write_text(POLICY.read_text().replace('`change_type` 为 `security` 或\n`data`', '`change_type` 为 `security`、`reliability` 或\n`data`'))
            self.assertEqual(resolve_route(c, provider='codex', policy=p)['matched_rules'][0], 'R3')
            p.write_text(POLICY.read_text().replace('skills 最前面加', 'skills 末尾加'))
            with self.assertRaisesRegex(ContractError, 'modifier action'):
                resolve_route(c, provider='codex', policy=p)

    def test_cli_resolves_historical_summary_without_rewriting(self):
        import tempfile, subprocess, json
        from tests.test_contract import NEW_SUMMARY
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            directory = repo / 'docs/changes/57-matt-flow'; directory.mkdir(parents=True)
            summary = directory / 'summary-matt-flow-260808.md'
            text = NEW_SUMMARY.format(number=57, change_type='bugfix', complexity='small', effect='restore',
                risk_flags='[]', required_docs='  - summary', documents='  summary: summary-matt-flow-260808.md', branch='change/57-matt-flow')
            summary.write_text(text)
            wrapper = POLICY.parents[3] / 'codex/tools/aisoft'
            run = subprocess.run([str(wrapper), 'resolve-route', '57', '--provider', 'codex', '--repo', str(repo)], text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout)['route']['skills'], 'issue-session-flow')
            self.assertTrue(json.loads(run.stdout)['historical_card'])
            # #442: the phase the route was resolved under is part of the output.
            self.assertEqual(json.loads(run.stdout)['change_control'], 'production')
            from unittest.mock import patch
            from aisoft_loop.route_policy import resolve_issue_route
            with patch('aisoft_loop.route_policy.repository_context', return_value=('development', False)):
                development = resolve_issue_route(repo, 57, 'codex')
            self.assertEqual(development['change_control'], 'development')
            self.assertEqual(development['route']['confirm'], '1')
            self.assertEqual(summary.read_text(), text)
            missing = subprocess.run([str(wrapper), 'resolve-route', '57', '--repo', str(repo)], capture_output=True)
            self.assertNotEqual(missing.returncode, 0)

    def test_new_cards_validate_concrete_provider_and_explicit_overrides(self):
        from dataclasses import asdict
        from aisoft_loop.contract import validate_route, ContractError
        from aisoft_loop.route_policy import resolve_route
        c = classified()
        front = asdict(c)
        front['risk_flags'], front['required_docs'] = list(c.risk_flags), list(c.required_docs)
        front['gitea_url'] = 'http://gitea.test/owner/repo/issues/12'
        front.update(route_provider='codex', route=resolve_route(c, provider='codex', platform_repo=False)['route'])
        validate_route(front)
        for skills in ('', 'unknown', '@completion', 'issue-session-flow, issue-session-flow', 'verification-before-completion'):
            with self.subTest(skills=skills), self.assertRaises(ContractError):
                validate_route({**front, 'route': {**front['route'], 'skills': skills}})
        validate_route({**front, 'route': {**front['route'], 'tier': 'frontier'}, 'override_reason': 'tier: approved stronger model'})
        with self.assertRaises(ContractError):
            validate_route({**front, 'route_provider': 'unknown'})
        for skills in ('code-review', 'issue-session-flow, code-review, code-review'):
            with self.subTest(skills=skills), self.assertRaises(ContractError):
                validate_route({**front, 'route': {**front['route'], 'skills': skills},
                                'override_reason': 'skills previously approved'})
        legacy = dict(front); legacy.pop('route_provider')
        validate_route(legacy)



class RoleBindingTests(unittest.TestCase):
    def summary(self, *, complex_issue=True, platform=False, verification=True):
        from aisoft_loop.route_policy import resolve_route
        docs = COMPLEX_DOCS if complex_issue else "\n  - summary\n  - spec"
        if verification:
            docs += "\n  - verification"
        complexity = "complex" if complex_issue else "small"
        classification = classified(assessed_complexity=complexity, effective_complexity=complexity,
                                    required_docs=docs)
        repository = "admin/aisoft-platform" if platform else "owner/repo"
        return {
            **asdict(classification),
            "required_docs": list(classification.required_docs),
            "risk_flags": list(classification.risk_flags),
            "gitea_url": f"http://gitea.test/{repository}/issues/12",
            "route_provider": "codex",
            "route": resolve_route(classification, provider="codex", platform_repo=platform)["route"],
            "roles": {"planner": "claude", "plan_reviewer": "codex" if complex_issue else "none",
                      "implementer": "codex", "code_reviewer": "cursor" if verification else "none"},
        }

    def test_optional_roles_do_not_add_document_or_provider_requirements(self):
        for platform in (True, False):
            for complex_issue in (True, False):
                front = self.summary(platform=platform, complex_issue=complex_issue, verification=False)
                del front["roles"]
                validate_route(front)
                roles = {"planner": "codex", "implementer": "codex"}
                validate_route({**front, "roles": roles})
                for reviewer in ("none", "codex", "claude", "cursor"):
                    with self.subTest(platform=platform, complex_issue=complex_issue, reviewer=reviewer):
                        validate_route({**front, "roles": {**roles, "plan_reviewer": reviewer,
                                                           "code_reviewer": reviewer}})
        validate_route({})

    def test_roles_require_provider_route_and_resolved_classification(self):
        front = self.summary()
        for absent in (("route",), ("route_provider",), ("route", "route_provider")):
            with self.subTest(absent=absent), self.assertRaisesRegex(ContractError, "roles rule 1:"):
                validate_route({k: v for k, v in front.items() if k not in absent})
        # R1 wins even if effective_complexity still reads complex.
        for process in ("awaiting-triage", "complex-production"):
            with self.subTest(process=process), self.assertRaisesRegex(ContractError, "roles rule 1:"):
                validate_route({**front, "confidence": "low", "route": {**front["route"], "process": process}})

    def test_exact_role_keys_and_provider_domains(self):
        front = self.summary()
        roles = front["roles"]
        for invalid in ("codex", [], {}, {**roles, "observer": "cursor"},
                        {k: v for k, v in roles.items() if k != "planner"},
                        {k: v for k, v in roles.items() if k != "code_reviewer"}):
            with self.subTest(roles=invalid), self.assertRaisesRegex(ContractError, "roles rule 2:"):
                validate_route({**front, "roles": invalid})
        for key in roles:
            invalid_values = ("unknown", "none") if key in ("planner", "implementer") else ("unknown",)
            for value in invalid_values:
                with self.subTest(key=key, value=value), self.assertRaisesRegex(ContractError, "roles rule 3:"):
                    validate_route({**front, "roles": {**roles, key: value}})

    def test_implementer_matches_route_provider(self):
        front = self.summary()
        front["roles"]["implementer"] = "claude"
        with self.assertRaisesRegex(ContractError, "roles rule 4:"):
            validate_route(front)


class DocumentObligationTests(unittest.TestCase):
    """#436: the 文档义务 table, its D2 risk split, and the confirmation point 1 preflight."""

    def obligations(self, classification, change_control="production", policy=None):
        from aisoft_loop.route_policy import document_obligations
        return document_obligations(classification, change_control=change_control, policy=policy)

    def test_every_route_owes_a_spec_and_the_plan_follows_risk(self):
        small = classified(required_docs="\n  - summary\n  - spec")
        complex_ = classified(change_type="feature", assessed_complexity="complex",
                              effective_complexity="complex", contract_effect="add", required_docs=COMPLEX_DOCS)
        risky = classified(change_type="feature", assessed_complexity="complex", effective_complexity="complex",
                           contract_effect="add", risk_flags="\n  - platform-governance", required_docs=COMPLEX_DOCS)
        data = classified(change_type="data", assessed_complexity="complex", effective_complexity="complex",
                          contract_effect="change", required_docs=COMPLEX_DOCS)
        unresolved = classified(contract_effect="unclear", effective_complexity=None)
        cases = [
            (small, "production", "D6", "lite", "required", ["summary", "spec", "plan"]),
            (small, "development", "D5", "lite", "none", ["summary", "spec"]),
            (complex_, "development", "D3", "lite", "required", ["summary", "spec", "plan"]),
            (risky, "development", "D2", "full", "required", ["summary", "spec", "plan"]),
            (data, "development", "D2", "full", "required", ["summary", "spec", "plan"]),
            (complex_, "production", "D4", "full", "required", ["summary", "spec", "plan"]),
            (risky, "production", "D4", "full", "required", ["summary", "spec", "plan"]),
            (unresolved, "production", "D1", "none", "none", ["summary"]),
        ]
        for classification, phase, row, spec, plan, roles in cases:
            with self.subTest(row=row, phase=phase, type=classification.change_type):
                got = self.obligations(classification, phase)
                self.assertEqual((got["row"], got["spec"], got["plan"], got["required_docs"]),
                                 (row, spec, plan, roles))

    def test_declared_verification_is_kept(self):
        small = classified(required_docs="\n  - summary\n  - spec\n  - verification")
        self.assertEqual(self.obligations(small, "development")["required_docs"], ["summary", "spec", "verification"])
        self.assertEqual(self.obligations(small)["required_docs"], ["summary", "spec", "plan", "verification"])

    def test_route_resolution_reports_the_obligation(self):
        from aisoft_loop.route_policy import resolve_route
        result = resolve_route(classified(), provider="claude")
        self.assertEqual(result["documents"]["row"], "D6")
        result = resolve_route(classified(), provider="claude", change_control="development")
        self.assertEqual(result["documents"]["row"], "D5")

    def test_edited_obligation_rows_fail_closed(self):
        import tempfile
        from aisoft_loop.contract import ContractError
        text = POLICY.read_text(encoding="utf-8")
        for old, new, message in (
            ("| D3 | R2 | `lite` | `required` |", "| D3 | R2 或 R3 | `lite` | `required` |", "document obligation rows"),
            ("| D5 | R5 且 `change_control: development` | `lite` | `none` |",
             "| D5 | R5 | `lite` | `none` |", "document obligation rows"),
            ("| D6 | R5 | `lite` | `required` |", "| D6 | R5 | `brief` | `required` |", "document obligation values"),
            ("| D4 | R3 或 R4 | `full` | `required` |", "| D4 | R3 或 R4 | `full` | `optional` |", "document obligation values"),
        ):
            with self.subTest(new=new), tempfile.TemporaryDirectory() as temp:
                self.assertIn(old, text)
                policy = Path(temp) / "route-policy.md"
                policy.write_text(text.replace(old, new), encoding="utf-8")
                with self.assertRaisesRegex(ContractError, message):
                    self.obligations(classified(), policy=policy)

    def preflight_repo(self, temp, *, spec_front="git_scope:\n  - change.txt\n  - {summary}\n  - {spec}\n"):
        repo = Path(temp)
        directory = repo / "docs/changes/57-matt-flow"
        directory.mkdir(parents=True)
        names = {"summary": "summary-matt-flow-260808.md", "spec": "spec-matt-flow-260808.md"}
        from tests.test_contract import NEW_SUMMARY
        (directory / names["summary"]).write_text(NEW_SUMMARY.format(
            number=57, change_type="bugfix", complexity="small", effect="restore", risk_flags="[]",
            required_docs="  - summary\n  - spec",
            documents=f"  summary: {names['summary']}\n  spec: {names['spec']}", branch="change/57-matt-flow"))
        paths = {role: f"docs/changes/57-matt-flow/{name}" for role, name in names.items()}
        (directory / names["spec"]).write_text(
            "---\nissue: 57\nbranch: change/57-matt-flow\neffective_complexity: small\ncreated: 2026-08-08\n"
            + spec_front.format(**paths) + "---\n\n## Acceptance criteria\n\n- [ ] AC-1 works\n")
        return repo, directory, names

    def development_phase(self):
        """These fixtures are small contracts without a plan, which only D5 allows (#486)."""
        from unittest.mock import patch
        patcher = patch("aisoft_loop.route_policy.repository_context", return_value=("development", False))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_preflight_passes_a_complete_lite_contract(self):
        import tempfile
        from aisoft_loop.route_policy import document_preflight
        self.development_phase()
        with tempfile.TemporaryDirectory() as temp:
            repo, _, _ = self.preflight_repo(temp)
            self.assertEqual(document_preflight(repo, 57), [])

    def test_preflight_scope_capacity_and_literal_blocks(self):
        import tempfile
        from aisoft_loop.route_policy import document_preflight
        self.development_phase()
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp)
            path = directory / names["spec"]
            start = path.read_text().split("\n---\n")[0]
            full = start + "".join(f"\n  - file{i}" for i in range(509))
            old = "\ngit_history_paths:" + "".join(f"\n  - file{i}" for i in range(512))
            for block, ok in ((full + old, True), (full + "\n  - extra", False),
                              (start + old + "\n  - extra", False), (start + "\n  - change.txt", False),
                              (start + "\n\n  - tail", False), (start + "\n  - 'quoted'", False),
                              (start + "\ngit_history_head: a", False),
                              (start + "\ngit_history_paths:\n  - DOCS%2Fchanges/58/x", False)):
                path.write_text(block + "\n---\n")
                with self.subTest(end=block[-25:]):
                    self.assertEqual(document_preflight(repo, 57) == [], ok)

    def test_preflight_names_each_gap_and_its_remedy(self):
        """#436 AC-6: missing spec, missing git_scope and a git_scope that omits a mapped document."""
        import tempfile
        from aisoft_loop.route_policy import document_preflight
        self.development_phase()
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp, spec_front="")
            self.assertEqual(len(document_preflight(repo, 57)), 1)
            self.assertIn("spec 缺 git_scope", document_preflight(repo, 57)[0])
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp, spec_front="git_scope:\n  - change.txt\n  - {spec}\n")
            self.assertEqual(document_preflight(repo, 57),
                             [f"spec 的 git_scope 漏了映射文档 docs/changes/57-matt-flow/{names['summary']}"])
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp)
            summary = directory / names["summary"]
            summary.write_text(summary.read_text().replace("  - spec\n", "").replace(f"  spec: {names['spec']}\n", ""))
            (directory / names["spec"]).unlink()
            gaps = document_preflight(repo, 57)
            self.assertEqual(len(gaps), 1)
            self.assertIn("summary required_docs 缺 spec", gaps[0])
            self.assertIn("文档义务 D5", gaps[0])
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp)
            spec = directory / names["spec"]
            spec.write_text(spec.read_text().replace("branch: change/57-matt-flow", "branch: change/58-other"))
            self.assertIn("spec 的 issue/branch", document_preflight(repo, 57)[0])
        with tempfile.TemporaryDirectory() as temp:
            # Summary and spec agreeing on a wrong branch is still wrong: the directory names it.
            repo, directory, names = self.preflight_repo(temp)
            for name in names.values():
                path = directory / name
                path.write_text(path.read_text().replace("branch: change/57-matt-flow", "branch: change/57-wrong-branch"))
            self.assertEqual(document_preflight(repo, 57), [
                "summary 的 branch 必须是 change/57-matt-flow",
                "spec 的 issue/branch 必须是 57 与 change/57-matt-flow"])

    def test_preflight_requires_a_plan_for_development_complex(self):
        """#444 AC-2: a new D3 contract without a plan never passes confirmation point 1."""
        import tempfile
        from unittest.mock import patch
        from aisoft_loop.route_policy import document_preflight
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp)
            summary = directory / names["summary"]
            summary.write_text(summary.read_text().replace("change_type: bugfix", "change_type: feature")
                               .replace(": small", ": complex").replace("contract_effect: restore", "contract_effect: add"))
            with patch("aisoft_loop.route_policy.repository_context", return_value=("development", False)):
                gaps = document_preflight(repo, 57)
            self.assertEqual(len(gaps), 1)
            self.assertIn("summary required_docs 缺 plan", gaps[0])
            self.assertIn("文档义务 D3", gaps[0])
            # Declaring, mapping and covering the plan clears the gap.
            plan_name = "plan-matt-flow-260808.md"
            summary.write_text(summary.read_text().replace("  - spec\n", "  - spec\n  - plan\n", 1)
                               .replace(f"  spec: {names['spec']}\n", f"  spec: {names['spec']}\n  plan: {plan_name}\n", 1))
            (directory / plan_name).write_text("---\nissue: 57\nbranch: change/57-matt-flow\ncreated: 2026-08-08\n---\n\n# Plan\n")
            spec = directory / names["spec"]
            spec.write_text(spec.read_text().replace("git_scope:\n", f"git_scope:\n  - docs/changes/57-matt-flow/{plan_name}\n", 1))
            with patch("aisoft_loop.route_policy.repository_context", return_value=("development", False)):
                self.assertEqual(document_preflight(repo, 57), [])

    def test_preflight_and_classify_report_a_missing_mapped_file(self):
        """Round 2: a mapped spec whose file is missing still yields a GAP, also from the CLI."""
        import subprocess, tempfile
        from aisoft_loop.route_policy import document_preflight
        with tempfile.TemporaryDirectory() as temp:
            repo, directory, names = self.preflight_repo(temp)
            (directory / names["spec"]).unlink()
            gaps = document_preflight(repo, 57)
            self.assertEqual(len(gaps), 1)
            self.assertIn("映射文档不完整", gaps[0])
            self.assertIn(names["spec"], gaps[0])
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            wrapper = POLICY.parents[3] / "codex/tools/aisoft"
            # classify continues into the broker step, which this fixture has no access to;
            # only the route card lines it prints first are asserted.
            run = subprocess.run([str(wrapper), "classify", "57", "--repo", str(repo)], text=True,
                                 capture_output=True)
            self.assertIn("文档预检 #57: GAP", run.stdout)
            self.assertIn("映射文档不完整", run.stdout)

    def test_legacy_inferred_optional_documents_are_not_obligations(self):
        """A legacy summary infers four basenames; only its declared required_docs are present."""
        from aisoft_loop.route_policy import declared_documents
        inferred = {"summary": "00-summary.md", "spec": "01-spec.md", "plan": "02-plan.md",
                    "verification": "03-verification.md"}
        legacy = {"required_docs": ["00-summary.md", "01-spec.md"]}
        self.assertEqual(declared_documents(legacy, inferred),
                         {"summary": "00-summary.md", "spec": "01-spec.md"})
        explicit = {"required_docs": ["summary", "spec"], "documents": {"summary": "s.md", "spec": "p.md"}}
        self.assertEqual(declared_documents(explicit, {"summary": "s.md", "spec": "p.md"}),
                         {"summary": "s.md", "spec": "p.md"})


if __name__ == "__main__":
    unittest.main()


class PreC1CardTests(unittest.TestCase):
    """#440: development cards written before rule C1 still carry confirm 2."""

    SUMMARY = {
        "change_type": "feature", "requested_complexity": "auto", "assessed_complexity": "complex",
        "effective_complexity": "complex", "contract_effect": "change", "reason": "synthetic",
        "risk_flags": [], "required_docs": ["summary", "spec"], "confidence": "high",
        "override_reason": "", "route_provider": "claude",
    }

    def card(self, phase, **changes):
        from aisoft_loop.route_policy import resolve_route
        from aisoft_loop.contract import _classification_from_front_matter
        route = resolve_route(_classification_from_front_matter(self.SUMMARY), provider="claude",
                              change_control=phase, platform_repo=False)["route"]
        return {**self.SUMMARY, "route": {**route, **changes}}

    def test_stored_confirm_2_stays_valid_in_development(self):
        from aisoft_loop.route_policy import validate_provider_route
        validate_provider_route(self.card("development", confirm="2"),
                                change_control="development", platform_repo=False)
        validate_provider_route(self.card("development"), change_control="development", platform_repo=False)

    def test_confirm_1_is_never_accepted_where_policy_says_2(self):
        from aisoft_loop.contract import ContractError
        from aisoft_loop.route_policy import validate_provider_route
        dev_card = self.card("development")
        self.assertEqual(dev_card["route"]["confirm"], "1")
        # The same development card read under production keeps failing closed.
        with self.assertRaisesRegex(ContractError, "confirm"):
            validate_provider_route({**dev_card, "route": {**self.card("production")["route"], "confirm": "1"}},
                                    change_control="production", platform_repo=False)
