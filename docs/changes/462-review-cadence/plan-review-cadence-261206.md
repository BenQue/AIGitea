---
issue: 462
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462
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
  - shared-core
depends_on:
  - 460
branch: change/462-review-cadence
created: 2026-12-06
updated: 2026-12-06
---

# 代码审查按风险分档 · 实施计划

## 全局约束与接口

- 合同以映射 spec 为准。负责人 2026-12-06 在确认点 1 批准并选 B，spec「未决问题」为无；轮次上限与记录核对写为 spec 决策 13 与 AC-10，在 G0 一并应用。
- 前置 #460 已于 2026-12-06 合并（PR #463）。合同提交已 rebase 到 broker `git.fetch.main` 读回的 `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`，change_base 以它为准，见 spec「授权与基线」与 verification「执行记录」围栏。首张开始回执之前 `origin/main` 再前进时，可以把从未推送的分支再 rebase 并同步这几处、重跑文档预检；首张开始回执之后不再集成 `main`，需要集成就停下升级。对齐 #460 文字只需改引用与措辞的在合同内完成；需要改 #460 已定决定或本票已批准决定的，停下交负责人。
- 实现 provider 为 claude。治理步骤 G0 按本计划执行；T01、T02 的入口是 superpowers `executing-plans`，完成核验 `verification-before-completion`。Txx 是唯一任务合同；G0 不是票，不生成开始回执。
- 顺序：确认点 1 → #460 合并 → 重放到新 `main`（已完成）→ G0 → STOP → 交接 → T01 → T02。路由表文件的字节 SHA256 写进开始回执，所以路由表与全部治理文字只在 G0 改，T01、T02 都不再改；需要改就停下升级。
- 写者与交接：确认点 1 之前与 G0 的写者是本线程的 Claude Code 会话。确认点 1 批准后把 summary 改为 `approved`，经 broker `gitea.issue.labels.set` 把生命周期标签设为 `approved` 并读回。G0 commit 后 STOP，由全新 Claude Code 会话按 `03` §1 的交接步骤（#460 合并后的文字）`claim-worktree --takeover` 接手 T01、T02，交出 head 与 takeover 读回记进 verification。T01 完成时追加完成记录并把 Ticket graph 标 done；T02 是末票，形成候选时保持 in-progress。
- 执行强度：路由 effort 为 max；负责人在确认点 1 裁决本票各会话按 xhigh 执行可以接受，已写进 summary `override_reason`，路由卡不改。实际读回写进 verification。
- 交叉审查：平台仓 complex，由未参与实现的 Codex（gpt-6.2-astra / xhigh）在 Herdr 可见的只读终端审候选 head，任务书只给合同、BASE 与候选 HEAD；FAIL 修复后对新 head 重审，按 spec 决策 13 第 3 轮仍 FAIL 时停下交负责人裁决。PASS 之后的记录提交只做记录核对。记录写进 verification `## 交叉审查`。
- 验证分层：全量单测与完整 smoke 依赖发布包与源码一致，只在 T02 发布之后跑。G0、T01 只跑定向检查，不把定向通过写成全量通过。
- 推送与 PR 不早于确认点 2。
- 停止条件：合同冲突；需要改 spec「不纳入」里的文件、在 G0 之后改治理文字或改 #460 已定的决定；首张开始回执之后需要集成 `main`（包括发布版本号被占用）；Herdr 或权限不可用；同一根因连续三次失败。

## 治理步骤 G0（不是票）

在重放到 #460 之后的 `main` 之后、首张开始回执之前，由本线程会话独立应用全部治理文字。

交付与范围：先在 `codex/runtime/tests/test_session_contract.py` 加钉子用例，覆盖路由表「审查节奏」三档表、阶段审查三件事（触发点、范围、修复归属）、首次生产发布前的硬性前置、开发阶段不执行实现技能自带的审查步骤、开发阶段 `code_reviewer` 缺省 `none`、第 3 轮交负责人与记录核对，以及生产 complex 与平台仓逐票审查不变的正向断言；带变异反证，确认改文字前失败。再按 spec「要改的」表改 `route-policy.md`、`03`、`execution-adapter.md`、`greenfield-planning.md`、三个技能、`08`、GLOSSARY、两份 issue-tracker 与 change 的 verification 模板；模板改完运行 `bash codex/tools/change-template-sync.sh --refresh-digest`。不改 runtime 与发布包，审查证据索引只在 T02 追加本票一行。

约束：推导表、细化规则、文档义务表与 route 八键不变；被技能与模板引用的小节标题不改（`03`「交叉审核（平台仓 complex，ADR 0001 D6）」「开发阶段（首次生产发布前）」、`08` §7.3）；不新增 smoke 的 `grep -Fq`；新文字不出现任何项目名；两份 issue-tracker 同字节。

验证（结果记进 verification 的「治理步骤 G0」行）：

- `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v`：改文字前一次、改后一次。
- `cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md`
- `bash codex/tools/change-template-sync.sh --verify-digest`
- `codex/tools/aisoft resolve-route 462 --provider claude`
- `git diff --check 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`

预期：钉子测试改文字前失败、改后全部通过，用例内改坏任一被钉短语时断言失败；`cmp` 无输出；digest 校验通过；路由读回 R3，`differences` 为空；diff 没有空白错误。

停止：G0 独立 commit 后 STOP，由全新 Claude Code 会话接手；需要改被引用的标题或「不纳入」里的文件时停下升级。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | runtime：开发阶段 complex 的候选包不列审查轴，测试与反向证明 | - | done |
| T02 | 发布新版本、全量验证、判级投影、Codex 交叉审查与证据 | T01 | in-progress |

## T01：开发阶段候选包不列审查轴

- **交付/范围**：`review_candidate.py` 计算 `review_axes` 时，路由 `process` 为 `complex-development` 返回空列表，其余分支不变；`test_review_candidate.py` 加三个用例：开发阶段 complex 的 `implement` 入口为空、生产 complex 的 `implement` 入口仍为 Standards 与 Spec、开发阶段含 `code-review` 技能的路由也为空；确认 `validate_reviews` 在轴为空时只接受空的审查列表。完成时把完成记录追加进 verification 的 `aisoft-execution` 围栏，Ticket graph 标 done。不改其它 runtime 模块与治理文字。
- **blocked_by**：无
- **AC**：AC-6
- **接口/约束**：按 spec「接口、数据与兼容性影响」的 runtime 表；机械检查与包摘要字段不变；既有用例的断言不改。
- **验证**：
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_review_candidate.py -v`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py -v`
  - 反向证明：临时去掉开发阶段 complex 返回空轴的分支，重跑第一条命令，新增的开发阶段用例失败；恢复后再跑通过，变异不提交。
  - `codex/tools/aisoft check-change-documents`
- **Expected**：定向单测全部通过，既有用例未改断言；反向证明只红在新增的开发阶段用例；文档检查通过。不覆盖全量单测、发布包与 smoke（在 T02）。
- **停止条件**：需要改 `route_policy.py`、`contract.py`、其它 runtime 模块或治理文字时停下升级；其余同全局。

## T02：发布、全量验证与交叉审查

- **交付/范围**：发布前经 broker `git.fetch.main` 读回 `origin/main`，取最新已发布版本的下一个次版本，用 `bash codex/tools/usage-bundle.sh --release <版本> --today <实施日期> --compatibility minor --notes <一句话>` 追加发布，实际版本记进 summary 与 verification；版本已被占用就停下升级，不集成 `main`，不改写已记录的提交。跑全量单测与完整 smoke；`aisoft classify 462` 看计划、`--apply` 投影、`--verify` 读回。形成候选 head 后由 Codex 只读交叉审查 change_base 到候选 head 的全量 diff 与证据，FAIL 修复后对新 head 重审。PASS 之后只追加记录提交（verification 与审查证据索引的本票一行），由同一审查会话核对受审 head 到最终 head 的 diff 只动这两份文件、记录与原输出一致。整理确认点 2 候选，停在 `AWAITING_PR_CONFIRMATION`。
- **blocked_by**：T01
- **AC**：AC-1、AC-2、AC-3、AC-4、AC-5、AC-7、AC-8、AC-9、AC-10
- **接口/约束**：发布包只追加，不改已发布条目与成员集合；审查会话不写 worktree；未运行的检查写 NOT RUN；不 push、不建 PR。
- **验证**：
  - `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`
  - `cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md`
  - `bash codex/tools/change-template-sync.sh --verify-digest`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`
  - `bash codex/tests/smoke.sh`
  - `codex/tools/aisoft classify --verify 462`
  - 交叉审查：Codex 只读会话对候选 head 给出 PASS，记录型号、推理强度、BASE/HEAD 与发现处置；记录提交之后同一会话给出记录核对结论并写明最终 head。
- **Expected**：发布包校验通过且只多一个版本；`cmp` 无输出；digest 校验通过；全量单测通过且既有用例断言未改；smoke 退出码 0；判级两个维度读回 projected；交叉审查 PASS；记录核对 PASS，最终 head 等于当前 HEAD。不覆盖 required CI、安装与 live。
- **停止条件**：交叉审查第 3 轮仍 FAIL、发现需要改合同、记录核对 FAIL，或 `origin/main` 上目标版本已被占用时停下升级；其余同全局。

## Expected touch points

- G0：`skills/aisoft-platform/references/route-policy.md`、`skills/aisoft-platform/references/execution-adapter.md`、`skills/aisoft-platform/references/greenfield-planning.md`、`skills/aisoft-platform/SKILL.md`、`skills/aisoft-matt-workflow/SKILL.md`、`skills/issue-session-flow/SKILL.md`、`03-Issue-Spec-Plan与单闸门开发流程.md`、`08-双工具共存与实施.md`、`GLOSSARY.md`、`docs/agents/issue-tracker.md`、`templates/docs/agents/issue-tracker.md`、`templates/docs/changes/_template/verification.md`、`codex/config/change-template-sync.json`、`codex/runtime/tests/test_session_contract.py`、本目录 verification。
- T01：`codex/runtime/aisoft_loop/review_candidate.py`、`codex/runtime/tests/test_review_candidate.py`、本目录 plan（Ticket graph 状态）与 verification。
- T02：`usage/bundle.json`、`docs/governance/review-evidence-index.md`（本票一行）、本目录 summary、plan 与 verification。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | G0 钉子测试（三档表与三件事）；G0 与 T02 的 resolve-route 读回 `differences` 为空；交叉审查核对推导表未改 |
| AC-2 | G0 钉子测试与变异反证；`cmp` 两份 issue-tracker；交叉审查逐文件核对一致性 |
| AC-3 | G0 钉子测试（首次生产发布前的硬性前置） |
| AC-4 | G0 正向钉子（生产 complex 与平台仓逐票审查不变）；交叉审查核对 `03` §7、review 列、P1、S1 未改 |
| AC-5 | G0 钉子测试（`阶段-N`、两个锚点、阶段记录模板一行、verification 模板说明）；G0 与 T02 的 digest 校验；交叉审查 |
| AC-6 | T01 定向单测与反向证明 |
| AC-7 | G0 钉子测试（开发阶段 `code_reviewer` 缺省 `none`）；T02 全量单测里 #460 的用例断言未改 |
| AC-8 | T02 发布包校验、全量单测与完整 smoke |
| AC-9 | G0 STOP 与交接记录；首张开始回执在 G0 之后；verification 交叉审查表与审查证据索引一行；T02 判级读回；推送与 PR 在确认点 2 之前为 NOT RUN |
| AC-10 | G0 钉子测试与变异反证（第 3 轮交负责人、记录核对、集成后照旧复审）；交叉审查核对各处措辞一致 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。实际记录 ticket_base、起始状态、provider/入口来源、验证结果、candidate_head、
审查范围与 findings；引用本 Issue 映射 verification，不另建证据权威。
<!-- execution-evidence:end -->

语义摘要仅排除图中的 Status 单元、updated 与这段成对标识的执行证据；原始全文摘要另存审计。

## 部署与回滚

没有部署影响。回滚见 spec「风险与回滚约束」：合并前追加 revert 提交；合并后开新 Issue 追加修正版发布包，不改已发布历史。
