"""End to end: a project with no platform record runs the whole flow (#434, AC-3).

The project receives only the exported .aisoft/ tool kit. The platform manifest
paths point nowhere, PATH has no platform checkout, and there is no .agent.env:
every step must be served by the project's own .aisoft/bin entries, its
.aisoft/project.json and the credential its own Git helper returns.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.project_source_fixture import (
    AGENT, BRANCH, NAME, OWNER, ROOT, SENTINEL, SESSION, FakeGitea, GiteaServer, build_project,
    contract_documents, export_tool_kit, git, write_declaration,
)
from tests.test_project_source_tools import tool_path


class ProjectSourceEndToEndTest(unittest.TestCase):
    def build(self, *, lifecycle: str = "none", verification: bool = False,
              change_control: str = "production", templates=()) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.gitea = FakeGitea()
        self.server = GiteaServer(self.temporary.name, self.gitea)
        self.addCleanup(self.server.close)
        self.gitea.base = self.server.url
        self.gitea.remote = self.server.project_root / OWNER / f"{NAME}.git"
        self.issue_url = f"{self.server.url}/{OWNER}/{NAME}/issues/7"
        write, self.names = contract_documents(self.issue_url, verification=verification,
                                               development=change_control == "development",
                                               templates=templates)

        def prepare(canonical: Path) -> None:
            export_tool_kit(canonical)
            write_declaration(canonical, deployment_lifecycle=lifecycle, change_control=change_control)

        self.remote, self.canonical, self.linked = build_project(
            self.temporary.name, remote_url=f"{self.server.url}/{OWNER}/{NAME}.git",
            remote_path=self.server.project_root / OWNER / f"{NAME}.git", documents=write,
            prepare_main=prepare)
        git(["config", "credential.helper",
             f"!f() {{ test \"$1\" = get && printf 'username={AGENT}\\npassword={SENTINEL}\\n'; }}; f"],
            cwd=self.canonical)
        home = Path(self.temporary.name) / "home"
        home.mkdir()
        missing = str(Path(self.temporary.name) / "no-platform")
        self.env = {"HOME": str(home), "PATH": tool_path(), "LANG": "C", "LC_ALL": "C",
                    "AISOFT_SESSION_ID": SESSION, "AISOFT_ACCESS_MANIFEST": missing + "/a.json",
                    "AISOFT_GOVERNANCE_MANIFEST": missing + "/g.json",
                    "AGENT_ENV_FILE": missing + "/agent.env"}

    def sandbox(self) -> list[str]:
        """Deny reads of the platform checkout and of every site install path."""
        if shutil.which("sandbox-exec") is None:
            return []
        profile = Path(self.temporary.name) / "deny.sb"
        denied = [os.path.realpath(ROOT), "/usr/local/libexec/aisoft", "/usr/local/share/aisoft",
                  "/usr/local/lib/aisoft-host-access", "/usr/local/etc/aisoft"]
        profile.write_text("(version 1)\n(allow default)\n"
                           + "".join(f'(deny file-read* (subpath "{path}"))\n' for path in denied))
        return ["sandbox-exec", "-f", str(profile)]

    def run_kit(self, entry: str, *argv: str, check: bool = True) -> subprocess.CompletedProcess:
        result = subprocess.run([*self.sandbox(), str(self.linked / ".aisoft/bin" / entry), *argv],
                                cwd=self.linked,
                                env=self.env, text=True, capture_output=True, check=False)
        if check and result.returncode != 0:
            self.fail(f"{entry} {argv} exited {result.returncode}\n{result.stdout}\n{result.stderr}")
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)
        self.assertNotIn("/usr/local", result.stdout + result.stderr)
        return result

    def labels(self) -> set[str]:
        return {label["name"] for label in self.gitea.issues[7]["labels"]}

    def test_whole_flow_without_any_platform_record(self) -> None:
        self.build()
        # 1. labels
        self.run_kit("aisoft", "labels-provision")
        # 2. create and read back an Issue through the project entry
        created = json.loads(self.run_kit(
            "aisoft-access", "--operation", "gitea.issue.create", "--title", "demo change",
            "--body", "AC-1 works", "--entry-label", "needs-analysis").stdout)
        self.assertEqual(created["number"], 1)
        self.gitea.issues[7] = {**self.gitea.issues.pop(1), "number": 7,
                                "html_url": self.issue_url}
        read = json.loads(self.run_kit("aisoft-access", "--operation", "gitea.issue.read",
                                       "--number", "7").stdout)
        self.assertEqual(read["html_url"], self.issue_url)
        # 4. classification projection (before approval, as the flow orders it)
        self.run_kit("aisoft", "classify", "--apply", "7")
        verified = self.run_kit("aisoft", "classify", "--verify", "7").stdout
        self.assertIn('"result":"projected"', verified.replace(" ", ""))
        self.run_kit("aisoft-access", "--operation", "gitea.issue.labels.set", "--number", "7",
                     "--lifecycle", "approved")
        # 3. prepare-ticket reads the approved Issue through the project entry; the
        # change base is persisted first, the way an executing session records it.
        summary = self.linked / "docs/changes/7-demo-change" / self.names["summary"]
        base = git(["merge-base", "main", "HEAD"], cwd=self.linked)
        summary.write_text(summary.read_text() + "\n```aisoft-execution\n"
                           + json.dumps({"change_base": base}) + "\n```\n")
        git(["commit", "-q", "-am", "#7 T01: record change base"], cwd=self.linked)
        prepared = json.loads(self.run_kit("aisoft", "prepare-ticket", "7", "T01",
                                           "--provider", "claude").stdout)
        self.assertEqual(prepared["identity"]["issue"], 7)
        # 5. one ticket commit, then review-candidate on that fixed head
        (self.linked / "change.txt").write_text("change 7, ticket T01\n")
        git(["commit", "-q", "-am", "#7 T01: demo ticket"], cwd=self.linked)
        head = git(["rev-parse", "HEAD"], cwd=self.linked)
        reviewed = self.run_kit("aisoft", "review-candidate", "7", "T01", "--head", head)
        self.assertIn(head, reviewed.stdout)
        # 6. open-pr: first push, create, backfill, second push
        body = Path(self.temporary.name) / "body.md"
        body.write_text(f"Closes #7\n\nSummary: docs/changes/7-demo-change/{self.names['summary']}\n")
        self.run_kit("aisoft", "open-pr", "7", "--title", "demo", "--body-file", str(body))
        pull = next(iter(self.gitea.pulls.values()))
        self.assertEqual(git(["rev-parse", BRANCH], cwd=self.remote), git(["rev-parse", "HEAD"], cwd=self.linked))
        # 7. PR head and commit status, both for the final published head: the
        # backfill commit moved HEAD past the reviewed candidate.
        final = git(["rev-parse", "HEAD"], cwd=self.linked)
        self.assertNotEqual(final, head)
        self.assertEqual(git(["rev-parse", BRANCH], cwd=self.remote), final)
        read_pull = json.loads(self.run_kit("aisoft-access", "--operation", "gitea.pull.read",
                                            "--number", str(pull["number"])).stdout)
        self.assertEqual(read_pull["head"]["sha"], final)
        status = json.loads(self.run_kit("aisoft-access", "--operation", "gitea.commit.status.read",
                                         "--sha", final).stdout)
        self.assertEqual((status["sha"], status["state"]), (final, "success"))
        stale = self.run_kit("aisoft-access", "--operation", "gitea.commit.status.read", "--sha", head,
                             check=False)
        self.assertEqual(json.loads(stale.stderr)["code"], "HTTP_404")
        # 8. merged: completed is written once and the rerun is a no-op
        pull.update(state="closed", merged=True)
        self.run_kit("aisoft", "complete", "--apply", "7")
        self.assertIn("completed", self.labels())
        again = self.run_kit("aisoft", "complete", "--apply", "7")
        self.assertIn("completed", self.labels())
        self.assertIn('"result":"no-op"', again.stdout.replace(" ", ""))
        self.assertIn("ok", self.server.git_auth)
        self.assertNotIn("other", self.server.git_auth)

    def test_open_pr_publishes_an_update_of_adopted_templates(self) -> None:
        """#445 AC-4: first push, PR de-duplication, backfill and a later push."""
        templates = ("docs/changes/_template/spec.md", "docs/changes/_template/summary.md")
        self.build(templates=templates)
        for path in templates:
            self.assertEqual(git(["cat-file", "-t", f"main:{path}"], cwd=self.canonical), "blob")
            self.assertEqual(git(["ls-tree", "main", "--", path], cwd=self.canonical).split()[0], "100644")
        self.run_kit("aisoft", "labels-provision")
        self.gitea.add_issue(7, "demo change", labels=("approved",))
        self.run_kit("aisoft", "classify", "--apply", "7")
        body = Path(self.temporary.name) / "body.md"
        body.write_text(f"Closes #7\n\nSummary: docs/changes/7-demo-change/{self.names['summary']}\n")
        self.run_kit("aisoft", "open-pr", "7", "--title", "demo", "--body-file", str(body))
        self.assertEqual(len(self.gitea.pulls), 1)
        final = git(["rev-parse", "HEAD"], cwd=self.linked)
        self.assertEqual(git(["rev-parse", BRANCH], cwd=self.remote), final)
        summary = git(["show", f"{BRANCH}:docs/changes/7-demo-change/{self.names['summary']}"], cwd=self.remote)
        self.assertIn("status: pr-open", summary)
        for path in templates:
            self.assertIn("#445 template update", git(["show", f"{BRANCH}:{path}"], cwd=self.remote))
        # The PR is found again, not duplicated.
        again = self.run_kit("aisoft-access", "--operation", "gitea.pull.create", "--issue", "7",
                             "--title", "demo", "--body", body.read_text(), check=False)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(json.loads(again.stdout)["number"], next(iter(self.gitea.pulls)))
        self.assertEqual(len(self.gitea.pulls), 1)
        # A later in-scope template update is an ordinary second push.
        target = self.linked / templates[0]
        target.write_text(target.read_text() + "second update\n")
        git(["commit", "-q", "-am", "#7 T01: second template update"], cwd=self.linked)
        pushed = json.loads(self.run_kit("aisoft-access", "--operation", "git.push.change",
                                         "--branch", BRANCH).stdout)
        self.assertEqual(pushed["code"], "PUBLISHED")
        self.assertEqual(git(["rev-parse", BRANCH], cwd=self.remote), git(["rev-parse", "HEAD"], cwd=self.linked))

    # ---- #483: the exported entry and the expected-head push --------------

    EXPECTED_PUSH = "git.push.change.expected"
    # The commit #483 started from: the last version without the operation.
    PREVIOUS_COMMIT = "13d9fc890319c67758f1c6ff3f6e630550852218"

    def lose_the_reply(self) -> None:
        """The server applies the push, another writer touches the ledger, the reply is lost."""
        handler = self.server.httpd.RequestHandlerClass
        answer = handler._git
        marker = Path(git(["rev-parse", "--absolute-git-dir"], cwd=self.linked)) / "aisoft-owner.json"

        def lost(request, method):
            if method != "POST" or not request.path.endswith("/git-receive-pack"):
                return answer(request, method)
            stream, request.wfile = request.wfile, io.BytesIO()
            try:
                answer(request, method)
            finally:
                request.wfile = stream
            if git(["for-each-ref", "refs/heads/" + BRANCH], cwd=self.remote):
                value = json.loads(marker.read_text())
                value["created"] = "2026-10-27T00:00:00+00:00"
                marker.write_text(json.dumps(value))
            request.send_response(500)
            request.send_header("Content-Length", "0")
            request.end_headers()
        handler._git = lost

    def expected_push(self, entry: str, head: str) -> subprocess.CompletedProcess:
        argv = ("--operation", self.EXPECTED_PUSH, "--branch", BRANCH, "--sha", head)
        if entry == "exported":
            return self.run_kit("aisoft-access", *argv, check=False)
        return subprocess.run(["bash", str(ROOT / "codex/tools/aisoft-access"), *argv], cwd=self.linked,
                              env=self.env, text=True, capture_output=True, check=False)

    def test_exported_entry_pushes_the_expected_head_like_the_source_entry(self) -> None:
        """S26: S04 and S12 through both entries."""
        published, failed = {}, {}
        for entry in ("source", "exported"):
            with self.subTest(entry, sample="S04"):
                self.build()
                head = git(["rev-parse", "HEAD"], cwd=self.linked)
                result = self.expected_push(entry, head)
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                value = json.loads(result.stdout)
                self.assertEqual([value[key] for key in (
                    "expected_head", "head", "pushed_head", "observed_remote_head")], [head] * 4)
                self.assertEqual(git(["rev-parse", BRANCH], cwd=self.remote), head)
                published[entry] = (set(value), {key: value[key] for key in (
                    "status", "code", "operation", "branch", "previous_head", "write_status",
                    "possible_write", "guard_executed", "identity", "project")})
            with self.subTest(entry, sample="S12"):
                self.build()
                head = git(["rev-parse", "HEAD"], cwd=self.linked)
                self.lose_the_reply()
                result = self.expected_push(entry, head)
                self.assertEqual((result.returncode, result.stdout), (20, ""), result.stderr)
                value = json.loads(result.stderr)
                self.assertEqual(value["push"], {
                    "operation": self.EXPECTED_PUSH, "branch": BRANCH, "expected_head": head,
                    "first_error": {"stage": "transport", "code": "REMOTE_BRANCH_MOVED"},
                    "possible_write": True, "write_status": "UNKNOWN",
                    "remote_known": True, "observed_remote_head": head,
                    "ledger": {"status": "FAILED", "code": "WORKTREE_OWNER_MISMATCH"}})
                self.assertEqual(git(["rev-parse", BRANCH], cwd=self.remote), head)
                failed[entry] = result.stderr.replace(head, "HEAD")
        self.assertEqual(published["exported"], published["source"])
        self.assertEqual(failed["exported"], failed["source"])

    def test_a_previous_kit_refuses_the_expected_push(self) -> None:
        """S26: a project still on the previous usage bundle."""
        def export_previous(checkout: Path) -> None:
            source = Path(self.temporary.name) / "previous"
            source.mkdir()
            archive = subprocess.run(["git", "archive", self.PREVIOUS_COMMIT], cwd=ROOT, check=False,
                                     capture_output=True)
            if archive.returncode != 0:
                self.fail(f"commit {self.PREVIOUS_COMMIT} is not in this checkout: this test runs the "
                          "previous usage bundle from history and needs a full clone "
                          "(git fetch --unshallow)")
            subprocess.run(["tar", "-x", "-C", str(source)], input=archive.stdout, check=True)
            subprocess.run(["bash", str(source / "codex/tools/usage-bundle.sh"), "--adopt", str(checkout),
                            "--tools", "claude"], check=True, capture_output=True)
        with patch(f"{__name__}.export_tool_kit", export_previous):
            self.build()
        head = git(["rev-parse", "HEAD"], cwd=self.linked)
        result = self.expected_push("exported", head)
        self.assertEqual((result.returncode, result.stdout), (20, ""))
        value = json.loads(result.stderr)
        self.assertEqual(value["code"], "REQUEST_DENIED")
        self.assertNotIn("push", value)
        self.assertEqual(git(["for-each-ref", "refs/heads/" + BRANCH], cwd=self.remote), "")
        self.assertEqual(self.server.git_auth, [])
        old = json.loads(self.run_kit("aisoft-access", "--operation", "git.push.change",
                                      "--branch", BRANCH).stdout)
        self.assertEqual((old["code"], old["pushed_head"]), ("PUBLISHED", head))

    def test_open_pr_refuses_a_first_time_template_add(self) -> None:
        """#445: a template main does not hold is never added through the project source."""
        self.build()
        git(["rm", "-q", "docs/changes/_template/plan.md"], cwd=self.canonical)
        git(["commit", "-q", "-m", "drop plan template"], cwd=self.canonical)
        git(["push", "-q", str(self.remote), "HEAD:refs/heads/main"], cwd=self.canonical)
        git(["merge", "-q", "--no-edit", "--no-ff", "main", "-m", "#7 merge main"], cwd=self.linked)
        directory = self.linked / "docs/changes/7-demo-change"
        spec = directory / self.names["spec"]
        spec.write_text(spec.read_text().replace("git_scope:\n", "git_scope:\n  - docs/changes/_template/plan.md\n", 1))
        (self.linked / "docs/changes/_template/plan.md").write_text("re-added\n")
        git(["add", "-A"], cwd=self.linked)
        git(["commit", "-q", "-m", "#7 T01: re-add plan template"], cwd=self.linked)
        refused = self.run_kit("aisoft-access", "--operation", "git.push.change", "--branch", BRANCH,
                               check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertEqual(json.loads(refused.stderr)["code"], "SCOPE_DENIED", refused.stderr)
        self.assertIn("already canonical on fresh main", refused.stderr)
        self.assertEqual(subprocess.run(["git", "rev-parse", "--verify", "-q", BRANCH], cwd=self.remote,
                                        capture_output=True, text=True).stdout.strip(), "")

    def test_complete_waits_for_deployment_when_every_merge_deploys(self) -> None:
        self.build(lifecycle="application-deploy", verification=True)
        self.run_kit("aisoft", "labels-provision")
        self.gitea.add_issue(7, "demo change", labels=("pr-open",))
        result = self.run_kit("aisoft", "complete", "--apply", "7")
        self.assertIn("requires-deployment", result.stdout)
        self.assertNotIn("completed", self.labels())

    def test_development_route_is_read_from_the_declaration(self) -> None:
        self.build()
        write_declaration(self.linked, change_control="development")
        refused = self.run_kit("aisoft", "resolve-route", "7", "--provider", "claude", check=False)
        self.assertIn("route contradicts provider/policy", refused.stderr)

    def test_development_project_prepares_the_synthetic_ticket(self) -> None:
        """AC-3 step 9: a declared development project reaches complex-development."""
        self.build(change_control="development")
        self.run_kit("aisoft", "labels-provision")
        self.gitea.add_issue(7, "demo change", labels=("approved",))
        # #436: the synthetic T01 reads the spec AC; the Issue body is not the contract.
        self.gitea.issues[7]["body"] = "no acceptance criteria here"
        route = json.loads(self.run_kit("aisoft", "resolve-route", "7", "--provider", "claude").stdout)
        self.assertEqual(route["route"]["process"], "complex-development")
        self.assertEqual(route["differences"], {})
        prepared = json.loads(self.run_kit("aisoft", "prepare-ticket", "7", "T01",
                                           "--provider", "claude").stdout)
        self.assertEqual(prepared["route"]["process"], "complex-development")
        self.assertEqual(prepared["identity"]["plan_path"],
                         "spec:docs/changes/7-demo-change/spec-demo-change-261027.md")


if __name__ == "__main__":
    unittest.main()
