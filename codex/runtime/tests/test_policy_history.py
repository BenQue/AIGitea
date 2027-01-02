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
POLICY_KEYS = {"format", "path", "source_path", "source_commit", "tier_mapping", "interpreters"}
MAPPING_KEYS = {"version", "path", "source_path", "source_commit"}
# Registered entries are permanent: approved contracts are read by them, and the
# manifest cannot vouch for itself. Canonical digest of each entry, keyed like
# the manifest; archiving adds one line here in the same change.
PUBLISHED_POLICIES = {
    "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae": "9135c2ccb6cb0e12550f98a560b7c430d5bf8b17b50c1bb0aa0676d27c9b9bfe",
    "69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c": "965e3aafe16ecb7256d511e87e64bc2b1eb5843b1e2b0c10fea9c11d7e1ae266",
    "b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef": "aa16ed9d43c3daa87b78176e4156075833cd53eac50490b7dd02464a1979a943",
    "476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d": "2c633a3eadb779d6a32685220041db4df65e24d6d6f86b2c955f6efe97e76acb",
}
PUBLISHED_MAPPINGS = {
    "a80b8ac172ddd933e7dc07a322bb8cc300801578027ebadefe6e2d6cf7a964e1": "dd885aa3ad94edaa15dae826227896f7ba77ece79b484a9b6912141ee2037fdd",
    "1201599ed3b426a371426fff210270bd996703aca7b3acf0e6cbbc3b7e6f8758": "3fec92e50612fade378772a6f8370b6fa54877762ac682d0a2d704bd60a1d44f",
}
# The merged cards registered at the baseline commit. Dropping an entry from
# the fixture would silently stop checking that card, and so would replacing
# one, so the whole list is pinned.
BASELINE_COMMIT = "2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9"
BASELINE_CARDS, BASELINE_WITH_PROVIDER = 35, 22
BASELINE_CARDS_SHA256 = "ab1be7d2134e26b3c1f21e29d8e322702530e2addcfe6d3e3019ed4fb6e815dd"
ARCHIVE_HINT = ("；先归档再修改：把新内容的原文存进 codex/policy-history/，"
                "并在 manifest.json 按摘要新增一条，source_commit 写改动所在提交，已有条目不改；"
                "同一变更在 codex/runtime/tests/test_policy_history.py 的 "
                "PUBLISHED_POLICIES 或 PUBLISHED_MAPPINGS 补一行条目摘要（#482）")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_sha256(value: object) -> str:
    """Digest of the JSON value itself, so layout and key order do not matter."""
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def mapping_section(document: bytes) -> bytes:
    """The tier mapping section, from its heading up to the next heading."""
    lines = document.decode("utf-8").splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.startswith(MAPPING_HEADING)]
    if len(starts) != 1:
        raise AssertionError(f"{MAPPING}: 必须恰有一个「{MAPPING_HEADING.strip()}」小节")
    end = next((i for i in range(starts[0] + 1, len(lines)) if re.match(r"#{1,3} ", lines[i])), len(lines))
    # The blank line before the next heading separates sections; it is not content.
    return ("".join(lines[starts[0]:end]).rstrip("\n") + "\n").encode("utf-8")


def git_output(*args: str) -> bytes | None:
    """What Git prints; None without a Git executable, history or the object."""
    try:
        result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    except FileNotFoundError:
        return None
    return result.stdout if result.returncode == 0 else None


def source_bytes(commit: str, path: str) -> bytes | None:
    """The file at its source commit; None where history is not available."""
    return git_output("show", f"{commit}:{path}")


class PolicyHistoryTests(unittest.TestCase):
    """Policies and mappings are keyed by their own digest: either can change alone."""

    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.policies = self.manifest["policies"]
        self.mappings = self.manifest["tier_mappings"]

    def test_manifest_shape(self):
        self.assertEqual(set(self.manifest), {"contract_version", "policies", "tier_mappings"})
        self.assertEqual(self.manifest["contract_version"], "aisoft-policy-history/v1")
        self.assertTrue(self.policies)
        for digest, entry in {**self.policies, **self.mappings}.items():
            with self.subTest(entry=digest):
                self.assertRegex(digest, r"\A[0-9a-f]{64}\Z")
                self.assertRegex(entry["source_commit"], r"\A[0-9a-f]{40}\Z")
        for digest, entry in self.policies.items():
            with self.subTest(policy=digest):
                self.assertEqual(set(entry), POLICY_KEYS)
                self.assertEqual(entry["format"], "eight-key")
                self.assertEqual(entry["path"], f"{digest}/route-policy.md")
                self.assertEqual(entry["source_path"], POLICY)
                self.assertIn(entry["tier_mapping"], self.mappings)
                self.assertEqual(set(entry["interpreters"]), INTERPRETERS)
                for interpreter, expected in entry["interpreters"].items():
                    self.assertRegex(str(expected), r"\A[0-9a-f]{64}\Z", interpreter)
        for digest, entry in self.mappings.items():
            with self.subTest(mapping=digest):
                self.assertEqual(set(entry), MAPPING_KEYS)
                self.assertEqual(entry["source_path"], MAPPING)
                self.assertIsInstance(entry["version"], str)
                self.assertRegex(entry["version"], r"\A[1-9][0-9]*\Z")
        versions = [entry["version"] for entry in self.mappings.values()]
        self.assertEqual(len(versions), len(set(versions)), "档位映射版本号重复")

    def test_registered_entries_are_permanent(self):
        for constant, entries, published in (
            ("PUBLISHED_POLICIES", self.policies, PUBLISHED_POLICIES),
            ("PUBLISHED_MAPPINGS", self.mappings, PUBLISHED_MAPPINGS),
        ):
            with self.subTest(constant=constant):
                self.assertEqual({digest: canonical_sha256(entry) for digest, entry in entries.items()}, published,
                                 f"manifest.json 的登记与本测试的 {constant} 不一致：已登记条目不可删改；"
                                 "新增归档须在同一变更补一行常量（#482）")

    def test_archived_files_keep_their_bytes(self):
        registered = {"manifest.json"}
        for digest, entry in {**self.policies, **self.mappings}.items():
            with self.subTest(file=entry["path"]):
                self.assertEqual(sha256((HISTORY / entry["path"]).read_bytes()), digest,
                                 f"codex/policy-history/{entry['path']} 的字节被改动；已归档内容不可修改")
            registered.add(entry["path"])
        present = {p.relative_to(HISTORY).as_posix() for p in HISTORY.rglob("*") if p.is_file()}
        self.assertEqual(present, registered, "codex/policy-history/ 的文件与 manifest.json 登记不一致")

    def test_archived_files_match_their_source_commit(self):
        # A shallow or exported tree has no history, and some have no Git at all;
        # the digests above still hold there.
        # With history present, an unreadable source commit is a wrong registration.
        if source_bytes(BASELINE_COMMIT, POLICY) is None:
            self.skipTest("no Git or no history in this tree")
        # `git show <tree>:<path>` reads fine too, so the object type is its own check.
        for digest, entry in {**self.policies, **self.mappings}.items():
            with self.subTest(source=digest):
                self.assertEqual(git_output("cat-file", "-t", entry["source_commit"]), b"commit\n",
                                 f"来源 {entry['source_commit']} 不是提交对象")
        for digest, entry in self.policies.items():
            policy = source_bytes(entry["source_commit"], POLICY)
            with self.subTest(policy=digest):
                self.assertIsNotNone(policy, f"来源提交 {entry['source_commit']} 读不到")
                self.assertEqual(sha256(policy), digest)
                for path, expected in entry["interpreters"].items():
                    self.assertEqual(sha256(source_bytes(entry["source_commit"], path)), expected, path)
        for digest, entry in self.mappings.items():
            document = source_bytes(entry["source_commit"], MAPPING)
            with self.subTest(mapping=digest):
                self.assertIsNotNone(document, f"来源提交 {entry['source_commit']} 读不到")
                self.assertEqual(sha256(mapping_section(document)), digest)

    def test_live_policy_and_mapping_are_archived(self):
        self.assertIn(sha256((ROOT / POLICY).read_bytes()), self.policies,
                      f"{POLICY} 的当前内容没有归档" + ARCHIVE_HINT)
        self.assertIn(sha256(mapping_section((ROOT / MAPPING).read_bytes())), self.mappings,
                      f"{MAPPING} §7.3 的当前内容没有归档" + ARCHIVE_HINT)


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
        self.assertEqual(canonical_sha256(self.cards), BASELINE_CARDS_SHA256,
                         "历史卡基线的成员或内容被改动；确需更正时，在同一变更更新本测试的 "
                         "BASELINE_CARDS_SHA256 并说明原因（#482）")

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
                # An absent field or an empty list must not pass as the empty string.
                self.assertIn("override_reason", front, label + "的 override_reason 字段被删除")
                self.assertIsInstance(front["override_reason"], str, label + "的 override_reason 类型被改动")
                self.assertEqual(sha256(front["override_reason"].encode("utf-8")),
                                 card["override_reason_sha256"], label + "的 override_reason 被改动")


if __name__ == "__main__":
    unittest.main()
