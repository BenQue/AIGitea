---
issue: 474
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/474
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增可分发的验收诊断选项，涉及平台治理、执行技能和共享运行时。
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
  summary: summary-acceptance-evidence-check-261219.md
  spec: spec-acceptance-evidence-check-261219.md
  plan: plan-acceptance-evidence-check-261219.md
  verification: verification-acceptance-evidence-check-261219.md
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
  skills: grill-me, to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: ''
status: pr-open
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/476
depends_on: []
branch: change/474-acceptance-evidence-check
created: 2026-12-19
updated: 2026-12-19
---

# #474 · P0-3 验收证据检查与按需读取

[需求和负责人原话](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/474) · [Spec](spec-acceptance-evidence-check-261219.md) · [Plan](plan-acceptance-evidence-check-261219.md) · [验证及独立审核](verification-acceptance-evidence-check-261219.md)

SF-P0-DESIGN-261217 已完成需求讨论、取舍及分工。负责人只委托立票、正式合同及独立方案审核。四角色、实施档位和限定通信在确认点 1 一并确认。仅此文件的批准状态结合负责人直接决定授权启动。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增可分发的验收诊断选项，涉及平台治理、执行技能和共享运行时。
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
override_reason: ''
```

### 判级证据

平台维护 production，R3、D4、G1。新 CLI 能力、两份技能源和工具包影响通用工作流。既有需求讨论已明确诊断先行、四功能、两任务和原确认点。历史回放、阅读量及现场读回需 Verification。无应用部署或新增凭据操作。#464 的推送回执、#468 的主检出快进均独立，若同文件有变按 06 §1.0 核对。

### 缺失的 acceptance criteria 或决策

无范围缺项。签发启动许可前须完成预检、方案审核并向负责人列明处置，未确认不得开始。
