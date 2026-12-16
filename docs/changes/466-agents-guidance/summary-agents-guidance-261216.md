---
issue: 466
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/466
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 调整维护层常驻指令和项目发布包的指针文本，涉及 Agent 治理、平台治理和项目采用合同。
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: ''
documents:
  summary: summary-agents-guidance-261216.md
  spec: spec-agents-guidance-261216.md
  plan: plan-agents-guidance-261216.md
  verification: verification-agents-guidance-261216.md
route_provider: codex
roles:
  planner: codex
  plan_reviewer: claude
  implementer: codex
  code_reviewer: claude
route:
  process: complex-production
  tier: frontier
  effort: max
  skills: to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
depends_on: []
status: pr-open
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/467
branch: change/466-agents-guidance
created: 2026-12-16
updated: 2026-12-16
---

## 索引

- [#466](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/466) · 第一阶段精简常驻指令。审批以本页状态为准。
- [合同及两份候选全文](spec-agents-guidance-261216.md) · [实施计划](plan-agents-guidance-261216.md) · [审查与验证](verification-agents-guidance-261216.md)

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 调整维护层常驻指令和项目发布包的指针文本，涉及 Agent 治理、平台治理和项目采用合同。
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: ''
```

### 判级证据

- 维护层受 ADR 0001 D9 约束，项目模板前两节由 usage/bundle.json 以 pointer 模式分发。现行审核、判级、授权和完成标准保持不变。
- 负责人点名 Claude 审方案，依路由表绑定角色。方案评审与最终代码评审独立记录。

### 缺失的 acceptance criteria 或决策

无。等负责人审阅候选文字并决定是否启动。
