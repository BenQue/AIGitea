---
issue: 486
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
confidence: high
depends_on: []
git_scope:
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 04-Agent编排与定时任务.md
  - 08-双工具共存与实施.md
  - AGENTS.md
  - GLOSSARY.md
  - README.md
  - skills/aisoft-platform/SKILL.md
  - skills/aisoft-platform/references/route-policy.md
  - skills/aisoft-platform/references/execution-adapter.md
  - skills/aisoft-platform/references/greenfield-planning.md
  - skills/aisoft-platform/references/onboarding-runbook.md
  - skills/aisoft-platform/references/project-align.md
  - skills/aisoft-matt-workflow/SKILL.md
  - skills/issue-session-flow/SKILL.md
  - skills/gitea-analyze-change/SKILL.md
  - skills/gitea-spec-plan/SKILL.md
  - skills/gitea-development-loop/SKILL.md
  - skills/gitea-implement-change/SKILL.md
  - templates/project/AGENTS.md
  - usage/CONTRACT.md
  - usage/USER-GUIDE.md
  - usage/bundle.json
  - codex/policy-history/manifest.json
  - codex/policy-history/69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c/route-policy.md
  - codex/runtime/aisoft_loop/route_policy.py
  - codex/runtime/aisoft_loop/classification.py
  - codex/runtime/aisoft_loop/contract.py
  - codex/runtime/aisoft_loop/ticket_execution.py
  - codex/runtime/aisoft_loop/acceptance_evidence.py
  - codex/runtime/aisoft_loop/review_candidate.py
  - codex/runtime/tests/test_policy_history.py
  - codex/runtime/tests/test_route_policy.py
  - codex/runtime/tests/test_change_control.py
  - codex/runtime/tests/test_classification.py
  - codex/runtime/tests/test_contract.py
  - codex/runtime/tests/test_required_documents.py
  - codex/runtime/tests/test_ticket_execution.py
  - codex/runtime/tests/test_acceptance_evidence.py
  - codex/runtime/tests/test_review_candidate.py
  - codex/runtime/tests/test_session_contract.py
  - codex/runtime/tests/project_source_fixture.py
  - docs/governance/review-evidence-index.md
  - docs/changes/486-prod-small-plan/summary-prod-small-plan-261224.md
  - docs/changes/486-prod-small-plan/spec-prod-small-plan-261224.md
  - docs/changes/486-prod-small-plan/plan-prod-small-plan-261224.md
  - docs/changes/486-prod-small-plan/verification-prod-small-plan-261224.md
branch: change/486-prod-small-plan
created: 2026-12-24
updated: 2026-12-24
---

# #486 · 生产项目的小改动也要先批准 Plan 才能开工

[需求](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486) · [Plan](plan-prod-small-plan-261224.md) · [判级](summary-prod-small-plan-261224.md) · [验证与审查](verification-prod-small-plan-261224.md)

## 目标与原因

负责人 2026-12-18 的原话：「生产每个问题单独立 Issue，先批准 Spec 和 Plan 才能开发。生产 small 的现行规则差异另列治1。」

现行路由表的 D5 不分阶段，small 一律免 Plan。所以生产项目的小改动不写 Plan 也能开工。NewEMaint 已经在生产上，2026-11-01 到 12-11 的 24 项变更里，有 7 项是没有 Plan 的 small。

本票让生产的 small 也先批准 Plan 再开工。开发阶段的 small 不变。

## 方案与决策

| 决定 | 理由 |
|---|---|
| 生产 small 写简版 Spec 加 Plan，不写完整版 Spec | 完整版只多两节：接口、数据与兼容，和未决问题。small 按定义不碰接口和数据，有未决问题就不算 small，这两节只会写「无」。规划稿写过「完整 Spec」，这里按负责人原话「Spec 和 Plan」落地 |
| Plan 沿用现有模板，一张 Ticket 就够，模板要求的字段都要填 | 不为 small 另造一种格式 |
| 生产 small 用 `prepare-ticket` 开工 | 它已经会核对 Issue 开着、合同已批准、写者和范围，不用另写一套开工检查 |
| 不增加审查轮次 | small 的审查方式不变，仍然由人审核合并。`review-candidate` 对生产 small 默认不列审查轴，合同写明要 `code-review` 的照列 |
| 旧合同不追溯，只看字段：已批准、`required_docs` 里没有 Plan 的，照旧按 Spec 做完 | 平台没有能核实的批准时间。和 #444 的做法相同，新票由确认点 1 的文档预检拦在批准之前 |
| 先单独提交规则文字，再由新会话改读表的代码并归档，都在首张开始回执之前 | 平台规定治理文字单独提交后停下，新会话重读再改代码。读表的代码把每行条件写死了，所以这两步之间，读路由表的命令都会拒绝，首张回执要等第二步做完 |

## 范围与非范围

| 文件 | 变化 |
|---|---|
| `route-policy.md` | 「文档义务」的 D5 限定为开发阶段，新增 D6：生产的 small 写简版 Spec 和 Plan |
| `route_policy.py` 等六个运行时文件 | 认得新的一行，生产 small 有 Plan 时能走 `prepare-ticket`，候选包默认没有审查轴，旧合同照常 |
| 分册、技能、模板、使用合同和指南 | 凡是写「small 不写 plan」的地方，都写清只指开发阶段 |
| `codex/policy-history/` | 按 #482 的规定归档新的路由表 |
| 测试、`usage/bundle.json` | 覆盖正例、反例和旧合同，发布使用包 |

不在本票：

- 不改 small 的判定条件，不改推导表 R1 到 R5 和细化规则，不改确认次数。
- 不改开发阶段的 small 和 complex。
- 不改模型选型。档位和强度照现行八键。
- 不改任何项目仓库。项目升级使用包以后才按新规则走，由项目自己决定。
- 不回填、不改写已有的变更文档。

## 接口、数据与兼容性影响

### 1 文档义务

| 行 | 命中 | spec | plan |
|---|---|---|---|
| D5 | R5 且 `change_control: development` | `lite` | `none` |
| D6 | R5 | `lite` | `required` |

自上而下取第一行，所以没有声明阶段的项目落在 D6，和它按生产处理一致。D1 到 D4 不变。`resolve-route` 的输出里，生产 small 的 `documents.row` 由 `D5` 变成 `D6`，`plan` 变成 `required`，`required_docs` 多出 `plan`。`classify` 的文档预检按 D6 检查。路由卡的八个键一个都不变。

### 2 从批准到开工

| 情况 | 结果 |
|---|---|
| 生产 small，合同还没批准，没有声明 Plan | 文档预检报缺 Plan，写明 D6，不能进确认点 1。`prepare-ticket` 照旧先说没有批准 |
| 声明了 Plan，文件不存在 | 文档预检报缺口 |
| Plan 没有 Ticket 图，或者字段不合模板 | `prepare-ticket` 拒绝，和 complex 现在一样 |
| Plan 齐备，合同没有批准，或者 Issue 已关闭、标签不是 `approved` | `prepare-ticket` 拒绝 |
| 都齐备 | `prepare-ticket` 给出开始回执，按 Plan 的 Ticket 做 |
| 已批准、`required_docs` 里没有 Plan 的旧合同 | `prepare-ticket` 说明这是旧合同，按 Spec 直接做。读合同、证据检查和文档检查照常，不报缺 Plan |
| 开发阶段的 small | 和现在完全一样，包括 `prepare-ticket` 的拒绝说法 |

检查的先后不变，先查批准，再查 Plan。Plan 里的 Issue 号不另外核对，complex 现在也没有这项检查。

生产 small 只有一张 Ticket 时，它就是末票。开始回执和结果记在 Verification，没有声明 Verification 就记在 Summary。Plan 里不放回执，工具不从那里读。提交 PR 前仍然有第二次确认。

### 3 阶段切换

开发阶段批准的合同，路由卡写的是一次确认。项目切到生产以后，工具重新算出两次确认，和卡上不同，照现行规则拒绝，直到负责人重新确认。

例外是只有 `confirm` 不同、`override_reason` 又点名了它的 small 卡，那是负责人当时的决定，工具照旧放行。别的字段不同的，仍然逐项核对。开发阶段的 complex 换成生产后，`process` 等字段也不同，所以不在例外里。切换阶段时，放行的卡由负责人逐张决定要不要保留。本票用测试钉住这两种情况，不改行为。

### 4 归档和在途的票

- 改路由表要归档新内容。规则文字、读表的代码、归档各一笔提交。归档的 `source_commit` 写第二笔，从那里读出的就是新表，登记的解释代码也认得它。写成第一笔，登记的会是读不了新表的旧代码。
- 归档目录以新路由表的摘要命名，所以新文字现在就定死，写在 Plan 的补丁里。应用以后的 SHA-256 是 `69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c`，不符就停。
- 执行票的开始回执绑定了路由表的摘要。本票合并时，别的票不能正拿着旧回执。现在拿着旧摘要的有 #478、#480 和 #483，都合并以后本票才能合，#464 等本票合并以后再开工。合并前重新盘点一次，从盘点到合并之间不开新票。

没有数据迁移。

## Acceptance criteria

- [ ] AC-1：生产 small 的 `resolve-route` 读回 `row: D6`、`spec: lite`、`plan: required`，`required_docs` 有 `plan`。没有声明阶段的项目结果相同。
- [ ] AC-2：确认点 1 的文档预检对没有声明 Plan 的新生产 small 报缺 Plan 并写明 D6，声明了但文件缺失也报。补齐后是 OK。
- [ ] AC-3：`prepare-ticket` 按第 2 节的表放行或拒绝，每种拒绝都说明原因。没有 Verification 时回执记在 Summary，中断后能接着做。候选包默认没有审查轴。
- [ ] AC-4：旧合同按字段认出，能照原来的办法做完，读合同、文档检查和单票证据检查都不报缺 Plan。仓库里已有的全部变更文档检查仍是 0 个缺口。
- [ ] AC-5：开发阶段 small 的 `resolve-route`、`classify`、文档预检和 `prepare-ticket`，输出和退出码跟改动前逐字节相同，只有路由表的摘要和路径可以不同。
- [ ] AC-6：开发阶段批准、没有写明覆盖 `confirm` 的合同，在项目切到生产以后不能带着一次确认继续。只有 `confirm` 不同又写明覆盖的 small 卡照旧放行，测试写清这是例外。
- [ ] AC-7：`git_scope` 里现行的分册、技能、模板、使用合同和指南，不再有不分阶段的「small 不写 plan」。历史说明和归档不算。`USER-GUIDE.md` 里「差异待治1处理」的说明改成现行规则。
- [ ] AC-8：新路由表已归档并登记，原有的归档一字不动。
- [ ] AC-9：使用包发布新的 minor 版本，已发布的版本不变。全量测试和 smoke 通过。

## 风险与回滚约束

| 风险 | 处理 |
|---|---|
| 生产的急修多一份 Plan，变慢 | 一张 Ticket 的 Plan 只写做什么、怎么验证。立即止血照现有的运维流程走，不经过这条路径 |
| 有人先把合同改成已批准，绕过缺 Plan | 只看字段认不出来，和 #444 一样。确认点 1 必须先看文档预检，流程和技能都写明 |
| 路由表变化让在途的票接不上 | 按第 4 节的顺序合并，合并前盘点 |
| 项目升级后，手上没做完的生产 small | 按旧合同处理，不受影响 |

回滚是退回本次合并，重新发布下一个使用包，并归档退回后的路由表。已经按新规则写的 Plan 在旧规则下只是多出来的文档，不挡路。

## 未决问题

无。
