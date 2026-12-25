---
issue: 486
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 改生产 small 的文档义务和开工核对，涉及平台治理、共享运行时和随包分发的规则。
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-prod-small-plan-261224.md
  spec: spec-prod-small-plan-261224.md
  plan: plan-prod-small-plan-261224.md
  verification: verification-prod-small-plan-261224.md
route_provider: claude
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: effort 由 R3 的 max 改为 high。负责人 2026-12-24 原话「关于 D 点的模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」。
depends_on: []
status: pr-open
branch: change/486-prod-small-plan
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/494
created: 2026-12-24
updated: 2026-12-24
---

# #486 · 生产项目的小改动也要先批准 Plan 才能开工

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486
- 状态见 front matter `status`，PR 见 `pr_url`，文档见 `documents`。需求、范围、验收与风险只写在 [Spec](spec-prod-small-plan-261224.md)。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 改生产 small 的文档义务和开工核对，涉及平台治理、共享运行时和随包分发的规则。
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: effort 由 R3 的 max 改为 high。负责人 2026-12-24 原话「关于 D 点的模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」。
```

### 判级证据

- 改平台治理规则、路由表和共享运行时，随使用包影响全部项目，命中 R3，文档义务 D4。
- 需求出处是负责人 2026-12-18 的原话（#470 评论 25433），2026-12-24 21:48 同意提前做。
- 旧合同和开发阶段的前后对照、反向证明只能一次性观测，需要 Verification。

### 缺失的 acceptance criteria 或决策

- 无。
