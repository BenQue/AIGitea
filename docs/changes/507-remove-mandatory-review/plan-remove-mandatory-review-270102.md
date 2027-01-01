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
branch: change/507-remove-mandatory-review
created: 2027-01-02
updated: 2027-01-02
---

# #507 实施计划

## 全局约束与接口

先提交已批准的本票合同。治理提交 G0 独立处理 Spec 授权的治理文本、技能、模板及对应检查，含 AGENTS.md。目标路由原文摘要 `b275c3555fb938da04ab960d6f850c936d21116369964e1a4ecd9920c65019ef`。提交后停止写入。新 Codex 会话重读合同、治理差异和当前规则，核对唯一工作树、接管与前任停写，向本总控报告版本、验证和阻断。只读回本票所需差异和结果。

路由表与解释器须成对生效。参照 #486，先由接手者适配新表、角色校验并更新相应测试，独立提交后追加策略历史，保存真实源提交与解释器摘要。中间版本不得发布。路由重算与历史检查通过后登记 T01。整票起点保持首改前主线不变。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 无强制模型审查的完整候选路径和可验证使用包 | 无 | in-progress |

## T01：无需外部模型即可开发、验证和准备候选

- **交付/范围**：按全局约束，验证受支持入口的新路由和历史读取，取消候选包自动要求审查轴，替换只为审核条款设立的断言，保留实际功能测试，生成本地使用包增量。
- **blocked_by**：无
- **AC**：AC-1–AC-5
- **接口/约束**：保留已有业务验收、权限、CI、提交确认与部署控制。未运行的审核不填通过，不强制第三方收件。不得跨仓修改。
- **验证**：运行 `git diff --check`、`bash -n codex/tests/smoke.sh`、`shellcheck codex/tests/smoke.sh`、`bash codex/tools/change-template-sync.sh --verify-digest`、`PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime`、`bash codex/tools/aisoft check-change-documents`、`bash codex/tests/smoke.sh`。
- **Expected**：命令退出零，正常准备候选没有派审或回执前置。反例被对应保护拒绝。结果只代表本地源码与候选包。
- **停止条件**：范围或合同冲突、风险控制缺失、不可恢复的外部阻断或同因连续失败三次按 03 §8 处理。

## Expected touch points

治理、文档、路由、候选、回归和使用包限本票 Spec 中列出的文件。上游 Matt 原版、安装目录及旧快照保留。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | 路由矩阵比较改前与改后，核 full+reverse-proof、confirm 及 skills |
| AC-2 | 角色省略、两键、四键和错误值正反例，文档预检 |
| AC-3 | 历史回执、固定 HEAD 候选、越界与错版反例 |
| AC-4 | 逐项核对生效规则、实际候选、同步模板，核保留的安全与验收负例 |
| AC-5 | 全量单测、模板摘要、策略历史、使用包与 smoke |

## 执行证据

<!-- execution-evidence:start -->
T01 在 `c54fed06ad03c44813afea8eed1a1424334be822` 完成七项本地检查。AC-4 有待决范围，尚未完成 T01。[验证记录](verification-remove-mandatory-review-270102.md)保留原始回执、反例、固定候选及未运行项。
<!-- execution-evidence:end -->

## 部署与回滚

无部署。出现不兼容时停止采用并保留上一个有效包。
