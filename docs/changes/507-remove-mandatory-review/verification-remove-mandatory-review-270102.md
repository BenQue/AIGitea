---
issue: 507
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/507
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
  - ci-change
depends_on: []
status: in-progress
branch: change/507-remove-mandatory-review
created: 2027-01-02
updated: 2027-01-02
---

# #507 验证

## 基线与范围

本地与受控取回的主线起点均为 `34239b8c60dec0394aed29e2bf3f88e3ab454219`。原始路由摘要 `69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c`。#379 的固定审核由 smoke 断言，#408 扩展留证，#427、#460 和 #462 分别影响候选、角色与审查节奏。

## 接管与执行起点

合同 `c439f0d196e2d5e3f3b5af2f507e94f5503fa728`，独立治理提交 `bbf17eecbe06b431bc12aed4871c89ffe8d30ea9`。Ben 已批准合同、治理交接和本地实施验证。前任停写，接手者重读原树、四稿与治理差异，核对分支和干净 G0，接管返回 `taken-over`，owner 与本席相符，已向原调度报告。配置 `model=gpt-6.3-astra effort=max`，按本树的 `aisoft-matt-workflow`、`issue-session-flow` 和 Matt v1.3.1 的 `implement`、`tdd` 执行。

解释器来源 `f6fcc422019b95d013637d27ba35cc51abf2849f`。在 `10d317dec378e0ceb98d7dfd86927fe98f84ab87` 归档原文和两个解释器的来源摘要后，路由与历史 37 项通过。实际 `classify --verify 507` 读回 platform、complex、projected，`prepare-ticket 507 T01 --provider codex` 对实名写者、已批准 Issue 及映射合同校验后返回 `prepared`。下面是原始开始回执及整票起点。

```aisoft-execution
{
  "change_base": "34239b8c60dec0394aed29e2bf3f88e3ab454219",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 507,
          "branch": "change/507-remove-mandatory-review",
          "owner": "orca_session_id:73a526c5-49a1-4a26-8e44-b0783855b50a",
          "worktree": "/private/tmp/issue-507-remove-mandatory-review",
          "provider": "codex",
          "plan_path": "docs/changes/507-remove-mandatory-review/plan-remove-mandatory-review-270102.md",
          "semantic_hash": "92ed03a2cb3ad8600f6ff9038bd9754fb77f1ba1722aaedd8fe7a4d517d59679"
        },
        "ticket": "T01",
        "ticket_base": "10d317dec378e0ceb98d7dfd86927fe98f84ab87",
        "raw_plan_sha256": "4c5c1aa2db2d94dc6f91955167cbd6ef50f83256c3185beec5f01659406617c1",
        "scope": [
          "docs/changes/507-remove-mandatory-review/summary-remove-mandatory-review-270102.md",
          "docs/changes/507-remove-mandatory-review/spec-remove-mandatory-review-270102.md",
          "docs/changes/507-remove-mandatory-review/plan-remove-mandatory-review-270102.md",
          "docs/changes/507-remove-mandatory-review/verification-remove-mandatory-review-270102.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "08-双工具共存与实施.md",
          "AGENTS.md",
          "GLOSSARY.md",
          "README.md",
          "docs/adr/0001-platform-boundary.md",
          "docs/adr/0002-deterministic-development-flow.md",
          "docs/adr/0004-model-selection-separation.md",
          "docs/agents/issue-tracker.md",
          "docs/governance/review-evidence-index.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-platform/references/route-policy.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/greenfield-planning.md",
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/issue-session-flow/SKILL.md",
          "skills/gitea-implement-change/SKILL.md",
          "templates/docs/agents/issue-tracker.md",
          "templates/docs/changes/_template/summary.md",
          "templates/docs/changes/_template/plan.md",
          "templates/docs/changes/_template/verification.md",
          "usage/USER-GUIDE.md",
          "usage/CONTRACT.md",
          "codex/tests/smoke.sh",
          "codex/config/change-template-sync.json",
          "codex/runtime/aisoft_loop/route_policy.py",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/review_candidate.py",
          "codex/runtime/tests/test_route_policy.py",
          "codex/runtime/tests/test_session_contract.py",
          "codex/runtime/tests/test_review_candidate.py",
          "codex/runtime/tests/test_contract.py",
          "codex/runtime/tests/test_policy_history.py",
          "codex/runtime/tests/test_change_control.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "codex/runtime/tests/test_acceptance_evidence.py",
          "codex/runtime/tests/test_required_documents.py",
          "codex/runtime/tests/test_classification.py",
          "codex/runtime/tests/independent_acceptance_fixture.py",
          "codex/runtime/tests/project_source_fixture.py",
          "codex/policy-history/manifest.json",
          "codex/policy-history/b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef/route-policy.md",
          "usage/bundle.json"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/507/issue-507-17962f0568d48867-92ed03a2cb3ad860.md",
        "scratch": ".superpowers/sdd/issue-507-17962f0568d48867-92ed03a2cb3ad860",
        "policy_sha256": "b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef",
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
  },
  "scope_amendments": [
    {
      "from_scope": [
        "docs/changes/507-remove-mandatory-review/summary-remove-mandatory-review-270102.md",
        "docs/changes/507-remove-mandatory-review/spec-remove-mandatory-review-270102.md",
        "docs/changes/507-remove-mandatory-review/plan-remove-mandatory-review-270102.md",
        "docs/changes/507-remove-mandatory-review/verification-remove-mandatory-review-270102.md",
        "03-Issue-Spec-Plan与单闸门开发流程.md",
        "04-Agent编排与定时任务.md",
        "08-双工具共存与实施.md",
        "AGENTS.md",
        "GLOSSARY.md",
        "README.md",
        "docs/adr/0001-platform-boundary.md",
        "docs/adr/0002-deterministic-development-flow.md",
        "docs/adr/0004-model-selection-separation.md",
        "docs/agents/issue-tracker.md",
        "docs/governance/review-evidence-index.md",
        "skills/aisoft-platform/SKILL.md",
        "skills/aisoft-platform/references/route-policy.md",
        "skills/aisoft-platform/references/execution-adapter.md",
        "skills/aisoft-platform/references/greenfield-planning.md",
        "skills/aisoft-matt-workflow/SKILL.md",
        "skills/issue-session-flow/SKILL.md",
        "skills/gitea-implement-change/SKILL.md",
        "templates/docs/agents/issue-tracker.md",
        "templates/docs/changes/_template/summary.md",
        "templates/docs/changes/_template/plan.md",
        "templates/docs/changes/_template/verification.md",
        "usage/USER-GUIDE.md",
        "usage/CONTRACT.md",
        "codex/tests/smoke.sh",
        "codex/config/change-template-sync.json",
        "codex/runtime/aisoft_loop/route_policy.py",
        "codex/runtime/aisoft_loop/contract.py",
        "codex/runtime/aisoft_loop/review_candidate.py",
        "codex/runtime/tests/test_route_policy.py",
        "codex/runtime/tests/test_session_contract.py",
        "codex/runtime/tests/test_review_candidate.py",
        "codex/runtime/tests/test_contract.py",
        "codex/runtime/tests/test_policy_history.py",
        "codex/runtime/tests/test_change_control.py",
        "codex/runtime/tests/test_ticket_execution.py",
        "codex/runtime/tests/test_acceptance_evidence.py",
        "codex/runtime/tests/test_required_documents.py",
        "codex/runtime/tests/test_classification.py",
        "codex/runtime/tests/independent_acceptance_fixture.py",
        "codex/runtime/tests/project_source_fixture.py",
        "codex/policy-history/manifest.json",
        "codex/policy-history/b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef/route-policy.md",
        "usage/bundle.json"
      ],
      "to_scope": [
        "docs/changes/507-remove-mandatory-review/summary-remove-mandatory-review-270102.md",
        "docs/changes/507-remove-mandatory-review/spec-remove-mandatory-review-270102.md",
        "docs/changes/507-remove-mandatory-review/plan-remove-mandatory-review-270102.md",
        "docs/changes/507-remove-mandatory-review/verification-remove-mandatory-review-270102.md",
        "03-Issue-Spec-Plan与单闸门开发流程.md",
        "04-Agent编排与定时任务.md",
        "08-双工具共存与实施.md",
        "AGENTS.md",
        "GLOSSARY.md",
        "README.md",
        "docs/adr/0001-platform-boundary.md",
        "docs/adr/0002-deterministic-development-flow.md",
        "docs/adr/0004-model-selection-separation.md",
        "docs/agents/issue-tracker.md",
        "docs/governance/review-evidence-index.md",
        "skills/aisoft-platform/SKILL.md",
        "skills/aisoft-platform/references/route-policy.md",
        "skills/aisoft-platform/references/execution-adapter.md",
        "skills/aisoft-platform/references/greenfield-planning.md",
        "skills/aisoft-matt-workflow/SKILL.md",
        "skills/issue-session-flow/SKILL.md",
        "skills/gitea-implement-change/SKILL.md",
        "templates/docs/agents/issue-tracker.md",
        "templates/docs/changes/_template/summary.md",
        "templates/docs/changes/_template/plan.md",
        "templates/docs/changes/_template/verification.md",
        "usage/USER-GUIDE.md",
        "usage/CONTRACT.md",
        "codex/tests/smoke.sh",
        "codex/config/change-template-sync.json",
        "codex/runtime/aisoft_loop/route_policy.py",
        "codex/runtime/aisoft_loop/contract.py",
        "codex/runtime/aisoft_loop/review_candidate.py",
        "codex/runtime/tests/test_route_policy.py",
        "codex/runtime/tests/test_session_contract.py",
        "codex/runtime/tests/test_review_candidate.py",
        "codex/runtime/tests/test_contract.py",
        "codex/runtime/tests/test_policy_history.py",
        "codex/runtime/tests/test_change_control.py",
        "codex/runtime/tests/test_ticket_execution.py",
        "codex/runtime/tests/test_acceptance_evidence.py",
        "codex/runtime/tests/test_required_documents.py",
        "codex/runtime/tests/test_classification.py",
        "codex/runtime/tests/independent_acceptance_fixture.py",
        "codex/runtime/tests/project_source_fixture.py",
        "codex/policy-history/manifest.json",
        "codex/policy-history/b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef/route-policy.md",
        "usage/bundle.json",
        "docs/governance/remediation-roadmap.md",
        "templates/project/AGENTS.md"
      ],
      "authorization": "2027-01-02 Ben 在总控原对话批准「批准这两份文件随 #507 修正，仍止于 PR 前（推荐）」。仅改 docs/governance/remediation-roadmap.md 第 14 行与 templates/project/AGENTS.md 第 21 行的审核前置表述，并刷新本地候选使用包。合并增补一次，保留首次开工回执。"
    }
  ]
}
```

## 执行结果

2027-01-02 确认点 1 前四稿清单 `3de319facda4`。文档预检 OK，change-documents 和 change-pr-url 通过。启动时按维护入口读回 platform、complex 均 projected，原 Issue 题文未变，spec-drafting 和 approved 两次状态均已读回。

本票已确认合同、治理交接和实施验证，止于推送和 PR 前。原路由实测，生产平台命中 R3 或 R3/S1，分别要求 cross-provider 和 cross-provider+security。生产项目 R3/P1 强加 code-review。平台两键角色报 rule 2，四键无审核人报 rule 7。开发项目 R2/C1 不自动逐票审查，另有阶段审核文字要求。

### 实施与反例

- 在 G0 用旧解释器重算路由，报 `unsupported route policy row/rule order`。两键角色也被旧规则 2 拒绝。完成解释器适配后，路由、合同、文档、判级、阶段与任务等 169 项通过。新策略的 `route_policy.py` 和 `contract.py` 摘要分别为 `910f4070b41c3e8e7edb76f7d36e0e355aad4ed94074d2029f2dd8ee89d8bad5`、`5ed6ff01b4045a719f5f276181ebaa92b74d360fc0fa01e1cffd0147edbcce40`。原合同闭集已能读旧卡，无须改合同解释器。
- 候选回归先观察到生产入口仍生成 `['Standards', 'Spec']`。在 `e15d5b1b` 去掉自动审查轴并调整相应测试，路由、策略历史、会话、候选和执行 137 项通过。`62e78e35` 修正 08 的三处说法，复验会话及策略历史 33 项通过。
- 45 项反例与归属检查首轮有 3 项因沙箱内临时 Git 记录库不可用报 `RecordsUnavailable`。相同测试在沙箱外使用隔离记录库重跑，45 项通过。验证涵盖越权路径、伪造起点、替写、写者变更、错版业务事实、失败冒充通过、必需 CI 由绿转红、缺少验证文档及缺少完成证据。独立业务验收、数据保护、权限、分支保护和 CI 配置未更改。
- 整票起点、策略历史和开工回执分别核对。已有 45 张路由卡可读，含 32 张显式 provider 卡与 13 张旧格式卡。逐一核对 32 张显式卡的执行结果，25 张原为 `cross-provider`，6 张原为 `cross-provider+security`，1 张原为 `human-merge`。旧值可在差异中查看，#486 的显式 effort 保持不变。22 份历史文档中的 48 份开始回执、39 份完成记录可解析。旧索引表 66 行与基线一致。
- 对 `c54fed06` 传入上一个版本 `6af21a49786a6b89408a869755b28267e2c1836c`，`review-candidate` 退出 2，要求当前完整 HEAD。隔离测试另外拒绝范围外提交、空差异、遗漏的暂存、未暂存及未跟踪文件、无归档依据的忽略结果、过期回执和篡改的候选摘要。

### 本地验证版本

**c54fed06ad03c44813afea8eed1a1424334be822**，分支 `change/507-remove-mandatory-review`，macOS、Python 3.14.4、Apple Git 2.54.0、ShellCheck 0.11.0。本轮按原合同的 48 个路径验证。

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check` | PASS | 退出 0。工作树干净，另查整票 change_base..HEAD 无空白错误。 |
| `bash -n codex/tests/smoke.sh` | PASS | 退出 0。smoke 脚本语法通过。 |
| `shellcheck codex/tests/smoke.sh` | PASS | ShellCheck 0.11.0 退出 0，无告警。 |
| `bash codex/tools/change-template-sync.sh --verify-digest` | PASS | 退出 0。模板摘要为 cca74124e4c0597798dd2c57a92e136e93069d5dc30fdb676cbe669101b8d026。 |
| `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime` | PASS | Python 3.14.4 退出 0。Ran 1544 tests in 1271.925s，OK。 |
| `bash codex/tools/aisoft check-change-documents` | PASS | 退出 0。change-documents 和 change-pr-url 均通过，changes=229 pass=2 gap=0。 |
| `bash codex/tests/smoke.sh` | PASS | 退出 0。unit tests: 1544 of 1544 ran and passed, name by name。Codex platform static smoke checks passed. |

本地分支没有配置上游，smoke 的安装器夹具提示未核验上游时效。删除两条仅核对审查文本的 grep 后，smoke 提示固定文本计数为 78，低于原基线 80。范围外的 `codex/tests/smoke-pin-baseline.json` 未改动。

`bash codex/tools/aisoft review-candidate 507 T01 --head c54fed06ad03c44813afea8eed1a1424334be822` 覆盖整票 8 个线性提交、39 个路径，工作树干净。候选摘要 `398b922fc12331d9ad21688dbc5461d957b5bc0787510f4c7a77ca084150fa3d`。机械检查 PASS，`review_axes: []`，`semantic_scope_review` 和 `review_verdict` 均为 `NOT REVIEWED`，编辑器未保存内容为 `UNKNOWN`。Plan 状态和本记录提交后须重取最终 HEAD 的候选。

`bash codex/tools/usage-bundle.sh --verify --baseline-ref 34239b8c60dec0394aed29e2bf3f88e3ab454219` 通过。保留全部 46 个已发布版本，本地新增兼容的 minor 候选 `1.37.0`，111 个成员中 12 项内容更新，摘要 `sha256:7142cda12f0d849ddcadde7fb84a17a1e9090616c6d42568bfbe01ddca19bd8e`。以 `--build` 导出到隔离目录，`aisoft version` 的 `source_sha` 等于上述验证版本，三个入口的策略原文均与归档一致。使用导出的 CLI 和临时项目合同，生产、开发各 3 组新路由以及生产的 3 组旧 P1 卡均符合预期。旧卡的审查技能在差异中可见，执行不加载该技能。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | 以整票基线解释器和原策略对比 120 组新旧路由，含三入口、两阶段、两仓库类型和十种判级输入。除审核字段、技能及 S1/P1 外，其他路由值及文档义务一致。另对全部 15 个高风险标记核对 180 组，生产 90 组保留 D4、full+reverse-proof 和两次确认，开发 90 组保留 D2、full 和一次确认。 |
| AC-2 | PASS | 本票省略角色。实际 Git 夹具用两键同方、四键无审核人分别准备候选。合法同方四键通过，未知工具、缺键、额外键、实现方不符、未声明的技能差异及缺少必需文档均被拒绝。 |
| AC-3 | PASS | 历史卡、开工与完成证据可读，旧值有差异记录。固定候选保留两段范围和干净状态校验。错版、越界、遗漏与旧回执反例见上。没有自动派审或审核通过结论。 |
| AC-4 | PARTIAL | 已核 03、08、ADR、技能、变更模板和 smoke。08 的两处审核旧说法已更正。范围外的路线图第 14 行和项目 AGENTS 模板第 21 行仍保留强制审查要求，后者随导出包分发。 |
| AC-5 | PASS | 模板摘要、策略来源与历史、使用包核验通过。全量单测 1544 项通过，smoke 按名称核对同一组 1544 项并完整通过，两次运行不重复计数。 |

## 遗留风险与未完成项

在 `e431b8f8` 记录原范围验证时，AC-4 的两处文字尚未获准修改，T01 保持进行中。随后 Ben 批准合并增补，依据与完整路径见上方 `scope_amendments`。首次回执、整票起点与 T01 起点保持不变。

本次结果仅覆盖本地源码、隔离夹具和导出包。未运行外部模型审核。未推送、未建 PR，`CI / verify (pull_request)` 与主线检查尚未运行。未合并、安装、采用、部署或执行线上回滚。既有采用端仍按其锁定版本运行。若发现不兼容，停止采用新包，保留上一个有效版本。
