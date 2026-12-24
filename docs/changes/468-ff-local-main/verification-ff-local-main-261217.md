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
status: pending
branch: change/468-ff-local-main
created: 2026-12-17
updated: 2026-12-17
---

# #468 收尾快进本机主 checkout · 验证记录

## 基线与范围

- Commit SHA：交叉审查的 exact head 记在「交叉审查」表。
- 基线：开票时 broker `git.fetch.main` 读回 `origin/main` = `e91d62e8487779bda7227268684541a821440f2d`，worktree 由它创建，也是 change_base。
- 环境：Mac 本机，worktree `/private/tmp/issue-468-ff-local-main`，branch `change/468-ff-local-main`。
- 本记录负责证明的 acceptance criteria：AC-1 至 AC-7 的真实执行结果。

## 会话记录

按阶段一行，记录实际读回，不写计划值。

| 阶段 | 会话 | provider | 型号 / 推理强度（读回） | 范围或 head | 结果 |
|---|---|---|---|---|---|
| 写合同 | Claude Code `e1e85071-2e27-498b-8916-2189dfe3ac27`（桌面会话 `local_d459cbd0-eb23-429c-bdbb-46c8820af9ae`） | claude | `claude-opus-5-5` / `xhigh`（2026-12-17 `get_session self` 读回；负责人裁决按 xhigh 执行） | change_base 起的四份映射文档 | 2026-12-17 负责人批准，合同已改为 `approved` |
| 治理步骤 G0 | 同上 | claude | 同上 | change_base 起的 G0 治理 diff（本行所在提交） | 独立提交后 STOP，交全新会话接手 T01 |
| 交接 | 交出方 `e1e85071-2e27-498b-8916-2189dfe3ac27` → 接手方 `ba6b0408-a49a-4eae-bfd2-593216663b42` | claude | 不适用 | 交出 head `7eecec8aeb5ce5981913b1550adcec73c39fc133` | 接手方核对 branch、HEAD 与工作树干净均与交接说明一致后 `claim-worktree --takeover`，读回 `taken-over`、owner session 为接手方；交出方停写 |
| 实现 T01 | Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42`（Herdr 终端 `t1cx`，空间「#468 T01 实施」） | claude | `claude-opus-5-5` / `xhigh`（本会话 transcript 读回 `"model":"claude-opus-5-5"`、`"effort":"xhigh"`；`hc get t1cx` 读回启动 argv 为 `claude --model claude-opus-5-5 --effort xhigh`） | `ticket_base` `7eecec8aeb5ce5981913b1550adcec73c39fc133`；发布提交 `6b87971b0751a9452d301b009af32449bf38780d`；候选 head 为本行所在提交 | 进行中：情景演练、发布、全量验证与判级投影完成，Ticket graph T01 保持 in-progress；交叉审查待做 |
| 交叉审查 代码-1 | Codex，Herdr 空间「#468 Codex 交叉审查」终端 `t1cz`（只读） | codex | `gpt-6.2-astra` / `xhigh`（状态栏读回 `GPT-6.2-Astra xhigh`，审查方自报同值；`hc get t1cz` 读回 argv `codex --no-daemon -m gpt-6.2-astra -c model_reasoning_effort="xhigh" -s read-only -a never`，v0.177.4） | `e91d62e8487779bda7227268684541a821440f2d`..`798fe449bb41566faad4d9d4053400f0ca4dd831` | FAIL，见「交叉审查」；三条阻断项要改已批准的候选 A，停下待负责人裁决 |
| 交回（治理步骤 G1） | 交出方 `ba6b0408-a49a-4eae-bfd2-593216663b42` → 接手方 `e1e85071-2e27-498b-8916-2189dfe3ac27` | claude | 不适用 | 交回 head 为本行所在提交，写在交接说明里 | 负责人 2026-12-17 11:45（UTC+8）在项目聊天回复「A」，原话只有这一个字母；回复的是协调会话转述的三选一：「A（推荐）：三条一起修，然后重新验证、再审一轮」「A2：先修前两条，远端名另开 Issue」「B：接受风险继续」。含义：授权独立受控治理步骤 G1 修订候选 A（快进加 `--no-overwrite-ignore`；检查与报告用 `git status --porcelain --untracked-files=all`；第 1 步改为按 `git.fetch.main` 回执的远端确认合并），G1 由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用；G1 之后交还本会话，沿用原开始回执续做 T01：同号重发 1.28.0、按修订后的 spec「情景与预期」补演练、重跑全量单测、smoke、文档检查与判级读回，再用同一终端 `t1cz` 做第 2 轮审查 |
| 治理步骤 G1 | Claude Code `e1e85071-2e27-498b-8916-2189dfe3ac27`（交回后 `--takeover` 接手） | claude | `claude-opus-5-5` / `xhigh`（同写合同行） | 基于交回 head `7d5c37ea189aee7916d15bd4221af0dafb433d63`；G1 治理 diff 为本行所在提交 | 完成，独立提交后 STOP；之后交还 `ba6b0408-a49a-4eae-bfd2-593216663b42` 续做 T01（沿用原开始回执） |
| 交还（G1 之后） | 交出方 `e1e85071-2e27-498b-8916-2189dfe3ac27`（已停写）→ 接手方 Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42` | claude | `claude-opus-5-5` / `xhigh`（同「实现 T01」行） | 交出 head `33cf38d7acf0a6491a27155230796212c1b9a8ba`；`git show 33cf38d7` 重读 G1 diff，plan、summary、`route-policy.md` 未动，`git_scope` 一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方，见「执行结果」 |
| 实现 T01（G1 之后） | Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42`（Herdr 终端 `t1cx`） | claude | `claude-opus-5-5` / `xhigh`（同上） | 沿用 `ticket_base` `7eecec8aeb5ce5981913b1550adcec73c39fc133`；同号重发提交 `c8c277dfc449d5be8b06270ce91105ebb098d982`；候选 head 为本行所在提交 | 进行中：同号重发、G1 后演练、全量验证与判级读回完成，Ticket graph T01 保持 in-progress；代码-2 待做 |
| 交叉审查 代码-2 | Codex，同一终端 `t1cz`（只读，第 2 轮） | codex | `gpt-6.2-astra` / `xhigh`（状态栏读回 `GPT-6.2-Astra xhigh`，审查方自报同值） | `e91d62e8487779bda7227268684541a821440f2d`..`092f67ed2be634a20867e3ee83ff3e5c3073d9ba` | FAIL，见「交叉审查」；两条新 P2 要改已批准的候选 A，停下待负责人裁决 |
| 交回（治理步骤 G2） | 交出方 `ba6b0408-a49a-4eae-bfd2-593216663b42` → 接手方 `e1e85071-2e27-498b-8916-2189dfe3ac27` | claude | 不适用 | 交回 head 为本行所在提交，写在交接说明里 | 负责人 2026-12-17 12:47（UTC+8）在项目聊天回复「A」，原话只有这一个字母；回复的是协调会话转述的三选一：「A（推荐）：两条一起修，做第 3 轮审查。这是最后一轮，再不通过就由你裁决」「A2：先修第一条，第二条另开 Issue」「B：接受风险，不推荐」。含义：授权治理步骤 G2 修订候选 A：取回后用 `git rev-parse --verify 'refs/remotes/<remote>/main^{commit}'` 固定目标 SHA，第 1 步验证 merge、第 2 步祖先检查与快进都用它，成功条件改为 `HEAD` 等于它，`git status -sb` 只用于报告；G2 由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用；G2 之后交还本会话，沿用原开始回执续做 T01，再做代码-3（最后一轮） |
| 治理步骤 G2 | Claude Code `e1e85071-2e27-498b-8916-2189dfe3ac27`（交回后 `--takeover` 接手） | claude | `claude-opus-5-5` / `xhigh`（同写合同行） | 基于交回 head `0dbaf9ee167a17e9ebfa7798b94ab2f77425f030`；G2 治理 diff 为本行所在提交 | 完成，独立提交后 STOP；之后交还 `ba6b0408-a49a-4eae-bfd2-593216663b42` 续做 T01（沿用原开始回执）并做代码-3 |
| 交还（G2 之后） | 交出方 `e1e85071-2e27-498b-8916-2189dfe3ac27`（已停写）→ 接手方 Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42` | claude | `claude-opus-5-5` / `xhigh`（同「实现 T01」行） | 交出 head `5b827599be5f5dde33c5b91562bd19f73920a24e`；`git show 5b827599` 重读 G2 diff，plan、summary、`route-policy.md` 相对 `0dbaf9ee` 零 diff，`git_scope` 一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方，见「执行结果」 |
| 实现 T01（G2 之后） | Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42`（Herdr 终端 `t1cx`） | claude | `claude-opus-5-5` / `xhigh`（同上） | 沿用 `ticket_base` `7eecec8aeb5ce5981913b1550adcec73c39fc133`；同号重发提交 `7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d`；候选 head 为本行所在提交 | 进行中：同号重发、G2 后演练、全量验证与判级读回完成，Ticket graph T01 保持 in-progress；代码-3 待做 |
| 交叉审查 代码-3 | Codex，同一终端 `t1cz`（只读，第 3 轮，最后一轮） | codex | `gpt-6.2-astra` / `xhigh`（状态栏读回 `GPT-6.2-Astra xhigh`，审查方自报同值） | `e91d62e8487779bda7227268684541a821440f2d`..`a40b39f95de5ae8af406338f7f1016ae38a129d6` | FAIL，见「交叉审查」；第 3 轮仍 FAIL，剩余两条 P2 原样交负责人裁决，未修 |
| 交回（治理步骤 G3） | 交出方 `ba6b0408-a49a-4eae-bfd2-593216663b42` → 接手方 `e1e85071-2e27-498b-8916-2189dfe3ac27` | claude | 不适用 | 交回 head 为本行所在提交，写在交接说明里 | 负责人 2026-12-17 14:05（UTC+8）在项目聊天回复「按你的推荐 A1。」（同一条消息后面另有一个关于为什么要快进本地目录的提问，由协调会话回答，不属于裁决）；回复的是协调会话转述的三选一：「A1（推荐）：两条一起修，再让 Codex 只审这次改动（第 4 轮，需要你破例同意）。之后如果只剩误停类的问题，就记为遗留风险，不再审」「A2：两条一起修，不再审查，你直接接受」「B：不修，记为遗留风险，直接进确认点 2」。含义：授权治理步骤 G3 修订候选 A，修代码-3 的两条 P2（第 2 步祖先检查左边用 `HEAD`；停下后从第 1 步重新取回、重新固定 `<target>`），并破例授权代码-4，只审 G3 的改动；代码-4 若只剩误停类发现，记为遗留风险，不再开新一轮；G3 由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用；G3 之后交还本会话，沿用原开始回执续做 T01，再交 Codex 做代码-4 |
| 治理步骤 G3 | Claude Code `e1e85071-2e27-498b-8916-2189dfe3ac27`（交回后 `--takeover` 接手） | claude | `claude-opus-5-5` / `xhigh`（同写合同行） | 基于交回 head `d6a35a1fb4ee4bfa0312f4f0aaa4a0c0a83c1118`；G3 治理 diff 为本行所在提交 | 完成，独立提交后 STOP；之后交还 `ba6b0408-a49a-4eae-bfd2-593216663b42` 续做 T01（沿用原开始回执）并做代码-4（只审 G3 改动） |
| 交还（G3 之后） | 交出方 `e1e85071-2e27-498b-8916-2189dfe3ac27`（已停写）→ 接手方 Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42` | claude | `claude-opus-5-5` / `xhigh`（同「实现 T01」行） | 交出 head `d4f6e7af001ea5000064661ca965783b7d5a1038`；`git show d4f6e7af` 重读 G3 diff，plan、summary、`route-policy.md` 相对 `d6a35a1f` 零 diff，`git_scope` 一致 | `claim-worktree --takeover` 读回 `taken-over`，owner `session` 为接手方，见「执行结果」 |
| 实现 T01（G3 之后） | Claude Code `ba6b0408-a49a-4eae-bfd2-593216663b42`（Herdr 终端 `t1cx`） | claude | `claude-opus-5-5` / `xhigh`（同上） | 沿用 `ticket_base` `7eecec8aeb5ce5981913b1550adcec73c39fc133`；同号重发提交 `2b7a180394d63b050ad34a8e67f48ea96d4c3b56`；候选 head 为本行所在提交 | 进行中：同号重发、G3 后演练、全量验证与判级读回完成，Ticket graph T01 保持 in-progress；代码-4 待做 |
| 交叉审查 代码-4 | Codex，同一终端 `t1cz`（只读，第 4 轮；负责人破例授权的聚焦审查） | codex | `gpt-6.2-astra` / `xhigh`（状态栏读回 `GPT-6.2-Astra xhigh`，审查方自报同值） | `e91d62e8487779bda7227268684541a821440f2d`..`551be906c5bea5a23350f8b0d6917381fa9de191`（重点 `11b8398a`..`551be906`） | PASS，见「交叉审查」；1 条误停类 P3 按负责人 A1 收敛规则记为遗留风险，不再开新一轮 |
| 整合主干（2026-12-24） | Claude Code `e1e85071-2e27-498b-8916-2189dfe3ac27`（桌面会话 `local_d459cbd0-eb23-429c-bdbb-46c8820af9ae`），负责人 2026-12-24 把 PR #469 交回本会话 | claude | `claude-opus-5-5` / `high`（2026-12-24 `get_session self` 读回；低于路由的 `xhigh`，按负责人 12-24 定的模型规则 V1.0 用 high） | 起点 PR head `59e5ccecf44d73385b1eac72551316ea8a228c39`，主干 `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`；整合提交见「整合主干（2026-12-24）」 | 重建 worktree 后新认领（`created`）；整合、复验与记录完成，交 Codex 只读复审 |
| 交叉审查 整合复审 | Codex，Herdr 空间「AISoftPlatform · 跨模型审核」终端 `t1ng`（只读；共用审核工具 2.1 任务 `a333ac21-e5ef-4387-b227-c3742e9c0834`，Codex 线程 `01a2a7ef-775c-7971-a8a6-bc5fbfe431f0`） | codex | `gpt-6.3-astra` / `xhigh`（审核工具回执 `observations` 读回，权限 `read-only` / `never`，`result` 为 `match`；审查方自报同值） | `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`..`34de8090fcb75e29c5849265957244805babcc34`（整合起点 `59e5ccec`） | PASS，2 条记录类 P3，已在本段所在提交修正；见「交叉审查」 |

## 方案阶段核实（确认点 1 前）

- 根因读证：`codex/runtime/aisoft_host_access/broker.py` 的 `_git` 对 `git.fetch.main` 只执行 `git fetch <remote> refs/heads/main:refs/remotes/<remote>/main` 并返回含 `remote_name` 与 `checkout` 的回执；`project_source.py` 注明项目来源复用同一 `HostAccessBroker`。`codex/tools/aisoft` 的 `--repo` 缺省为当前 git 顶层目录。`06` 踩坑 20 记录全部 installer 在源 checkout 落后 upstream 时拒装。
- 本次开票时的回执：`{"checkout": "/Users/benque/MyDocs/AISoftPlatform", "operation": "git.fetch.main", "project": "aisoft-platform", "remote_name": "origin", "status": "PASS"}`。
- 开票正文更正：初稿写了「`git branch -d change/N-…` 因 HEAD 不含 merge 而报未合并」。在会话 scratchpad 的临时仓库里实测：`git worktree add -b change/1-x origin/main` 会把 upstream 设为 `origin/main`，本地 `main` 落后 2 个提交时 `git branch -d change/1-x` 只警告「has been merged to 'refs/remotes/origin/main', but not yet merged to HEAD」并以 0 退出删除。这条后果不成立，已用 broker `gitea.issue.update` 从正文删去，spec 也未采用。
- Matt `triage`、`to-spec`、`to-tickets` 在本机 Claude 插件里标为 `disable-model-invocation`，会话不能调用。判级按 `03` §2 与路由表写进 summary 并发判级评论；spec 与 plan 按平台 change 模板直接编写。路由卡 skills 按路由表照录。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| broker `gitea.issue.list --state open`（查重） | PASS | 开放 Issue 为 #464、#459、#456、#455，没有同题 |
| broker `gitea.issue.create`（入口标签 `triage/needs-triage`） | PASS | Issue #468 已建，http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/468 |
| broker `gitea.issue.update --number 468` | PASS | 删去 `git branch -d` 那条不成立的后果，见上节 |
| broker `git.fetch.main` | PASS | `origin/main` = `e91d62e8487779bda7227268684541a821440f2d` |
| `codex/tools/aisoft change-name 468 ff-local-main` | PASS | `change/468-ff-local-main` |
| `claim-worktree --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main`（`AISOFT_SESSION_ID` 为写合同会话 id） | PASS | `"result": "created"`，session `e1e85071-2e27-498b-8916-2189dfe3ac27` |
| `codex/tools/aisoft resolve-route 468 --provider claude` | PASS | `matched_rules` R3，`differences` 为空；`policy_sha256` `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae` |
| `codex/tools/aisoft classify 468`（文档预检） | PASS | 「文档预检 #468: OK」；路由行与 summary 一致；计划 `set-classification` platform/complex，未写入 |
| `codex/tools/aisoft check-change-documents` | PASS | `result: changes=215 pass=2 gap=0` |
| runtime `parse_plan` | PASS | T01 依赖无，AC-1 至 AC-7，5 条命令 |
| broker `gitea.issue.comment --number 468`（判级与路由） | PASS | 评论 id 25102，以 `> *This was generated by AI during triage.*` 开头；`triage/*` 标签没有 broker 写路径，未改 |
| broker `gitea.issue.labels.set --number 468 --lifecycle spec-review` 并读回 | PASS | 读回 `spec-review`、`triage/needs-triage` |
| 负责人裁决推理强度 | 记录 | 2026-12-17 在本票线程回复「1.路由的模型强度修改为 xhigh。」；`codex/runtime/aisoft_loop/contract.py` 的路由 `effort` 取值只有 medium、high、max，路由卡保持 max，裁决写进 summary `override_reason`，各会话按 xhigh 执行 |
| 确认点 1 | PASS | 2026-12-17 负责人在本票线程先回复「1.路由的模型强度修改为 xhigh。」，再回复「按你的建议修改流程文字」，即按建议只改流程文字、不新增工具并开始实施；summary `status: approved` |
| 批准后重跑 `codex/tools/aisoft classify 468`、`check-change-documents`、`resolve-route 468 --provider claude`；broker `git.fetch.main` | PASS | 文档预检 OK；`changes=215 pass=2 gap=0`；R3，`differences` 为空，`policy_sha256` 未变；`origin/main` 仍为 change_base `e91d62e8` |
| broker `gitea.issue.labels.set --number 468 --lifecycle approved` 并读回 | PASS | 读回 `approved`、`triage/needs-triage` |
| 写合同会话的预演（不替代 T01 的独立演练）：scratchpad 临时仓库按「情景与预期」五个情景跑候选 A 的命令 | PASS | 落后且干净：三条成立，`Fast-forward`，`## main...origin/main`，merge 祖先退出 0；已一致：`Already up to date.`；在 `side` 分支：第一条拦下；未跟踪文件：`?? scratch.txt` 第二条拦下；本地领先：`merge-base --is-ancestor` 退出 1 |
| 写合同会话的预演：把候选 A 套到 scratchpad 里的技能副本，统计收尾节内各钉子短语出现次数 | PASS | 候选 A 的 13 个关键短语、第 9 步报告、「第 7 步不能省」与第 1 步两个既有钉子各出现 1 次；快进出现在 `aisoft complete --project <id> --range <range>` 之前；技能内步骤引用为第 1、3–6、7、6 步，与新编号一致 |
| 治理步骤 G0：改文字前跑 `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v` | PASS（预期红） | 新加两个用例 `test_completion_fast_forwards_main_checkout_before_terminal_tools`、`test_onboarding_and_issue_flow_fast_forward_before_terminal_plan` 失败（`FAILED (failures=2)`，无 error），原因是被钉短语不存在；其余 29 个通过 |
| 治理步骤 G0：按候选 A–D 改四份文件后重跑同一命令 | PASS | `Ran 31 tests`，`OK`；两个新用例内置变异反证（每个被钉短语替换成变体后断言失败，快进挪到 `aisoft complete --project <id> --range <range>` 之后时顺序断言失败）；既有用例零改动，测试文件 diff 为 56 行新增、0 行删除 |
| 治理步骤 G0：spec「候选文字」七段围栏逐字比对 | PASS | 七段在目标文件里各恰好出现一次（候选 A 第 2 步、Red Flags 两条、Common Mistakes 一行、候选 B、候选 C、候选 D 首句、`03` 来历行） |
| 治理步骤 G0：`rg -n "第 [0-9] 步" skills/issue-session-flow/SKILL.md` | PASS | 引用为第 3–6 步、第 1 步（三处）、第 7 步不能省、第 6 步重装读回，都指向新编号；全仓（除 `archive/`、`docs/changes/`）`收尾第` 只剩新写的两处「收尾第 2 步」 |
| 治理步骤 G0：`codex/tools/aisoft resolve-route 468 --provider claude` | PASS | R3、文档义务 D4，`differences` 为空，`policy_sha256` 未变 |
| 治理步骤 G0：`git diff --check e91d62e8487779bda7227268684541a821440f2d` | PASS | 无输出 |
| 治理步骤 G0：`codex/tools/aisoft classify 468` 文档预检 | PASS | 「文档预检 #468: OK」 |
| 交接：`grep -l '468-HANDOFF-YGAT'` 本 worktree 的 Claude transcript 目录 | PASS | 只命中一个文件，会话 id `ba6b0408-a49a-4eae-bfd2-593216663b42`；同一 transcript 读回 `"model":"claude-opus-5-5"`、`"effort":"xhigh"` |
| 交接：`git branch --show-current`、`git rev-parse HEAD`、`git status --porcelain` | PASS | `change/468-ff-local-main`、`7eecec8aeb5ce5981913b1550adcec73c39fc133`、无输出，与交接说明一致 |
| `AISOFT_SESSION_ID=ba6b0408-a49a-4eae-bfd2-593216663b42 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main` | PASS | `"result": "taken-over"`，`"session": "ba6b0408-a49a-4eae-bfd2-593216663b42"`，`last_push_head` 为 null |
| `codex/tools/aisoft prepare-ticket 468 T01 --provider claude`（非 `--resume`） | PASS | `status: prepared`，`ticket_base` `7eecec8aeb5ce5981913b1550adcec73c39fc133`，起始 staged、unstaged、untracked 均为空，`policy_sha256` 未变；回执原样拷进下方 `aisoft-execution` 围栏 |
| T01 情景演练（AC-5）：scratchpad 新建临时仓库，按候选 A 的命令序列逐个情景执行 | PASS | 五个情景（含已修改与未跟踪、领先与分叉两组子情景，共七个）全部与 spec「情景与预期」一致；停下的情景前后状态指纹不变，change worktree 从未被触碰；未动主 checkout 与本 worktree。命令、输出与退出码见下节 |
| broker `git.fetch.main` | PASS | 回执 `remote_name` `origin`、`status` `PASS`；`origin/main` = change_base `e91d62e8487779bda7227268684541a821440f2d`，未前进 |
| `bash codex/tools/usage-bundle.sh --release 1.28.0 --today 2026-12-17 --compatibility minor --notes <一句话>` | PASS | `RELEASED 1.28.0 sha256:98dad8887091f48bfd3ad01d14d864797346714fffa163738044fe51ad41926f`，退出 0；`origin/main` 上最新为 1.27.1，1.28.0 未被占用；发布提交 `6b87971b0751a9452d301b009af32449bf38780d` |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS | `VERIFIED 1.28.0 sha256:98dad8887091f48bfd3ad01d14d864797346714fffa163738044fe51ad41926f`，退出 0；`usage/bundle.json` diff 为 649 行新增、0 行删除，发布由 37 条变为 38 条；97 个成员集合不变，哈希变化的成员只有 `skills/issue-session-flow/SKILL.md`、`skills/aisoft-platform/references/onboarding-runbook.md`、`skills/aisoft-platform/references/getting-started.md` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（发布之后，head `6b87971b`） | PASS | `Ran 879 tests in 224.176s`，`OK`，无 skip，退出 0；工作树前后干净 |
| `command -v rg`；`bash codex/tests/smoke.sh`（head `6b87971b0751a9452d301b009af32449bf38780d`，后台运行，期间未改 worktree） | PASS | `rg` 为 `/opt/homebrew/bin/rg`；smoke 退出 0，耗时 502 秒；内含 `Ran 879 tests`，`OK`，`PASS: project-leak (4 baseline files, 12 hits; site 7 files, 29 hits)`，末行 `Codex platform static smoke checks passed.`；`check-installed-drift.sh --source-only` 的源身份行为 `result: GAP`（change 分支 HEAD 不是缓存 `origin/main` 的祖先、受管源与 main 不同，是改了技能源而未合并的预期状态，安装须在合并后），该步退出 0，其后 6 个 installer 源校验均为 `SOURCE PASS`；结束时 HEAD 未变、`git status --porcelain` 为空 |
| `codex/tools/aisoft check-change-documents` | PASS | `result: changes=215 pass=2 gap=0`，退出 0（发布提交上一次，记录写入后在工作树上复跑一次，结果相同） |
| `codex/tools/aisoft classify 468`（计划） | PASS | 路由行与 summary 一致；「文档预检 #468: OK」；计划 `set-classification` platform/complex，`applied: false` |
| `codex/tools/aisoft classify --apply 468` | PASS | `applied: true`，`result: updated`，platform/complex |
| `codex/tools/aisoft classify --verify 468` | PASS | `result: projected`，`change_type: platform`，`complexity: complex`，退出 0 |
| `git diff --check e91d62e8487779bda7227268684541a821440f2d`（候选 head） | PASS | 无输出，退出 0（记录写入后、提交前在工作树上运行） |
| G1 接手：核对 branch `change/468-ff-local-main`、HEAD `7d5c37ea189aee7916d15bd4221af0dafb433d63` 与干净的工作树，再 `AISOFT_SESSION_ID=e1e85071-2e27-498b-8916-2189dfe3ac27 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main` | PASS | 三项与交回说明一致；读回 `taken-over`，owner `session` 为 `e1e85071-2e27-498b-8916-2189dfe3ac27` |
| G1 写文字前在临时仓库复现代码-1 第 1、2 条 | PASS | 被忽略的本地文件（`.git/info/exclude`）与合并后新跟踪的路径重名：`git status --porcelain` 为空，`git merge --ff-only origin/main` 退出 0，文件内容被换成远端版本；加 `--no-overwrite-ignore` 后报「untracked working tree files would be overwritten」退出 1，文件内容与 `HEAD` 不变，正常落后场景仍退出 0。`status.showUntrackedFiles=no` 时 `git status --porcelain` 为空，加 `--untracked-files=all` 列出 `?? stray.txt`。`git version 2.54.0`。第 3 条读 manifest：两个项目 `git_remote_name` 为 `gitea` |
| G1：先改钉子再跑 `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v` | PASS（预期红） | `FAILED (failures=2)`：`test_completion_fast_forwards_main_checkout_before_terminal_tools` 找不到「远端名取它回执的 `remote_name`」，`test_session_flow_pins_the_verified_merge_before_terminal_apply` 找不到「确认 merge commit **真实存在**于 `<remote>/main`。」 |
| G1：改收尾第 1、2 步后重跑同一命令 | PASS | `Ran 31 tests`，`OK`；钉子新增 `<remote>` 不一定是 `origin`、第 1 步按 `<remote>/main` 确认、`--untracked-files=all`、`--no-overwrite-ignore` 与「报错而不覆盖」、「merge 报错就停下」，各带变异反证；顺序断言改用 `git merge --ff-only --no-overwrite-ignore <remote>/main`；既有 `_assert_terminal_apply` 只把第 1 步那一句由 `origin/main` 改为 `<remote>/main`，其余既有钉子不变 |
| G1：spec「候选文字」七段围栏逐字比对 | PASS | 七段在目标文件里各恰好出现一次；候选 A 现为收尾第 1、2 步整段 |
| G1：`rg -n "第 [0-9] 步" skills/issue-session-flow/SKILL.md` | PASS | 步骤编号引用不变：第 3–6 步、第 1 步、第 7 步不能省、第 6 步重装读回 |
| G1：plan、summary 与 `route-policy.md` 相对交回 head 的 diff | PASS | 零行；T01 开始回执绑定的 plan 语义摘要与 `policy_sha256` 不受影响 |
| G1：`codex/tools/aisoft resolve-route 468 --provider claude`、`classify 468` 文档预检、`check-change-documents`、`git diff --check e91d62e8487779bda7227268684541a821440f2d` | PASS | R3、D4，`differences` 为空，`policy_sha256` 未变；「文档预检 #468: OK」；`changes=215 pass=2 gap=0`；无空白错误 |
| G1 之后的全量单测、smoke 与发布包校验 | NOT RUN | G1 改了发布包成员 `skills/issue-session-flow/SKILL.md`，1.28.0 须在 T01 同号重发后再跑 |
| 交还接手：`git branch --show-current`、`git rev-parse HEAD`、`git status --porcelain` | PASS | `change/468-ff-local-main`、`33cf38d7acf0a6491a27155230796212c1b9a8ba`、无输出，与交还说明一致 |
| `AISOFT_SESSION_ID=ba6b0408-a49a-4eae-bfd2-593216663b42 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main`（G1 之后） | PASS | `"result": "taken-over"`，`"session": "ba6b0408-a49a-4eae-bfd2-593216663b42"` |
| `git show 33cf38d7` 重读 G1 diff；`git diff 7d5c37ea 33cf38d7` 的范围 | PASS | G1 改四个文件：技能收尾第 1、2 步、`test_session_contract.py`、spec 与 verification；plan、summary、`route-policy.md` 零 diff，spec `git_scope` 未变，原开始回执的语义摘要、`policy_sha256` 与 scope 仍适用 |
| broker `git.fetch.main`（G1 之后） | PASS | 回执 `remote_name` `origin`、`status` `PASS`；`origin/main` 仍为 change_base `e91d62e8487779bda7227268684541a821440f2d`，其上最新发布为 1.27.1 |
| 同号重发：`git show origin/main:usage/bundle.json > usage/bundle.json`，再 `bash codex/tools/usage-bundle.sh --release 1.28.0 --today 2026-12-17 --compatibility minor --notes <同一句>` | PASS | `RELEASED 1.28.0 sha256:45c41c7ee45f0226b9f98d4cd9648ce77cd56b419d5a6ec3ece6f3e9232a73cf`，退出 0；与首发 1.28.0（`sha256:98dad8887091f48bfd3ad01d14d864797346714fffa163738044fe51ad41926f`）相比只改两行：`bundle_digest` 与 `skills/issue-session-flow/SKILL.md` 的 sha256，其余字段、37 条旧发布与 97 个成员集合不变；提交 `c8c277dfc449d5be8b06270ce91105ebb098d982` |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`（G1 之后） | PASS | `VERIFIED 1.28.0 sha256:45c41c7ee45f0226b9f98d4cd9648ce77cd56b419d5a6ec3ece6f3e9232a73cf`，退出 0 |
| T01 情景演练 v2（AC-5，G1 之后）：`bash drill-468-v2.sh <scratchpad>/ff-drill-468-v2b` | PASS | 退出 0；十一个情景的实际结论与不变量全部符合预期（`ALL PASS`）。命令、输出与退出码见「T01 情景演练 v2」 |
| 演练 v2 反证 1：把 s3 的预期改成 `DONE` 后重跑 | PASS（预期红） | 退出 1；`RESULT s3: expected=DONE actual=STOP-C1 ... => FAIL`，`SOME FAILED`（代码-1 第 4 条） |
| 演练 v2 反证 2：把快进命令退回 G1 之前的 `git merge --ff-only "${REMOTE}/main"` 后重跑 | PASS（预期红） | 退出 1；s4d、s4e 实际为 `DONE`，判 FAIL，两个情景的 `notes.local` 都被改写成 `from-remote`；修订后的命令下两者保持 `MY-PRIVATE-NOTES` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（G1 之后，head `c8c277df`） | PASS | `Ran 879 tests in 205.211s`，`OK`，无 skip，退出 0；工作树前后干净 |
| `command -v rg`；`bash codex/tests/smoke.sh`（G1 之后，head `c8c277dfc449d5be8b06270ce91105ebb098d982`，后台运行，期间未改 worktree） | PASS | `rg` 为 `/opt/homebrew/bin/rg`；smoke 退出 0，耗时 493 秒；内含 `Ran 879 tests`，`OK`，`PASS: project-leak (4 baseline files, 12 hits; site 7 files, 29 hits)`，末行 `Codex platform static smoke checks passed.`；日志无以 FAIL、ERROR 开头的行，无 Traceback；`check-installed-drift.sh --source-only` 的源身份行仍为 `result: GAP`（未合并 change 分支的预期状态，同首发那次），其后 6 个 installer 源校验均为 `SOURCE PASS`；结束时 HEAD 未变、`git status --porcelain` 为空 |
| `codex/tools/aisoft check-change-documents`（G1 之后） | PASS | `result: changes=215 pass=2 gap=0`，退出 0（重发提交上一次，记录写入后在工作树上复跑一次，结果相同） |
| `codex/tools/aisoft classify --verify 468`（G1 之后） | PASS | `result: projected`，`change_type: platform`，`complexity: complex`，退出 0 |
| `git diff --check e91d62e8487779bda7227268684541a821440f2d`（G1 之后的候选 head） | PASS | 无输出，退出 0（记录写入后、提交前在工作树上运行） |
| G2 接手：核对 branch `change/468-ff-local-main`、HEAD `0dbaf9ee167a17e9ebfa7798b94ab2f77425f030` 与干净的工作树，再 `AISOFT_SESSION_ID=e1e85071-2e27-498b-8916-2189dfe3ac27 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main` | PASS | 三项与交回说明一致；读回 `taken-over`，`session` 为 `e1e85071-2e27-498b-8916-2189dfe3ac27` |
| G2 写文字前在临时仓库复现代码-2 第 1 条 | PASS | 本地误建分支 `origin/main` 并多一个提交：`git merge-base --is-ancestor main origin/main` 退出 0，`git merge --ff-only --no-overwrite-ignore origin/main` 把 `main` 快进到本地分支的 `stray` 提交，git 只警告 `refname 'origin/main' is ambiguous`；`git rev-parse --verify 'refs/remotes/origin/main^{commit}'` 解析到真实远端提交 |
| G2：先改钉子再跑 `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v` | PASS（预期红） | `FAILED (failures=2)`：两个用例都找不到「确认 merge commit **真实存在**于 `<target>`，」 |
| G2：改收尾第 1、2 步后重跑同一命令 | PASS | `Ran 31 tests`，`OK`；钉子新增完整引用解析目标 SHA、「不用短名 `<remote>/main`」、成功条件 `HEAD` 等于 `<target>`、`status -sb` 只写进报告，祖先检查与快进改用 `<target>`，各带变异反证；顺序断言改用 `git merge --ff-only --no-overwrite-ignore <target>`；`_assert_terminal_apply` 只把第 1 步那一句改为 `<target>` |
| G2：按新文字的命令在临时仓库跑同名本地分支情况 | PASS | 固定 `<target>` 后第 1 步祖先检查通过，第 2 步三条成立，快进后 `HEAD` 等于 `<target>`（提交 `merged`），没有落到本地分支的 `stray` 提交。只作写文字时的核对，完整演练由 T01 按新情景表重跑 |
| G2：spec「候选文字」七段围栏逐字比对；`rg -n "第 [0-9] 步" skills/issue-session-flow/SKILL.md` | PASS | 七段各恰好出现一次；步骤编号引用为第 3–6 步、第 1 步两处、第 7 步不能省、跳过第 1 步、第 6 步重装读回，都指向现编号 |
| G2：plan、summary 与 `route-policy.md` 相对交回 head 的 diff | PASS | 零行；T01 开始回执绑定的 plan 语义摘要与 `policy_sha256` 不受影响 |
| G2：`codex/tools/aisoft resolve-route 468 --provider claude`、`classify 468` 文档预检、`check-change-documents`、`git diff --check e91d62e8487779bda7227268684541a821440f2d` | PASS | R3、D4，`differences` 为空，`policy_sha256` 未变；「文档预检 #468: OK」；`changes=215 pass=2 gap=0`；无空白错误 |
| G2 之后的全量单测、smoke 与发布包校验 | NOT RUN | G2 又改了发布包成员 `skills/issue-session-flow/SKILL.md`，1.28.0 须在 T01 同号重发后再跑 |
| 交还接手（G2 之后）：`git branch --show-current`、`git rev-parse HEAD`、`git status --porcelain` | PASS | `change/468-ff-local-main`、`5b827599be5f5dde33c5b91562bd19f73920a24e`、无输出，与交还说明一致 |
| `AISOFT_SESSION_ID=ba6b0408-a49a-4eae-bfd2-593216663b42 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main`（G2 之后） | PASS | `"result": "taken-over"`，`"session": "ba6b0408-a49a-4eae-bfd2-593216663b42"` |
| `git show 5b827599` 重读 G2 diff；`git diff 0dbaf9ee 5b827599` 的范围 | PASS | G2 改四个文件：技能收尾第 1、2 步、`test_session_contract.py`、spec 与 verification；plan、summary、`route-policy.md` 零 diff，spec `git_scope` 未变，原开始回执的语义摘要、`policy_sha256` 与 scope 仍适用 |
| broker `git.fetch.main`（G2 之后） | PASS | 回执 `remote_name` `origin`、`status` `PASS`；`origin/main` 仍为 change_base `e91d62e8487779bda7227268684541a821440f2d`，其上最新发布为 1.27.1 |
| 同号重发（G2 之后）：`git show origin/main:usage/bundle.json > usage/bundle.json`，再 `bash codex/tools/usage-bundle.sh --release 1.28.0 --today 2026-12-17 --compatibility minor --notes <同一句>` | PASS | `RELEASED 1.28.0 sha256:8028e0d631158dbeb2ede629a740e13b7dcaf1f958050b52863bcf4f4307dbfd`，退出 0；与 G1 后那次（`sha256:45c41c7ee45f0226b9f98d4cd9648ce77cd56b419d5a6ec3ece6f3e9232a73cf`）相比只改两行：`bundle_digest` 与 `skills/issue-session-flow/SKILL.md` 的 sha256，其余字段、37 条旧发布与 97 个成员集合不变；提交 `7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d` |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`（G2 之后） | PASS | `VERIFIED 1.28.0 sha256:8028e0d631158dbeb2ede629a740e13b7dcaf1f958050b52863bcf4f4307dbfd`，退出 0 |
| T01 情景演练 v3（AC-5，G2 之后）：`bash drill-468-v3.sh <scratchpad>/ff-drill-468-v3a` | PASS | 退出 0；十五个情景的实际结论与不变量全部符合预期（`ALL PASS`）。脚本 `bash -n` 与 `shellcheck -S warning` 无报告。命令、输出与退出码见「T01 情景演练 v3」 |
| 演练 v3 反证 1：删掉「取回失败即停」那一行后重跑（代码-2 第 4 条） | PASS（预期红） | 退出 1；只有 s0 判 FAIL：`RESULT s0: expected=STOP-FETCH actual=DONE invariant=ok => FAIL`，即取回退出 128 后沿用缓存的远端跟踪分支照样报完成 |
| 演练 v3 反证 2：把第 1、2 步退回 G1 的文字（短名 `${REMOTE}/main` 作目标，读回用 `git status -sb` 不含 `behind` 加祖先检查）后重跑 | PASS（预期红） | 退出 1；只有 s1c、s1d、s1e 判 FAIL：s1c、s1d 为 `actual=DONE invariant=HEAD 不等于 refs/remotes/origin/main`（快进落到同名本地分支或标签指向的本地提交），s1e 为 `actual=STOP-READBACK`（`## main...origin/main [behind 1]`），即代码-2 两条 P2 |
| 演练 v3 反证 3：快进去掉 `--no-overwrite-ignore` 后重跑 | PASS（预期红） | 退出 1；只有 s4d、s4e 判 FAIL（实际 `DONE`），两个情景的 `notes.local` 被改写成 `from-remote`；修订后的命令下两者保持 `MY-PRIVATE-NOTES` |
| 演练 v3 反证 4：把 s3 的预期改成 `DONE` 后重跑 | PASS（预期红） | 退出 1；只有 s3 判 FAIL：`RESULT s3: expected=DONE actual=STOP-C1 invariant=ok => FAIL` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（G2 之后，head `7e7ae89d`） | PASS | `Ran 879 tests in 203.491s`，`OK`，无 skip（日志里只有两个测试名含 skipped，结果均为 ok），退出 0；工作树前后干净 |
| `command -v rg`；`bash codex/tests/smoke.sh`（G2 之后，head `7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d`，后台运行，期间未改 worktree） | PASS | `rg` 为 `/opt/homebrew/bin/rg`；smoke 退出 0，耗时 495 秒；内含 `Ran 879 tests`，`OK`，`PASS: project-leak (4 baseline files, 12 hits; site 7 files, 29 hits)`，末行 `Codex platform static smoke checks passed.`；日志无以 FAIL、ERROR 开头的行，无 Traceback；`check-installed-drift.sh --source-only` 的源身份行仍为 `result: GAP`（未合并 change 分支的预期状态，同前两次），其后 6 个 installer 源校验均为 `SOURCE PASS`；结束时 HEAD 未变、`git status --porcelain --untracked-files=all` 为空 |
| `codex/tools/aisoft check-change-documents`（G2 之后） | PASS | `result: changes=215 pass=2 gap=0`，退出 0（重发提交上一次，记录写入后在工作树上复跑一次，结果相同） |
| `codex/tools/aisoft classify --verify 468`（G2 之后） | PASS | `result: projected`，`change_type: platform`，`complexity: complex`，退出 0 |
| `git diff --check e91d62e8487779bda7227268684541a821440f2d`（G2 之后的候选 head） | PASS | 无输出，退出 0（记录写入后、提交前在工作树上运行） |
| G3 接手：核对 branch `change/468-ff-local-main`、HEAD `d6a35a1fb4ee4bfa0312f4f0aaa4a0c0a83c1118` 与干净的工作树，再 `AISOFT_SESSION_ID=e1e85071-2e27-498b-8916-2189dfe3ac27 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main` | PASS | 三项与交回说明一致；读回 `taken-over`，`session` 为 `e1e85071-2e27-498b-8916-2189dfe3ac27` |
| G3 写文字前在临时仓库复现代码-3 第 1 条 | PASS | 仓库有指向侧枝提交的标签 `main`：`git merge-base --is-ancestor main <target>` 警告 `refname 'main' is ambiguous` 并退出 1；同一状态下 `git merge-base --is-ancestor HEAD <target>` 退出 0 |
| G3：先改钉子再跑 `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v` | PASS（预期红） | `FAILED (failures=1)`：`test_completion_fast_forwards_main_checkout_before_terminal_tools` 找不到「`git merge-base --is-ancestor HEAD <target>` 退出 0」 |
| G3：改第 2 步两处后重跑同一命令 | PASS | `Ran 31 tests`，`OK`；钉子新增「`git merge-base --is-ancestor HEAD <target>` 退出 0」「等人处理后从第 1 步重新开始」「重新固定 `<target>`」，各带变异反证 |
| G3：spec「候选文字」七段围栏逐字比对；`rg -n "第 [0-9] 步" skills/issue-session-flow/SKILL.md` | PASS | 七段各恰好出现一次；步骤编号引用新增「从第 1 步重新开始」，其余不变 |
| G3：plan、summary 与 `route-policy.md` 相对交回 head 的 diff | PASS | 零行；T01 开始回执绑定的 plan 语义摘要与 `policy_sha256` 不受影响 |
| G3：`codex/tools/aisoft resolve-route 468 --provider claude`、`classify 468` 文档预检、`check-change-documents`、`git diff --check e91d62e8487779bda7227268684541a821440f2d` | PASS | R3、D4，`differences` 为空，`policy_sha256` 未变；「文档预检 #468: OK」；`changes=215 pass=2 gap=0`；无空白错误 |
| G3 之后的全量单测、smoke 与发布包校验 | NOT RUN | G3 又改了发布包成员 `skills/issue-session-flow/SKILL.md`，1.28.0 须在 T01 同号重发后再跑 |
| 交还接手（G3 之后）：`git branch --show-current`、`git rev-parse HEAD`、`git status --porcelain --untracked-files=all` | PASS | `change/468-ff-local-main`、`d4f6e7af001ea5000064661ca965783b7d5a1038`、无输出，与交还说明一致 |
| `AISOFT_SESSION_ID=ba6b0408-a49a-4eae-bfd2-593216663b42 codex/tools/aisoft claim-worktree --takeover --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main`（G3 之后） | PASS | `"result": "taken-over"`，`"session": "ba6b0408-a49a-4eae-bfd2-593216663b42"` |
| `git show d4f6e7af` 重读 G3 diff；`git diff d6a35a1f d4f6e7af` 的范围 | PASS | G3 改四个文件：技能收尾第 2 步两处（祖先检查改为 `git merge-base --is-ancestor HEAD <target>`；停下后从第 1 步重新开始、重新固定 `<target>`）、`test_session_contract.py`、spec（候选 A、决定 12、情景表第 1、4 行、风险、AC-4）与 verification；plan、summary、`route-policy.md` 零 diff，spec `git_scope` 未变，原开始回执的语义摘要、`policy_sha256` 与 scope 仍适用 |
| broker `git.fetch.main`（G3 之后） | PASS | 回执 `remote_name` `origin`、`status` `PASS`；`origin/main` 仍为 change_base `e91d62e8487779bda7227268684541a821440f2d`，其上最新发布为 1.27.1 |
| 同号重发（G3 之后）：`git show origin/main:usage/bundle.json > usage/bundle.json`，再 `bash codex/tools/usage-bundle.sh --release 1.28.0 --today 2026-12-17 --compatibility minor --notes <同一句>` | PASS | `RELEASED 1.28.0 sha256:75260fe61abe9d412ed86dadab772c887677ee4aa610d49e613617156ad55bb5`，退出 0；与 G2 后那次（`sha256:8028e0d631158dbeb2ede629a740e13b7dcaf1f958050b52863bcf4f4307dbfd`）相比只改两行：`bundle_digest` 与 `skills/issue-session-flow/SKILL.md` 的 sha256（`9ac10883df3e28a23cd424c367080c25d2a4db5d84645348b5a43ca1bfa7e1b3`，等于该文件的 `shasum -a 256`），其余字段、37 条旧发布与 97 个成员集合不变；提交 `2b7a180394d63b050ad34a8e67f48ea96d4c3b56` |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`（G3 之后） | PASS | `VERIFIED 1.28.0 sha256:75260fe61abe9d412ed86dadab772c887677ee4aa610d49e613617156ad55bb5`，退出 0 |
| T01 情景演练 v4（AC-5，G3 之后）：`bash drill-468-v4.sh <scratchpad>/ff-drill-468-v4a` | PASS | 退出 0；十九个情景的实际结论与不变量全部符合预期（`ALL PASS`）。脚本 `bash -n` 与 `shellcheck -S warning` 无报告。命令、输出与退出码见「T01 情景演练 v4」 |
| 演练 v4 反证 1：把第 2 步祖先检查与分叉计数的左端退回短名 `main` 后重跑（代码-3 第 1 条） | PASS（预期红） | 退出 1；只有 s1f、s2b、s5c 判 FAIL：s1f、s2b 为 `actual=STOP-C3`（短名 `main` 被标签抢先解析，落后与已在目标都误停），s5c 为 `actual=STOP-READBACK`（标签指向 `<target>`，第三条被误放行，`--ff-only` 报 `Already up to date.`，靠 `HEAD` 不等于 `<target>` 的读回才停下） |
| 演练 v4 反证 2：把恢复点退回「从本步继续」（人处理后只重跑第 2 步，沿用停下前的 `<target>`）后重跑（代码-3 第 2 条） | PASS（预期红） | 退出 1；只有 s4f 判 FAIL：`RESULT s4f: expected=STOP-C2>DONE actual=STOP-C2>STOP-C3 invariant=ok => FAIL`，旧 `<target>` 下 `git merge-base --is-ancestor HEAD <target>` 退出 1、计数 `1 0`，误报本地领先 |
| 演练 v4 反证 3：删掉「取回失败即停」那一行后重跑（代码-2 第 4 条） | PASS（预期红） | 退出 1；只有 s0 判 FAIL：`RESULT s0: expected=STOP-FETCH actual=DONE invariant=ok => FAIL` |
| 演练 v4 反证 4：把第 1 步目标与成功读回退回 G1 的写法（短名 `${REMOTE}/main` 作目标，读回用 `git status -sb` 不含 `behind` 加祖先检查）后重跑（代码-2 两条 P2） | PASS（预期红） | 退出 1；只有 s1c、s1d、s1e 判 FAIL：s1c、s1d 为 `actual=DONE invariant=HEAD 不等于 refs/remotes/origin/main`，s1e 为 `actual=STOP-READBACK invariant=停下后状态被改变`（已快进后误停，与 v3 反证 2 相同） |
| 演练 v4 反证 5：快进去掉 `--no-overwrite-ignore` 后重跑（代码-1 第 1 条） | PASS（预期红） | 退出 1；只有 s4d、s4e 判 FAIL（实际 `DONE`），`notes.local` 被改写成 `from-remote` |
| 演练 v4 反证 6：把 s3 的预期改成 `DONE` 后重跑 | PASS（预期红） | 退出 1；只有 s3 判 FAIL：`RESULT s3: expected=DONE actual=STOP-C1 invariant=ok => FAIL` |
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`（G3 之后，head `2b7a1803`） | PASS | `Ran 879 tests in 322.136s`，`OK`，无 skip（日志里只有两个测试名含 skipped，结果均为 ok），退出 0；工作树前后干净（与演练 v4 同时运行） |
| `command -v rg`；`bash codex/tests/smoke.sh`（G3 之后，head `2b7a180394d63b050ad34a8e67f48ea96d4c3b56`，后台运行，期间未改 worktree） | PASS | `rg` 为 `/opt/homebrew/bin/rg`；smoke 退出 0，耗时 1408 秒（内含全量单测 `Ran 879 tests in 738.733s`，比前几次慢，原因未查）；内含 `OK`，`PASS: project-leak (4 baseline files, 12 hits; site 7 files, 29 hits)`，末行 `Codex platform static smoke checks passed.`；日志无以 FAIL、ERROR 开头的行，无 Traceback；`check-installed-drift.sh --source-only` 的源身份行仍为 `result: GAP`（未合并 change 分支的预期状态，同前三次），其后 6 个 installer 源校验均为 `SOURCE PASS`；结束时 HEAD 未变、`git status --porcelain --untracked-files=all` 为空 |
| `codex/tools/aisoft check-change-documents`（G3 之后） | PASS | `result: changes=215 pass=2 gap=0`，退出 0（重发提交上一次，记录写入后在工作树上复跑一次，结果相同） |
| `codex/tools/aisoft classify --verify 468`（G3 之后） | PASS | `result: projected`，`change_type: platform`，`complexity: complex`，退出 0 |
| `git diff --check e91d62e8487779bda7227268684541a821440f2d`（G3 之后的候选 head） | PASS | 无输出，退出 0（记录写入后、提交前在工作树上运行） |

## T01 情景演练（AC-5）

在本会话 scratchpad 的全新目录里，用 `GIT_CONFIG_GLOBAL` 指向临时配置的独立 git 环境，每个情景从零建：一个裸仓库作远端，
远端 `main` 上有一个 `--no-ff` 合并（模拟 PR 在网页上合并），一个落后的主 checkout，以及从它建出的 change worktree。
取回用与 broker `git.fetch.main` 相同的 refspec，只移动远端跟踪分支。驱动脚本在 change worktree 里用 `git worktree list`
第一行定位主 checkout，然后按候选 A 的顺序执行：三条前置条件逐条检查，前一条不成立就停下、不再执行后面的命令；
都成立才 `git merge --ff-only`，再读回 `git status -sb` 与第 1 步 merge 的祖先关系。每个情景前后各取一次主 checkout
（HEAD、分支、porcelain、stash 列表）与 change worktree（HEAD、porcelain）的状态指纹。

| 情景 | spec 预期 | 实际 |
|---|---|---|
| s1 在 `main`、干净、落后 | 快进成功；`git status -sb` 不含 `behind`；第 1 步的 merge 是 `HEAD` 的祖先 | 三条前置均退出 0；`Fast-forward`；`## main...origin/main`；merge 祖先检查退出 0 |
| s2 在 `main`、干净、已一致 | `--ff-only` 输出 Already up to date，读回同上 | `Already up to date.`；`## main...origin/main`；merge 祖先检查退出 0 |
| s3 当前分支不是 `main` | 停在第一条，报告分支名，不切换 | 读到 `side`，停下；前后状态指纹相同 |
| s4a 有已修改的文件 | 停在第二条，报告 porcelain 输出，不 stash | ` M f.txt`，停下；stash 列表为空，前后状态指纹相同 |
| s4b 有未跟踪的文件 | 同上 | `?? scratch.txt`，停下；stash 列表为空，前后状态指纹相同 |
| s5a 本地 `main` 领先 | 第三条退出 1，停下报告，不 reset | `merge-base --is-ancestor` 退出 1，`rev-list --left-right --count` 为 `1 0`；前后状态指纹相同 |
| s5b 本地 `main` 与远端分叉 | 同上 | 退出 1，计数 `1 2`；前后状态指纹相同 |

驱动脚本（未入库，原文如下）：

```bash
#!/bin/bash
# #468 T01 情景演练：按 skills/issue-session-flow/SKILL.md 收尾第 2 步（候选 A）的命令序列，
# 在全新的临时仓库里逐个情景执行。只写 $1 指定的新目录，不碰任何真实仓库。
set -u
ROOT="$1"
mkdir "$ROOT" || exit 2
export GIT_CONFIG_GLOBAL="$ROOT/gitconfig"
export GIT_CONFIG_NOSYSTEM=1
cat > "$GIT_CONFIG_GLOBAL" <<'EOF'
[user]
	name = drill
	email = drill@example.invalid
[init]
	defaultBranch = main
[advice]
	detachedHead = false
EOF

# 打印命令、原样输出与退出码；输出存进 OUT，退出码存进 RC。
cap() {
  printf '$ %s\n' "$*"
  OUT=$("$@" 2>&1); RC=$?
  [ -n "$OUT" ] && printf '%s\n' "$OUT"
  printf '[exit %d]\n' "$RC"
  return "$RC"
}

# 远端 main 上有一个 --no-ff 合并（模拟 PR 在网页上合并）；主 checkout 落后，另有一个 change worktree。
setup() {
  local d="$1"
  mkdir "$d"
  git init -q --bare "$d/remote.git"
  git clone -q "$d/remote.git" "$d/seed" 2>/dev/null
  ( cd "$d/seed" && echo base > f.txt && git add f.txt && git commit -qm base && git push -q origin main )
  git clone -q "$d/remote.git" "$d/main-checkout"
  git -C "$d/main-checkout" worktree add -q -b change/1-x "$d/issue-1-x" origin/main
  ( cd "$d/seed" && git checkout -q -b change/1-x && echo feat >> f.txt && git commit -qam feat \
      && git checkout -q main && git merge -q --no-ff -m "Merge pull request #1" change/1-x && git push -q origin main )
  MERGE=$(git -C "$d/seed" rev-parse HEAD)
}

snapshot() {  # 主 checkout 与 change worktree 的状态指纹
  local mc="$1" wt="$2"
  printf 'mc_head=%s mc_branch=%s mc_porcelain=[%s] mc_stash=[%s] wt_head=%s wt_porcelain=[%s]' \
    "$(git -C "$mc" rev-parse HEAD)" "$(git -C "$mc" branch --show-current)" \
    "$(git -C "$mc" status --porcelain | tr '\n' ';')" "$(git -C "$mc" stash list | tr '\n' ';')" \
    "$(git -C "$wt" rev-parse HEAD)" "$(git -C "$wt" status --porcelain | tr '\n' ';')"
}

# 候选 A 的命令序列。会话站在 change worktree 里开始。
drill() {
  local d="$1" wt="$1/issue-1-x" mc remote
  cd "$wt" || return 2
  echo "# 定位主 checkout（会话当前目录 = change worktree）"
  cap git worktree list
  mc=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
  echo "主 checkout = $mc"
  echo "# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同"
  remote=origin
  cap git -C "$mc" fetch -q "$remote" "refs/heads/main:refs/remotes/$remote/main"
  echo "# 第 1 步：merge 在 ${remote}/main 上"
  cap git -C "$mc" merge-base --is-ancestor "$MERGE" "$remote/main"
  echo "# 第 2 步，前置状态快照"
  local before; before=$(snapshot "$mc" "$wt"); echo "before: $before"
  cd "$mc" || return 2
  echo "\$ cd $mc"
  local verdict
  cap git branch --show-current
  if [ "$OUT" != main ]; then
    verdict="STOP@条件1：当前分支是 '$OUT'，不是 main；不切换"
  else
    cap git status --porcelain
    if [ -n "$OUT" ]; then
      verdict="STOP@条件2：git status --porcelain 有输出；不 stash"
    elif ! cap git merge-base --is-ancestor main "$remote/main"; then
      cap git rev-list --left-right --count "main...$remote/main"
      verdict="STOP@条件3：本地 main 不是 ${remote}/main 的祖先（左=本地独有，右=远端独有：${OUT}）；不 reset"
    else
      cap git merge --ff-only "$remote/main"
      cap git status -sb
      local first; first=$(printf '%s\n' "$OUT" | head -1)
      if printf '%s' "$first" | grep -q behind; then
        verdict="STOP@读回：仍含 behind"
      elif ! cap git merge-base --is-ancestor "$MERGE" HEAD; then
        verdict="STOP@读回：第 1 步的 merge 不是 HEAD 的祖先"
      else
        verdict="DONE：快进完成，status 首行不含 behind，merge 是 HEAD 的祖先"
      fi
    fi
  fi
  local after; after=$(snapshot "$mc" "$wt"); echo "after:  $after"
  echo "VERDICT: $verdict"
  if [ "${verdict%%：*}" != DONE ]; then
    [ "$before" = "$after" ] && echo "INVARIANT: 停下后主 checkout 与 change worktree 状态未变" \
                             || echo "INVARIANT VIOLATION: 状态被改变"
  else
    [ "${before#*wt_head=}" = "${after#*wt_head=}" ] && echo "INVARIANT: change worktree 未被触碰（HEAD 与 porcelain 未变）" \
                                                    || echo "INVARIANT VIOLATION: change worktree 被改变"
  fi
}

scenario() {
  local id="$1" title="$2" prep="$3"
  echo
  echo "================ 情景 ${id}：${title}"
  ( setup "$ROOT/$id"
    echo "# 情景准备：${prep:-（无，主 checkout 在 main、干净、落后）}"
    [ -n "$prep" ] && ( cd "$ROOT/$id/main-checkout" && eval "$prep" )
    drill "$ROOT/$id" )
}

scenario s1  "在 main、干净、落后 <remote>/main" ""
scenario s2  "在 main、干净、已与 <remote>/main 一致" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main"
scenario s3  "当前分支不是 main" "git switch -q -c side"
scenario s4a "有已修改的文件" "echo local-edit >> f.txt"
scenario s4b "有未跟踪的文件" "echo scratch > scratch.txt"
scenario s5a "本地 main 领先 <remote>/main" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main && echo local > l.txt && git add l.txt && git commit -qm local-only"
scenario s5b "本地 main 与 <remote>/main 分叉" \
  "echo local > l.txt && git add l.txt && git commit -qm local-only"
```

运行 `bash drill-468.sh <scratchpad>/ff-drill-468-b` 退出 0，输出原样如下（第一次在 `ff-drill-468-a` 运行时脚本因 bash 把紧跟变量名的全角字符读进变量名而在打印标题时退出，未执行任何情景；给变量加花括号后换新目录重跑）：

```text
================ 情景 s1：在 main、干净、落后 <remote>/main
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s1/main-checkout 3fcb424 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s1/issue-1-x     3fcb424 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s1/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s1/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s1/main-checkout merge-base --is-ancestor d661dcd428999bab72ff5a021cbb2544951c5911 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=3fcb424e05bff1af2e02f923d92b25f6a1c725b7 mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=3fcb424e05bff1af2e02f923d92b25f6a1c725b7 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s1/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 0]
$ git merge --ff-only origin/main
Updating 3fcb424..d661dcd
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
$ git status -sb
## main...origin/main
[exit 0]
$ git merge-base --is-ancestor d661dcd428999bab72ff5a021cbb2544951c5911 HEAD
[exit 0]
after:  mc_head=d661dcd428999bab72ff5a021cbb2544951c5911 mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=3fcb424e05bff1af2e02f923d92b25f6a1c725b7 wt_porcelain=[]
VERDICT: DONE：快进完成，status 首行不含 behind，merge 是 HEAD 的祖先
INVARIANT: change worktree 未被触碰（HEAD 与 porcelain 未变）

================ 情景 s2：在 main、干净、已与 <remote>/main 一致
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s2/main-checkout 20aa8b6 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s2/issue-1-x     68f61bb [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s2/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s2/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s2/main-checkout merge-base --is-ancestor 20aa8b6438edd27469d30277662aaa4855956454 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=20aa8b6438edd27469d30277662aaa4855956454 mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=68f61bb6acc62293b7dce9f6670b7a722b4486d8 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s2/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 0]
$ git merge --ff-only origin/main
Already up to date.
[exit 0]
$ git status -sb
## main...origin/main
[exit 0]
$ git merge-base --is-ancestor 20aa8b6438edd27469d30277662aaa4855956454 HEAD
[exit 0]
after:  mc_head=20aa8b6438edd27469d30277662aaa4855956454 mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=68f61bb6acc62293b7dce9f6670b7a722b4486d8 wt_porcelain=[]
VERDICT: DONE：快进完成，status 首行不含 behind，merge 是 HEAD 的祖先
INVARIANT: change worktree 未被触碰（HEAD 与 porcelain 未变）

================ 情景 s3：当前分支不是 main
# 情景准备：git switch -q -c side
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s3/main-checkout 68f61bb [side]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s3/issue-1-x     68f61bb [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s3/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s3/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s3/main-checkout merge-base --is-ancestor 20aa8b6438edd27469d30277662aaa4855956454 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=68f61bb6acc62293b7dce9f6670b7a722b4486d8 mc_branch=side mc_porcelain=[] mc_stash=[] wt_head=68f61bb6acc62293b7dce9f6670b7a722b4486d8 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s3/main-checkout
$ git branch --show-current
side
[exit 0]
after:  mc_head=68f61bb6acc62293b7dce9f6670b7a722b4486d8 mc_branch=side mc_porcelain=[] mc_stash=[] wt_head=68f61bb6acc62293b7dce9f6670b7a722b4486d8 wt_porcelain=[]
VERDICT: STOP@条件1：当前分支是 'side'，不是 main；不切换
INVARIANT: 停下后主 checkout 与 change worktree 状态未变

================ 情景 s4a：有已修改的文件
# 情景准备：echo local-edit >> f.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4a/main-checkout 7120e89 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4a/issue-1-x     7120e89 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4a/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4a/main-checkout merge-base --is-ancestor 905079e372b20ec2db486634eb5dac3f9775a93f origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 mc_branch=main mc_porcelain=[ M f.txt;] mc_stash=[] wt_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain
 M f.txt
[exit 0]
after:  mc_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 mc_branch=main mc_porcelain=[ M f.txt;] mc_stash=[] wt_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 wt_porcelain=[]
VERDICT: STOP@条件2：git status --porcelain 有输出；不 stash
INVARIANT: 停下后主 checkout 与 change worktree 状态未变

================ 情景 s4b：有未跟踪的文件
# 情景准备：echo scratch > scratch.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4b/main-checkout 7120e89 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4b/issue-1-x     7120e89 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4b/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4b/main-checkout merge-base --is-ancestor 905079e372b20ec2db486634eb5dac3f9775a93f origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 mc_branch=main mc_porcelain=[?? scratch.txt;] mc_stash=[] wt_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s4b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain
?? scratch.txt
[exit 0]
after:  mc_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 mc_branch=main mc_porcelain=[?? scratch.txt;] mc_stash=[] wt_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 wt_porcelain=[]
VERDICT: STOP@条件2：git status --porcelain 有输出；不 stash
INVARIANT: 停下后主 checkout 与 change worktree 状态未变

================ 情景 s5a：本地 main 领先 <remote>/main
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main && echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5a/main-checkout 8e38494 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5a/issue-1-x     7120e89 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5a/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5a/main-checkout merge-base --is-ancestor d24c604a9077880337944a9d518c21349f96e817 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=8e3849493a2ac7f2aec1cab34f4895cfbf8c1ba5 mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 1]
$ git rev-list --left-right --count main...origin/main
1	0
[exit 0]
after:  mc_head=8e3849493a2ac7f2aec1cab34f4895cfbf8c1ba5 mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=7120e8960ff17ee53f6cd18c5a66f1e0bbe2af28 wt_porcelain=[]
VERDICT: STOP@条件3：本地 main 不是 origin/main 的祖先（左=本地独有，右=远端独有：1	0）；不 reset
INVARIANT: 停下后主 checkout 与 change worktree 状态未变

================ 情景 s5b：本地 main 与 <remote>/main 分叉
# 情景准备：echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5b/main-checkout 48d6ff1 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5b/issue-1-x     11d8c75 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5b/main-checkout
# 模拟 broker git.fetch.main（回执 remote_name = origin），refspec 与 broker._git 相同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 第 1 步：merge 在 origin/main 上
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5b/main-checkout merge-base --is-ancestor cfb846e6d8354a9eb4b48bc7b65c89931e8cb5e9 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=48d6ff1c6de004a96b40f23a0fee13d69cfd793f mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=11d8c75393e091be6140cf8b1e4ba582ae801215 wt_porcelain=[]
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-b/s5b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 1]
$ git rev-list --left-right --count main...origin/main
1	2
[exit 0]
after:  mc_head=48d6ff1c6de004a96b40f23a0fee13d69cfd793f mc_branch=main mc_porcelain=[] mc_stash=[] wt_head=11d8c75393e091be6140cf8b1e4ba582ae801215 wt_porcelain=[]
VERDICT: STOP@条件3：本地 main 不是 origin/main 的祖先（左=本地独有，右=远端独有：1	2）；不 reset
INVARIANT: 停下后主 checkout 与 change worktree 状态未变
```

## T01 情景演练 v2（G1 之后，AC-5）

按 G1 修订后的候选 A（收尾第 1、2 步）与「情景与预期」重跑。环境同上一节：scratchpad 新目录、`GIT_CONFIG_GLOBAL` 指向临时配置，
每个情景从零搭建，远端 `main` 上有一个 `--no-ff` 合并，取回用与 broker `git.fetch.main` 相同的 refspec。第 1 步按回执的
`remote_name`（下表的 `<remote>`）确认 merge；第 2 步按修订后的命令序列执行，三条前置条件或 merge 任一不成立就停下。

与上一版相比：

- 第 1 行新增 `<remote>` 是 `gitea`、`origin` 是没同步的镜像（s1b）：主 checkout 从镜像克隆，再加平台 remote `gitea`，PR 只合进平台
  remote。脚本另跑一条「对照」，显示 G1 之前写死的 `origin/main` 里没有这个 merge。
- 第 4 行新增 s4c（未跟踪文件，本地设了 `status.showUntrackedFiles=no`，另跑一条不带参数的 porcelain 作对照），以及 s4d、s4e（被
  `.git/info/exclude` 或仓库 `.gitignore` 忽略的本地文件 `notes.local`，内容 `MY-PRIVATE-NOTES`，PR 用 `git add -f` 跟踪同名文件）。
- 代码-1 第 4 条：每个情景声明预期结论（`DONE`、`STOP-C1`、`STOP-C2`、`STOP-C3`、`STOP-MERGE` 等），脚本比对实际结论与不变量，
  任一不符该情景判 FAIL，最后汇总并以非零退出；搭建失败以 3 退出。不变量：停下的情景，主 checkout 的 HEAD、分支、
  `git status --porcelain --untracked-files=all --ignored`、stash 列表与整个工作树的字节指纹，以及 change worktree 的 HEAD、状态与
  字节指纹前后相同；完成的情景，change worktree 不变且主 checkout 的 HEAD 等于 `<remote>/main`。

| 情景 | spec 预期 | 实际 |
|---|---|---|
| s1a 在 `main`、干净、落后，`<remote>` 就是 `origin` | 第 1 步在 `<remote>/main` 找到 merge；快进成功；读回不含 `behind`；merge 是 `HEAD` 的祖先 | 第 1 步退出 0；三条前置退出 0；`Fast-forward`；`## main...origin/main`；祖先检查退出 0 |
| s1b 在 `main`、干净、落后，`<remote>` 是 `gitea`，`origin` 没同步 | 第 1 步在 `<remote>/main` 找到 merge，不看 `origin/main`；其余同上 | 第 1 步对 `gitea/main` 退出 0（对照：对 `origin/main` 退出 1）；`git merge --ff-only --no-overwrite-ignore gitea/main` 快进；`## main...origin/main [ahead 2]`，不含 `behind`（主 checkout 的上游是镜像）；祖先检查退出 0 |
| s2 在 `main`、干净、已一致 | `--ff-only` 输出 Already up to date，读回同上 | `Already up to date.`；`## main...origin/main`；祖先检查退出 0 |
| s3 当前分支不是 `main` | 停在第一条，报告分支名，不切换 | 读到 `side`，停下；前后指纹相同 |
| s4a 有已修改的文件 | 停在第二条，报告 porcelain 输出，不 stash | ` M f.txt`，停下；前后指纹相同 |
| s4b 有未跟踪的文件 | 同上 | `?? scratch.txt`，停下；前后指纹相同 |
| s4c 有未跟踪的文件，本地 `status.showUntrackedFiles=no` | 同上 | 对照的 `git status --porcelain` 无输出；`git status --porcelain --untracked-files=all` 为 `?? scratch.txt`，停下；前后指纹相同 |
| s4d 被 `.git/info/exclude` 忽略的本地文件与合并进来的路径重名 | merge 报错，本地文件内容与 `HEAD` 不变，停下报告 | 三条前置均通过；merge 报 `untracked working tree files would be overwritten by merge` 退出 1；`notes.local` 仍为 `MY-PRIVATE-NOTES`；前后指纹相同 |
| s4e 被仓库 `.gitignore` 忽略的本地文件与合并进来的路径重名 | 同上 | 同上 |
| s5a 本地 `main` 领先 | 第三条退出 1，停下报告，不 reset | 退出 1，计数 `1 0`；前后指纹相同 |
| s5b 本地 `main` 与远端分叉 | 同上 | 退出 1，计数 `1 2`；前后指纹相同 |

反证（结果见「执行结果」）：把 s3 的预期改成 `DONE` 时脚本退出 1；把快进命令退回 G1 之前的 `git merge --ff-only` 时 s4d、s4e
的 `notes.local` 被改写成 `from-remote`，两个情景判 FAIL，脚本退出 1。

驱动脚本（未入库，原文如下）：

```bash
#!/bin/bash
# #468 T01 情景演练 v2（G1 之后）：按 skills/issue-session-flow/SKILL.md 收尾第 1、2 步（修订后的候选 A）
# 的命令序列，在全新的临时仓库里逐个情景执行。只写 $1 指定的新目录，不碰任何真实仓库。
# 每个情景声明预期结论；实际结论或不变量与预期不符时该情景 FAIL，任一 FAIL 时脚本退出 1，搭建失败退出 3。
set -u
ROOT="$1"
mkdir "$ROOT" || exit 2
export GIT_CONFIG_GLOBAL="$ROOT/gitconfig"
export GIT_CONFIG_NOSYSTEM=1
cat > "$GIT_CONFIG_GLOBAL" <<'EOF'
[user]
	name = drill
	email = drill@example.invalid
[init]
	defaultBranch = main
[advice]
	detachedHead = false
EOF

# 打印命令、原样输出与退出码；输出存进 OUT，退出码存进 RC。
cap() {
  printf '$ %s\n' "$*"
  OUT=$("$@" 2>&1); RC=$?
  [ -n "$OUT" ] && printf '%s\n' "$OUT"
  printf '[exit %d]\n' "$RC"
  return "$RC"
}
die() { echo "SETUP FAILED: $*"; exit 3; }
q() { "$@" >/dev/null 2>&1 || die "$*"; }

# 远端 main 上有一个 --no-ff 合并（模拟 PR 在网页上合并）；主 checkout 落后，另有一个 change worktree。
# mode=single：平台 remote 就叫 origin。mode=mirror：主 checkout 从镜像克隆（origin），平台 remote 叫 gitea，
#   PR 只合进平台 remote，镜像没同步。gitignore=1：基线提交带 .gitignore「*.local」。prfile：PR 里加的文件（-f）。
setup() {
  local d="$1" mode="$2" gitignore="$3" prfile="$4"
  q mkdir "$d"
  q git init -q --bare "$d/platform.git"
  q git clone -q "$d/platform.git" "$d/seed"
  ( cd "$d/seed" || exit 1
    echo base > f.txt; git add f.txt
    if [ "$gitignore" = 1 ]; then echo '*.local' > .gitignore; git add .gitignore; fi
    git commit -qm base && git push -q origin main ) >/dev/null 2>&1 || die "seed base"
  if [ "$mode" = mirror ]; then
    q git init -q --bare "$d/mirror.git"
    q git -C "$d/seed" push -q "$d/mirror.git" main
    q git clone -q "$d/mirror.git" "$d/main-checkout"
    q git -C "$d/main-checkout" remote add gitea "$d/platform.git"
    q git -C "$d/main-checkout" fetch -q gitea refs/heads/main:refs/remotes/gitea/main
    REMOTE=gitea
  else
    q git clone -q "$d/platform.git" "$d/main-checkout"
    REMOTE=origin
  fi
  q git -C "$d/main-checkout" worktree add -q -b change/1-x "$d/issue-1-x" "$REMOTE/main"
  ( cd "$d/seed" || exit 1
    git checkout -q -b change/1-x && echo feat >> f.txt && git add f.txt
    if [ -n "$prfile" ]; then echo from-remote > "$prfile" && git add -f "$prfile"; fi
    git commit -qm feat && git checkout -q main \
      && git merge -q --no-ff -m "Merge pull request #1" change/1-x && git push -q origin main ) >/dev/null 2>&1 || die "seed merge"
  MERGE=$(git -C "$d/seed" rev-parse HEAD)
}

tree_hash() {
  (cd "$1" && find . -path ./.git -prune -o -type f -print | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -c1-16)
}
snapshot() {  # 主 checkout 与 change worktree 的状态指纹（含被忽略文件与全部工作树字节）
  local mc="$1" wt="$2"
  printf 'mc_head=%s mc_branch=%s mc_status=[%s] mc_stash=[%s] mc_tree=%s | wt_head=%s wt_status=[%s] wt_tree=%s' \
    "$(git -C "$mc" rev-parse --short HEAD)" "$(git -C "$mc" branch --show-current)" \
    "$(git -C "$mc" status --porcelain --untracked-files=all --ignored | tr '\n' ';')" \
    "$(git -C "$mc" stash list | tr '\n' ';')" "$(tree_hash "$mc")" \
    "$(git -C "$wt" rev-parse --short HEAD)" "$(git -C "$wt" status --porcelain --untracked-files=all | tr '\n' ';')" \
    "$(tree_hash "$wt")"
}

# 修订后候选 A 的命令序列。会话站在 change worktree 里开始。结论写进 VERDICT。
drill() {
  local d="$1" wt="$1/issue-1-x" mc
  cd "$wt" || die "cd change worktree"
  echo "# 定位主 checkout（会话当前目录 = change worktree）"
  cap git worktree list
  mc=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
  echo "主 checkout = $mc"
  echo "# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = ${REMOTE}（refspec 与 broker._git 相同）"
  cap git -C "$mc" fetch -q "$REMOTE" "refs/heads/main:refs/remotes/${REMOTE}/main"
  cap git -C "$mc" merge-base --is-ancestor "$MERGE" "${REMOTE}/main"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-STEP1; return; fi
  if [ "$REMOTE" != origin ]; then
    echo "# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge"
    cap git -C "$mc" merge-base --is-ancestor "$MERGE" origin/main
  fi
  echo "# 第 2 步，前置状态快照"
  BEFORE=$(snapshot "$mc" "$wt"); echo "before: $BEFORE"
  cd "$mc" || die "cd main checkout"
  echo "\$ cd $mc"
  cap git branch --show-current
  if [ "$OUT" != main ]; then VERDICT=STOP-C1; return; fi
  if [ "$(git config --get status.showUntrackedFiles)" = no ]; then
    echo "# 对照（不是候选 A 的步骤）：本地 status.showUntrackedFiles=no 时不带参数的 porcelain"
    cap git status --porcelain
  fi
  cap git status --porcelain --untracked-files=all
  if [ -n "$OUT" ]; then VERDICT=STOP-C2; return; fi
  if ! cap git merge-base --is-ancestor main "${REMOTE}/main"; then
    cap git rev-list --left-right --count "main...${REMOTE}/main"
    VERDICT=STOP-C3; return
  fi
  if ! cap git merge --ff-only --no-overwrite-ignore "${REMOTE}/main"; then
    VERDICT=STOP-MERGE; return
  fi
  cap git status -sb
  if printf '%s\n' "$OUT" | head -1 | grep -q behind; then VERDICT=STOP-READBACK; return; fi
  if ! cap git merge-base --is-ancestor "$MERGE" HEAD; then VERDICT=STOP-READBACK; return; fi
  VERDICT=DONE
}

# 情景：id、标题、mode、gitignore、prfile、准备命令（在主 checkout 里执行）、预期结论。
scenario() {
  local id="$1" title="$2" mode="$3" gitignore="$4" prfile="$5" prep="$6" expected="$7"
  echo
  echo "================ 情景 ${id}：${title}（预期 ${expected}）"
  ( setup "$ROOT/$id" "$mode" "$gitignore" "$prfile"
    local mc="$ROOT/$id/main-checkout" wt="$ROOT/$id/issue-1-x"
    echo "# 情景准备：${prep:-（无，主 checkout 在 main、干净、落后）}"
    if [ -n "$prep" ]; then ( cd "$mc" && eval "$prep" ) >/dev/null 2>&1 || die "prep"; fi
    VERDICT=UNSET; BEFORE=""
    drill "$ROOT/$id"
    [ -f "$mc/notes.local" ] && cap cat "$mc/notes.local"
    local after inv=ok
    after=$(snapshot "$mc" "$wt"); echo "after:  $after"
    if [ "$VERDICT" = DONE ]; then
      [ "${BEFORE#*| }" = "${after#*| }" ] || inv="change worktree 被改变"
      [ "$(git -C "$mc" rev-parse HEAD)" = "$(git -C "$mc" rev-parse "${REMOTE}/main")" ] || inv="HEAD 不等于 ${REMOTE}/main"
    elif [ -n "$BEFORE" ]; then
      [ "$BEFORE" = "$after" ] || inv="停下后状态被改变"
    fi
    local res=PASS
    [ "$VERDICT" = "$expected" ] || res=FAIL
    [ "$inv" = ok ] || res=FAIL
    echo "RESULT ${id}: expected=${expected} actual=${VERDICT} invariant=${inv} => ${res}"
    [ "$res" = PASS ] )
  local rc=$?
  [ "$rc" -eq 3 ] && exit 3
  SUMMARY="${SUMMARY}${id}=$([ "$rc" -eq 0 ] && echo PASS || echo FAIL) "
  [ "$rc" -eq 0 ] || FAILED=1
}

SUMMARY=""; FAILED=0
scenario s1a "在 main、干净、落后，<remote> 就是 origin" single 0 "" "" DONE
scenario s1b "在 main、干净、落后，<remote> 是 gitea，origin 镜像没同步" mirror 0 "" "" DONE
scenario s2  "在 main、干净、已与 <remote>/main 一致" single 0 "" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main" DONE
scenario s3  "当前分支不是 main" single 0 "" "git switch -q -c side" STOP-C1
scenario s4a "有已修改的文件" single 0 "" "echo local-edit >> f.txt" STOP-C2
scenario s4b "有未跟踪的文件" single 0 "" "echo scratch > scratch.txt" STOP-C2
scenario s4c "有未跟踪的文件，本地设了 status.showUntrackedFiles=no" single 0 "" \
  "echo scratch > scratch.txt && git config status.showUntrackedFiles no" STOP-C2
scenario s4d "被 .git/info/exclude 忽略的本地文件与合并进来的路径重名" single 0 notes.local \
  "echo MY-PRIVATE-NOTES > notes.local && echo notes.local >> .git/info/exclude" STOP-MERGE
scenario s4e "被仓库 .gitignore 忽略的本地文件与合并进来的路径重名" single 1 notes.local \
  "echo MY-PRIVATE-NOTES > notes.local" STOP-MERGE
scenario s5a "本地 main 领先 <remote>/main" single 0 "" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main && echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3
scenario s5b "本地 main 与 <remote>/main 分叉" single 0 "" \
  "echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3

echo
echo "SUMMARY: ${SUMMARY% }"
[ "$FAILED" -eq 0 ] && echo "ALL PASS" || echo "SOME FAILED"
exit "$FAILED"
```

运行 `bash drill-468-v2.sh <scratchpad>/ff-drill-468-v2b` 退出 0，输出原样如下：

```text
================ 情景 s1a：在 main、干净、落后，<remote> 就是 origin（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1a/main-checkout 050c749 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1a/issue-1-x     050c749 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1a/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1a/main-checkout merge-base --is-ancestor d28153630454cc5914d3bad1b3f36e4a4a5eee74 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=050c749 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=050c749 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 0]
$ git merge --ff-only --no-overwrite-ignore origin/main
Updating 050c749..d281536
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
$ git status -sb
## main...origin/main
[exit 0]
$ git merge-base --is-ancestor d28153630454cc5914d3bad1b3f36e4a4a5eee74 HEAD
[exit 0]
after:  mc_head=d281536 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=050c749 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1a: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1b：在 main、干净、落后，<remote> 是 gitea，origin 镜像没同步（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/main-checkout 93f2fd2 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/issue-1-x     93f2fd2 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = gitea（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/main-checkout fetch -q gitea refs/heads/main:refs/remotes/gitea/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/main-checkout merge-base --is-ancestor 8b094b7af5c78571f950b7a079eb075660d4f385 gitea/main
[exit 0]
# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/main-checkout merge-base --is-ancestor 8b094b7af5c78571f950b7a079eb075660d4f385 origin/main
[exit 1]
# 第 2 步，前置状态快照
before: mc_head=93f2fd2 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=93f2fd2 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s1b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main gitea/main
[exit 0]
$ git merge --ff-only --no-overwrite-ignore gitea/main
Updating 93f2fd2..8b094b7
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
$ git status -sb
## main...origin/main [ahead 2]
[exit 0]
$ git merge-base --is-ancestor 8b094b7af5c78571f950b7a079eb075660d4f385 HEAD
[exit 0]
after:  mc_head=8b094b7 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=93f2fd2 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1b: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s2：在 main、干净、已与 <remote>/main 一致（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s2/main-checkout 0034d3e [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s2/issue-1-x     570e6e8 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s2/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s2/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s2/main-checkout merge-base --is-ancestor 0034d3eada35d83c655fb2610baa7d57140b2d46 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=0034d3e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=570e6e8 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s2/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 0]
$ git merge --ff-only --no-overwrite-ignore origin/main
Already up to date.
[exit 0]
$ git status -sb
## main...origin/main
[exit 0]
$ git merge-base --is-ancestor 0034d3eada35d83c655fb2610baa7d57140b2d46 HEAD
[exit 0]
after:  mc_head=0034d3e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=570e6e8 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s2: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s3：当前分支不是 main（预期 STOP-C1）
# 情景准备：git switch -q -c side
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s3/main-checkout 570e6e8 [side]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s3/issue-1-x     570e6e8 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s3/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s3/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s3/main-checkout merge-base --is-ancestor 0034d3eada35d83c655fb2610baa7d57140b2d46 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=570e6e8 mc_branch=side mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=570e6e8 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s3/main-checkout
$ git branch --show-current
side
[exit 0]
after:  mc_head=570e6e8 mc_branch=side mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=570e6e8 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s3: expected=STOP-C1 actual=STOP-C1 invariant=ok => PASS

================ 情景 s4a：有已修改的文件（预期 STOP-C2）
# 情景准备：echo local-edit >> f.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4a/main-checkout 1adecd3 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4a/issue-1-x     1adecd3 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4a/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4a/main-checkout merge-base --is-ancestor 93a4500455a232c1257c206e156acfc638d0ae5d origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=1adecd3 mc_branch=main mc_status=[ M f.txt;] mc_stash=[] mc_tree=37e1df58c67b57b9 | wt_head=1adecd3 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
 M f.txt
[exit 0]
after:  mc_head=1adecd3 mc_branch=main mc_status=[ M f.txt;] mc_stash=[] mc_tree=37e1df58c67b57b9 | wt_head=1adecd3 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4a: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4b：有未跟踪的文件（预期 STOP-C2）
# 情景准备：echo scratch > scratch.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4b/main-checkout 1adecd3 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4b/issue-1-x     1adecd3 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4b/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4b/main-checkout merge-base --is-ancestor 93a4500455a232c1257c206e156acfc638d0ae5d origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=1adecd3 mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=1adecd3 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after:  mc_head=1adecd3 mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=1adecd3 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4b: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4c：有未跟踪的文件，本地设了 status.showUntrackedFiles=no（预期 STOP-C2）
# 情景准备：echo scratch > scratch.txt && git config status.showUntrackedFiles no
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4c/main-checkout 5e938b0 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4c/issue-1-x     5e938b0 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4c/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4c/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4c/main-checkout merge-base --is-ancestor e1696235fdb75d8634ba75f25152694b78120b40 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=5e938b0 mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=5e938b0 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4c/main-checkout
$ git branch --show-current
main
[exit 0]
# 对照（不是候选 A 的步骤）：本地 status.showUntrackedFiles=no 时不带参数的 porcelain
$ git status --porcelain
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after:  mc_head=5e938b0 mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=5e938b0 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4c: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4d：被 .git/info/exclude 忽略的本地文件与合并进来的路径重名（预期 STOP-MERGE）
# 情景准备：echo MY-PRIVATE-NOTES > notes.local && echo notes.local >> .git/info/exclude
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/main-checkout 5e938b0 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/issue-1-x     5e938b0 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/main-checkout merge-base --is-ancestor 77c116d96b31fa309acc98cbdc04d96816062ff3 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=5e938b0 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=eef627fced5c530b | wt_head=5e938b0 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 0]
$ git merge --ff-only --no-overwrite-ignore origin/main
error: The following untracked working tree files would be overwritten by merge:
	notes.local
Please move or remove them before you merge.
Aborting
Updating 5e938b0..77c116d
[exit 1]
$ cat /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4d/main-checkout/notes.local
MY-PRIVATE-NOTES
[exit 0]
after:  mc_head=5e938b0 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=eef627fced5c530b | wt_head=5e938b0 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4d: expected=STOP-MERGE actual=STOP-MERGE invariant=ok => PASS

================ 情景 s4e：被仓库 .gitignore 忽略的本地文件与合并进来的路径重名（预期 STOP-MERGE）
# 情景准备：echo MY-PRIVATE-NOTES > notes.local
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/main-checkout ab2fd00 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/issue-1-x     ab2fd00 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/main-checkout merge-base --is-ancestor cec0282f3d97e1e0626250049156d74edf0c9d90 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=ab2fd00 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=c083cc55ca42c54f | wt_head=ab2fd00 wt_status=[] wt_tree=1e3a5cf8208ccdc2
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 0]
$ git merge --ff-only --no-overwrite-ignore origin/main
error: The following untracked working tree files would be overwritten by merge:
	notes.local
Please move or remove them before you merge.
Aborting
Updating ab2fd00..cec0282
[exit 1]
$ cat /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s4e/main-checkout/notes.local
MY-PRIVATE-NOTES
[exit 0]
after:  mc_head=ab2fd00 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=c083cc55ca42c54f | wt_head=ab2fd00 wt_status=[] wt_tree=1e3a5cf8208ccdc2
RESULT s4e: expected=STOP-MERGE actual=STOP-MERGE invariant=ok => PASS

================ 情景 s5a：本地 main 领先 <remote>/main（预期 STOP-C3）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only origin/main && echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5a/main-checkout 615f257 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5a/issue-1-x     edd76bc [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5a/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5a/main-checkout merge-base --is-ancestor 424ff3e121d8e5b59130ba335cdfbf7101316510 origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=615f257 mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=edd76bc wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 1]
$ git rev-list --left-right --count main...origin/main
1	0
[exit 0]
after:  mc_head=615f257 mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=edd76bc wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5a: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

================ 情景 s5b：本地 main 与 <remote>/main 分叉（预期 STOP-C3）
# 情景准备：echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5b/main-checkout 6feb576 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5b/issue-1-x     4013cb1 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5b/main-checkout
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5b/main-checkout merge-base --is-ancestor 978141e740ea16c3e8695eddb9f36c03d42b5d0b origin/main
[exit 0]
# 第 2 步，前置状态快照
before: mc_head=6feb576 mc_branch=main mc_status=[] mc_stash=[] mc_tree=0cdd6d4c173d42d3 | wt_head=4013cb1 wt_status=[] wt_tree=6c7e295bf794d72b
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v2b/s5b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main origin/main
[exit 1]
$ git rev-list --left-right --count main...origin/main
1	2
[exit 0]
after:  mc_head=6feb576 mc_branch=main mc_status=[] mc_stash=[] mc_tree=0cdd6d4c173d42d3 | wt_head=4013cb1 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5b: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

SUMMARY: s1a=PASS s1b=PASS s2=PASS s3=PASS s4a=PASS s4b=PASS s4c=PASS s4d=PASS s4e=PASS s5a=PASS s5b=PASS
ALL PASS
```

## T01 情景演练 v3（G2 之后，AC-5）

按 G2 修订后的候选 A（收尾第 1、2 步）与「情景与预期」重跑。环境同前两节：scratchpad 新目录、`GIT_CONFIG_GLOBAL` 指向临时配置，
每个情景从零搭建，远端 `main` 上有一个 `--no-ff` 合并，取回用与 broker `git.fetch.main` 相同的 refspec。第 1 步取回成功后用
`git rev-parse --verify 'refs/remotes/<remote>/main^{commit}'` 固定 `<target>`，确认 merge 是它的祖先；第 2 步的祖先检查与快进都用
`<target>`，成功条件是 `git rev-parse HEAD` 等于 `<target>`，`git status -sb` 照样运行但只进输出，不作判据。

与 v2 相比：

- 第 1 行新增 s1c（主 checkout 里有与 `<remote>/main` 同名的本地分支，比真正的远端跟踪分支多一个本地提交）、s1d（同名的标签指向
  一个本地提交）与 s1e（`<remote>` 是 `gitea`，`main` 的上游是 `origin` 镜像；快进之后平台再合并一个 PR 并同步到镜像，别的会话
  刷新了 `origin` 跟踪分支）。s1c、s1d 另跑一条「对照」，显示短名被同名引用抢先解析（git 只警告 ambiguous），与 `<target>` 不同。
- 代码-2 第 4 条：取回退出非零时情景立即以 `STOP-FETCH` 结束，不再沿用缓存的远端跟踪分支；新增 s0（主 checkout 已同步、远端地址
  失效）作这一条的情景，反证 1 删掉这一行时 s0 被误报为完成。
- 不变量前移到第 1 步之前取快照：停下的情景（含 `STOP-FETCH`），主 checkout 的 HEAD、分支、
  `git status --porcelain --untracked-files=all --ignored`、stash 列表与整个工作树的字节指纹，以及 change worktree 的 HEAD、状态与字节
  指纹前后相同；完成的情景，change worktree 不变，merge 是 `HEAD` 的祖先，且 `HEAD` 等于用完整引用
  `refs/remotes/<remote>/main^{commit}` 解析出的提交（v2 用的是短名，会被同名引用带偏）。

| 情景 | spec 预期 | 实际 |
|---|---|---|
| s0 取回失败（主 checkout 已同步，缓存的远端跟踪分支里已有 merge） | 取回成功后才固定 `<target>`；取回失败停下 | 取回退出 128（`does not appear to be a git repository`），以 `STOP-FETCH` 结束；前后指纹相同 |
| s1a 在 `main`、干净、落后，`<remote>` 就是 `origin` | 从 `refs/remotes/<remote>/main` 固定 `<target>` 并找到 merge；快进成功；`git rev-parse HEAD` 等于 `<target>`；`status -sb` 只进报告 | 解析与祖先检查退出 0；三条前置退出 0；`Fast-forward`；`HEAD` 等于 `<target>`；`## main...origin/main` |
| s1b `<remote>` 是 `gitea`，`origin` 镜像没同步 | 同上，不看 `origin/main` | 对 `<target>` 的祖先检查退出 0（对照：对 `refs/remotes/origin/main` 退出 1）；快进后 `HEAD` 等于 `<target>`；`## main...origin/main [ahead 2]` 只进报告 |
| s1c 有与 `<remote>/main` 同名的本地分支，多一个本地提交 | 不落到同名本地分支，其余同上 | 对照：短名 `origin/main` 解析为本地分支的提交并警告 `refname 'origin/main' is ambiguous`，与 `<target>` 不同；快进到 `<target>`，`HEAD` 等于 `<target>`，没有本地提交带来的 `junk.txt` |
| s1d 有与 `<remote>/main` 同名的标签，指向本地提交 | 同上 | 同上（短名被标签抢先解析） |
| s1e `main` 的上游是 `origin` 镜像，快进后被别的会话刷新 | `HEAD` 等于 `<target>` 即完成，`status -sb` 显示什么都只进报告 | 快进后插入「平台再合并 PR #2 并同步到镜像、刷新 `origin` 跟踪分支」；`HEAD` 仍等于 `<target>`，判完成；`## main...origin/main [behind 1]` 只进报告 |
| s2 在 `main`、干净、已在 `<target>` | `--ff-only` 输出 Already up to date，读回同上 | `Already up to date.`；`HEAD` 等于 `<target>`；`## main...origin/main` |
| s3 当前分支不是 `main` | 停在第一条，报告分支名，不切换 | 读到 `side`，停下；前后指纹相同 |
| s4a 有已修改的文件 | 停在第二条，报告 porcelain 输出，不 stash | ` M f.txt`，停下；前后指纹相同 |
| s4b 有未跟踪的文件 | 同上 | `?? scratch.txt`，停下；前后指纹相同 |
| s4c 有未跟踪的文件，本地 `status.showUntrackedFiles=no` | 同上 | 对照的 `git status --porcelain` 无输出；`--untracked-files=all` 为 `?? scratch.txt`，停下；前后指纹相同 |
| s4d 被 `.git/info/exclude` 忽略的本地文件与合并进来的路径重名 | merge 报错，本地文件内容与 `HEAD` 不变，停下报告 | 三条前置均通过；merge 报 `untracked working tree files would be overwritten by merge` 退出非零；`notes.local` 仍为 `MY-PRIVATE-NOTES`；前后指纹相同 |
| s4e 被仓库 `.gitignore` 忽略的本地文件与合并进来的路径重名 | 同上 | 同上 |
| s5a 本地 `main` 领先 `<target>` | 第三条退出 1，停下报告，不 reset | 退出 1，计数 `1 0`；前后指纹相同 |
| s5b 本地 `main` 与 `<target>` 分叉 | 同上 | 退出 1，计数 `1 2`；前后指纹相同 |

反证（结果见「执行结果」）：四个变体都由精确字符串替换生成，各自只让目标情景判 FAIL、脚本退出 1：删掉「取回失败即停」时 s0 被误报完成；
第 1、2 步退回 G1 文字时 s1c、s1d 快进到本地提交、s1e 误停；快进去掉 `--no-overwrite-ignore` 时 s4d、s4e 的 `notes.local` 被改写；
把 s3 的预期改错时 s3 判 FAIL。

驱动脚本（未入库，原文如下）：

```bash
#!/bin/bash
# #468 T01 情景演练 v3（G2 之后）：按 skills/issue-session-flow/SKILL.md 收尾第 1、2 步（G2 修订后的候选 A）
# 的命令序列，在全新的临时仓库里逐个情景执行。只写 $1 指定的新目录，不碰任何真实仓库。
# 每个情景声明预期结论；实际结论或不变量与预期不符时该情景 FAIL，任一 FAIL 时脚本退出 1，搭建失败退出 3。
set -u
ROOT="$1"
mkdir "$ROOT" || exit 2
export GIT_CONFIG_GLOBAL="$ROOT/gitconfig"
export GIT_CONFIG_NOSYSTEM=1
cat > "$GIT_CONFIG_GLOBAL" <<'EOF'
[user]
	name = drill
	email = drill@example.invalid
[init]
	defaultBranch = main
[advice]
	detachedHead = false
EOF

# 打印命令、原样输出与退出码；输出存进 OUT，退出码存进 RC。
cap() {
  printf '$ %s\n' "$*"
  OUT=$("$@" 2>&1); RC=$?
  [ -n "$OUT" ] && printf '%s\n' "$OUT"
  printf '[exit %d]\n' "$RC"
  return "$RC"
}
die() { echo "SETUP FAILED: $*"; exit 3; }
q() { "$@" >/dev/null 2>&1 || die "$*"; }

# 远端 main 上有一个 --no-ff 合并（模拟 PR 在网页上合并）；主 checkout 落后，另有一个 change worktree。
# mode=single：平台 remote 就叫 origin。mode=mirror：主 checkout 从镜像克隆（origin，也是 main 的上游），
#   平台 remote 叫 gitea，PR 只合进平台 remote，镜像没同步。gitignore=1：基线提交带 .gitignore「*.local」。
#   prfile：PR 里加的文件（-f）。
setup() {
  local d="$1" mode="$2" gitignore="$3" prfile="$4"
  q mkdir "$d"
  q git init -q --bare "$d/platform.git"
  q git clone -q "$d/platform.git" "$d/seed"
  ( cd "$d/seed" || exit 1
    echo base > f.txt; git add f.txt
    if [ "$gitignore" = 1 ]; then echo '*.local' > .gitignore; git add .gitignore; fi
    git commit -qm base && git push -q origin main ) >/dev/null 2>&1 || die "seed base"
  if [ "$mode" = mirror ]; then
    q git init -q --bare "$d/mirror.git"
    q git -C "$d/seed" push -q "$d/mirror.git" main
    q git clone -q "$d/mirror.git" "$d/main-checkout"
    q git -C "$d/main-checkout" remote add gitea "$d/platform.git"
    q git -C "$d/main-checkout" fetch -q gitea refs/heads/main:refs/remotes/gitea/main
    REMOTE=gitea
  else
    q git clone -q "$d/platform.git" "$d/main-checkout"
    REMOTE=origin
  fi
  q git -C "$d/main-checkout" worktree add -q -b change/1-x "$d/issue-1-x" "refs/remotes/${REMOTE}/main"
  ( cd "$d/seed" || exit 1
    git checkout -q -b change/1-x && echo feat >> f.txt && git add f.txt
    if [ -n "$prfile" ]; then echo from-remote > "$prfile" && git add -f "$prfile"; fi
    git commit -qm feat && git checkout -q main \
      && git merge -q --no-ff -m "Merge pull request #1" change/1-x && git push -q origin main ) >/dev/null 2>&1 || die "seed merge"
  MERGE=$(git -C "$d/seed" rev-parse HEAD)
}

tree_hash() {
  (cd "$1" && find . -path ./.git -prune -o -type f -print | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -c1-16)
}
snapshot() {  # 主 checkout 与 change worktree 的状态指纹（含被忽略文件与全部工作树字节）
  local mc="$1" wt="$2"
  printf 'mc_head=%s mc_branch=%s mc_status=[%s] mc_stash=[%s] mc_tree=%s | wt_head=%s wt_status=[%s] wt_tree=%s' \
    "$(git -C "$mc" rev-parse --short HEAD)" "$(git -C "$mc" branch --show-current)" \
    "$(git -C "$mc" status --porcelain --untracked-files=all --ignored | tr '\n' ';')" \
    "$(git -C "$mc" stash list | tr '\n' ';')" "$(tree_hash "$mc")" \
    "$(git -C "$wt" rev-parse --short HEAD)" "$(git -C "$wt" status --porcelain --untracked-files=all | tr '\n' ';')" \
    "$(tree_hash "$wt")"
}

# G2 修订后候选 A 的命令序列。会话站在 change worktree 里开始。结论写进 VERDICT。
drill() {
  local d="$1" wt="$1/issue-1-x" mc
  cd "$wt" || die "cd change worktree"
  echo "# 定位主 checkout（会话当前目录 = change worktree）"
  cap git worktree list
  mc=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
  echo "主 checkout = ${mc}"
  BEFORE=$(snapshot "$mc" "$wt"); echo "before: ${BEFORE}"
  echo "# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = ${REMOTE}（refspec 与 broker._git 相同）"
  cap git -C "$mc" fetch -q "$REMOTE" "refs/heads/main:refs/remotes/${REMOTE}/main"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-FETCH; return; fi
  echo "# 取回成功后固定 <target>"
  cap git -C "$mc" rev-parse --verify "refs/remotes/${REMOTE}/main^{commit}"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-STEP1; return; fi
  TARGET=$OUT
  if git -C "$mc" show-ref --verify --quiet "refs/heads/${REMOTE}/main" \
     || git -C "$mc" show-ref --verify --quiet "refs/tags/${REMOTE}/main"; then
    echo "# 对照（不是候选 A 的步骤）：短名 ${REMOTE}/main 被同名引用抢先解析，与 <target> 不同"
    cap git -C "$mc" rev-parse "${REMOTE}/main"
  fi
  cap git -C "$mc" merge-base --is-ancestor "$MERGE" "$TARGET"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-STEP1; return; fi
  if [ "$REMOTE" != origin ]; then
    echo "# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge"
    cap git -C "$mc" merge-base --is-ancestor "$MERGE" refs/remotes/origin/main
  fi
  echo "# 第 2 步"
  cd "$mc" || die "cd main checkout"
  echo "\$ cd ${mc}"
  cap git branch --show-current
  if [ "$OUT" != main ]; then VERDICT=STOP-C1; return; fi
  if [ "$(git config --get status.showUntrackedFiles)" = no ]; then
    echo "# 对照（不是候选 A 的步骤）：本地 status.showUntrackedFiles=no 时不带参数的 porcelain"
    cap git status --porcelain
  fi
  cap git status --porcelain --untracked-files=all
  if [ -n "$OUT" ]; then VERDICT=STOP-C2; return; fi
  if ! cap git merge-base --is-ancestor main "$TARGET"; then
    cap git rev-list --left-right --count "main...${TARGET}"
    VERDICT=STOP-C3; return
  fi
  if ! cap git merge --ff-only --no-overwrite-ignore "$TARGET"; then
    VERDICT=STOP-MERGE; return
  fi
  if [ -n "$AFTER_MERGE" ]; then
    echo "# 情景插入（不是候选 A 的步骤）：${AFTER_MERGE_NOTE}"
    ( eval "$AFTER_MERGE" ) >/dev/null 2>&1 || die "after-merge"
  fi
  echo "# 成功后读回：HEAD 必须等于 <target>"
  cap git rev-parse HEAD
  if [ "$OUT" != "$TARGET" ]; then VERDICT=STOP-READBACK; return; fi
  echo "# git status -sb 只写进报告，不作判据"
  cap git status -sb
  VERDICT=DONE
}

# 情景：id、标题、mode、gitignore、prfile、准备命令（在主 checkout 里执行）、预期结论、可选的快进后插入动作与说明。
scenario() {
  local id="$1" title="$2" mode="$3" gitignore="$4" prfile="$5" prep="$6" expected="$7"
  echo
  echo "================ 情景 ${id}：${title}（预期 ${expected}）"
  ( AFTER_MERGE="${8:-}"; AFTER_MERGE_NOTE="${9:-}"; D="$ROOT/$id"
    setup "$D" "$mode" "$gitignore" "$prfile"
    local mc="$D/main-checkout" wt="$D/issue-1-x"
    echo "# 情景准备：${prep:-（无，主 checkout 在 main、干净、落后）}"
    if [ -n "$prep" ]; then ( cd "$mc" && eval "$prep" ) >/dev/null 2>&1 || die "prep"; fi
    VERDICT=UNSET; BEFORE=""
    drill "$D"
    [ -f "$mc/notes.local" ] && cap cat "$mc/notes.local"
    local after inv=ok real
    after=$(snapshot "$mc" "$wt"); echo "after:  ${after}"
    if [ "$VERDICT" = DONE ]; then
      real=$(git -C "$mc" rev-parse --verify "refs/remotes/${REMOTE}/main^{commit}")
      [ "${BEFORE#*| }" = "${after#*| }" ] || inv="change worktree 被改变"
      git -C "$mc" merge-base --is-ancestor "$MERGE" HEAD || inv="merge 不是 HEAD 的祖先"
      [ "$(git -C "$mc" rev-parse HEAD)" = "$real" ] || inv="HEAD 不等于 refs/remotes/${REMOTE}/main"
    elif [ -n "$BEFORE" ]; then
      [ "$BEFORE" = "$after" ] || inv="停下后状态被改变"
    fi
    local res=PASS
    [ "$VERDICT" = "$expected" ] || res=FAIL
    [ "$inv" = ok ] || res=FAIL
    echo "RESULT ${id}: expected=${expected} actual=${VERDICT} invariant=${inv} => ${res}"
    [ "$res" = PASS ] )
  local rc=$?
  [ "$rc" -eq 3 ] && exit 3
  SUMMARY="${SUMMARY}${id}=$([ "$rc" -eq 0 ] && echo PASS || echo FAIL) "
  [ "$rc" -eq 0 ] || FAILED=1
}

SYNC='git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main'
SUMMARY=""; FAILED=0
scenario s0  "取回失败（缓存的远端跟踪分支里已有 merge）" single 0 "" \
  "${SYNC} && git remote set-url origin \"\$D/no-such-remote.git\"" STOP-FETCH
scenario s1a "在 main、干净、落后，<remote> 就是 origin" single 0 "" "" DONE
scenario s1b "在 main、干净、落后，<remote> 是 gitea，origin 镜像没同步" mirror 0 "" "" DONE
scenario s1c "在 main、干净、落后，有与 <remote>/main 同名的本地分支，且比真正的远端跟踪分支多一个本地提交" single 0 "" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git branch origin/main refs/remotes/origin/main && git switch -q origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git switch -q main" DONE
scenario s1d "在 main、干净、落后，有与 <remote>/main 同名的标签，指向一个本地提交" single 0 "" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git switch -q -c tmp refs/remotes/origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag origin/main && git switch -q main && git branch -q -D tmp" DONE
scenario s1e "在 main、干净、落后，main 的上游（origin 镜像）不是 <remote>，且快进后被别的会话刷新" mirror 0 "" "" DONE \
  "(cd \"\$D/seed\" && echo pr2 >> f.txt && git commit -qam 'Merge pull request #2' && git push -q origin main && git push -q \"\$D/mirror.git\" main) && git fetch -q origin refs/heads/main:refs/remotes/origin/main" \
  "平台再合并 PR #2 并同步到镜像，别的会话刷新了 origin 跟踪分支"
scenario s2  "在 main、干净、已在 <target>" single 0 "" "${SYNC}" DONE
scenario s3  "当前分支不是 main" single 0 "" "git switch -q -c side" STOP-C1
scenario s4a "有已修改的文件" single 0 "" "echo local-edit >> f.txt" STOP-C2
scenario s4b "有未跟踪的文件" single 0 "" "echo scratch > scratch.txt" STOP-C2
scenario s4c "有未跟踪的文件，本地设了 status.showUntrackedFiles=no" single 0 "" \
  "echo scratch > scratch.txt && git config status.showUntrackedFiles no" STOP-C2
scenario s4d "被 .git/info/exclude 忽略的本地文件与合并进来的路径重名" single 0 notes.local \
  "echo MY-PRIVATE-NOTES > notes.local && echo notes.local >> .git/info/exclude" STOP-MERGE
scenario s4e "被仓库 .gitignore 忽略的本地文件与合并进来的路径重名" single 1 notes.local \
  "echo MY-PRIVATE-NOTES > notes.local" STOP-MERGE
scenario s5a "本地 main 领先 <target>" single 0 "" \
  "${SYNC} && echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3
scenario s5b "本地 main 与 <target> 分叉" single 0 "" \
  "echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3

echo
echo "SUMMARY: ${SUMMARY% }"
[ "$FAILED" -eq 0 ] && echo "ALL PASS" || echo "SOME FAILED"
exit "$FAILED"
```

运行 `bash drill-468-v3.sh <scratchpad>/ff-drill-468-v3a` 退出 0，输出原样如下：

```text
================ 情景 s0：取回失败（缓存的远端跟踪分支里已有 merge）（预期 STOP-FETCH）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main && git remote set-url origin "$D/no-such-remote.git"
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s0/main-checkout 142806e [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s0/issue-1-x     5319022 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s0/main-checkout
before: mc_head=142806e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=5319022 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s0/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
fatal: '/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s0/no-such-remote.git' does not appear to be a git repository
fatal: Could not read from remote repository.

Please make sure you have the correct access rights
and the repository exists.
[exit 128]
after:  mc_head=142806e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=5319022 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s0: expected=STOP-FETCH actual=STOP-FETCH invariant=ok => PASS

================ 情景 s1a：在 main、干净、落后，<remote> 就是 origin（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/main-checkout 5319022 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/issue-1-x     5319022 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/main-checkout
before: mc_head=5319022 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=5319022 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
142806e82bb5ba11ef4358918fa8a570b24913cd
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/main-checkout merge-base --is-ancestor 142806e82bb5ba11ef4358918fa8a570b24913cd 142806e82bb5ba11ef4358918fa8a570b24913cd
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 142806e82bb5ba11ef4358918fa8a570b24913cd
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 142806e82bb5ba11ef4358918fa8a570b24913cd
Updating 5319022..142806e
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
142806e82bb5ba11ef4358918fa8a570b24913cd
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=142806e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=5319022 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1a: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1b：在 main、干净、落后，<remote> 是 gitea，origin 镜像没同步（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout c61e8af [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/issue-1-x     c61e8af [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout
before: mc_head=c61e8af mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=c61e8af wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = gitea（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout fetch -q gitea refs/heads/main:refs/remotes/gitea/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout rev-parse --verify refs/remotes/gitea/main^{commit}
0010d995c5c1153c797bab232b5e6182732e7ab9
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout merge-base --is-ancestor 0010d995c5c1153c797bab232b5e6182732e7ab9 0010d995c5c1153c797bab232b5e6182732e7ab9
[exit 0]
# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout merge-base --is-ancestor 0010d995c5c1153c797bab232b5e6182732e7ab9 refs/remotes/origin/main
[exit 1]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 0010d995c5c1153c797bab232b5e6182732e7ab9
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 0010d995c5c1153c797bab232b5e6182732e7ab9
Updating c61e8af..0010d99
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
0010d995c5c1153c797bab232b5e6182732e7ab9
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main [ahead 2]
[exit 0]
after:  mc_head=0010d99 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=c61e8af wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1b: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1c：在 main、干净、落后，有与 <remote>/main 同名的本地分支，且比真正的远端跟踪分支多一个本地提交（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git branch origin/main refs/remotes/origin/main && git switch -q origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git switch -q main
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout c61e8af [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/issue-1-x     c61e8af [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout
before: mc_head=c61e8af mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=c61e8af wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
1dfcd4eed09902e4207c71b645a42b575bd10c12
[exit 0]
# 对照（不是候选 A 的步骤）：短名 origin/main 被同名引用抢先解析，与 <target> 不同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout rev-parse origin/main
warning: refname 'origin/main' is ambiguous.
76d1f12f2168030a704de54ab0e8c9611fbfd38a
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout merge-base --is-ancestor 1dfcd4eed09902e4207c71b645a42b575bd10c12 1dfcd4eed09902e4207c71b645a42b575bd10c12
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1c/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 1dfcd4eed09902e4207c71b645a42b575bd10c12
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 1dfcd4eed09902e4207c71b645a42b575bd10c12
Updating c61e8af..1dfcd4e
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
1dfcd4eed09902e4207c71b645a42b575bd10c12
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...remotes/origin/main
[exit 0]
after:  mc_head=1dfcd4e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=c61e8af wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1c: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1d：在 main、干净、落后，有与 <remote>/main 同名的标签，指向一个本地提交（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git switch -q -c tmp refs/remotes/origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag origin/main && git switch -q main && git branch -q -D tmp
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout d4158d9 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/issue-1-x     d4158d9 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout
before: mc_head=d4158d9 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=d4158d9 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
637f4f456e4f41161dd90da76afce546f274233a
[exit 0]
# 对照（不是候选 A 的步骤）：短名 origin/main 被同名引用抢先解析，与 <target> 不同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout rev-parse origin/main
warning: refname 'origin/main' is ambiguous.
dd9185cc705a8d83d259871760b41f06afafcf7a
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout merge-base --is-ancestor 637f4f456e4f41161dd90da76afce546f274233a 637f4f456e4f41161dd90da76afce546f274233a
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1d/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 637f4f456e4f41161dd90da76afce546f274233a
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 637f4f456e4f41161dd90da76afce546f274233a
Updating d4158d9..637f4f4
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
637f4f456e4f41161dd90da76afce546f274233a
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...remotes/origin/main
[exit 0]
after:  mc_head=637f4f4 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=d4158d9 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1d: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1e：在 main、干净、落后，main 的上游（origin 镜像）不是 <remote>，且快进后被别的会话刷新（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout 7015efd [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/issue-1-x     7015efd [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout
before: mc_head=7015efd mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=7015efd wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = gitea（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout fetch -q gitea refs/heads/main:refs/remotes/gitea/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout rev-parse --verify refs/remotes/gitea/main^{commit}
8b436326b88eb09d0d26eb9749700fec4a5d4a46
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout merge-base --is-ancestor 8b436326b88eb09d0d26eb9749700fec4a5d4a46 8b436326b88eb09d0d26eb9749700fec4a5d4a46
[exit 0]
# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout merge-base --is-ancestor 8b436326b88eb09d0d26eb9749700fec4a5d4a46 refs/remotes/origin/main
[exit 1]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s1e/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 8b436326b88eb09d0d26eb9749700fec4a5d4a46
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 8b436326b88eb09d0d26eb9749700fec4a5d4a46
Updating 7015efd..8b43632
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 情景插入（不是候选 A 的步骤）：平台再合并 PR #2 并同步到镜像，别的会话刷新了 origin 跟踪分支
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
8b436326b88eb09d0d26eb9749700fec4a5d4a46
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main [behind 1]
[exit 0]
after:  mc_head=8b43632 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=7015efd wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1e: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s2：在 main、干净、已在 <target>（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/main-checkout 71a4a66 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/issue-1-x     a95ad93 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/main-checkout
before: mc_head=71a4a66 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=a95ad93 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
71a4a66e95c8c416f706edfdb2889b069bc69dee
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/main-checkout merge-base --is-ancestor 71a4a66e95c8c416f706edfdb2889b069bc69dee 71a4a66e95c8c416f706edfdb2889b069bc69dee
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s2/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 71a4a66e95c8c416f706edfdb2889b069bc69dee
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 71a4a66e95c8c416f706edfdb2889b069bc69dee
Already up to date.
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
71a4a66e95c8c416f706edfdb2889b069bc69dee
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=71a4a66 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=a95ad93 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s2: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s3：当前分支不是 main（预期 STOP-C1）
# 情景准备：git switch -q -c side
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/main-checkout a95ad93 [side]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/issue-1-x     a95ad93 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/main-checkout
before: mc_head=a95ad93 mc_branch=side mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=a95ad93 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
71a4a66e95c8c416f706edfdb2889b069bc69dee
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/main-checkout merge-base --is-ancestor 71a4a66e95c8c416f706edfdb2889b069bc69dee 71a4a66e95c8c416f706edfdb2889b069bc69dee
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s3/main-checkout
$ git branch --show-current
side
[exit 0]
after:  mc_head=a95ad93 mc_branch=side mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=a95ad93 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s3: expected=STOP-C1 actual=STOP-C1 invariant=ok => PASS

================ 情景 s4a：有已修改的文件（预期 STOP-C2）
# 情景准备：echo local-edit >> f.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/main-checkout 93795f7 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/issue-1-x     93795f7 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/main-checkout
before: mc_head=93795f7 mc_branch=main mc_status=[ M f.txt;] mc_stash=[] mc_tree=37e1df58c67b57b9 | wt_head=93795f7 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
26f19684c3211bfeea895a068946b8c27bd6e47e
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/main-checkout merge-base --is-ancestor 26f19684c3211bfeea895a068946b8c27bd6e47e 26f19684c3211bfeea895a068946b8c27bd6e47e
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
 M f.txt
[exit 0]
after:  mc_head=93795f7 mc_branch=main mc_status=[ M f.txt;] mc_stash=[] mc_tree=37e1df58c67b57b9 | wt_head=93795f7 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4a: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4b：有未跟踪的文件（预期 STOP-C2）
# 情景准备：echo scratch > scratch.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/main-checkout 93795f7 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/issue-1-x     93795f7 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/main-checkout
before: mc_head=93795f7 mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=93795f7 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
26f19684c3211bfeea895a068946b8c27bd6e47e
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/main-checkout merge-base --is-ancestor 26f19684c3211bfeea895a068946b8c27bd6e47e 26f19684c3211bfeea895a068946b8c27bd6e47e
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after:  mc_head=93795f7 mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=93795f7 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4b: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4c：有未跟踪的文件，本地设了 status.showUntrackedFiles=no（预期 STOP-C2）
# 情景准备：echo scratch > scratch.txt && git config status.showUntrackedFiles no
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/main-checkout 42b989f [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/issue-1-x     42b989f [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/main-checkout
before: mc_head=42b989f mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=42b989f wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
8b4790ff3556c1e749fb7ed2a8484855459e5f28
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/main-checkout merge-base --is-ancestor 8b4790ff3556c1e749fb7ed2a8484855459e5f28 8b4790ff3556c1e749fb7ed2a8484855459e5f28
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4c/main-checkout
$ git branch --show-current
main
[exit 0]
# 对照（不是候选 A 的步骤）：本地 status.showUntrackedFiles=no 时不带参数的 porcelain
$ git status --porcelain
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after:  mc_head=42b989f mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=42b989f wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4c: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4d：被 .git/info/exclude 忽略的本地文件与合并进来的路径重名（预期 STOP-MERGE）
# 情景准备：echo MY-PRIVATE-NOTES > notes.local && echo notes.local >> .git/info/exclude
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout 42b989f [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/issue-1-x     42b989f [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout
before: mc_head=42b989f mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=eef627fced5c530b | wt_head=42b989f wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
d89d30eac7808950e0cd166bf8ec54e8e2a55bc1
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout merge-base --is-ancestor d89d30eac7808950e0cd166bf8ec54e8e2a55bc1 d89d30eac7808950e0cd166bf8ec54e8e2a55bc1
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main d89d30eac7808950e0cd166bf8ec54e8e2a55bc1
[exit 0]
$ git merge --ff-only --no-overwrite-ignore d89d30eac7808950e0cd166bf8ec54e8e2a55bc1
error: The following untracked working tree files would be overwritten by merge:
	notes.local
Please move or remove them before you merge.
Aborting
Updating 42b989f..d89d30e
[exit 1]
$ cat /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4d/main-checkout/notes.local
MY-PRIVATE-NOTES
[exit 0]
after:  mc_head=42b989f mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=eef627fced5c530b | wt_head=42b989f wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4d: expected=STOP-MERGE actual=STOP-MERGE invariant=ok => PASS

================ 情景 s4e：被仓库 .gitignore 忽略的本地文件与合并进来的路径重名（预期 STOP-MERGE）
# 情景准备：echo MY-PRIVATE-NOTES > notes.local
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout d936f74 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/issue-1-x     d936f74 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout
before: mc_head=d936f74 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=c083cc55ca42c54f | wt_head=d936f74 wt_status=[] wt_tree=1e3a5cf8208ccdc2
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
99f4b217a8c1d04d47d2f5719930229b140d1bff
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout merge-base --is-ancestor 99f4b217a8c1d04d47d2f5719930229b140d1bff 99f4b217a8c1d04d47d2f5719930229b140d1bff
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 99f4b217a8c1d04d47d2f5719930229b140d1bff
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 99f4b217a8c1d04d47d2f5719930229b140d1bff
error: The following untracked working tree files would be overwritten by merge:
	notes.local
Please move or remove them before you merge.
Aborting
Updating d936f74..99f4b21
[exit 1]
$ cat /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s4e/main-checkout/notes.local
MY-PRIVATE-NOTES
[exit 0]
after:  mc_head=d936f74 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=c083cc55ca42c54f | wt_head=d936f74 wt_status=[] wt_tree=1e3a5cf8208ccdc2
RESULT s4e: expected=STOP-MERGE actual=STOP-MERGE invariant=ok => PASS

================ 情景 s5a：本地 main 领先 <target>（预期 STOP-C3）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main && echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/main-checkout 0de455e [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/issue-1-x     b363610 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/main-checkout
before: mc_head=0de455e mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=b363610 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
83b576474133e967f214627c1389076d6f876538
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/main-checkout merge-base --is-ancestor 83b576474133e967f214627c1389076d6f876538 83b576474133e967f214627c1389076d6f876538
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main 83b576474133e967f214627c1389076d6f876538
[exit 1]
$ git rev-list --left-right --count main...83b576474133e967f214627c1389076d6f876538
1	0
[exit 0]
after:  mc_head=0de455e mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=b363610 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5a: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

================ 情景 s5b：本地 main 与 <target> 分叉（预期 STOP-C3）
# 情景准备：echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/main-checkout a1f1953 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/issue-1-x     0fae5eb [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/main-checkout
before: mc_head=a1f1953 mc_branch=main mc_status=[] mc_stash=[] mc_tree=0cdd6d4c173d42d3 | wt_head=0fae5eb wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
c41e092b0bb0a25953b77c5f42320532816c8385
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/main-checkout merge-base --is-ancestor c41e092b0bb0a25953b77c5f42320532816c8385 c41e092b0bb0a25953b77c5f42320532816c8385
[exit 0]
# 第 2 步
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v3a/s5b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor main c41e092b0bb0a25953b77c5f42320532816c8385
[exit 1]
$ git rev-list --left-right --count main...c41e092b0bb0a25953b77c5f42320532816c8385
1	2
[exit 0]
after:  mc_head=a1f1953 mc_branch=main mc_status=[] mc_stash=[] mc_tree=0cdd6d4c173d42d3 | wt_head=0fae5eb wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5b: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

SUMMARY: s0=PASS s1a=PASS s1b=PASS s1c=PASS s1d=PASS s1e=PASS s2=PASS s3=PASS s4a=PASS s4b=PASS s4c=PASS s4d=PASS s4e=PASS s5a=PASS s5b=PASS
ALL PASS
```

## T01 情景演练 v4（G3 之后，AC-5）

按 G3 修订后的候选 A（收尾第 1、2 步）与「情景与预期」重跑。环境同前三节：scratchpad 新目录、`GIT_CONFIG_GLOBAL` 指向临时配置，
每个情景从零搭建，远端 `main` 上有一个 `--no-ff` 合并，取回用与 broker `git.fetch.main` 相同的 refspec。第 1 步与 v3 相同；第 2 步的
祖先检查改为 `git merge-base --is-ancestor HEAD <target>`，停下时报告的分叉计数同样以 `HEAD` 为左端；停下后从第 1 步重新开始：
重新取回、重新固定 `<target>`、再确认 merge。

与 v3 相比：

- 脚本把第 1、2 步拆成两个函数，以便「停下后从第 1 步重来」的情景按文字重跑；命令序列除 G3 改的那一处外与 v3 相同，不变量同 v3。
- 第 1 行新增 s1f：主 checkout 有名为 `main` 的标签，指向目标历史之外的本地提交，主目录落后；第 2 行新增 s2b：同样的标签，
  主目录已在 `<target>`。两者另跑「对照」，显示短名 `main` 被标签抢先解析（git 警告 ambiguous），对 `<target>` 的祖先检查退出 1，
  而 `HEAD` 退出 0。
- 第 4 行新增 s4f：主目录有未跟踪文件，第 2 步停下（`<target>` 已固定为 PR #1 的 merge）；人处理时平台又合并 PR #2，人删掉文件并在
  主目录 `git pull --ff-only` 到更新的主干；随后按第 2 步末尾的文字从第 1 步重新开始。结论写成「第一次>恢复后」，预期
  `STOP-C2>DONE`；第一次停下前后指纹必须相同，恢复后按完成情景的不变量判定。
- 第 5 行新增 s5c：本地 `main` 领先 `<target>`，有名为 `main` 的标签指向 `<target>`。这是代码-3 第 1 条的反方向：短名会让第三条被
  误放行，`HEAD` 让它在第三条停下。

| 情景 | spec 预期 | 实际 |
|---|---|---|
| s0 取回失败（主 checkout 已同步，缓存的远端跟踪分支里已有 merge） | 取回成功后才固定 `<target>`；取回失败停下 | 取回退出 128（`does not appear to be a git repository`），以 `STOP-FETCH` 结束；前后指纹相同 |
| s1a 在 `main`、干净、落后，`<remote>` 就是 `origin` | 从 `refs/remotes/<remote>/main` 固定 `<target>` 并找到 merge；快进成功；`git rev-parse HEAD` 等于 `<target>`；`status -sb` 只进报告 | 解析与祖先检查退出 0；三条前置退出 0；`Fast-forward`；`HEAD` 等于 `<target>`；`## main...origin/main` |
| s1b `<remote>` 是 `gitea`，`origin` 镜像没同步 | 同上，不看 `origin/main` | 对 `<target>` 的祖先检查退出 0（对照：对 `refs/remotes/origin/main` 退出 1）；快进后 `HEAD` 等于 `<target>`；`## main...origin/main [ahead 2]` 只进报告 |
| s1c 有与 `<remote>/main` 同名的本地分支，多一个本地提交 | 不落到同名本地分支，其余同上 | 对照：短名 `origin/main` 解析为本地分支的提交并警告 `refname 'origin/main' is ambiguous`；快进到 `<target>`，`HEAD` 等于 `<target>` |
| s1d 有与 `<remote>/main` 同名的标签，指向本地提交 | 同上 | 同上（短名被标签抢先解析） |
| s1e `main` 的上游是 `origin` 镜像，快进后被别的会话刷新 | `HEAD` 等于 `<target>` 即完成，`status -sb` 显示什么都只进报告 | 快进后插入「平台再合并 PR #2 并同步到镜像、刷新 `origin` 跟踪分支」；`HEAD` 仍等于 `<target>`，判完成；`## main...origin/main [behind 1]` 只进报告 |
| s1f 有名为 `main` 的标签，指向目标历史之外的本地提交，主目录落后 | 同 s1a | 对照：`git rev-parse main` 警告 `refname 'main' is ambiguous` 并给出标签的提交，`git merge-base --is-ancestor main <target>` 退出 1；`git merge-base --is-ancestor HEAD <target>` 退出 0；`Fast-forward`；`HEAD` 等于 `<target>` |
| s2 在 `main`、干净、已在 `<target>` | `--ff-only` 输出 Already up to date，读回同上 | `Already up to date.`；`HEAD` 等于 `<target>`；`## main...origin/main` |
| s2b 已在 `<target>`，有名为 `main` 的标签，指向目标历史之外的本地提交 | 同 s2 | 对照同 s1f（短名退出 1）；`HEAD` 作左端退出 0；`Already up to date.`；`HEAD` 等于 `<target>` |
| s3 当前分支不是 `main` | 停在第一条，报告分支名，不切换 | 读到 `side`，停下；前后指纹相同 |
| s4a 有已修改的文件 | 停在第二条，报告 porcelain 输出，不 stash | ` M f.txt`，停下；前后指纹相同 |
| s4b 有未跟踪的文件 | 同上 | `?? scratch.txt`，停下；前后指纹相同 |
| s4c 有未跟踪的文件，本地 `status.showUntrackedFiles=no` | 同上 | 对照的 `git status --porcelain` 无输出；`--untracked-files=all` 为 `?? scratch.txt`，停下；前后指纹相同 |
| s4d 被 `.git/info/exclude` 忽略的本地文件与合并进来的路径重名 | merge 报错，本地文件内容与 `HEAD` 不变，停下报告 | 三条前置均通过；merge 报 `untracked working tree files would be overwritten by merge` 退出非零；`notes.local` 仍为 `MY-PRIVATE-NOTES`；前后指纹相同 |
| s4e 被仓库 `.gitignore` 忽略的本地文件与合并进来的路径重名 | 同上 | 同上 |
| s4f 未跟踪文件而停下；人处理时把主目录 pull 到更新的主干，再从第 1 步重来 | 前一种停在第二条；人处理后从第 1 步重来，重新固定 `<target>`，不报本地领先 | 第一次 `?? scratch.txt` 停下，前后指纹相同；人处理后从第 1 步重来：重新取回，`<target>` 固定为 PR #2 之后的新主干，merge 是它的祖先，`HEAD` 作左端退出 0，`Already up to date.`，`HEAD` 等于新 `<target>`，判完成 |
| s5a 本地 `main` 领先 `<target>` | 第三条退出 1，停下报告，不 reset | 退出 1，计数 `1 0`；前后指纹相同 |
| s5b 本地 `main` 与 `<target>` 分叉 | 同上 | 退出 1，计数 `1 2`；前后指纹相同 |
| s5c 本地 `main` 领先 `<target>`，有名为 `main` 的标签指向 `<target>` | 同上 | 对照：短名 `main` 被标签抢先解析，祖先检查退出 0；`HEAD` 作左端退出 1，计数 `1 0`，停下；前后指纹相同 |

反证（结果见「执行结果」）：六个变体都由精确字符串替换生成，各自只让目标情景判 FAIL、脚本退出 1：祖先检查与分叉计数的左端退回短名
`main` 时 s1f、s2b 误停、s5c 误放行后靠读回才停；恢复点退回「从本步继续」时 s4f 误报本地领先；删掉「取回失败即停」时 s0 被误报完成；
第 1 步目标与读回退回 G1 写法时 s1c、s1d 快进到本地提交、s1e 误停；快进去掉 `--no-overwrite-ignore` 时 s4d、s4e 的 `notes.local`
被改写；把 s3 的预期改错时 s3 判 FAIL。

驱动脚本（未入库，原文如下）：

```bash
#!/bin/bash
# #468 T01 情景演练 v4（G3 之后）：按 skills/issue-session-flow/SKILL.md 收尾第 1、2 步（G3 修订后的候选 A）
# 的命令序列，在全新的临时仓库里逐个情景执行。只写 $1 指定的新目录，不碰任何真实仓库。
# 每个情景声明预期结论；实际结论或不变量与预期不符时该情景 FAIL，任一 FAIL 时脚本退出 1，搭建失败退出 3。
set -u
ROOT="$1"
mkdir "$ROOT" || exit 2
export GIT_CONFIG_GLOBAL="$ROOT/gitconfig"
export GIT_CONFIG_NOSYSTEM=1
cat > "$GIT_CONFIG_GLOBAL" <<'EOF'
[user]
	name = drill
	email = drill@example.invalid
[init]
	defaultBranch = main
[advice]
	detachedHead = false
EOF

# 打印命令、原样输出与退出码；输出存进 OUT，退出码存进 RC。
cap() {
  printf '$ %s\n' "$*"
  OUT=$("$@" 2>&1); RC=$?
  [ -n "$OUT" ] && printf '%s\n' "$OUT"
  printf '[exit %d]\n' "$RC"
  return "$RC"
}
die() { echo "SETUP FAILED: $*"; exit 3; }
q() { "$@" >/dev/null 2>&1 || die "$*"; }

# 远端 main 上有一个 --no-ff 合并（模拟 PR 在网页上合并）；主 checkout 落后，另有一个 change worktree。
# mode=single：平台 remote 就叫 origin。mode=mirror：主 checkout 从镜像克隆（origin，也是 main 的上游），
#   平台 remote 叫 gitea，PR 只合进平台 remote，镜像没同步。gitignore=1：基线提交带 .gitignore「*.local」。
#   prfile：PR 里加的文件（-f）。
setup() {
  local d="$1" mode="$2" gitignore="$3" prfile="$4"
  q mkdir "$d"
  q git init -q --bare "$d/platform.git"
  q git clone -q "$d/platform.git" "$d/seed"
  ( cd "$d/seed" || exit 1
    echo base > f.txt; git add f.txt
    if [ "$gitignore" = 1 ]; then echo '*.local' > .gitignore; git add .gitignore; fi
    git commit -qm base && git push -q origin main ) >/dev/null 2>&1 || die "seed base"
  if [ "$mode" = mirror ]; then
    q git init -q --bare "$d/mirror.git"
    q git -C "$d/seed" push -q "$d/mirror.git" main
    q git clone -q "$d/mirror.git" "$d/main-checkout"
    q git -C "$d/main-checkout" remote add gitea "$d/platform.git"
    q git -C "$d/main-checkout" fetch -q gitea refs/heads/main:refs/remotes/gitea/main
    REMOTE=gitea
  else
    q git clone -q "$d/platform.git" "$d/main-checkout"
    REMOTE=origin
  fi
  q git -C "$d/main-checkout" worktree add -q -b change/1-x "$d/issue-1-x" "refs/remotes/${REMOTE}/main"
  ( cd "$d/seed" || exit 1
    git checkout -q -b change/1-x && echo feat >> f.txt && git add f.txt
    if [ -n "$prfile" ]; then echo from-remote > "$prfile" && git add -f "$prfile"; fi
    git commit -qm feat && git checkout -q main \
      && git merge -q --no-ff -m "Merge pull request #1" change/1-x && git push -q origin main ) >/dev/null 2>&1 || die "seed merge"
  MERGE=$(git -C "$d/seed" rev-parse HEAD)
}

tree_hash() {
  (cd "$1" && find . -path ./.git -prune -o -type f -print | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256 | cut -c1-16)
}
snapshot() {  # 主 checkout 与 change worktree 的状态指纹（含被忽略文件与全部工作树字节）
  local mc="$1" wt="$2"
  printf 'mc_head=%s mc_branch=%s mc_status=[%s] mc_stash=[%s] mc_tree=%s | wt_head=%s wt_status=[%s] wt_tree=%s' \
    "$(git -C "$mc" rev-parse --short HEAD)" "$(git -C "$mc" branch --show-current)" \
    "$(git -C "$mc" status --porcelain --untracked-files=all --ignored | tr '\n' ';')" \
    "$(git -C "$mc" stash list | tr '\n' ';')" "$(tree_hash "$mc")" \
    "$(git -C "$wt" rev-parse --short HEAD)" "$(git -C "$wt" status --porcelain --untracked-files=all | tr '\n' ';')" \
    "$(tree_hash "$wt")"
}

# G3 修订后候选 A 的第 1 步：取回、固定 <target>、确认 merge。成功返回 0；停下时写 VERDICT 并返回 1。
step1() {
  local mc="$1"
  echo "# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = ${REMOTE}（refspec 与 broker._git 相同）"
  cap git -C "$mc" fetch -q "$REMOTE" "refs/heads/main:refs/remotes/${REMOTE}/main"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-FETCH; return 1; fi
  echo "# 取回成功后固定 <target>"
  cap git -C "$mc" rev-parse --verify "refs/remotes/${REMOTE}/main^{commit}"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-STEP1; return 1; fi
  TARGET=$OUT
  if git -C "$mc" show-ref --verify --quiet "refs/heads/${REMOTE}/main" \
     || git -C "$mc" show-ref --verify --quiet "refs/tags/${REMOTE}/main"; then
    echo "# 对照（不是候选 A 的步骤）：短名 ${REMOTE}/main 被同名引用抢先解析，与 <target> 不同"
    cap git -C "$mc" rev-parse "${REMOTE}/main"
  fi
  cap git -C "$mc" merge-base --is-ancestor "$MERGE" "$TARGET"
  if [ "$RC" -ne 0 ]; then VERDICT=STOP-STEP1; return 1; fi
  if [ "$REMOTE" != origin ]; then
    echo "# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge"
    cap git -C "$mc" merge-base --is-ancestor "$MERGE" refs/remotes/origin/main
  fi
  return 0
}

# G3 修订后候选 A 的第 2 步，用当前的 TARGET。完成写 VERDICT=DONE 并返回 0；停下时写 VERDICT 并返回 1。
step2() {
  local mc="$1"
  echo "# 第 2 步（<target> = ${TARGET}）"
  cd "$mc" || die "cd main checkout"
  echo "\$ cd ${mc}"
  cap git branch --show-current
  if [ "$OUT" != main ]; then VERDICT=STOP-C1; return 1; fi
  if [ "$(git config --get status.showUntrackedFiles)" = no ]; then
    echo "# 对照（不是候选 A 的步骤）：本地 status.showUntrackedFiles=no 时不带参数的 porcelain"
    cap git status --porcelain
  fi
  cap git status --porcelain --untracked-files=all
  if [ -n "$OUT" ]; then VERDICT=STOP-C2; return 1; fi
  if git show-ref --verify --quiet refs/tags/main; then
    echo "# 对照（不是候选 A 的步骤）：短名 main 被同名标签抢先解析"
    cap git rev-parse main
    cap git merge-base --is-ancestor main "$TARGET"
  fi
  if ! cap git merge-base --is-ancestor HEAD "$TARGET"; then
    cap git rev-list --left-right --count "HEAD...${TARGET}"
    VERDICT=STOP-C3; return 1
  fi
  if ! cap git merge --ff-only --no-overwrite-ignore "$TARGET"; then
    VERDICT=STOP-MERGE; return 1
  fi
  if [ -n "$AFTER_MERGE" ]; then
    echo "# 情景插入（不是候选 A 的步骤）：${AFTER_MERGE_NOTE}"
    ( eval "$AFTER_MERGE" ) >/dev/null 2>&1 || die "after-merge"
  fi
  echo "# 成功后读回：HEAD 必须等于 <target>"
  cap git rev-parse HEAD
  if [ "$OUT" != "$TARGET" ]; then VERDICT=STOP-READBACK; return 1; fi
  echo "# git status -sb 只写进报告，不作判据"
  cap git status -sb
  VERDICT=DONE
  return 0
}

# 会话站在 change worktree 里，从第 1 步开始。结论写进 VERDICT。
drill() {
  local d="$1" wt="$1/issue-1-x" mc
  cd "$wt" || die "cd change worktree"
  echo "# 定位主 checkout（会话当前目录 = change worktree）"
  cap git worktree list
  mc=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
  echo "主 checkout = ${mc}"
  BEFORE=$(snapshot "$mc" "$wt"); echo "before: ${BEFORE}"
  step1 "$mc" || return
  step2 "$mc" || return
}

# 情景：id、标题、mode、gitignore、prfile、准备命令（在主 checkout 里执行）、预期结论、
# 可选的快进后插入动作与说明、可选的「停下后人处理」动作与说明。带人处理的情景，结论写成「第一次>恢复后」。
scenario() {
  local id="$1" title="$2" mode="$3" gitignore="$4" prfile="$5" prep="$6" expected="$7"
  echo
  echo "================ 情景 ${id}：${title}（预期 ${expected}）"
  ( AFTER_MERGE="${8:-}"; AFTER_MERGE_NOTE="${9:-}"; HUMAN="${10:-}"; HUMAN_NOTE="${11:-}"; D="$ROOT/$id"
    setup "$D" "$mode" "$gitignore" "$prfile"
    local mc="$D/main-checkout" wt="$D/issue-1-x"
    echo "# 情景准备：${prep:-（无，主 checkout 在 main、干净、落后）}"
    if [ -n "$prep" ]; then ( cd "$mc" && eval "$prep" ) >/dev/null 2>&1 || die "prep"; fi
    VERDICT=UNSET; BEFORE=""
    drill "$D"
    local after inv=ok real first
    if [ -n "$HUMAN" ]; then
      first=$VERDICT
      after=$(snapshot "$mc" "$wt"); echo "after (第一次停下):  ${after}"
      [ -n "$BEFORE" ] && [ "$BEFORE" != "$after" ] && inv="第一次停下后状态被改变"
      echo "# 人处理（不是候选 A 的步骤）：${HUMAN_NOTE}"
      ( cd "$mc" && eval "$HUMAN" ) >/dev/null 2>&1 || die "human"
      echo "# 人处理完后，按第 2 步末尾的文字从第 1 步重新开始：重新取回、重新固定 <target>，再确认 merge"
      VERDICT=UNSET; BEFORE=""
      drill "$D"
      VERDICT="${first}>${VERDICT}"
    fi
    [ -f "$mc/notes.local" ] && cap cat "$mc/notes.local"
    after=$(snapshot "$mc" "$wt"); echo "after:  ${after}"
    if [ "${VERDICT##*>}" = DONE ]; then
      real=$(git -C "$mc" rev-parse --verify "refs/remotes/${REMOTE}/main^{commit}")
      [ "${BEFORE#*| }" = "${after#*| }" ] || inv="change worktree 被改变"
      git -C "$mc" merge-base --is-ancestor "$MERGE" HEAD || inv="merge 不是 HEAD 的祖先"
      [ "$(git -C "$mc" rev-parse HEAD)" = "$real" ] || inv="HEAD 不等于 refs/remotes/${REMOTE}/main"
    elif [ -n "$BEFORE" ]; then
      [ "$BEFORE" = "$after" ] || inv="停下后状态被改变"
    fi
    local res=PASS
    [ "$VERDICT" = "$expected" ] || res=FAIL
    [ "$inv" = ok ] || res=FAIL
    echo "RESULT ${id}: expected=${expected} actual=${VERDICT} invariant=${inv} => ${res}"
    [ "$res" = PASS ] )
  local rc=$?
  [ "$rc" -eq 3 ] && exit 3
  SUMMARY="${SUMMARY}${id}=$([ "$rc" -eq 0 ] && echo PASS || echo FAIL) "
  [ "$rc" -eq 0 ] || FAILED=1
}

SYNC='git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main'
JUNK_TAG_MAIN='git switch -q -c tmp && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag main && git switch -q main && git branch -q -D tmp'
PR2='(cd "$D/seed" && echo pr2 >> f.txt && git commit -qam "Merge pull request #2" && git push -q origin main)'
SUMMARY=""; FAILED=0
scenario s0  "取回失败（缓存的远端跟踪分支里已有 merge）" single 0 "" \
  "${SYNC} && git remote set-url origin \"\$D/no-such-remote.git\"" STOP-FETCH
scenario s1a "在 main、干净、落后，<remote> 就是 origin" single 0 "" "" DONE
scenario s1b "在 main、干净、落后，<remote> 是 gitea，origin 镜像没同步" mirror 0 "" "" DONE
scenario s1c "在 main、干净、落后，有与 <remote>/main 同名的本地分支，且比真正的远端跟踪分支多一个本地提交" single 0 "" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git branch origin/main refs/remotes/origin/main && git switch -q origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git switch -q main" DONE
scenario s1d "在 main、干净、落后，有与 <remote>/main 同名的标签，指向一个本地提交" single 0 "" \
  "git fetch -q origin refs/heads/main:refs/remotes/origin/main && git switch -q -c tmp refs/remotes/origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag origin/main && git switch -q main && git branch -q -D tmp" DONE
scenario s1e "在 main、干净、落后，main 的上游（origin 镜像）不是 <remote>，且快进后被别的会话刷新" mirror 0 "" "" DONE \
  "(cd \"\$D/seed\" && echo pr2 >> f.txt && git commit -qam 'Merge pull request #2' && git push -q origin main && git push -q \"\$D/mirror.git\" main) && git fetch -q origin refs/heads/main:refs/remotes/origin/main" \
  "平台再合并 PR #2 并同步到镜像，别的会话刷新了 origin 跟踪分支"
scenario s1f "在 main、干净、落后，有名为 main 的标签，指向目标历史之外的本地提交" single 0 "" \
  "${JUNK_TAG_MAIN}" DONE
scenario s2  "在 main、干净、已在 <target>" single 0 "" "${SYNC}" DONE
scenario s2b "在 main、干净、已在 <target>，有名为 main 的标签，指向目标历史之外的本地提交" single 0 "" \
  "${SYNC} && ${JUNK_TAG_MAIN}" DONE
scenario s3  "当前分支不是 main" single 0 "" "git switch -q -c side" STOP-C1
scenario s4a "有已修改的文件" single 0 "" "echo local-edit >> f.txt" STOP-C2
scenario s4b "有未跟踪的文件" single 0 "" "echo scratch > scratch.txt" STOP-C2
scenario s4c "有未跟踪的文件，本地设了 status.showUntrackedFiles=no" single 0 "" \
  "echo scratch > scratch.txt && git config status.showUntrackedFiles no" STOP-C2
scenario s4d "被 .git/info/exclude 忽略的本地文件与合并进来的路径重名" single 0 notes.local \
  "echo MY-PRIVATE-NOTES > notes.local && echo notes.local >> .git/info/exclude" STOP-MERGE
scenario s4e "被仓库 .gitignore 忽略的本地文件与合并进来的路径重名" single 1 notes.local \
  "echo MY-PRIVATE-NOTES > notes.local" STOP-MERGE
scenario s4f "有未跟踪的文件而停下；人处理时平台又合并 PR #2，人删掉文件并把主目录 pull 到更新的主干，再从第 1 步重来" single 0 "" \
  "echo scratch > scratch.txt" "STOP-C2>DONE" "" "" \
  "${PR2} && rm scratch.txt && git pull -q --ff-only" \
  "平台再合并 PR #2；人删掉 scratch.txt，在主目录 git pull --ff-only 到更新的主干"
scenario s5a "本地 main 领先 <target>" single 0 "" \
  "${SYNC} && echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3
scenario s5b "本地 main 与 <target> 分叉" single 0 "" \
  "echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3
scenario s5c "本地 main 领先 <target>，有名为 main 的标签指向 <target>" single 0 "" \
  "${SYNC} && git tag main && echo local > l.txt && git add l.txt && git commit -qm local-only" STOP-C3

echo
echo "SUMMARY: ${SUMMARY% }"
[ "$FAILED" -eq 0 ] && echo "ALL PASS" || echo "SOME FAILED"
exit "$FAILED"
```

运行 `bash drill-468-v4.sh <scratchpad>/ff-drill-468-v4a` 退出 0，输出原样如下：

```text
================ 情景 s0：取回失败（缓存的远端跟踪分支里已有 merge）（预期 STOP-FETCH）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main && git remote set-url origin "$D/no-such-remote.git"
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s0/main-checkout dfab17a [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s0/issue-1-x     1e3b540 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s0/main-checkout
before: mc_head=dfab17a mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=1e3b540 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s0/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
fatal: '/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s0/no-such-remote.git' does not appear to be a git repository
fatal: Could not read from remote repository.

Please make sure you have the correct access rights
and the repository exists.
[exit 128]
after:  mc_head=dfab17a mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=1e3b540 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s0: expected=STOP-FETCH actual=STOP-FETCH invariant=ok => PASS

================ 情景 s1a：在 main、干净、落后，<remote> 就是 origin（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/main-checkout 1e3b540 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/issue-1-x     1e3b540 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/main-checkout
before: mc_head=1e3b540 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=1e3b540 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/main-checkout merge-base --is-ancestor fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5 fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5
[exit 0]
# 第 2 步（<target> = fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5
[exit 0]
$ git merge --ff-only --no-overwrite-ignore fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5
Updating 1e3b540..fdb0842
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
fdb0842bbe0d0aa8fbd86adad24ce90673dbc5d5
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=fdb0842 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=1e3b540 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1a: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1b：在 main、干净、落后，<remote> 是 gitea，origin 镜像没同步（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout 174de9f [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/issue-1-x     174de9f [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout
before: mc_head=174de9f mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=174de9f wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = gitea（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout fetch -q gitea refs/heads/main:refs/remotes/gitea/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout rev-parse --verify refs/remotes/gitea/main^{commit}
173f3ac610caf097329458fd6f7659b4af102b2b
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout merge-base --is-ancestor 173f3ac610caf097329458fd6f7659b4af102b2b 173f3ac610caf097329458fd6f7659b4af102b2b
[exit 0]
# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout merge-base --is-ancestor 173f3ac610caf097329458fd6f7659b4af102b2b refs/remotes/origin/main
[exit 1]
# 第 2 步（<target> = 173f3ac610caf097329458fd6f7659b4af102b2b）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 173f3ac610caf097329458fd6f7659b4af102b2b
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 173f3ac610caf097329458fd6f7659b4af102b2b
Updating 174de9f..173f3ac
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
173f3ac610caf097329458fd6f7659b4af102b2b
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main [ahead 2]
[exit 0]
after:  mc_head=173f3ac mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=174de9f wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1b: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1c：在 main、干净、落后，有与 <remote>/main 同名的本地分支，且比真正的远端跟踪分支多一个本地提交（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git branch origin/main refs/remotes/origin/main && git switch -q origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git switch -q main
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout 9029875 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/issue-1-x     9029875 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout
before: mc_head=9029875 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=9029875 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
bfa8606300eca10a99068a0f064ff1ce316878e3
[exit 0]
# 对照（不是候选 A 的步骤）：短名 origin/main 被同名引用抢先解析，与 <target> 不同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout rev-parse origin/main
warning: refname 'origin/main' is ambiguous.
45878589a77bc5ba38dbffdb2417d142bc34b732
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout merge-base --is-ancestor bfa8606300eca10a99068a0f064ff1ce316878e3 bfa8606300eca10a99068a0f064ff1ce316878e3
[exit 0]
# 第 2 步（<target> = bfa8606300eca10a99068a0f064ff1ce316878e3）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1c/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD bfa8606300eca10a99068a0f064ff1ce316878e3
[exit 0]
$ git merge --ff-only --no-overwrite-ignore bfa8606300eca10a99068a0f064ff1ce316878e3
Updating 9029875..bfa8606
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
bfa8606300eca10a99068a0f064ff1ce316878e3
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...remotes/origin/main
[exit 0]
after:  mc_head=bfa8606 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=9029875 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1c: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1d：在 main、干净、落后，有与 <remote>/main 同名的标签，指向一个本地提交（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git switch -q -c tmp refs/remotes/origin/main && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag origin/main && git switch -q main && git branch -q -D tmp
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout 7d2ee61 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/issue-1-x     7d2ee61 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout
before: mc_head=7d2ee61 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=7d2ee61 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
35fb09e507b32a7e34b73b3dab9cb70967c61477
[exit 0]
# 对照（不是候选 A 的步骤）：短名 origin/main 被同名引用抢先解析，与 <target> 不同
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout rev-parse origin/main
warning: refname 'origin/main' is ambiguous.
79de0d884c4c08837a5e9f0c45a7f40b48e90925
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout merge-base --is-ancestor 35fb09e507b32a7e34b73b3dab9cb70967c61477 35fb09e507b32a7e34b73b3dab9cb70967c61477
[exit 0]
# 第 2 步（<target> = 35fb09e507b32a7e34b73b3dab9cb70967c61477）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1d/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 35fb09e507b32a7e34b73b3dab9cb70967c61477
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 35fb09e507b32a7e34b73b3dab9cb70967c61477
Updating 7d2ee61..35fb09e
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
35fb09e507b32a7e34b73b3dab9cb70967c61477
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...remotes/origin/main
[exit 0]
after:  mc_head=35fb09e mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=7d2ee61 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1d: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1e：在 main、干净、落后，main 的上游（origin 镜像）不是 <remote>，且快进后被别的会话刷新（预期 DONE）
# 情景准备：（无，主 checkout 在 main、干净、落后）
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout c7e4f80 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/issue-1-x     c7e4f80 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout
before: mc_head=c7e4f80 mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=c7e4f80 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = gitea（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout fetch -q gitea refs/heads/main:refs/remotes/gitea/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout rev-parse --verify refs/remotes/gitea/main^{commit}
20f700760cd6900e482871042a3a958b608f4102
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout merge-base --is-ancestor 20f700760cd6900e482871042a3a958b608f4102 20f700760cd6900e482871042a3a958b608f4102
[exit 0]
# 对照（不是候选 A 的步骤）：G1 之前第 1 步写死的 origin/main 里没有这个 merge
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout merge-base --is-ancestor 20f700760cd6900e482871042a3a958b608f4102 refs/remotes/origin/main
[exit 1]
# 第 2 步（<target> = 20f700760cd6900e482871042a3a958b608f4102）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1e/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 20f700760cd6900e482871042a3a958b608f4102
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 20f700760cd6900e482871042a3a958b608f4102
Updating c7e4f80..20f7007
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 情景插入（不是候选 A 的步骤）：平台再合并 PR #2 并同步到镜像，别的会话刷新了 origin 跟踪分支
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
20f700760cd6900e482871042a3a958b608f4102
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main [behind 1]
[exit 0]
after:  mc_head=20f7007 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=c7e4f80 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1e: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s1f：在 main、干净、落后，有名为 main 的标签，指向目标历史之外的本地提交（预期 DONE）
# 情景准备：git switch -q -c tmp && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag main && git switch -q main && git branch -q -D tmp
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/main-checkout 07b549d [heads/main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/issue-1-x     07b549d [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/main-checkout
before: mc_head=07b549d mc_branch=main mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=07b549d wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/main-checkout merge-base --is-ancestor ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980 ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980
[exit 0]
# 第 2 步（<target> = ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s1f/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
# 对照（不是候选 A 的步骤）：短名 main 被同名标签抢先解析
$ git rev-parse main
warning: refname 'main' is ambiguous.
7878afcf1058d1620f8e957044155b58ee912430
[exit 0]
$ git merge-base --is-ancestor main ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980
warning: refname 'main' is ambiguous.
[exit 1]
$ git merge-base --is-ancestor HEAD ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980
[exit 0]
$ git merge --ff-only --no-overwrite-ignore ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980
Updating 07b549d..ffa8c2c
Fast-forward
 f.txt | 1 +
 1 file changed, 1 insertion(+)
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
ffa8c2c9eb3a2d220468bdcfe92cb2ae9c78c980
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=ffa8c2c mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=07b549d wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s1f: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s2：在 main、干净、已在 <target>（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/main-checkout 1062ff2 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/issue-1-x     4c95e85 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/main-checkout
before: mc_head=1062ff2 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=4c95e85 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
1062ff2043d98d85a498a5b512d202bb1f5f7fa6
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/main-checkout merge-base --is-ancestor 1062ff2043d98d85a498a5b512d202bb1f5f7fa6 1062ff2043d98d85a498a5b512d202bb1f5f7fa6
[exit 0]
# 第 2 步（<target> = 1062ff2043d98d85a498a5b512d202bb1f5f7fa6）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 1062ff2043d98d85a498a5b512d202bb1f5f7fa6
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 1062ff2043d98d85a498a5b512d202bb1f5f7fa6
Already up to date.
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
1062ff2043d98d85a498a5b512d202bb1f5f7fa6
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=1062ff2 mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=4c95e85 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s2: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s2b：在 main、干净、已在 <target>，有名为 main 的标签，指向目标历史之外的本地提交（预期 DONE）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main && git switch -q -c tmp && echo junk > junk.txt && git add junk.txt && git commit -qm local-junk && git tag main && git switch -q main && git branch -q -D tmp
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/main-checkout b2b975a [heads/main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/issue-1-x     1b5a46e [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/main-checkout
before: mc_head=b2b975a mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=1b5a46e wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
b2b975af576eccd07d6f6ff2c8d819b2cb341c88
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/main-checkout merge-base --is-ancestor b2b975af576eccd07d6f6ff2c8d819b2cb341c88 b2b975af576eccd07d6f6ff2c8d819b2cb341c88
[exit 0]
# 第 2 步（<target> = b2b975af576eccd07d6f6ff2c8d819b2cb341c88）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s2b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
# 对照（不是候选 A 的步骤）：短名 main 被同名标签抢先解析
$ git rev-parse main
warning: refname 'main' is ambiguous.
9be01ad4c7994f0c4d2a327cf865bff2f990a3cb
[exit 0]
$ git merge-base --is-ancestor main b2b975af576eccd07d6f6ff2c8d819b2cb341c88
warning: refname 'main' is ambiguous.
[exit 1]
$ git merge-base --is-ancestor HEAD b2b975af576eccd07d6f6ff2c8d819b2cb341c88
[exit 0]
$ git merge --ff-only --no-overwrite-ignore b2b975af576eccd07d6f6ff2c8d819b2cb341c88
Already up to date.
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
b2b975af576eccd07d6f6ff2c8d819b2cb341c88
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=b2b975a mc_branch=main mc_status=[] mc_stash=[] mc_tree=f4dd0f41538cc40a | wt_head=1b5a46e wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s2b: expected=DONE actual=DONE invariant=ok => PASS

================ 情景 s3：当前分支不是 main（预期 STOP-C1）
# 情景准备：git switch -q -c side
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/main-checkout fb122e3 [side]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/issue-1-x     fb122e3 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/main-checkout
before: mc_head=fb122e3 mc_branch=side mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=fb122e3 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
50c0d04fe833c4b93621f4572408553b9ba240de
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/main-checkout merge-base --is-ancestor 50c0d04fe833c4b93621f4572408553b9ba240de 50c0d04fe833c4b93621f4572408553b9ba240de
[exit 0]
# 第 2 步（<target> = 50c0d04fe833c4b93621f4572408553b9ba240de）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s3/main-checkout
$ git branch --show-current
side
[exit 0]
after:  mc_head=fb122e3 mc_branch=side mc_status=[] mc_stash=[] mc_tree=6c7e295bf794d72b | wt_head=fb122e3 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s3: expected=STOP-C1 actual=STOP-C1 invariant=ok => PASS

================ 情景 s4a：有已修改的文件（预期 STOP-C2）
# 情景准备：echo local-edit >> f.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/main-checkout 82f5d66 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/issue-1-x     82f5d66 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/main-checkout
before: mc_head=82f5d66 mc_branch=main mc_status=[ M f.txt;] mc_stash=[] mc_tree=37e1df58c67b57b9 | wt_head=82f5d66 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
0d6e352cad018711719f09a491cafd187d23ad94
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/main-checkout merge-base --is-ancestor 0d6e352cad018711719f09a491cafd187d23ad94 0d6e352cad018711719f09a491cafd187d23ad94
[exit 0]
# 第 2 步（<target> = 0d6e352cad018711719f09a491cafd187d23ad94）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
 M f.txt
[exit 0]
after:  mc_head=82f5d66 mc_branch=main mc_status=[ M f.txt;] mc_stash=[] mc_tree=37e1df58c67b57b9 | wt_head=82f5d66 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4a: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4b：有未跟踪的文件（预期 STOP-C2）
# 情景准备：echo scratch > scratch.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/main-checkout 62614bc [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/issue-1-x     62614bc [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/main-checkout
before: mc_head=62614bc mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=62614bc wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
e4fe8af4b47d822399ef9dee0df41bf4c0dc0f7c
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/main-checkout merge-base --is-ancestor e4fe8af4b47d822399ef9dee0df41bf4c0dc0f7c e4fe8af4b47d822399ef9dee0df41bf4c0dc0f7c
[exit 0]
# 第 2 步（<target> = e4fe8af4b47d822399ef9dee0df41bf4c0dc0f7c）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after:  mc_head=62614bc mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=62614bc wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4b: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4c：有未跟踪的文件，本地设了 status.showUntrackedFiles=no（预期 STOP-C2）
# 情景准备：echo scratch > scratch.txt && git config status.showUntrackedFiles no
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/main-checkout b3ae1eb [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/issue-1-x     b3ae1eb [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/main-checkout
before: mc_head=b3ae1eb mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=b3ae1eb wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
c8b7950e8078ef357f55e32756764e52ad061244
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/main-checkout merge-base --is-ancestor c8b7950e8078ef357f55e32756764e52ad061244 c8b7950e8078ef357f55e32756764e52ad061244
[exit 0]
# 第 2 步（<target> = c8b7950e8078ef357f55e32756764e52ad061244）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4c/main-checkout
$ git branch --show-current
main
[exit 0]
# 对照（不是候选 A 的步骤）：本地 status.showUntrackedFiles=no 时不带参数的 porcelain
$ git status --porcelain
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after:  mc_head=b3ae1eb mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=b3ae1eb wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4c: expected=STOP-C2 actual=STOP-C2 invariant=ok => PASS

================ 情景 s4d：被 .git/info/exclude 忽略的本地文件与合并进来的路径重名（预期 STOP-MERGE）
# 情景准备：echo MY-PRIVATE-NOTES > notes.local && echo notes.local >> .git/info/exclude
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout a0ab597 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/issue-1-x     a0ab597 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout
before: mc_head=a0ab597 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=eef627fced5c530b | wt_head=a0ab597 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
6e616e00da08feb8c742c628ee3f177c4cf22f7c
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout merge-base --is-ancestor 6e616e00da08feb8c742c628ee3f177c4cf22f7c 6e616e00da08feb8c742c628ee3f177c4cf22f7c
[exit 0]
# 第 2 步（<target> = 6e616e00da08feb8c742c628ee3f177c4cf22f7c）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 6e616e00da08feb8c742c628ee3f177c4cf22f7c
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 6e616e00da08feb8c742c628ee3f177c4cf22f7c
error: The following untracked working tree files would be overwritten by merge:
	notes.local
Please move or remove them before you merge.
Aborting
Updating a0ab597..6e616e0
[exit 1]
$ cat /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4d/main-checkout/notes.local
MY-PRIVATE-NOTES
[exit 0]
after:  mc_head=a0ab597 mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=eef627fced5c530b | wt_head=a0ab597 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4d: expected=STOP-MERGE actual=STOP-MERGE invariant=ok => PASS

================ 情景 s4e：被仓库 .gitignore 忽略的本地文件与合并进来的路径重名（预期 STOP-MERGE）
# 情景准备：echo MY-PRIVATE-NOTES > notes.local
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout cd4360b [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/issue-1-x     cd4360b [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout
before: mc_head=cd4360b mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=c083cc55ca42c54f | wt_head=cd4360b wt_status=[] wt_tree=1e3a5cf8208ccdc2
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
457c06b8d1e1341b3cbb3236bf6bab9086627177
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout merge-base --is-ancestor 457c06b8d1e1341b3cbb3236bf6bab9086627177 457c06b8d1e1341b3cbb3236bf6bab9086627177
[exit 0]
# 第 2 步（<target> = 457c06b8d1e1341b3cbb3236bf6bab9086627177）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 457c06b8d1e1341b3cbb3236bf6bab9086627177
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 457c06b8d1e1341b3cbb3236bf6bab9086627177
error: The following untracked working tree files would be overwritten by merge:
	notes.local
Please move or remove them before you merge.
Aborting
Updating cd4360b..457c06b
[exit 1]
$ cat /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4e/main-checkout/notes.local
MY-PRIVATE-NOTES
[exit 0]
after:  mc_head=cd4360b mc_branch=main mc_status=[!! notes.local;] mc_stash=[] mc_tree=c083cc55ca42c54f | wt_head=cd4360b wt_status=[] wt_tree=1e3a5cf8208ccdc2
RESULT s4e: expected=STOP-MERGE actual=STOP-MERGE invariant=ok => PASS

================ 情景 s4f：有未跟踪的文件而停下；人处理时平台又合并 PR #2，人删掉文件并把主目录 pull 到更新的主干，再从第 1 步重来（预期 STOP-C2>DONE）
# 情景准备：echo scratch > scratch.txt
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout 7e5440e [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/issue-1-x     7e5440e [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout
before: mc_head=7e5440e mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=7e5440e wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
7974e9846a7c745a1df89e4cf4ec3df84dcc56a8
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout merge-base --is-ancestor 7974e9846a7c745a1df89e4cf4ec3df84dcc56a8 7974e9846a7c745a1df89e4cf4ec3df84dcc56a8
[exit 0]
# 第 2 步（<target> = 7974e9846a7c745a1df89e4cf4ec3df84dcc56a8）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
?? scratch.txt
[exit 0]
after (第一次停下):  mc_head=7e5440e mc_branch=main mc_status=[?? scratch.txt;] mc_stash=[] mc_tree=e139e552c4a10c66 | wt_head=7e5440e wt_status=[] wt_tree=6c7e295bf794d72b
# 人处理（不是候选 A 的步骤）：平台再合并 PR #2；人删掉 scratch.txt，在主目录 git pull --ff-only 到更新的主干
# 人处理完后，按第 2 步末尾的文字从第 1 步重新开始：重新取回、重新固定 <target>，再确认 merge
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout 142f9f2 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/issue-1-x     7e5440e [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout
before: mc_head=142f9f2 mc_branch=main mc_status=[] mc_stash=[] mc_tree=8cf9babc7d636d7d | wt_head=7e5440e wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
142f9f23730ebde00b13118da75dd073b36e3f5a
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout merge-base --is-ancestor 7974e9846a7c745a1df89e4cf4ec3df84dcc56a8 142f9f23730ebde00b13118da75dd073b36e3f5a
[exit 0]
# 第 2 步（<target> = 142f9f23730ebde00b13118da75dd073b36e3f5a）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s4f/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 142f9f23730ebde00b13118da75dd073b36e3f5a
[exit 0]
$ git merge --ff-only --no-overwrite-ignore 142f9f23730ebde00b13118da75dd073b36e3f5a
Already up to date.
[exit 0]
# 成功后读回：HEAD 必须等于 <target>
$ git rev-parse HEAD
142f9f23730ebde00b13118da75dd073b36e3f5a
[exit 0]
# git status -sb 只写进报告，不作判据
$ git status -sb
## main...origin/main
[exit 0]
after:  mc_head=142f9f2 mc_branch=main mc_status=[] mc_stash=[] mc_tree=8cf9babc7d636d7d | wt_head=7e5440e wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s4f: expected=STOP-C2>DONE actual=STOP-C2>DONE invariant=ok => PASS

================ 情景 s5a：本地 main 领先 <target>（预期 STOP-C3）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main && echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/main-checkout d723aa1 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/issue-1-x     1fe966c [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/main-checkout
before: mc_head=d723aa1 mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=1fe966c wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
6bd41f82ceb44a2cbca5fcee6138b8caee1fbd95
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/main-checkout merge-base --is-ancestor 6bd41f82ceb44a2cbca5fcee6138b8caee1fbd95 6bd41f82ceb44a2cbca5fcee6138b8caee1fbd95
[exit 0]
# 第 2 步（<target> = 6bd41f82ceb44a2cbca5fcee6138b8caee1fbd95）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5a/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD 6bd41f82ceb44a2cbca5fcee6138b8caee1fbd95
[exit 1]
$ git rev-list --left-right --count HEAD...6bd41f82ceb44a2cbca5fcee6138b8caee1fbd95
1	0
[exit 0]
after:  mc_head=d723aa1 mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=1fe966c wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5a: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

================ 情景 s5b：本地 main 与 <target> 分叉（预期 STOP-C3）
# 情景准备：echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/main-checkout 17bfbf7 [main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/issue-1-x     c2374e7 [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/main-checkout
before: mc_head=17bfbf7 mc_branch=main mc_status=[] mc_stash=[] mc_tree=0cdd6d4c173d42d3 | wt_head=c2374e7 wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
e574e7643f1307cbf411d0bbeb718ebc17ade576
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/main-checkout merge-base --is-ancestor e574e7643f1307cbf411d0bbeb718ebc17ade576 e574e7643f1307cbf411d0bbeb718ebc17ade576
[exit 0]
# 第 2 步（<target> = e574e7643f1307cbf411d0bbeb718ebc17ade576）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5b/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
$ git merge-base --is-ancestor HEAD e574e7643f1307cbf411d0bbeb718ebc17ade576
[exit 1]
$ git rev-list --left-right --count HEAD...e574e7643f1307cbf411d0bbeb718ebc17ade576
1	2
[exit 0]
after:  mc_head=17bfbf7 mc_branch=main mc_status=[] mc_stash=[] mc_tree=0cdd6d4c173d42d3 | wt_head=c2374e7 wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5b: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

================ 情景 s5c：本地 main 领先 <target>，有名为 main 的标签指向 <target>（预期 STOP-C3）
# 情景准备：git fetch -q origin refs/heads/main:refs/remotes/origin/main && git merge -q --ff-only refs/remotes/origin/main && git tag main && echo local > l.txt && git add l.txt && git commit -qm local-only
# 定位主 checkout（会话当前目录 = change worktree）
$ git worktree list
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/main-checkout 454b0ae [heads/main]
/private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/issue-1-x     fdd906e [change/1-x]
[exit 0]
主 checkout = /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/main-checkout
before: mc_head=454b0ae mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=fdd906e wt_status=[] wt_tree=6c7e295bf794d72b
# 第 1 步：模拟 typed 入口 git.fetch.main，回执 remote_name = origin（refspec 与 broker._git 相同）
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/main-checkout fetch -q origin refs/heads/main:refs/remotes/origin/main
[exit 0]
# 取回成功后固定 <target>
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/main-checkout rev-parse --verify refs/remotes/origin/main^{commit}
85729c97643cb86da80771fd7dfc4391b3c32df5
[exit 0]
$ git -C /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/main-checkout merge-base --is-ancestor 85729c97643cb86da80771fd7dfc4391b3c32df5 85729c97643cb86da80771fd7dfc4391b3c32df5
[exit 0]
# 第 2 步（<target> = 85729c97643cb86da80771fd7dfc4391b3c32df5）
$ cd /private/tmp/claude-501/s/549780900014/scratchpad/ff-drill-468-v4a/s5c/main-checkout
$ git branch --show-current
main
[exit 0]
$ git status --porcelain --untracked-files=all
[exit 0]
# 对照（不是候选 A 的步骤）：短名 main 被同名标签抢先解析
$ git rev-parse main
warning: refname 'main' is ambiguous.
85729c97643cb86da80771fd7dfc4391b3c32df5
[exit 0]
$ git merge-base --is-ancestor main 85729c97643cb86da80771fd7dfc4391b3c32df5
warning: refname 'main' is ambiguous.
[exit 0]
$ git merge-base --is-ancestor HEAD 85729c97643cb86da80771fd7dfc4391b3c32df5
[exit 1]
$ git rev-list --left-right --count HEAD...85729c97643cb86da80771fd7dfc4391b3c32df5
1	0
[exit 0]
after:  mc_head=454b0ae mc_branch=main mc_status=[] mc_stash=[] mc_tree=c2632632a77a60f0 | wt_head=fdd906e wt_status=[] wt_tree=6c7e295bf794d72b
RESULT s5c: expected=STOP-C3 actual=STOP-C3 invariant=ok => PASS

SUMMARY: s0=PASS s1a=PASS s1b=PASS s1c=PASS s1d=PASS s1e=PASS s1f=PASS s2=PASS s2b=PASS s3=PASS s4a=PASS s4b=PASS s4c=PASS s4d=PASS s4e=PASS s4f=PASS s5a=PASS s5b=PASS s5c=PASS
ALL PASS
```

## 整合主干（2026-12-24）

PR #469 建于 2026-12-17，head 为 `59e5ccecf44d73385b1eac72551316ea8a228c39`，required CI `CI / verify (pull_request)` 为 success。
之后主干依次合入 #470（PR 471）、#472（PR 473，发布 1.29.0）、#474（PR 476，发布 1.30.0）与 #477（PR 481），
前进到 `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`，PR #469 变为不可合并。负责人 2026-12-24 18:14（UTC+8）在项目聊天回复「都按建议」，
其中一项是把 PR #469 交回本会话整合。已推送的分支不能 rebase，也不强推。按 `06` §1.0 与 #451 先例分四步：
先把冲突文件退回合并基，再纯合入主干，然后在主干之上恢复本票改动，最后按主干最新的 1.30.0 顺延发布。合并树没有手改。

| 检查或动作 | 结果 | 证据 |
|---|---|---|
| broker `gitea.pull.read --number 469`；`gitea.commit.status.read --sha 59e5ccecf44d73385b1eac72551316ea8a228c39` | 读回 | `state` open，`mergeable` false，base `2bd448c7`；`59e5ccec` 上 `CI / verify (pull_request)` 为 success（2026-12-17 18:49 UTC+8） |
| broker `git.fetch.main`；`git.fetch.change --branch change/468-ff-local-main` | PASS | `origin/main` 为 `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`；`remote_head` 为 `59e5ccecf44d73385b1eac72551316ea8a228c39`，与 PR head 相同 |
| 重建 worktree：`git worktree prune -v`，再 `git worktree add worktrees/issue-468-ff-local-main change/468-ff-local-main`（在平台检出内） | PASS | 原 worktree `/private/tmp/issue-468-ff-local-main` 的目录已不在，prune 报 `gitdir file points to non-existent location` 后移除登记；新 worktree 的 HEAD 为 `59e5ccec`，工作树干净 |
| `AISOFT_SESSION_ID=e1e85071-2e27-498b-8916-2189dfe3ac27 codex/tools/aisoft claim-worktree --branch change/468-ff-local-main --worktree <新 worktree>` | PASS | `result` 为 `created`，`session` 为本会话。旧的归属标记随旧 worktree 一起丢失，所以是新认领，不是 `--takeover` |
| `git merge-base 59e5ccec 2bd448c7`；`git merge-tree --write-tree --name-only 59e5ccec 2bd448c7` | 读回 | 合并基为 change_base `e91d62e8487779bda7227268684541a821440f2d`；三个文件冲突：`docs/governance/review-evidence-index.md`、`skills/issue-session-flow/SKILL.md`、`usage/bundle.json`。主干已发布 1.29.0 与 1.30.0，本票未发布的 1.28.0 排在它们之前，须撤回后顺延 |
| 撤回提交 `abcf45d46bdff873af62663dd9a607027fb64d3b`：`git checkout e91d62e8 -- usage/bundle.json docs/governance/review-evidence-index.md skills/issue-session-flow/SKILL.md` | PASS | 三个文件退回合并基（`3 files changed, 10 insertions(+), 679 deletions(-)`），撤回未发布的 1.28.0、本票索引行与收尾步骤改动 |
| 合并提交 `9c6a8770973101731a1ecaa5a21fcb19149d1946`：先算 `git merge-tree --write-tree HEAD 2bd448c7`，再 `git merge --no-ff 2bd448c7` | PASS | 父提交 `abcf45d4`、`2bd448c7`；无冲突，自动合并 `03` 与 `test_session_contract.py`；合并树 `cb302ff819b98723e4cf5d5c0870302799612b07` 与 merge-tree 结果相同 |
| 恢复提交 `3db85afdfaba7d03f2f33b05716e92da917e7a5b` | PASS | 在主干 #472 版的收尾段上重放本票改动。第 1、2 步与代码-4 审过的文字逐字相同；主干第 2–8 步顺延为 3–9 步，「第 7 步不能省」「第 6 步重装读回」随之更新；「送达与归档」的报告清单加「主 checkout 快进读回」；Red Flags 两条与 Common Mistakes 一行照旧。索引行按原文加回到 #477 一行之后。spec 补一条整合说明并把版本改为 1.31.0；summary 只改正文版本一行，front matter 不动 |
| 对比 `git diff -U0 e91d62e8 59e5ccec` 与 `git diff -U0 2bd448c7 HEAD` 中 `skills/issue-session-flow/SKILL.md` 的增删行 | PASS | 只差三处，都是主干 #472 改过的行：原第 4 步已是「读回 PR 的实际合并 SHA…」，原第 8、9 步换成 #472 的写法，报告清单从第 9 步移到「送达与归档」。本票新增的第 1、2 步、Red Flags 与 Common Mistakes 行没有变化 |
| 恢复 SKILL.md 后跑 `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py` | PASS（预期红） | `FAILED (failures=1)`：`test_completion_fast_forwards_main_checkout_before_terminal_tools` 找不到「报告 exact merge、主 checkout 快进读回」，因为 #472 把报告清单移到了「送达与归档」 |
| 钉子改为 `("列明 CI、主 checkout 快进读回、终态", "列明 CI、终态")` 后重跑同一命令 | PASS | `Ran 36 tests`，`OK`（含主干新增用例） |
| 发布提交 `959f071d9c58251896fda409a38bee37fa1cc444`：确认 `usage/bundle.json` 与 `origin/main` 相同，再 `bash codex/tools/usage-bundle.sh --release 1.31.0 --today 2026-12-24 --compatibility minor --notes <与 1.28.0 相同的一句>` | PASS | `RELEASED 1.31.0 sha256:64b3e09ca2f3ec674726407e3245f968e582427f7de5218cb75d0ea9b0a3f971` |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS | `VERIFIED 1.31.0 sha256:64b3e09ca2f3ec674726407e3245f968e582427f7de5218cb75d0ea9b0a3f971`；主干原有的 39 个发布原样保留在前，成员 98 个，相对 1.30.0 只有 `getting-started.md`、`onboarding-runbook.md` 与 `issue-session-flow/SKILL.md` 三个成员变了 |
| `codex/tools/aisoft check-change-documents` | PASS | `result: changes=219 pass=2 gap=0` |
| `codex/tools/aisoft classify --verify 468` | PASS | `result: projected`，`change_type: platform`，`complexity: complex` |
| `codex/tools/aisoft resolve-route 468 --provider claude` | PASS | R3、D4，`differences` 为空，`policy_sha256` 仍为 `e589e3f45d68…` |
| `git diff --check 2bd448c7`；`git diff --name-only 2bd448c7..HEAD` | PASS | 无空白错误；相对主干改 11 个文件，与整合前相同，都在 spec `git_scope` 内 |
| 推送闸门离线重放：源码 `aisoft_main_integration.GitRepository` 的 `scope` 与 `verify_history`，original 与 remote 都取 `59e5ccec`，main 取 `2bd448c7` | PASS | 主干与远端 head 都是 HEAD 的祖先；`scope` 11 条路径 |
| 全量单测 `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime`（head `959f071d`，会话原环境） | FAIL（环境） | `Ran 1025 tests`，`FAILED (failures=3, errors=26)`，全部在 #477 新增的 `test_capability_sources`。`GitSource` 拒绝 `GIT_PAGER` 以外的任何 `GIT_*` 环境变量（`ambient Git overrides are unsupported`），而 Claude Code 会话自带 `GIT_EDITOR`。同时在跑的 smoke 也会在这里红，已停掉 |
| 同一命令前加 `env -u GIT_EDITOR`（head `959f071d`） | PASS | `Ran 1025 tests in 287.228s`，`OK`，退出 0 |
| `env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh`（head `959f071d`，期间未改 worktree） | PASS | 退出 0，`Codex platform static smoke checks passed.`；内含 `Ran 1025 tests`，`OK` |
| `codex/tools/aisoft check-change-documents --issue 468 --evidence`（#474 新增的单票证据快照；在整合后的发布提交 `959f071d` 与写入本节后的工作区各跑一次） | 读回（诊断） | 两次结果相同，只有行号随本节插入而移动：`7项 任务7 方法7 结论7`，`BLOCK P57 T01 in-progress P63 V…提前完成`，`REVIEW V…版本`，退出 1。BLOCK 的触发条件是 plan「Ticket graph」里 T01 的 Status 为 `in-progress`，而执行回执里已有结构化的 `checks` 字段；回执只有 `start` 与 `checks`，没有完成回执。两者都是 2026-12-17 的既有状态（`798fe449` 起），plan T01「交付/范围」本身要求 Ticket graph 保持 `in-progress`。这个快照是可选诊断，不是 CI 闸门，`check-change-documents` 全仓检查 gap 为 0。没有改 plan，复审方接受这一处理（见「交叉审查」整合复审） |
| 情景演练（AC-5，整合主干后） | NOT RUN（沿用 v4） | 第 1、2 步与 v4 演练、代码-4 审过的文字逐字相同，整合只动了编号、报告清单的位置和版本号。v4 脚本 `drill-468-v4.sh` 已不在磁盘上，没有重跑 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | G3 后：候选 A（收尾第 1、2 步）围栏逐字出现一次，第 2 步位于第 1 步之后、终态 dry-run 之前；原第 2–8 步顺延为 3–9 步，只改编号（第 9 步按候选改写） |
| AC-2 | PASS | G0：「第 7 步不能省」「第 6 步重装读回」、第 9 步报告、Red Flags 两条与 Common Mistakes 一行已同步；G1 后终态 dry-run、`--apply` 的既有钉子不变且通过，第 1 步那句钉子按修订后的 AC-2 改为 `<remote>/main`；G2 后第 1 步那句钉子改为 `<target>`，其余既有钉子仍不变且通过 |
| AC-3 | PASS | G0：候选 B、C、D 围栏逐字各出现一次，`03` 来历表末尾加 #468 一行；小节标题未改 |
| AC-4 | PASS | G0、G1、G2、G3 各一次：改文字前钉子失败、改后通过，内置短语变异与顺序反证 |
| AC-5 | PASS | 整合主干后（2026-12-24）：第 1、2 步与 v4 演练的文字逐字相同，沿用 v4 结论，没有重跑（脚本已不在磁盘上），见「整合主干（2026-12-24）」。整合前的结果：G3 后：按 G3 修订的「情景与预期」演练十九个情景（v3 的十五个加 s1f、s2b、s4f、s5c），实际结论与不变量全部符合预期；停下后从第 1 步重来的情景先停后完成；脚本对意外结果退出非零并经六次反证，见「T01 情景演练 v4」。G3 前的结果： G2 后：按再修订的「情景与预期」演练十五个情景，实际结论与不变量全部符合预期；取回失败即停；脚本对意外结果退出非零并经四次反证，见「T01 情景演练 v3」。G2 前的结果：G1 后：按修订的「情景与预期」演练十一个情景，实际结论与不变量全部符合预期，脚本对意外结果退出非零并经两次反证，见「T01 情景演练 v2」。G1 前的结果：T01 情景演练：五个情景（七个子情景）与 spec 表一致，命令、输出与退出码见「T01 情景演练」 |
| AC-6 | PASS | 整合主干后（2026-12-24）：撤回未发布的 1.28.0，按主干 1.30.0 顺延发布 1.31.0（`959f071d`），`--verify --baseline-ref origin/main` 通过；`env -u GIT_EDITOR` 下全量单测与完整 smoke 在 `959f071d` 上退出 0；`check-change-documents` 无 gap；`classify --verify 468` 读回 `projected`。整合前的结果：G3 后：同号重发 1.28.0（`2b7a1803`），`--verify --baseline-ref origin/main` 通过；全量单测与完整 smoke 在 `2b7a1803` 上退出 0；`check-change-documents` 无 gap；`classify --verify 468` 读回 `projected`。G3 前的结果： G2 后：同号重发 1.28.0（`7e7ae89d`），`--verify --baseline-ref origin/main` 通过；全量单测与完整 smoke 在 `7e7ae89d` 上退出 0；`check-change-documents` 无 gap；`classify --verify 468` 读回 `projected`。G2 前的结果：G1 后：同号重发 1.28.0（`c8c277df`），`--verify --baseline-ref origin/main` 通过；全量单测与完整 smoke 在 `c8c277df` 上退出 0；`check-change-documents` 无 gap；`classify --verify 468` 读回 `projected`。G1 前的结果：只追加 1.28.0，`usage-bundle.sh --verify --baseline-ref origin/main` 通过；全量单测与完整 smoke 在发布提交 `6b87971b` 上退出 0；`check-change-documents` 无 gap；`classify --verify 468` 读回 `projected` |
| AC-7 | PASS | G0 已独立提交并 STOP；全新会话按三步交接接手；代码-1 FAIL，负责人裁决「A」，G1 独立提交并 STOP 后交还（见「会话记录」与「执行结果」）；代码-2 FAIL，负责人裁决「A」，G2 独立提交并 STOP 后交还；代码-3（最后一轮）FAIL，负责人裁决「按你的推荐 A1。」，G3 独立提交并 STOP 后交还；代码-4（负责人破例授权的聚焦审查）审 `551be906c5bea5a23350f8b0d6917381fa9de191`，PASS，1 条误停类 P3 按 A1 收敛规则记为遗留风险；审查证据索引已加本票一行；确认点 2 之前未 push、未建 PR |

## 交叉审查

平台仓 complex，按 `03` §7「交叉审核」由未参与实现的 Codex 只读审查。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Claude | Codex gpt-6.2-astra / xhigh（`t1cz`，只读） | `798fe449bb41566faad4d9d4053400f0ca4dd831` | FAIL | 1 P1、2 P2、1 P3，见下；前三条阻断，修复要改已批准的候选 A 实质内容，按 plan 停止条件交负责人裁决，未修 |
| 代码-2 | Claude | Codex gpt-6.2-astra / xhigh（`t1cz`，只读，同一会话第 2 轮） | `092f67ed2be634a20867e3ee83ff3e5c3073d9ba` | FAIL | 代码-1 第 1–3 条 fixed，第 4 条（P3）residual；新增 2 条 P2，修复要改已批准的候选 A 实质内容，按停止条件交负责人裁决，未修 |
| 代码-3 | Claude | Codex gpt-6.2-astra / xhigh（`t1cz`，只读，同一会话第 3 轮，最后一轮） | `a40b39f95de5ae8af406338f7f1016ae38a129d6` | FAIL | 代码-2 两条 P2 与代码-1 第 4 条遗留均 fixed；新增 2 条 P2（误停类），第 3 轮仍 FAIL，按路由表「审查节奏」与 plan 停止条件原样交负责人裁决，未修 |
| 代码-4 | Claude | Codex gpt-6.2-astra / xhigh（`t1cz`，只读，同一会话第 4 轮；负责人破例授权的聚焦审查） | `551be906c5bea5a23350f8b0d6917381fa9de191` | PASS | 代码-3 两条 P2 均 fixed；新增 1 条 P3（spec 决定 6 仍写「从本步继续」，后果只是在快进前误停），按负责人 A1 收敛规则记为遗留风险，spec 不改，不再开新一轮 |
| 整合复审 | Claude | Codex gpt-6.3-astra / xhigh（`t1ng`，只读，新会话） | `34de8090fcb75e29c5849265957244805babcc34` | PASS | 整合四笔提交与记录提交均核实无误；2 条 P3 都是记录措辞问题，已在本段所在提交修正；单票证据快照的 BLOCK P57 不改 plan 的处理被接受 |

代码-1 审查范围：`e91d62e8487779bda7227268684541a821440f2d`..`798fe449bb41566faad4d9d4053400f0ca4dd831`（6 笔线性提交、10 个文件）。任务书只给四份映射文档路径、BASE 与候选 HEAD。
审查方已运行：`git rev-parse HEAD`、`git status --porcelain`（开始与结束各一次，结束时加 `--untracked-files=all`）；
`git log --reverse --stat`、`git diff`、`git diff --check`（BASE..HEAD，无空白错误，文件均在授权范围内）；`git show` 加
`python3 -B` 逐字比对七段候选围栏（各出现一次）；`test_session_contract.py` 定向 31 项通过，并在内存中用 BASE 版文档使两个新用例
按预期失败；`usage-bundle.sh --verify --baseline-ref origin/main` 通过（只追加 1.28.0，97 个成员一致）；`check-change-documents`
（`changes=215 pass=2 gap=0`）；`resolve-route 468 --provider claude`（R3、D4，`differences` 为空）；`status.showUntrackedFiles=no`
下的 porcelain 对照；查阅 `git merge -h` 与 `git-merge(1)`。未运行：全量单测、smoke、情景演练与 `aisoft classify --verify 468`
（只读沙箱不能写临时文件）；这几项由实现方运行，结果见「执行结果」。

代码-1 发现（审查方原文要点）：

1. P1 · `skills/issue-session-flow/SKILL.md` 第 287 行：本地文件被 `.gitignore` 或 `.git/info/exclude` 忽略、而合并后的 `main` 开始跟踪同一路径时，
   `git status --porcelain` 为空，`git merge` 默认静默覆盖被忽略的文件，`--ff-only` 仍成功，后续读回也通过，与 spec「风险与回滚约束」
   保护主目录已有工作的要求冲突。建议快进加 `--no-overwrite-ignore`，冲突即停，并补同路径文件内容保持原样的演练。
2. P2 · 同文件第 286 行：设置 `status.showUntrackedFiles=no` 后 `git status --porcelain` 不列未跟踪文件，与 spec「有未跟踪文件即停」
   不一致。建议检查与报告命令显式带上未跟踪文件，并在该配置下重跑 s4b。
3. P2 · 同文件第 281 行与 broker manifest：第 1 步按 `origin/main` 证明合并，第 2 步才取回执的 `remote_name`；manifest 已有项目声明
   `gitea`。平台 remote 已合并而 `origin/main`（镜像）未同步时，第 1 步就停住、主目录无法快进；演练都用 `origin`，未覆盖。建议从
   第 1 步起用回执对应的 `refs/remotes/<remote>/main`，记录其 SHA，快进后直接比对 `HEAD`，并补镜像落后的演练。
4. P3 · 本文件「T01 情景演练」驱动脚本：`cap git merge --ff-only` 失败后脚本继续，状态指纹不符只打印 `INVARIANT VIOLATION`，
   脚本退出码不能单独证明演练成功；本次日志未见该错误，分支结果与预期一致。建议非预期结果返回非零并汇总各情景退出码。

审查方结论：前三项阻断最终 PR 确认；候选 A–D 已逐字落地，修复涉及已批准的候选文字，按 plan「全局约束与接口」的停止条件先由负责人裁决，
再对修订后的 HEAD 复审。

实现方核实（2026-12-17，scratchpad 新目录、独立 git 配置，不涉及任何真实仓库）：

- P1 成立：主 checkout 有被 `*.local` 忽略的 `notes.local`（内容 `MY-PRIVATE-NOTES`），远端随后 `git add -f` 跟踪同名文件。三条前置条件
  均通过（porcelain 为空、`merge-base --is-ancestor` 退出 0）；`git merge --ff-only origin/main` 退出 0，文件被改写为 `from-remote`。
  同一状态下 `git merge --ff-only --no-overwrite-ignore origin/main` 报 `untracked working tree files would be overwritten by merge`
  并以 1 退出，HEAD 不动，文件原样保留。
- P2 成立：仓库内有未跟踪的 `scratch.txt`；默认配置下 porcelain 为 `?? scratch.txt`；`git config status.showUntrackedFiles no` 之后为空；
  `git status --porcelain --untracked-files=all` 仍为 `?? scratch.txt`。
- P3 前提成立：`codex/config/host-access-broker.json` 的 7 个项目中 2 个 `git_remote_name` 为 `gitea`、5 个缺省；收尾第 1 步现行文字写
  `origin/main`。第 1 步属 spec「不纳入」的既有文字，修这一条要么改候选 A 的实质、要么扩到第 1 步，都需负责人决定。
- P4 成立，只影响证据强度；候选 A 修订后演练必须按新命令重跑，届时一并让脚本对非预期结果返回非零。

代码-1 之后的状态：`NEEDS_HUMAN_DECISION`。未做任何修复提交；审查会话 `t1cz` 保留，修订后用同一会话复审。

代码-1 负责人裁决：2026-12-17 11:45（UTC+8）负责人在项目聊天回复「A」（原话只有这一个字母），对应协调会话转述的三选一中的「A（推荐）：三条一起修，然后重新验证、再审一轮」，即上文选项 A：代码-1 的三条阻断发现由本票新增的独立受控治理步骤 G1 修订候选 A——快进加 `--no-overwrite-ignore`；检查与报告用 `git status --porcelain --untracked-files=all`；第 1 步改为按 `git.fetch.main` 回执的远端确认合并。G1 由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用；G1 之后同号重发 1.28.0、按修订后的 spec「情景与预期」补演练、重跑全量单测、smoke、文档检查与判级读回，再交 Codex 第 2 轮（同一终端 `t1cz`）。上表代码-1 行的结论与处置保持原样，不改写。

代码-2 审查范围：`e91d62e8487779bda7227268684541a821440f2d`..`092f67ed2be634a20867e3ee83ff3e5c3073d9ba`（11 笔线性提交、10 个文件），重点为 `798fe449bb41566faad4d9d4053400f0ca4dd831`..`092f67ed2be634a20867e3ee83ff3e5c3073d9ba` 的 diff（5 笔提交、7 个文件）与代码-1 四条的处置，
另对全量 diff 回归抽查。任务书只给四份映射文档路径、BASE 与候选 HEAD。审查方已运行：`git rev-parse HEAD`、`git status --porcelain`
（开始与结束各一次）；`git log --reverse --stat`、`git diff`、`git diff --check`（无空白错误，均在授权范围内）；`git show` 加
`python3 -B` 核对七段候选围栏（各出现一次）、plan 摘要与发布包（只追加 1.28.0，37 条旧发布不变，97 个成员中只有三份技能或引用文档
的摘要变化）；`test_session_contract.py` 定向 31 项通过，内存中换回代码-1 文档时恰好两个 G1 相关用例失败；`usage-bundle.sh --verify
--baseline-ref origin/main`（`sha256:45c41c7e…`）、`check-change-documents`（gap 0）、`resolve-route 468 --provider claude`（R3、D4，
无差异）；只读核对保留的演练仓、11 条结果与文件内容；用单次 `git -c` 改变比较上游，观察同一 HEAD 的 `status -sb` 由 `ahead 11`
变为 `ahead 740, behind 6`；对 s2 做模拟 fetch 失败的只读故障注入；按 `gitrevisions(7)` 静态核对同名引用解析顺序。未运行：全量单测、
smoke、重新建仓的演练与 `aisoft classify --verify 468`（只读沙箱不能写临时文件），这几项由实现方运行，结果见「执行结果」。

代码-2 对代码-1 的处置（审查方原文要点）：第 1 条 fixed（`--no-overwrite-ignore`，s4d、s4e 两次 merge 退出 1，`notes.local` 保留
原内容）；第 2 条 fixed（检查与报告都用 `--untracked-files=all`，s4c 停在第二条）；第 3 条 fixed（第 1 步取回执的 `remote_name`，
s1b 的 HEAD 等于 `gitea/main`）；第 4 条 residual P3：演练脚本里 fetch 的退出码被下一条祖先检查覆盖，s2 注入 fetch 返回 128 时
仍输出 `actual=DONE … => PASS` 并退出 0；建议 fetch 失败立即结束该情景，并保留该反证。

代码-2 新发现（审查方原文要点）：

1. P2 · `skills/issue-session-flow/SKILL.md` 第 288 行：broker 更新的是 `refs/remotes/<remote>/main`，技能交给 `merge-base` 与 `merge`
   的却是短名 `<remote>/main`；按 git 的引用解析顺序，同名标签、本地分支优先于远端跟踪分支。本地分支 `gitea/main` 比真正的
   `refs/remotes/gitea/main` 多一个本地提交时，当前命令会把 `main` 快进到该本地提交，而本票 merge 仍是 `HEAD` 的祖先、状态只显示
   ahead，两项读回都放行。建议 fetch 成功后从完整引用解析一次目标 SHA，第 1 步验合并、第 2 步验祖先与快进都用这个 SHA。
2. P2 · 同文件第 290 行：`git status -sb` 比较 `main` 配置的上游。s1b 快进的是 `gitea/main`，读回却是 `main...origin/main [ahead 2]`；
   另一个会话随后刷新镜像引用、使其含有更新的提交时，已到达本次目标的 `HEAD` 也可能显示 `behind`，收尾在终态 dry-run 前误停。
   建议以 `HEAD` 等于本次 fetch 后固定的目标 SHA 作为成功条件，`status -sb` 只用于报告。

审查方结论：两项 P2 影响快进目标或收尾判定，候选暂不能进入最终 PR 确认。

实现方核实（2026-12-17，scratchpad 新目录、独立 git 配置，不涉及任何真实仓库）：

- 新发现 1 成立：主 checkout 里误建一个本地分支 `origin/main` 并多一个本地提交。短名 `origin/main` 解析为该本地分支（git 只警告
  `refname 'origin/main' is ambiguous`），而 `refs/remotes/origin/main` 是另一个提交；按现行文字第三条退出 0，
  `git merge --ff-only --no-overwrite-ignore origin/main` 把 `main` 快进到本地提交（工作树出现该提交的 `junk.txt`），merge 祖先读回
  退出 0，`status -sb` 为 `## main...remotes/origin/main [ahead 1]`，两项读回都放行。改用
  `git rev-parse --verify 'refs/remotes/origin/main^{commit}'` 固定的目标 SHA 时，祖先检查与快进都落在真实远端提交上，`HEAD`
  等于目标，没有 `junk.txt`。（演示固定 SHA 时为把该临时仓库退回落后状态用过一次 `git reset --hard`，只作用于该临时仓库。）
- 新发现 2 成立：主 checkout 从镜像克隆（上游 `origin/main`），按回执 `gitea` 快进到固定目标后 `HEAD` 等于目标、merge 是祖先，
  `status -sb` 为 `## main...origin/main [ahead 1]`；随后平台再合并一个 PR 并同步到镜像，`origin` 跟踪分支被刷新，同一 `HEAD` 的
  `status -sb` 变为 `## main...origin/main [behind 1]`，按现行文字会误停；`HEAD` 等于目标与 merge 祖先检查仍成立。
- 第 4 条 residual 成立，只影响演练证据强度；候选 A 再修订后演练要重跑，届时让 fetch 失败立即结束该情景并补这条反证。

代码-2 之后的状态：`NEEDS_HUMAN_DECISION`。未做任何修复提交；审查会话 `t1cz` 保留。代码-3 是逐票审查的最后一轮，第 3 轮仍 FAIL
时剩余发现交负责人裁决。

代码-2 负责人裁决：2026-12-17 12:47（UTC+8）负责人在项目聊天回复「A」（原话只有这一个字母），对应协调会话转述的三选一中的「A（推荐）：两条一起修，做第 3 轮审查。这是最后一轮，再不通过就由你裁决」，即上文选项 A：代码-2 的两条新 P2 由本票新增的治理步骤 G2 修订候选 A——取回后用 `git rev-parse --verify 'refs/remotes/<remote>/main^{commit}'` 固定目标 SHA，第 1 步验证 merge、第 2 步祖先检查与快进都用它，成功条件改为 `HEAD` 等于它，`git status -sb` 只用于报告。G2 由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用；之后交还本会话续做 T01，再交 Codex 第 3 轮（同一终端 `t1cz`），第 3 轮仍 FAIL 时剩余发现交负责人裁决。上表代码-2 行的结论与处置保持原样，不改写。

代码-3 审查范围：`e91d62e8487779bda7227268684541a821440f2d`..`a40b39f95de5ae8af406338f7f1016ae38a129d6`（16 笔线性提交、10 个文件），重点为 `092f67ed2be634a20867e3ee83ff3e5c3073d9ba`..`a40b39f95de5ae8af406338f7f1016ae38a129d6` 的 diff（5 笔提交、7 个文件）与代码-2 各条的处置，
另对全量 diff 回归抽查。任务书只给四份映射文档路径、BASE 与候选 HEAD。审查方原样输出如下（终端 `hc read t1cz` 读取，只去掉行尾空白与
界面提示行）：

```text
• 结论：FAIL
  审查的 HEAD：a40b39f95de5ae8af406338f7f1016ae38a129d6
  审查的 BASE：e91d62e8487779bda7227268684541a821440f2d
  审查方：Codex gpt-6.2-astra / xhigh，同一会话第 3 轮。代码-2 的三项均已修复。本轮发现两处会让有效收尾误停的问题。按
  plan 第 29 行，当前候选停在负责人裁决，不能直接进入最终 PR 确认。

  代码-2 发现的处置：

  1. fixed · P2，同名引用抢占快进目标。 技能从完整的 refs/remotes/<remote>/main^{commit} 固定目标 SHA，随后用该 SHA 验合
     并和执行快进。我只读核对了 s1c、s1d：短名分别指向同名本地分支和标签，两者都与固定目标不同；两个主 checkout 的 HEAD
     均等于正确目标。技能第 283 行

  2. fixed · P2，上游差异导致成功误判。 成功条件已改为 HEAD == <target>。s1e 的保留仓中，HEAD 与 gitea/main 同为
     8b436326b8，git status -sb 显示相对 origin/main 为 [behind 1]，演练正确判定完成。技能第 293 行

  3. fixed · P3，代码-1 第 4 条遗留的 fetch 失败漏报。 v3 在 fetch 后立即检查退出码。本轮对已缓存目标的 s0 做只读故障注
     入，fetch 返回 128 后得到 STOP-FETCH，没有进入目标解析。演练脚本第 1202 行

  新发现：

  1. P2 · 祖先检查仍可能把标签 main 当成本地分支。 git merge-base --is-ancestor main <target> 的左操作数仍是短名。若存在
     refs/tags/main 且它指向不属于目标历史的提交，即使当前分支确实是 refs/heads/main、工作树干净、HEAD 已等于目标，这一
     条也会返回 1，违反 spec 第 187 行“已在目标时成功”的预期。Git 的解析顺序是同名标签先于本地分支。本轮在 s1d 用已有同
     名引用验证了左操作数的差异：短名作左端返回 1，HEAD 作左端返回 0。建议在已确认当前分支为 main 后，祖先检查和分叉报告
     均使用 HEAD 或 refs/heads/main，并补 refs/tags/main 的回归情景。技能第 291 行 · spec 第 187 行

  2. P2 · 暂停期间主干前进后，“从本步继续”会反复使用过期目标。 第 1 步固定 <target>，第 2 步遇到脏目录就停。如果人在处理
     期间已将主 checkout 快进到包含本票 merge 的更新主干，按第 295 行从第 2 步继续，会一直判定本地领先。用 s1e 保留的两
     个真实提交核对：干净的 main 在 b4b0a44fce，与更新后的权威主干一致；对旧目标 8b436326b8 做祖先检查返回 1，对新目标返
     回 0，本票 merge 也是新目标的祖先。建议把恢复点改为第 1 步：重新取回并固定目标，针对原本票 merge SHA 重新验祖先，再
     执行全部前置检查。这样仍能拦住本地独有提交。技能第 295 行 · spec 第 82 行

  已运行：

  1. git rev-parse HEAD、git branch --show-current、git status --porcelain。起始分支、HEAD 均匹配，工作树干净；结束时加
     --untracked-files=all 复核仍为空。

  2. git log --reverse、git diff、git diff --check BASE..HEAD。全范围 16 个线性提交、10 个文件，代码-2 后新增 5 个提交、
     涉及 7 个文件。范围符合 git_scope，无空白错误。

  3. git show 配合 python3 -B 核对合同、回执、发布包和演练记录。七段候选文字在目标文件各出现一次；T01 起始 plan 摘要匹
     配；37 条旧发布保持一致，新增 1.28.0 的 97 个成员中仅三份技能或引用文档的摘要变化。v3 记录的 15 个情景均与各自预期
     一致。

  4. PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p
     test_session_contract.py -v。候选上 31 项全部通过；内存中换回代码-2 文档后，两个 G2 相关用例按预期失败，运行错误为
     0。

  5. bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main 通过，摘要为
     sha256:8028e0d631158dbeb2ede629a740e13b7dcaf1f958050b52863bcf4f4307dbfd。codex/tools/aisoft check-change-documents
     返回 gap=0；codex/tools/aisoft resolve-route 468 --provider claude 返回 R3、D4，differences 为空。

  6. 对 v3 驱动运行 bash -n 和 s0 只读故障注入。用 git -C、rev-parse、merge-base --is-ancestor、rev-list --left-right
     --count、status -sb 核对保留仓及上述提交关系。标签 main 的具体情景依据 Git 引用解析规则静态核对，未创建标签。

  未运行： 全量 unittest、完整 smoke、重新建仓的 15 个演练均需写临时文件；aisoft classify --verify 468 还需临时文件和
  broker 读回。实现方在 7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d 记录了 879 项测试通过、smoke 退出 0、判级 projected。该
  提交到本轮 HEAD 仅改三份本票记录。验证记录第 144 行
```

实现方核实（2026-12-17，scratchpad 新目录、独立 git 配置，不涉及任何真实仓库；只核实，不修）：

- 新发现 1 成立：主 checkout 有标签 `main` 指向目标历史之外的本地提交，当前分支是 `main`、工作树干净。落后时
  `git merge-base --is-ancestor main <target>` 退出 1（git 警告 `refname 'main' is ambiguous`），而以 `HEAD` 或 `refs/heads/main` 作左端
  退出 0；手工快进到 `<target>` 后同一检查仍退出 1，`git rev-list --left-right --count main...<target>` 报 `1 1`，即「已在目标」也会停在
  第三条。反向情况（标签 `main` 是 `<target>` 的祖先、本地分支领先）第三条被误放行，`git merge --ff-only` 报 `Already up to date.`，
  随后读回 `HEAD` 不等于 `<target>` 而停下，没有落到错误提交。两种情况都是误停，不会快进到错误的提交。
- 新发现 2 成立：第 2 步因未跟踪文件停下（`<target>` 已固定为 PR #1 的 merge）；暂停期间平台又合并 PR #2，人删掉文件并把主 checkout
  `git pull --ff-only` 到更新的主干。按现行文字「从本步继续」时，旧 `<target>` 下 `git merge-base --is-ancestor main <target>` 退出 1、
  分叉计数 `1 0`，报告为本地 `main` 领先而停下，重试只会重复；从第 1 步重来时重新取回并固定新 `<target>`，原 merge 是它的祖先、
  第三条退出 0、`--ff-only` 退出 0、`HEAD` 等于新 `<target>`。误停的报告措辞（本地领先）可能诱导人去 reset，现行文字已明令不 reset。
  （第一次复现时脚本把 `$?` 放在同一字符串的命令替换之后，读到的是替换的退出码，那次结果作废，以上为捕获退出码后重跑的结果。）

代码-3 之后的状态：`NEEDS_HUMAN_DECISION`。这是逐票审查的最后一轮，按路由表「审查节奏」与 plan 停止条件，剩余两条发现原样交负责人裁决；
未做任何修复提交，审查证据索引未写，记录核对未做；审查会话 `t1cz` 保留。

代码-3 负责人裁决：2026-12-17 14:05（UTC+8）负责人在项目聊天回复「按你的推荐 A1。」（同一条消息后面另有一个关于为什么要快进本地目录的提问，由协调会话回答，不属于裁决），对应协调会话转述的三选一中的「A1（推荐）：两条一起修，再让 Codex 只审这次改动（第 4 轮，需要你破例同意）。之后如果只剩误停类的问题，就记为遗留风险，不再审」；未选的两项是「A2：两条一起修，不再审查，你直接接受」「B：不修，记为遗留风险，直接进确认点 2」。含义：代码-3 的两条新 P2 由本票新增的治理步骤 G3 修订候选 A——第 2 步祖先检查的左边用 `HEAD`；停下后从第 1 步重新取回、重新固定 `<target>`。G3 由 `e1e85071-2e27-498b-8916-2189dfe3ac27` 应用；之后交还本会话，沿用原开始回执续做 T01，再交 Codex 做代码-4。代码-4 不是路由表「审查节奏」里的常规轮次（逐票审查三轮已在代码-3 用完），而是负责人破例授权的聚焦审查，范围只限 G3 的改动。收敛规则：代码-4 若只剩误停类发现（只会让收尾停下、不会快进到错误提交），记为遗留风险，不再开新一轮；误停类以外的发现不在本次裁决之内，出现时按停止条件停下交负责人裁决。上表代码-3 行的结论与处置保持原样，不改写。

代码-4 审查范围：`e91d62e8487779bda7227268684541a821440f2d`..`551be906c5bea5a23350f8b0d6917381fa9de191`（21 笔线性提交、10 个文件），重点为代码-3 两条发现的处置与 `11b8398a3149b9a69de48ed2fd9d836353121e16`..`551be906c5bea5a23350f8b0d6917381fa9de191` 的 diff
（4 笔提交、7 个文件）。任务书只给四份映射文档路径、BASE、候选 HEAD 与审查重点，另要求每条新发现写明后果：只会让收尾停下，还是可能
快进到错误的提交、改写本地文件或绕过 `HEAD` 等于 `<target>` 的读回；任务书没有写收敛规则。审查方原样输出如下（终端 `hc read t1cz`
读取，只去掉行尾空白与界面提示行）：

```text
• 结论：PASS
  审查的 HEAD：551be906c5bea5a23350f8b0d6917381fa9de191
  审查的 BASE：e91d62e8487779bda7227268684541a821440f2d
  审查方：Codex gpt-6.2-astra / xhigh，同一会话第 4 轮。

  代码-3 两项均已修复。本轮有一项非阻断的文档遗留。按负责人 A1 裁决，写入本轮结论和审查证据索引后，由同一会话核对记录提交，即可进入最终 PR 确认。

  代码-3 发现的处置：

  1. fixed · 同名标签 main 干扰祖先检查。 技能先确认当前分支为 main，再用 HEAD 检查祖先关系。只读复核 s1f、s2b，短名 main 作左端均返回 1，HEAD 作左端均返回 0，最终
     HEAD 等于目标。反向情景 s5c 中，本地分支确实领先，HEAD 正确返回 1，流程在快进前停止。技能第 291 行

  2. fixed · 暂停恢复时沿用过期目标。 技能现要求从第 1 步重新取回、固定新目标，并重新验证原本票 merge。s4f 记录为 STOP-C2 → DONE。我核对了保留仓中的 Git 对象：两次
     验证的是同一个 merge 7974e9846a，恢复后的目标为 142f9f2373，原 merge 是其祖先，最终 HEAD 等于新目标。技能第 295 行 · s4f 演练结果

  新发现：

  1. P3 · spec 决定 6 仍写“从本步继续”。 同表决定 12、候选 A 和已打包技能均要求从第 1 步重新开始。若维护者单独照旧句处理 s4f，旧目标的祖先检查会返回 1，后果是在快进
     前误停。这处文字残留不会改写本地文件、快进到错误提交或绕过 HEAD == <target> 读回。建议在决定 6 标明“恢复点已由决定 12 取代”。按 A1 记为遗留风险，不再开新一轮。
     spec 决定 6 · spec 决定 12

  已运行：

  1. git rev-parse HEAD、git branch --show-current、git status --porcelain。起始 HEAD、分支均匹配，工作树干净。结束时加 --untracked-files=all 复核仍为空。

  2. git log --reverse、git diff、git diff --check。全范围为 21 个提交、10 个文件；聚焦范围 11b8398a..551be906 为 4 个提交、7 个文件。两段均无空白错误，变更文件均在
     授权范围内。

  3. PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v。候选上 31 项全部通过。内存中换
     回 G3 前的文字后，仅 G3 对应的用例按预期失败。

  4. git show、python3 -B、bash -n 及保留仓上的 git rev-parse、git merge-base --is-ancestor。七段候选文字均逐字匹配；v4 脚本语法通过；19 条演练记录的实际判定均符合
     预期。四个 G3 重点情景另做了上述 Git 对象复核。

  5. bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main 通过，1.28.0 摘要为
     sha256:75260fe61abe9d412ed86dadab772c887677ee4aa610d49e613617156ad55bb5。37 条旧发布和 97 个成员的集合均保持一致。codex/tools/aisoft check-change-documents 返
     回 gap=0；codex/tools/aisoft resolve-route 468 --provider claude 返回 R3、D4，differences 为空。

  未运行： 全量 unittest、完整 smoke、重新建仓的 19 个演练及六次变异反证需要写临时文件；aisoft classify --verify 468 另需 broker 读回。实现方记录了发布提交
  2b7a180394d63b050ad34a8e67f48ea96d4c3b56 上 879 项测试通过、smoke 退出 0、判级 projected。从该提交到本轮 HEAD 仅改三份本票记录。验证记录
```

实现方核实：P3 成立。spec「已定决策」表决定 6 仍写「任一条件不满足就停下报告，从本步继续」；候选 A、决定 12 与技能
（`skills/issue-session-flow/SKILL.md` 收尾第 2 步）都已是「从第 1 步重新开始」，技能里没有「从本步继续」。会话执行的是技能原文，
决定 6 只是合同里的决策表；照旧句从第 2 步继续，就是演练 v4 反证 2 的情形（s4f 判 `STOP-C2>STOP-C3`），后果是在快进前误停，
不会快进到错误的提交、改写本地文件或绕过 `HEAD` 等于 `<target>` 的读回。

处置：按负责人 A1 的收敛规则（见上文「代码-3 负责人裁决」），代码-4 只剩误停类发现，记为遗留风险（见「遗留风险与未完成项」），
spec 不改，本轮视为通过，不再开新一轮。

代码-4 之后的状态：PASS。审查证据索引已加本票一行；之后只有本记录提交。记录核对由同一会话 `t1cz` 在本段所在的提交上做，
结论写进交付回复，不回写本文件（回写会改变被核对的 head）。

整合复审（2026-12-24）：PR #469 整合主干后（见「整合主干（2026-12-24）」），按协调要求请 Codex 只读复审整合后的版本。审查范围是 `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`..`34de8090fcb75e29c5849265957244805babcc34`，整合起点 `59e5ccecf44d73385b1eac72551316ea8a228c39`，重点是四笔整合提交（`abcf45d4`、`9c6a8770`、`3db85afd`、`959f071d`）与记录提交 `34de8090`。任务书给出背景、审查对象、八项核实要求与输出格式，不转交实现方的会话上下文；任务书摘要 `sha256-5852b5fe05c777293f93e7822758c1f3624c2bc2abf673e347b94e5eb7ce4834`。

派审经过：第一次开的审核窗格 `t1nc`（任务 `c7bba410-b105-4a90-9833-ab56bb3a628f`）在 Codex 启动完成前就做了绑定，工具发的 `/rename` 没有送达，按设计不自动重发。核实该窗格没有派过工、没有原生会话记录后，让它 `/exit` 正常退出，用 `collect --close` 登记 `no_report` 为「未派工已退出」并释放认领，再新开 `t1ng`，等 Codex 状态栏出现后绑定、派审。没有手动补发改名。

审查方原样输出如下（共用审核工具 `collect` 收取的 `R1.md`，报告摘要 `sha256:4487a96a924161f5d8d7f9f9f271ceff07a40891e0de122690e1c4d514b4dbf7`，只去掉行尾空白）：

```text
结论：**PASS**（2 条 P3，均为非阻断的记录问题）

审查的 HEAD：`34de8090fcb75e29c5849265957244805babcc34`
审查的 BASE：`2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`
整合起点：`59e5ccecf44d73385b1eac72551316ea8a228c39`
原 change_base：`e91d62e8487779bda7227268684541a821440f2d`
审查方：Codex `gpt-6.3-astra` / `xhigh`（本会话元数据读回）
审查版本：`sha256-5852b5fe05c777293f93e7822758c1f3624c2bc2abf673e347b94e5eb7ce4834`

## 发现

### P3-1　单票证据诊断的原因与时间点表述不准确

位置：[verification 第 3017 行](worktrees/issue-468-ff-local-main/docs/changes/468-ff-local-main/verification-ff-local-main-261217.md#L3017)

- `959f071d` 是整合后的发布提交，记录中称其为「整合前的 HEAD」有误。
- `BLOCK P57` 的实际触发条件是 T01 仍为 `in-progress`，同时执行回执已有 `checks` 字段。该回执只有 `start` 和 `checks`，没有完整的完成回执，因此「执行证据已记完成」表述过强。

**后果**仅影响审计记录的准确性，可能误导后续人员将票表直接改为 `done`。不会造成错误快进、改写本地文件或丢失主干内容。

### P3-2　对 CI 环境的断言缺少本轮可核实的依据

位置：[verification 第 3276 行](worktrees/issue-468-ff-local-main/docs/changes/468-ff-local-main/verification-ff-local-main-261217.md#L3276)

已独立复现 `GIT_EDITOR` 导致 `GitSource` 拒绝运行。仓库 CI 配置未显式设置该变量，但仅凭源码无法证明实际 Runner 环境一定没有它。

建议将「CI 环境没有这个变量」限定为 CI 配置未显式设置，实际结果待新 HEAD 的 required CI 读回。

**后果**仅影响环境证据的严谨性。没有发现因此导致快进错误、文件覆盖或主干内容丢失的路径。

## 八项核实结果

| 项目 | 结论 | 独立核实依据 |
|---|---|---|
| 1. 纯合并 | PASS | 两个父提交正确。只读重建全部 1,868 个路径的名称、模式和对象 ID，重算树为 `cb302ff819b98723e4cf5d5c0870302799612b07`，与 `9c6a8770` 完全一致 |
| 2. 撤回提交 | PASS | `abcf45d4` 只动指定三个文件，全部与 `e91d62e8` 对应对象一致，10 行新增、679 行删除 |
| 3. 整合正文 | PASS | 从主干技能正文独立重建预期全文，与候选逐字一致。七段候选文字各出现一次，四批主干改动保留 |
| 4. 测试钉子 | PASS | 恢复提交相对合并提交只改一条钉子。旧钉子在新正文上失败，新钉子通过，删除快进读回后新钉子失败 |
| 5. 发布包 | PASS | 原 39 条发布原样保留，追加 1.31.0。98 个成员全部重新计算摘要，只有指定三个成员变化，说明与原 1.28.0 相同 |
| 6. 验证记录 | PASS，附上述 P3 | summary front matter 未变，AC-5 明确沿用 v4，AC-6 明确绑定 `959f071d`，未将整合后的远端 CI 写成通过 |
| 7. P57 处置 | PASS | 既有状态可复现，原合同明确要求保持 `in-progress`，本次无需修改 plan |
| 8. 范围与空白 | PASS | 净改动恰好等于 `git_scope` 的 11 条路径，27 个非合并提交逐笔未越界，`git diff --check` 退出 0 |

### 关于 `BLOCK P57` 的裁定

**接受本轮不修改 plan 的处理。**

依据是 [plan 第 61 行](worktrees/issue-468-ff-local-main/docs/changes/468-ff-local-main/plan-ff-local-main-261217.md#L61) 明确要求 Ticket graph 保持 `in-progress`，而 [execution-adapter 第 100–110 行](worktrees/issue-468-ff-local-main/skills/aisoft-platform/references/execution-adapter.md#L100) 明确将单票证据检查定义为可选诊断。

我使用当前诊断器在内存中分别读入历史提交的四份映射文档，结果如下。

| 材料版本 | 诊断结果 |
|---|---|
| `551be906` | `BLOCK P57 … V3186提前完成` |
| `59e5ccec` | `BLOCK P57 … V3248提前完成` |
| `959f071d` | `BLOCK P57 … V3248提前完成` |
| `34de8090` | `BLOCK P57 … V3284提前完成` |
| 候选材料仅模拟改为 `done` | `BLOCK T01 V3284回执范围冲突` |
| 候选材料模拟保留 `in-progress` 和 `start`，移除结构化 `checks` | 无 BLOCK，仍有版本 REVIEW |

`in-progress` 与 `checks` 都可追溯到 2026-12-17 的 `798fe449`。当前 plan 语义摘要、原始开始回执、策略摘要、授权范围和依赖来源摘要均已核对。

因此，保留历史证据并准确解释诊断结果是合理处置。不能为了消除诊断而提前登记 `done`，也不应删除真实验证记录。

## 已运行

- `git log`、`git merge-base --all`、`git diff`、`git ls-tree`、`git cat-file`，核对提交链、合并基、撤回范围及各阶段对象。
- `git merge-file --object-id --stdout` 配合 Python 内存重建三方合并树，原三个冲突文件复现，撤回后无冲突，完整树 ID 一致。
- `GitRepository.scope` 与 `verify_history` 离线校验，合并树计算替换为只读内存重建，28 个提交通过。
- `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py`，**36 项通过**。
- 新旧钉子及删除快进读回的内存反证，结果符合预期。
- `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`，通过。独立重算发布摘要一致。

  `sha256:64b3e09ca2f3ec674726407e3245f968e582427f7de5218cb75d0ea9b0a3f971`

- `codex/tools/aisoft check-change-documents`，`changes=219 pass=2 gap=0`。
- `codex/tools/aisoft check-change-documents --issue 468 --evidence`，退出 1，已定位并复核上述 BLOCK。
- `codex/tools/aisoft resolve-route 468 --provider claude`，R3、D4，`differences={}`。
- `GitSource` 环境变量正反验证，存在 `GIT_EDITOR` 时拒绝，移除后正常读取。
- `git diff --check 2bd448c7 34de8090`，退出 0。最终 HEAD 未变化，工作树干净。

## 未运行及未独立核实

- `git merge-tree --write-tree` 原命令可能写入对象库，受本轮禁止创建临时文件的约束，采用上述完整内存重建替代。
- 全量 1,025 项单测、完整 smoke、19 个情景演练及六次反证需要创建临时文件，未重跑。已核实 v4 的十九条结果记录与代码-4 候选一致。
- broker 在线判级读回、PR 状态、远端 CI、实际推送、安装和合并后的真实快进未执行。
- 实现方 `high` 强度及其所引用的负责人模型规则、本轮整合授权原话未跨会话核实。记录已披露强度差异。

**最终判断**：Standards PASS，Spec PASS，整批 PASS。未发现本轮整合引入错误快进、覆盖本地文件或丢失主干内容的缺陷。代码-4 已登记的误停类 P3 仍按原裁决保留。

全部审查命令均已结束，无后台工作遗留。未修改文件、未创建临时文件、未转派或操作其他会话。
```

实现方核实：两条 P3 都成立。P3-1：`959f071d` 是整合后的发布提交，原文写成「整合前的 HEAD」有误；BLOCK 的触发条件是执行回执里已有 `checks` 字段而 Ticket graph 仍为 `in-progress`，回执只有 `start` 与 `checks`，原文「执行证据已记完成」说过了头。P3-2：「CI 环境没有这个变量」只有 CI 配置可以佐证，实际 runner 环境本轮没有读回。

处置：本段所在提交改写「整合主干（2026-12-24）」里单票证据快照一行，并把「遗留风险与未完成项」里的 CI 断言限定为「CI 配置没有显式设置，以新 head 的 required CI 读回为准」。只改记录措辞，不涉及技能、测试或发布包。审查证据索引的本票一行同时加上整合复审。

整合复审之后的状态：PASS。记录核对由同一会话 `t1ng` 在本段所在的提交上做，结论写进交付回复，不回写本文件。

## 遗留风险与未完成项

- 合并后的真实快进在本票收尾时第一次执行，结果写进收尾报告，不在本记录内。
- 代码-4 第 1 条（P3，误停类）：spec 决定 6 仍写「从本步继续」，与决定 12、候选 A 和技能的「从第 1 步重新开始」不一致。照旧句操作只会在快进前误停，不会快进到错误的提交、改写本地文件或绕过 `HEAD` 等于 `<target>` 的读回。按负责人 A1 收敛规则记为遗留风险，spec 不改；执行以技能原文为准，合并后 spec 只作本票记录。
- PR #469 于 2026-12-17 建立，head `59e5ccec` 的 required CI 为 success。整合后的推送、`pushed_head` 读回与 required CI 在本记录提交之后进行，结果写进交付回复，不回写本文件。安装未运行，合并后由负责人重装。
- 整合后的全量单测与 smoke 要在去掉 `GIT_EDITOR` 的环境里跑，原因见「整合主干（2026-12-24）」。仓库 CI 配置没有显式设置这个变量；实际 runner 是否受影响，以新 head 的 required CI 读回为准。

## 执行证据

```aisoft-execution
{
  "change_base": "e91d62e8487779bda7227268684541a821440f2d",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 468,
          "branch": "change/468-ff-local-main",
          "owner": "ba6b0408-a49a-4eae-bfd2-593216663b42",
          "worktree": "/private/tmp/issue-468-ff-local-main",
          "provider": "claude",
          "plan_path": "docs/changes/468-ff-local-main/plan-ff-local-main-261217.md",
          "semantic_hash": "cf84d59e87d94853fa04ab460bd7495aef95f516457ea659a41beb95c30771b6"
        },
        "ticket": "T01",
        "ticket_base": "7eecec8aeb5ce5981913b1550adcec73c39fc133",
        "raw_plan_sha256": "282794404643d5ae0855a8f07513477c1d61b19d6af76828d0af531267c1f806",
        "scope": [
          "docs/changes/468-ff-local-main/summary-ff-local-main-261217.md",
          "docs/changes/468-ff-local-main/spec-ff-local-main-261217.md",
          "docs/changes/468-ff-local-main/plan-ff-local-main-261217.md",
          "docs/changes/468-ff-local-main/verification-ff-local-main-261217.md",
          "skills/issue-session-flow/SKILL.md",
          "skills/aisoft-platform/references/onboarding-runbook.md",
          "skills/aisoft-platform/references/getting-started.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "codex/runtime/tests/test_session_contract.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/468/issue-468-332f59f9ec0058ae-cf84d59e87d94853.md",
        "scratch": ".superpowers/sdd/issue-468-332f59f9ec0058ae-cf84d59e87d94853",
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
          "evidence": "G3 后同号重发（2b7a180394d63b050ad34a8e67f48ea96d4c3b56）：VERIFIED 1.28.0 sha256:75260fe61abe9d412ed86dadab772c887677ee4aa610d49e613617156ad55bb5，退出 0；与 G2 后那次相比只改 bundle_digest 与 skills/issue-session-flow/SKILL.md 的 sha256，37 条旧发布与 97 个成员集合不变。G2 后（7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d）为 sha256:8028e0d631158dbeb2ede629a740e13b7dcaf1f958050b52863bcf4f4307dbfd，G1 后（c8c277dfc449d5be8b06270ce91105ebb098d982）为 sha256:45c41c7ee45f0226b9f98d4cd9648ce77cd56b419d5a6ec3ece6f3e9232a73cf，首发（6b87971b0751a9452d301b009af32449bf38780d）为 sha256:98dad8887091f48bfd3ad01d14d864797346714fffa163738044fe51ad41926f。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v",
          "result": "PASS",
          "evidence": "G3 后在 2b7a180394d63b050ad34a8e67f48ea96d4c3b56 上：`Ran 879 tests in 322.136s`，`OK`，无 skip（日志里只有两个测试名含 skipped，结果均为 ok），退出 0；工作树前后干净（与演练 v4 同时运行）（G2 后 7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d、G1 后 c8c277dfc449d5be8b06270ce91105ebb098d982 与首发 6b87971b0751a9452d301b009af32449bf38780d 上同样 879 项 OK）。"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "G3 后在 2b7a180394d63b050ad34a8e67f48ea96d4c3b56 上：`rg` 为 `/opt/homebrew/bin/rg`；smoke 退出 0，耗时 1408 秒（内含全量单测 `Ran 879 tests in 738.733s`，比前几次慢，原因未查）；内含 `OK`，`PASS: project-leak (4 baseline files, 12 hits; site 7 files, 29 hits)`，末行 `Codex platform static smoke checks passed.`；日志无以 FAIL、ERROR 开头的行，无 Traceback；`check-installed-drift.sh --source-only` 的源身份行仍为 `result: GAP`（未合并 change 分支的预期状态，同前三次），其后 6 个 installer 源校验均为 `SOURCE PASS`；结束时 HEAD 未变、`git status --porcelain --untracked-files=all` 为空（G2 后 7e7ae89d8b6ce4badcdffacad8f9d1e85d6e804d、G1 后 c8c277dfc449d5be8b06270ce91105ebb098d982 与首发 6b87971b0751a9452d301b009af32449bf38780d 上同样退出 0）。"
        },
        {
          "command": "codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "G3 后：`result: changes=215 pass=2 gap=0`，退出 0（重发提交上一次，记录写入后在工作树上复跑一次，结果相同）"
        },
        {
          "command": "codex/tools/aisoft classify --verify 468",
          "result": "PASS",
          "evidence": "G3 后：`result: projected`，`change_type: platform`，`complexity: complex`，退出 0；首次 --apply 返回 applied true、result updated。"
        },
        {
          "command": "情景演练：候选 A 命令序列在 scratchpad 临时仓库逐个情景执行",
          "result": "PASS",
          "evidence": "G3 后按 G3 修订的「情景与预期」演练十九个情景，ALL PASS，退出 0；祖先检查退回短名 main、恢复点退回「从本步继续」、取回失败即停、第 1 步目标与读回退回 G1 写法、去掉 --no-overwrite-ignore、预期改错六次反证均退出 1。原样输出见本文件「T01 情景演练 v4」；G2 后的十五个情景见「T01 情景演练 v3」，G1 后的十一个情景见「T01 情景演练 v2」，G1 前的五个情景（七个子情景）见「T01 情景演练」。"
        }
      ]
    }
  }
}
```
