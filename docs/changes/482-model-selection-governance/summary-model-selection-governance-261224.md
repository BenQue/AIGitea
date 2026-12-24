---
issue: 482
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/482
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增策略快照与历史卡登记测试，并以新 ADR 确立选型与路由分离的方向、边界和后续批次条件。
risk_flags:
  - functional-change
  - platform-governance
  - agent-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-model-selection-governance-261224.md
  spec: spec-model-selection-governance-261224.md
  plan: plan-model-selection-governance-261224.md
  verification: verification-model-selection-governance-261224.md
route_provider: claude
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: grill-me, to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: 'effort 由 max 改为 high。负责人 2026-12-24 定模型档位直接采用最新的选型和推理强度分档结论，即选型表 V1.0，合同与架构设计用 Opus 5.6 / high。grill-me 的需求收敛由选型方案与实施设计的多轮确认承担，to-spec 与 to-tickets 只能由人触发，本票按平台模板书写，路由技能集合不变'
depends_on: []
status: pr-open
branch: change/482-model-selection-governance
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/484
created: 2026-12-24
updated: 2026-12-24
---

# #482 · 模型选型与开发路由分离（批次一）

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/482
- 状态：见 front matter `status`；PR：见 `pr_url`
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增策略快照与历史卡登记测试，并以新 ADR 确立选型与路由分离的方向、边界和后续批次条件。
risk_flags:
  - functional-change
  - platform-governance
  - agent-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: 'effort 由 max 改为 high。负责人 2026-12-24 定模型档位直接采用最新的选型和推理强度分档结论，即选型表 V1.0，合同与架构设计用 Opus 5.6 / high。grill-me 的需求收敛由选型方案与实施设计的多轮确认承担，to-spec 与 to-tickets 只能由人触发，本票按平台模板书写，路由技能集合不变'
```

### 判级证据

- 新 ADR 改变 Agent 如何选型的治理方向，属平台与 Agent 治理，按 `03` §2 强制 complex。
- 新测试要求以后每次修改路由表或档位映射都先归档，是新增的平台约束。

### 缺失的 acceptance criteria 或决策

- 无。
