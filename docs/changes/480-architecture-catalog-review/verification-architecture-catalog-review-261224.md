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
  - platform-governance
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
- 本记录负责证明 spec 的全部 8 条验收标准。
- 确认点 1：负责人 2026-12-24 20:46（北京时间）在本票线程答复「批准」，对象是合同提交 `284403aa34c577fa5d1f748fb55a31a4b0bfaf24` 与随附四点（版本更新、提前 30 天提醒、改写 AC-2、模板代替 `to-spec` 和 `to-tickets`）。只授权合同内实施，不含推送、PR、合并、安装和部署。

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
| 在 scratch 克隆里提交存档、新 revision 并模拟发布 1.31.0（只换 revision 和日期，未换组件版本） | `usage-bundle.sh --verify`、`test-usage-bundle.sh`、`test-aisoft-entry.sh`、`test-installer-source-guard.sh`、`test-platform-readiness.sh` 退出 0；`check-project-leak.py` 因存档 3 处命中未登记失败；`test-project-check.sh`、`test-architecture-install.sh` 因固定 revision 与日期失败；`test-installed-drift.sh` 到 110 秒限时前 30 个用例通过、无失败，未跑完 |
| 用该克隆的 `aisoft-project-check.sh` 检查两个真实检出 | LocalWMS `PASS: architecture-lock` 并提示固定 `2026.09.0`；SFMDigitalBoard `GAP: architecture-lock — DOCKERFILE_DECLARATION_REQUIRED`；两者另有与本票无关的 GAP |
| 官方版本读数 | 见 spec D4。来源：nodejs.org、npm 与 NuGet 官方源、dotnet/core 发布清单、postgresql.org、sqlite.org、nginx.org、GitHub 官方发布页、Docker Hub 官方镜像、Ubuntu 与 Microsoft 官方页 |

LocalWMS 与 SFMDigitalBoard 用的是本机检出，只读，未取回远端，SFMDigitalBoard 检出停在 `3bb6b78`。

`to-spec`、`to-tickets` 带 `disable-model-invocation`，只能由人触发，本会话没有调用，spec 与 plan 按平台模板写成。这一替代负责人在确认点 1 批准。

## 方案核对

本票未绑定 `roles`，这不是正式的角色方案审查，只作确认点 1 的参考。

| 轮次 | 审查方 | 核对对象 | 结论 | 发现与处置 |
|---|---|---|---|---|
| 1 | Codex `gpt-6.3-astra` / high（Herdr `t1nb`，只读，工具读回相符） | `42a9aa09b6708725d0e92b7705ff2219815d3a44` | FAIL | 7 条阻断、5 条非阻断，全部采纳，处置见下 |
| 2 | 同上，同一会话 | `bdc21b5024b257dd3fbda650e8288b52dd55602f` | FAIL | F04、N01 两条阻断，N02 到 N05 非阻断，F07 待负责人确认。均已采纳，处置见下 |

第 1 轮处置：

- F01 提醒票的必测依赖未发布的使用包：原 T02、T03 合并为一票，依赖使用包的测试只在发布后跑。
- F02 重写旧参考 lock 违反 ADR 0007：参考文件不动，改由存档目录校验，四个文件移出 `git_scope`。
- F03 缺治理步骤：新增 G0 独立提交并停止，补 `platform-governance`。原 D7「去掉目录里的项目名」取消，避免第二次治理改动。
- F04 2027-01-31 的时间上限：AC-1 分开真实日期与固定日期，AC-2 写明截止日，真实日期终验归 T02。
- F05 整体 revert 违反发布历史只追加：改为向前修复。
- F06 「只剩」不准确：改为首个诊断，并写明之后还有 `LOCK_DRIFT`。
- F07 两个必用技能由模板替代：写进 `override_reason`，提请负责人在确认点 1 确认。
- F08 到 F12：改掉裸 `git show`，补发布参数与 ShellCheck 命令，写清组件系列与状态的区别、异常路径、提醒覆盖范围和下游边界。

第 2 轮剩余两条阻断和四条非阻断也已采纳，改在第 2 轮之后，**修改后的文字没有再送审**：

- F04 真实日期证据：T01 也承担 AC-1，定稿当天校验一次，T02 终验当天再校验一次。
- N01 并行发版：执行期间 `origin/main` 前进时，必测在固定到 `change_base` 的独立克隆里跑，最终集成时再对真实主干验证。写清同号重发的条件。
- N02 到 N05：固定 `change_base` 的取法，统一「组件 `state`」措辞，改正守卫理由，Codex 抽查列为后置审查。

第 2 轮确认 `git_scope` 的 61 个路径没有漏列或明显多列，G0、T01、T02 的执行顺序走得通。

审查方没有网络，spec D4 的官方版本与期限未经第二方核实，实施当天重读，代码审查时抽查。

## 整批基线

```aisoft-execution
{
  "change_base": "bea0489f76acbaf5eff1d4a8db1edc21f909dc2f",
  "tickets": {}
}
```

批准后 #469 合并，`origin/main` 从 `2bd448c7` 前进到 `bea0489f`，使用包到 1.31.0。本分支从未推送，也没有开始回执，于是在 G0 之后变基到新主干，`change_base` 随之取 `bea0489f`。两个主干之间 `architecture/` 零 diff，存档字节不受影响。合同四份文档在变基前后内容相同，批准时的合同提交 `284403aa` 对应变基后的 `dfab81c2`。

## 治理步骤 G0

提交 `1189551b1c0a4c6b72b8c3bea845f0d698a540e6`（变基前为 `8e8d9e23`，以下结果都在变基后重跑），11 个文件，都在 spec D7 之内。提交后写者停止，由新会话接手。

| 检查（2026-12-24） | Result | Evidence |
|---|---|---|
| 存档六个文件与 change_base 的 Git blob | PASS | 六个 blob id 逐个相等，目录规范化哈希为 `1a2b8cfdf0bd315e5fb1b7c0ff7856861e40ce35e905d3bdbe17902eb537f334` |
| `python3 -B codex/tests/check-project-leak.py` | PASS | `5 baseline files, 15 hits; site 7 files, 29 hits`，原为 4 个文件、12 处 |
| 架构单元测试（含存档哈希） | PASS | `Ran 101 tests in 16.232s`，`OK` |
| `test_project_leak.py` | PASS | `OK` |
| smoke 里的两条参考校验，单独运行 | PASS | windows、sqlite 均 rc=0，日期 2026-09-05 |
| `bash codex/tests/test-architecture-install.sh` | PASS | `architecture installer idempotence: PASS` |
| `bash -n` 与 ShellCheck（`smoke.sh`） | PASS | 退出 0 |
| `usage-bundle.sh --verify --baseline-ref origin/main` | FAIL（预期） | 只报 `usage/CONTRACT.md` 与 1.31.0 不一致，T02 发布后消除 |
| 基线：`bea0489f` 的 `CI / verify (push)`，含全量 smoke | PASS | broker 读回 `success`。本机全量 smoke 在 scratch 克隆里另跑，结果由 T02 补记 |

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01、T02 | NOT RUN | 未开始 |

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
