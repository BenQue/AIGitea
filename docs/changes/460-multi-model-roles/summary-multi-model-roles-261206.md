---
issue: 460
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/460
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增按 Issue 绑定的四个角色与确认点 1 之前的方案审查，改动路由表、会话技能、change 模板、03 交叉审核与 summary 解析校验，属于 Agent 与平台治理、共享核心与外部契约变更，按强制 complex 处理。
risk_flags:
  - agent-governance
  - platform-governance
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-multi-model-roles-261206.md
  spec: spec-multi-model-roles-261206.md
  plan: plan-multi-model-roles-261206.md
  verification: verification-multi-model-roles-261206.md
route_provider: codex
roles:
  planner: claude
  plan_reviewer: codex
  implementer: codex
  code_reviewer: claude
route:
  process: complex-production
  tier: frontier
  effort: max
  skills: grill-me, to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: '负责人 2026-12-06 在本票线程回复「按你的推荐 A」，批准修订后的合同并启动实施，同时裁决第 2 轮方案审查之后未经复审的 5 条修订。路由卡各格不变，effort 仍为 max。执行强度按负责人 Q4 答复：治理步骤 G0 与实现由 Codex gpt-6.2-astra 以 xhigh 执行，审代码另开只读 Claude Opus 5.5 以 high 执行；出方案会话元数据读回 model claude-opus-5-5、effort max。'
depends_on: []
status: pr-open
branch: change/460-multi-model-roles
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/463
created: 2026-12-06
updated: 2026-12-06
---

## 索引

- Issue：[#460](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/460)。状态、PR 和文档映射以 front matter 为准。
- 需求、方案决策、试跑编排、验收与风险见 spec；Txx 与验证计划见 plan；方案审查、实现与代码审查的真实记录见 verification。
- 本票自身就是首次试跑：Claude 出方案，Codex 只读审方案，负责人批准后 Codex 接手实现与测试，另开 Claude 只读会话审代码。

- 本票的源码使用发布包为 `1.26.0`（minor，2026-12-06）。发布校验与环境证据见 verification。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增按 Issue 绑定的四个角色与确认点 1 之前的方案审查，改动路由表、会话技能、change 模板、03 交叉审核与 summary 解析校验，属于 Agent 与平台治理、共享核心与外部契约变更，按强制 complex 处理。
risk_flags:
  - agent-governance
  - platform-governance
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: '负责人 2026-12-06 在本票线程回复「按你的推荐 A」，批准修订后的合同并启动实施，同时裁决第 2 轮方案审查之后未经复审的 5 条修订。路由卡各格不变，effort 仍为 max。执行强度按负责人 Q4 答复：治理步骤 G0 与实现由 Codex gpt-6.2-astra 以 xhigh 执行，审代码另开只读 Claude Opus 5.5 以 high 执行；出方案会话元数据读回 model claude-opus-5-5、effort max。'
```

### 判级证据

- 需求是新增能力：summary 新增可选的 `roles` 映射与校验，确认点 1 之前新增方案审查步骤，`contract_effect: add`，命中路由细化规则 G1，路由前面加 `grill-me`（Q1–Q5 即这一步，负责人已于 2026-12-06 答复）。
- 改动落在 `route-policy.md`、`issue-session-flow`、`aisoft-platform` 技能与 `03` 交叉审核节，属于 Agent 行为与平台治理文件，按 AGENTS.md 强制 complex。
- `contract.py` 与 `route_policy.py` 是随使用发布包分发给所有项目的共享 runtime（shared-core）；summary front matter 格式与 change 模板是项目采用的外部契约（external-contract）。
- 平台仓 `change_control` 为 production，含高风险 flag，命中推导表 R3 与文档义务 D4。实现方 provider 为 codex，`resolve_route` 读回 R3、G1 与上面的路由卡。
- 声明 `verification`：方案审查与代码审查由不同模型给出，本票还要记录各阶段的实际型号、推理强度与轮次，这些证据不能由 diff review 与 required CI 重放。

### 缺失的 acceptance criteria 或决策

- 无。Q1–Q5 与适用范围补充已由负责人在 2026-12-06 答复，定案见 spec「已确认的决定」：方案审查只在 complex 做（校验第 9 条）；角色绑定只用于开发阶段项目的开发类 Issue，已发布项目与日常运维默认不绑定，负责人明确说明时可以指派；本票是负责人明确要求的首次试跑。
