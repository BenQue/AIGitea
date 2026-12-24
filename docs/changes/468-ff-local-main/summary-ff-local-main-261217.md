---
issue: 468
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/468
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 在会话收尾流程里新增快进本机主 checkout 的必做步骤，改动 issue-session-flow 技能、接入与上手说明和 03 的收尾清单，并随使用发布包下发给项目，属于 Agent 与平台治理变更，按强制 complex 处理。
risk_flags:
  - agent-governance
  - platform-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-ff-local-main-261217.md
  spec: spec-ff-local-main-261217.md
  plan: plan-ff-local-main-261217.md
  verification: verification-ff-local-main-261217.md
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
override_reason: '负责人 2026-12-17 在本票线程回复「1.路由的模型强度修改为 xhigh。」。路由卡 effort 的取值闭集只有 medium、high、max（contract.py），路由卡各格不变、effort 仍为 max；本票各会话按 xhigh 执行，写合同会话元数据读回 model claude-opus-5-5、effort xhigh。'
depends_on: []
status: pr-open
branch: change/468-ff-local-main
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/469
created: 2026-12-17
updated: 2026-12-17
---

## 索引

- Issue：[#468](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/468)。状态、PR 和文档映射以 front matter 为准。
- 需求、候选文字、验收与风险见 [spec](spec-ff-local-main-261217.md)；治理步骤与 Txx 见 [plan](plan-ff-local-main-261217.md)；预检、交叉审查与验证的真实记录见 [verification](verification-ff-local-main-261217.md)。
- 本票的源码使用发布包为 `1.31.0`（minor）。原定 `1.28.0`（2026-12-17 首发，同日 G1、G2、G3 之后各同号重发一次）从未发布；2026-12-24 整合主干 `2bd448c7` 时撤回，按主干最新的 `1.30.0` 顺延重发为 `1.31.0`。发布说明：会话收尾在确认合并后、终态 dry-run 之前先把本机主 checkout 的 main 快进到远端，前置条件不满足就停下报告。发布校验与环境证据见 verification。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 在会话收尾流程里新增快进本机主 checkout 的必做步骤，改动 issue-session-flow 技能、接入与上手说明和 03 的收尾清单，并随使用发布包下发给项目，属于 Agent 与平台治理变更，按强制 complex 处理。
risk_flags:
  - agent-governance
  - platform-governance
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: '负责人 2026-12-17 在本票线程回复「1.路由的模型强度修改为 xhigh。」。路由卡 effort 的取值闭集只有 medium、high、max（contract.py），路由卡各格不变、effort 仍为 max；本票各会话按 xhigh 执行，写合同会话元数据读回 model claude-opus-5-5、effort xhigh。'
```

### 判级证据

- 改动对象是会话技能 `skills/issue-session-flow/SKILL.md` 的收尾流程，属于 Agent 行为与平台治理，`03` §2 列为强制 complex；技能与两份 references 是使用发布包成员，要追加发布版本。
- `contract_effect: change`：在既有收尾合同里加一个必做步骤并调整步骤顺序，不新增能力或接口；runtime、broker、installer 与 schema 不变。
- 平台仓 complex 交叉审查结论要写进验证记录，故声明 `verification`；不涉及部署。

### 缺失的 acceptance criteria 或决策

无。负责人 2026-12-17 在确认点 1 批准，见 verification「执行结果」。
