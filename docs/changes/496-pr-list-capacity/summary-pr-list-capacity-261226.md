---
issue: 496
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/496
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 站点 Broker 扩大完整 PR 读取可接受的输入和输出，改变共享核心的资源与失败边界，需保留身份、完整性和安全约束。
risk_flags:
  - external-contract
  - security
  - shared-core
  - platform-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-pr-list-capacity-261226.md
  spec: spec-pr-list-capacity-261226.md
  plan: plan-pr-list-capacity-261226.md
  verification: verification-pr-list-capacity-261226.md
route_provider: codex
route:
  process: complex-production
  tier: frontier
  effort: max
  skills: to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider+security
  confirm: 2
confidence: high
override_reason: ''
depends_on: []
status: pr-open
branch: change/496-pr-list-capacity
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/498
created: 2026-12-26
updated: 2026-12-26
---

# #496 · 扩展 Broker 完整 PR 清单读取容量

## 索引

- [Gitea #496](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/496) · [正式 Spec](./spec-pr-list-capacity-261226.md) · [正式 Plan](./plan-pr-list-capacity-261226.md) · [验证记录](./verification-pr-list-capacity-261226.md)。状态及唯一 PR 由文首字段维护。
- 专项依据为 2026-12-26 已签发的《负责人一次性有限专项决定》R3 第一、二节甲票条款及排他确认。原件、签发记录、排他补充的 SHA-256 前缀依次为 `2e42582fb11b`、`716e8d3a9dfd`、`73fa188c29c3`。获准人员据此向保管方核原件。适用边界见 Spec，审核及交接见 Plan。
- 2026-12-27 负责人就 A-R2-01 作出补充裁决（SHA-256 前缀 `0674d41eb5e1`），保留原启动批准，收窄 H1 回填后的实质返修权限。见 [Spec 停写与恢复条件](./spec-pr-list-capacity-261226.md#本票唯一-pr-的来源和停止条件)及 [A 二轮更正与裁决记录](./verification-pr-list-capacity-261226.md#方案更正与负责人裁决)。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 站点 Broker 扩大完整 PR 读取可接受的输入和输出，改变共享核心的资源与失败边界，需保留身份、完整性和安全约束。
risk_flags:
  - external-contract
  - security
  - shared-core
  - platform-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: ''
```

### 判级证据

- 建票时开放、仅 `needs-analysis`，未指定复杂度。属于各注册项目共用的站点读取能力。原 #336 按原上限拒绝，本票主动扩大可读区间，按 03 §2 判为平台合同变化。
- 判级基线 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。核 [读取与限额](../../../codex/runtime/aisoft_host_access/broker.py#L195)、[双遍扫描](../../../codex/runtime/aisoft_host_access/broker.py#L1660)、[CLI 回执](../../../codex/runtime/aisoft_host_access/cli.py#L164) 和 [旧版边界样本](../../../codex/runtime/tests/test_host_access_complete_reads.py#L166)。站点故障观察见验证记录。
- 平台仓未显式声明开发阶段，取 `production`。[路由表](../../../skills/aisoft-platform/references/route-policy.md) 命中 R3、S1 和 D4。设备读数、审核回执与实际安装证据不能由 CI 重建，须保留 Verification。专项决定只调整本票复核资格和相应办理方式，保留原路由值。

### 缺失的 acceptance criteria 或决策

无缺失的判级输入。八项 AC 对应 Plan 的验收映射。送审、确认点 1、确认点 2 和安装均按各自时点另核。
