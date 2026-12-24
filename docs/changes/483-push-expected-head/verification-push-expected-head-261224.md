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
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 483,
          "branch": "change/483-push-expected-head",
          "owner": "cf773deb-a2b2-433c-b681-881a6ac2eb19",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-483-push-expected-head",
          "provider": "claude",
          "plan_path": "docs/changes/483-push-expected-head/plan-push-expected-head-261224.md",
          "semantic_hash": "c0f76e3cb2c3eff53814347e0da94d1552b5d39b54341b1de61a47dd1abb1b1d"
        },
        "ticket": "T01",
        "ticket_base": "31dfd1dcc439b10daf940b6e51e8f861b2ac1865",
        "raw_plan_sha256": "3162ecdaaed94e0096486cff392d558c1da92c92a93e551ccc16581035f23e21",
        "scope": [
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "06-运维手册与踩坑集.md",
          "codex/config/host-access-broker.json",
          "codex/runtime/aisoft_host_access/contract.py",
          "codex/runtime/aisoft_host_access/broker.py",
          "codex/runtime/aisoft_host_access/cli.py",
          "codex/runtime/aisoft_host_access/project_cli.py",
          "codex/runtime/aisoft_host_access/project_source.py",
          "codex/runtime/aisoft_main_integration.py",
          "codex/tests/fixtures/manifests/host-access-broker.json",
          "codex/tests/test-host-access-broker.sh",
          "codex/tests/test-install-host-access-broker.sh",
          "codex/runtime/tests/test_host_access.py",
          "codex/runtime/tests/test_main_integration.py",
          "codex/runtime/tests/test_project_declared_source.py",
          "codex/runtime/tests/test_project_source_e2e.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md",
          "docs/changes/483-push-expected-head/summary-push-expected-head-261224.md",
          "docs/changes/483-push-expected-head/spec-push-expected-head-261224.md",
          "docs/changes/483-push-expected-head/plan-push-expected-head-261224.md",
          "docs/changes/483-push-expected-head/verification-push-expected-head-261224.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/483/issue-483-1121e2d10d4f6b75-c0f76e3cb2c3eff5.md",
        "scratch": ".superpowers/sdd/issue-483-1121e2d10d4f6b75-c0f76e3cb2c3eff5",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "grill-me, to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider+security",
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
      "base": "31dfd1dcc439b10daf940b6e51e8f861b2ac1865",
      "head": "cf6bd971a81d3ba4a45f4e9c2a80004547d59375",
      "semantic_hash": "c0f76e3cb2c3eff53814347e0da94d1552b5d39b54341b1de61a47dd1abb1b1d",
      "validation_sha256": "258462260df4bc7cd1824a0bc648db2c8ebd2869c74b99bd4d0c4a04b9bfe074",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "工作树和 ticket_base..候选各一次，都退出 0。"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref \"${AISOFT_USAGE_BASELINE_REF:-origin/main}\"",
          "result": "PASS",
          "evidence": "基线 13d9fc89。VERIFIED 1.32.0 sha256:e79833da5e0da62fb489563bda525a56bd5132260e3a1c63b9ae85c251078ba5。"
        },
        {
          "command": "bash codex/tests/test-host-access-broker.sh",
          "result": "PASS",
          "evidence": "退出 0，操作数 35。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_project_declared_source tests.test_main_integration tests.test_worktree_owner",
          "result": "PASS",
          "evidence": "296 项 OK，146 秒。前面加了 env -u GIT_EDITOR。"
        },
        {
          "command": "样例 S01 到 S11",
          "result": "PASS",
          "evidence": "见「T01 样例对照」。"
        },
        {
          "command": "反向证明 M1 到 M5",
          "result": "PASS",
          "evidence": "见「T01 反向证明」。"
        }
      ]
    }
  }
}
```

## 实现约定

下面几条由总控按 Spec 第 4 节的步骤表定，没有改合同：

- 参数缺失、多余、重复、缩写或混写别的操作名，`code` 用 `ARGUMENT_MISMATCH`。`branch` 或 `sha` 的值格式不对，用 `ARGUMENT_INVALID`。`stage` 都是 `arguments`。
- `stage` 按抛出错误的那一步填。历史检查时发现候选不含主干，是 `local`。临发送前重读主干发现前进了，是 `remote`。`ORIGINAL_REMOTE_UNKNOWN` 是 `remote`。传输前的 `HEAD_MOVED` 是 `local`。
- 不是写者的会话，`push.expected_head` 照样回显它自己填的值，不说明对不对，也不带本地的版本。

G0 的规则文字由总控对照合同逐条核对过。Codex 的核对并到 T01 的审查里一起做，此时尚未进行。

## 审查安排的变化

- 负责人 2026-12-24 22:52 原话：「同意，审查从现在就这样做。」他同意的是：一张票只审两次，动手前审合同，交 PR 前审整张票，中间的小票不再单独审。
- Plan 不改，因为开始回执和它的摘要绑定。Plan 里「审 T01、T02 和整批」改为只审整张票：一个会话审 `change_base` 到最终 HEAD，合同、规范、安全一起看，最多两轮，第二轮只看修复。两轮后还有阻断，交负责人。
- 范围包括 G0 的规则文字。上一节写的「Codex 的核对并到 T01 的审查里一起做」也随之并到整票审查。
- 交 PR 前，由总控另外安排在 Claude 和 Codex 里各实际跑一遍。
- T01 完成后不停写，由同一会话接着做 T02。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check`（G0 两笔提交各一次） | PASS | 退出 0 |
| `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_project_leak`（G0 两笔提交各一次） | PASS | 各 47 项 |
| `bash codex/tests/smoke.sh`（G0 第一笔的内容，提交前跑） | PASS | 退出 0，含运行时单测 1032 项，使用包基线是 change_base。第二笔只加两行登记，没有重跑 |
| `git diff --check`（T01） | PASS | 工作树和 `31dfd1dc..cf6bd971` 各一次，退出 0 |
| `bash codex/tools/usage-bundle.sh --verify`（T01，基线 `change_base`） | PASS | 1.32.0，摘要 `e79833da…`。旧版本的发布记录和成员登记与基线相同 |
| `bash codex/tests/test-host-access-broker.sh`（T01） | PASS | 退出 0，操作数 35 |
| T01 的四个单测模块，命令前加 `env -u GIT_EDITOR` | PASS | 296 项 |
| `bash codex/tests/smoke.sh`（T01 候选，Plan 没有要求，多跑一次） | PASS | 退出 0，含运行时单测 1052 项 |

### T01 会话与步骤

- 实现会话 `cf773deb-a2b2-433c-b681-881a6ac2eb19`，由总控派出。会话记录里读回的型号和强度是 Opus 5.6 / high，和 Plan 一致。
- 候选是 `cf6bd971a81d3ba4a45f4e9c2a80004547d59375`，ticket_base 是 `31dfd1dcc439b10daf940b6e51e8f861b2ac1865`。
- 先写测试再写实现。写实现之前跑一遍，新增用例有 61 处失败、15 处出错，原因是操作不存在，或者宽松的解析把请求放了过去。样例的预期之后没有改过，只把 S11 两种混写顺序的断言拆开。
- `aisoft_main_integration.py`、`aisoft_worktree_owner.py`、`runner.py` 和 `codex/tools` 相对 `change_base` 没有差异。

### T01 样例对照

次数在子进程和请求的边界上数：凭据解析、HTTP 请求、`git fetch`、`git ls-remote`、`git push`。站点入口的用例在 `test_host_access.py`，项目入口的在 `test_project_declared_source.py`。

| 样例 | 结论 | 实际结果 |
|---|---|---|
| S01 | PASS | 报 `EXPECTED_HEAD_MISMATCH`，写明 H0 和 X。三种次数都是零，远端没有这个分支。对照：指定 X 时发布成功。两个入口都测了 |
| S02 | PASS | 同上，写明从精确分支读到的 X |
| S03 | PASS | 换会话和没有会话都报 `WORKTREE_OWNER_MISMATCH`。HEAD 和分支不同、指定的提交恰好等于 HEAD 时结果也一样，输出里没有本地提交号 |
| S04 | PASS | `PUBLISHED`，四个版本相同，带 `branch` 和 `operation`，`previous_head` 是 null |
| S05 | PASS | `PUBLISHED`，`previous_head` 是上一次的提交 |
| S06 | PASS | 一致时 `NOOP`，`possible_write` 和 `guard_executed` 是 `false`。对不上时 `REMOTE_BRANCH_MOVED`，没有传输 |
| S07 | PASS | 三种都报 `HEAD_MOVED`。主干检查前没有传输，保护脚本运行时是 `REFUSED`，远端都不变。推送返回后是 `PUBLISHED`，远端和写者记录都是 H0。推送命令里没有出现过 X |
| S08 | PASS | 缺失报 `ARGUMENT_MISMATCH`。短写、大写、全零和空值报 `ARGUMENT_INVALID`，一条 Git 命令都没有跑 |
| S09 | PASS | 不存在的提交、标签、树都报 `EXPECTED_HEAD_MISMATCH`，凭据解析为零次 |
| S10 | PASS | 重复、缩写、多余、缺值，两种写法，都退出 20 报 `ARGUMENT_MISMATCH`，没有调用执行函数。两个入口都测了 |
| S11 | PASS | 两种顺序混写都拒绝，没有调用任何操作。旧操作的重复参数取最后一个。正文、标题和评论等于新操作名时照常执行 |

另把新加的参数检查和 argparse 做了随机对照，两个入口各 20 万组参数，Python 3.14.4 和 3.9.6 各跑一遍。argparse 解析成新操作而检查放行的，每个参数都恰好写全一次。argparse 解析成别的操作而检查拒绝的，都确实有一个选操作的参数指向新操作。

### T01 旧操作对照

用 `change_base` 和候选的运行时各跑同一批样例，固定提交时间、随机值和路径。两个入口共 46 个场景、80 次命令行调用，包括发布、无传输、参数拒绝、写者拒绝、范围拒绝、传输失败、保护脚本拒绝和记账失败。标准输出、标准错误、退出码、凭据和请求次数、Git 命令序列、远端和写者记录逐字节相同，两份输出的 SHA-256 都是 `76e8b58c9fd512fe9df5fce9bdb3e4a73c4b1a4f5cd82205d2dcb4824c271a20`。S20 仍由 T02 按完整失败样例再做一次。

### T01 反向证明

在 `git archive` 导出的临时副本里各改一处。五份没改的副本先全部通过，改后正例都通过。

| 编号 | 失守的断言原文 | 正例 |
|---|---|---|
| M1 | S01：`AssertionError: BrokerError not raised` | S01 的对照、S02、S04、S05 |
| M2 | S03 四个子例：`'EXPECTED_HEAD_MISMATCH' != 'WORKTREE_OWNER_MISMATCH'` | S01 和对照、S04、S05 |
| M3 | S01：`AssertionError: 1 != 0 : credentials were resolved` | S01 的对照、S03、S04、S05 |
| M4 | S10 给两次的八个子例：`Expected 'execute' to not have been called. Called 1 times.` | 正确参数、S10 其余、S11 |
| M5 | S11 先旧后新、写全名的两个子例：`Expected 'execute' to not have been called. Called 1 times.` | 正确参数、S10、S11 不混写的部分 |

- M5 去掉规则以后，先新后旧那种仍被「缺少 `--sha`」拦住，缩写那种仍被「只认写全的名字」拦住。所以失守的只有先旧后新、写全名的混写。
- M1 去掉规则以后，S09 按理也会失守，因为它靠的是同一个比较。Plan 只要求跑 S01，没有跑 S09。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T01 S01 到 S03、S09，反向证明 M1 到 M3。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-2 | PASS | T01 S04、S05。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-3 | PASS | T01 S06。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-4 | PASS | T01 S07。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-5 | PASS | T01 S08、S10、S11，反向证明 M4、M5。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-6 | NOT RUN | 归 T02 |
| AC-7 | NOT RUN | 归 T02 |
| AC-8 | NOT RUN | 归 T02 |
| AC-9 | NOT RUN | 归 T02 |
| AC-10 | NOT RUN | 归 T02 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude（出方案） | Codex gpt-6.3-astra / high（Herdr 终端 `t1nd`，只读） | `cbe27df7cb488539ddd387f3c18080c3b4dad72b` | FAIL | 6 条阻断，逐条对照代码核实都成立。1 精确分支不符没有验收，2 读远端的错误会盖掉传输错误，3 失败表和真实记账路径不一致，4 重复参数可能变成旧操作，5 验收和反向证明有几处没法照做，6 安装和回退写得过宽。都已改。第 4 条建议改项目入口外壳，没有采纳，改为在 Spec 写明它自己拒绝时没有 `push` |
| 方案-2 | Claude（出方案） | Codex gpt-6.3-astra / high（同一只读会话，Herdr 终端 `t1nd`） | `33661df6a5cf3683476ce08cb0f7dc68127a6192` | FAIL | 上轮 6 条解决 3 条，部分解决 3 条，没有新的方向问题。剩下三处：记账失败的取值和表对不上，M1 和 M5 会被别的规则先拦住，安装清单换完以后中断时新操作可能已经可用。三处和 7 条文字修改都已照改，可以留到实现时的几条也写进了样例。按两轮上限不再送审，交负责人裁决。之后写者自查又补了一处：两张票改了使用包成员以后，要先发布才能跑采用使用包的测试 |
| 方案-2 后的限定核对 | Claude（出方案） | Codex gpt-6.3-astra / high（新的只读会话，Herdr 终端 `t1nq`） | `810b612e4e498ce54c464b9da5626fd1299e113f` | PASS-WITH-NITS | 只核对第 2 轮之后的改动，负责人 2026-12-24 21:48 同意加这一次。第 2 轮剩下的三处都已解决，没有新的阻断。三处措辞建议照改。主干前进到 `13d9fc89`，没有让合同里写的现状过时。原文 SHA-256 `bc4486a9d9675b1fc0c6ec121b615d795253ff54d852ae9166bf28e000e5a0c2` |

## 遗留风险与未完成项

- T01 已实现并自测。T02、整票审查、合并和安装都没有开始。
- 新操作的失败输出现在沿用旧结构。沿用的错误文字里有本机绝对路径，例如没有归属标记时的标记路径、传输失败时附带的保护脚本路径和推送命令。Spec 第 4 节不允许，留给 T02 处理。
