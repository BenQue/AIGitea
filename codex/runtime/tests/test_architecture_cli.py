from pathlib import Path
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
import json
import os
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
ARCH = ROOT / "architecture"
CLI = ARCH / "bin/aisoft-architecture"


class ArchitectureCliTests(unittest.TestCase):
    def common(self, project: Path, today: str = "2026-12-24") -> list[str]:
        return [
            "--catalog", str(ARCH / "catalog.json"),
            "--profiles-dir", str(ARCH / "profiles"),
            "--schema-dir", str(ARCH / "schemas"),
            "--project", str(project),
            "--repo-root", str(ARCH),
            "--today", today,
        ]

    def pinned(self, project: Path, today: str = "2026-12-24") -> list[str]:
        """The references and historical fixtures keep a published revision."""
        return [*self.common(project, today), "--catalog-releases", str(ARCH / "catalog-releases")]

    def run_cli(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        environment = dict(os.environ)
        environment.update({"http_proxy": "http://127.0.0.1:1", "https_proxy": "http://127.0.0.1:1", "NO_PROXY": ""})
        return subprocess.run([str(CLI), *args], text=True, capture_output=True, check=False, env=environment)

    def test_validate_and_explain_are_machine_readable(self) -> None:
        result = self.run_cli(["validate", *self.common(ARCH / "fixtures/valid/windows-project.json")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["valid"])

        result = self.run_cli(["explain", "--catalog", str(ARCH / "catalog.json"), "--component", "runtime.node.24"])
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["state"], "preferred")
        self.assertNotIn("environment", payload)

    def test_lock_twice_is_byte_identical_and_validates(self) -> None:
        fixtures = ("linux-project.json", "linux-systemd-project.json")
        for fixture in fixtures:
            with self.subTest(fixture=fixture), tempfile.TemporaryDirectory() as directory:
                first = Path(directory) / "first.json"
                second = Path(directory) / "second.json"
                project = ARCH / "fixtures/valid" / fixture
                for output in (first, second):
                    result = self.run_cli(["lock", *self.common(project), "--output", str(output)])
                    self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(first.read_bytes(), second.read_bytes())
                payload = json.loads(first.read_text())
                self.assertEqual(payload["schema_version"], "2.0")
                self.assertEqual(payload["profile_checksum_contract"], "profile-machine-v1")
                result = self.run_cli(["validate", *self.common(project), "--lock", str(first)])
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_failure_diagnostic_does_not_echo_input_values(self) -> None:
        result = self.run_cli(["validate", *self.common(ARCH / "fixtures/invalid/mutable-oci.json")])
        self.assertEqual(result.returncode, 2)
        payload = json.loads(result.stderr)
        self.assertFalse(payload["valid"])
        self.assertEqual(payload["diagnostics"][0]["code"], "OCI_DIGEST_REQUIRED")
        catalog = json.loads((ARCH / "catalog.json").read_text())
        pins = [item["pin"]["value"] for item in catalog["components"] if item["pin"]["strategy"] == "oci-digest"]
        self.assertEqual(len(pins), 2)
        for pin in pins:
            self.assertNotIn(pin.removeprefix("sha256:")[:6], result.stderr)

    def test_all_legacy_references_validate_without_rewriting(self) -> None:
        for reference in ("windows", "sqlite"):
            with self.subTest(reference=reference):
                root = ARCH / "reference" / reference
                lock = root / "architecture.lock.json"
                original = lock.read_bytes()
                result = self.run_cli(["validate", *self.pinned(root / "architecture.json"), "--lock", str(lock)])
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(lock.read_bytes(), original)

    def test_explicit_migration_writes_only_temporary_v2_candidate(self) -> None:
        root = ARCH / "reference/sqlite"
        original = (root / "architecture.lock.json").read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            candidates = [Path(directory) / "candidate.json", Path(directory) / "repeat.json"]
            for candidate in candidates:
                result = self.run_cli(["lock", *self.pinned(root / "architecture.json"), "--output", str(candidate)])
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(candidate.read_text())["schema_version"], "2.0")
                result = self.run_cli(["validate", *self.pinned(root / "architecture.json"), "--lock", str(candidate)])
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(candidates[0].read_bytes(), candidates[1].read_bytes())
            self.assertEqual(sorted(p.name for p in Path(directory).iterdir()), ["candidate.json", "repeat.json"])
        self.assertEqual((root / "architecture.lock.json").read_bytes(), original)

    def test_historical_prose_and_valid_machine_drift_through_cli(self) -> None:
        project = ARCH / "fixtures/profile-checksum/project.json"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile = root / "linux-node-sqlite-v1.json"
            output = root / "lock.json"
            # The historical declaration carries exceptions that ended 2026-12-01.
            common = [*self.pinned(project, "2026-09-05"), "--project-profiles-dir", str(root)]
            profile.write_bytes((ARCH / "fixtures/profile-checksum/before-prose.json").read_bytes())
            result = self.run_cli(["lock", *common, "--output", str(output)])
            self.assertEqual(result.returncode, 0, result.stderr)
            original = output.read_bytes()
            profile.write_bytes((ARCH / "fixtures/profile-checksum/after-prose.json").read_bytes())
            result = self.run_cli(["validate", *common, "--lock", str(output)])
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(profile.read_text())
            data["delivery_contracts"].remove("docker-release/v1")
            profile.write_text(json.dumps(data))
            result = self.run_cli(["validate", *common, "--lock", str(output)])
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stderr)["diagnostics"][0]["code"], "LOCK_DRIFT")
            self.assertEqual(output.read_bytes(), original)

    def test_unknown_formats_markers_and_tampering_are_read_only_failures(self) -> None:
        project = ARCH / "fixtures/valid/windows-project.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "lock.json"
            result = self.run_cli(["lock", *self.common(project), "--output", str(output)])
            self.assertEqual(result.returncode, 0, result.stderr)
            baseline = json.loads(output.read_text())
            cases = []
            for version in ("3.0", "../../arbitrary", None, ["2.0"]):
                value = deepcopy(baseline)
                value["schema_version"] = version
                cases.append((value, "LOCK_SCHEMA_VERSION_UNSUPPORTED"))
            value = deepcopy(baseline)
            value["profile_checksum_contract"] = "another-algorithm"
            cases.append((value, "SCHEMA_CONST"))
            value = deepcopy(baseline)
            value.pop("profile_checksum_contract")
            cases.append((value, "SCHEMA_REQUIRED"))
            value = deepcopy(baseline)
            value["schema_version"] = "1.0"
            cases.append((value, "SCHEMA_UNKNOWN_FIELD"))
            value = deepcopy(baseline)
            value["$schema"] = "./architecture/schemas/architecture-lock-v1.schema.json"
            cases.append((value, "SCHEMA_CONST"))
            value = deepcopy(baseline)
            value["resolved_components"][0]["version"] = "untrusted-version"
            cases.append((value, "LOCK_CHECKSUM_TAMPERED"))
            cases.append(([], "SCHEMA_TYPE"))
            for value, code in cases:
                with self.subTest(code=code, value_type=type(value).__name__):
                    output.write_text(json.dumps(value))
                    original = output.read_bytes()
                    result = self.run_cli(["validate", *self.common(project), "--lock", str(output)])
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertEqual(json.loads(result.stderr)["diagnostics"][0]["code"], code)
                    self.assertEqual(output.read_bytes(), original)
                    self.assertEqual(list(Path(directory).iterdir()), [output])
                    self.assertNotIn("untrusted-version", result.stderr)

    def catalog_root(self, directory: str) -> Path:
        """A catalog path with schemas/ beside it, as every shipped layout has."""
        shutil.copytree(ARCH / "schemas", Path(directory) / "schemas")
        return Path(directory) / "catalog.json"

    def review_status(self, catalog: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return self.run_cli(["review-status", "--catalog", str(catalog), *args])

    def test_review_status_boundaries(self) -> None:
        """#480: due-soon from 30 days before the deadline through the day itself."""
        catalog = json.loads((ARCH / "catalog.json").read_text())
        review_by = date.fromisoformat(catalog["review_by"])
        for days_left, status in ((31, "ok"), (30, "due-soon"), (0, "due-soon"), (-1, "overdue")):
            with self.subTest(days_left=days_left):
                today = (review_by - timedelta(days=days_left)).isoformat()
                result = self.review_status(ARCH / "catalog.json", "--today", today)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), {
                    "catalog_revision": catalog["revision"],
                    "days_left": days_left,
                    "review_by": review_by.isoformat(),
                    "status": status,
                })
                # The reminder and the validator agree on the day it stops working.
                result = self.run_cli(["validate", *self.common(ARCH / "fixtures/valid/windows-project.json", today)])
                self.assertEqual(result.returncode, 2 if status == "overdue" else 0, result.stderr)

    def test_review_status_uses_the_earliest_source(self) -> None:
        """One source due before the catalog already stops validation that day."""
        catalog = json.loads((ARCH / "catalog.json").read_text())
        early = date.fromisoformat(catalog["review_by"]) - timedelta(days=40)
        catalog["components"][-1]["provenance"]["review_by"] = early.isoformat()
        with tempfile.TemporaryDirectory() as directory:
            path = self.catalog_root(directory)
            path.write_text(json.dumps(catalog))
            for days_left, status in ((31, "ok"), (30, "due-soon"), (0, "due-soon"), (-1, "overdue")):
                with self.subTest(days_left=days_left):
                    today = (early - timedelta(days=days_left)).isoformat()
                    result = self.review_status(path, "--today", today)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    payload = json.loads(result.stdout)
                    self.assertEqual((payload["review_by"], payload["days_left"], payload["status"]),
                                     (early.isoformat(), days_left, status))

    def test_review_status_defaults_to_the_utc_date(self) -> None:
        review_by = date.fromisoformat(json.loads((ARCH / "catalog.json").read_text())["review_by"])
        before = datetime.now(timezone.utc).date()
        result = self.review_status(ARCH / "catalog.json")
        after = datetime.now(timezone.utc).date()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(json.loads(result.stdout)["days_left"], {(review_by - day).days for day in (before, after)})

    def test_review_status_refuses_an_unreadable_catalog(self) -> None:
        good = json.loads((ARCH / "catalog.json").read_text())
        cases: list[tuple[str, str]] = [("not json", "{"), ("wrong type", "[]"), ("text", '"x"')]
        for name in ("review_by", "revision", "components"):
            value = deepcopy(good)
            del value[name]
            cases.append((f"missing {name}", json.dumps(value)))
        value = deepcopy(good)
        value["components"] = []
        cases.append(("no components", json.dumps(value)))
        value = deepcopy(good)
        value["revision"] = "latest"
        cases.append(("bad revision", json.dumps(value)))
        value = deepcopy(good)
        value["review_by"] = "2027-13-40"
        cases.append(("bad catalog date", json.dumps(value)))
        value = deepcopy(good)
        del value["components"][3]["provenance"]["review_by"]
        cases.append(("missing source date", json.dumps(value)))
        value = deepcopy(good)
        value["components"][3]["provenance"]["review_by"] = None
        cases.append(("null source date", json.dumps(value)))
        # Damage away from the review dates: `validate` refuses these, so a
        # status of "ok" would tell the maintainer the opposite of the truth.
        value = deepcopy(good)
        del value["published_at"]
        cases.append(("missing published_at", json.dumps(value)))
        value = deepcopy(good)
        del value["components"][0]["id"]
        cases.append(("missing component id", json.dumps(value)))
        value = deepcopy(good)
        value["components"][0]["provenance"]["retrieved_at"] = "2026-02-30"
        cases.append(("impossible retrieved_at", json.dumps(value)))
        value = deepcopy(good)
        value["components"][0]["lifecycle"]["eol"] = "2020-01-01"
        cases.append(("lifecycle order", json.dumps(value)))
        project = ARCH / "fixtures/valid/windows-project.json"
        with tempfile.TemporaryDirectory() as directory:
            path = self.catalog_root(directory)
            path.write_text(json.dumps(good))
            # The same layout with an intact catalog answers, so the refusals
            # below come from the damage and not from the copy.
            self.assertEqual(self.review_status(path, "--today", "2026-12-24").returncode, 0)
            for name, text in cases:
                with self.subTest(case=name):
                    path.write_text(text)
                    result = self.review_status(path, "--today", "2026-12-24")
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertFalse(json.loads(result.stderr)["valid"])
                    common = self.common(project)
                    common[common.index("--catalog") + 1] = str(path)
                    self.assertEqual(self.run_cli(["validate", *common]).returncode, 2)
            result = self.review_status(Path(directory) / "missing.json", "--today", "2026-12-24")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

    def test_review_status_needs_the_schema_beside_the_catalog(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_bytes((ARCH / "catalog.json").read_bytes())
            result = self.review_status(path, "--today", "2026-12-24")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertEqual(result.stdout, "")

    def test_review_status_accepts_only_a_calendar_date(self) -> None:
        for value in ("", "20270222", "2027-W08-1", "2027-02-30", "2026-13-40", "2027-2-22", " 2027-02-22", "2027-02-22\n"):
            with self.subTest(value=value):
                result = self.review_status(ARCH / "catalog.json", "--today", value)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertEqual(result.stdout, "")
                self.assertEqual(json.loads(result.stderr)["diagnostics"][0]["code"], "DATE_INVALID")

    def test_cli_has_no_legacy_writer_or_ignore_switch(self) -> None:
        project = ARCH / "fixtures/valid/windows-project.json"
        for switch in ("--schema-version", "--ignore-drift"):
            with self.subTest(switch=switch), tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / "lock.json"
                result = self.run_cli(["lock", *self.common(project), "--output", str(output), switch, "1.0"])
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
