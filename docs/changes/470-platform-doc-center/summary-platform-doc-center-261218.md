---
issue: 470
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/470
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 重组平台维护及使用入口，跨说明模块澄清既有流程；平台型变更按 complex，执行规则不变。
risk_flags:
  - cross-module
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-platform-doc-center-261218.md
  spec: spec-platform-doc-center-261218.md
  plan: plan-platform-doc-center-261218.md
  verification: verification-platform-doc-center-261218.md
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
  skills: to-spec, to-tickets, implement, issue-session-flow
  method: spec-plan
  verify: full+verification
  review: cross-provider
  confirm: 2
confidence: high
override_reason: ''
status: pr-open
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/471
depends_on: []
branch: change/470-platform-doc-center
created: 2026-12-18
updated: 2026-12-18
---

## 索引

- [平1 · #470](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/470) · [Spec](spec-platform-doc-center-261218.md) · [Plan](plan-platform-doc-center-261218.md) · [Verification](verification-platform-doc-center-261218.md)
- 状态与 PR 以本文件头部为准。合同准备阶段未授权执行 T01。
- 角色依据：负责人在 SF-P0-DESIGN-261217 调度会话明确要求「完成独立方案审核后交我确认，暂不启动实施」。由 Codex 出方案，Claude 独立审方案。[负责人原话与讨论稿依据](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/470#issuecomment-25433)。本次指派独立审方案。后续实现 Codex 与审代码 Claude 为建议，四角分工在确认点 1 一并请负责人确认，当前没有实施授权。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 重组平台维护及使用入口，跨说明模块澄清既有流程；平台型变更按 complex，执行规则不变。
risk_flags:
  - cross-module
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: ''
```

### 判级证据

平台维护与项目使用说明共同变化，涉及 README、USER-GUIDE、03 与 04。只澄清既有授权和检查条件，未改变平台治理、技能或项目使用合同。平台仓按 production 解析，R4 与 V1，两个确认点。改前首次观测和独立审查须保留在 verification。

与 #460、#462 改变治理义务不同，确认次数取自 skills/aisoft-platform/references/route-policy.md 的 C1，平台检查名取自 codex/config/gitea-governance.json 中 aisoft-platform.status_check_contexts 和实际 CI 工作流。03/04 仅校正说明，不改变授权、审查义务、标签或机器行为，故不标 agent-governance、platform-governance。若涉及实质改变，暂停并重新判级。

### 缺失的 acceptance criteria 或决策

无。合同启动仍待负责人明确确认。
