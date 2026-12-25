---
issue: 478
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/478
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - platform-governance
  - agent-governance
  - authorization
  - shared-core
  - external-contract
depends_on: []
status: in-progress
branch: change/478-independent-acceptance
created: 2026-12-24
updated: 2026-12-25
---

# #478 · 验证与审查记录

[Spec](spec-independent-acceptance-261224.md) · [Plan](plan-independent-acceptance-261224.md) · [判级](summary-independent-acceptance-261224.md)

## 基线与范围

- 方案审查的基线：`e8a31437641d8441037dcfafb14ea65bd709a2a4`，草稿写在这个主干的隔离副本里。
- 审查期间主干前进到 `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`，是 #477 的合并。和本票范围只交集审查证据索引一个文件，使用包仍是 1.30.0。
- 实施的基线：`bea0489f76acbaf5eff1d4a8db1edc21f909dc2f`，是 #468 的合并（PR #469，2026-12-24 20:47）。使用包是 1.31.0。它改过的文件有六个也在本票范围里。路由表和本票合同没有变。
- 请负责人确认的是下表「待确认」一列。确认后如有改动，先更新再迁移，迁移后逐份核对字节。本记录和 Summary 的改动逐处写明。

| 文件 | 第 2 轮受审内容的 SHA-256 | 待确认内容的 SHA-256 |
|---|---|---|
| Spec | `5649e1f20ef454d97573044c8433ccf5e2e82e9c75c19a66cd53ce7ad34e8d76` | `f021f591826c199ea3be44495ef4002d000c90e334f531bd90ba2f0379d5de6f` |
| Plan | `015c2d793194c6b483d1bf0300fbd14e3fe0d3bdd2e81f41fd794febabb6f3c1` | `043b160024bac02798a09ae53caf30700b02d78aebee4e5d2ad07f5040a38bc3` |


本记录负责证明 AC-1 到 AC-18。真实账户隔离、指纹签名、真实构建和真实推送不在本票。

## 确认点 1

- 负责人 2026-12-24 18:14 在项目线程「接任软件工厂蓝图总控」答复「都按建议」，同意合同和五件事，条件是限定核对没有新的阻断。
- 限定核对找出 4 处，改好后复核 PASS。负责人 2026-12-24 19:41 答复「按定稿开工」。
- 批准的内容就是上表「待确认」一列。授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。
- 2026-12-24 20:51 用 `aisoft classify --apply 478` 投影判级，`--verify` 读回 `projected`。流程标签经 broker 改为 `approved`，读回 `approved`、`complexity/complex`、`type/platform`。

## 确认点 2

- 负责人 2026-12-25 10:20 在项目线程「接任软件工厂蓝图总控」答复「按你的建议办」，同意提交本票的 PR，也同意整合先后的安排。总控 09:47 的问题见「一处偏离」。
- 授权只到提交唯一最终 PR 和修它的 CI，不含合并、安装和启用。

## 整批基线

分支从上面的实施基线建立。合同迁入和 G0 都算进整批审核的范围。

```aisoft-execution
{
  "change_base": "bea0489f76acbaf5eff1d4a8db1edc21f909dc2f",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 478,
          "branch": "change/478-independent-acceptance",
          "owner": "9e936949-ba46-401f-ba3b-7cbb8a6ccc3a",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-478-independent-acceptance",
          "provider": "claude",
          "plan_path": "docs/changes/478-independent-acceptance/plan-independent-acceptance-261224.md",
          "semantic_hash": "12ab27ab98538d1ca023d46f606ce35be9f2da5ad881c8ddcaba629d82443709"
        },
        "ticket": "T01",
        "ticket_base": "f959c875ff3463c313a82b62a5ec124267e25587",
        "raw_plan_sha256": "043b160024bac02798a09ae53caf30700b02d78aebee4e5d2ad07f5040a38bc3",
        "scope": [
          "02-CI与自动部署流水线.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "GLOSSARY.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/independent-acceptance.md",
          "skills/aisoft-platform/references/onboarding-runbook.md",
          "skills/issue-session-flow/SKILL.md",
          "usage/CONTRACT.md",
          "usage/bundle.json",
          "usage/samples/independent-acceptance/normal.json",
          "usage/samples/independent-acceptance/wrong-version.json",
          "usage/samples/independent-acceptance/missing.json",
          "usage/samples/independent-acceptance/compound-failure.json",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/runtime/aisoft_loop/acceptance_records.py",
          "codex/runtime/aisoft_loop/independent_acceptance.py",
          "codex/tools/aisoft",
          "codex/tools/mark-completed-issues.sh",
          "codex/tests/smoke.sh",
          "codex/tests/test-aisoft-entry.sh",
          "codex/tests/test-mark-completed-issues.sh",
          "codex/tests/test-usage-bundle.sh",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/test_acceptance_records.py",
          "codex/runtime/tests/test_independent_acceptance.py",
          "codex/runtime/tests/independent_acceptance_fixture.py",
          "docs/governance/review-evidence-index.md",
          "docs/changes/478-independent-acceptance/summary-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/spec-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/plan-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/verification-independent-acceptance-261224.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/478/issue-478-34ae182de7319078-12ab27ab98538d1c.md",
        "scratch": ".superpowers/sdd/issue-478-34ae182de7319078-12ab27ab98538d1c",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "grill-me, to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider+security",
          "confirm": "2"
        },
        "source_evidence": {
          "codex/vendor/mattpocock/v1.2.2/manifest.json": {
            "sha256": "a7e1ccccdc1ccc3d0c9af8ec0e7788cf3ac7bc0c308aaaa011ccc493c5d216da",
            "tag": "v1.2.2",
            "commit": "8b36d4fb2635b3c21998dcd8144439c9e5ba7302"
          },
          "codex/vendor/mattpocock/v1.3.1/manifest.json": {
            "sha256": "7cbdaa40307eed3258eddc1019db7f0927864b70d48cd382e202be1e7214e3dd",
            "tag": "v1.3.1",
            "commit": "24fe0ef7737efae15c87225755e9f6f5965e4888"
          },
          "codex/vendor/superpowers/v7.0.0/manifest.json": {
            "sha256": "ad9a021021ce607b35d6aa4e54bf3fb6ef572b148e08966bdf7200293629f692",
            "tag": "v7.0.0",
            "commit": "bb92a77741419a4ab5f06e711a283343f1ada0c3"
          }
        },
        "model_configuration": "not observed by helper; caller records actual model/effort in verification"
      },
      "base": "f959c875ff3463c313a82b62a5ec124267e25587",
      "head": "84c7b6cb15570c23011c436ef05b593184b26f5a",
      "semantic_hash": "12ab27ab98538d1ca023d46f606ce35be9f2da5ad881c8ddcaba629d82443709",
      "validation_sha256": "424fc9e3142398885799c76879c40c8746665aca683c69a9bb7217646259e2d9",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "在 84c7b6cb 上退出 0，origin/main 到 HEAD 的整段差异也查过。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_acceptance_records tests.test_contract tests.test_ticket_execution",
          "result": "PASS",
          "evidence": "在 84c7b6cb 上原样执行，另用 env -u GIT_EDITOR 去掉会话自带的变量，226 项 OK，退出 0。"
        },
        {
          "command": "样例 S01 到 S16 逐项核对",
          "result": "PASS",
          "evidence": "见「T01 样例对照」「整票-1 的返修」和「整票-2 的返修」。"
        },
        {
          "command": "反向证明 M1 到 M12，M9 分四次",
          "result": "PASS",
          "evidence": "见「T01 反向证明」。整票-1 时所在函数改过的 M5、M6、M12 在 f8a1c6c3 上重跑，其余沿用原来的结果，所在函数没有变。整票-2 去掉的八处见「整票-2 的返修」。"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 478,
          "branch": "change/478-independent-acceptance",
          "owner": "3fd6e348-9dbc-4d8e-bf2e-79479828f93f",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-478-independent-acceptance",
          "provider": "claude",
          "plan_path": "docs/changes/478-independent-acceptance/plan-independent-acceptance-261224.md",
          "semantic_hash": "12ab27ab98538d1ca023d46f606ce35be9f2da5ad881c8ddcaba629d82443709"
        },
        "ticket": "T02",
        "ticket_base": "ec7a646e965c20a64eae7c7b158d5f9e90cf6cdd",
        "raw_plan_sha256": "708b8cb610a5d0ea2e7b819a1d6d32a09d77190e4ef904fde4f9d833d7f15486",
        "scope": [
          "02-CI与自动部署流水线.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "GLOSSARY.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/independent-acceptance.md",
          "skills/aisoft-platform/references/onboarding-runbook.md",
          "skills/issue-session-flow/SKILL.md",
          "usage/CONTRACT.md",
          "usage/bundle.json",
          "usage/samples/independent-acceptance/normal.json",
          "usage/samples/independent-acceptance/wrong-version.json",
          "usage/samples/independent-acceptance/missing.json",
          "usage/samples/independent-acceptance/compound-failure.json",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/runtime/aisoft_loop/acceptance_records.py",
          "codex/runtime/aisoft_loop/independent_acceptance.py",
          "codex/tools/aisoft",
          "codex/tools/mark-completed-issues.sh",
          "codex/tests/smoke.sh",
          "codex/tests/test-aisoft-entry.sh",
          "codex/tests/test-mark-completed-issues.sh",
          "codex/tests/test-usage-bundle.sh",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/test_acceptance_records.py",
          "codex/runtime/tests/test_independent_acceptance.py",
          "codex/runtime/tests/independent_acceptance_fixture.py",
          "docs/governance/review-evidence-index.md",
          "docs/changes/478-independent-acceptance/summary-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/spec-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/plan-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/verification-independent-acceptance-261224.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/478/issue-478-8d5233e4ee1b472d-12ab27ab98538d1c.md",
        "scratch": ".superpowers/sdd/issue-478-8d5233e4ee1b472d-12ab27ab98538d1c",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "grill-me, to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider+security",
          "confirm": "2"
        },
        "source_evidence": {
          "codex/vendor/mattpocock/v1.2.2/manifest.json": {
            "sha256": "a7e1ccccdc1ccc3d0c9af8ec0e7788cf3ac7bc0c308aaaa011ccc493c5d216da",
            "tag": "v1.2.2",
            "commit": "8b36d4fb2635b3c21998dcd8144439c9e5ba7302"
          },
          "codex/vendor/mattpocock/v1.3.1/manifest.json": {
            "sha256": "7cbdaa40307eed3258eddc1019db7f0927864b70d48cd382e202be1e7214e3dd",
            "tag": "v1.3.1",
            "commit": "24fe0ef7737efae15c87225755e9f6f5965e4888"
          },
          "codex/vendor/superpowers/v7.0.0/manifest.json": {
            "sha256": "ad9a021021ce607b35d6aa4e54bf3fb6ef572b148e08966bdf7200293629f692",
            "tag": "v7.0.0",
            "commit": "bb92a77741419a4ab5f06e711a283343f1ada0c3"
          }
        },
        "model_configuration": "not observed by helper; caller records actual model/effort in verification"
      },
      "base": "ec7a646e965c20a64eae7c7b158d5f9e90cf6cdd",
      "head": "84c7b6cb15570c23011c436ef05b593184b26f5a",
      "semantic_hash": "12ab27ab98538d1ca023d46f606ce35be9f2da5ad881c8ddcaba629d82443709",
      "validation_sha256": "bbd918f3e1b66f9b858d0dff523d0fbc3619e21d73d8fff2c3cd950f70c32490",
      "ac": {
        "AC-10": "PASS",
        "AC-11": "PASS",
        "AC-12": "PASS",
        "AC-6": "PASS",
        "AC-7": "PASS",
        "AC-8": "PASS",
        "AC-9": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "在 84c7b6cb 上退出 0。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_independent_acceptance tests.test_acceptance_records tests.test_main_integration tests.test_review_candidate",
          "result": "PASS",
          "evidence": "在 84c7b6cb 上原样执行，另用 env -u GIT_EDITOR 去掉会话自带的变量，461 项 OK，退出 0。"
        },
        {
          "command": "样例 S17 到 S32 逐项核对",
          "result": "PASS",
          "evidence": "见「T02 样例对照」「整票-1 的返修」和「整票-2 的返修」。"
        },
        {
          "command": "反向证明 M13 到 M22",
          "result": "PASS",
          "evidence": "见「T02 反向证明」。整票-1 时所在函数改过的 M17 到 M20 和 M22 在 f8a1c6c3 上重跑，其余沿用原来的结果，所在函数没有变。整票-2 去掉的八处见「整票-2 的返修」。"
        }
      ]
    },
    "T03": {
      "start": {
        "identity": {
          "issue": 478,
          "branch": "change/478-independent-acceptance",
          "owner": "73bab678-c179-490e-a2eb-d55f4c05a8d5",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-478-independent-acceptance",
          "provider": "claude",
          "plan_path": "docs/changes/478-independent-acceptance/plan-independent-acceptance-261224.md",
          "semantic_hash": "12ab27ab98538d1ca023d46f606ce35be9f2da5ad881c8ddcaba629d82443709"
        },
        "ticket": "T03",
        "ticket_base": "3d679e4f76ab1f27ab01a29a774665b18c0cb22c",
        "raw_plan_sha256": "9fe1739f208b56af0f38b7e16c963adca777ea1735a1329149c4302acb1c911f",
        "scope": [
          "02-CI与自动部署流水线.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "GLOSSARY.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/independent-acceptance.md",
          "skills/aisoft-platform/references/onboarding-runbook.md",
          "skills/issue-session-flow/SKILL.md",
          "usage/CONTRACT.md",
          "usage/bundle.json",
          "usage/samples/independent-acceptance/normal.json",
          "usage/samples/independent-acceptance/wrong-version.json",
          "usage/samples/independent-acceptance/missing.json",
          "usage/samples/independent-acceptance/compound-failure.json",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/runtime/aisoft_loop/acceptance_records.py",
          "codex/runtime/aisoft_loop/independent_acceptance.py",
          "codex/tools/aisoft",
          "codex/tools/mark-completed-issues.sh",
          "codex/tests/smoke.sh",
          "codex/tests/test-aisoft-entry.sh",
          "codex/tests/test-mark-completed-issues.sh",
          "codex/tests/test-usage-bundle.sh",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/test_acceptance_records.py",
          "codex/runtime/tests/test_independent_acceptance.py",
          "codex/runtime/tests/independent_acceptance_fixture.py",
          "docs/governance/review-evidence-index.md",
          "docs/changes/478-independent-acceptance/summary-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/spec-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/plan-independent-acceptance-261224.md",
          "docs/changes/478-independent-acceptance/verification-independent-acceptance-261224.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/478/issue-478-4503c4a72a2902ea-12ab27ab98538d1c.md",
        "scratch": ".superpowers/sdd/issue-478-4503c4a72a2902ea-12ab27ab98538d1c",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "grill-me, to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider+security",
          "confirm": "2"
        },
        "source_evidence": {
          "codex/vendor/mattpocock/v1.2.2/manifest.json": {
            "sha256": "a7e1ccccdc1ccc3d0c9af8ec0e7788cf3ac7bc0c308aaaa011ccc493c5d216da",
            "tag": "v1.2.2",
            "commit": "8b36d4fb2635b3c21998dcd8144439c9e5ba7302"
          },
          "codex/vendor/mattpocock/v1.3.1/manifest.json": {
            "sha256": "7cbdaa40307eed3258eddc1019db7f0927864b70d48cd382e202be1e7214e3dd",
            "tag": "v1.3.1",
            "commit": "24fe0ef7737efae15c87225755e9f6f5965e4888"
          },
          "codex/vendor/superpowers/v7.0.0/manifest.json": {
            "sha256": "ad9a021021ce607b35d6aa4e54bf3fb6ef572b148e08966bdf7200293629f692",
            "tag": "v7.0.0",
            "commit": "bb92a77741419a4ab5f06e711a283343f1ada0c3"
          }
        },
        "model_configuration": "not observed by helper; caller records actual model/effort in verification"
      },
      "base": "3d679e4f76ab1f27ab01a29a774665b18c0cb22c",
      "head": "84c7b6cb15570c23011c436ef05b593184b26f5a",
      "semantic_hash": "12ab27ab98538d1ca023d46f606ce35be9f2da5ad881c8ddcaba629d82443709",
      "validation_sha256": "278265ab7f12c79f878ffd2c27e0b3ae7e811eb32d6cc70455a4b6ccfa72568b",
      "ac": {
        "AC-13": "PASS",
        "AC-14": "PASS",
        "AC-15": "PASS",
        "AC-16": "PASS",
        "AC-17": "PASS",
        "AC-18": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "在 84c7b6cb 上退出 0，origin/main 到 HEAD 的整段差异也查过。"
        },
        {
          "command": "bash -n codex/tools/aisoft",
          "result": "PASS",
          "evidence": "退出 0。"
        },
        {
          "command": "bash -n codex/tools/mark-completed-issues.sh",
          "result": "PASS",
          "evidence": "退出 0。"
        },
        {
          "command": "shellcheck codex/tools/aisoft codex/tools/mark-completed-issues.sh",
          "result": "PASS",
          "evidence": "退出 0。"
        },
        {
          "command": "bash codex/tests/test-aisoft-entry.sh",
          "result": "PASS",
          "evidence": "退出 0，test-aisoft-entry: PASS，项目入口在拒读平台检出的沙箱里运行。"
        },
        {
          "command": "bash codex/tests/test-mark-completed-issues.sh",
          "result": "PASS",
          "evidence": "退出 0，mark-completed tests passed。"
        },
        {
          "command": "bash codex/tests/test-usage-bundle.sh",
          "result": "PASS",
          "evidence": "退出 0，test-usage-bundle: PASS。"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "退出 0，changes=222 pass=2 gap=0。"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref \"${AISOFT_USAGE_BASELINE_REF:-origin/main}\"",
          "result": "PASS",
          "evidence": "没有设 AISOFT_USAGE_BASELINE_REF，基线是整合后的 origin/main 89565f1791b8bc2555d5f55c3a4e98a2ad6f0119，VERIFIED 1.33.0。"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "同一基线下退出 0，用时 3578 秒，其中大半电脑在睡眠，单测 1450 项全过。运行时 GIT_EDITOR 已去掉。"
        }
      ]
    }
  }
}
```

## 立项前的可行性试验

2026-12-24 在隔离副本里用一次性脚本完成，不算任何 AC 的结论。

| 试了什么 | 看到什么 |
|---|---|
| 在裸 Git 仓库里追加记录，再重复写入同一标识 | 新增一次，重复返回原编号 |
| 六个请求同时占用最后一轮，没有设同步点 | 一个成功，五个被拒 |
| 记录加封、本人签名、最新位置和规范字节 | 见下方输出，每种改动都被发现 |
| 用 P-256 和 Ed25519 密钥签名，再核对 | 正确内容通过。Ed25519 另试了改内容和换命名空间，都不通过 |
| CI 主机上的 `ssh-keygen` 和 Git | 都有，版本 OpenSSH 10.2p1、Git 2.53.0 |
| 现行工具读到带声明的 Summary | 路由、回填、证据检查和文档解析退出 2。判级和终态退出 0，但跳过不写。文档检查报 1 个 GAP。推送的范围读取照常 |
| 对主干最近 12 个合并重算合并结果树 | 12 次都和实际合并后的树相同。10 个的最后一笔提交只改 `pr_url` 和 `status`，2 个在回填后还有记录提交 |
| 计划里的单元测试和命令在改动前运行 | 全部通过。`smoke.sh` 没有在这一步运行 |
| 主干和本票各自发了新使用包版本，再运行 T03 的发布核对 | 用本票起点作基线通过，用新主干作基线被拦下 |

加封试验的完整输出。脚本 `proto2.py` 只放在本机临时目录，SHA-256 是 `6ffa5b8282d480116da9f1781e61be9d395f3a6a7d7ebe11ff2c578c1441829a`，用的是一次性密钥：

```text
intact                                    ok
changed one record, digests untouched      SIGNATURE_INVALID seal at 3
changed developer record, relinked         SIGNATURE_INVALID seal at 2
changed and resealed with another key      SIGNATURE_INVALID seal at 1
middle record removed, relinked            SIGNATURE_INVALID seal at 2
last record (the revocation) missing       TAIL_UNCONFIRMED
old copy with its own old head vs new head TAIL_UNCONFIRMED
approval signed by someone else            SIGNATURE_INVALID owner at 1
canonical check duplicate key refused: duplicate key
canonical check float refused: type
canonical check escaped non-ascii refused: not canonical
canonical check unsorted refused: not canonical
canonical check no newline refused: not canonical
canonical check decomposed refused: string
vector b'{"a":"\xe6\x94\xb6\xe8\xb4\xa7 \\"20\\"\\\\\\n\\t\\u0001","n":[1,true,-5],"z":null}\n' c1430dbf412a402edff8af667d944dedf2b70087445f0b240ea00e6982d7780e
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check`（G0 两笔提交各一次） | PASS | 退出 0 |
| `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance tests.test_project_leak`（G0 两笔提交各一次） | PASS | 各 49 项 |
| `bash codex/tests/smoke.sh`（G0 第一笔） | FAIL | 退出 1，停在使用包核对：5 个成员和 1.31.0 不一致，要等 T03 发布新版本。它后面的检查没有跑到。第二笔没有重跑 |
| T01 的两条必测命令，在 `7aa42401` 上 | PASS | `git diff --check` 退出 0。单元测试 180 项 OK，用时 454 秒 |
| 用系统自带的 `/usr/bin/python3`（3.9.6）跑 `tests.test_acceptance_records` | PASS | 104 项 OK，测试向量在内。每项都跑了，分成 4 组并行 |
| 相邻模块 `test_import_hygiene`、`test_project_leak`、`test_session_contract`、`test_main_integration`、`test_documents`、`test_change_audit` | PASS | 122 项 OK，在 `681df5ac` 上。之后只改过一条测试 |
| 代码-1 返修后，T01 的两条必测命令，在 `470502a9` 上 | PASS | `git diff --check` 退出 0。单元测试 204 项 OK |
| 代码-1 返修后，`/usr/bin/python3`（3.9.6）跑 `tests.test_acceptance_records`，在 `470502a9` 上 | PASS | 128 项 OK |
| 代码-1 返修后，同样六个相邻模块，在 `470502a9` 上 | PASS | 122 项 OK |
| 代码-2 返修后，T01 的两条必测命令，在 `bb821559` 上 | PASS | `git diff --check` 退出 0。单元测试 212 项 OK，用时 323 秒 |
| 代码-2 返修后，`/usr/bin/python3`（3.9.6）跑 `tests.test_acceptance_records`，在 `bb821559` 上 | PASS | 136 项 OK |
| 代码-2 返修后，同样六个相邻模块，在 `bb821559` 上 | PASS | 122 项 OK |
| 代码-3 返修后，T01 的两条必测命令，在 `7f60e5a3` 上 | PASS | `git diff --check` 退出 0。单元测试 213 项 OK，用时 327 秒 |
| 代码-3 返修后，`/usr/bin/python3`（3.9.6）跑 `tests.test_acceptance_records`，在 `7f60e5a3` 上 | PASS | 137 项 OK。六个相邻模块没有重跑，它们用不到改动的代码 |
| `bash codex/tests/smoke.sh`（T01） | NOT RUN | 使用包要等 T03 发布，按 Plan 这张票不跑 |
| T02 的两条必测命令，在 `677177e4` 上 | PASS | `git diff --check` 退出 0，`change_base` 到 HEAD 的整段差异也查过。单元测试 362 项 OK，用时 594 秒 |
| T02，`/usr/bin/python3`（3.9.6）跑 `tests.test_independent_acceptance` 和 `tests.test_acceptance_records`，在 `677177e4` 上 | PASS | 308 项 OK |
| T02，相邻模块 `test_import_hygiene`、`test_project_leak`、`test_session_contract`、`test_documents`、`test_change_audit`、`test_contract`、`test_ticket_execution`，在 `677177e4` 上 | PASS | 163 项 OK |
| `bash codex/tests/smoke.sh`（T02） | NOT RUN | 同 T01 |
| T03 的九条静态、入口、终态、使用包和文档命令，在 `b6cfd1e3` 上 | PASS | 逐条见执行记录 |
| `bash codex/tests/smoke.sh`（T03），在 `b6cfd1e3` 上 | PASS | 退出 0，618 秒，单测 1392 项 |
| `bash codex/tests/smoke.sh`（改动前，`bea0489f` 的克隆上） | PASS | 退出 0，567 秒 |
| T01、T02 模块整体复跑（T03 改动过程中） | PASS | 两个模块加相邻模块共 431 项 |
| 整票-1 返修后，T01 的两条必测命令，在 `f37c9702` 上 | PASS | `git diff --check` 退出 0。单元测试 222 项 OK，用时 279 秒 |
| 整票-1 返修后，T02 的两条必测命令，在 `f37c9702` 上 | PASS | 单元测试 451 项 OK，用时 757 秒 |
| 整票-1 返修后，T03 的九条静态、入口、终态、使用包和文档命令，在 `f37c9702` 上 | PASS | 逐条见执行记录 |
| 整票-1 返修后，`bash codex/tests/smoke.sh`，在 `f37c9702` 上 | PASS | 退出 0，631 秒，单测 1426 项，逐个标识比对相同 |
| 整票-1 返修后，`/usr/bin/python3`（3.9.6）跑 `tests.test_acceptance_records` 和 `tests.test_independent_acceptance`，在 `f37c9702` 上 | PASS | 397 项 OK |
| 整票-2 返修后，T01 的两条必测命令，在 `75c1d551` 上 | PASS | `git diff --check` 退出 0。单元测试 226 项 OK，用时 285 秒 |
| 整票-2 返修后，T02 的两条必测命令，在 `75c1d551` 上 | PASS | 单元测试 461 项 OK，用时 777 秒 |
| 整票-2 返修后，T03 的九条静态、入口、终态、使用包和文档命令，在 `75c1d551` 上 | PASS | 逐条见执行记录 |
| 整票-2 返修后，`bash codex/tests/smoke.sh`，在 `75c1d551` 上 | PASS | 退出 0，634 秒，单测 1436 项，逐个标识比对相同 |
| 整票-2 返修后，`/usr/bin/python3`（3.9.6）跑 `tests.test_acceptance_records` 和 `tests.test_independent_acceptance`，在 `75c1d551` 上 | PASS | 407 项 OK |
| 整合主干后，T01 的两条必测命令，在 `84c7b6cb` 上 | PASS | `git diff --check` 退出 0。单元测试 226 项 OK，用时 289 秒 |
| 整合主干后，T02 的两条必测命令，在 `84c7b6cb` 上 | PASS | 单元测试 461 项 OK，用时 1046 秒 |
| 整合主干后，T03 的九条静态、入口、终态、使用包和文档命令，在 `84c7b6cb` 上 | PASS | 逐条见「整合主干」 |
| 整合主干后，单独的全量单测，在 `84c7b6cb` 上 | PASS | 1450 项，发现的都跑了，全过。两个慢模块按测试类分开跑，其余一个进程 |
| 整合主干后，`bash codex/tests/smoke.sh`，在 `84c7b6cb` 上 | PASS | 退出 0，单测 1450 项，逐个标识比对相同。3578 秒里大半在睡眠，见「整合主干」 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | S01、S08、S15。PR 编号由第一条验收运行所用的候选定下，之后换编号报 `PR_MISMATCH`。候选本身的核实在 T02 |
| AC-2 | PASS | S02、S03、S04、S09、S12 |
| AC-3 | PASS | S05 到 S08、S14、S16。只证明内部判断，没有证明真实账户隔离 |
| AC-4 | PASS | S09 到 S12、S15。写入前和读取时都重查。交验前和看结果时的重查在 T02 接上，公开命令在 T03 |
| AC-5 | PASS | S13，在两个空目录里各起一个新进程读回，内容相同 |
| AC-6 | PASS | S17、S19。完整记录经真实追加程序逐条入库，两种核对都没有原因码。重复登记候选返回原编号，重复回填不产生改动。推送、PR 和 CI 是样例 |
| AC-7 | PASS | S18、S20 到 S23。首推版本被换、只有首推版本过了 CI、夹带改动、PR 变化和主干前进，各得到约定的原因码 |
| AC-8 | PASS | S24、S25。来源提交、源码树、三个构建输入和实例的五项逐项只改一处，都指出是哪一项。真实构建和真实实例不在本票 |
| AC-9 | PASS | S26、S27 |
| AC-10 | PASS | S28、S29。七条业务事实各一正一反，有四条出处是 Spec 正文 |
| AC-11 | PASS | S30。七种情况各记原因，都是 `CASE_INCONCLUSIVE` |
| AC-12 | PASS | S31、S32。换版以后旧运行和旧决定失效，新版本全部重跑后能再次通过 |
| AC-13 | PASS | S33、S34。四类样例的三个命令经平台入口和隔离导出的项目入口，输出逐字节相同、退出码相同。现场读取层用模拟的站点 broker 和项目访问入口测。两端技能目录里是同一份约定 |
| AC-14 | PASS | S35、S36、S39。规则文字在 G0，已由 Codex 审过 |
| AC-15 | PASS | S19（事实分别记录）、S38（短行输出里四种情形各自的事实，没有重推、重建或补签的建议） |
| AC-16 | PASS | S15、S36、S37。旧包读到声明和旧开始回执两行另在 change_base 的导出上实测，见「T03 兼容组合」 |
| AC-17 | PASS | 整合后主干的 41 个旧发布记录按原文切出逐字节相同，本票是 1.33.0，全量单测、smoke、版本核对通过，没启用的输出对照见下。漂移检查属于安装后，不在本票 |
| AC-18 | PASS | S40。两个没有上下文的新会话只读约定和四类样例，四类在两个时点能不能往下走、业务结论和主要原因都说对。约定和样例在那之后改过，改了哪些见「S40 之后改过什么」 |

## T01 实施证据

- 实现方会话 `9e936949-ba46-401f-ba3b-7cbb8a6ccc3a`，从会话原始记录读回的型号和强度与 Plan 的 T01 一致。
- 按路由执行 `executing-plans`、`test-driven-development` 和 `verification-before-completion`。合同要求单票写者自己不派审，所以没有做技能里的收尾审查，由总控另派 Codex。
- 类型表在 `codex/runtime/aisoft_loop/acceptance_records.py` 的 `TYPES`、`KINDS`、`RECORD`、`HEAD` 和 `SITE`。标 `any` 的键留给 T02 写内部结构，核对程序不用改。
- 先写测试再写实现。声明部分先看到 17 处失败，记录模块先因为模块不存在而失败，每条规则另由下面的反向证明确认测试真的在拦。
- 实现中间改过三次，都先有失败的测试：带口令的密钥会让签名工具等终端输入；写完记录却没能更新最新位置时，报错没有说明记录已经写入；自动安全检查指出读项目仓库时会受替换引用、调用方环境和仓库配置影响。

### T01 样例对照

测试都在 `codex/runtime/tests/test_acceptance_records.py`，类名以样例编号开头。

| 样例 | 结论 | 看到什么 |
|---|---|---|
| S01 | PASS | 14 种记录各写一条，信封和内容的每个字段都读回，PR 编号由第一条验收运行所用的候选定下。定下以后，验收运行、预览、轮次和处置引用别的 PR 的候选都是 `PR_MISMATCH`，更早登记的也一样。候选不能借用别的 PR 的轮次。后来冒出的同标识候选改不了已定的编号 |
| S02 | PASS | 候选文件和文档里写五轮，上限仍是 3，第四轮 `LIMIT_REACHED`。候选里多写 `max_rounds` 拒绝入库 |
| S03 | PASS | 内容相同返回原编号，重新签名也一样。内容不同拒绝。两张 Issue 各记各的。`true` 和 `1` 这样 Python 认为相等的值，也算不同内容 |
| S04 | PASS | 六个请求一起争同一个引用的锁，最先拿到锁的停在最后一次判断和提交之前，等其余五个都到了再继续：只有一个成功，其余 `LIMIT_REACHED`。同一位置许可到期，六个都是 `EXPIRED`，记录库没有新增，另在加封时和抢锁前各试一次。锁住以后别人写不进来，所以撤销在加封时和抢锁前插入，六个都是 `REVOKED`。单个请求另在加封之前、写好提交之后、重读合同时、锁住引用之后四处，各试许可到期和合同改动，都拦住。代码-2 之前，许可到期只试到最后一次判断之前，没有覆盖判断和换引用之间的空档 |
| S05 | PASS | 四种改法都是 `SIGNATURE_INVALID`，并指出是哪一条。另加一种，用签名的命名空间冒充加封 |
| S06 | PASS | 只断编号、只断摘要、合并提交都是 `RECORD_BROKEN`，指出位置。另加空提交和非规范字节。同一个文件名出现两次的清单也是 `RECORD_BROKEN` |
| S07 | PASS | 五种都是 `TAIL_UNCONFIRMED`，四个动作都停。中断的由下一次追加补上，指向另一条链的不动。读取的一方不修 |
| S08 | PASS | 没有批准是 `NO_APPROVAL`，其余五种 `SIGNATURE_INVALID`，正常签名通过 |
| S09 | PASS | 整份撤销后 `REVOKED`，结果仍可读，旧批准再送一次仍是 `REVOKED`。只撤一个动作时别的照常。新批准恢复动作，已用的轮数不清零 |
| S10 | PASS | 七种依次是约定的原因码。候选自己写的主干藏不住越界文件 |
| S11 | PASS | 接受、暂缓、终止之后 `WRITES_FROZEN`。退回之后能打开一轮，接受之后能关闭已打开的一轮 |
| S12 | PASS | 没引用轮次和夹带改动是 `ROUND_REQUIRED`，其余放行，重试不再占轮。合进来的不是主干也拦下 |
| S13 | PASS | 两个空目录读回相同，结果未明提示先读回，矛盾的两条写出编号，缺记录库时写出路径，换密钥后旧记录仍能核对。动作登记只由同一写入方、对得上类型的结果了结。牵涉授权依据的矛盾停对应动作并写明是哪几条。普通工作树、多出来的配置、借用别处对象和符号引用都不当记录库 |
| S14 | PASS | 四条全满足是正式，逐条去掉是诊断并写明缺哪条。没有加封的记录搬进来是 `SIGNATURE_INVALID`。用了测试登记的读取降为诊断。追加时比较两份配置实际指向的位置，和正式记录库相同、互相包含、换个名字指到同一处，或测试库里有链接，都拒绝。正式配置在却读不到也拒绝 |
| S15 | PASS | 各种情形和格式错误的结果都符合 Plan。信封、批准和仓库合同的项目或分支不同，任何写入方的记录都是 `CONTRACT_CHANGED`。真实入口读不出合同时也是，负责人的撤销仍能写入。调用方的环境变量换不掉项目登记，逐个变量试过。批准只看当前提交，例外只看自己写的提交 |
| S16 | PASS | 四条测试向量的字节数和摘要与约定相同，约定列出的写法和另加的几种都拒绝。更正夹带计数或结论、开发侧写别人的类型都拒绝入库。四种决定缺任何一项都拒绝，处置缺原候选提交也拒绝 |

读取别的账户的记录库，用 Git 自带的测试变量模拟「所有者不同」：不放行时 Git 拒绝，放行后读得到。同一条命令换成另一个仓库，照样被拒。真实账户由 #479 验证。

### T01 反向证明

代码-2 返修后重跑了受影响的四条，不沿用前两版的结果。M5 和 M11 在 `086cafe7449dff7d7825e525c1ca1a75127a25d3` 上跑。之后只改过 S04 六个请求的测试，让最先拿到锁的真正停在锁内等齐其余五个，运行代码没有变，所以 M6 和 M7 又在 `bb821559c7fc95491ee792ad32251b273ee9f204` 上跑了一次。两个版本都在 `git archive` 副本里每次只去掉一条规则，跑 `tests.test_acceptance_records` 和 `tests.test_contract` 共 182 项。没改的副本全过。

| 编号 | 去掉的规则 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| M5 | 同一标识的去重 | S03 | `test_same_content_returns_the_original_number` | `Tuples differ: (3, True) != (1, False)` |
| M6 | 写入前重查授权 | S04 | `test_a_contract_that_changes`、`test_a_permission_that_expires`、`test_a_permission_that_expires_in_between_stops_all_six` | `False is not true : the lock was not held until all six were there`<br>`Tuples differ: (['EXPIRED,LIMIT_REACHED', 'EXPIRED,LIMIT_REACHED',[83 chars]], 1) != (['EXPIRED', 'EXPIRED', 'EXPIRED', 'EXPIRED',`<br>`Tuples differ: (['LIMIT_REACHED', 'LIMIT_REACHED', 'LIMIT_R[50 chars]], 1) != (['EXPIRED', 'EXPIRED', 'EXPIRED', 'EXPIRED'[22 char`<br>`accepted, expected ['EXPIRED']` |
| M7 | 比较引用的旧值 | S04 | `test_a_refusal_under_the_lock_leaves_no_trace`、`test_a_revocation_inserted_in_between_stops_all_six`、`test_only_one_request_gets_the_last_round` | `True is not false : the old value is another one`<br>`Tuples differ: (["RecordsUnavailable('第 4 条已经写入，最新位置没有更新，下[251 chars]], 1) != (['LIMIT_REACHED', 'LIMIT_REACHED', 'LIMIT_[51 chars`<br>`Tuples differ: (["RecordsUnavailable('第 4 条已经写入，最新位置没有更新，下[299 chars]], 1) != (['REVOKED', 'REVOKED', 'REVOKED', 'REVOKED[23 chars` |
| M11 | 新候选要引用轮次 | S12 | `test_a_new_candidate_without_a_round` | `accepted, expected ['ROUND_REQUIRED']` |

每次变红的用例都只属于写明的样例。M7 去掉后，抢占和插入撤销都失守，两者都靠比较旧值。原因码覆盖表会重跑一遍样例，样例失守时它也跟着变红，这次有 0 条。

M10 和 M12 在 `470502a9` 上跑过，去掉的规则在 `authorize` 和 `applicability` 里，这次没有改动。当时共 174 项，没改的副本全过。M10 去掉后原因码覆盖表也跟着变红：

| 编号 | 去掉的规则 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| M10 | 接受之后冻结写入 | S11 | `test_accept_defer_and_terminate_freeze_writing` | `Lists differ: [] != ['WRITES_FROZEN']`<br>`Tuples differ: (1, [], [(<unittest.case._SubTest testMethod=runTe[1670 chars]n')]) != (1, [], [])` |
| M12 | 声明、批准和启用登记的互相核对 | S15 | `test_a_removed_declaration_stops` | `Tuples differ: ('not-declared', []) != ('stopped', ['CONTRACT_CHANGED'])` |

M1 到 M4、M8 和 M9 没有重跑。它们去掉的规则在 `_verify_entry`、`read_chain`、`SIGNED_FIELDS` 和 `judge_level` 里，连同用到的 `_tail`、`advance_head` 和签名核对，和返修前逐字节相同。原来的结果：

在 `7aa42401be72a84df05c7fc991f47ec01737d7e4` 的 `git archive` 副本里每次只去掉一条规则，跑 `tests.test_acceptance_records` 和 `tests.test_contract` 共 150 项。没改的副本 150 项全过。下面每次变红的用例都只属于写明的样例，其余全部通过。

| 编号 | 去掉的规则 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| M1 | 编号连续 | S06 | `test_a_gap_in_the_numbers_alone` | `Lists differ: [] != [('RECORD_BROKEN', 3)]` |
| M2 | 上一条摘要的核对 | S06 | `test_a_wrong_previous_digest_alone` | `Lists differ: [] != [('RECORD_BROKEN', 3)]` |
| M3 | 加封核对 | S05 | `test_a_changed_last_record`、`test_a_changed_middle_record`、`test_a_changed_middle_record_with_every_digest_recomputed`、`test_a_record_sealed_with_another_key`、`test_a_signature_in_place_of_the_seal` | `Lists differ: [('RECORD_BROKEN', 3)] != [('SIGNATURE_INVALID', 2)]`<br>`Lists differ: [] != [('SIGNATURE_INVALID', 2)]`<br>`Lists differ: [] != [('SIGNATURE_INVALID', 3)]`<br>`Lists differ: [] != [('SIGNATURE_INVALID', 4)]` |
| M4 | 最新位置核对 | S07 | `test_a_position_on_another_chain_is_never_overwritten`、`test_a_position_that_cannot_be_saved_is_reported_as_written`、`test_an_append_interrupted_at_the_first_record_is_completed`、`test_an_interrupted_append_is_completed_by_the_next_one`、`test_an_old_copy_replaces_the_store`、`test_the_last_revocation_is_cut_off`、`test_the_latest_position_cannot_be_read`、`test_the_whole_chain_is_gone` | `Lists differ: [] != ['TAIL_UNCONFIRMED']` |
| M8 | 签名内容里的 Issue 号 | S08 | `test_a_signature_moved_from_another_issue` | `accepted, expected ['SIGNATURE_INVALID']` |
| M9-1 | 来源取自站点配置 | S14 | `test_without_the_site_source` | `Tuples differ: ('formal', ()) != ('diagnostic', ('site-source',))` |
| M9-2 | 账户分开 | S14 | `test_without_account_separation` | `Tuples differ: ('formal', ()) != ('diagnostic', ('account-separation',))` |
| M9-3 | 加封和最新位置 | S14 | `test_without_a_sealed_chain` | `Tuples differ: ('formal', ()) != ('diagnostic', ('sealed-chain',))` |
| M9-4 | 启用登记和版本 | S14 | `test_without_registration_and_version` | `Tuples differ: ('formal', ()) != ('diagnostic', ('enabled-version',))` |

M3 和 M4 变红的用例多，因为同一个样例有几种改法，每种一个用例。另外试了六条 Plan 没列的规则：负责人签名、文件范围、时钟、合入的必须是主干、PR 编号、写入渠道。去掉后也只有对应的用例失守。

另外给两轮审查的每处修复各去掉一次，确认新测试真的在拦。和 S04 有关的 N3、P2 在 `bb821559` 上，Q1、Q2 在 `7f60e5a3` 上，没改的副本 183 项全过，其余在 `086cafe7` 上。P9 去掉的那段代码已由 Q1 的核对取代：

| 编号 | 去掉的修复 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| N3 | 代码-1 B3 重读合同 | S04 | `test_a_contract_that_changes`、`test_a_permission_that_expires` | `accepted, expected ['CONTRACT_CHANGED']`<br>`accepted, expected ['EXPIRED']` |
| N7 | 代码-1 B7 更新时不解引用 | S13 | `test_a_symbolic_reference_is_neither_read_nor_followed` | `'5e88b70d9f24774ea7f6af16e163621885b945fc' != '3be27167e7556bb08bd88f5727190f7db716c7a7'` |
| N9 | 按记录说到的提交核对合同 | S10、S15 | `test_an_approval_is_held_against_the_current_commit_and_an_exception_against_its_own`、`test_each_record_is_judged_by_the_commit_it_speaks_about` | `InputError: exception exception-1 已经记录为第 4 条，内容不同`<br>`Refused: CONTRACT_CHANGED: 和批准时不同: spec_sha256`<br>`accepted, expected ['CONTRACT_CHANGED']` |
| N10 | 站点登记决定项目标识 | S15 | `test_a_file_in_the_worktree_cannot_rename_a_registered_project` | `'sample' != 'sample-project'`<br>`ContractError: the repository is not registered as exactly one project` |
| P1 | 代码-2 B1 不继承环境 | S15 | `test_the_environment_cannot_choose_the_registration` | `'chosen-by-caller' != 'sample-project'`<br>`ContractError: the repository is not registered as exactly one project` |
| P8 | 代码-2 B1 测试登记降为诊断 | S15 | `test_the_entries_mark_a_named_registration` | `'site-source' not found in ['account-separation', 'enabled-version']` |
| P9 | 代码-2 B1 测试登记不能写正式记录库 | S15 | `test_the_entries_mark_a_named_registration` | `0 != 2` |
| Q1 | 代码-3 追加前核对测试库和正式库分开 | S15 | `test_a_named_registration_never_writes_into_the_installed_store`、`test_the_entries_mark_a_named_registration` | `0 != 2`<br>`1 != 2` |
| Q2 | 代码-3 测试库里不能有链接 | S15 | `test_a_named_registration_never_writes_into_the_installed_store` | `0 != 2` |
| P2 | 代码-2 B3 拿到锁以后再取时间 | S04 | `test_a_permission_that_expires`、`test_a_permission_that_expires_in_between_stops_all_six` | `False is not true : the lock was not held until all six were there`<br>`Tuples differ: (['EXPIRED,LIMIT_REACHED', 'EXPIRED,LIMIT_REACHED',[83 chars]], 1) != (['EXPIRED', 'EXPIRED', 'EXPIRED', 'EXPIRED',`<br>`accepted, expected ['EXPIRED']` |
| P3 | 代码-2 B5 轮次和候选同一个 PR | S01 | `test_a_candidate_cannot_borrow_the_round_of_another_pull_request` | `accepted, expected ['PR_MISMATCH']` |
| P4 | 代码-2 B5 只看当时的候选 | S01 | `test_a_later_double_cannot_change_the_fixed_pull_request` | `None != 41` |
| P5 | 代码-2 B8 批准看当前提交 | S15 | `test_an_approval_is_held_against_the_current_commit_and_an_exception_against_its_own` | `accepted, expected ['CONTRACT_CHANGED']` |
| P6 | 代码-2 B8 例外看自己的提交 | S15 | `test_an_approval_is_held_against_the_current_commit_and_an_exception_against_its_own` | `InputError: exception exception-1 已经记录为第 4 条，内容不同`<br>`accepted, expected ['CONTRACT_CHANGED']` |
| P7 | 代码-2 不回显自定义键名 | S16 | `test_messages_stay_short_and_do_not_repeat_the_input` | `'unter2' unexpectedly found in 'approval.limits.verify.hunter2_budget 不是合法的 count'` |

P1 只放回继承的环境，两个登记变量仍由后面写明的值盖住，所以没有出现在里面。它们两个的反例在改代码之前已经看到失败。

代码-1 的另外六处在 `470502a9` 上跑过，去掉的规则所在的函数这次没有改动：

| 编号 | 去掉的修复 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| N1 | B1 项目和分支核对 | S13、S15 | `test_every_record_belongs_to_the_registered_project_and_the_whole_branch`、`test_the_entries_report_a_contract_they_cannot_read` | `Tuples differ: (0, '{"added": true, "seq": 2, "sha256": "[65 chars]}\n') != (1, '')`<br>`accepted, expected ['CONTRACT_CHANGED']` |
| N2 | B2 动作和结果对应 | S13 | `test_only_the_matching_result_of_the_same_writer_ends_an_action` | `"动作" does not match "run run-x 已经记录为第 8 条，内容不同"`<br>`InputError not raised` |
| N4 | B4 比较规范字节 | S03 | `test_values_python_calls_equal_are_still_different` | `InputError not raised` |
| N5 | B5 引用的候选核对 PR | S01 | `test_nothing_may_use_a_candidate_with_another_pull_request` | `accepted, expected ['PR_MISMATCH']` |
| N6 | B7 配置白名单 | S13 | `test_only_a_plain_bare_repository_is_a_store` | `RecordsUnavailable not raised` |
| N8 | 矛盾停对应动作 | S13 | `test_a_contradicting_pull_request_stops_the_work`、`test_a_contradiction_about_the_authorization_stops_its_actions` | `Lists differ: [] != ['PR_MISMATCH']`<br>`{'dev[17 chars]k': [], 'verify': [], 'preview': []} != {'dev[17 chars]k': ['CONTRACT_CHANGED'], 'verify': ['CONTRACT[39 chars]ED']}`<br>`{'develop': [], 'rework': [], 'verify': [], 'preview': []} != {'develop': [], 'rework': ['LIMIT_UNKNOWN'], 'verify': [], 'preview': []}` |

### 审查安排的变化

负责人 2026-12-24 22:52 决定：「同意，审查从现在就这样做。」同意的内容是：一张票只审两次，动手前审合同，交 PR 前审整张票，中间的小票不再单独审。
例外只有一种：小票管权限、签名、推送或删数据，后面的小票又建在它上面，就在那张小票后先审。

- T01 正是这个例外，照旧单独审完。返修后由同一个 Codex 会话只看修复，复审一次。
- T02、T03 不再单独审。做完以后审整张票：一个会话审 `change_base` 到最终 HEAD，合同、规范和安全一起看，最多两轮，第二轮只看修复。两轮后还有阻断，交负责人。
- 整合主干以后的核对照旧。
- 交 PR 前，由总控另外安排在 Claude 和 Codex 里各实际跑一遍。
- Plan 不改，因为开始回执和它的摘要绑定。Plan 里逐票审查的写法和本节不同的地方，按负责人这个决定执行。

### T01 里定下的做法

合同和约定没有写明、实施时必须选一种的地方，请审查方一并核对：

| 做法 | 理由 |
|---|---|
| 制品和校准算在 `verify` 许可里 | 授权表没有单列它们，它们都由保管账户在验收前产生 |
| 返修后的候选同时要 `develop` 和 `rework` | 登记候选要 `develop`。只撤 `rework` 时，已打开的轮次里也不能再写 |
| 「核实过的有效候选」取第一条验收运行所用的那份，按那条运行之前的记录认 | 候选由开发侧写，只算声明。保管账户按它跑过验收才算数。后来再出现同标识的候选，也改不了已定的编号。之后不管哪种记录，都不能再引用别的 PR 的候选。更正只附说明，不受这条限制 |
| 第一条记录之前先存一个编号为 0 的最新位置 | 这样第一次写入中断能补，而记录还在、位置却没了时不会被当成中断自动补上 |
| 互相矛盾的记录，牵涉授权依据的停对应动作 | 总控定。批准两份内容不同，四个动作都是 `NO_APPROVAL`。轮次不清是 `LIMIT_UNKNOWN`。候选两份内容不同，返修、验收和预览是 `CONTRACT_CHANGED`，仍可登记新候选。PR 编号不同是 `PR_MISMATCH`。其余只指出来 |
| 时钟不可信时，负责人的记录也不入库 | 入库时间由本机时钟写，也决定用哪把公钥核对 |
| 读不出当前合同时按 `CONTRACT_CHANGED` 停 | 比不了就不能算相同。四个动作和批准、判据、例外都停。代码-1 之前真实入口会抛别的错误。代码-2 之前，已有候选时批准和例外会去看旧候选的合同，当前合同读不出也能通过。现在批准只看当前提交，例外只看自己写的 `final_commit` |
| 撤销、本人决定、处置、更正和关闭轮次，只核对登记的项目和批准，不核对仓库现在的合同 | 授权表写明它们照常。仓库内容由开发侧提交，不能让改分支名或删合同挡住负责人撤销 |
| 记录按自己说到的提交核对合同：批准看当前提交，候选和例外看自己写的最终提交，轮次看起点提交，制品看来源提交，判据看自己的提交，运行和预览看所引用的候选。校准没有写提交，看最新的候选 | 否则旧候选会借用新候选的合同。负责人改合同重新批准后，轮次也会一直打不开 |
| 站点登记对得上时，用站点的项目标识，不看工作树里的声明 | 声明是仓库里的文件，换了标识会被当成没启用 |
| 项目登记只从安装位置 `/usr/local/share/aisoft` 读，解析时不继承任何环境变量 | 调用方能用变量换掉登记、工具或 shell 启动文件。测试登记用 `--registry` 指定，读取时降为诊断。追加时，测试配置的 `records` 和 `heads` 必须和正式配置的分开，按真实路径、包含关系、设备和 inode 比较，测试库里也不能有链接。主机上没有正式配置时可以照常测试，有却读不到就拒绝 |
| 动作只能由写得了它结果的一方登记 | 否则它永远了结不了 |
| 项目名收大写字母和点 | 自己声明来源的项目，登记的标识就是仓库名 |

## T02 实施证据

- 实现方会话 `3fd6e348-9dbc-4d8e-bf2e-79479828f93f`，由总控派出。从会话原始记录读回的型号和强度与 Plan 的 T02 一致。接管时 HEAD 是 `ec7a646e965c20a64eae7c7b158d5f9e90cf6cdd`，工作树干净。
- 按路由执行 `executing-plans`、`test-driven-development` 和 `verification-before-completion`。技能里的收尾审查没有做，理由同 T01。
- 先写定四类样例和预期，单独提交 `9847c9f2`，那时还没有核对模块，测试因为缺模块而失败。之后才写实现。
- 之后没有改过已写下的预期原因码。逐个比对过：最初的 153 个测试都还在，写明的原因码和四类样例的预期表相同，另加了 18 个。改过的是夹具的输入，都在实现提交里：Summary 补上路由卡，「另一个合法提交」补上漏掉的迁移文件，预览跟着运行一起换判据，矛盾校准那条的运行结论写成 `incomplete`。`defect` 用例多了一项 `expected`。
- T01 测试里原来用占位内容填的键，换成合格式的内容，137 项全过。原因码没有改。有一处换了载体：`true` 和 `1` 算不同内容的样例，原来放在候选的核验原件里，现在放在运行的结果里，指出的矛盾记录随之由第 2、3 条变成第 3、4 条。
- 上游回执的字段照 #483 已实现的 Broker 输出和 #464 合同草稿。#464 还没有实现，候选原件和进度记录的键名按它的 Spec 正文转写。

### 换进去的内部结构

| 键 | 结构 |
|---|---|
| 原件，多处共用 | `location`、`sha256`、`readers` 谁能看、`recovery` 怎样恢复 |
| `candidate.first_push_evidence` | `round`、`original` |
| `candidate.push_receipts` | `first` 和 `backfill`，各是一串尝试，旧的在前，最后一次说了算。每次是 `call` 和 `original` |
| `candidate.later_commits` | 每笔 `commit`、`reason`、`basis`、`receipt` |
| `artifact.inputs` | 每个 `path`、`sha256` |
| `calibration.assumptions` | 每条 `name`、`value` |
| `calibration.observed_defect` | `status` 是 `present`、`absent` 或没做完的五种原因，`observation` 是判据里那种观察的编号，`detail` |
| `calibration.assertions` | 按执行先后，每条 `id`、`expected`、`actual`、`classification`。不另存通过或失败，由两个值算出来 |
| `calibration.evidence` | 原件 |
| `run.instance` | `launch` 另存的启动记录，`process` 实际进程的读回，`database` 的名字和实际身份，`assumptions` |
| `run.results` | 每项 `scenario`、`case`、`status`、`actual`、`refusal`、`returned`、`assertions`、`original`，用到例外时写 `exception` |
| `preview.config`、`instance`、`data_target`、`reset_basis` | 配置的名字和摘要，同样的启动记录和读回，数据库的名字和实际身份，复位办法和原件 |

业务取值只收一个标量，或一层列表、对象，每个字符串最多 500 字。核对程序 `check` 没有改。

### T02 样例对照

测试在 `codex/runtime/tests/test_independent_acceptance.py`，类名以样例编号开头，共 171 项。交验前和看结果两种核对尽量都跑。

| 样例 | 结论 | 看到什么 |
|---|---|---|
| S17 | PASS | 两种核对各在自己的时点都没有原因码，退出 0。记录经真实签名、加封和追加入库，再送一次候选返回第 3 条。重复回填返回没有改动 |
| S18 | PASS | 缺失、已撤回、换成 X 都是 `H0_UNVERIFIED`，换成 X 时写出两个提交号。另加原件被改、旧轮次、换过写者、主干变过、别的 Issue 或仓库。首次没写入、重新固定第 2 轮再推成功的照常通过 |
| S19 | PASS | 前两种继续，后两种 `PUSH_UNPROVEN`。四种停下的情形各自显示传输、远端、记账和第一个错误，不建议重推、重建或补签。回执和调用登记对不上的 20 种写法都拦住 |
| S20 | PASS | 四种都是 `CI_MISSING`。另加人工证据和仓库要求冲突、批准比仓库多要求一项。先失败后成功的通过 |
| S21 | PASS | 前三种 `BACKFILL_INVALID`，没登记的提交是 `UNATTRIBUTED_COMMIT`。另加改了 Summary 别的行或正文、用别的断行符夹带字段、合进不是主干的提交。登记齐全的后续提交通过 |
| S22 | PASS | 四种 `PR_MISMATCH`，唯一性没有证明是 `PR_UNPROVEN`。真的换成另一个 PR 时地址也不同，会同时报 `BACKFILL_INVALID` |
| S23 | PASS | 五种依次是约定的原因码。已整合但本地没取回主干时只报 `BASE_MOVED` |
| S24 | PASS | 前五种 `ARTIFACT_MISMATCH`，后四种 `INSTANCE_MISMATCH`，都指出是哪一项。另加实例标识、漏登记的构建输入和没有制品记录 |
| S25 | PASS | 只有 CI 通过时，逐条列出缺的制品、校准、用例、预览和决定。应用自报版本或截图填不进实例读回，拒绝入库 |
| S26 | PASS | 依次是约定的结果。另加没有绑定 roles、换大小写、冻结以后换实现方、负责人核定却没写明例外。隔一个版本再删场景也能发现 |
| S27 | PASS | 九种依次是约定的原因码。例外过期和用错场景时，没被豁免的失败照样报 `CASE_FAILED`。三种有效例外依次是通过并写明例外、`CASE_FAILED`、`CASE_MISSING` |
| S28 | PASS | 七条正确样本都通过，错误样本各由指定断言抓到。正确操作失败和拒绝却带出明细都是 `CASE_FAILED` |
| S29 | PASS | 五种依次是约定的原因码。执行器、样本、环境和适用假设的变化只在看结果时报。另加校准或正常运行用了不是冻结的预期值 |
| S30 | PASS | 七种都是 `CASE_INCONCLUSIVE`，原因分开记。同时有失败和没有结论的，结论是 `fail`，其余逐条列出 |
| S31 | PASS | 第一种通过，中间四种 `PREVIEW_MISMATCH`，换版后 `RUN_STALE` 和 `DECISION_STALE` |
| S32 | PASS | 没有决定是 `DECISION_MISSING`，其余 `DECISION_STALE`。接受了失败的运行时另有 `CASE_FAILED`。只关预览不影响接受 |

四类样例走内部入口的结果，都是诊断，退出 1：

| 样例 | 交验前 | 看结果 | 结论 |
|---|---|---|---|
| 正常 `normal` | 无 | 无 | `pass` |
| 错版 `wrong-version` | 无 | `RUN_STALE`、`DECISION_STALE` | `incomplete`，另外写明旧运行自己的结论是 `pass`。整票-1 之前这一栏显示 `pass` |
| 缺件 `missing` | `PUSH_UNPROVEN`、`CI_MISSING`、`ARTIFACT_MISMATCH`、`CALIBRATION_MISSING` | 另加 `CASE_MISSING`、`PREVIEW_MISMATCH`、`DECISION_MISSING` | `incomplete` |
| 复合故障 `compound-failure` | `PUSH_UNPROVEN` | 另加 `CASE_FAILED`、`CASE_INCONCLUSIVE`、`PREVIEW_MISMATCH`、`DECISION_MISSING` | `fail` |

第 7 到第 10 节的原因码除 `MERGE_MISMATCH` 外都由测试核对有样例命中。`MERGE_MISMATCH` 属于合并后，在 T03。

### T02 反向证明

在 `677177e4fe200bdcc5ff830e4c305b9a3aaf2818` 的 `git archive` 副本里每次只去掉一条规则，跑 `tests.test_independent_acceptance` 共 171 项。应当失守的用例和断言先写进脚本再跑。失守的用例和写下的完全相同，写下的断言都出现了，其余全过。没改的副本 171 项全过。

命令是 `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest`，后面列出这个模块的全部 22 个类，分到 3 个进程，每类只跑一次。头一次在 `ca6b60a2` 上起跑以后，因为自动安全检查又提出两处要改，中途停掉，结果没有采用。

| 编号 | 去掉的规则 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| M13 | 首推核验的版本比较 | S18 | `test_another_legal_commit_was_pushed` | `False is not true : ('H0_UNVERIFIED', '039dd3c8b4e9808d8328bd4ff9c16b740513d194', [])`<br>`Lists differ: [] != ['H0_UNVERIFIED']` |
| M14 | 回填差异核对 | S21 | `test_another_file_was_smuggled_in` | `False is not true : ('BACKFILL_INVALID', 'receiving/summary.py', [])`<br>`Lists differ: [] != ['BACKFILL_INVALID']` |
| M15 | 合并结果树比较 | S23 | `test_each_code_is_produced_by_its_sample`、`test_the_recorded_tree_is_wrong` | `Tuples differ: (1, [], [(<unittest.case._SubTest testMethod=runTe[1766 chars]n')]) != (1, [], [])`<br>`Lists differ: [] != ['MERGE_TREE_MISMATCH']` |
| M16 | 实例读回的制品摘要比较 | S24 | `test_the_artifact_inside_the_instance` | `Lists differ: [] != ['INSTANCE_MISMATCH']` |
| M17 | 用例重复检查 | S27 | `test_each_code_is_produced_by_its_sample`、`test_a_double_does_not_hide_a_failure`、`test_a_double_takes_the_place_of_another_case`、`test_a_failure_before_its_double_is_kept_as_well`、`test_one_case_is_there_twice` | `Tuples differ: (1, [], [(<tests.test_independent_acceptance.S27Ru[1877 chars]n')]) != (1, [], [])`<br>`Lists differ: ['CASE_FAILED', 'DECISION_MISSING'] != ['CASE_DUPLICATE', 'CASE_FAILED', 'DECISION_MISSING']`<br>`Lists differ: ['CASE_MISSING', 'DECISION_MISSING'] != ['CASE_DUPLICATE', 'CASE_MISSING', 'DECISION_MISSING']`<br>`Lists differ: ['DECISION_MISSING', 'VERDICT_MISMATCH'] != ['CASE_DUPLICATE', 'DECISION_MISSING']` |
| M18 | 错误要另外观察到 | S30 | `test_the_defect_was_seen_in_another_way_than_agreed`、`test_the_named_assertion_failed_but_the_defect_was_not_there` | `Lists differ: [] != ['CASE_INCONCLUSIVE']` |
| M19 | 失败分类比较 | S29 | `test_the_failure_has_another_classification` | `Lists differ: [] != ['DEFECT_NOT_CAUGHT']` |
| M20 | 指定断言在正常版本上执行并通过 | S29、S27 | `test_each_code_is_produced_by_its_sample`、`test_an_exception_cannot_stand_in_for_the_assertion_that_catches_the_defect`、`test_an_expectation_computed_during_the_normal_run`、`test_the_named_assertion_never_ran_on_the_normal_version`、`test_the_named_assertion_ran_only_inside_another_case` | `Tuples differ: (1, [], [(<tests.test_independent_acceptance.S29Ca[1608 chars]n')]) != (1, [], [])`<br>`Lists differ: ['DECISION_MISSING', 'VERDICT_MISMATCH'] != ['ASSERTION_UNPROVEN', 'DECISION_MISSING']` |
| M21 | 核定方和出方案方的比较 | S26 | `test_approved_by_the_provider_that_planned` | `Lists differ: [] != ['CRITERIA_NOT_INDEPENDENT']` |
| M22 | 预览数据的实际身份比较 | S31 | `test_another_name_for_the_same_database` | `Lists differ: [] != ['PREVIEW_MISMATCH']` |

- `test_each_code_is_produced_by_its_sample` 是原因码覆盖表，会把样例重跑一遍。M15、M17、M20 的原因码只有这一条规则能产生，所以它跟着变红，也事先写下了。
- M17 变红四项，都是重复用例的不同摆法。M18 变红两项，是错误没出现和换了观察方式。M20 另有三项，都是指定断言没有在正常版本上真正证明过。
- M13 和 M14 另有一条断言也失败，它核对原因码有没有指出是哪一项。原因码没有了，它自然找不到。
- M20 的几项和 M17 的单纯重复，去掉规则以后还会被「重算结论和记录不同」拦下，所以断言里看到的是 `VERDICT_MISMATCH`，不是放行。

### T02 自查和自动安全检查

提交实现以后，自动安全检查两次提出共五处，都成立。自己另外做了三次探测，看哪些改动没有任何原因码：逐个改掉正常流程里的 306 个取值，逐个删掉、置空和改掉上游原件的字段，把每个列表去掉一项。由此改了下面几处，每处先看到测试失败再改：

| 发现 | 处置 |
|---|---|
| Summary 的 roles 写成别的大小写，核定方就对不上参与方 | 只认平台提供方清单里的准确写法，认不出按证明不了停 |
| 解析 Summary 开头的字段时，换行以外的几种字符也会断行，回填那两行里能夹带别的字段。正文的某一行写成 `None: None` 也能混过 | 只许 `pr_url` 和 `status` 两行变，而且一字不差 |
| 找不到同样操作的正常用例时，校准的预期值没有核对 | `defect` 用例写上冻结的预期值。断言只在它所属的用例里才算执行并通过 |
| 首推核验的原件没写会话时，写者核对被跳过。推送时的主干和核验时不同也看不出 | 两项都必须写明而且相同 |
| 日志里核验的结果、首推的轮次、回执那一行的结果改了也看不出 | 逐项核对。序号断了就当读不到日志，因为少的可能正是撤回那一行 |
| 写明的首错不在记录里 | `FIRST_FAILURE_LOST` |

改掉取值的探测里，现在还有 92 处没有原因码。它们要么没有可比的来源，例如证据的查看人和起止时间，要么改后仍然成立，例如换成另一个不同的数据库。

### T02 里定下的做法

合同和约定没有写明、实施时必须选一种的地方，请审查方一并核对。前五条是总控定的：

| 做法 | 理由 |
|---|---|
| 准备齐不齐只按判据和驱动核校准，其余留到看结果 | 交验前还没有运行，没有别的可比 |
| 预览连错实例报 `PREVIEW_MISMATCH`，正式运行连错实例报 `INSTANCE_MISMATCH` | 同一种错，按发生在哪里区分 |
| 自由探索是判据文件里可选的 `exploration_runs` 和 `exploration_minutes`，缺一项就输出不得探索，不影响其他核对 | 随签过名的判据生效 |
| 核定方按 Summary 的 roles 核对，没有绑定就停 | 只能证明实现方，证明不了出方案方 |
| 运行到一半被撤销，结果不入库，动作显示为结果未明 | T01 的既有行为，没有改 |
| roles 在冻结判据的提交和最终提交各读一次，两处的参与方都算 | 冻结以后换人也藏不住。冻结的提交号在负责人签过名的记录里 |
| 负责人本人核定时，`approver_provider` 写 `owner`，并写明例外 | 约定没有给写法。只有一家参与时不能用 |
| 删掉的场景和更早的每一版都比，不只比上一版 | 否则隔一个版本就看不出来。负责人在新一版里写明即可 |
| 缺校准、没抓到错误和断言没证明，运行结论都是 `incomplete` | 约定写明这些不能豁免，没有它们就谈不上通过 |
| 同一个原因只报一次。用例已经报缺失、失败或没有结论时，不再为同一条断言报 `ASSERTION_UNPROVEN` | 免得一处问题看起来像几处 |
| 例外由运行结果写明用了哪一份，没写就不生效 | 能看出「用到没写明的场景」，过期的旧例外也不会挡住无关的运行 |
| 被豁免的断言如果正是抓错误的那条，仍报 `ASSERTION_UNPROVEN` | 在正常版本上失败的断言，证明不了它抓到过错误 |
| 运行用的判据或驱动不是冻结的，只报 `RUN_STALE`，不逐例判断，结论是 `incomplete` | 没有冻结的预期可以对照 |
| 看结果时只重查 `verify` 的授权 | 试用结束后单独撤销预览是正常做法，不该让接受失效 |
| 接受以后再核交验前，报 `WRITES_FROZEN` | 授权表写明不许再运行。样例文件写明交验前有几条记录，`ready` 只看那几条 |
| 当证据用的记录自相矛盾，报它那一类的原因码，不挑一份用 | T01 只指出矛盾，这里还要停 |
| 现场 PR 确认过的 base 当作主干，用来分出主干自己的提交 | 否则本地没取回时，主干的提交会被说成没有来由 |
| 判据文件不合格式时不给结论，退出 2 | 没法判断 |
| `SELF_REPORTED` 在核对时按写入方判断。开发侧写的运行在入库时就已被拒绝 | 平时走不到这一步，多一道核对 |

## T03 实施证据

- 实现方会话 `73bab678-c179-490e-a2eb-d55f4c05a8d5`，由总控派出。从会话原始记录读回的型号和强度与 Plan 的 T03 一致。接管时 HEAD 是 `3d679e4f76ab1f27ab01a29a774665b18c0cb22c`，工作树干净。
- 按路由执行 `executing-plans`、`test-driven-development` 和 `verification-before-completion`。技能里的收尾审查没有做，理由同 T01。
- 运行代码的单元测试先写后实现，看到因为功能缺失而失败。三个 shell 测试里的用例是实现之后写的，第一次就通过，它们没有单独做反向证明。S38 两项核对的是已有行为，也是第一次就通过。整票-1 以后补做了三个 Shell 测试的反向证明，见「整票-1 的返修」。
- 使用包发过两次 1.32.0：第一次（`69308ff9`）之后自动安全检查要改两个成员，按 Plan 用单独一笔提交（`9bed3b79`）撤回这条未发布的记录，修完重新发版（`50e6e638`）。主干上从未有过第一条。整合主干时版本号照旧要顺延。

### 做了什么

- `aisoft acceptance show|ready|result`，接在 `codex/tools/aisoft`，两个入口共用。用清空过的环境和 `python3 -I` 启动。`--upstream` 只留在内部入口。
- 现场读取：`gitea.pull.read`、`gitea.commit.status.read`、`gitea.protection.read`，经站点 broker 或项目的 `aisoft-access`，子进程环境固定，不继承调用方变量。
- 合并后核对和终态门：`check_complete`、`terminal_reason`、处置单，`mark-completed-issues.sh` 对声明票按它放行。
- `smoke.sh` 里两个验收模块按测试类分进程，连同其余单测最多四个进程同时跑，跑到的数量和发现的数量对不上就失败。
- 使用包成员加两个模块、约定文件（三个工具落点）和四类样例，版本 1.32.0（minor）。

### T03 样例对照

测试在 `codex/runtime/tests/test_independent_acceptance.py`，shell 测试另注。

| 样例 | 结论 | 看到什么 |
|---|---|---|
| S33 | PASS | `test-aisoft-entry.sh`：四类样例的 `show`、`ready`、`result` 在两个入口的 `--json` 输出逐字节相同，`show` 退出 0，另两个退出 1，级别都是诊断 |
| S34 | PASS | 模拟读回正常时现场读取部分没有原因码。PR 已关闭、读不到、形状不对是 `PR_MISMATCH`。CI 失败、读不到、列表不全、是别的提交、读不到要求是 `CI_MISSING`。不换来源。调用方的变量传不进读取进程。内部全部正式时，样例、`--records`、测试站点、测试登记一律诊断。“指定时间”只有样例自带的时间这一种。限制见「拿不准的地方」第 1 条 |
| S35 | PASS | 正式接受且文件树相同写 `completed`。没有决定、只有诊断、记录库读不到、合并结果没读回、声明被删、压缩合入依次是约定的原因码。处置写明允许的写并注明不是验收通过，不允许的照原因跳过。`test-mark-completed-issues.sh`：六个原因都不写标签，已带 `deployed` 的另外指出 |
| S36 | PASS | 能读到且没有批准时走原路径，记录库读不到时跳过 |
| S37 | PASS | 没启用时业务命令和终态输出见下面的逐字节对照。其余几行见「T03 兼容组合」 |
| S38 | PASS | 回执全部丢失、远端同版没有证明、已写入后检查失败、传输和记账都失败，都不通过，各自的事实分别打印，没有建议 |
| S39 | PASS | 父提交次序颠倒、第一父提交不同、压缩或变基、快进、文件树不同都是 `MERGE_MISMATCH`。接受后批准到期照常。合并后撤销、撤销后重批、退回、没有决定、合同变了、缺提交、时钟落后各得约定结果 |
| S40 | PASS | 总控安排了两家各一个没有上下文的新会话，只读了约定和四类样例。请求的 SHA-256 是 `7dbb605c9740a074fda37b7dbd20f1b54c84c3b9f09b53a63c4699403299e05e`，两份回答依次是 `79b8d59a7679c9bced26389a8b1a9401f75c65862cc4e1e8ffef3b453547e91b` 和 `93f9ffa2870ac34ef6222fc81ff7d78ef9c0f57f8c68c560f7b996613cd59a8f`。会话是谁见交叉审查表 |

第 7 到第 10 节的原因码现在全部有样例命中，`MERGE_MISMATCH` 由 S39 命中。

### T03 反向证明

在 `50e6e638` 的 `git archive` 副本里每次只去掉一条规则，跑 `tests.test_independent_acceptance` 全模块。应当失守的用例和断言片段先写进脚本再跑。四次都与写下的完全相同，断言原文出现。没改的副本 224 项全过。

| 编号 | 去掉的规则 | 样例 | 变红的用例 | 断言 |
|---|---|---|---|---|
| M23 | 公开命令强制降为诊断（样例两处、覆盖参数一处、`show` 样例一处） | S34 降级 | `test_every_override_is_diagnostic`、`test_the_answer_in_short_lines`、`test_each_sample_leads_to_its_conclusion`、`test_a_sample_can_be_shown` | `Tuples differ: (0, 'formal') != (1, 'diagnostic')`<br>`'level: diagnostic' not found`<br>`('formal', []) != ('diagnostic', ['site-source'])` |
| M24 | 终态只认正式结论 | S35 诊断结论 | `test_only_a_diagnostic_conclusion`、`test_a_settlement_is_no_use_without_formal_records`、`test_a_diagnostic_conclusion_is_never_accepted` | `('complete', 'acceptance-accepted') != ('skip', 'acceptance-diagnostic-only')`<br>`('complete', 'acceptance-settlement') != ('skip', 'acceptance-diagnostic-only')` |
| M25 | 已启用项目读不到记录库就跳过 | S36 后一种 | `test_records_that_cannot_be_read_are_reported`、`test_the_records_cannot_be_read` | `('none', None) != ('skip', 'acceptance-records-unavailable')` |
| M26 | 启用登记的判断 | S37 | `test_a_project_that_is_not_registered` | `{'gate': 'skip', ...} != {'gate': 'none', 'declared': False}` |

之后只在测试里加了 S38 两项（`b6cfd1e3`），运行代码没有变。

### 没启用时的输出对照

两套对照都以 `change_base` 的导出为基准，同一套调用在基准和候选上各跑一遍，落盘后 `diff`。改代码之前先在基准上录好，并核对过同一棵树重跑结果一致。

| 对照 | 调用次数 | 结果 |
|---|---|---|
| 终态工具：`test-mark-completed-issues.sh`（基准版）的每次调用，记录 stdout、stderr、退出码和 broker 调用日志 | 52 | 逐字节相同 |
| 项目入口业务命令：`test-aisoft-entry.sh`（基准版）的每次调用，候选用新发版的导出 | 42 | 34 次逐字节相同。版本号、摘要和提交号归一后 40 次相同。剩下两次：`--help` 多了 `acceptance` 一段（合同除外帮助文本）。故意删掉一个模块的坏项目打出的堆栈里，`cli.py` 的行号由 12 变 16 |

合计 94 次调用。提交号不同是因为合成项目把 `.aisoft/lib` 一起提交，发版内容变了。两套对照在改完安全检查的问题以后又在最终代码上重跑一次。

### T03 兼容组合

- 旧包读到声明：用 `change_base` 的导出建一张带声明的合成票。`resolve-documents`、`resolve-route`、`prepare-ticket`、`backfill-pr-url`、`--evidence` 退出 2，`check-change-documents` 报 GAP，终态和判级跳过、broker 没有任何写调用。
- 升级前的开始回执：用 `change_base` 的工具在合成仓库发 `prepare-ticket` 回执，再用本票工具 `--resume`，接受。
- 项目固定旧包：项目入口跑它自己的副本，即上面的基准导出。

### Gitea 的 PR base 实测

2026-12-25 经已安装的站点 broker 只读读取：`gitea.pull.read` 469、481、488（都已合并），`gitea.pulls.read --state open`（当时没有开着的 PR），另读了一次 `gitea.commit.status.read` 和 `gitea.protection.read` 核对字段名。没有任何写调用。

- 三个 PR 的 `base.sha` 都是 `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119`，即读取时主干的尖端。它们建 PR 和合并的时间不同，`merge_base` 分别是 `2bd448c7`、`e8a31437`、`13d9fc89`。**结论：`base.sha` 是目标分支现在的最新提交，不是建 PR 时的。** 开着的 PR 当时没有，没有直接实测。
- 用法：交验前和看结果时拿它和本地已取回主干、候选登记主干三者比较，语义正好。合并后它指向合并结果之后的主干，不能用，合并后核对看合并提交的两个父提交。
- 现场读取用到的字段：PR 的 `number`、`html_url`、`state`、`merged`、`merge_commit_sha`、`head.ref`、`head.sha`、`base.ref`、`base.sha`。状态的 `sha`、`total_count`、`statuses[]` 里的 `id`、`context`、`status`、`updated_at`（带时区，转成 UTC）。保护的 `enable_status_check`、`status_check_contexts`。

### 测试用时

同一台机器、当时负载相近。`smoke.sh` 改动前 567 秒，改动后 618 秒，增加 51 秒。总控量的验收两个模块单类耗时合计约 506 秒，串行放进原步骤会让流水线翻倍。现在按类并行，其余单测本身约 241 秒，盖住了并行部分。没有删测试，没有为提速改 T01、T02 的任何测试，真实的签名、加封和 Git 引用事务都没有换成假的。M1 到 M22 去掉的规则所在的函数这次没有改动（为合并后核对改过的 `decision()` 和 `integrated_main` 不在其中，M1 到 M12 所在模块只加了一个原因码），所以没有重跑。CI 机器核数更少时增加会更多，没有在 CI 上量过。

### T03 自查和自动安全检查

| 发现 | 处置 |
|---|---|
| 接受之后撤销当时的批准、再签新批准，合并前和合并后都漏掉那次撤销 | 采纳。按接受时生效的批准查后来的撤销。`decision()` 一并改，这是 T02 的代码 |
| 合并后没有查回填后每笔提交的来由，也没有重读首推核验和推送回执 | 采纳。这三项只靠记录、Git 和上游原件，合并后照查。PR 状态、CI 和当时主干仍是决定时的条件，不重查 |
| 安全检查另提：追加接受决定时要求 `result` 可签收，或把结果摘要写进决定 | 没有采纳。前者和授权表「负责人记录照常」冲突，后者要改记录格式。列在下面「拿不准的地方」第 2 条 |
| 声明票从没批准或没登记候选时，终态误报成合并结果没读回 | 自查发现，改为 `acceptance-undecided` |

### T03 里定下的做法

| 做法 | 理由 |
|---|---|
| 首推核验、推送回执和进度记录没有受控读取入口，公开命令和终态一律按读不到处理 | #464 和它的 Broker 配套还没实现，任务书要求不用本地文件顶替。原件位置的协议没有定，不自己造 |
| 合并后重读原件，决定时的 PR 状态、CI、主干不重查。整票-1 以后，唯一 PR 和合并的是不是候选也核对 | 原件按保留期保存，PR 状态和主干已经过去。合同的「三套条件」允许第三套不同 |
| 接受后撤销过批准，即使重批也仍然失效。整票-1 以后不管撤的是哪一份 | 合同：接受之后又撤销批准，接受就失效 |
| `--records` 只换记录库，签名人和最新位置仍取站点配置 | 签名人和位置另存是防截尾和换旧副本的依据，从指定目录取就没有意义 |
| `--site`、`--registry` 保留为测试配置参数，帮助里不写，用了一律诊断 | S34 要测「测试配置」的降级，不能靠环境变量 |
| 仓库要求的检查读分支保护。项目自声明来源读不到，用主干上 `.aisoft/project.json` 的 `status_check_contexts` 和 `protection_evidence` 当人工读回证据。站点项目没有第二个来源 | 只有已并入主干的声明才算登记过 |
| 终态门在没有站点配置时只看票有没有 `acceptance` 键，不解析项目 | 明确知道没启用，原路径不受影响。有配置而认不出项目就停 |
| 合并提交从现场 PR 读回，要求本地已取回 | 工具只读，不 fetch |
| 已带 `deployed` 只在声明票被跳过时另查一次标签 | 只有这时它有意义 |

### 拿不准的地方

1. **启用前声明票过不了终态。** 原件没有读取入口，现场 `ready` 和 `result` 现在必然报 `H0_UNVERIFIED`、`PUSH_UNPROVEN`、`PR_UNPROVEN`，合并后的终态也会跳过（`acceptance-undecided`），要负责人处置单。这和 Spec 第 13 节「没到位时报 H0_UNVERIFIED、PUSH_UNPROVEN」一致。S34「正常的没有原因码」是用替身提供原件、只证明现场读取这一层做到的，不是公开命令在现场能做到的。
2. **决定之前的结果没有由程序强制。** `append` 不要求 `result` 可签收才收接受决定。合并后能补查的都补了，PR、CI、当时主干这三项靠合并前跑 `result`。要收紧需要改记录格式或授权表。
3. 开着的 PR 的 `base.sha` 没有直接实测（当时没有开着的 PR），结论来自已合并的三个。
4. 约定原来只写了平台仓的样例目录。`4eb9442e` 已补上项目里的位置。
5. PR 是不是唯一只能由上游创建记录证明，现场读取做不到。

## 整票-1 的返修

- 返修方会话 `a7970996-3556-44fc-b51b-d958c3e9b83f`，由总控派出。接管时 HEAD 是 `4eb9442e0ba6c486c578900a9a43e6629deb63eb`，工作树干净，Spec 的摘要和批准的相同。型号和强度从会话的状态读回，和返修单一致。
- 约定文字先由上一位写者单独改好并停写（`4eb9442e`），本轮按新文字改代码，没有动约定、技能、Spec 和 Plan。
- 十二处阻断都在受审的代码上复现了，没有复现不出来的。B1 到 B11 先写会失败的测试，看到失败以后才改。
- 三处先后不同，照实写明。B12 要改 `site.json` 的格式，先用脚本在受审的代码上复现，用例和改动一起写。B8 的检查结果和空清单、B10 的原因说明，是改完以后盘点时补的用例，补好后在受审的代码上确认过缺口。终态工具的 Shell 用例在改完以后写，再拿受审的工具跑，停在写标签走了旁边的脚本。
- 代码截止在 `f37c9702cffdba55687aff6d7daa9357b80f6678`，之后只改本记录。返修中使用包撤回重发了三次，都是单独的提交，主干上没有过这些记录。最后一次从 `change_base` 的发布记录追加，摘要是 `a7506d22f40b96e2b19211c01305293a44e4720bb44a06a292a9c2c953c6d80d`，40 个旧版本的原文逐字节相同。

### 十二处阻断

| 编号 | 怎么复现的 | 怎么改的 | 证明它的用例 |
|---|---|---|---|
| B1 | 只传 `--site`，配置指向正式库的各种写法，追加都写进去了 | 站点配置不是装好的那份，或传了 `--registry`，追加前都核对 `records` 和 `heads` | S15 `test_a_named_registration_never_writes_into_the_installed_store` |
| B2 | 其余条件全满足时，指定 `--upstream` 得到正式、退出 0、能签收 | 传了 `--upstream` 一律是诊断，缺的条件写 `site-source`。公开命令走现场读取，不受影响 | S34 `test_every_override_is_diagnostic` |
| B3 | 接受、批准 B、撤销 B、批准 C 以后，两种核对都没有原因码。撤销、接受、重批以后，看结果通过而终态不通过 | 新函数 `lapsed` 看全部记录：接受当时要有有效批准，之后撤销过整份批准或 `verify` 就永久失效。看结果和合并后都用它 | S39 `S39OneJudgement` 的三项，十一种顺序逐个比较两种核对的结论 |
| B4 | 上游多建一个 PR，看结果报 `PR_UNPROVEN`，合并后没有原因码。读回别的编号、别的最终提交，终态照写 | 合并后也核对唯一 PR。读回的编号不等于请求的，算没读到。合并的 PR 的编号、分支、最终提交和目标分支都要等于候选 | S39 `test_a_second_pull_request_was_created`、`test_what_was_merged_is_not_the_pull_request_of_the_candidate`，S35 两项 |
| B5 | 提交里没有声明、工作树里有，又没有批准，终态是 `none`。最新位置的目录整个不在，也是 `none` | 两处声明不同就停，原因是 `acceptance-declaration-changed`。最新位置的目录不在、是文件或读不了，算记录库读不到 | S36 两项，S35 `test_the_worktree_says_something_else_than_the_commit`，S37 一项，S07 `test_the_directory_of_the_latest_positions_cannot_be_read` |
| B6 | 业务结果是错的，断言自报通过，再给它签例外，看结果通过 | 指定断言按冻结的预期值和实际结果重算，通过才算正常对照。获豁免的也一样 | S27 `test_an_exempted_assertion_that_passes_only_in_its_own_words_is_no_control` |
| B7 | 运行同时记了 `off` 和 `on`，校准是 `off`，没有原因码 | 入库时拒绝。读到旧记录时报 `CALIBRATION_STALE`，再按名称和值比较 | S29 `test_an_assumption_with_two_values`，S16 `test_an_assumption_has_one_value` |
| B8 | 开关是 null、清单是 null，被当成没有要求。人工证据编号为 0、清单为空、写的是别的仓库，都被采用 | 开关必须是真或假，清单必须在，否则算读不到。人工证据的编号是正整数、清单不为空、仓库和远端地址相同才采用 | S34 五项，S20 `test_a_person_who_read_nothing_is_no_evidence` |
| B9 | 实例晚于运行启动、结束早于开始、入库早于结束、预览期限早于启动、接受早于运行入库，都没有原因码 | 同一个函数 `timing_problems` 用在入库和读取。入库时看得出来的直接拒绝，读到的分别报 `INSTANCE_MISMATCH`、`PREVIEW_MISMATCH`、`DECISION_STALE` | S24、S31、S32 各一项，S16 `test_times_that_cannot_be_true` |
| B10 | 带用户名、密码、查询参数或片段的八种位置都能入库，`show --json` 和原因说明里原样出现 | 入库时拒绝，报错只说是哪一项，不回显内容。PR 地址按同一规则。旧记录照样能读，输出里去掉这一段 | S16 两项，S38 `test_a_place_is_shown_without_what_it_carries` |
| B11 | 工具目录旁放一个脚本，读取就走它，而且从项目目录启动 | 站点来源只用装好的入口，从 `/` 启动。终态工具用固定环境和隔离的 Python 核对，答案里写明从哪个入口读的，写标签就用那一个 | S34 `test_the_site_is_read_through_the_installed_entry_only`，S35 一项，`test-mark-completed-issues.sh` |
| B12 | 换成另一台主机、另一个 owner 的同名仓库，终态仍按原仓库的记录判成可以写 | `site.json` 每个项目必填 `repository`。读取、核对、追加和终态都先比较地址，不同就停。写标签的目标和核对的不是同一个仓库，跳过并写明原因 | S15 四项，S37 三项，S35 `test_the_label_would_go_to_another_repository` |

自动安全检查在第一笔返修提交以后另提一处，成立：地址只去掉结尾的 `/` 和 `.git` 再比，换个大小写或写上默认端口，同一个仓库就会被当成没登记的另一个，按没启用放行。改为先化成同一种写法，认不出的地址停下（`cb01d398`），反例先看到失败。

### 非阻断和样例

| 发现 | 处置 |
|---|---|
| 三个 Shell 测试里实现之后才写的用例没有反证 | 补做，见下面「Shell 测试的反向证明」。原来先写实现、后写用例的先后照实保留在「T03 实施证据」 |
| smoke 的并行分组只比较总数 | 每个进程报出实际启动的测试标识，和发现的逐个比较。故意漏一组、重复一组，旧写法报 4 项全过，新写法指出漏的和重复的是哪一项 |
| 样例时间自相矛盾 | 夹具按「批准、推送、候选、制品、校准、运行、预览、决定」排出时间，四类样例重新签名。和受审版本相比，只有时间、随时间变的摘要、签名和公钥不同 |
| 错版样例的结论会误导 | 看结果的结论改为 `incomplete`，`run_verdict` 和短行输出写明那次运行自己的结论是 `pass` |

### 随新约定改过的预期

T02、T03 写定的预期里，下面几处按约定的新文字改了，其余没有动：

| 用例 | 原来 | 现在 |
|---|---|---|
| 错版样例和 S31 换版以后 | 结论 `pass` | 结论 `incomplete`，另写运行自己的 `pass` |
| S27 制品或判据是旧的 | 结论跟着运行走 | 结论 `incomplete` |
| S39 合并后撤销 | `REVOKED` | `REVOKED` 和 `DECISION_STALE` |
| S39 撤销后重批 | `REVOKED` | `DECISION_STALE` |
| S39 没有上游原件 | `H0_UNVERIFIED`、`PUSH_UNPROVEN` | 另加 `PR_UNPROVEN` |

### S40 之后改过什么

两个读者读的是返修之前的约定和样例，改完以后没有再请人冷读。

- **约定**（`4eb9442e`）：提交里和工作树里的声明不同就停，站点登记写完整仓库地址，指定上游文件也算诊断，证据位置不许带用户名、密码和查询参数，没有运行和没有预览时报什么码，时间先后和对应的原因码，指定断言按预期值和实际值重算，运行不是当前版本时的结论，接受什么时候失效、失效以后仍冻结写入，原因码由谁补，样例在项目里的位置和不带最新位置。
- **样例**：四类都只改了时间，随时间变的摘要、签名和公钥跟着变。原因码没有变，错版看结果的结论由 `pass` 改为 `incomplete`。

### 没启用时的输出对照

两套对照照「没启用时的输出对照」的办法，在 `change_base` 的导出和 `a4f1f640` 的导出上各重跑一遍，共 94 次调用。之后只改过一条单元测试。重录的基准里，终态那一套和改代码之前录的逐字节相同，入口那一套只有两处建 PR 的提交号随时间不同。

| 对照 | 调用次数 | 结果 |
|---|---|---|
| 终态工具 | 52 | 输出、错误、退出码和 broker 调用日志全部逐字节相同 |
| 项目入口业务命令 | 42 | 34 次逐字节相同。3 次只差版本号和摘要，3 次只差提交号。剩下两次是 `--help` 多出的 `acceptance` 一段，和坏项目堆栈里 `cli.py` 的行号由 12 变 16 |

### 反向证明

在 `git archive` 副本里每次只去掉一处修复，跑 `tests.test_acceptance_records` 和 `tests.test_independent_acceptance` 共 397 项。应当失守的用例和断言先写进脚本再跑，失守的和写下的完全相同，写下的断言都出现，其余全过。没改的副本 443 项全过，另含 `tests.test_contract`。B12b 是自动安全检查补的那一处。

命令是 `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest`，后面逐个列出测试类，每类只跑一次。B2、B4 到 B8、B10 到 B12 在 `cb01d398` 上，B3、B9、B12b 在 `f8a1c6c3` 上，B1 在最终代码上。之后去掉的规则所在的代码没有变。

| 编号 | 去掉的规则 | 变红的用例 | 断言，最多列三条 |
|---|---|---|---|
| B1 | 站点配置不是装好的那份就核对 | `test_a_named_registration_never_writes_into_the_installed_store` | `0 != 2 : ('--site', '<TMP>/site')` |
| B2 | 传了 `--upstream` 就降为诊断 | `test_every_override_is_diagnostic` | `Tuples differ: (0, 'formal', [], True) != (1, 'diagnostic', ['site-source'], False)`<br>`Tuples differ: (1, 'formal', [], False) != (1, 'diagnostic', ['site-source'], False)` |
| B3 | 接受当时的授权，和之后的撤销 | `test_a_new_approval_does_not_bring_a_revoked_acceptance_back`、`test_revoked_after_the_acceptance`、`test_revoked_after_the_merge`、`test_revoked_and_then_approved_again`、`test_accepted_without_a_valid_approval`、`test_an_acceptance_that_ended_stays_ended` | `Lists differ: [] != ['DECISION_STALE']`<br>`Lists differ: ['REVOKED'] != ['DECISION_STALE', 'REVOKED']`<br>`Tuples differ: ([], []) != (['DECISION_STALE'], ['DECISION_STALE'])` |
| B4 | 合并后核对唯一 PR，读回的编号、分支和最终提交 | `test_the_merge_result_was_not_read_back`、`test_the_merged_pull_request_held_another_commit`、`test_a_second_pull_request_was_created`、`test_what_was_merged_is_not_the_pull_request_of_the_candidate`、`test_without_the_originals_nothing_shows_what_was_pushed` | `Tuples differ: ('complete', 'acceptance-accepted') != ('skip', 'acceptance-merge-unread')`<br>`Tuples differ: ('complete', 'acceptance-accepted') != ('skip', 'acceptance-undecided')`<br>`Lists differ: [] != ['PR_UNPROVEN']` |
| B5 | 两处声明的比较，最新位置目录能不能读 | `test_the_directory_of_the_latest_positions_cannot_be_read`、`test_the_worktree_says_something_else_than_the_commit`、`test_a_declaration_that_was_never_committed`、`test_the_directory_of_the_latest_positions_is_gone`、`test_a_declaration_that_was_never_committed_stops` | `RecordsUnavailable not raised`<br>`Tuples differ: ('complete', 'acceptance-accepted') != ('skip', 'acceptance-declaration-changed')`<br>`Tuples differ: ('none', None, True) != ('skip', 'acceptance-declaration-changed', True)` |
| B6 | 指定断言按实际结果重算 | `test_an_exempted_assertion_that_passes_only_in_its_own_words_is_no_control` | `Lists differ: ['DECISION_MISSING', 'VERDICT_MISMATCH'] != ['ASSERTION_UNPROVEN', 'DECISION_MISSING']` |
| B7 | 同名假设有两个值就拒绝 | `test_an_assumption_has_one_value`、`test_an_assumption_with_two_values` | `InputError not raised`<br>`Lists differ: ['DECISION_MISSING', 'VERDICT_MISMATCH'] != ['CALIBRATION_STALE', 'DECISION_MISSING']`<br>`Lists differ: [] != ['CALIBRATION_STALE']` |
| B8 | 现场要求、检查结果和人工证据的类型 | `test_a_person_who_read_nothing_is_no_evidence`、`test_each_reading_that_goes_wrong_gives_its_own_code`、`test_manual_evidence_has_to_be_what_the_project_registers`、`test_manual_evidence_of_a_self_declared_project_is_read_from_the_main_line`、`test_required_checks_that_were_read`、`test_results_that_were_read` | `InputError not raised`<br>`Tuples differ: (1, []) != (1, ['CI_MISSING'])`<br>`{'checks': [' '], 'original': {'location': '.aisoft/project.json@<commit> protection_evidence #3', 'sha256': '` |
| B9 | 时间先后 | `test_times_that_cannot_be_true`、`test_the_times_of_the_run`、`test_the_times_of_the_preview`、`test_accepted_before_the_run_was_recorded` | `InputError not raised`<br>`Lists differ: ['DECISION_MISSING'] != ['DECISION_MISSING', 'INSTANCE_MISMATCH']`<br>`Lists differ: [] != ['PREVIEW_MISMATCH']` |
| B10 | 证据位置的拒绝和脱敏 | `test_a_place_that_carries_access_is_turned_away`、`test_an_old_record_with_such_a_place_is_shown_without_it`、`test_a_place_is_shown_without_what_it_carries` | `InputError not raised`<br>`'hunter2' unexpectedly found in '{"project": "sample-project", "issue": 7, "findings": [], "approval": {"at": `<br>`'hunter2' unexpectedly found in 'acceptance result #7 · goods-receipt\nlevel: formal\nverdict: pass · 现在能签收: 否` |
| B11 | 站点来源只用装好的入口，从 `/` 启动 | `test_the_site_is_read_through_the_installed_entry_only`、`test_a_formal_acceptance_and_the_same_tree` | `Items in the first set but not the second:` |
| B12 | 仓库地址的比较，登记、写入目标和主干三处 | `test_another_repository_with_the_same_name_is_not_written_for`、`test_the_main_line_belongs_to_the_same_repository`、`test_the_site_configuration_is_read_strictly`、`test_the_label_would_go_to_another_repository`、`test_a_project_that_is_not_registered_would_write_into_one_that_is`、`test_another_spelling_does_not_leave_the_registration`、`test_another_repository_with_the_same_name_stops` | `0 != 2`<br>`Tuples differ: (Record(data={'at': '2026-12-24T21:00:13Z'[1738 chars]5'),) != ()`<br>`ContractError not raised` |
| B12b | 同一个仓库的地址化成同一种写法 | `test_one_spelling_for_every_address_of_a_repository`、`test_the_site_configuration_is_read_strictly`、`test_the_label_would_go_to_another_repository`、`test_a_project_that_is_not_registered_would_write_into_one_that_is`、`test_another_spelling_does_not_leave_the_registration` | `'HTTP://Gitea.Test.:080/Owner/SAMPLE' != 'http://gitea.test/owner/sample'`<br>`'https://gitea.test:443/o/r' != 'https://gitea.test/o/r'`<br>`InputError not raised` |

第一次跑时有两处和写下的不同，都是用例没有单独证明自己那条规则：

- B12b 的一条用例，登记的项目名和仓库名只差大小写，先被「同名不同地址」拦住了。加上登记名和仓库名不同的情形。
- B9 接受早于运行入库的用例，比前一条记录早了五分钟以上，先被时钟规则拦住，说明还写成「没有有效的批准」。改成只早一分钟，说明改写为「接受当时的授权不成立」。

两处改好后重跑，结果如上。

Plan 的 M 系列里，所在函数这次改过的也重跑了，跑所属 Ticket 的测试模块。T01 的 192 项，T02、T03 的 251 项。预期同样先写下，失守的和写下的相同：

| 编号 | 去掉的规则 | 变红的用例 | 断言，最多列三条 |
|---|---|---|---|
| M5 | 同一标识的去重 | `test_same_content_returns_the_original_number` | `Tuples differ: (3, True) != (1, False)` |
| M6 | 写入前重查授权 | `test_a_contract_that_changes`、`test_a_permission_that_expires`、`test_a_permission_that_expires_in_between_stops_all_six` | `accepted, expected ['CONTRACT_CHANGED']`<br>`accepted, expected ['EXPIRED']`<br>`False is not true : the lock was not held until all six were there` |
| M12 | 声明、批准和启用登记的互相核对 | `test_a_removed_declaration_stops` | `Tuples differ: ('not-declared', []) != ('stopped', ['CONTRACT_CHANGED'])` |
| M17 | 用例重复检查 | `test_each_code_is_produced_by_its_sample`、`test_a_double_does_not_hide_a_failure`、`test_a_double_takes_the_place_of_another_case`、`test_a_failure_before_its_double_is_kept_as_well`、`test_one_case_is_there_twice` | `Tuples differ: (1, [], [(<tests.test_independent_acceptance.S27Ru[1857 chars]n')]) != (1, [], [])`<br>`Lists differ: ['CASE_FAILED', 'DECISION_MISSING'] != ['CASE_DUPLICATE', 'CASE_FAILED', 'DECISION_MISSING']`<br>`Lists differ: ['CASE_MISSING', 'DECISION_MISSING'] != ['CASE_DUPLICATE', 'CASE_MISSING', 'DECISION_MISSING']` |
| M18 | 错误要另外观察到 | `test_the_defect_was_seen_in_another_way_than_agreed`、`test_the_named_assertion_failed_but_the_defect_was_not_there` | `Lists differ: [] != ['CASE_INCONCLUSIVE']` |
| M19 | 失败分类比较 | `test_the_failure_has_another_classification` | `Lists differ: [] != ['DEFECT_NOT_CAUGHT']` |
| M20 | 指定断言在正常版本上执行并通过 | `test_each_code_is_produced_by_its_sample`、`test_an_exception_cannot_stand_in_for_the_assertion_that_catches_the_defect`、`test_an_exempted_assertion_that_passes_only_in_its_own_words_is_no_control`、`test_an_expectation_computed_during_the_normal_run`、`test_the_named_assertion_never_ran_on_the_normal_version`、`test_the_named_assertion_ran_only_inside_another_case` | `Tuples differ: (1, [], [(<tests.test_independent_acceptance.S29Ca[1593 chars]n')]) != (1, [], [])`<br>`Lists differ: ['DECISION_MISSING', 'VERDICT_MISMATCH'] != ['ASSERTION_UNPROVEN', 'DECISION_MISSING']` |
| M22 | 预览数据的实际身份比较 | `test_another_name_for_the_same_database` | `Lists differ: [] != ['PREVIEW_MISMATCH']` |
| M23 | 公开命令强制降为诊断 | `test_every_override_is_diagnostic`、`test_the_answer_in_short_lines`、`test_a_sample_can_be_shown`、`test_each_sample_leads_to_its_conclusion` | `Tuples differ: (0, 'formal') != (1, 'diagnostic')`<br>`Tuples differ: (0, 'formal', [], True) != (1, 'diagnostic', ['site-source'], False)`<br>`Tuples differ: (1, 'formal') != (1, 'diagnostic')` |
| M24 | 终态只认正式结论 | `test_a_settlement_is_no_use_without_formal_records`、`test_only_a_diagnostic_conclusion`、`test_a_diagnostic_conclusion_is_never_accepted` | `Tuples differ: ('complete', 'acceptance-settlement') != ('skip', 'acceptance-diagnostic-only')`<br>`Tuples differ: ('complete', 'acceptance-accepted') != ('skip', 'acceptance-diagnostic-only')`<br>`'acceptance-undecided' != 'acceptance-diagnostic-only'` |
| M25 | 已启用项目读不到记录库就跳过 | `test_the_records_cannot_be_read`、`test_records_that_cannot_be_read_are_reported`、`test_the_directory_of_the_latest_positions_is_gone` | `Tuples differ: ('none', None) != ('skip', 'acceptance-records-unavailable')` |
| M26 | 启用登记的判断 | `test_a_project_that_is_not_registered`、`test_a_project_that_is_not_registered_would_write_into_one_that_is` | `{'gate': 'skip', 'declared': False, 'reason': 'acce[306 chars]er'}} != {'gate': 'none', 'declared': False}` |

- M20 多一项、M25 多一项、M26 多一项，都是这次新加的用例，事先写下了。
- M5 第一次多失守一条，那条用例把同一份提交送了两次再数条数，顺带依赖了去重。改掉以后重跑，只剩写下的那一条。
- M5 在最终代码上，其余在 `f8a1c6c3` 上。M1 到 M4、M7 到 M11、M13 到 M16 和 M21 去掉的规则所在的代码没有变，没有重跑。

### Shell 测试的反向证明

每条在代码的 `git archive` 副本里只去掉一条规则，使用包成员变了就在副本里重新发版，再跑所属的整个测试。停在哪一句先写下再跑。没改的副本三个测试都通过。

| 测试 | 去掉的规则 | 停在哪一句 |
|---|---|---|
| 终态工具 | 核对说跳过就跳过 | 该跳过的写了，`.action == "skip"` 不成立 |
| 终态工具 | 核对说可以写就写，不等部署 | 成了 `requires-deployment`，`.reason == "acceptance-accepted"` 不成立 |
| 终态工具 | 核对没跑成不当成没启用 | `.reason == "acceptance-records-unavailable"` 不成立，标签写了 |
| 终态工具 | 已带 `deployed` 的另外指出 | 说明里没有 `deployed` |
| 终态工具 | B11 写和读用同一个来源 | 旁边的脚本被调用了，`broker.log` 不为空 |
| 终态工具 | B11 核对用固定环境和隔离的 Python | `.isolated == 1` 不成立 |
| 终态工具 | B11 调用方给的运行时不能说可以写 | `.reason == "acceptance-diagnostic-only"` 不成立 |
| 终态工具 | B12 把要写的仓库告诉核对程序 | `--writes-to` 后面不是那个地址 |
| 入口 | 帮助里写明三个命令 | `acceptance --help` 退出 64，应当是 0 |
| 入口 | 样例强制降为诊断 | `ready --sample normal` 退出 0，应当是 1 |
| 入口 | 没有站点配置时说明没有启用 | `ready 7` 退出 0，应当是 2 |
| 入口 | 技能指向同一份约定 | `.claude/skills does not point to the acceptance convention` |
| 使用包 | 带着核对模块 | `the release does not carry independent_acceptance.py` |
| 使用包 | 带着四类样例 | `the release does not carry the sample missing` |
| 使用包 | 带着约定文件 | `.claude/skills does not carry the acceptance convention` |

- 入口测试第一次用 `bash -x` 跑，跟踪信息混进了被比较的输出，没改的副本也失败，结果作废。改成不开跟踪重跑。
- 「帮助里写明三个命令」原来写下的停点是缺那一行输出，实际在前一句的退出码就停了，是同一条规则。
- 「固定环境」和「要写的仓库」两条原来停在同一句断言上，把那句拆成两句后在 `a4f1f640` 上重跑，各停在自己那一句。其余在 `f8a1c6c3` 上跑。

### 用时

同一台机器一前一后各跑一次 smoke，都单独跑。最终代码 631 秒，`change_base` 576 秒，增加 55 秒，没有超过 2 分钟。单元测试由受审版本的 1392 项增加到 1426 项。机器上另有别的会话，CI 上没有量过。

### 返修里定下的做法

| 做法 | 理由 |
|---|---|
| 站点入口的替身走 `--broker`，和 `--site`、`--registry` 一样不写进帮助，用了一律诊断 | 测试不能调真实入口，正式结论也不能从替身得出 |
| 新的入库规则不放进读取时的类型表 | 表一收紧，旧记录会变成 `RECORD_BROKEN`，断点之后全部不能用 |
| 证据位置和 PR 地址按规则查，别的文字字段不查 | 约定只点名证据位置。原因、说明这类文字里可能有正常的链接 |
| 接受早于那次运行入库的，连同退回、暂缓一起在入库时拒绝 | 本机时间在容许的五分钟内倒退时，会写下一条永远失效的决定。隔一会儿再试就行 |
| 地址相同而登记的是别的项目名，也停 | 一个仓库有两个名字时，说不清记录归谁 |
| 没登记的项目，写标签的目标却是已启用的仓库，停 | 核对的是一个仓库，写的是另一个 |
| 运行时只由调用方的 `PYTHONPATH` 给出时，终态工具接受「没启用」和「跳过」，不接受「可以写」 | 平铺安装没有自带的运行时，照旧能用，但不能据此写终态 |
| `--target-ref` 所在的远端要指向同一个仓库 | 否则主干可以取自别的仓库 |

### 拿不准的地方

1. 站点配置里没有登记的项目，追加入口仍能写记录，没有地址可比。正式结论要求登记，所以不会直接放行。要不要改成没登记就不收，约定没有写。
2. 测试配置配上正式的加封密钥，这次只拦写进正式库，没有拦密钥。密钥只有保管账户读得到，归平台 #479 的安装规定。
3. 自己声明来源的项目，读取入口是项目检出里的 `aisoft-access`，这是 #434 的设计，本轮只固定了站点来源。
4. 主机的别名认不出来，例如远端写成 IP 地址。登记的项目名和仓库名相同时会停下。不同时，自己声明来源的项目会被当成没有登记。

## 整票-2 的返修

- 返修方会话 `20c220d0-0bbc-4cf6-b9cb-b24ec38eb239`，由总控派出。接管时 HEAD 是 `6b17f9dfd4f1c7386861efa42855e0b10185a367`，工作树干净，Spec 的摘要和批准的相同。型号和强度从会话记录读回，是 Opus 5.6 / high。
- 审查方确认五处解决、七处还有缺口。七处都采纳，另加总控定的主机别名一条。约定、技能、Spec 和 Plan 没有动。
- 代码截止在 `75c1d551cd2b6d42505815325c0398162660df65`，之后只改本记录。使用包单独撤回、单独重发一次，摘要是 `93d787d88e57858bf696a99bcc8e308bed186a9d096ddab910198b278dcb98ff`，40 个旧版本的记录和 `change_base` 相同。
- Python 用例先写，放进受审代码的副本里看到失败以后才改。B12 的新参数旧代码不认识，在副本里让它收下但不用，这样看到的是断言失败。
- 终态工具的 Shell 用例在改完以后写。拿受审的工具跑，停在第一句新断言，即没有把项目告诉核对程序。B11 在受审的工具里没有任何对站点目录的检查，旧用例本身就断言它会写。

### 八处

| 编号 | 怎么复现的 | 怎么改的 | 证明它的用例 |
|---|---|---|---|
| B1 | 用 `--site` 指向测试库，加封密钥用正式的那把，追加成功 | 用了测试配置的追加，先用这把密钥签一段固定内容，正式名单认得就拒绝，正式配置在却读不到也拒绝。换一把密钥写的记录搬进正式库，读出来是 `SIGNATURE_INVALID` | S14 `test_what_was_sealed_for_a_test_stays_diagnostic_in_the_installed_store` |
| B3 | 批准 B 换了 Spec 摘要或缩小范围，接受，批准 C 恢复。看结果没有原因码，合并后报 `CONTRACT_CHANGED` 或 `PATH_OUTSIDE_GRANT` | `lapsed` 拿到候选最终提交里的合同和候选改过的文件，和接受当时的批准比。两个时点都报 `DECISION_STALE` | S39 `test_accepted_under_an_approval_that_does_not_cover_the_candidate`，重新接受仍算数见 `test_an_acceptance_that_still_counts` |
| B4 | 六种创建记录都没有原因码：别的会话复用编号又没有完成、都缺编号、先完成后开始、换会话完成、完成两次、用了推送的编号 | 按编号分组，每组正好是同一会话的一次开始和之后的一次完成，而且给出这个 PR 编号。编号也不能和别的步骤共用 | S39 `test_creations_that_do_not_pair_up` |
| B8 | 清单里同一个检查名写两次，仍被采用 | 有重复项就不采用 | S34 `test_manual_evidence_has_to_be_what_the_project_registers` |
| B10 | 域用户名写法的位置能入库，`show` 和原因说明里带出密码 | 带反斜杠的位置和 PR 地址拒绝入库。旧记录里的只显示「里面有不能显示的内容」。控制字符本来就被类型表拒绝，补了用例 | S16 `test_a_place_that_can_be_read_in_two_ways_is_turned_away`、`test_an_old_record_with_a_backslash_in_a_place_shows_nothing_of_it`，S38 `test_a_place_with_a_backslash_is_not_shown_at_all` |
| B11 | 见上面第五点 | 调用方给出的运行时说 `none`，而站点配置目录在，就跳过，原因 `acceptance-records-unavailable`。目录查不了也算在 | `test-mark-completed-issues.sh`：目录在、上级目录进不去、是断掉的链接，三种都跳过。目录不在时照旧写 |
| B12 | 地址一致，要写的项目是已启用的 `site-b`，核对的是没启用的项目，答案是 `none` | 加参数 `--writes-project`，在判断有没有登记之前比较。两者不同而其中一个已启用，或者没说明，就跳过 | S37 `test_the_label_would_be_written_for_another_project`，S35 `test_a_project_that_declares_itself_is_written_by_its_repository`，`test-mark-completed-issues.sh` 两句 |
| 主机别名 | 站点登记里换一个主机名和项目名，同一个 owner 和仓库被当成没登记 | 读取、核对、追加和终态都停下，说明核对不了是不是同一个仓库。写标签的目标也这样比 | S15 `test_the_same_owner_and_name_on_another_host_is_not_a_project_of_its_own`，S37 `test_the_same_repository_name_on_another_host_stops`、`test_another_repository_with_the_same_name_stops` |

原有用例的预期改了两条，都是 B3 的后果。批准从一开始就不含候选的合同或文件时，看结果除了 `CONTRACT_CHANGED` 或 `PATH_OUTSIDE_GRANT`，还报 `DECISION_STALE`。开始前的核对没有变。
另有一条 B1 上一轮的用例，测试配置和正式配置原来共用一把加封密钥，改成各用一把。

### 反向证明和重跑

在 `75c1d551` 的 `git archive` 副本里每次只去掉一处，跑 `tests.test_acceptance_records` 和 `tests.test_independent_acceptance` 共 407 项。预期先写进脚本再跑，失守的和写下的完全相同，其余全过。

| 编号 | 去掉的规则 | 变红的用例 | 断言，最多列两条 |
|---|---|---|---|
| B1 | 测试配置的追加核对加封密钥 | `test_what_was_sealed_for_a_test_stays_diagnostic_in_the_installed_store` | `0 != 2` |
| B3 | 接受当时的批准和候选的合同、文件比 | `test_accepted_under_an_approval_that_does_not_cover_the_candidate`、`test_a_contract_that_changed_after_the_approval`、`test_a_narrower_approval_covers_no_file_outside_it` | `([], ['CONTRACT_CHANGED']) != (['DECISION_STALE'], ['CONTRACT_CHANGED', 'DECISION_STALE'])`<br>`['PATH_OUTSIDE_GRANT'] != ['DECISION_STALE', 'PATH_OUTSIDE_GRANT']` |
| B4 | 按编号逐次核对，换回原来的集合比较 | `test_creations_that_do_not_pair_up` | `([], []) != (['PR_UNPROVEN'], ['PR_UNPROVEN'])` |
| B8 | 检查名不许重复 | `test_manual_evidence_has_to_be_what_the_project_registers` | `{'checks': ['ci / verify', 'ci / lint', 'ci / verify'], ...} is not None` |
| B10 | 带反斜杠的位置整个不给 | `test_a_place_that_can_be_read_in_two_ways_is_turned_away`、`test_an_old_record_with_a_backslash_in_a_place_shows_nothing_of_it`、`test_a_place_with_a_backslash_is_not_shown_at_all` | `InputError not raised`<br>`'hunter2' unexpectedly found in` |
| B12 | 要写的项目和核对的项目比 | `test_the_label_would_be_written_for_another_project`、`test_a_project_that_declares_itself_is_written_by_its_repository` | `('none', None) != ('skip', 'acceptance-records-unavailable')`<br>`('complete', 'acceptance-accepted') != ('skip', 'acceptance-records-unavailable')` |
| 主机别名 | owner 和仓库名相同就停，登记和写入目标两处 | `test_the_same_owner_and_name_on_another_host_is_not_a_project_of_its_own`、`test_the_same_repository_name_on_another_host_stops`、`test_another_repository_with_the_same_name_stops` | `InputError not raised`<br>`('none', None) != ('skip', 'acceptance-records-unavailable')` |

终态工具的 Shell 部分在同一版本的副本里跑，停点先写下。测试遇到失败就停，后面的断言没有跑到：

| 去掉的规则 | 停在哪一句 |
|---|---|
| B11 有站点目录就不采信 `none` | 目录在的那一次，`.action == "skip"` 不成立 |
| B11 目录查不了也算在，换成 `-e` 判断 | 上级目录进不去的那一次 |
| B12 把项目告诉核对程序，换成空 | `--writes-project` 后面不是 `explicit-deploy-project` |
| B12 自己声明来源的项目给出 owner 和仓库名 | `--writes-project` 后面不是 `fixtureowner/OwnRepository` |

Plan 的 M24、M25、M26 所在的函数这次也改过，在同一版本上重跑，失守的和写下的相同。M26 多一条，是这次新加的 S37 用例。其余沿用上一轮的结果。

没启用时的终态对照 52 次重跑，输出、错误、退出码和 broker 调用日志全部逐字节相同。项目入口 42 次也重跑了，差别和上一轮相同。必测命令和 smoke 的结果见「执行结果」。

### 定下的做法和拿不准的地方

1. 自己声明来源的项目，写入口不收项目编号，只认声明里的 owner 和仓库名，所以终态工具告诉核对程序的也是它。照项目编号比，站点登记名和仓库名不同的项目会一直被跳过。
2. 加封密钥按当前时间核对，和读取时的规则相同。名单里已经过期的旧公钥不算认得，用它写的新记录在正式库里本来就不成立。
3. 主机别名按最后两段比，所以协议不同，或者前面多一段路径，也停下。
4. 同时有 `CONTRACT_CHANGED` 和 `DECISION_STALE` 时，终态的原因仍写 `acceptance-declaration-changed`，和返修前一样，因为它说得更具体。两种原因都交负责人。
5. 合同读不出时，两个时点都报 `CONTRACT_CHANGED` 或 `OBJECT_MISSING`，不另报 `DECISION_STALE`。
6. 两次创建各有自己的编号、都完成、都给出同一个 PR 编号时，仍算证明了唯一，和返修前一样。

上一节「拿不准的地方」的第 2 条和第 4 条，这次由 B1 和主机别名解决。

## 限定核对的返修

同一个 Codex 会话核对了整票-2 的返修，八处里七处解决。剩下的一处和一条不阻断的边界在 `945d7cf6af99166b67a0016530191723656ce3b6` 改好，用例都先写，在 `7b6135b9` 的代码上看到失败再改。

| 编号 | 怎么复现的 | 怎么改的 | 证明它的用例 |
|---|---|---|---|
| B11 | 运行时连续返回两条 `skip`，标签写了 | 答案必须恰好是一个对象，`gate` 只能是三个值之一，说没启用时 `declared` 必须是 false。写标签之前再判断一次，只有明确是「没启用」或「可以写」才往下走 | `test-mark-completed-issues.sh`：两条 `skip`、两条 `none`、一条接一条、放在数组里、后面多出文字、`none` 又写着有声明、没写 `declared`。这几种在带自己运行时的工具上跑。平铺安装另跑两条 `skip` 和两条 `none`，有站点目录和没有的都跑。`none` 又写着有声明的，平铺安装只在没有站点目录时测了，有站点目录时没有测 |
| B1 的边界 | 正式名单里的公钥还没生效，追加成功 | 从试签的签名里取出公钥，正式名单里只要有它就拒绝，不看生效时间。过期的也一样 | S14 `test_what_was_sealed_for_a_test_stays_diagnostic_in_the_installed_store` 里新加的两种 |

反向证明，预期先写下再跑，都相符：

- B11 两层都去掉，停在两条 `skip` 那一次，标签写了。
- B11 只去掉严格校验，两条 `skip` 和两条 `none` 由写入前的判断拦住，停在 `none` 又写着有声明那一次。
- B11 只去掉写入前的判断，测试全过。它是第二道，单独去掉时前一道已经拦住。
- B1 去掉名单里的查找，`tests.test_acceptance_records` 150 项里只有上面那条用例失守。

「整票-2 的返修」里「定下的做法和拿不准的地方」第 2 条说过期的旧公钥不算认得，现在改为一律拒绝。

## 整合主干

- 主干经 broker 取回，是 `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119`，#480 的合并。从 `change_base` 到它还有 #482。它们没有改路由表、本票合同和终态工具。
- 先用 `3d161e67d44ad4004042172da876c7e557c38cbc` 撤回本票没发布的 1.32.0，成员清单保留。
- 合并提交 `5b436a0d1d8ab3ce5637694446e396bda2defe29`，第一个父提交是上面这笔撤回，第二个是主干。没有冲突。文件树 `8ad7f408d7c6e00deba308bf07db890217eacf28` 和重新算出的合并树相同，没有手工改动。
- 主干占用了 1.32.0，本票顺延为 1.33.0，在 `84c7b6cb15570c23011c436ef05b593184b26f5a` 发布，摘要是 `d1700fc4f48688028cd65bfc9055a6fb7f35a71569d95ced86cd0f792a34da0e`。代码截止在这一笔，之后只改本记录和审查索引。
- 主干的 41 个旧发布记录和候选里的按原文逐字节相同，次序也相同，只多出 1.33.0。
- 相对主干的净差异 33 个文件，都在 Spec 的 `git_scope` 里，没有夹带。`git_scope` 里的 `test_session_contract.py` 没有用到。
- 样例的上游原件里写着工具版本 1.32.0，那是样例数据，核对不看它，没有改。

下面都在 `84c7b6cb` 上跑，没有设 `AISOFT_USAGE_BASELINE_REF`，基线是 `origin/main`，同时最多 4 个进程。中途电脑重启过一次。重启前已经通过的 T01、T03 其余命令、对照和一部分全量单测沿用，T02 从头重跑，剩下的全量单测和 smoke 在重启后跑，都是同一个提交：

| 命令 | 结果 |
|---|---|
| T01 的单元测试 | PASS，226 项，289 秒 |
| T02 的单元测试 | PASS，461 项，1046 秒 |
| `git diff --check` 和 `git diff --check origin/main HEAD` | PASS，0 秒 |
| `bash -n codex/tools/aisoft` | PASS，0 秒 |
| `bash -n codex/tools/mark-completed-issues.sh` | PASS，0 秒 |
| `shellcheck codex/tools/aisoft codex/tools/mark-completed-issues.sh` | PASS，0 秒 |
| `bash codex/tests/test-aisoft-entry.sh` | PASS，37 秒 |
| `bash codex/tests/test-mark-completed-issues.sh` | PASS，24 秒 |
| `bash codex/tests/test-usage-bundle.sh` | PASS，9 秒 |
| `bash codex/tools/aisoft check-change-documents` | PASS，2 秒 |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref "${AISOFT_USAGE_BASELINE_REF:-origin/main}"` | PASS，0 秒 |
| 单独的全量单测 | PASS，1450 项。两个慢模块按测试类分开跑，每项只跑一次 |
| `bash codex/tests/smoke.sh` | PASS，单测 1450 项，3578 秒 |

smoke 的 3578 秒不能当成代码的耗时。系统电源日志显示，这段时间里电脑睡眠合计约 2807 秒，醒着约 771 秒，OrbStack 同时占着大量 CPU。T02 比整合前慢，也是在同样的负载下跑的。整合后的耗时没有另外在空闲时量过。

没启用时的对照，基准换成主干的导出：

- 终态工具：主干没有改过它和它读的文件。这次返修改过它，所以重跑，52 次的输出、错误、退出码和 broker 调用日志全部逐字节相同。
- 项目入口：主干改过项目检查和架构检查，所以也重跑。42 次里 34 次逐字节相同，6 次只差版本号、摘要或提交号。剩下的是 `--help` 多出的 `acceptance` 一段，和坏项目堆栈里 `cli.py` 的行号，和整合前一样。

### 一处偏离

Plan 要求三张票和整批审核都通过以后再整合。整票-2 后的限定核对结论是 FAIL。剩下的一处改完以后没有单独再审，就整合了主干，由整合核对一起看。核对结果是改对了。
总控说明，2026-12-25 08:21 已把这个安排告诉负责人并请他确认。09:47 总控又问：「要我提交 #478 的 PR，等它合并后再提交 #485 的 PR 吗？#478 最后改的一处是整合主干以后才核对的，和计划写的先后不同，请一并认可。」
负责人 2026-12-25 10:20 在项目线程答复「按你的建议办」，同意这个先后安排。

## 交 PR 前的实跑

2026-12-25 09:38 到 09:41，Codex（gpt-6.3-astra / high，Herdr t1pn）和 Claude（claude-sonnet-5-6 / high，关掉自动记忆，Herdr t1pp）各一个新会话，在 `194e1337` 导出的使用包 1.33.0 空项目里跑。只看项目自带的说明，不看本票资料、测试和源码。会话由总控派出，结果按总控的任务书登记。

- 两边都从入口文件找到了约定。
- 四类样例的 `ready` 和 `result` 共八次、`normal` 的 `show` 两次、没启用的票一次，都没有报错。
- 四类的结论和主要原因码，两边都说对。都知道样例是诊断，不能签收。也都知道没启用的票照原流程走。

两边提出的改进不影响本票合同，留给后面的批次：

- 样例的 `ready` 只看交验前的记录，却没有说明，容易和 `show` 对不上。
- `show` 不提示那次运行已经不是当前版本。
- 推送证明不全时写着「由 developer 补」，可能被理解成重推。约定说的是停下。
- 约定里没有解释 `site-source` 是什么。
- `ready` 里的「现在能签收」容易和「能不能开始验收」混淆。
- `--help` 正常打印，却退出 64。改动前就这样。

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude | Codex（gpt-6.3-astra / high，只读） | `4860c6867ae1972eca63e4fbe56a44dc7fb534a7`，草稿副本里的提交 | FAIL | 8 项阻断、6 项重要、2 项小问题，全部采纳，处置见下表 |
| 方案-2 | Claude | Codex（gpt-6.3-astra / high，只读） | `d2e6e95af6a3474553c8c284c69301de3eb2a238`，草稿副本里的提交 | FAIL | 第 1 轮的 16 项里 9 项已解决、7 项部分解决。剩 5 组要在开工前写清，另有措辞和样例建议，处置见第二张表。达到两轮上限，交负责人在确认点 1 裁决 |
| 方案-2 后的限定核对 | Claude | Codex（gpt-6.3-astra / high，只读，新会话） | `694a1c48b86510a28db5fc087202a6da2c4976b6`，草稿副本里的提交 | FAIL | 只核对第 2 轮之后的改动，负责人 2026-12-24 18:14 同意加这一次。B3、B5 已解决，另有 4 处开工前要改，处置见第三张表 |
| 限定核对的复核 | Claude | Codex（gpt-6.3-astra / high，只读，同一会话） | `321a2122e081bb9d5220641e33177f239b1aab66`，草稿副本里的提交 | PASS | 只确认上面几处改没改对。全部改对，没有带出新的矛盾。Spec 和 Plan 之后没有再改 |
| G0 规则文字 | Claude | Codex（gpt-6.3-astra / high，只读） | `fcb8efddf5ee0cd33b484da1d0be5b075232e258` | PASS-WITH-NITS | 没有阻断。十二处措辞意见采纳十一处，另写定时间格式，并把加封限定在正式记录。不采纳一处：兼容表不写「用真实旧回执验证」，那是本票的验证要求，已在 Spec 第 12 节和 S37 |
| G0 规则文字的复核 | Claude | Codex（gpt-6.3-astra / high，只读，同一会话） | `73c08049d5b06e685a76d0b2bddaf6b8c8a9616f` | PASS | 只核对第二笔改动。都改到位，更早的规则没有删改 |
| 代码-1 | Claude | Codex（gpt-6.3-astra / high，只读） | `2086568f72cf27c684c1f1cb797e971c0214eff9` | FAIL | T01，三个轴都没过。八处阻断、四条非阻断，全部采纳，处置见「代码-1 的处置」 |
| 代码-2 | Claude | Codex（gpt-6.3-astra / high，只读，同一会话） | `1a58d896462b2cb84cceaef1233823f5469d08ec` | FAIL | T01 返修。B2、B4、B6、B7 已解决，B1、B3、B5、B8 还有缺口，另有一条非阻断。两处偏离返修单的做法审查方同意。全部采纳，处置见「代码-2 的处置」。两轮用完，之后做了一次限定核对 |
| 代码-3（限定核对） | Claude | Codex（gpt-6.3-astra / high，只读，Herdr t1nv） | `8f9226b619f3ef1f2673ad33a739fad91aa45548` | FAIL | 只核对代码-2 的返修。B1、B3、B5、B8 和非阻断那条都已解决。新增一处阻断：用测试登记的追加，换一个配置目录仍能写进正式记录库。采纳，处置见「代码-3 的处置」。这一处放到整张票审查里一起核对，不再单独审 |
| S40 冷读 | Claude | Codex（gpt-6.3-astra / high，只读）和 Claude（claude-sonnet-5-6 / high，关掉自动记忆）各一个没有上下文的新会话 | 只有约定和四类样例，都是返修之前的版本 | PASS | 只给约定和四类样例，不算代码审查。两家都说对结论和主要原因，也都指出样例时间矛盾、错版的结论会误导、约定几处没写清，都已改 |
| 整票-1 | Claude | Codex（gpt-6.3-astra / xhigh，只读，Herdr t1pb） | `ee9c84eae2439a1339c879cbf6081ab411c5f9ee` | FAIL | `change_base` 到 HEAD 整张票，合同、规范和安全三个方面都没过。十二处阻断、三条非阻断，全部采纳，处置见「整票-1 的返修」。五处拿不准的地方审查方和总控意见一致，不用动 |
| 整票-2 | Claude | Codex（gpt-6.3-astra / xhigh，只读，Herdr t1pg） | `6b17f9dfd4f1c7386861efa42855e0b10185a367` | FAIL | 只看修复。十二处阻断里五处解决，七处还有缺口，全部采纳，处置见「整票-2 的返修」。换了会话，因为上一个会话压缩过上下文，审核工具不让续派 |
| 整票-2 后的限定核对 | Claude | Codex（gpt-6.3-astra / xhigh，只读，同一会话 Herdr t1pg） | `7b6135b92192219385034a68880fb7555cf42113` | FAIL | 只核对整票-2 的返修。八处里七处解决，B11 还有一条路：调用方的运行时连续返回两条 JSON，仍会写标签。另有一条不阻断的 B1 边界。都已改，处置见「限定核对的返修」 |
| 整合核对 | Claude | Codex（gpt-6.3-astra / high，只读，新会话 Herdr t1pm） | `194e13379fa5abfc44ff5736ad266fff33d6e14c` | FAIL | 代码、合并树、净差异和使用包都通过，代码没有要改的。三处是记录和程序问题：T03 回执里文档检查的数字没有跟着整合更新，已由 220 改为 222；B11 的测试范围写宽了，已写准，没有补测试；整合前没有整批审核通过的依据，已写进「一处偏离」，负责人之后已经同意 |
| 记录核对 | Claude | Codex（gpt-6.3-astra / high，只读，同一会话 Herdr t1pm） | `a1464f18532eec6722f1b9cd961ab200b6461ae7` | PASS | 只核对记录。整合核对指出的三处都已改准或照实登记，审查索引一致 |

方案阶段四次的型号、强度和只读权限，都由共用审核工具从审查会话的原始记录读回，与要求一致。原文 SHA-256 依次是 `b90f3054b9ab5d23eb0598ea7e804584e699ca22a5e04eb33e3fdc8b1b42b29b`、`cd1e368848bcbcfe2626b59ba4adaca5accfb550dbfd11fe0665b97cf5496583`、`c47ef5d73aee54c5ad8aa9c92b0c498d74c86dc9f737553cad94fad392f9fde6` 和 `4ee50a5c2b60e1f215fd9784ecf9b08fe358ba668e30475fc08aa544d4b0d6fe`。

G0 两次的原文 SHA-256 依次是 `f7740bfd7793a80e539aae2a30fee262d98d4d40741393b5f5f43be2c18ea781` 和 `1e2f3108a1f04ac9ea1a93d0c409b7e3040bfe437f0275365e6d9ba39f407c93`。型号、强度和只读权限从审查会话的原始记录读回，和要求一致。

代码-1 的原文 SHA-256 是 `bfcb6f661b0ef612122a03890043b856264e404b73288c59d6651ed5c81ade8c`。型号、强度和只读权限按总控的返修单登记。
代码-2 的原文 SHA-256 是 `17bee7111b93fe241264b6531331177a0d0d088d3d508175fb1576084e4e09e1`。
整票-1 的原文 SHA-256 是 `d4cc071470dcfa7e5c6269e0dd4795724320a129615a7b1291d9e8fe7ec8d5ca`，整票-2 的是 `581019a6faeac54e2f0dc9e872e461ec006c86c59220703444d02e007d7100ba`，之后限定核对的是 `5f2f02b6d5e9a4d7b55e938ebf72f12916b8bcebe619c98db91a87fea76f0992`，整合核对的是 `2416c529ce20dfd7ee30d7c4044f33a7ddfd445f4fa7235081d96173815fc937`，记录核对的是 `2f7a46cf1860798958cfb31497812bc72c660abd96753a96b772d2b47a9ab547`。型号、强度和只读权限按总控的返修单登记。

### 代码-1 的处置

八处阻断都由总控核实成立，返修单另定了矛盾记录怎么处理。每处先写会失败的测试，再改。

| 发现 | 处置 |
|---|---|
| B1 项目和分支没有完整绑定 | 采纳。项目名由现有的项目解析器按仓库的 Git 远端和登记算出，入口不再收项目参数。信封、批准和仓库合同的项目、分支不同就是 `CONTRACT_CHANGED`。负责人的批准、判据和例外同样核对三处。撤销、本人决定和处置核对登记和批准，不看仓库现在的内容，理由见「T01 里定下的做法」 |
| B2 开发侧能消掉保管账户的动作登记 | 采纳。类型表加 `RESULTS`，写明四个动作各由哪种记录了结。写入方或类型不对就拒绝入库，读取时也不算完成 |
| B3 写入前重查仍有空档 | 采纳。换引用之前重读合同和引用，最后取时间再判断，之后只剩换引用。三个同步位置各试许可到期和合同改动 |
| B4 不同内容被当成同一条 | 采纳。改为比较规范字节，找矛盾的地方一起改 |
| B5 PR 编号能在已有候选之间切换 | 采纳。第一条验收运行定下以后，引用别的 PR 的候选一律 `PR_MISMATCH` |
| B6 类型表放宽了必填内容 | 采纳。四种决定的四项都不许为空。处置必填 `original_commit`，候选标识改为可选 |
| B7 记录库边界不足 | 采纳。路径必须是单独的裸仓库，配置只认建库时自带的几项，不读也不跟随符号引用。补另一个仓库的反例 |
| B8 读不出合同时的行为和记录不符 | 采纳。真实入口报 `CONTRACT_CHANGED`，记录已更正 |
| 四条非阻断 | 采纳。拒绝 NaN 和无穷大，清单重名就拒绝，错误信息限长、去控制字符、不回显键名，原因码覆盖表改用运行结果核对 |

自查和自动安全检查另补五处，也都先有失败的测试：

- 验收运行不能引用内容互相矛盾的旧候选。
- 记录库的 `objects` 和 `refs` 不能是链接。
- 工作树里的项目声明不能给站点已登记的项目换标识，写坏了也挡不住它的记录。
- 开发侧改掉仓库里的分支名，挡不住负责人撤销。
- 记录按自己说到的提交核对合同。负责人改合同重新批准后，轮次能从新的起点打开。

### 代码-2 的处置

四处缺口都由总控核实成立。每处先写会失败的测试，在真实 Git 仓库和真实入口上看到失败，再改。

| 发现 | 处置 |
|---|---|
| B1 调用环境能换掉登记来源 | 采纳。解析项目用写死的最小环境，什么都不继承，登记只取安装位置。测试登记走 `--registry`，用了就降为诊断。当时只比较了配置目录，换一个配置目录仍能写进正式记录库，代码-3 补上。`AISOFT_ACCESS_MANIFEST`、`AISOFT_GOVERNANCE_MANIFEST`、`BASH_ENV`、`PATH`、导出的 shell 函数和 `GIT_DIR` 各一个反例 |
| B3 最后判断和换引用之间还有空档 | 采纳。换引用改用 Git 的引用事务。`prepare` 拿到锁以后，重读合同、取时间、再判断，通过才 `commit`，不通过就放弃并放锁。六个请求抢占和许可到期的样例都停在拿到锁之后、提交之前 |
| B5 能借用别的 PR 的轮次，后来的同标识候选能改编号 | 采纳。轮次和候选的 PR 不同就是 `PR_MISMATCH`。编号只看第一条验收运行之前登记的那一份，矛盾照旧报出来并停下四个动作 |
| B8 批准和例外看错提交 | 采纳。批准只看当前提交，例外只看自己写的 `final_commit`，读不出就是 `CONTRACT_CHANGED` |
| 非阻断：嵌套预算值不合法时回显键名 | 采纳。只有取值固定的键才写进错误信息 |

### 代码-3 的处置

用了 `--registry` 的追加，不再比较配置目录，改为比较测试配置和正式配置实际指向的 `records` 和 `heads`。两两解析成真实路径，相同、互相包含、或是同一个设备和 inode，就拒绝。
测试记录库里面有链接也拒绝，否则里层的一个目录就能指进正式库。正式配置在却读不到时拒绝。主机上根本没有正式配置时，没有正式记录库可写，照常放行。
先写了 13 种反例，都看到失败再改：同一处、只有一项相同、经链接、放在里面、包在外面、里层链接、大小写不同的写法，以及正式配置损坏或缺文件。

### 第 1 轮的处置

| 发现 | 处置 | 落在哪里 |
|---|---|---|
| F01 正式结论的条件不足 | 采纳。来源资格、当前有效性和业务结论分开，正式改为四个条件 | Spec 2、13，S14 |
| F02 签名没保护顺序和时间 | 采纳。保管账户整条加封，最新位置另存，写死规范字节 | Spec 3，S05 到 S07、S16 |
| F03 授权规则不完整 | 采纳。加授权表，重查和占用在同一次更新里 | Spec 5，S04、S09 到 S12 |
| F04 声明和批准没有绑定 | 采纳。分三种情况互相核对 | Spec 1，S15 |
| F05 上游回执条件不足 | 采纳。加上游事实表，补首推核验和唯一 PR | Spec 6，S18、S19、S22 |
| F06 制品和预览证明不了 | 采纳。每个事实写明和什么比，预览改由保管账户写 | Spec 7，S24、S31 |
| F07 校准可能只是有人填写 | 采纳。冻结预期，另外观察错误，断言要有对照 | Spec 8，S26 到 S30 |
| F08 终态条件 | 采纳。分三个时点，加「合并后处置」。部署钩子的办法在第 2 轮后又改了，见下表 | Spec 9、11，S35、S36、S39 |
| F09 Plan 冻结的说法 | 采纳。冻结语义，状态照常推进，先固定起点 | Plan 基线一节 |
| F10 使用包并行发布 | 采纳。发布前可指定本票起点作基线，整合后另审 | Plan 基线一节 |
| F11 探索、保留期等要求 | 采纳。写进约定文件，执行留给后续票 | Spec 14 |
| F12 兼容组合 | 采纳。实测旧工具后改成组合矩阵 | Spec 12，S37 |
| F13 样例和反向证明的缺口 | 采纳。补到 40 个样例，反向证明也补齐 | Plan |
| F14 发布步骤 | 采纳。写明成员登记、现场读取层测试和原文比较 | Plan T03 |
| F15 型号出处 | 采纳。写明负责人原话，G0 改回 high | Plan 角色一节 |
| F16 基线和申请稿来源 | 采纳。两个基线分开写，申请稿以 R2 为准 | 本文基线一节 |

### 第 2 轮剩余发现的处置

| 发现 | 审查方的意见 | 处置 |
|---|---|---|
| B1 终态仍能绕过 | 声明消失又读不到记录库时不能当成没启用，部署钩子能绕过，合并后处置权限过宽 | 采纳。启用登记放进 root 管理的站点配置，证明不了没启用就停。会调用部署钩子的项目首版不能启用，钩子不改。处置要写明允不允许写终态。负责人 2026-12-24 18:14 同意允许，条件是由负责人签明，并注明不是验收通过 |
| B2 正式资格和保管账户、测试正例冲突 | 保管账户自己要能写，测试也要能验证正式通过 | 采纳。级别只在读取时判断。测试分内部判断、公开命令和终态工具三层 |
| B3 返修额度、验收授权和冻结不清 | 首次交验前后怎么算、验收许可、恢复条件 | 采纳。验收单列一项许可。第一条验收运行之后的新候选要引用轮次 |
| B4 制品和业务结果的比较项 | 启动时间没有可比的来源，重跑和沿用校准有歧义，例外能免什么没写，核定例外要裁决 | 采纳前三项的文字。两家都参与过时由负责人本人核定，负责人 2026-12-24 18:14 同意 |
| B5 主干中途发布会卡住 T03 | 独立核对命令仍固定用主干 | 采纳。命令改读同一个环境变量，整合按 #451 的先例写明 |
| 措辞 9 处 | 整数边界、幂等范围、位置恢复、首推有效期、CI 清单、决定前的显示、合并后的到期、内容摘要、PR 编号 | 全部采纳 |
| 样例和反向证明 12 处 | 有的反例会先被别的规则拦住，证明不了它声称的规则 | 全部采纳。反向证明拆到 26 条，每条写明应当失守的反例 |
| 文件范围 | 建议补 `02` 和接入手册 | 采纳。因为不改钩子，去掉钩子和它的测试 |
| 不同步 Verification 模板 | 理由成立，但和申请稿 R2 不同 | 负责人 2026-12-24 18:14 同意不改 |

### 限定核对发现的处置

| 发现 | 处置 |
|---|---|
| 取消启用登记可能放行在途票 | 采纳。切换之前逐票核实，证明不了就不切换。读不出登记状态时，终态工具跳过并提醒 |
| T01 要测还没交付的公开命令 | 采纳。S14 只测内部判断，公开命令的降级移到 T03 的 S34 |
| 有效例外能豁免什么没写清 | 采纳。只豁免写明的业务断言失败，用例仍要执行，原始失败保留，结论写明带了例外 |
| M6 证明不了写入前重查授权 | 采纳。S04 增加许可到期、记录库没有新增的反例，M6 单独对应它 |
| 两处非阻断文字 | 采纳。写明 #477 已合并，三项决定改为负责人已同意。另补回「签发资格」 |

## 遗留风险与未完成项

三张票都已完成。整张票审了两轮，又做了一次限定核对，剩下的一处也已返修。主干已整合到 `89565f17`，使用包顺延为 1.33.0，Codex 核对过相对主干的净差异，代码没有要改的，记录已改准。整合先后的那处偏离，负责人已经同意。确认点 2 已通过，接着提交唯一最终 PR。合并、安装和现场启用没有授权，都没有开始。

留给 T03 和启用时确认的：

- #464 实现以后，核对它写出的候选原件和进度记录能不能对应到这里的上游事实格式。对不上就停下核对接口。
- Gitea 在 PR 打开时给出的 base 提交是不是目标分支的最新提交，现场读取那一层要用真实输出确认。
- 判据的后续版本由负责人单独放宽时，核定方仍按同样的规则核对。要不要给「负责人自己改判据」另开口子，没有定。
