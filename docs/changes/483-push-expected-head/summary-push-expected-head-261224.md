---
issue: 483
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/483
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增带提交号的推送操作和固定的失败结构，涉及推送授权、共享运行时和对外的操作合同。
risk_flags:
  - platform-governance
  - authorization
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-push-expected-head-261224.md
  spec: spec-push-expected-head-261224.md
  plan: plan-push-expected-head-261224.md
  verification: verification-push-expected-head-261224.md
route_provider: claude
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: grill-me, to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider+security
  confirm: 2
confidence: high
override_reason: effort 由 R3 的 max 改为 high。负责人 2026-12-24 原话「关于 D 点的模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」。
depends_on: []
status: pr-open
branch: change/483-push-expected-head
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/493
created: 2026-12-24
updated: 2026-12-24
---

# #483 · Broker 推送前核对指定版本

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/483
- 状态见 front matter `status`，PR 见 `pr_url`，文档见 `documents`。需求、范围、验收与风险只写在 [Spec](spec-push-expected-head-261224.md)。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
reason: 新增带提交号的推送操作和固定的失败结构，涉及推送授权、共享运行时和对外的操作合同。
risk_flags:
  - platform-governance
  - authorization
  - shared-core
  - external-contract
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: effort 由 R3 的 max 改为 high。负责人 2026-12-24 原话「关于 D 点的模型档位建议直接使用我们在 codex 的最新的模型选型和推理强度分档结论」。
```

### 判级证据

- 改 Broker 的操作合同和推送路径，命中 R3、S1、G1，文档义务 D4。
- 方案讨论见 Broker 配套方案 R3 和「共同接口」第 1 版，负责人 2026-12-24 两次确认。
- 旧操作的前后对照和反向证明只能一次性观测，需要 Verification。

### 缺失的 acceptance criteria 或决策

- 无。
