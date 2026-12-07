---
issue: 462
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 把代码审查从逐票改为按风险分档，开发阶段改为阶段审查，改动路由表、03 交叉审核、执行适配、会话技能与候选审查包，并随使用发布包下发给项目，属于 Agent 与平台治理、共享核心与外部契约变更，按强制 complex 处理。
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
  - shared-core
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-review-cadence-261206.md
  spec: spec-review-cadence-261206.md
  plan: plan-review-cadence-261206.md
  verification: verification-review-cadence-261206.md
route_provider: claude
route:
  process: complex-production
  tier: frontier
  effort: max
  skills: to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: '负责人 2026-12-06 在本票线程回复「按你的推荐 B，本会话的复杂程度，我认为推理强度 xhigh 是可以接受的。」，批准合同并选 B，给保留的逐票审查加第 3 轮交负责人与记录核对两条，见 spec 决策 13。路由卡各格不变，effort 仍为 max；本票各会话按 xhigh 执行，写合同会话元数据读回 model claude-opus-5-5、effort xhigh。'
depends_on:
  - 460
status: pr-open
branch: change/462-review-cadence
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/465
created: 2026-12-06
updated: 2026-12-06
---

## 索引

- Issue：[#462](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462)。状态、PR 和文档映射以 front matter 为准。
- 需求、方案决策、验收与风险见 spec；Txx 与验证计划见 plan；交叉审查与验证的真实记录见 verification。
- 前置 #460：两票都改路由表与 `03` §7，本票等 #460 合并后把合同重放到新 `main` 上再实现。
- 本票的源码使用发布包为 `1.27.0`（minor，2026-12-07 G3 之后同号重发；首发 2026-12-06）。发布说明：代码审查按风险分档：开发阶段改为阶段审查；生产阶段沿用既有路由，平台仓 complex 逐票交叉审查，项目仓 R3 按 P1 审查、R4 为 human-merge；保留的逐票审查第 3 轮仍 FAIL 交负责人并新增记录核对。发布校验与环境证据见 verification。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 把代码审查从逐票改为按风险分档，开发阶段改为阶段审查，改动路由表、03 交叉审核、执行适配、会话技能与候选审查包，并随使用发布包下发给项目，属于 Agent 与平台治理、共享核心与外部契约变更，按强制 complex 处理。
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
  - shared-core
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: '负责人 2026-12-06 在本票线程回复「按你的推荐 B，本会话的复杂程度，我认为推理强度 xhigh 是可以接受的。」，批准合同并选 B，给保留的逐票审查加第 3 轮交负责人与记录核对两条，见 spec 决策 13。路由卡各格不变，effort 仍为 max；本票各会话按 xhigh 执行，写合同会话元数据读回 model claude-opus-5-5、effort xhigh。'
```

### 判级证据

- 改的是代码审查义务何时发生、由谁做：路由表、`03` §7「交叉审核」、`execution-adapter` 与 `aisoft-platform`、`aisoft-matt-workflow`、`issue-session-flow` 三个技能都是 Agent 与平台治理文件（`agent-governance`、`platform-governance`）。
- 路由表、技能与执行适配是使用发布包成员，随发布包下发到各项目，改动即项目侧合同变化（`external-contract`），须同 PR 发新版本。
- contract_effect 取 `change`：审查义务已经存在，本票改的是它的节奏和分档；阶段审查是被推迟的那部分审查的新落点，不是新能力。
- runtime 只改 `review_candidate.py` 一处：开发阶段 complex 的候选包不再列审查轴。它是随发布包下发的共享模块（`shared-core`）。不改路由解析、route 八键与取值闭集，不涉及 schema、认证、部署或 CI 脚本。
- 交叉审查记录要写进 verification 的固定节，所以 `required_docs` 含 `verification`。

### 缺失的 acceptance criteria 或决策

- 无。确认点 1 的唯一未决项已由负责人选 B，写进 spec「已确认的决定」。
