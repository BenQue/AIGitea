---
issue: 487
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/487
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - functional-change
  - shared-core
  - external-contract
depends_on:
  - 483
  - 486
branch: change/487-fetch-main-head
created: 2026-12-24
updated: 2026-12-25
---

# #487 实施计划

## 全局约束与接口

- 接口、错误码和 `06` 的文字以映射 spec 为准。只改 spec `git_scope` 列出的文件。
- **开工前提**：#483 与 #486 已合并，2026-12-25 已满足。本分支从未推送，合同提交已移到含两者的主线并更新 change_base。#486 改了路由表，开始回执绑定的是新表。
- **审查安排**：共两次。合同按 #483 的最终代码核对之后，G0 之前，由 Codex 只读审合同。提交 PR 之前，由一个 Codex 会话审整张票，最多两轮，第二轮只看修复。仍有未解决的发现时交负责人裁决。
- **G0 治理步骤**：首张开始回执之前，由当前写者把 spec 固定的文字写进 `06`，并在它的来历表补一行，单独一个提交后停写。新会话重读合同、G0 差异和现行规则，接管后开始 T01。
- 首张开始回执之后，开发中途不整合主线。期间主线前进的，必测改在独立克隆里跑，把克隆的 `origin/main` 固定为 change_base 并记进验证记录。这不代替整合后的验证。
- **提交前整合主线**（办法与 #486 相同）：先生成线性历史的审查候选。主线前进过才整合一次，先用单独提交撤回本票未发布的使用包版本和会冲突的行，再做无冲突的 merge commit，然后按最新主线追加新的次版本，用真实的 `origin/main` 重跑全部验证。整票审查若已经完成，由原审查会话核对整合后的净差异，不沿用整合前的结论。
- 会话自带 `GIT_EDITOR` 时，单测与 smoke 用 `env -u GIT_EDITOR` 运行。
- 型号按选型表 V1.0。合同与 G0 用 Opus 5.6 / high。T01 由新会话用 Sonnet 5.6 / high。代码审查用 Codex GPT-6.3-Astra / high。每个会话读回实际配置并记录。
- 停止条件：合同冲突、必须改范围外文件、必须改变推送行为、同一根因连续失败三次，以及 `03` §8 的其他条件。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 两种入口返回可信的主线提交号，并随使用包发布 | - | done |

## T01：返回并核对 `main_head`

- **交付/范围**：在 `broker.py` 抽出取回并核对主线的内部函数，供 `git.fetch.main` 与推送共用，成功回执增加 `main_head`。补两种入口的测试。追加使用包版本。不改其他操作的输出。
- **初选型号**：Sonnet 5.6
- **初选强度**：high
- **选型理由**：行为、错误码和断言都已决定，核对逻辑在推送路径已有现成写法，属常规开发。
- **blocked_by**：无
- **AC**：AC-1–AC-7
- **接口/约束**：先写失败的测试，再改代码。推送路径的远端调用次数、顺序、异常类型、错误码、错误信息和 #483 的阶段划分保持不变，传输前与推送后的两次主线复读各自保留，不用首次读到的值代替。S7、S8 的用例先在改代码之前跑通并留下记录，再改代码。假远端要拒绝未声明的远端名，不让命令落到真实网络。测试用本地假远端和假传输，不碰真实远端。使用包版本取主线最新版本的下一个次版本，兼容级别为 minor。
- **验证**：运行 `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_project_declared_source tests.test_project_source_e2e tests.test_main_integration`、`bash codex/tests/test-host-access-broker.sh`、`bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`、`bash codex/tools/aisoft check-change-documents`、`env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh` 和 `git diff --check origin/main HEAD`。按下方样例逐项核对，并在临时副本中做反向证明。另由 Claude 用源码版 broker 对平台仓的真实远端取回一次主线，核对返回的提交号与远端一致。
- **Expected**：命令均退出零。样例结果与下表一致，反向证明逐一变红。真实远端只验证一次正常取回。没有覆盖已安装的 broker 和重装后的读回。
- **停止条件**：不改变推送行为就做不到，或发现代码与本 spec 的前提不符。

### 样例

| 编号 | 输入 | 预期 |
|---|---|---|
| S1 | 站点入口，主线正常 | 返回体逐字段比对，只比原来多 `main_head`，等于远端与跟踪分支 |
| S2 | 项目入口，主线正常 | 同 S1 |
| S3 | 远端名为 `gitea`，另有一个 `origin` | 核对实际命令参数，只访问 `gitea`，提交号正确。两个远端内容相同时，访问 `origin` 也要失败 |
| S4 | 取回之后、读回之前主线前进 | `BASE_BRANCH_STALE`，没有成功回执 |
| S4b | 同 S4，且另一会话已把跟踪分支更新到同一新值 | 成功，`main_head` 是远端当前的新提交 |
| S4c | 取回成功，读回命令非零退出 | `HOST_COMMAND_FAILED`，没有成功回执 |
| S5 | S4 之后重跑 | 成功，返回新提交号 |
| S6 | 读回为空、两条、短号、大写、别的分支 | 各自 `RESPONSE_SCHEMA_INVALID` |
| S7a | `git.push.change` 与 `git.push.change.expected` 正常推送 | 成功回执和完整的远端调用序列与改动前一致 |
| S7b | 两种推送，首次取回之后、首次读回之前主线前进 | `BASE_BRANCH_STALE`，未读目标分支。#483 操作的 `push` 整体比对：`first_error` 为 `remote` 阶段的 `BASE_BRANCH_STALE`，`possible_write` 为 false，`write_status` 与 `ledger.status` 为 `NOT_ATTEMPTED`，`remote_known` 为 false，`observed_remote_head` 为 null |
| S7c | 两种推送，首次读回命令失败、首次读回格式非法、本地跟踪分支读取失败 | 异常类型、错误码与改动前一致，前两者为 `HOST_COMMAND_FAILED`、`RESPONSE_SCHEMA_INVALID`。#483 操作的 `push` 整体比对，阶段为 `remote` |
| S8 | `git.fetch.change` 分支存在、不存在，以及读取与取回之间分支移动 | 输出与改动前一致，移动时为 `REMOTE_BRANCH_MOVED` |

### 反向证明

| 编号 | 故意改坏 | 应失败的样例 |
|---|---|---|
| M1 | 直接返回本地跟踪分支，不读远端 | S4 |
| M2 | 读远端但不比较 | S4 |
| M3 | 固定读 `origin` | S3 |
| M4 | 不检查读回格式 | S6 |
| M5 | 推送多读一次远端 | S7a |
| M6 | 共用函数提前进入下一阶段再报错 | S7b |
| M7 | 返回体漏掉一个原有字段 | S1 |

## Expected touch points

- G0：`06-运维手册与踩坑集.md`。
- T01：`broker.py`、两份测试、`usage/bundle.json`。
- 审查通过后：映射 verification 与审查证据索引本票一行。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | S1、S2，反证 M7 |
| AC-2 | S3，反证 M3 |
| AC-3 | S4、S4b、S4c、S5，反证 M1、M2 |
| AC-4 | S6，反证 M4 |
| AC-5 | S7a、S7b、S7c、S8，反证 M5、M6，清单与参数的差异审阅 |
| AC-6 | 对照 spec 固定文字审阅 `06` |
| AC-7 | 使用包核对、历史逐字节比较、smoke |

## 执行证据

<!-- execution-evidence:start -->
T01 已完成。回执、命令结果、样例对照和反向证明记在本票 Verification。
<!-- execution-evidence:end -->

## 部署与回滚

本票不部署。合并后由负责人在 Mac 和 VM 重装 broker，会话再读回两台的已安装内容。Claude 和 Codex 各用 Mac 上已安装的 broker 取回一次主线，确认都能拿到 `main_head`，结果写进 Issue 评论。回滚见 spec。
