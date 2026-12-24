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
git_scope:
  - docs/changes/468-ff-local-main/summary-ff-local-main-261217.md
  - docs/changes/468-ff-local-main/spec-ff-local-main-261217.md
  - docs/changes/468-ff-local-main/plan-ff-local-main-261217.md
  - docs/changes/468-ff-local-main/verification-ff-local-main-261217.md
  - skills/issue-session-flow/SKILL.md
  - skills/aisoft-platform/references/onboarding-runbook.md
  - skills/aisoft-platform/references/getting-started.md
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - codex/runtime/tests/test_session_contract.py
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
branch: change/468-ff-local-main
created: 2026-12-17
updated: 2026-12-17
---

# #468 收尾流程增加一步：快进本机主 checkout

## 目标与原因

负责人 2026-12-17 在 AIGitea 项目线程指出：项目经常只更新了本地 Gitea 或 GitHub，本机项目目录却没跟上，要求「在每次合并 PR 完成后，快进本地项目文件夹的内容」，并要求单独开 Issue。当天平台仓本机 `main` 落后远端 11 个提交，NewEMaint 落后 17 个。

原因有三层，都已在本仓核实：

- PR 在 Gitea 网页上由人合并。会话在 `/private/tmp/issue-N-…` 的 change worktree 里工作，不写主 checkout。
- broker `git.fetch.main` 只执行 `git fetch <remote> refs/heads/main:refs/remotes/<remote>/main`（`codex/runtime/aisoft_host_access/broker.py` 的 `_git`），只移动远端跟踪分支，不移动本地 `main` 与工作树。
- `skills/issue-session-flow/SKILL.md` 的收尾 8 步没有快进这一步。

主 checkout 落后不只是「目录旧」。后面几步的工具都读它的工作树：

- `aisoft` 各子命令的 `--repo` 缺省是当前 git 顶层目录（`codex/tools/aisoft`），`complete`、`classify --verify` 与 `check-change-documents` 在落后的主 checkout 上读不到刚合并的 change 文档，报 `documents-unresolved`，容易误读成判级窗口关闭。
- 全部 installer 从源 checkout 取安装源，落后 upstream 时 fail-closed 拒装（`06` 踩坑 20），平台仓收尾的重装读回因此卡住。
- 平台仓的会话经 `CLAUDE.md` 的 `@AGENTS.md` 读工作树里的根文件，主目录没快进时新会话读到的是旧规则和旧技能源。

所以快进不能放在收尾末尾，要放在确认 merge 之后、终态 dry-run 之前。

## 范围与非范围

要改的：

| 文件 | 改动 |
|---|---|
| `skills/issue-session-flow/SKILL.md` | 收尾第 1 步改为按回执的远端确认 merge（G1），新增第 2 步（候选 A）；原第 2–8 步顺延为第 3–9 步；第 9 步报告加主 checkout 快进读回；两处步骤编号引用同步；Red Flags 加两条、Common Mistakes 加一行 |
| `skills/aisoft-platform/references/onboarding-runbook.md` | §8「合并后收尾」第 1 项先快进主 checkout（候选 B） |
| `skills/aisoft-platform/references/getting-started.md` | 第 5 步第 7 项的收尾一句（候选 C） |
| `03-Issue-Spec-Plan与单闸门开发流程.md` | §11「谁推进 `completed`」两句与来历表一行（候选 D） |
| `codex/runtime/tests/test_session_contract.py` | 新增钉子用例，带变异反证与先后顺序断言 |
| `usage/bundle.json` | 追加一个 minor 版本（原为 1.28.0，未发布；整合主干后顺延为 1.31.0） |
| `docs/governance/review-evidence-index.md` | 追加本票交叉审查一行 |

不纳入：

- 不新增 `aisoft` 子命令，不改 runtime、broker、installer、CI 与 manifest。
- 不改项目模板 AGENTS.md 的常驻指针与 `usage/CONTRACT.md`。
- 不对现有各项目主目录做一次性快进（由负责人另行处理），不推送 GitHub 镜像。
- 除 G1 把第 1 步的远端改为 `git.fetch.main` 回执的 `remote_name` 外，不改收尾第 1 步与终态 dry-run、`--apply` 的既有文字，不改被技能与模板引用的小节标题。
- 调度会话、本机清扫和没有会话的合并不在本票范围。

## 方案与决策

| # | 决定 | 依据 |
|---|---|---|
| 1 | 快进放在第 2 步，位于确认 merge 之后、终态 dry-run 之前 | 第 3–6 步的工具、installer 读主 checkout 的工作树；放在末尾时它们读到合并前的状态 |
| 2 | 流程文字加钉子测试，不新增工具 | `git merge --ff-only` 本身对非快进 fail closed，三个前置条件是三条只读 git 命令；新增 `aisoft` 子命令要扩大发布包工具面，项目升包后才可用。若此后仍反复漏做，可另开 Issue 让 `aisoft complete` 在 checkout 落后时直接报陈旧 |
| 3 | 主 checkout 取 `git worktree list` 的第一行 | git 总是先列主工作树；它与 broker 的 canonical checkout（站点来源 manifest `mac_checkout`、项目来源 `.aisoft/project.json` 所在检出）是同一个目录 |
| 4 | 远端名取 `git.fetch.main` 回执的 `remote_name`，从第 1 步确认 merge 起就用它（G1） | 回执由 broker 按 manifest 或 `project.json` 的 `git_remote_name` 给出，两种来源同一段代码（`project_source.py` 复用 `HostAccessBroker`）；避免把 GitHub 镜像当成平台 remote。manifest 里有两个项目的 `git_remote_name` 是 `gitea`，第 1 步写死 `origin/main` 时镜像没同步就卡住（代码-1 第 3 条） |
| 5 | 三个前置条件：当前分支是 `main`、`git status --porcelain --untracked-files=all` 无输出、本地 `main` 是 `<remote>/main` 的祖先 | 负责人与协调线程提出的安全条件。干净判定含未跟踪文件，主目录里的任何改动都可能属于人或别的会话；显式 `--untracked-files=all` 让本地 `status.showUntrackedFiles=no` 也藏不住未跟踪文件（代码-1 第 2 条，G1） |
| 6 | 任一条件不满足就停下报告，从本步继续；不 stash、不 reset、不切分支、不提交 | 与既有「确定性收尾失败保留会话并报告 blocker」一致；本地 `main` 领先或分叉本身就是异常，需要人看 |
| 7 | 只改本地主 checkout，不经 broker，不碰 change worktree | 快进是本地操作，远端访问仍只走 broker；change worktree 归单写者 |
| 8 | 使用发布包追加 minor 版本 | 技能与两份 references 是发布包成员；本票给收尾增加一个必做步骤，属新增行为 |
| 9 | 实现 provider 为 claude，Codex 只读交叉审查 | 平台仓 complex 未绑定角色时 Claude 实现由 Codex 审（`03` §7「交叉审核」）；本票不在角色绑定的适用范围内 |
| 10 | 快进用 `git merge --ff-only --no-overwrite-ignore`，merge 报错也算条件不成立 | git merge 默认静默覆盖被忽略的本地文件：合并后的 `main` 开始跟踪同名路径时 `--ff-only` 仍退出 0。加这个参数后 merge 报错退出 1，本地文件内容与 `HEAD` 都不变（代码-1 第 1 条，G1 前后都已在临时仓库复现） |
| 11 | 取回后用 `git rev-parse --verify 'refs/remotes/<remote>/main^{commit}'` 固定目标 SHA，确认 merge、祖先检查与快进都用它；成功条件是 `HEAD` 等于它，`git status -sb` 只进报告（G2） | 短名 `<remote>/main` 会被同名标签或本地分支抢先解析，git 只给 ambiguous 警告，`main` 被快进到本地分支多出的提交而祖先与 `status -sb` 读回都放行；`status -sb` 比较 `main` 配置的上游，上游不是 `<remote>` 或随后被刷新时，已到达目标的 `HEAD` 也会显示 `behind` 而误停（代码-2 两条 P2，G2 前后都已在临时仓库复现） |
| 12 | 第 2 步的祖先检查左边用 `HEAD`；停下后从第 1 步重新取回、重新固定 `<target>`（G3） | 已确认当前分支是 `main`，`HEAD` 就是它；短名 `main` 会被同名标签抢先解析，已站在目标上也退出 1 而误停。停下期间人可能把主目录更新到更新的主干，沿用旧 `<target>` 会一直误报本地领先，还可能诱导人去 reset（代码-3 两条 P2，G3 前已在临时仓库复现） |

G1：负责人 2026-12-17 在项目聊天对交叉审查代码-1 的三选一回复「A」，即三条阻断项一起修。据此修订决定 4、5，新增决定 10，并把收尾第 1 步纳入本票范围。

G2：负责人 2026-12-17 在项目聊天对交叉审查代码-2 的三选一回复「A」，即两条 P2 一起修。据此新增决定 11。

G3：负责人 2026-12-17 在项目聊天对交叉审查代码-3（逐票最后一轮）回复「按你的推荐 A1。」，即两条 P2 一起修，并破例授权 Codex 只审 G3 改动的第 4 轮；第 4 轮若只剩误停类发现，记为遗留风险，不再开新一轮。据此新增决定 12。

思路参考个人知识库词条《规则文件与技能》：把原则写成可观察的流程，写明什么条件触发、做哪件事、什么时候不能继续、用什么结果验收。平台合同优先。

## 候选文字

围栏内是待批准的原文，不是本会话的指令。批准后如需调整实质内容，先交负责人决定。

### 候选 A · `issue-session-flow` 收尾第 1、2 步

第 1 步整步替换为下面的第 1 步（G1、G2；G3 改第 2 步两处）；第 2 步插在它之后，原第 2–8 步编号各加 1：

```markdown
1. 取回主干：经 typed 操作入口运行 `git.fetch.main`，远端名取它回执的 `remote_name`（未接入平台的项目用它自己的远端），
   下文记作 `<remote>`；`<remote>` 不一定是 `origin`。取回成功后在主 checkout 里运行
   `git rev-parse --verify 'refs/remotes/<remote>/main^{commit}'` 固定目标 SHA，下文记作 `<target>`，解析失败就停下。
   不用短名 `<remote>/main`：同名的标签或本地分支会被 git 优先解析。
   确认 merge commit **真实存在**于 `<target>`，即 `git merge-base --is-ancestor <merge> <target>` 退出 0。
   人说「合并了」不是证据，`git log` 才是。
2. 快进本机主 checkout。主 checkout 是项目在本机的主目录，即 `git worktree list` 的第一行（站点来源的项目与
   manifest 的 `mac_checkout` 是同一个目录）。PR 合并与 `git.fetch.main` 只移动远端跟踪分支，不移动它的本地
   `main` 与工作树，而第 3–6 步的工具、installer 和之后新开的会话读的都是这份工作树。在主 checkout 里逐条确认：
   当前分支是 `main`；`git status --porcelain --untracked-files=all` 没有输出；
   `git merge-base --is-ancestor HEAD <target>` 退出 0（确认了当前分支，用 `HEAD` 而不用可能被同名标签抢先解析的短名 `main`）。
   三条都成立才运行 `git merge --ff-only --no-overwrite-ignore <target>`，被忽略的本地文件与合并进来的路径重名时它报错而不覆盖。
   成功后读回 `git rev-parse HEAD` 等于 `<target>`。`git status -sb` 比较的是 `main` 配置的上游，不一定是 `<remote>`，只写进报告，不作判据。
   任一条不成立或 merge 报错就停下，把当前分支、`git status --porcelain --untracked-files=all` 的输出、merge 的报错或
   本地 `main` 与 `<target>` 的分叉情况报告给人，等人处理后从第 1 步重新开始：重新取回、重新固定 `<target>`，
   再确认本票的 merge 在它里面，不沿用停下前的 `<target>`。
   **不 stash、不 reset、不切分支、不提交**；这一步是本地操作，不经 broker，也不碰任何 change worktree。
```

同一节的其余改动：

- 第 9 步（原第 8 步）改为：`9. 报告 exact merge、主 checkout 快进读回、终态、文档检查、重装读回、worktree/本地分支清理与未执行项，然后直接归档本会话。` 第二行不变。
- 整合主干 `2bd448c7`（2026-12-24）后：#472 已把原第 8 步改为「上述适用步骤全部完成后，按下节报告并归档。」，报告内容移进「送达与归档」。本票改为只把该步编号加 1（第 9 步），并在「送达与归档」的「列明 CI、终态、…」中插入「主 checkout 快进读回、」，即 `列明 CI、主 checkout 快进读回、终态、文档检查、重装读回、worktree 与本地分支清理结论和未执行项。`；#472 的第 4 步（读回 PR 合并 SHA 与文档自查）随之成为第 5 步，其余编号同上各加 1。
- 「第 6 步不能省」改为「第 7 步不能省」；「平台适配」节的「第 5 步重装读回只适用于平台仓」改为「第 6 步重装读回只适用于平台仓」。
- Red Flags 追加两条：

```markdown
- 「`git.fetch.main` 取回了，本机主目录就是最新的」→ fetch 只移动远端跟踪分支，主 checkout 的 `main` 与工作树还停在合并前
- 「主目录有未提交的改动，先 stash 再快进」→ 那可能是人或别的会话的工作，停下报告
```

- Common Mistakes 在「不清理 worktree」一行之后追加：

```markdown
| 收尾不快进本机主 checkout | 新会话读到旧的 AGENTS.md 与技能；收尾工具读工作树报 `documents-unresolved`；installer 因源落后拒装 |
```

### 候选 B · onboarding-runbook §8「合并后收尾」第 1 项开头

原文前两行 `1. 证明 exact merge commit 已在主干后，先运行` / `` `aisoft complete --project <id> --range <range>` `` 改为下面三行，其后不变：

```markdown
1. 证明 exact merge commit 已在主干后，先按 `issue-session-flow` 收尾第 2 步把本机主 checkout 的 `main`
   快进到远端，前置条件不满足就停下报告；再运行
   `aisoft complete --project <id> --range <range>`
```

### 候选 C · getting-started 第 5 步第 7 项

```markdown
7. **人合并**：PR 只由人合并；合并不等于部署。合并后按 `issue-session-flow` 收尾：先把本机主目录的 `main` 快进到远端，再 `aisoft complete` 先 dry-run 后 `--apply`。
```

### 候选 D · `03` §11「谁推进 `completed`」

第一句改为：

```markdown
`deployed` 由应用部署链路在健康检查成功后回写（`02` §9）。会话在人确认 merge 后
执行终态 plan/apply：先验证 exact merge，再把本机主 checkout 的 `main` 快进到远端（收尾工具读的是
checkout 的工作树，前置条件与停法见 `issue-session-flow` 收尾第 2 步），然后用 pinned Issue 编号调用
`codex/tools/mark-completed-issues.sh`：
```

末句「终态、文档、cleanup 与会话归档在 merge 后按确定性流程完成，不再增加人工确认点。」改为「主 checkout 快进、终态、文档、cleanup 与会话归档在 merge 后按确定性流程完成，不再增加人工确认点。」来历表末尾追加：

```markdown
| #468 | — | 收尾先把本机主 checkout 的 `main` 快进到远端，前置条件不满足就停下报告 |
```

## Acceptance criteria

- [ ] AC-1 `issue-session-flow` 收尾第 1、2 步逐字等于候选 A，第 2 步位于第 1 步之后、终态 dry-run 之前；原第 2–8 步顺延为第 3–9 步，内容除编号外不变。
- [ ] AC-2 技能内两处步骤编号引用、第 9 步报告、Red Flags 与 Common Mistakes 按候选 A 同步；终态 dry-run、`--apply` 的既有钉子测试不改且通过；第 1 步的既有钉子随 G1、G2 改为 `<target>`。
- [ ] AC-3 onboarding-runbook、getting-started 与 `03` §11 分别逐字等于候选 B、C、D，`03` 来历表多一行；被引用的小节标题不变。
- [ ] AC-4 `test_session_contract.py` 新用例钉住候选 A 的关键短语、第 9 步报告与 `03`、onboarding-runbook 的对应短语，并断言快进出现在 `aisoft complete --project <id> --range <range>` 之前；改文字前新用例失败，改后通过，改坏任一被钉短语或把顺序对调时断言失败；G1、G2、G3 改钉子与文字时同样先红后绿。
- [ ] AC-5 候选 A 的命令序列在隔离的临时仓库里逐个情景演练，结果与下文「情景与预期」一致，记进 verification。
- [ ] AC-6 使用发布包只追加一个 minor 版本，`usage-bundle.sh --verify --baseline-ref origin/main` 通过；全量单测、完整 smoke、`aisoft check-change-documents` 通过；`aisoft classify --verify 468` 两个维度读回 `projected`。
- [ ] AC-7 治理提交 G0 独立并 STOP，由全新会话接手；Codex 只读交叉审查 PASS，记录型号、推理强度、BASE 与 HEAD，审查证据索引加本票一行；确认点 2 之前不 push、不建 PR。

### 情景与预期

| 主 checkout 状态 | 预期 |
|---|---|
| 在 `main`、干净、落后 `<target>`（含 `<remote>` 不是 `origin`、`origin` 没同步、有与 `<remote>/main` 同名的本地分支或标签、有名为 `main` 的标签、`main` 的上游不是 `<remote>` 且随后被刷新的情况） | 第 1 步从 `refs/remotes/<remote>/main` 固定 `<target>` 并找到 merge，不看 `origin/main`，不落到同名本地分支；快进成功；`git rev-parse HEAD` 等于 `<target>`；`git status -sb` 显示什么都只进报告 |
| 在 `main`、干净、已在 `<target>` | `--ff-only` 输出 Already up to date，读回同上 |
| 当前分支不是 `main` | 停在第一条，报告分支名，不切换 |
| 有已修改或未跟踪的文件（含本地设了 `status.showUntrackedFiles=no`），或被忽略的本地文件与合并进来的路径重名 | 前一种停在第二条，报告 `git status --porcelain --untracked-files=all` 的输出，不 stash；后一种 merge 报错，本地文件内容与 `HEAD` 不变，停下报告。人处理后（包括处理时已把主目录更新到更新的主干）从第 1 步重来，重新固定 `<target>`，不报本地领先 |
| 本地 `main` 领先 `<target>` 或与它分叉 | 第三条退出 1，停下报告，不 reset |

## 风险与回滚约束

- 快进会改变主 checkout 的工作树。按单写者规则，会话只在自己的 change worktree 里写入，主目录里读文件的会话读到的是已合并的新内容，这正是目标；主目录有任何改动时第二条会拦下。
- 远端名取错会快进到错误的分支。取 broker 回执的 `remote_name` 可以避免把 GitHub 镜像当成平台 remote；G1 起第 1 步确认 merge 也用它。
- 快进可能覆盖被忽略的本地文件。`--no-overwrite-ignore` 让 merge 在路径重名时报错而不覆盖（G1）。
- 快进可能落到同名本地分支上，或在已到达目标后误判落后。G2 起目标从完整的远端跟踪引用固定为 SHA，成功只看 `HEAD` 是否等于它。
- 收尾误停：同名标签 `main` 或沿用过期的 `<target>` 会让已正确的主目录停下。G3 起祖先检查用 `HEAD`，停下后从第 1 步重新固定目标；误停只让人多处理一次，不会落到错误的提交。
- 严格的干净判定可能让收尾更常停下。停下只是报告，不造成破坏；由人决定怎么处理主目录里的改动。
- 文字流程仍可能被漏做。钉子测试保证文字不被删改，执行仍靠会话按技能走；是否加工具级检查见决策 2。
- 回滚：合并前追加 revert 提交即可；合并后开新 Issue 追加修正版发布包，不改已发布版本。不涉及数据与部署。

## 接口、数据与兼容性影响

- 无 runtime、broker、installer、schema 与 manifest 改动，不新增 typed 操作。
- 技能与两份 references 是使用发布包成员，追加 minor 版本（原为 1.28.0，未发布；整合主干后顺延为 1.31.0）。各项目按自己的 pin 核对，旧 pin 合法；项目升包另走项目自己的 Issue。
- 会话实际加载的是已安装的技能：合并后由负责人在 Mac 重装技能（`skill-for-claude/install.sh` 与 `codex/install-skills.sh`），新步骤才对 Claude 与 Codex 会话生效。重装归收尾的重装读回一步，不在本票实现范围。
- 不影响平台路线图与 E2E 表。

## 未决问题

无。下列候选文字一并提交负责人确认。
