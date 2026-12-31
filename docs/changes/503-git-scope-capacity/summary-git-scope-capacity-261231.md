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
  review: cross-provider+security
  confirm: 2
confidence: high
override_reason: ''
depends_on: []
status: spec-review
pr_url: ''
branch: change/503-git-scope-capacity
created: 2026-12-31
updated: 2026-12-31
---

# #503 · 受控推送的精确路径容量

## 索引

[平台 Issue #503](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/503) · [完整版 Spec](./spec-git-scope-capacity-261231.md) · [执行 Plan](./plan-git-scope-capacity-261231.md) · [Verification](./verification-git-scope-capacity-261231.md)

2026-12-31 负责人只同意按每份 512 条编制合同并送确认点 1。此版待审，线上仍为 `open / needs-analysis`。未代签启动、指派审查方或授予发布权。唯一工作树名为 `issue-503-git-scope-capacity`，写者依本树归属记录核对。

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

依据 03 §2、ADR 0001 D1/D6、ADR 0002 与现行路由表。未显式指定复杂度，维护仓按生产阶段。改变共享授权边界，命中 R3、S1 与 D4。按新卡保留八键，合并归人。仅建议 `triage/enhancement` 与 `type/platform`、`complexity/complex`，未投影。

### 缺失的 acceptance criteria 或决策

验收见 Spec 的 AC-1 至 AC-9。无已知缺失的前置 Issue。审查资格、资源裁定办法及兼容窗口见 Spec 末节，未解决前不启动。现行生产规则不预绑 `roles`。
