---
issue: 489
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/489
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - ci-change
  - functional-change
depends_on: []
status: pending
branch: change/489-per-repo-ci-runners
created: 2026-12-24
updated: 2026-12-25
---

# Verification · #489 每仓 runner 与自动取消

## 基线与范围

- 基线：`origin/main` = `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119`
- 环境：开发机 Mac（14 核、48 GB）；OrbStack 上限 10 核、16 GB，三台 VM 共享；`gitea-ci` 为 Gitea 1.26.4、act_runner v1.0.7。
- 本记录负责证明的 acceptance criteria：AC-1 到 AC-11。

## 改前基线（2026-12-24 只读读回）

来源：`gitea.actions.run.read`、runner 日志、cgroup 文件。排队时间从触发（合并或回填提交）算到 run 开始。

| 观测 | 结果 |
|---|---|
| 平台仓 run 执行时间 | 233、241、248、257、271、273、313、315、347 秒 |
| 平台仓排队（21:52 之后触发的 3 次） | run 3245 为 1589 秒，run 3252 为 1687 秒，run 3253 为 1957 秒 |
| 业务仓（任务最多的一个）安静时段执行时间，13 次 | 498、520、523、543、550、569、571、573、588、589、603、611、657 秒，中位数 571 秒 |
| 同一业务仓在本机高负载时 | 949、1116、1643 秒 |
| 21:52:08 到 23:28:54 执行位占用 | 该业务仓约 85%，平台仓约 10%，其余空闲 |
| 2026-12-10 以来领取的任务 | 209 个，来自 5 个仓库：145、25、16、13、10 |
| 业务仓测试运行中的资源（23:37 起 40 秒，8 个采样） | CPU 4.7 到 6.7 核，平均约 5.6 核；匿名内存 2.4 到 2.7 GB；cgroup 合计 3.5 到 5.4 GB |
| 共用 runner 的 cgroup 内存峰值（本次开机 7 天） | 8,607,010,816 字节，含页缓存；`memory.max` 为 max，未设 CPU 上限 |
| 平台仓每个 PR 的 run 数 | #482 的 run 3241、3242 与 #480 的 run 3252、3253，均为建 PR 与回填各一次，两次都跑完 |
| `concurrency` 在本机 Gitea 的实际表现 | 另一业务仓的 run 3243 在排队时、run 3251 在执行中被同 PR 的新提交取消，结论均为 cancelled |
| 取消执行中任务的残留 | run 3251 于 23:20:26 取消，日志写到 23:24:22，下一个任务 23:24:23 才被领取 |

## 为什么现在是一个 runner（出处核对）

| 出处 | 内容 |
|---|---|
| #228 verification | `act_runner generate-config` 显示 `runner.capacity: 1` 为内置默认；当时没有配置文件 |
| #309、#457 的 spec | 把 `capacity` 列为不改项，没有给出必须共用的理由 |

## 统计口径

- 平台仓取 run 3230 到 3253；业务仓取 run 3209 到 3251。执行时间是 job 从领取到结束；排队是触发到领取。
- 触发时间取合并提交时间、PR 创建时间或回填提交时间。推送时间无法确定的 run 不计入排队样本。
- 「高负载」指 run 3244、3248、3249，期间本机多个会话在跑测试；其余成功的 run 与 run 3233（测试失败但跑完）算安静时段。
- 占用率按领取时间相减：21:52:08 到 23:28:54 共 5806 秒，业务仓五段合计 4946 秒（含取消后的残留），平台仓两段合计 584 秒，空闲 276 秒。
- 改后沿用同一口径。取消、被打断或重跑的 run 不计入执行时间，另列。

## 依据核对

| 事实 | 来源 |
|---|---|
| 仓库级 runner 只领本仓任务；仓库有自己的 runner 后仍可能使用实例级 runner | <https://docs.gitea.com/usage/actions/runner/>；Gitea v1.26.4 `models/actions/task.go` 按 `repo_id` 过滤 |
| 禁用后不再派新任务，但禁用前已在途的领取请求仍可能成功 | Gitea v1.26.4 `routers/api/actions/runner/runner.go`、`services/actions/task.go` 在分配事务之前判断一次，`models/actions/task.go` 分配时不再判断。源码推断，未在现场复现 |
| 禁用状态存在数据库里，重新上线不清除 | Gitea v1.26.4 `models/actions/runner.go` |
| `generate-runner-token --scope {owner}/{repo}` | <https://docs.gitea.com/administration/command-line/>，与本机 `--help` 一致 |
| 注册令牌可以只经标准输入传递 | act_runner v1.0.7 `internal/app/cmd/register.go`：未给 `--token` 时用 `bufio.NewReader(os.Stdin)` 读取 |
| `concurrency` 自 1.26.0 支持，服务端按事件内容求值，按仓库隔离 | <https://blog.gitea.com/release-of-1.26.0/>；v1.26.4 `services/actions/concurrency.go`、`context.go`、`models/actions/run.go` |
| `runner.file`、`cache.dir`、`host.workdir_parent` 存在；后两项留空时落在 `$HOME/.cache/actcache` 与 `$HOME/.cache/act/` | 本机 v1.0.7 `generate-config`；`internal/pkg/config/config.go` |

以上只读核对于 2026-12-24 完成，不代替 live 验收。

## 确认点 1

- 负责人 2026-12-24 23:52（+08:00）在项目线程回复「批准实施」，随后把这条消息的文字改为「批准实现」。所答的候选写明三处取舍，
  并请负责人接受「第 2 轮修订不再复审」。获批合同为 `35d6dc8a431fab9dfda39e4fd2be120414f7e63a`。
- 批准后、首票开始前对 plan 只做一处格式订正：各票「验证」字段里不是命令的词去掉反引号，因为执行工具会把反引号内容当作必测命令。
  验证内容、验收与约束没有变化。

## 确认点 2

- 负责人 2026-12-25 22:36:52（+08:00）在项目聊天原话：「#489同意推送，并提交PR」（消息 id `cmsg_01XBx4ZKP7wpjum5fhJ75idAF9MevZAYSgYeCHEL22Cptz`）。这是主要依据。
- 之前的经过：原写者会话 21:35 在项目线程问「是否同意推送 #489 的分支，并在平台仓提交它唯一的 PR？合并仍由你来点。」
  22:35 在项目聊天再问，写明「还有两件等你定，都建议同意」，第一件是「是否推送并提交 #489 的 PR？」（消息 id `cmsg_01XBx4ZKP7wpjum5fhJ75idADxBEU7Rasq3jAexbry6Dn4`）。
  负责人 22:35 答复「都建议同意」（消息 id `cmsg_01XBx4ZKP7wpjum5fhJ75idAS5bKeQ5jhtQoiApw1FTnER`）。
- 确认时的候选 head 为 `e244a62ca1d255e2bbcc85fa17d20cc7e918bfa9`，之后加了登记本节与令牌重置的记录，
  并按推送闸门的要求重建了整合主干那一段历史，文件内容不变，见「首推被拒与历史重建」。
- 授权只到推送本分支、提交唯一最终 PR 和修它的 CI，不含合并、安装和部署。
- 以上消息由原写者会话转达，本会话没有直接读到。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 一次性 YAML 与分组核对，改前 | FAIL（预期） | 缺 `concurrency`，3 项 FAIL，rc=1 |
| T01 同一核对，改后 | PASS | workflow 名、job key、事件不变；组名与 spec D6 逐字一致；同一 PR 两个提交组名相同，另一 PR 与两个主干提交各不相同，rc=0。按 `a \|\| b` 语义代入，不是 Gitea 实跑 |
| T01 `env -u GIT_EDITOR bash codex/tests/smoke.sh` | PASS | rc=0，`Ran 1039 tests in 487.169s`，末行 `Codex platform static smoke checks passed.` |
| T03 只读盘点（各仓远端引用、runner 与 Gitea 日志、上游源码） | PASS | 见「T03 仓库盘点」。清单与 runner 日志一致，未发现必须先处置的跨仓冲突 |
| T03 负责人核对 | PASS | 负责人 12-25 10:14 亲自执行只读查询，代替逐页查看管理页；四项结果见「负责人核对」 |
| T03 核对后复查各仓变化 | PASS | 只有 A 有新提交，冲突结论不变，但影响 T04 的耗时口径，见「核对之后的复查」 |
| T02 测试先行：工具不存在时运行测试 | FAIL（预期） | `bash codex/tests/test-repo-runner.sh` rc=1，原因是 `codex/tools/repo-runner.sh` 不存在 |
| T02 `bash -n codex/tools/repo-runner.sh` | PASS | rc=0 |
| T02 `shellcheck codex/tools/repo-runner.sh codex/tests/test-repo-runner.sh` | PASS | rc=0，无输出 |
| T02 `bash codex/tests/test-repo-runner.sh` | PASS | Mac 自带 bash 3.2.57，末行 `PASS: repo-runner`；Debian 容器 bash 5.2.37 加真实 `flock` 同样 rc=0 |
| T02 反向证明 | PASS | 22 处变异逐个使测试 rc=1，未改动的副本 rc=0，见「T02 反向证明」 |
| T02 在 VM 上只读运行 `status` | PASS | 两次与 `orbstack.runner.status` 对照：主进程 567、直接子进程 0、最近任务 3415 一致。当时没有任务在跑，忙时对照留到 T04 |
| T02 unit 语法，在 VM 上只读运行 `systemd-analyze verify` | PASS | 渲染后的 unit 与 slice rc=0；把执行文件改成不存在的反例 rc=1。它对写错的 `CPUQuota` 只提示忽略，所以上限仍以预检读回为准 |
| T02 `env -u GIT_EDITOR bash codex/tests/smoke.sh` | PASS | rc=0，`PASS: repo-runner` 出现在执行区，`Ran 1039 tests in 333.574s`，末行 `Codex platform static smoke checks passed.` |
| T02 的 `--apply` 在真实主机上运行 | NOT RUN | 属 T04，由负责人执行 |
| T04 切换、停用与 Global 启用（负责人执行 `--apply`，会话只读读回） | PASS | 见「T04 现场记录」「T04 跨窗口任务核对」「T04 上限与缓存读回」 |
| T04 现场回退演练 | NOT RUN | 负责人取消，见「取消回退演练」 |
| T05 `shellcheck codex/tools/repo-runner.sh codex/tests/test-repo-runner.sh`、`bash -n` | PASS | rc=0，无输出 |
| T05 `bash codex/tests/test-repo-runner.sh` | PASS | Mac 自带 bash 3.2.57 与虚拟机里的 bash 5.3.9 加真实 `flock` 都是 rc=0，末行 `PASS: repo-runner`。只用假命令，没有碰虚拟机上的服务 |
| T05 反向证明 | PASS | 12 处变异逐个使测试 rc=1，未改动的副本 rc=0，见「T05 反向证明」 |
| T05 写入主机的文件内容不变 | PASS | 配置、unit、slice、drop-in 的生成代码与上限常量和 `63604ca3` 逐字节相同，已装好的 6 个实例不用重跑 `prepare` |
| T05 在虚拟机上只读运行 `status`、不带 `--apply` 的 `start` | PASS | 列出 Global 与 6 个实例；`start` 只打印计划；`cutover` 报未知命令，rc=2 |
| T05 `start --apply` 在真实主机上运行 | NOT RUN | 没有新仓库需要专用 runner，首次使用时由负责人执行 |
| T05 残留表述复核（plan 指定的 `rg` 命令） | PASS | 命中逐条看过，见「T05 执行记录」 |
| T05 #456 评论 | PASS | 已写明新的任务目录、旧目录未清理、忙闲判断要按实例做 |
| T05 `env -u GIT_EDITOR bash codex/tests/smoke.sh`，第 1 次 | NOT RUN | 在本工作树里第 5 秒停下：主干已前进 98 个提交，installer 的落后检查拒绝。按安排要等 T06 才整合主干 |
| T05 同一命令，在单独克隆里，把 `origin/main` 固定为本分支的起点 `89565f17`，提交 `37c791ef` | FAIL（已修） | 693 秒后 rc=1：README 缺口行里的「§1.0.1」被当成手写版本号。此前各段通过，含 `PASS: repo-runner` 与 `Ran 1039 tests in 324.160s` |
| T05 修正后只跑剩下的文档守卫（smoke 第 951 行到结尾） | PASS | 末行 `Codex platform static smoke checks passed.`。不是一次完整的 smoke，完整运行由 T06 在整合主干后做 |
| T06 | 部分完成 | 见「T06 验证」与「整合主干」。PR 上与合并后的检查尚未执行 |

## T03 仓库盘点（2026-12-25 只读）

业务仓用代号。A 到 D 按「改前基线」中 2026-12-10 以来领取的任务数对应：A 为 145 个、B 为 16 个、C 为 13 个、D 为 10 个，
平台仓为 25 个。E 是注册表里有 workflow、近期没有任务的业务仓。仓名对照由会话直接告诉负责人，不写进本仓。

### 清单与取舍

| 仓库 | 结论 | 会匹配 `ubuntu-latest` 的 workflow | 依据（远端引用取回时间、最后一次推送） |
|---|---|---|---|
| 平台仓 | 纳入 | `ci.yml` | 12-24 23:52 取回；最近任务 12-24 23:58 |
| A | 纳入 | `ci.yml` | 12-24 23:58 取回；有 1 个未合并分支，同样只有 `ci.yml` |
| B | 纳入 | `ci.yml` 两个 job、`release-tag.yml`、两个手动触发的部署与发布 workflow | 12-17 取回；最后推送 12-11 |
| C | 纳入 | `ci.yml` | 12-17 22:57 取回；最后推送 12-17 22:50。用项目自带声明接入，不在注册表 |
| D | 纳入 | `ci.yml` | 12-20 11:14 取回；最后推送 12-20 11:00 |
| E | 纳入 | `ci.yml`、`deploy.yml`（推 `main` 时打包） | 12-17 取回；11-20 以来没有推送，也没有任务。不纳入的话，下一次提交会一直排队 |
| 注册表中的两个测试仓 | 排除 | 未能读取 | 负责人 12-25 答复这两个仓不用了；它们也不在开启 Actions 的仓库之列。匿名读取为 404，11-20 以来 Gitea 日志里没有它们的访问 |
| 另一个配了平台 remote 的本地仓 | 排除 | 无 | 匿名读取为 404，本地没有取回过任何平台引用，日志无访问，仓内也没有 workflow 目录 |

- runner 日志从 2026-11-21 起有记录，领取过任务的正好是平台仓与 A 到 D。Gitea 访问日志从 2026-11-20 起有记录，
  出现过 git 访问的仓库是这五个加 E，没有别的所有者或仓库。
- Gitea 1.26.4 只取 `WORKFLOW_DIRS` 里第一个存在的目录，缺省先 `.gitea/workflows`。B、C、E 另有 `.github/workflows`，
  在本机不会触发。没有仓库使用定时触发。`app.ini` 无权限读取，缺省值是否被改过未核实。
- B 的 `runs-on` 是「仓库变量，未设时用 `ubuntu-latest`」。它近期的任务都由共用 runner 领取，负责人执行的查询也确认该变量没有设置。
  B 另有两个手动 workflow 指定专用标签，且条件限定在别的 Gitea 上运行，不会匹配本机标签。

### 冲突检查

| 仓库 | 固定端口 | 固定共用目录 | `$HOME` 下的共用写目录 | 写死的 runner 路径 |
|---|---|---|---|---|
| 平台仓 | 无 | 无 | `.cache/aisoft-ci` | 无 |
| A | 无。测试库端口由系统分配 | 无。实例目录在 `$RUNNER_TEMP` | `.npm`；12-25 起另有 `.cache/<仓名>-ci`，只有本仓使用 | 无 |
| B | 无。测试库端口由系统分配 | 无。工具缓存在 `$RUNNER_TOOL_CACHE` | `.npm`、`.pub-cache`、Prisma 引擎缓存 | `PUB_CACHE: /opt/act-runner/.pub-cache` |
| C | 无 | `/tmp` 下若干固定名，只有本仓使用 | `.nuget`、`.bun`、PowerShell 缓存 | 无 |
| D | 3411；E2E 用 30000–39999 与 42000–51999，按进程号推算 | `/tmp/<仓名>-ci-uploads`、`/opt/artifacts/<仓名>`、一个长期存在的 CI 数据库 | pnpm 存储目录 | CI 不用；运维脚本把 `/opt/act-runner` 当作 `$HOME` |
| E | 3210、3212 | `/tmp/<仓名>-ci-<run 编号>.db` | `.npm`、浏览器缓存、Prisma 引擎缓存 | 无 |

- **固定端口与目录**：各仓互不重复，也不与虚拟机现有监听（80、1025、3000、4873、5432、8025）重复。同一仓库仍然一次只跑一个任务，
  所以仓内的固定目录、固定端口和 D 的 CI 数据库与现在一样安全。
- **写死的工作目录**：没有仓库写死 `/opt/act-runner/.cache/act`。B 写死的 `.pub-cache` 在 D4 下位置不变。
- **共用写目录**：表中按 workflow 用到的工具与其缺省位置列出，`/opt/act-runner` 无权限读取，实际目录没有逐个核对。两个以上仓库会写的只有 `.npm`（A、B、E）和 Prisma 引擎缓存（B、E）。npm 的缓存库说明写明支持无锁的高并发访问；
  Prisma 两仓锁定的引擎提交不同，预计落在不同的子目录，这一条是推断。
- **清理动作**：CI 路径上没有按进程名批量杀进程、写全局 git 或 npm 配置、清空共用缓存的命令。
- **工具缓存会冷启动**：上游 v1.0.7 的 `act/runner/run_context.go` 把 `RUNNER_TEMP` 与 `RUNNER_TOOL_CACHE` 都建在 `host.workdir_parent` 之下，
  所以会随实例分开。B 切换后的第一次任务要重新编译一份 PostgreSQL、重新下载命令行工具，会明显变慢并依赖外网。T04 统计耗时要排除这一次。
- **路径长度**：Unix 套接字路径最长 107 字节。A、B 把临时 PostgreSQL 的套接字放在 `$RUNNER_TEMP` 下，现在 B 的完整路径是 97 字节。
  按源码规则推算，`host.workdir_parent` 不能超过 36 字节，否则 B 的测试库起不来。T02 因此用 6 位实例编号和短目录名 `w`，B 为 105 字节、A 为 99 字节。
- **剩余的小概率冲突**：D 的 E2E 端口区间与系统临时端口段 32768–60999 重叠，A、B 的测试库又是「先问系统要端口、关闭、再启动」。
  以前同一时刻只有一个任务，以后可能偶然撞上。D 与测试库撞上时会报端口占用而失败，重跑即可，不会静默出错。
  处置：按接受处理，不改业务仓。已在项目线程向负责人写明「不同意就提出」，负责人没有提出异议；这不是明确批准。

### 负责人核对（2026-12-25）

证据来源是负责人亲自执行的一条只读查询，不是逐页查看管理页。负责人 10:07（+08:00）在项目线程答复两个测试仓不用了，
对 runner 列表与排队任务表示不清楚、请给建议，于是改用查询代替。负责人 10:14 在开发机上对 Gitea 数据库执行，
整段在 `BEGIN TRANSACTION READ ONLY` 里，不读取令牌与密码。Actions 变量只查名称含 `RUNNER` 的，会连值一起读出；这次是零行。脚本与原始结果放在仓外，本会话读过两份原文。

| 核对项 | 查询内容 | 结果 |
|---|---|---|
| 1. 仓库总表 | 启用了 Actions 单元的全部仓库，附归档状态、历史任务数与最近任务的创建时间 | 正好 6 个：平台仓与 A 到 E，都未归档。没有别的仓库，两个测试仓不在其中 |
| 2. runner 列表 | runner 表全部行，含仓库级、用户级与已删除的记录 | 只有共用的这 1 个：实例级，标签只有 `ubuntu-latest`，未禁用，10:14 在线 |
| 3. 排队任务 | 状态为等待、执行中或被阻塞的任务 | 0 个 |
| 4. B 的 runner 变量 | 仓库、用户与实例三级中名称含 `RUNNER` 的 Actions 变量 | 0 个，所以 B 使用缺省的 `ubuntu-latest` |

本会话另做的对照：

- A 到 E 最近任务的创建时间，与本地已取回的各仓 `main` 最新提交时间逐个相同到分钟，说明盘点依据的远端引用没有落后。
- 平台仓最近任务创建于 12-24 23:38，盘点表写的 23:58 是领取时间，差值是排队，两者不矛盾。
- A 最近的任务 10:07 创建，`gitea.actions.run.read` 显示 10:08:02 结束，与 10:14 查询时没有未结束任务一致。

查询是 10:14 的快照。排队任务、runner 与变量之后仍可能变化，T04 切换前要按 spec D2 重新读回。

### 核对之后的复查

盘点（12-24 23:58 取回）之后只有 A 的 `main` 前进到 12-25 10:07，其中一个 PR 改了 CI。逐项复查如下：

- **冲突检查**：workflow 文件仍只有 `ci.yml`，`runs-on` 不变，没有新增固定端口或 `/tmp` 固定目录。
  新增 `$HOME/.cache/<仓名>-ci/tree-proofs`，只有 A 写，且 D4 下 `HOME` 不变，不构成跨仓冲突。
- **对 T04 统计的影响**：A 合并后的主干提交若与 PR 上测过的内容相同，会跳过测试。10:07 那次的 `gitea.actions.run.read`
  显示测试步骤为 skipped，整个 run 32 秒，结论仍是 success。这类 run 不能计入 AC-8 的业务仓执行时间，只取完整跑了测试的 run。
- **改前基线已不可直接比较**：同一个 PR 还缩短了 A 的数据库测试，571 秒的中位数是改动之前测的。
  T03 收口时 742 秒阈值没有改，留给负责人决定，结果见「AC-8 阈值调整」。

## T04 现场记录

### 第一段：准备、注册与预检（2026-12-25 10:18，负责人执行）

- 负责人在开发机上以管理员权限运行，日志末行为「第一段完成，现有 CI 没有变化」。会话读过日志全文，其中没有令牌。
- 6 个仓库的实例都已准备并注册，`preflight` 报 `ok, 6 instances registered and limits effective`。
- 随后的 `status`：共用 runner 仍为 active、enabled，主进程 530 未变；6 个新实例均为 inactive、disabled，没有启动。

### 第二段：禁用共用 runner 并启动新实例（2026-12-25 10:55，负责人执行）

- 负责人先在 Gitea 页面禁用共用 runner，再以管理员权限运行 `stage-b.sh`。日志显示共用 runner 最后一个任务 3427 已结束，
  等待 60 秒与两次本地读数之间都没有迟到的领取，随后 6 个实例逐个启动并设为开机启动。
- 查询结果：共用 runner 为已禁用；6 个新 runner 都未禁用，最近在线时间都在 5 秒内。
- 会话在虚拟机上只读读回：各实例 cgroup 在 `actrunners.slice` 之下，`cpu.max` 为 `800000 100000`，`memory.max` 为 6442450944；
  slice 的 `cpu.max` 为 `900000 100000`，`memory.max` 为 11811160064，`cpu.weight` 为 50；`oom_kill` 均为 0，重启次数均为 0。
- 业务仓 A 的 run 3271（合并后的主干）10:55:41 触发，10:55:57 由 A 自己的 runner 领取，结论 success。它跳过了数据库测试，用时 14 秒，
  不能证明完整测试在新实例上可用，也不计入耗时样本。
- 切换前最后一次完整测试是 run 3270，由共用 runner 执行，397 秒。它在 437 秒上限写定之后才结束；若计入，四次的中位数为 366.5 秒，
  上限会放宽到 476 秒。上限仍按先写定的 437 秒，这一次只作参考。

### 第三段：停用共用 runner（2026-12-25 11:43 前，负责人执行）

- `stage-c.sh` 复核 6 个新实例在线且可接单后，停止并停用共用 runner 的服务。会话读回 `inactive`、`disabled`；6 个实例均为 active、enabled，重启次数与 `oom_kill` 均为 0。

### 切换后的 run

| run | 仓库与事件 | 领取者 | 触发 | 开始到结束 | 用时 | 结论 |
|---|---|---|---|---|---|---|
| 3271 | A，主干（跳过测试） | A 的 runner | 10:55:41 | 10:55:57–10:56:11 | 14 秒 | success |
| 3272 | A，PR，完整测试 | A 的 runner | 未取得推送时间 | 10:58:09–11:04:09 | 360 秒 | success |
| 3273 | 平台仓，PR 491 创建 | 平台仓的 runner | 10:58:50 | 10:58:54–11:04:15 | 321 秒 | success |
| 3274 | 平台仓，同一 PR 的回填提交 | 平台仓的 runner | 10:58:51（提交时间） | 11:04:15–11:08:56 | 281 秒 | success |
| 3276 | 平台仓，主干合并 | 平台仓的 runner | 12:51:52 | 12:51:56–12:57:25 | 329 秒 | success |
| 3278 | A，PR，完整测试 | A 的 runner | 未取得推送时间 | 13:22:45–13:29:03 | 378 秒 | success |
| 3279 | 平台仓，PR 493 创建 | 平台仓的 runner | 13:29:31 | 13:29:34–13:35:12 | 338 秒 | success |
| 3280 | 平台仓，同一 PR 的回填提交 | 平台仓的 runner | 13:29（提交时间） | 13:35:12–13:41:24 | 372 秒 | success |
| 3281 | A，主干（跳过测试） | A 的 runner | 未取得合并时间 | 13:30:33–13:30:48 | 15 秒 | success |
| 3283 | A，PR，完整测试 | A 的 runner | 13:38:04（提交时间） | 13:38:18–13:44:48 | 390 秒 | success |
| 3284 | A，主干（跳过测试） | A 的 runner | 17:22:44（合并提交时间） | 17:22:51–17:23:06 | 15 秒 | success |
| 3285 | 平台仓，主干合并 | 平台仓的 runner | 未取得合并时间 | 17:27:40–17:32:45 | 305 秒 | success |
| 3287 | A，PR，完整测试 | A 的 runner | 18:00:02（提交时间） | 18:00:19–18:06:16 | 357 秒 | success |
| 3288 | 平台仓，PR 创建 | 平台仓的 runner | 未取得 | 19:51:26–19:56:55 | 329 秒 | success |
| 3289 | 平台仓，同一 PR 的回填提交 | 平台仓的 runner | 未取得 | 19:56:55–20:02:42 | 347 秒 | success |
| 3290 | A，主干（跳过测试） | A 的 runner | 19:53:24（合并提交时间） | 19:53:30–19:53:46 | 16 秒 | success |
| 3292 | A，PR，完整测试 | A 的 runner | 20:01:44（提交时间） | 20:02:01–20:09:56 | 475 秒 | success |
| 3294 | A，PR，完整测试 | A 的 runner | 20:05:21（提交时间） | 20:09:56–20:17:40 | 464 秒 | success |
| 3295 | A，主干（跳过测试） | A 的 runner | 20:43:31（合并提交时间） | 20:43:34–20:43:48 | 14 秒 | success |
| 3296 | 平台仓，主干合并 | 平台仓的 runner | 20:44:12（合并提交时间） | 20:44:18–20:50:39 | 381 秒 | success |
| 3297 | A，PR，完整测试 | A 的 runner | 20:46:06（提交时间） | 20:46:26–20:53:40 | 434 秒 | success |

- **两仓重叠**：run 3272 与 3273 在 10:58:54 到 11:04:09 同时执行，领取者不同。
- **同仓不重叠**：run 3274 在 3273 结束的同一秒才开始。平台仓 `main` 上还没有 T01 的自动取消，所以两次都跑完了。
- **排队**：平台仓没有前序任务时，触发到领取为 4 秒（3273）、4 秒（3276）、3 秒（3279），三次都在 1 分钟以内。
- **重叠时的业务仓耗时**（T04 收口时，之后的见「AC-8 样本数调整」）：有效样本 2 个，都低于 437 秒。360 秒（3272，与 3273 重叠 5 分 15 秒）；390 秒（3283，与 3280 重叠 3 分 6 秒，
  只占它全程的一半）。run 3278 为 378 秒，期间平台仓没有任务，不计入。
- **不计入的重跑**：会话 17:28 请负责人重跑 run 3278 来凑第 3 个样本，没有先核对「统计口径」里「重跑的 run 不计入执行时间」。
  重跑 17:42:00 到 17:48:20，用时 380 秒，这时平台仓的 run 3285 已经结束，两者也没有重叠。发现后已向负责人更正，这次重跑不作样本。
- 表外还有 run 3269、3277、3282、3286、3291、3293：都是 A 的同一 PR 在短时间内再次推送，旧 run 被新 run 取消，结论为 cancelled。
- A 的实例内存峰值 4879 MiB，平台仓的实例 3180 MiB。B 到 E 切换后还没有任务。

### 仓外现场脚本

为减少负责人逐页核对和手工计时，会话在仓外写了一层包装脚本，由负责人以管理员权限运行。它们不在 `git_scope` 内，不随 PR 交付，
写成时没有经过另一方审查，整票审查时须一并查看。目录为开发机 `~/.local/share/aisoft-control/489/`。

| 文件 | 作用 | SHA-256 |
|---|---|---|
| `repo-runner.sh` | T02 提交 `63604ca3` 中工具的冻结副本，逐字节相同 | `b9293ca3ecf18634ed09a4920bc39e85d201d8868385bb413cf38b1774326322` |
| `check-runners.sql` | T03 的只读查询 | `35cd0a79e2ef31705fc9ec9a0defd024a428229baa6801b85b511ed41df87681` |
| `stage-a.sh` | 逐仓 `prepare`、`register`，再 `preflight` | `5bf68c9f274d2f1456ffb31ca856e6f1da133be7b78c92908957a95ab9183ac3` |
| `lib.sh` | 公共部分：只读查询 runner 与任务状态、排空等待 | `b495a992ab527cb572c10b2cc4d8b7a6d84cb38f2263a5e6de8831036990cf20` |
| `stage-b.sh` | 确认共用 runner 已在 Gitea 禁用并排空，再调用 `cutover` | `565c2d724af9242f20a584eb7992bce87ce35b487da7e0cfcd14404f5638b86e` |
| `stage-c.sh` | 确认新实例都在线且可接单，再调用 `retire-shared` | `46fd0fb395b656993fdd91bb38f3557fa7f1aa07d8d25a39bdae81de9dbe973d` |
| `stage-drill.sh` | 回退演练：依次引导页面操作并核对，调用 `rollback`、`cutover`、`retire-shared` | `d8e3bf1cfea36e9323180f90cfd1f50b6fb5a1bdbc09ae93ac9539f435d64c66` |
| `stage-global.sh` | 把停用的共用 runner 改成只带 `global` 标签并启动，页面启用由负责人操作 | `4f415d7668acde415fdbe1c4157622189f8e8b21a8d8a68a716d5ee938cf631c` |

- 禁用状态、任务是否结束、有没有迟到的领取，由脚本以只读事务查询 Gitea 数据库判断，代替负责人在页面上核对；禁用与启用仍由负责人在页面上操作。
- `stage-b.sh` 与 `stage-c.sh` 在本机临时数据库和假的工具命令上测了七种情况：未禁用、有任务在跑后结束、迟到领取、等待期间被重新启用、
  少一个新实例在线、正常停用、共用 runner 未禁用。首轮有三种因脚本自身的变量书写错误而停下，不算通过；修正后七种全部重跑，结果符合预期。
  以上是写成时的模拟测试，那时没有连过真实的 Gitea 数据库，列名取自 v1.26.4 源码。
  之后两个脚本在现场各运行一次，第二段的 `action_task` 与 `action_runner` 查询对真实数据库执行过，结果见上。
- 日志只留下每个脚本最后一次运行的输出。`stage-global.sh` 现存的是 17:27 第二次运行（只核对），13:27 首次运行的输出已被覆盖，
  首次的依据是会话当时的读回与虚拟机上的服务日志、drop-in 文件时间。
- 注册完成后重置各仓注册令牌一事，T06 审查时没有执行记录。负责人 12-25 晚上逐仓重置，6 个都已完成，见「注册令牌重置」。
- `stage-drill.sh` 只在临时数据库与假命令上测过，从未在现场运行。回退演练取消后，会话已从开发机删除这个文件，上表保留它的校验值。

### 注册令牌重置（2026-12-25 晚）

负责人在各仓的 runner 设置页重置。会话 22:37:31（+08:00）只读查看 Gitea 服务日志，6 个仓库各有一条 `reset_registration_token` 的 POST 请求，都返回 200：

| 仓库 | 时间 |
|---|---|
| 平台仓 | 22:34:01 |
| C | 22:34:25 |
| D | 22:35:04 |
| E | 22:35:10 |
| B | 22:37:07 |
| A | 22:37:24 |

- 代号按「T03 仓库盘点」的任务数重新对过一次。
- 22:37:32 运行 `repo-runner.sh status`：7 个服务都在运行、已设开机启动，重启与 OOM 都是 0。22:33 到 22:37:42 各 runner 服务没有新日志，也就没有报错。
- 只看了请求记录与返回码，没有读取令牌，也没有拿旧令牌试过注册。

## AC-8 阈值调整（2026-12-25）

- 负责人 10:19（+08:00）在项目线程回复「同意」，所答问题是「是否同意把 #489 里〔业务仓 A〕的耗时上限，改为按提速后的新基线乘 1.3 重算」（仓名已匿名化）。
  spec 的 AC-8 据此改写，倍数 1.3、至少 3 次与其余条件不变。
- 提速后、切换前的样本共 3 次，都完整跑了测试：run 3260 为 329 秒，run 3262 为 336 秒，run 3268 为 410 秒。中位数 336 秒，上限为其 1.3 倍，即 437 秒。
  三次相差约 25%，样本少、波动大，切换后的结论要连同样本一起看。
- 不计入的 run：3259 被取消；3263 跳过测试（32 秒）；3261 为 3168 秒，期间开发机合盖休眠
  （系统电源日志 08:40:56 进入休眠，之后只有短暂唤醒，run 到 09:29:54 才结束）。

## AC-8 样本数调整（2026-12-25）

- 负责人 18:26（+08:00）在项目线程回复：「同意把 #489 的这条验收从“至少 3 次”改为“先按 2 次通过，第 3 次之后补记」。spec 的 AC-8 据此改写。
- 依据：上限比的是中位数。已有样本 360 与 390 秒，第 3 个样本无论多少，三者的中位数都在 360 到 390 秒之间，低于 437 秒，结论不会改变。
- 两个样本偏少，其中 3283 只有一半时间与平台任务重叠。三个以上重任务同时跑的情形没有测过。
- 第 3 次在两仓下次自然重叠时补记，人为重跑不算。合并前没有等到的话，写进 #489 的 Issue 评论。

**补记（12-25 晚，第 3 次已等到）**。数字由原写者会话提供，本会话用 `gitea.actions.run.read` 逐个读回核对，并对照了虚拟机上的领取日志：

| run | 用时 | 与平台仓的重叠 |
|---|---|---|
| 3272 | 360 秒 | 3273，5 分 15 秒 |
| 3283 | 390 秒 | 3280，3 分 6 秒 |
| 3292 | 475 秒 | 3289，41 秒 |
| 3297 | 434 秒 | 3296，4 分 13 秒 |

- 只取前三次，中位数 390 秒；四次都算，中位数 412 秒。两种算法都不超过 437 秒，AC-8 仍为 PASS，补记完成。3292 单次超过了 437 秒，合同比的是中位数。
- 不计入但要一起看：没有重叠的完整测试，3278 为 378 秒，3287 为 357 秒，3294 为 464 秒。3294 期间平台仓没有任务，同样比切换前的 336 秒中位数慢很多，
  所以 20 点以后的变慢不能归因于两仓同时跑。
- 变慢的原因**没有查清**。虚拟机与开发机共用 CPU，那段时间开发机上有几个会话在跑测试，其中包括本会话：20:06 到 20:09 的反向证明、容器测试与单测，20:45:49 到 21:03:42 的完整 smoke。
  业务仓的 PR 内容也不同。没有做过隔离对照。
- 平台仓 3288、3289、3296 为 329、347、381 秒。虚拟机全部 runner 的 `oom_kill` 在 20:54 仍为 0。

## 取消回退演练（2026-12-25）

- 负责人 12:51（+08:00）在项目线程回复：「我不需要回退。如果有问题就解决。请按每个项目独立的 runner」。
  spec 的 AC-9 与异常处置据此改写：不做现场回退演练，出现问题就地修复。
- 因此没有现场证据证明 `rollback` 可用，它只有测试覆盖。旧的共用 runner 的目录、注册文件与 unit 仍按合同保留。
- 12:51 读回：共用 runner 为 inactive、disabled；6 个实例均为 active、enabled，重启次数与 `oom_kill` 均为 0。演练脚本没有运行过，状态没有被改动。

## 追加 Global runner（2026-12-25）

- 负责人 13:03（+08:00）在项目线程回复：「我希望是一步到位。目前六个仓库配置专用的 runner，但是保留一个 Global 的 runner 用于新建仓库，
  但是没有配置专有 runner」。会话此前给出的做法是改 6 个仓库的标签；核对后改用只改 Global 标签的做法（spec D2a），并在线程里向负责人说明。
- 依据：Gitea v1.26.4 `models/actions/runner.go` 的 `CanMatchLabels` 要求任务标签全部命中；act_runner v1.0.7 `daemon.go` 以配置文件的
  `runner.labels` 覆盖注册时的标签，并在启动时上报。
- `stage-global.sh` 在临时数据库与假命令上测过五种情况：正常、重复运行、未禁用、配置内容与预期不同、启动后标签没有更新。后三种都停下且不启用 Global。

- 负责人 13:27 运行 `stage-global.sh`。会话读回：服务 active、enabled，启动日志为 `labels updated to: [global:host]`，
  cgroup 为 `/actrunners.slice/act_runner.service`，`cpu.max` 为 `800000 100000`，`memory.max` 为 6442450944。
  命令结束时它在 Gitea 里仍为禁用，页面启用待负责人确认。
- 13:06 到 13:19 之间开发机曾弹出内存不足提示，负责人关闭部分程序后恢复。那段时间没有 CI 任务在跑，触发的程序没有查明；
  虚拟机内 `oom_kill` 一直为 0，slice 内存峰值 7581 MiB。

- 负责人在页面启用后于 17:27 再次运行同一命令。末行为「Global runner 已启动，也已启用，全部完成」，列表中 7 个 runner 都是可接单，
  最近在线时间都在 5 秒内，作用域依次为全平台与 6 个仓库。命令只核对，没有重复修改配置。

## T04 跨窗口任务核对（AC-9）

切换有两个时刻可能丢任务或打断任务：10:55 禁用共用 runner 并启动新实例，11:42:57 停止共用服务。

| run | 与窗口的关系 | 领取者 | 核对结果 |
|---|---|---|---|
| 3268 | 第一个窗口之前 | 共用 runner | 10:45:52 结束，success |
| 3269 | 第一个窗口之前 | 没有被领取 | 同一 PR 的新提交取代了它，结论为 cancelled，不是丢失 |
| 3270 | 共用 runner 的最后一个任务（3427） | 共用 runner | 10:52:30 结束。job 日志有 359 项测试全过、测试凭据已写、`no residue under RUNNER_TEMP`、`Job succeeded`，是真跑完 |
| 3271 | 禁用之后触发 | A 的 runner | 新实例启动的同一秒领取，等了 16 秒，success |
| 3272、3273、3274 | 两个窗口之间 | 各仓自己的 runner | 都是 success，日志有完整的结束标记 |
| 3275 | 停止共用服务后 1 秒 | A 的 runner | 11:42:58 领取，success |

- run 编号从 3265 到 3285 连续，每一个都查到了归属和结论，没有缺号，也没有停在排队中的。
- 共用 runner 在 3427 之后到 11:42:57 停止之间没有领取过任务。停止时它的日志有一行「cancelled in progress jobs during shutdown」，
  当时没有任务可以取消，所以没有 run 受影响。
- 顺序：Gitea 侧禁用、最后任务结束、再等 60 秒、间隔 30 秒两次本地读数，然后才启动实例；停共用服务前又做了两次读数。证据是第二、三段的日志。
- 开机启动：17:43 读回，启用的只有 6 个实例与 Global 的 `act_runner.service`。没有真的重启虚拟机验证。

## T04 上限与缓存读回（17:43）

- slice 为 `900000 100000`、11811160064、权重 50；7 个服务都在 `actrunners.slice` 之下，各为 `800000 100000`、6442450944。
- 两次重叠运行之后，slice 与各服务的 `oom`、`oom_kill` 都是 0，重启次数都是 0。内存峰值：slice 7581 MiB，A 5226 MiB，平台仓 3225 MiB。
- 共用缓存：切换后只有 A 写过 `.npm`，平台仓只写 `.cache/aisoft-ci`，因此还没有出现过两个仓库同时写同一缓存的情形。
  重叠之后的各次 run 都通过，抽查的 job 日志里没有缓存损坏的报错（日志经 broker 读取会截掉中段）。B 到 E 切换后仍没有任务，这一项对它们没有证据。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T01 三行结果；真实取消属 AC-2，未运行 |
| AC-2 | NOT RUN | 尚未实施 |
| AC-3 | NOT RUN | 尚未实施 |
| AC-4 | PASS | `test-repo-runner.sh` 覆盖 AC-4 列出的各项，已接入 smoke 执行区。T02 的反向证明对应切换前的版本，T05 精简后重做，见「T05 反向证明」。T06 按审查补了三类漏测，见「T06 反向证明」。全部基于假命令。第 2 轮指出的两处漏测（P2-1、P2-2）已补，未再审 |
| AC-5 | PASS | 盘点表逐仓写明各项；负责人执行的只读查询与清单一致；没有未处置的跨仓冲突，D 的偶发端口冲突按接受处理。见「负责人核对」与「核对之后的复查」 |
| AC-6 | PASS | 共用 runner 先禁用并停用，再改为只带 `global` 后启用；7 个 runner 都在线可接单。3272 与 3273 在不同 runner 上重叠，3273 与 3274 同仓先后执行。B 到 E 切换后没有任务，没有领取记录 |
| AC-7 | PASS | 见「T04 上限与缓存读回」 |
| AC-8 | PASS | 平台仓没有前序任务时排队 4、4、3 秒。重叠时的业务仓耗时 360、390、475、434 秒，中位数 412 秒（只取前三次为 390 秒），上限 437 秒。第 3 次已补记，晚间变慢的原因未查清，见「AC-8 样本数调整」 |
| AC-9 | PASS | 见「T04 跨窗口任务核对」。没有做现场回退，`rollback` 只有测试覆盖；开机启动由 unit 状态证明，没有重启虚拟机 |
| AC-10 | PASS | `01` §4、§4.1、§4.5 与重建清单，`06` §1.0.1、§1.0.2 与踩坑 25、35、36、37，README 两行缺口，#456 评论。T06 按审查重写了排空、换标签、改上限与重建 Global 的步骤。换标签、撤掉、重建 Global 与退回共用 runner 都只写了步骤，没有现场演练。第 2 轮指出的切换顺序与命令块问题（P1-1、P2-3）已改，未再审 |
| AC-11 | 文档检查与判级读回 PASS；整票审查 PASS **由负责人豁免，没有取得** | `check-change-documents` 与 `classify --verify` 见「整合主干」与「第 3 次核对的发现」。审查三次结论都是 FAIL，第 3 次之后的修改没有经过另一方审查，见「整票审查的豁免」 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 合同-1 | Claude（合同作者） | Codex，gpt-6.3-astra / high，只读 | `3a73ddc0dcec0dbebaa51d71c2c5982ed7c546c1` | FAIL | P1 两项、P2 六项、P3 两项，全部接受，在 `edde6d33fe256cf3f14dcefb4fccd6f6cc2fc098` 修订 |
| 合同-2 | Claude（合同作者） | 同一会话 | `edde6d33fe256cf3f14dcefb4fccd6f6cc2fc098` | FAIL | 首轮的 P2、P3 与自动恢复风险判为已解决，其中 P2-3 的异常处置仍需统一。新发现 P1 两项（再次切换漏掉恢复接单、禁用前在途的领取请求）、P2 一项（异常处置前后不一致），已按建议修订，修订后的文本未再审，交负责人在确认点 1 裁决 |
| 代码-1 | Claude（claude-opus-5-6） | Codex，gpt-6.3-astra / high，只读，Herdr 终端 `t1qm`，KEY `489-整票` | `8c25ed72fbc5820f86cc18f6d84d70fd875a920f` | FAIL | P1 两项、P2 七项、P3 两项，核实后全部成立，处置见「T06 执行记录」 |
| 代码-2 | Claude（claude-opus-5-6） | 同一会话 | `2388671029266248cee79cd876ee5761d5f7bc41` | FAIL | 第 1 轮 11 条里 8 条已解决、3 条部分解决。仍有 P1 一项、P2 三项、P3 一项，核实后全部成立。受审之后已修改，见「第 2 轮发现的处置」；修改后的版本由代码-3 核对 |
| 代码-3（限定核对） | Claude（claude-opus-5-6） | 同一会话 | `d2630c0bef48e22b549f73d0877c591fdb4b7c04`（BASE 为主干 `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`） | FAIL | 只看第 2 轮的五条修改与整合差异。五条里四条已解决、一条部分解决；整合核对无误。新发现 P2 四项，核实后全部成立，见「第 3 次核对的发现」。按约定停下交负责人裁决，没有再加一轮。之后已修改，见同一节，修改后的版本没有再审，由负责人豁免 |

### 整票审查的豁免

- 三次结论都是 FAIL：代码-1、代码-2 审整张票，代码-3 只核对第 2 轮的修改与整合差异。**没有任何一次是 PASS。**
- 第 3 次指出的四项 P2 与自查出的同类问题已经修改，修改后的版本**没有经过另一方审查**，只有本会话自己的测试与反向证明。
- 负责人 2026-12-25 21:28（+08:00）在项目聊天答复「#489无需再审；批准#492」（消息 id `cmsg_01XBx4ZKP7wpjum5fhJ75idAW3aZa2exVWkHR3VkG95aiy`）。他答复的问题写明：第 3 次核对没有通过，剩下的是小问题；
  不再审的话，合同要求的整票审查通过要由他豁免。以上由原写者会话转达，本会话没有直接读到这条消息。
- 豁免只针对 AC-11 里的整票审查 PASS。文档检查与判级读回照常取证。

## T06 执行记录

- 接手会话读回型号 claude-opus-5-6、推理强度 high，与路由卡一致。开始回执在整合主干之前取得，ticket_base 为 `8c25ed72fbc5820f86cc18f6d84d70fd875a920f`。
- 使用技能：issue-session-flow（读仓内原文）、receiving-code-review；按 executing-plans、verification-before-completion 的要求逐项核对（两者未单独加载）。
- 仓外七个现场脚本重新计算 SHA-256，与「仓外现场脚本」的登记一致。

### 第 1 轮审查的处置

| 发现 | 处置 |
|---|---|
| P1-1 排空漏核服务实例，第二次读数不核对任务终态 | `status` 输出 `invocation`；`01` §4.1 第 4 步改为两次都核对任务编号、已结束、仍禁用与服务实例，写明 `last_task=none` 时怎么核对 |
| P1-2 换标签期间同一仓库可能同时跑两个任务 | `01` §4.5 新增「换标签」，加、撤专用 runner 都走它：先等已有 run 结束，再合并 PR，其余分支整合后才恢复推送 |
| P2-1 已设开机启动的实例核对失败时，误报没有设 | 改为输出实际状态，补已启用、读不到、启用命令失败三种用例 |
| P2-2 不完整的 `.runner` 也算已注册 | 核对编号、UUID、凭据、属主与权限（字段取自 act_runner v1.0.7 `registration.go`）。Gitea 是否仍接受它，本地文件看不出来；`start` 新启动实例时会核对，实例早已在运行时只看得到以前的声明（第 2 轮 P2-2）；手册写明撤掉时删除 `.runner` |
| P2-3 日志读不到、或有查不到的进程时，仍报没有残留 | 降为 `evidence-unreadable`；已经看到的步骤进程与残留照常报告，不因日志读不到而隐藏 |
| P2-4 先跑 `prepare` 会让新上限作用到正在跑的 job | `01` §4.1 分开写：只改启动配置的先 `prepare`；改 unit 或 slice 的先排空 |
| P2-5 重建 Global 的步骤不全，且会把令牌打到终端 | `01` §4.5 新增完整步骤，令牌只走管道。只核对过命令语法，没有实际执行 |
| P2-6 verification 出现一次业务仓名称 | 已匿名化。此前的提交里仍有这个词，不改写历史 |
| P2-7 查询范围与测试描述不准确 | 更正记录。已执行的 SQL 不改，否则与登记的校验值对不上 |
| P3-1 README 缺口行不准确 | 已分开写明模板与手册各缺什么 |
| P3-2 令牌重置无记录、日志被覆盖、内存单位 | 令牌重置当时标为未核实，交负责人确认，后来已完成，见「注册令牌重置」；写明日志覆盖；单位改为 MiB |

### 第 2 轮发现的处置

两轮审查用完后先停下汇报。原写者会话答复：五条都在合同范围内，现在全部修掉，修法以简单为准；是否做第 3 次审查由它去问负责人，
得到同意之前不派。以下修改在脚本提交 `09c36aed63a3ba64edd60c55814140ecdf263839` 与随后的文档提交里。

第 3 次核对的依据：合同写的是最多两轮。总控按项目记忆转述，负责人 2026-12-24 对总控页的答复「原则上全部同意」包含
「两轮后剩下的问题有明确改法时，先让 Codex 只核对这几处，过了继续，还不过再找他」。这不是负责人对 #489 的新答复；
原写者会话 12-25 转达时说明已告诉负责人这个问题不用再答。核对只看这五条修改与整合差异，不重审整票，结论见「交叉审查」。

| 发现 | 核实 | 处置 |
|---|---|---|
| P1-1 换标签时仍可能同仓并发 | 成立 | `01` §4.5 分成「先准备」与「再切换」：暂停推送、手动触发与重跑，等两种标签的 run 都结束，确认原 runner 上没有残留，然后才 `start`、换标签、恢复。撤掉时同样先静下来、停掉原 runner，再换标签 |
| P2-1 先改权限、后核对文件身份 | 成立，在测试副本上复现：目标文件由 640 变成 600 | 先核对是本用户的普通文件，再读内容或改权限；悬空的符号链接也拒绝。用例断言目标文件仍是 640 |
| P2-2 `start` 依据以前的声明 | 成立，在测试副本上复现 | 实例早已在运行时，输出写明接受记录是服务启动时的、现在没有核对、请到页面核对（只在读得到首次状态时成立，第 3 次核对的 P2-1 补上了这一处）。原来没有启用的，重跑仍会设开机启动：上次可能在启动与启用之间中断，补完它最不意外。不读 Gitea 数据库 |
| P2-3 命令块前一步失败后一步仍执行 | 成立 | 每个多步命令块包进失败即停的子 shell；撤掉时读回 `inactive`、`disabled` 才删凭据；Global 注册失败或属主、权限不对时不启动 |
| P3-1 撤掉的 runner 仍出现在 `status` 里 | 成立 | 撤掉步骤一并删除 drop-in 目录并 `daemon-reload`，写明重新接入从 `prepare` 开始 |

### 第 3 次核对的发现

四项都核实成立。原写者会话答复：改动在合同范围内，现在就改，并要求把 `start`、`register` 与 `01` §4.5 从头自查一遍；
是否对完整候选再审一次由负责人决定；他随后答复不再审，见「整票审查的豁免」。以下修改在脚本提交 `baff2ad798baf2a773acc9dbd9b6cfa7528b0b2e` 与随后的文档提交里，**没有经过另一方审查**。

| 发现 | 处置 |
|---|---|
| P2-1 `start` 第一次读服务状态失败、随后恢复时，会把早已在运行的实例说成刚启动并已被接受（在测试副本上复现） | 第一次读不到状态就停下，不启动也不启用；只有服务实例 ID 变了才说刚启动。上一轮改脚本时本会话想到过这种情形，误判为可以忽略，也没有报告 |
| P2-2 收尾没写恢复定时触发 | 第 1 步记下原来开着的触发方式，切换与撤掉的收尾都逐一恢复。现有六仓没有定时触发（T03 盘点） |
| P2-3 撤掉时删整个 drop-in 目录 | 先查目录里有没有别的文件，有就在停服务之前停下；只删 `10-repository.conf`，再 `rmdir`。虚拟机上六个目录现在都只有这一个文件 |
| P2-4 第 2 轮后那次读回写成「结果相同」 | 已更正 |
| 范围外旁注：旧进程在运行时重建 Global，新注册不会替换它 | 命令块先核对 `act_runner.service` 没有在运行，否则停下 |

自查另外改了这些，都是同类问题：

- `register` 在 `.runner` 丢失而服务仍在运行，或状态读不到时拒绝：与重建 Global 同理，再注册一个不会替换旧进程。
- 撤掉前核对编号与仓库对得上。原来编号抄错时，命令会对一个不存在的实例报告撤掉成功。
- 重建 Global 前核对五个文件齐全，缺 `actrunners.slice` 时原来不会报错，只是没有合计上限。
- `01` 写明：unit 或 slice 改过而未应用时，`prepare` 要先排空；`start` 报错后怎么重来或放弃；三种拒绝码各自怎么处理。

审查方还指出，限定核对不能代替整合之后对完整候选的审查。整票审查的两轮都在整合之前，结论都是 FAIL。这一项由负责人豁免，不是已经满足。

| Command / check | Result | Evidence |
|---|---|---|
| 新用例在改脚本之前运行 | FAIL（预期） | 服务在运行时仍再次注册，rc=1 |
| `bash codex/tests/test-repo-runner.sh`、`shellcheck` | PASS | bash 3.2 与容器里的 bash 5.2 都是 rc=0；ShellCheck 无输出 |
| 反向证明 | PASS | 5 处变异逐个 rc=1，未改动的副本 rc=0：读不到状态仍继续；总是或从不说刚启动（各一次）；在运行中的服务旁注册；读不到状态时仍注册 |
| `01` §4.5 的 4 个命令块，从手册原文抽出运行 | PASS | 31 种情形都符合预期，用真实的临时目录核对删了什么、留了什么。脚本在仓外 `t06-doc-blocks.py`，SHA-256 `c1e104efda03ea19769ac5549d17810bb74c4a94b2bace01344a5c1977b69469`。没有在真实主机上执行 |
| `env -u GIT_EDITOR bash codex/tests/smoke.sh`，在 `ce5f370a79241acbc08f08da36007ec732183800` 上完整运行 | PASS | rc=0，1070 秒，`PASS: repo-runner` 出现在执行区，`unit tests: 1537 of 1537 ran and passed, name by name`，末行 `Codex platform static smoke checks passed.`。之后的提交只改合同 AC-11 的豁免说明与记录 |
| `codex/tools/aisoft check-change-documents`、`classify --verify 489`，登记豁免之后 | PASS | gap=0；读回 `projected`（platform、complex） |

### T06 候选范围包（整合主干之前）

第一次（第 2 轮发现修改之前）：

整合主干后路由表会换，`review-candidate` 与 `prepare-ticket --resume` 会因摘要不符被拒，所以在整合前运行一次：
`codex/tools/aisoft review-candidate 489 T06 --head e8bfbdaec05ec1212bb5898aa36b77b59d5cb69f`，rc=0，`mechanical_checks` 为 PASS。

- 整票范围 `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119` 到该 head：33 个提交、12 个文件，都在 `git_scope` 内；差异摘要 `d73143f36f8e5a3451ed9b3b890aa79c9cd79034387c9a9d0ba2ba9a86f22d37`。
- 本票范围 `8c25ed72fbc5820f86cc18f6d84d70fd875a920f` 到该 head：4 个提交、8 个文件；差异摘要 `9df16847c5f0287cf160641640aaabe144ac7b3bc80e7d92c3578e8c69040f20`。
- 工作树没有遗漏的改动。路由表摘要 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，与开始回执一致。
  包摘要 `5fb9d43161d1a3415edd4dd62634befcef4e0416b996cd9bbd707e097389c112`，原文在仓外 `t06-review-candidate.json`。

第二次（五条发现修改之后，以这一次为准）：`--head 924845f285f4a914523cf7d638e9a86b7636a567`，rc=0，`mechanical_checks` 为 PASS。

- 整票范围 36 个提交、12 个文件，差异摘要 `2395e5c95ec6f24f69cf12dc8ff013f268f879b4cb28ed1ea064b26ad1d2bc55`；本票范围 7 个提交、8 个文件，差异摘要 `b510a8cb046eb7c5e4e817b37c25cbe1115f7b9c976939d4a625d7ac1faeaac6`。
- 工作树没有遗漏的改动，路由表摘要与开始回执一致。包摘要 `3bf26400fb08dba208e19d5bf3135f7ecd69eb84c66f3e0d632105a11ad9b1be`，原文在仓外 `t06-review-candidate-2.json`。

两次都适用：

- 它只证明范围完整，不是审查结论（输出为 `NOT REVIEWED`）；审查结论以「交叉审查」表为准。登记本段的提交在受检 head 之后，只改本文件。
- T06 未完成：AC-2、AC-3 是 NOT RUN，不写完成回执。

### 整合主干（2026-12-25）

- 合并提交 `96e0fc150e83de75297eb386a49809e569ace649`，两个父提交为 `9b26b15b6abfa274666f1081040aa7203d06712e` 与主干 `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`（带来 #478、#483、#485、#486）。
- 两边都改过的文件有四个。`README.md`、`codex/tests/smoke.sh` 自动合并；`06` 的来历表与 `docs/governance/review-evidence-index.md` 各有一处冲突，
  都是两边在同一位置追加了行，主干的行在前、本票的在后，内容没有改动。
- 按行核对本票改过的 12 个文件：两边新增与删除的行都落实，没有多出或缺少的行。踩坑编号没有撞，主干没有新增踩坑。
- 相对主干只差本票的 12 个文件，都在 `git_scope` 内。`usage/`、`skills/`、`templates/` 与主干逐字节相同，没有动使用包。

| Command / check | Result | Evidence |
|---|---|---|
| `env -u GIT_EDITOR bash codex/tests/smoke.sh`，在合并提交上完整运行 | PASS | rc=0，1073 秒，`PASS: repo-runner` 出现在执行区，`unit tests: 1537 of 1537 ran and passed, name by name`，末行 `Codex platform static smoke checks passed.`。之后的提交只改 `01` 的一句实测量级与本目录、证据索引的记录 |
| `codex/tools/aisoft check-change-documents` | PASS | 226 个变更目录，gap=0 |
| `codex/tools/aisoft classify 489`、`--apply 489`、`--verify 489` | PASS | 文档预检 OK；标签原本就对，`--apply` 为 no-op；`--verify` 读回 `projected`（platform、complex） |

#### 首推被拒与历史重建（2026-12-25 22:38）

首推返回 `MERGE_CONFLICT`，没有推上任何内容。闸门会重算历史里每个整合合并，只接受没有冲突、没有额外内容的合并；
原合并提交手工解决过两处冲突，所以通不过，在后面追加提交也补不了。整合当时没有用闸门核对这一点，是本会话的疏漏。

分支当时还没有推送过，`06` §1.0 允许在本地重放。做法如下，主干仍是 `28bd8b8fee6cb2a3f4b3018842e77925db2b5ace`，没有带入新的主干内容：

1. 从 `9b26b15b6abfa274666f1081040aa7203d06712e` 起，把两个冲突文件退回合并基（`30632233a41d6e1014aa07ae5ebd5ef7435977fd`）。
2. 对同一个主干做无冲突合并（`d99c74bfebe8b22051f8329b6988d9db8de53e0c`）。
3. 原样加回两个文件，再依次重放后面 6 个提交。

每一对提交的文件树哈希都相同，所以在旧提交上取得的测试与审查结论对应同样的文件内容。本文件其它地方写的是旧提交号，对照如下：

| 旧提交 | 内容相同的新提交 |
|---|---|
| `96e0fc150e83de75297eb386a49809e569ace649` | `2d2942dbbe3686a4669fe9600279d68fdd4e6095` |
| `d2630c0bef48e22b549f73d0877c591fdb4b7c04` | `0ef630513830ef0b17464e78f298faf74ff6c684` |
| `7e85afb31be24d397f84bad54bffd86525f9479c` | `5fd562aea9ea849ff49e38982774225661d558a4` |
| `baff2ad798baf2a773acc9dbd9b6cfa7528b0b2e` | `5eddb33ee7993f84fee79dea555d05d43ad473f2` |
| `ce5f370a79241acbc08f08da36007ec732183800` | `aa8c190930094017d213af8c8c789723a7cc68bc` |
| `e244a62ca1d255e2bbcc85fa17d20cc7e918bfa9` | `56fec475b979ee9be810dea7f7e2579b7134ed8f` |
| `270093ef0166074aad480c7ef9f8462dd57ab51e` | `14bce85d6f9025ce0c121067677893f9aa2cf983` |

- 用已安装的闸门代码离线核对：旧 head 复现 `MERGE_CONFLICT`，新 head 通过，核对 46 个提交。
- 旧历史打包存在仓外 `pre-rebuild-270093ef.bundle`，SHA-256 `01070c794bfbf1f4d09c4701cd8f5c08c2054cefa0ce79b99aa0f6cb321eb1b2`。

### T06 验证

| Command / check | Result | Evidence |
|---|---|---|
| 新用例在改脚本之前运行 | FAIL（预期） | 缺编号的 `.runner` 被当作已注册，rc=1 |
| `bash codex/tests/test-repo-runner.sh`，脚本提交 `7efea6e3bcf580e3332b25ec79e1b92be604b4f8` | PASS | Mac 自带 bash 3.2 rc=0，末行 `PASS: repo-runner`；`ubuntu:24.04` 容器（bash 5.2、真实 `flock`）同样 rc=0 |
| `shellcheck codex/tools/repo-runner.sh codex/tests/test-repo-runner.sh` | PASS | rc=0，无输出 |
| 引用到 `01`、`06`、README 的 17 个单测文件 | PASS | 首次运行 571 项里 1 项失败：`01` 新增的命令写了站点主机名，被站点值守卫拦下；改用 `$(hostname)` 后 571 项全过 |
| `python3 -B codex/tests/check-project-leak.py`、smoke 第 951 行到结尾的文档守卫 | PASS | 均为 rc=0。完整 smoke 在整合主干后运行 |
| T06 反向证明 | PASS | 12 处变异逐个使测试 rc=1，未改动的副本 rc=0，见下 |
| 第 2 轮修改：新用例在改脚本之前运行 | FAIL（预期） | `refused a link but changed its target`，rc=1 |
| 第 2 轮修改：`bash codex/tests/test-repo-runner.sh`、`shellcheck` | PASS | 脚本提交 `09c36aed63a3ba64edd60c55814140ecdf263839`。bash 3.2 与容器里的 bash 5.2 都是 rc=0；ShellCheck 无输出 |
| 第 2 轮修改：反向证明 | PASS | 7 处变异逐个 rc=1，未改动的副本 rc=0，见下 |
| `01` §4.5 的 4 个命令块，用假命令各注入一次失败 | PASS | 从手册原文抽出执行，18 种情形都符合预期：失败之后的步骤没有执行，占位符没替换时什么都不做，令牌不出现在输出与参数里。脚本在仓外 `t06-doc-blocks-1.py`（当时的文件名没有 `-1`），SHA-256 `3528fffb9cde4073e376b3463a439ed4a3d84513c31028d15f1b66f082c8d675`。没有在真实主机上执行 |
| 第 2 轮修改：虚拟机上只读运行 `status`，间隔 30 秒两次 | PASS | 7 个服务都在运行、已设开机启动，`invocation` 两次相同，重启与 OOM 都是 0。原文在仓外 `t06-vm-status-R3.txt`，SHA-256 `695b65660b4eda191eed9118be0a32a8cdf2ccf22d653d1f5702d03824671ff7` |
| 在虚拟机上只读运行新的 `status`，两次 | PASS | 7 个服务都有 `invocation` 且两次相同；空闲的 6 个为 `no-direct-child`，正在跑 CI 的平台仓实例为 `step-running`，没有误报 `evidence-unreadable`。第 2 轮之后又间隔 30 秒读了两次，各服务的 `invocation` 不变；忙碌的实例第一次 1 个（平台仓）、第二次 2 个（平台仓与业务仓 A，后者新领到任务），原文在仓外 `t06-vm-status-R2.txt`，SHA-256 `2a8ab884e42367d3c6382db5fcc87237baae7a658052577c41e2651d2979a317` |
| `register`、`preflight`、`start` 的 `--apply` 在真实主机上运行 | NOT RUN | 本票不授权写虚拟机。新加的 `.runner` 核对没有对 6 份真实文件跑过 |
| `01` 撤掉专用 runner、重建 Global 的命令在真实主机上运行 | NOT RUN | 只有上面的假命令验证，并在虚拟机上确认 `env -C` 可用 |

### T06 反向证明

| 改坏的地方 | 变红的用例 |
|---|---|
| 不核对完整性；编号只看类型；凭据与 UUID 可为空（各一次） | 缺编号、UUID 或凭据时应拒绝 `registration-incomplete` |
| 不核对属主与权限；只漏掉权限（各一次） | 权限 644 时应拒绝 `registration-exposed` |
| 重跑 `register` 时不修复权限 | 应改回 600 并通过 |
| 日志读不到仍报安静；忽略查不到的 PID；日志读不到时隐藏残留（各一次） | `status` 应分别报 `evidence-unreadable`、`evidence-unreadable`、`residual-process` |
| 一律说没有设开机启动；不输出服务实例；忽略启用失败（各一次） | 对应输出与返回码的断言 |

另有一处变异（去掉「必须是普通文件」）没有变红：符号链接自身的权限不会是 600，权限核对已经覆盖它。这个多余的条件已从脚本里去掉。

第 2 轮修改之后，这个条件重新加回：现在先核对文件身份、再改权限，它不再多余。对应的变异：

| 改坏的地方 | 变红的用例 |
|---|---|
| 改权限之前不核对；把符号链接当作普通文件（各一次） | 拒绝之后目标文件应仍是 640 |
| 漏掉悬空的符号链接 | 不应经由链接注册 |
| 读内容之前不核对；只漏掉权限（各一次） | 权限 644 时应拒绝 `registration-exposed` |
| 把以前的接受记录说成刚刚的 | 应输出「早已在运行」 |
| 重跑时不补设开机启动 | 应为 enabled |

## T05 执行记录

- 文档提交 `4df994b0`，脚本与测试提交 `37c791ef`，两者分开。会话元数据读回型号 claude-opus-5-6、推理强度 xhigh，比路由卡的 high 高一档。
- 脚本从 733 行减到 529 行。去掉 `cutover`、`retire-shared`、`rollback`、`--drained`、`--accepting` 与清单文件，新增 `start --repo`，
  `preflight` 改为核对单个仓库。`preflight` 的这一处改动合同没有逐字写明，依据是批量操作已不存在，spec D7 已同步。
- 实现时自定：`start` 的核对没有通过时，实例留着运行、不设开机启动、不停它。它可能已经领到任务，强停会把任务记成假绿（#459）。
- `rg` 命中的处理：现行合同句都已改写；保留的是 `act_runner.service`（Global 的服务名）、各 runner 的 `capacity: 1`、
  `orbstack.runner.status` 只看得到 Global 的说明，以及踩坑 25、29、35 与来历表里的历史叙述。
- `skills/gitea-platform-ops`、`12`、`13` 提到 act_runner 的地方不涉及共用或专用，没有改。

### T05 反向证明

| 改坏的地方 | 变红的用例 |
|---|---|
| `start` 不核对准备、不核对注册（各一次） | 应拒绝 `not-prepared`、`not-registered` |
| `start` 不看资源上限、不等 Gitea 接受、不核对名称（各一次） | 应返回非零并报 `not-ready` |
| 核对没通过时停掉实例；核对之前就设开机启动 | 实例应仍在运行；不应出现 `systemctl enable` |
| 不带 `--apply` 也执行；去掉文件锁 | 只应出计划；并发执行应报 `locked` |
| 已在运行时重新启动；从不设开机启动 | 重复执行不应再启动；成功后应为 enabled |
| `preflight` 不核对注册 | 应拒绝 `not-registered` |

## T04 执行记录

- 写操作全部由负责人以管理员权限执行，会话只读虚拟机与 Gitea，并维护 spec 与 verification。
- 收口时会话元数据读回型号 claude-opus-5-6、推理强度 xhigh，比路由卡的 high 高一档。
- 使用技能：issue-session-flow，以及按 executing-plans、verification-before-completion 的要求逐项核对（两者未单独加载）。

## T03 执行记录

- 盘点提交 `f9cd903f49ab03072f1d02326300627adaaa86fb`，核对与复查提交 `b2ea51f5448c8fc7cbc4e73a0a90458f08125afd`。两者之间夹着 T02 的两个提交，
  所以回执的 base 到 head 范围包含 T02 的改动。T03 自己只改了 verification 与 plan。
- 会话读回型号 claude-opus-5-6、推理强度 high（盘点时读取），与路由卡一致。

## T02 执行记录

- 提交 `63604ca30132979b8f46abd02c49db721e0ac20e`：新增 `codex/tools/repo-runner.sh`、`codex/tests/test-repo-runner.sh`，接入 smoke 的语法、ShellCheck 与执行区。
  会话元数据读回型号 claude-opus-5-6、推理强度 high，与路由卡一致。使用技能：executing-plans、test-driven-development、verification-before-completion。
- 实现时自定的几处，合同没有写明：
  - 实例编号取仓库名（转小写）SHA-256 的前 6 位，任务目录叫 `w`，原因见上面的「路径长度」。Gitea 上显示的 runner 名为「仓名-编号」。
  - 仓库与实例的绑定写在 `act_runner@<编号>.service.d/10-repository.conf`，所有人可读。`/opt/act-runner` 不对其他用户开放，`status` 靠它列出实例。
  - `/opt/act-runner` 下的写入都以 `gitea-runner` 身份进行，避免 root 跟随任务留下的符号链接。
  - 有实例在运行或已启用、却不在清单里时，预检、切换、停用与回退都拒绝执行。
  - 共用服务已停用时，`cutover` 跳过排空核对，供以后新增仓库使用。
  - 停服务之后再读一次最近任务，与停之前不同就报错，提示到 Gitea 核对那次 run。
- `.runner` 里没有仓库作用域，脚本只能核对名称、地址与标签。作用域由领取令牌时的参数决定，切换前仍要由负责人在各仓 runner 页核对。

### T02 反向证明

对工具副本逐处改坏，再运行同一套测试。plan 要求的四处都在其中。

| 改坏的地方 | 变红的用例 |
|---|---|
| 残留检查（状态判定、停服务前的核对，各一次） | `status` 残留进程；`cutover` 遇残留应拒绝 |
| 步骤进程检查（状态判定、停服务前的核对，各一次） | `status` 有任务在跑；`cutover` 遇步骤进程应拒绝 |
| 两次读数比对（最近任务、第二次读数、服务实例，各一次） | 30 秒内出现迟到任务、残留或服务重启应拒绝 |
| 标签核对 | 标签不符时 `register` 应拒绝 |
| 部分失败停在原地 | 首个实例启动失败后应停下并返回非零 |
| 证据不可读时放行 | `journal` 不可读应拒绝 |
| 令牌遮盖；关闭 `bash -x` 跟踪 | 输出中不得出现假令牌 |
| 文件锁；缺省只出计划；`--drained`；`--accepting` | 并发执行、无 `--apply`、缺声明时应拒绝或不动主机 |
| 上限读回；登记声明；未列出的实例；停后再读；已有注册文件；短目录名 | 对应用例各自变红 |

## T01 执行记录

- 提交 `6499ccfd4b0e9f240576a6bed1aab7698aa7f6c5`，只改 `.gitea/workflows/ci.yml`。会话元数据读回型号 claude-opus-5-6、推理强度 xhigh，比路由卡的 high 高一档。
- 使用技能：issue-session-flow，以及按 executing-plans、verification-before-completion 的要求逐票执行和核验（两者未单独加载）。
- 治理步骤已独立提交，本会话按合同停止实施，后续由新会话重读合同、治理 diff 与规则后接手。

```aisoft-execution
{
  "change_base": "89565f1791b8bc2555d5f55c3a4e98a2ad6f0119",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 489,
          "branch": "change/489-per-repo-ci-runners",
          "owner": "local_c7447628-f352-4cdb-aeac-c62ab8b2710b",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-489-per-repo-ci-runners",
          "provider": "claude",
          "plan_path": "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6"
        },
        "ticket": "T01",
        "ticket_base": "4a02baaea54a8522cec4a7b5d0bbdc9099c2ec58",
        "raw_plan_sha256": "37650a3e2602859e96c35533bf9f6ff759cb5281b6d5f59404d9d0f61324821b",
        "scope": [
          "docs/changes/489-per-repo-ci-runners/summary-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/spec-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/verification-per-repo-ci-runners-261224.md",
          ".gitea/workflows/ci.yml",
          "codex/tools/repo-runner.sh",
          "codex/tests/test-repo-runner.sh",
          "codex/tests/smoke.sh",
          "01-基础设施-VM-Gitea-Runner.md",
          "06-运维手册与踩坑集.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/489/issue-489-c6f955b05d541539-b0967c008aba6010.md",
        "scratch": ".superpowers/sdd/issue-489-c6f955b05d541539-b0967c008aba6010",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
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
      "base": "4a02baaea54a8522cec4a7b5d0bbdc9099c2ec58",
      "head": "6499ccfd4b0e9f240576a6bed1aab7698aa7f6c5",
      "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6",
      "validation_sha256": "7f914fdd8e903097fa53f63d06def7e5434127b44706424bc726bbceb7709c98",
      "ac": {
        "AC-1": "PASS"
      },
      "checks": [
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "以 env -u GIT_EDITOR 运行，rc=0，Ran 1039 tests in 487.169s，末行 Codex platform static smoke checks passed.；运行时工作树只多出随后原样提交为 6499ccfd 的 ci.yml 改动"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 489,
          "branch": "change/489-per-repo-ci-runners",
          "owner": "822e9b5d-21bb-4250-b711-ab49c6cd5f73",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-489-per-repo-ci-runners",
          "provider": "claude",
          "plan_path": "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6"
        },
        "ticket": "T02",
        "ticket_base": "f9cd903f49ab03072f1d02326300627adaaa86fb",
        "raw_plan_sha256": "42614c530997008b734f228ad900c41e126dd2c671be862253bd8ae1fd124568",
        "scope": [
          "docs/changes/489-per-repo-ci-runners/summary-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/spec-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/verification-per-repo-ci-runners-261224.md",
          ".gitea/workflows/ci.yml",
          "codex/tools/repo-runner.sh",
          "codex/tests/test-repo-runner.sh",
          "codex/tests/smoke.sh",
          "01-基础设施-VM-Gitea-Runner.md",
          "06-运维手册与踩坑集.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/489/issue-489-f35f73435ea942b5-b0967c008aba6010.md",
        "scratch": ".superpowers/sdd/issue-489-f35f73435ea942b5-b0967c008aba6010",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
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
      "base": "f9cd903f49ab03072f1d02326300627adaaa86fb",
      "head": "63604ca30132979b8f46abd02c49db721e0ac20e",
      "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6",
      "validation_sha256": "d65e110faba4333a3722c5bf1bfe92ff07dfe7050c244cddcf665e76d0d4cb5f",
      "ac": {
        "AC-4": "PASS"
      },
      "checks": [
        {
          "command": "bash -n codex/tools/repo-runner.sh",
          "result": "PASS",
          "evidence": "rc=0"
        },
        {
          "command": "shellcheck codex/tools/repo-runner.sh codex/tests/test-repo-runner.sh",
          "result": "PASS",
          "evidence": "rc=0，无输出"
        },
        {
          "command": "bash codex/tests/test-repo-runner.sh",
          "result": "PASS",
          "evidence": "bash 3.2.57 与 bash 5.2.37 均 rc=0，末行 PASS: repo-runner；22 处变异均 rc=1"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "以 env -u GIT_EDITOR 运行，rc=0，`PASS: repo-runner` 出现在执行区，`Ran 1039 tests in 333.574s`，末行 `Codex platform static smoke checks passed.`"
        },
        {
          "command": "repo-runner.sh status（在 VM 上只读运行）",
          "result": "PASS",
          "evidence": "与 orbstack.runner.status 的主进程、直接子进程数、最近任务一致；当时没有任务在跑"
        }
      ]
    },
    "T03": {
      "start": {
        "identity": {
          "issue": 489,
          "branch": "change/489-per-repo-ci-runners",
          "owner": "822e9b5d-21bb-4250-b711-ab49c6cd5f73",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-489-per-repo-ci-runners",
          "provider": "claude",
          "plan_path": "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6"
        },
        "ticket": "T03",
        "ticket_base": "2dd3a96e8e4ce5d5c2dd8ee35d39d62cd7569b6c",
        "raw_plan_sha256": "4a0f4e3e2ff7023f2c7a7ca3f84acd464dc55967ec0d00a85b9f9865a1bcc7f2",
        "scope": [
          "docs/changes/489-per-repo-ci-runners/summary-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/spec-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/verification-per-repo-ci-runners-261224.md",
          ".gitea/workflows/ci.yml",
          "codex/tools/repo-runner.sh",
          "codex/tests/test-repo-runner.sh",
          "codex/tests/smoke.sh",
          "01-基础设施-VM-Gitea-Runner.md",
          "06-运维手册与踩坑集.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/489/issue-489-f35f73435ea942b5-b0967c008aba6010.md",
        "scratch": ".superpowers/sdd/issue-489-f35f73435ea942b5-b0967c008aba6010",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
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
      "base": "2dd3a96e8e4ce5d5c2dd8ee35d39d62cd7569b6c",
      "head": "b2ea51f5448c8fc7cbc4e73a0a90458f08125afd",
      "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6",
      "validation_sha256": "a810a3d895ca28d4eeb9974997e25182a823a592dfdce2c1eaaa25d64e212aad",
      "ac": {
        "AC-5": "PASS"
      },
      "checks": [
        {
          "command": "git grep / git ls-tree（各仓已取回的远端活动分支，两类 workflow 目录与 CI 脚本）",
          "result": "PASS",
          "evidence": "盘点表与冲突检查表；12-25 复查只有 A 前进，冲突结论不变"
        },
        {
          "command": "journalctl -u act_runner.service 与 gitea.service（VM 只读）",
          "result": "PASS",
          "evidence": "2026-11-21 以来领取过任务的正好是平台仓与 A 到 D，都在清单内"
        },
        {
          "command": "psql 只读事务查询（负责人 2026-12-25 10:14 执行，脚本与结果在仓外）",
          "result": "PASS",
          "evidence": "开启 Actions 的仓库正好 6 个；runner 只有共用的 1 个；没有名称含 RUNNER 的变量；没有未结束的任务。会话读过脚本与结果原文"
        },
        {
          "command": "gitea.actions.run.read（A 的最新 main）",
          "result": "PASS",
          "evidence": "10:07:30 到 10:08:02，测试步骤 skipped，与负责人的查询结果一致"
        }
      ]
    },
    "T04": {
      "start": {
        "identity": {
          "issue": 489,
          "branch": "change/489-per-repo-ci-runners",
          "owner": "local_c7447628-f352-4cdb-aeac-c62ab8b2710b",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-489-per-repo-ci-runners",
          "provider": "claude",
          "plan_path": "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6"
        },
        "ticket": "T04",
        "ticket_base": "8eb2db74d40819ca066f7d3519c3aa02f82bedf4",
        "raw_plan_sha256": "144decb8fe51e34d0ae64bbf40fd1fe8a03f154e528697010e998bdcb104d96a",
        "scope": [
          "docs/changes/489-per-repo-ci-runners/summary-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/spec-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/verification-per-repo-ci-runners-261224.md",
          ".gitea/workflows/ci.yml",
          "codex/tools/repo-runner.sh",
          "codex/tests/test-repo-runner.sh",
          "codex/tests/smoke.sh",
          "01-基础设施-VM-Gitea-Runner.md",
          "06-运维手册与踩坑集.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/489/issue-489-c6f955b05d541539-b0967c008aba6010.md",
        "scratch": ".superpowers/sdd/issue-489-c6f955b05d541539-b0967c008aba6010",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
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
      "base": "8eb2db74d40819ca066f7d3519c3aa02f82bedf4",
      "head": "92df79d8e4f45a012b865ed1a73f85a290eda15f",
      "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6",
      "validation_sha256": "9cd2a8df4969b683f9623b25b2133f4dc9253f73024159d167123dd5e6f2a46f",
      "ac": {
        "AC-6": "PASS",
        "AC-7": "PASS",
        "AC-8": "PASS",
        "AC-9": "PASS"
      },
      "checks": [
        {
          "command": "repo-runner.sh status 与 runner 列表查询（负责人运行现场脚本时输出，会话读日志）",
          "result": "PASS",
          "evidence": "6 个专用实例与 Global 都在线、可接单；停共用服务前两次读数一致"
        },
        {
          "command": "cgroup 与 systemctl 只读读回（会话，12-25 17:43）",
          "result": "PASS",
          "evidence": "cpu.max、memory.max、cpu.weight 与 D5 一致；oom、oom_kill 与重启次数都是 0；启用的只有 6 个实例与 act_runner.service"
        },
        {
          "command": "gitea.actions.run.read（run 3265 到 3285）",
          "result": "PASS",
          "evidence": "编号连续，领取者与起止时间见 verification；3272 与 3273、3283 与 3280 跨仓重叠，3273 与 3274 同仓先后执行"
        },
        {
          "command": "gitea.actions.job.logs.read（跨窗口与重叠的任务）",
          "result": "PASS",
          "evidence": "日志有测试通过数、无残留与 Job succeeded；没有缓存损坏的报错，日志中段被截掉"
        },
        {
          "command": "AC-8 耗时统计",
          "result": "PASS",
          "evidence": "排队 4、4、3 秒；重叠时 360、390 秒，中位数 375 秒，上限 437 秒；样本数按负责人 12-25 18:26 的决定"
        }
      ]
    },
    "T05": {
      "start": {
        "identity": {
          "issue": 489,
          "branch": "change/489-per-repo-ci-runners",
          "owner": "local_c7447628-f352-4cdb-aeac-c62ab8b2710b",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-489-per-repo-ci-runners",
          "provider": "claude",
          "plan_path": "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6"
        },
        "ticket": "T05",
        "ticket_base": "a16df55743c946f67605963f57de8be7aea1335e",
        "raw_plan_sha256": "c0a43a9cc6e3ca2d505b84cd91597af1609eab3bdc2ffc45d95bee8992f2c5d1",
        "scope": [
          "docs/changes/489-per-repo-ci-runners/summary-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/spec-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md",
          "docs/changes/489-per-repo-ci-runners/verification-per-repo-ci-runners-261224.md",
          ".gitea/workflows/ci.yml",
          "codex/tools/repo-runner.sh",
          "codex/tests/test-repo-runner.sh",
          "codex/tests/smoke.sh",
          "01-基础设施-VM-Gitea-Runner.md",
          "06-运维手册与踩坑集.md",
          "README.md",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/489/issue-489-c6f955b05d541539-b0967c008aba6010.md",
        "scratch": ".superpowers/sdd/issue-489-c6f955b05d541539-b0967c008aba6010",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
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
      "base": "a16df55743c946f67605963f57de8be7aea1335e",
      "head": "34d0801704dd39d3b3db702ee871d0dc8cc8a2e0",
      "semantic_hash": "b0967c008aba6010814d0fb40293485a0c03e627e1a24ee77c0be2bf4f692ca6",
      "validation_sha256": "7608da1cafa051abd438c5b1d623eee65b7cc10ce1c3af49071c9f83179e38bc",
      "ac": {
        "AC-10": "PASS"
      },
      "checks": [
        {
          "command": "rg -n '唯一执行位|共用执行位|capacity: 1|act_runner\\.service|orbstack\\.runner\\.status|为 Idle' 01-基础设施-VM-Gitea-Runner.md 06-运维手册与踩坑集.md README.md",
          "result": "PASS",
          "evidence": "16 处命中逐条看过：没有把共用 runner 写成现状的句子，保留项见「T05 执行记录」"
        },
        {
          "command": "bash codex/tests/test-repo-runner.sh",
          "result": "PASS",
          "evidence": "Mac 的 bash 3.2.57 与虚拟机的 bash 5.3.9 都是 rc=0；12 处变异逐个变红"
        },
        {
          "command": "gitea.issue.comment --number 456",
          "result": "PASS",
          "evidence": "评论已发出，写明任务目录与忙闲判断的变化"
        },
        {
          "command": "smoke 第 951 行到结尾的文档守卫",
          "result": "PASS",
          "evidence": "README 缺口行修正后 rc=0；完整 smoke 由 T06 在整合主干后运行"
        }
      ]
    }
  }
}
```
