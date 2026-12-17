---
issue: 466
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/466
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
depends_on: []
branch: change/466-agents-guidance
created: 2026-12-16
updated: 2026-12-16
---

# #466 第一阶段实施计划

## 全局约束与接口

- 整批 `change_base` 固定为 `e8db3f706bddff3abbacf7d7d648795b52c534e9`，确认点 1 前即写入 verification 唯一的 `aisoft-execution` 围栏。整批审查和 git_scope 核对从该点覆盖合同、G0、T01 至候选 HEAD，禁止以 T01 的 ticket_base 代替。只在本票 exact 分支单写者执行。先由 Claude Opus 5.5 xhigh 只读审方案，最多两轮，未决发现原样呈负责人。当前尚未批准。不得提前应用下列步骤。
- G0 由本票出方案的 Codex 写者在独立受控步骤执行。确认点 1 后仅将 summary 的状态推进为 approved，并按现行流程同步读回。执行顺序为独立治理步骤 G0、STOP、新会话接手、T01。G0 在首个开始回执之前进行，不是 Txx。
- 源码与包以本票映射 spec 的 git_scope 为界。禁止修改测试以适配候选。缺少权限、合同冲突、需扩大范围、同根因连续三次失败等按 03 §8 暂停。变更基线影响已审文字或票据身份时停下复核，禁止重写已发布历史。
- 仅审批后的本地源码变更。确认点 2 前不推送、不开 PR。无全局安装、实际项目采用或部署。提交唯一最终 PR 后仍需 required CI 和人工合并。

## 独立治理步骤 G0

1. 确认审批、分支、owner、HEAD、干净状态与两份原文。先在内存提取 spec 两段 markdown 围栏，核对每段以换行结束，原文与批准稿有差异。仅通过独立受控治理步骤将两段分别落到根文件及项目模板，禁止普通实现 worker 自改本次运行的治理指令。
2. 用 `git diff --check`、`wc -c AGENTS.md templates/project/AGENTS.md` 和字节比较核对 AC-1。对照 AC-2 各行，检查标题、smoke 既有关键字、旧名称和确认点。用 usage-bundle.py 的 extract_pointer、replace_pointer 在内存确认仅两节不同。实际提交前运行 `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`，预期只因新指针与最新发布包摘要不符而失败。意外通过或因其他原因失败均须查明。
3. 仅两份治理文件单独提交，交出完整 HEAD、分支和待办后 STOP。不得继续 T01。新会话重读生效规则、合同和 G0 diff，核对干净状态、分支与 HEAD，再以新会话身份 `claim-worktree --takeover` 并确认 owner。原批准持续有效。G0 的真实命令、结果与交接由接手方据交接记录归档，证据缺失不得补写通过。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 两份指令的验收、使用发布包、独立审查和交付证据 | - | in-progress |

## T01：验证已交接的指令并形成可审查的发布包

- **交付/范围**：G0 已完成交接后，按 Codex `$implement #466 T01` 和 execution-adapter 记录本票 ticket_base 和开始回执，读回并核对既有 change_base。仅追加 usage/bundle.json 的下一 patch（基线 1.27.0，预计 1.27.1），归档验证和审查，不修改 G0 文件。用 `bash codex/tools/usage-bundle.sh --release <版本> --today <实施日> --compatibility patch --notes '精简项目常驻指针，保留原有路由和确认点'`。发布历史或版本已变时先复核基线与范围。
- **blocked_by**：无
- **AC**：AC-1、AC-2、AC-3、AC-4、AC-5、AC-6
- **接口/约束**：沿用全局约束。按 spec 情景逐条验收 G0。使用隔离临时目录和本地 Git fixture 测试，禁止指向真实项目。实现与审查会话身份独立。
- **验证**：
  - 对 G0 的两份实际文件与 spec 围栏做字节比对。核对 `git diff --name-only e8db3f706bddff3abbacf7d7d648795b52c534e9 HEAD` 及所有未提交内容，检查 `git diff --check e8db3f706bddff3abbacf7d7d648795b52c534e9`。
  - `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`，`bash codex/tools/usage-bundle.sh --build <空目录>`。逐项比较历史、成员清单和相邻发布条目，只有 pointer-sections 的源内容摘要应改变。核查导出指针与本票模板相同。
  - `bash codex/tests/test-usage-bundle.sh` 与 `bash codex/tests/test-project-check.sh`。另将 `git archive <change_base>` 解至独立空目录，调用 `bash codex/tools/usage-bundle.sh --platform-root <基线目录> --build <旧包空目录>`。以旧包 project 子目录作临时项目，保留旧 lock，加可辨识的自定义项目事实，初始化本地临时 Git 并提交。用新平台的 `--project-status` 核对旧 pin 和旧指针仍为 PASS（可有落后 NOTE），再 `bash codex/tools/usage-bundle.sh --adopt <干净临时项目>`，核对前两节更新、前缀及尾部自定义事实字节不变。临时篡改指针后 `--project-status <临时项目>` 应报 pointer-sections GAP。另用无锁旧指针副本核对 platform-pin 和 pointer-sections 两项 GAP。按输出行判断，不以退出码代替。
  - `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime`，`bash codex/tests/smoke.sh`，`codex/tools/aisoft check-change-documents`，`codex/tools/aisoft classify 466`，按授权投影后 `codex/tools/aisoft classify --verify 466`。
  - 测试通过后本地提交，固定候选 HEAD，检查遗漏和两轴审查，再核对整个 change_base 到候选。由另一方 Claude 审实际候选，失败后修复重审，第 3 轮仍 FAIL 交负责人。PASS 后只提交 verification 和审查索引本票行，由原审查会话核对记录提交，结论写入确认点 2 候选与 Issue，不循环改记录。
- **Expected**：G0 与批准稿一致，反例按预期被拒，正例、全量测试、文档与范围核对通过，投影读回 projected，审查有实际模型、强度、任务、BASE/HEAD 和处置依据。由 issue-session-flow 整理确认点 2 候选，停在 AWAITING_PR_CONFIRMATION。
- **停止条件**：需再改治理正文、重写发布历史、测试不可靠、需要真实项目写入、无法完成交接或独立审查时停止并说明，其他按全局约束。

## Expected touch points

- G0 只涉及 `AGENTS.md` 与 `templates/project/AGENTS.md`。
- T01 涉及 `usage/bundle.json`、映射 plan 的进度与证据、verification、`docs/governance/review-evidence-index.md`。summary 仅在原合同规定的时间更新。spec 批准后冻结。

## 测试与验收映射

| AC | 验证 |
|---|---|
| AC-1 | G0 逐字比对与 T01 再验、smoke |
| AC-2 | G0 情景核查与 T01 全量单测 |
| AC-3 | T01 隔离采用和有锁、无锁漂移反例 |
| AC-4 | G0 未发布反例与 T01 包验证 |
| AC-5 | T01 核实交接、范围、全量验证及判级 |
| AC-6 | T01 核对方案审查、整批候选审查和记录 |

## 执行证据

<!-- execution-evidence:start -->
2026-12-16 已获确认点 1。G0 独立提交 `861244af0e9693b3bce5d9ed5f3e3bbeb40638e6` 后停写，新会话完成交接并取得 T01 开始回执。整批仍从 `e8db3f706bddff3abbacf7d7d648795b52c534e9` 起算。
图中状态记录发起候选审查时的进度。T01 包含 AC-6，送审前不预记完成。按 03 §7，审查通过后只在映射 verification 和索引登记，最终记录核对见 Issue 与确认点 2 候选。
<!-- execution-evidence:end -->

## 数据库迁移

无。

## 部署与回滚

无部署。回滚按 spec 保留发布历史，以新版本恢复。
