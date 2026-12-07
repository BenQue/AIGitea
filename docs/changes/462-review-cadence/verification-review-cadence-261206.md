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
status: pending
branch: change/462-review-cadence
created: 2026-12-06
updated: 2026-12-06
---

# 代码审查按风险分档 · 验证记录

## 基线与范围

- Commit SHA：交叉审查的 exact head 记在「交叉审查」表。
- 基线：开票时 broker `git.fetch.main` 读回 `origin/main` = `0ea0126ba9adf15d80b402a810546ed89b78558f`，worktree 由它创建。2026-12-06 #460 合并（PR #463）后 broker `git.fetch.main` 再读回 `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`；本分支从未推送、没有开始回执，三笔合同提交用 `git rebase origin/main` 重放到它之上，change_base 以它为准。
- 环境：Mac 本机，worktree `/private/tmp/issue-462-review-cadence`，branch `change/462-review-cadence`。
- 本记录负责证明的 acceptance criteria：AC-1 至 AC-10 的真实执行结果。

## 会话记录

按阶段一行，记录实际读回，不写计划值。

| 阶段 | 会话 | provider | 型号 / 推理强度（读回） | 范围或 head | 结果 |
|---|---|---|---|---|---|
| 写合同 | Claude Code `6505f88a-5c7c-4edf-88bc-d420bbb51172`（桌面会话 `local_f4b2aa1c-3370-451f-ba8c-7623bc86e857`） | claude | `claude-opus-5-5` / `xhigh`（2026-12-06 `get_session self` 读回；负责人裁决 xhigh 可接受） | change_base 起的四份映射文档 | 2026-12-06 负责人批准并选 B，合同已改为 `approved` |
| 重放到 #460 之后的 `main` | 同上 | claude | `claude-opus-5-5` / `xhigh` | `0ea0126b` → `3a4e95d6` | 完成，见「执行结果」 |
| 治理步骤 G0 | 同上 | claude | `claude-opus-5-5` / `xhigh` | 治理文字与钉子测试，基于 `3a4e95d6` 之上的合同提交 | 完成，独立提交后 STOP，见「执行结果」G0 行 |
| 交接 | 接手方 Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406`（任务书交接标记 `462-HANDOFF-7Q4K`，`grep -l` 只命中本会话 transcript）；交出方 `6505f88a-5c7c-4edf-88bc-d420bbb51172` 已停写 | claude | `claude-opus-5-5` / `xhigh`（启动参数；本会话 transcript 读回 `"model":"claude-opus-5-5"`、`"effort":"xhigh"`，本机无 `get_session` 工具） | 交出 head `305978d23b521d0a0b42ef56c090455a3c9ecab4`，branch 与干净工作树核对一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方，见「执行结果」 |
| 实现 T01 | Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | `a4a962f4507ac9474cf8e77aa21c051c86b03a81`..`a5af8fb85db7d3a511146c1c6adfca4759296526` | 完成，完成记录在「执行记录」围栏 |
| 交回（治理步骤 G1） | 交出方 `0d8ca000-ca73-494f-9a93-64fc1b0a4406` → 接手方 `6505f88a-5c7c-4edf-88bc-d420bbb51172` | claude | 不适用 | 交回 head 为本行所在提交，写在交接说明里 | 负责人 2026-12-06 在项目线程批准把 #460 代码审查的两条技能措辞 nit 并入本票，由独立受控步骤 G1 应用；T01 完成后停写交回，T02 未开始、未运行 `prepare-ticket 462 T02` |
| 治理步骤 G1 | Claude Code `6505f88a-5c7c-4edf-88bc-d420bbb51172`（交回后 `--takeover` 接手） | claude | `claude-opus-5-5` / `xhigh` | 基于交回 head `adabb82f4791e6a33c5e8c1a4dbd083a800a9db8` | 完成，独立提交后 STOP，见「执行结果」G1 行；之后交还 `0d8ca000` 做 T02 |
| 交还（G1 之后） | 交出方 `6505f88a-5c7c-4edf-88bc-d420bbb51172`（已停写）→ 接手方 Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | 交出 head `6753e8b6bea44609ef35c0353584a6486cd37b4e`；`git show 6753e8b6` 重读 G1 diff，路由表、plan、summary 未动，`git_scope` 一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方，见「执行结果」 |
| 实现 T02 | Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | `ticket_base` `55366dec3b2632addb962d600036fffdc829a77e`；发布提交 `bbda3bf8e46aafc17dd9098b6fc6ae6f3bfb83e3`；候选 head 为本行所在提交 | 进行中：发布与全量验证完成，Ticket graph 保持 `in-progress`；交叉审查由交出方另开 Codex 只读会话，原样输出交回写者记录 |
| 交叉审查 代码-1 | Codex 只读会话（Herdr 空间「#462 交叉审查 · Codex 6.2 xhigh」终端 `t16f`，codex-cli 0.166.0，启动参数 `-s read-only -a never`；由交出方 `6505f88a` 开启，原样输出交写者记录） | codex | `gpt-6.2-astra` / `xhigh`（rollout `turn_context` 读回） | `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`..`e5c5c9b717de3e0c22a85fbd1e9e18a536d128fd` | FAIL，6 条 P2，见「交叉审查」表；待负责人裁决 |
| 交回（治理步骤 G2） | 交出方 `0d8ca000-ca73-494f-9a93-64fc1b0a4406` → 接手方 `6505f88a-5c7c-4edf-88bc-d420bbb51172` | claude | 不适用 | 交回 head 为本行所在提交，写在交接说明里 | 负责人 2026-12-07 在项目线程回复「A」：代码-1 的 6 条由本票新增的独立受控治理步骤 G2 修复，路由表不动；G2 之后重发 1.27.0、重跑全量单测、smoke 与判级读回，再交 Codex 第 2 轮。写者记录裁决后停写交回，T02 在 Ticket graph 保持 `in-progress`，未写完成记录，未运行 `prepare-ticket` |
| 治理步骤 G2 | Claude Code `6505f88a-5c7c-4edf-88bc-d420bbb51172`（交回后 `--takeover` 接手） | claude | `claude-opus-5-5` / `xhigh` | 基于交回 head `b54e0d2abb0926bb8ce30f6189b9a80a3e6dd68d` | 完成，独立提交后 STOP，见「执行结果」G2 行；之后交还 `0d8ca000` 续做 T02（沿用原开始回执）、重发 1.27.0 与全量验证 |
| 交还（G2 之后） | 交出方 `6505f88a-5c7c-4edf-88bc-d420bbb51172`（已停写）→ 接手方 Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | 交出 head `9454886be791e414308245b4be535a8036b176d4`；`git show 9454886b` 重读 G2 diff，路由表、plan、summary 未动，`git_scope` 一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方；T02 沿用原开始回执，`prepare-ticket 462 T02 --resume` 读回一致，见「执行结果」 |
| 实现 T02（G2 之后） | Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | 沿用 `ticket_base` `55366dec3b2632addb962d600036fffdc829a77e`；同号重发提交 `41e6551934795c1b3a7bc29ab21282c837a391e5`；候选 head 为本行所在提交 | 进行中：1.27.0 同号重发与全量验证完成，Ticket graph 保持 `in-progress`，未写完成记录；交 Codex 第 2 轮 |
| 交叉审查 代码-2 | Codex 只读会话（同第 1 轮：Herdr 空间「#462 交叉审查 · Codex 6.2 xhigh」终端 `t16f`；任务书 `review-462-code2.md`；由交出方 `6505f88a` 开启，原样输出交写者记录） | codex | `gpt-6.2-astra` / `xhigh`（rollout `turn_context` 读回，sandbox `read-only`，approval `never`） | `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`..`ba0adb02e3be0ccebcf6f322168e3a5fcd0a79a0`（重点 `e5c5c9b7..ba0adb02` 修复 diff） | FAIL：代码-1 六条中 5 条已解决、第 2 条仍为 P2 未解决，新增 1 条 P3，见「交叉审查」表 |
| 交回（治理步骤 G3） | 交出方 `0d8ca000-ca73-494f-9a93-64fc1b0a4406` → 接手方 `6505f88a-5c7c-4edf-88bc-d420bbb51172` | claude | 不适用 | 交回 head 为本行所在提交，写在交接说明里 | 交出方处置判断：代码-2 未解决的第 2 条仍在负责人「A」批准修完的 6 条之内，由独立受控步骤 G3 修 `greenfield-planning` §5 并加钉子；P3 在下次同号重发 1.27.0 时改 notes；修完交第 3 轮（决策 13），第 3 轮仍 FAIL 停下交负责人。写者记录后停写交回，T02 保持 `in-progress`，未写完成记录，未运行 `prepare-ticket` |
| 治理步骤 G3 | Claude Code `6505f88a-5c7c-4edf-88bc-d420bbb51172`（交回后 `--takeover` 接手） | claude | `claude-opus-5-5` / `xhigh` | 基于交回 head `0331483a41a47bfaa92c0149fc59ae4674a93359` | 完成，独立提交后 STOP，见「执行结果」G3 行；之后交还 `0d8ca000` 续做 T02（沿用原开始回执）、同号重发 1.27.0（改发布说明）与全量验证 |
| 交还（G3 之后） | 交出方 `6505f88a-5c7c-4edf-88bc-d420bbb51172`（已停写）→ 接手方 Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | 交出 head `ec07f1bcd3651ffecbf5704653785a0aa8161414`；`git show ec07f1bc` 重读 G3 diff，路由表、plan、summary 未动，`git_scope` 一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方；T02 沿用原开始回执，`prepare-ticket 462 T02 --resume` 读回一致，见「执行结果」 |
| 实现 T02（G3 之后） | Claude Code `0d8ca000-ca73-494f-9a93-64fc1b0a4406` | claude | `claude-opus-5-5` / `xhigh`（同上） | 沿用 `ticket_base` `55366dec3b2632addb962d600036fffdc829a77e`；同号重发提交 `087443c3a5ec50ef09b05bbcc6c076727bad590f`；候选 head 为本行所在提交 | 进行中：1.27.0 同号重发（发布说明按代码-2 P3 改正）与全量验证完成，Ticket graph 保持 `in-progress`，未写完成记录；交 Codex 第 3 轮 |
| 交叉审查 代码-3 | Codex 只读会话（同前两轮：Herdr 空间「#462 交叉审查 · Codex 6.2 xhigh」终端 `t16f`；任务书 `review-462-code3.md`；由交出方 `6505f88a` 开启，原样输出交写者记录） | codex | `gpt-6.2-astra` / `xhigh`（rollout `turn_context` 读回，sandbox `read-only`，approval `never`） | `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`..`01a623531336ee1c8062d943501d266b84ed2f03`（重点 `ba0adb02..01a62353`） | PASS：代码-2 两条均已解决，新发现无，见「交叉审查」表；之后只做记录提交，由同一审查会话做记录核对 |

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| broker `gitea.issue.create`（入口标签 `needs-analysis`） | PASS | Issue #462 已建，http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462 |
| broker `git.fetch.main` | PASS | `origin/main` = `0ea0126ba9adf15d80b402a810546ed89b78558f` |
| `codex/tools/aisoft change-name 462 review-cadence` | PASS | `change/462-review-cadence` |
| `claim-worktree --branch change/462-review-cadence --worktree /private/tmp/issue-462-review-cadence`（`AISOFT_SESSION_ID` 为写合同会话 id） | PASS | `"result": "created"`，session `6505f88a-5c7c-4edf-88bc-d420bbb51172` |
| `codex/tools/aisoft resolve-route 462 --provider claude` | PASS | `matched_rules` R3，`differences` 为空，文档义务 D4；`policy_sha256` `850b91ae60b311eb6a48e52f372d0bfe1945ba60d9ff5da7bc540ff59183885d`（#460 合并前的路由表） |
| `codex/tools/aisoft classify 462`（文档预检） | PASS | 「文档预检 #462: OK」；路由行与 summary 一致 |
| `codex/tools/aisoft check-change-documents --repo .` | PASS | `result: changes=212 pass=2 gap=0` |
| runtime `parse_plan` | PASS | T01 依赖无、AC-6、3 条命令；T02 依赖 T01、AC-1 至 AC-5 与 AC-7 至 AC-9、5 条命令 |
| broker `gitea.issue.comment --number 462`（判级与路由） | PASS | 评论 id 22781，以 `> *This was generated by AI during triage.*` 开头；`triage/*` 标签没有 broker 写路径，未改 |
| broker `gitea.issue.labels.set --number 462 --lifecycle spec-review` 并读回 | PASS | `gitea.issue.labels.read` 读回只有 `spec-review` |
| 确认点 1 | PASS | 2026-12-06 负责人在本票线程回复「按你的推荐 B，本会话的复杂程度，我认为推理强度 xhigh 是可以接受的。」；spec 决策 13、AC-10 与「已确认的决定」第 3、4 条，summary `override_reason`，`status: approved` |
| 批准后重跑 `codex/tools/aisoft classify 462`、`check-change-documents --repo .`、`resolve-route 462 --provider claude`、runtime `parse_plan` | PASS | 文档预检 OK；`changes=212 pass=2 gap=0`；R3、D4，`differences` 为空；T02 的 AC 含 AC-10 |
| broker `gitea.issue.labels.set --number 462 --lifecycle approved` 并读回 | PASS | `gitea.issue.labels.read` 读回只有 `approved` |
| broker `git.fetch.main`（#460 合并后） | PASS | `origin/main` = `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`，即 PR #463「#460 按 Issue 绑定多模型协作角色」的 merge；最新发布 1.26.0 |
| owner 标记 `last_push_at` | PASS | `null`，本分支从未推送 |
| `git rebase origin/main`（三笔从未推送的合同提交） | PASS | 无冲突，只动本目录四份文档 |
| 对齐 #460 后重跑：worktree 内 `codex/tools/aisoft classify 462`、`check-change-documents`、`resolve-route 462 --provider claude`、runtime `parse_plan` | PASS | 文档预检 OK；`changes=213 pass=2 gap=0`；R3、D4，`differences` 为空，`policy_path` 为本 worktree，`policy_sha256` `503c0259104b2f498611a090b10c2a827526e09cd718d3c07c8a8d6c4d57fd34`（G0 前）；T01 三条命令、T02 六条命令 |
| G0 改文字前：`PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v`（在 `git archive HEAD` 副本上替换为新测试文件） | 预期失败，退出 1 | `Ran 23 tests`，`FAILED (failures=4)`，失败的正是新增的 `test_review_cadence_tiers`、`test_stage_review_trigger_scope_fixer_and_record`、`test_per_issue_review_round_cap_and_record_check`、`test_development_stage_skips_skill_reviews`；既有 19 项通过 |
| G0 改文字后：同一命令 | PASS，退出 0 | `Ran 23 tests`，`OK` |
| G0 变异反证（上述 4 个新增用例，`unittest.TestResult` 统计 `_assert_rejects_mutations` 的变异数） | PASS，退出 0 | 每个被钉短语在内存中改坏一次，均触发预期的 `AssertionError`；读回 `G0 tests=4 rejected_mutations=46 failures=0 errors=0` |
| `bash codex/tools/change-template-sync.sh --refresh-digest` 后 `--verify-digest` | PASS，退出 0 | `codex/config/change-template-sync.json` 的 `template_digest` 随 verification 模板更新 |
| `cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md` | PASS | 无输出，两份同字节 |
| `codex/tools/aisoft resolve-route 462 --provider claude`（G0 后） | PASS | R3、D4，`differences` 为空；`policy_sha256` `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`（G0 后的路由表，此后的开始回执以它为准） |
| `git diff --check 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a` | PASS | 无输出，退出 0 |
| G0 定向回归：`test_route_policy`、`test_contract`、`test_required_documents`、`test_review_candidate`、`test_ticket_execution`、`test_matt_install`、`test_host_access` | PASS | 各模块 `OK`；全量单测与 smoke 依赖发布包，留到 T02 |
| G0 删除行逐条核对（`git diff -U0`） | PASS | 12 条删除行都被保留原意的新行替换，没有误删 |
| 交接核对：`git branch --show-current`、`git rev-parse HEAD`、`git status --short` | PASS | `change/462-review-cadence`；`305978d23b521d0a0b42ef56c090455a3c9ecab4`；无输出 |
| `AISOFT_SESSION_ID=0d8ca000-ca73-494f-9a93-64fc1b0a4406 codex/tools/aisoft claim-worktree --takeover --branch change/462-review-cadence --worktree /private/tmp/issue-462-review-cadence` | PASS，退出 0 | `"result": "taken-over"`，`"session": "0d8ca000-ca73-494f-9a93-64fc1b0a4406"`，`"last_push_head": null` |
| `AISOFT_SESSION_ID=0d8ca000-ca73-494f-9a93-64fc1b0a4406 codex/tools/aisoft prepare-ticket 462 T01 --provider claude --repo .` | PASS，退出 0 | 开始回执 `.superpowers/aisoft/462/T01.json`：`ticket_base` `a4a962f4507ac9474cf8e77aa21c051c86b03a81`，`semantic_hash` `34e17cb04a53637ae4df0d62d72f17b70102c6344183c98abdfa902d0fc2257b`，`policy_sha256` `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`（与 G0 后读回一致），起始状态三项为空 |
| T01 改实现前：`PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_review_candidate.py -v` | 预期失败，退出 1 | `Ran 19 tests`，`FAILED (failures=2)`，只有新增的两条开发阶段用例失败（`['Standards', 'Spec'] != []`）；新增的生产守卫与既有 16 项通过 |
| T01 改实现后：同一命令 | PASS，退出 0 | `Ran 19 tests`，`OK` |
| T01 反向证明：开发阶段分支条件临时改为 `False`，同一命令 | 预期失败，退出 1 | 只红在 `test_development_implement_entry_lists_no_review_axes` 与 `test_development_route_with_code_review_lists_no_review_axes`；逐字节还原（sha256 `6001c042…8e16`）后复跑 `Ran 19 tests`，`OK`；变异未提交 |
| T01 附加变异：条件改为所有 complex | 预期失败，退出 1 | `test_production_implement_entry_keeps_two_axes` 与 3 条既有用例变红，证明生产守卫能咬住过宽改动；已还原、未提交 |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py -v` | PASS，退出 0 | `Ran 30 tests`，`OK` |
| `codex/tools/aisoft check-change-documents`（T01） | PASS，退出 0 | `changes=213 pass=2 gap=0` |
| G1 交回读回：`claim-worktree --takeover`（会话 `6505f88a`） | PASS | 先核对 branch `change/462-review-cadence`、HEAD `adabb82f4791e6a33c5e8c1a4dbd083a800a9db8` 与干净的工作树，与交回说明一致；读回 `"result": "taken-over"`，owner `session` 为 `6505f88a-5c7c-4edf-88bc-d420bbb51172` |
| G1 改文字前：`test_session_contract.py` | 预期失败，退出 1 | 先加 `test_review_session_opener_and_one_issue_per_session`：`Ran 24 tests`，`FAILED (failures=1)`；改两句后 24 项 `OK`。再加 `test_platform_skill_and_glossary_name_review_tiers`：`Ran 25 tests`，`FAILED (failures=1)`；补齐后 25 项 `OK` |
| G1 变异反证（两个新增用例） | PASS | 读回 `G1 tests=2 rejected_mutations=5 failures=0 errors=0` |
| G1 后路由表字节摘要 | PASS | `route-policy.md` 未改，SHA256 仍以 `e589e3f45d68c9ae` 开头，与 T01 开始回执一致 |
| G1 后 runtime `context()` 与 `completed(repo, ctx, "T01")` | PASS | `policy e589e3f45d68c9ae scope 22 T01 completed True`：spec 只改正文，`git_scope` 与 plan 语义未变，T01 完成记录仍有效 |
| G1 后 `cmp` 两份 issue-tracker、`change-template-sync.sh --verify-digest`、`check-change-documents`、`git diff --check adabb82f…` | PASS | 无输出；digest 退出 0；`changes=213 pass=2 gap=0`；退出 0 |
| G1 后定向回归：`test_matt_install`、`test_route_policy`、`test_review_candidate` | PASS | 各模块 `OK` |
| G1 交还读回：核对 branch、HEAD、工作树后 `AISOFT_SESSION_ID=0d8ca000-ca73-494f-9a93-64fc1b0a4406 codex/tools/aisoft claim-worktree --takeover --branch change/462-review-cadence --worktree /private/tmp/issue-462-review-cadence` | PASS，退出 0 | `change/462-review-cadence`、`6753e8b6bea44609ef35c0353584a6486cd37b4e`、`git status --short` 无输出；`route-policy.md` SHA256 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，`adabb82f..6753e8b6` 对路由表、plan、summary 的 diff 为空，spec `git_scope` 逐行相同；读回 `"result": "taken-over"`，`"session": "0d8ca000-ca73-494f-9a93-64fc1b0a4406"`，`"last_push_head": null` |
| `AISOFT_SESSION_ID=0d8ca000-ca73-494f-9a93-64fc1b0a4406 codex/tools/aisoft prepare-ticket 462 T02 --provider claude --repo .`（不带 `--resume`） | PASS，退出 0 | 依赖校验确认 T01 完成；开始回执 `.superpowers/aisoft/462/T02.json`：`ticket_base` `55366dec3b2632addb962d600036fffdc829a77e`，`semantic_hash` `34e17cb04a53637ae4df0d62d72f17b70102c6344183c98abdfa902d0fc2257b`，`policy_sha256` `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，起始状态三项为空 |
| broker `git.fetch.main`（T02 发布前） | PASS | `"status": "PASS"`；`origin/main` = `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`，仍是 change_base；`origin/main` 上最新发布 `1.26.0`（35 条），`1.27.0` 未占用 |
| `bash codex/tools/usage-bundle.sh --release 1.27.0 --today 2026-12-06 --compatibility minor --notes <一句话>` | PASS，退出 0 | `RELEASED 1.27.0 sha256:314afe3b2a58224476c3f0355621643b486f3a79a7c0f9647c82fbe83f0191f7`；提交 `bbda3bf8e46aafc17dd9098b6fc6ae6f3bfb83e3`，`usage/bundle.json` 只有新增行 |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS，退出 0 | `VERIFIED 1.27.0 sha256:314afe3b…91f7`。另与 `origin/main` 的 `bundle.json` 逐项比对：原 35 条发布逐字节相同，只多 `1.27.0` 一条；97 个成员的集合不变，摘要变化的 9 个成员全在 `git_scope` 内（`review_candidate.py`、路由表、执行适配、greenfield-planning、三个技能、`templates/docs/agents/issue-tracker.md` 与 change 的 verification 模板） |
| `cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md` | PASS，退出 0 | 无输出 |
| `bash codex/tools/change-template-sync.sh --verify-digest` | PASS，退出 0 | `digest: pinned sha256:9ae7731956ced36f1b59253f3c875bc11d5896dc821b935dbf6f416b444ced4b` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（发布之后，head `bbda3bf8`） | PASS，退出 0 | `Ran 873 tests in 557.447s`，`OK`，无 skip；工作树前后干净 |
| `bash codex/tests/smoke.sh`（head `bbda3bf8e46aafc17dd9098b6fc6ae6f3bfb83e3`，后台运行，期间未改 worktree） | PASS，退出 0 | 耗时 1142 秒；内含全量单测 `Ran 873 tests`，`OK`，`PASS: project-leak`，末行 `Codex platform static smoke checks passed.`；结束后 HEAD 与工作树未变 |
| `codex/tools/aisoft classify 462`（计划） | PASS，退出 0 | 路由行与 summary 一致；「文档预检 #462: OK」；计划 `set-classification`，`change_type` `platform`，`complexity` `complex`，`applied: false` |
| `codex/tools/aisoft classify --apply 462` | PASS，退出 0 | `"applied": true`，`"result": "updated"`，`platform` / `complex` |
| `codex/tools/aisoft classify --verify 462` | PASS，退出 0 | `"result": "projected"`，`"detail": "Issue #462 carries the classification its merged summary declares"`，两个维度 `platform` / `complex` |
| broker `gitea.issue.labels.read --number 462` | PASS | 读回 `approved`、`complexity/complex`、`type/platform` |
| `codex/tools/aisoft resolve-route 462 --provider claude`（T02） | PASS，退出 0 | `matched_rules` `["R3"]`，文档义务 D4，`differences` `{}`，`change_control` `production`，`policy_sha256` `e589e3f4…b9ae`，`policy_path` 为本 worktree |
| `git diff --check 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`（T02） | PASS，退出 0 | 无输出 |
| #460 断言未改：`git diff 3a4e95d6..HEAD` 对 `test_route_policy.py`、`test_contract.py`、`route_policy.py`、`contract.py` | PASS | diff 为空；`test_session_contract.py` 与 `test_review_candidate.py` 的 diff 删除行均为 0 |
| change_base..HEAD 提交路径对照 spec `git_scope` | PASS | 21 个文件全部在 `git_scope` 内；`docs/governance/review-evidence-index.md` 尚未改，按计划在交叉审查 PASS 后的记录提交里追加本票一行 |
| G2 交回读回：`claim-worktree --takeover`（会话 `6505f88a`） | PASS，退出 0 | 先核对 branch `change/462-review-cadence`、HEAD `b54e0d2abb0926bb8ce30f6189b9a80a3e6dd68d` 与干净的工作树，与交回说明一致；读回 `"result": "taken-over"`，`"session": "6505f88a-5c7c-4edf-88bc-d420bbb51172"`，`"last_push_head": null` |
| G2 改文字前：`test_session_contract.py`（先改钉子测试） | 预期失败，退出 1 | `Ran 29 tests`，`FAILED (failures=9)`：新增的 `test_production_project_r4_stays_human_merge`、`test_bound_code_reviewer_survives_development_skip`（含两份 tracker 子用例）、`test_single_issue_stage_and_first_stage_review_scope`，以及改了钉子的 `test_review_session_opener_and_one_issue_per_session`、`test_stage_review_trigger_scope_fixer_and_record`、`test_development_stage_skips_skill_reviews`（两份 tracker）；新增的 `test_blocking_findings_and_record_integrity` 改前即通过，因为它钉的两句原文已在路由表与 `03` 里，第 6 条缺的是钉子，靠下一行的变异反证证明它咬得住 |
| G2 改文字后：同一命令 | PASS，退出 0 | `Ran 29 tests`，`OK` |
| G2 变异反证（G2 新增或改动的 7 个用例，`unittest.TestResult` 统计 `_assert_rejects_mutations` 的变异数） | PASS，退出 0 | 读回 `G2-touched tests=7 rejected_mutations=46 failures=0 errors=0`；其中包括代码-1 第 6 条的两种改法：「阻断发现已修复或由负责人裁决接受」改为允许发布后处理、「记录与审查原输出一致，没有改写更早的结论」改为允许改写，都使断言失败 |
| G2 后 `bash codex/tools/change-template-sync.sh --refresh-digest` 后 `--verify-digest` | PASS，退出 0 | refresh 退出 3 是下游广播（4 个仓库 stale、2 个 unverified），与 G0 相同；verify 读回 `digest: pinned sha256:2bd50c5da9270136ab07928d8534a2ff234b5689f2694eb4ed0c367a487b110b` |
| G2 后路由表字节摘要与回执核对：runtime `context()`、`completed(repo, ctx, "T01")`，T02 回执的 `policy_sha256`、`route`、`scope` | PASS | `route-policy.md` SHA256 仍是 `e589e3f45d68c9ae…`；`T01 completed: True`；T02 回执三项与当前一致、`git_scope` 22 项、`ticket_base` 是 HEAD 的祖先；plan 语义摘要仍以 `34e17cb04a53637a` 开头；plan、summary 未改 |
| G2 后 `cmp` 两份 issue-tracker、`git diff --check`、`check-project-leak.py`、`resolve-route 462 --provider claude`、`check-change-documents --repo .` | PASS，退出 0 | 无输出；无输出；退出 0；`["R3"]`、`differences` `{}`、D4；`changes=213 pass=2 gap=0` |
| G2 后定向回归：`test_route_policy`、`test_contract`、`test_required_documents`、`test_review_candidate`、`test_ticket_execution`、`test_matt_install`、`test_host_access`、`test_session_contract` | PASS | 各模块 `OK` |
| G2 后 `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | 预期失败 | 6 个成员与已发的 1.27.0 不一致（两份技能、`execution-adapter`、`greenfield-planning`、tracker 模板、verification 模板）；1.27.0 未进 `origin/main`，由写者在 T02 里按同号重发；全量单测与 smoke 也在重发之后重跑 |
| G2 交还读回：核对 branch、HEAD、工作树后 `AISOFT_SESSION_ID=0d8ca000-ca73-494f-9a93-64fc1b0a4406 codex/tools/aisoft claim-worktree --takeover --branch change/462-review-cadence --worktree /private/tmp/issue-462-review-cadence`，再 `prepare-ticket 462 T02 --provider claude --repo . --resume` | PASS，退出 0 | `change/462-review-cadence`、`9454886be791e414308245b4be535a8036b176d4`、`git status --short` 无输出，0 个 merge；`route-policy.md` SHA256 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，`b54e0d2a..9454886b` 对路由表、plan、summary 的 diff 为空，spec `git_scope` 逐行相同；读回 `"result": "taken-over"`，`"session": "0d8ca000-ca73-494f-9a93-64fc1b0a4406"`，`"last_push_head": null`；`--resume` 退出 0，`ticket_base` 仍为 `55366dec3b2632addb962d600036fffdc829a77e`，T01、T02 回执与围栏 `start` 逐项相同 |
| broker `git.fetch.main`（G2 后重发前） | PASS | `"status": "PASS"`；`origin/main` = `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`，仍是 change_base；`origin/main` 上最新发布仍为 `1.26.0`（35 条），1.27.0 从未进 `origin/main` |
| 同号重发：`git show 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a:usage/bundle.json > usage/bundle.json` 后 `bash codex/tools/usage-bundle.sh --release 1.27.0 --today 2026-12-07 --compatibility minor --notes <同一句>` | PASS，退出 0 | `RELEASED 1.27.0 sha256:e9052fe930179102725ef8bc4d8fd32045f32bb7640a5b014f6380600902e889`；提交 `41e6551934795c1b3a7bc29ab21282c837a391e5`。与首发 1.27.0 相比只变 `bundle_digest`、`released` 与 G2 改过的 6 个成员（两份技能、`execution-adapter`、`greenfield-planning`、tracker 模板、verification 模板）；summary 记重发日期 |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`（重发后） | PASS，退出 0 | `VERIFIED 1.27.0 sha256:e9052fe9…e889`；与 `origin/main` 比对，原 35 条发布逐字节相同，只多 1.27.0；97 个成员集合不变，相对 1.26.0 摘要变化的 9 个成员全在 `git_scope` 内 |
| `cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md`（重发后） | PASS，退出 0 | 无输出 |
| `bash codex/tools/change-template-sync.sh --verify-digest`（重发后） | PASS，退出 0 | `digest: pinned sha256:2bd50c5da9270136ab07928d8534a2ff234b5689f2694eb4ed0c367a487b110b` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（head `41e65519`） | PASS，退出 0 | `Ran 877 tests in 223.311s`，`OK`，无 skip（比首次多 G2 新增的 4 项）；工作树前后干净 |
| `bash codex/tests/smoke.sh`（head `41e6551934795c1b3a7bc29ab21282c837a391e5`，后台运行，期间未改 worktree） | PASS，退出 0 | 耗时 3282 秒（本机 load average 约 17，另有会话并行，比首次 1142 秒慢）；内含 `Ran 877 tests`，`OK`，`PASS: project-leak`，末行 `Codex platform static smoke checks passed.`；日志无 FAIL、GAP、ERROR 行；结束时 HEAD 未变、`git status --short` 为空 |
| `codex/tools/aisoft classify --verify 462`（G2 后） | PASS，退出 0 | `"result": "projected"`，`platform` / `complex`；标签已在首次 `--apply` 投影，未再写 |
| `codex/tools/aisoft resolve-route 462 --provider claude`（G2 后） | PASS，退出 0 | `["R3"]`、D4，`differences` `{}`，`change_control` `production`，`policy_sha256` `e589e3f4…b9ae` |
| `git diff --check 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`（G2 后） | PASS，退出 0 | 无输出 |
| change_base..HEAD 提交路径对照 spec `git_scope`（G2 后，`core.quotePath=false`） | PASS | 17 个提交、0 个 merge；21 个文件全部在 `git_scope` 内；`docs/governance/review-evidence-index.md` 尚未改，按计划在交叉审查 PASS 后的记录提交里追加 |
| #460 断言未改（G2 后）：`git diff 3a4e95d6..HEAD` 对 `test_route_policy.py`、`test_contract.py`、`route_policy.py`、`contract.py` | PASS | diff 为空；`test_session_contract.py` 与 `test_review_candidate.py` 相对 change_base 的删除行均为 0 |
| G3 交回读回：`claim-worktree --takeover`（会话 `6505f88a`） | PASS，退出 0 | 先核对 branch `change/462-review-cadence`、HEAD `0331483a41a47bfaa92c0149fc59ae4674a93359` 与干净的工作树；读回 `"result": "taken-over"`，`"session": "6505f88a-5c7c-4edf-88bc-d420bbb51172"`，`"last_push_head": null` |
| G3 改文字前：`test_session_contract.py`（先在 `test_single_issue_stage_and_first_stage_review_scope` 加两个钉子与 `assertNotIn("计入下一次阶段审查", …)`） | 预期失败，退出 1 | `Ran 29 tests`，`FAILED (failures=1)`，只有该用例失败 |
| G3 改文字后：同一命令 | PASS，退出 0 | `Ran 29 tests`，`OK`；该用例的变异反证读回 `G3 tests=1 rejected_mutations=6 failures=0 errors=0` |
| G3 后路由表字节摘要与回执核对、`git diff --check`、`check-project-leak.py`、定向回归（`test_session_contract`、`test_matt_install`、`test_route_policy`、`test_review_candidate`、`test_ticket_execution`） | PASS | SHA256 仍以 `e589e3f45d68c9ae` 开头；`T01 completed True`，T02 回执的 policy、route、scope 与当前一致，`git_scope` 22 项，plan 语义摘要仍以 `34e17cb04a53637a` 开头；无输出；退出 0；各模块 `OK` |
| G3 后 `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | 预期失败 | 只有 `greenfield-planning.md` 与已发的 1.27.0 不一致；由写者在 T02 里同号重发，并按代码-2 的 P3 改发布说明，之后重跑全量单测与 smoke |
| G3 交还读回：核对 branch、HEAD、工作树后 `AISOFT_SESSION_ID=0d8ca000-ca73-494f-9a93-64fc1b0a4406 codex/tools/aisoft claim-worktree --takeover --branch change/462-review-cadence --worktree /private/tmp/issue-462-review-cadence`，再 `prepare-ticket 462 T02 --provider claude --repo . --resume` | PASS，退出 0 | `change/462-review-cadence`、`ec07f1bcd3651ffecbf5704653785a0aa8161414`、`git status --short` 无输出，0 个 merge；`route-policy.md` SHA256 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，`0331483a..ec07f1bc` 对路由表、plan、summary 的 diff 为空，spec `git_scope` 逐行相同；读回 `"result": "taken-over"`，`"session": "0d8ca000-ca73-494f-9a93-64fc1b0a4406"`，`"last_push_head": null`；`--resume` 退出 0，`ticket_base` 仍为 `55366dec3b2632addb962d600036fffdc829a77e`，T01、T02 回执与围栏 `start` 逐项相同 |
| broker `git.fetch.main`（G3 后重发前） | PASS | `"status": "PASS"`；`origin/main` = `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`，仍是 change_base；最新发布仍为 `1.26.0`（35 条），1.27.0 未进 `origin/main` |
| 同号重发：`git show 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a:usage/bundle.json > usage/bundle.json` 后 `bash codex/tools/usage-bundle.sh --release 1.27.0 --today 2026-12-07 --compatibility minor --notes <改正后的一句>` | PASS，退出 0 | `RELEASED 1.27.0 sha256:cbee667b90bad02440270a6d67ae159a70b71043aa4e3c8468ef59e5d2af7caf`；提交 `087443c3a5ec50ef09b05bbcc6c076727bad590f`。notes 改为「代码审查按风险分档：开发阶段改为阶段审查；生产阶段沿用既有路由，平台仓 complex 逐票交叉审查，项目仓 R3 按 P1 审查、R4 为 human-merge；保留的逐票审查第 3 轮仍 FAIL 交负责人并新增记录核对。」（代码-2 P3）。与上一版 1.27.0 相比只变 `bundle_digest`、`notes` 与 `greenfield-planning.md` 一个成员；summary 的发布说明一句同步 |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`（G3 后） | PASS，退出 0 | `VERIFIED 1.27.0 sha256:cbee667b…7caf`；与 `origin/main` 比对，原 35 条发布逐字节相同，只多 1.27.0；97 个成员集合不变，相对 1.26.0 摘要变化的 9 个成员全在 `git_scope` 内 |
| `cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md`（G3 后） | PASS，退出 0 | 无输出 |
| `bash codex/tools/change-template-sync.sh --verify-digest`（G3 后） | PASS，退出 0 | `digest: pinned sha256:2bd50c5da9270136ab07928d8534a2ff234b5689f2694eb4ed0c367a487b110b` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（head `087443c3`） | PASS，退出 0 | `Ran 877 tests in 208.980s`，`OK`，无 skip（G3 在既有用例里加断言，项数不变）；工作树前后干净 |
| `bash codex/tests/smoke.sh`（head `087443c3a5ec50ef09b05bbcc6c076727bad590f`，后台运行，期间未改 worktree） | PASS，退出 0 | 耗时 513 秒；内含 `Ran 877 tests`，`OK`，`PASS: project-leak`，末行 `Codex platform static smoke checks passed.`；日志无 FAIL、GAP、ERROR 行；结束时 HEAD 未变、`git status --short` 为空 |
| `codex/tools/aisoft classify --verify 462`（G3 后） | PASS，退出 0 | `"result": "projected"`，`platform` / `complex`；未再 `--apply` |
| `codex/tools/aisoft resolve-route 462 --provider claude`（G3 后） | PASS，退出 0 | `["R3"]`、D4，`differences` `{}`，`change_control` `production`，`policy_sha256` `e589e3f4…b9ae` |
| `git diff --check 3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`（G3 后） | PASS，退出 0 | 无输出 |
| change_base..HEAD 提交路径对照 spec `git_scope`（G3 后，`core.quotePath=false`） | PASS | 22 个提交、0 个 merge；21 个文件全部在 `git_scope` 内；`docs/governance/review-evidence-index.md` 尚未改，按计划在交叉审查 PASS 后的记录提交里追加 |
| #460 断言未改（G3 后）：`git diff 3a4e95d6..HEAD` 对 `test_route_policy.py`、`test_contract.py`、`route_policy.py`、`contract.py` | PASS | diff 为空；`test_session_contract.py` 与 `test_review_candidate.py` 相对 change_base 的删除行均为 0 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 部分 | G0 钉子测试（三档表）；G0 与 T02 的 resolve-route 读回 R3、`differences` 为空；交叉审查（推导表未改）待做 |
| AC-2 | 部分 | G0 钉子测试与变异反证、两份 issue-tracker `cmp` 通过；交叉审查待做 |
| AC-3 | 部分 | G0 钉子测试（切换前硬性的阶段审查）；交叉审查待做 |
| AC-4 | 部分 | G0 正向钉子（生产 complex 与平台仓逐票审查不变）；T02 全量单测与 smoke 通过；交叉审查核对 `03` §7、review 列、P1、S1 未改待做 |
| AC-5 | 部分 | G0 钉子测试（`阶段-N`、锚点、阶段记录模板与 verification 模板）与 digest 校验；交叉审查待做 |
| AC-6 | PASS | T01 定向单测 19 项通过，覆盖开发阶段 `implement` 入口、生产 `implement` 入口与开发阶段含 `code-review` 的路由三种情况，开发阶段 `validate_reviews` 只接受空审查列表；反向证明只红在两条开发阶段用例；机械检查（遗漏拒绝）在开发阶段照常 |
| AC-7 | 部分 | G0 钉子测试（开发阶段 `code_reviewer` 缺省 `none`）；T02 全量单测 873 项通过，#460 的 `test_route_policy.py`、`test_contract.py` 与 `route_policy.py`、`contract.py` 自 change_base 无 diff；交叉审查待做；G2 后全量单测 877 项通过，#460 文件仍无 diff；G3 后全量单测 877 项通过，#460 文件仍无 diff |
| AC-8 | PASS | 追加 `1.27.0`，`usage-bundle.sh --verify --baseline-ref origin/main` 通过，原 35 条发布不变；全量单测 873 项与 `bash codex/tests/smoke.sh` 在 `bbda3bf8` 上退出 0；两份 issue-tracker `cmp` 无输出。G2 后同号重发 1.27.0（`e9052fe9…`），`--verify` 通过、原 35 条不变；全量单测 877 项与 smoke 在 `41e65519` 上退出 0；`cmp` 无输出。G3 后再次同号重发 1.27.0（`cbee667b…`，notes 按代码-2 P3 改正），`--verify` 通过、原 35 条不变；全量单测 877 项与 smoke 在 `087443c3` 上退出 0；`cmp` 无输出 |
| AC-9 | 部分 | G0 独立提交后 STOP，交接读回 `taken-over`；首张开始回执（T01，`a4a962f4`）在 G0 之后；G1 前后各一次交接均读回；`classify --verify 462` 读回 `projected`；推送与 PR 为 NOT RUN；交叉审查表与审查证据索引一行待做 |
| AC-10 | 部分 | G0 钉子测试与变异反证（第 3 轮交负责人、记录核对、集成后照旧复审），G1 补 GLOSSARY「交叉审核」并加钉子；T02 全量单测与 smoke 通过；交叉审查核对措辞一致待做 |

## 交叉审查

每轮一行，`exact head` 写 40 位 SHA，实现方与审查方不能是同一提供者。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Claude | Codex `gpt-6.2-astra` / `xhigh` | `e5c5c9b717de3e0c22a85fbd1e9e18a536d128fd` | FAIL | 1. P2 方案审查的启动条件与 #460 冲突：G1 把换写者与开只读审查会话都限定为「按已批准合同进行」，绑定角色的 complex 却要在批准前完成方案审查（`issue-session-flow` 第 96、240 行，`test_session_contract.py` 第 386 行）；2. P2 单 Issue 阶段无法按约定交付覆盖自身代码的阶段审查记录：唯一实现 Issue 兼任规划 Issue 时，终点锚取开审时的 `origin/main`，合并前审漏掉本 PR，合并后审写不回同一 PR（`greenfield-planning` 第 48、92 行，路由表第 208 行）；3. P2 生产项目 R4 被写成必须逐票独立审查：`03` 与 GLOSSARY 把生产 complex 统一写成逐票审，测试钉住，而项目 R4 解析为 `human-merge`、无 `code-review`（`03` 第 456 行，GLOSSARY 第 23 行，`test_session_contract.py` 第 316 行）；4. P2 开发阶段执行入口会跳过负责人明确绑定的代码审查：两份 tracker 与执行适配写成跳过逐票代码审查，与 `issue-session-flow` 要求已绑定 `roles.code_reviewer` 时在 `aisoft open-pr` 前取得结论冲突（tracker 模板第 32 行，执行适配第 92 行，`issue-session-flow` 第 247 行）；5. P2 首次阶段审查的默认范围会漏掉根提交已有的代码：以首个提交为起点时 `git diff` 不显示此后未改的文件，本仓根提交 6 个路径以它为起终点时 diff 为 0 字节（路由表第 208 行）；6. P2 两项关键约束被反转后合同测试仍全绿：「阻断发现已修复或由负责人裁决接受」与「记录与审查原输出一致，没有改写更早的结论」分别在内存中改坏，25 项仍通过（`test_session_contract.py` 第 299、331 行）。处置：待负责人裁决：修复需改治理文字。G1 之后治理文字冻结，写者未修任何发现，未改治理文字或测试 |
| 代码-2 | Claude | Codex `gpt-6.2-astra` / `xhigh` | `ba0adb02e3be0ccebcf6f322168e3a5fcd0a79a0` | FAIL | 代码-1 第 1 条已解决：派单例外分写换写者、方案审查（确认点 1 之前）、代码审查与阶段审查（已批准合同）的启动时机，与 #460 的方案审查时机一致（`issue-session-flow` 第 96 行）；第 2 条未解决，P2：单 Issue 阶段仍可跳过本阶段收口审查。合并前占位「待合并后审查」已解决覆盖自身代码的问题，但 §5 同时允许推迟到下一阶段收口，当前阶段可以没有审查结论就进入下一阶段，命中 spec 反例；建议保留合并前占位，合并后由本阶段收口 Issue 或负责人指定的审查 Issue 完成审查并记录结论，删除可推迟到下一阶段收口的分支，并加反向断言（`greenfield-planning` 第 94 行，路由表第 207 行，spec 第 154 行）；第 3 条已解决：`03` 与 GLOSSARY 已按仓库分写，实测 `resolve_route` 项目仓 R3、R4 的 review 都是 `human-merge`，只有 R3 由 P1 加 `code-review`，平台仓为 `cross-provider`，命中 S1 时为 `cross-provider+security`（`03` 第 457 行，GLOSSARY 第 23 行）；第 4 条已解决：两份 tracker 逐字节相同，tracker、执行适配与平台技能都保留已绑定 `roles.code_reviewer` 在 `aisoft open-pr` 前完成审查（tracker 第 33 行，执行适配第 93 行，平台技能第 32 行）；第 5 条已解决：`03` 与 verification 模板要求以根提交为起点时按对空树的 diff 审初始树并保留两个提交锚点，与路由表相容，模板摘要独立重算一致（`03` 第 456 行，verification 模板第 56 行）；第 6 条已解决：分别在内存中反转路由表的阻断处置、`03` §1 的阻断处置与路由表的记录完整性条款，三次都只有对应测试失败，原文下 29 项全部通过（`test_session_contract.py` 第 448 行）；新增 P3 非阻断：1.27.0 的发布说明仍写「生产 complex 与平台仓保持逐票交叉审查」，扩大了逐票交叉审查范围，采用方可能把项目仓 R4 也理解为必须安排另一 provider 审查；建议改为「生产阶段沿用既有路由：平台仓 complex 逐票交叉审查，项目仓 R3 按 P1 审查，R4 为 `human-merge`」（`usage/bundle.json` 第 18808 行）。处置（交出方判断）：第 2 条仍在负责人「A」批准修完的 6 条之内，由独立受控步骤 G3 修 `greenfield-planning` §5 并加钉子；P3 在下次同号重发 1.27.0 时改 notes；本轮是决策 13 的第 2 轮，修完交第 3 轮，第 3 轮仍 FAIL 停下交负责人。写者未修任何发现 |
| 代码-3 | Claude | Codex `gpt-6.2-astra` / `xhigh` | `01a623531336ee1c8062d943501d266b84ed2f03` | PASS | 代码-2 第 2 条（原代码-1 第 2 条）已解决：实现 PR 先记「待合并后审查」，合并后由本阶段收口 Issue 或负责人指定的审查 Issue 将本阶段记录纳入 `git_scope`，完成审查并回填结论，写入归属与 §2、路由表一致；分别在内存中改坏承载方、允许推迟收口，两次都只有目标测试失败，保留正确条款并重新加入旧的延期选项时 `assertNotIn` 也独立触发失败（`greenfield-planning` 第 94 行，路由表第 210 行，`test_session_contract.py` 第 440 行）；代码-2 的 P3 已解决：1.27.0 的 `notes` 与 summary 的发布说明逐字一致，明确平台仓 complex 逐票交叉审查，项目仓 R3 按 P1 审查、R4 为 `human-merge`，实测路由结果与说明相符（`usage/bundle.json` 第 18808 行，summary 第 51 行）；新发现：无；前两轮已解决项未见回退。处置：无需修复；之后只做记录提交（本表与审查证据索引本票一行），由同一审查会话做记录核对（决策 13） |

代码-1 审查范围：`3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`..`e5c5c9b717de3e0c22a85fbd1e9e18a536d128fd`。审查方已运行：`git` 只读核对 12 笔提交与 21 个文件，`test_session_contract.py`（25 项通过）与内存变异，`resolve-route 462 --provider claude`、`check-change-documents --repo .`、`usage-bundle.sh --verify --baseline-ref origin/main`、两份 issue-tracker `cmp`、`check-project-leak.py`；本轮 NOT RUN：`test_review_candidate.py`、全量单测、smoke、`classify --verify 462`（按候选 verification 读回），记录核对、推送、PR 与 required CI 尚未发生。

代码-1 负责人裁决：2026-12-07 负责人在项目线程回复「A」：代码-1 的 6 条由本票新增的独立受控治理步骤 G2 修复，路由表不动；G2 之后重发 1.27.0、重跑全量单测、smoke 与判级读回，再交 Codex 第 2 轮。上表代码-1 行的结论与处置保持原样，不改写。

代码-2 审查范围：`3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`..`ba0adb02e3be0ccebcf6f322168e3a5fcd0a79a0`，重点为 `e5c5c9b717de3e0c22a85fbd1e9e18a536d128fd`..`ba0adb02e3be0ccebcf6f322168e3a5fcd0a79a0` 的修复 diff 与代码-1 六条，另对全量 diff 回归抽查。审查方已运行：`git` 只读核对（18 笔线性提交，治理文字只在 G0、G1、G2 修改，代码-1 的 FAIL 行自首次记录后逐字节相同）；`test_session_contract.py` 29 项通过，三次独立内存变异，并复核 G2 涉及的 7 个用例拒绝 46 个变异；`resolve-route 462 --provider claude`（R3、D4，`differences` 为空，路由表 SHA256 仍为 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`）、`check-change-documents --repo .` 与只读 Python 校验（plan 语义与 spec `git_scope` 未变，T01 完成记录、T02 原开始回执均匹配；G2 未改 summary，T02 只更新其重发说明一行，front matter 未变）；`usage-bundle.sh --verify --baseline-ref origin/main`、两份 tracker `cmp`、`check-project-leak.py` 均通过，相对 BASE 只追加 1.27.0，原 35 条发布与 97 个成员集合不变，新增行未检出登记项目名或常见凭据模式。本轮 NOT RUN：全量单测、smoke、`classify --verify 462`，按 verification 读回（877 项与 smoke 在 `41e65519` 通过，判级 `projected`，该提交至候选只改 verification）。原样输出末尾另附一段 Codex 记忆引用块（rollout `01a24982-4531-7541-9093-56600d41e1b9`），不涉及结论。

代码-3 审查范围：`3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`..`01a623531336ee1c8062d943501d266b84ed2f03`，重点为 `ba0adb02e3be0ccebcf6f322168e3a5fcd0a79a0`..`01a623531336ee1c8062d943501d266b84ed2f03` 的 diff 与代码-2 两条，另对全量 diff 回归抽查。审查方已运行：`git` 只读核对（23 笔线性提交，21 个变更文件均在 `git_scope` 内，治理文字只在 G0、G1、G2、G3 修改，代码-1、代码-2 的 FAIL 行自各自首次记录起逐字节一致）；`test_session_contract.py` 29 项通过，只读 Python 内存变异（上述两次改坏与 `assertNotIn`），并复核此前 AC-3、AC-10 的三种反向修改均被拒绝；`python3 -B -c` 只读核对固定 Git 对象、路由与回执（路由表 SHA256 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，plan 语义、summary front matter、spec `git_scope` 未变，T01 完成记录与 T02 原开始回执仍有效）；`usage-bundle.sh --verify --baseline-ref origin/main`、`check-change-documents --repo .`、两份 tracker `cmp`、`check-project-leak.py` 均通过，相对 BASE 只追加 1.27.0，原 35 条发布与 97 个成员集合不变，重发摘要 `sha256:cbee667b90bad02440270a6d67ae159a70b71043aa4e3c8468ef59e5d2af7caf`，新增行未检出登记项目名或常见凭据模式。本轮 NOT RUN：全量单测、smoke、`classify --verify 462`，按 verification 读回（877 项与 smoke 在 `087443c3` 通过，判级 `projected`，该提交至受审 head 只改 verification）。原样输出末尾另附一段 Codex 记忆引用块（rollout `01a24982-4531-7541-9093-56600d41e1b9`），不涉及结论。

## 执行记录

`review-candidate` 从下面的围栏读整批 BASE；T01、T02 的开始回执与完成记录都追加进这一个围栏，不另起。`change_base` 已随重放更新。

```aisoft-execution
{
  "change_base": "3a4e95d6e261b9ba84436e737adb1672fbe1ad2a",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 462,
          "branch": "change/462-review-cadence",
          "owner": "0d8ca000-ca73-494f-9a93-64fc1b0a4406",
          "worktree": "/private/tmp/issue-462-review-cadence",
          "provider": "claude",
          "plan_path": "docs/changes/462-review-cadence/plan-review-cadence-261206.md",
          "semantic_hash": "34e17cb04a53637ae4df0d62d72f17b70102c6344183c98abdfa902d0fc2257b"
        },
        "ticket": "T01",
        "ticket_base": "a4a962f4507ac9474cf8e77aa21c051c86b03a81",
        "raw_plan_sha256": "5d6c551e23adbc3be107b99172da36f85555c1f37d9a2fb282ba96e5533e830e",
        "scope": [
          "docs/changes/462-review-cadence/summary-review-cadence-261206.md",
          "docs/changes/462-review-cadence/spec-review-cadence-261206.md",
          "docs/changes/462-review-cadence/plan-review-cadence-261206.md",
          "docs/changes/462-review-cadence/verification-review-cadence-261206.md",
          "skills/aisoft-platform/references/route-policy.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/greenfield-planning.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/issue-session-flow/SKILL.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "08-双工具共存与实施.md",
          "GLOSSARY.md",
          "docs/agents/issue-tracker.md",
          "templates/docs/agents/issue-tracker.md",
          "templates/docs/changes/_template/verification.md",
          "codex/config/change-template-sync.json",
          "codex/runtime/aisoft_loop/review_candidate.py",
          "codex/runtime/tests/test_review_candidate.py",
          "codex/runtime/tests/test_session_contract.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/462/issue-462-d50fc844597184a4-34e17cb04a53637a.md",
        "scratch": ".superpowers/sdd/issue-462-d50fc844597184a4-34e17cb04a53637a",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, executing-plans, verification-before-completion",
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
      "base": "a4a962f4507ac9474cf8e77aa21c051c86b03a81",
      "head": "a5af8fb85db7d3a511146c1c6adfca4759296526",
      "semantic_hash": "34e17cb04a53637ae4df0d62d72f17b70102c6344183c98abdfa902d0fc2257b",
      "validation_sha256": "d88f8994a0fc50ccb22bc3ba58e3d7d8466a557ab936bf7f12088039fd146e2b",
      "ac": {
        "AC-6": "PASS"
      },
      "checks": [
        {
          "command": "PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_review_candidate.py -v",
          "result": "PASS",
          "evidence": "19 tests OK，退出 0。改实现前同命令退出 1，只有新增的 test_development_implement_entry_lists_no_review_axes 与 test_development_route_with_code_review_lists_no_review_axes 失败（['Standards', 'Spec'] != []），新增的生产守卫 test_production_implement_entry_keeps_two_axes 与既有 16 项通过。反向证明：把开发阶段分支条件临时改为 False 后同命令退出 1，只红在上述两条开发阶段用例；逐字节还原（review_candidate.py sha256 6001c042af2ac739b830cba797733620dca88d03f8c5defcf8800ade8a158e16）后复跑 19 tests OK，退出 0。附加变异：条件改为所有 complex 时生产守卫与 3 条既有用例变红。变异均未提交；既有用例断言未改（测试文件 diff 0 删除行）。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py -v",
          "result": "PASS",
          "evidence": "30 tests OK，退出 0。"
        },
        {
          "command": "codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "changes=213 pass=2 gap=0，退出 0（实现提交后、本记录提交前在 worktree 内复跑同一结果）。"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 462,
          "branch": "change/462-review-cadence",
          "owner": "0d8ca000-ca73-494f-9a93-64fc1b0a4406",
          "worktree": "/private/tmp/issue-462-review-cadence",
          "provider": "claude",
          "plan_path": "docs/changes/462-review-cadence/plan-review-cadence-261206.md",
          "semantic_hash": "34e17cb04a53637ae4df0d62d72f17b70102c6344183c98abdfa902d0fc2257b"
        },
        "ticket": "T02",
        "ticket_base": "55366dec3b2632addb962d600036fffdc829a77e",
        "raw_plan_sha256": "9da4f6d883e24f9aba82372199228854ba48e2274512bc1eca2b9c3a9770528f",
        "scope": [
          "docs/changes/462-review-cadence/summary-review-cadence-261206.md",
          "docs/changes/462-review-cadence/spec-review-cadence-261206.md",
          "docs/changes/462-review-cadence/plan-review-cadence-261206.md",
          "docs/changes/462-review-cadence/verification-review-cadence-261206.md",
          "skills/aisoft-platform/references/route-policy.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "skills/aisoft-platform/references/greenfield-planning.md",
          "skills/aisoft-platform/SKILL.md",
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/issue-session-flow/SKILL.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "08-双工具共存与实施.md",
          "GLOSSARY.md",
          "docs/agents/issue-tracker.md",
          "templates/docs/agents/issue-tracker.md",
          "templates/docs/changes/_template/verification.md",
          "codex/config/change-template-sync.json",
          "codex/runtime/aisoft_loop/review_candidate.py",
          "codex/runtime/tests/test_review_candidate.py",
          "codex/runtime/tests/test_session_contract.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/462/issue-462-d50fc844597184a4-34e17cb04a53637a.md",
        "scratch": ".superpowers/sdd/issue-462-d50fc844597184a4-34e17cb04a53637a",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, executing-plans, verification-before-completion",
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
      "checks": [
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main",
          "result": "PASS",
          "evidence": "G3 后同号重发（087443c3）：VERIFIED 1.27.0 sha256:cbee667b90bad02440270a6d67ae159a70b71043aa4e3c8468ef59e5d2af7caf，退出 0；与 origin/main（3a4e95d6）比对原 35 条发布逐字节相同，只多 1.27.0，97 个成员集合不变；notes 按代码-2 P3 改正。此前 bbda3bf8 为 314afe3b…91f7，41e65519 为 e9052fe9…e889。"
        },
        {
          "command": "cmp docs/agents/issue-tracker.md templates/docs/agents/issue-tracker.md",
          "result": "PASS",
          "evidence": "G3 后无输出，退出 0（首发与 G2 后同样无输出）。"
        },
        {
          "command": "bash codex/tools/change-template-sync.sh --verify-digest",
          "result": "PASS",
          "evidence": "G3 后 digest: pinned sha256:2bd50c5da9270136ab07928d8534a2ff234b5689f2694eb4ed0c367a487b110b，退出 0。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v",
          "result": "PASS",
          "evidence": "G3 后在 087443c3a5ec50ef09b05bbcc6c076727bad590f 上 Ran 877 tests in 208.980s，OK，无 skip，退出 0（41e65519 上 877 项 OK，bbda3bf8 上 873 项 OK）。"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "G3 后在 087443c3a5ec50ef09b05bbcc6c076727bad590f 上退出 0，耗时 513 秒；内含 Ran 877 tests OK、PASS: project-leak，末行 Codex platform static smoke checks passed.；运行期间未改 worktree（41e65519 与 bbda3bf8 上同样退出 0）。"
        },
        {
          "command": "codex/tools/aisoft classify --verify 462",
          "result": "PASS",
          "evidence": "首次 --apply 返回 applied true、result updated；G3 后 --verify 读回 result projected，change_type platform，complexity complex，退出 0。"
        }
      ]
    }
  }
}
```

## 遗留风险与未完成项

- 安装（Mac 两侧技能重装与漂移读回）、required CI 与项目采用都不在确认点 2 之前执行，未执行一律 NOT RUN。
- 合格标准：每条 acceptance criterion 都有一条真实执行过的命令或一次真实观测支撑；不得把 NOT RUN 改写为通过。
