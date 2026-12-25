---
issue: 486
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
depends_on: []
branch: change/486-prod-small-plan
created: 2026-12-24
updated: 2026-12-25
---

# #486 · 验证与审查记录

[Spec](spec-prod-small-plan-261224.md) · [Plan](plan-prod-small-plan-261224.md) · [判级](summary-prod-small-plan-261224.md)

## 基线与范围

- 写合同时的主干：`13d9fc890319c67758f1c6ff3f6e630550852218`，是 #482 的合并。实施的基线在建分支时另记。
- 本记录负责证明 AC-1 到 AC-9。项目升级和采用不在本票。

## 确认点 1

- 负责人 2026-12-24 21:48 同意治1提前做，22:56 在项目线程答复「这两份合同开工 #485 和 #486」。确认前已说明，这里用简版 Spec 加 Plan，和 R13 写的完整版 Spec 不同。
- 方案审查两轮，第 2 轮 PASS，两条建议已采纳。之后只按负责人 22:52 的决定改了审查安排，没有再送审。
- 授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。提交唯一最终 PR 前还要确认点 2。

## 确认点 2

- 负责人 2026-12-25 19:49 在项目线程原话：「同意提交」。
- 它回答同一线程 19:41 的问题：「是否同意提交 #486 的 PR，并且让 #486 不等 #479 和 #489，先合并？」
- 问题前面写明了办法：「合同写的是等 #479 和 #489 先合并，那要等到你现场验收以后，#487 和 #464 也得跟着等。我建议 #486 先合并，那两张票先按旧规则办完手续，再整合主干。Codex 核过，技术上可行。」
- 授权只到提交唯一最终 PR 和修它的 CI，不含合并、安装和部署。合并由负责人自己点，请他合并时会再写一次先合并这一点。

## 整批基线

分支从下面的起点建立。合同迁入、G0、读表和归档都算进整张票审核的范围。

```aisoft-execution
{
  "change_base": "13d9fc890319c67758f1c6ff3f6e630550852218",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 486,
          "branch": "change/486-prod-small-plan",
          "owner": "49afa75d-dda2-4f7e-9cef-ca8c32b41d74",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-486-prod-small-plan",
          "provider": "claude",
          "plan_path": "docs/changes/486-prod-small-plan/plan-prod-small-plan-261224.md",
          "semantic_hash": "2ad35f4918fa8d100340f729b8f86a1e881ed8e9a6937627c0c25314d8c620f8"
        },
        "ticket": "T01",
        "ticket_base": "b28e8649036dd67b7d07290bd6a1c094ea4b9ed8",
        "raw_plan_sha256": "a046ff7abcf2412705d1fd43b423dd22439f31f52840bee782982c601435d8f9",
        "scope": [
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "08-双工具共存与实施.md",
          "AGENTS.md",
          "GLOSSARY.md",
          "README.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-platform/references/route-policy.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/greenfield-planning.md",
          "skills/aisoft-platform/references/onboarding-runbook.md",
          "skills/aisoft-platform/references/project-align.md",
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/issue-session-flow/SKILL.md",
          "skills/gitea-analyze-change/SKILL.md",
          "skills/gitea-spec-plan/SKILL.md",
          "skills/gitea-development-loop/SKILL.md",
          "skills/gitea-implement-change/SKILL.md",
          "templates/project/AGENTS.md",
          "usage/CONTRACT.md",
          "usage/USER-GUIDE.md",
          "usage/bundle.json",
          "codex/policy-history/manifest.json",
          "codex/policy-history/69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c/route-policy.md",
          "codex/runtime/aisoft_loop/route_policy.py",
          "codex/runtime/aisoft_loop/classification.py",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/aisoft_loop/acceptance_evidence.py",
          "codex/runtime/aisoft_loop/review_candidate.py",
          "codex/runtime/tests/test_policy_history.py",
          "codex/runtime/tests/test_route_policy.py",
          "codex/runtime/tests/test_change_control.py",
          "codex/runtime/tests/test_classification.py",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_required_documents.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "codex/runtime/tests/test_acceptance_evidence.py",
          "codex/runtime/tests/test_review_candidate.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/project_source_fixture.py",
          "docs/governance/review-evidence-index.md",
          "docs/changes/486-prod-small-plan/summary-prod-small-plan-261224.md",
          "docs/changes/486-prod-small-plan/spec-prod-small-plan-261224.md",
          "docs/changes/486-prod-small-plan/plan-prod-small-plan-261224.md",
          "docs/changes/486-prod-small-plan/verification-prod-small-plan-261224.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/486/issue-486-f042b15f80a69390-2ad35f4918fa8d10.md",
        "scratch": ".superpowers/sdd/issue-486-f042b15f80a69390-2ad35f4918fa8d10",
        "policy_sha256": "69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, executing-plans, verification-before-completion",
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
      "base": "b28e8649036dd67b7d07290bd6a1c094ea4b9ed8",
      "head": "b889bbaae69235c5dbc5990cbf1798f460a5a12d",
      "semantic_hash": "2ad35f4918fa8d100340f729b8f86a1e881ed8e9a6937627c0c25314d8c620f8",
      "validation_sha256": "05f6052f624a1355a6a16392570cd5716e45869a5c9d073a01173e8d3c27010d",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS",
        "AC-6": "PASS",
        "AC-7": "PASS",
        "AC-8": "PASS",
        "AC-9": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "change_base 到候选提交，退出 0"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime",
          "result": "PASS",
          "evidence": "1060 个用例通过，退出 0，前面加 env -u GIT_EDITOR"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "221 项变更，0 个缺口，退出 0"
        },
        {
          "command": "bash codex/tests/test-usage-bundle.sh",
          "result": "PASS",
          "evidence": "退出 0"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref \"${AISOFT_USAGE_BASELINE_REF:-origin/main}\"",
          "result": "PASS",
          "evidence": "VERIFIED 1.32.0，退出 0"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "末行 Codex platform static smoke checks passed.，退出 0"
        }
      ]
    }
  }
}
```

## 第一步：规则文字

G0 由会话 `12289380-7a71-4327-bb95-9c944744b497` 完成，提交是 `92c1a6c9b9cec149a3ae70ca4cb874922e90671f`。型号和强度从会话记录读回：84 条回复全部是 `claude-opus-5-6` / high，时间从 2026-12-24 22:59 到 2026-12-25 00:04，与 Plan 的预期一致。

## 第二步：读表和归档

2026-12-25 由新会话 `49afa75d-dda2-4f7e-9cef-ca8c32b41d74` 接管工作树，读回 `taken-over`。接手时 HEAD 是 `92c1a6c9b9cec149a3ae70ca4cb874922e90671f`，工作树干净，Spec 和 Plan 的 SHA-256 与任务书一致。型号和强度与 Plan 的预期一致，由总控从会话记录核实。

| 提交 | 内容 |
|---|---|
| `d2d1f3b4ac29bee71355a6fe822fbf4fa9899b1e` | 读表代码认得 D6，D5 只限开发阶段，`test_route_policy` 里因此要变的预期 |
| `b28e8649036dd67b7d07290bd6a1c094ea4b9ed8` | 按摘要归档新路由表，登记两个解释代码，测试补一行条目摘要 |

归档条目：`source_commit` 是第一笔，`contract.py` 摘要 `55692ed4903de13d6f2e7aaee6ad15f86e0b26be7d37c4e391a07bd074212612`，`route_policy.py` 摘要 `b5487148eee869e16c34770f942b2ab805eb4193d15f3b4800ac2ae35245a891`，档位映射沿用 `a80b8ac1…`，条目摘要 `965e3aafe16ecb7256d511e87e64bc2b1eb5843b1e2b0c10fea9c11d7e1ae266`。原有条目和文件没有改动。

两笔提交后，`git diff --check` 退出 0，Plan 写的四个测试模块 70 个用例通过。全量单测 1032 个，还红 16 个，与合同预告的相同：

| 原因 | 用例 |
|---|---|
| 用生产 small 的旧用例没有 Plan | `test_contract` 8 个：`test_contract_defaults_to_production_change_control`、`test_dependencies_are_parsed_and_ordered`、`test_new_named_small_contract_is_resolved_from_explicit_mapping`、`test_route_block_is_accepted_and_validated`、`test_small_contract_is_accepted`、`test_governing_agents_self_modification_is_rejected`、`test_small_contract_requires_measurable_acceptance`、`test_small_spec_must_declare_its_own_complexity`。`test_required_documents` 1 个：`test_small_route_also_preserves_declared_verification`。`test_acceptance_evidence` 1 个：`test_legitimate_plan_exemptions` |
| 使用包成员改了还没发布 | `test_project_source_e2e` 6 个：`test_complete_waits_for_deployment_when_every_merge_deploys`、`test_development_project_prepares_the_synthetic_ticket`、`test_development_route_is_read_from_the_declaration`、`test_open_pr_publishes_an_update_of_adopted_templates`、`test_open_pr_refuses_a_first_time_template_add`、`test_whole_flow_without_any_platform_record` |

T01 做完后全部转绿。

## 送审前的补充

T01 第一次登记完成时的代码候选是 `7499c0100371afe55a4b631bc42a8f2e2ace04bb`，登记提交是 `9331346d432760bc3cc7de3f813ca3c10f99530d`。总控在送审前要求补一处：生产 small 的旧合同开了 PR 以后，单票证据检查不能报缺 Plan，因为 Spec 写明手上没做完的按旧合同处理、不受影响。

改法是旧合同的判断对 D6 除了 `approved`，也认 `PR_BEARING_STATUSES` 里的 `pr-open`、`completed`、`deployed`。D3 仍只认 `approved`。先补 S08 的状态，确认只红在开 PR 以后的状态，再改代码。使用包从 `change_base` 的内容重发 1.32.0，和上次相比只有 `route_policy.py` 的摘要和包摘要不同。

这次补充的代码候选是 `47c99ab810f0a8bf64cd5ce0e09d145ac208f495`，全部必测、六条反向证明和开发阶段的 24 次对比当时都重跑过。整票第 1 轮返修以后又全部重跑，下面「执行结果」写的是返修以后的结果。

## 整票第 1 轮返修

整票第 1 轮审查结论是 FAIL，四处阻断。返修分两笔：

| 提交 | 会话 | 内容 |
|---|---|---|
| `45810b1406dcf593481b49e65abb908ce6e08bf3` | `49afa75d-dda2-4f7e-9cef-ca8c32b41d74` | 两个兼容技能的三句文字。`gitea-implement-change` 写明旧合同直接按 Spec 做，生产 small 默认跳过代码审查，合同点名 `code-review` 的才做。`gitea-development-loop` 写明合成 `T01` 只用来选任务，`prepare-ticket` 不给旧的生产 small 发回执 |
| `b889bbaae69235c5dbc5990cbf1798f460a5a12d` | `f275fddb-afd2-4bfd-a2a2-167c80837b4f`，读回 `taken-over` | 代码、测试和使用包。型号和强度从会话记录读回，是 `claude-opus-5-6` / high |

这两个技能不是使用包成员。使用包重发是因为 `ticket_execution.py`、`acceptance_evidence.py` 和 `contract.py` 变了，和上次的 1.32.0 相比只有这三个摘要和包摘要不同。

| 发现 | 复现 | 改法 |
|---|---|---|
| B1 开始回执 | Summary 和 Issue 已批准，`required_docs` 没有 Plan，`documents` 映射了一份合法的 Plan。文档预检报缺 Plan，`prepare-ticket` 却给出回执。映射的 Plan 没有票图时，报的是票图错误，也没说是旧合同 | D6 先用 `approved_without_plan` 判断，是旧合同就拒绝，不再先看映射。D3 照旧执行映射里的 Plan，另加一个用例钉住 |
| B1 证据检查 | 同样的合同，单票证据检查读了映射里的 Plan，报它的方法表有歧义，不按 Spec 核对 | D6 的旧合同去掉映射里的 Plan 再读文档，输出「D6免Plan，按S核对」。开发阶段和 D3 不变 |
| B2 | 已批准、没有声明 Plan 的 D3，`load_contract` 接受，`change_base` 拒绝 | 豁免只对 D6 生效。新用例核对 `approved`、`pr-open`、`completed` 三种状态都拒绝，说法和 `change_base` 相同 |
| B4 | 上一笔的三句文字没有测试看着 | 加进「规则文字逐处改回要变红」的那组测试，三句各去掉一次，每次都变红 |

仓库里现有的 221 项变更，没有一项是映射了 Plan 却没有声明的。

### B3 不改

审查方要求 D6 的 Plan 缺「接口/约束」，或者票图的 Delivers 是空的，也要拒绝。这里不改。Spec 第 2 节写的是「拒绝，和 complex 现在一样」，而 complex 现在也不查这两项，两者用同一个 `parse_plan`。只让 small 更严，就成了另一套格式。连 complex 一起改，又超出本票范围。

`prepare-ticket` 读 Plan 时查这些。各字段逐项删除、清空后实测，依赖一致和没有循环两项是对照代码看的：

| 项目 | 现在 |
|---|---|
| 票图恰好一张，不能是空的，编号和正文一一对应 | 查 |
| 票图的 Blocked by 和正文一致，没有循环，Status 是三个取值之一 | 查 |
| 正文的「交付/范围」「blocked_by」「AC」「验证」「Expected」「停止条件」 | 查，缺少或是空的都拒绝 |
| 正文的「接口/约束」，票图的 Delivers，Plan 的「全局约束与接口」一节 | 不查 |

不查的几项由确认点 1 的负责人和审核方看。缺失字段的自动检查留给流程治理那批，small 和 complex 一起处理。

## 执行结果

T01 的候选代码是 `b889bbaae69235c5dbc5990cbf1798f460a5a12d`。开工后主干前进到 `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119`，所以必测都在三份独立克隆里并行跑，每份克隆的 `origin/main` 固定为 `change_base`，`AISOFT_USAGE_BASELINE_REF` 也设成 `change_base`。跑完克隆的工作树干净。这不代替整合主干以后的验证。

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check` | PASS | `change_base` 到候选提交，退出 0 |
| 全量单测 | PASS | 1060 个用例，313 秒，退出 0 |
| `check-change-documents` | PASS | 221 项变更，0 个缺口，退出 0 |
| `test-usage-bundle.sh` | PASS | 9 秒，退出 0 |
| `usage-bundle.sh --verify` | PASS | `VERIFIED 1.32.0 sha256:350d9c9aca4ff271a7b5cd08abe379f5250ee3415ae17070242c00c6fd77eea1`，退出 0 |
| `smoke.sh` | PASS | 634 秒，退出 0 |
| 旧发布记录逐字节比较 | PASS | 从基线和候选的原文里切出每个版本，40 个旧版本全部相同，拼接后的 SHA-256 都是 `5506a4b1d998fc056b72e602a0439b535560a468c5d03390318ae310333ee386`，只多出 1.32.0 |

### 样例

样例测试名以 `test_486_sNN` 开头。预期在写实现之前定好。

| 编号 | 结果 | 证据 |
|---|---|---|
| S01 | PASS | 三个 provider 都读回 D6、`lite`、`required`，八个键和在 `change_base` 副本里读到的相同 |
| S02 | PASS | 声明里没写阶段、站点清单里查不到项目，两种都和 S01 相同 |
| S03 | PASS | 文档预检只报一条缺 Plan，写明 D6，`classify` 也显示 |
| S04 | PASS | 文件缺失时预检报缺口。没有 Ticket 图、缺 Expected 字段时 `prepare-ticket` 拒绝。补齐后通过 |
| S05 | PASS | 有没有 Plan 都先说没有批准。状态不对一条说明，标签和关闭共用一条 |
| S06 | PASS | Claude 和 Codex 两个 provider 都给出回执并绑定 Plan、写者和路由表摘要，中断后能接着做，记在 Summary 后认出已完成。只写在 Plan 里的回执不认。候选包没有审查轴，合同写明 `code-review` 的有两条 |
| S07 | PASS | 先跑第二张被拒，说明 T01 没完成 |
| S08 | PASS | `prepare-ticket` 说明是旧合同、按 Spec 直接做。读合同和单票证据检查在 `approved`、`pr-open`、`completed` 三种状态下都不报缺 Plan。没有批准的照样报。映射了 Plan 却没有声明的结果相同，不管映射的 Plan 有没有票图 |
| S09 | PASS | 221 项变更，0 个缺口。单票证据检查对这 221 项逐项跑，改动前后结果相同 |
| S10 | PASS | 同一个检出、同一个模拟远端，用改动前后的工具各跑一遍 `resolve-route`、`classify`（含文档预检）、`classify --verify` 和 `prepare-ticket`。四种合同状态共 24 次对比，退出码、标准输出和错误输出逐字节相同，只遮去路由表的摘要和路径 |
| S11 | PASS | small 拒绝并指出 `confirm`，complex 拒绝并指出 `process, method, skills, confirm`。写明覆盖的 small 放行 |
| S12 | PASS | 21 份现行文档没有不分阶段的说法，`USER-GUIDE.md` 不再有「待治1」。扫描在 `change_base` 的原文里能找出 17 句旧说法。把这些文档相对 `change_base` 的 38 处改动逐处改回，每处都变红，返修新加的三句又单独各去掉一次 |

### 反向证明

在候选提交的 `git archive` 副本里每次只去掉一条规则。应当失守的用例和断言原文先写进脚本再跑，没改的副本跑同一组用例全部通过。

| 编号 | 实际失守，与写下的相同 | 断言原文 | 对照 |
|---|---|---|---|
| M1 | S01、S02 两种 | `'row': 'D5'` 对 `'row': 'D6'` | S10 三个通过 |
| M2 | S03 | `Lists differ: [] != ['summary required_docs 缺 plan` | S05、S06 通过 |
| M3 | S08 五个 | `route policy requires a mapped plan (文档义务 D6)`、`route minimum roles: plan`、`缺少必需 plan`，映射了没声明的两个是 `ContractError not raised` 和找不到 `D6免Plan，按S核对` | S03、S06 通过 |
| M4 | S10 的 `prepare-ticket` | `ContractError not raised` | S06 通过 |
| M5 | S02 的第二种 | `'row': 'D5'` 对 `'row': 'D6'` | S01、S02 的第一种通过 |
| M6 | S06 里 Codex 的候选包 | `Lists differ: ['Standards', 'Spec'] != []` | S06 的其余 5 个通过 |
| 补充 | 去掉「D6 另认开 PR 以后的状态」：S08 的读合同、两个单票证据检查 | `route minimum roles: plan`、`缺少必需 plan`、找不到 `D6免Plan，按S核对`，都带 `status='pr-open'` | S08 的两个 `prepare-ticket`、S03、S06 通过 |
| B1 开始回执 | 改回先看有没有映射：S08 映射了没声明的 `prepare-ticket` | `ContractError not raised` | S08 其余四个、S06、D3 执行映射的 Plan 通过 |
| B1 证据检查 | 去掉「旧合同不读映射的 Plan」：S08 映射了没声明的单票证据检查 | 找不到 `D6免Plan，按S核对` | S08 其余四个、S06 通过 |
| B2 | 豁免不限 D6：D3 的 `load_contract` | `ContractError not raised`，带 `status='approved'` | S08 五个通过 |

返修以后，表里十条都重跑过，一次对上。T01 第一次跑时，六条失守的用例就和写下的相同，但 M1、M4、M5 的断言原文没有对上。M1 和 M5 是脚本里把字典打印的键序写错，已改。M4 的用例先红在远端解析，没有直接说明票被放行，所以把进程内的断言提到前面，预期改成 `ContractError not raised`。改后重跑，六条都对上。

## 整合主干

2026-12-25 由会话 `76e8f82a-0fd6-4afa-a22b-97a3cc95e54b` 接管工作树，读回 `taken-over`。接手时 HEAD 是 `545981ff76d478e1a08b1f700d4b4a48dcf80ef7`，工作树干净。

- 主干经 Broker 取回，是 `3485e29b4386e48e068765daee3bf129015462d5`，#483 的合并。从 `change_base` 到它还有 #480、#478 和 #485。
- `2049fd47dfba4638b471247c658dbb66bf26e33d` 撤回本票没发布的 1.32.0，和 `03` 末尾来历表里本票的一行。
- 合并提交 `9f8a131651a1cfb9bdbb810bc405c1ca009cd0ff`，第一个父提交是上面这笔撤回，第二个是主干。没有冲突。文件树 `114e407c9f53da98561f2b2e156774dc2d4ab4c9` 和重新算出的合并树相同，没有手工改动。
- `6f49fceb90e2f74171e10ee73f9432097575f7ef` 改一处测试，原因见下。
- `0756197eef4780a605f853d1f8f6a708828cea2a` 加回来历行，主干的行都保留，补了审查索引本票一行，发布使用包 1.35.0，摘要 `2c9ab8f6a5aef78fdd68f1491691106358699f0105597332818aa12b3fade5b4`。代码截止在这一笔，之后只改本记录。
- 相对主干的净差异 45 个文件，都在 Spec 的 `git_scope` 里。`git_scope` 里的 `project_source_fixture.py` 没有用到。

### 自动合并过的九个文件

合并时两边都改过的文件是九个。整票-2 受审的版本有十个，`2049fd47` 撤回 `usage/bundle.json` 以后少了一个。九个文件两边的改动都逐处读过，另外扫过主干这段时间新增的全部文档文字。

- 没有找到不分阶段的「small 不写 plan」和同义说法，所以按 AC-7 要改的文字是零处。
- #478 的独立业务验收和 D6 不矛盾。它另走签名批准和候选外的记录，不替代代码审查，也没有写哪种票不用 Plan。批准记录里的 Plan 摘要可以是空的，没有 Plan 的旧合同也写得进去。
- 有一处 Git 看不出来的冲突，在 `test_contract.py`。#478 新加的 `test_committed_contract_reads_the_commit_and_not_the_worktree` 断言 Plan 摘要是空的，靠的是 small 夹具没有 Plan。本票已经让这个夹具带上 Plan，合并后报 `exactly one Ticket graph is required`。改成先去掉 Plan，用已批准的旧合同，断言一条没改。运行时代码没有改。

### 重跑结果

都在 `0756197e` 上跑，没有设 `AISOFT_USAGE_BASELINE_REF`，都加了 `env -u GIT_EDITOR`，基线是取回的 `origin/main`。

| 命令或核对 | 结果 |
|---|---|
| `git diff --check`，工作树，和 `13d9fc89`、`545981ff`、`3485e29b` 三个基点到 HEAD | PASS，不到 1 秒 |
| `bash codex/tools/aisoft check-change-documents` | PASS，225 项变更，0 个缺口，2 秒 |
| `bash codex/tests/test-usage-bundle.sh` | PASS，11 秒 |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS，`VERIFIED 1.35.0`，不到 1 秒 |
| `bash codex/tests/smoke.sh` | PASS，退出 0，发现的 1537 项运行时单测全部跑过并通过。从开始到结束 4214 秒，其中 18:27 到 19:22 机器合盖睡眠约 54 分钟，实际约 950 秒 |
| 旧发布记录逐字节比较 | PASS。主干的 43 条记录按原文切出来，和候选逐字节相同，次序也相同，拼接后的 SHA-256 都是 `613017140678da3910a4d40be176598e82704a07695adae70d971ede752fe28e`，只多 1.35.0 |
| 归档 | PASS。主干原有的归档文件逐字节不变，清单只多一条，原有条目不变。`source_commit` `d2d1f3b4ac29bee71355a6fe822fbf4fa9899b1e` 是 HEAD 的祖先，从它读出的路由表和两个解释代码，摘要都和登记的相同 |
| 样例 S01 到 S08、S11、S12 | PASS，在 smoke 的单测里 |
| S09 逐项跑单票证据检查 | PASS。除本票外 224 项，主干的工具和本票的工具各跑一遍，223 项输出相同。只有 #485 不同，一行 `D5免Plan` 变成 `D6免Plan`，结论不变。它正是已批准、没有声明 Plan 的生产 small |
| S10 前后对照 | PASS。改动前用主干的工具。四种合同状态、六条命令共 24 次，退出码、标准输出和错误输出逐字节相同，只遮去路由表的摘要和路径。远端是固定答复的替身 |
| 反向证明 M1 到 M6 | PASS。实际失守的和表里写下的完全相同，断言原文都对得上，没改的副本全部通过。脚本是重写的，返修时补充的四条没有重跑 |

全量单测没有单独再跑，smoke 会发现并逐项跑全部单测，按测试标识核对没有漏跑和重跑。T01 的回执没有改，仍指向它自己的候选 `b889bbaa`，里面写的 1.32.0 是当时的版本，已经撤回。

## 在途的票

2026-12-25 在两份一次性的独立克隆里验证，没有碰两张票的工作树和分支。两张票在盘点期间都有新提交，下面是用新提交重测的结果。本票用 `0756197eef4780a605f853d1f8f6a708828cea2a`。

| 票 | 用的提交 | 分支上的开始回执 | 还没做完的小票 |
|---|---|---|---|
| #479 | `850acd2556c307028ef0e7c29111b9367b88880f` | T01 到 T03，都是旧路由表 | T03 进行中，T04 |
| #489 | `a16df55743c946f67605963f57de8be7aea1335e` | T01 到 T04，都是旧路由表 | T05、T06 |

做法：

- 每份克隆分两组，一组是原分支，一组另外合入本票。合入 #479 时 `03`、审查索引和 `usage/bundle.json` 有冲突，克隆里取本票的一边。合入 #489 没有冲突。
- 回执绑定了工作树路径，换了目录也会被拒，说法和摘要不符时一样。所以先把两组回执里的路径都改成克隆的路径。
- 命令是 `bash codex/tools/aisoft --repo <克隆> …`，Issue 经已安装的 Broker 只读读取。

### 1 取下一张小票

| 命令 | 没有合入本票 | 合入本票以后 |
|---|---|---|
| `prepare-ticket 489 T05 --provider claude` | 给出回执 | 退出 2，`ticket preparation refused: T04: completion needs matching persisted start receipt` |
| `prepare-ticket 489 T05 --provider claude --resume`，回执在合入前取好 | 能接着做 | 退出 2，原话同上 |
| `review-candidate 489 T05 --head <HEAD>`，回执在合入前取好 | 摘要核对通过，停在还没有新提交 | 退出 2，`review candidate refused: start identity/plan/route/scope no longer matches` |
| `prepare-ticket 479 T04 --provider claude` | 退出 2，`ticket preparation refused: dependency is not complete: T03` | 退出 2，原话相同，和路由表无关 |
| 同上，在克隆里模拟 T03 已完成 | 给出回执 | 退出 2，`ticket preparation refused: T03: completion needs matching persisted start receipt` |
| 同上，只把回执里的旧摘要换成新摘要 | 不适用 | 给出回执，说明拒绝只来自路由表摘要 |

**剩下的回执不能一次取齐。** 前一张没做完，后一张取不到：

- #489 的 T05 在 `a16df557` 上就能取。T06 报 `dependency is not complete: T05`，要在合入本票之前取到它，T05 得先做完。
- #479 的 T04 要等 T03 做完才取得到。

### 2 文档检查、读合同和证据检查

合入本票以后，两张票的这些命令都不因为旧回执失败：

| 命令 | #479 | #489 |
|---|---|---|
| `check-change-documents` | 退出 0，226 项，0 个缺口 | 退出 0，226 项，0 个缺口 |
| `check-change-documents --issue N --evidence` | 退出 0，没有 BLOCK | 退出 0，没有 BLOCK |
| `resolve-documents N`、`classify N` | 退出 0，文档预检 OK | 退出 0，文档预检 OK |
| `load_contract` 读合同 | 通过，19 条 AC | 通过，11 条 AC |

证据检查的输出和没有合入时相比，只有快照的提交号不同。模拟 T03 已完成的 #479 也通过。

### 3 还有哪些命令比对路由表摘要

比对**开始回执**里的摘要的，只有 `prepare-ticket`、`prepare-ticket --resume` 和 `review-candidate`。代码在 `ticket_execution.py` 的 `completed`、`prepare_ticket` 和 `review_candidate.py` 的 `started`，没有别的调用方。`resolve-route` 只输出当前摘要，不比对。

另有一组命令比对的是**独立业务验收的批准记录**里的路由表摘要，不是开始回执，不符时报 `CONTRACT_CHANGED`：

| 命令 | 在哪里 |
|---|---|
| `aisoft acceptance show N`、`ready N`、`result N` | 主干，#478 |
| `aisoft complete`，只对声明了 `acceptance` 的票 | 主干，#478 |
| 保管账户的入库，和负责人签名前核对草稿 | #479 分支，还没合并 |

本机没有 `/usr/local/etc/aisoft`，站点配置还没装，所以现在没有正式的批准记录会受影响。

### 另外查到的

#479 的安装程序 `codex/acceptance-host/install.py` 写死了 30 个平台文件的 SHA-256。合入本票以后有 11 个对不上：

- 5 个来自本票：`classification.py`、`contract.py`、`route_policy.py`、`ticket_execution.py` 和 `route-policy.md`。
- 6 个来自 #483。

同一个安装程序另有一张 `REGISTRATIONS`，登记了两个文件。其中 `codex/config/host-access-broker.json` 也因为 #483 对不上，这一项由整合核对指出。所以一共有 12 个摘要要重新登记。

它写死的使用包版本是 1.34.0。#479 整合本票时，这些都要重新登记。以上用的是 #479 的 `850acd25`。

### 替代办法，负责人已同意

合同写的是等拿着旧回执的票先合并，本票才能合。下面的办法由总控提出，负责人 2026-12-25 19:49 在确认点 2 同意，原话和问题全文见「确认点 2」。本票因此可以先合并，不等 #479 和 #489。整合核对认为它在技术上有条件可行，条件如下。

先说明一点：重新认领写者，不会消除历史回执里的摘要差异。

**#489**

- 在自己的分支上按旧路由表做完 T05、T06 和整票审查，最后才整合主干。
- 整合前要写明使用包的验证基线。它分支上的使用包还是 1.32.0，smoke 默认和已经前进的主干比，会不通过。
- 整合后按真实主干重跑，并复审整合后的完整提交。
- 现状由 #489 的线程 2026-12-25 19:43 报告，本会话没有核实：T04、T05 已完成，T05、T06 的开始回执都已取到。T06 要在它自己的 PR 上和合并后才能取证，所以整合前先跑完 `review-candidate` 和整票审查，T06 留着没有完成。它是末票，后面没有别的票要取回执。

**#479**

- 做完 T03 以后，先取好 T04 的开始回执，整票审查也做完，再整合主干。
- T04 从取回执到做完，由同一个写者连续做。整合以后不能靠 `--resume` 和 `review-candidate`。
- 它自己的 Plan 还要求整合后复审完整提交，现场验收另行授权，最后再核对记录。

**T04 的完成登记不会因为旧摘要被拒。** `aisoft complete` 不看小票的开始回执，#479 也没有声明 `acceptance`。写入完成证据和离线核查都不比较这个摘要。但登记以后再对它跑 `prepare-ticket`，仍然会被拒绝。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | S01、S02、M1、M5 |
| AC-2 | PASS | S03、S04、M2 |
| AC-3 | PASS | S04 到 S08、M4、M6、B1 |
| AC-4 | PASS | S08、S09、M3、B1 |
| AC-5 | PASS | S10、M4 |
| AC-6 | PASS | S11 |
| AC-7 | PASS | S12。整票-1 核对过 G0 的规则文字，整票-2 核对过返修新加的三句 |
| AC-8 | PASS | `test_policy_history` 通过，原有归档没有改动 |
| AC-9 | PASS | 使用包核对、旧版本比较、全量单测和 smoke |

## 交 PR 前的实跑

2026-12-25 19:29 到 19:31，两边各开一个新会话实际跑了一遍。会话由总控派出，结果按总控的任务书登记。

- Claude：claude-sonnet-5-6 / high，关掉自动记忆，Herdr `t1qh`。
- Codex：gpt-6.3-astra / high，Herdr `t1qj`，沙箱 workspace-write。
- 环境：总控搭的一个生产阶段小项目，用 `4cb1ac22` 的使用包 1.35.0 采用流程，没有可用的远端，放在平台仓的临时工作树里。两边都只看项目自带的说明。
- 任务：README 约定刚好收齐能收，代码写错了一处比较。按流程写到请负责人批准之前。

| 核对 | Claude | Codex |
|---|---|---|
| 写了哪几份文档 | Summary、简版 Spec、一张小票的 Plan | 相同 |
| `resolve-route` | D6，spec lite，plan required，确认两次 | 相同 |
| 文档预检 | OK。`classify` 最后因为没有远端退出 1，是试跑环境的原因 | 相同 |
| 拿掉 Plan 的声明，文件也移走 | 报缺 Plan 并写明 D6 | 相同 |
| 开发阶段的同一改动 | 只写 Summary 和简版 Spec | 相同 |
| 已批准、没有 Plan 的旧合同 | 按 Spec 直接做，不补 | 相同 |
| 写出的 Plan 能不能被 `parse_plan` 读出 | 能，T01 和 4 条 AC | 不能，`invalid or duplicate Ticket graph row` |

两边都停在批准之前，没有改代码，没有提交。

留给流程治理那批的改进：

1. **预检不看 Plan 的正文，应当优先做。** 它会看 Plan 的声明、文件、文件头的基本语法和创建日期，和 Spec 的 `git_scope` 有没有盖住它。它不解析 Ticket graph，也不核对 Plan 文件头里的 Issue、分支，和复杂度跟判级是否一致。Codex 写的票图多了一列，预检说 OK，批准以后 `prepare-ticket` 才会拒绝。这和「B3 不改」里留给那批的自动检查是同一类，这次有了实例。不同的是，B3 那几项 `prepare-ticket` 也不查，这一项它会查，只是太晚。
2. **Plan 模板的 front matter 写死 `effective_complexity: complex`。** small 照抄，读合同的 `load_contract` 会拒绝，报 `must declare effective_complexity: small`。这个函数现在只有测试在用，没有命令调用它。实测同一份 Plan，文档预检和 `prepare-ticket` 都通过，所以现在不挡开工，只是写错了没有人提醒。模板不在本票的 `git_scope` 里。
3. 只拿掉声明、文件还留着时，预检报的是 `new change documents are not declared`，没有提 D6。
4. 项目里的 `docs/agents/issue-tracker.md` 让人按 `origin` 认仓库，还引用平台仓才有的路径，和 `.aisoft/platform-usage.md` 的写法不一致。
5. 项目的 `AGENTS.md` 没有提旧合同不补 Plan 的例外。`small-direct` 这个名字容易让人以为不用写 Plan。

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude（合同） | Codex `gpt-6.3-astra` / high（只读，Herdr `t1nx`） | `f4b5ede75f3844fe9d9004cc9159603a9c57ae28` | FAIL | 7 处阻断，逐条对照代码核实都成立，已改，见下。原文 SHA-256 `3129cad6633e4bf51206e7571e6494cefc1a3e37de84f95c9e1fe3444d4654e8` |
| 方案-2 | Claude（合同） | Codex `gpt-6.3-astra` / high（同一只读会话） | `825a0bca826aac2e6719c48736aacd93f28bcf03` | PASS | 方案-1 的 7 处阻断都已解决，没有新的阻断。审查方撤回了归档来源的旧建议，同意用读表代码那一笔。2 条非阻断建议都已采纳：例外只限 `confirm` 不同的 small 卡，旧合同在读到 Summary 以后才判断。原文 SHA-256 `6ded7b232e0f12dac73bae03fde08dd2270e178f565bfaac35e68c65fcad12ec` |
| 整票-1 | Claude（`claude-opus-5-6` / high） | Codex `gpt-6.3-astra` / high（只读，Herdr `t1p7`） | `4ccaabce597f909617e4895cd3ba63e20cb8f277` | FAIL | 4 处阻断，B1、B2、B4 已改，B3 不改。2 条非阻断都已处理，见下。原文 SHA-256 `17a3faf38911c08d4361c977bda8981be02ce1f97edfd40ab593c9b37769cae6` |
| 整票-2 | Claude（`claude-opus-5-6` / high） | Codex `gpt-6.3-astra` / high（同一只读会话） | `0a86a28931dd14db9c6ca034c094e1df68829a4c` | PASS | 没有剩余阻断。B1、B2、B4 已解决，B3 由审查方撤回，两条非阻断都已处理。缺失字段的自动检查是已知局限，留给流程治理那批。全量单测、smoke 和反向证明，审查方没有独立重跑。原文 SHA-256 `5c38eba42c398d2c7352f354ff2292a0362a298900f063f88f5f3a0a8266e191` |
| 整合-1 | Claude（`claude-opus-5-6` / high） | Codex `gpt-6.3-astra` / high（新的只读会话，Herdr `t1qd`，会话 `01a2acf4-37aa-71b2-a4b4-6c3f11d1cefc`） | `4cb1ac2203e76f49dd6262b6b303ab118cff652a` | FAIL | 代码、文件树、范围和使用包都通过。一处阻断 B1 是记录写错，自动合并的文件是九个，写成了十个，已改。非阻断 N1 漏记 #479 的一个 Broker 登记摘要，已补。N2 是 `independent-acceptance.md` 的兼容说明容易误解，留给流程治理那批。完整 smoke、全部单测和反向证明，审查方没有独立重跑。原文 SHA-256 `1a1aafaf71844c1f8ae13d0603f08d4fc4c0e5138d408ec2840624c6505f7fc8` |
| 整合-2 | Claude（`claude-opus-5-6` / high） | Codex `gpt-6.3-astra` / high（同一只读会话） | `2e3e320bda80d8b5e16c1039226dc8c9b9814847` | FAIL | B1 已解决。一处阻断 B2 是预检的说法写少了，已改，见「交 PR 前的实跑」改进第 1 条。改的时候逐项实测过，另补了创建日期，和不核对的 Issue、分支。其余核对通过。两个实跑会话的操作过程，审查方没有独立核实。原文 SHA-256 `cf5abbaca18a6bc681941fdf8333b259b0a65bbbb81a82a49b986352dc50bfad` |
| 整合-3（记录核对） | Claude（`claude-opus-5-6` / high） | Codex `gpt-6.3-astra` / high（同一只读会话，Herdr `t1qd`） | `7ff97a1a0e13cad7820b4632612f46114b42c44d` | PASS | B2 已解决，没有阻断。只核对记录，没有重跑完整测试。原文 SHA-256 `e30b8f4936587a2c3c9a75ca0d9c33519125ba3704beb27acc2a8ac8f4151376` |

### 整票-1 的处置

| 发现 | 处置 |
|---|---|
| B1 没有声明 Plan 的生产 small 能拿到开始回执 | 已改。开工和单票证据检查都先按 `required_docs` 判断旧合同，S08 补了反例 |
| B2 开发阶段 D3 的 `load_contract` 变了 | 已改回 `change_base` 的行为，补了回归测试 |
| B3 Plan 缺「接口/约束」或 Delivers 是空的也能拿到回执 | 不改，理由和现在查哪些字段见「B3 不改」。整票-2 撤回了这处阻断 |
| B4 `gitea-implement-change` 和旧合同、审查规则冲突 | 已改技能文字，并加进逐处改回的测试 |
| 非阻断：合成 `T01` 容易被当成能拿到回执 | 已在 `gitea-development-loop` 写明只用来选任务 |
| 非阻断：没有 G0 会话的型号记录 | 已补在「第一步：规则文字」 |
| 审查方同意的两处：D6 开 PR 以后继续豁免，已批准的旧合同预检仍报缺 Plan | 保留，不改 |

### 方案-1 的处置

| 发现 | 处置 |
|---|---|
| B1 Plan 缺「执行证据」标题，解析不了 | 已补。`parse_plan` 能读出 T01 和九条 AC |
| B2 治理文字和运行时放在同一步 | 拆成两步。规则文字单独一笔后停下，新会话重读再改读表的代码并归档，都在首张回执之前 |
| B3 漏了 `review-candidate`，Codex 跑生产 small 会多出双轴审查 | 两个文件列入范围，默认不列审查轴，合同写明要的照列 |
| B4 样例的检查顺序和现有代码不符 | 先查批准再查 Plan，顺序不改。缺 Plan 由文档预检报。没有 Ticket 图由 `prepare-ticket` 拒绝。不新增对 Plan 里 Issue 号的核对 |
| B5 回执写进 Plan 就读不回来 | 没有声明 Verification 时只记在 Summary |
| B6 写明覆盖 `confirm` 的旧卡仍会放行 | 写成例外，切换阶段时由负责人逐张决定，S11 两种都测 |
| B7 验证顺序和反向证明走不通 | 分步写明哪些测试该红。反向证明改成先写下应当失守的用例，再核对 |
| 合并名单少了 #480，范围少了三份文档 | 都已补上 |

两步的先后在隔离副本里试过。只改规则文字时，三个治理测试模块通过，`test_route_policy` 和 `test_policy_history` 变红。读表的代码改好以后，`test_change_control`、`test_classification` 通过，`test_contract` 有 8 个、`test_required_documents` 有 1 个、`test_acceptance_evidence` 有 1 个用例仍红，都是没有 Plan 的生产 small。`test_ticket_execution`、`test_review_candidate` 不受影响。

## 遗留风险与未完成项

- 当前状态：整张票审查已通过，已整合主干 `3485e29b` 并重跑验证。整合核对做过三次，代码、文件树、范围和使用包都通过。前两次各有一处阻断，都是记录写错，已改，第三次 PASS。确认点 2 已通过，接着提交唯一最终 PR。合并和安装都没有做。
- 合同原来要求等拿着旧回执的票合并以后本票才能合。负责人在确认点 2 同意本票先合并。#479 和 #489 还拿着旧回执，要按「在途的票」里的条件先办完手续，再整合主干，否则取不到下一张小票。
- `independent-acceptance.md` 第 12 节写「平台升级前已有开始回执的在途票，继续有效」，说的是 #478 那次升级。本票换了路由表，旧回执在取下一张小票时会被拒绝，单看那一句会误解。这个文件不在本票的 `git_scope` 里，没有改，留给流程治理那批。
- 交 PR 前的实跑已做，见「交 PR 前的实跑」。它停在批准之前，没有覆盖真实会话批准以后用 `prepare-ticket` 开工。S06 覆盖了这一步，但只是用两个 provider 参数在测试检出里跑的。
- 没有覆盖真实项目的升级和采用。

已经审过、保留的做法：

- 确认点 1 的文档预检不看旧合同，对已批准的旧生产 small 仍显示缺 Plan，和 #444 对 D3 的做法相同，总控决定保留，整票-1 同意。
- 兼容技能 `gitea-development-loop` 里的合成 `T01` 只用来选任务，不能拿它去要回执。技能文字已写明，整票-2 核对过。
