---
issue: ISSUE_NUMBER
gitea_url: ISSUE_URL
change_type: CHANGE_TYPE
requested_complexity: auto
assessed_complexity: ASSESSED_COMPLEXITY
effective_complexity: EFFECTIVE_COMPLEXITY
contract_effect: CONTRACT_EFFECT
reason: CLASSIFICATION_REASON
risk_flags: []
required_docs:
  - summary
  - spec
documents:
  summary: summary-SHORT-SLUG-YYMMDD.md
  spec: spec-SHORT-SLUG-YYMMDD.md
route_provider: ROUTE_PROVIDER
route:
  process: ROUTE_PROCESS
  tier: ROUTE_TIER
  effort: ROUTE_EFFORT
  skills: ROUTE_SKILLS
  method: ROUTE_METHOD
  verify: ROUTE_VERIFY
  review: ROUTE_REVIEW
  confirm: 2
confidence: CONFIDENCE
override_reason: ''
depends_on: []
status: analyzed
branch: change/ISSUE_NUMBER-SHORT-SLUG
pr_url:
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

<!-- route: copy the card that `aisoft resolve-route N --provider P` prints. Write
`skills` as one comma-separated line (`skills: to-spec, executing-plans`); the
front matter parser rejects YAML flow lists such as `[to-spec, executing-plans]`. -->

<!-- WRAPPER_CONDITIONAL:
When assessed_complexity == needs-human-decision, delete every
`effective_complexity:` key from both the front matter and the `## AI 判级`
YAML block before writing the document. Otherwise require exactly one safe
value: small or complex. Do not leave an empty key or placeholder behind.
-->

## 索引

- Issue：ISSUE_URL
- 状态：见 front matter `status`；PR：见 `pr_url`
- 文档：见 front matter `documents`。需求、范围、验收与风险只写在 spec，本文件不重复。

<!-- depends_on: a bare number always means an Issue in this repository. A
cross-repository dependency may only use a reference that the platform governance
manifest authorizes for this repository; never substitute a foreign bare number or
clear a dependency to bypass a gate. -->

## AI 判级

```yaml
change_type: CHANGE_TYPE
requested_complexity: auto
assessed_complexity: ASSESSED_COMPLEXITY
effective_complexity: EFFECTIVE_COMPLEXITY
contract_effect: CONTRACT_EFFECT
reason: CLASSIFICATION_REASON
risk_flags: []
required_docs:
  - summary
  - spec
confidence: CONFIDENCE
override_reason: ''
```

### 判级证据

- CLASSIFICATION_EVIDENCE

### 缺失的 acceptance criteria 或决策

- 无；如有则逐项列出。

`## AI 判级` YAML 使用 analyzer 的唯一字段集合和顺序。
summary 是短索引：正文只有 `## 索引` 与 `## AI 判级` 两节。
`required_docs` 使用语义角色：unresolved 只包含 `summary`；其余路由至少包含
`summary`、`spec`，路由表「文档义务」要求 plan 时再加 `plan`；当本次变更的验收证据不能由
diff review 与 required CI 复现时，再追加 `verification`（判据见 `03` §3
「何时声明 `verification`」）。追加它表示这次变更**欠一份验证记录**，不表示
这次变更要部署——部署与迁移必然需要它，但不是只有它们需要。`documents`
把每个角色映射到同目录的 `<role>-<short-slug>-<YYMMDD>.md`；所有角色共用
2–4 词短 slug。
`route_provider` 是 summary 顶层字段，显式填写 `codex`、`claude` 或 `cursor`，不加入
`## AI 判级` YAML 或 route 八键。`route:` 从 `aisoft-platform/references/route-policy.md`
取规则并按 provider 展开；`skills` 只写具体技能名，不保留义务引用或空/重复/未知项。
provider 与 route 同写判级评论，在确认点 1 展示。人覆盖某格时把哪一格、为什么写进
`override_reason`。历史缺 provider 的文档只读兼容，不批改；执行时显式重新解析，不能猜成 SP。
现有格式检查 PASS 不代表新增 provider 语义或 helper 已实现；实际能力与证据按执行适配合同记录。

按路由表「角色（可选）」绑定角色时，在 summary front matter 与 `route_provider` 同级处写 `roles:`，
其下四个键各占一行、缩进两空格。例如，`route_provider: codex` 的 complex 可以写
`planner: claude`、`plan_reviewer: codex`、`implementer: codex`、`code_reviewer: claude`。
任一审查方有绑定，就在 `required_docs` 声明 `verification` 并在 `documents` 映射其文件。未绑定角色时省略整个
`roles` 块；它不进入 route 八键或「AI 判级」YAML。项目先采用支持角色绑定的发布包，再填写这组字段。
