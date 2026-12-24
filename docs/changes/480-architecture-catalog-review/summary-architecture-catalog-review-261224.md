---
issue: 480
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/480
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 发布新的架构目录 revision 并存档旧 revision，改变各项目锁定所依据的共享目录和随使用包分发的内容，另新增到期提醒。
risk_flags:
  - functional-change
  - shared-core
  - external-contract
  - platform-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-architecture-catalog-review-261224.md
  spec: spec-architecture-catalog-review-261224.md
  plan: plan-architecture-catalog-review-261224.md
  verification: verification-architecture-catalog-review-261224.md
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
override_reason: effort 由 max 改为 high。负责人 2026-12-24 定「模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」，即选型表 V1.0，合同与复杂实现用 Opus 5.6 / high。to-spec 与 to-tickets 只能由人触发，本票按平台模板写 spec 和 plan 代替，负责人 2026-12-24 在确认点 1 批准
depends_on: []
status: pr-open
branch: change/480-architecture-catalog-review
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/488
created: 2026-12-24
updated: 2026-12-24
---

# #480 · 架构目录复审并发布新 revision

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/480
- 状态：见 front matter `status`；PR：见 `pr_url`
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 发布新的架构目录 revision 并存档旧 revision，改变各项目锁定所依据的共享目录和随使用包分发的内容，另新增到期提醒。
risk_flags:
  - functional-change
  - shared-core
  - external-contract
  - platform-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: effort 由 max 改为 high。负责人 2026-12-24 定「模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」，即选型表 V1.0，合同与复杂实现用 Opus 5.6 / high。to-spec 与 to-tickets 只能由人触发，本票按平台模板写 spec 和 plan 代替，负责人 2026-12-24 在确认点 1 批准
```

### 判级证据

- 目录 revision 是 profile、项目声明和 lock 共同比对的字段，lock 还固化目录哈希，因此属于共享核心和外部契约。
- 目录、profiles 和校验器都是使用发布包的成员，变更会随包进入各项目的 `.aisoft/lib/`。
- 新增一个只读子命令和两处到期提醒，属于功能变更。
- 登记 ADR 0001 例外、改渗入守卫基线、改 smoke 参数和使用合同，属于平台治理，按独立受控步骤 G0 先行。
- 验收要用当天日期、真实项目检出和官方来源读回，CI 不能重放，所以声明 `verification`。
- 未绑定 `roles`：平台仓处于生产阶段，负责人没有为本票指派角色。代码审查按路由表由 Codex 执行。确认点 1 之前另做一次 Codex 只读方案核对，记录在 verification。

### 缺失的 acceptance criteria 或决策

- Issue 的 AC-2 对 SFMDigitalBoard 不能照字面成立，spec 已改写并写明依据，负责人 2026-12-24 批准。
- 路由必用的 `to-spec`、`to-tickets` 会话调不了，改用平台模板，负责人 2026-12-24 批准。
