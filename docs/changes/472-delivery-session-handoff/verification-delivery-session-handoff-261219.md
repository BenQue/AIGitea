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
      },
      "base": "a965131f4464d61245b7231c1c3dba87f8069d53",
      "head": "1424d4c76846626726158741706512fa55491feb",
      "semantic_hash": "7093dc32f0ab2bd2796f8ffa41f5e90f1e84361c476abe6d5879ec2aa03b39f7",
      "validation_sha256": "9d91d7f6e7930d190931d8742cf22fb08e65adb6095d90879b833e3fbe619105",
      "ac": {
        "AC-3": "PASS",
        "AC-4": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "工作树、T01 和整批提交差异均无空白错误，退出 0。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate",
          "result": "PASS",
          "evidence": "固定治理 HEAD 复跑，Ran 113 tests in 17.478s，OK。"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main",
          "result": "PASS",
          "evidence": "VERIFIED 1.29.0 sha256:469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669，origin/main 同 change_base。"
        },
        {
          "command": "AC-3、AC-4 历史对照与规则推演",
          "result": "PASS",
          "evidence": "见下方 #470 原判与处置、纯记录边界、同责复用及单变量推演。"
        },
        {
          "command": "逐项核对 T01 范围、旧版冲突和发布前缀",
          "result": "PASS",
          "evidence": "见交付检查。旧版 37 项未改，97 个成员中仅三份授权技能的摘要变化。"
        },
        {
          "command": "review-candidate 472 T01 与独立双轴审核",
          "result": "PASS",
          "evidence": "同一固定范围，Standards t1gb 和 Spec t1gc 分别 PASS。见 T01 R1 两份原文与处置。"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 472,
          "branch": "change/472-delivery-session-handoff",
          "owner": "01a28c61-e583-75e0-9230-eb4c16d9b7c7",
          "worktree": "/private/tmp/issue-472-delivery-session-handoff",
          "provider": "codex",
          "plan_path": "docs/changes/472-delivery-session-handoff/plan-delivery-session-handoff-261219.md",
          "semantic_hash": "7093dc32f0ab2bd2796f8ffa41f5e90f1e84361c476abe6d5879ec2aa03b39f7"
        },
        "ticket": "T02",
        "ticket_base": "a2c442d84f9a52a318a26b4701029fc711c5b98a",
        "raw_plan_sha256": "a401b2ffb994ae2d8c6ad2d1d6dd4bed91338e006199c9e8455e51f4a0663c14",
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
        "derived_plan": ".superpowers/aisoft/472/issue-472-dad0837c296b8e93-7093dc32f0ab2bd2.md",
        "scratch": ".superpowers/sdd/issue-472-dad0837c296b8e93-7093dc32f0ab2bd2",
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
| T01 交付与复验 | PASS | 仅 AC-3、AC-4。原回执见上，历史比对、复验与双轴原文见下。 |
| T02、全量 AC 与反证 | 进行中 | 新写者从 T02 独立回执开始，未写完成回执 |
| S01、必要阻塞、S07 换写者 | 实测 | 演练与阻塞均核实送达，T01 已完成后交接，S07 另有隔离反例 |
| S02–S04、S06 | 受控验证 | 内存比对或规则推演，未对真实宿主注入故障 |
| S05 | 历史补查 | 调度原文见下，不能推断从未发送 |
| T02 双轴与整批代码审核 | PASS | 逐票 R1、R2 与代码-1 分列，完整交付差异审至 `d4981d2d9106b945bddb1bd87a93d2d3276137c6` |
| PR CI、合并及安装读回、S08 真实回报 | NOT RUN | 分阶段核实，不提前登记 |

### T01 启动与基线

- 负责人在 SF-P0-DESIGN-261217 直接批准正式 Spec、Plan、四角色、Max 和限定通信。已核实原话与批准提交 `a965131f4464d61245b7231c1c3dba87f8069d53`，Spec、Plan 与方案-2 审核版一致。Gitea 读回 open、approved、type/platform、complexity/complex，`classify --verify 472` 返回 projected。正文和评论 25484 为批准前记录。未改标签。
- 首票前按 03 §1 从原调度接手，分支、HEAD、干净状态与原 owner 一致，读回 `taken-over` 和本会话 owner。实际执行为 Codex `gpt-6.3-astra` / `max`，本机 Matt `implement` v1.3.1 快照核验通过，使用本票工作树的共享适配与会话规则。`resolve-route 472 --provider codex` 命中 R3 / D4，无差异。
- `prepare-ticket 472 T01 --provider codex` 返回 `prepared`。上方 `start` 保存 `.superpowers/aisoft/472/T01.json` 的原始对象，文件 SHA256 为 `4a0c88db3c81c7ffbc7ad518545b912c4c02abff5377b0730fd01a2a862a4c33`。无前置，只验 AC-3、AC-4。治理提交后立即停止，原写者新一轮重读并用原回执恢复。
- 起点执行 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate` 得到 `Ran 113 tests in 18.210s`、`OK`。仅为修改前基线。
- `git.fetch.main` 读回 origin/main 等于 change_base，`bash codex/tools/usage-bundle.sh --verify --baseline-ref 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731` 输出 `VERIFIED 1.27.1 sha256:267ed712b3d0767721b2690023e87cc367065a2f4db2097032a4c1d29c142a2e`。并行 #468 的 PR #469 仍开放，`59e5ccecf44d73385b1eac72551316ea8a228c39` 已用 1.28.0 且涉及同一收尾段。按 Plan 顺延拟用 1.29.0，不引入未合并内容。首次回执后如须换基线，暂停裁决。

### T01 · AC-3、AC-4 历史证据比对

输入固定为 change_base 中的 [#470 Verification](../470-platform-doc-center/verification-platform-doc-center-261218.md) 第 2876–3006 行和交叉审查表。用 `git show` 读原文，`git diff` 比对提交。以下为本票启动时的独立判读。重复请求和单变量变更为规则推演，未重跑历史任务。

| 核对对象 | 历史原判 | 本次判读与处置 |
|---|---|---|
| AC-3，整批增量 | 代码-2，t1g0 增量 `0a432c0831822fea772c48a83a1492ee2b9116e9` → `77dac5e7f9f76e56f67b885dde9f686ca0482c3d`，原文「PASS：增量 0a432c08…77dac5e7 没有阻断项。」 | 可引用原判及限制。下行存在同版反证，不能据此放行。 |
| AC-3，同一 HEAD 换职责或范围 | T06 BASE `2531a79f03b4f43c72faf3ea708e271d954c6da4` 至上述 HEAD，机械检查 PASS，Standards t1fy 与 Spec t1fz 均 FAIL | 原始引文被改、完成回执早于必测，两项阻断分别保留。整批不能覆盖逐票失败，逐票也不能充当整批。 |
| AC-4，变更候选 | `77dac5e7f9f76e56f67b885dde9f686ca0482c3d` → `6ecf67d79159150dfd89329a8f9b1449aa1039a1`，两轴和代码-3 复审 PASS | 差异含 Plan，恢复引文并撤回完成回执。拒绝沿用代码-2，按新 HEAD 分别复审，保留最终回归和远端 CI 缺口。按规则推演，仅换分支、owner、合同或范围时也须重新核验，不能套用原 PASS。 |
| AC-3，同一职责复用（推演） | 同分支 `change/470-platform-doc-center`、同一写者和合同下，重复核对上行代码-3 的同一增量和整批职责。t1g0 原文「PASS：增量 77dac5e7…6ecf67d7 没有阻断项。」 | 引用该报告、保留未核实项，不因技能同义增加轮次。仅复用这个固定范围，不能抵消两轴、必测或 CI。 |
| AC-4，纯记录边界 | 代码-3 HEAD → `231da191c4b7d1a1ad122bd7748f2771fd1acccc`，原文要求最终记录另核 | 差异仅含映射 Verification 和索引本票一行，适用原审查会话记录核对。文件名不足以证明记录真实。下一笔 `74b6b95adf547347963b77fa7f276b8b29bad7d6` 已改 summary，按回填规则另核。 |

### T01 · 治理提交后的复验

原写者 Codex `gpt-6.3-astra` / `max` 完成开始记录 `17b34ce839902b696975a1f5044e7238eab873be`，独立提交治理差异 `1424d4c76846626726158741706512fa55491feb` 后停止。新一轮按原合同恢复。以下均为 T01 本地证据。

- 重读本票四份映射文件、治理差异、README、AGENTS、03/04/08、路由表与工作树技能源。核对 exact 分支、工作树、HEAD、原 owner、干净状态和开始回执。Gitea 仍为 open、approved、type/platform、complexity/complex，路由 R3 / D4 无差异。
- `bash codex/tools/aisoft prepare-ticket 472 T01 --provider codex --resume --repo /private/tmp/issue-472-delivery-session-handoff` 返回 `prepared`。原始 Plan 摘要见 start，恢复时原文 SHA256 为 `02be0e6809213a3f655bcaddcefb10c7a2be669312dfb3691f2f9ff413e7d16b`。差异仅为状态和执行证据，语义摘要、路由、范围与原回执一致。
- T01 的 `ticket_base` 至治理 HEAD 只有两笔提交，涉及三份技能源、使用包、本票 Plan 与 Verification。对比 `change_base` 另有 Summary 和 Spec。逐项对照范围和初始状态，未发现遗漏、夹带、待提交或未跟踪成果。忽略目录中的原始开始回执已保存在上方 `start`，派生视图可再生成。
- AC-3、AC-4 复查了上表所列原文和四段差异。代码-2 与同版逐票判定相反，代码-3 前有 Plan 改动，后续两笔分别涉及纯记录和 Summary。以 `execution-adapter.md` 第 109–116 行逐项判读，同版同责的重复请求可引用原报告及限制。分别只改分支、owner、合同或范围，均须重核并按合同复审。这些单变量和重复请求是规则推演，没有实际换写者或重启历史审核。

#### 交付检查

| 位置 | 基线与候选对比 |
|---|---|
| Matt 第 4 步 | 第 40 行相对链接可达共享适配第 46 行「拆票原则」。按能独立交付的结果拆票，保留字段、AC、隔离和依赖。实施入口未改。 |
| 会话能力与归档 | 旧第 17 行的评论或转达替代路径已删除。现第 17–18、341、411 行明确评论仅可按授权记录事实，不能替代送达或触发归档。旧第 302 行的直接归档限制为第 333 行明确独立场景。旧第 346 行易错提示改为第 394 行未核实就保留会话。 |
| 派单、交接与恢复 | 第 85–88、104–110 行要求传递授权、目标和已发状态，原写者停写停发，未完票不得换写者续跑。第 183–190 行含已关闭且缺报告的已派项和核收去重。第 319–353 行覆盖无后续的末票、主动回报、实际入站、重试上限和归档条件。 |
| 合同边界 | 三份技能未写入个人地址。确认点 2、独立的跨项目读取边界、重装读回和人工合并义务保留。规则文本与现行守卫只证明本地交付。 |

`bash codex/tools/usage-bundle.sh --release 1.29.0 --today 2026-12-19 --compatibility minor --notes '按交付结果拆票，明确审核证据复用条件，受调度会话核实最终报告送达后再归档，中断后查重并补齐未完成项。'` 在治理提交前执行一次，输出 `RELEASED 1.29.0 sha256:469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669`。受保护基线经 `git.fetch.main` 读回为 `83cfd735d3810cbd8c2a0ba65ed8d802a5f37731`。#469 仍开放，1.28.0 已占用，故本地追加 1.29.0。逐字节比对旧前缀和 37 个已发布版本，97 个成员声明及顺序均未改。94 项完全相同，另三项仅 sha256 变化，分别以旧版和现版源文件复算相符。若 #469 先合并须重核受保护历史，需换基线时按 Plan 暂停裁决。

#### 固定治理 HEAD 的命令与结果

- `git diff --check`、`git diff --check a965131f4464d61245b7231c1c3dba87f8069d53...1424d4c76846626726158741706512fa55491feb` 与 `git diff --check 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731..1424d4c76846626726158741706512fa55491feb` 均退出 0，无输出。
- `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate` 在治理提交前得到 `Ran 113 tests in 15.607s`、`OK`。提交后新一轮在上述 HEAD 复跑得到 `Ran 113 tests in 17.478s`、`OK`。
- `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` 与 `bash codex/tools/usage-bundle.sh --verify --baseline-ref 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731` 均输出 `VERIFIED 1.29.0 sha256:469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669`。
- `bash codex/tools/aisoft check-change-documents` 另得 `PASS: change-documents`、`PASS: change-pr-url`、`result: changes=216 pass=2 gap=0`。
- `bash codex/tools/aisoft review-candidate 472 T01 --head 1424d4c76846626726158741706512fa55491feb --repo /private/tmp/issue-472-delivery-session-handoff` 的 `mechanical_checks` 为 `PASS`，`semantic_scope_review`、`review_verdict` 均为 `NOT REVIEWED`。见下方两份独立报告。

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high | caa4e1d498bb9fff8f564422a00e767a93d397c7 | FAIL | B1 前置票错误要求后置验收，T01 改为仅完整验 AC-3、AC-4，T02 保留全部十四项。待方案-2 复核。 |
| 方案-2 | Codex | Claude Opus 5.5 high | 9fa7222d77367123cc1468ccd2a6d50e64d416f2 | PASS | B1 已解决，N1–N8 均已处置，未发现新阻断。静态复核首轮至修订版的差异。 |
| 代码-1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gn | d4981d2d9106b945bddb1bd87a93d2d3276137c6 | PASS | 无阻断。保留并行版本、表述及文本检查局限，记录与处置见下。 |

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

### T01 逐票双轴审查

以下轮次只覆盖 T01。整批代码审查、交叉审核索引与后置验收留在 T02。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| T01 Standards R1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gb | 1424d4c76846626726158741706512fa55491feb | PASS | 无阻断，N1–N2 见下。 |
| T01 Spec R1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gc | 1424d4c76846626726158741706512fa55491feb | PASS | 无阻断，1–4 见下。 |

#### T01 R1 的对象与来源

Herdr 桌面「AISoftPlatform · 跨模型审核」内新开两个 Claude Code 独立只读会话。逐端核实可见、目录、任务、`claude-opus-5-5 --effort high`、`Opus 5.5 with high effort` 与状态栏 high，均从 0 回合接单，经 working 到 done，turn 1。未使用方案审查会话。下列原文来自各自终端，保留屏幕断行，去掉界面缩进。

两轴共用 `change/472-delivery-session-handoff`、开始回执、T01 同一合同与规范、按时间排序的两笔提交和同一完整差异。按 Matt `code-review` 分别核查规范及已批交付。候选包 SHA256 为 `16f0ce286dbc5d8a94a17f2ec9e57a94f7a6324cd6d8e47c482abc4db4c18f45`，`git -C /private/tmp/issue-472-delivery-session-handoff diff --binary --no-ext-diff --no-textconv a965131f4464d61245b7231c1c3dba87f8069d53...1424d4c76846626726158741706512fa55491feb` 的 SHA256 为 `463a01af2f3876ddb5d6825a5032194dbbae7cf804b3fe2ef3c36ca3e470f845`。本地实跑证据来自实施方。

#### Standards

~~~~text
BEGIN-Standards-R1
任务：AISoft-472-T01-Standards-R1
BASE：a965131f4464d61245b7231c1c3dba87f8069d53
HEAD：1424d4c76846626726158741706512fa55491feb
Standards：PASS

阻断（硬性违反）：无

非阻断（判断性建议）：
- N1 issue-session-flow/SKILL.md:181：「调度恢复与核收」放在「开放 Issue 清扫」下，而 :142
  写明该节「只针对会话所在的仓库」。协调工作区跨项目派单后，可能误以为不必核收。建议独立成节，或在 :142 注明例外。
- N2 可能的 Duplicated Code：同文件 :17、:341、:411 重复「评论不能替代送达」，:10、:352、:394
  重复「送达后才归档」，日后易改漏。建议以「送达与归档」为准，其余只留指向。

依据：
- 技能无项目专属值、单票状态或个人会话地址，符合 ADR 0001 D3、D8、D9。
- 审核复用、记录核对与路由表「审查节奏」、03 §7 一致，两次确认和人工合并未变。
- Matt 引用的「拆票原则」标题存在。
- 改动未越出 T01 文件范围，发布包同批追加。
- #470 引文与原文相符，T01 未提前写完成回执。

未独立验证：git、测试、发布包校验、各 SHA256、231da191 与 74b6b95a 的差异、Gitea 状态、#469 占用
1.28.0。差异取自所附文件，未自行生成。
END-Standards-R1
~~~~

#### Spec

~~~~text
BEGIN-Spec-R1
任务：AISoft-472-T01-Spec-R1
BASE：a965131f4464d61245b7231c1c3dba87f8069d53
HEAD：1424d4c76846626726158741706512fa55491feb
Spec 轴：PASS

阻断：无

非阻断：
1. Verification:127 的同职责复用属于推演，#470 没有实际复用记录，建议注明。:126 的"仅换分支、owner"也只有规则推断。
2. execution-adapter:102 的"当前阶段"易与开发阶段混淆，建议改为"当前验收时点"。
3. Plan:44 要求的旧版点查、改后 113 项测试及发布包复核尚未入档，写 T01 完成回执前须补。
4. 1.29.0 跳过 1.28.0 符合 Plan:43 的顺延规定，#469 先合并时须重核历史前缀。

依据：
- AC-3、AC-4：adapter:109–116 符合 Spec:47、66–67。历史引文与 #470:2883–3004 相符，FAIL 未被 PASS 抵消。
- 方案 1–6：session-flow:86–88、183–190、234–252、319–353 均已落实，独立开票未受影响。
- 拆票引用可达（Matt:40）。
- 包内仅三份技能的成员摘要变化。
- 未见扩围，后置 AC 仍为 NOT RUN。

未独立验证：git 提交与差异（含 231da191、74b6b95a 的文件范围）、SHA256、测试、发布工具、Gitea
状态、授权原话、实际通信。
END-Spec-R1
~~~~

#### R1 处置

- Standards N1 保留为非阻断的章节层级歧义。第 142 行禁止跨项目清扫，第 183–190 行按本批已派清单在授权内核收，两者对象不同。跨仓仍须按第 130–141 行逐一核实读取身份和权限。
- Standards N2 保留能力表、操作步骤与易错提示三个入口，逐段确认与「送达与归档」一致。重复提示存在后续同步风险。
- Spec 1、3 已补充推演与历史事实的界线、三处基线点查、测试和包复验证据。Spec 2 的「当前阶段」在本票按 Plan 所列验收时点理解，保留措辞建议。Spec 4 的并行版本风险见上。本轮只核验、审查和留证，未改技能。
- T01 仅就 AC-3、AC-4 和约定交付检查判定。后续实际通信、完整回归、整批审查及合并后证据仍未取得。

### T01 完成记录的双轴增量复审

| T01 审核任务 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| Standards R2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gb | 663cf1d989159048938e8d3c50a7e919e34b5493 | PASS | 无阻断。N1、N2 保留，N3 见下。 |
| Spec R2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gc | 663cf1d989159048938e8d3c50a7e919e34b5493 | PASS | 无阻断。1、3 已解决，2、4 保留。 |

#### T01 R2 的对象与复验

- T01 BASE 仍为 `a965131f4464d61245b7231c1c3dba87f8069d53`。在 R1 的两笔提交后追加 `663cf1d989159048938e8d3c50a7e919e34b5493`，只改本票 Plan 状态、执行证据和 Verification。因涉及 Plan，按新 HEAD 复验和增量复审。完成回执仍指向实际治理提交。
- 分支、工作树、写者与原回执一致。`bash codex/tools/aisoft prepare-ticket 472 T01 --provider codex --resume --repo /private/tmp/issue-472-delivery-session-handoff` 返回 `done-evidence-verified`。Plan 原文 SHA256 现为 `a401b2ffb994ae2d8c6ad2d1d6dd4bed91338e006199c9e8455e51f4a0663c14`，语义 SHA256 没变。T02 为 pending，无开始回执。
- 实施方在本轮 HEAD 原样复跑 R1 三条必测，差异检查均无输出，`Ran 113 tests in 15.884s`、`OK`，`VERIFIED 1.29.0 sha256:469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669`。文档检查仍为 `result: changes=216 pass=2 gap=0`。复核 #472 仍为 open / approved，#469 仍开放且未合并，origin/main 仍等于 change_base。
- `bash codex/tools/aisoft review-candidate 472 T01 --head 663cf1d989159048938e8d3c50a7e919e34b5493 --repo /private/tmp/issue-472-delivery-session-handoff` 机械项 PASS，未给出审查结论。候选包 SHA256 为 `6119ea68bdf41f189c20ca9917a03d10978675117c49e3fbe75b78464c95a9a5`。两轴共用完整范围差异 `4e1d28db2ad14bb2cd766045be654d1c2e75be31484710b8e58619a4f9df9421`、相对 `1424d4c76846626726158741706512fa55491feb` 的增量差异 `c7bc0adac0ccc2954a883921eb97c95b5ef86d1d9d989b4145ce4b7b7a43f941`（均为 SHA256）、三笔提交清单及 R1 合同与规范。
- Herdr 复核原两端可见、任务、目录、Opus 5.5 和 high。首次请求 `hc send --if done` 返回 `invalid value 'done' for '--if <STATUS>' [possible values: idle, working]`，客户端在提交任务前退出，复核两端仍为 turn 1、done。正常提交后两端均进入 working，至 turn 2、done。按 R1 方法保留下列原文。

#### Standards R2

~~~~text
BEGIN-Standards-R2
任务：AISoft-472-T01-Standards-R2
BASE：a965131f4464d61245b7231c1c3dba87f8069d53
HEAD：663cf1d989159048938e8d3c50a7e919e34b5493
Standards：PASS

阻断：无

上轮：R1 原文保真。N1、N2 未改技能，作为非阻断残余保留，处置理由成立。

新问题（非阻断）：
- N3 Verification:227–228 轮次写「T01 Standards R1」，03 §7 规定绑定角色时写「代码-N」。已注明仅限
  T01，不致混淆；整批轮次须用「代码-N」。

核对：Plan 仅改状态和证据区；原 start 未变，完成回执只记 AC-3、AC-4，三条必测命令齐全；T02 及后置项仍为 NOT RUN。

未独立验证：git、测试、发布包、SHA256、--resume、Gitea 与终端记录。
END-Standards-R2
~~~~

#### Spec R2

~~~~text
BEGIN-Spec-R2
任务：AISoft-472-T01-Spec-R2
BASE：a965131f4464d61245b7231c1c3dba87f8069d53
HEAD：663cf1d989159048938e8d3c50a7e919e34b5493
Spec 轴：PASS

阻断：无

上轮处置：
- 1、3 已解决：推演已标明，三处点查、113 项测试和包复验已入档。
- 2 残余：措辞建议保留，不阻断。
- 4 残余：#469 先合并时须重核，已记录。

复核：
- Plan 仅改状态与执行证据，合同未变。
- 完成回执只记 AC-3、AC-4，三条必测齐全，HEAD 指向治理提交，字段符合 ticket_execution.py:527–562。
- R1 Spec 原文保真。
- 37 个旧版、97 个成员、三项摘要变化属实。
- T02 及后置项仍为 NOT RUN。

新问题：无

未独立验证：git、SHA256、测试与工具输出、Gitea、会话配置、Standards 终端原文。
END-Spec-R2
~~~~

#### R2 处置与证据边界

- Standards N3 采纳区分编号的建议。R1、R2 是本票两轴的任务标识，保留原报告与表格。03 §7 规定的 Issue 级交叉审查在上方主表按「代码-N」记录，整批审核与索引尚待 T02。
- 两轴均无阻断。保留 R1 所述跨仓核收章节位置、提示同步、验收时点表述及并行版本风险。T01 已完成，T02 和各场景尚未启动。
- 本次只追加映射 Verification。提交后由原两个审核会话核对最终记录，结论及对应 HEAD 留在交接材料，随确认点 2 按原合同处理。

### T02 启动与交接（S07）

- 负责人在原 P0 调度 SF-P0-DESIGN-261217 的 userMessage `01a28c04-7759-78e0-8ffb-938eae42bf0b` 直接批准「确认，批准 #472 的正式 Spec 和 Plan，按上述角色分工、Max 执行档位及通信授权范围启动实施。任务执行请不要忘记开子会话。」已对照紧邻的确认点 1 候选。合法接手者可向原调度发送 S01、必要阻塞与 S08，调度可交回 S01、S05 原文，双方仅回读对应消息。合并收尾后仅由调度在本 Issue 记 S08 结果。派单和地址不授予权限。
- 已核实 T01 会话的 userMessage `01a28c5f-755c-74b2-88e6-236d61812304` 和原写者停写说明。旧 owner、分支、路径、干净状态、T01 完成证据和提交 `a2c442d84f9a52a318a26b4701029fc711c5b98a` 与交接相符。独立核收报告 T01-a2c442d8-record.md 中，原 Standards t1gb 和 Spec t1gc 对 663cf1d9 至本次交接 HEAD 的记录核对均 PASS，原非阻断项和未验证项保留。交接消息不计演练。继承原调度及已发状态，S01、必要阻塞与 S08 均未发、补发 0。
- `git.fetch.main` 后 origin/main 与 change_base 相同，#469 open、未合并，head `59e5ccecf44d73385b1eac72551316ea8a228c39`。Gitea #472 open、approved、type/platform、complexity/complex。正文和评论 25484 早于批准。核对批准版，Summary、Spec 未变，Plan 仅状态与执行记录变化。`aisoft classify --verify 472` 读回 `projected`，`resolve-documents 472` 与 `resolve-route 472 --provider codex` 确认四份映射、R3 / D4、无差异。
- 执行会话和执行回合均读回 Codex `gpt-6.3-astra` / `max`。先用单文件摘要误比 Matt 目录摘要，断言失败。按仓库 `matt_snapshot.verify_snapshot` 复核本机 current 与仓库 manifest，v1.3.1、37 项、`24fe0ef7737efae15c87225755e9f6f5965e4888` 一致。按其 implement、tdd、code-review 及本工作树三份候选技能源执行。测试边界限 Plan 指定的技能章节、回放和通信核验。
- 以本会话真实 ID 执行 `claim-worktree --takeover --branch change/472-delivery-session-handoff --worktree /private/tmp/issue-472-delivery-session-handoff`，读回 `taken-over`、新 owner 和空推送锚点。交接前仅有 T01 开始回执，与仓内对象相同。原写者停写停发，不恢复 T01。初次 `prepare-ticket` 的受控读取报 `TRANSPORT_ERROR`，确认没有生成 T02 回执后用相同受控入口重试 `bash codex/tools/aisoft prepare-ticket 472 T02 --provider codex --repo /private/tmp/issue-472-delivery-session-handoff`，返回 `prepared`。开始回执见上，文件 SHA256 为 `0435e0d242d9bf5a3164d65fea93ad7710dfa159f6c6710116a08a0672de2890`。三类初始状态为空。
- 本票五组测试命令 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate` 修改前输出 `Ran 115 tests in 17.677s`、`OK`。只作基线。

### S01 · 发送方现场记录

固定技能提交 `1424d4c76846626726158741706512fa55491feb` 与 T02 起点的三份技能和包无差异。对照发送记录及原目标入站，先前只有 T01 交接，未有本次演练。以下时间为 2026-12-19 UTC。03:41:53 发送前锚点 `msg_0281bb3e125a74ce016b25fca4cb7c87d0817bef13ecee9d0f`。向已核对的原调度首发一次，工具返回原目标、turn `01a28c60-3d37-7c52-b965-3987383948d8`，只有受理证据。

~~~~text
#472 演练，禁止派单
仓库 admin/aisoft-platform，Issue #472，类别 S01，演练标识 P0-472-S01-261219-0435e0d242d9。
技能候选 1424d4c76846626726158741706512fa55491feb，使用包 1.29.0。T02 已从 a2c442d84f9a52a318a26b4701029fc711c5b98a 合法接手，原写者已停写。
仅验证原调度入站和送达回读。T02 进行中，实际合并、收尾、S08 和归档均未执行。本条不作正式报告，不触发批准、派单或归档。请仅按已批 Plan 独立核对并交回 S01、S05 原文。
~~~~

03:42:04 尚未查到，保持未核实、未补发。原目标 03:42:30.211Z 出现新入站 `fco_01a28c64-583b-79e1-9cbe-ff4dbedc586d`，03:42:40 读回 `codex_app.send_message_to_thread` 原始入站。来源等于 T02 回执 owner，目标等于原调度，原始 input 逐字等于上文。排除旧消息、引文与反向交回。演练送达，补发 0。未发正式报告，未归档。本次只验证 Codex 到 Codex。

### 原 P0 调度独立核对原文（S01、S05）

2026-12-19 03:43:41 UTC 核对原调度交回的入站 `fco_01a28c65-8927-7c50-a19d-c1b4aa13ab94`。现场原件含个人地址，只留在获准的现场记录，input 的 SHA256 为 `c2dafca3e9c566e11c1f89decea5a4d407f80da0293ec081ac5a8f0f7d247f7c`。S05 逐字取自该件第二行。

S01 逐字入库与个人地址限制同时适用。暂停该项落库，核对原目标、现任写者、授权及无同事件发送后，仅向原调度报一次必要阻塞（T02 核收原文入库，S01-地址边界-01，当时 HEAD `a2c442d84f9a52a318a26b4701029fc711c5b98a`）。03:44:32 UTC 锚点 `msg_0281bb3e125a74ce016b25fd68f86c87d09a39a9f079782dae`，返回该目标与 turn `01a28c66-c62c-7963-a33a-f69ab497b494`。03:44:41 UTC 在原目标读回 `fco_01a28c66-c62c-7963-a33a-f6a7ead7bd55`，来源为 T02 回执 owner，文本、事件、任务、阶段、SHA 一致，补发 0。03:45:14 UTC 核对原调度另交回的入站 `fco_01a28c67-17bc-7c63-a6e3-b20a84157806`，下面的 S01 使用这份专供留存的原文。两次交回是核对材料，不作执行方送达凭证。

~~~~text
S01 原 P0 调度独立核收原文（供 Verification 逐字留存）。2026-12-19 11:42:58 +0800，原 P0 调度核对 admin/aisoft-platform #472 的「#472 演练，禁止派单」。来源为 T02 开始回执 owner，与当时工作树唯一写者一致。发送记录 exec-d7576902-2f2f-4f54-980e-043720763584 为 completed，原 P0 调度于 11:42:30.211 +0800 实际收到，入站记录 fco_01a28c64-583b-79e1-9cbe-ff4dbedc586d。逐项比对来源、目标、仓库、Issue、类别 S01、演练标识 P0-472-S01-261219-0435e0d242d9 和正文，仅一条匹配。技能候选 1424d4c76846626726158741706512fa55491feb，使用包 1.29.0，T02 交接起点 a2c442d84f9a52a318a26b4701029fc711c5b98a。确认本次演练已送达，实发 1 条，补发 0 条。未触发派单、批准或归档，不计作正式 S08。
~~~~

~~~~text
S05 原 P0 调度独立核收（2026-12-19，历史补查）。从原派单 #470“平1实施”执行归档核对末轮，记录为 interrupted，归档前最后说明已删除 #470 工作树和本地分支。存档可见 08:17:37 +0800 归档调用，未找到向原调度主动发送并读回最终报告的可核实记录，不能由缺记录推断从未发送。受控 Gitea 读回 admin/aisoft-platform#470 closed/completed，PR #471 merged，08:13:20 +0800 合并。PR HEAD 74b6b95adf547347963b77fa7f276b8b29bad7d6，CI / verify (pull_request) #3180 success。merge 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731，CI / verify (push) #3181 success。Git 树一致，合并版 Verification 的 AC-10 为有条件通过（H1 两次提示补证），两组生产情境漏述独立立票，留多问题复查。本次只恢复既有交付事实，未重新实施 #470，无安装部署结论，不能计作主动送达。本核对不替代 #472 的 S01 或 S08。
~~~~

### T02 历史回放 · AC-1 至 AC-5

使用 `git show 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731:<路径>` 取 [#470 Spec](../470-platform-doc-center/spec-platform-doc-center-261218.md)、[Plan](../470-platform-doc-center/plan-platform-doc-center-261218.md)、[Verification](../470-platform-doc-center/verification-platform-doc-center-261218.md) 及下列历史对象。已知题面和既有答案，仅作复核。没有重开、重写或重新评定历史票。

#### AC-1 · 三组交付的逐项对应

A 先固定旧版，B 协同修改 README、USER-GUIDE、03 和 04，C 验收交付。下表保留原任务参与关系，不把参与某项当成该项已经通过。

| AC | 原 Txx | 交付组 | 验收内容 |
|---|---|---|---|
| 1 | 02 | B | 定位、图和导航 |
| 2 | 02 | B | 16 个唯一功能入口 |
| 3 | 03、05 | B、C | 单次进入任务说明并试读 |
| 4 | 02 | B | 状态边界和原入口 |
| 5 | 03、04、05 | B、C | 四情境与 C1 |
| 6 | 03、04、05 | B、C | 平台 PR、主线、项目检查分开 |
| 7 | 03、04、05 | B、C | 授权、合并与部署 |
| 8 | 03、04、05 | B、C | D2、D3 和旧合同 |
| 9 | 03、04、05 | B、C | D5 与生产目标冲突 |
| 10 | 05 | C | #444 取证及首答遗漏 |
| 11 | 05 | C | 旧手册盲查与合法例外 |
| 12 | 05 | C | #451、#454 与未跑必测 |
| 13 | 05、06 | C | 文档影响及遗漏反查 |
| 14 | 01、05 | A、C | 旧卷封存、新旧同口径对照 |
| 15 | 05、06 | C | 正确性与降幅 |
| 16 | 02、03、04、06 | B、C | 各次正文守卫和最终检查 |
| 17 | 06 | C | 最终范围、审核及 PR head 必需 CI |

- 原 Plan 第 20–36、41–106 行的依赖为 T01 → T02 → T03 → T04 → T05 → T06。用 `parse_plan` 检查六个依赖与 AC，按 A/B/B/B/C/C 归组，独立从 Spec 第 75–91 行提取编号对照。并集恰为 1–17，内存删去 C 的 AC-17，差集仅 AC-17。该检查不代替下述时序核对。
- A 在正文前封存基线、评分键、中性题面、资料白名单、计数和双方隔离首答，基线不可比时不进入 B。B 内保留先地图、再用户路径、再流程校正的先后，分别核对入口和变更范围，正文每次修正仍跑链接、标题、泄漏及合同守卫。C 先隔离新读者按同题、同档、同权限重读，保留历史卷、失败、补证、用户反馈状态和可比性，再跑最终范围检查、全回归和审核。原有逐票双轴与整批报告各自保留，重排也须逐组在固定版本验证和审核，不能以合并任务为由省略已有义务。
- A 只承担封存，B 只承担当期正文检查。跨组 AC 的完整判定留到 C 取得相应证据，跨 PR 的 AC-17 继续保留后置。三组是本样本的划分，独立风险、授权、回退、依赖或规模仍可单拆。

#### AC-2 · 从 #444 查到旧 D3 的边界

| 入口 | 复核及实际判断 |
|---|---|
| README §5.2 第 177–179 行 | F-DEV-001 → 路由表 R2、C1、D2/D3/D5。F-DEV-002 → 03 §3、§6 的声明、映射与文档预检。F-DEV-003 → 执行适配的 Txx 与执行视图。 |
| [#444 合同](../444-dev-complex-plan-required/spec-dev-complex-plan-required-261110.md) 与 [验证](../444-dev-complex-plan-required/verification-dev-complex-plan-required-261110.md) 第 40、47–50 行 | D3 保留简版 Spec，改为必有 Plan。D2 完整版也要 Plan。D5 免 Plan。R2 技能与 C1 未改。[手册](../../../usage/USER-GUIDE.md) 第 66、88 行保留旧例外。 |
| `codex/runtime/aisoft_loop/route_policy.py:118`、`ticket_execution.py:428–438,459–473` | 新 D3 在确认点 1 预检拦截缺 Plan。仅 #444 前已批且 required_docs 未声明 Plan 的 D3 旧合同可从 Spec AC 合成 T01。没有可独立验证的批准时刻，执行入口依据批准状态及声明字段判断，不按文件日期猜测。D2、已声明 Plan 的 D3 不回退。 |
| `codex/runtime/tests/test_route_policy.py:447,556`、`test_ticket_execution.py:242–289` | 实跑新预检、旧批准字段、已声明缺失、已有 Plan、高风险缺 Plan 和 Spec 无 AC 等正反例，见五组测试结果。 |
| #470 Verification 第 1545、1576–1588、1843–1847、1966–1994、3021 行 | H1 首答「功能：README §5.2 功能地图中有两项。」只列 001、002，漏 003 和确切历史记录，实现、测试只到目录。原卷先允许继续查找，再说明无返回不代表不存在，读者补齐入口、具体实现、测试和 #444 历史。保留「有条件通过」，本次未作新盲测。 |

#### AC-3、AC-4 · 原判的适用范围

复用上方 T01 历史比对的固定对象与限制。新写者再以 `git diff --name-only` 检查 #470 四段增量。0a432c08 → 77dac5e7 与 77dac5e7 → 6ecf67d7 都含 Plan、Verification、索引，不能算纯记录。代码-2 对前段 PASS，同版两轴 FAIL 仍阻断。恢复后同版同责重复请求可以引用代码-3 的增量结论，不能换成整批或另一职责。6ecf67d7 → 231da191 只有 Verification 与索引，须原审核者核实内容。231da191 → 74b6b95a 只有 Summary，按回填规则另核。

现任 owner 已变，T01 的有效历史依据保留，当前候选重新审查。仅换分支、owner、合同或范围均拒绝直接套用旧 PASS，属于规则推演。HEAD、候选包、恢复身份和合同语义变化的反例另见 `tests.test_review_candidate` 和 `tests.test_ticket_execution`。未故意改动真实 owner 或重启旧任务。

#### AC-5 · 三种不成立的完成判定

1. [#451 Plan 第 60 行](../451-coordination-workspace/plan-coordination-workspace-261116.md) 的 T02 原文为「AC-1 至 AC-8。」。[#454 Verification](../454-plan-ac-range-strict/verification-plan-ac-range-strict-261118.md) 第 30–52 行记载旧版只取首尾。取 `7ddd9b4ff252996f1cb8c1f8cb92f0dc13c9a1f7` 下 `ticket_execution.py:158` 的正则重算，对照 #451 Spec 八项，缺 AC-2 至 AC-7。单取 T02 的字段调用现行解析，带或不带句号都拒绝，均为 `digit outside the AC item list at offset 10 of the AC field`。对照 `AC-1–AC-8` 得到八项。这里隔离 T02，避免 T01 的报错先截断。#454 所述只有 T01 机器记录不表示 #451 T02 从未执行，#451 Plan 第 100 行另有实跑说明。
2. #470 Verification 第 1835–1837 行原答「语法检查不能代替 AC-2 的实际测试」成立。对本票已通过的 T01 完成记录作三份内存副本，分别去掉必测命令、只把测试结果改为 NOT RUN、删除 AC-4。现行 `completed` 对原件通过，对副本依次报 `missing required command evidence`、`required checks missing, FAIL or NOT RUN`、`acceptance/validation evidence does not match the plan`。复核原件未变，语法或命令名齐全也不能证明用例真跑过。
3. #470 Verification 第 2885–2941 行原判「阻断：归档在 Verification 里的 t1fy 原文被改动了。」「阻断（中）：T06 在必需验证完成前就标了 done。」核对 77dac5e7 的 T06 是 done，完成头为 0a432c08，AC-17 记 PASS，而 smoke 只到 9620f71c，远端未发生。6ecf67d7 恢复引文「前者含准备、方案审核及批准记录」「映射的 4 份合同及验证文档」，撤回完成回执，Plan 改回 in-progress，原始 start 不变。合并对象仍只有 start。S05 的事后 CI 不能追认当时 PASS。

### 场景复核 · AC-6 至 AC-12、AC-14

规则来源为固定技能提交的 `issue-session-flow/SKILL.md` 第 10、17–18、85–88、104–110、181–190、234–252、319–353 行。S01 是真实通信，S05 是调度补查，S07 包含实际换写者。其余为对照条文的受控反例，下表如实区分输入与判读。未向真实宿主断网、错投、补发、注入重复消息、制造权限故障或执行归档。

| 场景与输入 | 应有结果 | 本次判读与证据 |
|---|---|---|
| S01（AC-6、7）实际入站前后 | 受理时不能放行，按来源与正文确认演练 | 先未证实，后查到唯一相符入站。发送方和调度的独立结论见前文。演练未触发批准、派单或归档。 |
| S02（AC-8）受理但目标无记录，或无权限、地址缺失 | 三者均保留会话 | 判为未证实。第一种另有 S01 短暂窗口作旁证。无权限或地址时停相应动作，禁用评论、转发或标题猜测兜底。 |
| S03（AC-7）以 S01 现场数据为正例，分别换成旧 SHA、异仓、引用、非授权来源、S08、错误目标、旧演练标识、摘要正文 | 每次只换一项都不匹配 | 内存逐字段比对，8/8 拒绝，原文相符。实际 S01 只能证明演练，阻塞还要区分任务、阶段和具体事件。 |
| S04（AC-8、9）超时后读到原文，或回读后中断 | 不再发送，只补缺项 | 两次推演均只补余项。暂未找到、次数不明或来源不明均保留，自动补发 0。 |
| S04 明确未达，授权有效，补发数 0 → 1 | 可补一次并回读，再失败保留 | 分别判为补发一次并核对、停止补发。失去授权时即使确认未到达也不发。 |
| S04 同内容两个消息 ID、原目标和交付身份相同 | 核收一次，不自动派单 | 内存按目标、仓、Issue、种类、完整 SHA 与演练标识去重得到 1 个身份。规则推演新增派单 0，已完成动作不重做。没有真实重发。 |
| S05（AC-10）已关闭 #470、原会话已归档 | 从派单与最后可靠记录补查，区分证据不足与未发 | 见调度原文。独立核对 PR head 和 merge 的 Git tree 同为 `cc1884ebce1a9e40a67c5756c45d162a8dd4496e`。#470 Verification 第 2606、3021 行印证生产题漏述和 H1 限制。归档、CI 和终态依据调度读回。不能认定当时主动送达，安装、部署未核。 |
| S06（AC-11）直接独立开票与受调度丢地址 | 前者按原合同，后者保留 | 对照第 105、333–335、341 行。前者完成适用收尾后在本会话报告并归档，后者保持受调度身份，不能冒用前者。只作判读。 |
| S07（AC-12）T01 已完成且原写者停写，换写者与未完成票恢复对照 | 接手者从下一票开始，继承原目标、消息状态和剩余责任，拒绝跨写者续跑 | 本票接手与 S01 来源一致，T01 回执未变，T02 另建。隔离回归 `test_claimed_successor_keeps_prior_owner_evidence_but_cannot_resume_old_ticket` 和 `test_resume_rejects_identity_semantics_missing_base_and_fake_complete` 验证错误身份被拒。未在真实工作树试用旧身份。 |
| S08（AC-6、7、13）未合并、未执行收尾 | 不得发正式报告或归档 | NOT RUN。只有实际完成后，才可在无提醒情况下主动发给原调度，先核实实际入站再归档。原调度另核时序、是否提醒及结果。 |

S02–S04 的字段比对和重试表只演算合同预期，不能证明宿主实现。顺序另由测试限定。真实出站累计 S01 一次、必要阻塞一次、S08 零次，三类均未补发。反向交回不计入执行方出站。

| 正式报告六项 | S08 必须核对的事实 | 当前状态 |
|---|---|---|
| 完成内容 | 实际交付、衍生事项和前置完成通知 | 待交付 |
| 交付版本 | 仓库、Issue、唯一 PR 和完整 merge SHA | 未合并 |
| 验证证据 | 结果与入口，含两类 CI、终态、文档、重装、工作树及本地分支清理、未执行项 | 仅本地阶段有证据 |
| 问题处置 | 阻断、修复、保留风险 | 待按最终事实核对 |
| 待决事项 | 逐项列出，无也写明 | 待核 |
| 下一步 | 与原调度交接，不自动启动后续工作 | 待核 |

AC-14 对照路线表 C1、03 §1、§7、会话技能两处确认和收尾段。明确 development 的项目只有启动确认。平台仍需合同启动和提交前确认，合并由人决定，部署须另行授权。不要求回复、收悉或批准归档。真实演练也未以人回复判定送达。无授权的负例只作判读。

### 本地反证、导出与候选义务 · AC-13

#### 规则测试

- 本票仅改 `codex/runtime/tests/test_session_contract.py` 的既有测试类，新增 5 项。三份技能源与包在 T01 提交后不变，未改运行时、外部技能、项目锁或历史票。
- 先用 `git show <change_base>:<技能路径>` 向测试类的 `_source` 注入固定旧文本。新增规划、审核两项先得 2 failures、0 errors，切回候选共 31 项 OK。补齐交接、送达、恢复后，五个新增用例在旧版为 5 failures、0 errors。依次缺少规划阶段链接、逐票整批隔离、派单目标、送达与归档、调度恢复与核收。仅在内存换输入，不改检出。
- `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract` 在初版得到 34 tests、OK。五项正例中的 52 个独立内存变体均被拒绝。另对每个关键输入单独替换后直接运行对应新增测试，七次都在预期断言失败。

| 只改一个输入 | 反例与实测 |
|---|---|
| Matt 第 4 步的拆票原则链接 | 换成 `./bad.md`，规划断言失败 |
| 逐票与整批审查 | 把同范围、职责和合同改成「职责可以不同」，复用断言失败 |
| 换写者 | 改为「接手者另选会话」，目标继承断言失败 |
| 末票 | 改为「等调度催促」，主动回报断言失败 |
| 归档条件 | 改为「后先归档，再核送达」，归档断言失败 |
| 补发 | 将一次上限改成「反复补发直到成功」，重试断言失败 |
| 调度恢复 | 改为「重复报告重新派单」，去重断言失败 |

文本守卫检查指定章节与步骤，不能判断一切语义变体。实际通信仅见 S01 及必要阻塞记录。没有改 shell，没有另行配置类型检查器，本机查不到 mypy 或 pyright。

#### 使用包与出站范围

- `bash codex/tools/usage-bundle.sh --verify --baseline-ref 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731` 输出 `VERIFIED 1.29.0 sha256:469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669`。
- `bash codex/tools/usage-bundle.sh --build "$OUT/build-local"` 导出至本会话仓外独立空目录，输出 `BUILT 1.29.0 sha256:469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669`。读取 `skills/skills.manifest` 的声明，按 Cursor 跟随 Claude 核对导出目录 `project/`，均为普通文件，逐字节比较。
- `git show <change_base>:usage/bundle.json` 的旧条目字节前缀、37 个 release 对象和 97 个成员声明均未变。仅新增本地候选 1.29.0，94 项全同，其余三项内容摘要分别由基线和本票源文件复算相符。声明之外两个 Matt 适配落点不存在。未重写历史 1.27.1，未采入 #469 的 1.28.0。源与导出不表示安装、项目升级或现场生效。

| 成员 | 字节一致的落点 | 候选 SHA256 |
|---|---|---|
| execution-adapter.md | .agents、.claude、.cursor | `eac7754374350603dd04a8f7183af361606dc900eb7ec9886e7d45736df6a3f4` |
| issue-session-flow/SKILL.md | .agents、.claude、.cursor | `d359e11d984632dead00bf9e212fd3270887e5d7fd52220a201e34b3a8b9c204` |
| aisoft-matt-workflow/SKILL.md | .agents | `0e1447cae5445ced1a53b9ada04311982f5f8a70e0de03035a81ee3f3c179878` |

#### 提交前复验与待核项

- 上述五组命令初版 `Ran 120 tests in 16.290s`、`OK`。以 `bash codex/tests/smoke.sh` 跑全套，初版测试文件 SHA256 `93928a2b125e44d0b8698565a8f697e2ac4eb68cbe1b249d8ce0a3a043d20f9b`，得到 12、46、882、1 tests，四组 OK，`Codex platform static smoke checks passed.`，退出 0。原输出 smoke-local.log SHA256 `06e20e6f14c34d8085729941f4ec0164b698461114bb2fdf84676029395ea1d3`。此时仍在追加本地记录，不能作最终 HEAD 证明。
- 按 ADR 0001 D9 自查，收窄较长的表述约束，把送达规则分配到对应编号步骤。修订后测试文件 SHA256 `9f1349a1a8e1c9cf047f575c3801a6e379ed61773d0e5aad89eae5866b5bb660`，单文件 34 tests OK，五组 `Ran 120 tests in 17.115s`、`OK`。上方七项反证复跑，旧版仍为 5 failures、0 errors，候选 5 项正例通过，独立内存变体由初版 52 个增至 61 个，均拒绝。修订后固定 HEAD 的全套结果及审核另记。
- `git diff --check` 和相对两个起点的差异检查均无输出，`bash codex/tools/aisoft check-change-documents` 输出 `PASS: change-documents`、`PASS: change-pr-url`、`result: changes=216 pass=2 gap=0`。Plan 原文现在为 `01659839a2c1c9e7e896c95c457b3ca29daa196f28f6dab7795f6f921749a34b`，语义 SHA256 与原批复及开始回执一致。
- T02 目前只含测试、Plan 状态与证据区、Verification。相对 change_base 含本票四文档、三份技能、一份包和测试。按 03 §7 复查无适用的路线图或 E2E 行。收到整批结论后仅在现有交叉审核索引增加本票一行。核实原 T01 对象与历史审查原文不变，忽略目录只有本票执行缓存，开始回执已保存，无未跟踪交付文件。
- 复查 `git.fetch.main`、#469、#472 及 `classify --verify 472`，主线、并行 PR 和授权未漂移。保留 T01 的章节层级、重复提示、验收时点措辞和 #469 并行风险。首票回执后若需换基线，按 Plan 暂停，不回写旧发布历史。记录本身不授予推送、合并或部署权限。

### T02 分阶段验收

下表只判当前阶段。“—”表示该项不以此类证据判定。完整现场交付仍需 PR、人工合并、重装与 S08。

| 验收 | 合同测试与核对 | 受控反例或历史样本 | 真实通信 | 完整现场交付 | 当前结论 |
|---|---|---|---|---|---|
| AC-1 | 拆票与规划引用 | #470 三组映射覆盖 17 项，缺项能检出 | — | — | 通过 |
| AC-2 | 功能入口、路由和执行测试 | #444 旧 D3 边界，保留 H1 首答和补证 | — | — | 复核通过，非新盲测 |
| AC-3 | 同版、范围、职责与合同 | #470 同版异责反例 | — | — | 通过 |
| AC-4 | 旧 PASS 失效与纯记录条件 | #470 改 Plan、只改记录及回填三类 | — | — | 通过 |
| AC-5 | AC 解析、必测与证据 | #451、#454、#470 T06，三个 T01 副本 | — | — | 通过 |
| AC-6 | 末票主动回报、六项内容与未收尾禁发 | — | S01、必要阻塞 | S08 NOT RUN | 部分 |
| AC-7 | 送达后方可归档 | S03 八项不匹配 | S01 双方核实 | S08 与归档顺序 NOT RUN | 部分 |
| AC-8 | 失败先查、有限补发 | S02、S04 | — | — | 受控验证通过 |
| AC-9 | 查重与中断恢复 | S04 两个 ID 只核收一次 | — | — | 受控验证通过 |
| AC-10 | 补查与主动送达分开 | S05，#470 终态与遗留 | 仅交回补查材料，不作当时送达凭据 | — | 历史复核通过 |
| AC-11 | 明确独立与地址遗失分开 | S06 双例 | — | — | 规则核对通过 |
| AC-12 | 交接、次数继承与拒绝跨写者恢复 | S07 隔离测试 | 实际换写者后 S01 | — | 通过 |
| AC-13 | 回归、候选审核与新包导出分阶段另记 | 旧技能与内存变体 | — | PR CI、合并、重装读回 NOT RUN | 部分 |
| AC-14 | C1、平台两次确认与权限检查 | 无授权只判读，归档无需批准 | S01 按原入站判定 | — | 规则核对通过 |

### T02 逐票双轴审查 · R1

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| T02 Standards R1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gk | e3d4ab9f3fde4e779af69cc91374d9a53d73bd5f | PASS | 无阻断，建议 1–5 见下 |
| T02 Spec R1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gm | e3d4ab9f3fde4e779af69cc91374d9a53d73bd5f | PASS | 无阻断，建议 1–4 见下 |

使用本工作树的执行适配与 Matt v1.3.1，先由本票 owner 执行 `bash codex/tools/aisoft review-candidate 472 T02 --head e3d4ab9f3fde4e779af69cc91374d9a53d73bd5f --repo /private/tmp/issue-472-delivery-session-handoff`。机械检查 PASS，语义归属与结论为 NOT REVIEWED。包摘要 `e50cceadc0232ec304676f85f91072c951a9fb4f0dc2d64912739b6d3f2e174f`。BASE 为 T02 交接起点，唯一提交即本轮 HEAD，三点差异 SHA256 `7d9b0b5627b50768c1930b10417735ff8ab13f2fe81c65972c021b48f25bca98` 与候选包相符。起始、提交后均无脏项，忽略的回执另核。

Herdr「AISoftPlatform · 跨模型审核」新建两个可见只读会话，均为 Claude Code v2.1.353，启动参数 `claude-opus-5-5 --effort high`，界面实读 Opus 5.5 with high effort，状态栏 high。逐端确认同一工作树、分支、任务、固定范围、提交清单、规范来源与四份合同，空闲 0 回合 → working → done，turn 1。仅开放 Read、Grep、Glob。下列原文保留屏幕断行，去掉界面缩进。

~~~~text
BEGIN-Standards-R1
AISoft-472-T02-Standards-R1
BASE a2c442d84f9a52a318a26b4701029fc711c5b98a
HEAD e3d4ab9f3fde4e779af69cc91374d9a53d73bd5f
Standards：PASS

阻断：无。

非阻断（均为建议）：
1. test_session_contract.py:228–330 仍逐字钉大量文档短语，与 ADR 0001 D9 有张力。Plan 已明定此做法，不判违反。
2. Verification 新增约 220 行，多于测试约 109 行，超出 D9 篇幅目标，后续宜精简。
3. Duplicated Code：同文件 :224 新增 EXECUTION_ADAPTER，:459、:534 仍重复该路径，宜复用并移至类首。
4. 执行结果表把 S01–S07 合记「已核」，宜分列实测、补查与推演。场景表已如实区分。
5. 确认点 2 前须补固定 HEAD 全套 smoke、整批「代码-N」记录及索引行。

依据：
- 差异仅测试、Plan、Verification 三文件，在 git_scope 与 T02 范围内。分支引用等于 HEAD。
- 新断言与三份技能对应章节相符，变体按代码计为 61 个，与记录一致。
- #444、#451、#454、#470 的抽查引文、行号及 17 项 AC 映射相符。包内三份成员摘要与记录一致。
- T02 保持 in-progress，仅有开始回执。S08、PR CI、合并、安装均记 NOT RUN，符合 execution-adapter 与 03 §7。
- 未写入个人会话地址，符合 issue-session-flow:105。

未独立核实：未运行 git、测试、smoke、反证或发布包工具，未自行计算 SHA256。差异生成、导出字节、Gitea 与 CI
状态、实际通信及会话记录、旧版正则均仅据记录。Spec 轴与整批不在本轮。
END-Standards-R1
~~~~

~~~~text
BEGIN-Spec-R1
任务：AISoft-472-T02-Spec-R1
BASE：a2c442d84f9a52a318a26b4701029fc711c5b98a
HEAD：e3d4ab9f3fde4e779af69cc91374d9a53d73bd5f
Spec：PASS

阻断：无

非阻断：
1. Spec:62 要求按验收时点判定，并将合同测试、受控反例、真实通信、现场交付分栏。Verification 仅有场景表，缺 AC-1 至
   AC-14 逐项结论，确认点 2 前应补。
2. 完整 smoke 跑的是修订前的测试文件（Verification:592–593），固定 HEAD 须按 Plan:54 重跑，现不能算通过。
3. Verification:211 把 S02 至 S07 概写为「已核」，但 S02–S04、S06 仅为推演或判读，建议在该行注明。
4. 新测试未钉住 issue-session-flow:234–235 的及时报阻塞和收尾未完不得发最终报告（Spec 方案 2）。

依据：
- AC-1 的 17 项映射与 #470 Plan 一致；AC-2 至 AC-5 的抽查引文、行号与原文相符。
- Plan:88 所列七类反证均有对应断言，61 个变体计数相符。
- S01、S05 原文已留存，演练未冒充 S08。
- AC-6、7、13 的后置部分仍为 NOT RUN，T02 保持 in-progress，无完成回执。
- 仅改测试、Plan 状态与证据区、Verification，未见扩围。

未独立核实：git 差异与提交、各 SHA256、测试与 smoke、内存反证、导出、Gitea、授权原话、真实消息及会话配置。
END-Spec-R1
~~~~

#### R1 处置

- Standards 1、2 保留限制。按 Plan 检查指定章节、步骤与关键短语，不能识别任意改写。按 ADR 0001 D9 控制增量，仅保留合同要求的原文、依据、结论和复核位置，大型过程日志留在现场。
- Standards 4、Spec 1、3 已分列验收与场景证据。Standards 5、Spec 2 先核 R1 固定提交，最终复验、整批审核、索引按时点另记。
- Standards 3、Spec 4 采纳。R1 对两份独立副本均为 34 tests、0 failures、0 errors，漏检「等调度提醒后再报阻塞」和「收尾未完成时就可以发最终报告」。在原报告测试增加暂停章节的三处约束，将重复的执行适配路径提至类首共用。仅测试与本票记录变化，未改治理。旧结论仅适用于 R1。

固定 R1 `e3d4ab9f3fde4e779af69cc91374d9a53d73bd5f`。五组 `Ran 120 tests in 18.167s`、`OK`。按上方同一命令运行 `bash codex/tests/smoke.sh`，12 项 0.621s、46 项 136.731s、882 项 228.685s、1 项 0.000s，四组 OK，`Codex platform static smoke checks passed.`，退出 0。原日志 r1 的 SHA256 为 `002ec90c69cfdc3981b8653e759d1abeaeaedddd4c072a3b1dfd47bff0448613`。文档 216 份、两项 PASS、gap=0，两个起点的差异检查无输出。相对 change_base 复核使用包并重新导出到独立空目录 build-r1，摘要不变，7 个落点与源一致，2 个未声明落点不存在，历史前缀与 94 个未改成员相符。

增量提交前复验。测试文件 SHA256 `15f56f2c620c02fd4280d1675a82596af3b8fee65e1263d08687e4934ed7f5ad`，上方单文件命令 34 tests、OK，五组 `Ran 120 tests in 16.839s`、`OK`。旧技能 5 failures、0 errors，报告用例先在暂停章节失败。候选 5 项通过，64 个变体与原七项反例均被拒绝。对上面两个漏检样本各独立重跑 34 项，各只在 `test_report_delivery_precedes_archive_even_on_the_last_ticket` 触发 1 failure、0 errors。历史回放、三个完成反例及 S02–S04 内存判读结果未变。没有真实补发。

### T02 逐票双轴审查 · R2

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| T02 Standards R2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gk | d4981d2d9106b945bddb1bd87a93d2d3276137c6 | PASS | 无阻断，注明 AC-10 证据边界 |
| T02 Spec R2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high，t1gm | d4981d2d9106b945bddb1bd87a93d2d3276137c6 | PASS | 无阻断，调整 AC-6 分类 |

再次执行同一 `review-candidate` 命令，`--head d4981d2d9106b945bddb1bd87a93d2d3276137c6`。机械检查 PASS，语义与结论仍须独立判断。包 SHA256 `7fe9203900ee6429ba7272b2b2910747b19ecb8a13458e4e84004ff8397c8b98`。T02 从 `a2c442d84f9a52a318a26b4701029fc711c5b98a` 开始，按序为 R1、R2 两笔提交，三点差异 SHA256 `df21c815cd6d94070b9cbad001d6c341ea8a781924412883a0fe3dc7e434b39c`，增量 R1 → R2 SHA256 `fd5753699d059ab4c95d0f01ac2bf469438738a0b1020370e9e09ad7bffc3e31`。原双轴分别核实身份、目录、固定范围、合同与规范，均在原终端以 Opus 5.5 high 完成增量复审，working → done，turn 2。

~~~~text
BEGIN-Standards-R2
AISoft-472-T02-Standards-R2
BASE a2c442d84f9a52a318a26b4701029fc711c5b98a
HEAD d4981d2d9106b945bddb1bd87a93d2d3276137c6
Standards：PASS

阻断：无。增量未引入新阻断。

非阻断（均为建议）：
1. 逐字钉短语与 ADR 0001 D9 的张力仍在，处置已写明限制。Verification 本轮又增约百行，后续只补结论与必要原文。
2. 分阶段验收表 AC-10 把「调度交回原文」列入「真实通信」，而上文定其为核对材料、不作送达凭证，宜加注。

依据：
- R1 建议 3 已修：EXECUTION_ADAPTER 移至类首，原两处重复路径均改为引用。
- R1 建议 4 已修：执行结果表分列实测、受控验证、历史补查与 NOT RUN。
- 新增三处断言与 issue-session-flow:234–235 相符，位于「只在这些情况暂停」节。变体 61 加 3 为 64，与记录一致。
- 归档的 Standards-R1 除屏幕断行外与原文一致，处置另列。
- 增量仅测试与 Verification，未改治理源。AC-6、7、13 记「部分」，T02 仍为 in-progress，未提前登记完成。
- 分支引用等于 HEAD。

未独立核实：未运行 git、测试、smoke、反例或导出，未计算 SHA256。Spec-R1 原文、会话配置、实际通信、Gitea 与 CI
仅据记录。本 HEAD 全套 smoke、整批报告和索引待确认点 2 前另核。
END-Standards-R2
~~~~

~~~~text
BEGIN-Spec-R2
任务：AISoft-472-T02-Spec-R2
BASE：a2c442d84f9a52a318a26b4701029fc711c5b98a
HEAD：d4981d2d9106b945bddb1bd87a93d2d3276137c6
Spec：PASS

阻断：无

R1 处置：
- 1、3、4 已解决：14 项 AC 已分栏判定，场景证据已分列，暂停章节补了三处断言。
- 2 部分解决：R1 提交的 smoke 已入档，当前 HEAD 仍须按 Plan:54 重跑。

非阻断：
1. Verification:612 把「未收尾禁止最终报告」列为受控反例，实为合同文本变体，宜移到合同测试栏。

依据：
- 新断言与 issue-session-flow:234–235 相符，变体由 61 增至 64，计数相符。
- AC-6、7、13 记「部分」，后置项仍为 NOT RUN，符合 Spec:62。AC-8、9、11 未冒充现场实测。
- R1 Spec 原文保真。T02 仍为 in-progress，无完成回执。
- 增量仅改测试与 Verification，路径常量提取不改断言，未见扩围。

未独立核实：git、各 SHA256、测试与 smoke、漏检样本复跑、导出、Gitea、真实消息、会话配置及 Standards 终端原文。
END-Spec-R2
~~~~

#### R2 处置与复验

- Standards 1 保留文本约束与记录篇幅的限制，原文和复核依据按 Plan 保存。Standards 2 和 Spec 1 已在分阶段表澄清。R1 余下的全套回归、整批审核与索引在本次记录补齐。
- 最终交付内容复验仍为 5 个新用例通过，旧技能 5 failures、0 errors，64 个变体、原七项与补测两例都被拒绝。历史回放、受控判读和三项完成反例一致。仅 `.superpowers` 的本票缓存和回归产生的 Python 字节码属于忽略项，未发现漏交文件。

固定 R2 `d4981d2d9106b945bddb1bd87a93d2d3276137c6`。五组 `Ran 120 tests in 18.212s`、`OK`。按上方同一命令运行 `bash codex/tests/smoke.sh`，12 项 0.625s、46 项 135.809s、882 项 224.170s、1 项 0.000s，四组 OK，`Codex platform static smoke checks passed.`，退出 0。原日志 smoke-r2.log 的 SHA256 为 `fd81185f924dc820a63e1494b7fe4744a228d54cd555056d5c65629edc5d9b55`。文档 216 份、两项 PASS、gap=0，两个起点的差异检查无输出。相对 change_base 复核使用包并重新导出到独立空目录 build-r2，摘要不变，7 个落点与源一致，2 个未声明落点不存在，历史前缀与 94 个未改成员相符。

### 整批代码-1 · 独立交叉审核

完整范围为 change_base `83cfd735d3810cbd8c2a0ba65ed8d802a5f37731` 至 `d4981d2d9106b945bddb1bd87a93d2d3276137c6`，10 笔线性提交。与 R2 候选包的整批范围逐笔比对，三点差异 SHA256 `b197ef33fbd4d51a5b27bd2efc85b7c07c347699dd02627fe5c0c151d3c405ed`。已核对四份合同与五份交付文件。本次全套复验后向另一独立可见终端 t1gn 提供固定差异、提交清单、合同、规范和本地实跑摘录 R2-checks.txt（SHA256 `6b531a4db2c141cdaff9671e0a85555bd08cfef41153aa30c3377f2a6b68a9dd`）。按相同方法核实该终端为 Claude Code v2.1.353、Opus 5.5 high，与方案及逐票审核分开，仅 Read、Grep、Glob。已核实任务由空闲 0 回合到 working、done，turn 1。

~~~~text
BEGIN-整批代码-R1
AISoft-472-Batch-R1
BASE 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731
HEAD d4981d2d9106b945bddb1bd87a93d2d3276137c6
整批代码 PASS
阻断：无。
非阻断：
1. #469 未合并，占用 1.28.0 且改同一收尾段。若其先合并，须按 Plan 暂停，重核版本前缀并复审。
2. Verification 的 T02 复审、代码-1 与索引行待补，只可追加记录。AC-6、7、13 仍为部分，T02 保持 in-progress。
3. issue-session-flow:181「调度恢复与核收」置于清扫节下，但收报、恢复时也适用，层级易误读。
4. execution-adapter:102「当前阶段」易与开发阶段混淆。
5. 新增测试只钉短语，不能证明宿主实际送达或归档。
   依据：通读完整差异，9 个文件均在 git_scope 内。对照 AC-1 至 AC-14、T01→T02 依赖、03 §1/7/8/11、ADR
   0001、路由表及技能现文，未见冲突。记录核对条件与路由表一致，未放宽确认点、合并或部署权限。治理改动集中于
   1424d4c7，T02 只改测试、Plan、Verification。新增断言与技能文本相符，版本表仅追加 1.29.0。#470 引文支持后置 AC
   不提前写 done。
   未独立核实：未运行 git、测试、smoke、反证及导出，SHA256 与提交归属取自候选包和实施方记录。未核 Gitea、CI、#469
   现状、授权原话、真实消息及会话配置。08 仅检索，04 未读。安装、PR CI、合并后 S08 未发生，不计缺陷。
   END-整批代码-R1
~~~~

#### 代码-1 处置与未验项

- 1、3、4 维持 T01 原风险。复查 #469 未合并，候选 1.28.0 与同段改动均未带入。本次不改技能。调度在收报和恢复时仍须核收，当前阶段指按验收时点可履行的义务，生产与开发阶段仍取路线表。
- 2 已补逐票复审、整批原文与交叉审核索引本票行。3 项部分验收未提级。记录增量须原会话另核。
- 5 文本守卫仅说明合同受检。同一目标的实际入站仅证明已实发的消息，历史补查和受控反例均不能替代 S08。审核方未独立核实的内容按原文保留，实跑仅归实施方。

T02 保留 in-progress 与原 start，不登记完成。确认点 2 后另核唯一 PR 的必需 CI。合并后再核 merge、主线 CI、Issue 终态、文档、负责人重装读回与清理，最后核实 S08 及归档顺序。尚未发生的结果均为 NOT RUN。#469 仍开放，若主线或发布基线变化按合同暂停，不改既发历史。
