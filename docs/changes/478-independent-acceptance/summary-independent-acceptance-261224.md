---
issue: 478
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/478
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增候选外验收记录、授权与证据核对能力，涉及平台治理、技能、授权规则和共享运行时。
risk_flags:
  - platform-governance
  - agent-governance
  - authorization
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-independent-acceptance-261224.md
  spec: spec-independent-acceptance-261224.md
  plan: plan-independent-acceptance-261224.md
  verification: verification-independent-acceptance-261224.md
route_provider: claude
roles:
  planner: claude
  plan_reviewer: codex
  implementer: claude
  code_reviewer: codex
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: grill-me, to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider+security
  confirm: 2
confidence: high
override_reason: effort 由 R3 的 max 改为 high。负责人 2026-12-24 原话「关于 D 点的模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」。逐票型号和强度见 Plan，T02 用 xhigh。
depends_on: []
status: pr-open
branch: change/478-independent-acceptance
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/490
created: 2026-12-24
updated: 2026-12-24
---

# #478 · 平4 独立业务验收

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/478
- 状态见 front matter `status`，PR 见 `pr_url`，文档见 `documents`。需求、范围、验收与风险只写在 [Spec](spec-independent-acceptance-261224.md)。
- 角色由负责人指派，原话在 Issue 正文。平台仓默认不绑定角色，本票按负责人明确说明绑定。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增候选外验收记录、授权与证据核对能力，涉及平台治理、技能、授权规则和共享运行时。
risk_flags:
  - platform-governance
  - agent-governance
  - authorization
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: effort 由 R3 的 max 改为 high。负责人 2026-12-24 原话「关于 D 点的模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」。逐票型号和强度见 Plan，T02 用 xhigh。
```

### 判级证据

- 新增能力，影响两端技能、使用包和终态工具，命中 R3、S1、G1，文档义务 D4。
- 需求讨论在平4 收口讨论稿和申请稿里完成，以申请稿 R2 为准，负责人 2026-12-24 两次确认。
- 改动前后对照、反向证明和隔离导出只能一次性观测，需要 Verification。

### 缺失的 acceptance criteria 或决策

- 无。
