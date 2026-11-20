---
issue: 454
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/454
change_type: bugfix
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - shared-core
depends_on: []
status: pending
branch: change/454-plan-ac-range-strict
created: 2026-11-18
updated: 2026-11-18
---

# Verification

## 基线与范围

- Commit SHA: 待填写
- 基线：`origin/main` = `7ddd9b4ff252996f1cb8c1f8cb92f0dc13c9a1f7`（2026-11-18 broker `git.fetch.main` PASS 后读取）
- 环境：Mac 平台检出 `/Users/benque/MyDocs/AISoftPlatform`；change worktree `/private/tmp/issue-454-plan-ac-range-strict`
- 本记录负责证明的 acceptance criteria：AC-1–AC-5

## 改动前观测

合同期在基线 `7ddd9b4f` 上用现行正则实测（Python 3，`re.findall`）：

| 写法 | 现行解析 |
|---|---|
| `AC-1 至 AC-8` | `AC-1, AC-8` |
| `AC-1 ~ AC-8`、`AC-1～AC-8`、`AC-1..AC-8`、`AC-1 to AC-8`、`AC-1 through AC-8`、`AC-1−AC-8`、`AC-1 ‒ AC-8` | `AC-1, AC-8` |
| `AC-1–8`、`AC-1-8`、`AC-1 至 8` | `AC-1` |
| `AC-1到AC-8` | 空，报 `ticket needs explicit AC identifiers` |
| `AC-1到AC-8、AC-9` | `AC-9` |
| `AC-1和AC-2` | 空 |
| `AC-5，以及AC-7的发布部分` | `AC-5` |
| `ac-1–ac-8`、`AC1–AC8` | 空 |

`docs/changes/` 下 206 份 plan 中 11 份能被 `parse_plan` 解析；逐票检查 AC 字段，只有 #451 T02（`AC-1 至 AC-8。`）落入上表。有执行记录的 #427、#429、#430、#450、#451，其记录 AC 集合与 plan 解析结果一致；#451 只记录了 T01。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| 待执行 | NOT RUN | 待填写 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 待填写 |
| AC-2 | NOT RUN | 待填写 |
| AC-3 | NOT RUN | 待填写 |
| AC-4 | NOT RUN | 待填写 |
| AC-5 | NOT RUN | 待填写 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex | 待填写 | NOT RUN | 待填写 |

## 执行记录

### 计划修订前的历史回执（只作证据，不再用于完成校验）

- 2026-11-19 T01 首次开始：ticket_base `efd37b2878524eaa3d6bab7c095541ac806003bc`，完成 head `d0474fd0f36b9507d1f1acfc4ace7f817cd049f4`，实现为黑名单写法；三条验证命令当时均通过（27 个用例 OK、digest 通过、`VERIFIED 1.25.1 sha256:b8a5d340…`）。
- 2026-11-19 T02 首次开始：ticket_base `e773ab4ccdaa07a00fc75960a3f09176ac476688`。期间自查加固（`e81b97c9`）、Codex R1 修复（`d36c2863`）；`d36c2863` 上完整 smoke 退出 0（12 + 46 + 848 个用例 OK）。
- 2026-11-20 负责人裁决选项 A 后修订 plan（停止条件、T01 范围、T02 Expected），语义摘要随之改变；按执行适配合同，原回执不能静默沿用，T01、T02 按修订后的计划重新开始与记录。

```aisoft-execution
{
  "change_base": "7ddd9b4ff252996f1cb8c1f8cb92f0dc13c9a1f7",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 454,
          "branch": "change/454-plan-ac-range-strict",
          "owner": "183f7dd7-5a72-43b1-b398-955bc8341f01",
          "worktree": "/private/tmp/issue-454-plan-ac-range-strict",
          "provider": "claude",
          "plan_path": "docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md",
          "semantic_hash": "c2ce50954b9d972e01f5bbf9baef7da6eaff935d8d11fde07567fa26427109a9"
        },
        "ticket": "T01",
        "ticket_base": "be98c27def436e37c18c9d80195356110a00e9ce",
        "raw_plan_sha256": "6393a7335a23c9e4bc2f11056e3122f24ccc41e3c4d102f7911cc68fab8aa834",
        "scope": [
          "docs/changes/454-plan-ac-range-strict/summary-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/spec-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/verification-plan-ac-range-strict-261118.md",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "templates/docs/changes/_template/plan.md",
          "codex/config/change-template-sync.json",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/454/issue-454-5c4496dcfe1bb0dd-c2ce50954b9d972e.md",
        "scratch": ".superpowers/sdd/issue-454-5c4496dcfe1bb0dd-c2ce50954b9d972e",
        "policy_sha256": "850b91ae60b311eb6a48e52f372d0bfe1945ba60d9ff5da7bc540ff59183885d",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider",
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
      "base": "be98c27def436e37c18c9d80195356110a00e9ce",
      "head": "2f216263050b3991c8997deea58cfeb81633ddf5",
      "semantic_hash": "c2ce50954b9d972e01f5bbf9baef7da6eaff935d8d11fde07567fa26427109a9",
      "validation_sha256": "54e1106e18e5cd1183c4c26ff481307d7e77d7064b42df14df52ea574dffd0d9",
      "ac": {
        "AC-1": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS"
      },
      "checks": [
        {
          "command": "PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium per get_session): R3 tests added first: Ran 30 FAILED (failures=7, errors=2) in the new R3/duplicate-field cases; after implementation Ran 30 OK; rerun on HEAD 2f216263 Ran 30 OK"
        },
        {
          "command": "bash codex/tools/change-template-sync.sh --verify-digest",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium per get_session): --refresh-digest --today 2026-11-20 pinned sha256:17eabb7955f2362e1cbe8cff271c2c3471c447a5bf05497fa1597d3a9a6c42eb for the whitelist template line; --verify-digest exit 0 on 2f216263"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium per get_session): bundle restored from 7ddd9b4f and re-released same number: RELEASED 1.25.1 sha256:8a865a736c4d9ab3b728cb1ccb78e75b475b6935ee871cdd844cf212f20b1b17; --verify (also with --baseline-ref 7ddd9b4f) VERIFIED with the same digest"
        }
      ]
    }
  }
}
```

## 遗留风险与未完成项

- 下游项目用 1.25.0 写的 plan 未扫描。
