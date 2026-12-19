---
issue: 472
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/472
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/473
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 调整跨项目通用的任务编排、交接和归档要求，随技能发布，影响 Agent 与平台治理。
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-delivery-session-handoff-261219.md
  spec: spec-delivery-session-handoff-261219.md
  plan: plan-delivery-session-handoff-261219.md
  verification: verification-delivery-session-handoff-261219.md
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
confidence: high
override_reason: ''
status: pr-open
depends_on: []
branch: change/472-delivery-session-handoff
created: 2026-12-19
updated: 2026-12-19
---

## 索引

[平台 #472](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/472) · [Spec](spec-delivery-session-handoff-261219.md) · [Plan](plan-delivery-session-handoff-261219.md) · [Verification](verification-delivery-session-handoff-261219.md)

负责人在 SF-P0-DESIGN-261217 的指示已录入 Issue 正文「同意这份 Spec 和 Plan 讨论稿。请按一张主要 Issue 的方式正式建票，准备 P0-1 和 P0-2 合并后的正式 Spec 和 Plan，完成独立方案审核后交我确认，暂不启动实施。」按已同意讨论稿，Codex 出方案、Claude 独立审方案，拟由 Codex 实施、Claude 独立审代码。确认点 1 再确认四角色、执行档位和通信边界。授权只认本票批准状态和负责人的明确决定。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 调整跨项目通用的任务编排、交接和归档要求，随技能发布，影响 Agent 与平台治理。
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

平台仓适用 production。调整 execution-adapter、Matt 入口及 issue-session-flow，涉及任务证据、回报、归档和对项目发布的技能合同。换成任一注册项目仍成立。R3、D4，V1 不适用。真实通信和跨提供方审核须留证。无新增安全权限、运行时接口或部署。#470 为已完成样本，#468 为独立收尾议题，不改本机主线快进。

### 缺失的 acceptance criteria 或决策

无设计缺项。治理变更按 R3 采用 max，区别于原实施会话默认 high。按确认点 1 决定是否启动，未授权时不得执行或发演练消息。
