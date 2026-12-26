#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"

command -v rg >/dev/null

# R14 (#403): 分册与 README 只按小节标题钉，不钉正文句子——正文改写不该让 CI 变红。
# 标题按整行精确匹配（去掉 1–6 个 # 与一个空格之后）。
require_heading() {
  if ! sed -n 's/^#\{1,6\} //p' "$1" | grep -Fqx -- "$2"; then
    echo "缺少小节标题：$2（$1）" >&2
    exit 1
  fi
}

bash -n \
  "$ROOT/architecture/bin/aisoft-architecture" \
  "$ROOT/architecture/install.sh" \
  "$ROOT/codex/tests/test-architecture-install.sh"

optional_runtime_sources=(
  "$ROOT/codex/tools/host-access-broker.sh"
  "$ROOT/codex/tools/git-credential-aisoft-host.sh"
  "$ROOT/codex/install-host-access-broker.sh"
)
runtime_source_count=0
for script in "${optional_runtime_sources[@]}"; do
  if [[ -f "$script" ]]; then
    bash -n "$script"
    runtime_source_count=$((runtime_source_count + 1))
  fi
done
if ((runtime_source_count == 0)); then
  echo 'SKIP: optional untracked broker runtime sources are absent.'
fi

bash -n "$ROOT/codex/tools/sync-gitea-labels.sh"
bash -n "$ROOT/codex/tests/test-sync-gitea-labels.sh"
bash -n "$ROOT/codex/agent/gitea-label-manifest.sh"
bash -n "$ROOT/codex/tests/test-gitea-label-manifest.sh"
bash -n "$ROOT/codex/tools/aisoft-project-check.sh"
bash -n "$ROOT/codex/tests/test-project-check.sh"
bash -n "$ROOT/codex/tools/change-template-sync.sh"
bash -n "$ROOT/codex/tests/test-change-template-sync.sh"
# #223: the merge-preview reference is vendored into every project's CI and is
# executed by this repository's own pull_request workflow, so it gets the same
# static gates as any shipped script.
bash -n "$ROOT/templates/project/ci/merge-preview.sh"
# #201: the registry preflight reference ships to projects the same way.
bash -n "$ROOT/templates/project/ci/registry-preflight.sh"
bash -n "$ROOT/codex/tests/test-registry-preflight.sh"
# #397: the deployment failure / rollback notifier ships the same way.
bash -n "$ROOT/templates/project/ci/deploy-notify.sh"
bash -n "$ROOT/codex/tests/test-deploy-notify.sh"
for script in \
  "$ROOT/codex/install-host-role.sh" \
  "$ROOT/codex/install-host-access-broker.sh" \
  "$ROOT/codex/install-skills.sh" \
  "$ROOT/codex/check-drift.sh" \
  "$ROOT/codex/lib/install-source-guard.sh" \
  "$ROOT/codex/tools/mark-deployed-issues.sh" \
  "$ROOT/codex/tools/mark-completed-issues.sh" \
  "$ROOT/codex/tools/apply-classification-labels.sh" \
  "$ROOT/codex/tools/sync-gitea-repository-settings.sh" \
  "$ROOT/codex/tools/gitea-governance.sh" \
  "$ROOT/codex/tools/bootstrap-gitea-service-account.sh" \
  "$ROOT/codex/tools/rotate-gitea-service-account.sh" \
  "$ROOT/codex/tools/sync-gitea-service-policy.sh" \
  "$ROOT/codex/tools/ensure-gitea-collaborator.sh" \
  "$ROOT/codex/tools/aigitea-cleanup-merged.sh" \
  "$ROOT/codex/tools/artifact-retention-dry-run.sh" \
  "$ROOT/codex/tools/verify-host-role.sh" \
  "$ROOT/codex/tools/host-access-broker.sh" \
  "$ROOT/codex/tools/aisoft-platform-readiness.sh" \
  "$ROOT/codex/tools/git-credential-aisoft-host.sh" \
  "$ROOT/codex/tools/install-runner-flutter.sh" \
  "$ROOT/codex/tools/repo-runner.sh" \
  "$ROOT/codex/agent/gitea-token.sh" \
  "$ROOT/codex/agent/change-merge-range.sh" \
  "$ROOT/codex/agent/aisoft-project-target.sh" \
  "$ROOT/codex/tests/test-change-merge-range.sh" \
  "$ROOT/codex/tests/test-gitea-token-lib.sh" \
  "$ROOT/codex/tests/test-gitea-token-consumers.sh" \
  "$ROOT/codex/tests/test-mark-deployed-issues.sh" \
  "$ROOT/codex/tests/test-mark-completed-issues.sh" \
  "$ROOT/codex/tests/test-apply-classification-labels.sh" \
  "$ROOT/codex/tests/test-sync-gitea-repository-settings.sh" \
  "$ROOT/codex/tests/test-bootstrap-gitea-service-account.sh" \
  "$ROOT/codex/tests/test-rotate-gitea-service-account.sh" \
  "$ROOT/codex/tests/test-gitea-pat-helper-linux.sh" \
  "$ROOT/codex/tests/test-gitea-pat-helper-linux-gates.sh" \
  "$ROOT/codex/tests/test-sync-gitea-service-policy.sh" \
  "$ROOT/codex/tests/test-ensure-gitea-collaborator.sh" \
  "$ROOT/codex/tests/test-cleanup-merged.sh" \
  "$ROOT/codex/tests/test-artifact-retention-dry-run.sh" \
  "$ROOT/codex/tests/test-host-role-guard.sh" \
  "$ROOT/codex/tests/test-install-host-role.sh" \
  "$ROOT/codex/tests/test-host-access-broker.sh" \
  "$ROOT/codex/tests/test-install-host-access-broker.sh" \
  "$ROOT/codex/tests/test-installer-source-guard.sh" \
  "$ROOT/codex/tools/check-installed-drift.sh" \
  "$ROOT/codex/tests/test-installed-drift.sh" \
  "$ROOT/codex/tests/test-install-runner-flutter.sh" \
  "$ROOT/codex/tests/test-repo-runner.sh" \
  "$ROOT/codex/tests/test-codex-drift.sh" \
  "$ROOT/skill-for-claude/check-plugin-pin.sh" \
  "$ROOT/codex/tests/test-claude-plugin-pin.sh" \
  "$ROOT/codex/tools/check-external-skill-versions.sh" \
  "$ROOT/codex/tests/test-external-skill-versions.sh" \
  "$ROOT/codex/tools/check-skill-frontmatter.sh" \
  "$ROOT/codex/tests/test-skill-frontmatter.sh" \
  "$ROOT/codex/tools/usage-bundle.sh" \
  "$ROOT/codex/tests/test-usage-bundle.sh" \
  "$ROOT/codex/tools/aisoft" \
  "$ROOT/codex/tests/test-aisoft-entry.sh" \
  "$ROOT/codex/tests/test-platform-readiness.sh" \
  "$ROOT/codex/tools/aisoft-alert-poll.sh" \
  "$ROOT/codex/tools/install-alert-agent.sh" \
  "$ROOT/codex/tests/test-alert-agent.sh" \
  "$ROOT"/sync/*.sh \
  "$ROOT"/sync/tests/*.sh; do
  bash -n "$script"
done
if command -v shellcheck >/dev/null; then
  shellcheck \
    "$ROOT"/codex/agent/*.sh \
    "$ROOT/codex/install-host-role.sh" \
    "$ROOT/codex/install-host-access-broker.sh" \
    "$ROOT/codex/install-skills.sh" \
    "$ROOT/codex/check-drift.sh" \
    "$ROOT/codex/lib/install-source-guard.sh" \
    "$ROOT/codex/tools/sync-gitea-labels.sh" \
    "$ROOT/codex/tools/mark-deployed-issues.sh" \
    "$ROOT/codex/tools/mark-completed-issues.sh" \
    "$ROOT/codex/tools/apply-classification-labels.sh" \
    "$ROOT/codex/tools/sync-gitea-repository-settings.sh" \
    "$ROOT/codex/tools/gitea-governance.sh" \
    "$ROOT/codex/tools/bootstrap-gitea-service-account.sh" \
    "$ROOT/codex/tools/rotate-gitea-service-account.sh" \
    "$ROOT/codex/tools/sync-gitea-service-policy.sh" \
    "$ROOT/codex/tools/ensure-gitea-collaborator.sh" \
    "$ROOT/codex/tools/aigitea-cleanup-merged.sh" \
    "$ROOT/codex/tools/artifact-retention-dry-run.sh" \
    "$ROOT/codex/tools/verify-host-role.sh" \
    "$ROOT/codex/tools/host-access-broker.sh" \
    "$ROOT/codex/tools/aisoft-platform-readiness.sh" \
    "$ROOT/codex/tools/git-credential-aisoft-host.sh" \
    "$ROOT/codex/tools/install-runner-flutter.sh" \
    "$ROOT/codex/tools/repo-runner.sh" \
    "$ROOT/codex/tools/aisoft-project-check.sh" \
    "$ROOT/codex/tools/change-template-sync.sh" \
    "$ROOT/templates/project/ci/merge-preview.sh" \
    "$ROOT/templates/project/ci/registry-preflight.sh" \
    "$ROOT/codex/tests/test-registry-preflight.sh" \
    "$ROOT/templates/project/ci/deploy-notify.sh" \
    "$ROOT/codex/tests/test-deploy-notify.sh" \
    "$ROOT/codex/tests/test-change-template-sync.sh" \
    "$ROOT/codex/tests/test-sync-gitea-labels.sh" \
    "$ROOT/codex/tests/test-gitea-label-manifest.sh" \
    "$ROOT/codex/tests/test-project-check.sh" \
    "$ROOT/codex/tests/test-mark-deployed-issues.sh" \
    "$ROOT/codex/tests/test-mark-completed-issues.sh" \
    "$ROOT/codex/tests/test-apply-classification-labels.sh" \
    "$ROOT/codex/tests/test-change-merge-range.sh" \
    "$ROOT/codex/tests/test-sync-gitea-repository-settings.sh" \
    "$ROOT/codex/tests/test-bootstrap-gitea-service-account.sh" \
    "$ROOT/codex/tests/test-rotate-gitea-service-account.sh" \
    "$ROOT/codex/tests/test-gitea-pat-helper-linux.sh" \
    "$ROOT/codex/tests/test-gitea-pat-helper-linux-gates.sh" \
    "$ROOT/codex/tests/test-sync-gitea-service-policy.sh" \
    "$ROOT/codex/tests/test-ensure-gitea-collaborator.sh" \
    "$ROOT/codex/tests/test-cleanup-merged.sh" \
    "$ROOT/codex/tests/test-artifact-retention-dry-run.sh" \
    "$ROOT/codex/tests/test-host-role-guard.sh" \
    "$ROOT/codex/tests/test-install-host-role.sh" \
    "$ROOT/codex/tests/test-host-access-broker.sh" \
    "$ROOT/codex/tests/test-install-host-access-broker.sh" \
    "$ROOT/codex/tests/test-installer-source-guard.sh" \
    "$ROOT/codex/tools/check-installed-drift.sh" \
    "$ROOT/codex/tests/test-installed-drift.sh" \
    "$ROOT/codex/tests/test-install-runner-flutter.sh" \
    "$ROOT/codex/tests/test-repo-runner.sh" \
    "$ROOT/codex/tests/test-codex-drift.sh" \
    "$ROOT/skill-for-claude/check-plugin-pin.sh" \
    "$ROOT/codex/tests/test-claude-plugin-pin.sh" \
    "$ROOT/codex/tools/check-external-skill-versions.sh" \
    "$ROOT/codex/tests/test-external-skill-versions.sh" \
    "$ROOT/codex/tools/check-skill-frontmatter.sh" \
    "$ROOT/codex/tests/test-skill-frontmatter.sh" \
    "$ROOT/codex/tools/usage-bundle.sh" \
    "$ROOT/codex/tests/test-usage-bundle.sh" \
    "$ROOT/codex/tools/aisoft" \
    "$ROOT/codex/tests/test-aisoft-entry.sh" \
    "$ROOT/codex/tests/test-platform-readiness.sh" \
    "$ROOT/codex/tools/aisoft-alert-poll.sh" \
    "$ROOT/codex/tools/install-alert-agent.sh" \
    "$ROOT/codex/tests/test-alert-agent.sh" \
    "$ROOT/codex/tests/test-gitea-token-lib.sh" \
    "$ROOT/codex/tests/test-gitea-token-consumers.sh"
  shellcheck "$ROOT"/sync/*.sh "$ROOT"/sync/tests/*.sh
  shellcheck \
    "$ROOT/architecture/bin/aisoft-architecture" \
    "$ROOT/architecture/install.sh" \
    "$ROOT/codex/tests/test-architecture-install.sh"
fi
bash "$ROOT/codex/tests/test-architecture-install.sh"
bash "$ROOT/codex/tests/test-gitea-label-manifest.sh"
bash "$ROOT/codex/tests/test-sync-gitea-labels.sh"
bash "$ROOT/codex/tests/test-project-check.sh"
bash "$ROOT/codex/tests/test-change-template-sync.sh"
bash "$ROOT/codex/tests/test-change-merge-range.sh"
bash "$ROOT/codex/tests/test-mark-deployed-issues.sh"
bash "$ROOT/codex/tests/test-mark-completed-issues.sh"
bash "$ROOT/codex/tests/test-apply-classification-labels.sh"
bash "$ROOT/codex/tests/test-sync-gitea-repository-settings.sh"
bash "$ROOT/codex/tests/test-bootstrap-gitea-service-account.sh"
bash "$ROOT/codex/tests/test-rotate-gitea-service-account.sh"
bash "$ROOT/codex/tests/test-gitea-pat-helper-linux-gates.sh"
# The fixed archive/tree pin negatives do not download Go or touch live Gitea.
python3 -m unittest discover -s "$ROOT/codex/tools/gitea-pat-helper" -p test_build.py
bash "$ROOT/codex/tests/test-sync-gitea-service-policy.sh"
bash "$ROOT/codex/tests/test-ensure-gitea-collaborator.sh"
bash "$ROOT/codex/tests/test-cleanup-merged.sh"
bash "$ROOT/codex/tests/test-artifact-retention-dry-run.sh"
bash "$ROOT/codex/tests/test-gitea-readonly.sh"
bash "$ROOT/codex/tests/test-gitea-token-lib.sh"
bash "$ROOT/codex/tests/test-gitea-token-consumers.sh"
bash "$ROOT/codex/tests/test-install-skills.sh"
bash "$ROOT/codex/tests/test-codex-drift.sh"
bash "$ROOT/codex/tests/test-platform-readiness.sh"
# #387: fixture broker, notifier and launchctl; never the CI host's launchd.
bash "$ROOT/codex/tests/test-alert-agent.sh"
bash -n "$ROOT/skill-for-claude/install.sh" "$ROOT/skill-for-claude/check-drift.sh"
bash "$ROOT/codex/tests/test-install-claude-skills.sh"
# #355: the Claude-side Matt plugin must name the same release and commit as the
# vendored snapshot. Source and fabricated homes only; the CI host's own
# ~/.claude is never inspected.
bash "$ROOT/skill-for-claude/check-plugin-pin.sh" --source-only
bash "$ROOT/codex/tests/test-claude-plugin-pin.sh"
# #375: adaptation record structure and fabricated homes only; the CI host's
# own ~/.claude and ~/.codex are never inspected.
bash "$ROOT/codex/tools/check-external-skill-versions.sh" --source-only
bash "$ROOT/codex/tests/test-external-skill-versions.sh"
# #438: every platform skill's frontmatter must parse as strict YAML (PyYAML,
# else Ruby Psych; neither is a red run, never a hand-written fallback).
bash "$ROOT/codex/tools/check-skill-frontmatter.sh"
bash "$ROOT/codex/tests/test-skill-frontmatter.sh"
# #377: the usage bundle's members must equal its latest release; a change to
# any member without --release turns platform CI red here. Releases already on
# the protected branch are the anchor for "append only": rewriting one and
# recomputing every digest is self-consistent, so only the base ref can catch
# it. PR CI has origin/main from the merge-preview fetch; fail closed without it.
bash "$ROOT/codex/tools/usage-bundle.sh" --verify \
  --baseline-ref "${AISOFT_USAGE_BASELINE_REF:-origin/main}" >/dev/null
bash "$ROOT/codex/tests/test-usage-bundle.sh"
# #402: the session tool a project receives runs without the platform tree.
bash "$ROOT/codex/tests/test-aisoft-entry.sh"
bash "$ROOT/codex/tests/test-host-role-guard.sh"
bash "$ROOT/codex/tests/test-install-host-role.sh"
bash "$ROOT/codex/tests/test-host-access-broker.sh"
bash "$ROOT/codex/tests/test-install-host-access-broker.sh"
bash "$ROOT/codex/tests/test-installer-source-guard.sh"
# #308: inspect source and isolated installer fixtures only; never the CI host's
# real installation surface. Keep all existing static/runtime gates above/below.
bash "$ROOT/codex/tools/check-installed-drift.sh" --source-only
bash "$ROOT/codex/tests/test-installed-drift.sh"
bash "$ROOT/codex/tests/test-install-runner-flutter.sh"
# #489: fake systemd, Gitea and act_runner only; never the CI host's own runner.
bash "$ROOT/codex/tests/test-repo-runner.sh"
# ADR 0001 D3 (#368): project names outside allowed places may only shrink.
python3 -B "$ROOT/codex/tests/check-project-leak.py"
bash "$ROOT/codex/tests/test-registry-preflight.sh"
bash "$ROOT/codex/tests/test-deploy-notify.sh"
bash "$ROOT/sync/tests/test-inbound-sync.sh"
bash "$ROOT/sync/tests/test-install.sh"
# -t 把 top_level_dir 钉在 codex/runtime，测试模块因此被载为 tests.test_xxx，
# 而 codex/runtime/tests 不再进入 sys.path。不带 -t 时 top_level_dir 默认取 -s
# 的值，tests/ 自己被塞进 sys.path，于是同目录测试之间的裸模块名互导
# （from test_controller import ...）在 required CI 下永远解析得成功——#203 那条
# bug 正是因此潜伏到有人换了调用方式才暴露（#205）。加 -t 让 CI 本身以严格模块名
# 运行整套测试，覆盖的不只是 test_import_hygiene.py 的 AST 扫描认得的写法。
# 两种调用发现并执行的 538 条测试逐条一致，见 #205 的 verification 记录。
# #478: the acceptance modules sign, seal and commit real records, and one after another
# with the rest they would triple this step. Each of their test classes runs in a process
# of its own beside the one that runs everything else, at most four at a time. The list is
# still what discovery finds (same top level as above), and every process reports the tests
# it started by their full names: a test that was left out and one that ran twice would add
# up to the same number, but not to the same names.
PYTHONPATH="$ROOT/codex/runtime" python3 - "$ROOT/codex/runtime" <<'PY_UNIT'
import collections
import concurrent.futures
import json
import os
import subprocess
import sys
import tempfile
import unittest

# argv: a file for the names of the tests that were started, then what to run.
CHILD = """
import json, sys, unittest
started = []


class Result(unittest.TextTestResult):
    def startTest(self, test):
        started.append(test.id())
        super().startTest(test)


suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[2:])
outcome = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
with open(sys.argv[1], "w", encoding="utf-8") as report:
    json.dump(started, report)
raise SystemExit(0 if outcome.wasSuccessful() else 1)
"""

top = sys.argv[1]
loader = unittest.TestLoader()
found = loader.discover(top + "/tests", top_level_dir=top)
if loader.errors:
    sys.exit("\n".join(loader.errors))


def walk(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from walk(item)
        else:
            yield item


HEAVY = {"tests.test_acceptance_records", "tests.test_independent_acceptance"}
together, alone, expected = [], [], collections.Counter()
for test in walk(found):
    expected[test.id()] += 1
    module = type(test).__module__
    unit = f"{module}.{type(test).__qualname__}" if module in HEAVY else module
    units = alone if module in HEAVY else together
    if unit not in units:
        units.append(unit)


def run(names):
    with tempfile.TemporaryDirectory() as directory:
        report = os.path.join(directory, "started.json")
        result = subprocess.run([sys.executable, "-c", CHILD, report, *names], capture_output=True, text=True)
        try:
            with open(report, encoding="utf-8") as stream:
                return names, result, json.load(stream)
        except (OSError, ValueError):  # it ended before it could say what it had run
            return names, result, []


with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
    results = list(pool.map(run, [together] + [[name] for name in alone]))
ran, failed = collections.Counter(), []
for names, result, started in results:
    sys.stderr.write(result.stdout + result.stderr)
    ran.update(started)
    if result.returncode:
        failed.append(names[0] if len(names) == 1 else "the other modules")
if failed or ran != expected:
    for label, names in (("not run", expected - ran), ("run more often than found", ran - expected)):
        for name in sorted(names):
            print(f"{label}: {name}", file=sys.stderr)
    sys.exit(f"unit tests: {sum(ran.values())} started, "
             f"{sum(expected.values())} found; failed: {', '.join(failed) or 'none'}")
print(f"unit tests: {sum(ran.values())} of {sum(expected.values())} ran and passed, name by name")
PY_UNIT

# The change document front matter gate, applied to this repository itself
# (#142). Every change directory must resolve through resolve-documents, and no
# summary claiming a PR exists may leave pr_url empty. A platform that ships this
# gate to target repositories has to pass it first.
PYTHONPATH="$ROOT/codex/runtime" python3 -m aisoft_loop.cli \
  check-change-documents --repo "$ROOT" >/dev/null

# change 文档模板的 vendored 副本没有版本号，下游因此无从知道自己何时过期（#190）。
# digest 钉在 codex/config/change-template-sync.json 里：改了模板却不刷新它，平台
# 自己的 required CI 在这里变红，作者被迫在同一次变更里跑 --refresh-digest，而那条
# 命令会打印完整的下游同步清单。闸门只在**平台仓库**上，下游一个阻塞式 check 都不加
# ——那会把上游演进变成下游全部在途 PR 的阻塞，代价远大于一次复制覆盖。
bash "$ROOT/codex/tools/change-template-sync.sh" --verify-digest >/dev/null
jq -e '.downstream_required_check == "forbidden"' \
  "$ROOT/codex/config/change-template-sync.json" >/dev/null
jq empty "$ROOT/codex/config/change-template-sync.json"
require_heading "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" '模板是 vendored 副本：改动必须由上游广播'

PYTHONPATH="$ROOT/codex/runtime" python3 -m aisoft_gitea_governance.cli \
  --manifest "$ROOT/codex/config/gitea-governance.json" validate >/dev/null
jq empty "$ROOT/codex/config/gitea-governance.json"
PYTHONPATH="$ROOT/codex/runtime" python3 -m aisoft_host_access.cli \
  --access-manifest "$ROOT/codex/config/host-access-broker.json" \
  --governance-manifest "$ROOT/codex/config/gitea-governance.json" \
  validate >/dev/null
jq empty "$ROOT/codex/config/host-access-broker.json"

# #380 (ADR 0001 D3): tests assert the synthetic manifests under
# codex/tests/fixtures/manifests/, never a registered project's entry in the
# real ones. Only the files below may name the real manifests: they install
# it, count its operations, validate that it loads, or build a temp copy.
for fixture_manifest in gitea-governance host-access-broker; do
  [[ -f "$ROOT/codex/tests/fixtures/manifests/$fixture_manifest.json" ]]
done
PYTHONPATH="$ROOT/codex/runtime" python3 -m aisoft_host_access.cli \
  --access-manifest "$ROOT/codex/tests/fixtures/manifests/host-access-broker.json" \
  --governance-manifest "$ROOT/codex/tests/fixtures/manifests/gitea-governance.json" \
  validate >/dev/null
# The pattern covers literal paths, Path joins that name a manifest
# ("codex" / "config" / ..., / "config" / ...) and a bare 'codex/config'
# directory string; other config files and git's "config" do not match.
real_manifest_ref='codex/config/(gitea-governance|host-access-broker)|["'"'"']config/(gitea-governance|host-access-broker)|["'"'"']codex/config["'"'"']|(["'"'"']codex["'"'"'] */ *["'"'"']config["'"'"']|/ *["'"'"']config["'"'"'] */).*(gitea-governance|host-access-broker)'
# The samples are literal source text; $ROOT must not expand.
# shellcheck disable=SC2016
real_manifest_samples="$(printf '%s\n' \
  'ROOT / "codex/config/gitea-governance.json"' \
  'ROOT / "codex" / "config" / "gitea-governance.json"' \
  'ROOT / "config" / "host-access-broker.json"' \
  "repository / 'codex/config' / name" \
  '"$ROOT/codex/config/host-access-broker.json"' \
  'self.git("config", "user.name", "x")' \
  '"$ROOT/codex/tests/fixtures/manifests/gitea-governance.json"')"
[[ "$(rg -c "$real_manifest_ref" <<<"$real_manifest_samples")" == 5 ]]
# Allowed: smoke itself and the leak guard read the real manifests on purpose;
# the installer tests install and count them; sync-gitea-service-policy pins
# its real-manifest behaviour (the PAT helper tests moved to the synthetic
# fixtures in #385); the change-template-sync and leak-guard tests write temp trees; the
# classification fixture only quotes the path in an Issue comment; the bootstrap
# and gitea-readonly tests write a fixture copy into a temp layout (#416).
if rg -n "$real_manifest_ref" "$ROOT/codex/runtime/tests" "$ROOT/codex/tests" \
  --glob '!**/codex/tests/smoke.sh' --glob '!**/codex/tests/check-project-leak.py' \
  --glob '!**/codex/runtime/tests/test_project_leak.py' \
  --glob '!**/codex/tests/test-install-host-access-broker.sh' \
  --glob '!**/codex/tests/test-installer-source-guard.sh' \
  --glob '!**/codex/tests/test-sync-gitea-service-policy.sh' \
  --glob '!**/codex/tests/test-change-template-sync.sh' \
  --glob '!**/codex/tests/test-bootstrap-gitea-service-account.sh' \
  --glob '!**/codex/tests/test-gitea-readonly.sh' \
  --glob '!**/codex/tests/fixtures/classification/issue-comment-overrides-body.json'; then
  echo '测试必须读 codex/tests/fixtures/manifests/ 的合成夹具，不得读真实 manifest（#380）' >&2
  exit 1
fi
# The two temp-layout tests above are exempt only for their own copies; they may
# never point at the checkout's real manifests (#416).
if rg -n '\$\{?(ROOT|root)\}?/codex/config' \
  "$ROOT/codex/tests/test-bootstrap-gitea-service-account.sh" "$ROOT/codex/tests/test-gitea-readonly.sh"; then
  echo '临时布局测试不得引用 checkout 的真实 manifest（#416）' >&2
  exit 1
fi

while IFS= read -r json_file; do
  jq empty "$json_file"
done < <(find "$ROOT/architecture" -type f -name '*.json' ! -path '*/fixtures/invalid/duplicate-key.json' | sort)

if rg -n '(^|[[:space:]])(import yaml|from yaml)' \
  "$ROOT/codex/runtime/aisoft_architecture" "$ROOT/architecture"; then
  echo 'Architecture V1 must not introduce a YAML parser.' >&2
  exit 1
fi

for reference in windows sqlite; do
  "$ROOT/architecture/bin/aisoft-architecture" validate \
    --catalog "$ROOT/architecture/catalog.json" \
    --catalog-releases "$ROOT/architecture/catalog-releases" \
    --profiles-dir "$ROOT/architecture/profiles" \
    --schema-dir "$ROOT/architecture/schemas" \
    --project "$ROOT/architecture/reference/$reference/architecture.json" \
    --repo-root "$ROOT/architecture" \
    --lock "$ROOT/architecture/reference/$reference/architecture.lock.json" \
    --today 2026-09-05 >/dev/null
done

jq -e '
  .schema_version == 2 and
  (.canonical | length) == 27 and
  ([.canonical[].name] | unique | length == 27) and
  ([.canonical[].name] | sort) == [
    "approved",
    "awaiting-triage",
    "completed",
    "complexity/complex",
    "complexity/small",
    "deployed",
    "needs-analysis",
    "pr-open",
    "spec-drafting",
    "spec-review",
    "triage/bug",
    "triage/enhancement",
    "triage/needs-info",
    "triage/needs-triage",
    "triage/ready-for-agent",
    "triage/ready-for-human",
    "triage/wontfix",
    "type/bugfix",
    "type/data",
    "type/docs",
    "type/feature",
    "type/maintenance",
    "type/platform",
    "type/refactor",
    "type/reliability",
    "type/security",
    "type/test"
  ] and
  ([.project_extensions.allowed_prefixes[].prefix] | sort) == [
    "area/",
    "priority/"
  ] and
  ([.retired[].name] | sort) == ["complexity/standard"] and
  all(.canonical[];
    (.name | length > 0) and
    (.description | type == "string" and length > 0) and
    (.color | test("^[0-9a-fA-F]{6}$"))
  )
' "$ROOT/codex/config/gitea-labels.json" >/dev/null

# 生命周期八个标签名必须只有一处事实源（#115 AC-7）。任何枚举全套名字的文件都是一份副本，
# 因此把「枚举全套」的文件集合整个钉死，新增一份必须显式改这里、被 review 看见。
#
# 允许的四份分两类，缺一不可：
#   - 事实源与其镜像：gitea-labels.json 是 manifest 本身；contract.py 的 LIFECYCLE_LABELS 是
#     Python 侧字面量，由 codex/runtime/tests/test_contract.py 反向钉回 manifest。
#   - 钉住事实源的测试：本文件上面那段 manifest 内容断言；test-gitea-label-manifest.sh 钉住
#     aisoft_label_manifest_lifecycle 的输出。二者的字面量是断言而不是可被消费的来源——测试
#     若改成同样「派生」就成了自证，无法发现派生规则本身写错。
#
# 生产消费者一律调用 aisoft_label_manifest_lifecycle 或 aisoft_loop.contract.LIFECYCLE_LABELS，
# 不得再抄一遍（#115 前 mark-deployed-issues.sh 就是这样漂移出第五份的）。
lifecycle_sources=()
while IFS= read -r candidate; do
  lifecycle_hits=0
  for lifecycle_name in needs-analysis awaiting-triage spec-drafting spec-review \
    approved pr-open completed deployed; do
    if grep -Eq "(^|[^a-zA-Z0-9_/-])$lifecycle_name([^a-zA-Z0-9_/-]|\$)" "$candidate"; then
      lifecycle_hits=$((lifecycle_hits + 1))
    fi
  done
  if [[ "$lifecycle_hits" == 8 ]]; then
    lifecycle_sources+=("${candidate#"$ROOT/"}")
  fi
done < <(rg -l --no-messages 'needs-analysis' "$ROOT/codex")
if [[ "$(printf '%s\n' "${lifecycle_sources[@]}" | LC_ALL=C sort)" != 'codex/config/gitea-labels.json
codex/runtime/aisoft_loop/contract.py
codex/tests/smoke.sh
codex/tests/test-gitea-label-manifest.sh' ]]; then
  echo '生命周期标签列表出现第二处硬编码副本（#115 AC-7）；应从 label manifest 派生。枚举全套名字的文件：' >&2
  printf '%s\n' "${lifecycle_sources[@]}" | LC_ALL=C sort >&2
  exit 1
fi

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$ROOT/codex/runtime" \
  python3 -m aisoft_loop.matt_snapshot verify \
  "$ROOT/codex/vendor/mattpocock/v1.3.1" \
  "$ROOT/codex/vendor/mattpocock/v1.3.1/manifest.json" >/dev/null
# #392：superpowers 的 vendor 快照是三端核对基准与 Cursor 项目级导出源。
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$ROOT/codex/runtime" \
  python3 -m aisoft_loop.matt_snapshot verify --pack superpowers \
  "$ROOT/codex/vendor/superpowers/v7.0.0" \
  "$ROOT/codex/vendor/superpowers/v7.0.0/manifest.json" >/dev/null

if rg -n -g '!**/tests/smoke.sh' \
  'dangerously-bypass|--yolo|danger-full-access|dangerously-skip-permissions|permission-mode +bypassPermissions' \
  "$ROOT/codex"; then
  echo '检测到禁止的 provider 绕过参数' >&2
  exit 1
fi

for skill in aisoft-matt-workflow gitea-analyze-change gitea-spec-plan gitea-development-loop gitea-implement-change gitea-platform-ops; do
  [[ -f "$ROOT/skills/$skill/SKILL.md" ]]
  [[ -f "$ROOT/skills/$skill/agents/openai.yaml" ]]
  grep -Fq "\$$skill" "$ROOT/skills/$skill/agents/openai.yaml"
done

# #379（ADR 0001 D8）：技能只有一份源 skills/，由 skills.manifest 声明落点。旧的三处源目录
# 不得复活，否则两份正文又会各自漂移；正文不写某一家独有的工具名，需要的能力用能力名并写降级做法。
for retired_skill_source in "$ROOT/skill-for-codex" "$ROOT/codex/skills"; do
  if [[ -e "$retired_skill_source" ]]; then
    echo "技能源已合并到 skills/，不得恢复 $retired_skill_source（#379）" >&2
    exit 1
  fi
done
if find "$ROOT/skill-for-claude" -name SKILL.md -print -quit | grep -q .; then
  echo 'skill-for-claude/ 只放脚本，技能正文属于 skills/（#379）' >&2
  exit 1
fi
[[ -f "$ROOT/skills/skills.manifest" ]]
bash -n "$ROOT/codex/lib/skills-manifest.sh"
if rg -n 'Skill tool|Agent tool|spawn_task|spawn_agent|send_message|archive_session|set_session_title|TodoWrite|TaskCreate|AskUserQuestion|request_user_input|update_plan|apply_patch|Claude Code' \
  "$ROOT"/skills/*/SKILL.md; then
  echo '单一来源技能正文不得出现某一家独有的工具名，改用能力名并写降级做法（#379）' >&2
  exit 1
fi

[[ -f "$ROOT/CLAUDE.md" ]]
grep -Fq '@AGENTS.md' "$ROOT/CLAUDE.md"
[[ "$(grep -c '^## Agent skills$' "$ROOT/CLAUDE.md")" == 1 ]]
grep -Fq 'AISoftPlatform Gitea' "$ROOT/CLAUDE.md"
grep -Fq 'docs/agents/issue-tracker.md' "$ROOT/CLAUDE.md"
grep -Fq 'namespaced Matt triage labels' "$ROOT/CLAUDE.md"
grep -Fq 'docs/agents/triage-labels.md' "$ROOT/CLAUDE.md"
grep -Fq 'single-context' "$ROOT/CLAUDE.md"
grep -Fq 'docs/agents/domain.md' "$ROOT/CLAUDE.md"
# docs/agents/ must match the canonical templates byte for byte.
PYTHONPATH="$ROOT/codex/runtime" python3 -m unittest \
  tests.test_host_access.MattRepositoryAdapterTests.test_agent_configuration_matches_canonical_templates


[[ -f "$ROOT/skills/aisoft-platform/SKILL.md" ]]
[[ -f "$ROOT/skills/aisoft-platform/agents/openai.yaml" ]]
[[ -f "$ROOT/skills/aisoft-platform/references/private-gitea-access.md" ]]
# The routing table is the single source of the route card (#395, ADR 0002 D1):
# five rows, the closed value sets, and the skills that send sessions to it.
# test_route_policy.py checks the cells; this guard keeps the structure in place.
route_policy="$ROOT/skills/aisoft-platform/references/route-policy.md"
[[ -f "$route_policy" ]]
# A pipeline, not [[ ]]: bash 3.2 does not stop on a failed [[ ]] under set -e.
grep -cE '^\| R[1-5] \|' "$route_policy" | grep -Fxq 5
grep -Fxq '## 取值闭集' "$route_policy"
# shellcheck disable=SC2016 # the backticks are literal Markdown, not expansions
grep -Fxq '| tier | `standard`, `frontier`, `max` |' "$route_policy"
# shellcheck disable=SC2016
grep -Fxq '| effort | `medium`, `high`, `max` |' "$route_policy"
grep -Fq 'references/route-policy.md' "$ROOT/skills/aisoft-platform/SKILL.md"
grep -Fq 'route-policy.md' "$ROOT/skills/issue-session-flow/SKILL.md"
require_heading "$ROOT/08-双工具共存与实施.md" '7.3 模型档位'
grep -Fq "private-repository \`404\`" "$ROOT/skills/aisoft-platform/SKILL.md"
grep -Fq 'never begin with anonymous API access' \
  "$ROOT/skills/gitea-platform-ops/SKILL.md"
grep -Fq 'gitea-readonly.sh' \
  "$ROOT/skills/aisoft-platform/references/private-gitea-access.md"
grep -Fq 'ensure-gitea-collaborator.sh' \
  "$ROOT/skills/aisoft-platform/references/onboarding-runbook.md"
grep -Fq 'gitea-governance.json' \
  "$ROOT/skills/aisoft-platform/references/onboarding-runbook.md"
grep -Fq 'gitea.labels.provision' \
  "$ROOT/skills/aisoft-platform/references/onboarding-runbook.md"
if rg -n '建七个类型标签|建两个互斥的复杂度标签|建八个标签|建七个 Matt triage 标签' \
  "$ROOT/skills/aisoft-platform/references/onboarding-runbook.md"; then
  echo 'onboarding runbook §5 仍保留手工建标签散文步骤（#108 AC-6）' >&2
  exit 1
fi
grep -Fq 'retire-shared-bot' \
  "$ROOT/skills/gitea-platform-ops/SKILL.md"
grep -Fq 'BLOCKED_EXTERNAL' \
  "$ROOT/codex/tools/ensure-gitea-collaborator.sh"
grep -Fq 'BLOCKED_EXTERNAL' \
  "$ROOT/codex/tools/bootstrap-gitea-service-account.sh"

# #231: platform governance stays project-neutral, delivery-neutral and
# provider-equal. The governance set is every file that is installed as Agent
# behaviour or copied into every downstream project; project names and
# delivery implementations belong to each project's own profile and AGENTS.md.
# #241 widened the two named Codex skill entries to every Codex SKILL.md, and
# #379 moved every skill into the single source skills/ (codex/vendor/ is an
# upstream snapshot and stays out)
# and aligned the delivery pattern with the Issue #241 AC-1 grep.
governance_set=(
  "$ROOT"/skills/*/SKILL.md
  "$ROOT/templates/project/AGENTS.md"
  "$ROOT/usage/CONTRACT.md"
  "$ROOT/templates/project/ci/ci.yml"
  "$ROOT/templates/project/ci/merge-preview.sh"
)
# #402: the CI reference a project copies checks out from the job's own Gitea;
# no step downloads an action from GitHub.
# A `uses` key anywhere a YAML key can start: block item, inline mapping, quoted.
ci_uses_action() {
  grep -v '^[[:space:]]*#' | grep -Eq "(^|[[:space:]{,-])[\"']?uses[\"']?[[:space:]]*:"
}
if ci_uses_action <"$ROOT/templates/project/ci/ci.yml"; then
  echo '项目 CI 参考不得用 GitHub action（#402，checkout 只走本 job 的 Gitea）' >&2
  exit 1
fi
for ci_uses_probe in '      - uses: actions/checkout@v4' '      - { uses: actions/checkout@v4 }' \
  "      - 'uses': actions/checkout@v4" '      - name: x' ; do
  if printf '%s\n' "$ci_uses_probe" | ci_uses_action; then ci_uses_hit=yes; else ci_uses_hit=no; fi
  case "$ci_uses_probe:$ci_uses_hit" in
    *'name: x:no' | *'uses'*':yes') ;;
    *) echo "CI uses 守卫判错：$ci_uses_probe" >&2; exit 1 ;;
  esac
done
# An unexpanded glob or a renamed file would make rg exit 2, which `if rg`
# reads as "no match"; assert every member exists so the guard fails closed.
for governance_file in "${governance_set[@]}"; do
  [[ -f "$governance_file" ]]
done
if rg -ni 'NewEMaint|SFMDigitalBoard|HSDB|WMPDA|SapTable|rsdesign|myapp|smoke-test|LocalWMS' \
  "${governance_set[@]}"; then
  echo '平台治理文件不得出现具体项目名（#231 AC-1）' >&2
  exit 1
fi
if rg -ni 'docker-release|PM2|Compose|systemd-native|IIS|sqlite3 .backup|release symlink' \
  "${governance_set[@]}"; then
  echo '平台治理文件不得出现交付形态实现名（#231 AC-2，#241 扩展）' >&2
  exit 1
fi
# Shared references are installed into every developer's skills directory
# (#233 G-01), so the project-name guard covers them too. Delivery
# implementation names stay allowed there: runbook §4/§9 must list the
# architecture delivery_contract values.
references_set=("$ROOT"/skills/*/references/*.md)
if rg -ni 'NewEMaint|SFMDigitalBoard|HSDB|WMPDA|SapTable|rsdesign|myapp|smoke-test|LocalWMS' \
  "${references_set[@]}"; then
  echo '共享 references 不得出现具体项目名（#233 G-01）' >&2
  exit 1
fi
# Live documents only: archive/, docs/changes/ and codex/vendor/ are history or
# upstream snapshots, and this file carries the pattern itself.
if rg -n '默认主处理者|primary handler|维护与部署|开发与设计|Codex 为主|对等补位' \
  --glob '!archive/**' --glob '!docs/changes/**' --glob '!codex/vendor/**' \
  --glob '!codex/tests/smoke.sh' "$ROOT"; then
  echo '活文档不得把 Claude Code 与 Codex 分主辅（#231 AC-3）' >&2
  exit 1
fi

if rg -n 'Authorization: token|AUTH=' "$ROOT/codex/agent"; then
  echo 'shell runtime must not construct token-bearing auth argv' >&2
  exit 1
fi
# #391: the VM Development Loop left main (ADR 0002); its scripts must not return.
for retired in analyze-claude analyze-codex claude-analyzer claude-provider codex-analyzer \
  codex-provider common loop-controller project-poll provider-poll; do
  if [[ -e "$ROOT/codex/agent/$retired.sh" ]]; then
    echo "codex/agent/$retired.sh 已随 #391 退出" >&2
    exit 1
  fi
done
if [[ -e "$ROOT/codex/install-vm.sh" || -e "$ROOT/codex/systemd" || -e "$ROOT/templates/agent" ]]; then
  echo 'install-vm、codex/systemd 与 templates/agent 已随 #391 退出' >&2
  exit 1
fi
grep -Fq 'READY_FOR_REVIEW' "$ROOT/skills/gitea-development-loop/SKILL.md"

root_agents="$ROOT/AGENTS.md"
literal_dollar='$'
literal_backtick='`'
instruction="$root_agents"
grep -Fq '<role>-<short-description>-<YYMMDD>.md' "$instruction"
grep -Fq "${literal_dollar}aisoft-matt-workflow" "$instruction"
grep -Fq "${literal_dollar}setup-matt-pocock-skills" "$instruction"
grep -Fq 'templates/docs/agents/issue-tracker.md' "$instruction"
grep -Fq 'templates/docs/agents/triage-labels.md' "$instruction"
grep -Fq 'templates/docs/agents/domain.md' "$instruction"
grep -Fq "${literal_dollar}triage #N" "$instruction"
grep -Fq "${literal_dollar}to-spec #N" "$instruction"
grep -Fq "${literal_dollar}to-tickets #N" "$instruction"
grep -Fq "${literal_dollar}implement #N Txx" "$instruction"
grep -Fq 'gitea-analyze-change' "$instruction"
grep -Fq 'gitea-spec-plan' "$instruction"
grep -Fq 'gitea-development-loop' "$instruction"
grep -Fq 'gitea-implement-change' "$instruction"
grep -Fq 'gitea-platform-ops' "$instruction"
grep -Fq 'triage/ready-for-agent' "$instruction"
grep -Fq 'approved' "$instruction"
grep -Fq "exact ${literal_backtick}change/N-short-description${literal_backtick}" "$instruction"
grep -Fq 'ADR 0002' "$instruction"
for legacy_basename in 00-summary.md 01-spec.md 02-plan.md 03-verification.md; do
  grep -Fq "$legacy_basename" "$instruction"
done
grep -Fq "${literal_backtick}documents${literal_backtick}" "$root_agents"
# #416 (ADR 0001 D9): the maintenance rules are pinned by section, not by sentence.
# The Matt setup tracker option is a value, not a sentence, so it stays pinned.
grep -Fq "${literal_backtick}Other${literal_backtick}" "$root_agents"
for agents_section in 边界 'Issue 与命名' 判级与确认 开发编排 'Git、合并与部署' 治理文件 凭据与验证 目录; do
  require_heading "$root_agents" "$agents_section"
done

analyze_skill="$ROOT/skills/gitea-analyze-change/SKILL.md"
spec_skill="$ROOT/skills/gitea-spec-plan/SKILL.md"
loop_skill="$ROOT/skills/gitea-development-loop/SKILL.md"

declared_analyzer_headings="$(
  awk '
    /Produce exactly these two level-two Markdown sections/ {
      in_output_section_list = 1
      next
    }
    in_output_section_list && /^[0-9]+\./ { exit }
    in_output_section_list && match($0, /`## [^`]+`/) {
      print substr($0, RSTART + 1, RLENGTH - 2)
    }
  ' "$analyze_skill"
)"
expected_analyzer_headings="$(
  printf '%s\n' \
    '## 索引' \
    '## AI 判级'
)"
if [[ "$declared_analyzer_headings" != "$expected_analyzer_headings" ]]; then
  echo 'Analyzer 输出节列表必须且只能按规定顺序包含两个二级标题' >&2
  exit 1
fi
if grep -Fq '## 复杂度建议' "$analyze_skill"; then
  exit 1
fi

classification_schema="$(
  awk '
    /emit one YAML block using this schema and field order:/ {
      waiting_for_schema = 1
      next
    }
    waiting_for_schema && $0 == "```yaml" {
      in_schema = 1
      next
    }
    in_schema && $0 == "```" { exit }
    in_schema { print }
  ' "$analyze_skill"
)"
classification_fields="$(
  awk -F: '/^[a-z_]+:/ { print $1 }' <<<"$classification_schema"
)"
expected_classification_fields="$(
  printf '%s\n' \
    change_type \
    requested_complexity \
    assessed_complexity \
    effective_complexity \
    contract_effect \
    reason \
    risk_flags \
    required_docs \
    confidence \
    override_reason
)"
if [[ "$classification_fields" != "$expected_classification_fields" ]]; then
  echo 'Analyzer 分类 YAML 必须按规定顺序包含全部顶层字段' >&2
  exit 1
fi

for sample_field in \
  'change_type: bugfix' \
  'requested_complexity: auto' \
  'assessed_complexity: small' \
  'effective_complexity: small' \
  'contract_effect: restore' \
  'reason: 恢复已经明确的既有行为' \
  'risk_flags: []' \
  'required_docs:' \
  'confidence: high' \
  "override_reason: ''"; do
  grep -Fxq "$sample_field" <<<"$classification_schema"
done

grep -Fq 'needs-human-decision' "$analyze_skill"
omit_effective="omit \`effective_complexity\`"
grep -Fq "$omit_effective" "$analyze_skill"
grep -Fq 'contract_effect: unclear' "$analyze_skill"
grep -Fq 'type/feature' "$analyze_skill"
grep -Fq 'effective_complexity: complex' "$spec_skill"
grep -Fq 'NEEDS_HUMAN_DECISION' "$loop_skill"
grep -Fq 'NEXT: reclassify as complex and create spec/plan' "$loop_skill"

safe_classification_fields="$expected_classification_fields"
unclear_classification_fields="$(
  printf '%s\n' \
    change_type \
    requested_complexity \
    assessed_complexity \
    contract_effect \
    reason \
    risk_flags \
    required_docs \
    confidence \
    override_reason
)"

fixture_fields() {
  awk -F: '/^[a-z_]+:/ { print $1 }' "$1"
}

fixture_required_docs() {
  awk '
    /^required_docs:/ { in_docs = 1; next }
    in_docs && /^  - / { sub(/^  - /, ""); print; next }
    in_docs { exit }
  ' "$1"
}

small_fixture="$ROOT/codex/tests/fixtures/classification/small.yaml"
complex_fixture="$ROOT/codex/tests/fixtures/classification/complex.yaml"
unclear_fixture="$ROOT/codex/tests/fixtures/classification/unclear.yaml"

[[ "$(fixture_fields "$small_fixture")" == "$safe_classification_fields" ]]
[[ "$(fixture_fields "$complex_fixture")" == "$safe_classification_fields" ]]
[[ "$(fixture_fields "$unclear_fixture")" == "$unclear_classification_fields" ]]
grep -Fxq 'effective_complexity: small' "$small_fixture"
grep -Fxq 'effective_complexity: complex' "$complex_fixture"
if grep -Eq '^effective_complexity:' "$unclear_fixture"; then
  echo 'Unclear classification fixture must omit effective_complexity' >&2
  exit 1
fi
grep -Fxq 'contract_effect: unclear' "$unclear_fixture"
[[ "$(fixture_required_docs "$small_fixture")" == $'summary\nspec' ]]
[[ "$(fixture_required_docs "$unclear_fixture")" == 'summary' ]]
[[ "$(fixture_required_docs "$complex_fixture")" == $'summary\nspec\nplan' ]]

for template in summary.md spec.md plan.md verification.md; do
  file="$ROOT/templates/docs/changes/_template/$template"
  front_matter="$(
    awk '
      NR == 1 && $0 == "---" { in_front_matter = 1; next }
      in_front_matter && $0 == "---" { found_end = 1; exit }
      in_front_matter { print }
      END { if (!in_front_matter || !found_end) exit 1 }
    ' "$file"
  )"
  for field in change_type requested_complexity assessed_complexity effective_complexity contract_effect confidence risk_flags; do
    grep -Eq "^${field}:" <<<"$front_matter"
  done
done
! rg -n 'complexity_recommendation:' "$ROOT/templates/docs/changes/_template" || exit 1

summary_template="$ROOT/templates/docs/changes/_template/summary.md"
grep -Fq 'WRAPPER_CONDITIONAL' "$summary_template"
grep -Fq 'delete every' "$summary_template"
grep -Fq "\`effective_complexity:\` key from both the front matter and the \`## AI 判级\`" "$summary_template"
grep -Eq '^reason:' "$summary_template"
grep -Eq '^required_docs:' "$summary_template"

require_heading "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" '4. 平台三维标签与 Matt triage'
require_heading "$ROOT/04-Agent编排与定时任务.md" '2. 判级输出'
grep -Fq '功能性更改' "$ROOT/AGENTS.md"

# #243: 立案即落在流程入口，开放 Issue 有确定性的清扫节奏。清扫节写在 issue-session-flow
# 里（#379 起只有一份），衍生 Issue 的正文要求与默认认领方写在 03 与 tracker 里。tracker 与
# templates/ 下的副本由上面的 cmp 逐字节钉住，所以这里只钉活文档那一份。需裁决汇总的固定抬头
# 也钉住，格式漂了就在这里变红。
session_flow_skill="$ROOT/skills/issue-session-flow/SKILL.md"
grep -Fq '## 开放 Issue 清扫' "$session_flow_skill"
grep -Fq '需裁决（n 条）' "$session_flow_skill"
grep -Fq 'gitea.issue.labels.set --number N --lifecycle needs-analysis' "$session_flow_skill"
require_heading "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" '衍生 Issue 的正文与认领'

# #298: change worktree 的单写者归属。三样东西必须同时在场，少一样这条合同就退回成一句
# 无法执行的建议：归属规则本身、那条 Red Flag，以及「push 之后核对 pushed_head」这一步——
# 闸门拦不住「别人改写了 HEAD 而你自己去推」，返回体是那个事件唯一确定性可检出的地方。
require_heading "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" 'change worktree 的单写者归属'
grep -Fq 'claim-worktree' "$session_flow_skill"
grep -Fq 'pushed_head' "$session_flow_skill"
grep -Fq 'scan-worktrees' "$session_flow_skill"
grep -Fq '## change worktree 的单写者归属' "$session_flow_skill"
# #379（ADR 0001 D6）：交叉审核是维护层固定步骤。流程正文、矩阵条目与两个技能里的入口都在场，
# 少一处就退回成一句没有落点的原则。
require_heading "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" '交叉审核（平台仓 complex，ADR 0001 D6）'
# #412：治理表回写是平台批次自己 PR 里的固定步骤，不再留给下一批顺手改。
require_heading "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" '治理表回写（平台仓）'
require_heading "$ROOT/08-双工具共存与实施.md" '7.1 平台维护层（平台仓验收，两个 provider 对等）'
grep -Fq '交叉审查: ' "$session_flow_skill"
# 平台技能只钉它指向 03 小节的引用，不钉正文句子（ADR 0001 D9）。
# shellcheck disable=SC2016 # backticks are literal Markdown, not expansions
grep -Fq '`03` §「交叉审核」' "$ROOT/skills/aisoft-platform/SKILL.md"
grep -Fq '## Derived Issues' "$ROOT/docs/agents/issue-tracker.md"
grep -Fq -- '--entry-label' "$ROOT/skills/aisoft-platform/SKILL.md"

# #355: Claude 侧外部技能包边界，三组守卫。
# 可解析性：装到 Claude 落点的技能里以 $ 开头的技能名必须是 pin 住的 Matt 快照里真实存在的技能。
# Claude 落点只装 skills.manifest 声明给 claude 的技能，引用 Codex 才有的 adapter 就是悬空引用。
claude_platform_skill="$ROOT/skills/aisoft-platform/SKILL.md"
matt_adapter="$ROOT/skills/aisoft-matt-workflow/SKILL.md"
matt_manifest="$ROOT/codex/vendor/mattpocock/v1.3.1/manifest.json"
matt_skill_names="$(jq -r '.skills[].name' "$matt_manifest")"
claude_landing_skills=()
while read -r claude_skill_name claude_skill_targets; do
  [[ -n "$claude_skill_name" && "$claude_skill_name" != \#* ]] || continue
  case ",$claude_skill_targets," in
    *,claude,*) claude_landing_skills+=("$ROOT/skills/$claude_skill_name/SKILL.md") ;;
  esac
done <"$ROOT/skills/skills.manifest"
if [[ "${#claude_landing_skills[@]}" == 0 ]]; then
  echo 'skills.manifest 没有声明任何 Claude 落点技能，可解析性守卫空转（#379）' >&2
  exit 1
fi
claude_skill_references="$(grep -ho '\$[a-z][a-z0-9-]*' "${claude_landing_skills[@]}" | LC_ALL=C sort -u)"
# 显式 if：bash 3.2 的 set -e 不因 [[ ]] 失败而退出，裸写在本机是静默失效的守卫。
if [[ -z "$claude_skill_references" ]]; then
  echo 'Claude 侧技能里没有找到任何 $ 技能引用，可解析性守卫空转（#355 AC-3）' >&2
  exit 1
fi
while IFS= read -r claude_skill_reference; do
  if ! grep -Fqx -- "${claude_skill_reference#\$}" <<<"$matt_skill_names"; then
    echo "Claude 侧技能引用了无法解析的 $claude_skill_reference（#355 AC-3）" >&2
    exit 1
  fi
done <<<"$claude_skill_references"
# 两侧对照：同一个 pin，四条 v1.3.1 规则各有成对的锚定短语（Claude 侧中文、Codex 侧英文）。
# 任一侧改掉其中一句，两个 provider 的合同就不再等价，在这里变红。
matt_pin="$(jq -r '.commit' "$matt_manifest")"
grep -Fq "$matt_pin" "$claude_platform_skill"
grep -Fq "$matt_pin" "$matt_adapter"
while IFS='|' read -r claude_phrase codex_phrase; do
  if ! grep -Fq -- "$claude_phrase" "$claude_platform_skill" ||
    ! grep -Fq -- "$codex_phrase" "$matt_adapter"; then
    echo "两侧 Matt 规则不再成对：$claude_phrase ↔ $codex_phrase（#355 AC-5）" >&2
    exit 1
  fi
done <<'MATT_RULE_PAIRS'
不授予 push、PR、merge 或部署权限|grants no push, PR, merge or deployment authority
记 `NOT RUN`|unexecuted checks remain `NOT RUN`
写入编排在平台项目内禁用|writing orchestration is disabled
保持 change worktree 的单写者|Keep the change worktree's single-writer frontier
仅在人明确要求 Matt 的 retro 时加载|only an explicit request for Matt's retrospective
不启动自主回顾循环|start an autonomous retrospective loop
`docs/agents/domain.md`|`docs/agents/domain.md`
定义冲突时停止|Conflicting definitions stop migration
MATT_RULE_PAIRS
# 落点：superpowers 的默认目录不进仓库，映射的四行都在场。
grep -Fqx '.superpowers/' "$ROOT/.gitignore"
if [[ -e "$ROOT/docs/superpowers" ]]; then
  echo '设计与计划文档属于 docs/changes/N-short-description/，不得落在 docs/superpowers/（#355 AC-4）' >&2
  exit 1
fi
for superpowers_anchor in \
  'docs/superpowers/specs/' \
  'finishing-a-development-branch' \
  'AWAITING_PR_CONFIRMATION' \
  '同一时刻只有一个写者'; do
  grep -Fq -- "$superpowers_anchor" "$claude_platform_skill"
done
grep -Fq '外部技能包边界' "$session_flow_skill"
# #375：brainstorming 的自定级不替代平台判级（#379 起两侧共用这一份平台技能）。
# shellcheck disable=SC2016 # backticks are literal Markdown, not expansions
grep -Fq '它的定级与聊天内确认不替代平台判级与 `approved`' "$claude_platform_skill"
# 升级适配清单（AC-8）：清单在 08 §5，已填写的记录在 08 附录；平台技能有一个入口。
require_heading "$ROOT/08-双工具共存与实施.md" '外部技能包升级后的适配检查'
require_heading "$ROOT/08-双工具共存与实施.md" '附：升级适配记录'
if ! grep -Fq '外部技能包升级后的适配检查' "$claude_platform_skill"; then
  echo "平台技能缺少升级适配清单入口：$claude_platform_skill（#355 AC-8）" >&2
  exit 1
fi

if rg -n 'complexity_recommendation|最终 `complexity` 由人|人确认 Issue 验收标准与 complexity=small' \
  "$ROOT/AGENTS.md" "$ROOT/README.md" \
  "$ROOT/03-Issue-Spec-Plan与单闸门开发流程.md" \
  "$ROOT/04-Agent编排与定时任务.md"; then
  echo '检测到旧的人工确认或复杂度建议合同' >&2
  exit 1
fi

require_heading "$ROOT/02-CI与自动部署流水线.md" '7. 首次部署与部署变更验收'
require_heading "$ROOT/05-通知与多人协作.md" '1. 事件覆盖（Gitea 自动发信）'
require_heading "$ROOT/06-运维手册与踩坑集.md" '3. AI 辅助故障诊断'
require_heading "$ROOT/07-内网与生产平移路线.md" '7. 生产边界'

# R14 (#403)：01–08 每册第三行是「现行合同」段、文末有「来历」表；README 除导航表与
# 链接目标外不手写日期与版本号（状态由 aisoft-platform-readiness.sh --render-readme 生成）。
for contract_doc in "$ROOT"/0[1-8]-*.md; do
  if ! sed -n 3p "$contract_doc" | grep -q '^> 现行合同：'; then
    echo "分册第三行不是「现行合同」段：$contract_doc" >&2
    exit 1
  fi
  require_heading "$contract_doc" '来历'
done
python3 -I - "$ROOT/README.md" <<'PY'
import re, sys
text = re.sub(r"\]\([^)]*\)", "]", open(sys.argv[1], encoding="utf-8").read())
section, hits = "", []
for number, line in enumerate(text.splitlines(), 1):
    if line.startswith("## "):
        section = line
    if section.startswith("## 5. 文档导航") and line.startswith("|"):
        continue
    # Digit-only boundaries: letters or Chinese right next to a date or version
    # (2026-10-21UTC, Gitea1.26.4, 版本v1.2) are still hits.
    for match in re.finditer(r"(?<![0-9])20[0-9]{2}-[0-9]{2}-[0-9]{2}(?![0-9])|(?<![0-9])v[0-9]+(?:\.[0-9]+)+(?![0-9])|(?<![0-9.])[0-9]+\.[0-9]+\.[0-9]+(?![0-9])", line):
        hits.append(f"README.md:{number}: {match.group(0)}")
if hits:
    print("README 出现手写日期或版本号（状态请用 readiness --render-readme）：", *hits, sep="\n", file=sys.stderr)
    sys.exit(1)
PY

# R14 (#403)：正文钉子棘轮。`grep -Fq` 行数只减不增；新钉子优先 require_heading，
# 确实要加就在同一 PR 抬基线并在 PR 正文说明。
smoke_pin_baseline="$(jq -er '.grep_fq_lines' "$ROOT/codex/tests/smoke-pin-baseline.json")"
smoke_pin_count="$(grep -c 'grep -Fq' "$ROOT/codex/tests/smoke.sh")"
if ((smoke_pin_count > smoke_pin_baseline)); then
  echo "smoke 的 grep -Fq 钉子 ${smoke_pin_count} 行，超过基线 ${smoke_pin_baseline}" >&2
  exit 1
elif ((smoke_pin_count < smoke_pin_baseline)); then
  echo "NOTE: smoke 的 grep -Fq 钉子降到 ${smoke_pin_count} 行（基线 ${smoke_pin_baseline}），收紧 codex/tests/smoke-pin-baseline.json"
fi

if rg -n '对应闸门|三道闸门可以分派' "$ROOT/05-通知与多人协作.md"; then
  echo '通知分册仍包含 v2 三闸门现行合同' >&2
  exit 1
fi

if rg -ni 'rsdesign' \
  "$ROOT/codex/agent" \
  "$ROOT/codex/runtime/aisoft_loop"; then
  echo '通用 runtime 入口不得硬编码 rsDesign pilot' >&2
  exit 1
fi

echo 'Codex platform static smoke checks passed.'
