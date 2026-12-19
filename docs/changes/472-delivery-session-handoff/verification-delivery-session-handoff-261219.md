---
issue: 472
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/472
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
confidence: high
status: pending
depends_on: []
branch: change/472-delivery-session-handoff
created: 2026-12-19
updated: 2026-12-19
---

# #472 · 验证与独立审查

## 基线与范围

合同起点为 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731。合同准备与独立方案审查先行，批准后才允许 T01。固定版本、命令和实际结果按阶段追加，报告原文与处置分开。

## 整批基线

```aisoft-execution
{
  "change_base": "83cfd735d3810cbd8c2a0ba65ed8d802a5f37731",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 472,
          "branch": "change/472-delivery-session-handoff",
          "owner": "01a28c05-be53-7de0-b49d-4f47bb67b2a3",
          "worktree": "/private/tmp/issue-472-delivery-session-handoff",
          "provider": "codex",
          "plan_path": "docs/changes/472-delivery-session-handoff/plan-delivery-session-handoff-261219.md",
          "semantic_hash": "7093dc32f0ab2bd2796f8ffa41f5e90f1e84361c476abe6d5879ec2aa03b39f7"
        },
        "ticket": "T01",
        "ticket_base": "a965131f4464d61245b7231c1c3dba87f8069d53",
        "raw_plan_sha256": "48d6eb1b61fe8ad30d8af727da8ee2ffd93d224eacb9320f1a8e6610ed57b3bf",
        "scope": [
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/issue-session-flow/SKILL.md",
          "codex/runtime/tests/test_session_contract.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md",
          "docs/changes/472-delivery-session-handoff/summary-delivery-session-handoff-261219.md",
          "docs/changes/472-delivery-session-handoff/spec-delivery-session-handoff-261219.md",
          "docs/changes/472-delivery-session-handoff/plan-delivery-session-handoff-261219.md",
          "docs/changes/472-delivery-session-handoff/verification-delivery-session-handoff-261219.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/472/issue-472-24ec0b0d6dc9e92a-7093dc32f0ab2bd2.md",
        "scratch": ".superpowers/sdd/issue-472-24ec0b0d6dc9e92a-7093dc32f0ab2bd2",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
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
      }
    }
  }
}
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 开始与旧版检查 | 已启动 | 原回执见上。AC-3、AC-4 历史比对见下，候选复验和独立审查待做 |
| T02、全量 AC 与反证 | NOT RUN | 等待 T01 完成与合法交接 |
| S01 通信演练、S02 至 S07 反例与历史复核 | NOT RUN | 无演练消息、无运行结论 |
| 最终候选审核、PR CI、合并及安装读回、S08 真实回报 | NOT RUN | 分阶段核实，不提前登记 |

### T01 启动与基线

- 负责人在 SF-P0-DESIGN-261217 直接批准正式 Spec、Plan、四角色、Max 和限定通信。已核实原话与批准提交 `a965131f4464d61245b7231c1c3dba87f8069d53`，Spec、Plan 与方案-2 审核版一致。Gitea 读回 open、approved、type/platform、complexity/complex，`classify --verify 472` 返回 projected。正文和评论 25484 为批准前记录。未改标签。
- 首票前按 03 §1 从原调度接手，分支、HEAD、干净状态与原 owner 一致，读回 `taken-over` 和本会话 owner。实际执行为 Codex `gpt-6.3-astra` / `max`，本机 Matt `implement` v1.3.1 快照核验通过，使用本票工作树的共享适配与会话规则。`resolve-route 472 --provider codex` 命中 R3 / D4，无差异。
- `prepare-ticket 472 T01 --provider codex` 返回 `prepared`。上方仅保存 `.superpowers/aisoft/472/T01.json` 的原始对象，文件 SHA256 为 `4a0c88db3c81c7ffbc7ad518545b912c4c02abff5377b0730fd01a2a862a4c33`。无前置，只验 AC-3、AC-4。治理提交后立即停止，原写者新一轮重读并用原回执恢复。
- 起点执行 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate` 得到 `Ran 113 tests in 18.210s`、`OK`。仅为修改前基线。
- `git.fetch.main` 读回 origin/main 等于 change_base，`bash codex/tools/usage-bundle.sh --verify --baseline-ref 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731` 输出 `VERIFIED 1.27.1 sha256:267ed712b3d0767721b2690023e87cc367065a2f4db2097032a4c1d29c142a2e`。并行 #468 的 PR #469 仍开放，`59e5ccecf44d73385b1eac72551316ea8a228c39` 已用 1.28.0 且涉及同一收尾段。按 Plan 顺延拟用 1.29.0，不引入未合并内容。首次回执后如须换基线，暂停裁决。

### T01 · AC-3、AC-4 历史证据比对

输入固定为 change_base 中的 [#470 Verification](../470-platform-doc-center/verification-platform-doc-center-261218.md) 第 2876–3006 行和交叉审查表。用 `git show` 读原文，`git diff` 比对提交。以下是实施方独立判读，未重跑历史任务，也未对本票候选给出审核结论。

| 核对对象 | 历史原判 | 本次判读与处置 |
|---|---|---|
| AC-3，整批增量 | 代码-2，t1g0 增量 `0a432c0831822fea772c48a83a1492ee2b9116e9` → `77dac5e7f9f76e56f67b885dde9f686ca0482c3d`，原文「PASS：增量 0a432c08…77dac5e7 没有阻断项。」 | 可引用原判及限制。下行存在同版反证，不能据此放行。 |
| AC-3，同一 HEAD 换职责或范围 | T06 BASE `2531a79f03b4f43c72faf3ea708e271d954c6da4` 至上述 HEAD，机械检查 PASS，Standards t1fy 与 Spec t1fz 均 FAIL | 原始引文被改、完成回执早于必测，两项阻断分别保留。整批不能覆盖逐票失败，逐票也不能充当整批。 |
| AC-4，变更候选 | `77dac5e7f9f76e56f67b885dde9f686ca0482c3d` → `6ecf67d79159150dfd89329a8f9b1449aa1039a1`，两轴和代码-3 复审 PASS | 差异含 Plan，恢复引文并撤回完成回执。拒绝沿用代码-2，按新 HEAD 分别复审，保留最终回归和远端 CI 缺口。仅换分支、owner、合同或范围时也须重新核验，不能套用原 PASS。 |
| AC-3，同一职责复用 | 同分支 `change/470-platform-doc-center`、同一写者和合同下，重复核对上行代码-3 的同一增量和整批职责。t1g0 原文「PASS：增量 77dac5e7…6ecf67d7 没有阻断项。」 | 引用该报告、保留未核实项，不因技能同义增加轮次。仅复用这个固定范围，不能抵消两轴、必测或 CI。 |
| AC-4，纯记录边界 | 代码-3 HEAD → `231da191c4b7d1a1ad122bd7748f2771fd1acccc`，原文要求最终记录另核 | 差异仅含映射 Verification 和索引本票一行，适用原审查会话记录核对。文件名不足以证明记录真实。下一笔 `74b6b95adf547347963b77fa7f276b8b29bad7d6` 已改 summary，按回填规则另核。 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high | caa4e1d498bb9fff8f564422a00e767a93d397c7 | FAIL | B1 前置票错误要求后置验收，T01 改为仅完整验 AC-3、AC-4，T02 保留全部十四项。待方案-2 复核。 |
| 方案-2 | Codex | Claude Opus 5.5 high | 9fa7222d77367123cc1468ccd2a6d50e64d416f2 | PASS | B1 已解决，N1–N8 均已处置，未发现新阻断。静态复核首轮至修订版的差异。 |

### 方案-1 处置

审核终端 t1g2，实际强度由调度回读，独立原报告 SHA256 为 9742af653577bddc7a688b5e037c4a9d490899d0235d2d1b332961ac19fa9300。静态审核，未实测通信。

- B1 对照 ticket_execution.py 的 completed 与 prepare_ticket 成立。前置票不能写部分完成，移出所有后置项，不改运行时。末票跨合并证据留待真实读回。
- N1 选择原 T01 写者重读后恢复核验、完成再交新会话 T02。N2 规定治理返修、未发布版本重新生成与停止边界。N3 补唯一整批基线，空票集不构成启动。
- N4 区分同 HEAD 不同阻塞。N5 核对能力表和归档冲突。N6 明确调度核对结果落点。N7 明列报告六项。N8 随确认点 1 核实角色、max 与通信对象、类别、交接和回读权限。

### 方案-2 复核与确认范围

原独立终端 t1g2，实际型号与 high 强度均由调度在 Herdr 状态栏读回。独立原报告 SHA256 为 14cc6a7eb0f21eb99bb0f9a1aa942907aa4c21e60cbfd5d1e6485103b05eba5e。审查只读，未运行测试。出方案方另核实合同解析、任务依赖、14 项覆盖、文档预检与判级。两轮独立原报告由调度保留，以上表中完整提交为准。

- 复核原结论「B1 已解决，N1–N8 均已处置，未发现新阻断。」
- 待确认者知悉：T02 治理返修后若还要改测试须按 Plan 停止裁决。确认点 1 逐项明确原调度和合法执行者（含合法接手）的发送及对应入站回读、S01 和 S05 核对原文交回、S08 结果评论权限。缺项停止相应动作。S08 评论只记录结论、版本与缺口，不含个人会话地址。
- 本次只补审查记录，未改 Spec 和 Plan。方案审查不代表合同启动、通信实测、实现验收或安装成功。
