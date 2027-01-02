---
issue: 509
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
reason: 扩展共享开发入口和执行选择，影响技能路由、恢复、权限边界和使用包。
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
depends_on: []
status: local-verified
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 技能适配与开工记录

## R2 核对范围

2027-01-02，Ben 明确简化本票，只核现有技能适配，不做测试。原 Codex 会话与专树归属相符，R2 修约前 HEAD 为 `1f56c231cee069a18e10886eeb3f333dade049df`，工作树干净。R1 的 T01 停写未完成，T02、T03 未开工。R1 六项结果均为 NOT RUN，V1–V3 实跑、逐次取证、资格及原后续验收安排被 R2 取代。下列结论只对应 R2。

## R2 开工与完成记录

原写者在修约提交 `9271c956` 上使用 `prepare-ticket 509 T04 --provider codex`，返回 `prepared`。起始 staged、unstaged、untracked 均为空。首件 SHA-256 为 `251192c46d1a57fc989f5619bd93efed8d900b841a8a1bba0059342ac1fe209b`。沿用项目 `skills/issue-session-flow` 与 Matt v1.3.1 的 `implement`，保留整票首改前起点。回执中 `model_configuration` 是既有助手的固定说明，不作为运行证明或逐次取证要求。

```aisoft-execution
{
  "change_base": "e5ad64d937eb381461e9fccb6ff15fa16990c6f5",
  "tickets": {
    "T04": {
      "start": {
        "identity": {
          "issue": 509,
          "branch": "change/509-tool-model-choice",
          "owner": "orca_session_id:12f11412-d496-4366-b098-135c32762d9b",
          "worktree": "/private/tmp/issue-509-tool-model-choice",
          "provider": "codex",
          "plan_path": "docs/changes/509-tool-model-choice/plan-tool-model-choice-270102.md",
          "semantic_hash": "3e521713ccc917a118f26f06d4d4ff1a06dfa894d7fd416b318a31d5235c9fb3"
        },
        "ticket": "T04",
        "ticket_base": "9271c9564c0690c46379c54a1998e0cbb184baf4",
        "raw_plan_sha256": "9cbb370b275611b2a83824262433e38e6faa0bf26de8f13b6e4c2d1543820124",
        "scope": [
          "docs/changes/509-tool-model-choice/summary-tool-model-choice-270102.md",
          "docs/changes/509-tool-model-choice/spec-tool-model-choice-270102.md",
          "docs/changes/509-tool-model-choice/plan-tool-model-choice-270102.md",
          "docs/changes/509-tool-model-choice/verification-tool-model-choice-270102.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "08-双工具共存与实施.md",
          "GLOSSARY.md",
          "skills/aisoft-platform/references/route-policy.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/project-align.md",
          "skills/issue-session-flow/SKILL.md",
          "templates/project/AGENTS.md",
          "templates/docs/changes/_template/summary.md",
          "codex/config/change-template-sync.json",
          "usage/CONTRACT.md",
          "usage/USER-GUIDE.md",
          "codex/runtime/aisoft_loop/route_policy.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/review_candidate.py",
          "codex/runtime/aisoft_loop/independent_acceptance.py",
          "codex/tools/usage-bundle.py",
          "codex/runtime/tests/test_route_policy.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "codex/runtime/tests/test_review_candidate.py",
          "codex/runtime/tests/test_independent_acceptance.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_policy_history.py",
          "codex/tests/test-usage-bundle.sh",
          "codex/tests/smoke.sh",
          "codex/policy-history/manifest.json",
          "codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/route-policy.md",
          "codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/tier-mapping.md",
          "usage/bundle.json"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/509/issue-509-41dd7a449f1a6e39-3e521713ccc917a1.md",
        "scratch": ".superpowers/sdd/issue-509-41dd7a449f1a6e39-3e521713ccc917a1",
        "policy_sha256": "476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "human-merge",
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
      "base": "9271c9564c0690c46379c54a1998e0cbb184baf4",
      "head": "bb969f16e85c60fa68c2755914ba09d3c299e609",
      "semantic_hash": "3e521713ccc917a118f26f06d4d4ff1a06dfa894d7fd416b318a31d5235c9fb3",
      "validation_sha256": "bf4fe764c81664c885aa07ed1cb9e1f2f68480fab133c5b44d2724d520d094ec",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "bb969f16 干净工作树退出 0，另核 T04 和整票两段固定差异，均无空白错误。"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents --issue 509 --evidence --repo \"$PWD\"",
          "result": "PASS",
          "evidence": "bb969f16 快照 27e8b49c，退出 0，无 BLOCK。原件版本已核，当时三项部分结论在本次完成记录中逐项处置。"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref e5ad64d937eb381461e9fccb6ff15fa16990c6f5",
          "result": "PASS",
          "evidence": "VERIFIED 1.38.0 sha256:8bec950df607756327224d6dcded2554bf91e84d1e31d8d823e38e2d5c3c5874"
        },
        {
          "command": "bash codex/tools/change-template-sync.sh --verify-digest",
          "result": "PASS",
          "evidence": "digest: pinned sha256:46cbf53f8b99fc20bbd76a345524b898a3824eef43515e90851724079e0df8d6"
        }
      ]
    }
  }
}
```

## 提交前的文件核对

- R2 仅涉及本票四稿、三份技能文件、项目 AGENTS 模板、03、08、术语表、使用合同、用户指南和使用包清单。对照 `1f56c231` 共 14 个路径，对照整票起点共 29 个，均在原 36 条授权内。`git diff --check` 和整票差异空白检查均无输出。
- 既有项目导出规则将 Matt 的 `implement` 和平台的 `issue-session-flow` 放在 `.agents/skills/`。路由表和 08 §7.3 与归档原件逐字节相同，摘要分别以 `476d46182605` 和 `1201599ed3b4` 开头。T01 原始 JSON 与 R1 相同，两份开工记录分别对应各自首件。
- `bash codex/tools/aisoft check-change-documents --issue 509 --evidence --repo "$PWD"` 识别 3 项，有版本核对提示和待完成项。T04 开工时 Plan 全文摘要与当时提交相符，当前语义摘要与首件一致。单票模式不接受额外的 `--porcelain`，另以同一工具的文档与 PR 字段读取函数核对 #509，均无格式问题。
- 使用包清单仅在本地追加 `1.38.0`（minor），摘要 `sha256:8bec950df607756327224d6dcded2554bf91e84d1e31d8d823e38e2d5c3c5874`。对照上一版，12 个成员摘要变化，包含 R1 已落地的入口改动。此前各版未变，没有导出、安装或升级。

## T04 固定提交核对

2027-01-02，原写者在治理提交 `bb969f16e85c60fa68c2755914ba09d3c299e609` 停写后，按新派件重读 R2 四稿、治理差异和现行规则。核对专树、分支、owner 和干净状态后，以 `prepare-ticket 509 T04 --provider codex --resume` 恢复同一任务。站点仍为 open、approved，原始首件和计划语义摘要未变。下列结论只覆盖 R2 指定的文件和合同核对。

| 核对对象 | 结果与依据 |
|---|---|
| 固定范围 | T04 从 `9271c9564c0690c46379c54a1998e0cbb184baf4` 到上述提交，2 笔、12 个文件。整票从原始 `change_base` 到同一提交，8 笔、29 个文件。逐笔单父，累计触及路径和净差异都在 36 条授权内。 |
| 命令与记录 | `git diff --check` 和两段固定范围的差异检查均退出 0。单票 `check-change-documents --issue 509 --evidence` 退出 0，快照 `27e8b49c`。当时 3 个 PENDING 对应尚未填入的固定提交结论。版本提示已逐项回查原件、归属、策略、祖先与范围。 |
| 文件与引用 | 新增或改写的 Markdown 行含 21 处仓内链接，文件与相应标题均可定位。R1 区块和 T01 回执未改。路由表、08 §7.3 与归档内容逐字节一致，两个解释器摘要与清单相符。 |
| 使用包与模板 | `1.38.0` 的 111 个成员与本地文件一致，基线已有的 47 个版本完整保留。模板摘要与固定值一致。未写任何消费项目。 |
| 静态候选 | `review-candidate 509 T04` 以治理提交为 HEAD，机械核对通过，包摘要 `aa7b8d7c8a396d84224716a534876540a3d0311b9f79f273924d1a9f20217724`。该包仅对应收口记录写入前的版本。当前变更归属由原写者对照合同核实，工具不能判断未保存的编辑器内容。 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | 对照 execution-adapter 第 29–37 行、issue-session-flow 第 110–113 行、项目 AGENTS 第 18–20 行及用户指南第 29–42 行。工具、模型、effort 逐项按本次指定、已有选择、默认值取用。“本次只把 effort 改为 High”保留工具和模型。主控日常次高、关键决策最高，普通开发 High，无分档沿用原生设置。工具明确不支持时说明可选项，不擅自替换。缺少反馈不阻塞。 |
| AC-2 | PASS | 已对照五行 provider 映射、CLI、技能清单与导出路径。Codex、Antigravity、Kimi 共用项目 `.agents/skills/` 的 `implement` 和 `issue-session-flow`，各用自己的 provider。Claude、Cursor 保留原入口。本票解析为 Codex、R3、D4，八键无差异。换型不改卡、写者或回执。 |
| AC-3 | PASS | 两份开工原件分别对应各自起点。固定范围、历史归档和本地包增量见上表。新增开发工具没有扩大独立核定权限。资料授权、CI 与人工合并约束保留。 |

## 遗留风险与未完成项

- 仅核对源码与合同。R2 没有运行测试、调用外部模型、派审、安装、升级或部署，未证明真实会话和下游采用。此前记录的 4 个模板副本 stale、2 个未核，本轮未刷新。
- `skills/aisoft-platform/SKILL.md` 第 31 行和该技能的 `references/getting-started.md` 第 129 行仍在判级和路由步骤简写为“按 tier 选”。具体任务按执行适配和 08「日常选型」逐项覆盖。归档映射和首件中的固定提示不要求逐次举证。工具侧单独指定模型或 effort 无需回写路由卡。
- 确认点 2、推送、PR、必需 CI 和人工合并均未办理。并行变更整合前仍需核对共享路径及使用包版本。

## R1 历史记录

以下事实和原始 JSON 按修约前的版本保存。旧任务未完成，原活动回执见 `1f56c231` 的本文件。

### 基线与范围

- 2027-01-02 14:27:28 上海时间，以原请求 `4aa9b02e6d71` 在 `admin/aisoft-platform` 创建 [#509](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509)，站点 ID 2131。写前 272 张，开放 15、关闭 257。写后 273 张，同题唯一。独立读回 open、仅 needs-analysis、无评论。标题及正文逐字一致，正文 SHA-256 为 `eca47e31c8ae45f41549422a7136b12d227c4c8fa3431317ea3975daae0ae6d0`。
- 首改前重新取回受保护主线，`change_base` 为 `e5ad64d937eb381461e9fccb6ff15fa16990c6f5`。禁止直推和强推，必需检查为 `CI / verify (pull_request)`。同名远端分支不存在，站点 236 个 PR 中无本票匹配。专树 `issue-509-tool-model-choice` 自该起点创建，认领时分支与归属一致，工作树干净。
- 仓外 R1 四稿按清单逐份核对，清单 SHA-256 为 `983429518d5024f9925c304b26a82d5101dc1830353bd080c02f0e8a4acd2069`。#502、#503 已有独立工作树，声明范围与本票分别重叠 5、12 项，整合前按实际版本再核。
- 本次合同与治理使用 Codex。派件与本次运行记录均为 `gpt-6.3-astra`、`max`。Matt v1.3.1 固定快照与技能目录摘要相符，按平台适配核对分诊、Spec 和 Plan。未启动 T01。
- 复用立项前的观察。主线使用包 1.37.0 与既有消费样本 1.27.1 均在参数解析处拒绝两个新工具。现有适配将 provider 计入执行身份，型号和档位的真实值由调用方另核。旧版拒绝结果只能作对照。
- 既有本机目录显示 Antigravity 和 Cursor 都列出 Gemini Neon。Kimi 原生 CLI 可按别名选型，本机配置有七个别名。Orca 对 Kimi 的启动选型查询曾返回 `capability_unsupported`。目录、配置与已装入口不能证明实际运行。此项历史观察不再产生取证要求。

### 合同落位

- 2027-01-02，`aisoft classify 509` 文档预检 OK，`resolve-route 509 --provider codex` 命中 R3、D4，八键无差异。证据查询最初无法识别原表头“所需证据”，按模板改为“证据”后读出 6 项 NOT RUN、3 项任务 pending。6 条 AC、任务正文与依赖、36 条精确路径均与 R1 一致。
- [判级评论 27321](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509#issuecomment-27321) 已逐字读回。站点 `type/platform`、`complexity/complex` 经 `classify --verify 509` 读回 `projected`。先读回 `spec-drafting`，按 Ben 对本票 R1 的启动授权再读回 `approved`，Issue 仍开放且题文未变。确认点 2 尚未办理。

### 新会话接管和 T01 首件

- 站点只读核验 #509（2131）仍为 open、approved、type/platform、complexity/complex。判级评论 27321 与四份映射合同相符。原会话已停写且退出，同一派件链中只有本任务处于执行中。原树分支、治理提交和旧归属符合交接，接管前无脏文件或启动缓存。正式 `claim-worktree --takeover` 返回 `taken-over`，owner 与下列原始回执一致。没有重投影或修改其他工作树。
- 整票首改前起点见下方 `change_base`。合同 `9fd1bfc14dc813808ac7f785a47f2a2730fee7fc`、治理 `47f74e5ec565467b7a84622f1db88d5675c65df1` 逐笔单父。治理后首次只读解析和定向测试均复现 `unsupported provider mapping`。按 Plan 全局约束 2 先以 `fa824d01b751e3f99a082b96dc8764cb9c3a3dc8` 接通五工具解释器和 CLI，隔离核定资格。归档提交 `800e782a942e08b63cecc2119e6673b57e50e2e0` 只追加原件、清单和永久索引，档位映射 v2 摘要 `1201599ed3b426a371426fff210270bd996703aca7b3acf0e6cbbc3b7e6f8758`。历史测试 7 项通过，旧三工具八键、文档义务、续办、候选、下一票和资格反例均做了定向核验。旧审核策略不能借兼容复活。
- 此后才正式执行 `prepare-ticket 509 T01 --provider codex`。返回 prepared，三类起始改动均为空，首件回执字节摘要 `a4d9720c0b02cdcd902bca2163cd12a0d261cd7339406788ef8907bc41d87069`。本席实读源码 `skills/issue-session-flow` 及 Matt v1.3.1（37 项源快照和安装快照校验一致），使用 implement 并按平台适配做定向反例。Orca 同一任务和会话读回 Codex，派件准入为 `gpt-6.3-astra / max`，不外推为逐次推理服务端证明。
- 模板检查沿用前次记录，4 个副本 stale，另 2 个未核。本票不更新下游。


```json
{
  "change_base": "e5ad64d937eb381461e9fccb6ff15fa16990c6f5",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 509,
          "branch": "change/509-tool-model-choice",
          "owner": "orca_session_id:12f11412-d496-4366-b098-135c32762d9b",
          "worktree": "/private/tmp/issue-509-tool-model-choice",
          "provider": "codex",
          "plan_path": "docs/changes/509-tool-model-choice/plan-tool-model-choice-270102.md",
          "semantic_hash": "c6f3260bffe1e17807f299bcdcea704d68a17809ee2229b10031b421f99e7d5c"
        },
        "ticket": "T01",
        "ticket_base": "800e782a942e08b63cecc2119e6673b57e50e2e0",
        "raw_plan_sha256": "e382bda84979dd16e933f96834875992d2e7f0554d14d3d856bee21cc1898f84",
        "scope": [
          "docs/changes/509-tool-model-choice/summary-tool-model-choice-270102.md",
          "docs/changes/509-tool-model-choice/spec-tool-model-choice-270102.md",
          "docs/changes/509-tool-model-choice/plan-tool-model-choice-270102.md",
          "docs/changes/509-tool-model-choice/verification-tool-model-choice-270102.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "08-双工具共存与实施.md",
          "GLOSSARY.md",
          "skills/aisoft-platform/references/route-policy.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/project-align.md",
          "skills/issue-session-flow/SKILL.md",
          "templates/project/AGENTS.md",
          "templates/docs/changes/_template/summary.md",
          "codex/config/change-template-sync.json",
          "usage/CONTRACT.md",
          "usage/USER-GUIDE.md",
          "codex/runtime/aisoft_loop/route_policy.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/review_candidate.py",
          "codex/runtime/aisoft_loop/independent_acceptance.py",
          "codex/tools/usage-bundle.py",
          "codex/runtime/tests/test_route_policy.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "codex/runtime/tests/test_review_candidate.py",
          "codex/runtime/tests/test_independent_acceptance.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_policy_history.py",
          "codex/tests/test-usage-bundle.sh",
          "codex/tests/smoke.sh",
          "codex/policy-history/manifest.json",
          "codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/route-policy.md",
          "codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/tier-mapping.md",
          "usage/bundle.json"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/509/issue-509-41dd7a449f1a6e39-c6f3260bffe1e178.md",
        "scratch": ".superpowers/sdd/issue-509-41dd7a449f1a6e39-c6f3260bffe1e178",
        "policy_sha256": "476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "human-merge",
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
