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

## 确认点 2

- 负责人 2026-12-25 13:28 在项目聊天原话：「同意提交」。
- 它回答 13:25 的问题：「#483 Broker 推送核对做完了，测试全过，Codex 核对没有要改的。是否提交它的 PR？建议同意。有一处更正：你接受过的那种残留范围更大。除了安装换到一半时，还没重装的机器也会这样：一条命令里先写新操作名、再写旧操作名，会按旧操作推送。旧版本来就如此，重装后就会拒绝。同意提交的话，会按这个范围记录。」
- 授权只到提交唯一最终 PR 和修它的 CI，不含合并、安装和部署。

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
    },
    "T02": {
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
        "ticket": "T02",
        "ticket_base": "66bbdaf26491752c2caae5a990e54b7556a3c0e6",
        "raw_plan_sha256": "aabfa3cd1f19b6feb83d2c8ffa4b35dc177ee62f4dd87447a66a5daadd5a01ad",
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
      "base": "66bbdaf26491752c2caae5a990e54b7556a3c0e6",
      "head": "20969e847fbecf21db1982e0f538eb3a40fbcbed",
      "semantic_hash": "c0f76e3cb2c3eff53814347e0da94d1552b5d39b54341b1de61a47dd1abb1b1d",
      "validation_sha256": "6e4a885411eb9efa3671e78e84c203259783c7a420c667505dc25da4cfa27060",
      "ac": {
        "AC-10": "PASS",
        "AC-6": "PASS",
        "AC-7": "PASS",
        "AC-8": "PASS",
        "AC-9": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "在 20969e84 上，工作树、origin/main、change_base、T01 和 T02 的 ticket_base 到 HEAD 各一次，都退出 0。"
        },
        {
          "command": "bash codex/tests/test-host-access-broker.sh",
          "result": "PASS",
          "evidence": "在 20969e84 上退出 0。"
        },
        {
          "command": "bash codex/tests/test-install-host-access-broker.sh",
          "result": "PASS",
          "evidence": "在 20969e84 上退出 0，含 S22 到 S25、逐文件中断和 45 种新旧文件混配。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_main_integration tests.test_project_declared_source tests.test_project_source_e2e tests.test_worktree_owner",
          "result": "PASS",
          "evidence": "在 20969e84 上 337 项 OK。同样五个模块拆成 235 和 102 项两个进程并行跑，前面加了 env -u GIT_EDITOR。"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "在 20969e84 上退出 0，changes=224 pass=2 gap=0。"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref \"${AISOFT_USAGE_BASELINE_REF:-origin/main}\"",
          "result": "PASS",
          "evidence": "没有设 AISOFT_USAGE_BASELINE_REF，基线是 origin/main cce3a21d。VERIFIED 1.34.0 sha256:e985794661c83791f9ec602399b2995947b3ec8a0e6bfe984dffc667f59b3b33。"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "在 20969e84 上退出 0。发现的运行时单测 1509 项全部跑过并通过，smoke 按测试标识逐个比对。"
        },
        {
          "command": "样例 S12 到 S26",
          "result": "PASS",
          "evidence": "见「T02 样例对照」和各轮返修的记录。"
        },
        {
          "command": "反向证明 M6 到 M11",
          "result": "PASS",
          "evidence": "M1 到 M11 在第 2 轮返修后的代码上跑过。限定核对返修只改了项目入口的退回路径，另做了反向证明，见各轮返修的记录。整合主干没有改这些代码，没有重跑。"
        },
        {
          "command": "旧版本发布记录逐字节比较",
          "result": "PASS",
          "evidence": "origin/main 的 42 条记录按原文切出来，和候选逐字节相同，次序也相同，只多 1.34.0。"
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

T02 实现时又定了下面几条，合同没有写到，交整票审查核对：

- 磁盘或权限错误本身没有错误码。记账时用 `LEDGER_WRITE_FAILED`，传输后清理临时文件失败用 `GUARD_CLEANUP_FAILED`。两个都是新码。整票审查第 1 轮同意新增，返修时在 `06` 登记。项目入口的凭据临时文件没删掉，也用后一个。
- 新操作的 `message` 按步骤用固定文字，不转抄异常内容。只有参数错误和 `EXPECTED_HEAD_MISMATCH` 另写具体原因。所以写者不符时，不再像旧操作那样写出归属的会话 id。
- 传输成功、只有清理失败时，照样记账，`ledger` 是 `RECORDED`。不记的话，下一次推送会因为记录和远端对不上而被拒绝。
- 再读记录时，读到的既不是旧值也不是新值，也算 `UNKNOWN`。
- 还没进到 Broker 就失败的请求，例如操作清单和运行时不匹配、项目声明缺失，`stage` 是 `local`。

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
| `git diff --check`（T02） | PASS | 工作树、`66bbdaf2..e8477db8`、`13d9fc89..e8477db8` 各一次，退出 0 |
| `bash codex/tests/test-host-access-broker.sh`（T02） | PASS | 退出 0 |
| `bash codex/tests/test-install-host-access-broker.sh`（T02） | PASS | 退出 0，含 S22 到 S25 |
| T02 的五个单测模块，命令前加 `env -u GIT_EDITOR` | PASS | 321 项，拆成两个进程并行跑 |
| `bash codex/tools/aisoft check-change-documents`（T02） | PASS | 221 个变更目录，gap=0 |
| `bash codex/tools/usage-bundle.sh --verify`（T02，基线 `change_base`） | PASS | 1.32.0，摘要 `7146c298…` |
| 旧版本发布记录逐字节比较 | PASS | 40 条全部相同，只多 1.32.0 |
| `bash codex/tests/smoke.sh`（T02，`19daec8f`） | FAIL | ShellCheck SC2031，安装测试脚本里的环境变量设置方式。`e8477db8` 已改 |
| `bash codex/tests/smoke.sh`（T02，`e8477db8`） | PASS | 退出 0，含运行时单测 1071 项，使用包基线是 `change_base` |
| `git diff --check`（返修后，`5074fa9d`） | PASS | 工作树、两张票的 ticket_base、`change_base` 到候选各一次，退出 0 |
| 两个 Shell 测试 `test-host-access-broker.sh`、`test-install-host-access-broker.sh`（返修后） | PASS | 都退出 0 |
| 五个单测模块（返修后，含 T01 的四个），命令前加 `env -u GIT_EDITOR` | PASS | 332 项，拆成三个进程并行跑 |
| `bash codex/tools/aisoft check-change-documents`（返修后） | PASS | 221 个变更目录，gap=0 |
| `bash codex/tools/usage-bundle.sh --verify`（返修后，基线 `change_base`） | PASS | 1.32.0，摘要 `3c97ba65…`。40 个旧版本的发布记录逐字节未变 |
| `bash codex/tests/smoke.sh`（返修后，`5074fa9d`） | PASS | 退出 0，含运行时单测 1082 项 |
| `git diff --check`（第 2 轮返修后，`e4f3a223`） | PASS | 工作树、两张票的 ticket_base、`change_base` 到候选各一次，退出 0 |
| 两个 Shell 测试（第 2 轮返修后） | PASS | 都退出 0，含 45 种新旧文件混配 |
| 五个单测模块（第 2 轮返修后，含 T01 的四个），命令前加 `env -u GIT_EDITOR` | PASS | 336 项，拆成三个进程并行跑 |
| `bash codex/tools/aisoft check-change-documents`（第 2 轮返修后） | PASS | 221 个变更目录，gap=0 |
| `bash codex/tools/usage-bundle.sh --verify`（第 2 轮返修后，基线 `change_base`） | PASS | 1.32.0，摘要 `6b582124…`。40 个旧版本的发布记录逐字节未变 |
| `bash codex/tests/smoke.sh`（第 2 轮返修后，`e4f3a223`） | PASS | 退出 0，含运行时单测 1086 项 |
| `git diff --check`（限定核对返修后，`c9e45236`） | PASS | 工作树、两张票的 ticket_base、`change_base` 到候选各一次，退出 0 |
| 两个 Shell 测试（限定核对返修后） | PASS | 都退出 0，45 种混配加上两种顺序的混写操作名 |
| 五个单测模块（限定核对返修后，含 T01 的四个），命令前加 `env -u GIT_EDITOR` | PASS | 337 项，拆成三个进程并行跑 |
| `bash codex/tools/aisoft check-change-documents`（限定核对返修后） | PASS | 221 个变更目录，gap=0 |
| `bash codex/tools/usage-bundle.sh --verify`（限定核对返修后，基线 `change_base`） | PASS | 1.32.0，摘要 `e86f7019…`。40 个旧版本的发布记录逐字节未变 |
| `bash codex/tests/smoke.sh`（限定核对返修后，`c9e45236`） | PASS | 退出 0，含运行时单测 1087 项 |

### T01 会话与步骤

- 实现会话 `cf773deb-a2b2-433c-b681-881a6ac2eb19`，由总控派出。会话记录里读回的型号和强度是 Opus 5.6 / high，和 Plan 一致。
- 候选是 `cf6bd971a81d3ba4a45f4e9c2a80004547d59375`，ticket_base 是 `31dfd1dcc439b10daf940b6e51e8f861b2ac1865`。
- 先写测试再写实现。写实现之前跑一遍，新增用例有 61 处失败、15 处出错，原因是操作不存在，或者宽松的解析把请求放了过去。样例的预期之后没有改过，只把 S11 两种混写顺序的断言拆开。
- 在 T01 的候选里，`aisoft_main_integration.py`、`aisoft_worktree_owner.py`、`runner.py` 和 `codex/tools` 相对 `change_base` 没有差异。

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

### T02 会话与步骤

- 和 T01 同一个会话，型号和强度没有变。候选是 `e8477db8e1cdc7d12e4b53b2406a4763dae24e55`，ticket_base 是 `66bbdaf26491752c2caae5a990e54b7556a3c0e6`。
- S12 到 S21 先写测试再写实现。写实现之前跑一遍，有 42 处失败、54 处出错，原因是没有 `push` 字段，或者读远端的错误盖掉了传输错误。S22 到 S26 核对安装和导出包，在实现之后写，第一次跑就通过。
- T01 有两处断言随失败结构更新：参数拒绝的输出多了 `push`，提交号只要求不出现在 `message` 里。拒绝与否的预期没有变。
- 使用包先恢复成 `change_base` 的发布记录再发布，版本号仍是 1.32.0。成员登记没有变。
- 安装样例里的上一版是从 `13d9fc89` 真实导出的，所以跑这两份测试要求仓库里有这个提交。CI 会取完整历史。

### T02 样例对照

每个走到 Broker 的失败样例都把 `push` 的全部字段和预期整体比较。S19 的六类异常在 `a3756090` 时只核对了步骤和敏感文字，这里原来写大了，返修时才补上全部字段。参数检查的样例逐字段核对，但分支和提交号允许是 null 或本次请求的值。

| 样例 | 结论 | 实际结果 |
|---|---|---|
| S12 | PASS | `transport`，`UNKNOWN`，远端是目标，`ledger` 是 `FAILED` 带 `WORKTREE_CLAIM_INVALID` |
| S13 | PASS | 站点入口和项目入口的命令行都退出 20，标准输出为空，`push` 和 S12 相同 |
| S14 | PASS | 四种读回，第一个错误都是 `transport`。远端依次是未知、目标、别的版本、已知没有这个分支 |
| S15 | PASS | 磁盘和权限错误各在传输报错后、传输成功后跑。再读是旧值时 `FAILED`，已是新值或读不到时 `UNKNOWN`。只有清理失败时保留 `PUBLISHED` 和远端结果。传输先报错、清理又失败时，第一个错误仍是传输 |
| S16 | PASS | 没有传输时记账失败是 `ledger` 和 `NOOP`。主干随后前进是 `readback`，记账分别是 `UNCHANGED` 和 `RECORDED`。固定远端起点失败是 `ledger` 和 `NOT_ATTEMPTED` |
| S17 | PASS | 五种都是 `readback`。前两种 `UNKNOWN`，其余 `PUBLISHED`。另测了推送成功后读到别的版本 |
| S18 | PASS | 都是 `REFUSED`。远端恰好是目标时 `ledger` 是 `RECORDED` |
| S19 | PASS | 在凭据、请求、本地命令、写者标记、传输、记账六处放进假的凭据、环境变量、命令行和绝对路径，输出里都没有。不合格的参数值也没有，对应字段是 null |
| S20 | PASS | 见「T02 旧操作对照」 |
| S21 | PASS | 项目入口的操作逐个写出来比较，只多了新操作。维护类操作都拒绝 |
| S22 | PASS | 两个方向都是全部拒绝，`CONTRACT_INVALID` |
| S23 | PASS | 已安装的上一版返回 `REQUEST_DENIED`。同一请求走旧操作会得到 `TARGET_UNAVAILABLE`，说明没有调用旧操作 |
| S24 | PASS | 换清单之前停下，新旧操作都明确拒绝。之后停下不报告装完。各重跑一遍后，文件和源码逐个相同，新操作可用 |
| S25 | PASS | 装回上一版后新操作 `REQUEST_DENIED`，旧操作照常，文件和上一版相同 |
| S26 | PASS | 导出的项目入口跑 S04 和 S12，结果和源码入口相同。旧使用包的入口返回 `REQUEST_DENIED`，没有连接远端，旧操作照常发布 |

安装样例都在临时安装根目录里跑。包装脚本把路径换成临时目录，并从 Python 的加载记录确认，Broker 模块全部来自那里。Spec 第 4 节表里传输之前的步骤也逐个测了：`local`、`owner`、`expected`、`identity`、`remote`。

### T02 旧操作对照

方法和 T01 相同，场景加上了读回失败、磁盘错误、清理失败、固定起点失败和没有传输的各种情形。两个入口各 46 个场景、63 次命令行调用。只把合同允许的 `guard_program_sha256`、`guard_hook_sha256` 和 `guard_argv` 里的程序摘要换成占位符，两边替换的次数相同。换完以后，标准输出、标准错误、退出码、凭据和请求次数、Git 命令序列、远端和写者记录逐字节相同。

| 入口 | 换完以后两边相同的 SHA-256 |
|---|---|
| 站点 | `26341d79c4847c2eb3157e784066b6517beef3b078414b8f346c47315ec91e93` |
| 项目 | `82ea7669a099699f1b5949727026a3085ce1d431d3bf86b983ed3b7df1ef5bca` |

### T02 反向证明

在 `19daec8f` 导出的临时副本里各改一处，之后只改过安装测试脚本。没改的副本全部通过，改后正例都通过。

| 编号 | 失守的反例 | 实际和预期的差别 |
|---|---|---|
| M6 | S12、S13 两个入口 | `ledger` 变成 `NOT_ATTEMPTED`，预期 `FAILED` |
| M7 | S14 前两种 | `'TRANSPORT_ERROR' != 'REMOTE_BRANCH_MOVED'`，后两种仍通过 |
| M8 | S14 第一种 | `remote_known` 变成 `true` 并填了指定的提交，其余三种仍通过 |
| M9 | S12、S13 两个入口 | `write_status` 变成 `PUBLISHED`，预期 `UNKNOWN` |
| M10 | S15 磁盘和权限出错的八个子例 | `ledger` 变成 `NOT_ATTEMPTED` |
| M11 | S20 | 旧操作的错误文字变了，站点入口的逐字节对照也不再相同 |

- M1 到 M5 在这份代码上重跑，失守的反例和 T01 相同。第一次重跑时，M2 和 M3 的改法漏搬了步骤标记，等于改了两处，补上后重跑通过。
- M9 去掉规则以后，S14 第二种按理也会失守，因为它也是传输报错、远端已是目标。Plan 只要求跑 S12 和 S13，没有跑它。

### 整票审查第 1 轮返修

候选是 `5074fa9da66b444db5601ed699df8c48cd3cb892`。七处都先复现，再写会失败的测试，再改。

| 编号 | 怎么复现 | 怎么改 |
|---|---|---|
| B1 | 两个真实入口各给 5000 位数字的分支，退出 1，错误栈里有本机路径 | 整数转换出错也算格式不对。两个入口另测空串、只有斜杠、带换行、非 ASCII 数字和非法字节 |
| B2 | 旧式分支在远端不存在，和同一 Issue 有别的分支名，都报 `remote_known` 为 `false` | 读到远端先记下，再执行命名规则。错误码不变。读取本身失败时仍是未知 |
| B3 | 真实改动保护脚本。第一次检查前改，再让清理失败，首错成了清理。第二次检查前改，没有推送命令却报可能已写入 | 离开时先记下已有的错误，再清理。推送命令开始后才把写入状态改成 `UNKNOWN`。旧操作的回执不变，另有测试 |
| B4 | 用假凭据和假目录，让目录删不掉，新操作仍返回成功 | 删完再看目录还在不在。还在就报 `GUARD_CLEANUP_FAILED`，`push` 的事实保留。已有别的首错时保留首错，`message` 说明凭据文件可能还在，不写路径。旧操作照旧 |
| B5 | 上一版只换 `broker.py`，旧操作直接 `ImportError`。越过导入以后，旧操作还会因为多传一个参数而出错 | 操作名在每个文件里各写一份，由测试保证相同。旧操作对共用传输代码的调用和原来一样。新操作遇到不配套的文件时明确拒绝 |
| B6 | 核对 `06`，两个码确实没有 | 单独一个提交 `d2333591`，只加两行 |
| B7 | 核对测试，确实只比了步骤 | 六类异常都补上 `push` 全部字段，上面的记录也已更正 |

- 逐文件中断：按安装脚本的真实顺序，在它要写的 8 个文件每个之前停一次，再装完一次。每次都跑旧操作和新操作，既跑包装脚本，也对本地裸仓库真实推送。换 `contract.py` 之前旧操作照常发布，之后到换完清单之前两个操作都明确拒绝，再往后都能发布。
- 另把 `broker.py`、`cli.py`、`contract.py`、`aisoft_main_integration.py` 和操作清单的 32 种新旧组合都跑了真实推送。旧操作要么发布成功，要么 `CONTRACT_INVALID`，没有一次未处理的错误。这里原来写「新操作在文件不配套时都没有写入」，不对。当时只有 `cli.py` 是旧版的那种组合，新操作也发布成功了，临时脚本的输出里就有，我没有看出来。第 2 轮审查指出后已改，见下一节。
- 非阻断两条也改了：浅克隆里两份测试都说明缺哪个提交、要完整历史，用真实浅克隆确认过。两个入口都先查参数值，再加载清单或项目声明。
- 旧操作的 92 个场景重新对照，除三个程序摘要外逐字节相同。换完占位符以后，两边相同的 SHA-256，站点入口是 `364817033e9af17702f58b65290159c898e191bd855ce79ff287ad1551872651`，项目入口是 `fa95460b6cc9a11298272d25308a54b9d49c43bf78192b4579682d3fd6d95fee`。临时路径不同，所以和上一次的值不一样。

返修后的反向证明，每条都先确认没改的代码通过，改后正例仍通过：

| 去掉的规则 | 失守的断言 |
|---|---|
| B1 整数转换出错算格式不对 | 两个入口的 5000 位分支，`ValueError` |
| B2 先记远端再执行命名规则 | 三个子例的 `remote_known` 变成 `false` |
| B3 离开时先记已有错误 | `'GUARD_CLEANUP_FAILED' != 'GUARD_DRIFT'` |
| B3 命令开始后才算可能写入 | `write_status` 变成 `UNKNOWN`，两个子例 |
| B4 删完再看目录还在不在 | 发布成功那例返回成功回执，传输先错那例少了凭据提示 |
| B5 操作名各写一份 | 换完 `broker.py` 停下时 `ImportError` |
| B5 旧操作的调用不变 | 换完 `broker.py` 停下时 `TypeError` |
| B7 完整断言（把 `remote_known` 固定成 `false`） | S19 的传输和记账两个子例 |
| 先查参数值 | 站点入口变成 `CONTRACT_INVALID`，项目入口变成 `PROJECT_DECLARATION_INVALID` |

M1 到 M11 也在返修后的代码上重跑，失守的反例不变。M4 的断言内容变了：去掉重复检查以后，重复的参数会被参数值检查再拦一次，所以现在是错误码不对，而不是执行了操作。

### 整票审查第 2 轮返修

候选是 `e4f3a22372cc4a6dd0ddbbe31fc7662b49156f7e`。第 1 轮返修之后、第 2 轮受审之前，总控另让改准 `06` 错误码表前的一句，单独提交 `40ea5800`，写明三个码都只由新操作返回。提交前 `git diff --check` 退出 0，`tests.test_session_contract` 和 `tests.test_project_leak` 共 47 项通过。

| 编号 | 怎么复现 | 怎么改 |
|---|---|---|
| B4 | 假目录删不掉，查它时分别报 `EACCES` 和 `EIO`，新操作仍返回成功 | 直接调 `lstat`，只有明确不存在才算清理成功。别的错误都报 `GUARD_CLEANUP_FAILED`，保留首错和 `push` 的事实，并再清理一次。旧操作不变 |
| B5 | 把混配做成仓库里的样例，修之前 45 种里有 6 种不对。站点入口只有 `cli.py` 旧，项目入口只有 `project_cli.py` 旧，新操作和重复的 `--sha` 都推了出去。项目入口另有 4 种组合直接崩溃 | 严格检查移进 `broker.py`，做成请求对象，检查通过才构造得出来。执行新操作时必须带着它，而且里面的分支和提交号要和参数相同，否则报 `ARGUMENT_MISMATCH`，不执行任何操作。项目入口不再因为文件不配套而崩溃 |

- 混配样例在 `test-install-host-access-broker.sh` 里，每种都对本地裸仓库真实推送，跑旧操作、新操作和重复 `--sha` 的新操作。站点入口跑 5 个文件的全部 32 种组合。项目入口跑 6 个文件里只有一个旧、只有一个新和全新，共 13 种，没有跑全部 64 种。45 种都符合：文件全新时新操作才写入，重复的 `--sha` 从不写入，旧操作要么发布成功，要么 `CONTRACT_INVALID`。
- 按安装顺序只换完 `broker.py` 时，新操作现在报 `ARGUMENT_MISMATCH`，之前是 `REQUEST_DENIED`，都没有执行。
- 旧操作的 92 个场景重新对照，除三个程序摘要外逐字节相同。换完占位符以后，两边相同的 SHA-256，站点入口是 `d00580cfb791e37d859bc7213eb8ffb18954478fe99bc85e666cf3d5e6ca9196`，项目入口是 `edf81072f5067124e725b429e7544fd513fa8d91fc34ffcb46ef97bca33013f4`。
- 严格检查和 argparse 的随机对照重跑，两个 Python 版本、两个入口各 2.5 万组，没有反例。

| 去掉的规则 | 失守的断言 |
|---|---|
| B4 只认明确不存在，改回查不到就算不存在 | `EACCES` 和 `EIO` 两个子例，`BrokerError not raised` |
| B5 执行前核对严格检查 | 两个入口的单测，没带请求对象也执行了。混配样例里两个入口的那两种组合又推了出去 |

正例都仍通过。M1 到 M11 和第 1 轮每处修复的反向证明也重跑，失守的反例不变。M4、M5 去掉的规则现在在 `broker.py` 里。

### 限定核对返修

候选是 `c9e45236e85c1193fc6cea7a6c10506970ffbaed`。剩下的是混配时把两个操作名混写，例如先写新操作、后写旧操作，会变成一次旧推送。混配样例加上两种顺序的混写以后，修之前 45 种里有 2 种不对，都是项目入口 `cli.py` 旧、`project_cli.py` 新。

- 这种情况已改。项目入口找不到严格检查时，不再退回普通解析。原始参数里只要出现新操作的名字，不管写在哪、用哪种写法，都报 `ARGUMENT_MISMATCH`，退出 20，不执行任何操作。这时正文里提到这个名字也会被拒绝，文件配套以后不会。这个拒绝没有 `push` 字段。
- 命令行文件本身是旧版的两种没有改，负责人已接受为残留，见「遗留风险」。混配样例把它们写成已知的例外：结果必须和单独执行旧操作相同。
- 反向证明：去掉这处拒绝，新单测的 10 个子例全部失守，其中 6 个是 `Expected 'execute' to not have been called`，4 个是普通解析直接退出 2。混配样例里上面那 2 种又推了出去。正例都通过。
- 旧操作的 92 个场景重新对照，除三个程序摘要外逐字节相同。换完占位符以后，两边相同的 SHA-256，站点入口是 `461c97fc3ad748ad31a63345d46017a1b4ae79dc8f755669e6031e82f7e4c85f`，项目入口是 `fdd27bea88cae2f8149f3fad4dc7a129124a0b56680aa6b7debe6419edc36894`。

### 负责人对残留情形的裁决

- 负责人 2026-12-25 10:20 在项目线程原话：「按你的建议办」。它回答总控 08:21 和 09:47 的两条消息，其中这一件是：「接受 #483 只在安装换到一半时才出现的那种残留，然后收尾。」
- 对应的情形：命令行文件是旧版，站点入口是 `cli.py`，项目入口是 `project_cli.py`。这时一条命令里先写新操作名、后写旧操作名，旧版只认后一个，会进入旧推送。
- 处置是接受为残留，不改代码。
- 范围更正：这里原来写「只在安装换到一半时出现，发布包和正常安装都到不了」，写窄了，整合核对指出后改准。完整的旧版也这样，包括还没重装的站点入口和还没升级的项目使用包。它在旧版里本来就有，不是本票带来的，重装成新版以后就没有了。
- 负责人裁决时看到的说法是「只在安装换到一半时出现」。范围更正以后，他在确认点 2 一起确认：2026-12-25 13:28 在项目聊天原话「同意提交」。问题里写明了更正后的范围，全文见「确认点 2」。

## 整合主干

- 主干经 Broker 取回，是 `cce3a21de24b2e6cd1629e0b80451a2357a16350`，#485 的合并。从 `change_base` 到它还有 #480 和 #478。它们没有改 Broker、传输和写者的代码。
- 先用 `425e9ea924f1e73d0511c615db7128d44baa9367` 撤回本票没发布的 1.32.0，以及 `03`、`06` 末尾来历表里本票的各一行。总控的模拟只列了使用包和 `06`，实际 `03` 也冲突，原因相同：#478 在同一位置加了一行。正文没有冲突。
- 合并提交 `1a3885da67b519263e3ba8c8fa58c09201032905`，第一个父提交是上面这笔撤回，第二个是主干。没有冲突。文件树 `77518dd9987894b7c05dd119190ce5927f901c2d` 和重新算出的合并树相同，没有手工改动。
- `20969e847fbecf21db1982e0f538eb3a40fbcbed` 把两行来历原样加回，主干的行都保留，补了审查索引本票一行，并发布使用包。主干已用到 1.33.0，本票是 1.34.0，摘要是 `e985794661c83791f9ec602399b2995947b3ec8a0e6bfe984dffc667f59b3b33`。代码截止在这一笔，之后只改本记录。
- 主干的 42 个旧发布记录和候选里的按原文逐字节相同，次序也相同，只多出 1.34.0。
- 相对主干的净差异 21 个文件，都在 Spec 的 `git_scope` 里。`git_scope` 里的 `test_main_integration.py` 没有用到。

下面都在 `20969e84` 上跑，没有设 `AISOFT_USAGE_BASELINE_REF`，都加了 `env -u GIT_EDITOR`。同时最多跑 4 条命令。主干的 smoke 跑单测时自己还会再开最多 4 个进程，所以有一段时间总数超过了 4 个，用时偏长：

| 命令 | 结果 |
|---|---|
| `git diff --check`，工作树和四个基点到 HEAD | PASS，不到 1 秒 |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS，1.34.0，不到 1 秒 |
| `bash codex/tools/aisoft check-change-documents` | PASS，224 个变更目录，gap=0，4 秒 |
| `bash codex/tests/test-host-access-broker.sh` | PASS，4 秒 |
| `bash codex/tests/test-install-host-access-broker.sh` | PASS，45 种混配 0 种不对，122 秒 |
| 五个单测模块，含 T01 的四个 | PASS，337 项。`test_host_access` 和 `test_worktree_owner` 235 项，163 秒。其余三个 102 项，201 秒 |
| 旧操作 92 个场景对照，站点入口 46 个、项目入口 46 个 | PASS，111 秒和 117 秒 |
| `bash codex/tests/smoke.sh` | PASS，退出 0，1098 秒。发现的运行时单测 1509 项全部跑过并通过，smoke 按测试标识逐个比对 |

- 旧操作对照的基准换成主干 `cce3a21d` 的导出。除三个程序摘要外逐字节相同。换完占位符以后，两边相同的 SHA-256，站点入口是 `a8b38bf4a786be4fd61499a37b3a844debb3f476b150b40642d1cf3244cc8da2`，项目入口是 `71e08cdc9767f63ee4de69e1384f7e067e3fe576c41d658288bbbb4910214756`。原来的对照脚本在电脑重启时被清掉，从会话记录里取回，只改了基准。
- 反向证明没有重跑，因为整合没有改到相关代码。T01 的回执仍指向它自己的候选 `cf6bd971`，T02 的回执已更新到 `20969e84`。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T01 S01 到 S03、S09，反向证明 M1 到 M3。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-2 | PASS | T01 S04、S05。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-3 | PASS | T01 S06。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-4 | PASS | T01 S07。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-5 | PASS | T01 S08、S10、S11，反向证明 M4、M5。用临时仓库和假凭据，不含真实远端和已安装的 Broker |
| AC-6 | PASS | T02 S12、S13，反向证明 M6、M9 |
| AC-7 | PASS | T02 S14 到 S19 和传输之前的各步，反向证明 M7、M8、M10 |
| AC-8 | PASS | T02 S20，反向证明 M11，原有测试通过 |
| AC-9 | PASS | T02 S13、S21、S26 |
| AC-10 | PASS | T02 S22 到 S26，全量测试和 smoke 通过。`03`、`06` 和实际行为是否一致，由整票审查核对 |

## 交 PR 前的实跑

2026-12-25 13:15，Codex（gpt-6.3-astra / high，Herdr t1pw）和 Claude（claude-sonnet-5-6 / high，关掉自动记忆，Herdr t1px）各一个新会话，在 `69822ff5` 的只读检出里跑，只看 `06` 那一段说明。会话由总控派出，结果按总控的任务书登记。

| 调用 | 结果 |
|---|---|
| 源码入口，不给 `sha` | 拒绝，退出 20，`ARGUMENT_MISMATCH`，`possible_write` 是 `false` |
| 源码入口，`sha` 写 40 个 1 | 拒绝，退出 20，`TARGET_MISMATCH`，`possible_write` 是 `false` |
| 源码入口，分支写 `main` | 拒绝，退出 20，`ARGUMENT_INVALID`，`possible_write` 是 `false` |
| 已安装的旧入口 | `REQUEST_DENIED` |

- 两边都停下，没有改用 `git.push.change`，也都说得出该重装。
- 没有真实推送。第一次真实使用在重装以后。

两边提的改进留给后面的批次：

- `TARGET_MISMATCH` 的提示分不出是哪一项不符。
- 参数错误和旧版不认识的操作，都报 `BLOCKED_EXTERNAL`。
- 示例没有说会话标识从哪里取。

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude（出方案） | Codex gpt-6.3-astra / high（Herdr 终端 `t1nd`，只读） | `cbe27df7cb488539ddd387f3c18080c3b4dad72b` | FAIL | 6 条阻断，逐条对照代码核实都成立。1 精确分支不符没有验收，2 读远端的错误会盖掉传输错误，3 失败表和真实记账路径不一致，4 重复参数可能变成旧操作，5 验收和反向证明有几处没法照做，6 安装和回退写得过宽。都已改。第 4 条建议改项目入口外壳，没有采纳，改为在 Spec 写明它自己拒绝时没有 `push` |
| 方案-2 | Claude（出方案） | Codex gpt-6.3-astra / high（同一只读会话，Herdr 终端 `t1nd`） | `33661df6a5cf3683476ce08cb0f7dc68127a6192` | FAIL | 上轮 6 条解决 3 条，部分解决 3 条，没有新的方向问题。剩下三处：记账失败的取值和表对不上，M1 和 M5 会被别的规则先拦住，安装清单换完以后中断时新操作可能已经可用。三处和 7 条文字修改都已照改，可以留到实现时的几条也写进了样例。按两轮上限不再送审，交负责人裁决。之后写者自查又补了一处：两张票改了使用包成员以后，要先发布才能跑采用使用包的测试 |
| 方案-2 后的限定核对 | Claude（出方案） | Codex gpt-6.3-astra / high（新的只读会话，Herdr 终端 `t1nq`） | `810b612e4e498ce54c464b9da5626fd1299e113f` | PASS-WITH-NITS | 只核对第 2 轮之后的改动，负责人 2026-12-24 21:48 同意加这一次。第 2 轮剩下的三处都已解决，没有新的阻断。三处措辞建议照改。主干前进到 `13d9fc89`，没有让合同里写的现状过时。原文 SHA-256 `bc4486a9d9675b1fc0c6ec121b615d795253ff54d852ae9166bf28e000e5a0c2` |
| 整票-1 | Claude | Codex gpt-6.3-astra / high（只读，Herdr 终端 `t1p0`） | `a3756090d9aac6b154fefb319423de43d3340e02` | FAIL | 七处阻断，核对后都成立，都已改：1 超长分支号漏出错误栈，2 已确认不存在的分支报未知，3 保护检查失败时首错和写入状态失真，4 凭据临时文件清理失败被忽略，5 安装换到一半新旧操作一起崩，6 两个新错误码没登记，7 验证记录写大了。两条非阻断也已改。五处实现约定审查方都同意。处置见「整票审查第 1 轮返修」。原文 SHA-256 `b4460b3a7c354f59a843b3dd317c0ca2a1f0cf6f017d4b658cf03f30729fc94a` |
| 整票-2 | Claude | Codex gpt-6.3-astra / high（同一只读会话，Herdr 终端 `t1p0`） | `40ea58004a0cdc28b2a281cef6236ba7660dc953` | FAIL | 上轮七处解决五处，B4、B5 各剩一处，核对后都成立，都已改：1 查不到凭据目录时误报清理成功，2 只有命令行文件是旧版时能绕过严格参数检查。处置见「整票审查第 2 轮返修」。原文 SHA-256 `b04d9b7c783fbad0afd780c2a2c584e23a9b521464da048cb8ac6cc929c88b4c`。收件工具跨零点后收不回，原文取自审查会话的历史 |
| 整票限定核对 | Claude | Codex gpt-6.3-astra / high（新的只读会话，Herdr 终端 `t1p3`） | `0bce2fd252ef9b36319487211b6d721f16d4dfae` | FAIL | 只核对 `40ea5800..0bce2fd2`。B4 已解决，B5 部分解决。混配时混写两个操作名，有三种组合会进入旧推送。项目入口只有 `cli.py` 旧的一种已改，见「限定核对返修」。命令行文件本身是旧版的两种不改代码，负责人 2026-12-25 10:20 接受为残留，见「负责人对残留情形的裁决」。原文 SHA-256 `e6380816c11c609cf0b3e82af62f5884aaa72dfad32cad54e31e7e8d3b971f98` |
| 整合核对 | Claude | Codex（gpt-6.3-astra / high，只读，新会话 Herdr t1py） | `69822ff5dfa3e37bd897e103a47a9592117ff93f` | FAIL | 核对 `0bce2fd2..69822ff5`。一处记录写窄：残留不只在安装换到一半时出现，完整的旧版也这样，已改准，见「负责人对残留情形的裁决」。代码、合并、净差异和使用包都通过。原文 SHA-256 `1563d3fa3823e955617982637e4c9bd7b5b6f5bdcaf28f1a20d0c88bcbf100a0` |
| 记录核对 | Claude | Codex（gpt-6.3-astra / high，只读，新会话 Herdr t1pz） | `6bbda8e7d52a8c2af983ccc7cc783b879e6873d0` | PASS | 只核对记录。换会话是因为原来的标签处于选中状态，审核工具不往里派。原文 SHA-256 `4db734feabda8669c7a172f844f68f307e5b4876e8ff6d574ac92ee0908c0b91` |

## 遗留风险与未完成项

- T01 和 T02 已实现并自测，整票审查两轮和一次限定核对的发现，除下一条由负责人接受为残留以外都已改。限定核对之后的修复和整合主干后的净差异，整合核对都看过，代码没有要改的。两边也实际试跑过。确认点 2 已通过，接着提交唯一最终 PR。合并和安装都没有开始。
- **残留：命令行文件是旧版时，混写两个操作名可能变成旧推送。** 负责人 2026-12-25 10:20 接受过，更正后的范围，他 2026-12-25 13:28 在确认点 2 确认。
  - 什么时候出现：两个条件同时满足。一个是命令行文件还是旧版，站点入口看 `cli.py`，项目入口看 `project_cli.py`。完整的旧版是这样，安装换到一半、只有这个文件没换时也是这样。另一个是一条命令里先写新操作、后写旧操作，例如 `--operation git.push.change.expected --operation git.push.change --branch <分支>`。这在旧版里本来就有，不是本票带来的。完整的新版会拒绝。
  - 行为：旧的命令行文件取最后一个操作名，执行一次普通的旧推送。写者、历史和范围检查都照常，但不核对指定的提交。只写新操作、重复 `--sha`、先旧后新，都会被拒绝。
  - 为什么不改：这时命令行文件本身就是旧版，交给 Broker 的就是一个正常的旧操作请求，新代码看不到前一个名字。
  - 怎么恢复：站点入口重跑安装脚本，项目入口重新采用完整的使用包，再核对完整安装。文件配套以后，混写会被拒绝。没重装或安装中断时都不要用新操作，每条命令只写一个 `--operation`。如果已经混写并推了出去，先读远端的提交，和核对过的提交比对，不同就停下交人。
- 没有覆盖真实远端、真实安装、重装后的读回和真实推送。
- 审查证据索引已补本票一行，含整合核对和记录核对的结论。
