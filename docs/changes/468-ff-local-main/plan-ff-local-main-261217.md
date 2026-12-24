---
issue: 468
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/468
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
depends_on: []
branch: change/468-ff-local-main
created: 2026-12-17
updated: 2026-12-17
---

# #468 收尾快进本机主 checkout · 实施计划

## 全局约束与接口

- 合同以映射 spec 为准，候选 A–D 是待批准原文，实施逐字应用。
- change_base 是开票时 broker `git.fetch.main` 读回、worktree 由它创建的 `e91d62e8487779bda7227268684541a821440f2d`，写进 verification 的 `aisoft-execution` 围栏。首张开始回执之前 `origin/main` 再前进时，可以把从未推送的分支 rebase 到新 `main` 并同步这几处、重跑文档预检；首张开始回执之后不再集成 `main`，需要集成就停下升级。
- 实现 provider 为 claude。治理步骤 G0 按本计划执行，不是票，不生成开始回执；T01 的入口是 superpowers `executing-plans`，完成核验 `verification-before-completion`。Txx 是唯一任务合同。
- 顺序：确认点 1 → summary 改为 `approved`、生命周期标签设为 `approved` 并读回 → G0 → 独立 commit → STOP → 交接 → T01 → 确认点 2。
- 写者与交接：确认点 1 之前与 G0 的写者是本线程的 Claude Code 会话。G0 commit 后停写，由全新 Claude Code 会话（Herdr 可见，Opus 5.5，强度按负责人在确认点 1 的裁决）按 `issue-session-flow` 的交接三步 `claim-worktree --takeover` 接手 T01，交出 head 与 takeover 读回记进 verification。
- 执行强度：路由 effort 为 max，写合同会话读回 `xhigh`；以负责人在确认点 1 的裁决为准，写进 summary `override_reason`，路由卡不改。各会话实际读回写进 verification。
- 交叉审查：平台仓 complex，由未参与实现的 Codex（gpt-6.2-astra / xhigh）在 Herdr 可见的只读终端审 change_base 到候选 head 的全量 diff，任务书只给合同、BASE 与候选 HEAD。FAIL 修复后对新 head 重审，第 3 轮仍 FAIL 停下交负责人。PASS 之后只改记录的提交由同一审查会话做记录核对。
- 验证分层：改了发布包成员后，全量单测与完整 smoke 在发布之前必红，所以只在 T01 发布之后跑；G0 只跑定向检查，不把定向通过写成全量通过。
- 推送与 PR 不早于确认点 2。
- 停止条件：合同冲突；需要改 spec「不纳入」的文件、改被引用的小节标题或改候选 A–D 的实质内容；首张开始回执之后需要集成 `main`（包括发布版本号被占用）；Herdr 或权限不可用；同一根因连续三次失败；交叉审查第 3 轮仍 FAIL。

## 治理步骤 G0（不是票）

由本线程会话在确认点 1 之后、首张开始回执之前独立应用全部治理文字。

交付与范围：先在 `codex/runtime/tests/test_session_contract.py` 加钉子用例，覆盖候选 A 的关键短语（主 checkout 定位、`remote_name`、三个前置条件、`--ff-only`、读回、停下与四个「不」、不碰 change worktree）、第 9 步报告与「第 7 步不能省」，快进出现在终态 dry-run 之前的顺序断言，以及候选 B、D 的对应短语；带变异反证。确认改文字前新用例失败后，按候选 A–D 改 `skills/issue-session-flow/SKILL.md`、`onboarding-runbook.md`、`getting-started.md` 与 `03`。不改发布包与审查证据索引。

约束：候选文字逐字应用；不改第 1 步与终态 dry-run、`--apply` 的既有文字；不改被引用的小节标题；不新增 smoke 的 `grep -Fq`；新文字不出现任何项目名。

验证（结果记进 verification 的「治理步骤 G0」行）：

- `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v`：改文字前一次、改后一次。
- `rg -n "第 [0-9] 步" skills/issue-session-flow/SKILL.md`
- `codex/tools/aisoft resolve-route 468 --provider claude`
- `git diff --check e91d62e8487779bda7227268684541a821440f2d`

预期：新用例改文字前失败、改后全部通过，既有用例不改且通过，用例内改坏任一被钉短语或对调顺序时断言失败；技能内的步骤编号引用都指向新编号；路由读回 R3、D4，`differences` 为空；diff 没有空白错误。

停止：G0 独立 commit 后 STOP，由全新 Claude Code 会话接手；需要改候选实质内容或「不纳入」里的文件时停下升级。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 情景演练、发布新版本、全量验证、判级投影、Codex 交叉审查与证据 | - | in-progress |

## T01：演练、发布、全量验证与交叉审查

- **交付/范围**：接手后先 `codex/tools/aisoft prepare-ticket 468 T01 --provider claude` 生成开始回执。在会话 scratchpad 的临时仓库里按 spec「情景与预期」五个情景逐个演练候选 A 的命令序列，输出原样记进 verification。经 broker `git.fetch.main` 读回 `origin/main`，取最新已发布版本的下一个次版本，用 `bash codex/tools/usage-bundle.sh --release <版本> --today <实施日期> --compatibility minor --notes <一句话>` 追加发布，实际版本记进 summary 与 verification；版本已被占用就停下升级。跑全量单测与完整 smoke；`aisoft classify 468` 看计划、`--apply` 投影、`--verify` 读回。形成候选 head 后交 Codex 只读交叉审查，FAIL 修复后对新 head 重审。PASS 之后只追加记录提交（verification 与审查证据索引的本票一行），由同一审查会话做记录核对。整理确认点 2 候选，停在 `AWAITING_PR_CONFIRMATION`，Ticket graph 保持 in-progress。
- **blocked_by**：无
- **AC**：AC-1–AC-7
- **接口/约束**：发布包只追加，不改已发布条目与成员集合；情景演练只在临时目录进行，不动主 checkout 与本 worktree 的 Git 状态；审查会话不写 worktree；未运行的检查写 NOT RUN；不 push、不建 PR。
- **验证**：
  - `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`
  - `bash codex/tests/smoke.sh`
  - `codex/tools/aisoft check-change-documents`
  - `codex/tools/aisoft classify --verify 468`
  - 情景演练：五个情景各自的命令输出与退出码。
  - 交叉审查：Codex 只读会话对候选 head 给出 PASS，记录型号、推理强度、BASE、HEAD 与发现处置；记录提交之后同一会话给出记录核对结论并写明最终 head。
- **Expected**：发布包校验通过且只多一个 minor 版本；全量单测通过且既有用例断言未改；smoke 退出码为零；文档检查无 gap；判级两个维度读回 projected；五个情景与 spec 表一致；交叉审查 PASS；记录核对 PASS，最终 head 等于当前 HEAD。不覆盖 required CI、安装与真实合并后的快进（后者在本票收尾时第一次实际执行，记进收尾报告）。
- **停止条件**：情景演练结果与 spec 不一致（说明候选文字有误，属于改合同）；交叉审查第 3 轮仍 FAIL；记录核对 FAIL；`origin/main` 上目标版本已被占用；其余同全局。

## Expected touch points

- G0：`codex/runtime/tests/test_session_contract.py`、`skills/issue-session-flow/SKILL.md`、`skills/aisoft-platform/references/onboarding-runbook.md`、`skills/aisoft-platform/references/getting-started.md`、`03-Issue-Spec-Plan与单闸门开发流程.md`、本目录 summary 与 verification。
- T01：`usage/bundle.json`、`docs/governance/review-evidence-index.md`（本票一行）、本目录 summary、plan 与 verification。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | G0 钉子测试与顺序断言；交叉审查逐字核对候选 A |
| AC-2 | G0 钉子测试（第 9 步报告、第 7 步不能省）与步骤编号 `rg`；既有终态钉子不改且通过 |
| AC-3 | G0 钉子测试（候选 B、D）；交叉审查逐字核对候选 B、C、D 与来历表 |
| AC-4 | G0 改文字前后两次定向单测与变异反证 |
| AC-5 | T01 情景演练记录 |
| AC-6 | T01 发布包校验、全量单测、完整 smoke、文档检查与判级读回 |
| AC-7 | G0 STOP 与交接记录；verification 交叉审查表与审查证据索引一行；推送与 PR 在确认点 2 之前为 NOT RUN |

## 执行证据

<!-- execution-evidence:start -->
T01（进行中，证据权威是映射 verification 的「执行结果」「T01 情景演练」与 `aisoft-execution` 围栏）：

- 写者：Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42`，2026-12-17 按 `issue-session-flow` 交接三步从 `e1e85071-2e27-498b-8916-2189dfe3ac27` 接手，`claim-worktree --takeover` 读回 `taken-over`。型号与强度读回见 verification「会话记录」。
- 入口与来源：superpowers `executing-plans`（Claude 插件缓存 7.0.2；平台 pin 7.0.0 只作核对基准），完成核验 `verification-before-completion`；派生视图与开始回执由 `aisoft prepare-ticket 468 T01 --provider claude` 生成。
- ticket_base `7eecec8aeb5ce5981913b1550adcec73c39fc133`（G0 提交）；change_base `e91d62e8487779bda7227268684541a821440f2d`；起始 staged、unstaged、untracked 均为空；`policy_sha256` `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`；语义摘要 `cf84d59e87d94853fa04ab460bd7495aef95f516457ea659a41beb95c30771b6`。
- 提交：发布 1.28.0 `6b87971b0751a9452d301b009af32449bf38780d`；G1（`33cf38d7acf0a6491a27155230796212c1b9a8ba`，由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用）之后交还本会话续做，沿用原开始回执，同号重发 1.28.0 `c8c277dfc449d5be8b06270ce91105ebb098d982`；G2（`5b827599be5f5dde33c5b91562bd19f73920a24e`，同样由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用）之后再次交还，沿用原开始回执，同号重发 1.28.0 `7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d`；G3（`d4f6e7af001ea5000064661ca965783b7d5a1038`，同样由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用）之后第三次交还，沿用原开始回执，同号重发 1.28.0 `2b7a180394d63b050ad34a8e67f48ea96d4c3b56`；本段所在的记录提交为候选 head。
- 验证：G1 前情景演练五个情景（七个子情景）与 spec 一致；G1 后按修订的「情景与预期」演练十一个情景全部与预期一致，脚本对意外结果退出非零并做了两次反证；G2 后按再修订的「情景与预期」演练十五个情景全部与预期一致，取回失败即停，四次反证均退出非零；G3 后按 G3 修订的「情景与预期」演练十九个情景全部与预期一致，停下后从第 1 步重来的情景先停后完成，六次反证均退出非零；G3 后 `usage-bundle.sh --verify --baseline-ref origin/main`、全量单测、完整 smoke、`check-change-documents` 通过；`classify --verify 468` 读回 `projected`。
- 审查：代码-1 由 Codex gpt-6.2-astra / xhigh 只读审 `e91d62e8487779bda7227268684541a821440f2d`..`798fe449bb41566faad4d9d4053400f0ca4dd831`，FAIL（1 P1、2 P2、1 P3）；前三条要改已批准的候选 A，按停止条件交负责人裁决，未修。负责人 2026-12-17 裁决「A」，G1 修订候选 A；代码-2 审 `e91d62e8487779bda7227268684541a821440f2d`..`092f67ed2be634a20867e3ee83ff3e5c3073d9ba`，FAIL（代码-1 第 1–3 条 fixed，第 4 条 P3 residual，新增 2 条 P2），两条新 P2 要改已批准的候选 A，按停止条件交负责人裁决，未修。负责人 2026-12-17 裁决「A」，G2 修订候选 A；代码-3（最后一轮）审 `e91d62e8487779bda7227268684541a821440f2d`..`a40b39f95de5ae8af406338f7f1016ae38a129d6`，FAIL（代码-2 两条 P2 与代码-1 第 4 条遗留均 fixed，新增 2 条误停类 P2），第 3 轮仍 FAIL，剩余发现原样交负责人裁决，未修。负责人 2026-12-17 裁决「按你的推荐 A1。」，G3 修订候选 A，并破例授权代码-4（聚焦审查，只剩误停类发现时记为遗留风险、不再开新一轮）；代码-4 审 `e91d62e8487779bda7227268684541a821440f2d`..`551be906c5bea5a23350f8b0d6917381fa9de191`（重点为代码-3 两条的处置与 `11b8398a`..`551be906` 的 diff），PASS（代码-3 两条 fixed；新增 1 条误停类 P3，按 A1 收敛规则记为遗留风险，spec 不改，不再开新一轮）；审查证据索引已加本票一行，之后仅记录提交。详情见 verification「交叉审查」。
<!-- execution-evidence:end -->

语义摘要仅排除图中的 Status 单元、updated 与这段成对标识的执行证据；原始全文摘要另存审计。

## 部署与回滚

没有部署影响。回滚见 spec「风险与回滚约束」：合并前追加 revert 提交；合并后开新 Issue 追加修正版发布包，不改已发布历史。
