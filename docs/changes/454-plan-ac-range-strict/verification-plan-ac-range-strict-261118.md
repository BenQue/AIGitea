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
  "tickets": {}
}
```

## 遗留风险与未完成项

- 下游项目用 1.25.0 写的 plan 未扫描。
