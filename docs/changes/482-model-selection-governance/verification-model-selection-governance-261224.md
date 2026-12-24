---
issue: 482
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/482
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - functional-change
  - platform-governance
  - agent-governance
depends_on: []
status: in-progress
branch: change/482-model-selection-governance
created: 2026-12-24
updated: 2026-12-24
---

# #482 验证记录

## 基线与范围

- 基线：2026-12-24 经 broker `git.fetch.main` 后，`origin/main` = `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`，作为 change_base。
- 环境：本机 Mac，worktree `worktrees/issue-482-model-selection-governance`。
- 合同起草会话：Claude Code，`get_session self` 读回 `claude-opus-5-6` / `high`（2026-12-24）。
- 本记录证明 AC-1 至 AC-6。合同已批准。

## 批准与型号记录

- 确认点 1：负责人 2026-12-24 在 AIGitea 项目线程「审核模型选型实施设计 R1」回复「同意并批准」，对应的问题是批准 #482 合同并开始本地实现，同时允许 T01 在切不到 Sonnet 5.6 时改用 Opus 5.6 / high。消息标识 `cmsg_01XBx4ZKP7wpjum5fhJ75idASno8EqZMQeZUtcHz8mCuJL`。
- T01 初选为 Sonnet 5.6 / high。开工前尝试切换本会话型号，被客户端钩子拒绝，提示须由用户在型号菜单中选择。按上述预授权，T01 目标改为 Opus 5.6 / high。
- 批准时重新取回主线，仍为 change_base。
- 实际执行配置（2026-12-24 21:13 补记，回应代码-1 的 F6）：

| 工作项 | 计划 | 实测 | 证据 |
|---|---|---|---|
| T01、T02 及整合与验证 | T01 预授权 Opus 5.6 / high，T02 为 Opus 5.6 / high | `claude-opus-5-6` / `high` | 会话 `ca2c9948-eaeb-4ddb-a42c-202aec4ef35f` 的原始记录，批准后 20:47 至 21:12 共 50 条模型响应，每条的型号与强度字段均为该值。`get_session self` 读回一致 |
| 修复 F1 至 F5 | Sonnet 5.6 / high | `claude-sonnet-5-6` / `high` | 会话 `8d236bd6-4352-4695-b478-03fc02c7d296`（Herdr `t1nm`）的原始记录，21:13 至 21:17 共 48 条模型响应，字段均为该值 |

## 起草阶段盘点

以下为 2026-12-24 起草合同时的只读观察。T02 的复核见表后。

**历史路由卡**　主干共 35 张，22 张带 provider，其中 19 张 `effort: max`，#457、#470、#477 为 `high`。设计所写的 34、21、19 取自 `e8a31437`，差异来自 #477 合并。全部 35 份 Summary 的状态都是 `pr-open`，不能据此判断是否在途。

**历史回执中的路由表摘要**

| 摘要前 12 位 | 来源提交 | 出现次数 | 处理 |
|---|---|---|---|
| `e589e3f45d68` | `305978d2`（现行） | 14 | 本票存快照 |
| `503c0259104b` | `c2d4190e` | 2 | 可从 git 取回，不补存 |
| `850b91ae60b3` | `2ab74678` | 4 | 同上 |
| `184608fd3d35` | `9e03f834` | 10 | 同上 |

**平台仓在途合同**

| Issue | 状态 | 路由表摘要 | 核实程度 |
|---|---|---|---|
| #468 | 已批准，实现中 | 现行 | 已核实工作树文件，会话回执未核实 |
| #480 | 合同起草中，未批准 | 现行 | 已核实工作树文件 |
| #478 | 合同准备中 | 不适用 | 只读到 Issue 正文，未见工作树 |

**T02 复核（2026-12-24，`origin/main` = `bea0489f`）**　起草后的变化如下，上表保留当时所见。

| Issue | 现状 | 路由表与 `08` §7.3 | 核实程度 |
|---|---|---|---|
| #468 | 已合并进主线 | 未改 | 已核实 |
| #478 | 合同已批准，尚无开始回执 | 未改 | 已核实工作树与本地回执目录 |
| #480 | 合同已批准，尚无开始回执 | 未改 | 已核实工作树与本地回执目录 |

两张在途合同都没有占用 ADR 0004 编号。

**项目所用使用包**　取自各项目本机检出的远端跟踪主线，没有重新联网取回，可能落后。各项目在途合同未核实。

| 项目 | 版本 | 跟踪提交 | 技能落点 |
|---|---|---|---|
| HSDB | 1.8.0 | `36ab5b5`（2026-12-20） | `.agents`、`.claude` |
| LocalWMS | 1.27.1 | `da0cdac5`（2026-12-24） | `.agents`、`.claude` |
| SFMDigitalBoard | 1.8.0 | `3bb6b78`（2026-10-21） | `.agents`、`.claude`、`.cursor` |
| NewEMaint | 1.2.0 | `a3ecc09f`（2026-12-11） | 未见 |

**设计归档**　原件 SHA-256 `d4868095c7f9b601756282cc4827ae15d95aff83973488d5d86eaa3f1702545b`，归档件 `12c122dfbb3772b0473405619d007f670647de1c110fe8e58d8735b1ae4fa426`。差异只有链接，仓内链接改为相对路径，四处仓外链接改为文字说明。

## 实现说明

- 清单最初把映射放在路由表条目之内。自查发现，只改 `08` §7.3 而不改路由表时无法登记，而负责人之后要单独确认新映射。现改为两者按各自摘要登记。文件位置与 spec 一致。
- 归档的来源提交须是改动所在提交，所以修改与归档要分两笔提交。失败提示已写明。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 先失败后通过 | PASS | 只有测试、没有数据时 6 项均 ERROR。写入数据后 `test_policy_history.py` 6 项通过，`test_route_policy.py` 35 项通过 |
| T01 反向证明，应失败 11 种 | PASS | 在 `bfb3b151` 的归档副本中逐一改动，全部失败并指出对象。改快照路由表一字节、改快照映射、多出未登记文件、改当前路由表未归档、改当前 `08` §7.3 未归档、改 #457 的 `effort`（其理由已含该词）、改 #474 的 `tier`、改 #474 的 provider、改 #457 的覆盖理由、删除 #457、从基线抽掉一张卡 |
| T01 反向证明，应通过 5 种 | PASS | 未改动、新增未登记卡、改 `08` §7.4、单独更换映射并归档、路由表更新并归档 |
| T01 错误来源提交 | PASS | 在共享对象库的临时克隆中把来源提交改成不存在的值，测试失败并报「来源提交读不到」。无 Git 历史的副本跳过此项，仍按摘要核对 |
| T02 提交前 | PASS | `check-change-documents` 两项通过，使用包 `--verify` 为 1.30.0，ADR 与归档件的仓内链接全部可达 |
| 整合主线 | PASS | T02 期间 #468 合入主线。本地 smoke 要求来源不落后主线，因此按 spec 在提交准备阶段用 merge commit 整合。`308aead3` 的父提交依次为 `0413a53d` 与 `bea0489f`，无冲突，无手工改动，与本票文件无交集 |
| 完整 smoke（整合后） | PASS | `308aead3` 上 rc=0，单测 12、46、1031、1 项全部 OK |
| 改动范围 | PASS | 相对 `bea0489f` 共 13 个文件，全部在 `git_scope` 内。路由表、技能、模板、`usage/`、运行时代码和 broker 没有本票改动 |
| 修复 F1 至 F5（`a0bb64f1`） | PASS | `test_policy_history.py` 7 项、`test_route_policy.py` 35 项通过，原写者接回后复跑一致。修复会话用同一脚本先跑旧版测试，24 种情形有 16 种不符预期，新版全部符合 |
| 修复后完整 smoke | PASS | `a0bb64f1` 上 rc=0，单测 12、46、1032、1 项全部 OK |
| `review-candidate` | 不适用 | 该工具拒绝含整合提交的历史，spec 风险表已说明。审查改为固定 `bea0489f`..候选 HEAD 的净差异 |
| required CI | NOT RUN | PR 建立后才有 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | 快照用例与字节反证，见「执行结果」 |
| AC-2 | PASS | 代码-1 判 FAIL 后修复，代码-2 复核 PASS，反证见「执行结果」 |
| AC-3 | PASS | 代码-1 判 FAIL 后修复，代码-2 复核 PASS，反证见「执行结果」 |
| AC-4 | PASS | ADR 0004 写明 E1 至 E8、出处、生效条件、批次与回退，ADR 0002 与 README 有入口 |
| AC-5 | PASS | 归档件摘要已重算一致，在途合同已复核，项目版本仍标明未联网核对 |
| AC-6 | PASS | 整合后 smoke、使用包核对与改动范围。CI 待 PR |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Claude | Codex `gpt-6.3-astra` / high（只读，Herdr `t1nj`，发起方收件核对 `match`） | `2a9cecc972b2f52143cb4286035828c4f98c4bd8` | FAIL | 1 阻断、4 重要、1 次要，均成立。F1 归档可被删改而测试仍过，F2 空覆盖理由的缺失与类型变化漏判，F3 基线成员只核对数量，F4 来源对象类型、映射编号与解释代码摘要校验不全，F5 无 Git 时报错，F6 缺实际配置记录。F6 已在本节之前补记，F1 至 F5 交新会话修复 |
| 代码-2 | Claude | Codex `gpt-6.3-astra` / high（同一只读会话，发起方收件核对 `match`） | `a0bb64f184d058dc09a6a039c73107b995c7c8bd` | PASS | F1 至 F6 全部解决，AC-1 至 AC-6 为 PASS。新增 2 条次要建议 N1、N2，审查方认定不阻断，记入遗留风险 |

代码-1 审查范围：`bea0489f76acbaf5eff1d4a8db1edc21f909dc2f`..`2a9cecc972b2f52143cb4286035828c4f98c4bd8` 的净差异。AC-1、AC-4、AC-5、AC-6 为 PASS，AC-2、AC-3 为 FAIL。审查方独立重建 35 张卡，与基线全部一致，并确认整合提交没有夹带。

代码-2 审查范围：同一 BASE 到 `a0bb64f184d058dc09a6a039c73107b995c7c8bd`，重点为代码-1 之后的两笔提交。审查方复测上轮反例，并对 35 张卡做 385 次内存变异，全部被拦截。

修复交接：T02 含治理文字，按 plan 全局约束，修改 T01 的测试由新会话重读合同与治理差异后进行。`86b0a4fb` 交出，会话 `8d236bd6` 接管（读回 `taken-over`）并提交 `a0bb64f1`，随后停写退出，原写者再次接管并读回 `taken-over`。

设计稿的两轮 Codex 审核发生在立票之前，对象是设计文件，不计入本表轮次。

## 执行记录

```aisoft-execution
{
  "change_base": "2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 482,
          "branch": "change/482-model-selection-governance",
          "owner": "ca2c9948-eaeb-4ddb-a42c-202aec4ef35f",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-482-model-selection-governance",
          "provider": "claude",
          "plan_path": "docs/changes/482-model-selection-governance/plan-model-selection-governance-261224.md",
          "semantic_hash": "41941d9a4d410da166ec0f8e1cb48590c43bf1851f40311bdfd5aa00287e81ea"
        },
        "ticket": "T01",
        "ticket_base": "60a46a559a6f6acda8e7040c1e442fdb8e6a02c8",
        "raw_plan_sha256": "e07da51ec6478d152fcbf8400e9062332d4f4617bb05013caad1d8d67c886e1e",
        "scope": [
          "docs/changes/482-model-selection-governance/summary-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/spec-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/plan-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/verification-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/evidence/implementation-design-r4.md",
          "codex/policy-history/manifest.json",
          "codex/policy-history/e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae/route-policy.md",
          "codex/policy-history/e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae/tier-mapping.md",
          "codex/runtime/tests/fixtures/route-cards-baseline.json",
          "codex/runtime/tests/test_policy_history.py",
          "docs/adr/0004-model-selection-separation.md",
          "docs/adr/0002-deterministic-development-flow.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/482/issue-482-99b6ae165f2ba2c9-41941d9a4d410da1.md",
        "scratch": ".superpowers/sdd/issue-482-99b6ae165f2ba2c9-41941d9a4d410da1",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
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
      "base": "60a46a559a6f6acda8e7040c1e442fdb8e6a02c8",
      "head": "bfb3b1516eaaed914391bc55791f9c7ed339277e",
      "semantic_hash": "41941d9a4d410da166ec0f8e1cb48590c43bf1851f40311bdfd5aa00287e81ea",
      "validation_sha256": "2f575fbcfd49ceb8cb3e730677b933bef0a9909447fbba8293f0929ec5d375c6",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS"
      },
      "checks": [
        {
          "command": "env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_policy_history.py",
          "result": "PASS",
          "evidence": "bfb3b151 上 Ran 6 tests OK。无数据时先运行一次，6 项均 ERROR。反向证明见「执行结果」"
        },
        {
          "command": "env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_route_policy.py",
          "result": "PASS",
          "evidence": "bfb3b151 上 Ran 35 tests OK"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 482,
          "branch": "change/482-model-selection-governance",
          "owner": "ca2c9948-eaeb-4ddb-a42c-202aec4ef35f",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-482-model-selection-governance",
          "provider": "claude",
          "plan_path": "docs/changes/482-model-selection-governance/plan-model-selection-governance-261224.md",
          "semantic_hash": "41941d9a4d410da166ec0f8e1cb48590c43bf1851f40311bdfd5aa00287e81ea"
        },
        "ticket": "T02",
        "ticket_base": "d03b96bb571cf76a64fec9a840c99486554d3bc2",
        "raw_plan_sha256": "93e5d76b9674ff9bb563e6022b0af7a5213273b811731771221ef83471a1f829",
        "scope": [
          "docs/changes/482-model-selection-governance/summary-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/spec-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/plan-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/verification-model-selection-governance-261224.md",
          "docs/changes/482-model-selection-governance/evidence/implementation-design-r4.md",
          "codex/policy-history/manifest.json",
          "codex/policy-history/e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae/route-policy.md",
          "codex/policy-history/e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae/tier-mapping.md",
          "codex/runtime/tests/fixtures/route-cards-baseline.json",
          "codex/runtime/tests/test_policy_history.py",
          "docs/adr/0004-model-selection-separation.md",
          "docs/adr/0002-deterministic-development-flow.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/482/issue-482-99b6ae165f2ba2c9-41941d9a4d410da1.md",
        "scratch": ".superpowers/sdd/issue-482-99b6ae165f2ba2c9-41941d9a4d410da1",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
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
      "base": "d03b96bb571cf76a64fec9a840c99486554d3bc2",
      "head": "0413a53d8a4ed37faf9cc600ff0447366fcbf146",
      "semantic_hash": "41941d9a4d410da166ec0f8e1cb48590c43bf1851f40311bdfd5aa00287e81ea",
      "validation_sha256": "3b7ff96fb4958e7e7a3fe96f2b27be3c3127b96d5654db5dd406008a2c4778ee",
      "ac": {
        "AC-4": "PASS",
        "AC-5": "PASS",
        "AC-6": "PASS"
      },
      "checks": [
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "308aead3（T02 提交 0413a53d 整合主线 bea0489f 之后）上两项 PASS，changes=220 gap=0。整合前同样通过，changes=219"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify",
          "result": "PASS",
          "evidence": "整合前 VERIFIED 1.30.0，308aead3（T02 提交 0413a53d 整合主线 bea0489f 之后）上 VERIFIED 1.31.0，该版本来自主线 #468，本票未发布"
        },
        {
          "command": "env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "308aead3（T02 提交 0413a53d 整合主线 bea0489f 之后）上 rc=0，单测 12、46、1031、1 项全部 OK"
        },
        {
          "command": "git diff --check 2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9 HEAD",
          "result": "PASS",
          "evidence": "308aead3（T02 提交 0413a53d 整合主线 bea0489f 之后）上退出 0，无输出"
        }
      ]
    }
  }
}
```

## 遗留风险与未完成项

- N1（次要）：浅检出缺少基线提交、但新条目的来源提交仍可读时，来源核对会整项跳过。平台 CI 取完整历史，不受影响。
- N2（次要）：首次登记新路由表时，测试不核对它关联的映射是否来自同一来源提交，依赖登记者填对。本次登记已由审查方独立核对。
- N1、N2 留给批次二处理，届时会有工具读取这份清单。
- T01 完成回执的提交为 `bfb3b151`，其后的修复提交 `a0bb64f1` 由代码-2 覆盖。
- 设计修订 4 写入第 2 轮条件后未再送审。
- 各项目在途合同未盘点，项目版本未联网核对。
- required CI、合并后检查均未发生。
