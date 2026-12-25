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
- **G0 治理步骤**：首张开始回执之前，由当前写者把 spec 固定的文字写进 `06`，单独一个提交后停写。新会话重读合同、G0 差异和现行规则，接管后开始 T01。
- 首张开始回执之后，开发中途不整合主线。提交前主线有变化时用 merge commit 整合一次，重新发布版本并复审。
- 会话自带 `GIT_EDITOR` 时，单测与 smoke 用 `env -u GIT_EDITOR` 运行。
- 型号按选型表 V1.0。合同与 G0 用 Opus 5.6 / high。T01 由新会话用 Sonnet 5.6 / high。代码审查用 Codex GPT-6.3-Astra / high。每个会话读回实际配置并记录。
- 停止条件：合同冲突、必须改范围外文件、必须改变推送行为、同一根因连续失败三次，以及 `03` §8 的其他条件。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 两种入口返回可信的主线提交号，并随使用包发布 | - | pending |

## T01：返回并核对 `main_head`

- **交付/范围**：在 `broker.py` 抽出取回并核对主线的内部函数，供 `git.fetch.main` 与推送共用，成功回执增加 `main_head`。补两种入口的测试。追加使用包版本。不改其他操作的输出。
- **初选型号**：Sonnet 5.6
- **初选强度**：high
- **选型理由**：行为、错误码和断言都已决定，核对逻辑在推送路径已有现成写法，属常规开发。
- **blocked_by**：无
- **AC**：AC-1–AC-7
- **接口/约束**：先写失败的测试，再改代码。推送路径的远端调用次数、顺序和错误码保持不变。测试用本地假远端和假传输，不碰真实远端。使用包版本取主线最新版本的下一个次版本，兼容级别为 minor。
- **验证**：运行 `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_project_declared_source tests.test_project_source_e2e tests.test_main_integration`、`bash codex/tests/test-host-access-broker.sh`、`bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`、`bash codex/tools/aisoft check-change-documents`、`env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh` 和 `git diff --check origin/main HEAD`。按下方样例逐项核对，并在临时副本中做反向证明。另由 Claude 用源码版 broker 对平台仓的真实远端取回一次主线，核对返回的提交号与远端一致。
- **Expected**：命令均退出零。样例结果与下表一致，反向证明逐一变红。真实远端只验证一次正常取回。没有覆盖已安装的 broker 和重装后的读回。
- **停止条件**：不改变推送行为就做不到，或发现代码与本 spec 的前提不符。

### 样例

| 编号 | 输入 | 预期 |
|---|---|---|
| S1 | 站点入口，主线正常 | 返回 `main_head`，等于远端与跟踪分支 |
| S2 | 项目入口，主线正常 | 同 S1 |
| S3 | 远端名为 `gitea`，另有一个 `origin` | 只访问 `gitea`，提交号正确 |
| S4 | 取回之后、读回之前主线前进 | `BASE_BRANCH_STALE`，没有成功回执 |
| S5 | S4 之后重跑 | 成功，返回新提交号 |
| S6 | 读回为空、两条、短号、大写、别的分支 | 各自 `RESPONSE_SCHEMA_INVALID` |
| S7 | `git.push.change` 与 `git.push.change.expected` 推送成功，以及推送时主线前进 | 输出与远端调用序列和改动前一致 |
| S8 | `git.fetch.change` 分支存在与不存在 | 输出与改动前一致 |

### 反向证明

| 编号 | 故意改坏 | 应失败的样例 |
|---|---|---|
| M1 | 直接返回本地跟踪分支，不读远端 | S4 |
| M2 | 读远端但不比较 | S4 |
| M3 | 固定读 `origin` | S3 |
| M4 | 不检查读回格式 | S6 |
| M5 | 推送多读一次远端 | S7 |

## Expected touch points

- G0：`06-运维手册与踩坑集.md`。
- T01：`broker.py`、两份测试、`usage/bundle.json`。
- 审查通过后：映射 verification 与审查证据索引本票一行。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | S1、S2，反证 M1 |
| AC-2 | S3，反证 M3 |
| AC-3 | S4、S5，反证 M1、M2 |
| AC-4 | S6，反证 M4 |
| AC-5 | S7、S8，反证 M5，清单与参数的差异审阅 |
| AC-6 | 对照 spec 固定文字审阅 `06` |
| AC-7 | 使用包核对、历史逐字节比较、smoke |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。实际记录写入映射 verification。
<!-- execution-evidence:end -->

## 部署与回滚

本票不部署。合并后由负责人在 Mac 和 VM 重装 broker，会话再读回两台的已安装内容。Claude 和 Codex 各用 Mac 上已安装的 broker 取回一次主线，确认都能拿到 `main_head`，结果写进 Issue 评论。回滚见 spec。
