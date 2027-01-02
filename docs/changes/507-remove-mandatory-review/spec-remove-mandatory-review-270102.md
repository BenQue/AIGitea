---
issue: 507
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/507
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
  - ci-change
depends_on: []
git_scope:
  - docs/changes/507-remove-mandatory-review/summary-remove-mandatory-review-270102.md
  - docs/changes/507-remove-mandatory-review/spec-remove-mandatory-review-270102.md
  - docs/changes/507-remove-mandatory-review/plan-remove-mandatory-review-270102.md
  - docs/changes/507-remove-mandatory-review/verification-remove-mandatory-review-270102.md
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 04-Agent编排与定时任务.md
  - 08-双工具共存与实施.md
  - AGENTS.md
  - GLOSSARY.md
  - README.md
  - docs/adr/0001-platform-boundary.md
  - docs/adr/0002-deterministic-development-flow.md
  - docs/adr/0004-model-selection-separation.md
  - docs/agents/issue-tracker.md
  - docs/governance/review-evidence-index.md
  - skills/aisoft-platform/SKILL.md
  - skills/aisoft-platform/references/route-policy.md
  - skills/aisoft-platform/references/execution-adapter.md
  - skills/aisoft-platform/references/greenfield-planning.md
  - skills/aisoft-matt-workflow/SKILL.md
  - skills/issue-session-flow/SKILL.md
  - skills/gitea-implement-change/SKILL.md
  - templates/docs/agents/issue-tracker.md
  - templates/docs/changes/_template/summary.md
  - templates/docs/changes/_template/plan.md
  - templates/docs/changes/_template/verification.md
  - usage/USER-GUIDE.md
  - usage/CONTRACT.md
  - codex/tests/smoke.sh
  - codex/config/change-template-sync.json
  - codex/runtime/aisoft_loop/route_policy.py
  - codex/runtime/aisoft_loop/contract.py
  - codex/runtime/aisoft_loop/review_candidate.py
  - codex/runtime/tests/test_route_policy.py
  - codex/runtime/tests/test_session_contract.py
  - codex/runtime/tests/test_review_candidate.py
  - codex/runtime/tests/test_contract.py
  - codex/runtime/tests/test_policy_history.py
  - codex/runtime/tests/test_change_control.py
  - codex/runtime/tests/test_ticket_execution.py
  - codex/runtime/tests/test_acceptance_evidence.py
  - codex/runtime/tests/test_required_documents.py
  - codex/runtime/tests/test_classification.py
  - codex/runtime/tests/independent_acceptance_fixture.py
  - codex/runtime/tests/project_source_fixture.py
  - codex/policy-history/manifest.json
  - codex/policy-history/b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef/route-policy.md
  - usage/bundle.json
  - docs/governance/remediation-roadmap.md
  - templates/project/AGENTS.md
branch: change/507-remove-mandatory-review
created: 2027-01-02
updated: 2027-01-02
---

# #507 让开发和测试独立于模型审核

## 目标与原因

#505 连续两次仅返修审核规则测试，未改变执行代码。开发人员需要从实际结果判断是否修好问题。内部模型审查不再决定能否开始、测试、准备候选或进入下一阶段。

## 范围与非范围

授权独立治理提交调整 AGENTS.md、流程分册、ADR、技能、当前指引、模板及 smoke 中的旧审核要求。随后由新实施会话修改路由解释、角色约束、候选包和测试，更新策略历史及使用包。按 git_scope 限定范围，未受影响文件不改。

不更改独立业务验收、权限控制、数据保护、真实安全验证、部署审批、分支保护、CI 必需项和人工合并。不自动外发材料，不新增模型或代理，不安装、更新下游、重写历史或替其他票放行。

## 方案与决策

沿用八键路由。可执行卡用 human-merge，待判级卡用 none。去掉 R3/R4 跨提供方要求和强制审核修饰规则 S1/P1。保留安全类高风险分档及反证。任何交付阶段都不自动派模型审查。独立第三方咨询或独立 PR 安全审核由负责人另行选择。以 #425 的工程判断为参考，保留实际验证。

## Acceptance criteria

- [ ] AC-1 平台和项目的开发与生产路由在全部已支持执行入口下均不要求模型互审、代码审查技能、双轴回执或阶段审查。高风险生产仍需完整验证与反证。
- [ ] AC-2 省略角色、只指定规划和实现、保留四键但审核方为 none 均可正常准备候选。同一提供方不构成冲突。未知工具、错误实现方、缺失必需文档仍拒绝。
- [ ] AC-3 历史路由、回执与索引可读，已批准票不静默改约。候选包仍检查固定版本、范围和遗漏项，没有审核结果时不得报告通过。
- [ ] AC-4 活跃指引、模板、适配和测试不再要求派审、轮次、审查索引回填或投产前累计模型审查。保留用户决定、真实风险验证和原 CI 约束。
- [ ] AC-5 模板摘要、策略来源和使用包通过核对。原有效测试及全量 smoke 通过，不改已发布版本。

## 风险与回滚约束

防止误删安全与业务检查，反例覆盖越权、证据不全、错误版本和失败测试。候选不符时保留失败，按版本回退整组变更。不得覆盖历史记录、重置原分支或静默跳过 CI。

## 接口、数据与兼容性影响

角色允许简写。旧 review 枚举和四键只作兼容，不再输出强制审核义务。历史与新判据不一致时显示差异，不复用不匹配的回执。本票不迁移用户数据。采用端仍按其锁定版本运行。

## 未决问题

无。
