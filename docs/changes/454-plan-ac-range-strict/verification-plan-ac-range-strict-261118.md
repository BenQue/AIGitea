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
          "semantic_hash": "e8d30e58dbc6d586f8bc01f54230e72858b4b9cb711ee4c66be8177316390a18"
        },
        "ticket": "T01",
        "ticket_base": "efd37b2878524eaa3d6bab7c095541ac806003bc",
        "raw_plan_sha256": "e0d33f993a1742a67a90d72246920e84802a49418b84f1f6b88e72f5f6f9a92a",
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
        "derived_plan": ".superpowers/aisoft/454/issue-454-5c4496dcfe1bb0dd-e8d30e58dbc6d586.md",
        "scratch": ".superpowers/sdd/issue-454-5c4496dcfe1bb0dd-e8d30e58dbc6d586",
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
      "base": "efd37b2878524eaa3d6bab7c095541ac806003bc",
      "head": "d0474fd0f36b9507d1f1acfc4ace7f817cd049f4",
      "semantic_hash": "e8d30e58dbc6d586f8bc01f54230e72858b4b9cb711ee4c66be8177316390a18",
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
          "evidence": "2026-11-19 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, effort medium): before implementation at the new tests Ran 27 FAILED (failures=26, errors=1), all in AcceptanceRangeTests; after implementation Ran 27 OK; rerun on HEAD d0474fd0 Ran 27 OK"
        },
        {
          "command": "bash codex/tools/change-template-sync.sh --verify-digest",
          "result": "PASS",
          "evidence": "2026-11-19: --refresh-digest --today 2026-11-19 moved sha256:a411d8b8… to sha256:8f2cf3ab037fb9346eaa62c7a81d255dba8da509ad7ff6064cf05074284008c0; --verify-digest exit 0; downstream stale list (HSDB, LocalWMS) is out of scope, projects sync through bundle adoption"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify",
          "result": "PASS",
          "evidence": "2026-11-19: --release 1.25.1 --today 2026-11-19 --compatibility patch printed RELEASED 1.25.1 sha256:b8a5d3407caff4ff0cba5bda4e8369672851a4dbfe32643ae6c29d15f0788a88; --verify printed VERIFIED 1.25.1 with the same digest; release changed only usage/bundle.json"
        }
      ]
    }
  }
}
```

## 遗留风险与未完成项

- 下游项目用 1.25.0 写的 plan 未扫描。
