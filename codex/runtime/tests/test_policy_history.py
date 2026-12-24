"""Archived route policies and the registered values of historical route cards (#482).

A contract is read by the rules it was approved under, so those rules must stay
retrievable byte for byte. codex/policy-history/ keeps the originals; this test
is what makes archiving a routine step: the live route policy and the live
tier mapping must always be registered there. The card baseline pins what each
merged route card said, so a later reader change cannot quietly reinterpret or
rewrite history. New cards need no registration.
"""

from pathlib import Path
import hashlib
import json
import re
import subprocess
import unittest

from aisoft_loop.contract import ROUTE_KEYS, parse_front_matter


ROOT = Path(__file__).resolve().parents[3]
HISTORY = ROOT / "codex/policy-history"
MANIFEST = HISTORY / "manifest.json"
BASELINE = Path(__file__).parent / "fixtures/route-cards-baseline.json"
POLICY = "skills/aisoft-platform/references/route-policy.md"
MAPPING = "08-双工具共存与实施.md"
MAPPING_HEADING = "### 7.3 "
INTERPRETERS = {
    "codex/runtime/aisoft_loop/contract.py",
    "codex/runtime/aisoft_loop/route_policy.py",
}
ENTRY_KEYS = {"format", "source_commit", "route_policy", "tier_mapping", "interpreters"}
FILE_KEYS = {"path", "sha256", "source_path"}
# The merged cards registered at the baseline commit. Dropping an entry from
# the fixture would silently stop checking that card.
BASELINE_COMMIT = "2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9"
BASELINE_CARDS, BASELINE_WITH_PROVIDER = 35, 22
ARCHIVE_HINT = ("；先归档再修改：在 codex/policy-history/<路由表摘要>/ 保存新内容的原文，"
                "并在 manifest.json 登记（#482）")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mapping_section(document: bytes) -> bytes:
    """The tier mapping section, from its heading up to the next heading."""
    lines = document.decode("utf-8").splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.startswith(MAPPING_HEADING)]
    if len(starts) != 1:
        raise AssertionError(f"{MAPPING}: 必须恰有一个「{MAPPING_HEADING.strip()}」小节")
    end = next((i for i in range(starts[0] + 1, len(lines)) if re.match(r"#{1,3} ", lines[i])), len(lines))
    # The blank line before the next heading separates sections; it is not content.
    return ("".join(lines[starts[0]:end]).rstrip("\n") + "\n").encode("utf-8")


def source_bytes(commit: str, path: str) -> bytes | None:
    """The file at its source commit; None where history is not available."""
    result = subprocess.run(["git", "-C", str(ROOT), "show", f"{commit}:{path}"], capture_output=True)
    return result.stdout if result.returncode == 0 else None


class PolicyHistoryTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.entries = self.manifest["policies"]

    def test_manifest_shape(self):
        self.assertEqual(set(self.manifest), {"contract_version", "policies"})
        self.assertEqual(self.manifest["contract_version"], "aisoft-policy-history/v1")
        self.assertTrue(self.entries)
        for digest, entry in self.entries.items():
            with self.subTest(policy=digest):
                self.assertRegex(digest, r"\A[0-9a-f]{64}\Z")
                self.assertEqual(set(entry), ENTRY_KEYS)
                self.assertEqual(entry["format"], "eight-key")
                self.assertRegex(entry["source_commit"], r"\A[0-9a-f]{40}\Z")
                self.assertEqual(set(entry["route_policy"]), FILE_KEYS)
                self.assertEqual(entry["route_policy"]["sha256"], digest)
                self.assertEqual(entry["route_policy"]["source_path"], POLICY)
                self.assertEqual(set(entry["tier_mapping"]), FILE_KEYS | {"version"})
                self.assertEqual(entry["tier_mapping"]["source_path"], MAPPING)
                self.assertEqual(set(entry["interpreters"]), INTERPRETERS)

    def test_archived_files_keep_their_bytes(self):
        registered = {"manifest.json"}
        for digest, entry in self.entries.items():
            for part in ("route_policy", "tier_mapping"):
                item = entry[part]
                with self.subTest(file=item["path"]):
                    self.assertEqual(Path(item["path"]).parts[0], digest)
                    data = (HISTORY / item["path"]).read_bytes()
                    self.assertEqual(sha256(data), item["sha256"],
                                     f"codex/policy-history/{item['path']} 的字节被改动；已归档内容不可修改")
                registered.add(item["path"])
        present = {p.relative_to(HISTORY).as_posix() for p in HISTORY.rglob("*") if p.is_file()}
        self.assertEqual(present, registered, "codex/policy-history/ 的文件与 manifest.json 登记不一致")

    def test_archived_files_match_their_source_commit(self):
        for digest, entry in self.entries.items():
            commit = entry["source_commit"]
            policy = source_bytes(commit, POLICY)
            if policy is None:
                # A shallow or exported tree has no history; the digests above still hold.
                continue
            with self.subTest(policy=digest):
                self.assertEqual(policy, (HISTORY / entry["route_policy"]["path"]).read_bytes())
                self.assertEqual(mapping_section(source_bytes(commit, MAPPING)),
                                 (HISTORY / entry["tier_mapping"]["path"]).read_bytes())
                for path, expected in entry["interpreters"].items():
                    self.assertEqual(sha256(source_bytes(commit, path)), expected, path)

    def test_live_policy_and_mapping_are_archived(self):
        live = sha256((ROOT / POLICY).read_bytes())
        self.assertIn(live, self.entries, f"{POLICY} 的当前内容没有归档" + ARCHIVE_HINT)
        mapping = sha256(mapping_section((ROOT / MAPPING).read_bytes()))
        self.assertEqual(self.entries[live]["tier_mapping"]["sha256"], mapping,
                         f"{MAPPING} §7.3 的当前内容没有与当前路由表一起归档" + ARCHIVE_HINT)


class RouteCardBaselineTests(unittest.TestCase):
    def setUp(self):
        self.baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        self.cards = self.baseline["cards"]

    def test_baseline_registers_every_card_of_its_commit(self):
        self.assertEqual(self.baseline["source_commit"], BASELINE_COMMIT)
        self.assertEqual(len(self.cards), BASELINE_CARDS)
        self.assertEqual(len({card["issue"] for card in self.cards}), BASELINE_CARDS)
        self.assertEqual(sum(card["route_provider"] is not None for card in self.cards), BASELINE_WITH_PROVIDER)
        for card in self.cards:
            self.assertEqual(set(card["route"]), set(ROUTE_KEYS), card["issue"])

    def test_registered_cards_keep_their_values(self):
        for card in self.cards:
            with self.subTest(issue=card["issue"]):
                path = ROOT / card["summary"]
                label = f"#{card['issue']} 的历史路由卡（{card['summary']}）"
                self.assertTrue(path.is_file(), label + "被删除或改名")
                front = parse_front_matter(path.read_text(encoding="utf-8"))
                self.assertEqual(str(front.get("issue")), card["issue"], label + "的 Issue 编号被改动")
                self.assertEqual(front.get("route"), card["route"], label + "的路由值被改动")
                self.assertEqual(front.get("route_provider"), card["route_provider"], label + "的 provider 被改动")
                self.assertEqual(sha256(str(front.get("override_reason") or "").encode("utf-8")),
                                 card["override_reason_sha256"], label + "的 override_reason 被改动")


if __name__ == "__main__":
    unittest.main()
