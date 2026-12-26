---
issue: 489
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/489
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 把全平台共用的 CI 执行位拆成每仓一个 runner，并改平台必需检查所在 workflow 的取消行为，属 CI 基础设施变更，按强制 complex 处理。
risk_flags:
  - ci-change
  - functional-change
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-per-repo-ci-runners-261224.md
  spec: spec-per-repo-ci-runners-261224.md
  plan: plan-per-repo-ci-runners-261224.md
  verification: verification-per-repo-ci-runners-261224.md
route_provider: claude
route:
  process: complex-production
  tier: frontier
  effort: high
  skills: to-spec, to-tickets, executing-plans, verification-before-completion
  method: spec-plan
  verify: full+reverse-proof
  review: cross-provider
  confirm: 2
confidence: high
override_reason: 'effort 由 max 改为 high。依据负责人 2026-12-24 采用的选型表 V1.0，合同与架构设计用 Opus 5.6、推理强度 high。to-spec 与 to-tickets 在 Claude 端只能由人触发，合同按平台模板写成。'
depends_on: []
status: pr-open
branch: change/489-per-repo-ci-runners
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/495
created: 2026-12-24
updated: 2026-12-24
---

# #489 · 每个仓库单独一个 CI runner，自动取消被取代的平台 PR 流水线

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/489
- 状态：见 front matter `status`；PR：见 `pr_url`
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

## AI 判级

```yaml
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 把全平台共用的 CI 执行位拆成每仓一个 runner，并改平台必需检查所在 workflow 的取消行为，属 CI 基础设施变更，按强制 complex 处理。
risk_flags:
  - ci-change
  - functional-change
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: 'effort 由 max 改为 high。依据负责人 2026-12-24 采用的选型表 V1.0，合同与架构设计用 Opus 5.6、推理强度 high。to-spec 与 to-tickets 在 Claude 端只能由人触发，合同按平台模板写成。'
```

### 判级证据

- 改动对象是全部仓库共用的 CI 执行位，以及平台必需检查所在的 `.gitea/workflows/ci.yml`，命中强制 complex 的「CI/制品/部署」。
- `contract_effect: change`：标签、工具链与各仓 workflow 不变，改变的是执行位的归属、上限与平台 run 的取消行为。
- 现场切换前后的读回不能由 diff 审查与 required CI 重放，因此声明 `verification`。
