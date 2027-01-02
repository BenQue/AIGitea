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
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-tool-model-choice-270102.md
  spec: spec-tool-model-choice-270102.md
  plan: plan-tool-model-choice-270102.md
  verification: verification-tool-model-choice-270102.md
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
override_reason: ''
status: approved
pr_url:
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 让开发者按任务选择工具、模型和推理档位

## 索引

[工单 #509](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509) · 合同 R1。当前阶段见页首 `status`。

[需求和验收](spec-tool-model-choice-270102.md) · [实施计划](plan-tool-model-choice-270102.md) · [验证计划及已知事实](verification-tool-model-choice-270102.md)

### 用户要看到的结果

在同一任务中从 Cursor 的 Grok 换成项目允许的 GPT，下一次操作直接用新模型。原任务、写者、分支和开工记录不变。换型不改仓库，不开票、不建 PR、不重跑整套测试。修改项目代码后仍沿用这个项目原有的交付流程。

首个实跑目标是 Antigravity 的 Gemini Neon High。Kimi 单独接入。Cursor 通常用 Grok，用户可以指定其他组合。模型不绑定角色。Claude 保持停用。

### 为什么只建一张票

平台现有入口把三个工具名称写进了参数和路由校验。#509 一次处理新工具、运行实值核对和使用包兼容。日后只要现有接口能发现和核对新模型，就从工具当前支持的选项中选择，不按型号出版本。新增工具需要新代码时才按代码变更交付。

### 本票自身的启动选择

2027-01-02，Ben 明确选择 Codex 实施本票 R1。合同和治理由同一写者分两次提交。治理提交后停写，由原总控安排全新 Codex 会话重读并按单写者规则接管。该选择仅适用于 #509 的接入工作，不替代指定的 Antigravity 等验证组合。

首改前经站点 broker 取回并核实主线起点 `change_base` 为 `e5ad64d937eb381461e9fccb6ff15fa16990c6f5`。#482 已交付历史基线，#507 已移除内嵌模型互审。不重开 #499 或 #505，不改变 #502、#503 的开工条件和任何消费项目的状态。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 扩展共享开发入口和执行选择，影响技能路由、恢复、权限边界和使用包。
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: ''
```

现有路由和执行入口仅接受三个工具，扩展共享入口涉及平台治理与外部契约，命中 R3、D4。Matt 分诊为 `enhancement`、`ready-for-agent`。站点 broker 未提供这两个分诊标签的写入口，分诊结论与启动授权分开记录。
