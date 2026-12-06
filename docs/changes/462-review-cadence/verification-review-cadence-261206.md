---
issue: 462
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
  - shared-core
depends_on:
  - 460
status: pending
branch: change/462-review-cadence
created: 2026-12-06
updated: 2026-12-06
---

# 代码审查按风险分档 · 验证记录

## 基线与范围

- Commit SHA：交叉审查的 exact head 记在「交叉审查」表。
- 基线：开票时 broker `git.fetch.main` 读回 `origin/main` = `0ea0126ba9adf15d80b402a810546ed89b78558f`，worktree 由它创建。#460 合并后重新 fetch，合同提交 rebase 到新 `main`，change_base 以那时读回的 SHA 为准并更新本节。
- 环境：Mac 本机，worktree `/private/tmp/issue-462-review-cadence`，branch `change/462-review-cadence`。
- 本记录负责证明的 acceptance criteria：AC-1 至 AC-9 的真实执行结果。

## 会话记录

按阶段一行，记录实际读回，不写计划值。

| 阶段 | 会话 | provider | 型号 / 推理强度（读回） | 范围或 head | 结果 |
|---|---|---|---|---|---|
| 写合同 | Claude Code `6505f88a-5c7c-4edf-88bc-d420bbb51172`（桌面会话 `local_f4b2aa1c-3370-451f-ba8c-7623bc86e857`） | claude | `claude-opus-5-5` / `xhigh`（2026-12-06 `get_session self` 读回） | change_base 起的四份映射文档 | 合同草案完成，等确认点 1 |
| 重放到 #460 之后的 `main` | 同上 | claude | NOT RUN | NOT RUN | NOT RUN |
| 治理步骤 G0 | 同上 | claude | NOT RUN | NOT RUN | NOT RUN |
| 交接 | 未开始 | 无 | 不适用 | NOT RUN | NOT RUN |
| 实现 T01–T02 | 未开始 | claude | NOT RUN | NOT RUN | NOT RUN |
| 交叉审查 | 未开始 | codex | NOT RUN | NOT RUN | NOT RUN |

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| broker `gitea.issue.create`（入口标签 `needs-analysis`） | PASS | Issue #462 已建，http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462 |
| broker `git.fetch.main` | PASS | `origin/main` = `0ea0126ba9adf15d80b402a810546ed89b78558f` |
| `codex/tools/aisoft change-name 462 review-cadence` | PASS | `change/462-review-cadence` |
| `claim-worktree --branch change/462-review-cadence --worktree /private/tmp/issue-462-review-cadence`（`AISOFT_SESSION_ID` 为写合同会话 id） | PASS | `"result": "created"`，session `6505f88a-5c7c-4edf-88bc-d420bbb51172` |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 待 G0、T02 |
| AC-2 | NOT RUN | 待 G0 |
| AC-3 | NOT RUN | 待 G0 |
| AC-4 | NOT RUN | 待 G0、交叉审查 |
| AC-5 | NOT RUN | 待 G0 |
| AC-6 | NOT RUN | 待 T01 |
| AC-7 | NOT RUN | 待 G0、T02 |
| AC-8 | NOT RUN | 待 T02 |
| AC-9 | NOT RUN | 待 G0 至 T02 |

## 交叉审查

每轮一行，`exact head` 写 40 位 SHA，实现方与审查方不能是同一提供者。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex | NOT RUN | NOT RUN | 待 T02 |

## 执行记录

`review-candidate` 从下面的围栏读整批 BASE；T01、T02 的开始回执与完成记录都追加进这一个围栏，不另起。重放到 #460 之后的 `main` 时同步更新 `change_base`。

```aisoft-execution
{
  "change_base": "0ea0126ba9adf15d80b402a810546ed89b78558f",
  "tickets": {}
}
```

## 遗留风险与未完成项

- spec「未决问题」一项等负责人在确认点 1 裁决。
- 本票在 #460 合并之前不做 G0、T01、T02。
- 安装（Mac 两侧技能重装与漂移读回）、required CI 与项目采用都不在确认点 2 之前执行，未执行一律 NOT RUN。
- 合格标准：每条 acceptance criterion 都有一条真实执行过的命令或一次真实观测支撑；不得把 NOT RUN 改写为通过。
