---
issue: 454
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/454
change_type: bugfix
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: plan 的 AC 字段解析由静默少取改为遇到不认识的范围或编号写法即报错，改变共享 runtime 完成闸门的可观察行为，且该文件是发布包成员
risk_flags:
  - shared-core
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-plan-ac-range-strict-261118.md
  spec: spec-plan-ac-range-strict-261118.md
  plan: plan-plan-ac-range-strict-261118.md
  verification: verification-plan-ac-range-strict-261118.md
route_provider: claude
route:
  process: complex-production
  tier: frontier
  effort: max
  skills: to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: 'effort: 路由 max，负责人 2026-11-18 选定 xhigh；会话不能调整自身强度，实际以 medium 执行，待确认点 2 认定'
depends_on: []
status: pr-open
branch: change/454-plan-ac-range-strict
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/461
created: 2026-11-18
updated: 2026-11-20
---

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/454
- 状态：见 front matter `status`；PR：见 `pr_url`
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

## AI 判级

```yaml
change_type: bugfix
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: plan 的 AC 字段解析由静默少取改为遇到不认识的范围或编号写法即报错，改变共享 runtime 完成闸门的可观察行为，且该文件是发布包成员
risk_flags:
  - shared-core
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: 'effort: 路由 max，负责人 2026-11-18 选定 xhigh；会话不能调整自身强度，实际以 medium 执行，待确认点 2 认定'
```

### 判级证据

- `codex/runtime/aisoft_loop/ticket_execution.py` 的 `parse_plan` 是 ticket 执行与完成记录校验共用的解析入口，两种访问来源的项目都经发布包使用它（`usage/bundle.json` 成员），属 shared-core。
- 改动让此前能解析的写法改为 `ContractError`，是功能性行为变化，不是只恢复既有合同，按 AGENTS.md 判 complex。
- 不涉及 broker、凭据、CI 或部署；改模板需同刷 change-template-sync digest，并发布补丁版本。
- verification 必需：反向证明（恢复旧正则时新用例变红）与历史 plan 逐票比对结果无法由 diff review 与 CI 复现。

### 缺失的 acceptance criteria 或决策

- 无。
