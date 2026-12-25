"""Exercise the public CLI against copies made by the six real installers."""
from __future__ import annotations

import hashlib
import json
import os
import runpy
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(sys.argv.pop(1)).resolve()
CHECKER = REPO / "codex/tools/check-installed-drift.sh"
INSTALLERS = (
    "install-skills", "install-host-role", "install-host-access-broker",
    "architecture/install", "sync/install", "skill-for-claude/install",
)


def run(args, **kwargs):
    return subprocess.run(args, capture_output=True, text=True, **kwargs)


def fingerprint(root):
    result = {}
    for p in sorted(root.rglob("*")):
        name = str(p.relative_to(root))
        st = p.lstat()
        result[name] = (st.st_mode, st.st_mtime_ns,
                        os.readlink(p) if p.is_symlink() else
                        (hashlib.sha256(p.read_bytes()).hexdigest() if st.st_mode & 0o444 else "UNREADABLE")
                        if p.is_file() else None)
    return result


class InstalledDriftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CHECKER.is_file():
            raise AssertionError("public installed-drift CLI has not been implemented")
        cls.temp = tempfile.TemporaryDirectory(prefix="aisoft-installed-drift-")
        cls.base = Path(cls.temp.name).resolve() / "base"
        # Installer fixtures use a local source baseline, independent of a pending
        # PR's differences from the real cached main. Production identity gates
        # remain unchanged; explicit source-drift cases below still fail closed.
        cls.fixture_source = Path(cls.temp.name).resolve() / "source-baseline"
        cls.fixture_source.mkdir()
        for directory in ["codex", "architecture", "sync",
                          "skills", "skill-for-claude", "templates"]:
            shutil.copytree(REPO / directory, cls.fixture_source / directory,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        git_env = {key: value for key, value in os.environ.items()
                   if not key.startswith("GIT_")}
        git_env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                       GIT_TERMINAL_PROMPT="0")
        for args in [["git", "init", "-q", str(cls.fixture_source)],
                     ["git", "-C", str(cls.fixture_source), "add", "."],
                     ["git", "-C", str(cls.fixture_source), "-c", "user.name=Fixture",
                      "-c", "user.email=fixture@example.invalid", "-c", "core.hooksPath=/dev/null",
                      "commit", "-qm", "local fixture baseline"],
                     ["git", "-C", str(cls.fixture_source), "update-ref",
                      "refs/remotes/origin/main", "HEAD"]]:
            p = run(args, env=git_env)
            if p.returncode:
                raise AssertionError(f"fixture source baseline failed: {args}: {p.stderr}")
        home = cls.base / "home"
        system = cls.base / "system"
        arch = cls.base / "custom-architecture"
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                   AISOFT_HOST_ACCESS_INSTALL_ROOT=str(system),
                   AISOFT_HOST_ROLE_INSTALL_ROOT=str(system),
                   AISOFT_SYNC_INSTALL_ROOT=str(system))
        commands = [
            ["bash", "codex/install-skills.sh", str(home)],
            ["bash", "codex/install-host-role.sh"],
            ["bash", "codex/install-host-access-broker.sh"],
            ["bash", "architecture/install.sh", "--prefix", str(arch)],
            ["bash", "sync/install.sh"],
            ["bash", "skill-for-claude/install.sh", str(home)],
        ]
        for args in commands:
            p = run(args, cwd=cls.fixture_source, env=env)
            if p.returncode:
                raise AssertionError(f"fixture installer failed: {args}: {p.stderr}")

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "temp"):
            cls.temp.cleanup()

    def setUp(self):
        self.work = Path(tempfile.mkdtemp(dir=self.temp.name, prefix="case-")).resolve()
        shutil.copytree(self.base, self.work / "installed", symlinks=True)
        self.installed = self.work / "installed"
        self.home = self.installed / "home"
        self.system = self.installed / "system"
        self.arch = self.installed / "custom-architecture"

    def tearDown(self):
        shutil.rmtree(self.work)

    def args(self, repo=None, host=None):
        repo = self.fixture_source if repo is None else repo
        return ["bash", str(CHECKER), "--repo", str(repo),
                "--target-home", str(self.home), "--install-root", str(self.system),
                "--architecture-prefix", str(self.arch), "--json"] + (["--host", "all"] if host is None else ["--host", host])

    def check(self, code=0, extra=(), repo=None, host=None):
        before = fingerprint(self.installed)
        p = run(self.args(repo, host) + list(extra))
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        self.assertEqual(fingerprint(self.installed), before, "checker mutated the installation surface")
        return json.loads(p.stdout)

    def row(self, report, name):
        return next(row for row in report["installers"] if row["installer"] == name)

    def clone_source(self):
        source = self.work / "source"
        source.mkdir()
        # Only repository data; no Git metadata, user home, credentials or live files.
        for directory in ["codex", "architecture", "sync", "skills", "skill-for-claude", "templates"]:
            shutil.copytree(REPO / directory, source / directory,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        return source

    def rotation_record(self):
        return self.system / "usr/local/share/aisoft/credential-rotation-source.json"

    def select_synthetic_helper(self):
        """Comparison fixture only: no executable Go/server or real credentials."""
        binary = self.system / "usr/local/libexec/aisoft/gitea-pat-helper"
        binary.write_bytes(b"SYNTHETIC_COMPARISON_ARTIFACT_NOT_A_REAL_HELPER")
        binary.chmod(0o755)
        helper = self.fixture_source / "codex/tools/gitea-pat-helper"
        lock = json.loads((helper / "build-lock.json").read_text())
        pin = next(item for item in lock["files"] if item["os"] == "linux" and item["arch"] == "arm64")
        digest = hashlib.sha256(binary.read_bytes()).hexdigest()
        head = run(["git", "-C", str(self.fixture_source), "rev-parse", "HEAD"]).stdout.strip()
        evidence = {
            "schema": "aisoft-gitea-pat-helper-build/v1", "toolchain": lock["version"],
            "toolchain_input": {"filename": pin["filename"], "sha256": pin["sha256"],
                                "extracted_tree_sha256": "9" * 64},
            "platform": "linux/arm64", "gitea": lock["gitea"], "sha256": digest,
            "go_mod_sha256": hashlib.sha256((helper / "go.mod").read_bytes()).hexdigest(),
            "go_sum_sha256": hashlib.sha256((helper / "go.sum").read_bytes()).hexdigest(),
            "build_info": "SYNTHETIC_BUILD_INFO_DO_NOT_PRINT", "source_commit": head,
            "source_dirty": False,
            "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in helper.glob("*.go")},
        }
        public = self.work / "public-build/gitea-pat-helper.provenance.json"
        public.parent.mkdir()
        public.write_text(json.dumps(evidence))
        record = json.loads(self.rotation_record().read_text())
        record["helper"] = {"sha256": digest, "platform": "linux/arm64", "model": "1.26.4", "toolchain": "go1.26.3"}
        self.rotation_record().write_text(json.dumps(record))
        return public, binary

    def test_rotation_new_targets_missing_old_bytes_and_restore(self):
        paths = [self.system / "usr/local/libexec/aisoft/rotate-gitea-service-account", self.rotation_record()]
        for path in paths:
            original = path.read_bytes()
            path.unlink()
            row = self.row(self.check(1), "install-host-access-broker")
            self.assertTrue(any(g["reason"] == "missing" and g["target"] == str(path) for g in row["gaps"]))
            path.write_bytes(original)
            self.check()
        path = paths[0]
        original = path.read_bytes()
        path.write_bytes(b"X" + original[1:])
        row = self.row(self.check(1), "install-host-access-broker")
        self.assertTrue(any(g["reason"] == "bytes-differ" and g["target"] == str(path) for g in row["gaps"]))
        path.write_bytes(original)
        self.check()

    def test_rotation_null_is_local_not_remote_and_ignores_retained_binary(self):
        binary = self.system / "usr/local/libexec/aisoft/gitea-pat-helper"
        os.mkfifo(binary)
        # FIFO must remain untouched: no retained-helper read or stat required.
        p = run(self.args(), timeout=15)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        rotation = self.row(json.loads(p.stdout), "install-host-access-broker")["rotation"]
        self.assertEqual(rotation["local_helper"], "LOCAL_HELPER_NOT_DECLARED")
        self.assertEqual(rotation["capability"], "NOT_ASSESSED")
        self.assertNotIn("DISABLED", json.dumps(rotation))

    def test_rotation_metadata_schema_binding_and_secret_redaction(self):
        path = self.rotation_record()
        original = path.read_bytes()
        base = json.loads(original)
        cases = [b"invalid SYNTHETIC_RECORD_SECRET_DO_NOT_PRINT",
                 b'{"version":1,"version":1}',
                 json.dumps({**base, "secret": "SYNTHETIC_RECORD_SECRET_DO_NOT_PRINT"}).encode(),
                 json.dumps({**base, "source_sha": "0" * 40}).encode(),
                 json.dumps({**base, "merged_main": False}).encode(),
                 json.dumps({**base, "files": {"/private/secret": "0" * 64}}).encode(),
                 json.dumps({**base, "files": {name: "0" * 64 for name in base["files"]}}).encode(),
                 json.dumps({**base, "helper": {"path": "/private/secret"}}).encode(),
                 json.dumps({**base, "version": True}).encode()]
        for data in cases:
            with self.subTest(case=hashlib.sha256(data).hexdigest()[:8]):
                path.write_bytes(data)
                row = self.row(self.check(1), "install-host-access-broker")
                self.assertEqual(row["result"], "GAP")
                self.assertNotIn("SYNTHETIC_RECORD_SECRET_DO_NOT_PRINT", json.dumps(row))
                path.write_bytes(original)
                self.check()

    def test_rotation_helper_needs_independent_evidence_and_matches_it(self):
        public, binary = self.select_synthetic_helper()
        row = self.row(self.check(1), "install-host-access-broker")
        self.assertTrue(any(g["reason"] == "helper-provenance-required" for g in row["gaps"]))
        extra = ["--pat-helper-provenance", str(public)]
        report = self.check(extra=extra)
        row = self.row(report, "install-host-access-broker")
        self.assertEqual(row["rotation"]["local_helper"], "MATCHES_DECLARED_BUILD")
        self.assertEqual(row["rotation"]["capability"], "NOT_ASSESSED")
        self.assertNotIn("SYNTHETIC_BUILD_INFO_DO_NOT_PRINT", json.dumps(report))
        original = binary.read_bytes()
        binary.write_bytes(b"X" + original[1:])
        self.assertEqual(self.row(self.check(1, extra=extra), "install-host-access-broker")["result"], "GAP")
        binary.unlink()
        self.check(1, extra=extra)
        binary.write_bytes(original)
        binary.chmod(0o755)
        self.check(extra=extra)

    def test_rotation_external_evidence_schema_pins_and_source_rejection(self):
        public, _binary = self.select_synthetic_helper()
        extra = ["--pat-helper-provenance", str(public)]
        original = public.read_bytes()
        base = json.loads(original)
        updates = [{"source_commit": "0" * 40}, {"source_dirty": True}, {"source_dirty": 0},
                   {"platform": "darwin/arm64"}, {"toolchain": "go0.0.0"},
                   {"source_sha256": {}}, {"go_mod_sha256": "0" * 64}, {"go_sum_sha256": "0" * 64},
                   {"gitea": {}}, {"toolchain_input": {}}, {"sha256": "0" * 64},
                   {"Dir": "/private/secret"}, {"schema": "unexpected"}]
        for fields in updates:
            with self.subTest(fields=sorted(fields)):
                public.write_text(json.dumps({**base, **fields}))
                self.check(1, extra=extra)
                public.write_bytes(original)
                self.check(extra=extra)
        public.write_bytes(b'{"schema":"duplicate","schema":"duplicate"}')
        self.check(1, extra=extra)
        public.write_bytes(original)
        self.check(extra=extra)

    def test_rotation_explicit_helper_evidence_when_not_selected_is_gap_without_read(self):
        public = self.work / "gitea-pat-helper.provenance.json"
        os.mkfifo(public)
        p = run(self.args() + ["--pat-helper-provenance", str(public)], timeout=15)
        self.assertEqual(p.returncode, 1, p.stderr + p.stdout)
        self.assertIn("helper-not-selected", p.stdout)

    def advanced_main(self, edits=None, name="advanced"):
        """Clone the installed source commit and advance main past it by one commit (#406)."""
        clone = self.work / name
        p = run(["git", "clone", "-q", str(self.fixture_source), str(clone)])
        self.assertEqual(p.returncode, 0, p.stderr)
        for relative, suffix in (edits or {"NOTES.md": "documentation-only change\n"}).items():
            path = clone / relative
            path.write_bytes((path.read_bytes() if path.exists() else b"") + suffix.encode())
        for args in [["git", "-C", str(clone), "add", "."],
                     ["git", "-C", str(clone), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                      "-c", "core.hooksPath=/dev/null", "commit", "-qm", "advance main"],
                     ["git", "-C", str(clone), "update-ref", "refs/remotes/origin/main", "HEAD"]]:
            p = run(args)
            self.assertEqual(p.returncode, 0, p.stderr)
        return clone

    def test_rotation_source_may_be_an_ancestor_of_main(self):
        clone = self.advanced_main()
        report = self.check(repo=clone)
        self.assertTrue(all(r["result"] == "PASS" for r in report["installers"]))

    def test_rotation_source_change_after_install_is_gap(self):
        clone = self.advanced_main({"codex/runtime/aisoft_host_access/credential_rotation.py": "\n# changed after install\n"})
        row = self.row(self.check(1, repo=clone), "install-host-access-broker")
        self.assertTrue(any(g["reason"] == "rotation-file-digest-differ" for g in row["gaps"]), row["gaps"])

    def test_rotation_source_outside_main_history_is_gap(self):
        clone = self.advanced_main()
        side = run(["git", "-C", str(clone), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "commit-tree", "-m", "unrelated", "HEAD^{tree}"])
        self.assertEqual(side.returncode, 0, side.stderr)
        path = self.rotation_record()
        original = path.read_bytes()
        base = json.loads(original)
        # A real commit outside main's history, symbolic names and option-shaped values.
        base_commit = base["source_sha"]
        tag = run(["git", "-C", str(clone), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                   "tag", "-a", "-m", "annotated", "installed", base_commit])
        self.assertEqual(tag.returncode, 0, tag.stderr)
        tag_object = run(["git", "-C", str(clone), "rev-parse", "installed"]).stdout.strip()
        tree = run(["git", "-C", str(clone), "rev-parse", f"{base_commit}^{{tree}}"]).stdout.strip()
        self.assertNotEqual(tag_object, base_commit)
        # merge-base would peel the tag object to its ancestor commit; the type pin must not.
        for value in [side.stdout.strip(), tag_object, tree, "HEAD", "HEAD~1", "--all", "0" * 40, "0" * 64, ""]:
            with self.subTest(value=value):
                path.write_text(json.dumps({**base, "source_sha": value}))
                row = self.row(self.check(1, repo=clone), "install-host-access-broker")
                self.assertTrue(any(g["reason"] == "rotation-source-binding" for g in row["gaps"]), row["gaps"])
                path.write_bytes(original)
                self.check(repo=clone)

    def test_rotation_helper_build_binds_install_commit_not_head(self):
        public, _binary = self.select_synthetic_helper()
        extra = ["--pat-helper-provenance", str(public)]
        clone = self.advanced_main()
        self.assertEqual(self.row(self.check(extra=extra, repo=clone), "install-host-access-broker")["result"], "PASS")
        original = public.read_bytes()
        head = run(["git", "-C", str(clone), "rev-parse", "HEAD"]).stdout.strip()
        public.write_text(json.dumps({**json.loads(original), "source_commit": head}))
        row = self.row(self.check(1, extra=extra, repo=clone), "install-host-access-broker")
        self.assertTrue(any(g["reason"] == "helper-provenance-binding" for g in row["gaps"]), row["gaps"])
        public.write_bytes(original)
        go = sorted((self.fixture_source / "codex/tools/gitea-pat-helper").glob("*.go"))[0]
        changed = self.advanced_main({go.relative_to(self.fixture_source).as_posix(): "\n// changed after install\n"},
                                     name="advanced-helper")
        row = self.row(self.check(1, extra=extra, repo=changed), "install-host-access-broker")
        self.assertTrue(any(g["reason"] in {"helper-build-input-differ", "helper-source-differ"}
                            for g in row["gaps"]), row["gaps"])
        # build.py is a build input that no per-file digest in the receipt names.
        build = self.advanced_main({"codex/tools/gitea-pat-helper/build.py": "\n# changed build input\n"},
                                   name="advanced-build")
        row = self.row(self.check(1, extra=extra, repo=build), "install-host-access-broker")
        self.assertTrue(any(g["reason"] == "helper-build-input-differ" for g in row["gaps"]), row["gaps"])

    def test_rotation_new_files_links_fifo_and_permissions_fail_closed(self):
        public, binary = self.select_synthetic_helper()
        extra = ["--pat-helper-provenance", str(public)]
        private = self.work / "private-sentinel"
        private.write_text("NEW_FILE_SECRET_MUST_NOT_BE_READ")
        for path in [self.rotation_record(), binary, public]:
            original = path.read_bytes()
            mode = path.stat().st_mode & 0o777
            for kind in ["symlink", "fifo", "unreadable"]:
                with self.subTest(path=path.name, kind=kind):
                    path.unlink()
                    if kind == "symlink":
                        path.symlink_to(private)
                    elif kind == "fifo":
                        os.mkfifo(path)
                    else:
                        path.write_bytes(original)
                        path.chmod(0)
                    p = run(self.args() + extra, timeout=15)
                    self.assertEqual(p.returncode, 1, p.stderr + p.stdout)
                    self.assertNotIn("NEW_FILE_SECRET_MUST_NOT_BE_READ", p.stdout + p.stderr)
                    path.unlink()
                    path.write_bytes(original)
                    path.chmod(mode)
                    self.check(extra=extra)
        directory = public.parent
        moved = self.work / "moved-public"
        directory.rename(moved)
        directory.symlink_to(moved, target_is_directory=True)
        self.check(1, extra=extra)

    def test_rotation_source_only_zero_target_and_external_artifact_access(self):
        public, _binary = self.select_synthetic_helper()
        script = REPO / "codex/tools/check-installed-drift.py"
        harness = r'''
import os, pathlib, runpy, sys
script, target, artifact = sys.argv[1:4]
namespace = runpy.run_path(script, run_name="test_seam")
blocked = [pathlib.Path(target), pathlib.Path(artifact)]
def forbidden(value):
    if isinstance(value, (str, bytes, os.PathLike)):
        path = pathlib.Path(os.fsdecode(value))
        if any(path == root or path.is_relative_to(root) for root in blocked):
            raise RuntimeError("SOURCE_ONLY_TARGET_ACCESS")
for name in ("open", "stat", "lstat", "readlink"):
    original = getattr(os, name)
    def guard(path, *args, _original=original, **kwargs):
        forbidden(path)
        return _original(path, *args, **kwargs)
    setattr(os, name, guard)
original_resolve = pathlib.Path.resolve
def resolve(path, *args, **kwargs):
    forbidden(path)
    return original_resolve(path, *args, **kwargs)
pathlib.Path.resolve = resolve
raise SystemExit(namespace["main"](sys.argv[4:]))
'''
        p = run([sys.executable, "-B", "-c", harness, str(script), str(self.installed), str(public.parent)]
                + self.args()[2:] + ["--source-only", "--pat-helper-provenance", str(public)], timeout=20)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        report = json.loads(p.stdout)
        self.assertTrue(all(row["scope"] == "SOURCE" for row in report["installers"]))
        self.assertNotIn("MATCHES_DECLARED_BUILD", p.stdout)

    def test_rotation_helper_inputs_participate_in_source_identity(self):
        source = self.clone_source()
        for args in [["git", "init", "-q", str(source)], ["git", "-C", str(source), "add", "."],
                     ["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                      "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture baseline"],
                     ["git", "-C", str(source), "update-ref", "refs/remotes/origin/main", "HEAD"]]:
            self.assertEqual(run(args).returncode, 0)
        helper = source / "codex/tools/gitea-pat-helper"
        for name in ["build.py", "build-lock.json", "go.mod", "go.sum", "helper.go"]:
            path = helper / name
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            report = self.check(extra=["--source-only"], repo=source)
            self.assertFalse(report["source"]["managed_source_matches_cached_main"], name)
            path.write_bytes(original)
        added = helper / "untracked_fixture.go"
        added.write_text("// fixture\n")
        self.assertFalse(self.check(extra=["--source-only"], repo=source)["source"]["managed_source_matches_cached_main"])

    def test_rotation_required_source_inputs_cannot_be_missing_or_linked(self):
        source = self.clone_source()
        helper = source / "codex/tools/gitea-pat-helper"
        private = self.work / "private-source"
        private.write_text("SOURCE_SECRET_MUST_NOT_BE_READ")
        for name in ["build.py", "build-lock.json", "go.mod", "go.sum", "main.go", "helper.go"]:
            path = helper / name
            original = path.read_bytes()
            for kind in ["missing", "symlink", "unreadable"]:
                with self.subTest(name=name, kind=kind):
                    path.unlink()
                    if kind == "symlink":
                        path.symlink_to(private)
                    elif kind == "unreadable":
                        path.write_bytes(original)
                        path.chmod(0)
                    p = run(self.args(source) + ["--source-only"])
                    self.assertEqual(p.returncode, 2, p.stderr + p.stdout)
                    self.assertNotIn("SOURCE_SECRET_MUST_NOT_BE_READ", p.stdout + p.stderr)
                    if path.is_symlink() or path.exists():
                        path.unlink()
                    path.write_bytes(original)
                    path.chmod(0o644)
        lock = helper / "build-lock.json"
        original = lock.read_bytes()
        for content in ['invalid JSON', '{"version":"go1.26.3","version":"go1.26.3"}',
                        json.dumps({**json.loads(original), "version": "go0.0.0"})]:
            lock.write_text(content)
            self.check(2, extra=["--source-only"], repo=source)
        lock.write_bytes(original)
        self.check(extra=["--source-only"], repo=source)

    def test_all_six_real_installer_fixtures_pass(self):
        report = self.check()
        self.assertEqual(tuple(r["installer"] for r in report["installers"]), INSTALLERS)
        self.assertTrue(all(r["result"] == "PASS" for r in report["installers"]))
        self.assertEqual(report["source"]["remote_freshness"], "EXTERNAL_EVIDENCE_REQUIRED")

    def committed_source(self, baseline=None):
        source = self.clone_source()
        source = source.rename(Path(tempfile.mkdtemp(dir=self.work, prefix="source-")) / "repo")
        if baseline is not None:
            (source / "codex/config/installed-drift-baseline.json").write_text(json.dumps(baseline))
        for args in [["git", "init", "-q", str(source)], ["git", "-C", str(source), "add", "."],
                     ["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                      "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture baseline"],
                     ["git", "-C", str(source), "update-ref", "refs/remotes/origin/main", "HEAD"]]:
            p = run(args)
            self.assertEqual(p.returncode, 0, p.stderr)
        return source

    def baseline(self):
        return json.loads((REPO / "codex/config/installed-drift-baseline.json").read_text())

    def test_hosts_skip_surfaces_outside_applies_to_without_reading(self):
        # #397: architecture and sync belong to target hosts; skills to the Mac.
        for host, skipped in [("mac", {"architecture/install", "sync/install"}),
                              ("vm", {"install-skills", "skill-for-claude/install",
                                      "architecture/install", "sync/install"}),
                              ("target", {"install-skills", "skill-for-claude/install",
                                          "install-host-role", "install-host-access-broker"})]:
            shutil.rmtree(self.arch / "share")  # unreadable for a SKIP, fatal otherwise
            report = self.check(1 if host == "target" else 0, host=host)
            self.assertEqual({r["installer"] for r in report["installers"] if r["result"] == "SKIP"}, skipped, host)
            self.assertTrue(all(r["scope"] == "SKIPPED" and r["gaps"] == [] for r in report["installers"]
                                if r["result"] == "SKIP"))
            self.assertEqual(report["host"], host)
            shutil.copytree(self.base / "custom-architecture/share", self.arch / "share", symlinks=True)

    def test_ratchet_regression_hold_and_tighten(self):
        # The rotation record binds the broker surface to the fixture source, so a
        # second source would read GAP there anyway; host-role carries no binding.
        target = self.system / "usr/local/share/aisoft/host-capabilities.json"
        target.unlink()
        self.check(0, host="target")  # host-role is SKIP there and the file is never read
        report = self.check(1, host="vm")
        entry = next(e for e in report["ratchet"] if e["installer"] == "install-host-role")
        self.assertEqual(entry["status"], "regressed")
        held = self.baseline()
        held["hosts"]["vm"]["install-host-role"] = "GAP"
        held["hosts"]["vm"]["install-host-access-broker"] = "GAP"
        source = self.committed_source(held)
        report = self.check(0, host="vm", repo=source)
        self.assertEqual(report["result"], "PASS")
        self.assertIn({"installer": "install-host-role", "baseline": "GAP", "result": "GAP",
                       "status": "held"}, report["ratchet"])
        shutil.copy2(self.base / "system/usr/local/share/aisoft/host-capabilities.json", target)
        report = self.check(0, host="vm", repo=source)
        self.assertIn({"installer": "install-host-role", "baseline": "GAP", "result": "PASS",
                       "status": "tighten"}, report["ratchet"])

    def test_uncommitted_baseline_relaxation_is_a_source_gap(self):
        source = self.committed_source()
        relaxed = self.baseline()
        relaxed["hosts"]["vm"]["install-host-role"] = "GAP"
        (source / "codex/config/installed-drift-baseline.json").write_text(json.dumps(relaxed))
        (self.system / "usr/local/share/aisoft/host-capabilities.json").unlink()
        report = self.check(1, host="vm", repo=source)
        self.assertEqual(report["source"]["result"], "GAP")
        self.assertFalse(report["source"]["managed_source_matches_cached_main"])

    def test_baseline_must_match_applies_to(self):
        for mutate in [lambda b: b["hosts"]["vm"].__setitem__("install-skills", "PASS"),
                       lambda b: b["hosts"]["mac"].__setitem__("install-skills", "SKIP"),
                       lambda b: b["hosts"].pop("target"),
                       lambda b: b["hosts"]["mac"].pop("sync/install")]:
            broken = self.baseline()
            mutate(broken)
            report = self.check(2, extra=["--source-only"], repo=self.committed_source(broken))
            self.assertIn(report["error"]["reason"], {"invalid-drift-baseline", "baseline-applies-to-mismatch"})

    def test_installed_mode_needs_a_host_off_macos(self):
        p = run(self.args()[:-2])
        if sys.platform == "darwin":
            self.assertEqual(json.loads(p.stdout)["host"], "mac")
        else:
            self.assertEqual(p.returncode, 2, p.stdout)
            self.assertEqual(json.loads(p.stdout)["error"]["reason"], "host-required")

    def test_vm_host_on_macos_real_root_is_refused_413(self):
        import contextlib, io
        from unittest import mock
        namespace = runpy.run_path(str(REPO / "codex/tools/check-installed-drift.py"), run_name="test_seam")

        seams = namespace["main"].__globals__

        def main(*extra, fail_fast=False):
            out = io.StringIO()
            # A refused run must not reach the host's real installation surface,
            # not even in the reverse proof against the unfixed checker.
            guards = {name: mock.Mock(side_effect=AssertionError(f"{name} reached the real root"))
                      for name in ("macos_system_aliases", "inspect_surface")} if fail_fast else {}
            with mock.patch.object(sys, "platform", "darwin"), mock.patch.dict(seams, guards), \
                    contextlib.redirect_stdout(out):
                code = seams["main"](["--repo", str(self.fixture_source), "--json", *extra])
            for guard in guards.values():
                guard.assert_not_called()
            return code, json.loads(out.getvalue())

        for root in ("/", "//", "/./"):
            with self.subTest(root=root):
                code, report = main("--host", "vm", "--install-root", root, fail_fast=True)
                self.assertEqual((code, report["result"]), (2, "ERROR"), report)
                self.assertEqual(report["error"]["reason"], "host-mismatch")
                self.assertIn("/usr/local/bin/orb -m", report["error"]["detail"])
                self.assertEqual(report["installers"], [])
        # Synthetic roots and source-only stay valid on macOS.
        code, report = main("--host", "vm", "--source-only")
        self.assertEqual(code, 0, report)
        code, report = main("--host", "vm", "--target-home", str(self.home),
                            "--install-root", str(self.system), "--architecture-prefix", str(self.arch))
        self.assertNotIn("error", report)
        self.assertTrue(report["installers"])

    def test_macos_system_link_alias_is_narrow(self):
        namespace = runpy.run_path(str(REPO / "codex/tools/check-installed-drift.py"), run_name="test_seam")
        aliases = namespace["macos_system_aliases"]
        self.assertEqual(aliases(self.system, "mac"), {})
        self.assertEqual(aliases(Path("/"), "vm"), {})
        surface = namespace["Surface"]("install-host-role")
        surface.files.append((REPO / "x", Path("/etc/aisoft/a.json"), Path("/")))
        surface.absent.append((Path("/etcetera/b"), Path("/")))
        namespace["apply_aliases"]([surface], {Path("/etc"): Path("/private/etc")})
        self.assertEqual(surface.files[0][1], Path("/private/etc/aisoft/a.json"))
        self.assertEqual(surface.absent[0][0], Path("/etcetera/b"))

    def test_missing_new_module_equal_count_and_restore(self):
        for installer, directory in [
            ("install-host-access-broker", self.system / "usr/local/lib/aisoft-host-access"),
        ]:
            for filename in ("aisoft_worktree_owner.py", "aisoft_main_integration.py"):
                p = directory / filename
                renamed = p.with_name("old_other_module.py")
                p.rename(renamed)
                report = self.check(1)
                row = self.row(report, installer)
                self.assertEqual(row["result"], "GAP")
                self.assertTrue(any(e["target"] == str(p) and e["reason"] == "missing" for e in row["gaps"]))
                renamed.rename(p)
                self.check()

    def test_equal_operations_do_not_hide_old_bytes(self):
        p = self.system / "usr/local/lib/aisoft-host-access/aisoft_host_access/broker.py"
        original = p.read_bytes()
        p.write_bytes(b"#" + original[1:])
        report = self.check(1)
        row = self.row(report, "install-host-access-broker")
        self.assertEqual(row["quantities"]["operations"]["expected"], row["quantities"]["operations"]["installed"])
        self.assertTrue(any(e["reason"] == "bytes-differ" and e["target"] == str(p) for e in row["gaps"]))
        p.write_bytes(original)
        self.check()

    def test_each_installer_reports_missing_target_and_restoration(self):
        targets = {
            "install-skills": self.home / ".agents/skills/issue-session-flow/SKILL.md",
            "install-host-role": self.system / "usr/local/libexec/aisoft/verify-host-role",
            "install-host-access-broker": self.system / "usr/local/libexec/aisoft/host-access-broker",
            "architecture/install": self.arch / "share/aisoft-architecture/catalog.json",
            "sync/install": self.system / "etc/systemd/system/aisoft-inbound-sync@.timer",
            "skill-for-claude/install": self.home / ".claude/skills/aisoft-platform/references/onboarding-runbook.md",
        }
        for name, p in targets.items():
            with self.subTest(installer=name):
                old = p.read_bytes()
                p.unlink()
                row = self.row(self.check(1), name)
                self.assertEqual(row["result"], "GAP")
                self.assertTrue(any(g["target"] == str(p) for g in row["gaps"]))
                p.write_bytes(old)
                self.check()

    def test_pinned_catalog_snapshot_is_an_architecture_target(self):
        # #409: a project may pin an older published revision; its installed
        # snapshot is checked byte for byte like the current catalog.
        p = self.arch / "share/aisoft-architecture/catalog-releases/2026.08.3/profiles/linux-node-postgres-v1.json"
        original = p.read_bytes()
        p.write_bytes(original.replace(b"1.1.2", b"1.1.3", 1))
        row = self.row(self.check(1), "architecture/install")
        self.assertTrue(any(g["reason"] == "bytes-differ" and g["target"] == str(p) for g in row["gaps"]))
        p.unlink()
        row = self.row(self.check(1), "architecture/install")
        self.assertTrue(any(g["reason"] == "missing" and g["target"] == str(p) for g in row["gaps"]))
        p.write_bytes(original)
        self.check()

    def test_changed_quantities_and_invalid_json(self):
        p = self.system / "usr/local/share/aisoft/host-capabilities.json"
        original = p.read_bytes()
        doc = json.loads(original)
        doc["capabilities"].pop(next(iter(doc["capabilities"])))
        p.write_text(json.dumps(doc))
        q = self.row(self.check(1), "install-host-role")["quantities"]["capabilities"]
        self.assertNotEqual(q["expected"], q["installed"])
        p.write_text("invalid JSON with private placeholder SHOULD_NOT_PRINT")
        report = self.check(1)
        self.assertNotIn("SHOULD_NOT_PRINT", json.dumps(report))
        p.write_bytes(original)
        self.check()

    def test_catalog_matrix_revisions_and_schema_count(self):
        for name, path, key, label in [
            ("architecture/install", self.arch / "share/aisoft-architecture/catalog.json", "revision", "catalog revision"),
        ]:
            old = path.read_bytes()
            doc = json.loads(old)
            doc[key] = "old-revision"
            path.write_text(json.dumps(doc))
            q = self.row(self.check(1), name)["quantities"][label]
            self.assertNotEqual(q["expected"], q["installed"])
            path.write_bytes(old)
            self.check()

    def test_missing_all_components_is_gap_not_skip(self):
        shutil.rmtree(self.installed)
        self.installed.mkdir()
        report = self.check(1)
        self.assertTrue(all(r["result"] == "GAP" for r in report["installers"]))

    def test_symlink_and_fifo_are_not_read(self):
        p = self.system / "usr/local/libexec/aisoft/verify-host-role"
        original = p.read_bytes()
        p.unlink()
        secret = self.work / "auth.json"
        secret.write_text("DO_NOT_READ_SECRET")
        p.symlink_to(secret)
        report = self.check(1)
        self.assertNotIn("DO_NOT_READ_SECRET", json.dumps(report))
        self.assertTrue(any(g["reason"] == "symlink" for g in self.row(report, "install-host-role")["gaps"]))
        p.unlink()
        os.mkfifo(p)
        # fingerprint must not open FIFOs, nor should the checker.
        out = run(self.args(), timeout=20)
        self.assertEqual(out.returncode, 1)
        self.assertIn("not-regular", out.stdout)
        p.unlink()
        p.write_bytes(original)
        self.check()

    def test_symlink_parent_is_gap_without_following(self):
        directory = self.system / "usr/local/lib/aisoft-host-access/aisoft_host_access"
        moved = self.work / "protected-modules"
        directory.rename(moved)
        directory.symlink_to(moved, target_is_directory=True)
        report = self.check(1)
        self.assertTrue(any(g["reason"] == "symlink-parent"
                            for g in self.row(report, "install-host-access-broker")["gaps"]))

    def test_zero_permission_is_gap(self):
        p = self.system / "usr/local/libexec/aisoft/verify-host-role"
        p.chmod(0)
        try:
            report = self.check(1)
            self.assertTrue(any(g["reason"] == "unreadable" for g in self.row(report, "install-host-role")["gaps"]))
        finally:
            p.chmod(0o755)

    def test_matt_current_and_skill_links_are_verified(self):
        current = self.home / ".agents/vendor/mattpocock/current"
        current.unlink()
        current.symlink_to("releases/old")
        row = self.row(self.check(1), "install-skills")
        self.assertTrue(any(g["reason"] == "link-target-differ" for g in row["gaps"]))
        current.unlink()
        current.symlink_to("releases/v1.3.1")
        link = self.home / ".agents/skills/triage"
        link.unlink()
        link.symlink_to("../vendor/mattpocock/current/skills/engineering/implement")
        self.assertEqual(self.row(self.check(1), "install-skills")["result"], "GAP")

    def test_retired_matt_link_is_gap_but_unmanaged_entry_is_preserved(self):
        target = self.home / ".agents/skills/resolving-merge-conflicts"
        target.symlink_to("../vendor/mattpocock/current/skills/engineering/resolving-merge-conflicts")
        row = self.row(self.check(1), "install-skills")
        self.assertTrue(any(g["reason"] == "retired-managed-link-present" for g in row["gaps"]))
        target.unlink()
        target.mkdir()
        (target / "SKILL.md").write_text("standalone, not managed")
        self.assertEqual(self.row(self.check(), "install-skills")["result"], "PASS")
        self.assertEqual((target / "SKILL.md").read_text(), "standalone, not managed")

    def test_exact_tree_extra_and_non_managed_boundaries(self):
        extra = self.home / ".claude/skills/issue-session-flow/unexpected.md"
        extra.write_text("unexpected")
        row = self.row(self.check(1), "skill-for-claude/install")
        self.assertTrue(any(g["reason"] == "unexpected-entry" and g["target"] == str(extra) for g in row["gaps"]))
        extra.unlink()
        for p in [self.home / ".codex/auth.json", self.home / ".config/aisoft/projects/private.env",
                  self.home / ".agents/skills/unrelated/SKILL.md",
                  self.system / "usr/local/lib/aisoft-host-access/aisoft_worktree_owner.py.previous"]:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("NEVER_PRINT_PRIVATE_FILE")
        self.check()

    def test_source_only_never_reads_target_home(self):
        shutil.rmtree(self.installed)
        self.installed.mkdir()
        report = self.check(extra=["--source-only"])
        self.assertEqual(report["mode"], "source-only")
        self.assertTrue(all(r["scope"] == "SOURCE" for r in report["installers"]))
        self.assertNotIn("INSTALLED", json.dumps(report))

    def test_parent_replacement_cannot_read_private_target(self):
        # Deterministic replacement between the preliminary stat and open.
        # The checker is loaded but main is not invoked; only the read seam runs.
        script = REPO / "codex/tools/check-installed-drift.py"
        harness = r'''
import os, pathlib, runpy, sys
namespace = runpy.run_path(sys.argv[1], run_name="test_seam")
root = pathlib.Path(sys.argv[2])
target = root / "managed/file"
original = namespace["read_bytes"].__globals__["checked_stat"]
def swap(path, boundary, **kwargs):
    result = original(path, boundary, **kwargs)
    (root / "managed").rename(root / "old")
    (root / "managed").symlink_to(root / "private", target_is_directory=True)
    return result
namespace["read_bytes"].__globals__["checked_stat"] = swap
try:
    namespace["read_bytes"](target, root)
except namespace["InspectionError"]:
    raise SystemExit(0)
raise SystemExit("unexpected read through replaced parent")
'''
        root = self.work / "race"
        for name in ("managed", "private"):
            (root / name).mkdir(parents=True)
            (root / name / "file").write_text("PRIVATE_SENTINEL" if name == "private" else "public")
        p = run([sys.executable, "-B", "-c", harness, str(script), str(root)])
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertNotIn("PRIVATE_SENTINEL", p.stdout + p.stderr)

    def test_matt_source_content_and_manifest_integrity(self):
        source = self.clone_source()
        snapshot = source / "codex/vendor/mattpocock/v1.3.1"
        manifest = snapshot / "manifest.json"
        original = manifest.read_bytes()
        for field in ("license_sha256", "sha256", "control_sha256"):
            doc = json.loads(original)
            (doc if field == "license_sha256" else doc["skills"][0])[field] = "0" * 64
            manifest.write_text(json.dumps(doc))
            self.assertIn("matt-manifest-contract-differ", json.dumps(self.check(2, repo=source)))
        manifest.write_bytes(original)
        license_file = snapshot / "LICENSE"
        license_file.write_text("changed license")
        self.assertIn("matt-license-hash-differ", json.dumps(self.check(2, repo=source)))
        shutil.copyfile(REPO / "codex/vendor/mattpocock/v1.3.1/LICENSE", license_file)
        skill = snapshot / json.loads(original)["skills"][0]["path"]
        skill.write_text(skill.read_text() + "\nchanged source\n")
        self.assertIn("matt-skill-hash-differ", json.dumps(self.check(2, repo=source)))

    def test_installer_changes_and_new_installer_fail_source_validation(self):
        source = self.clone_source()
        p = source / "codex/install-host-role.sh"
        p.write_text(p.read_text() + '\ninstall -m 644 new.json "$SHARE_DIR/new.json"\n')
        self.assertIn("installer-mapping-stale", json.dumps(self.check(2, repo=source)))
        shutil.copyfile(REPO / "codex/install-host-role.sh", p)
        # #379: the shared skill-manifest parser decides both skill installs.
        parser = source / "codex/lib/skills-manifest.sh"
        parser.write_text(parser.read_text() + "\nAISOFT_SKILL_NAMES=()\n")
        self.assertIn("installer-mapping-stale", json.dumps(self.check(2, repo=source)))
        shutil.copyfile(REPO / "codex/lib/skills-manifest.sh", parser)
        other = source / "codex/new-component/install.sh"
        other.parent.mkdir(parents=True)
        other.write_text('aisoft_install_source_guard new-component "$ROOT" operations 1\n')
        self.assertIn("installer-set-mismatch", json.dumps(self.check(2, repo=source)))

    def test_top_level_worktrees_do_not_change_the_report(self):
        def outcomes():
            runs = (run(self.args()), run(self.args() + ["--source-only"]))
            return [(p.returncode, p.stdout) for p in runs]
        before = outcomes()
        self.assertEqual([code for code, _ in before], [0, 0])
        nested = self.fixture_source / "worktrees"
        self.addCleanup(shutil.rmtree, nested, True)
        pins = runpy.run_path(str(CHECKER.with_suffix(".py")), run_name="pins")["INSTALLER_PINS"]
        for relative in pins:
            copy = nested / "issue-1-other" / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(self.fixture_source / relative, copy)
        (nested / "issue-1-other/codex/install-new.sh").write_text(
            'aisoft_install_source_guard new-component "$ROOT" operations 1\n')
        self.assertEqual(outcomes(), before)

    def test_own_installer_set_still_fails_closed_beside_worktrees(self):
        source = self.clone_source()
        self.check(0, repo=source, extra=["--source-only"])
        # Only the checked directory's own top level is skipped.
        deeper = source / "codex/worktrees/install.sh"
        deeper.parent.mkdir()
        deeper.write_text('aisoft_install_source_guard new-component "$ROOT" operations 1\n')
        self.assertIn("installer-set-mismatch", json.dumps(self.check(2, repo=source)))
        deeper.unlink()
        # A copy inside a top-level worktree does not stand in for a missing installer.
        spare = source / "worktrees/issue-1-other/sync/install.sh"
        spare.parent.mkdir(parents=True)
        (source / "sync/install.sh").rename(spare)
        self.assertIn("installer-set-mismatch", json.dumps(self.check(2, repo=source)))

    def test_retired_broker_target_is_gap_without_reading(self):
        # #380 retired the routine pilot rollback the same way as the keychain helper;
        # #391 retired the VM profile migration tool and its runtime module.
        libexec = self.system / "usr/local/libexec/aisoft"
        lib = self.system / "usr/local/lib/aisoft-host-access/aisoft_host_access"
        for path in (libexec / "keychain-acl-audit.previous", libexec / "rollback-gitea-routine-pilot",
                     libexec / "project-profile-migration", lib / "profiles.py"):
            path.write_text("retired")
            row = self.row(self.check(1), "install-host-access-broker")
            self.assertTrue(any(g["reason"] == "retired-target-present" and g["target"] == str(path) for g in row["gaps"]))
            path.unlink()

    def test_untracked_new_source_module_not_cached_main(self):
        source = self.clone_source()
        for args in [["git", "init", "-q", str(source)],
                     ["git", "-C", str(source), "add", "."],
                     ["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                      "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture baseline"],
                     ["git", "-C", str(source), "update-ref", "refs/remotes/origin/main", "HEAD"]]:
            p = run(args)
            self.assertEqual(p.returncode, 0, p.stderr)
        new_module = source / "codex/runtime/aisoft_host_access/uninstalled_new_module.py"
        new_module.write_text("# new module\n")
        report = self.check(1, repo=source)
        self.assertEqual(report["source"]["managed_source_matches_cached_main"], False)
        self.assertEqual(self.row(report, "install-host-access-broker")["result"], "GAP")
        new_module.unlink()
        (source / "codex/runtime/aisoft_loop/worktree.py").unlink()
        report = self.check(0, repo=source, extra=["--source-only"])
        self.assertFalse(report["source"]["managed_source_matches_cached_main"])
        shutil.copyfile(REPO / "codex/runtime/aisoft_loop/worktree.py", source / "codex/runtime/aisoft_loop/worktree.py")
        # A deleted file under the fixed skills/ root must still be seen; a
        # deleted declared skill is a manifest mismatch and fails earlier.
        (source / "skills/aisoft-platform/references/project-align.md").unlink()
        report = self.check(0, repo=source, extra=["--source-only"])
        self.assertFalse(report["source"]["managed_source_matches_cached_main"])

    def test_valid_pr_source_changes_pass_source_only_but_report_main_gap(self):
        source = self.clone_source()
        for args in [["git", "init", "-q", str(source)], ["git", "-C", str(source), "add", "."],
                     ["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                      "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture baseline"],
                     ["git", "-C", str(source), "update-ref", "refs/remotes/origin/main", "HEAD"]]:
            p = run(args)
            self.assertEqual(p.returncode, 0, p.stderr)
        module = source / "codex/runtime/aisoft_loop/worktree.py"
        module.write_text(module.read_text() + "\n# valid pending PR change\n")
        report = self.check(0, repo=source, extra=["--source-only"])
        self.assertEqual(report["result"], "PASS")
        self.assertEqual(report["source"]["result"], "GAP")
        self.assertFalse(report["source"]["managed_source_matches_cached_main"])
        self.assertEqual(report["source"]["remote_freshness"], "EXTERNAL_EVIDENCE_REQUIRED")
        self.assertTrue(all(r["scope"] == "SOURCE" for r in report["installers"]))
        self.check(1, repo=source)

    def test_git_clean_filter_and_environment_cannot_run_or_redirect(self):
        source = self.clone_source()
        commands = [["git", "init", "-q", str(source)], ["git", "-C", str(source), "add", "."],
                    ["git", "-C", str(source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                     "-c", "core.hooksPath=/dev/null", "commit", "-qm", "fixture"],
                    ["git", "-C", str(source), "update-ref", "refs/remotes/origin/main", "HEAD"]]
        for args in commands:
            p = run(args)
            self.assertEqual(p.returncode, 0, p.stderr)
        marker = self.work / "FILTER_MUST_NOT_RUN"
        filter_script = self.work / "filter.sh"
        filter_script.write_text('touch "$1"\ncat\n')
        p = run(["git", "-C", str(source), "config", "filter.sentinel.clean", f'bash "{filter_script}" "{marker}"'])
        self.assertEqual(p.returncode, 0, p.stderr)
        (source / ".gitattributes").write_text("*.py filter=sentinel\n")
        env = dict(os.environ, GIT_DIR="/nonexistent-fixture-git", GIT_WORK_TREE="/nonexistent-fixture-tree")
        p = run(self.args(source) + ["--source-only"], env=env)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertTrue(json.loads(p.stdout)["source"]["managed_source_matches_cached_main"])
        self.assertFalse(marker.exists(), "checker executed Git clean filter")

    def test_relative_options_are_rejected(self):
        p = run(["bash", str(CHECKER), "--repo", ".", "--json"])
        self.assertEqual(p.returncode, 2)
        self.assertIn("absolute", p.stderr + p.stdout)

    def test_checker_audit_blocks_writes_and_non_readonly_subprocesses(self):
        # Installed surface and Python source remain unchanged under a write-denying audit hook.
        script = REPO / "codex/tools/check-installed-drift.py"
        audit = r'''
import argparse, dataclasses, fnmatch, hashlib, json, os, pathlib, re, runpy, stat, subprocess, sys
script = sys.argv.pop(1)
def guard(event, args):
    if event == "open":
        mode, flags = args[1:3]
        if isinstance(mode, str) and any(c in mode for c in "wax+"):
            raise RuntimeError("WRITE_BLOCKED")
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            raise RuntimeError("WRITE_BLOCKED")
    if event in {"os.mkdir", "os.remove", "os.rename", "os.rmdir", "os.chmod", "os.symlink", "os.link", "socket.connect"}:
        raise RuntimeError("MUTATION_BLOCKED: " + event)
    if event == "subprocess.Popen":
        command = args[1]
        if command[0] != "git" or any(x in command for x in ["fetch", "push", "checkout", "commit", "status", "config", "sudo"]):
            raise RuntimeError("SUBPROCESS_BLOCKED")
sys.addaudithook(guard)
sys.argv[0] = script
runpy.run_path(script, run_name="__main__")
'''
        public, _binary = self.select_synthetic_helper()
        args = self.args()[2:] + ["--pat-helper-provenance", str(public)]
        # Remove wrapper path, preserve the public Python CLI's same options.
        before = fingerprint(self.installed)
        p = run([sys.executable, "-B", "-c", audit, str(script)] + args)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertEqual(fingerprint(self.installed), before)

    def test_rotation_parent_replacement_cannot_follow_private_metadata(self):
        script = REPO / "codex/tools/check-installed-drift.py"
        harness = r'''
import pathlib, runpy, sys
namespace = runpy.run_path(sys.argv[1], run_name="test_seam")
root = pathlib.Path(sys.argv[2])
target = root / "managed/credential-rotation-source.json"
original = namespace["read_bytes"].__globals__["checked_stat"]
def swap(path, boundary, **kwargs):
    result = original(path, boundary, **kwargs)
    (root / "managed").rename(root / "old")
    (root / "managed").symlink_to(root / "private", target_is_directory=True)
    return result
namespace["read_bytes"].__globals__["checked_stat"] = swap
try:
    namespace["strict_document"](target, root)
except namespace["InspectionError"]:
    raise SystemExit(0)
raise SystemExit("unexpected private metadata read")
'''
        root = self.work / "metadata-race"
        for name in ("managed", "private"):
            (root / name).mkdir(parents=True)
            (root / name / "credential-rotation-source.json").write_text(
                '{"secret":"RACE_PRIVATE_SENTINEL"}' if name == "private" else '{"version":1}')
        p = run([sys.executable, "-B", "-c", harness, str(script), str(root)])
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertNotIn("RACE_PRIVATE_SENTINEL", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
