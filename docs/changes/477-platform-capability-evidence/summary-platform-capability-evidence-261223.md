---
issue: 477
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/477
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增跨模块只读能力查询，涉及按来源授权、敏感证据撤回与多种输出的一致性。
risk_flags:
  - functional-change
  - cross-module
  - authorization
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-platform-capability-evidence-261223.md
  spec: spec-platform-capability-evidence-261223.md
  plan: plan-platform-capability-evidence-261223.md
  verification: verification-platform-capability-evidence-261223.md
route_provider: codex
roles:
  planner: codex
  plan_reviewer: claude
  implementer: codex
  code_reviewer: claude
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: grill-me, to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider+security
  confirm: 2
confidence: high
override_reason: effort 由 max 改为 high。Ben 在首票启动前指定 T01 采用 Codex Astra 6 high，保留其他路由和审核要求
status: approved
pr_url: ''
depends_on: []
branch: change/477-platform-capability-evidence
created: 2026-12-23
updated: 2026-12-23
---

# #477 · 平2 平台能力知识库与生效验证查询

[需求与授权边界](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/477) · [Spec](spec-platform-capability-evidence-261223.md) · [Plan](plan-platform-capability-evidence-261223.md) · [Verification](verification-platform-capability-evidence-261223.md)

**合同已批准，当前仅授权 T01。** [确认点 1 与完整预检回执](verification-platform-capability-evidence-261223.md#approval-477)记录本次裁决。T02、T03 未获启动许可。三个 Ticket 共用一张 Issue 和一个最终 PR。提交、合并、安装及部署均未授权。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增跨模块只读能力查询，涉及按来源授权、敏感证据撤回与多种输出的一致性。
risk_flags:
  - functional-change
  - cross-module
  - authorization
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: effort 由 max 改为 high。Ben 在首票启动前指定 T01 采用 Codex Astra 6 high，保留其他路由和审核要求
```

### 判级证据

2026-12-23 原票开放，仅有入口标签 `needs-analysis`，无既有复杂度标签、无评论，按 `auto` 输入。既有需求讨论已确定范围和三票依赖。按 ADR 0001 K4，替换业务项目后仍成立。功能地图、版本工具和 #474 的单票诊断没有覆盖跨票、跨版本实证判断。新增只读能力同时处理读取和披露授权，触发 R3、S1、G1、D4（平台仓缺省 production）。需独立跨提供方及安全审核。实读、撤权、受控来源与成本观察不能只靠 CI 重放，保留 Verification。

### 判级结论与职责

Matt 分诊结论为 `enhancement` 和 `ready-for-agent`，仅说明需求可移交下一步。[判级评论 25873](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/477#issuecomment-25873)已核收。类型、复杂度和 `spec-drafting` 已回读。现行站点 Broker 没有写入上述两个 Matt 标签的独立操作，分诊结论仅登记于此与判级评论，未越过 Broker 补标。

2026-12-23，Ben 在本票 P1 调度会话指派「#477 采用四角色分工，Codex 负责方案和实施，Claude 负责方案和代码审核。」依[路由表](../../../skills/aisoft-platform/references/route-policy.md#角色可选)，Claude 在确认点 1 前只读审查正式 Spec 和 Plan，最多两轮。未解决项原样列入同一确认候选，由 Ben 裁决。两侧 R2 设计复核仅作输入。获批实施后另行按候选版本办理独立代码审查。各轮结果见 [Verification](verification-platform-capability-evidence-261223.md#交叉审查)。

**2026-12-23 首票启动补充决定**　Ben 指定本次 Codex 实施使用 high。仅覆盖 [Plan 第 33 行](plan-platform-capability-evidence-261223.md#L33) 所列 R3 默认 effort，T01 实际路由为 frontier/high。原方案、判级、两次确认、必测和独立安全审核要求保留。后续 Ticket 暂不启动，启动前按当时授权重新核路由。

### 缺失的验收条件或决策

无需求缺项。负责人审阅、实际授权、后续执行和独立核收均按各自时点办理。未获确认点 1 不进入实施。
