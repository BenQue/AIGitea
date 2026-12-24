---
issue: 480
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/480
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - functional-change
  - shared-core
  - external-contract
depends_on: []
status: pending
branch: change/480-architecture-catalog-review
created: 2026-12-24
updated: 2026-12-24
---

# #480 · 验证记录

## 基线与范围

- 基线：`origin/main` = `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`
- 环境：负责人的 Mac。写合同的会话读回为 `claude-opus-5-6` / `high`。
- 本记录负责证明 spec 的全部 8 条验收标准。实施未开始。

## 方案阶段核实（2026-12-24）

以下只支撑合同，不算验收结果。

| 检查 | 结果 |
|---|---|
| LocalWMS 声明与 lock 按不同日期校验现有目录 | 10-20 与 11-02 通过；11-03、12-05 报 `SOURCE_REVIEW_OVERDUE`；12-06 报 `CATALOG_REVIEW_OVERDUE` |
| 在 scratch 副本里存档 `2026.09.0`、只换 revision 和日期后，以 2026-12-24 校验 LocalWMS | 传 `--catalog-releases` 时 `valid: true`，固定 `2026.09.0`、当前 `2026.12.0`；不传时 `PROJECT_CATALOG_MISMATCH` |
| 同一副本校验 SFMDigitalBoard | 12-24 报 `DOCKERFILE_DECLARATION_REQUIRED`；2027-02-01 报 `COMPONENT_EOL`（npm 10） |
| 目录哈希 | 平台 `catalog.json`、两个项目 lock 的 `catalog_sha256` 都是 `1a2b8cfdf0bd315e5fb1b7c0ff7856861e40ce35e905d3bdbe17902eb537f334` |
| 两个项目使用包里的目录与两份 profile | 与 change_base 逐字节一致 |
| 级联范围 | 副本里只换目录和 profiles 时，架构测试 101 条中大面积失败，涉及 spec `git_scope` 列出的夹具和测试 |
| 基线架构测试 | `Ran 101 tests in 14.229s`，`OK` |
| npm 官方公告批量接口 | `next@16.3.0` 命中 19 条，其中 critical 5 条；`fastify@5.12.3` 命中 2 条；查询的 `next@16.5.3`、`fastify@5.12.10` 未命中 |
| 官方版本读数 | 见 spec D4。来源：nodejs.org、npm 与 NuGet 官方源、dotnet/core 发布清单、postgresql.org、sqlite.org、nginx.org、GitHub 官方发布页、Docker Hub 官方镜像、Ubuntu 与 Microsoft 官方页 |

LocalWMS 与 SFMDigitalBoard 用的是本机检出，只读，未取回远端，SFMDigitalBoard 检出停在 `3bb6b78`。

`to-spec`、`to-tickets` 是只能由人触发的技能，本会话无法调用，spec 与 plan 按平台模板写成。

## 方案核对

本票未绑定 `roles`，这不是正式的角色方案审查，只作确认点 1 的参考。

| 轮次 | 审查方 | 核对对象 | 结论 | 发现与处置 |
|---|---|---|---|---|
| 1 | 待填写 | 待填写 | NOT RUN | 待填写 |

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| 实施验证 | NOT RUN | 等确认点 1 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 未实施 |
| AC-2 | NOT RUN | 未实施 |
| AC-3 | NOT RUN | 未实施 |
| AC-4 | NOT RUN | 未实施，初查不算复核 |
| AC-5 | NOT RUN | 未实施 |
| AC-6 | NOT RUN | 未实施 |
| AC-7 | NOT RUN | 未实施 |
| AC-8 | NOT RUN | 未实施 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex | 待填写 | NOT RUN | 待填写 |

## 遗留风险与未完成项

- 全部验收标准未执行。
- 下游事项见 spec「接口、数据与兼容性影响」，都不在本票实施。
