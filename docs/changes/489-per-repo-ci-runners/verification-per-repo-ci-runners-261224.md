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

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 一次性 YAML 与分组核对，改前 | FAIL（预期） | 缺 `concurrency`，3 项 FAIL，rc=1 |
| T01 同一核对，改后 | PASS | workflow 名、job key、事件不变；组名与 spec D6 逐字一致；同一 PR 两个提交组名相同，另一 PR 与两个主干提交各不相同，rc=0。按 `a \|\| b` 语义代入，不是 Gitea 实跑 |
| T01 `env -u GIT_EDITOR bash codex/tests/smoke.sh` | PASS | rc=0，`Ran 1039 tests in 487.169s`，末行 `Codex platform static smoke checks passed.` |
| T03 只读盘点（各仓远端引用、runner 与 Gitea 日志、上游源码） | 部分完成 | 见「T03 仓库盘点」。清单与 runner 日志一致，未发现必须先处置的跨仓冲突 |
| T03 负责人在管理页核对 | NOT RUN | 要核对的四项见「T03 仓库盘点」末尾 |
| T02 测试先行：工具不存在时运行测试 | FAIL（预期） | `bash codex/tests/test-repo-runner.sh` rc=1，原因是 `codex/tools/repo-runner.sh` 不存在 |
| T02 `bash -n codex/tools/repo-runner.sh` | PASS | rc=0 |
| T02 `shellcheck codex/tools/repo-runner.sh codex/tests/test-repo-runner.sh` | PASS | rc=0，无输出 |
| T02 `bash codex/tests/test-repo-runner.sh` | PASS | Mac 自带 bash 3.2.57，末行 `PASS: repo-runner`；Debian 容器 bash 5.2.37 加真实 `flock` 同样 rc=0 |
| T02 反向证明 | PASS | 22 处变异逐个使测试 rc=1，未改动的副本 rc=0，见「T02 反向证明」 |
| T02 在 VM 上只读运行 `status` | PASS | 两次与 `orbstack.runner.status` 对照：主进程 567、直接子进程 0、最近任务 3415 一致。当时没有任务在跑，忙时对照留到 T04 |
| T02 unit 语法，在 VM 上只读运行 `systemd-analyze verify` | PASS | 渲染后的 unit 与 slice rc=0；把执行文件改成不存在的反例 rc=1。它对写错的 `CPUQuota` 只提示忽略，所以上限仍以预检读回为准 |
| T02 `env -u GIT_EDITOR bash codex/tests/smoke.sh` | PASS | rc=0，`PASS: repo-runner` 出现在执行区，`Ran 1039 tests in 333.574s`，末行 `Codex platform static smoke checks passed.` |
| T02 的 `--apply` 在真实主机上运行 | NOT RUN | 属 T04，由负责人执行 |
| T04–T06 | NOT RUN | 尚未实施 |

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
| 注册表中的两个测试仓 | 暂定排除，待负责人确认 | 未能读取 | 匿名读取为 404，broker 没有可用凭据。11-20 以来 Gitea 日志里没有它们的访问 |
| 另一个配了平台 remote 的本地仓 | 排除 | 无 | 匿名读取为 404，本地没有取回过任何平台引用，日志无访问，仓内也没有 workflow 目录 |

- runner 日志从 2026-11-21 起有记录，领取过任务的正好是平台仓与 A 到 D。Gitea 访问日志从 2026-11-20 起有记录，
  出现过 git 访问的仓库是这五个加 E，没有别的所有者或仓库。
- Gitea 1.26.4 只取 `WORKFLOW_DIRS` 里第一个存在的目录，缺省先 `.gitea/workflows`。B、C、E 另有 `.github/workflows`，
  在本机不会触发。没有仓库使用定时触发。`app.ini` 无权限读取，缺省值是否被改过未核实。
- B 的 `runs-on` 是「仓库变量，未设时用 `ubuntu-latest`」。它近期的任务都由共用 runner 领取，与变量未设一致，但变量本身没有读到。
  B 另有两个手动 workflow 指定专用标签，且条件限定在别的 Gitea 上运行，不会匹配本机标签。

### 冲突检查

| 仓库 | 固定端口 | 固定共用目录 | `$HOME` 下的共用写目录 | 写死的 runner 路径 |
|---|---|---|---|---|
| 平台仓 | 无 | 无 | `.cache/aisoft-ci` | 无 |
| A | 无。测试库端口由系统分配 | 无。实例目录在 `$RUNNER_TEMP` | `.npm` | 无 |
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
  以前同一时刻只有一个任务，以后可能偶然撞上。D 与测试库撞上时会报端口占用而失败，重跑即可，不会静默出错。建议接受，不改业务仓。

### 负责人要核对的四项（NOT RUN）

1. 站点管理的仓库总表：除上表外，有没有开启 Actions 且含 workflow 的仓库；两个测试仓是否还在、是否需要纳入。
2. 站点管理的 runner 列表，以及用户级 runner：是否只有共用的这一个带 `ubuntu-latest` 标签。
3. 当时排队中的任务：所属仓库是否都在清单内。
4. B 的 Actions 变量：指定 runner 标签的那个变量是否确实没有设置。

全部核对完之前 AC-5 不判 PASS，T03 不记为完成，也不进入 T04。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T01 三行结果；真实取消属 AC-2，未运行 |
| AC-2 | NOT RUN | 尚未实施 |
| AC-3 | NOT RUN | 尚未实施 |
| AC-4 | PASS | `test-repo-runner.sh` 覆盖 AC-4 列出的各项，已接入 smoke 执行区，反向证明见下。全部基于假命令，不代替 T04 的现场验收 |
| AC-5 | NOT RUN | 盘点表已写成，负责人尚未核对，不能判 PASS |
| AC-6 | NOT RUN | 尚未实施 |
| AC-7 | NOT RUN | 尚未实施 |
| AC-8 | NOT RUN | 尚未实施 |
| AC-9 | NOT RUN | 尚未实施 |
| AC-10 | NOT RUN | 尚未实施 |
| AC-11 | NOT RUN | 尚未实施 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 合同-1 | Claude（合同作者） | Codex，gpt-6.3-astra / high，只读 | `3a73ddc0dcec0dbebaa51d71c2c5982ed7c546c1` | FAIL | P1 两项、P2 六项、P3 两项，全部接受，在 `edde6d33fe256cf3f14dcefb4fccd6f6cc2fc098` 修订 |
| 合同-2 | Claude（合同作者） | 同一会话 | `edde6d33fe256cf3f14dcefb4fccd6f6cc2fc098` | FAIL | 首轮的 P2、P3 与自动恢复风险判为已解决，其中 P2-3 的异常处置仍需统一。新发现 P1 两项（再次切换漏掉恢复接单、禁用前在途的领取请求）、P2 一项（异常处置前后不一致），已按建议修订，修订后的文本未再审，交负责人在确认点 1 裁决 |
| 1 | 待填写 | 待填写 | 待填写 | NOT RUN | 待填写 |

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
    }
  }
}
```
