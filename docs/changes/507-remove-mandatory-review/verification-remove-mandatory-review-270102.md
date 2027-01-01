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
status: pending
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
  }
}
```

## 执行结果

2027-01-02 确认点 1 前四稿清单 `3de319facda4`。文档预检 OK，change-documents 和 change-pr-url 通过。启动时按维护入口读回 platform、complex 均 projected，原 Issue 题文未变，spec-drafting 和 approved 两次状态均已读回。

本票已确认合同、治理交接和实施验证，止于推送和 PR 前。原路由实测，生产平台命中 R3 或 R3/S1，分别要求 cross-provider 和 cross-provider+security。生产项目 R3/P1 强加 code-review。平台两键角色报 rule 2，四键无审核人报 rule 7。开发项目 R2/C1 不自动逐票审查，另有阶段审核文字要求。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 待核 | 路由与安全验证 |
| AC-2 | 待核 | 角色及无效合同 |
| AC-3 | 待核 | 候选及兼容性 |
| AC-4 | 待核 | 当前指引、流程和保护 |
| AC-5 | 待核 | 回归及发布包 |

## 遗留风险与未完成项

完整回归、使用包与固定候选待核。尚未推送、建 PR、安装、采用或部署。
