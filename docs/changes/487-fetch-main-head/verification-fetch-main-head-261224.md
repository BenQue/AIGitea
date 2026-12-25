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
