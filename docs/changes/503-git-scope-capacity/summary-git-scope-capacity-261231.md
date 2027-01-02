---
issue: 503
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/503
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 受控发布扩大可接受的精确授权清单，影响平台共享守卫、历史权限核验和使用包兼容边界。
risk_flags:
  - authorization
  - security
  - shared-core
  - platform-governance
  - artifact
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-git-scope-capacity-261231.md
  spec: spec-git-scope-capacity-261231.md
  plan: plan-git-scope-capacity-261231.md
  verification: verification-git-scope-capacity-261231.md
route_provider: codex
route:
  process: complex-production
  tier: frontier
  effort: max
  skills: to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+reverse-proof
  review: human-merge
  confirm: 2
confidence: high
override_reason: review 依负责人 2027-01-02 对本票的最小修约改用 human-merge，取消强制模型审核、资格和派审前置，保留实质安全验证、业务验收和人工合并。
depends_on: []
status: pr-open
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/511
branch: change/503-git-scope-capacity
created: 2026-12-31
updated: 2027-01-02
---

# #503 · 受控推送的精确路径容量

## 索引

[平台 Issue #503](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/503) · [完整版 Spec](./spec-git-scope-capacity-261231.md) · [执行 Plan](./plan-git-scope-capacity-261231.md) · [Verification](./verification-git-scope-capacity-261231.md)

2027-01-02，负责人批准最小修约和两个隔离样本验证。本站只读核实本票仍为 open / needs-analysis。保留原认领树、唯一写者、每表 512 条和完整授权历史。仍在确认点 1 前，未批准开工、投影或交付。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 受控发布扩大可接受的精确授权清单，影响平台共享守卫、历史权限核验和使用包兼容边界。
risk_flags:
  - authorization
  - security
  - shared-core
  - platform-governance
  - artifact
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: ''
```

### 判级证据

依据 03 §2、ADR 0001 D1/D6、ADR 0002 与现行路由表。未显式指定复杂度，维护仓按生产阶段。改变共享授权边界，命中 R3、S1 与 D4。按新卡保留八键，合并归人。仅建议 `triage/enhancement` 与 `type/platform`、`complexity/complex`，未投影。本票仅覆盖 review 一格，旧策略默认值与决定的差异见 Plan V5。

### 缺失的 acceptance criteria 或决策

AC-1 至 AC-9 见 Spec。按 Plan V0 在拟用受控入口连续两例证实首件私存、合法交接及独立复取后，才可再请负责人批准启动。两例隔离验证已完成（2/2），见 Verification。站点未启用，真实开工仍待批准。V5 不再要求模型资格或派审，不登记虚构角色或通过结论。保留两次确认，绝对预算由负责人依实测裁定。
