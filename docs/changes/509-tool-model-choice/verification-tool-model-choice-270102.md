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
status: pending
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 验证方案与证据边界

## 基线与范围

- 2027-01-02 14:27:28 上海时间，以原请求 `4aa9b02e6d71` 在 `admin/aisoft-platform` 创建 [#509](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509)，站点 ID 2131。写前 272 张，开放 15、关闭 257。写后 273 张，同题唯一。独立读回 open、仅 needs-analysis、无评论。标题及正文逐字一致，正文 SHA-256 为 `eca47e31c8ae45f41549422a7136b12d227c4c8fa3431317ea3975daae0ae6d0`。
- 首改前重新取回受保护主线，`change_base` 为 `e5ad64d937eb381461e9fccb6ff15fa16990c6f5`。禁止直推和强推，必需检查为 `CI / verify (pull_request)`。同名远端分支不存在，站点 236 个 PR 中无本票匹配。专树 `issue-509-tool-model-choice` 自该起点创建，认领时分支与归属一致，工作树干净。
- 仓外 R1 四稿按清单逐份核对，清单 SHA-256 为 `983429518d5024f9925c304b26a82d5101dc1830353bd080c02f0e8a4acd2069`。#502、#503 已有独立工作树，声明范围与本票分别重叠 5、12 项，整合前按实际版本再核。
- 本次合同与治理使用 Codex。派件与本次运行记录均为 `gpt-6.3-astra`、`max`。Matt v1.3.1 固定快照与技能目录摘要相符，按平台适配核对分诊、Spec 和 Plan。未启动 T01。
- 复用立项前的观察。主线使用包 1.37.0 与既有消费样本 1.27.1 均在参数解析处拒绝两个新工具。现有适配将 provider 计入执行身份，型号和档位的真实值由调用方另核。旧版拒绝结果只能作对照。
- 既有本机目录显示 Antigravity 和 Cursor 都列出 Gemini Neon。Kimi 原生 CLI 可按别名选型，本机配置有七个别名。Orca 对 Kimi 的启动选型查询曾返回 `capability_unsupported`。目录、配置与已装入口不能证明实际运行。临用须按当前能力读回。

## 合同落位

- 2027-01-02，`aisoft classify 509` 文档预检 OK，`resolve-route 509 --provider codex` 命中 R3、D4，八键无差异。证据查询最初无法识别原表头“所需证据”，按模板改为“证据”后读出 6 项 NOT RUN、3 项任务 pending。6 条 AC、任务正文与依赖、36 条精确路径均与 R1 一致。
- [判级评论 27321](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509#issuecomment-27321) 已逐字读回。站点 `type/platform`、`complexity/complex` 经 `classify --verify 509` 读回 `projected`。先读回 `spec-drafting`，按 Ben 对本票 R1 的启动授权再读回 `approved`，Issue 仍开放且题文未变。确认点 2 尚未办理。

## 新会话接管和 T01 首件

- 站点只读核验 #509（2131）仍为 open、approved、type/platform、complexity/complex。判级评论 27321 与四份映射合同相符。原会话已停写且退出，同一派件链中只有本任务处于执行中。原树分支、治理提交和旧归属符合交接，接管前无脏文件或启动缓存。正式 `claim-worktree --takeover` 返回 `taken-over`，owner 与下列原始回执一致。没有重投影或修改其他工作树。
- 整票首改前起点见下方 `change_base`。合同 `9fd1bfc14dc813808ac7f785a47f2a2730fee7fc`、治理 `47f74e5ec565467b7a84622f1db88d5675c65df1` 逐笔单父。治理后首次只读解析和定向测试均复现 `unsupported provider mapping`。按 Plan 全局约束 2 先以 `fa824d01b751e3f99a082b96dc8764cb9c3a3dc8` 接通五工具解释器和 CLI，隔离核定资格。归档提交 `800e782a942e08b63cecc2119e6673b57e50e2e0` 只追加原件、清单和永久索引，档位映射 v2 摘要 `1201599ed3b426a371426fff210270bd996703aca7b3acf0e6cbbc3b7e6f8758`。历史测试 7 项通过，旧三工具八键、文档义务、续办、候选、下一票和资格反例均做了定向核验。旧审核策略不能借兼容复活。
- 此后才正式执行 `prepare-ticket 509 T01 --provider codex`。返回 prepared，三类起始改动均为空，首件回执字节摘要 `a4d9720c0b02cdcd902bca2163cd12a0d261cd7339406788ef8907bc41d87069`。本席实读源码 `skills/issue-session-flow` 及 Matt v1.3.1（37 项源快照和安装快照校验一致），使用 implement 并按平台适配做定向反例。Orca 同一任务和会话读回 Codex，派件准入为 `gpt-6.3-astra / max`，不外推为逐次推理服务端证明。
- 模板检查沿用前次记录，4 个副本 stale，另 2 个未核。本票不更新下游。

```aisoft-execution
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

## 验证方法

**下表是计划，执行结论另列。** 不用真实项目资料做模型试跑。获准后用相同非敏感小任务检查结果。对真实工具只记录必要标识、实际设置与结果，屏蔽私件、会话正文和凭据。

| 项 | 获准后的操作 | 可观察结果 |
|---|---|---|
| V1 同一工具换模型或档位 | 让同一任务在调用之间从 Cursor 的 Grok 切到允许的 GPT，再改受支持档位。用未写入平台源码的兼容新型号做目录变化对照 | 实值随选择变化。只观察切换边界，期间无产品改动。切换前后的任务、原始开工记录、分支 HEAD、工作区差异、写者及 PR 数保持不变。无需额外许可流程 |
| V2 指定工具、续办和交接 | 在同样允许 Gemini 的两个工具中指定 Antigravity 的 gemini-4-neon / high，原席续办。另组仅改变工具，检查新选择。试错工具、档位不符、无实值、旧席并写和合法接替 | 有效请求在目标工具执行，实值与当次请求一致。明确指定不被偏好覆盖。未证明或被禁用时写入为零，其他工具收件为零。后任须持有效归属，旧席不得复用原回执写入 |
| V3 Kimi | 先检查目标入口的选择、续办及读回能力。分别验证明确指定的原生成功样本和不支持、不可核、错档样本 | 拒绝项给出可操作原因，不自动改工具。合成成功和真实成功分列。缺真实正例时 AC-4 保持未完成 |
| V4 兼容和安全 | 历史回执恢复、下个任务、候选、旧 pin、旧权限拒绝、独立验收回避和新包隔离导出。新开发工具尝试充当未获准的核定方 | 旧记录原义可核。活动表和档位归档按原文匹配，技能实际可用。新工具无额外审核、验收、凭据或写库权限。错误归属、越界及资料未获准的场景拒绝 |
| V5 正式交付 | 确认点 2 前只核本地候选和交付流程的隔离样本。获准后分步核第一次 pushed_head、唯一 PR、必要的回填和第二次 pushed_head、最终远端 HEAD 与 CI。人工合并后另核主线 | 缺回执先对账，禁止盲目重复操作。以最终 SHA 对应的实际 CI 为准。普通模型切换不会触发此流程 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | V1 切换前后对照 |
| AC-2 | NOT RUN | V1、V2 实际入口和请求的对应关系 |
| AC-3 | NOT RUN | V2、V3 单写者与原始回执 |
| AC-4 | NOT RUN | V3 原生成功和拒绝分列 |
| AC-5 | NOT RUN | V2、V4 兼容、安全和权限拒绝 |
| AC-6 | NOT RUN | V4、V5 候选、正式交付和采用分阶段记录 |

## 部署验收

本票不授权安装、项目采用、升级或部署。后续记录按源码、本机安装、实际运行、项目锁定版和现场环境分列。旧项目不会因平台主线前进自动获得新能力。

## 遗留风险与未完成项

目标工具实跑、技能安装、产品测试、推送、PR 和 CI 均为 NOT RUN。现有交付入口丢失推送回执的问题由 #464 跟踪，本票不替代该修复。若本次正式交付无法读回，停在相应步骤并对账。独立审核和新批准流程都不作为本票换型条件。
