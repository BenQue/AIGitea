---
name: issue-session-flow
description: Use when 开 Issue 解决问题、需要把一个大阶段任务拆成多个 Issue、一次新生成了多个 Issue、要同时处理多个已有 Issue、准备提交最终 PR、PR 等人合并、merge 后收尾、或要清理并归档一个已完成的会话。Also use to coordinate one AISoftPlatform Issue per session through contract/start confirmation, final-PR confirmation, human merge, and deterministic post-merge cleanup. 触发词：开 issue、新会话、调度会话、派单、并行、顺序、依赖、准备 PR、待合并、合并了、收尾、清理 worktree、归档会话、衍生 issue。
---

# Issue 会话编排

一个 Issue 会话只处理一个 Issue。会话开在该 Issue 的**目标项目**里，全部实现都在该 Issue 的 exact 隔离 worktree 内，同一时刻只有一个写者。默认人工确认只有两处：确认合同并开始实现；提交唯一最终 PR 前确认。PR 由人合并（routine 自动合并已随 #391 退出）。merge 后终态、文档、本地清理与归档按确定性流程完成，不再询问。

人确认 merge 后，执行会话主动收尾。完成适用的终态、文档、重装读回和本地清理后，受调度的会话还须核实最终报告送达原调度会话，才能归档。无需人工确认收悉或批准归档。

本技能用到的会话能力按能力名描述，各工具按自己的方式提供：

| 能力 | 用途 | 没有这项能力时 |
|---|---|---|
| 派单 | 生成一张待人点击的新会话卡片 | 把自包含的任务书交给人，由人开新会话 |
| 会话间消息 | 按授权向原调度会话报告阻塞和最终交付 | 保留会话并说明缺口，不自动改用评论或转发 |
| 目标会话只读回查 | 查重并核对原始入站消息 | 送达未核实，停止发送和归档 |
| 会话标题 | 让状态在会话列表一眼可见 | 每次回复第一行写当前状态 |
| 归档会话 | 满足全部归档条件后归档本会话 | 条件齐备时报告“可归档”，由人归档，不声称已归档 |
| 并行代理 | 只读调查并行 | 串行执行；任何时候都不并行写同一个 worktree |

## 共享工程原则

方案、实现与审查参考 [共享工程原则](../aisoft-platform/references/engineering-principles.md)。首次使用时阅读，本会话已读且内容未变时不重复加载。

## 何时开调度会话

只有这三种情形，其余一律直接开 Issue 会话：

- 一个大阶段新任务，需要拆成多个 Issue
- 一次新生成了多个 Issue
- 需要处理多个已有 Issue

调度会话开在**这批 Issue 的相关项目**里，只协调不实现：不建 change worktree、不写实现代码、不碰任何 Issue 的分支。
这批 Issue 分属多个项目时，协调也可以放在组织自己的跨项目协调工作区（见下文「跨项目协调工作区（可选）」）；
各项目内的拆票、派单与跟踪仍归该项目的调度会话。

大阶段任务拆票前，先对整个阶段 `$grill-me` 一次定需求，再拆成 Issue。开发阶段（`change_control: development`）
按批次拆：一个功能或一组相关改动一张 Issue，不同功能与含高风险 flag 的重大变更才分开，规则见平台 `03` §1「开发阶段」。调度会话的产出物是一张**路线图**，
表形为一批一行，写名称、一句话目标、判级、依赖、可与谁并行、
状态，表下写推荐顺序。各 Issue 的路由卡由各自会话查表产出，路线图不替它们定级。
开发阶段一个规划阶段的 Issue 全部合并时，调度会话安排阶段审查：并入收口 Issue，或请负责人开一张审查 Issue；
首次生产发布前的阶段审查在切换 Issue 合并之前完成（路由表「审查节奏」）。

全新项目先按 [滚动阶段规划](../aisoft-platform/references/greenfield-planning.md) 确定当前阶段和规划资料的写入归属，再使用本节调度。

## change worktree 的单写者归属

**一个 change worktree 的写者是且只是该 Issue 的会话。** 别的会话发现它需要变基、需要修冲突、
需要重跑验收时，只能**通知**那个会话或**交回**给它，不得代劳——哪怕改动本身是对的。`git rebase`
/ `git commit` / `git checkout` 都不经过 broker，代劳的那一笔在平台侧零感知、零记录。

建完 worktree 立刻 claim，此后每次调 broker 推送都带同一个会话 id：

```bash
AISOFT_SESSION_ID=<本会话 id> aisoft \
  claim-worktree --branch change/N-short-description --worktree /private/tmp/issue-N-short-description
```

**首次 push 之后核对返回体的 `pushed_head` 是否等于确认点 2 候选中已核验的 exact head；
PR summary-only 回填与范围内 CI 修复的每次后续 push，则比对该次 fresh 本地验证并记录的
exact head。** 每次比较都是必做步骤，不能沿用首次旧 SHA，也不能省略读回校验。后续 push 前
确认本会话归属、exact branch、新增 diff 在已批准合同内、必要验证通过与工作树清洁，再记录
当前 40 位 lowercase head。`previous_head` 只作审计信息，不替代本次比较锚。
授权仍绑定 exact Issue/branch，合法回填与范围内 CI commit 不重复确认。owner标记仅核对
「谁在推」，不能替代broker的来源、祖先、完整内容与FF验证；范围扩大、他人改写或 `pushed_head` 不匹配立即停止并查明，
不得把未知改写直接登记为新锚。首次候选在确认后改变时先停止并更新候选验证证据。

怀疑本机有人串台时，只读扫描一次（不写任何东西）：

```bash
aisoft scan-worktrees --repo <checkout>
```

`rewritten`、`unclaimed`、`claim-invalid` 计入 GAP；`ahead` 与 `unpushed` 是实现期常态，照列不计。

**换写者**：确认点 1 的批准包括由当前写者按合同开可见的接手会话。没有可见会话能力时把任务书交给人，登录、信任与权限提示由人处理。

1. 交出方提交全部改动，确认工作树干净。在交接说明里记下 exact branch、40 位 HEAD 与下一步，然后停写。
2. 接手方核对 branch、HEAD 与干净的工作树，均与交接说明一致后，用自己的会话 id 执行 `claim-worktree --takeover`，
   带上该 branch 与 worktree；读回 `taken-over` 并核对 owner 的 `session` 是自己。以后每次 broker 推送带自己的会话 id。
3. 交出方不得再写这个 worktree；旧会话 id 推送会被 `WORKTREE_OWNER_MISMATCH` 拒绝。要再次写入，由当前写者按这三步交回。

可在首票之前换写者。已开始出票后，在完成记录落盘的票与下一票之间交接，进行中的票不得跨写者 `--resume`。
受调度时，交接说明还须传递原调度目标、直接授权依据、报告责任、固定版本和未完成项，
以及已发消息、补发次数、送达证据或未核实处。原写者停写、停发。合法接手者复核授权覆盖自己后继承回报进度，
只补缺项。换写者不重置同一次交付，也不授予新的通信权限。
Summary 声明了 `acceptance` 时，接手方另跑 `aisoft acceptance show N`，读回批准、余量和没做完的动作。结果未明的动作先读回，不重做。

## 两种会话

|  | 调度会话 | Issue 会话 |
|---|---|---|
| 开在 | 相关项目 checkout；跨项目协调可在协调工作区 | 该 Issue 的目标项目 checkout |
| 做 | 拆分、派单、跟踪、收口 | 一个 Issue（按合同交接写者） |
| 不做 | 实现任何 Issue | 处理别的 Issue、合并 PR |

## 派单

派单产出的是**待人点击的卡片**（或交给人的任务书），人点了才开出会话。这是刻意保留的人工闸门，不要绕过，也不要因为「反正要开」就自己在本会话里动手。例外有两种：一是换写者，按已批准合同由当前写者按上面的三步开可见的接手会话；二是只读审查会话由当前写者或负责该 Issue 的会话开，方案审查在确认点 1 之前开，代码审查与阶段审查按已批准合同开，审查会话不写 worktree。

- 工作目录 = 目标项目的本地 checkout。登记了站点加固访问的项目，从 `codex/config/host-access-broker.json` 的 `projects[].mac_checkout` 读；只用 `.aisoft/project.json` 的项目没有平台记录，checkout 路径由人在派单时给出，或取自调度会话已经核实过的、含该 `project.json` 的检出（ADR 0003）。
- **两处都没有确定路径 → 停下来问人。不要拼路径、不要从别的项目类推。**
- 执行任务书必须自包含。写清目标仓库、Issue 号、角色、可测验收标准和依赖，带上原调度会话的准确标识、获准回报对象与类别、授权出处和报告责任。
  个人回报地址只留在获准任务书和现场记录中，不写进通用技能或项目文档。受调度却丢失地址时保留现场，不按标题猜测，也不能改按独立开票处理。
- 任务书带路由卡的 `process`、`tier`、`skills` 三项（Issue 还没判级时写 `awaiting-triage` 与 `frontier`）。卡片没有型号字段，人点卡片时按 tier 选型号，映射见 `08` §7.3；任务书里提醒一句。
- 审查会话只读，任务书只给 Issue 合同、被审产物与固定的审查范围和 exact head，不转交作者的会话上下文。审查方只向原发起方提交结论与发现，开会话的一方把原样输出交给当前写者，记入 verification 的「交叉审查」表。

**并行**：一次把所有无依赖的卡片派出去，各自的分支、worktree 与 PR 保持分开。
**顺序**：只派当前无阻塞的。依赖写进 **Issue 正文**，再由 Issue 会话抄进 summary front matter 的 `depends_on`。前置完成通知并入同次最终报告。调度核实依赖、授权与已有派单后，按本节规则安排后续。

**依赖身份（#286 source/local fixture 已验证，installed/live 尚未验收）**：旧数字只表示本仓；
跨仓必须使用 exact `owner/repo#N`，不得填外仓裸编号。新读取必须先匹配 manifest 的
`dependency_read_targets` 再 GET，缺省只允许本仓，允许的跨仓边以 manifest 为准。
会话与终态工具共用身份/终态规则，本仓同号不能满足外仓前置。外仓仅由 broker
manager-audit 只读路由读取，无凭据、ACL 或 direct-client fallback。项目来源没有 manager-audit 路由，只支持本仓依赖，跨仓依赖报不可验证。格式不支持或读取不可验证
就是阻塞，不能换成数字或 `[]` 求绿。runtime 完成并独立安装前保留正文中的完整 reference；
文档示例不表示功能已上线。

## 跨项目协调工作区（可选）

组织可以用一个独立仓库作日常入口和跨项目协调位置：定位目标项目、读取必要背景、准备交接任务书、回收结果。
它是可选的，项目没有它照常按自身已采用的合同工作。它像任何项目一样自己采用并 pin 使用发布包；
组织专属内容留在它自己的仓库，不进平台仓。

- **不授权、不覆盖**：工作区里的项目目录、配置、技能与摘要不授予任何访问权，也不改变目标项目的规则、pin、路由、
  确认点或在途授权。身份与访问仍以目标项目的 `.aisoft/project.json` 或站点 manifest 为准（ADR 0003）。
- **角色**：工作区会话只协调、不实现，不进入任何项目的 worktree。项目已有调度会话或 Issue owner 时交回给它，
  实现仍在目标项目的 Issue 会话里。工作区自身要入库的资料，由工作区仓库自己的 Issue 会话写入。
- **读取**：逐个目标先核对 exact 仓库身份，再用该项目当前来源的 typed 只读操作读取；项目来源的入口在目标检出内调用，
  或由目标会话、人回传带来源的读回。在目标检出里调用入口只决定访问来源，不表示本会话已加载该项目的规则。
  摘要写明观察时间、revision 与读取身份，不成为项目事实、合同或完成状态的第二份权威。
- **远端写入**：对其他项目缺省只读，产出任务书，由目标项目会话在自己的授权内建票、评论和推进。要放宽到评论通知或建票，
  须写进工作区仓库自己已批准的合同，并服从目标项目规则与当前授权。入口能调用某个写操作，不等于已获授权。
- **任务书**：在「派单」的要求之外，写明 exact 仓库、已核实的 checkout、合同入口、目标项目 pin、已确认决定及来源、
  技能来源的核验记录与缺口、完整依赖身份和原证据位置。目标还没有 Issue 时写「待建票」，不编造编号；
  形成 Issue 之前不开始实现。本机路径映射只是导航辅助，缺失或冲突时核实，不猜路径、不自动 clone。
- **版本不一致**：目标按自己的 pin 执行，合法的旧 pin 不算失败，也不为交接升级。目标身份不符、受控字节漂移、
  技能来源与执行合同冲突，或执行依赖无法核验时，停止受影响的写入与验收，保留只读分析；
  没有取得的会话证据写「本次未取得证据」。
- **依赖**：真实的跨仓前置按上文「依赖身份」保留 exact `owner/repo#N`，无法核验就是阻塞，不改称关系说明。
- **不继承的职责**：下文「开放 Issue 清扫」与「本机清扫」只针对会话所在的仓库。工作区会话不清扫其他项目的 Issue、
  标签或 worktree。
- **缺席与恢复**：工作区不可用时，项目直接从自己的合同与 tracker 继续。恢复后回源重读当前状态，
  不把旧快照补写成当前事实。

## 开放 Issue 清扫

调度会话的第二项职责。每次被唤醒时，以及一批 Issue 派单完成之后，清扫一次开放 Issue。
清扫只做判定与派单，不实现任何 Issue。

**枚举**：一次 `gitea.issue.list --state open`（#222）。它分页取全、排除 pull request、
不带正文，每条给 `number`/`title`/`state`/`labels`，够直接做查重比对；正文按号用
`gitea.issue.read` 取。读到 `REQUEST_DENIED` 是本机 broker 操作表陈旧，两台重装后重跑，
不要往权限方向查。

**入口标签**：新建的 Issue 由 `gitea.issue.create` 在创建的同一次写入里带上入口标签，取值是
`needs-analysis` 或 `triage/needs-triage`。更早立的 Issue 可能一个标签都没有；清扫遇到时用
`gitea.issue.labels.set --number N --lifecycle needs-analysis` 补写。

**逐条判定表**，固定六列，一条 open Issue 一行：

| # | 标题 | 归属仓 | 重复于 | 判定 | 下一步 |
|---|---|---|---|---|---|
| N | 一句话 | 平台仓 / 项目仓 | - | 可派单 | 派单 |
| N | 一句话 | 项目仓 | #M | 重复 | 关闭，并注明保留哪一条 |
| N | 一句话 | 平台仓 | - | 阻塞于 #M | 前置合并后再派 |
| N | 一句话 | 平台仓 | - | 待裁决 | 进入下面的汇总 |

判定只有这四种取值。**「先放着」不是判定**——它正是让开放 Issue 堆积起来的那个动作。

**需裁决项汇总**，一行一条，固定写三段：

```text
需裁决（n 条）
- #N <一句话问题> —— 选项 A：<后果> / 选项 B：<后果>；不裁决的后果：<一句话>
```

人裁决之前不要替它选一个默认值，也不要把待裁决的 Issue 派出去。

### 调度恢复与核收

正常唤醒、恢复、收报或准备派单时，原调度对照本批派单记录，只补查已派发但缺回报的已知项，
包括开放列表里看不到的已关闭 Issue。无需定时扫描或重开历史任务。

1. 按下文「送达与归档」核对来源与交付身份。重复报告只核收一次。不得因收到回报自动批准、派新任务或重做已完成的动作。
2. 在授权内对照派单与交接、执行会话最后可靠状态、合同、Issue、PR、实际合并版本、对应 CI 和终态。
   原执行会话中断或已归档时也按此补查。区分仍在执行、阻塞、已合并待收尾和已收尾缺报告。
3. 向人说明版本、证据来源、剩余风险和下一步，分列主动送达、调度补查与未核实项。未找到报告不能断定从未发送，
   补查也不能算主动送达。合并不能证明安装、部署或验收。证据不足或互相矛盾时保留缺口，停下受影响的动作。

## 本机清扫（每周，维护层）

调度会话的第三项职责：每周一次，清扫平台仓本机残留的 worktree 与本地分支。先 broker
`git.fetch.main`，再跑只读的 `codex/tools/aigitea-cleanup-merged.sh <checkout> --branches`
看计划；计划只会列出已并入 `main`、干净且不活跃的对象。逐个对照开放 Issue 与正在运行的会话，
别的会话正在用的 worktree 不动，然后请人执行同一命令加 `--apply`，再读回 `git worktree list`
与 `git branch`。`--remote-branches` 给出远端 `change/*` 旧分支清单，删除远端分支由人执行。

## Issue 会话的状态

用会话标题让状态一眼可见：

```
#N slug · 待启动 → 进行中 → 待提交PR → 待合并 → 收尾 → 归档
```

## approved 之后默认自主推进

确认点 1 通过后，直到确认点 2 之前不再增加询问：读证据与判级、补齐合同文档、合同内实现与本地原子
commit、测试与普通修复、必需的更宽闸门、判级投影。确认点 2 通过后同样不再询问 push、唯一最终 PR
与 PR CI 修复。只有合同/启动确认不授权 push 或建 PR。例外是开发阶段：route 卡 `confirm: 1` 时 `approved` 同时授权本 Issue exact 分支的 push 与唯一最终 PR，见下方「确认点 2」节。ticket、测试命令、commit、CI 重试都不是确认点；合同里已定的选择不再重问。

逐票执行与固定候选使用 [共享执行适配](../aisoft-platform/references/execution-adapter.md)：
保留 provider 默认，Txx 是唯一合同，开始前记录 BASE；Matt 候选先本地提交再审同一 HEAD，
最后另以 change_base 核对整批。局部 complete 不能替代合同验收与平台最终 cross-provider 审查。

治理文件由获批 complex 合同的独立受控步骤应用，commit 后 STOP。fresh run 重读批准合同、治理 diff、
当前规则及 exact worktree/owner/HEAD 后继续；原批准持续有效，不重复询问启动。
新增 helper 的接口文档不等于运行可用，缺实现/实际证据不得写 PASS。

## 只在这些情况暂停

- 合同冲突，或实现必须扩范围
- 破坏性迁移
- 新的安全/权限/架构决策
- 任何直接生产动作
- 外部依赖缺失：凭据、服务、权限
- 验证不可靠：环境不可达、结果不可复现
- 同一根因连续三次失败
- 交叉审查第 3 轮仍 FAIL（剩余发现交负责人裁决，见路由表「审查节奏」）

宿主弹出的 sandbox/网络授权是执行许可，不算新决策。暂停时报告真实 blocker 并等人，不自行决定。
受调度的执行会话遇到上述阻塞或无法完成确定性收尾时，及时按下文「送达与归档」向原调度报告影响、已做处理和恢复条件。
普通失败在合同内自行修复。收尾未完成时只能报告进展或阻塞，不能发最终报告。

## 确认点 1：合同/启动

triage、判级与路由要求的 semantic docs 完整（生产阶段的 small 也要 plan，未声明阶段按生产，#486）、`aisoft classify N` 的「文档预检」为 OK 后，输出 exact Issue 合同并询问是否开始实现。预检不是 OK 就按它给的补齐办法补文档，不进入确认点 1。
确认后只把映射 summary 的 `status` 改为 `approved`（spec、plan 不再带 `status`，#408）；它只授权合同内实现、测试和修复，不授权提交 PR、merge 或 deploy。开发阶段 route 卡 `confirm: 1` 时它另外授权本 Issue exact 分支的 push 与唯一最终 PR，仍不授权 merge 或 deploy。

候选里固定带一行路由，取自 summary 的 `route:`（查 `aisoft-platform` 技能的 `references/route-policy.md` 得出），
同时展示显式 `route_provider`；旧卡执行时重新解析而不猜 provider。最终 skills 必须是展开后的具体技能：

```text
路由: <process> · <tier>/<effort> · <method> · verify <verify> · review <review> · skills <skills>
```

人可以改任何一格；改了就把哪一格、为什么写进 summary 的 `override_reason`，再把 summary 改为 `approved`。

涉及调度回报时，在已有确认点一并明确合法执行者（含接手者）、原调度目标、允许的消息类别和对应回读范围。
跨会话任务书、交接地址和工具可用性都不能代替负责人的直接授权。

票声明了独立业务验收（Summary 顶层 `acceptance`）时，候选里另列判据文件和要批准的动作、范围、上限与期限，由负责人在本确认点另签一条批准记录。
聊天里的同意启动开发，不能代替这条签名。约定见 [独立业务验收](../aisoft-platform/references/independent-acceptance.md)。

只在 summary 绑定了 `roles` 时，在路由行下面加两行：

```text
角色: 出方案 <provider> · 审方案 <provider|none> · 实现 <provider> · 审代码 <provider|none>
方案审查: <审查方 型号/推理强度 · 第 N 轮 · PASS/FAIL；未解决的发现逐条列出；未绑定写「未绑定」>
```

绑定角色的 complex 在批准前审方案，最多两轮；未解决的发现由负责人在同一确认点裁决。负责人在此首次指派或更换
审方案方，先完成审查再更新候选。small 的审方案方填 `none`，「方案审查」填「未绑定」。改实现方时同步更新
`route_provider` 与 `roles.implementer`，按新 provider 重算路由，差异写入 `override_reason`。

## 确认点 2：准备提交最终 PR

**开发阶段跳过本节**：route 卡 `confirm: 1`（`change_control: development`，首次生产发布前）时没有确认点 2。
绑定了审代码方时，审代码在 `aisoft open-pr` 之前完成，结论写进 verification，并按「交叉审查」行格式写进 PR 通知。
未绑定时开发阶段不做逐票代码审查，由阶段审查覆盖（路由表「审查节奏」）。
本地验证完成、`aisoft classify --verify N` 读回 `projected` 后直接 `aisoft open-pr`，把下面候选的字段写进给人的
PR 通知（不问「是否提交」），然后停在 `READY_FOR_REVIEW` 等人合并。其余规则照旧适用。

本地验证完成后进入 `AWAITING_PR_CONFIRMATION`；在人确认之前不 push、不建 PR。
只给出一份候选，必须输出 branch、真实验证、判级和未执行项；
平台仓 complex 或绑定了审代码方的 Issue 要列出审查结论。绑定时，「交叉审查」行的审查方取 `roles.code_reviewer`，
由未参与实现的另一方提供者对候选 head 只读审查（见 `03` §「交叉审核」）。

```text
🟠 准备提交最终 PR —— #N <标题>
Branch: change/N-<slug>
变更: <一句话>
验证: <真实结果；未运行写 NOT RUN>
判级: <classification read-back>
交叉审查: <平台仓 complex 或绑定了审代码方：实现方、审查方、审查的 head、PASS/FAIL、记录核对结论与最终 head；其它写“不适用”>
未执行: <install、credential、protection apply、deploy 等>

请确认提交唯一最终 PR。确认后可继续当前合同内的 PR CI 修复；required CI 全绿后停在
READY_FOR_REVIEW，等待你人工审核并合并。部署不在本次授权内。
```

候选文本不得包含自动合并 marker。授权绑定 exact Issue 与 branch，不绑定确认时 SHA；部署不在本次授权内。
PR 在 required CI 全绿后停在 `READY_FOR_REVIEW` 等人 merge。

`判级` 一行是**合并前的最后一道自查**，必须填 `aisoft classify --verify N`
的真实读回，不是印象；用 exact Issue 编号，不用 `--range`。**不是 `projected` 就不要进入待合并**——合并把 Issue 转成 closed，
判级投影的窗口随之永久关闭，之后没有任何工具会补写 `type/*` 与 `complexity/*`（#167）。
读到 `projection-missing` 或 `projection-mismatch` 就修复合同内的投影（回去跑 `--apply`）并重新读回；读到 `broker-operation-missing` 就是本机 broker
操作表陈旧，两台重装后重跑，不要往权限方向查；其它不可读结果作为 blocker 报告。`projection-window-closed` 是遗漏的证据，不是补写或覆盖的许可。未接入平台的项目跳过这一行。

## 独立业务验收（票有声明时）

Summary 顶层声明了 `acceptance` 的票都走本节，不管有没有确认点 2，开发阶段也一样。每一步都用命令的真实读回：

1. 最终 PR 的必需 CI 通过、停在 `READY_FOR_REVIEW` 之后，先读 `aisoft acceptance show N`。
2. 开始独立验收运行之前跑 `aisoft acceptance ready N`，退出 0 才开始。
3. 负责人决定之前跑 `aisoft acceptance result N` 看签收条件。这时还没有接受，报 `DECISION_MISSING` 是正常的，也不放行合并。
4. 负责人签了接受以后、合并之前再跑一次 `aisoft acceptance result N`，退出 0 才请负责人合并，并提醒用普通合并提交合入。

其他退出码按输出的原因码说明缺什么、由谁补，停在原处。不为补验收记录修改候选。
约定见 [独立业务验收](../aisoft-platform/references/independent-acceptance.md)。

## 收尾（人确认已合并后执行）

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
   声明了独立业务验收的票，在第 3 步 dry-run 之前先读 `aisoft acceptance show N`。
3. 终态标签先 **dry-run**：接入平台的项目跑 `aisoft complete --project <id> --range <range>`，验证逐 Issue 判定计划。未接入的项目确认 `Closes #N` 已把 Issue 关掉。同时对本 Issue 跑一次 `aisoft classify --verify N`（**用编号，不用 `--range`**）：报 `projection-window-closed` 说明合并前那一步漏了，如实记录并按 `03` §11 处置，**不补写、不加 override**。

   念计划前先读第一行 `{"selector":"range",…}`：`commits` 是这个 range 实际覆盖的 merge，
   逐 Issue 行的 `commit` 是产出它的那条。**核对它就是第 1 步认定的那个 merge**；
   不是就说明范围瞄错了，重跑之前不要往下走。`origin/main~N` 在工具启动那一刻求值，
   不是在你 fetch 那一刻——`#167` 收尾时它就静默指向了别人刚合并的 Issue（#175）。
4. 合并已提供终态 mutation 权限；验证计划瞄准第 1 步的 exact merge 后直接加 `--apply`，
   **并且用计划回给的 `pinned` 编号，不再传 `--range`**：
   `aisoft complete --project <id> --apply <pinned>`。
   人点头与你敲 `--apply` 之间 `origin/main` 还会移动，同一个 `--range` 第二次解析可以
   落到另一个 Issue 上；Issue 编号不会移动。**终态判定取自文档与 manifest**：summary 的
   `required_docs` 含不含 `verification`，以及该项目在 `gitea-governance.json` 里的
   `deployment_lifecycle`——只有 `application-deploy`（合并即部署）会让计划显示 `skip
   requires-deployment` 去等一次必然到来的部署，`none` 与缺省的 `application-deploy-selective`
   都当场到 `completed`（#192）。两个条件都由工具读取，不要自己判断该写 `completed` 还是
   `deployed`；计划里出现你不认识的 `reason` 时读 `detail`，它写着依据，绝不推断已部署。
   声明了独立业务验收的 Issue，`aisoft complete` 会另外核对本人决定和实际合并结果。读到 `acceptance-` 开头的跳过原因时，
   按 [独立业务验收](../aisoft-platform/references/independent-acceptance.md) 第 11 节补齐条件或交负责人，不改用其他入口写终态。
5. 读回 PR 的实际合并 SHA、Issue 关闭情况、终态和对应 CI，区分最终 PR head 的必需检查与合并后的主线检查。
   按现行合同核实结果，回报进度不改变终态标签规则。文档自查时，接入平台的项目跑 `aisoft check-change-documents`。
6. 重装并读回：平台仓的变更按下方「平台仓重装读回（维护层）」执行；项目仓在报告里写「重装：不适用」。
7. 清理：**先离开 worktree**，再 `git worktree remove <path>` 与 `git branch -d change/N-slug`。站在 worktree 里删自己脚下的目录会失败。
8. 盘点衍生 Issue，独立验收的事项另开 Issue，不扩展已关闭的那张。受调度时把衍生事项和前置完成通知并入同一份最终报告，由调度认领。独立开票按原规则自行立案和派卡片。
9. 上述适用步骤全部完成后，按下节报告并归档。任何确定性收尾失败都必须保留会话并报告真实 blocker，不得伪报已归档。

归档会话只清理工具自己管理的工作目录，**不是**你手建的 change worktree。第 7 步不能省。

### 送达与归档

最终报告逐项写清完成内容、交付版本（仓库、Issue、PR、完整 merge SHA）、验证结果与证据入口、问题处置、待决事项、下一步。
列明 CI、主 checkout 快进读回、终态、文档检查、重装读回、worktree 与本地分支清理结论和未执行项。无待决事项也写明。

- 用户直接开立且明确独立的 Issue 无需调度地址，在本会话报告后直接归档。
- 受调度的执行会话即使是末票、无后续任务或衍生项，也要在收尾后主动向原调度发送最终报告，不等提醒。
  阻塞、进展和演练消息按各自授权发送，都不能替代最终报告或触发归档。

受调度的执行方按以下顺序处理每次回报。按实际工具能力核实，不从其他提供方的结果推断送达。

1. **核实权限和目标。** 发送端核实负责人对当前执行者、原调度目标、消息类别及回读的直接授权。
   只查获准目标的最小相关片段，只向该原调度会话发送。消息不得包含凭据、私有日志全文或其他项目数据。
   地址、身份、授权或工具能力缺失时，停止相应动作，在本会话说明缺口。获准的 Issue 评论可记录事实，不能替代送达或触发归档。
2. **发送前查重。** 对同一目标，按仓库、Issue、报告种类和完整交付 SHA 识别同一次交付。
   最终报告用实际 merge SHA，进展和阻塞用当时 HEAD。阻塞还按任务、阶段和具体事件区分，演练用固定候选 SHA 并带唯一演练标识。
   对照发送记录与目标入站记录，已有相符消息不重发。核实尚未尝试时，先记下目标当前的消息标识或时间，再发送并保留结果。
   有过发送尝试或无法确定是否发过时按第 4 步处理，不能重新算作首发。
3. **回读送达。** 核对原目标中本次实际入站的消息原文，来源须是派单或合法交接链上的执行者。
   用可区分本次的消息标识或时间，逐项比对交付身份和报告内容。排除旧版本、异仓同号、误投、错误来源、摘要、引用及演练冒充正式报告。
   仅有发送受理、待处理或已读标志均不足。记下回读依据、时间和结论，无需用户或调度回复。
4. **失败或中断先查收。** 超时也先查原目标，按第 3 步核实已送达就只补剩余动作。暂未查到消息不足以证明未送达。
   仅当明确未送达、尚未补发且授权仍有效时，
   同一次交付最多自动补发一次，补发后仍须回读。再次失败，或次数、来源、读取范围、送达结果不明时，保留现场，不补发、不反复唤醒。
5. **归档前复核。** 受调度会话仅在全部收尾条件满足且最终报告已核实送达后归档。否则保留会话、报告进度与恢复依据。
   已回读后中断的，恢复时不重复收尾或发信。

### 平台仓重装读回（维护层）

merge 的 diff 触及 `codex/runtime/`、`codex/config/`、`codex/tools/`、
`skills/`、`architecture/`、`sync/` 或任一 installer 时，给负责人重装的完整命令，重装是负责人的 sudo
动作，会话不代执行。重装哪台按 installer 的 `applies_to`：技能（`install-skills`、`skill-for-claude/install`）
只装在 Mac；broker 与 host-role 两台都装，VM 一律经 OrbStack 转发（命令见 `06` 的漂移核对节）；
VM 只放 Gitea、项目仓库与测试部署，不装技能。
负责人回复后会话读回：两台各跑 `codex/tools/check-installed-drift.sh`（VM 加 `--host vm`），
`aisoft-platform-readiness.sh` 只在 Mac 跑（它经 broker 读 VM，在 VM 内拒绝运行）；把读回结论写一条
Issue 评论（`gitea.issue.comment`）。都没触及就在报告里写「重装：不适用」。读回不是 PASS 就保留会话并报告
blocker；未运行写 NOT RUN。

## 衍生 Issue 与琐事例外

会话中途发现新问题，默认开新 Issue。可以顺手做的**仅限**同时满足三条：不改变外部行为、不需要独立验收标准、在本 PR 已经触碰的文件内。

一句话判据：**它需要写验收标准吗？需要就是新 Issue。** 这与平台 small 判级同源，不是新规则。

## 不变量

- 一切 Gitea 与远端 Git 访问走按项目限定的 typed 操作入口：项目来源是 `.aisoft/bin/aisoft-access`，站点来源是 host-access broker（ADR 0003）。
- 一个会话不顺手实现别的 Issue。
- 会话不在不属于自己的 change worktree 里写入；只通知或交回（#298）。
- `pushed_head` 与已核验的 SHA 比对之前，push 不算完成。
- `approved` 启动开发，不授权 merge 或部署。
- 开着的 PR 不是交付，绿色 workflow 不是部署，未运行的检查永远不是 PASS。
- 不打印凭据，不在提供者之间复制认证。

## Red Flags —— 出现这些念头说明正在偏离

- 「顺便在这个会话里把 #M 也做了」
- 「PR 开完了，我接着把下一件事做了」
- 「人说合并了，那就直接 `--apply`」
- 「判级投影回头再补」→ 窗口在合并时关闭，没有回头
- 「计划里那个编号不是我的 Issue，大概是范围多带了一个」→ 是范围瞄错了，不是多带
- 「worktree 先留着，说不定还用得上」
- 「我顺手把别人那个 worktree 变基一下，反正 main 已经前进了」→ 那是别人的证据链，通知或交回
- 「推完了，PR 建出来就行」→ 先核对返回体的 `pushed_head` 是不是你核验过的那个 SHA
- 「这个小改动不值得开 Issue」→ 它需要验收标准吗？
- 「末票没人等，或消息已受理，先归档再说」→ 受调度会话必须先核实最终报告送达，未核实就保留会话
- 「交叉审查等 PR 开了再说」→ 平台仓 complex 的审查结论是确认点 2 候选的一部分
- 「收尾技能给了菜单，我选 push 并建 PR 就行」→ 平台项目内本地 merge、`git push`、建 PR 三项都不可用；停在 `AWAITING_PR_CONFIRMATION`，见 `aisoft-platform` 的「外部技能包边界」
- 「`git.fetch.main` 取回了，本机主目录就是最新的」→ fetch 只移动远端跟踪分支，主 checkout 的 `main` 与工作树还停在合并前
- 「主目录有未提交的改动，先 stash 再快进」→ 那可能是人或别的会话的工作，停下报告

## Common Mistakes

| 做法 | 后果 |
|---|---|
| 一个会话处理多个 Issue | 分支/worktree 串台，PR 范围失控，无法单独 revert |
| 会话开在平台仓却改目标项目 | 改动落错仓库，或落进别的 change 分支 |
| PR 开完继续往下做 | 越过人的唯一交付闸门 |
| 跳过第 1 步直接 `--apply` | 未合并的 Issue 被写成终态 |
| `--apply` 仍然传 `--range` | 人点头之后 `origin/main` 又前进一次，写到别人刚合并的 Issue 上——而 `completed` 恰恰常常正是它该有的标签，所以不报错也看不出来（#175） |
| 不清理 worktree | 残留累积——本机曾同时残留三个已合并 change 的 worktree |
| 收尾不快进本机主 checkout | 新会话读到旧的 AGENTS.md 与技能；收尾工具读工作树报 `documents-unresolved`；installer 因源落后拒装 |
| 进别人的 change worktree 代劳变基或修冲突 | 冲突解决无归属，验收证据来源不可分辨，错误跟着对方的 PR 直达唯一交付闸门（#298） |
| 推送后不核对 `pushed_head` | 跳过了中途改写唯一确定性可检出的时刻，PR 带着没读过的内容进入 review |
| 只在上下文里记依赖 | 会话一压缩，顺序关系就丢了 |
| 地址丢失改按独立开票收尾，或拿 Issue 评论当回执 | 原调度可能漏收，不能据此归档 |
| 超时就重发，收到两次就派两次 | 实际可能已经送达，先查原始入站，同次回报只核收一次 |
| 靠印象填工作目录 | 会话开在错误目录，或开在根本不存在的路径上 |
| 让并行代理同时写同一个 change worktree | 单写者归属被自己打破，commit 归属与验证证据不可分辨 |

## 平台适配

- **采用 AISoft 平台的项目**（包括只用 `.aisoft/project.json`、未在平台登记的项目）：Issue/PR/push 走当前来源的 typed 操作；命名元组、AI 判级、语义文档合同见 `aisoft-platform` 技能。外部技能包边界（Matt / superpowers 在平台项目内的用法）也以它为准。
- **未接入的项目**：用该项目自己的 tracker 与 `git`/`gh` 等价物。会话模型、待合并格式与收尾步骤不变（第 6 步重装读回只适用于平台仓）。
