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
status: pr-open
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/510
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 按任务选择开发工具、模型和推理强度

## 索引

[工单 #509](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509) · 合同 R2 · [需求和验收](spec-tool-model-choice-270102.md) · [实施计划](plan-tool-model-choice-270102.md) · [开工与核对记录](verification-tool-model-choice-270102.md)

2027-01-02，Ben 明确“无需测试。我需要的是多模型的使用。只是希望你能检查一下技能的适配问题”“不要设置什么限制”，确定默认选择和逐项覆盖方式后批准“按照这个方案，简化 #509，继续推进。”

沿原票、原树和原 Codex 写者续办。R2 保留五工具入口，改用既有技能说明日常选择。R1 的逐次取证、模型资格和实跑计划撤回。T01 已开工但未完成，T02、T03 未开工。T04 单独登记。治理提交 `bb969f16` 后停写，原写者在新一轮重读并完成 R2 静态核对。确认点 2 尚未办理。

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

R1 立项时路由和执行入口仅接受三个工具，扩展共享入口涉及平台治理与外部契约，命中 R3、D4。Matt 分诊为 `enhancement`、`ready-for-agent`。站点 broker 未提供这两个分诊标签的写入口，分诊结论与启动授权分开记录。
