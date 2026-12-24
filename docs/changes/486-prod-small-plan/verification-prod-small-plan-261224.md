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
      "head": "47c99ab810f0a8bf64cd5ce0e09d145ac208f495",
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
          "evidence": "1056 个用例通过，退出 0，前面加 env -u GIT_EDITOR"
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
          "evidence": "末行 smoke checks passed，退出 0"
        }
      ]
    }
  }
}
```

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

下面的结果都是在新的代码候选上重跑的，包括全部必测、六条反向证明和开发阶段的 24 次对比。S12 的逐处改回没有重跑，规则文字和它的测试都没有变。

## 执行结果

T01 的候选代码是 `47c99ab810f0a8bf64cd5ce0e09d145ac208f495`。开工后主干前进到 `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119`，所以必测都在独立克隆里跑，克隆的 `origin/main` 固定为 `change_base`，`AISOFT_USAGE_BASELINE_REF` 也设成 `change_base`。跑完克隆的工作树干净。这不代替整合主干以后的验证。

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check` | PASS | `change_base` 到候选提交，退出 0 |
| 全量单测 | PASS | 1056 个用例，303 秒，退出 0 |
| `check-change-documents` | PASS | 221 项变更，0 个缺口，退出 0 |
| `test-usage-bundle.sh` | PASS | 9 秒，退出 0 |
| `usage-bundle.sh --verify` | PASS | `VERIFIED 1.32.0 sha256:08c14b160cbc401f41677d7b9137b0c3d15752873930db167e7a99be52f2e6d5`，退出 0 |
| `smoke.sh` | PASS | 650 秒，退出 0 |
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
| S08 | PASS | `prepare-ticket` 说明是旧合同、按 Spec 直接做。读合同和单票证据检查在 `approved`、`pr-open`、`completed` 三种状态下都不报缺 Plan。没有批准的照样报 |
| S09 | PASS | 221 项变更，0 个缺口。单票证据检查对这 221 项逐项跑，改动前后结果相同 |
| S10 | PASS | 同一个检出、同一个模拟远端，用改动前后的工具各跑一遍 `resolve-route`、`classify`（含文档预检）、`classify --verify` 和 `prepare-ticket`。四种合同状态共 24 次对比，退出码、标准输出和错误输出逐字节相同，只遮去路由表的摘要和路径 |
| S11 | PASS | small 拒绝并指出 `confirm`，complex 拒绝并指出 `process, method, skills, confirm`。写明覆盖的 small 放行 |
| S12 | PASS | 21 份现行文档没有不分阶段的说法，`USER-GUIDE.md` 不再有「待治1」。扫描在 `change_base` 的原文里能找出 17 句旧说法。把 G0 对这些文档的 37 处改动逐处改回，每处都变红 |

### 反向证明

在候选提交的 `git archive` 副本里每次只去掉一条规则。应当失守的用例和断言原文先写进脚本再跑，没改的副本跑同一组用例全部通过。

| 编号 | 实际失守，与写下的相同 | 断言原文 | 对照 |
|---|---|---|---|
| M1 | S01、S02 两种 | `'row': 'D5'` 对 `'row': 'D6'` | S10 三个通过 |
| M2 | S03 | `Lists differ: [] != ['summary required_docs 缺 plan` | S05、S06 通过 |
| M3 | S08 三个 | `route policy requires a mapped plan (文档义务 D6)`、`route minimum roles: plan`、`缺少必需 plan` | S03、S06 通过 |
| M4 | S10 的 `prepare-ticket` | `ContractError not raised` | S06 通过 |
| M5 | S02 的第二种 | `'row': 'D5'` 对 `'row': 'D6'` | S01、S02 的第一种通过 |
| M6 | S06 里 Codex 的候选包 | `Lists differ: ['Standards', 'Spec'] != []` | S06 的其余 5 个通过 |
| 补充 | 去掉「D6 另认开 PR 以后的状态」：S08 的读合同、单票证据检查 | `route minimum roles: plan`、`缺少必需 plan`，都带 `status='pr-open'` | S08 的 `prepare-ticket`、S03、S06 通过 |

第一次跑时，六条失守的用例就和写下的相同，但 M1、M4、M5 的断言原文没有对上。M1 和 M5 是脚本里把字典打印的键序写错，已改。M4 的用例先红在远端解析，没有直接说明票被放行，所以把进程内的断言提到前面，预期改成 `ContractError not raised`。改后重跑，六条都对上。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | S01、S02、M1、M5 |
| AC-2 | PASS | S03、S04、M2 |
| AC-3 | PASS | S04 到 S07、M4、M6 |
| AC-4 | PASS | S08、S09、M3 |
| AC-5 | PASS | S10、M4 |
| AC-6 | PASS | S11 |
| AC-7 | PASS | S12。审查方逐条核对规则文字还没做 |
| AC-8 | PASS | `test_policy_history` 通过，原有归档没有改动 |
| AC-9 | PASS | 使用包核对、旧版本比较、全量单测和 smoke |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude（合同） | Codex `gpt-6.3-astra` / high（只读，Herdr `t1nx`） | `f4b5ede75f3844fe9d9004cc9159603a9c57ae28` | FAIL | 7 处阻断，逐条对照代码核实都成立，已改，见下。原文 SHA-256 `3129cad6633e4bf51206e7571e6494cefc1a3e37de84f95c9e1fe3444d4654e8` |
| 方案-2 | Claude（合同） | Codex `gpt-6.3-astra` / high（同一只读会话） | `825a0bca826aac2e6719c48736aacd93f28bcf03` | PASS | 方案-1 的 7 处阻断都已解决，没有新的阻断。审查方撤回了归档来源的旧建议，同意用读表代码那一笔。2 条非阻断建议都已采纳：例外只限 `confirm` 不同的 small 卡，旧合同在读到 Summary 以后才判断。原文 SHA-256 `6ded7b232e0f12dac73bae03fde08dd2270e178f565bfaac35e68c65fcad12ec` |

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

- 整张票的审查、审查索引本票一行、主干整合、合并和安装都没有做。
- 交 PR 前在 Claude 和 Codex 里各实际跑一遍，还没有做。S06 是用两个 provider 参数在测试检出里跑的，不是两个真实会话。
- 没有覆盖真实项目的升级和采用。

请审查方留意：

- 读合同也共用了这个判断，所以已批准、没有声明 Plan 的 D3 旧合同，`load_contract` 现在接受，以前拒绝。运行时没有命令调用这个函数，只有测试在用。总控决定保留，由整张票的审查判断。
- 确认点 1 的文档预检不看旧合同，对已批准的旧生产 small 仍显示缺 Plan，和 #444 对 D3 的做法相同，总控决定保留。
- 兼容技能 `gitea-development-loop` 里的合成 `T01` 说的是把没有票图的合同当成一件事来选，不是 `prepare-ticket` 的回执，总控决定不改。
