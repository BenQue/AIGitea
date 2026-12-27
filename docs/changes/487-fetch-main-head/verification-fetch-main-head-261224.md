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
status: pending
branch: change/487-fetch-main-head
created: 2026-12-24
updated: 2026-12-25
---

# #487 验证记录

## 基线与范围

- 起草基线：2026-12-24 经 broker `git.fetch.main` 后，`origin/main` = `13d9fc890319c67758f1c6ff3f6e630550852218`。2026-12-25 #483、#486 合并后，合同提交移到新基线 `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`，没有冲突，本分支此前从未推送。
- 环境：本机 Mac，worktree `worktrees/issue-487-fetch-main-head`。
- 合同起草会话：Claude Code 会话 `ca2c9948-eaeb-4ddb-a42c-202aec4ef35f`，起草期间的原始记录逐条读回 `claude-opus-5-6` / `high`。
- 本记录证明 AC-1 至 AC-7。T01 已完成，见「T01 实现记录」。整票审查已通过，重装和 CI 还没有发生。
- T01 实现会话：Claude Code 会话 `a6dcb024-b299-4cf3-9aa2-df1e0f8e1eef`，`claude-sonnet-5-6` / `high`。本会话没有 `get_session` 工具，从会话记录读回，环境变量 `CLAUDE_EFFORT` 同为 `high`。

## 批准记录

- 确认点 1：负责人 2026-12-24 22:42 在 AIGitea 项目线程「审核模型选型实施设计 R1」回复「批准」，对应的问题是批准 #487 合同，并同意在 #483 合并后开始本地实现。消息标识 `cmsg_01XBx4ZKP7wpjum5fhJ75idADHDDUc6Fku8U7BA4xUaAup`。
- 审查安排补充：负责人 2026-12-24 22:53 在项目聊天回复「同意，按你的建议：一张票只审两次：动手前审合同，交 PR 前用一个会话审整张票，最多两轮。」消息标识 `cmsg_01XBx4ZKP7wpjum5fhJ75idAHH29WiKevVNZjwrioNo6ER`，由项目协调会话附原文转来。plan 据此补一条，范围、验收与任务不变。
- 实际运行的安排：负责人 2026-12-24 22:55 回复「同意」，对应的建议是交 PR 前只由 Claude 用源码版对真实远端取回一次主线，重装后 Claude 和 Codex 各用已安装的 broker 取回一次。消息标识 `cmsg_01XBx4ZKP7wpjum5fhJ75idA7oDZiNbotNCNFvuYro53Ee`。
- 合同审查后的 AC-3 调整：负责人 2026-12-25 21:04 已确认，见「交叉审查」。
- 开工前提未满足时不做 G0，不建立开始回执。

## 起草阶段核对

| 事实 | 依据 |
|---|---|
| `git.fetch.main` 取回后直接返回，没有提交号 | `broker.py` 的 `_git`，起草基线第 2714 至 2716 行 |
| 推送路径已有取回、读远端、比较三步，不一致时报 `BASE_BRANCH_STALE` | 同一函数的推送分支与 `_read_main_head` |
| 项目入口继承同一实现 | `project_source.py` 的操作集合与 `ProjectSourceBroker` |
| 现有操作中没有能给出主线提交号的只读操作 | `host-access-broker.json` 的操作清单 |
| 现有测试的假远端对 `ls-remote` 固定返回 change 分支，需要随本票调整 | `test_host_access.py` 的非 `origin` 远端用例 |
| #483 已批准并在实施，已改 `broker.py` 的 `_git`、两份测试、`06` 和使用包 | 其工作树提交 `cf6bd971` |

### 开工前按新基线复核

| 合同前提 | 结果 |
|---|---|
| `git.fetch.main` 仍然取回后直接返回，没有提交号 | 成立，`broker.py` 第 2945 至 2947 行 |
| 推送仍是取回、`_read_main_head`、比较三步，错误码 `BASE_BRANCH_STALE` | 成立，第 2962 至 2965 行。#483 的新操作与旧推送共用这一段 |
| #483 给推送加了分阶段的失败说明 | 主线取回处在它的 `remote` 阶段。抽出共用函数不改变阶段的进入顺序，由 S7 覆盖两种推送 |
| 项目入口继承同一实现 | 成立，`project_source.py` 的操作集合含 `git.fetch.main` |
| `06` 的插入位置 | 成立，§1.0 说明远端名的段落之后、「推送语义」之前 |
| 路由 | 按 #486 的新路由表重新解析，仍命中 R3、G1，文档义务 D4，路由卡不变 |

## 执行结果

命令都在提交 `161bea4f2633dd80bc93399780c3786ce149e69f` 上运行，原始输出在本机 `~/.local/share/aisoft-control/487/t01/`。

| Command / check | Result | Evidence |
|---|---|---|
| `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_project_declared_source tests.test_project_source_e2e tests.test_main_integration` | PASS | 313 项，276.250 秒。改代码前同一命令在 `bf82f5e1` 上是 302 项全过（`baseline-unit.log`、`unit-final.log`） |
| `bash codex/tests/test-host-access-broker.sh` | PASS | `host access broker shell and installer tests passed`（`checks.log`） |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS | `VERIFIED 1.36.0 sha256:9da5b1fdbdccbe4c9dad478518952442838c76b5baa7e58211cc4eaf0ef20967` |
| `bash codex/tools/aisoft check-change-documents` | PASS | `changes=226 pass=2 gap=0` |
| `env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh` | PASS | 末行 `Codex platform static smoke checks passed.`，退出 0，21:22 至 21:44，其间含全部 runtime 单测（`smoke.log`） |
| `git diff --check origin/main HEAD` | PASS | 退出 0 |

运行时 `origin/main` 是 `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`，等于 change_base。主线没有前进，没有用独立克隆。没有改 shell 文件，未另跑 `bash -n` 和 ShellCheck。

过程中有一次失败运行：改完 `broker.py`、还没发布新使用包时，四个单测模块 313 项里有 11 个 ERROR（`unit-after.log`），都在 `test_project_source_e2e`，夹具调用 `usage-bundle.sh --adopt` 时失败。`--verify` 报包成员 `broker.py` 与最新版本不一致。发布 1.36.0 后同一命令全过。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | S1、S2 逐字段比对整个返回体，远端主线先前进再取回。反证 M7 |
| AC-2 | PASS | S3：远端名为 `gitea`，另有 `origin`，实际命令只访问 `gitea`。反证 M3 |
| AC-3 | PASS | S4、S4b、S4c、S5。反证 M1、M2 |
| AC-4 | PASS | S6 五个子例。反证 M4，五个子例各自变红 |
| AC-5 | PASS | S7a、S7b、S7c、S8 在改代码前后都通过，#483 原有用例不改且通过。反证 M5、M6。清单、参数、身份、CLI 与项目入口源码相对 change_base 没有差异 |
| AC-6 | PASS | `06-运维手册与踩坑集.md` 第 82 行与 spec 固定文字逐字一致，位置在 §1.0 远端名说明之后、「推送语义」之前，来历表有 #487 一行 |
| AC-7 | PASS | 1.35.0 及以前的发布记录与 `origin/main` 逐项相同，只追加 1.36.0（minor），相对 1.35.0 只有 `broker.py` 的摘要变化。全量单测与 smoke 通过 |

## T01 实现记录

开工前重读了 AGENTS.md、四份合同、G0 的 `06` 差异和 `execution-adapter.md`。起点 `bf82f5e1231e459856a06b7e9e6fdd7fcad925fd`，工作树干净，`claim-worktree --takeover` 返回 `taken-over`，之后用 `prepare-ticket 487 T01` 取开始回执。

实现：`broker.py` 抽出 `_fetch_main`（取回、直接读远端主线、与跟踪分支核对），`git.fetch.main` 与两种推送共用。成功回执多一个 `main_head`。其他操作的输出和推送的远端调用顺序不变。

提交：`d34577f4` 是改代码前的 S7a 至 S7c、S8，此时 `broker.py` 与 `bf82f5e1` 相同（blob `e7df1a70`）。`161bea4f` 是实现、S1 至 S6 和使用包 1.36.0。

### 样例

用例在 `test_host_access.py`，S2 在 `test_project_declared_source.py`。

| 编号 | 用例 | 改代码前 | 改代码后 |
|---|---|---|---|
| S1 | `test_fetch_main_returns_the_head_read_from_the_remote` | 红：缺 `main_head` | PASS |
| S2 | `test_fetch_main_returns_the_head_read_from_the_declared_remote` | 红：缺 `main_head` | PASS |
| S3 | `test_fetch_main_reads_only_the_declared_remote` | 红：缺 `main_head` | PASS |
| S4、S5 | `test_fetch_main_refuses_a_main_that_moved_then_succeeds_on_rerun` | 红：没有抛错 | PASS |
| S4b | `test_fetch_main_accepts_a_tracking_ref_already_moved_to_the_same_head` | 红：缺 `main_head` | PASS |
| S4c | `test_fetch_main_without_a_readback_reports_no_success` | 红：没有抛错 | PASS |
| S6 | `test_fetch_main_refuses_a_malformed_readback` | 红：五个子例都没有抛错 | PASS |
| S7a | `test_push_receipts_and_remote_calls_are_unchanged` | PASS | PASS |
| S7b | `test_push_refuses_a_main_that_moves_between_fetch_and_read` | PASS | PASS |
| S7c | `test_push_keeps_the_errors_of_a_failed_main_read` | PASS | PASS |
| S8 | `test_fetch_change_output_is_unchanged` | PASS | PASS |

S7a 对两种推送各做首次发布、增量发布和无可推送三步，回执逐字段比对（guard 的四个字段含临时路径和哈希，只比对字段是否出现），远端命令序列整体比对。S1 至 S6 改代码前的红灯记录在 `s1-s6-red.log`，S7、S8 改代码前的绿灯记录在 `s7-s8-before.log`。

原有用例 `test_alphaapp_uses_gitea_remote_and_preserves_github_origin` 的假远端对任何 `ls-remote` 都返回 change 分支，改为按请求的 ref 返回，并预置 `gitea/main`。

### 反向证明

每个变异在 `git archive 161bea4f` 导出的独立副本里只改一处，替换须恰好命中一次，跑 S1 至 S8 全部 11 项。本工作树没有改动。未改坏的对照组 11 项全过。脚本与各变异日志是 `mutate.py`、`reverse-proof.log`、`mutants/*.log`。

| 编号 | 故意改坏 | 应失败 | 实际变红 |
|---|---|---|---|
| M1 | 直接返回本地跟踪分支，不读远端 | S4 | S1、S2、S3、S4、S4c、S6、S7a、S7b、S7c |
| M2 | 读远端但不比较 | S4 | S4、S7b、S7c |
| M3 | 固定读 `origin` | S3 | S3 |
| M4 | 不检查读回格式 | S6 | S6、S7c |
| M5 | 推送多读一次远端 | S7a | S7a |
| M6 | 共用函数提前进入下一阶段再报错 | S7b | S7b、S7c |
| M7 | 返回体漏掉 `identity` | S1 | S1、S2、S3、S4、S4b |

### 源码版 broker 对真实远端

2026-12-25 21:19 从本 worktree 运行 `bash codex/tools/host-access-broker.sh --project aisoft-platform --operation git.fetch.main`，只取回主线，一次，没有推送。当时 HEAD 是 `d34577f4`，`broker.py` 是未提交的定稿 blob `c14ca522`，与 `161bea4f` 里的相同。脚本与已安装的 wrapper 逐字节相同，从源码树运行时使用源码 runtime 和源码清单。

返回 `status=PASS`、`identity=aisoft-platform-agent`、`remote_name=origin`、`main_head=28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`。随后 `git ls-remote --heads origin refs/heads/main` 读到同一个提交号，取回前后的 `origin/main` 也是它（`real-remote.log`）。

### 没有覆盖与观察

- 没有验证已安装的 broker，也没有做重装后的读回。required CI 没有发生。
- 真实远端只验证了一次正常取回。主线移动、格式错误等失败情形只在本地假远端上验证。取回前主线本来就没有新提交。
- S2 用的是 `project_source_fixture.py` 的假远端（不在本票 `git_scope` 内，未改）。它只映射 `origin`，别的名字会交给本机 Git；夹具仓库只有 `origin`，S2 另外比对了实际命令。整票审查后，S2 已在它外面加一层检查，先拒绝别的远端名。
- `git.fetch.main` 取回成功后，如果本地跟踪分支读取失败，两个 CLI 入口给出 `CONTRACT_INVALID`（`Git rejected objects/operation`），没有成功回执。站点入口已实际运行确认，项目入口按代码判断（`GitError` 是 `ValueError`）。这与推送读跟踪分支失败时的现有处理相同，spec 写的是沿用现有处理，本票未改。plan 的样例没有要求这一项，没有加用例。

### T01 交回后的核对

写者交回合同会话 `ca2c9948-eaeb-4ddb-a42c-202aec4ef35f`，`claim-worktree --takeover` 返回 `taken-over`。该会话读过全部代码、测试与记录的差异，并做了这些核对：

- 重跑 S1 至 S8 和改过的原有用例，共 12 项，全部通过。
- 1.35.0 及以前的发布记录与 `origin/main` 逐项相同，只多 1.36.0。
- 原始日志与上表一致。T01 会话记录里的回复逐条读回 `claude-sonnet-5-6` / `high`。
- 再次取回主线，`origin/main` 仍是 `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`。

核对时改了一处：`test_host_access.py` 里原有用例的一行赋值被 T01 多删了一个空格，已恢复，只影响排版，该用例重跑通过。

## 交叉审查

### 合同审查（动手前）

审查方为 Codex GPT-6.3-Astra / high，只读，由 `cross-review/review.py` 派出，编号 `487-合同`，审查会话 `01a2ad3c-615c-7e00-b1b5-b8c5fbee379c`，回执核对为 `match`。

第 1 轮审 `a8a1e6274b334c47581d88d736c213fa5cadccbf`，结论 FAIL，四条必须修、三条建议、一条小问题。处置：

| 发现 | 处置 |
|---|---|
| B1 别的会话把跟踪分支更新到同一新值时，会返回新提交而不报错，与原 AC-3 的字面不符 | 不加逐次取回的归属判断，改清楚字段含义和 AC-3。此时返回的仍是直接从远端读到的真实主线，提交在本地也可用，满足用途。加 S4b |
| B2 S7、S8 证明不了推送与 #483 失败说明不变 | 采纳。S7 拆成 S7a 至 S7c，S8 补移动的样例，加 M6 |
| B3 主线前进时使用包核对与整合互相卡住 | 采纳，写明整合顺序，办法与 #486 相同 |
| B4 整个 revert 会删掉已发布的使用包版本 | 采纳，改写回滚 |
| N1 取回成功而读回失败的情形 | 采纳，spec 写明，加 S4c、S7c |
| N2 `06` 文字的两处判断条件 | 采纳，改固定文字 |
| N3 原字段与非 `origin` 的断言不够 | 采纳，改 S1、S3，加 M7 |
| L1 现状漏列已有字段 | 采纳 |

第 2 轮只看修复，审 `dde12de4b14aba7a757946bea0db6e219b3803e5`，结论 PASS，回执核对为 `match`。四条必须修都已解决，B1 接受当前修法，未找到会让后续流程得出错误结论的情形。另有两条建议，已采纳：spec 里主线前进的两处概括与 S4b 说法统一，S7c 补本地跟踪分支读取失败的子例。

AC-3 的含义因 B1 有调整，与负责人批准时的字面不同，已另行请负责人确认。负责人 2026-12-25 21:04 在项目聊天回复「同意改，已确认」，对应的问题是 AC-3 是否按建议改成「远端和本地对不上时才报错」，确认后开始写代码。消息标识 `cmsg_01XBx4ZKP7wpjum5fhJ75idA5XgrdjijspTXpVWuuPb6GE`，由项目协调会话附原文转来。

### 整票审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex GPT-6.3-Astra / high | `eda76cc4c6da54a4f04a977667aa718808de69ca` | FAIL | 两条必须修、两条建议，处置见下 |
| 2 | Claude | Codex GPT-6.3-Astra / high | `71254bc0ee37677b41d6fb91c2a5f47a2978cfa5` | PASS | 只看修复。B1 由审查方撤回，B2、N1、N2 已解决，没有新发现 |

审查由 `cross-review/review.py` 派出，编号 `487-整票`，审查会话 `01a2ad90-0159-7e70-bb2b-f3d317cf2d36`，两轮回执核对都为 `match`。第 1 轮审查前由 T01 会话对同一 head 生成审查候选，`mechanical_checks` 为 PASS。

| 发现 | 处置 |
|---|---|
| B1 读回带多余的首尾制表符时仍成功，全零提交号报成 `BASE_BRANCH_STALE` 而不是 `RESPONSE_SCHEMA_INVALID` | 不改，依据见下。审查方第 2 轮撤回这条，接受不改 |
| B2 S2 和原有的 `alphaapp` 用例，假远端会把未声明的远端名交给真实 Git | 采纳。两处都在启动命令之前拒绝 |
| N1 S7a 对推送回执的四个 guard 字段只查是否存在 | 采纳。除临时目录和随机数外，逐项比对内容 |
| N2 S4b 没有证明读过远端 | 采纳。补远端命令序列和跟踪分支的断言 |

**B1 不改的依据**

- 三种输入都不会让调用方拿到错误的提交号。带制表符的两种，返回的仍是远端读到、并与跟踪分支相同的真实提交。全零的一种没有成功回执。
- 多余制表符只有假 runner 造得出来。这一行由本机 Git 按「提交号、制表符、引用名」打印，引用名不允许含制表符，`git check-ref-format` 对这样的名字退出 1。
- 全零提交号在真实流程里到不了读回这一步。在本地裸仓库把主线写成全零后实测，`git ls-remote` 会打印全零，但前一步 `git fetch` 已失败（`not our ref`，退出 128），入口报 `HOST_COMMAND_FAILED`。只剩取回之后主线才变成全零这一种时机，这时与跟踪分支不同，仍被拒绝。
- AC-4 列出的五种格式错误都有样例，都返回 `RESPONSE_SCHEMA_INVALID`。
- 改法有代价。直接收紧 `_read_main_head` 会改变推送的错误码，违反 AC-5。只给取回另写一套检查，与 spec「取回与推送共用，避免同一段核对写两遍」的决定相反，两条路径对同一行输出还会给出不同判断。

**修复后的核对**，在提交 `59ede46748e19f74bb482767bd4a8193dfc67a7b` 上运行，只改了两份测试，`broker.py` 与使用包没有变。原始输出在本机 `~/.local/share/aisoft-control/487/fix1/`：

| 核对 | 结果 |
|---|---|
| plan 的四个单测模块 | PASS，313 项，291.415 秒 |
| 把远端名改错，再截获两处假远端要启动的命令 | 修复前各有一条 `git fetch` 会启动，修复后都没有，用例仍变红 |
| M1 至 M7 重做 | 指定样例全部变红，对照组 11 项全过。S4b 现在也能抓到 M1 |
| 新增 N1a 至 N1c：回执的 `argv` 变空、程序摘要变空、`guard_argv` 少一项 | S7a 各自变红 |
| 换回 `bf82f5e1` 的 `broker.py` 跑收紧后的样例 | S7a 至 S7c、S8 仍通过，S1 至 S6 变红，说明收紧后固定的仍是改动前的推送行为 |

第 2 轮指出，取回之后主线才变成全零时，错误分类仍与 spec 不同（报 `BASE_BRANCH_STALE`），但没有错误的提交号被放行，不要求修改。

第 2 轮之后只加记录，不改代码、测试、使用包和合同。修复后的全量 smoke 与原审查会话的记录核对都在最终候选上做，结果写进确认点 2 候选和 Issue 评论，不回写本文件。

## 执行记录

```aisoft-execution
{
  "change_base": "28bd8b8fee6cb2a3f4b3018842e77925db2b5ace",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 487,
          "branch": "change/487-fetch-main-head",
          "owner": "a6dcb024-b299-4cf3-9aa2-df1e0f8e1eef",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-487-fetch-main-head",
          "provider": "claude",
          "plan_path": "docs/changes/487-fetch-main-head/plan-fetch-main-head-261224.md",
          "semantic_hash": "ca69d46322135b48a7554d11860a7ed0891d27ea60ff84942bc7faa9ca5b22e2"
        },
        "ticket": "T01",
        "ticket_base": "bf82f5e1231e459856a06b7e9e6fdd7fcad925fd",
        "raw_plan_sha256": "3485569ed2b1c1a8aaabc4acf70229348add1c7346b90ad13ddef4706955dbed",
        "scope": [
          "docs/changes/487-fetch-main-head/summary-fetch-main-head-261224.md",
          "docs/changes/487-fetch-main-head/spec-fetch-main-head-261224.md",
          "docs/changes/487-fetch-main-head/plan-fetch-main-head-261224.md",
          "docs/changes/487-fetch-main-head/verification-fetch-main-head-261224.md",
          "06-运维手册与踩坑集.md",
          "codex/runtime/aisoft_host_access/broker.py",
          "codex/runtime/tests/test_host_access.py",
          "codex/runtime/tests/test_project_declared_source.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/487/issue-487-7892bfa7f5638840-ca69d46322135b48.md",
        "scratch": ".superpowers/sdd/issue-487-7892bfa7f5638840-ca69d46322135b48",
        "policy_sha256": "69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "grill-me, to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider",
          "confirm": "2"
        },
        "source_evidence": {
          "codex/vendor/mattpocock/v1.2.2/manifest.json": {
            "sha256": "a7e1ccccdc1ccc3d0c9af8ec0e7788cf3ac7bc0c308aaaa011ccc493c5d216da",
            "tag": "v1.2.2",
            "commit": "8b36d4fb2635b3c21998dcd8144439c9e5ba7302"
          },
          "codex/vendor/mattpocock/v1.3.1/manifest.json": {
            "sha256": "7cbdaa40307eed3258eddc1019db7f0927864b70d48cd382e202be1e7214e3dd",
            "tag": "v1.3.1",
            "commit": "24fe0ef7737efae15c87225755e9f6f5965e4888"
          },
          "codex/vendor/superpowers/v7.0.0/manifest.json": {
            "sha256": "ad9a021021ce607b35d6aa4e54bf3fb6ef572b148e08966bdf7200293629f692",
            "tag": "v7.0.0",
            "commit": "bb92a77741419a4ab5f06e711a283343f1ada0c3"
          }
        },
        "model_configuration": "not observed by helper; caller records actual model/effort in verification"
      },
      "base": "bf82f5e1231e459856a06b7e9e6fdd7fcad925fd",
      "head": "161bea4f2633dd80bc93399780c3786ce149e69f",
      "semantic_hash": "ca69d46322135b48a7554d11860a7ed0891d27ea60ff84942bc7faa9ca5b22e2",
      "validation_sha256": "c0c952144a354626a2e0c81f903a3f5f2ce57dd09e41ea279d956101814fac55",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS",
        "AC-6": "PASS",
        "AC-7": "PASS"
      },
      "checks": [
        {
          "command": "env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_project_declared_source tests.test_project_source_e2e tests.test_main_integration",
          "result": "PASS",
          "evidence": "313 项通过，退出 0"
        },
        {
          "command": "bash codex/tests/test-host-access-broker.sh",
          "result": "PASS",
          "evidence": "退出 0"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main",
          "result": "PASS",
          "evidence": "VERIFIED 1.36.0，退出 0"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "226 项变更，0 个缺口，退出 0"
        },
        {
          "command": "env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "末行 Codex platform static smoke checks passed.，退出 0"
        },
        {
          "command": "git diff --check origin/main HEAD",
          "result": "PASS",
          "evidence": "origin/main 为 28bd8b8f，退出 0"
        }
      ]
    }
  }
}
```

## 遗留风险与未完成项

- 安装、重装后的读回、required CI 均未发生。2026-12-25 第 2 轮审查后再次取回主线，`origin/main` 仍等于 change_base，没有做主线整合。

## 交叉审查（续）与交付接续 · 2026-12-27

以上记录保留原执行时点。本节只覆盖交接、一次主线整合和候选 C。合同、T01 的作者、开始与完成回执、原审查各轮结论和批准均未变更。

### 交接与依据

- 负责人对本票的六项决定（`01a2b162-5619-7442-bfd8-19f4451ba7e4`）、本次交付授权（`01a2b6a2-870f-7dd1-b6e6-45dadee2e759`）及明确接管授权（`01a2b6b6-8781-7363-9f0f-c7343cbf04b9`）限于本票。首次接管请求在执行前被拒绝，取得专项授权后才执行。交付任务为 `SF-P1-487-EXEC-ONLY-261227`。
- 16:57（北京时间）在干净的 H、原分支 `change/487-fetch-main-head` 交接。原 owner 为 `ca2c9948-eaeb-4ddb-a42c-202aec4ef35f`。接续者为 Codex `01a2b6ad-df12-7113-acbb-724c5c68de65`，实际 `gpt-6.3-astra / high`。认领返回 `taken-over`，读回为接续者本人，上次推送提交和时间仍为空。原 T01 已完成，保留 `route_provider: claude`、原路由、策略及 Plan 语义，未跨写者恢复执行。
- 原 Claude 实现的跨提供方审查仅覆盖原版本和原范围。原机械包对应 `eda76cc4c6da54a4f04a977667aa718808de69ca`，机械检查 PASS、包内 NOT REVIEWED，随后整票 R1 FAIL。仅改测试的 `59ede46748e19f74bb482767bd4a8193dfc67a7b` 经 `71254bc0ee37677b41d6fb91c2a5f47a2978cfa5` 的 R2 限定复审 PASS，H 纯记录核对 PASS。H 没有同版机械包，按本票决定组合采信上述证据，只适用于 B..H。

### 主线整合与使用包

| 版本 | 完整提交号 | 核对结果 |
|---|---|---|
| B | `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace` | 原整票起点，H 与 M 的共同基线 |
| H | `879dddf3b3e9738b33574f07b1556b7791423aee` | 原写者停写，B..H 共 16 笔单亲提交 |
| M | `cb78c30a293a10cf59587b658ce8bb3e08fc52b3` | 已安装站点入口正常取回，直接查询远端及跟踪值一致。旧回执无 main_head |
| P | `081e0fe28affbc23eae5ad9d66d9e639b3f841c7` | 只暂撤本票未发布包和两处冲突末行，手册固定说明保留 |
| I | `4c83aff42b0a7c14f13b28c5427c96044d056a95` | 唯一双亲提交，第一父 P，第二父 M，树与自动合并结果一致 |
| C | `f3c6f2f0d23b2c9783fc4be2ce6a64cd54e12825` | 只恢复两条本票原文并重建包。四稿及两份测试与 H 相同 |

I 树为 `c9425f4e08216fe9ed68ddffc2d440ed72fb7ab2`，C 树为 `4af19846cf260c4d97c6d63691e88217f2e65872`。合并成功后仓外核对脚本读错摘要层级，修正后只复核既有合并并继续恢复工作。未再次合并。B..M 和 H..C 的路径集相同，共 19 个。15 个非交叠路径逐一等于 M。两处文档保留主线原文，Broker 自动合并保留双方改动，SHA-256 为 `194c7bb32470958987798662002a63301f4413f5ab70d5d7b87d2358833d9c35`。M..C 的 19 笔提交按历史检查通过，净差仅含合同允许的 10 个文件。

1.35.1 及以前的 45 项正式记录逐字节保留。按 M 重建未发布的 1.36.0（minor），摘要 `sha256:7c03feba7590ab7ac7127af69d5b0ca56abfa85cac7a7947c51e889426b2700a`。111 个成员中仅 Broker 摘要变化。

### C 上的执行方复验

Plan 第 51 行六条原命令均在 C、`origin/main` 为 M 时退出 0。四模块 313 项通过，Broker 专项及使用包验证通过，文档检查 228 项、gap=0，完整 smoke 逐名核齐 1557/1557 并通过最终静态检查，差异格式检查无输出。判级只读结果为 `projected`。证据查询提示 `REVIEW V227版本`，已回查原 T01 身份、策略、语义、范围、祖先及完成记录，不据此将历史回执当作 C 的新回执。

| 验收项 | C 上的观察与反证 |
|---|---|
| AC-1、AC-2 | S1、S2 保留原六字段，增加 main_head 后共七字段。S3 只访问声明的远端。M7 缺身份被检出，M3 误读 origin 被夹具拒绝，已核实际拒绝原因 |
| AC-3、AC-4 | S4 不一致时拒绝，S5 稳定后重跑成功。S4b 共同前进时读回新值，S4c 读失败无成功回执。S6 五种格式均被拒绝。M1、M2 命中 S4，M1 另命中 S4b，M4 命中五个子例 |
| AC-5 | M 与 C 使用相同测试，S7a～c 和 S8 的 13 个子例逐项一致。M5 多读一次、M6 提前切换阶段均被检出，N1a～c 分别破坏命令、保护程序摘要和保护参数长度，均被 S7a 检出 |
| AC-6、AC-7 | 手册固定文字与位置、正式历史前缀、成员摘要及全量检查通过。保留主线 CI 分组及取消规则、runner 和清单容量修复，runner 夹具及完整读取模块 56 项通过。未实测现场取消 |

反证控制组 11 项通过，每项变异在独立副本运行并在预期位置失败。补充项目工具检查第一次因本地端口绑定权限在初始化阶段失败，取得执行许可后同命令重跑 11 项通过。首次失败未计为反证。16:59:34 至 16:59:35，交付接续者用 C 源码 Broker 对平台真实远端正常取回一次，返回的 `main_head`、前后远端查询和跟踪值均为 M。只证明读回时一致。旧安装入口仍只有六字段，未用本地值补造回执。

### 同提供方限定整合复核

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 限定整合 1/1 | Codex gpt-6.3-astra / high（交付接续） | Codex gpt-6.3-astra / high（原整票会话，独立只读） | `f3c6f2f0d23b2c9783fc4be2ce6a64cd54e12825` | Standards PASS、Spec PASS、整票限定整合 PASS | M..C 无新增发现，允许进入纯记录核对。新增内容跨提供方审核 NOT RUN |

审核编号 `SF-P1-487-LIMITED-INTEGRATION-C-261227`，原审会话 `01a2ad90-0159-7e70-bb2b-f3d317cf2d36`，原件 SHA-256 为 `435a5e656ea0e8eac3d44384ff20024180c1ebdf31a3d2c1e3723c8667736f6b`。审核者独立核对历史、整合树、差异及原始验证证据，另跑使用包和 Git 差异检查。其余长时测试、变异、裸仓挑战及真实远端取回均未由审核者独立重跑。

- B1 维持撤回必须修。执行方在临时裸仓复现取回前全零时 fetch 退出 128，取回后才变为全零时仍拒绝，但返回 `BASE_BRANCH_STALE`，与 `RESPONSE_SCHEMA_INVALID` 的分类不同。人工注入首尾制表符仍只返回与跟踪值一致的有效提交。原 R2 和本次审核者均未自行复现裸仓挑战。
- B2 两处未声明远端均在启动命令前拒绝。N1 保护参数断言有效，随机钩子摘要只核格式。N2 的 S4b 已核实际远端读取。历史本地跟踪读取失败时的 CLI 结论仍区分站点实跑和项目代码判断。
- **新增部分缺跨提供方审核，适用本票限定例外。** 由不同会话按同一冻结版本独立核对，结合逐项反证和全量复验，仍有同一提供方可能共同漏检的风险。决定只适用于上述人员、原合同、一次整合和本次交付。人员或身份改变、需再次整合、行为或测试判据变化、扩围、新反证、撤权或本票结束时失效。技术复核额度已用完，仅余原审对允许的纯记录差异作核对。
- 截至本次记录，纯记录核对、提交确认、推送、建 PR、回填、现场 CI、合并及部署均未执行。Mac 与 VM 重装和读回需另批，Mac 上 Codex 安装版后置取回未执行，Claude 后置实跑按本票补充决定取消（NOT RUN）。
