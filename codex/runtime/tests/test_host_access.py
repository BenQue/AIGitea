from __future__ import annotations

import contextlib
import io
import json
import os
import re
import stat
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import aisoft_host_access.broker as broker_module
import aisoft_host_access.cli as cli_module
import aisoft_host_access.project_cli as project_cli_module
import aisoft_main_integration as integration_module
import aisoft_worktree_owner as owner_module
from aisoft_host_access.broker import (
    BrokerError,
    CredentialResolver,
    ExactPushRequest,
    HostAccessBroker,
    ResolvedCredential,
    _parse_credential_protocol,
    credential_from_protocol,
)
from aisoft_host_access.cli import main as host_access_cli_main
from aisoft_host_access.contract import AccessContractError, load_access_contract
from aisoft_host_access.runner import GovernedHostRunner
from aisoft_worktree_owner import (
    SESSION_ENV, WorktreeOwnerError, claim as claim_worktree, read_marker, record_push,
)


ROOT = Path(__file__).resolve().parents[3]


def manifest_contexts(repository: str) -> list[str]:
    """The required contexts this platform declares for one exact repository.

    Fixtures that stand for a live branch protection have to agree with the
    manifest, because that comparison is what the audit performs. Copying the
    strings in by hand makes the fixture go stale the moment a project gains a
    required context, and the red then lands here rather than where the
    manifest changed (#312).
    """
    raw = json.loads(
        (ROOT / "codex/tests/fixtures/manifests/gitea-governance.json").read_text(encoding="utf-8")
    )
    entry = next(item for item in raw["repositories"] if item["name"] == repository)
    return list(entry["status_check_contexts"])


ACCESS = ROOT / "codex/tests/fixtures/manifests/host-access-broker.json"
GOVERNANCE = ROOT / "codex/tests/fixtures/manifests/gitea-governance.json"
LABELS = ROOT / "codex/config/gitea-labels.json"


def extended_permission(identity: str, permission: str) -> dict[str, object]:
    return {
        "permission": permission,
        "role_name": permission,
        "user": {
            "id": 219,
            "login": identity,
            "login_name": identity,
            "source_id": 0,
            "full_name": "Sanitized Collaborator",
            "email": "",
            "avatar_url": "https://example.invalid/avatar.png",
            "html_url": "https://example.invalid/user",
            "language": "en-US",
            "is_admin": False,
            "last_login": "2026-08-28T00:00:00Z",
            "created": "2026-08-01T00:00:00Z",
            "restricted": False,
            "active": True,
            "prohibit_login": False,
            "location": "",
            "website": "",
            "description": "",
            "visibility": "limited",
            "followers_count": 0,
            "following_count": 0,
            "starred_repos_count": 0,
            "username": identity,
        },
    }


class StaticCredentials:
    def __init__(self, *, mismatch: bool = False) -> None:
        self.mismatch = mismatch

    def resolve(self, project, operation):
        if operation.identity_route in {"manager-audit", "manager-mutation"}:
            token = "token-manager" if operation.identity_route == "manager-audit" else "token-manager-mutation"
            return ResolvedCredential("aisoft-platform-manager", token)
        identity = "wrong-agent" if self.mismatch else project.project_agent
        return ResolvedCredential(identity, "token-agent")


class HostAccessContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = load_access_contract(ACCESS, GOVERNANCE)

    def test_exact_projects_and_no_merge_or_vm_profile_surface(self) -> None:
        self.assertEqual(len(self.contract.projects), 7)
        names = {item.name for item in self.contract.operations}
        self.assertEqual(len(names), 35)
        # #483: the head-bound push is a separate operation; the old one keeps
        # its single argument, so no existing caller changes.
        for name, arguments in (("git.push.change", ("branch",)),
                                ("git.push.change.expected", ("branch", "sha"))):
            operation = self.contract.operation(name)
            self.assertEqual((operation.identity_route, operation.mutating, operation.arguments),
                             ("project-agent", True, arguments))
        # #391 (ADR 0002): the merge and VM profile operations left main.
        self.assertFalse(any("merge" in value for value in names))
        self.assertFalse(any(value.startswith("vm.profile.") for value in names))
        self.assertFalse(any("shell" in value or "url" in value for value in names))
        with self.assertRaises(AccessContractError):
            self.contract.operation("git.push.main")

    def test_restored_deltadb_is_mac_only_and_uses_its_exact_identity(self) -> None:
        project = self.contract.project("deltadb")
        self.assertEqual(project.repository, "DeltaDB")
        self.assertEqual(project.project_agent, "deltadb-agent")
        self.assertEqual(project.mac_checkout, "/Users/benque/Projects/DeltaDB")
        self.assertEqual(project.git_remote_name, "origin")
        self.assertEqual(project.dependency_read_targets, ())
        for project_id in ("rsdesign-new", "wmpda", "sap-table-migrate"):
            with self.subTest(project_id=project_id):
                with self.assertRaises(AccessContractError):
                    self.contract.project(project_id)

    def _load_mutated_access(self, mutate):
        raw = json.loads(ACCESS.read_text())
        mutate(raw)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "access.json"
            path.write_text(json.dumps(raw))
            return load_access_contract(path, GOVERNANCE)

    def test_retired_vm_profile_keys_are_rejected(self) -> None:
        # #391 (ADR 0002): VM profiles left with the Development Loop; only the
        # runtime user that orbstack.vm.units.read reads remains.
        def project_profile(raw):
            next(project for project in raw["projects"]
                 if project["project_id"] == "deltadb")["vm_profile"] = None

        def policy(raw):
            raw["vm_profile_policy"] = {"runtime_user": "coder"}

        def tool(raw):
            raw["mac_host"]["vm_profile_tool"] = "/usr/local/libexec/aisoft/project-profile-migration"

        for mutate in (project_profile, policy, tool):
            with self.subTest(mutate=mutate.__name__):
                with self.assertRaises(AccessContractError):
                    self._load_mutated_access(mutate)
        self.assertEqual(self.contract.raw["vm_runtime"], {"runtime_user": "coder"})

    def test_retired_application_targets_key_is_rejected(self) -> None:
        # #373 retired the #340 preflight operation together with its key.
        with self.assertRaisesRegex(AccessContractError, "host access manifest"):
            self._load_mutated_access(
                lambda raw: raw.update({"application_targets": []})
            )

    def test_manifest_fixed_remote_defaults_and_rejects_unsafe_names(self) -> None:
        gitea_remote_projects = {"alphaapp", "gamma-board"}
        remotes = {project.project_id: project.git_remote_name
                   for project in self.contract.projects}
        for project_id in gitea_remote_projects:
            self.assertEqual(remotes[project_id], "gitea")
        self.assertTrue(all(
            remote == "origin" for project_id, remote in remotes.items()
            if project_id not in gitea_remote_projects
        ))
        raw = json.loads(ACCESS.read_text())
        for project_id in gitea_remote_projects:
            declared = next(
                project for project in raw["projects"]
                if project["project_id"] == project_id
            )
            self.assertEqual(declared["git_remote_name"], "gitea")
        self.assertTrue(all(
            "git_remote_name" not in project for project in raw["projects"]
            if project["project_id"] not in gitea_remote_projects
        ))

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "access.json"
            for invalid in (
                "", "../gitea", "https://attacker.invalid", "gitea remote",
                "+gitea", "gitea..backup", "gitea.lock",
            ):
                with self.subTest(invalid=invalid):
                    candidate = json.loads(ACCESS.read_text())
                    next(
                        project for project in candidate["projects"]
                        if project["project_id"] == "alphaapp"
                    )["git_remote_name"] = invalid
                    path.write_text(json.dumps(candidate))
                    with self.assertRaises(AccessContractError):
                        load_access_contract(path, GOVERNANCE)

    def test_governed_issue_and_pull_operations_have_exact_typed_fields(self) -> None:
        expected = {
            "gitea.issue.create": ("title", "body", "entry_label"),
            "gitea.issue.read": ("number",),
            "gitea.issue.update": ("number", "title", "body"),
            "gitea.issue.comment": ("number", "comment"),
            "gitea.issue.comments.read": ("number",),
            "gitea.issue.list": ("state",),
            "gitea.issue.state.set": ("number", "state"),
            "gitea.pull.create": ("issue", "title", "body"),
            "gitea.pull.read": ("number",),
            "gitea.pull.update": ("number", "issue", "title", "body"),
            "gitea.commit.status.read": ("sha",),
            "gitea.actions.run.read": ("sha",),
            "gitea.actions.job.logs.read": ("job",),
        }
        for name, arguments in expected.items():
            with self.subTest(name=name):
                operation = self.contract.operation(name)
                self.assertEqual(operation.identity_route, "project-agent")
                self.assertEqual(operation.arguments, arguments)
        forbidden_words = ("merge", "url", "owner", "repository", "method", "path", "json")
        for operation in self.contract.operations:
            self.assertFalse(any(word in operation.name for word in forbidden_words))
            self.assertTrue(set(operation.arguments).isdisjoint(forbidden_words))
        audit = self.contract.operation("host.access.audit")
        self.assertEqual(audit.identity_route, "manager-audit")
        self.assertFalse(audit.mutating)
        self.assertEqual(audit.arguments, ())
        onboarding = self.contract.operation("host.onboarding.check")
        self.assertEqual(onboarding.identity_route, "manager-audit")
        self.assertFalse(onboarding.mutating)
        self.assertEqual(onboarding.arguments, ())

    def test_identity_routes_are_least_privilege(self) -> None:
        project = self.contract.project("alphaapp")
        self.assertEqual(
            self.contract.identity_for(project, self.contract.operation("gitea.repo.read")),
            "alphaapp-agent",
        )
        self.assertEqual(
            self.contract.identity_for(project, self.contract.operation("gitea.protection.read")),
            "aisoft-platform-manager",
        )
        self.assertNotEqual(project.project_agent, self.contract.governance.human_merge_identity)
        self.assertEqual(
            self.contract.change_branch("change/75-readable-change-names"),
            "change/75-readable-change-names",
        )

    def test_mac_credentials_are_project_scoped_protected_files(self) -> None:
        bindings = self.contract.raw["identity_bindings"]
        self.assertEqual(bindings["manager_audit"], {
            "identity": "aisoft-platform-manager",
            "credential_kind": "protected-file",
            "relative_path": "manager/audit.token",
        })
        self.assertEqual(bindings["manager_mutation"], {
            "identity": "aisoft-platform-manager",
            "credential_kind": "protected-file",
            "relative_path": "manager/mutation.token",
        })
        self.assertEqual(bindings["project_agent"], {
            "credential_kind": "protected-file",
            "relative_path_template": "projects/{project_id}/project-agent.token",
            "account_source": "manifest-project-agent",
        })
        mac = self.contract.raw["mac_host"]
        self.assertEqual(
            self.contract.raw["site"]["credential_root_mac"],
            "/Users/benque/Library/Application Support/AISoftPlatform/credentials",
        )
        self.assertEqual(mac["credential_owner"], "benque")
        self.assertEqual(mac["credential_directory_mode"], "700")
        self.assertEqual(mac["credential_file_mode"], "600")

        runtime = "\n".join(
            path.read_text() for path in
            (ROOT / "codex/runtime/aisoft_host_access").glob("*")
            if path.is_file()
        )
        self.assertNotIn("/usr/bin/security", runtime)
        self.assertNotIn("SecKeychain", runtime)
        self.assertNotIn("SecItemCopyMatching", runtime)
        self.assertNotIn("macos-keychain", runtime)

    def test_extra_key_and_project_agent_mismatch_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "access.json"
            raw = json.loads(ACCESS.read_text())
            raw["unexpected"] = True
            path.write_text(json.dumps(raw))
            with self.assertRaises(AccessContractError):
                load_access_contract(path, GOVERNANCE)
            raw.pop("unexpected")
            raw["projects"][0]["project_agent"] = "betaapp-agent"
            path.write_text(json.dumps(raw))
            with self.assertRaises(AccessContractError):
                load_access_contract(path, GOVERNANCE)

    def test_keychain_or_arbitrary_credential_file_contract_is_rejected(self) -> None:
        mutations = (
            ("identity_bindings", "manager_audit", "credential_kind", "macos-keychain"),
            ("identity_bindings", "manager_audit", "relative_path", "../audit.token"),
            ("identity_bindings", "project_agent", "relative_path_template", "{project_id}.token"),
            ("site", "credential_root_mac", None, "/Users/benque/MyDocs/AISoftPlatform/.git/token"),
            ("mac_host", "credential_directory_mode", None, "755"),
            ("mac_host", "credential_file_mode", None, "644"),
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "access.json"
            for mutation in mutations:
                with self.subTest(mutation=mutation):
                    raw = json.loads(ACCESS.read_text())
                    if mutation[0] == "identity_bindings":
                        raw[mutation[0]][mutation[1]][mutation[2]] = mutation[3]
                    else:
                        raw[mutation[0]][mutation[1]] = mutation[3]
                    path.write_text(json.dumps(raw))
                    with self.assertRaises(AccessContractError):
                        load_access_contract(path, GOVERNANCE)

    def _site_swapped(self, temporary: str, **site_overrides: str) -> tuple[Path, Path]:
        """Write a manifest pair whose site is another installation entirely (#396)."""
        site = {
            "gitea_url": "https://forge.example.test:8443",
            "orbstack_machine": "ci-box",
            "orbstack_user": "ops",
            "credential_root_mac": "/Users/ops/Library/Application Support/Forge/credentials",
            "credential_root_vm": "/home/ops/.config/forge/credentials",
            "platform_checkout_mac": "/Users/ops/src/Platform",
            "platform_checkout_vm": "/mnt/mac/Users/ops/src/Platform",
            "npm_registry": "https://npm.example.test/",
        }
        site.update(site_overrides)
        raw = json.loads(ACCESS.read_text())
        governance = json.loads(GOVERNANCE.read_text())
        raw["site"] = site
        raw["mac_host"]["credential_owner"] = site["orbstack_user"]
        for project in raw["projects"]:
            if project["repository"] == "aisoft-platform":
                project["mac_checkout"] = site["platform_checkout_mac"]
        governance["base_url"] = "https://forge.example.test:8443"
        access_path = Path(temporary) / "access.json"
        governance_path = Path(temporary) / "governance.json"
        access_path.write_text(json.dumps(raw))
        governance_path.write_text(json.dumps(governance))
        return access_path, governance_path

    def test_another_site_validates_without_code_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            contract = load_access_contract(*self._site_swapped(temporary))
        self.assertEqual(contract.raw["site"]["orbstack_machine"], "ci-box")
        host_operation = next(
            item for item in contract.operations if item.identity_route == "host-operator")
        self.assertEqual(contract.identity_for(contract.projects[0], host_operation), "ops")
        runtime = "\n".join(
            path.read_text() for path in
            (ROOT / "codex/runtime/aisoft_host_access").glob("*.py")
        )
        for literal in ("benque", "gitea-ci", "/Users/"):
            self.assertNotIn(literal, runtime)

    def test_site_values_are_checked_by_shape_and_cross_reference(self) -> None:
        cases = {
            "relative-root": {"credential_root_vm": "home/ops/credentials"},
            "unnormalized": {"platform_checkout_vm": "/mnt/mac/../ops"},
            "filesystem-root": {"credential_root_vm": "/"},
            "root-in-checkout": {
                "credential_root_mac": "/Users/ops/src/Platform/.git/credentials"},
            "root-in-project": {"credential_root_mac": "/Users/benque/Projects/AlphaApp/creds"},
            "double-slash-root-in-checkout": {
                "credential_root_mac": "//Users/ops/src/Platform/creds"},
            "gitea-mismatch": {"gitea_url": "https://other.example.test"},
            "machine-not-identifier": {"orbstack_machine": "ci box"},
            "registry-credentials": {"npm_registry": "https://user:pw@npm.example.test/"},
            "registry-query": {"npm_registry": "https://npm.example.test/?token=x"},
            "registry-scheme": {"npm_registry": "REPLACE_WITH_SITE_NPM_REGISTRY"},
            "registry-port-text": {"npm_registry": "http://npm.example.test:abc/"},
            "registry-port-range": {"npm_registry": "http://npm.example.test:99999/"},
        }
        for name, overrides in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temporary:
                with self.assertRaises(AccessContractError):
                    load_access_contract(*self._site_swapped(temporary, **overrides))
        with tempfile.TemporaryDirectory() as temporary:
            access_path, governance_path = self._site_swapped(temporary)
            for mutate in (
                lambda raw: raw["mac_host"].__setitem__("credential_owner", "someone"),
                lambda raw: raw["site"].pop("npm_registry"),
                lambda raw: raw["mac_host"].__setitem__("orbstack_machine", "ci-box"),
                lambda raw: next(
                    project for project in raw["projects"]
                    if project["repository"] == "aisoft-platform"
                ).__setitem__("mac_checkout", "/Users/ops/elsewhere"),
            ):
                raw = json.loads(access_path.read_text())
                mutate(raw)
                broken = Path(temporary) / "broken.json"
                broken.write_text(json.dumps(raw))
                with self.subTest(mutation=mutate), self.assertRaises(AccessContractError):
                    load_access_contract(broken, governance_path)

    def test_unknown_project_operation_and_arbitrary_argument_are_denied(self) -> None:
        broker = HostAccessBroker(self.contract, credentials=StaticCredentials())
        with self.assertRaisesRegex(BrokerError, "explicitly managed"):
            broker.execute("unknown", "gitea.repo.read")
        with self.assertRaisesRegex(BrokerError, "allowlisted"):
            broker.execute("betaapp", "shell.run")
        with self.assertRaisesRegex(BrokerError, "arguments"):
            broker.execute("betaapp", "gitea.repo.read", state="all")


class MattRepositoryAdapterTests(unittest.TestCase):
    def test_agent_configuration_matches_canonical_templates(self) -> None:
        for name in ("issue-tracker.md", "triage-labels.md", "domain.md"):
            with self.subTest(name=name):
                actual = ROOT / "docs/agents" / name
                template = ROOT / "templates/docs/agents" / name
                expected = template.read_bytes()
                self.assertEqual(
                    actual.read_bytes(), expected,
                )

    def test_claude_has_one_aisoft_agent_skills_block(self) -> None:
        content = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertEqual(content.count("## Agent skills"), 1)
        for expected in (
            "AISoftPlatform Gitea",
            "docs/agents/issue-tracker.md",
            "namespaced Matt triage labels",
            "docs/agents/triage-labels.md",
            "single-context",
            "docs/agents/domain.md",
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, content)


class HostAccessBrokerTests(unittest.TestCase):
    # #298: every change worktree these tests build is claimed by this session,
    # and the broker reads the caller's identity out of the environment. A test
    # that wants to be somebody else overrides it for its own call.
    OWNER_SESSION = "owner-session"

    def setUp(self) -> None:
        self.contract = load_access_contract(ACCESS, GOVERNANCE)
        previous = os.environ.get(SESSION_ENV)
        os.environ[SESSION_ENV] = self.OWNER_SESSION

        def restore() -> None:
            if previous is None:
                os.environ.pop(SESSION_ENV, None)
            else:
                os.environ[SESSION_ENV] = previous

        self.addCleanup(restore)

    def _claim(
        self, worktree, branch: str, session: str | None = None, takeover: bool = False
    ) -> None:
        """Claim a change worktree for its owning session, the way a real
        session does right after `git worktree add`."""
        claim_worktree(
            self._git(["rev-parse", "--absolute-git-dir"], cwd=worktree),
            branch=branch,
            session=session or self.OWNER_SESSION,
            worktree=worktree,
            takeover=takeover,
        )

    def transport(self, method, url, headers, body):
        self.assertEqual(method, "GET")
        self.assertIsNone(body)
        token = headers["Authorization"].removeprefix("token ")
        if url.endswith("/api/v1/user"):
            login = "aisoft-platform-manager" if token == "token-manager" else "betaapp-agent"
            return 200, {}, json.dumps({"login": login, "is_admin": False}).encode()
        if url.endswith("/branch_protections/main"):
            return 200, {}, b'{"branch_name":"main"}'
        return 200, {}, b'{"name":"BetaApp"}'

    def test_project_and_manager_read_routes(self) -> None:
        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=self.transport,
        )
        self.assertEqual(broker.execute("betaapp", "gitea.repo.read")["name"], "BetaApp")
        self.assertEqual(
            broker.execute("betaapp", "gitea.protection.read")["branch_name"], "main"
        )

    def test_commit_status_read_is_exact_sha_bound(self) -> None:
        calls = []

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            calls.append(url)
            return 200, {}, b'{"state":"success","statuses":[]}'

        broker = HostAccessBroker(
            self.contract, credentials=StaticCredentials(), transport=transport,
        )
        sha = "a" * 40
        value = broker.execute(
            "aisoft-platform", "gitea.commit.status.read", sha=sha
        )
        self.assertEqual(value["state"], "success")
        self.assertEqual(calls, [
            "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/commits/"
            + sha + "/status"
        ])
        for invalid in ("main", "a" * 39, "a" * 41, "g" * 40, "a" * 40 + "/status"):
            with self.subTest(invalid=invalid), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.commit.status.read", sha=invalid
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

    def _label_broker(self, remote: list[dict[str, object]], calls: list[tuple]):
        """Broker wired to an in-memory label repository."""

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            payload = json.loads(body) if body else None
            calls.append((method, url, payload))
            if method == "GET":
                page = int(url.rsplit("page=", 1)[1])
                start = (page - 1) * 50
                return 200, {}, json.dumps(remote[start:start + 50]).encode()
            if method == "POST":
                stored = dict(payload)
                stored["id"] = len(remote) + 1
                remote.append(stored)
                return 200, {}, json.dumps(stored).encode()
            if method == "PATCH":
                label_id = int(url.rsplit("/", 1)[1])
                for index, item in enumerate(remote):
                    if item["id"] == label_id:
                        remote[index] = dict(payload) | {"id": label_id}
                        return 200, {}, json.dumps(remote[index]).encode()
                raise AssertionError("PATCH targeted an unknown label id")
            raise AssertionError(f"unexpected method {method}")

        return HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
            label_manifest_path=str(LABELS),
        )

    def test_label_provision_is_idempotent_and_never_deletes(self) -> None:
        manifest = json.loads(LABELS.read_text())
        canonical = manifest["canonical"]
        remote: list[dict[str, object]] = []
        calls: list[tuple] = []
        broker = self._label_broker(remote, calls)

        first = broker.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(first["created"], len(canonical))
        self.assertEqual(first["updated"], 0)
        self.assertEqual(first["unchanged"], 0)
        self.assertEqual(first["retired_present"], [])
        self.assertEqual(len(remote), len(canonical))

        calls.clear()
        second = broker.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(
            (second["created"], second["updated"], second["unchanged"]),
            (0, 0, len(canonical)),
        )
        self.assertEqual({method for method, _url, _payload in calls}, {"GET"})

        # Gitea may echo a color back with a '#' prefix and different case, and
        # may pad the description. None of that is drift; treating it as drift
        # would rewrite every label on every run.
        remote[0]["color"] = "#" + str(remote[0]["color"]).upper()
        remote[0]["description"] = "  " + str(remote[0]["description"]) + "  "
        calls.clear()
        cosmetic = broker.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(cosmetic["updated"], 0)
        self.assertEqual({method for method, _url, _payload in calls}, {"GET"})

        # Real drift is repaired in place, addressed by id.
        remote[1]["color"] = "ffffff"
        remote[2]["description"] = "drifted"
        calls.clear()
        repaired = broker.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(repaired["updated"], 2)
        patched = [url for method, url, _payload in calls if method == "PATCH"]
        self.assertEqual(len(patched), 2)
        for url in patched:
            self.assertRegex(url, r"/labels/\d+$")
        self.assertEqual(remote[1]["color"], canonical[1]["color"])

        # And it converges: the run after a repair writes nothing.
        calls.clear()
        converged = broker.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(converged["updated"], 0)
        self.assertEqual({method for method, _url, _payload in calls}, {"GET"})

        # Retired values are reported, kept, and never deleted.
        retired_name = manifest["retired"][0]["name"]
        remote.append({
            "id": 9001,
            "name": retired_name,
            "color": "cccccc",
            "description": "legacy",
        })
        reported = broker.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(reported["retired_present"], [retired_name])
        self.assertIn(retired_name, [item["name"] for item in remote])

        self.assertNotIn(
            "DELETE", {method for method, _url, _payload in calls}
        )

    def test_extension_label_define_creates_once_and_preserves_existing_metadata(self) -> None:
        remote: list[dict[str, object]] = []
        calls: list[tuple] = []
        broker = self._label_broker(remote, calls)

        created = broker.execute(
            "aisoft-platform", "gitea.labels.extension.define",
            label="area/api", color="b60205", description="Project API area",
        )
        self.assertEqual(created["result"], "created")
        self.assertEqual(
            created["metadata"],
            {"name": "area/api", "color": "b60205",
             "description": "Project API area"},
        )
        self.assertEqual(
            [(url, payload) for method, url, payload in calls if method == "POST"],
            [("http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/labels",
              {"name": "area/api", "color": "b60205",
               "description": "Project API area"})],
        )
        self.assertEqual([method for method, _url, _payload in calls if method == "PATCH"], [])

        # AlphaApp-shaped fossil: caller-supplied metadata is deliberately
        # different. Define adopts the existing value and must preserve both
        # strings exactly, including the leading #, case and whitespace.
        remote[0]["color"] = "#AaBbCc"
        remote[0]["description"] = "  pre-platform fossil metadata  "
        calls.clear()
        existing = broker.execute(
            "aisoft-platform", "gitea.labels.extension.define",
            label="area/api", color="ffffff", description="must not replace fossil",
        )
        self.assertEqual(existing["result"], "existing-preserved")
        self.assertEqual(
            existing["metadata"],
            {"name": "area/api", "color": "#AaBbCc",
             "description": "  pre-platform fossil metadata  "},
        )
        self.assertEqual({method for method, _url, _payload in calls}, {"GET"})
        self.assertEqual(remote[0]["color"], "#AaBbCc")
        self.assertEqual(remote[0]["description"], "  pre-platform fossil metadata  ")

    def test_extension_label_define_arguments_are_exact_and_fail_before_mutation(self) -> None:
        calls: list[tuple] = []
        broker = self._label_broker([], calls)
        operation = self.contract.operation("gitea.labels.extension.define")
        self.assertEqual(operation.identity_route, "project-agent")
        self.assertTrue(operation.mutating)
        self.assertEqual(operation.arguments, ("label", "color", "description"))

        for kwargs in (
            {"label": "priority/high", "color": "b60205"},
            {"label": "priority/high", "description": "missing color"},
            {"color": "b60205", "description": "missing label"},
            {"label": "priority/high", "color": "b60205",
             "description": "extra", "number": 229},
        ):
            with self.subTest(kwargs=sorted(kwargs)), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.labels.extension.define", **kwargs
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

        for rejected in (
            "team/x", "type/feature", "complexity/small",
            "triage/ready-for-agent", "completed", "complexity/standard", "priority/",
        ):
            with self.subTest(label=rejected), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.labels.extension.define",
                    label=rejected, color="b60205", description="rejected",
                )
            self.assertEqual(caught.exception.code, "REQUEST_DENIED")
        with self.assertRaises(BrokerError) as invalid_color:
            broker.execute(
                "aisoft-platform", "gitea.labels.extension.define",
                label="priority/high", color="nothex", description="rejected",
            )
        self.assertEqual(invalid_color.exception.code, "ARGUMENT_INVALID")
        self.assertEqual(calls, [])

    def test_label_read_paginates_and_validates_entries(self) -> None:
        remote = [
            {"id": i, "name": f"label-{i}", "color": "aabbcc", "description": "d"}
            for i in range(1, 76)
        ]
        calls: list[tuple] = []
        broker = self._label_broker(remote, calls)
        value = broker.execute("aisoft-platform", "gitea.labels.read")
        self.assertEqual(len(value), 75)
        self.assertEqual(len([c for c in calls if c[0] == "GET"]), 2)

        remote[0] = {"id": 1, "name": "bad", "color": 7, "description": "d"}
        with self.assertRaises(BrokerError) as caught:
            broker.execute("aisoft-platform", "gitea.labels.read")
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_label_surface_has_no_delete_and_requires_a_configured_manifest(self) -> None:
        broker = HostAccessBroker(self.contract, credentials=StaticCredentials())
        for denied in (
            "gitea.labels.delete",
            "gitea.label.delete",
            "gitea.labels.remove",
        ):
            with self.subTest(denied=denied), self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", denied)
            self.assertEqual(caught.exception.code, "REQUEST_DENIED")

        self.assertNotIn(
            "gitea.labels.delete",
            {operation.name for operation in self.contract.operations},
        )

        # An install that never shipped the manifest must fail closed rather
        # than provision an empty or guessed label set.
        unconfigured = self._label_broker([], [])
        unconfigured.label_manifest_path = None
        with self.assertRaises(BrokerError) as caught:
            unconfigured.execute("aisoft-platform", "gitea.labels.provision")
        self.assertEqual(caught.exception.code, "REQUEST_DENIED")

    def test_extension_label_validation_is_prefix_scoped_and_fail_closed(self) -> None:
        calls: list[tuple] = []
        broker = self._label_broker([], calls)

        self.assertEqual(broker._extension_label_prefix("area/api"), "area/")
        self.assertEqual(broker._extension_label_prefix("priority/high"), "priority/")
        prefix, payload = broker._extension_label_definition(
            "priority/high", "A1b2C3", "Project-owned priority"
        )
        self.assertEqual(prefix, "priority/")
        self.assertEqual(
            payload,
            {
                "name": "priority/high",
                "color": "A1b2C3",
                "description": "Project-owned priority",
            },
        )

        for rejected in (
            "team/x",
            "type/feature",
            "complexity/small",
            "triage/ready-for-agent",
            "completed",
            "complexity/standard",
            "priority/",
        ):
            with self.subTest(rejected=rejected), self.assertRaises(BrokerError) as caught:
                broker._extension_label_prefix(rejected)
            self.assertEqual(caught.exception.code, "REQUEST_DENIED")

        for invalid_color in ("xyzxyz", "abc", "#aabbcc", "aabbcg"):
            with self.subTest(color=invalid_color), self.assertRaises(BrokerError) as caught:
                broker._extension_label_definition(
                    "priority/high", invalid_color, "Project-owned priority"
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")
        self.assertEqual(calls, [])

    def test_extension_label_validation_rejects_ambiguous_prefix_manifest(self) -> None:
        raw = json.loads(LABELS.read_text())
        raw["project_extensions"]["allowed_prefixes"].append(
            {"prefix": "area/api/", "description": "ambiguous nested dimension"}
        )
        with tempfile.TemporaryDirectory() as temporary:
            manifest = Path(temporary) / "labels.json"
            manifest.write_text(json.dumps(raw))
            calls: list[tuple] = []
            broker = self._label_broker([], calls)
            broker.label_manifest_path = str(manifest)

            with self.assertRaises(BrokerError) as caught:
                broker._extension_label_prefix("area/api/backend")
            self.assertEqual(caught.exception.code, "REQUEST_DENIED")
            self.assertIn("overlap", str(caught.exception))
            self.assertEqual(calls, [])

    def _issue_comment_broker(self, comments: list[dict[str, object]], calls: list[tuple]):
        """Broker wired to an in-memory comment collection with real paging."""

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            payload = json.loads(body) if body else None
            calls.append((method, url, payload))
            if method == "GET" and "/comments?" in url:
                page = int(url.rsplit("page=", 1)[1])
                start = (page - 1) * 50
                return 200, {}, json.dumps(comments[start:start + 50]).encode()
            raise AssertionError(f"unexpected {method} {url}")

        return HostAccessBroker(
            self.contract, credentials=StaticCredentials(), transport=transport
        )

    @staticmethod
    def _gitea_comment(index: int) -> dict[str, object]:
        """A comment shaped like Gitea's, noise included.

        The noise is the point: the projection must drop it, so the governed
        read surface does not change shape when Gitea's does.
        """
        return {
            "id": 900 + index,
            "body": f"comment body {index}",
            "created_at": "2026-08-22T09:44:42+08:00",
            "updated_at": "2026-08-22T09:44:42+08:00",
            "html_url": "http://gitea-ci.orb.local:3000/x#issuecomment-1",
            "issue_url": "http://gitea-ci.orb.local:3000/y",
            "assets": [],
            "user": {
                "login": "betaapp-agent",
                "id": 13,
                "email": "betaapp-agent@aisoft.local",
                "avatar_url": "http://gitea-ci.orb.local:3000/avatars/873a5ad1",
                "is_admin": False,
            },
        }

    def test_issue_comments_read_projects_and_is_number_bound(self) -> None:
        calls: list[tuple] = []
        broker = self._issue_comment_broker([self._gitea_comment(1)], calls)

        value = broker.execute("aisoft-platform", "gitea.issue.comments.read", number=6)

        self.assertEqual(
            value,
            [{
                "id": 901,
                "author": "betaapp-agent",
                "created_at": "2026-08-22T09:44:42+08:00",
                "body": "comment body 1",
            }],
        )
        self.assertEqual(
            [url for method, url, _ in calls if method == "GET"],
            ["http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform"
             "/issues/6/comments?limit=50&page=1"],
        )
        # A read must not mutate: no request leaves the GET verb.
        self.assertEqual({method for method, _, _ in calls}, {"GET"})

    def test_issue_comments_read_pages_past_the_first_fifty(self) -> None:
        """A silent first-page-only read makes a partial discussion look whole."""
        calls: list[tuple] = []
        broker = self._issue_comment_broker(
            [self._gitea_comment(index) for index in range(1, 73)], calls
        )

        value = broker.execute("aisoft-platform", "gitea.issue.comments.read", number=6)

        self.assertEqual(len(value), 72)
        self.assertEqual([item["id"] for item in value], list(range(901, 973)))
        self.assertEqual(
            [url.rsplit("page=", 1)[1] for method, url, _ in calls if method == "GET"],
            ["1", "2"],
        )

    def test_issue_comments_read_rejects_a_malformed_entry(self) -> None:
        broken = self._gitea_comment(1)
        del broken["body"]
        broker = self._issue_comment_broker([broken], [])

        with self.assertRaises(BrokerError) as caught:
            broker.execute("aisoft-platform", "gitea.issue.comments.read", number=6)
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_issue_comments_read_takes_only_a_positive_number(self) -> None:
        calls: list[tuple] = []
        broker = self._issue_comment_broker([self._gitea_comment(1)], calls)

        # Absent and present-but-invalid are different failures, and the broker
        # already separates them everywhere else: a missing typed argument is
        # ARGUMENT_MISMATCH, a supplied nonsense value is ARGUMENT_INVALID.
        with self.assertRaises(BrokerError) as missing:
            broker.execute("aisoft-platform", "gitea.issue.comments.read")
        self.assertEqual(missing.exception.code, "ARGUMENT_MISMATCH")

        for rejected in (0, -1):
            with self.subTest(number=rejected), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.comments.read", number=rejected
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

        # comment belongs to the write half of the pair, not to this one.
        with self.assertRaises(BrokerError) as extra:
            broker.execute(
                "aisoft-platform", "gitea.issue.comments.read", number=6, comment="x"
            )
        self.assertEqual(extra.exception.code, "ARGUMENT_MISMATCH")

        # Nothing above reached the network.
        self.assertEqual(calls, [])

    def test_comment_surface_has_no_typed_update_or_delete(self) -> None:
        """Rewriting or erasing someone else's comment stays a human action."""
        names = {operation.name for operation in self.contract.operations}
        self.assertIn("gitea.issue.comments.read", names)
        for absent in (
            "gitea.issue.comment.update",
            "gitea.issue.comment.delete",
            "gitea.issue.comments.delete",
        ):
            self.assertNotIn(absent, names)

    # --- Issue enumeration and open/closed state (#222) ----------------------

    @staticmethod
    def _gitea_issue(
        number: int, *, state: str = "open", pull: bool = False
    ) -> dict[str, object]:
        """An Issue shaped like Gitea's, noise included.

        The noise is the point, exactly as it is for _gitea_comment: a raw Issue
        carries a user object, a repository object, assignees, assets and a
        milestone, and the projection must drop all of it so a governed read does
        not change shape when Gitea's response does. body is in here for the same
        reason and must not come back out.
        """
        return {
            "number": number,
            "title": f"issue {number}",
            "state": state,
            "body": "a body with\nnewlines and a backslash \\ in it",
            "created_at": "2026-08-29T11:38:05+08:00",
            "updated_at": "2026-09-05T16:57:29+08:00",
            "closed_at": None,
            "labels": [
                {
                    "id": 24,
                    "name": "needs-analysis",
                    "color": "fbca04",
                    "description": "waiting for analysis",
                    "url": "http://gitea-ci.orb.local:3000/api/v1/repos/x/labels/24",
                }
            ],
            "assets": [],
            "assignees": None,
            "milestone": None,
            "pull_request": {"merged": False} if pull else None,
            "repository": {"id": 5, "name": "aisoft-platform", "owner": "admin"},
            "user": {"login": "aisoft-platform-agent", "id": 4, "is_admin": False},
        }

    def _issue_list_broker(self, issues: list[dict[str, object]], calls: list[tuple]):
        """Broker wired to an in-memory Issue collection with real paging."""

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            payload = json.loads(body) if body else None
            calls.append((method, url, payload))
            if method == "GET" and "/issues?" in url:
                page = int(url.rsplit("page=", 1)[1])
                start = (page - 1) * 50
                return 200, {}, json.dumps(issues[start:start + 50]).encode()
            raise AssertionError(f"unexpected {method} {url}")

        return HostAccessBroker(
            self.contract, credentials=StaticCredentials(), transport=transport
        )

    def test_issue_list_projects_and_excludes_pull_requests(self) -> None:
        calls: list[tuple] = []
        broker = self._issue_list_broker(
            [self._gitea_issue(222), self._gitea_issue(259, pull=True)], calls
        )

        value = broker.execute("aisoft-platform", "gitea.issue.list", state="open")

        self.assertEqual(
            value,
            {
                "state": "open",
                "count": 1,
                "pull_requests_excluded": 1,
                "issues": [{
                    "number": 222,
                    "title": "issue 222",
                    "state": "open",
                    "labels": ["needs-analysis"],
                    "created_at": "2026-08-29T11:38:05+08:00",
                    "updated_at": "2026-09-05T16:57:29+08:00",
                }],
            },
        )
        # The excluded pull request is counted, not silently dropped: a caller
        # that sees issues=[] and pull_requests_excluded=0 knows the repository
        # is empty, while one that sees a non-zero count knows the server-side
        # type=issues filter did not do the job.
        self.assertEqual(
            [url for method, url, _ in calls if method == "GET"],
            ["http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform"
             "/issues?state=open&type=issues&limit=50&page=1"],
        )
        # A read must not mutate: no request leaves the GET verb.
        self.assertEqual({method for method, _, _ in calls}, {"GET"})

    def test_issue_list_omits_the_body(self) -> None:
        """body is what makes an enumeration cost orders of magnitude more."""
        broker = self._issue_list_broker([self._gitea_issue(222)], [])

        value = broker.execute("aisoft-platform", "gitea.issue.list", state="all")

        self.assertNotIn("body", value["issues"][0])

    def test_issue_list_pages_past_the_first_fifty(self) -> None:
        """A first-page-only read answers every duplicate check with "no"."""
        calls: list[tuple] = []
        broker = self._issue_list_broker(
            [self._gitea_issue(number) for number in range(1, 138)], calls
        )

        value = broker.execute("aisoft-platform", "gitea.issue.list", state="all")

        self.assertEqual(value["count"], 137)
        self.assertEqual(
            [item["number"] for item in value["issues"]], list(range(1, 138))
        )
        self.assertEqual(
            [url.rsplit("page=", 1)[1] for method, url, _ in calls if method == "GET"],
            ["1", "2", "3"],
        )

    def test_issue_list_rejects_a_malformed_entry(self) -> None:
        broken = self._gitea_issue(222)
        del broken["title"]
        broker = self._issue_list_broker([broken], [])

        with self.assertRaises(BrokerError) as caught:
            broker.execute("aisoft-platform", "gitea.issue.list", state="open")
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_issue_list_takes_only_a_state(self) -> None:
        calls: list[tuple] = []
        broker = self._issue_list_broker([self._gitea_issue(222)], calls)

        with self.assertRaises(BrokerError) as missing:
            broker.execute("aisoft-platform", "gitea.issue.list")
        self.assertEqual(missing.exception.code, "ARGUMENT_MISMATCH")

        # arguments is an exact set, not a minimum: supplying one the operation
        # does not declare fails the same way omitting one does (#222).
        with self.assertRaises(BrokerError) as extra:
            broker.execute(
                "aisoft-platform", "gitea.issue.list", state="open", number=222
            )
        self.assertEqual(extra.exception.code, "ARGUMENT_MISMATCH")

        with self.assertRaises(BrokerError) as invalid:
            broker.execute("aisoft-platform", "gitea.issue.list", state="merged")
        self.assertEqual(invalid.exception.code, "ARGUMENT_INVALID")

        # Nothing above reached the network.
        self.assertEqual(calls, [])

    def _issue_state_broker(self, issue: dict[str, object], calls: list[tuple]):
        """Broker wired to one in-memory Issue that a PATCH really moves."""
        current = dict(issue)

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            payload = json.loads(body) if body else None
            calls.append((method, url, payload))
            if method == "PATCH":
                current["state"] = payload["state"]
            return 200, {}, json.dumps(current).encode()

        return HostAccessBroker(
            self.contract, credentials=StaticCredentials(), transport=transport
        )

    def test_issue_state_set_closes_and_reports_the_change(self) -> None:
        calls: list[tuple] = []
        broker = self._issue_state_broker(self._gitea_issue(260), calls)

        value = broker.execute(
            "aisoft-platform", "gitea.issue.state.set", number=260, state="closed"
        )

        self.assertEqual(value["state"], "closed")
        self.assertTrue(value["changed"])
        self.assertEqual(value["number"], 260)
        self.assertNotIn("body", value)
        url = ("http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform"
               "/issues/260")
        self.assertEqual(calls, [("GET", url, None), ("PATCH", url, {"state": "closed"})])

    def test_issue_state_set_reopens_a_closed_issue(self) -> None:
        """Reopening is as much the point as closing.

        apply-classification-labels.sh refuses to project onto a closed Issue
        (#167), so one mistaken close used to leave an implementation session
        with no typed way back.
        """
        calls: list[tuple] = []
        broker = self._issue_state_broker(
            self._gitea_issue(188, state="closed"), calls
        )

        value = broker.execute(
            "aisoft-platform", "gitea.issue.state.set", number=188, state="open"
        )

        self.assertEqual(value["state"], "open")
        self.assertTrue(value["changed"])
        self.assertEqual([method for method, _, _ in calls], ["GET", "PATCH"])

    def test_issue_state_set_writes_nothing_when_already_in_that_state(self) -> None:
        """A retry after a transport error must not become a second mutation."""
        calls: list[tuple] = []
        broker = self._issue_state_broker(
            self._gitea_issue(260, state="closed"), calls
        )

        value = broker.execute(
            "aisoft-platform", "gitea.issue.state.set", number=260, state="closed"
        )

        self.assertEqual(value["state"], "closed")
        self.assertFalse(value["changed"])
        self.assertEqual([method for method, _, _ in calls], ["GET"])

    def test_issue_state_set_takes_only_a_number_and_an_open_or_closed_state(self) -> None:
        calls: list[tuple] = []
        broker = self._issue_state_broker(self._gitea_issue(260), calls)

        # all exists on --state because gitea.pulls.read needs it. It is not a
        # state one Issue can be in, and it is refused before any request.
        with self.assertRaises(BrokerError) as invalid:
            broker.execute(
                "aisoft-platform", "gitea.issue.state.set", number=260, state="all"
            )
        self.assertEqual(invalid.exception.code, "ARGUMENT_INVALID")

        with self.assertRaises(BrokerError) as missing:
            broker.execute("aisoft-platform", "gitea.issue.state.set", number=260)
        self.assertEqual(missing.exception.code, "ARGUMENT_MISMATCH")

        with self.assertRaises(BrokerError) as extra:
            broker.execute(
                "aisoft-platform", "gitea.issue.state.set",
                number=260, state="closed", title="renamed",
            )
        self.assertEqual(extra.exception.code, "ARGUMENT_MISMATCH")

        for rejected in (0, -1):
            with self.subTest(number=rejected), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.state.set",
                    number=rejected, state="closed",
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

        # Nothing above reached the network.
        self.assertEqual(calls, [])

    def test_issue_state_is_a_separate_operation_from_update(self) -> None:
        """Fixing a title must not carry the power to close.

        gitea.issue.update keeps its exact three arguments, so the two writes
        cannot be performed by one call and cannot be confused for each other.
        """
        update = self.contract.operation("gitea.issue.update")
        self.assertEqual(update.arguments, ("number", "title", "body"))
        state_set = self.contract.operation("gitea.issue.state.set")
        self.assertEqual(state_set.arguments, ("number", "state"))
        self.assertTrue(state_set.mutating)
        self.assertEqual(state_set.identity_route, "project-agent")

        names = {operation.name for operation in self.contract.operations}
        self.assertIn("gitea.issue.list", names)
        # Deleting an Issue is not the same act as closing one, and no typed
        # operation makes it automatable.
        for absent in ("gitea.issue.delete", "gitea.issues.delete"):
            self.assertNotIn(absent, names)

    # --- Actions run and job log reads (#143) --------------------------------

    ACTIONS_SHA = "b" * 40

    def _actions_broker(
        self,
        runs: list[dict[str, object]],
        jobs: dict[int, list[dict[str, object]]],
        calls: list[tuple],
        log: bytes | None = None,
    ):
        """Broker wired to an in-memory Actions run/job/log collection."""

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            calls.append((method, url, headers.get("Accept")))
            if "/actions/runs?" in url:
                page = int(url.rsplit("page=", 1)[1])
                start = (page - 1) * 50
                window = runs[start:start + 50]
                return 200, {}, json.dumps(
                    {"total_count": len(runs), "workflow_runs": window}
                ).encode()
            if "/actions/runs/" in url and "/jobs?" in url:
                run_id = int(url.split("/actions/runs/", 1)[1].split("/", 1)[0])
                page = int(url.rsplit("page=", 1)[1])
                start = (page - 1) * 50
                window = jobs.get(run_id, [])[start:start + 50]
                return 200, {}, json.dumps(
                    {"total_count": len(jobs.get(run_id, [])), "jobs": window}
                ).encode()
            if "/actions/jobs/" in url and url.endswith("/logs"):
                if log is None:
                    return 404, {}, b"not found"
                return 200, {}, log
            raise AssertionError(f"unexpected {method} {url}")

        return HostAccessBroker(
            self.contract, credentials=StaticCredentials(), transport=transport
        )

    @staticmethod
    def _gitea_run() -> dict[str, object]:
        """A run shaped like Gitea's, embedded objects included.

        The embedded repository and user objects are the point: the projection
        must drop them, so a governed read surface does not change shape — or
        start disclosing identities — when Gitea's does.
        """
        return {
            "id": 493,
            "path": ".gitea/workflows/ci.yml",
            "display_title": "feat: something",
            "event": "pull_request",
            "head_branch": "change/16-build-hygiene-gates",
            "head_sha": "b" * 40,
            "run_number": 12,
            "status": "completed",
            "conclusion": "success",
            "started_at": "2026-08-22T09:44:42+08:00",
            "completed_at": "2026-08-22T09:44:59+08:00",
            "html_url": "http://gitea-ci.orb.local:3000/admin/BetaApp/actions/runs/493",
            "repository": {"id": 9, "full_name": "admin/BetaApp"},
            "actor": {"login": "betaapp-agent", "email": "x@aisoft.local", "is_admin": False},
            "trigger_actor": {"login": "betaapp-agent", "is_admin": False},
        }

    @staticmethod
    def _gitea_job() -> dict[str, object]:
        return {
            "id": 493,
            "name": "test",
            "status": "completed",
            "conclusion": "success",
            "started_at": "2026-08-22T09:44:42+08:00",
            "completed_at": "2026-08-22T09:44:59+08:00",
            "runner_name": "gitea-ci-host",
            "run_id": 493,
            "head_sha": "b" * 40,
            "labels": ["host"],
            "steps": [
                {
                    "number": 1,
                    "name": "Set up job",
                    "status": "completed",
                    "conclusion": "success",
                    "started_at": "2026-08-22T09:44:42+08:00",
                    "completed_at": "2026-08-22T09:44:43+08:00",
                },
                {
                    "number": 2,
                    "name": "npm ci",
                    "status": "completed",
                    "conclusion": "success",
                    "started_at": "2026-08-22T09:44:43+08:00",
                    "completed_at": "2026-08-22T09:44:52+08:00",
                },
                {
                    "number": 3,
                    "name": "run tests",
                    "status": "completed",
                    "conclusion": "skipped",
                    "started_at": None,
                    "completed_at": None,
                },
            ],
        }

    def test_actions_run_read_projects_step_level_conclusions(self) -> None:
        """The question #143 exists for: which steps ran, and for how long."""
        calls: list[tuple] = []
        broker = self._actions_broker(
            [self._gitea_run()], {493: [self._gitea_job()]}, calls
        )

        value = broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )

        self.assertEqual(value["total_count"], 1)
        run = value["runs"][0]
        self.assertEqual(run["duration_seconds"], 17)
        # The embedded repository and user objects must not survive projection.
        self.assertNotIn("repository", run)
        self.assertNotIn("actor", run)
        steps = run["jobs"][0]["steps"]
        self.assertEqual(
            [(step["name"], step["conclusion"], step["duration_seconds"]) for step in steps],
            [
                ("Set up job", "success", 1),
                ("npm ci", "success", 9),
                # An unfinished or skipped step reports None, not 0: "took no
                # measurable time" and "never ran" are different answers, and
                # conflating them reproduces the unverifiable number #143 names.
                ("run tests", "skipped", None),
            ],
        )
        self.assertEqual({method for method, _, _ in calls}, {"GET"})

    def test_actions_run_read_reports_no_duration_for_a_run_that_never_started(
        self,
    ) -> None:
        """#225: a run cancelled while queued carries the zero clock, not a time.

        Gitea renders an unset time in the server's offset, so started_at
        arrives as "1970-01-01T08:00:00+08:00" — well-formed, and not a claim
        about 1970. Subtracting it from a real completed_at is what returned
        1788522654 for admin/BetaApp run 1016: the unix epoch of the end,
        dressed as a duration.

        The timestamp itself must go to None as well. Nulling only the derived
        number leaves the epoch reported as started_at, where any reader can
        subtract it again and arrive at the same absurdity.
        """
        never_started = self._gitea_run()
        never_started["status"] = "completed"
        never_started["conclusion"] = "cancelled"
        never_started["started_at"] = "1970-01-01T08:00:00+08:00"
        never_started["completed_at"] = "2026-09-04T19:50:54+08:00"
        broker = self._actions_broker([never_started], {493: []}, [])

        run = broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )["runs"][0]

        self.assertIsNone(run["started_at"])
        self.assertIsNone(run["duration_seconds"])
        # The end of the run is a real observation and must survive: "cancelled
        # at 19:50, never started" is the answer; dropping both ends would
        # replace one unusable value with no value at all.
        self.assertEqual(run["completed_at"], "2026-09-04T19:50:54+08:00")
        self.assertEqual(run["conclusion"], "cancelled")

    def test_actions_run_read_reports_no_duration_for_a_running_run(self) -> None:
        """The still-running case, pinned rather than left to luck.

        This one already returned None before #225, but only because the zero
        completed_at sorts before a real started_at and trips the ordering
        guard. That is an accident of which end the zero landed on, and an
        accident is not a contract.
        """
        running = self._gitea_run()
        running["status"] = "in_progress"
        running["conclusion"] = None
        running["started_at"] = "2026-09-04T19:50:54+08:00"
        running["completed_at"] = "1970-01-01T08:00:00+08:00"
        job = self._gitea_job()
        job["status"] = "in_progress"
        job["conclusion"] = None
        job["completed_at"] = "1970-01-01T08:00:00+08:00"
        broker = self._actions_broker([running], {493: [job]}, [])

        run = broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )["runs"][0]

        self.assertIsNone(run["completed_at"])
        self.assertIsNone(run["duration_seconds"])
        self.assertEqual(run["started_at"], "2026-09-04T19:50:54+08:00")
        # Jobs and steps are projected through the same filter, so an unfinished
        # job cannot report a duration its run does not.
        self.assertIsNone(run["jobs"][0]["completed_at"])
        self.assertIsNone(run["jobs"][0]["duration_seconds"])

    def test_actions_run_read_rejects_the_other_zero_clock_gitea_emits(self) -> None:
        """Year one is the same non-fact as 1970, and reaches us the same way."""
        never_started = self._gitea_run()
        never_started["started_at"] = "0001-01-01T00:00:00Z"
        broker = self._actions_broker([never_started], {493: []}, [])

        run = broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )["runs"][0]

        self.assertIsNone(run["started_at"])
        self.assertIsNone(run["duration_seconds"])

    def test_actions_run_read_is_project_scoped_and_sha_keyed(self) -> None:
        calls: list[tuple] = []
        broker = self._actions_broker([self._gitea_run()], {493: []}, calls)

        broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )

        first = [url for _, url, _ in calls][0]
        self.assertTrue(
            first.startswith(
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform"
                "/actions/runs?head_sha=" + self.ACTIONS_SHA
            ),
            first,
        )

    def test_actions_run_read_separates_no_runs_from_a_failed_read(self) -> None:
        """The reading trap #143 names, closed from both sides."""
        calls: list[tuple] = []
        broker = self._actions_broker([], {}, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )
        # A well-formed SHA with nothing to show is an empty list, and it is
        # shaped nothing like the BrokerError a failed read raises.
        self.assertEqual(value, {"sha": self.ACTIONS_SHA, "total_count": 0, "runs": []})

    def test_actions_run_read_rejects_an_abbreviated_sha_before_any_request(self) -> None:
        """gitea.commit.status.read answers an abbreviated SHA with a fake success."""
        calls: list[tuple] = []
        broker = self._actions_broker([self._gitea_run()], {493: []}, calls)

        for rejected in ("b" * 7, "B" * 40, "", "b" * 41):
            with self.subTest(sha=rejected), self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", "gitea.actions.run.read", sha=rejected)
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

        with self.assertRaises(BrokerError) as missing:
            broker.execute("aisoft-platform", "gitea.actions.run.read")
        self.assertEqual(missing.exception.code, "ARGUMENT_MISMATCH")

        self.assertEqual(calls, [])

    def test_actions_run_read_pages_past_the_first_fifty(self) -> None:
        calls: list[tuple] = []
        runs = []
        for index in range(72):
            run = self._gitea_run()
            run["id"] = 1000 + index
            runs.append(run)
        broker = self._actions_broker(runs, {}, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
        )

        self.assertEqual(value["total_count"], 72)
        run_pages = [
            url.rsplit("page=", 1)[1] for _, url, _ in calls if "/actions/runs?" in url
        ]
        self.assertEqual(run_pages, ["1", "2"])

    def test_actions_run_read_rejects_a_malformed_entry(self) -> None:
        broken = self._gitea_run()
        broken["id"] = "493"
        broker = self._actions_broker([broken], {}, [])

        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.actions.run.read", sha=self.ACTIONS_SHA
            )
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_actions_job_logs_read_redacts_credentials(self) -> None:
        """The negative verification #143 requires: a planted credential is masked."""
        log = (
            "Authorization: token planted-header-credential\n"
            "git clone https://ci:planted-url-password@gitea.example/x.git\n"
            "NPM_TOKEN=planted-assignment-credential\n"
            "ghp_plantedgithubtoken0123456789\n"
            "-----BEGIN RSA PRIVATE KEY-----\nplantedkeymaterial\n"
            "-----END RSA PRIVATE KEY-----\n"
            "using credential token-agent to authenticate\n"
            "checked out 0123456789abcdef0123456789abcdef01234567\n"
        ).encode()
        broker = self._actions_broker([], {}, [], log=log)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.job.logs.read", job=493
        )

        for planted in (
            "planted-header-credential",
            "planted-url-password",
            "planted-assignment-credential",
            "plantedgithubtoken0123456789",
            "plantedkeymaterial",
            # The credential this very request authenticated with — the exact
            # match rule, which needs no pattern to recognise a leak.
            "token-agent",
        ):
            with self.subTest(planted=planted):
                self.assertNotIn(planted, value["log"])
        self.assertGreaterEqual(value["redactions"], 6)
        # A commit SHA is bare 40-hex and must survive: masking it would trade a
        # certain loss of the most useful field in a CI log for nothing.
        self.assertIn("0123456789abcdef0123456789abcdef01234567", value["log"])

    def test_actions_job_logs_read_marks_truncation_instead_of_hiding_it(self) -> None:
        tail = "the failing assertion is printed last\n"
        log = (("x" * 79 + "\n") * 2000 + tail).encode()
        broker = self._actions_broker([], {}, [], log=log)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.job.logs.read", job=493
        )

        self.assertTrue(value["truncated"])
        self.assertEqual(value["original_bytes"], len(log))
        self.assertLessEqual(value["returned_bytes"], len(log))
        self.assertIn("truncated", value["log"])
        # Tail-biased: a failing step prints its error last, so a head-biased
        # cut would reliably discard the only part worth reading.
        self.assertIn(tail.strip(), value["log"])

    def test_actions_job_logs_read_keeps_both_ends_of_a_long_log(self) -> None:
        """#225: the head is evidence too, and it used to be unreachable.

        The first step of a long job says which tree was checked out. Under the
        tail-only rule that line was discarded with no way to ask for it, which
        is how BetaApp run 835 could be shown to have passed its checkout step
        without anyone being able to say what it checked out.
        """
        head = "checked out 0123456789abcdef0123456789abcdef01234567\n"
        tail = "the failing assertion is printed last\n"
        log = (head + ("x" * 79 + "\n") * 4000 + tail).encode()
        broker = self._actions_broker([], {}, [], log=log)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.job.logs.read", job=493
        )

        self.assertTrue(value["truncated"])
        self.assertIn(head.strip(), value["log"])
        self.assertIn(tail.strip(), value["log"])
        # The elision reports both ends, and its counts add back up to the
        # original — an omitted count that cannot be checked against
        # original_bytes is not evidence of anything.
        marker = next(
            line for line in value["log"].splitlines() if line.startswith("[truncated:")
        )
        omitted, kept_head, kept_tail = (
            int(number) for number in re.findall(r"\d+", marker)
        )
        self.assertEqual(omitted + kept_head + kept_tail, value["original_bytes"])
        self.assertGreater(omitted, 0)

    def test_actions_job_logs_read_stays_inside_the_window_it_declares(self) -> None:
        """The marker counts against the window rather than riding on top of it.

        The old rule cut 65536 bytes and then prefixed a marker, so a truncated
        read returned 65577 — over the one ceiling #143 set for how much text
        may enter an agent's context.
        """
        log = ("y" * 79 + "\n").encode() * 6000
        broker = self._actions_broker([], {}, [], log=log)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.job.logs.read", job=493
        )

        self.assertLessEqual(value["returned_bytes"], 65536)
        self.assertEqual(value["returned_bytes"], len(value["log"].encode("utf-8")))

    def test_actions_job_logs_read_never_repeats_a_line_across_the_elision(self) -> None:
        """A log barely over the window must not have its two ends overlap.

        The narrowest case there is: one byte past the ceiling. If the head and
        tail budgets could sum past the log, the middle would be reported twice
        and the omitted count would go negative.
        """
        line = "z" * 63 + "\n"
        log = (line * 1024 + "tail-marker\n").encode()
        self.assertGreater(len(log), 65536)
        broker = self._actions_broker([], {}, [], log=log)

        value = broker.execute(
            "aisoft-platform", "gitea.actions.job.logs.read", job=493
        )

        marker = next(
            line for line in value["log"].splitlines() if line.startswith("[truncated:")
        )
        omitted = int(re.findall(r"\d+", marker)[0])
        self.assertGreater(omitted, 0)
        self.assertLess(value["returned_bytes"], value["original_bytes"])

    def test_actions_job_logs_read_leaves_a_short_log_untouched(self) -> None:
        broker = self._actions_broker([], {}, [], log=b"all good\n")

        value = broker.execute(
            "aisoft-platform", "gitea.actions.job.logs.read", job=493
        )

        self.assertFalse(value["truncated"])
        self.assertEqual(value["redactions"], 0)
        self.assertEqual(value["log"], "all good\n")
        self.assertEqual(value["original_bytes"], value["returned_bytes"])

    def test_actions_job_logs_read_takes_only_a_positive_job(self) -> None:
        calls: list[tuple] = []
        broker = self._actions_broker([], {}, calls, log=b"")

        with self.assertRaises(BrokerError) as missing:
            broker.execute("aisoft-platform", "gitea.actions.job.logs.read")
        self.assertEqual(missing.exception.code, "ARGUMENT_MISMATCH")

        for rejected in (0, -1):
            with self.subTest(job=rejected), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.actions.job.logs.read", job=rejected
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

        # sha belongs to the other half of the pair, not to this one.
        with self.assertRaises(BrokerError) as extra:
            broker.execute(
                "aisoft-platform",
                "gitea.actions.job.logs.read",
                job=493,
                sha=self.ACTIONS_SHA,
            )
        self.assertEqual(extra.exception.code, "ARGUMENT_MISMATCH")

        self.assertEqual(calls, [])

    def test_actions_job_logs_read_surfaces_an_unknown_job_as_a_failure(self) -> None:
        """A job id from another repository 404s against this project's URL."""
        broker = self._actions_broker([], {}, [], log=None)

        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.actions.job.logs.read", job=999999
            )
        self.assertEqual(caught.exception.code, "HTTP_404")

    def test_actions_surface_has_no_typed_write(self) -> None:
        """Triggering or re-running CI stays a human action."""
        names = {operation.name for operation in self.contract.operations}
        self.assertIn("gitea.actions.run.read", names)
        self.assertIn("gitea.actions.job.logs.read", names)
        for operation in self.contract.operations:
            if operation.name.startswith("gitea.actions."):
                self.assertFalse(operation.mutating, operation.name)
        for absent in (
            "gitea.actions.run.rerun",
            "gitea.actions.run.cancel",
            "gitea.actions.workflow.dispatch",
            "gitea.actions.workflow.enable",
            "gitea.actions.workflow.disable",
        ):
            self.assertNotIn(absent, names)

    def _issue_label_broker(
        self,
        repository_labels: list[dict[str, object]],
        issue_labels: list[dict[str, object]],
        calls: list[tuple],
    ):
        """Broker wired to an in-memory Issue attached to a label repository.

        Repository label definitions (#108) and Issue label attachments (#115)
        are two different endpoints on the same names, so the fake keeps them as
        two structures that only the PUT projection is allowed to connect.
        """

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            payload = json.loads(body) if body else None
            calls.append((method, url, payload))
            if method == "GET" and "/labels?" in url:
                page = int(url.rsplit("page=", 1)[1])
                start = (page - 1) * 50
                return 200, {}, json.dumps(repository_labels[start:start + 50]).encode()
            if method == "GET" and url.endswith("/labels"):
                return 200, {}, json.dumps(issue_labels).encode()
            if method == "PUT" and url.endswith("/labels"):
                by_id = {item["id"]: item for item in repository_labels}
                issue_labels[:] = [by_id[value] for value in payload["labels"]]
                return 200, {}, json.dumps(issue_labels).encode()
            raise AssertionError(f"unexpected {method} {url}")

        return HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
            label_manifest_path=str(LABELS),
        )

    @staticmethod
    def _provisioned_labels() -> list[dict[str, object]]:
        return [
            {"id": index, "name": entry["name"], "color": entry["color"],
             "description": entry["description"]}
            for index, entry in enumerate(
                json.loads(LABELS.read_text())["canonical"], start=1
            )
        ]

    def test_issue_extension_label_set_preserves_every_other_dimension(self) -> None:
        operation = self.contract.operation("gitea.issue.labels.extension.set")
        self.assertEqual(operation.identity_route, "project-agent")
        self.assertTrue(operation.mutating)
        self.assertEqual(operation.arguments, ("number", "label"))

        repository = self._provisioned_labels()
        repository.extend([
            {"id": 900, "name": "area/old", "color": "cccccc", "description": "old"},
            {"id": 901, "name": "area/new", "color": "dddddd", "description": "new"},
            {"id": 902, "name": "priority/high", "color": "eeeeee",
             "description": "priority"},
        ])
        by_name = {str(item["name"]): item for item in repository}
        attached = [
            by_name["type/platform"],
            by_name["complexity/complex"],
            by_name["pr-open"],
            by_name["triage/ready-for-agent"],
            by_name["area/old"],
            by_name["priority/high"],
        ]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.extension.set",
            number=229, label="area/new",
        )

        self.assertEqual(value["result"], "updated")
        self.assertEqual(set(value["before"]) - set(value["after"]), {"area/old"})
        self.assertEqual(set(value["after"]) - set(value["before"]), {"area/new"})
        self.assertEqual(
            sorted(str(item["name"]) for item in attached),
            ["area/new", "complexity/complex", "pr-open", "priority/high",
             "triage/ready-for-agent", "type/platform"],
        )
        self.assertEqual(len([method for method, _url, _payload in calls if method == "PUT"]), 1)

    def test_issue_extension_label_set_converges_duplicate_values_with_one_put(self) -> None:
        repository = self._provisioned_labels()
        repository.extend([
            {"id": 900, "name": "area/old", "color": "cccccc", "description": "old"},
            {"id": 901, "name": "area/new", "color": "dddddd", "description": "new"},
            {"id": 902, "name": "priority/high", "color": "eeeeee",
             "description": "priority"},
        ])
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["area/old"], by_name["area/new"], by_name["priority/high"]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.extension.set",
            number=229, label="area/new",
        )

        self.assertEqual(value["result"], "updated")
        self.assertEqual(
            sorted(str(item["name"]) for item in attached),
            ["area/new", "priority/high"],
        )
        puts = [payload for method, _url, payload in calls if method == "PUT"]
        self.assertEqual(len(puts), 1)
        self.assertEqual(puts[0]["labels"].count(901), 1)

    def test_issue_extension_label_set_is_noop_when_dimension_is_exact(self) -> None:
        repository = self._provisioned_labels()
        repository.extend([
            {"id": 901, "name": "area/new", "color": "dddddd", "description": "new"},
            {"id": 902, "name": "priority/high", "color": "eeeeee",
             "description": "priority"},
        ])
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["area/new"], by_name["priority/high"]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.extension.set",
            number=229, label="area/new",
        )

        self.assertEqual(value["result"], "no-op")
        self.assertEqual(value["before"], value["after"])
        self.assertEqual([method for method, _url, _payload in calls if method == "PUT"], [])

    def test_issue_extension_label_set_requires_typed_definition(self) -> None:
        repository = self._provisioned_labels()
        repository.append(
            {"id": 900, "name": "area/old", "color": "cccccc", "description": "old"}
        )
        attached = [repository[-1]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.issue.labels.extension.set",
                number=229, label="area/new",
            )
        self.assertEqual(caught.exception.code, "TARGET_MISMATCH")
        self.assertIn("gitea.labels.extension.define", str(caught.exception))
        self.assertNotIn("gitea.labels.provision", str(caught.exception))
        self.assertEqual([method for method, _url, _payload in calls if method == "PUT"], [])
        self.assertEqual([str(item["name"]) for item in attached], ["area/old"])

    def test_external_extension_fossil_is_adopted_then_attached(self) -> None:
        repository = self._provisioned_labels()
        fossil = {
            "id": 900,
            "name": "area/api",
            "color": "#AaBbCc",
            "description": "  AlphaApp API fossil metadata  ",
        }
        # This definition predates the broker: define may adopt it, but must
        # never take ownership of or normalize its project-owned metadata.
        repository.append(fossil)
        by_name = {str(item["name"]): item for item in repository}
        attached = [
            by_name["type/platform"],
            by_name["complexity/complex"],
            by_name["pr-open"],
            by_name["triage/ready-for-agent"],
        ]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        defined = broker.execute(
            "aisoft-platform", "gitea.labels.extension.define",
            label="area/api", color="ffffff", description="replacement metadata",
        )

        self.assertEqual(defined["result"], "existing-preserved")
        self.assertEqual(
            defined["metadata"],
            {"name": "area/api", "color": "#AaBbCc",
             "description": "  AlphaApp API fossil metadata  "},
        )
        self.assertEqual({method for method, _url, _payload in calls}, {"GET"})
        self.assertEqual(fossil["color"], "#AaBbCc")
        self.assertEqual(fossil["description"], "  AlphaApp API fossil metadata  ")

        calls.clear()
        attached_value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.extension.set",
            number=229, label="area/api",
        )

        self.assertEqual(attached_value["result"], "updated")
        self.assertEqual(
            sorted(str(item["name"]) for item in attached),
            ["area/api", "complexity/complex", "pr-open",
             "triage/ready-for-agent", "type/platform"],
        )
        self.assertEqual(
            len([method for method, _url, _payload in calls if method == "PUT"]), 1
        )
        self.assertNotIn("POST", {method for method, _url, _payload in calls})
        self.assertNotIn("PATCH", {method for method, _url, _payload in calls})
        self.assertEqual(fossil["color"], "#AaBbCc")
        self.assertEqual(fossil["description"], "  AlphaApp API fossil metadata  ")

    def test_issue_label_read_is_number_bound(self) -> None:
        repository = self._provisioned_labels()
        attached = [item for item in repository if item["name"] == "pr-open"]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        value = broker.execute("aisoft-platform", "gitea.issue.labels.read", number=115)
        self.assertEqual([item["name"] for item in value], ["pr-open"])
        self.assertEqual(
            [url for method, url, _ in calls if method == "GET"],
            ["http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform"
             "/issues/115/labels"],
        )

    def test_issue_label_set_accepts_only_manifest_lifecycle_values(self) -> None:
        """AC-1: the accepted values are derived from the installed manifest.

        argparse choices or a literal tuple here would be another copy of the
        eight names (#115 AC-7), and it would accept a value the deployed
        manifest no longer declares.
        """
        repository = self._provisioned_labels()
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, [], calls)

        for rejected in (
            "bogus",
            "type/feature",      # a real label, but not the lifecycle dimension
            "complexity/small",
            "triage/ready-for-agent",
            "area/web",          # a declared project extension prefix
            "",
            "Completed",         # names are exact, not case-insensitive
        ):
            with self.subTest(rejected=rejected), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.labels.set",
                    number=115, lifecycle=rejected,
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")
        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])

        # Every lifecycle name the manifest declares is accepted.
        for accepted in ("needs-analysis", "approved", "completed", "deployed"):
            with self.subTest(accepted=accepted):
                broker.execute(
                    "aisoft-platform", "gitea.issue.labels.set",
                    number=115, lifecycle=accepted,
                )

    def test_lifecycle_argument_belongs_only_to_issue_label_set(self) -> None:
        repository = self._provisioned_labels()
        broker = self._issue_label_broker(repository, [], [])

        with self.assertRaises(BrokerError) as missing:
            broker.execute("aisoft-platform", "gitea.issue.labels.set", number=115)
        self.assertEqual(missing.exception.code, "ARGUMENT_MISMATCH")

        for operation in ("gitea.issue.labels.read", "gitea.issue.read"):
            with self.subTest(operation=operation), self.assertRaises(BrokerError) as extra:
                broker.execute(
                    "aisoft-platform", operation, number=115, lifecycle="completed"
                )
            self.assertEqual(extra.exception.code, "ARGUMENT_MISMATCH")

    def test_issue_label_set_fails_closed_when_the_label_is_not_provisioned(self) -> None:
        """AC-3: attaching is not defining.

        The repository is missing completed, so there is no id to attach. The
        broker points at gitea.labels.provision rather than creating the label:
        definition and attachment are two operation surfaces on purpose.
        """
        repository = [
            item for item in self._provisioned_labels() if item["name"] != "completed"
        ]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, [], calls)

        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.issue.labels.set",
                number=115, lifecycle="completed",
            )
        self.assertEqual(caught.exception.code, "TARGET_MISMATCH")
        self.assertIn("gitea.labels.provision", str(caught.exception))
        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])

    def test_issue_label_set_replaces_only_the_lifecycle_dimension(self) -> None:
        """AC-2: the other four label dimensions survive the write untouched.

        The failure this guards against is a set that assigns a label list
        instead of replacing one dimension, which would silently strip the
        analyzer's type/ and complexity/ output, Matt's triage/ state, and the
        project's own area/ extension the first time it ran.

        The target is a non-terminal state on purpose (#448 AC-4): only a
        terminal write closes the triage state dimension, so a mid-flow write
        must still carry triage/ready-for-agent across untouched.
        """
        repository = self._provisioned_labels()
        repository.append(
            {"id": 900, "name": "area/web", "color": "cccccc", "description": "ext"}
        )
        by_name = {str(item["name"]): item for item in repository}
        attached = [
            by_name["type/platform"],
            by_name["complexity/complex"],
            by_name["triage/ready-for-agent"],
            by_name["area/web"],
            by_name["pr-open"],
        ]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.set",
            number=115, lifecycle="approved",
        )

        self.assertEqual(value["result"], "updated")
        self.assertEqual(
            set(value["before"]) - set(value["after"]), {"pr-open"}
        )
        self.assertEqual(
            set(value["after"]) - set(value["before"]), {"approved"}
        )
        self.assertEqual(
            sorted(str(item["name"]) for item in attached),
            ["approved", "area/web", "complexity/complex", "triage/ready-for-agent",
             "type/platform"],
        )
        puts = [payload for method, _url, payload in calls if method == "PUT"]
        self.assertEqual(len(puts), 1)
        self.assertIn(900, puts[0]["labels"])

    def _terminal_triage_repository(self) -> list[dict[str, object]]:
        repository = self._provisioned_labels()
        repository.extend([
            {"id": 900, "name": "area/web", "color": "cccccc", "description": "ext"},
            {"id": 901, "name": "priority/high", "color": "dddddd", "description": "ext"},
        ])
        return repository

    def test_terminal_lifecycle_write_closes_the_triage_state(self) -> None:
        """#448 AC-1: a terminal write leaves no triage state behind.

        Before #448 nothing ever removed triage/needs-triage: the three label
        writers each replace only their own dimension, so the entrance label
        written by gitea.issue.create outlived the Issue's completion and kept
        claiming the Issue was still waiting for triage. Every state value is
        closed, the two categories and every other dimension survive.
        """
        states = (
            "triage/needs-triage", "triage/needs-info",
            "triage/ready-for-agent", "triage/ready-for-human",
        )
        for terminal in ("completed", "deployed"):
            for state in states:
                with self.subTest(terminal=terminal, state=state):
                    repository = self._terminal_triage_repository()
                    by_name = {str(item["name"]): item for item in repository}
                    attached = [
                        by_name[name] for name in (
                            "type/platform", "complexity/complex", "triage/bug",
                            "triage/enhancement", state, "area/web", "priority/high",
                            "pr-open",
                        )
                    ]
                    calls: list[tuple] = []
                    broker = self._issue_label_broker(repository, attached, calls)

                    value = broker.execute(
                        "aisoft-platform", "gitea.issue.labels.set",
                        number=448, lifecycle=terminal,
                    )

                    self.assertEqual(value["result"], "updated")
                    self.assertEqual(
                        set(value["before"]) - set(value["after"]), {"pr-open", state}
                    )
                    self.assertEqual(
                        sorted(str(item["name"]) for item in attached),
                        sorted([
                            terminal, "area/web", "complexity/complex", "priority/high",
                            "triage/bug", "triage/enhancement", "type/platform",
                        ]),
                    )
                    self.assertEqual(
                        len([m for m, _, _ in calls if m == "PUT"]), 1
                    )

    def test_terminal_rewrite_closes_a_stale_triage_state(self) -> None:
        """#448 AC-2: an Issue already terminal is not a no-op while it lies.

        This is the repair path for every Issue completed before #448: writing
        the terminal state it already holds removes the stale triage state and
        leaves the lifecycle dimension as it was. Once right, a repeat is a
        no-op with no PUT, the same rule test_issue_label_set_is_idempotent pins.
        """
        for terminal in ("completed", "deployed"):
            with self.subTest(terminal=terminal):
                repository = self._terminal_triage_repository()
                by_name = {str(item["name"]): item for item in repository}
                attached = [
                    by_name["type/docs"], by_name["complexity/small"],
                    by_name[terminal], by_name["triage/needs-triage"],
                    by_name["priority/high"],
                ]
                calls: list[tuple] = []
                broker = self._issue_label_broker(repository, attached, calls)

                repaired = broker.execute(
                    "aisoft-platform", "gitea.issue.labels.set",
                    number=297, lifecycle=terminal,
                )
                self.assertEqual(repaired["result"], "updated")
                self.assertEqual(
                    set(repaired["before"]) - set(repaired["after"]),
                    {"triage/needs-triage"},
                )
                self.assertEqual(set(repaired["after"]) - set(repaired["before"]), set())
                self.assertEqual(len([m for m, _, _ in calls if m == "PUT"]), 1)

                calls.clear()
                again = broker.execute(
                    "aisoft-platform", "gitea.issue.labels.set",
                    number=297, lifecycle=terminal,
                )
                self.assertEqual(again["result"], "no-op")
                self.assertEqual([m for m, _, _ in calls if m == "PUT"], [])

    def test_terminal_lifecycle_write_refuses_wontfix(self) -> None:
        """#448 AC-3: wontfix must not map to completed or deployed.

        An Issue declaring "not implemented" and "delivered" at once is a
        contradiction a human resolves, so the terminal write fails closed
        before any PUT. A non-terminal write is not that claim and still goes
        through with the wontfix label carried across (AC-4).
        """
        for terminal in ("completed", "deployed"):
            with self.subTest(terminal=terminal):
                repository = self._terminal_triage_repository()
                by_name = {str(item["name"]): item for item in repository}
                attached = [
                    by_name["type/platform"], by_name["triage/wontfix"],
                    by_name["pr-open"],
                ]
                calls: list[tuple] = []
                broker = self._issue_label_broker(repository, attached, calls)

                with self.assertRaises(BrokerError) as caught:
                    broker.execute(
                        "aisoft-platform", "gitea.issue.labels.set",
                        number=221, lifecycle=terminal,
                    )
                self.assertEqual(caught.exception.code, "REQUEST_DENIED")
                self.assertIn("triage/wontfix", str(caught.exception))
                self.assertEqual([m for m, _, _ in calls if m == "PUT"], [])
                self.assertEqual(
                    sorted(str(item["name"]) for item in attached),
                    ["pr-open", "triage/wontfix", "type/platform"],
                )

        repository = self._terminal_triage_repository()
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["triage/wontfix"], by_name["pr-open"]]
        calls = []
        broker = self._issue_label_broker(repository, attached, calls)
        value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.set",
            number=221, lifecycle="awaiting-triage",
        )
        self.assertEqual(value["result"], "updated")
        self.assertEqual(
            sorted(str(item["name"]) for item in attached),
            ["awaiting-triage", "triage/wontfix"],
        )

    def test_issue_label_set_refuses_to_downgrade_deployed_to_completed(self) -> None:
        """AC-4: deployed and completed are mutually exclusive, deployed is stronger.

        Demoting a shipped change back to completed is a human decision about
        what actually happened, so it must not be reachable through the tool
        that walks merged Issues.
        """
        repository = self._provisioned_labels()
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["type/platform"], by_name["deployed"]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.issue.labels.set",
                number=115, lifecycle="completed",
            )
        self.assertEqual(caught.exception.code, "REQUEST_DENIED")
        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])
        self.assertEqual(
            sorted(str(item["name"]) for item in attached),
            ["deployed", "type/platform"],
        )

        # The guard is specific to that demotion, not to touching a deployed
        # Issue at all: re-asserting deployed still resolves as a no-op.
        repeat = broker.execute(
            "aisoft-platform", "gitea.issue.labels.set",
            number=115, lifecycle="deployed",
        )
        self.assertEqual(repeat["result"], "no-op")

    def test_issue_label_set_is_idempotent(self) -> None:
        """AC-5: already-there is a no-op with no PUT, and repeats are identical."""
        repository = self._provisioned_labels()
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["type/docs"], by_name["completed"]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        first = broker.execute(
            "aisoft-platform", "gitea.issue.labels.set",
            number=115, lifecycle="completed",
        )
        self.assertEqual(first["result"], "no-op")
        self.assertEqual(first["before"], first["after"])
        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])

        second = broker.execute(
            "aisoft-platform", "gitea.issue.labels.set",
            number=115, lifecycle="completed",
        )
        self.assertEqual(first, second)

        # A second lifecycle label on the same Issue is not a no-op even when
        # the target is already among them: the point of the operation is that
        # the dimension ends up holding exactly one value.
        attached.append(by_name["pr-open"])
        calls.clear()
        converge = broker.execute(
            "aisoft-platform", "gitea.issue.labels.set",
            number=115, lifecycle="completed",
        )
        self.assertEqual(converge["result"], "updated")
        self.assertEqual(
            sorted(str(item["name"]) for item in attached), ["completed", "type/docs"]
        )
        self.assertEqual(len([m for m, _, _ in calls if m == "PUT"]), 1)

    def test_issue_label_classify_projects_both_analyzer_dimensions(self) -> None:
        """#160 AC-1: the analyzer dimensions land, everything else survives.

        The gap this closes is that apply-analysis, the only writer of type/ and
        complexity/, runs inside the Development Loop, so an Issue opened from
        an interactive session carried neither.
        """
        repository = self._provisioned_labels()
        # A project extension label (declared prefix, value not enumerated by
        # the platform) has to survive a dimension replacement.
        repository.append({"id": 900, "name": "area/web", "color": "ededed",
                           "description": "project extension"})
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["pr-open"], by_name["triage/ready-for-agent"],
                    by_name["area/web"]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        value = broker.execute(
            "aisoft-platform", "gitea.issue.labels.classify",
            number=160, change_type="platform", complexity="complex",
        )
        self.assertEqual(value["result"], "updated")
        self.assertEqual(
            value["before"], ["area/web", "pr-open", "triage/ready-for-agent"]
        )
        self.assertEqual(
            value["after"],
            ["area/web", "complexity/complex", "pr-open", "triage/ready-for-agent",
             "type/platform"],
        )
        self.assertEqual(len([m for m, _, _ in calls if m == "PUT"]), 1)

    def test_issue_label_classify_accepts_only_manifest_analyzer_values(self) -> None:
        """#160 AC-2: both dimensions are checked against the installed manifest.

        The values arrive bare, exactly as the summary front matter spells them,
        and the broker namespaces them. A retired value fails here rather than
        being attached, which is the whole reason the check is against canonical
        rather than against the prefix.
        """
        repository = self._provisioned_labels()
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, [], calls)

        for change_type in (
            "bogus",
            "type/platform",   # already namespaced: the caller passes bare values
            "completed",       # a real label, but not this dimension
            "Platform",        # names are exact, not case-insensitive
            "",
        ):
            with self.subTest(change_type=change_type), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.labels.classify",
                    number=160, change_type=change_type, complexity="complex",
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

        for complexity in ("bogus", "standard", "complexity/small", "Small", ""):
            with self.subTest(complexity=complexity), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.labels.classify",
                    number=160, change_type="platform", complexity=complexity,
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])

        # Every change type the manifest declares, against both complexities.
        declared = {
            str(entry["name"]).removeprefix("type/")
            for entry in json.loads(LABELS.read_text())["canonical"]
            if str(entry["name"]).startswith("type/")
        }
        self.assertIn("platform", declared)
        for change_type in sorted(declared):
            for complexity in ("small", "complex"):
                with self.subTest(change_type=change_type, complexity=complexity):
                    broker.execute(
                        "aisoft-platform", "gitea.issue.labels.classify",
                        number=160, change_type=change_type, complexity=complexity,
                    )

    def test_classification_arguments_require_both_dimensions(self) -> None:
        """#160 AC-3: half a classification is not expressible.

        A (type, complexity) pair is one judgement. The typed arguments tuple is
        what enforces it, so there is no code path that writes one dimension and
        leaves the other reading as an older analysis.
        """
        repository = self._provisioned_labels()
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, [], calls)

        for kwargs in (
            {"number": 160, "change_type": "platform"},
            {"number": 160, "complexity": "complex"},
            {"number": 160},
            {"change_type": "platform", "complexity": "complex"},
        ):
            with self.subTest(kwargs=sorted(kwargs)), self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", "gitea.issue.labels.classify", **kwargs)
            self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

        # And they belong to this operation alone.
        for operation in ("gitea.issue.labels.set", "gitea.issue.labels.read"):
            with self.subTest(operation=operation), self.assertRaises(BrokerError) as extra:
                broker.execute(
                    "aisoft-platform", operation,
                    number=160, lifecycle="completed",
                    change_type="platform", complexity="complex",
                )
            self.assertEqual(extra.exception.code, "ARGUMENT_MISMATCH")

        self.assertEqual(calls, [])

    def test_issue_label_classify_fails_closed_when_the_label_is_not_provisioned(self) -> None:
        """#160 AC-4: attaching is not defining, same rule as the lifecycle write."""
        repository = [
            item for item in self._provisioned_labels()
            if item["name"] != "complexity/complex"
        ]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, [], calls)

        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.issue.labels.classify",
                number=160, change_type="platform", complexity="complex",
            )
        self.assertEqual(caught.exception.code, "TARGET_MISMATCH")
        self.assertIn("gitea.labels.provision", str(caught.exception))
        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])

    def test_issue_label_classify_is_idempotent_and_converges_the_dimensions(self) -> None:
        """#160 AC-5: no PUT when already right; one PUT when a value is stale.

        The retired complexity/standard is the interesting case. It is not
        writable — the accepted values come from canonical — but an Issue still
        wearing it has to lose it, because the dimension it belongs to is the
        namespace, not the canonical list.
        """
        repository = self._provisioned_labels()
        repository.append({"id": 901, "name": "complexity/standard", "color": "ededed",
                           "description": "retired"})
        by_name = {str(item["name"]): item for item in repository}
        attached = [by_name["type/platform"], by_name["complexity/complex"],
                    by_name["pr-open"]]
        calls: list[tuple] = []
        broker = self._issue_label_broker(repository, attached, calls)

        first = broker.execute(
            "aisoft-platform", "gitea.issue.labels.classify",
            number=160, change_type="platform", complexity="complex",
        )
        self.assertEqual(first["result"], "no-op")
        self.assertEqual(first["before"], first["after"])
        self.assertEqual([method for method, _, _ in calls if method == "PUT"], [])
        self.assertEqual(
            first,
            broker.execute(
                "aisoft-platform", "gitea.issue.labels.classify",
                number=160, change_type="platform", complexity="complex",
            ),
        )

        # Re-projection after the summary was re-judged: one dimension moves,
        # the lifecycle label does not.
        calls.clear()
        rejudged = broker.execute(
            "aisoft-platform", "gitea.issue.labels.classify",
            number=160, change_type="bugfix", complexity="small",
        )
        self.assertEqual(rejudged["result"], "updated")
        self.assertEqual(
            rejudged["after"], ["complexity/small", "pr-open", "type/bugfix"]
        )
        self.assertEqual(len([m for m, _, _ in calls if m == "PUT"]), 1)

        # An Issue carrying the retired value converges onto the current one.
        attached.append(by_name["complexity/standard"])
        calls.clear()
        converged = broker.execute(
            "aisoft-platform", "gitea.issue.labels.classify",
            number=160, change_type="bugfix", complexity="small",
        )
        self.assertEqual(converged["result"], "updated")
        self.assertEqual(
            converged["after"], ["complexity/small", "pr-open", "type/bugfix"]
        )
        self.assertEqual(len([m for m, _, _ in calls if m == "PUT"]), 1)

    def test_analyzer_dimension_write_is_one_typed_operation_per_dimension(self) -> None:
        """#160: the surface stays dimension-shaped, never a label-set write."""
        classify = self.contract.operation("gitea.issue.labels.classify")
        self.assertEqual(classify.identity_route, "project-agent")
        self.assertTrue(classify.mutating)
        self.assertEqual(classify.arguments, ("number", "change_type", "complexity"))

        names = {operation.name for operation in self.contract.operations}
        for absent in (
            "gitea.issue.labels.add",
            "gitea.issue.labels.replace",
            "gitea.issue.labels.triage",
            "gitea.issue.labels.delete",
        ):
            self.assertNotIn(absent, names)
        for operation in self.contract.operations:
            self.assertNotIn("labels", operation.arguments)

    def test_issue_create_update_comment_and_read_use_fixed_typed_routes(self) -> None:
        calls = []

        def transport(method, url, headers, body):
            token = headers["Authorization"].removeprefix("token ")
            if url.endswith("/api/v1/user"):
                return 200, {}, json.dumps({
                    "login": "aisoft-platform-agent" if token == "token-agent" else "unexpected",
                    "is_admin": False,
                }).encode()
            calls.append((method, url, json.loads(body) if body else None))
            if "/labels?" in url:
                return 200, {}, json.dumps([
                    {"name": "needs-analysis", "id": 11, "color": "fbca04",
                     "description": "entry"},
                ]).encode()
            number = 70 if url.endswith("/issues") else 70
            return 200, {}, json.dumps({"number": number, "state": "open"}).encode()

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
            label_manifest_path=str(LABELS),
        )
        created = broker.execute(
            "aisoft-platform",
            "gitea.issue.create",
            title="governed canary",
            body="Issue body without raw HTTP fields",
            entry_label="needs-analysis",
        )
        updated = broker.execute(
            "aisoft-platform",
            "gitea.issue.update",
            number=70,
            title="governed canary updated",
            body="Updated body",
        )
        comment = broker.execute(
            "aisoft-platform",
            "gitea.issue.comment",
            number=70,
            comment="governed broker canary",
        )
        read_back = broker.execute("aisoft-platform", "gitea.issue.read", number=70)
        self.assertEqual(created["number"], 70)
        self.assertEqual(updated["number"], 70)
        self.assertEqual(comment["number"], 70)
        self.assertEqual(read_back["number"], 70)
        # The entry label is resolved to an id and rides in the creating POST
        # itself (#243): one mutating request, no window in which the Issue
        # exists without its flow entrance.
        self.assertEqual(calls, [
            (
                "GET",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform"
                "/labels?limit=50&page=1",
                None,
            ),
            (
                "POST",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/issues",
                {
                    "title": "governed canary",
                    "body": "Issue body without raw HTTP fields",
                    "labels": [11],
                },
            ),
            (
                "PATCH",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/issues/70",
                {"title": "governed canary updated", "body": "Updated body"},
            ),
            (
                "POST",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/issues/70/comments",
                {"body": "governed broker canary"},
            ),
            (
                "GET",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/issues/70",
                None,
            ),
        ])

    def test_issue_typed_fields_reject_unsafe_or_oversized_text_before_credentials(self) -> None:
        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        broker = HostAccessBroker(self.contract, credentials=FailIfResolved())
        broker.label_manifest_path = str(LABELS)
        invalid = (
            {"title": "", "body": "valid"},
            {"title": "bad\rtitle", "body": "valid"},
            {"title": "valid", "body": "bad\x00body"},
            {"title": "x" * 256, "body": "valid"},
            {"title": "valid", "body": "x" * 65537},
        )
        for fields in invalid:
            with self.subTest(fields=fields), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.create",
                    entry_label="needs-analysis", **fields,
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

    def test_issue_create_requires_a_declared_flow_entrance(self) -> None:
        """#243: an Issue cannot reach the tracker without naming its entrance."""

        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        broker = HostAccessBroker(
            self.contract,
            credentials=FailIfResolved(),
            label_manifest_path=str(LABELS),
        )
        # Omitted entirely: the exact-set argument gate rejects it before the
        # operation is even dispatched, so the failure can never be mistaken for
        # a permission problem.
        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.issue.create",
                title="no entrance", body="valid",
            )
        self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

        # A real label that is not one of the two entrances 03 defines.
        for outside in ("approved", "completed", "type/platform", "triage/wontfix"):
            with self.subTest(outside=outside), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.create",
                    title="wrong entrance", body="valid", entry_label=outside,
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

    def test_issue_create_rejects_an_entrance_the_installed_manifest_dropped(self) -> None:
        """#243: manifest membership is checked on top of the entrance set."""

        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        manifest = json.loads(LABELS.read_text(encoding="utf-8"))
        manifest["canonical"] = [
            entry for entry in manifest["canonical"]
            if entry["name"] != "needs-analysis"
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "labels.json"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            broker = HostAccessBroker(
                self.contract,
                credentials=FailIfResolved(),
                label_manifest_path=str(path),
            )
            with self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.issue.create",
                    title="retired entrance", body="valid",
                    entry_label="needs-analysis",
                )
        self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")

    def test_issue_create_fails_closed_when_the_entrance_is_not_defined(self) -> None:
        """#243: attaching is not defining -- name the definition operation."""
        calls = []

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            calls.append((method, url))
            if "/labels?" in url:
                return 200, {}, b'[]'
            raise AssertionError("no Issue may be created without its entrance")

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
            label_manifest_path=str(LABELS),
        )
        with self.assertRaises(BrokerError) as caught:
            broker.execute(
                "aisoft-platform", "gitea.issue.create",
                title="undefined entrance", body="valid",
                entry_label="triage/needs-triage",
            )
        self.assertEqual(caught.exception.code, "TARGET_MISMATCH")
        self.assertIn("gitea.labels.provision", str(caught.exception))
        self.assertNotIn("POST", [method for method, _ in calls])

    def test_pull_create_update_and_read_are_deduplicated_and_issue_bound(self) -> None:
        calls = []

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            payload = json.loads(body) if body else None
            calls.append((method, url, payload))
            if url.endswith("/pulls?state=open&limit=50&page=1"):
                return 200, {}, b'[]'
            return 200, {}, json.dumps({
                "number": 71,
                "head": {"ref": "change/70-governed-host-writes"},
                "base": {"ref": "main"},
                "merged": False,
            }).encode()

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
        )
        body = "Closes #70\n\nContract: docs/changes/70-governed-host-writes/summary-governed-host-writes-260809.md"
        created = broker.execute(
            "aisoft-platform", "gitea.pull.create",
            issue=70, title="fix(host-access): governed writes", body=body,
        )
        updated = broker.execute(
            "aisoft-platform", "gitea.pull.update",
            number=71, issue=70, title="fix(host-access): governed writes", body=body,
        )
        read_back = broker.execute("aisoft-platform", "gitea.pull.read", number=71)
        self.assertEqual(created["number"], 71)
        self.assertEqual(updated["number"], 71)
        self.assertEqual(read_back["number"], 71)
        self.assertEqual(calls, [
            (
                "GET",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/pulls?state=open&limit=50&page=1",
                None,
            ),
            (
                "POST",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/pulls",
                {
                    "title": "fix(host-access): governed writes",
                    "body": body,
                    "head": "change/70-governed-host-writes",
                    "base": "main",
                },
            ),
            (
                "GET",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/pulls/71",
                None,
            ),
            (
                "PATCH",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/pulls/71",
                {"title": "fix(host-access): governed writes", "body": body},
            ),
            (
                "GET",
                "http://gitea-ci.orb.local:3000/api/v1/repos/admin/aisoft-platform/pulls/71",
                None,
            ),
        ])

    def test_pull_create_returns_existing_unique_open_pr_without_posting(self) -> None:
        calls = []

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            calls.append(method)
            return 200, {}, json.dumps([{
                "number": 71,
                "head": {"ref": "change/70-governed-host-writes"},
                "base": {"ref": "main"},
                "merged": False,
            }]).encode()

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
        )
        value = broker.execute(
            "aisoft-platform", "gitea.pull.create", issue=70,
            title="fix(host-access): governed writes",
            body="Closes #70\n\ndocs/changes/70-governed-host-writes/summary-governed-host-writes-260809.md",
        )
        self.assertEqual(value["number"], 71)
        self.assertEqual(calls, ["GET"])

    def test_pull_create_rejects_legacy_and_conflicting_open_name(self) -> None:
        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run for legacy body")

        legacy = HostAccessBroker(self.contract, credentials=FailIfResolved())
        with self.assertRaises(BrokerError) as caught:
            legacy.execute(
                "aisoft-platform",
                "gitea.pull.create",
                issue=70,
                title="legacy first PR",
                body="Closes #70\n\ndocs/changes/70/00-summary.md",
            )
        self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            if url.endswith("/pulls?state=open&limit=50&page=1"):
                return 200, {}, json.dumps([{
                    "number": 72,
                    "head": {"ref": "change/70-other-change-name"},
                    "base": {"ref": "main"},
                    "merged": False,
                }]).encode()
            raise AssertionError("conflict must stop before PR creation")

        conflict = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
        )
        with self.assertRaises(BrokerError) as caught:
            conflict.execute(
                "aisoft-platform",
                "gitea.pull.create",
                issue=70,
                title="readable first PR",
                body=(
                    "Closes #70\n\n"
                    "docs/changes/70-governed-host-writes/"
                    "summary-governed-host-writes-260809.md"
                ),
            )
        self.assertEqual(caught.exception.code, "CHANGE_NAME_CONFLICT")

    def test_pull_body_contract_is_rejected_before_credentials(self) -> None:
        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        broker = HostAccessBroker(self.contract, credentials=FailIfResolved())
        for body in (
            "docs/changes/70-governed-host-writes/summary-governed-host-writes-260809.md",
            "Closes #70",
            "Closes #71\ndocs/changes/70-governed-host-writes/summary-governed-host-writes-260809.md",
            "Closes #70\ndocs/changes/71/summary-wrong-change-260809.md",
            "Closes #70\nCloses #70\ndocs/changes/70-governed-host-writes/summary-governed-host-writes-260809.md",
            "Closes #70\nother/docs/changes/70-governed-host-writes/summary-governed-host-writes-260809.md",
        ):
            with self.subTest(body=body), self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "gitea.pull.create", issue=70,
                    title="governed write", body=body,
                )
            self.assertEqual(caught.exception.code, "ARGUMENT_INVALID")

    def test_existing_legacy_pull_can_be_updated_from_read_back_evidence(self) -> None:
        calls = []

        def transport(method, url, headers, body):
            if url.endswith("/api/v1/user"):
                return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            calls.append((method, url, json.loads(body) if body else None))
            return 200, {}, json.dumps({
                "number": 71,
                "head": {"ref": "change/70"},
                "base": {"ref": "main"},
                "merged": False,
            }).encode()

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
        )
        value = broker.execute(
            "aisoft-platform",
            "gitea.pull.update",
            number=71,
            issue=70,
            title="maintain historical PR",
            body="Closes #70\n\ndocs/changes/70/00-summary.md",
        )
        self.assertEqual(value["number"], 71)
        self.assertEqual([call[0] for call in calls], ["GET", "PATCH"])

    def test_access_audit_validates_identities_scopes_permissions_protection_and_file_contract(self) -> None:
        seen_commands = []
        protection = {
            "enable_push": False,
            "enable_force_push": False,
            "enable_merge_whitelist": True,
            "merge_whitelist_usernames": ["admin"],
            "enable_status_check": True,
            "status_check_contexts": manifest_contexts("aisoft-platform"),
            "required_approvals": 0,
            "block_admin_merge_override": True,
        }

        def runner(argv, **kwargs):
            seen_commands.append(list(argv))
            raise AssertionError(f"unexpected command: {argv!r}")

        def transport(method, url, headers, body):
            self.assertEqual(method, "GET")
            self.assertIsNone(body)
            token = headers["Authorization"].removeprefix("token ")
            if url.endswith("/api/v1/user"):
                login = "aisoft-platform-manager" if token.startswith("token-manager") else "aisoft-platform-agent"
                return 200, {}, json.dumps({"login": login, "is_admin": False}).encode()
            if url.endswith("/api/v1/notifications"):
                scopes = {
                    "token-manager": "read:issue,read:repository,read:user",
                    "token-manager-mutation": "write:issue,write:repository,read:user",
                    "token-agent": "write:issue,write:repository,read:user",
                }[token]
                return 403, {}, json.dumps({
                    "message": "token does not have required scope, token scope=" + scopes,
                }).encode()
            if url.endswith("/collaborators/aisoft-platform-manager/permission"):
                return 200, {}, b'{"permission":"admin"}'
            if url.endswith("/collaborators/aisoft-platform-agent/permission"):
                return 200, {}, b'{"permission":"write"}'
            if url.endswith("/branch_protections/main"):
                return 200, {}, json.dumps(protection).encode()
            raise AssertionError(f"unexpected URL: {url}")

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
            runner=runner,
        )
        value = broker.execute("aisoft-platform", "host.access.audit")
        self.assertEqual(value["status"], "PASS")
        self.assertEqual(value["repository_permission"], {
            "manager": "admin", "project_agent": "write",
        })
        self.assertEqual(value["token_scopes"], {
            "manager_audit": ["read:issue", "read:repository", "read:user"],
            "manager_mutation": ["read:user", "write:issue", "write:repository"],
            "project_agent": ["read:user", "write:issue", "write:repository"],
        })
        for suffix, identity, permission in (
            (
                "/collaborators/aisoft-platform-manager/permission",
                "aisoft-platform-manager",
                "admin",
            ),
            (
                "/collaborators/aisoft-platform-agent/permission",
                "aisoft-platform-agent",
                "write",
            ),
        ):
            valid = extended_permission(identity, permission)
            invalid_responses = {
                "non-object-root": None,
                "empty-root": {},
                "legacy-extra": {"permission": permission, "extra": True},
                "extended-missing-role": {
                    key: value for key, value in valid.items()
                    if key != "role_name"
                },
                "extended-extra-root": {**valid, "extra": True},
                "unknown-permission": {**valid, "permission": "unknown"},
                "permission-not-string": {**valid, "permission": True},
                "unknown-role": {**valid, "role_name": "unknown"},
                "role-conflict": {
                    **valid,
                    "role_name": "read" if permission != "read" else "write",
                },
                "user-not-object": {**valid, "user": []},
                "unknown-user-field": {
                    **valid,
                    "user": {**valid["user"], "unknown": True},
                },
                "missing-username": {
                    **valid,
                    "user": {
                        key: value for key, value in valid["user"].items()
                        if key != "username"
                    },
                },
                "wrong-login": {
                    **valid,
                    "user": {**valid["user"], "login": "another-identity"},
                },
                "case-only-username": {
                    **valid,
                    "user": {**valid["user"], "username": identity.upper()},
                },
                "site-admin": {
                    **valid,
                    "user": {**valid["user"], "is_admin": True},
                },
                "string-false-admin": {
                    **valid,
                    "user": {**valid["user"], "is_admin": "false"},
                },
                "boolean-integer-metadata": {
                    **valid,
                    "user": {**valid["user"], "id": False},
                },
                "string-metadata-drift": {
                    **valid,
                    "user": {**valid["user"], "visibility": False},
                },
            }
            for case, invalid in invalid_responses.items():
                with self.subTest(permission_schema=suffix, case=case):

                    def invalid_transport(
                        method,
                        url,
                        headers,
                        body,
                        *,
                        suffix=suffix,
                        invalid=invalid,
                    ):
                        if url.endswith(suffix):
                            return 200, {}, json.dumps(invalid).encode()
                        return transport(method, url, headers, body)

                    drift_broker = HostAccessBroker(
                        self.contract,
                        credentials=StaticCredentials(),
                        transport=invalid_transport,
                        runner=runner,
                    )
                    with self.assertRaises(BrokerError) as caught:
                        drift_broker.execute(
                            "aisoft-platform", "host.access.audit"
                        )
                    self.assertEqual(
                        caught.exception.code, "RESPONSE_SCHEMA_INVALID"
                    )
        self.assertEqual(value["credential_store"], {
            "manager_audit": {
                "identity": "aisoft-platform-manager",
                "kind": "protected-file",
                "scope": "platform-manager-audit",
            },
            "manager_mutation": {
                "identity": "aisoft-platform-manager",
                "kind": "protected-file",
                "scope": "platform-manager-mutation",
            },
            "project_agent": {
                "identity": "aisoft-platform-agent",
                "kind": "protected-file",
                "scope": "project:aisoft-platform",
            },
            "directory_mode": "700",
            "file_mode": "600",
            "path_disclosure": "DENIED",
        })
        for field in ("enable_push", "enable_force_push"):
            with self.subTest(field=field, drift="enabled"):
                protection[field] = True
                with self.assertRaises(BrokerError) as caught:
                    broker.execute("aisoft-platform", "host.access.audit")
                self.assertEqual(caught.exception.code, "PROTECTION_MISMATCH")
                protection[field] = False
            with self.subTest(field=field, drift="missing"):
                protection.pop(field)
                with self.assertRaises(BrokerError) as caught:
                    broker.execute("aisoft-platform", "host.access.audit")
                self.assertEqual(caught.exception.code, "PROTECTION_MISMATCH")
                protection[field] = False
        flattened = "\n".join(" ".join(argv) for argv in seen_commands)
        self.assertNotIn("ci-bot", flattened)
        self.assertNotIn("security", flattened)

    def _bounded_json_broker(self, headers, payload):
        def transport(method, url, request_headers, body, **_options):
            raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            return 200, headers, raw

        return HostAccessBroker(
            self.contract, credentials=StaticCredentials(), transport=transport,
        )

    def _bounded_json(self, headers, payload):
        broker = self._bounded_json_broker(headers, payload)
        return broker._request_json(
            "http://gitea-ci.orb.local:3000/api/v1/user", "token-agent",
            response_limit=broker_module.COLLABORATOR_PAGE_MAX_BYTES,
            follow_redirects=False,
        )

    def test_bounded_response_enforces_content_and_transfer_encoding(self) -> None:
        invalid_headers = (
            {"Content-Encoding": "gzip"},
            {"Content-Encoding": "br"},
            {"Content-Encoding": "deflate"},
            [("Content-Encoding", "identity"), ("Content-Encoding", "identity")],
            {"Content-Encoding": "identity, gzip"},
            {"Transfer-Encoding": "gzip"},
            [("Transfer-Encoding", "chunked"), ("Transfer-Encoding", "chunked")],
            {"Transfer-Encoding": "chunked", "Content-Length": "2"},
        )
        for headers in invalid_headers:
            with self.subTest(headers=headers):
                with self.assertRaises(BrokerError) as caught:
                    self._bounded_json(headers, [])
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

        for headers in (
            {"Content-Encoding": "identity"},
            {"Transfer-Encoding": "chunked"},
        ):
            with self.subTest(accepted_headers=headers):
                self.assertEqual(self._bounded_json(headers, []), [])

    def test_bounded_response_rejects_response_size_and_length_drift(self) -> None:
        two_megabyte_extra = [{"login": "alpha", "extra": "x" * (2 * 1024 * 1024)}]
        scenarios = (
            ({}, two_megabyte_extra),
            ({"Content-Length": "-1"}, []),
            ({"Content-Length": "not-a-number"}, []),
            ([("Content-Length", "2"), ("Content-Length", "3")], []),
            ({"Content-Length": "3"}, []),
            ({"Content-Length": str(2 * 1024 * 1024)}, []),
            ({"Content-Length": "9" * 4301}, []),
            ({"Content-Length": "9" * 5000}, []),
        )
        for headers, payload in scenarios:
            with self.subTest(headers=str(headers)[:80]):
                with self.assertRaises(BrokerError) as caught:
                    self._bounded_json(headers, payload)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_bounded_response_maps_abnormal_header_mapping_to_schema_error(self) -> None:
        class AbnormalHeaders(dict):
            def items(self):
                raise ValueError("untrusted mapping failed")

        with self.assertRaises(BrokerError) as caught:
            self._bounded_json(AbnormalHeaders(), [])
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_default_transport_preserves_duplicate_headers_and_bounds_read(self) -> None:
        class Headers:
            @staticmethod
            def raw_items():
                return iter((
                    ("Link", "<http://example.invalid/one>; rel=next"),
                    ("Link", "<http://example.invalid/two>; rel=last"),
                    ("Content-Length", "2"),
                ))

        class Response:
            status = 200
            headers = Headers()

            def __init__(self):
                self.read_sizes: list[int | None] = []

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, size=None):
                self.read_sizes.append(size)
                return b"[]"

        response = Response()
        with patch("aisoft_host_access.broker.urlopen", return_value=response):
            status, headers, body = broker_module._default_transport(
                "GET",
                "http://example.invalid/api",
                {"Accept": "application/json"},
                None,
                response_limit=128,
            )

        self.assertEqual(status, 200)
        self.assertEqual(
            [value for key, value in headers if key.casefold() == "link"],
            [
                "<http://example.invalid/one>; rel=next",
                "<http://example.invalid/two>; rel=last",
            ],
        )
        self.assertEqual(body, b"[]")
        self.assertEqual(response.read_sizes, [129])

    def test_default_transport_rejects_declared_oversize_before_read(self) -> None:
        class Headers:
            @staticmethod
            def raw_items():
                return iter((("Content-Length", "129"),))

        class Response:
            status = 200
            headers = Headers()

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, size=None):
                raise AssertionError("oversized declared response must not be read")

        with patch("aisoft_host_access.broker.urlopen", return_value=Response()):
            with self.assertRaises(BrokerError) as caught:
                broker_module._default_transport(
                    "GET",
                    "http://example.invalid/api",
                    {"Accept": "application/json"},
                    None,
                    response_limit=128,
                )

        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_default_transport_rejects_chunked_actual_oversize(self) -> None:
        class Headers:
            @staticmethod
            def raw_items():
                return iter((("Transfer-Encoding", "chunked"),))

        class Response:
            status = 200
            headers = Headers()

            def __init__(self):
                self.read_sizes: list[int | None] = []

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, size=None):
                self.read_sizes.append(size)
                return b"x" * size

        response = Response()
        with patch("aisoft_host_access.broker.urlopen", return_value=response):
            with self.assertRaises(BrokerError) as caught:
                broker_module._default_transport(
                    "GET",
                    "http://example.invalid/api",
                    {"Accept": "application/json"},
                    None,
                    response_limit=128,
                )

        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")
        self.assertEqual(response.read_sizes, [129])

    def test_default_transport_rejects_inventory_framing_before_read(self) -> None:
        class Headers:
            values: tuple[tuple[str, str], ...] = ()

            def raw_items(self):
                return iter(self.values)

        class Response:
            status = 200

            def __init__(self, values):
                self.headers = Headers()
                self.headers.values = values

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, size=None):
                raise AssertionError("invalid framing must fail before read")

        scenarios = (
            (("Content-Encoding", "gzip"),),
            (("Transfer-Encoding", "chunked"), ("Content-Length", "2")),
            (("Transfer-Encoding", "chunked"), ("Transfer-Encoding", "chunked")),
        )
        for headers in scenarios:
            with self.subTest(headers=headers):
                with patch(
                    "aisoft_host_access.broker.urlopen",
                    return_value=Response(headers),
                ):
                    with self.assertRaises(BrokerError) as caught:
                        broker_module._default_transport(
                            "GET",
                            "http://example.invalid/api",
                            {"Accept": "application/json"},
                            None,
                            response_limit=128,
                        )
                self.assertEqual(
                    caught.exception.code, "RESPONSE_SCHEMA_INVALID"
                )

    def _credential_contract(self, root: Path):
        raw = json.loads(json.dumps(self.contract.raw))
        raw["site"]["credential_root_mac"] = str(root)
        return replace(self.contract, raw=raw)

    @staticmethod
    def _write_credential(root: Path, relative: str, token: str) -> Path:
        root.mkdir(mode=0o700)
        current = root
        parts = Path(relative).parts
        for component in parts[:-1]:
            current /= component
            current.mkdir(mode=0o700)
        target = current / parts[-1]
        target.write_text(token + "\n")
        target.chmod(0o600)
        return target

    def test_credential_resolver_reads_only_fixed_protected_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve() / "credentials"
            target = self._write_credential(
                root, "projects/aisoft-platform/project-agent.token", "sentinel-secret-token"
            )
            resolver = CredentialResolver(
                self._credential_contract(root), expected_uid=os.getuid(),
            )
            credential = resolver.resolve(
                self.contract.project("aisoft-platform"),
                self.contract.operation("gitea.issue.read"),
            )
            self.assertEqual(credential.identity, "aisoft-platform-agent")
            self.assertEqual(credential.token, "sentinel-secret-token")
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)

    def test_credential_resolver_rejects_file_and_directory_drift_without_secret_leak(self) -> None:
        secret = "sentinel-secret-token"
        cases = (
            "missing", "file-mode", "directory-mode", "symlink", "ancestor-symlink",
            "hardlink", "owner", "multiline",
        )
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temporary:
                temporary_root = Path(temporary).resolve()
                root = temporary_root / "credentials"
                target = self._write_credential(
                    root, "projects/aisoft-platform/project-agent.token", secret
                )
                contract_root = root
                expected_uid = os.getuid()
                if case == "missing":
                    target.unlink()
                elif case == "file-mode":
                    target.chmod(0o644)
                elif case == "directory-mode":
                    target.parent.chmod(0o755)
                elif case == "symlink":
                    target.unlink()
                    target.symlink_to(Path(temporary) / "elsewhere")
                elif case == "ancestor-symlink":
                    real_parent = temporary_root / "real-parent"
                    real_parent.mkdir(mode=0o700)
                    root.rename(real_parent / "credentials")
                    linked_parent = temporary_root / "linked-parent"
                    linked_parent.symlink_to(real_parent, target_is_directory=True)
                    contract_root = linked_parent / "credentials"
                elif case == "hardlink":
                    os.link(target, Path(temporary) / "second-link")
                elif case == "owner":
                    expected_uid += 1
                elif case == "multiline":
                    target.write_text(secret + "\nsecond-line\n")
                resolver = CredentialResolver(
                    self._credential_contract(contract_root), expected_uid=expected_uid,
                )
                with self.assertRaises(BrokerError) as caught:
                    resolver.resolve(
                        self.contract.project("aisoft-platform"),
                        self.contract.operation("gitea.issue.read"),
                    )
                self.assertNotIn(secret, str(caught.exception))
                self.assertNotIn(str(root), str(caught.exception))

    def test_identity_mismatch_fails_before_target_request(self) -> None:
        calls = []

        def transport(method, url, headers, body):
            calls.append(url)
            return 200, {}, b'{"login":"betaapp-agent","is_admin":false}'

        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(mismatch=True),
            transport=transport,
        )
        with self.assertRaisesRegex(BrokerError, "identity"):
            broker.execute("betaapp", "gitea.repo.read")
        self.assertEqual(len(calls), 1)

    def test_http_401_403_404_are_nonzero_sanitized_failures(self) -> None:
        secret = "SECRET_RESPONSE_BODY_MUST_NOT_LEAK"
        for status in (401, 403, 404):
            with self.subTest(status=status):
                calls = 0

                def transport(method, url, headers, body):
                    nonlocal calls
                    calls += 1
                    if calls == 1:
                        return 200, {}, b'{"login":"betaapp-agent","is_admin":false}'
                    return status, {}, secret.encode()

                broker = HostAccessBroker(
                    self.contract,
                    credentials=StaticCredentials(),
                    transport=transport,
                )
                with self.assertRaises(BrokerError) as caught:
                    broker.execute("betaapp", "gitea.repo.read")
                self.assertEqual(caught.exception.code, f"HTTP_{status}")
                self.assertNotIn(secret, str(caught.exception))
                self.assertNotIn("token-agent", str(caught.exception))

    def _temporary_project_checkout_contract(self, project_id: str, checkout: Path):
        project = self.contract.project(project_id)
        replacement = replace(project, mac_checkout=str(checkout))
        projects = tuple(replacement if item.project_id == project.project_id else item
                         for item in self.contract.projects)
        return replace(self.contract, projects=projects)

    def _temporary_checkout_contract(self, checkout: Path):
        return self._temporary_project_checkout_contract("aisoft-platform", checkout)

    @staticmethod
    def _git(argv, *, cwd: Path | None = None) -> str:
        return subprocess.run(
            ["git", *argv], cwd=cwd, check=True, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout.strip()

    def _linked_change_worktree(self, temporary: str):
        canonical = Path(temporary) / "canonical"
        linked = Path(temporary) / "linked"
        self._git(["init", "-q", "-b", "main", str(canonical)])
        self._git(["config", "user.name", "Host Broker Test"], cwd=canonical)
        self._git(["config", "user.email", "host-broker@example.invalid"], cwd=canonical)
        (canonical / "README.md").write_text("baseline\n")
        self._git(["add", "README.md"], cwd=canonical)
        self._git(["commit", "-q", "-m", "baseline"], cwd=canonical)
        self._git([
            "remote", "add", "origin",
            "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git",
        ], cwd=canonical)
        self._git(["update-ref", "refs/remotes/origin/main", "HEAD"], cwd=canonical)
        self._git(["worktree", "add", "-q", "-b", "change/70", str(linked)], cwd=canonical)
        (linked / "change.txt").write_text("change 70\n")
        self._git(["add", "change.txt"], cwd=linked)
        self._git(["commit", "-q", "-m", "change 70"], cwd=linked)
        self._claim(linked, "change/70")
        return canonical, linked

    def test_repo_local_binding_is_idempotent_and_secret_free(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            checkout = Path(temporary) / "repo"
            subprocess.run(["git", "init", "-q", checkout], check=True)
            remote = "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git"
            subprocess.run(["git", "-C", checkout, "remote", "add", "origin", remote], check=True)
            contract = self._temporary_checkout_contract(checkout)
            broker = HostAccessBroker(
                contract,
                credentials=StaticCredentials(),
                transport=lambda method, url, headers, body: (
                    200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
                ),
            )
            first = broker.execute("aisoft-platform", "mac.git.bind")
            second = broker.execute("aisoft-platform", "mac.git.bind")
            self.assertEqual(first["result"], "updated")
            self.assertEqual(second["result"], "no-op")
            config = subprocess.run(
                ["git", "-C", checkout, "config", "--local", "--list"],
                check=True, text=True, stdout=subprocess.PIPE,
            ).stdout
            self.assertIn("credential.usehttppath=true", config.lower())
            self.assertIn("aisoft-platform-agent", config)
            self.assertIn("git-credential-aisoft-host", config)
            helper_key = f"credential.{remote}.helper"
            helper_values = subprocess.run(
                ["git", "-C", checkout, "config", "--local", "--get-all", helper_key],
                check=True, text=True, stdout=subprocess.PIPE,
            ).stdout.splitlines()
            self.assertEqual(helper_values, ["", "/usr/local/libexec/aisoft/git-credential-aisoft-host"])
            self.assertNotIn("token", config.lower())
            self.assertNotIn("keychain", config.lower())

    def test_alphaapp_uses_gitea_remote_and_preserves_github_origin(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            checkout = Path(temporary) / "repo"
            self._git(["init", "-q", "-b", "main", str(checkout)])
            self._git(["config", "user.name", "fixture"], cwd=checkout)
            self._git(["config", "user.email", "fixture@localhost"], cwd=checkout)
            (checkout / "README.md").write_text("binding fixture\n")
            self._git(["add", "README.md"], cwd=checkout)
            self._git(["commit", "-q", "-m", "fixture"], cwd=checkout)
            head = self._git(["rev-parse", "HEAD"], cwd=checkout)
            self._git(["update-ref", "refs/remotes/gitea/change/73", head], cwd=checkout)
            self._git(["update-ref", "refs/remotes/gitea/main", head], cwd=checkout)
            github = "https://github.com/BenQue/AlphaApp.git"
            gitea = "http://gitea-ci.orb.local:3000/admin/AlphaApp.git"
            self._git(["remote", "add", "origin", github], cwd=checkout)
            self._git(["remote", "add", "gitea", gitea], cwd=checkout)
            contract = self._temporary_project_checkout_contract("alphaapp", checkout)
            commands = []

            def runner(argv, *, cwd=None, env=None):
                commands.append(list(argv))
                if argv[:3] == ["git", "fetch", "gitea"]:
                    return subprocess.CompletedProcess(argv, 0, "", "")
                if argv[:4] == ["git", "ls-remote", "--heads", "gitea"]:
                    ref = "refs/heads/main" if argv[4:] == ["refs/heads/main"] else "refs/heads/change/73"
                    return subprocess.CompletedProcess(argv, 0, head + "\t" + ref + "\n", "")
                if argv[:2] in (["git", "fetch"], ["git", "ls-remote"], ["git", "push"]):
                    return subprocess.CompletedProcess(argv, 128, "", "undeclared remote name")
                return subprocess.run(
                    list(argv), cwd=cwd, env=env, check=False, text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )

            broker = HostAccessBroker(
                contract,
                credentials=StaticCredentials(),
                transport=lambda method, url, headers, body: (
                    200, {}, b'{"login":"alphaapp-agent","is_admin":false}'
                ),
                runner=runner,
                invocation_cwd=str(checkout),
            )
            fetched = broker.execute("alphaapp", "git.fetch.main")
            fetched_change = broker.execute(
                "alphaapp", "git.fetch.change", branch="change/73"
            )
            first = broker.execute("alphaapp", "mac.git.bind")
            second = broker.execute("alphaapp", "mac.git.bind")

            self.assertEqual(fetched["remote_name"], "gitea")
            self.assertEqual(fetched_change["remote_name"], "gitea")
            self.assertEqual(first["result"], "updated")
            self.assertEqual(second["result"], "no-op")
            self.assertIn([
                "git", "fetch", "gitea",
                "refs/heads/main:refs/remotes/gitea/main",
            ], commands)
            self.assertIn([
                "git", "fetch", "gitea",
                "refs/heads/change/73:refs/remotes/gitea/change/73",
            ], commands)
            self.assertEqual(self._git(["remote", "get-url", "origin"], cwd=checkout), github)
            self.assertEqual(self._git(["remote", "get-url", "gitea"], cwd=checkout), gitea)
            self.assertEqual(
                self._git([
                    "config", "--local", "--get",
                    f"credential.{gitea}.username",
                ], cwd=checkout),
                "alphaapp-agent",
            )

    def test_remote_fetch_or_push_url_drift_fails_before_credentials(self) -> None:
        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        with tempfile.TemporaryDirectory() as temporary:
            checkout = Path(temporary) / "repo"
            self._git(["init", "-q", "-b", "main", str(checkout)])
            expected = "http://gitea-ci.orb.local:3000/admin/AlphaApp.git"
            self._git(["remote", "add", "origin", "https://github.com/BenQue/AlphaApp.git"], cwd=checkout)
            self._git(["remote", "add", "gitea", expected], cwd=checkout)
            self._git([
                "remote", "set-url", "--add", "--push", "gitea",
                "http://attacker.invalid/admin/AlphaApp.git",
            ], cwd=checkout)
            contract = self._temporary_project_checkout_contract("alphaapp", checkout)
            broker = HostAccessBroker(
                contract,
                credentials=FailIfResolved(),
                invocation_cwd=str(checkout),
            )
            before = self._git(["config", "--local", "--list"], cwd=checkout)
            with self.assertRaises(BrokerError) as caught:
                broker.execute("alphaapp", "git.fetch.main")
            self.assertEqual(caught.exception.code, "TARGET_MISMATCH")
            self.assertEqual(self._git(["config", "--local", "--list"], cwd=checkout), before)

    def test_onboarding_check_combines_access_remote_and_repo_binding(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            checkout = Path(temporary) / "repo"
            self._git(["init", "-q", "-b", "main", str(checkout)])
            remote = "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git"
            self._git(["remote", "add", "origin", remote], cwd=checkout)
            contract = self._temporary_checkout_contract(checkout)
            protection = {
                "enable_push": False,
                "enable_force_push": False,
                "enable_merge_whitelist": True,
                "merge_whitelist_usernames": ["admin"],
                "enable_status_check": True,
                "status_check_contexts": manifest_contexts("aisoft-platform"),
                "required_approvals": 0,
                "block_admin_merge_override": True,
            }

            def transport(method, url, headers, body):
                token = headers["Authorization"].removeprefix("token ")
                if url.endswith("/api/v1/user"):
                    login = "aisoft-platform-manager" if token.startswith("token-manager") else "aisoft-platform-agent"
                    return 200, {}, json.dumps({"login": login, "is_admin": False}).encode()
                if url.endswith("/api/v1/notifications"):
                    scopes = {
                        "token-manager": "read:issue,read:repository,read:user",
                        "token-manager-mutation": "write:issue,write:repository,read:user",
                        "token-agent": "write:issue,write:repository,read:user",
                    }[token]
                    return 403, {}, json.dumps({"message": "token scope=" + scopes}).encode()
                if url.endswith("/collaborators/aisoft-platform-manager/permission"):
                    return 200, {}, b'{"permission":"admin"}'
                if url.endswith("/collaborators/aisoft-platform-agent/permission"):
                    return 200, {}, b'{"permission":"write"}'
                if url.endswith("/branch_protections/main"):
                    return 200, {}, json.dumps(protection).encode()
                raise AssertionError(f"unexpected URL: {url}")

            broker = HostAccessBroker(
                contract,
                credentials=StaticCredentials(),
                transport=transport,
                invocation_cwd=str(checkout),
            )
            broker.execute("aisoft-platform", "mac.git.bind")
            config_before = self._git(["config", "--local", "--list"], cwd=checkout)
            value = broker.execute("aisoft-platform", "host.onboarding.check")
            self.assertEqual(value["status"], "PASS")
            self.assertEqual(value["checkout"]["remote_name"], "origin")
            self.assertEqual(value["checkout"]["remote_url"], remote)
            self.assertEqual(value["checkout"]["binding"], "PASS")
            self.assertEqual(value["access"]["status"], "PASS")
            self.assertEqual(self._git(["config", "--local", "--list"], cwd=checkout), config_before)

            self._git([
                "config", "--local", "--replace-all",
                f"credential.{remote}.username", "wrong-agent",
            ], cwd=checkout)
            with self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", "host.onboarding.check")
            self.assertEqual(caught.exception.code, "ONBOARDING_MISMATCH")

    def test_null_mac_checkout_onboarding_check_is_target_unavailable(self) -> None:
        """`mac_checkout: null` is a complete declaration, not onboarding drift."""

        def transport(method, url, headers, body):
            raise AssertionError("transport must not run")

        self.assertIsNone(self.contract.project("myapp").mac_checkout)
        broker = HostAccessBroker(
            self.contract,
            credentials=StaticCredentials(),
            transport=transport,
        )
        with self.assertRaises(BrokerError) as caught:
            broker.execute("myapp", "host.onboarding.check")
        self.assertEqual(caught.exception.code, "TARGET_UNAVAILABLE")
        self.assertEqual(str(caught.exception), "project has no approved Mac checkout")

    def test_null_mac_checkout_is_decided_before_credentials(self) -> None:
        """The declared absence of a Mac path outranks any credential finding."""

        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        broker = HostAccessBroker(self.contract, credentials=FailIfResolved())
        with self.assertRaises(BrokerError) as caught:
            broker.execute("myapp", "host.onboarding.check")
        self.assertEqual(caught.exception.code, "TARGET_UNAVAILABLE")

    def test_main_force_or_arbitrary_refspec_have_no_push_surface(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            checkout = Path(temporary) / "repo"
            subprocess.run(["git", "init", "-q", checkout], check=True)
            subprocess.run([
                "git", "-C", checkout, "remote", "add", "origin",
                "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git",
            ], check=True)
            contract = self._temporary_checkout_contract(checkout)
            broker = HostAccessBroker(
                contract,
                credentials=StaticCredentials(),
                transport=lambda method, url, headers, body: (
                    200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
                ),
            )
            for branch in ("main", "change/1:main", "+change/1", "change/0"):
                with self.subTest(branch=branch), self.assertRaises(BrokerError):
                    broker.execute("aisoft-platform", "git.push.change", branch=branch)

    def test_push_uses_current_linked_worktree_and_exact_same_change_ref(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary, "change/70")
            commands = []
            value = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, commands)).execute(
                "aisoft-platform", "git.push.change", branch="change/70")
            head = self._git(["rev-parse", "HEAD"], cwd=linked)
            pushes = [argv for argv in commands if argv[:2] == ["git", "push"]]
            self.assertEqual(pushes, [["git", "push", "--porcelain", "origin", head + ":refs/heads/change/70"]])
            self.assertEqual(value["checkout"], os.path.realpath(linked))
            self.assertEqual(value["observed_remote_head"], head)
            self.assertTrue(value["guard_executed"])

    def test_alphaapp_push_uses_manifest_gitea_remote(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            self._git(["remote", "set-url", "origin", "https://github.com/BenQue/AlphaApp.git"], cwd=canonical)
            self._git(["remote", "add", "gitea", "http://gitea-ci.orb.local:3000/admin/AlphaApp.git"], cwd=canonical)
            commands = []
            broker = HostAccessBroker(self._temporary_project_checkout_contract("alphaapp", canonical),
                credentials=StaticCredentials(), transport=lambda *args: (200, {}, b'{"login":"alphaapp-agent","is_admin":false}'),
                runner=self._remote_backed_runner(remote, commands), invocation_cwd=str(linked))
            value = broker.execute("alphaapp", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(value["remote_name"], "gitea")
            self.assertEqual([a[3] for a in commands if a[:2] == ["git", "push"]], ["gitea"])
            self.assertTrue(value["guard_executed"])
            self.assertEqual(self._git(["remote", "get-url", "origin"], cwd=canonical), "https://github.com/BenQue/AlphaApp.git")

    def test_readable_first_push_is_allowed_but_conflicting_remote_name_is_rejected(self):
        branch = "change/70-readable-change-name"
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary, branch)
            commands = []
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, commands))
            first = broker.execute("aisoft-platform", "git.push.change", branch=branch)
            self.assertIsNone(first["previous_head"])
            self.assertTrue(first["guard_executed"])
            base = self._git(["rev-parse", "main"], cwd=canonical)
            self._git(["push", "-q", str(remote), base + ":refs/heads/change/70"], cwd=canonical)
            before = len([a for a in commands if a[:2] == ["git", "push"]])
            with self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", "git.push.change", branch=branch)
            self.assertEqual(caught.exception.code, "CHANGE_NAME_CONFLICT")
            self.assertEqual(before, len([a for a in commands if a[:2] == ["git", "push"]]))

    def test_push_rejects_wrong_common_dir_detached_dirty_and_wrong_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            canonical, linked = self._linked_change_worktree(temporary)
            contract = self._temporary_checkout_contract(canonical)

            def broker_for(cwd: Path):
                return HostAccessBroker(
                    contract,
                    credentials=StaticCredentials(),
                    transport=lambda method, url, headers, body: (
                        200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
                    ),
                    invocation_cwd=str(cwd),
                )

            other = Path(temporary) / "other"
            self._git(["init", "-q", "-b", "change/70", str(other)])
            self._git([
                "remote", "add", "origin",
                "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git",
            ], cwd=other)
            with self.assertRaises(BrokerError) as wrong_repo:
                broker_for(other).execute(
                    "aisoft-platform", "git.push.change", branch="change/70"
                )
            self.assertEqual(wrong_repo.exception.code, "TARGET_MISMATCH")

            (linked / "dirty.txt").write_text("dirty\n")
            with self.assertRaises(BrokerError) as dirty:
                broker_for(linked).execute(
                    "aisoft-platform", "git.push.change", branch="change/70"
                )
            self.assertEqual(dirty.exception.code, "WORKTREE_DIRTY")
            (linked / "dirty.txt").unlink()

            self._git(["checkout", "--detach", "-q"], cwd=linked)
            with self.assertRaises(BrokerError) as detached:
                broker_for(linked).execute(
                    "aisoft-platform", "git.push.change", branch="change/70"
                )
            self.assertEqual(detached.exception.code, "TARGET_MISMATCH")

            self._git(["switch", "-q", "change/70"], cwd=linked)
            with self.assertRaises(BrokerError) as wrong_change:
                broker_for(linked).execute(
                    "aisoft-platform", "git.push.change", branch="change/71"
                )
            self.assertEqual(wrong_change.exception.code, "TARGET_MISMATCH")

    FF_BRANCH = "change/70-broker-ff-regression"

    def _remote_backed_change_worktree(self, temporary: str, branch=None):
        """Build a change worktree whose origin is a real bare repository.

        The manifest pins origin to an http URL, so the remote-URL binding check
        must keep seeing that URL. Only the commands that would go over the
        network are redirected onto the bare repo by ``_remote_backed_runner``,
        which leaves actual Git in charge of ordinary FF and guard semantics.
        """
        branch = branch or self.FF_BRANCH
        remote = Path(temporary) / "remote.git"
        canonical = Path(temporary) / "canonical"
        linked = Path(temporary) / "linked"
        self._git(["init", "-q", "--bare", "-b", "main", str(remote)])
        self._git(["init", "-q", "-b", "main", str(canonical)])
        self._git(["config", "user.name", "Host Broker Test"], cwd=canonical)
        self._git(["config", "user.email", "host-broker@example.invalid"], cwd=canonical)
        (canonical / "README.md").write_text("baseline\n")
        self._git(["add", "README.md"], cwd=canonical)
        self._git(["commit", "-q", "-m", "baseline"], cwd=canonical)
        self._git([
            "remote", "add", "origin",
            "http://gitea-ci.orb.local:3000/admin/aisoft-platform.git",
        ], cwd=canonical)
        self._git([
            "push", "-q", str(remote), "refs/heads/main:refs/heads/main",
        ], cwd=canonical)
        self._git(["update-ref", "refs/remotes/origin/main", "HEAD"], cwd=canonical)
        self._git([
            "worktree", "add", "-q", "-b", branch, str(linked),
        ], cwd=canonical)
        (linked / "change.txt").write_text("change 70\n")
        self._git(["add", "change.txt"], cwd=linked)
        self._git(["commit", "-q", "-m", "change 70"], cwd=linked)
        self._write_git_scope_fixture(linked, branch)
        self._git(["add", "docs"], cwd=linked)
        self._git(["commit", "-q", "-m", "#70 T02: fixture approved scope"], cwd=linked)
        if branch == "change/70":
            base = self._git(["rev-parse", "refs/heads/main"], cwd=canonical)
            self._git(["push", "-q", str(remote), base + ":refs/heads/" + branch], cwd=canonical)
        self._claim(linked, branch)
        return remote, canonical, linked

    def _write_git_scope_fixture(self, linked, branch):
        tail = branch.split("/", 1)[1]
        directory = Path(linked) / "docs/changes" / tail
        directory.mkdir(parents=True)
        slug = tail.split("-", 1)[1] if "-" in tail else None
        summary = "summary-" + slug + "-261006.md" if slug else "00-summary.md"
        spec = "spec-" + slug + "-261006.md" if slug else "01-spec.md"
        (directory / summary).write_text("---\nissue: 70\nbranch: " + branch + "\nstatus: approved\ndocuments:\n  spec: " + spec + "\n---\n")
        paths = ["change.txt", "more.txt", "docs/changes/" + tail + "/" + summary,
                 "docs/changes/" + tail + "/" + spec]
        (directory / spec).write_text("---\nissue: 70\nbranch: " + branch + "\nstatus: approved\ngit_scope:\n"
                                    + "".join("  - " + name + "\n" for name in paths) + "---\n")

    def _remote_backed_runner(self, remote: Path, commands: list, after_ls_remote=None):
        def runner(argv, *, cwd=None, env=None):
            argv = list(argv)
            commands.append(argv)
            if argv[:2] in (["git", "fetch"], ["git", "push"], ["git", "ls-remote"]):
                argv = [str(remote) if token in {"origin", "gitea"} else token for token in argv]
            result = subprocess.run(
                argv, cwd=cwd, env=env, check=False, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            if (after_ls_remote is not None and argv[:2] == ["git", "ls-remote"]
                    and any(token.startswith("refs/heads/change/") for token in argv)):
                after_ls_remote()
            return result

        return runner

    def _remote_backed_broker(self, canonical: Path, linked: Path, runner):
        return HostAccessBroker(
            self._temporary_checkout_contract(canonical),
            credentials=StaticCredentials(),
            transport=lambda method, url, headers, body: (
                200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'
            ),
            runner=runner,
            invocation_cwd=str(linked),
        )

    def _remote_sha(self, remote: Path, branch: str) -> str:
        line = self._git(["ls-remote", "--heads", str(remote), f"refs/heads/{branch}"])
        return line.split("\t")[0] if line else ""

    def _advance_remote_main(self, remote: Path, canonical: Path, message: str) -> None:
        """Simulate a human merging some other Issue's PR into the protected main."""
        (canonical / f"{message}.md").write_text(f"{message}\n")
        self._git(["add", f"{message}.md"], cwd=canonical)
        self._git(["commit", "-q", "-m", message], cwd=canonical)
        self._git([
            "push", "-q", str(remote), "refs/heads/main:refs/heads/main",
        ], cwd=canonical)

    def test_non_ff_rebase_after_main_advance_is_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            commands = []
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, commands))
            first = broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self._advance_remote_main(remote, canonical, "other-issue-merged")
            with self.assertRaises(BrokerError) as stale:
                broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(stale.exception.code, "BASE_BRANCH_STALE")
            self._git(["rebase", "-q", "origin/main"], cwd=linked)
            before = len([a for a in commands if a[:2] == ["git", "push"]])
            with self.assertRaises(BrokerError) as refused:
                broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(refused.exception.code, "NON_FAST_FORWARD")
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), first["pushed_head"])
            self.assertEqual(before, len([a for a in commands if a[:2] == ["git", "push"]]))

    def test_remote_branch_moved_after_exact_ref_read_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            commands: list = []
            broker = self._remote_backed_broker(
                canonical, linked, self._remote_backed_runner(remote, commands)
            )
            broker.execute(
                "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
            )

            intruder = Path(temporary) / "intruder"
            self._git(["clone", "-q", "--branch", self.FF_BRANCH, str(remote), str(intruder)])
            self._git(["config", "user.name", "Someone Else"], cwd=intruder)
            self._git(["config", "user.email", "someone@example.invalid"], cwd=intruder)
            self._git(["commit", "-q", "--allow-empty", "-m", "written by someone else"], cwd=intruder)

            moved: list = []

            def move_remote_branch() -> None:
                if moved:
                    return
                moved.append(True)
                self._git([
                    "push", "-q", str(remote),
                    f"refs/heads/{self.FF_BRANCH}:refs/heads/{self.FF_BRANCH}",
                ], cwd=intruder)

            races: list = []
            racing = self._remote_backed_broker(
                canonical,
                linked,
                self._remote_backed_runner(remote, races, after_ls_remote=move_remote_branch),
            )
            self._git(["commit", "-q", "--allow-empty", "-m", "local follow-up"], cwd=linked)
            with self.assertRaises(BrokerError) as caught:
                racing.execute(
                    "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
                )
            self.assertEqual(caught.exception.code, "REMOTE_BRANCH_MOVED")
            self.assertEqual(
                self._remote_sha(remote, self.FF_BRANCH),
                self._git(["rev-parse", "HEAD"], cwd=intruder),
                "the advertised old-id guard must refuse the other writer",
            )
            self.assertTrue(caught.exception.publication_reference["guard_executed"])
            self.assertFalse(caught.exception.publication_reference["possible_write"])
            self.assertEqual([argv[2] for argv in races if argv[:2] == ["git", "push"]], ["--porcelain"])
            self.assertNotIn("--force", " ".join(token for argv in races for token in argv))

    # ---- #298 single-writer ownership -----------------------------------

    def _owner_marker(self, linked):
        return read_marker(self._git(["rev-parse", "--absolute-git-dir"], cwd=linked))

    def test_push_returns_both_shas_and_records_the_landed_push(self) -> None:
        """AC-4: the caller gets back what it just pushed and what the branch
        pointed at before, so it can compare against the sha it verified."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            broker = self._remote_backed_broker(
                canonical, linked, self._remote_backed_runner(remote, [])
            )

            first = broker.execute(
                "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
            )
            first_head = self._git(["rev-parse", "HEAD"], cwd=linked)
            self.assertEqual(first["pushed_head"], first_head)
            self.assertRegex(first["pushed_head"], r"^[0-9a-f]{40}$")
            self.assertIsNone(
                first["previous_head"], "a branch the remote never had has no previous head"
            )
            self.assertEqual(first["session"], self.OWNER_SESSION)
            self.assertEqual(self._owner_marker(linked).last_push_head, first_head)

            (linked / "more.txt").write_text("more\n")
            self._git(["add", "more.txt"], cwd=linked)
            self._git(["commit", "-q", "-m", "more"], cwd=linked)
            second = broker.execute(
                "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
            )
            self.assertEqual(second["previous_head"], first_head)
            self.assertEqual(
                second["pushed_head"], self._git(["rev-parse", "HEAD"], cwd=linked)
            )
            self.assertEqual(
                self._owner_marker(linked).last_push_head, second["pushed_head"]
            )

    def test_a_failed_push_is_never_recorded_as_landed(self) -> None:
        """A sha in the ledger reads back as 'the remote has this'. Recording a
        push that was refused would make the scan call a rewritten worktree clean."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)

            def runner(argv, *, cwd=None, env=None):
                argv = list(argv)
                if argv[:2] == ["git", "push"]:
                    return subprocess.CompletedProcess(argv, 1, "", "rejected")
                if argv[:2] in (["git", "fetch"], ["git", "ls-remote"]):
                    argv = [str(remote) if token in {"origin", "gitea"} else token for token in argv]
                return subprocess.run(
                    argv, cwd=cwd, env=env, check=False, text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )

            broker = self._remote_backed_broker(canonical, linked, runner)
            with self.assertRaises(BrokerError):
                broker.execute(
                    "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
                )
            self.assertIsNone(self._owner_marker(linked).last_push_head)

    def test_absent_original_ref_cannot_be_adopted_after_guard_refusal(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            claimed = []
            def claim_remote():
                if not claimed:
                    claimed.append(True)
                    self._git(["push", "-q", str(remote), "main:refs/heads/" + self.FF_BRANCH], cwd=canonical)
            commands = []
            racing = self._remote_backed_broker(canonical, linked,
                self._remote_backed_runner(remote, commands, after_ls_remote=claim_remote))
            with self.assertRaises(BrokerError) as first:
                racing.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(first.exception.code, "REMOTE_BRANCH_MOVED")
            self.assertFalse(first.exception.publication_reference["possible_write"])
            owner = self._owner_marker(linked)
            self.assertTrue(owner.original_remote_known)
            self.assertIsNone(owner.original_remote_head)
            self.assertIsNone(owner.last_push_head)
            before = len([a for a in commands if a[:2] == ["git", "push"]])
            with self.assertRaises(BrokerError) as retry:
                racing.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(retry.exception.code, "REMOTE_BRANCH_MOVED")
            self.assertEqual(before, len([a for a in commands if a[:2] == ["git", "push"]]))
            self.assertEqual(self._owner_marker(linked), owner)

    def test_post_push_main_advance_retains_actual_remote_and_ledger(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            base_runner = self._remote_backed_runner(remote, [])
            def runner(argv, **kwargs):
                result = base_runner(argv, **kwargs)
                if argv[:2] == ["git", "push"] and result.returncode == 0:
                    self._advance_remote_main(remote, canonical, "advanced-after-push")
                return result
            broker = self._remote_backed_broker(canonical, linked, runner)
            with self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(caught.exception.code, "BASE_ADVANCED_AFTER_PUSH")
            head = self._git(["rev-parse", "HEAD"], cwd=linked)
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), head)
            self.assertEqual(caught.exception.publication_reference["observed_remote_head"], head)
            self.assertEqual(self._owner_marker(linked).last_push_head, head)

    def test_post_push_marker_failure_preserves_actual_remote_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, []))
            with patch.object(broker_module, "record_push", side_effect=WorktreeOwnerError("WORKTREE_CLAIM_INVALID", "marker unavailable")):
                with self.assertRaises(BrokerError) as caught:
                    broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            head = self._git(["rev-parse", "HEAD"], cwd=linked)
            self.assertEqual(caught.exception.code, "WORKTREE_CLAIM_INVALID")
            self.assertEqual(caught.exception.publication_reference["observed_remote_head"], head)
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), head)
            self.assertIsNone(self._owner_marker(linked).last_push_head)

    def test_noop_rereads_main_and_ref_without_claiming_a_write(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            commands = []
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, commands))
            broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            commands.clear()
            result = broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(result["code"], "NOOP")
            self.assertFalse(result["possible_write"])
            self.assertFalse(result["guard_executed"])
            self.assertFalse(any(a[:2] == ["git", "push"] for a in commands))
            main_reads = [a for a in commands if a[:2] == ["git", "ls-remote"] and a[-1] == "refs/heads/main"]
            change_reads = [a for a in commands if a[:2] == ["git", "ls-remote"] and a[-1].startswith("refs/heads/change/")]
            self.assertGreaterEqual(len(main_reads), 3)
            self.assertGreaterEqual(len(change_reads), 2)

    def test_every_ownership_refusal_has_its_own_code_and_pushes_nothing(self) -> None:
        """AC-2: four distinct refusals, none of them reusing WORKTREE_DIRTY,
        and every one of them decided before a single byte goes to the remote."""
        for label, prepare, expected in (
            (
                "unclaimed",
                lambda linked, git_dir: (git_dir / "aisoft-owner.json").unlink(),
                "WORKTREE_UNCLAIMED",
            ),
            (
                "claim invalid",
                lambda linked, git_dir: (git_dir / "aisoft-owner.json").write_text(
                    "{}", encoding="utf-8"
                ),
                "WORKTREE_CLAIM_INVALID",
            ),
            (
                "another session",
                lambda linked, git_dir: os.environ.__setitem__(
                    SESSION_ENV, "intruder-session"
                ),
                "WORKTREE_OWNER_MISMATCH",
            ),
            (
                "no session id",
                lambda linked, git_dir: os.environ.pop(SESSION_ENV, None),
                "WORKTREE_OWNER_MISMATCH",
            ),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                remote, canonical, linked = self._remote_backed_change_worktree(temporary)
                commands: list = []
                broker = self._remote_backed_broker(
                    canonical, linked, self._remote_backed_runner(remote, commands)
                )
                prepare(linked, Path(
                    self._git(["rev-parse", "--absolute-git-dir"], cwd=linked)
                ))
                with self.assertRaises(BrokerError) as caught:
                    broker.execute(
                        "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
                    )
                self.assertEqual(caught.exception.code, expected)
                self.assertNotEqual(caught.exception.code, "WORKTREE_DIRTY")
                self.assertEqual(
                    [argv for argv in commands if argv[:2] == ["git", "push"]],
                    [],
                    "an ownership refusal must happen before anything reaches the remote",
                )
                self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")
                os.environ[SESSION_ENV] = self.OWNER_SESSION

    def test_a_second_session_cannot_push_from_the_worktree_it_wandered_into(self) -> None:
        """AC-5: the AlphaApp #96 shape. B rebases inside A's worktree — none of
        that reaches the broker — and then tries to push it as itself."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            commands: list = []
            broker = self._remote_backed_broker(
                canonical, linked, self._remote_backed_runner(remote, commands)
            )
            owner_head = broker.execute(
                "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
            )["pushed_head"]

            # B walks in: a plain local rebase, invisible to the platform.
            self._advance_remote_main(remote, canonical, "another-issue")
            self._git(["fetch", "-q", str(remote), "refs/heads/main:refs/remotes/origin/main"], cwd=canonical)
            self._git(["rebase", "-q", "refs/remotes/origin/main"], cwd=linked)
            rewritten = self._git(["rev-parse", "HEAD"], cwd=linked)
            self.assertNotEqual(rewritten, owner_head)

            os.environ[SESSION_ENV] = "intruder-session"
            with self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
                )
            self.assertEqual(caught.exception.code, "WORKTREE_OWNER_MISMATCH")
            self.assertEqual(
                self._remote_sha(remote, self.FF_BRANCH),
                owner_head,
                "the remote must still hold exactly what the owner pushed",
            )
            os.environ[SESSION_ENV] = self.OWNER_SESSION

    def test_foreign_rewrite_is_refused_even_when_the_caller_is_owner(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, []))
            first = broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self._advance_remote_main(remote, canonical, "someone-elses-merge")
            broker.execute("aisoft-platform", "git.fetch.main")
            self._git(["rebase", "-q", "origin/main"], cwd=linked)
            with self.assertRaises(BrokerError) as refused:
                broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(refused.exception.code, "NON_FAST_FORWARD")
            self.assertEqual(self._owner_marker(linked).last_push_head, first["pushed_head"])
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), first["pushed_head"])

    def _canonical_remote_fixture(self, temporary):
        import hashlib
        from aisoft_main_integration import TemplateScopeContext
        # Resolve macOS's /var symlink; canonical manifests reject linked parents.
        temporary = str(Path(temporary).resolve())
        remote, canonical, linked = self._remote_backed_change_worktree(temporary)
        directory = linked / ("docs/changes/" + self.FF_BRANCH.split("/", 1)[1])
        summary = next(directory.glob("summary-*.md"))
        spec = next(directory.glob("spec-*.md"))
        summary.write_text(summary.read_text().replace("status: approved\n",
            "status: approved\ncreated: 2026-10-06\npr_url: ''\nrequired_docs:\n  - summary\n  - spec\n"
            "gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/70\n").replace(
            "documents:\n", "documents:\n  summary: " + summary.name + "\n"))
        spec.write_text(spec.read_text().replace("status: approved\n", "status: approved\ncreated: 2026-10-06\n"))
        templates = tuple("docs/changes/_template/" + role + ".md"
                          for role in ("summary", "spec", "plan", "verification"))
        spec.write_text(spec.read_text().replace("git_scope:\n",
            "git_scope:\n" + "".join("  - " + p + "\n" for p in templates)))
        for path in templates:
            target = linked / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / "templates/docs/changes/_template" / target.name).read_bytes())
        self._git(["add", "docs"], cwd=linked)
        self._git(["commit", "-q", "-m", "#70 T03: approved canonical fixture"], cwd=linked)
        public = Path(temporary) / "canonical-context.json"
        public.write_text('{"fixture":true}\n')
        context = TemplateScopeContext("http://gitea-ci.orb.local:3000/admin/aisoft-platform", True,
                                     ((public, hashlib.sha256(public.read_bytes()).hexdigest()),))
        commands = []
        broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, commands))
        return remote, canonical, linked, broker, context, commands, spec, templates

    def test_canonical_broker_rejects_holder_unapproved_history_and_context_drift_without_push(self):
        from dataclasses import replace
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked, broker, context, commands, spec, templates = self._canonical_remote_fixture(temporary)
            for selected, expected in ((replace(context, holder=False), "SCOPE_DENIED"), (None, "BROKER_SURFACE_GAP")):
                with patch("aisoft_host_access.broker.template_scope_context", return_value=selected):
                    with self.assertRaises(BrokerError) as refused:
                        broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
                    self.assertEqual(refused.exception.code, expected)
                    self.assertFalse(any(a[:2] == ["git", "push"] for a in commands))
            with patch("aisoft_host_access.broker.template_scope_context", return_value=context):
                text = spec.read_text()
                spec.write_text(text.replace("  - " + templates[0] + "\n", ""))
                self._git(["add", "docs"], cwd=linked)
                self._git(["commit", "-q", "-m", "#70 T03: omit actual template history"], cwd=linked)
                with self.assertRaises(BrokerError) as refused:
                    broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
                self.assertEqual(refused.exception.code, "SCOPE_DENIED")
                self.assertFalse(any(a[:2] == ["git", "push"] for a in commands))
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")

    def test_canonical_post_transport_policy_drift_preserves_actual_publication_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked, broker, context, commands, spec, templates = self._canonical_remote_fixture(temporary)
            original_runner = broker.runner
            def drift(argv, **kwargs):
                result = original_runner(argv, **kwargs)
                if list(argv)[:2] == ["git", "push"]:
                    context.fingerprints[0][0].write_text("changed during transport\n")
                return result
            broker.runner = drift
            with patch("aisoft_host_access.broker.template_scope_context", return_value=context):
                with self.assertRaises(BrokerError) as refused:
                    broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
                self.assertEqual(refused.exception.code, "BROKER_SURFACE_GAP")
                actual = self._remote_sha(remote, self.FF_BRANCH)
                self.assertEqual(refused.exception.publication_reference["observed_remote_head"], actual)
                self.assertTrue(refused.exception.publication_reference["possible_write"])
                self.assertEqual(self._owner_marker(linked).last_push_head, actual)

    def test_stale_base_branch_is_rejected_before_the_push_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            self._advance_remote_main(remote, canonical, "merged-elsewhere")
            commands: list = []
            broker = self._remote_backed_broker(
                canonical, linked, self._remote_backed_runner(remote, commands)
            )
            with self.assertRaises(BrokerError) as caught:
                broker.execute(
                    "aisoft-platform", "git.push.change", branch=self.FF_BRANCH
                )
            self.assertEqual(caught.exception.code, "BASE_BRANCH_STALE")
            self.assertEqual([argv for argv in commands if argv[:2] == ["git", "push"]], [])
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")

    def test_merge_with_extra_content_is_refused_before_push(self):
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary)
            self._advance_remote_main(remote, canonical, "merged-elsewhere")
            self._git(["fetch", "-q", str(remote), "refs/heads/main:refs/remotes/origin/main"], cwd=linked)
            first = self._git(["rev-parse", "HEAD"], cwd=linked)
            main = self._git(["rev-parse", "origin/main"], cwd=linked)
            self._git(["merge", "-q", "--no-ff", "-m", "merge main", main], cwd=linked)
            (linked / "injected.txt").write_text("extra merge content\n")
            self._git(["add", "injected.txt"], cwd=linked)
            tree = self._git(["write-tree"], cwd=linked)
            forged = self._git(["commit-tree", tree, "-p", first, "-p", main, "-m", "#70 forged merge"], cwd=linked)
            self._git(["update-ref", "refs/heads/" + self.FF_BRANCH, forged], cwd=linked)
            self.assertEqual(self._git(["status", "--porcelain"], cwd=linked), "")
            commands = []
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, commands))
            with self.assertRaises(BrokerError) as refused:
                broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(refused.exception.code, "MERGE_TREE_DENIED")
            self.assertEqual([a for a in commands if a[:2] == ["git", "push"]], [])

    # ---- #483 push of one expected head ----------------------------------

    EXPECTED_PUSH = "git.push.change.expected"

    def _expected_push_fixture(self, temporary, *, runner=None):
        """A change worktree holding two legitimate commits: H0, then X on top.

        The worktree sits at H0. Credential resolutions, HTTP requests and Git
        subprocesses are counted where they leave the broker.
        """
        remote, canonical, linked = self._remote_backed_change_worktree(temporary)
        h0 = self._git(["rev-parse", "HEAD"], cwd=linked)
        (linked / "more.txt").write_text("more\n")
        self._git(["add", "more.txt"], cwd=linked)
        self._git(["commit", "-q", "-m", "#70 T02: another legitimate commit"], cwd=linked)
        x = self._git(["rev-parse", "HEAD"], cwd=linked)
        self._put_head(linked, h0)
        seen = {"credentials": 0, "requests": 0, "commands": []}

        class CountingCredentials(StaticCredentials):
            def resolve(self, project, operation):
                seen["credentials"] += 1
                return super().resolve(project, operation)

        def transport(method, url, headers, body):
            seen["requests"] += 1
            return 200, {}, b'{"login":"aisoft-platform-agent","is_admin":false}'

        base = self._remote_backed_runner(remote, seen["commands"])
        broker = HostAccessBroker(
            self._temporary_checkout_contract(canonical), credentials=CountingCredentials(),
            transport=transport, invocation_cwd=str(linked),
            runner=(lambda argv, **kwargs: runner(base, linked, x, argv, **kwargs)) if runner else base,
        )
        return remote, canonical, linked, broker, seen, h0, x

    def _put_head(self, linked, sha) -> None:
        self._git(["checkout", "-q", "-B", self.FF_BRANCH, sha], cwd=linked)

    def _expected_push(self, broker, sha, branch=None):
        branch = branch or self.FF_BRANCH
        return broker.execute("aisoft-platform", self.EXPECTED_PUSH, branch=branch, sha=sha,
                              exact=self._exact(branch, sha))

    def _exact(self, branch, sha):
        return ExactPushRequest(["--project", "aisoft-platform", "--operation", self.EXPECTED_PUSH,
                                 "--branch", branch, "--sha", sha], project_argument=True)

    def _refused_expected_push(self, broker, code, sha, branch=None):
        with self.assertRaises(BrokerError) as caught:
            self._expected_push(broker, sha, branch)
        self.assertEqual(caught.exception.code, code, str(caught.exception))
        return caught.exception

    def _pushes(self, seen):
        return [argv for argv in seen["commands"] if argv[:2] == ["git", "push"]]

    def assertNothingLeftTheBroker(self, seen, remote) -> None:
        self.assertEqual(seen["credentials"], 0, "credentials were resolved")
        self.assertEqual(seen["requests"], 0, "an HTTP request was sent")
        self.assertEqual([argv for argv in seen["commands"]
                          if argv[:2] in (["git", "fetch"], ["git", "ls-remote"], ["git", "push"])], [],
                         "a Git network command ran")
        self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "", "the remote changed")

    def test_expected_push_refuses_another_legitimate_local_head(self) -> None:
        """S01: HEAD and the exact branch agree with each other but not with sha."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, linked, broker, seen, h0, x = self._expected_push_fixture(temporary)
            self._put_head(linked, x)
            error = self._refused_expected_push(broker, "EXPECTED_HEAD_MISMATCH", h0)
            self.assertIn(h0, str(error))
            self.assertIn(x, str(error))
            self.assertNothingLeftTheBroker(seen, remote)

    def test_expected_push_control_for_the_other_head_is_publishable(self) -> None:
        """S01 control: X passes every later check, so only the expectation stops it."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, linked, broker, _seen, _h0, x = self._expected_push_fixture(temporary)
            self._put_head(linked, x)
            self.assertEqual(self._expected_push(broker, x)["code"], "PUBLISHED")
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), x)

    @staticmethod
    def _branch_reads_x(base, _linked, x, argv, **kwargs):
        """HEAD reads H0 while the exact branch already reads X."""
        if list(argv) == ["git", "rev-parse", "refs/heads/" + HostAccessBrokerTests.FF_BRANCH]:
            return subprocess.CompletedProcess(argv, 0, x + "\n", "")
        return base(argv, **kwargs)

    def test_expected_push_refuses_when_only_the_exact_branch_differs(self) -> None:
        """S02: the value read from the branch is named, not hidden by HEAD."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, _linked, broker, seen, h0, x = self._expected_push_fixture(
                temporary, runner=self._branch_reads_x)
            error = self._refused_expected_push(broker, "EXPECTED_HEAD_MISMATCH", h0)
            self.assertIn(h0, str(error))
            self.assertIn(x, str(error))
            self.assertNothingLeftTheBroker(seen, remote)

    def test_expected_push_never_tells_a_non_owner_about_local_heads(self) -> None:
        """S03: ownership is decided first, whatever the local heads are."""
        for label, session in (("another session", "intruder-session"), ("no session", None)):
            for runner in (None, self._branch_reads_x):
                with self.subTest(label, diverged=runner is not None), \
                        tempfile.TemporaryDirectory() as temporary:
                    remote, _canonical, _linked, broker, seen, h0, x = self._expected_push_fixture(
                        temporary, runner=runner)
                    with patch.dict(os.environ):
                        os.environ.pop(SESSION_ENV, None)
                        if session:
                            os.environ[SESSION_ENV] = session
                        for sha in ("a" * 40, h0):
                            error = self._refused_expected_push(broker, "WORKTREE_OWNER_MISMATCH", sha)
                            self.assertNotIn(h0, str(error))
                            self.assertNotIn(x, str(error))
                    self.assertNothingLeftTheBroker(seen, remote)

    def test_expected_push_first_and_second_publication_receipts(self) -> None:
        """S04, S05."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, linked, broker, seen, h0, x = self._expected_push_fixture(temporary)
            for sha, previous in ((h0, None), (x, h0)):
                self._put_head(linked, sha)
                value = self._expected_push(broker, sha)
                self.assertEqual(value["code"], "PUBLISHED")
                self.assertEqual(value["write_status"], "PUBLISHED")
                self.assertEqual(value["operation"], self.EXPECTED_PUSH)
                self.assertEqual(value["branch"], self.FF_BRANCH)
                self.assertEqual([value[key] for key in (
                    "expected_head", "head", "pushed_head", "observed_remote_head")], [sha] * 4)
                self.assertEqual(value["previous_head"], previous)
                self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), sha)
                self.assertEqual(self._owner_marker(linked).last_push_head, sha)
            self.assertEqual([argv[-1] for argv in self._pushes(seen)],
                             [sha + ":refs/heads/" + self.FF_BRANCH for sha in (h0, x)])

    def test_large_scopes_on_both_push_operations(self):
        for operation in ("git.push.change", self.EXPECTED_PUSH):
            for count in (512, 513):
                with self.subTest(operation=operation, count=count), tempfile.TemporaryDirectory() as temp:
                    remote, _, linked, broker, seen, _, _ = self._expected_push_fixture(temp)
                    spec = next((linked / "docs/changes" / self.FF_BRANCH[7:]).glob("spec-*.md"))
                    contents = spec.read_text().split("\n---\n")[0]
                    extra = "".join(f"\n  - src/{i}" for i in range(count - 4))
                    old = "".join(f"\n  - old/{i}" for i in range(512))
                    spec.write_text(contents + extra + "\ngit_history_paths:" + old + "\n---\n")
                    self._git(["commit", "-qam", "#70 expand scope"], cwd=linked)

                    def push(head):
                        if operation == self.EXPECTED_PUSH:
                            return self._expected_push(broker, head)
                        return broker.execute("aisoft-platform", operation, branch=self.FF_BRANCH)

                    sha = self._git(["rev-parse", "HEAD"], cwd=linked)
                    if count == 513:
                        if operation == self.EXPECTED_PUSH:
                            self.assertPushFacts(broker, sha, self._facts(
                                sha, "local", "SCOPE_UNKNOWN", "NOT_ATTEMPTED", known=True))
                        else:
                            with self.assertRaises(BrokerError) as caught:
                                push(sha)
                            self.assertEqual(caught.exception.code, "SCOPE_UNKNOWN")
                        self.assertFalse(self._owner_marker(linked).original_remote_known)
                        self.assertIsNone(self._owner_marker(linked).last_push_head)
                        self.assertEqual(self._pushes(seen), [])
                        continue
                    for i in range(2):
                        if i:
                            (linked / "more.txt").write_text("second")
                            self._git(["add", "more.txt"], cwd=linked)
                            self._git(["commit", "-qm", "#70 second"], cwd=linked)
                            sha = self._git(["rev-parse", "HEAD"], cwd=linked)
                        self.assertEqual(push(sha)["pushed_head"], sha)
                        self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), sha)
                        self.assertEqual(len(self._pushes(seen)), 1)
                        seen["commands"].clear()
                        noop = push(sha)
                        self.assertEqual(noop["write_status"], "NOOP")
                        self.assertFalse(noop["possible_write"] or noop["guard_executed"])
                        self.assertEqual(self._pushes(seen), [])
                        self.assertEqual(sum(cmd[:2] == ["git", "fsck"] for cmd in seen["commands"]), 2)
                        self.assertEqual(self._owner_marker(linked).last_push_head, sha)

    def test_expected_push_receipt_is_the_old_receipt_plus_two_fields(self) -> None:
        receipts = {}
        for name in ("git.push.change", self.EXPECTED_PUSH):
            with tempfile.TemporaryDirectory() as temporary:
                *_rest, broker, _seen, h0, _x = self._expected_push_fixture(temporary)
                extra = ({"sha": h0, "exact": self._exact(self.FF_BRANCH, h0)}
                         if name == self.EXPECTED_PUSH else {})
                receipts[name] = broker.execute("aisoft-platform", name, branch=self.FF_BRANCH, **extra)
        self.assertEqual(set(receipts[self.EXPECTED_PUSH]) - set(receipts["git.push.change"]),
                         {"branch", "expected_head"})
        self.assertLessEqual(set(receipts["git.push.change"]), set(receipts[self.EXPECTED_PUSH]))

    def test_expected_push_of_the_remote_head_is_a_noop(self) -> None:
        """S06, matching ledger."""
        with tempfile.TemporaryDirectory() as temporary:
            _remote, _canonical, _linked, broker, seen, h0, _x = self._expected_push_fixture(temporary)
            self._expected_push(broker, h0)
            seen["commands"].clear()
            value = self._expected_push(broker, h0)
            self.assertEqual((value["code"], value["write_status"]), ("NOOP", "NOOP"))
            self.assertEqual([value[key] for key in (
                "previous_head", "expected_head", "head", "pushed_head", "observed_remote_head")], [h0] * 5)
            self.assertIs(value["possible_write"], False)
            self.assertIs(value["guard_executed"], False)
            self.assertEqual(self._pushes(seen), [])

    def test_expected_push_refuses_a_remote_that_disagrees_with_the_ledger(self) -> None:
        """S06, mismatching ledger: the remote already holds sha, the ledger says X."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, linked, broker, seen, h0, x = self._expected_push_fixture(temporary)
            self._expected_push(broker, h0)
            record_push(self._git(["rev-parse", "--absolute-git-dir"], cwd=linked), head=x)
            seen["commands"].clear()
            self._refused_expected_push(broker, "REMOTE_BRANCH_MOVED", h0)
            self.assertEqual(self._pushes(seen), [])
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), h0)

    def test_expected_push_stops_when_the_local_head_moves_after_the_check(self) -> None:
        """S07: three points in time; X is never sent and a real write is reported."""
        def moves_at(command, *, after):
            moved = []

            def runner(base, linked, x, argv, **kwargs):
                hit = list(argv)[:2] == command and not moved
                if hit:
                    moved.append(True)
                if hit and not after:
                    self._put_head(linked, x)
                result = base(argv, **kwargs)
                if hit and after:
                    self._put_head(linked, x)
                return result
            return runner

        for label, runner, pushes, status in (
            ("before the main check", moves_at(["git", "fetch"], after=False), 0, None),
            ("while the guard runs", moves_at(["git", "push"], after=False), 1, "REFUSED"),
            ("after the push returned", moves_at(["git", "push"], after=True), 1, "PUBLISHED"),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                remote, _canonical, linked, broker, seen, h0, x = self._expected_push_fixture(
                    temporary, runner=runner)
                error = self._refused_expected_push(broker, "HEAD_MOVED", h0)
                self.assertEqual(self._git(["rev-parse", "HEAD"], cwd=linked), x)
                self.assertEqual([argv[-1] for argv in self._pushes(seen)],
                                 [h0 + ":refs/heads/" + self.FF_BRANCH] * pushes)
                receipt = error.publication_reference
                if status is None:
                    self.assertIsNone(receipt)
                else:
                    self.assertEqual(receipt["write_status"], status)
                    self.assertIs(receipt["possible_write"], status == "PUBLISHED")
                    self.assertEqual(receipt["head"], h0)
                published = h0 if status == "PUBLISHED" else ""
                self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), published)
                self.assertEqual(self._owner_marker(linked).last_push_head, published or None)

    def test_expected_push_refuses_malformed_arguments_first(self) -> None:
        """S08, plus the branch format; the received value is never echoed."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, _linked, broker, seen, h0, _x = self._expected_push_fixture(temporary)
            for sha in (h0[:12], h0.upper() if h0.upper() != h0 else "A" * 40, "0" * 40, "",
                        h0 + "\n", " " + h0, "HEAD"):
                with self.subTest(sha=sha):
                    error = self._refused_expected_push(broker, "ARGUMENT_INVALID", sha)
                    if sha:
                        self.assertNotIn(sha, str(error))
            for branch in ("main", "change/0", "change/70:main", "+change/70"):
                with self.subTest(branch=branch):
                    error = self._refused_expected_push(broker, "ARGUMENT_INVALID", h0, branch)
                    self.assertNotIn(branch, str(error))
            for arguments in ({"branch": self.FF_BRANCH}, {"sha": h0},
                              {"branch": self.FF_BRANCH, "sha": h0, "number": 70}):
                with self.subTest(arguments=sorted(arguments)), self.assertRaises(BrokerError) as caught:
                    broker.execute("aisoft-platform", self.EXPECTED_PUSH, **arguments)
                self.assertEqual(caught.exception.code, "ARGUMENT_MISMATCH")
            self.assertEqual(seen["commands"], [])
            self.assertNothingLeftTheBroker(seen, remote)

    def test_expected_push_refuses_a_sha_that_is_not_the_local_commit(self) -> None:
        """S09: well formed, but absent, a tag object or a tree."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, linked, broker, seen, h0, _x = self._expected_push_fixture(temporary)
            self._git(["tag", "-a", "-m", "fixture", "fixture-tag", h0], cwd=linked)
            for label, sha in (("absent", "a" * 40),
                               ("tag", self._git(["rev-parse", "refs/tags/fixture-tag"], cwd=linked)),
                               ("tree", self._git(["rev-parse", h0 + "^{tree}"], cwd=linked))):
                with self.subTest(label):
                    self._refused_expected_push(broker, "EXPECTED_HEAD_MISMATCH", sha)
            self.assertNothingLeftTheBroker(seen, remote)

    EXPECTED_ARGV = ("--project", "aisoft-platform", "--operation", "git.push.change.expected",
                     "--branch", "change/70-broker-ff-regression", "--sha", "b" * 40)

    def _site_cli(self, *argv):
        """Run the site entry with the executor replaced; return what reached it."""
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(HostAccessBroker, "execute", return_value={"status": "PASS"}) as execute, \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = host_access_cli_main(["--access-manifest", str(ACCESS), "--governance-manifest",
                                         str(GOVERNANCE), "broker", *argv])
        return code, stdout.getvalue(), stderr.getvalue(), execute

    def assertSiteRefuses(self, *argv) -> None:
        code, stdout, stderr, execute = self._site_cli(*argv)
        execute.assert_not_called()
        self.assertEqual((code, stdout), (20, ""))
        value = json.loads(stderr)
        self.assertEqual(set(value), {"status", "code", "message", "push"})
        self.assertEqual((value["status"], value["code"]), ("BLOCKED_EXTERNAL", "ARGUMENT_MISMATCH"))
        self.assertNotIn("b" * 40, value["message"])
        push = value["push"]
        self.assertIn(push.pop("branch"), (None, self.FF_BRANCH))
        self.assertIn(push.pop("expected_head"), (None, "b" * 40))
        self.assertEqual(push, {
            "operation": self.EXPECTED_PUSH, "possible_write": False, "write_status": "NOT_ATTEMPTED",
            "first_error": {"stage": "arguments", "code": "ARGUMENT_MISMATCH"},
            "remote_known": False, "observed_remote_head": None,
            "ledger": {"status": "NOT_ATTEMPTED", "code": None}})

    def test_cli_expected_push_accepts_exact_arguments_in_both_spellings(self) -> None:
        pairs = list(zip(self.EXPECTED_ARGV[::2], self.EXPECTED_ARGV[1::2]))
        for argv in (self.EXPECTED_ARGV, [name + "=" + value for name, value in pairs],
                     [token for pair in reversed(pairs) for token in pair]):
            with self.subTest(argv=argv[0]):
                code, _stdout, stderr, execute = self._site_cli(*argv)
                self.assertEqual((code, stderr), (0, ""))
                self.assertEqual(execute.call_args.args, ("aisoft-platform", self.EXPECTED_PUSH))
                supplied = {key: value for key, value in execute.call_args.kwargs.items() if value is not None}
                self.assertIsInstance(supplied.pop("exact"), ExactPushRequest)
                self.assertEqual(supplied, {"branch": self.FF_BRANCH, "sha": "b" * 40})

    def test_cli_expected_push_refuses_a_repeated_argument(self) -> None:
        """S10, given twice: the later value is the right one, and still nothing runs."""
        for name, wrong, right in (("--sha", "c" * 40, "b" * 40),
                                   ("--branch", "change/71-other-change", self.FF_BRANCH)):
            rest = [token for pair in zip(self.EXPECTED_ARGV[::2], self.EXPECTED_ARGV[1::2])
                    if pair[0] != name for token in pair]
            for first in ([name, wrong], [name + "=" + wrong]):
                for second in ([name, right], [name + "=" + right]):
                    with self.subTest(name=name, first=len(first), second=len(second)):
                        self.assertSiteRefuses(*rest, *first, *second)

    def test_cli_expected_push_refuses_abbreviated_extra_and_missing_arguments(self) -> None:
        """S10, the other cases."""
        argv = list(self.EXPECTED_ARGV)
        for name, short in (("--project", "--pro"), ("--operation", "--op"), ("--operation", "--o"),
                            ("--branch", "--br"), ("--sha", "--sh")):
            index = argv.index(name)
            value = argv[index + 1]
            rest = argv[:index] + argv[index + 2:]
            for spelled in ([short, value], [short + "=" + value]):
                with self.subTest(short=short, spelled=len(spelled)):
                    self.assertSiteRefuses(*rest, *spelled)
                    self.assertSiteRefuses(*spelled, *rest)
        for extra in (["--issue", "70"], ["--issue=70"], ["--title", "x"], ["--unknown", "x"],
                      ["--unknown=x"], ["stray"], ["--"], ["-h"], ["--sha"]):
            with self.subTest(extra=extra):
                self.assertSiteRefuses(*argv, *extra)
        for name in ("--project", "--branch", "--sha"):
            index = argv.index(name)
            with self.subTest(missing=name):
                self.assertSiteRefuses(*argv[:index], *argv[index + 2:])
                self.assertSiteRefuses(*argv[:index], *argv[index + 2:], name)

    def test_cli_expected_push_refuses_mixing_with_another_operation(self) -> None:
        """S11: each order carries exactly what the operation named last accepts."""
        old, new = "git.push.change", self.EXPECTED_PUSH
        project = ["--project", "aisoft-platform", "--branch", self.FF_BRANCH]
        for spell in (lambda value: ["--operation", value], lambda value: ["--operation=" + value],
                      lambda value: ["--op", value], lambda value: ["--o=" + value]):
            with self.subTest(spelling=spell("X"), order="new then old"):
                self.assertSiteRefuses(*spell(new), *spell(old), *project)
            with self.subTest(spelling=spell("X"), order="old then new"):
                self.assertSiteRefuses(*spell(old), *spell(new), *project, "--sha", "b" * 40)

    def test_cli_leaves_every_other_operation_on_the_lenient_parser(self) -> None:
        """S11: repeated old arguments keep the last value, and text equal to the
        new operation name is text."""
        new, project = self.EXPECTED_PUSH, ["--project", "aisoft-platform"]
        cases = (
            (["--operation", "git.push.change", "--branch", "change/71-other-change",
              "--branch", self.FF_BRANCH], "git.push.change", {"branch": self.FF_BRANCH}),
            (["--op", "gitea.issue.read", "--operation=git.push.change", "--br", self.FF_BRANCH],
             "git.push.change", {"branch": self.FF_BRANCH}),
            (["--operation", "gitea.issue.comment", "--number", "7", "--comment", new],
             "gitea.issue.comment", {"number": 7, "comment": new}),
            (["--operation", "gitea.pull.create", "--issue", "7", "--title", new, "--body=" + new],
             "gitea.pull.create", {"issue": 7, "title": new, "body": new}),
            (["--operation", "gitea.pull.create", "--issue", "7", "--title", "t",
              "--body", "--operation " + new],
             "gitea.pull.create", {"issue": 7, "title": "t", "body": "--operation " + new}),
            (["--operation", "gitea.pull.create", "--issue", "7", "--title", "t",
              "--body=--operation=" + new],
             "gitea.pull.create", {"issue": 7, "title": "t", "body": "--operation=" + new}),
        )
        for argv, operation, expected in cases:
            with self.subTest(argv=argv):
                code, _stdout, stderr, execute = self._site_cli(*project, *argv)
                self.assertEqual((code, stderr), (0, ""))
                self.assertEqual(execute.call_args.args, ("aisoft-platform", operation))
                supplied = {key: value for key, value in execute.call_args.kwargs.items() if value is not None}
                self.assertEqual(supplied, expected)

    # ---- #483 failure facts of the expected-head push --------------------

    SECRETS = ("fake0token0value0483", "FAKE_ENV=visible", "git push --porcelain fake-argv",
               "/Users/someone/fake/path")

    def _facts(self, h0, stage, code, write, *, known=False, remote=None,
               ledger="NOT_ATTEMPTED", ledger_code=None):
        return {
            "operation": self.EXPECTED_PUSH, "branch": self.FF_BRANCH, "expected_head": h0,
            "first_error": {"stage": stage, "code": code},
            "possible_write": write in {"UNKNOWN", "PUBLISHED"}, "write_status": write,
            "remote_known": known, "observed_remote_head": remote,
            "ledger": {"status": ledger, "code": ledger_code},
        }

    def assertPushFacts(self, broker, h0, expected) -> BrokerError:
        error = self._refused_expected_push(broker, expected["first_error"]["code"], h0)
        self.assertEqual(error.push, expected)
        return error

    @staticmethod
    def _faults(*, lost_reply=False, tips=(), before_push=None, after_push=None, change=None):
        """Let real Git run, then falsify what the broker sees of it.

        tips answers the reads of the change ref that follow the push, one by
        one: "fail", "x", None for an absent ref, or "real".
        """
        pending, state = list(tips), {"pushed": False, "changes": 0}

        def runner(base, linked, x, argv, **kwargs):
            argv = list(argv)
            if argv[:2] == ["git", "push"]:
                if before_push:
                    before_push(linked, x)
                result = base(argv, **kwargs)
                state["pushed"] = True
                if after_push:
                    after_push(linked, x)
                if lost_reply:
                    return subprocess.CompletedProcess(argv, 1, result.stdout, " ".join(
                        HostAccessBrokerTests.SECRETS))
                return result
            reads_change = argv[:2] == ["git", "ls-remote"] and argv[-1].startswith("refs/heads/change/")
            if reads_change and state["pushed"] and pending:
                tip = pending.pop(0)
                if tip == "fail":
                    return subprocess.CompletedProcess(argv, 128, "", HostAccessBrokerTests.SECRETS[0])
                if tip != "real":
                    line = "" if tip is None else x + "\trefs/heads/" + HostAccessBrokerTests.FF_BRANCH + "\n"
                    return subprocess.CompletedProcess(argv, 0, line, "")
            result = base(argv, **kwargs)
            if reads_change:
                state["changes"] += 1
            return change(state, linked, argv, result) if change else result
        return runner

    def _ledger_fault(self, kind, *, pin=False):
        """Fail the marker write itself, for the publication or for the first pin."""
        real = owner_module.write_marker

        def write(git_dir, marker):
            if (marker.last_push_head is None) is not pin:
                return real(git_dir, marker)
            if kind == "typed":
                raise WorktreeOwnerError("WORKTREE_CLAIM_INVALID", " ".join(self.SECRETS))
            if kind == "written":
                real(git_dir, marker)
            if kind == "unreadable":
                owner_module.marker_path(git_dir).write_text("{")
            if kind == "permission":
                raise PermissionError(13, "Permission denied", self.SECRETS[3])
            raise OSError(28, "No space left on device", self.SECRETS[3])
        return patch.object(owner_module, "write_marker", write)

    def _failing_guard_cleanup(self):
        real = tempfile.TemporaryDirectory

        class Failing(real):
            def cleanup(inner):
                super().cleanup()
                if os.path.basename(inner.name).startswith("aisoft-pre-push-"):
                    raise OSError(16, "Resource busy", inner.name)
        return patch.object(integration_module.tempfile, "TemporaryDirectory", Failing)

    def test_push_facts_keep_transport_remote_and_ledger_apart(self) -> None:
        """S12: the push errored, the remote holds the target, the ledger write failed."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, linked, broker, _seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(lost_reply=True))
            with self._ledger_fault("typed"):
                self.assertPushFacts(broker, h0, self._facts(
                    h0, "transport", "REMOTE_BRANCH_MOVED", "UNKNOWN", known=True, remote=h0,
                    ledger="FAILED", ledger_code="WORKTREE_CLAIM_INVALID"))
            self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), h0)
            self.assertIsNone(self._owner_marker(linked).last_push_head)

    def _run_site_cli(self, broker, *argv):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(cli_module, "HostAccessBroker", lambda _contract, **_options: broker), \
                redirect_stdout(stdout), redirect_stderr(stderr):
            code = host_access_cli_main(["--access-manifest", str(ACCESS), "--governance-manifest",
                                         str(GOVERNANCE), "broker", "--project", "aisoft-platform", *argv])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_site_cli_prints_the_push_facts(self) -> None:
        """S13, site entry."""
        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(lost_reply=True))
            with self._ledger_fault("typed"):
                code, stdout, stderr = self._run_site_cli(
                    broker, "--operation", self.EXPECTED_PUSH, "--branch", self.FF_BRANCH, "--sha", h0)
        self.assertEqual((code, stdout), (20, ""))
        value = json.loads(stderr)
        self.assertEqual(set(value), {"status", "code", "message", "push"})
        self.assertEqual((value["status"], value["code"]), ("BLOCKED_EXTERNAL", "REMOTE_BRANCH_MOVED"))
        self.assertEqual(value["push"], self._facts(
            h0, "transport", "REMOTE_BRANCH_MOVED", "UNKNOWN", known=True, remote=h0,
            ledger="FAILED", ledger_code="WORKTREE_CLAIM_INVALID"))

    def test_push_facts_after_a_transport_error_follow_the_last_read(self) -> None:
        """S14: the first error stays the transport one, whatever is read later."""
        for label, tips, facts in (
            ("every read fails", ["fail", "fail"], {}),
            ("second read sees the target", ["fail", "real"],
             {"known": True, "remote": "h0", "ledger": "RECORDED"}),
            ("another version", ["x"], {"known": True, "remote": "x"}),
            ("no such ref", [None, None], {"known": True}),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                *_rest, broker, _seen, h0, x = self._expected_push_fixture(
                    temporary, runner=self._faults(lost_reply=True, tips=tips))
                facts = dict(facts, remote={"h0": h0, "x": x}.get(facts.get("remote")))
                self.assertPushFacts(broker, h0, self._facts(
                    h0, "transport", "REMOTE_BRANCH_MOVED", "UNKNOWN", **facts))

    def test_push_facts_survive_a_ledger_write_error(self) -> None:
        """S15: disk and permission errors, and what a fresh read still shows."""
        for lost_reply in (True, False):
            for kind, status in (("disk", "FAILED"), ("permission", "FAILED"),
                                 ("written", "UNKNOWN"), ("unreadable", "UNKNOWN")):
                with self.subTest(kind=kind, lost_reply=lost_reply), \
                        tempfile.TemporaryDirectory() as temporary:
                    *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                        temporary, runner=self._faults(lost_reply=lost_reply))
                    first = (("transport", "REMOTE_BRANCH_MOVED", "UNKNOWN") if lost_reply
                             else ("ledger", "LEDGER_WRITE_FAILED", "PUBLISHED"))
                    with self._ledger_fault(kind):
                        self.assertPushFacts(broker, h0, self._facts(
                            h0, *first, known=True, remote=h0,
                            ledger=status, ledger_code="LEDGER_WRITE_FAILED"))

    def test_push_facts_survive_a_failed_guard_cleanup(self) -> None:
        """S15: cleaning up is part of the transport and erases nothing."""
        for lost_reply, code, write in ((False, "GUARD_CLEANUP_FAILED", "PUBLISHED"),
                                        (True, "REMOTE_BRANCH_MOVED", "UNKNOWN")):
            with self.subTest(lost_reply=lost_reply), tempfile.TemporaryDirectory() as temporary:
                _remote, _canonical, linked, broker, _seen, h0, _x = self._expected_push_fixture(
                    temporary, runner=self._faults(lost_reply=lost_reply))
                with self._failing_guard_cleanup():
                    self.assertPushFacts(broker, h0, self._facts(
                        h0, "transport", code, write, known=True, remote=h0, ledger="RECORDED"))
                self.assertEqual(self._owner_marker(linked).last_push_head, h0)

    def test_push_facts_without_a_transport(self) -> None:
        """S16: the remote already holds the target."""
        def put_remote(remote, linked, h0):
            self._git(["push", "-q", str(remote), h0 + ":refs/heads/" + self.FF_BRANCH], cwd=linked)

        for kind, status in (("disk", "FAILED"), ("written", "UNKNOWN")):
            with self.subTest("ledger", kind=kind), tempfile.TemporaryDirectory() as temporary:
                remote, _canonical, linked, broker, seen, h0, _x = self._expected_push_fixture(temporary)
                put_remote(remote, linked, h0)
                with self._ledger_fault(kind):
                    self.assertPushFacts(broker, h0, self._facts(
                        h0, "ledger", "LEDGER_WRITE_FAILED", "NOOP", known=True, remote=h0,
                        ledger=status, ledger_code="LEDGER_WRITE_FAILED"))
                self.assertEqual(self._pushes(seen), [])
        for recorded, status in ((True, "UNCHANGED"), (False, "RECORDED")):
            with self.subTest("main advanced", recorded=recorded), tempfile.TemporaryDirectory() as temporary:
                place = {}

                def advance(state, _linked, _argv, result):
                    if place.get("armed") and state["changes"] == place["armed"]:
                        place["armed"] = None
                        self._advance_remote_main(place["remote"], place["canonical"], "advanced")
                    return result
                remote, canonical, linked, broker, _seen, h0, _x = self._expected_push_fixture(
                    temporary, runner=self._faults(change=advance))
                place.update(remote=remote, canonical=canonical)
                if recorded:
                    self._expected_push(broker, h0)
                    reads = 2  # the push itself read the ref before and after
                else:
                    put_remote(remote, linked, h0)
                    reads = 0
                place["armed"] = reads + 2  # the no-op path reads it twice, then main again
                self.assertPushFacts(broker, h0, self._facts(
                    h0, "readback", "BASE_ADVANCED_AFTER_PUSH", "NOOP", known=True, remote=h0, ledger=status))

    def test_push_facts_when_the_original_remote_cannot_be_pinned(self) -> None:
        """S16: a ledger failure before any transport."""
        for kind, status in (("disk", "FAILED"), ("written", "UNKNOWN"), ("unreadable", "UNKNOWN")):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temporary:
                remote, _canonical, _linked, broker, seen, h0, _x = self._expected_push_fixture(temporary)
                with self._ledger_fault(kind, pin=True):
                    self.assertPushFacts(broker, h0, self._facts(
                        h0, "ledger", "LEDGER_WRITE_FAILED", "NOT_ATTEMPTED", known=True,
                        ledger=status, ledger_code="LEDGER_WRITE_FAILED"))
                self.assertEqual(self._pushes(seen), [])
                self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")

    def test_push_facts_when_the_readback_fails_after_a_successful_push(self) -> None:
        """S17."""
        for label, tips, code, facts in (
            ("target unreadable", ["fail", "fail"], "TRANSPORT_ERROR", {}),
            ("second read sees the target", ["fail", "real"], "TRANSPORT_ERROR",
             {"known": True, "remote": "h0", "ledger": "RECORDED"}),
            ("another version", ["x"], "PUSH_READBACK_UNKNOWN", {"known": True, "remote": "x"}),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                *_rest, broker, _seen, h0, x = self._expected_push_fixture(
                    temporary, runner=self._faults(tips=tips))
                facts = dict(facts, remote={"h0": h0, "x": x}.get(facts.get("remote")))
                self.assertPushFacts(broker, h0, self._facts(h0, "readback", code, "UNKNOWN", **facts))

        def failing(command):
            def change(state, _linked, argv, result):
                if state["pushed"] and argv == command:
                    return subprocess.CompletedProcess(argv, 128, "", self.SECRETS[0])
                return result
            return change
        main_read = ["git", "ls-remote", "--heads", "origin", "refs/heads/main"]
        for label, options, code in (
            ("main unreadable", {"change": failing(main_read)}, "PUSH_READBACK_UNKNOWN"),
            ("local HEAD unreadable", {"change": failing(["git", "rev-parse", "HEAD"])}, "GIT_OBJECT_DENIED"),
            ("local HEAD moved", {"after_push": self._put_head}, "HEAD_MOVED"),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                remote, *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                    temporary, runner=self._faults(**options))
                error = self.assertPushFacts(broker, h0, self._facts(
                    h0, "readback", code, "PUBLISHED", known=True, remote=h0, ledger="RECORDED"))
                self.assertEqual(error.publication_reference["write_status"], "PUBLISHED")
                self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), h0)

    def test_push_facts_when_the_guard_refuses(self) -> None:
        """S18: refused, with the remote not at the target and already at it."""
        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(before_push=self._put_head))
            self.assertPushFacts(broker, h0, self._facts(h0, "transport", "HEAD_MOVED", "REFUSED", known=True))
        with tempfile.TemporaryDirectory() as temporary:
            place = {}

            def another_writer(linked, _x):
                self._git(["push", "-q", str(place["remote"]),
                           place["h0"] + ":refs/heads/" + self.FF_BRANCH], cwd=linked)
            remote, *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(before_push=another_writer))
            place.update(remote=remote, h0=h0)
            self.assertPushFacts(broker, h0, self._facts(
                h0, "transport", "REMOTE_BRANCH_MOVED", "REFUSED", known=True, remote=h0, ledger="RECORDED"))

    def test_push_facts_name_the_step_that_refused_before_any_transport(self) -> None:
        """Spec section 4: every stage before the transport."""
        def intruder(**place):
            os.environ[SESSION_ENV] = "intruder-session"

        def other_head(**place):
            self._put_head(place["linked"], place["x"])

        def dirty(**place):
            (place["linked"] / "dirty.txt").write_text("dirty\n")

        def stale(**place):
            self._advance_remote_main(place["remote"], place["canonical"], "merged-elsewhere")

        def claimed_ref(**place):
            self._expected_push(place["broker"], place["h0"])
            self._git(["push", "-q", str(place["remote"]),
                       place["x"] + ":refs/heads/" + self.FF_BRANCH], cwd=place["linked"])

        def legacy_ledger(**place):
            git_dir = self._git(["rev-parse", "--absolute-git-dir"], cwd=place["linked"])
            record_push(git_dir, head=place["h0"])
            self._git(["push", "-q", str(place["remote"]),
                       place["h0"] + ":refs/heads/" + self.FF_BRANCH], cwd=place["linked"])

        def wrong_identity(**place):
            place["broker"].credentials = StaticCredentials(mismatch=True)

        for label, prepare, stage, code, facts in (
            ("dirty worktree", dirty, "local", "WORKTREE_DIRTY", {}),
            ("another session", intruder, "owner", "WORKTREE_OWNER_MISMATCH", {}),
            ("another head", other_head, "expected", "EXPECTED_HEAD_MISMATCH", {}),
            ("another identity", wrong_identity, "identity", "IDENTITY_MISMATCH", {}),
            ("remote moved", claimed_ref, "remote", "REMOTE_BRANCH_MOVED", {"known": True, "remote": "x"}),
            ("legacy ledger", legacy_ledger, "remote", "ORIGINAL_REMOTE_UNKNOWN", {"known": True, "remote": "h0"}),
            ("candidate without main", stale, "local", "BASE_BRANCH_STALE", {"known": True}),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary, patch.dict(os.environ):
                remote, canonical, linked, broker, seen, h0, x = self._expected_push_fixture(temporary)
                prepare(remote=remote, canonical=canonical, linked=linked, broker=broker, h0=h0, x=x)
                before = len(self._pushes(seen))
                facts = dict(facts, remote={"h0": h0, "x": x}.get(facts.get("remote")))
                self.assertPushFacts(broker, h0, self._facts(h0, stage, code, "NOT_ATTEMPTED", **facts))
                self.assertEqual(len(self._pushes(seen)), before)

        with self.subTest("main advances before the transport"), tempfile.TemporaryDirectory() as temporary:
            place = {}

            def advance(_state, _linked, argv, result):
                if place and argv[:2] == ["git", "fsck"]:
                    self._advance_remote_main(place.pop("remote"), place.pop("canonical"), "advanced")
                return result
            remote, canonical, _linked, broker, seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(change=advance))
            place.update(remote=remote, canonical=canonical)
            self.assertPushFacts(broker, h0, self._facts(
                h0, "remote", "BASE_BRANCH_STALE", "NOT_ATTEMPTED", known=True))
            self.assertEqual(self._pushes(seen), [])

    def test_push_failure_output_carries_no_secret_environment_command_or_path(self) -> None:
        """S19: hostile text reaches the broker at each step and stops there."""
        hostile = " ".join(self.SECRETS)

        class HostileCredentials:
            def resolve(self, _project, _operation):
                raise BrokerError("CREDENTIAL_INVALID", hostile)

        def hostile_transport(*_args, **_options):
            raise BrokerError("HTTP_ERROR", hostile)

        def hostile_runner(argv, **_options):
            raise OSError(2, hostile, HostAccessBrokerTests.SECRETS[3])

        def unclaim(linked):
            owner_module.marker_path(self._git(["rev-parse", "--absolute-git-dir"], cwd=linked)).unlink()

        failed_ledger = {"known": True, "ledger": "FAILED", "ledger_code": "WORKTREE_CLAIM_INVALID"}
        for label, first, prepare, options, facts in (
            ("credential", ("identity", "CREDENTIAL_INVALID", "NOT_ATTEMPTED"),
             lambda broker, _linked: setattr(broker, "credentials", HostileCredentials()), {}, {}),
            ("request", ("identity", "HTTP_ERROR", "NOT_ATTEMPTED"),
             lambda broker, _linked: setattr(broker, "transport", hostile_transport), {}, {}),
            ("command", ("local", "HOST_COMMAND_FAILED", "NOT_ATTEMPTED"),
             lambda broker, _linked: setattr(broker, "runner", hostile_runner), {}, {}),
            ("marker path", ("owner", "WORKTREE_UNCLAIMED", "NOT_ATTEMPTED"),
             lambda _broker, linked: unclaim(linked), {}, {}),
            ("transport", ("transport", "REMOTE_BRANCH_MOVED", "UNKNOWN"),
             lambda _broker, _linked: None, {"lost_reply": True}, failed_ledger),
            ("ledger", ("ledger", "WORKTREE_CLAIM_INVALID", "PUBLISHED"),
             lambda _broker, _linked: None, {}, failed_ledger),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                _remote, _canonical, linked, broker, _seen, h0, _x = self._expected_push_fixture(
                    temporary, runner=self._faults(**options))
                prepare(broker, linked)
                with self._ledger_fault("typed"):
                    code, stdout, stderr = self._run_site_cli(
                        broker, "--operation", self.EXPECTED_PUSH, "--branch", self.FF_BRANCH, "--sha", h0)
                self.assertEqual((code, stdout), (20, ""))
                if facts:
                    facts = dict(facts, remote=h0)
                self.assertEqual(json.loads(stderr)["push"], self._facts(h0, *first, **facts))
                for text in (*self.SECRETS, temporary, os.path.realpath(temporary), "/", "token-agent",
                             self.OWNER_SESSION, "--porcelain", SESSION_ENV):
                    # A branch name is the only value that holds a slash.
                    self.assertNotIn(text, stderr.replace(self.FF_BRANCH, ""))

    def test_malformed_values_become_null_and_are_never_echoed(self) -> None:
        """S19: the value refused by the argument check."""
        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, seen, h0, _x = self._expected_push_fixture(temporary)
            for branch, sha, hidden in ((self.FF_BRANCH, "fake0token0value0483", "fake0token0value0483"),
                                        ("fake/branch", h0, "fake/branch")):
                with self.subTest(hidden=hidden):
                    code, stdout, stderr = self._run_site_cli(
                        broker, "--operation", self.EXPECTED_PUSH, "--branch", branch, "--sha", sha)
                    self.assertEqual((code, stdout), (20, ""))
                    self.assertNotIn(hidden, stderr)
                    value = json.loads(stderr)
                    expected = self._facts(h0, "arguments", "ARGUMENT_INVALID", "NOT_ATTEMPTED")
                    expected["branch" if hidden == branch else "expected_head"] = None
                    self.assertEqual(value["push"], expected)
            self.assertEqual(seen["commands"], [])

    def test_no_argument_value_escapes_as_anything_but_the_refusal(self) -> None:
        """Review round 1, B1: also values the name parser itself chokes on."""
        odd = ("change/" + "1" * 5000, "change/" + "1" * 5000 + "-long-issue", "", "/", "///", "change/",
                    "change/7\n", "change/7-demo-change\n", "change/\u0667", "change/\uff17-demo-change",
                    "\udcff")
        for branch, sha in [(value, "b" * 40) for value in odd] + [(self.FF_BRANCH, value) for value in (
                "1" * 5000, "", "/", "b" * 40 + "\n", "\u0661" * 40, "\uff11" * 40, "\udcff")]:
            with self.subTest(branch=branch[:20], sha=sha[:20]):
                code, stdout, stderr, execute = self._site_cli(
                    "--project", "aisoft-platform", "--operation", self.EXPECTED_PUSH,
                    "--branch", branch, "--sha", sha)
                execute.assert_not_called()
                self.assertEqual((code, stdout), (20, ""))
                value = json.loads(stderr)
                expected = self._facts("b" * 40, "arguments", "ARGUMENT_INVALID", "NOT_ATTEMPTED")
                expected["branch" if branch != self.FF_BRANCH else "expected_head"] = None
                self.assertEqual((value["code"], value["push"]), ("ARGUMENT_INVALID", expected))
                self.assertLess(len(stderr), 1000)

    def test_values_are_checked_before_the_contract_is_loaded(self) -> None:
        """Review round 1: both entries judge the request before their own setup."""
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = host_access_cli_main(["--access-manifest", "/nonexistent", "--governance-manifest",
                                         "/nonexistent", "broker", "--project", "aisoft-platform",
                                         "--operation", self.EXPECTED_PUSH, "--branch", self.FF_BRANCH,
                                         "--sha", "B" * 40])
        self.assertEqual((code, json.loads(stderr.getvalue())["code"]), (20, "ARGUMENT_INVALID"))

    def test_push_facts_keep_the_observed_ref_when_the_name_is_refused(self) -> None:
        """Review round 1, B2: the read worked; only the naming rule refused."""
        with self.subTest("legacy branch absent"), tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked = self._remote_backed_change_worktree(temporary, "change/70")
            self._git(["update-ref", "-d", "refs/heads/change/70"], cwd=remote)
            head = self._git(["rev-parse", "HEAD"], cwd=linked)
            broker = self._remote_backed_broker(canonical, linked, self._remote_backed_runner(remote, []))
            error = self._refused_expected_push(broker, "LEGACY_BRANCH_MISSING", head, "change/70")
            self.assertEqual(error.push, dict(self._facts(
                head, "remote", "LEGACY_BRANCH_MISSING", "NOT_ATTEMPTED", known=True), branch="change/70"))
        for label, exact in (("exact branch present", True), ("exact branch absent", False)):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                remote, _canonical, linked, broker, _seen, h0, x = self._expected_push_fixture(temporary)
                refs = [x + ":refs/heads/change/70-another-name"]
                if exact:
                    refs.append(x + ":refs/heads/" + self.FF_BRANCH)
                self._git(["push", "-q", str(remote), *refs], cwd=linked)
                self.assertPushFacts(broker, h0, self._facts(
                    h0, "remote", "CHANGE_NAME_CONFLICT", "NOT_ATTEMPTED", known=True,
                    remote=x if exact else None))
        with self.subTest("the read itself fails"), tempfile.TemporaryDirectory() as temporary:
            def unreadable(_state, _linked, argv, result):
                if argv[:2] == ["git", "ls-remote"] and argv[-1].startswith("refs/heads/change/"):
                    return subprocess.CompletedProcess(argv, 128, "", "")
                return result
            *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(change=unreadable))
            self.assertPushFacts(broker, h0, self._facts(h0, "remote", "TRANSPORT_ERROR", "NOT_ATTEMPTED"))

    @staticmethod
    def _guard_drift(*, after_checks):
        """Tamper with the pinned guard program once it passed `after_checks` checks."""
        real, checks = integration_module.PushGuard.assert_pinned, []

        def assert_pinned(guard):
            if len(checks) == after_checks:
                guard.program.chmod(0o600)
                guard.program.write_text("raise SystemExit(0)\n")
            checks.append(1)
            return real(guard)
        return patch.object(integration_module.PushGuard, "assert_pinned", assert_pinned)

    def test_push_facts_when_the_guard_drifts_before_the_command_runs(self) -> None:
        """Review round 1, B3: nothing was sent, and the drift came first."""
        for after_checks in (0, 1):
            for cleanup_fails in (False, True):
                with self.subTest(after_checks=after_checks, cleanup_fails=cleanup_fails), \
                        tempfile.TemporaryDirectory() as temporary, contextlib.ExitStack() as faults:
                    remote, _canonical, linked, broker, seen, h0, _x = self._expected_push_fixture(temporary)
                    faults.enter_context(self._guard_drift(after_checks=after_checks))
                    if cleanup_fails:
                        faults.enter_context(self._failing_guard_cleanup())
                    self.assertPushFacts(broker, h0, self._facts(
                        h0, "transport", "GUARD_DRIFT", "NOT_ATTEMPTED", known=True))
                    self.assertEqual(self._pushes(seen), [])
                    self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")
                    self.assertIsNone(self._owner_marker(linked).last_push_head)

    def test_push_facts_when_the_guard_drifts_after_the_command_ran(self) -> None:
        """B3 control: from the command on, the write is possible."""
        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, seen, h0, _x = self._expected_push_fixture(temporary)
            with self._guard_drift(after_checks=2):
                self.assertPushFacts(broker, h0, self._facts(
                    h0, "transport", "GUARD_DRIFT", "UNKNOWN", known=True, remote=h0, ledger="RECORDED"))
            self.assertEqual(len(self._pushes(seen)), 1)

    def test_the_old_push_keeps_its_guard_drift_receipt(self) -> None:
        """B3: the old operation still reports a possible write there."""
        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, seen, _h0, _x = self._expected_push_fixture(temporary)
            with self._guard_drift(after_checks=1), self.assertRaises(BrokerError) as caught:
                broker.execute("aisoft-platform", "git.push.change", branch=self.FF_BRANCH)
            self.assertEqual(caught.exception.code, "GUARD_DRIFT")
            receipt = caught.exception.publication_reference
            self.assertEqual((receipt["possible_write"], receipt["write_status"]), (True, "UNKNOWN"))
            self.assertEqual(self._pushes(seen), [])

    def test_expected_push_needs_a_strictly_checked_request(self) -> None:
        """Review round 2, B5: the broker does not rely on which command line called it."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, _canonical, _linked, broker, seen, h0, x = self._expected_push_fixture(temporary)
            for exact in (None, True, {"branch": self.FF_BRANCH, "sha": h0}, self._exact(self.FF_BRANCH, x),
                          self._exact("change/71-other-change", h0)):
                with self.subTest(exact=type(exact).__name__), self.assertRaises(BrokerError) as caught:
                    broker.execute("aisoft-platform", self.EXPECTED_PUSH, branch=self.FF_BRANCH, sha=h0,
                                   exact=exact)
                self.assertEqual(caught.exception.push, self._facts(
                    h0, "arguments", "ARGUMENT_MISMATCH", "NOT_ATTEMPTED"))
            self.assertEqual(seen["commands"], [])
            self.assertNothingLeftTheBroker(seen, remote)

    def test_the_operation_name_is_the_same_in_every_module(self) -> None:
        """B5: each file spells it out, so no file needs another one's version."""
        for module in (broker_module, cli_module, project_cli_module):
            self.assertEqual(module.EXPECTED_PUSH_OPERATION, self.EXPECTED_PUSH, module.__name__)
        self.assertEqual(self.contract.operation(self.EXPECTED_PUSH).arguments, ("branch", "sha"))

    def test_the_old_push_keeps_its_failure_shape(self) -> None:
        """S20 guard: neither the structure nor the second error reaches it."""
        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, _seen, h0, _x = self._expected_push_fixture(
                temporary, runner=self._faults(lost_reply=True))
            with self._ledger_fault("typed"):
                code, stdout, stderr = self._run_site_cli(
                    broker, "--operation", "git.push.change", "--branch", self.FF_BRANCH)
        self.assertEqual((code, stdout), (20, ""))
        value = json.loads(stderr)
        self.assertEqual(set(value), {"status", "code", "message"})
        self.assertEqual(value["code"], "REMOTE_BRANCH_MOVED")
        text, _, receipt = value["message"].partition("; publication=")
        self.assertEqual(text, "ordinary push refused/transport failed")
        self.assertEqual(set(json.loads(receipt)), {
            "head", "previous_head", "observed_remote_head", "possible_write", "guard_executed",
            "write_status", "argv", "guard_program_sha256", "guard_hook_sha256", "guard_argv"})

    def test_a_manifest_without_the_new_operation_refuses_everything(self) -> None:
        """S22: the new runtime with the previous manifest."""
        raw = json.loads(ACCESS.read_text(encoding="utf-8"))
        raw["operations"] = [item for item in raw["operations"] if item["name"] != self.EXPECTED_PUSH]
        self.assertEqual(len(raw["operations"]), 34)
        with tempfile.TemporaryDirectory() as temporary:
            manifest = Path(temporary) / "host-access-broker.json"
            manifest.write_text(json.dumps(raw), encoding="utf-8")
            base = ["--access-manifest", str(manifest), "--governance-manifest", str(GOVERNANCE)]
            push = ["--project", "aisoft-platform", "--branch", self.FF_BRANCH, "--operation"]
            for argv in (["validate"], ["broker", *push, "git.push.change"],
                         ["broker", *push, self.EXPECTED_PUSH, "--sha", "b" * 40],
                         ["broker", "--project", "aisoft-platform", "--operation", "git.fetch.main"]):
                with self.subTest(argv=argv[-1]):
                    stdout, stderr = io.StringIO(), io.StringIO()
                    with patch.object(HostAccessBroker, "execute") as execute, \
                            redirect_stdout(stdout), redirect_stderr(stderr):
                        self.assertEqual(host_access_cli_main([*base, *argv]), 20)
                    execute.assert_not_called()
                    self.assertEqual(stdout.getvalue(), "")
                    self.assertEqual(json.loads(stderr.getvalue())["code"], "CONTRACT_INVALID")
                    self.assertNotIn(temporary, stderr.getvalue())

    def test_credential_protocol_denies_cross_project_and_wrong_identity(self) -> None:
        resolver = StaticCredentials()
        with self.assertRaisesRegex(BrokerError, "exact managed target"):
            credential_from_protocol(
                self.contract,
                "get",
                "protocol=http\nhost=gitea-ci.orb.local:3000\npath=admin/unknown.git\n\n",
                resolver=resolver,
                identity_verifier=lambda credential: None,
            )
        with self.assertRaisesRegex(BrokerError, "username"):
            credential_from_protocol(
                self.contract,
                "get",
                "protocol=http\nhost=gitea-ci.orb.local:3000\npath=admin/BetaApp.git\nusername=alphaapp-agent\n\n",
                resolver=resolver,
                identity_verifier=lambda credential: None,
            )
        output = credential_from_protocol(
            self.contract,
            "get",
            "protocol=http\nhost=gitea-ci.orb.local:3000\npath=admin/BetaApp.git\nusername=betaapp-agent\n\n",
            resolver=resolver,
            identity_verifier=lambda credential: None,
        )
        self.assertEqual(output, "username=betaapp-agent\npassword=token-agent\n")

    def test_credential_protocol_accepts_current_git_multivalue_shape(self) -> None:
        protocol_input = (
            ROOT / "codex/tests/fixtures/host-access/git-credential-get-current.txt"
        ).read_text() + "\n"
        request = _parse_credential_protocol(protocol_input)
        self.assertEqual(request.scalars, {
            "protocol": "http",
            "host": "gitea-ci.orb.local:3000",
            "path": "admin/aisoft-platform.git",
            "username": "aisoft-platform-agent",
        })
        self.assertEqual(
            request.multivalued["capability[]"],
            ("authtype", "state"),
        )
        self.assertEqual(
            request.multivalued["wwwauth[]"],
            ('Basic realm="sanitized-fixture"',),
        )
        output = credential_from_protocol(
            self.contract,
            "get",
            protocol_input,
            resolver=StaticCredentials(),
            identity_verifier=lambda credential: None,
        )
        self.assertEqual(
            output,
            "username=aisoft-platform-agent\npassword=token-agent\n",
        )

    def test_unknown_multivalued_attributes_are_ordered_and_ignored(self) -> None:
        protocol_input = (
            "future-capability[]=first\n"
            "future-capability[]=second\n"
            "protocol=http\n"
            "host=gitea-ci.orb.local:3000\n"
            "path=admin/BetaApp.git\n"
            "username=betaapp-agent\n\n"
        )
        request = _parse_credential_protocol(protocol_input)
        self.assertEqual(
            request.multivalued["future-capability[]"],
            ("first", "second"),
        )
        output = credential_from_protocol(
            self.contract,
            "get",
            protocol_input,
            resolver=StaticCredentials(),
            identity_verifier=lambda credential: None,
        )
        self.assertEqual(output, "username=betaapp-agent\npassword=token-agent\n")

    def test_unknown_duplicate_and_malformed_scalar_fields_fail_closed(self) -> None:
        valid = (
            "protocol=http\n"
            "host=gitea-ci.orb.local:3000\n"
            "path=admin/BetaApp.git\n"
            "username=betaapp-agent\n"
        )
        cases = {
            "unknown scalar": valid + "authtype=basic\n",
            "duplicate protocol": "protocol=https\n" + valid,
            "duplicate host": valid + "host=gitea-ci.orb.local:3000\n",
            "duplicate path": valid + "path=admin/BetaApp.git\n",
            "duplicate username": valid + "username=betaapp-agent\n",
            "missing protocol": valid.removeprefix("protocol=http\n"),
            "missing host": valid.replace("host=gitea-ci.orb.local:3000\n", ""),
            "missing path": valid.replace("path=admin/BetaApp.git\n", ""),
            "empty key": valid + "=value\n",
            "empty multivalue key": valid + "[]=value\n",
            "missing equals": valid + "malformed\n",
            "nul byte": valid + "capability[]=bad\x00value\n",
            "carriage return": valid + "capability[]=bad\rvalue\n",
            "nonempty after terminator": valid + "\ncapability[]=late\n",
            "oversized line": valid + "capability[]=" + ("x" * 65536) + "\n",
        }
        for name, protocol_input in cases.items():
            with self.subTest(name=name), self.assertRaises(BrokerError) as caught:
                _parse_credential_protocol(protocol_input)
            self.assertEqual(caught.exception.code, "CREDENTIAL_PROTOCOL_INVALID")

    def test_target_and_identity_mismatch_fail_before_credential_resolution(self) -> None:
        class FailIfResolved:
            def resolve(self, project, operation):
                raise AssertionError("credential resolution must not run")

        cases = (
            "protocol=https\nhost=gitea-ci.orb.local:3000\npath=admin/BetaApp.git\n",
            "protocol=http\nhost=attacker.invalid\npath=admin/BetaApp.git\n",
            "protocol=http\nhost=gitea-ci.orb.local:3000\npath=admin/unknown.git\n",
            "protocol=http\nhost=gitea-ci.orb.local:3000\npath=admin/BetaApp.git\nusername=alphaapp-agent\n",
        )
        for protocol_input in cases:
            with self.subTest(protocol_input=protocol_input), self.assertRaises(BrokerError):
                credential_from_protocol(
                    self.contract,
                    "get",
                    protocol_input,
                    resolver=FailIfResolved(),
                    identity_verifier=lambda credential: None,
                )

    def test_cli_credential_helper_supports_current_shape_and_non_get_actions(self) -> None:
        protocol_input = (
            ROOT / "codex/tests/fixtures/host-access/git-credential-get-current.txt"
        ).read_text() + "\n"
        argv = [
            "--access-manifest", str(ACCESS),
            "--governance-manifest", str(GOVERNANCE),
            "credential-helper", "get",
        ]
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            patch("sys.stdin", io.StringIO(protocol_input)),
            patch.object(
                CredentialResolver,
                "resolve",
                return_value=ResolvedCredential("aisoft-platform-agent", "token-agent"),
            ),
            patch.object(HostAccessBroker, "_verify_identity", return_value=None),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            self.assertEqual(host_access_cli_main(argv), 0)
        self.assertEqual(
            stdout.getvalue(),
            "username=aisoft-platform-agent\npassword=token-agent\n",
        )
        self.assertEqual(stderr.getvalue(), "")

        for action in ("store", "erase"):
            with self.subTest(action=action):
                stdout = io.StringIO()
                with (
                    patch("sys.stdin", io.StringIO(protocol_input)),
                    redirect_stdout(stdout),
                ):
                    self.assertEqual(host_access_cli_main(argv[:-1] + [action]), 0)
                self.assertEqual(stdout.getvalue(), "")

    def test_cli_exposes_only_typed_issue_and_pull_fields(self) -> None:
        body = "Closes #70\ndocs/changes/70/summary-governed-host-writes-260809.md"
        argv = [
            "--access-manifest", str(ACCESS),
            "--governance-manifest", str(GOVERNANCE),
            "broker", "--project", "aisoft-platform",
            "--operation", "gitea.pull.create",
            "--issue", "70", "--title", "fix(host-access): governed writes",
            "--body", body,
        ]
        stdout = io.StringIO()
        with (
            patch.object(HostAccessBroker, "execute", return_value={"number": 71}) as execute,
            redirect_stdout(stdout),
        ):
            self.assertEqual(host_access_cli_main(argv), 0)
        execute.assert_called_once_with(
            "aisoft-platform", "gitea.pull.create",
            number=None, state=None, branch=None, issue=70,
            title="fix(host-access): governed writes", body=body, comment=None, sha=None,
            job=None, entry_label=None, lifecycle=None, change_type=None, complexity=None,
            label=None, color=None, description=None, token_kind=None,
        )
        self.assertEqual(json.loads(stdout.getvalue()), {"number": 71})

        # --lifecycle is a typed field like the rest: it reaches execute as a
        # plain string with no path, URL or shell fragment attached, and the
        # broker is the only thing that decides which values are legal (#115).
        lifecycle_argv = [
            "--access-manifest", str(ACCESS),
            "--governance-manifest", str(GOVERNANCE),
            "broker", "--project", "aisoft-platform",
            "--operation", "gitea.issue.labels.set",
            "--number", "115", "--lifecycle", "completed",
        ]
        stdout = io.StringIO()
        with (
            patch.object(HostAccessBroker, "execute", return_value={"result": "updated"}) as execute,
            redirect_stdout(stdout),
        ):
            self.assertEqual(host_access_cli_main(lifecycle_argv), 0)
        execute.assert_called_once_with(
            "aisoft-platform", "gitea.issue.labels.set",
            number=115, state=None, branch=None, issue=None,
            title=None, body=None, comment=None, sha=None, job=None, entry_label=None, lifecycle="completed",
            change_type=None, complexity=None,
            label=None, color=None, description=None, token_kind=None,
        )

        # --change-type / --complexity are typed fields on the same terms
        # (#160): bare front matter values, no path, URL or shell fragment, and
        # the broker alone decides which values are legal.
        classify_argv = [
            "--access-manifest", str(ACCESS),
            "--governance-manifest", str(GOVERNANCE),
            "broker", "--project", "aisoft-platform",
            "--operation", "gitea.issue.labels.classify",
            "--number", "160", "--change-type", "platform", "--complexity", "complex",
        ]
        stdout = io.StringIO()
        with (
            patch.object(HostAccessBroker, "execute", return_value={"result": "updated"}) as execute,
            redirect_stdout(stdout),
        ):
            self.assertEqual(host_access_cli_main(classify_argv), 0)
        execute.assert_called_once_with(
            "aisoft-platform", "gitea.issue.labels.classify",
            number=160, state=None, branch=None, issue=None,
            title=None, body=None, comment=None, sha=None, job=None, entry_label=None, lifecycle=None,
            change_type="platform", complexity="complex",
            label=None, color=None, description=None, token_kind=None,
        )

        define_argv = [
            "--access-manifest", str(ACCESS),
            "--governance-manifest", str(GOVERNANCE),
            "broker", "--project", "aisoft-platform",
            "--operation", "gitea.labels.extension.define",
            "--label", "priority/high", "--color", "b60205",
            "--description", "Project priority",
        ]
        stdout = io.StringIO()
        with (
            patch.object(
                HostAccessBroker, "execute", return_value={"result": "created"}
            ) as execute,
            redirect_stdout(stdout),
        ):
            self.assertEqual(host_access_cli_main(define_argv), 0)
        execute.assert_called_once_with(
            "aisoft-platform", "gitea.labels.extension.define",
            number=None, state=None, branch=None, issue=None,
            title=None, body=None, comment=None, sha=None, job=None, entry_label=None, lifecycle=None,
            change_type=None, complexity=None,
            label="priority/high", color="b60205", description="Project priority", token_kind=None,
        )
        self.assertEqual(json.loads(stdout.getvalue()), {"result": "created"})

        extension_set_argv = [
            "--access-manifest", str(ACCESS),
            "--governance-manifest", str(GOVERNANCE),
            "broker", "--project", "aisoft-platform",
            "--operation", "gitea.issue.labels.extension.set",
            "--number", "229", "--label", "area/api",
        ]
        stdout = io.StringIO()
        with (
            patch.object(
                HostAccessBroker, "execute", return_value={"result": "updated"}
            ) as execute,
            redirect_stdout(stdout),
        ):
            self.assertEqual(host_access_cli_main(extension_set_argv), 0)
        execute.assert_called_once_with(
            "aisoft-platform", "gitea.issue.labels.extension.set",
            number=229, state=None, branch=None, issue=None,
            title=None, body=None, comment=None, sha=None, job=None, entry_label=None, lifecycle=None,
            change_type=None, complexity=None,
            label="area/api", color=None, description=None, token_kind=None,
        )
        self.assertEqual(json.loads(stdout.getvalue()), {"result": "updated"})

        for forbidden in (
            "--url", "--owner", "--repository", "--method", "--raw-body",
            "--remote", "--remote-name", "--refspec", "--command",
        ):
            with self.subTest(forbidden=forbidden), self.assertRaises(SystemExit):
                host_access_cli_main(argv + [forbidden, "attacker.invalid"])

    # ---- #487 the main read that fetch and push share ---------------------

    # Where each command that leaves the machine names its remote.
    NETWORK_COMMANDS = {("git", "fetch"): 2, ("git", "ls-remote"): 3, ("git", "push"): 3}
    MAIN_FETCH = ["git", "fetch", "origin", "refs/heads/main:refs/remotes/origin/main"]
    MAIN_READ = ["git", "ls-remote", "--heads", "origin", "refs/heads/main"]
    TRACKING_READ = ["git", "rev-parse", "refs/remotes/origin/main"]
    CHANGE_READ = ["git", "ls-remote", "--heads", "origin", "refs/heads/change/70", "refs/heads/change/70-*"]
    GUARD_FIELDS = ("argv", "guard_program_sha256", "guard_hook_sha256", "guard_argv")

    def _declared_remote_runner(self, remote: Path, commands: list, *, declared="origin", hook=None):
        """A fake remote that answers to one declared name only.

        Any other name is refused without running anything, so none of these
        commands can reach a real network. commands records the network commands
        as the broker wrote them. hook sees every finished command and may change
        the repositories or replace the result.
        """
        def runner(argv, *, cwd=None, env=None):
            argv = list(argv)
            real = list(argv)
            index = self.NETWORK_COMMANDS.get(tuple(argv[:2]))
            if index is not None:
                commands.append(argv)
                if argv[index] != declared:
                    return subprocess.CompletedProcess(argv, 128, "", "undeclared remote name")
                real[index] = str(remote)
            result = subprocess.run(real, cwd=cwd, env=env, check=False, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return hook(argv, result) if hook else result
        return runner

    def _main_head_fixture(self, temporary, *, hook=None):
        remote, canonical, linked = self._remote_backed_change_worktree(temporary)
        commands: list = []
        broker = self._remote_backed_broker(
            canonical, linked, self._declared_remote_runner(remote, commands, hook=hook))
        return remote, canonical, linked, broker, commands

    def _publish(self, broker, operation, sha):
        extra = ({"sha": sha, "exact": self._exact(self.FF_BRANCH, sha)}
                 if operation == self.EXPECTED_PUSH else {})
        return broker.execute("aisoft-platform", operation, branch=self.FF_BRANCH, **extra)

    def _publication(self, operation, linked, head, previous, main, *, code):
        noop = code == "NOOP"
        receipt = {
            "status": "PASS", "project": "aisoft-platform", "operation": operation,
            "identity": "aisoft-platform-agent", "checkout": os.path.realpath(linked),
            "remote_name": "origin", "head": head, "previous_head": previous,
            "observed_remote_head": head, "possible_write": not noop, "guard_executed": not noop,
            "write_status": code, "main": main, "original_remote_head": None, "observed_main": main,
            "code": code, "session": self.OWNER_SESSION, "pushed_head": head,
        }
        if operation == self.EXPECTED_PUSH:
            receipt.update(branch=self.FF_BRANCH, expected_head=head)
        return receipt

    def _assert_guard(self, guard, linked, push, head, previous):
        """Everything but the guard's temporary directory and its nonce is fixed."""
        program_hash = integration_module.MODULE_SHA256
        self.assertEqual(guard["argv"], push)
        self.assertEqual(guard["guard_program_sha256"], program_hash)
        self.assertRegex(guard["guard_hook_sha256"], r"\A[0-9a-f]{64}\Z")
        argv = list(guard["guard_argv"])
        self.assertEqual(len(argv), 13)
        program, receipt, nonce = argv[4], argv[10], argv[11]
        self.assertEqual((os.path.basename(program), os.path.basename(receipt)), ("guard.py", "receipt.json"))
        self.assertEqual(os.path.dirname(program), os.path.dirname(receipt))
        self.assertRegex(nonce, r"\A[0-9a-f]{64}\Z")
        self.assertEqual(argv, [
            "/usr/bin/python3", "-I", "-S", "-B", program, "_pre_push", os.path.realpath(linked),
            self.FF_BRANCH, head, previous or integration_module.ZERO, receipt, nonce, program_hash])

    def _fetch_main(self, broker):
        return broker.execute("aisoft-platform", "git.fetch.main")

    def _fetched(self, linked, head):
        return {"status": "PASS", "project": "aisoft-platform", "operation": "git.fetch.main",
                "identity": "aisoft-platform-agent", "checkout": os.path.realpath(linked),
                "remote_name": "origin", "main_head": head}

    def _tracking_head(self, linked) -> str:
        return self._git(["rev-parse", "refs/remotes/origin/main"], cwd=linked)

    def test_fetch_main_returns_the_head_read_from_the_remote(self) -> None:
        """#487 S1."""
        with tempfile.TemporaryDirectory() as temporary:
            remote, canonical, linked, broker, commands = self._main_head_fixture(temporary)
            before = self._tracking_head(linked)
            self._advance_remote_main(remote, canonical, "merged")
            head = self._remote_sha(remote, "main")
            self.assertNotEqual(head, before)
            self.assertEqual(self._fetch_main(broker), self._fetched(linked, head))
            self.assertEqual(self._tracking_head(linked), head)
            self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])

    def test_fetch_main_reads_only_the_declared_remote(self) -> None:
        """#487 S3: the declared remote is gitea; origin is another remote with
        the same main, and reaching for it fails."""
        with tempfile.TemporaryDirectory() as temporary:
            remote = Path(temporary) / "remote.git"
            checkout = Path(temporary) / "repo"
            self._git(["init", "-q", "--bare", "-b", "main", str(remote)])
            self._git(["init", "-q", "-b", "main", str(checkout)])
            self._git(["config", "user.name", "fixture"], cwd=checkout)
            self._git(["config", "user.email", "fixture@localhost"], cwd=checkout)
            (checkout / "README.md").write_text("baseline\n")
            self._git(["add", "README.md"], cwd=checkout)
            self._git(["commit", "-q", "-m", "baseline"], cwd=checkout)
            self._git(["remote", "add", "origin", "https://github.com/BenQue/AlphaApp.git"], cwd=checkout)
            self._git(["remote", "add", "gitea", "http://gitea-ci.orb.local:3000/admin/AlphaApp.git"],
                      cwd=checkout)
            self._git(["push", "-q", str(remote), "refs/heads/main:refs/heads/main"], cwd=checkout)
            self._git(["update-ref", "refs/remotes/origin/main", "HEAD"], cwd=checkout)
            head = self._git(["rev-parse", "HEAD"], cwd=checkout)
            commands: list = []
            broker = HostAccessBroker(
                self._temporary_project_checkout_contract("alphaapp", checkout),
                credentials=StaticCredentials(),
                transport=lambda method, url, headers, body: (
                    200, {}, b'{"login":"alphaapp-agent","is_admin":false}'
                ),
                runner=self._declared_remote_runner(remote, commands, declared="gitea"),
                invocation_cwd=str(checkout),
            )
            self.assertEqual(broker.execute("alphaapp", "git.fetch.main"), {
                "status": "PASS", "project": "alphaapp", "operation": "git.fetch.main",
                "identity": "alphaapp-agent", "checkout": os.path.realpath(checkout),
                "remote_name": "gitea", "main_head": head})
            self.assertEqual(commands, [
                ["git", "fetch", "gitea", "refs/heads/main:refs/remotes/gitea/main"],
                ["git", "ls-remote", "--heads", "gitea", "refs/heads/main"]])

    def test_fetch_main_refuses_a_main_that_moved_then_succeeds_on_rerun(self) -> None:
        """#487 S4 and S5."""
        with tempfile.TemporaryDirectory() as temporary:
            place: dict = {}

            def advance(argv, result):
                if argv == self.MAIN_FETCH and place:
                    self._advance_remote_main(place.pop("remote"), place.pop("canonical"), "moved")
                return result
            remote, canonical, linked, broker, commands = self._main_head_fixture(temporary, hook=advance)
            place.update(remote=remote, canonical=canonical)
            with self.assertRaises(BrokerError) as caught:
                self._fetch_main(broker)
            self.assertEqual(caught.exception.code, "BASE_BRANCH_STALE")
            self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])
            head = self._remote_sha(remote, "main")
            self.assertNotEqual(self._tracking_head(linked), head)
            self.assertEqual(self._fetch_main(broker), self._fetched(linked, head))

    def test_fetch_main_accepts_a_tracking_ref_already_moved_to_the_same_head(self) -> None:
        """#487 S4b: another session fetched the new main into the shared tracking ref."""
        with tempfile.TemporaryDirectory() as temporary:
            place: dict = {}

            def advance_and_fetch(argv, result):
                if argv == self.MAIN_FETCH and place:
                    remote, canonical = place.pop("remote"), place.pop("canonical")
                    self._advance_remote_main(remote, canonical, "moved")
                    self._git(["fetch", "-q", str(remote), "refs/heads/main:refs/remotes/origin/main"],
                              cwd=canonical)
                return result
            remote, canonical, linked, broker, commands = self._main_head_fixture(
                temporary, hook=advance_and_fetch)
            place.update(remote=remote, canonical=canonical)
            before = self._tracking_head(linked)
            value = self._fetch_main(broker)
            head = self._remote_sha(remote, "main")
            self.assertNotEqual(head, before)
            self.assertEqual(value, self._fetched(linked, head))
            self.assertEqual(self._tracking_head(linked), head)
            self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])

    def test_fetch_main_without_a_readback_reports_no_success(self) -> None:
        """#487 S4c."""
        def fail_read(argv, result):
            if argv == self.MAIN_READ:
                return subprocess.CompletedProcess(argv, 128, "", "fatal")
            return result

        with tempfile.TemporaryDirectory() as temporary:
            *_rest, broker, commands = self._main_head_fixture(temporary, hook=fail_read)
            with self.assertRaises(BrokerError) as caught:
                self._fetch_main(broker)
            self.assertEqual(caught.exception.code, "HOST_COMMAND_FAILED")
            self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])

    def test_fetch_main_refuses_a_malformed_readback(self) -> None:
        """#487 S6."""
        for label, answer in (
            ("empty", lambda head: ""),
            ("two refs", lambda head: (head + "\trefs/heads/main\n") * 2),
            ("short id", lambda head: head[:12] + "\trefs/heads/main\n"),
            ("uppercase id", lambda head: head.upper() + "\trefs/heads/main\n"),
            ("another branch", lambda head: head + "\trefs/heads/other\n"),
        ):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                def rewrite(argv, result, answer=answer):
                    if argv == self.MAIN_READ:
                        head = result.stdout.split("\t")[0]
                        return subprocess.CompletedProcess(argv, 0, answer(head), "")
                    return result
                *_rest, broker, commands = self._main_head_fixture(temporary, hook=rewrite)
                with self.assertRaises(BrokerError) as caught:
                    self._fetch_main(broker)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")
                self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])

    def test_push_receipts_and_remote_calls_are_unchanged(self) -> None:
        """#487 S7a: first publication, a later one, then nothing left to send."""
        branch_fetch = ["git", "fetch", "origin", "refs/heads/" + self.FF_BRANCH]
        for operation in ("git.push.change", self.EXPECTED_PUSH):
            with self.subTest(operation), tempfile.TemporaryDirectory() as temporary:
                remote, _canonical, linked, broker, commands = self._main_head_fixture(temporary)
                main = self._remote_sha(remote, "main")
                h0 = self._git(["rev-parse", "HEAD"], cwd=linked)

                def push_of(sha):
                    return ["git", "push", "--porcelain", "origin", sha + ":refs/heads/" + self.FF_BRANCH]

                def check(head, previous, code, expected_commands):
                    commands.clear()
                    value = self._publish(broker, operation, head)
                    guard = {key: value.pop(key) for key in self.GUARD_FIELDS if key in value}
                    self.assertEqual(sorted(guard), [] if code == "NOOP" else sorted(self.GUARD_FIELDS))
                    if guard:
                        self._assert_guard(guard, linked, push_of(head), head, previous)
                    self.assertEqual(value, self._publication(
                        operation, linked, head, previous, main, code=code))
                    self.assertEqual(commands, expected_commands)

                check(h0, None, "PUBLISHED", [
                    self.MAIN_FETCH, self.MAIN_READ, self.CHANGE_READ, self.MAIN_READ,
                    push_of(h0), self.CHANGE_READ, self.MAIN_READ])
                (linked / "more.txt").write_text("more\n")
                self._git(["add", "more.txt"], cwd=linked)
                self._git(["commit", "-q", "-m", "#70 T02: another commit"], cwd=linked)
                h1 = self._git(["rev-parse", "HEAD"], cwd=linked)
                check(h1, h0, "PUBLISHED", [
                    self.MAIN_FETCH, self.MAIN_READ, self.CHANGE_READ, branch_fetch, self.MAIN_READ,
                    push_of(h1), self.CHANGE_READ, self.MAIN_READ])
                check(h1, h1, "NOOP", [
                    self.MAIN_FETCH, self.MAIN_READ, self.CHANGE_READ, branch_fetch, self.MAIN_READ,
                    self.CHANGE_READ, self.MAIN_READ])

    def test_push_refuses_a_main_that_moves_between_fetch_and_read(self) -> None:
        """#487 S7b: the refusal comes from the remote step, before the change ref is read."""
        for operation in ("git.push.change", self.EXPECTED_PUSH):
            with self.subTest(operation), tempfile.TemporaryDirectory() as temporary:
                place: dict = {}

                def advance(argv, result):
                    if argv == self.MAIN_FETCH and place:
                        self._advance_remote_main(place.pop("remote"), place.pop("canonical"), "moved")
                    return result
                remote, canonical, linked, broker, commands = self._main_head_fixture(
                    temporary, hook=advance)
                place.update(remote=remote, canonical=canonical)
                h0 = self._git(["rev-parse", "HEAD"], cwd=linked)
                if operation == self.EXPECTED_PUSH:
                    self.assertPushFacts(broker, h0, self._facts(
                        h0, "remote", "BASE_BRANCH_STALE", "NOT_ATTEMPTED"))
                else:
                    with self.assertRaises(BrokerError) as caught:
                        self._publish(broker, operation, h0)
                    self.assertEqual((caught.exception.code, str(caught.exception)),
                                     ("BASE_BRANCH_STALE", "main moved during fetch; re-read and verify"))
                self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])
                self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")

    def test_push_keeps_the_errors_of_a_failed_main_read(self) -> None:
        """#487 S7c: the exception type and code of each way the first read can fail."""
        def failed(argv):
            return subprocess.CompletedProcess(argv, 128, "", "fatal")

        def malformed(argv):
            return subprocess.CompletedProcess(argv, 0, "", "")

        for label, command, fault, kind, code in (
            ("remote read fails", self.MAIN_READ, failed, BrokerError, "HOST_COMMAND_FAILED"),
            ("remote read is malformed", self.MAIN_READ, malformed, BrokerError, "RESPONSE_SCHEMA_INVALID"),
            ("tracking read fails", self.TRACKING_READ, failed,
             integration_module.GitError, "GIT_OBJECT_DENIED"),
        ):
            for operation in ("git.push.change", self.EXPECTED_PUSH):
                with self.subTest(label, operation=operation), tempfile.TemporaryDirectory() as temporary:
                    def break_read(argv, result, command=command, fault=fault):
                        return fault(argv) if argv == command else result
                    remote, _canonical, linked, broker, commands = self._main_head_fixture(
                        temporary, hook=break_read)
                    h0 = self._git(["rev-parse", "HEAD"], cwd=linked)
                    if operation == self.EXPECTED_PUSH:
                        self.assertPushFacts(broker, h0, self._facts(h0, "remote", code, "NOT_ATTEMPTED"))
                    else:
                        with self.assertRaises(Exception) as caught:
                            self._publish(broker, operation, h0)
                        self.assertIs(type(caught.exception), kind)
                        self.assertEqual(caught.exception.code, code)
                    self.assertEqual(commands, [self.MAIN_FETCH, self.MAIN_READ])
                    self.assertEqual(self._remote_sha(remote, self.FF_BRANCH), "")

    def test_fetch_change_output_is_unchanged(self) -> None:
        """#487 S8: an existing branch, an absent one, and one that moves mid-read."""
        tracking_fetch = ["git", "fetch", "origin",
                          "refs/heads/" + self.FF_BRANCH + ":refs/remotes/origin/" + self.FF_BRANCH]
        for label, exists, moves in (("exists", True, False), ("absent", False, False),
                                     ("moves", True, True)):
            with self.subTest(label), tempfile.TemporaryDirectory() as temporary:
                place: dict = {}

                def move(argv, result):
                    if argv == self.CHANGE_READ and place:
                        self._git(["push", "-q", place.pop("remote"), "HEAD:refs/heads/" + self.FF_BRANCH],
                                  cwd=place.pop("linked"))
                    return result
                remote, _canonical, linked, broker, commands = self._main_head_fixture(
                    temporary, hook=move)
                head = None
                if exists:
                    head = self._git(["rev-parse", "HEAD"], cwd=linked)
                    self._git(["push", "-q", str(remote), "HEAD:refs/heads/" + self.FF_BRANCH], cwd=linked)
                if moves:
                    self._git(["commit", "-q", "--allow-empty", "-m", "someone else"], cwd=linked)
                    place.update(remote=str(remote), linked=linked)
                    with self.assertRaises(BrokerError) as caught:
                        broker.execute("aisoft-platform", "git.fetch.change", branch=self.FF_BRANCH)
                    self.assertEqual((caught.exception.code, str(caught.exception)),
                                     ("REMOTE_BRANCH_MOVED", "change ref moved during read"))
                else:
                    self.assertEqual(
                        broker.execute("aisoft-platform", "git.fetch.change", branch=self.FF_BRANCH),
                        {"status": "PASS", "project": "aisoft-platform", "operation": "git.fetch.change",
                         "identity": "aisoft-platform-agent", "checkout": os.path.realpath(linked),
                         "remote_name": "origin", "remote_known": True, "remote_head": head})
                self.assertEqual(commands, [self.CHANGE_READ] + ([tracking_fetch] if exists else []))


class GovernedHostRunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = load_access_contract(ACCESS, GOVERNANCE)

    def test_fresh_runner_instances_use_only_fixed_broker_and_typed_arguments(self) -> None:
        calls = []

        def command_runner(argv, **kwargs):
            calls.append((list(argv), kwargs))
            payload = {"status": "PASS", "number": 70}
            if "git.push.change" in argv:
                from aisoft_main_integration import GitRepository
                head = GitRepository(kwargs["cwd"]).text("rev-parse", "HEAD")
                payload.update(operation="git.push.change", code="PUBLISHED", pushed_head=head,
                               observed_remote_head=head, possible_write=True)
            return subprocess.CompletedProcess(argv, 0, json.dumps(payload) + "\n", "")

        first = GovernedHostRunner(
            self.contract, "aisoft-platform", command_runner=command_runner,
        )
        second = GovernedHostRunner(
            self.contract, "aisoft-platform", command_runner=command_runner,
        )
        self.assertEqual(first.issue_read(70)["number"], 70)
        self.assertEqual(second.issue_comment(70, "fresh-session canary")["number"], 70)
        self.assertEqual(first.push_change(70)["status"], "PASS")
        self.assertEqual(first.onboarding_check()["status"], "PASS")
        self.assertEqual([call[0][0] for call in calls], [
            "/usr/local/libexec/aisoft/host-access-broker",
            "/usr/local/libexec/aisoft/host-access-broker",
            "/usr/local/libexec/aisoft/host-access-broker",
            "/usr/local/libexec/aisoft/host-access-broker",
        ])
        flattened = "\n".join(" ".join(call[0]) for call in calls)
        self.assertNotIn("curl", flattened)
        self.assertNotIn("/usr/bin/security", flattened)
        self.assertNotIn("git push", flattened)
        self.assertNotIn("ci-bot", flattened)
        self.assertNotIn("--url", flattened)
        self.assertNotIn("--owner", flattened)
        self.assertNotIn("--repository", flattened)

    def test_runner_keeps_possible_head_for_invalid_json_partial_and_lost_reply(self):
        from aisoft_main_integration import GitRepository
        head = GitRepository(os.getcwd()).text("rev-parse", "HEAD")
        for output in ("invalid-json", '{"status":"PASS","secret":"do-not-retain"}', None):
            def command_runner(argv, **kwargs):
                if output is None:
                    raise OSError("fixture lost reply")
                return subprocess.CompletedProcess(argv, 0, output, "")
            runner = GovernedHostRunner(self.contract, "aisoft-platform", command_runner=command_runner)
            with self.assertRaises(BrokerError) as error:
                runner.push_change(70)
            reference = error.exception.publication_reference
            self.assertEqual(reference["head"], head)
            self.assertTrue(reference["possible_write"])
            self.assertEqual(reference["outcome"], "UNKNOWN")
            self.assertNotIn("secret", reference)

    def test_default_runner_old_surface_never_invokes_wrapper(self):
        from unittest.mock import patch
        from aisoft_main_integration import GitError
        runner = GovernedHostRunner(self.contract, "aisoft-platform")
        with patch("aisoft_host_access.runner.qualified_broker_environment",
                   side_effect=GitError("BROKER_SURFACE_GAP", "old surface")), \
             patch("aisoft_host_access.runner.subprocess.run") as execute:
            with self.assertRaises(BrokerError) as error:
                runner.push_change(70)
            self.assertEqual(error.exception.code, "BROKER_SURFACE_GAP")
            self.assertFalse(hasattr(error.exception, "publication_reference"))
            execute.assert_not_called()

    def test_runner_has_no_merge_or_arbitrary_operation_surface(self) -> None:
        runner = GovernedHostRunner(
            self.contract,
            "aisoft-platform",
            command_runner=lambda argv, **kwargs: subprocess.CompletedProcess(
                argv, 0, '{"status":"PASS"}\n', ""
            ),
        )
        self.assertFalse(hasattr(runner, "merge"))
        self.assertFalse(hasattr(runner, "execute"))
        self.assertFalse(hasattr(runner, "request"))

    def test_runner_extension_define_uses_only_fixed_typed_arguments(self) -> None:
        calls = []

        def command_runner(argv, **kwargs):
            calls.append((list(argv), kwargs))
            return subprocess.CompletedProcess(
                argv, 0, '{"result":"created","status":"PASS"}\n', ""
            )

        runner = GovernedHostRunner(
            self.contract, "aisoft-platform", command_runner=command_runner,
        )
        self.assertEqual(
            runner.labels_extension_define(
                "priority/high", "b60205", "Project priority"
            )["result"],
            "created",
        )
        self.assertEqual(calls[0][0], [
            "/usr/local/libexec/aisoft/host-access-broker",
            "--project", "aisoft-platform",
            "--operation", "gitea.labels.extension.define",
            "--label", "priority/high",
            "--color", "b60205",
            "--description", "Project priority",
        ])
        self.assertFalse(hasattr(runner, "execute"))
        self.assertFalse(hasattr(runner, "request"))

    def test_runner_extension_set_uses_only_fixed_single_label_arguments(self) -> None:
        calls = []

        def command_runner(argv, **kwargs):
            calls.append((list(argv), kwargs))
            return subprocess.CompletedProcess(
                argv, 0, '{"result":"updated","status":"PASS"}\n', ""
            )

        runner = GovernedHostRunner(
            self.contract, "aisoft-platform", command_runner=command_runner,
        )
        self.assertEqual(
            runner.issue_labels_extension_set(229, "area/api")["result"], "updated"
        )
        self.assertEqual(calls[0][0], [
            "/usr/local/libexec/aisoft/host-access-broker",
            "--project", "aisoft-platform",
            "--operation", "gitea.issue.labels.extension.set",
            "--number", "229",
            "--label", "area/api",
        ])
        self.assertFalse(hasattr(runner, "execute"))
        self.assertFalse(hasattr(runner, "request"))

class ActRunnerStatusTests(unittest.TestCase):
    """#228: the one read that separates an idle runner from a stuck one.

    Every pre-existing signal reads the same in both states, so these tests pin
    the two facts that do not: how many direct children the daemon has, and how
    long the oldest one has been running.  They also pin the boundary — no
    journal text may leave the VM through this operation.
    """

    CLAIM_EPOCH = 1788578740
    NOW_EPOCH = 1788593104
    CLAIM_MESSAGE = (
        'time="2026-09-05T11:25:40+08:00" level=info '
        'msg="task 1010 repo is admin/aisoft-platform '
        'https://github.com http://localhost:3000"'
    )
    QUIET_MESSAGE = (
        'time="2026-09-05T11:25:40+08:00" level=info '
        'msg="NewParallelExecutor: Creating 1 workers for 1 executors"'
    )

    def setUp(self) -> None:
        self.contract = load_access_contract(ACCESS, GOVERNANCE)

    @staticmethod
    def _completed(argv, returncode, stdout="", stderr=""):
        return subprocess.CompletedProcess(list(argv), returncode, stdout, stderr)

    def _journal(self) -> str:
        entries = [
            (self.CLAIM_EPOCH, self.CLAIM_MESSAGE),
            (self.CLAIM_EPOCH, self.QUIET_MESSAGE),
        ]
        return "\n".join(
            json.dumps(
                {
                    "__REALTIME_TIMESTAMP": str(stamp * 1_000_000),
                    "MESSAGE": message,
                }
            )
            for stamp, message in entries
        )

    def _runner(
        self,
        *,
        show="ActiveState=active\nSubState=running\nExecMainPID=533\n",
        clock=None,
        journal=None,
        ps_rc=1,
        ps_out="",
    ):
        calls: list[list[str]] = []

        def runner(argv, *, cwd=None, env=None):
            calls.append(list(argv))
            if "/usr/bin/systemctl" in argv:
                return self._completed(argv, 0, show)
            if "/bin/date" in argv:
                text = f"{self.NOW_EPOCH}\n" if clock is None else clock
                return self._completed(argv, 0, text)
            if "/usr/bin/journalctl" in argv:
                return self._completed(
                    argv, 0, self._journal() if journal is None else journal
                )
            if "/usr/bin/ps" in argv:
                return self._completed(argv, ps_rc, ps_out)
            return self._completed(argv, 0)

        return runner, calls

    def _execute(self, runner):
        broker = HostAccessBroker(
            self.contract, credentials=StaticCredentials(), runner=runner
        )
        return broker.execute("aisoft-platform", "orbstack.runner.status")

    def test_operation_is_read_only_host_operator_and_argument_free(self) -> None:
        operation = self.contract.operation("orbstack.runner.status")
        self.assertEqual(operation.identity_route, "host-operator")
        self.assertFalse(operation.mutating)
        self.assertEqual(tuple(operation.arguments), ())

    def test_idle_runner_reports_zero_children(self) -> None:
        runner, calls = self._runner(ps_rc=1, ps_out="")
        result = self._execute(runner)
        self.assertEqual(result["execution"], {
            "child_count": 0, "oldest_child_elapsed_seconds": None,
        })
        self.assertEqual(result["unit"], "act_runner.service")
        self.assertEqual(result["service"], {
            "active_state": "active", "sub_state": "running", "main_pid": 533,
        })
        # The claim is four hours old and the runner is still idle: log silence
        # alone would have called this a stall, which is the #228 misjudgement.
        self.assertEqual(result["last_log"]["age_seconds"], 14364)
        self.assertEqual(result["last_task"], {
            "id": 1010,
            "repository": "admin/aisoft-platform",
            "claimed_at": "2026-09-05T03:25:40Z",
            "age_seconds": 14364,
        })
        self.assertIn(["/usr/bin/ps"], [[a for a in c if a == "/usr/bin/ps"] for c in calls])

    def test_executing_runner_reports_oldest_child_elapsed(self) -> None:
        runner, _ = self._runner(ps_rc=0, ps_out="  9001    41\n  9002  15540\n")
        result = self._execute(runner)
        self.assertEqual(result["execution"], {
            "child_count": 2, "oldest_child_elapsed_seconds": 15540,
        })

    def test_no_journal_text_crosses_the_boundary(self) -> None:
        runner, _ = self._runner()
        serialised = json.dumps(self._execute(runner))
        for fragment in ("NewParallelExecutor", "level=info", "msg=", "localhost:3000"):
            self.assertNotIn(fragment, serialised)

    def test_message_cannot_smuggle_a_repository_name(self) -> None:
        hostile = json.dumps({
            "__REALTIME_TIMESTAMP": str(self.CLAIM_EPOCH * 1_000_000),
            "MESSAGE": 'msg="task 0 repo is ../../etc/passwd rest"',
        })
        runner, _ = self._runner(journal=hostile)
        result = self._execute(runner)
        self.assertIsNone(result["last_task"])
        self.assertIsNotNone(result["last_log"])

    def test_stopped_unit_never_probes_processes(self) -> None:
        runner, calls = self._runner(
            show="ActiveState=failed\nSubState=failed\nExecMainPID=0\n"
        )
        result = self._execute(runner)
        self.assertEqual(result["service"]["main_pid"], None)
        self.assertEqual(result["execution"], {
            "child_count": None, "oldest_child_elapsed_seconds": None,
        })
        self.assertNotIn("/usr/bin/ps", [argument for call in calls for argument in call])

    def test_unreadable_systemd_state_fails_closed(self) -> None:
        for show in ("", "ActiveState=\n", "ActiveState=Active\nSubState=running\n"):
            with self.subTest(show=show):
                runner, _ = self._runner(show=show)
                with self.assertRaises(BrokerError) as caught:
                    self._execute(runner)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_unreadable_vm_clock_fails_closed(self) -> None:
        runner, _ = self._runner(clock="not-a-clock\n")
        with self.assertRaises(BrokerError) as caught:
            self._execute(runner)
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_process_probe_failure_is_not_read_as_idle(self) -> None:
        # ps exits 1 when nothing matches, which is the idle answer. Any other
        # non-zero code is a real failure and must not become "child_count 0".
        runner, _ = self._runner(ps_rc=2)
        with self.assertRaises(BrokerError) as caught:
            self._execute(runner)
        self.assertEqual(caught.exception.code, "HOST_COMMAND_FAILED")

    def test_empty_journal_leaves_both_readings_absent(self) -> None:
        runner, _ = self._runner(journal="-- No entries --\n")
        result = self._execute(runner)
        self.assertIsNone(result["last_log"])
        self.assertIsNone(result["last_task"])


class VmUnitsReadTests(unittest.TestCase):
    """#387: VM timer health without crossing the log boundary.

    Both failing timers stayed "active (waiting)" for two months; only the
    triggered service and its recent failure count told the truth. These tests
    pin that pairing, the 24-hour window, the runtime-user scope and that no
    journal text, command line or environment leaves the VM.
    """

    NOW_EPOCH = 1792421299
    TIMER_SHOW = (
        "Id=agent-poll.timer\nTriggers=agent-poll.service\nActiveState=active\n"
        "SubState=waiting\nUnitFileState=enabled\nLastTriggerUSec=@1792421018\n\n"
        "Id=spare.timer\nTriggers=spare.service\nActiveState=inactive\n"
        "SubState=dead\nUnitFileState=disabled\nLastTriggerUSec=n/a\n"
    )
    SERVICE_SHOW = (
        "Id=agent-poll.service\nActiveState=failed\nSubState=failed\n"
        "Result=exit-code\nExecMainStatus=20\n\n"
        "Id=spare.service\nActiveState=inactive\nSubState=dead\n"
        "Result=success\nExecMainStatus=0\n"
    )

    def setUp(self) -> None:
        self.contract = load_access_contract(ACCESS, GOVERNANCE)

    @staticmethod
    def _completed(argv, returncode, stdout="", stderr=""):
        return subprocess.CompletedProcess(list(argv), returncode, stdout, stderr)

    def _failure(self, unit: str, age: int, message: str = "") -> str:
        entry = {
            "__REALTIME_TIMESTAMP": str((self.NOW_EPOCH - age) * 1_000_000),
            "USER_UNIT": unit,
        }
        if message:
            entry["MESSAGE"] = message
        return json.dumps(entry)

    def _runner(
        self,
        *,
        units="agent-poll.timer loaded active waiting Run agent poll\n",
        unit_files=(
            "agent-poll.timer enabled enabled\n"
            "aisoft-agent@.timer indirect enabled\n"
            "spare.timer disabled enabled\n"
        ),
        timer_show=None,
        service_show=None,
        journal=None,
        clock=None,
    ):
        calls: list[list[str]] = []

        def runner(argv, *, cwd=None, env=None):
            calls.append(list(argv))
            if "/bin/date" in argv:
                text = f"{self.NOW_EPOCH}\n" if clock is None else clock
                return self._completed(argv, 0, text)
            if "list-units" in argv:
                return self._completed(argv, 0, units)
            if "list-unit-files" in argv:
                return self._completed(argv, 0, unit_files)
            if "show" in argv:
                if any(item.endswith(".timer") for item in argv):
                    text = self.TIMER_SHOW if timer_show is None else timer_show
                else:
                    text = self.SERVICE_SHOW if service_show is None else service_show
                return self._completed(argv, 0, text)
            if "/usr/bin/journalctl" in argv:
                text = journal if journal is not None else "\n".join([
                    self._failure("agent-poll.service", 900, "BLOCKED_EXTERNAL: secret"),
                    self._failure("agent-poll.service", 60),
                    # Outside the window: journald may hand back a boundary
                    # record, and it must not be counted.
                    self._failure("agent-poll.service", 90_000),
                ])
                return self._completed(argv, 0, text)
            return self._completed(argv, 0)

        return runner, calls

    def _execute(self, runner):
        broker = HostAccessBroker(
            self.contract, credentials=StaticCredentials(), runner=runner
        )
        return broker.execute("aisoft-platform", "orbstack.vm.units.read")

    def test_operation_is_read_only_host_operator_and_argument_free(self) -> None:
        operation = self.contract.operation("orbstack.vm.units.read")
        self.assertEqual(operation.identity_route, "host-operator")
        self.assertFalse(operation.mutating)
        self.assertEqual(tuple(operation.arguments), ())

    def test_failing_service_behind_a_waiting_timer_is_counted(self) -> None:
        runner, calls = self._runner()
        result = self._execute(runner)
        self.assertEqual(result["user"], "coder")
        self.assertEqual(result["failure_window_seconds"], 86_400)
        self.assertEqual(result["timer_count"], 2)
        failing, spare = result["timers"]
        self.assertEqual(failing, {
            "timer": "agent-poll.timer",
            "unit_file_state": "enabled",
            "enabled": True,
            "active_state": "active",
            "sub_state": "waiting",
            "last_trigger_at": "2026-10-19T14:43:38Z",
            "service": {
                "unit": "agent-poll.service",
                "active_state": "failed",
                "sub_state": "failed",
                "result": "exit-code",
                "exit_status": 20,
            },
            "failures_24h": 2,
            "last_failure_at": "2026-10-19T14:47:19Z",
        })
        self.assertEqual(spare["timer"], "spare.timer")
        self.assertFalse(spare["enabled"])
        self.assertIsNone(spare["last_trigger_at"])
        self.assertEqual(spare["failures_24h"], 0)
        self.assertIsNone(spare["last_failure_at"])
        # Every command runs as the runtime user on the VM, never as the host
        # operator, and the journal read filters on the failure catalog id.
        for call in calls:
            self.assertEqual(call[:5], ["/usr/local/bin/orb", "-m", "gitea-ci", "-u", "coder"])
        journal = next(call for call in calls if "/usr/bin/journalctl" in call)
        self.assertIn("--user", journal)
        self.assertIn("MESSAGE_ID=d9b373ed55a64feb8242e02dbe79a49c", journal)
        self.assertIn(f"--since=@{self.NOW_EPOCH - 86_400}", journal)

    def test_template_unit_files_are_skipped(self) -> None:
        runner, calls = self._runner()
        result = self._execute(runner)
        self.assertNotIn("aisoft-agent@.timer", [t["timer"] for t in result["timers"]])
        shows = [call for call in calls if "show" in call]
        self.assertTrue(all("aisoft-agent@.timer" not in call for call in shows))

    def test_no_journal_text_crosses_the_boundary(self) -> None:
        runner, _ = self._runner()
        serialised = json.dumps(self._execute(runner))
        for fragment in ("BLOCKED_EXTERNAL", "secret", "MESSAGE", "Run agent poll"):
            self.assertNotIn(fragment, serialised)

    def test_no_timers_reads_as_an_empty_pass(self) -> None:
        runner, calls = self._runner(units="", unit_files="")
        result = self._execute(runner)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["timers"], [])
        self.assertEqual(result["timer_count"], 0)
        self.assertFalse(any("show" in call for call in calls))

    def test_unexpected_timer_name_fails_closed(self) -> None:
        for units in ("evil;rm.timer loaded active waiting x\n",
                      "agent\\x2dpoll.timer loaded active waiting x\n"):
            with self.subTest(units=units):
                runner, _ = self._runner(units=units)
                with self.assertRaises(BrokerError) as caught:
                    self._execute(runner)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_unreadable_timer_state_fails_closed(self) -> None:
        for show in ("", "Id=agent-poll.timer\nActiveState=Active\nSubState=waiting\n"):
            with self.subTest(show=show):
                runner, _ = self._runner(
                    unit_files="agent-poll.timer enabled enabled\n", timer_show=show,
                )
                with self.assertRaises(BrokerError) as caught:
                    self._execute(runner)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_unreadable_vm_clock_fails_closed(self) -> None:
        runner, _ = self._runner(clock="soon\n")
        with self.assertRaises(BrokerError) as caught:
            self._execute(runner)
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_journal_read_is_filtered_to_the_timers_services(self) -> None:
        runner, calls = self._runner()
        self._execute(runner)
        journal = next(call for call in calls if "/usr/bin/journalctl" in call)
        units = [item for item in journal if item.startswith("USER_UNIT=")]
        self.assertEqual(units, ["USER_UNIT=agent-poll.service", "USER_UNIT=spare.service"])
        self.assertIn(f"--until=@{self.NOW_EPOCH}", journal)

    def test_journal_at_the_read_bound_fails_closed(self) -> None:
        # Reaching the bound means older failures may be missing; an
        # under-count would read as healthy, so the answer is unreadable.
        bound = broker_module.VM_UNIT_JOURNAL_LINES
        journal = "\n".join(self._failure("agent-poll.service", 60) for _ in range(bound))
        runner, _ = self._runner(journal=journal)
        with self.assertRaises(BrokerError) as caught:
            self._execute(runner)
        self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_malformed_journal_records_fail_closed(self) -> None:
        for journal in (
            "not json",
            json.dumps({"USER_UNIT": "agent-poll.service"}),
            json.dumps({"__REALTIME_TIMESTAMP": "1", "USER_UNIT": "other.service"}),
            "[]",
        ):
            with self.subTest(journal=journal):
                runner, _ = self._runner(journal=journal)
                with self.assertRaises(BrokerError) as caught:
                    self._execute(runner)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_missing_or_malformed_fields_never_read_as_healthy(self) -> None:
        base = "Id=agent-poll.timer\nActiveState=active\nSubState=waiting\n"
        cases = {
            "no unit file state": base + "Triggers=agent-poll.service\n",
            "no trigger": base + "UnitFileState=enabled\n",
            "bad trigger": base + "UnitFileState=enabled\nTriggers=agent;poll.service\n",
        }
        for label, show in cases.items():
            with self.subTest(case=label):
                runner, _ = self._runner(
                    units="", unit_files="agent-poll.timer enabled enabled\n",
                    timer_show=show,
                )
                with self.assertRaises(BrokerError) as caught:
                    self._execute(runner)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")
        for label, show in {
            "service absent": "",
            "no result": "Id=agent-poll.service\nActiveState=failed\nSubState=failed\n"
                         "ExecMainStatus=20\n",
            "bad status": "Id=agent-poll.service\nActiveState=failed\nSubState=failed\n"
                          "Result=exit-code\nExecMainStatus=x\n",
        }.items():
            with self.subTest(case=label):
                runner, _ = self._runner(
                    units="", unit_files="agent-poll.timer enabled enabled\n",
                    timer_show=self.TIMER_SHOW.split("\n\n")[0] + "\n",
                    service_show=show,
                )
                with self.assertRaises(BrokerError) as caught:
                    self._execute(runner)
                self.assertEqual(caught.exception.code, "RESPONSE_SCHEMA_INVALID")

    def test_host_command_failure_is_not_read_as_healthy(self) -> None:
        def runner(argv, *, cwd=None, env=None):
            if "/bin/date" in argv:
                return self._completed(argv, 0, f"{self.NOW_EPOCH}\n")
            return self._completed(argv, 1)

        with self.assertRaises(BrokerError) as caught:
            self._execute(runner)
        self.assertEqual(caught.exception.code, "HOST_COMMAND_FAILED")


if __name__ == "__main__":
    unittest.main()
