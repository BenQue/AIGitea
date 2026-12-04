---
issue: 457
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/457
change_type: reliability
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 调高共用 CI runner 的 per-job 超时并更正超时语义的 as-built 合同，改变全平台 CI 执行位的占用上限，属 CI 基础设施变更，按强制 complex 处理。
risk_flags:
  - ci-change
required_docs:
  - summary
  - spec
  - plan
  - verification
documents:
  summary: summary-runner-job-timeout-261204.md
  spec: spec-runner-job-timeout-261204.md
  plan: plan-runner-job-timeout-261204.md
  verification: verification-runner-job-timeout-261204.md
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
override_reason: '负责人 2026-12-04 在本会话回复「批准，开始实现」，批准合同并启动实施。effort 一格由路由表 R3 的 max 改为 high，原因是负责人指定本票会话型号 Opus 5.5、推理强度 high；会话元数据读回 model claude-opus-5-5、effort high。其余各格不变。'
depends_on: []
status: pr-open
branch: change/457-runner-job-timeout
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/458
created: 2026-12-04
updated: 2026-12-04
---

## 索引

- Issue：[#457](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/457)。状态、PR 和文档映射以 front matter 为准。
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

## AI 判级

```yaml
change_type: reliability
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
reason: 调高共用 CI runner 的 per-job 超时并更正超时语义的 as-built 合同，改变全平台 CI 执行位的占用上限，属 CI 基础设施变更，按强制 complex 处理。
risk_flags:
  - ci-change
required_docs:
  - summary
  - spec
  - plan
  - verification
confidence: high
override_reason: '负责人 2026-12-04 在本会话回复「批准，开始实现」，批准合同并启动实施。effort 一格由路由表 R3 的 max 改为 high，原因是负责人指定本票会话型号 Opus 5.5、推理强度 high；会话元数据读回 model claude-opus-5-5、effort high。其余各格不变。'
```

### 判级证据

- 改动对象是 gitea-ci 上实例级 act_runner 的 `runner.timeout`（`/opt/act-runner/config.yaml`），
  它是全部已登记仓库共用的唯一执行位（`capacity: 1`）的占用上限，命中强制 complex 的「CI/制品/部署」。
- 同时更正 `01` §4.1 的现行合同句「把一次停滞的代价截到 20 分钟」：act_runner v1.0.7 的 Linux
  host executor 到点只杀步骤的直接进程，不终止它的后代，这句对停滞 job 不成立（证据见 verification）。
- `contract_effect: change`：不新增能力，改变既有超时取值与它的文档化语义。
- 需要 VM 上的配置改动与服务重启，证据（重启前后读回）不能由 diff review 与 required CI 重放，
  因此声明 `verification`。
- 路由：平台仓 `change_control` 缺省 `production`，含高风险 flag `ci-change` → R3；
  `change_type: reliability` 且 `contract_effect: change`，不命中 G1。

### 缺失的 acceptance criteria 或决策

- 无。取值、文档范围与「到点不杀进程」的处置方向写在 spec，VM 应用由负责人执行。
