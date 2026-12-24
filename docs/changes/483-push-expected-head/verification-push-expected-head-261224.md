---
issue: 483
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/483
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - platform-governance
  - authorization
  - shared-core
  - external-contract
depends_on: []
status: pending
branch: change/483-push-expected-head
created: 2026-12-24
updated: 2026-12-24
---

# #483 · 验证与审查记录

[Spec](spec-push-expected-head-261224.md) · [Plan](plan-push-expected-head-261224.md) · [判级](summary-push-expected-head-261224.md)

## 基线与范围

- 写合同时的主干：`2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`，是 #477 的合并。
- 实施的基线：`13d9fc890319c67758f1c6ff3f6e630550852218`，是 #482 的合并（PR #484，2026-12-24 21:53）。两者之间还有 #468 的合并。使用包是 1.31.0。#468 和 #482 改过的文件里，`03`、审查证据索引和使用包也在本票范围里。Broker 代码没有变，现行路由表没有变。
- 批准的合同就是下表的版本。之后票的状态、`updated` 和执行证据照现有规则更新，不改语义。

| 文件 | 限定核对受审内容的 SHA-256 | 批准内容的 SHA-256 |
|---|---|---|
| Spec | `6cee2166f6f81af2e710882bc08f487ff86441b7b9bf3639d0680b3155b30623` | `a0c0e17c166db8cba819230a3762f6d9ee44d34ef714935a0df4553843e058e6` |
| Plan | `bba77b0b8c6591741b7ba01d3a7dc4ff739318f71bcd6a4a872160e0d9a9158d` | `3162ecdaaed94e0096486cff392d558c1da92c92a93e551ccc16581035f23e21` |

- 本记录负责证明 AC-1 到 AC-10。重装、已安装入口的读回和真实推送不在本票。

## 确认点 1

- 负责人 2026-12-24 21:48 在项目聊天答复「原则上全部同意」。同意的第 2 条是：让 Codex 只核对第 2 轮以后的改动，没有新的阻断就定稿，先开工 #483，#464 排到 #478 合并以后。
- 限定核对 21:54 结论 PASS-WITH-NITS，没有新的阻断。三处措辞建议照改：补读到目标的情形单列一行，写明只有清理失败时保留什么，M10 限定在磁盘或权限出错的子例。改后没有再送审。
- 授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。提交唯一最终 PR 前还要确认点 2。

## 整批基线

分支从上面的实施基线建立。合同迁入和 G0 都算进整批审核的范围。

```aisoft-execution
{
  "change_base": "13d9fc890319c67758f1c6ff3f6e630550852218",
  "tickets": {}
}
```

## 实现约定

下面几条由总控按 Spec 第 4 节的步骤表定，没有改合同：

- 参数缺失、多余、重复、缩写或混写别的操作名，`code` 用 `ARGUMENT_MISMATCH`。`branch` 或 `sha` 的值格式不对，用 `ARGUMENT_INVALID`。`stage` 都是 `arguments`。
- `stage` 按抛出错误的那一步填。历史检查时发现候选不含主干，是 `local`。临发送前重读主干发现前进了，是 `remote`。`ORIGINAL_REMOTE_UNKNOWN` 是 `remote`。传输前的 `HEAD_MOVED` 是 `local`。
- 不是写者的会话，`push.expected_head` 照样回显它自己填的值，不说明对不对，也不带本地的版本。

G0 的规则文字由总控对照合同逐条核对过。Codex 的核对并到 T01 的审查里一起做，此时尚未进行。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check`（G0 两笔提交各一次） | PASS | 退出 0 |
| `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_project_leak`（G0 两笔提交各一次） | PASS | 各 47 项 |
| `bash codex/tests/smoke.sh`（G0 第一笔的内容，提交前跑） | PASS | 退出 0，含运行时单测 1032 项，使用包基线是 change_base。第二笔只加两行登记，没有重跑 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 实施尚未开始 |
| AC-2 | NOT RUN | 实施尚未开始 |
| AC-3 | NOT RUN | 实施尚未开始 |
| AC-4 | NOT RUN | 实施尚未开始 |
| AC-5 | NOT RUN | 实施尚未开始 |
| AC-6 | NOT RUN | 实施尚未开始 |
| AC-7 | NOT RUN | 实施尚未开始 |
| AC-8 | NOT RUN | 实施尚未开始 |
| AC-9 | NOT RUN | 实施尚未开始 |
| AC-10 | NOT RUN | 实施尚未开始 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude（出方案） | Codex gpt-6.3-astra / high（Herdr 终端 `t1nd`，只读） | `cbe27df7cb488539ddd387f3c18080c3b4dad72b` | FAIL | 6 条阻断，逐条对照代码核实都成立。1 精确分支不符没有验收，2 读远端的错误会盖掉传输错误，3 失败表和真实记账路径不一致，4 重复参数可能变成旧操作，5 验收和反向证明有几处没法照做，6 安装和回退写得过宽。都已改。第 4 条建议改项目入口外壳，没有采纳，改为在 Spec 写明它自己拒绝时没有 `push` |
| 方案-2 | Claude（出方案） | Codex gpt-6.3-astra / high（同一只读会话，Herdr 终端 `t1nd`） | `33661df6a5cf3683476ce08cb0f7dc68127a6192` | FAIL | 上轮 6 条解决 3 条，部分解决 3 条，没有新的方向问题。剩下三处：记账失败的取值和表对不上，M1 和 M5 会被别的规则先拦住，安装清单换完以后中断时新操作可能已经可用。三处和 7 条文字修改都已照改，可以留到实现时的几条也写进了样例。按两轮上限不再送审，交负责人裁决。之后写者自查又补了一处：两张票改了使用包成员以后，要先发布才能跑采用使用包的测试 |
| 方案-2 后的限定核对 | Claude（出方案） | Codex gpt-6.3-astra / high（新的只读会话，Herdr 终端 `t1nq`） | `810b612e4e498ce54c464b9da5626fd1299e113f` | PASS-WITH-NITS | 只核对第 2 轮之后的改动，负责人 2026-12-24 21:48 同意加这一次。第 2 轮剩下的三处都已解决，没有新的阻断。三处措辞建议照改。主干前进到 `13d9fc89`，没有让合同里写的现状过时。原文 SHA-256 `bc4486a9d9675b1fc0c6ec121b615d795253ff54d852ae9166bf28e000e5a0c2` |

## 遗留风险与未完成项

实施、测试、代码审查、合并和安装都没有开始。
