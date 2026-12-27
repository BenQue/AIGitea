---
issue: 487
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/487
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 取回主线的 typed 操作在两种入口都多返回一个字段，并新增取回期间主线移动的失败情形，属共享核心的外部契约变化。
risk_flags:
  - functional-change
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-fetch-main-head-261224.md
  spec: spec-fetch-main-head-261224.md
  plan: plan-fetch-main-head-261224.md
  verification: verification-fetch-main-head-261224.md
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
override_reason: 'effort 由 max 改为 high。负责人 2026-12-24 定模型档位直接采用最新的选型和推理强度分档结论，即选型表 V1.0。需求收敛由 ADR 0004 与实施设计的多轮确认承担，路由技能集合不变'
depends_on:
  - 483
  - 486
status: pr-open
branch: change/487-fetch-main-head
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/500
created: 2026-12-24
updated: 2026-12-25
---

# #487 · 取回主线时返回确切提交号

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/487
- 状态：见 front matter `status`；PR：见 `pr_url`
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 取回主线的 typed 操作在两种入口都多返回一个字段，并新增取回期间主线移动的失败情形，属共享核心的外部契约变化。
risk_flags:
  - functional-change
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: 'effort 由 max 改为 high。负责人 2026-12-24 定模型档位直接采用最新的选型和推理强度分档结论，即选型表 V1.0。需求收敛由 ADR 0004 与实施设计的多轮确认承担，路由技能集合不变'
```

### 判级证据

- `git.fetch.main` 由站点与项目两种入口共用，返回内容是调用方依赖的外部契约。
- 改动落在 `broker.py` 的共用取回代码，推送路径也经过它。

### 缺失的 acceptance criteria 或决策

- 无。
