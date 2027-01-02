---
issue: 509
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
reason: 扩展共享开发入口和执行选择，影响技能路由、恢复、权限边界和使用包。
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
depends_on: []
git_scope:
  - docs/changes/509-tool-model-choice/summary-tool-model-choice-270102.md
  - docs/changes/509-tool-model-choice/spec-tool-model-choice-270102.md
  - docs/changes/509-tool-model-choice/plan-tool-model-choice-270102.md
  - docs/changes/509-tool-model-choice/verification-tool-model-choice-270102.md
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 08-双工具共存与实施.md
  - GLOSSARY.md
  - skills/aisoft-platform/references/route-policy.md
  - skills/aisoft-platform/references/execution-adapter.md
  - skills/aisoft-platform/references/project-align.md
  - skills/issue-session-flow/SKILL.md
  - templates/project/AGENTS.md
  - templates/docs/changes/_template/summary.md
  - codex/config/change-template-sync.json
  - usage/CONTRACT.md
  - usage/USER-GUIDE.md
  - codex/runtime/aisoft_loop/route_policy.py
  - codex/runtime/aisoft_loop/cli.py
  - codex/runtime/aisoft_loop/ticket_execution.py
  - codex/runtime/aisoft_loop/contract.py
  - codex/runtime/aisoft_loop/review_candidate.py
  - codex/runtime/aisoft_loop/independent_acceptance.py
  - codex/tools/usage-bundle.py
  - codex/runtime/tests/test_route_policy.py
  - codex/runtime/tests/test_ticket_execution.py
  - codex/runtime/tests/test_review_candidate.py
  - codex/runtime/tests/test_independent_acceptance.py
  - codex/runtime/tests/test_session_contract.py
  - codex/runtime/tests/test_contract.py
  - codex/runtime/tests/test_policy_history.py
  - codex/tests/test-usage-bundle.sh
  - codex/tests/smoke.sh
  - codex/policy-history/manifest.json
  - codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/route-policy.md
  - codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/tier-mapping.md
  - usage/bundle.json
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 多模型使用与技能复用 R2

## 目标与原因

开发者可以直接说“本次只把 effort 改为 High”，沿用原工具和模型继续同一任务。日常选型由工具处理，平台说明默认值、技能和交接方式。Ben 于 2027-01-02 明确简化 #509，取代 R1 的实跑及逐次举证方案。

## 范围与非范围

- 保留已接通的五个开发工具、单写者、原权限隔离和历史回执。修订现有技能、项目模板、流程与使用说明，按原包机制追加本地摘要。顶部 36 条路径仍为整票上限。
- 本轮不改运行时、路由表、旧映射或消费项目。不新增品牌技能、模型清单、选型器、资格或验证系统。不做模型调用、合成题、测试、安装、远端操作或部署。

## 方案与决策

1. 工具、模型、effort 各自先取本次指定，再沿用已有选择，缺项才用默认。仅明确要求修改默认时才长期调整。工具明确不支持时说明可选项，不擅自替换。反馈可供参考，缺少反馈不阻塞。
2. 主控优先选最高或次高能力模型，日常协调用次高档，关键决策用最高档。普通开发默认常用开发模型和 High。没有分档时沿用工具原生设置。Ben 当前偏好的 Antigravity · Gemini Neon · High、Cursor 常用 Grok 和 Kimi 独立选型仅是本地选择，不写成平台默认，不切换在办任务。
3. Antigravity 和 Kimi 与 Codex 共用项目 `.agents/skills/`，按路由使用 `implement` 和 `issue-session-flow`。路由卡字段照旧。原写者换模型或档位不改 Git、路由卡或启动回执，不重领、另行审批、试跑、开票或建 PR。

## Acceptance criteria

- [ ] AC-1 执行适配、会话技能和项目指引一致说明默认、逐项覆盖、无分档、明确不支持和可选反馈，给出可直接使用的说法。
- [ ] AC-2 现有五工具路由与技能路径相符，能区分运行偏好、项目技能落点和工具身份。日常换型不改变任务、写权和历史。
- [ ] AC-3 R1 原件和整票起点可追溯，R2 使用独立任务。差异在授权范围内，本地使用包只追加版本，既有信息保护、CI 和人工合并不变。

## 风险与回滚约束

不把启动参数或工具反馈当作服务端证明，不把工具选择当作资料外发或接管授权。若技能指引有误，保留旧锁定版与工作现场，按原流程更正，不覆盖旧档。

## 接口、数据与兼容性影响

沿用显式 provider、八键卡和原回执结构，独立验收权限不变。没有新增参数、存储或迁移。旧项目继续使用锁定版本，平台源码更新不代表项目已采用。

## 未决问题

无。
