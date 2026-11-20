---
issue: 454
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/454
change_type: bugfix
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - shared-core
depends_on: []
branch: change/454-plan-ac-range-strict
created: 2026-11-18
updated: 2026-11-20
---

# Implementation plan

## 全局约束与接口

- 只改 spec `git_scope` 列出的文件；`parse_plan` 签名与返回结构不变。
- 认不出的范围或编号写法一律 `ContractError`，不猜语义；消息统一提示改写为 `AC-a–AC-b` 或逐条列出。
- 历史 plan 只读比对，不改写。
- AC 字段语法按 spec（2026-11-20 负责人裁决选项 A 的白名单）实现；本计划因该裁决于 2026-11-20 修订一次，修订前的执行回执只作历史证据，T01、T02 按修订后的计划重新开始与记录。
- 停止条件：需要改 broker、技能、CI 或安装器；历史比对中被拒绝的票超出 #427 T02、#430 T02、#450 T01、#451 T01、#451 T02，或其中任何一张对应的 Issue 未关闭；同一根因连续三次失败。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 严格 AC 解析、回归用例、模板说明与 1.25.1 发版 | - | pending |
| T02 | 历史比对、反向证明、完整 smoke 与交叉审查证据 | T01 | pending |

## T01：严格 AC 解析与发版

- **交付/范围**：`ticket_execution.py` 抽出 AC 提取函数并按 spec 语法实现；`test_ticket_execution.py` 加 Issue 四类写法、Codex 各轮反例与合法列表的用例，并加同一张票重复 AC 字段的整票用例；`field` 所在的 plan 解析对 AC 字段要求每票恰好一个；plan 模板 AC 行写明范围写法并刷新 digest；`usage-bundle.sh --release 1.25.1 --compatibility patch`。不含 smoke 全量与交叉审查。
- **blocked_by**：无
- **AC**：AC-1、AC-4、AC-5
- **接口/约束**：见全局约束。新函数为模块内私有，不加入公共接口。
- **验证**：`PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py`；`bash codex/tools/change-template-sync.sh --verify-digest`；`bash codex/tools/usage-bundle.sh --verify`
- **Expected**：单测全部 OK 且含新用例；digest 检查通过；bundle 读回 `VERIFIED 1.25.1`。不覆盖完整 smoke。
- **停止条件**：见全局约束；`--release` 改动 `usage/bundle.json` 之外的文件时停下。

## T02：历史比对、反向证明与完整 smoke

- **交付/范围**：用改动前后两份解析器对 `docs/changes/` 全部可解析 plan 逐票比对；把 AC 提取临时恢复为旧正则跑新用例记录失败后还原；完整 smoke；Codex 只读交叉审查候选 head 并登记证据索引；写 verification。
- **blocked_by**：T01
- **AC**：AC-1–AC-5
- **接口/约束**：反向证明只在工作区临时改动，不提交；交叉审查只读。
- **验证**：`LC_ALL=C bash codex/tests/smoke.sh`；比对脚本输出记入 verification；`git status --porcelain` 在反向证明后为空
- **Expected**：smoke 退出 0；比对中符合白名单的票结果不变，只有 #427 T02、#430 T02、#450 T01、#451 T01、#451 T02 改为报错且对应 Issue 均已关闭；反向证明至少一条新用例失败。不覆盖下游项目的 plan。
- **停止条件**：见全局约束。

## Expected touch points

- T01：`codex/runtime/aisoft_loop/ticket_execution.py`、`codex/runtime/tests/test_ticket_execution.py`、`templates/docs/changes/_template/plan.md`、`codex/config/change-template-sync.json`、`usage/bundle.json`
- T02：本目录 verification、`docs/governance/review-evidence-index.md`

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | `test_ticket_execution` 新用例 |
| AC-2 | T02 历史比对脚本输出 |
| AC-3 | 反向证明记录与完整 smoke |
| AC-4 | `change-template-sync.sh --verify-digest` |
| AC-5 | `usage-bundle.sh --verify` |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。
<!-- execution-evidence:end -->

## 部署与回滚

无部署影响。回滚为 revert 本 PR 并发布下一个补丁版本。
