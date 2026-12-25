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
- 本记录证明 AC-1 至 AC-7。实现尚未开始。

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

| Command / check | Result | Evidence |
|---|---|---|
| G0 与 T01 全部验证 | NOT RUN | 合同已批准，先做合同审查 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 待核 | 未开始 |
| AC-2 | 待核 | 未开始 |
| AC-3 | 待核 | 未开始 |
| AC-4 | 待核 | 未开始 |
| AC-5 | 待核 | 未开始 |
| AC-6 | 待核 | 未开始 |
| AC-7 | 待核 | 未开始 |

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
| 1 | Claude | Codex GPT-6.3-Astra / high（计划） | 待填写 | NOT RUN | 实现完成后进行 |

## 执行记录

```aisoft-execution
{
  "change_base": "28bd8b8fee6cb2a3f4b3018842e77925db2b5ace",
  "tickets": {}
}
```

## 遗留风险与未完成项

- 安装、重装后的读回、required CI 均未发生。
