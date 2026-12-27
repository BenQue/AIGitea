# 01 · 基础设施：VM / Gitea / Runner / Verdaccio / Mailpit

> 现行合同：本册记录 SCM/CI 主机（Gitea、act_runner、Verdaccio、Mailpit）的 as-built 状态与主机职责边界。as-built 表里的日期是观测时间，环境事实会漂移，执行操作前仍须实时只读核对；站点值（Gitea 地址、OrbStack 机器与运维账号、检出路径、npm registry）以 broker manifest 的 `site` 段为准，仓库与分类以 governance manifest 为准。

## 1. 拓扑与端口总表

最后一次完整 host-role 收口证据区分两台保留机器与一台已退役机器：

| Machine | 域名 / IP | 当前合同与状态 |
|----|-----------|------|
| `site.orbstack_machine` | `<machine>.orb.local` / 192.168.139.49（历史地址） | role=`scm-ci` 已配置；保留 Gitea、Runner、受控缓存/通知/CI 资源，业务 runtime/DB/代理已收口 |
| `AppServer` | AppServer.orb.local / 192.168.139.212（历史地址） | role=`appserver-test`；每个应用仍须在自己的 Issue/PR 中独立部署和验收 |
| `prod-sim` | 历史地址 192.168.139.234 | 已按 name+ID、依赖、数据和可重建 Gate 精确退役；不得再作为脚本目标 |

| 端口（SCM/CI 主机） | 收口证据 | host-role 判定 |
|------|------|----------|
| 3000 | Gitea 1.26.4 / `gitea.service` | KEEP：SCM |
| 4873 | Verdaccio / `pm2-<site.orbstack_user>.service` | KEEP：批准的 CI cache |
| 1025 / 8025 | Mailpit SMTP / Web UI | KEEP：批准的通知辅助服务 |
| 5432(loopback) | PostgreSQL 保留 `gitea` 与一个项目 CI 库；遗留 `app_test` 已备份、恢复验证并删除 | KEEP 仅限批准的 SCM/CI 数据；新业务 DB 拒绝。项目 CI 库的去留随该项目在 manifest 中的治理状态单独立案处理 |
| 3100 / 8091 | 旧试点项目 runtime/vhost 已删除，应用转至 AppServer | ABSENT；不得恢复为 `scm-ci` 业务入口 |
| 3212 | 孤儿 smoke 进程与 15 个临时 DB 已精确清理，应用 cleanup 修复已合并/部署 | ABSENT；job 必须在成功、失败和取消路径清理 |
| 8090 | 历史演示应用 runtime/vhost/DB 已备份、恢复验证并精确清理 | ABSENT；不得恢复历史演示部署 |
| 6379(loopback) | Redis 无引用/连接/数据验证通过后已卸载并清理 | ABSENT；重新引入须新合同 |

`scm-ci` 允许 checkout、build、test、package、registry/artifact publish、批准的缓存/通知
服务和只读 retention inventory；application deploy/start、业务数据库、长驻 smoke 进程在
任何 mutation 前按 host-role guard 拒绝；仅 test 的共置例外必须由受保护 profile 显式绑定
`host_role=scm-ci`、`environment=test` 与相应 capability，production 仍分离（source 能力与现场验收分开）。
端口或目录存在不等于获准，必须同时检查进程、cgroup、owner、
workflow、数据和引用。

> ⚠️ OrbStack 事实：`*.orb.local` 域名 Mac 与 VM 内都可解析；Mac 文件系统在 VM 内挂载于 `/mnt/mac`（root 可读，普通新建用户不一定可穿越）。VM 与 Mac 同生共死——Mac 睡眠 VM 即停，「常驻」要等内网平移才真正成立。
>
> 🚫 **`/mnt/mac` 读不到 macOS 隐私保护目录（`~/Documents`、`~/Desktop`、`~/Downloads`）**：这是 macOS TCC，不是 Unix 权限，`sudo` 提权同样失败（上一条的「root 可读」对这三个目录不成立）。
>
> ✅ **因此平台检出不能放在这三个目录下**：Mac 侧路径是 manifest 的 `site.platform_checkout_mac`，VM 内对应 `site.platform_checkout_vm`（经 `/mnt/mac` 挂载）。不用「给 OrbStack 授予文稿权限」来解决：那会让 VM 内进程获得整个 `~/Documents` 的读权限，且属于不进版本库、换机即复发的本机设置。

## 2. 账号体系（权限隔离的落点）

账号、PAT 和 ACL 是外部状态，每次操作前必须通过 manifest 工具或 host access broker 重新读回。
当前仓库与分类以 [governance manifest](codex/config/gitea-governance.json) 为准，本文不重复名单；
项目退出不删除原仓库或自动改变历史权限。下表的 live 是既有验收记录，不表示本次重新观测。

| 账号/角色 | 状态 | 位置 | 用途 | 关键约束 |
|------|------|------|------|----------|
| `admin` | live | Gitea | 人工 break-glass、用户/仓库引导、最终 PR merge | 所有仓库唯一的 merge identity；不用于日常 Agent Git/API |
| `ci-bot` | 账号保留、manifest 仓库 collaborator 已移除 | Gitea | 仅作历史兼容证据 | 不得用于新接入、普通项目 Git/API 或 merge |
| `aisoft-platform-manager` | live | Gitea | 跨项目读取 settings/protection/Actions，执行明确批准的 reconciliation | 不是 site admin；在 manifest 列出的仓库为 Admin，范围按 manifest 与现场 check；audit/mutation PAT 分离；不得普通 Git 或 merge |
| `<project>-agent` | 逐仓核对 | Gitea | 仅本项目 Issue/branch/commit/push/PR | 精确 Write；唯一项目绑定；不得跨项目 Write/Admin，不得 push/merge `main` |
| `git` | live | VM 系统用户 | 跑 Gitea 进程 | 不承载 Agent 或部署身份 |
| `gitea-runner` | live | VM 系统用户 | 跑 act_runner、构建/测试与制品发布 | 不持有平台 manager、项目 PAT 或生产管理员权限，不长期运行业务应用 |
| `coder` | live | VM 系统用户 | 原 analyzer/controller 运行用户；`orbstack.vm.units.read` 读它的 user 单元 | VM 执行引擎已退出（ADR 0002）；家目录旧单元、profile 与 state 由负责人清理 |
| `site.orbstack_user` / platform operator | live | VM 默认用户 | 本地平台引导与运维 | 只在 purpose-built 工具和明确批准中使用 sudo/admin credential；不作为项目 deploy identity |
| `<project>-deploy` | 每应用部署 Change target | AppServer/公司服务器 | 只操作本项目 release/runtime/data/service | 不跨项目，不复用 Gitea PAT；生产仍只运行已验证脚本且无 AI 登录 |

> 🕳️ 踩坑 #8：Gitea 1.26.4 的 bot 创建流程可能留下 `must_change_password=true`，导致 API 403。
> 当前只能通过 versioned `bootstrap-gitea-service-account.sh` 和精确 readback 处理；不得复制历史 raw
> admin API/token 命令或在 argv 中传凭据。完整边界见 [06 §1.2](06-运维手册与踩坑集.md#12-gitea-governance-manifest-与-project-agent-gate)。

## 3. Gitea（安装要点 + as-built 配置）

- 单二进制 `/usr/local/bin/gitea`（1.26.4），systemd 托管，数据 `/var/lib/gitea`，DB 用本机 PostgreSQL（`gitea` 库）。
- Actions 默认启用（1.21+）。
- 旧试点仓库已退出平台治理，仓库保留、private、默认分支 `main`；as-built **分支保护**保留不动（重新接入按 onboarding runbook 走）：
  - 禁止直接 push（对所有人生效，含 admin——一切走 PR）
  - 必须状态检查通过：context = `CI / test (pull_request)`
- 当前 canonical manifest 共定义 27 个规范标签：平台三维 20 个（十个 `type/*`、两个
  `complexity/*`、八个流程状态），加 Matt triage 维度 7 个 `triage/*`（category 2 个 + state 5 个）。
  retired 标签（如 `complexity/standard`）只报告不移除。
  准确取值与语义以 `codex/config/gitea-labels.json`（`schema_version: 2`）的 `canonical` 与
  03 §4 为准，本文不再复制枚举；`triage/*` 语义另见 `templates/docs/agents/triage-labels.md`。
  manifest 同时声明 `project_extensions.allowed_prefixes`（`area/`、`priority/`），项目本地维度
  在该前缀下自定取值，受管三维仍是封闭集合。
- 标签属于可漂移的 Gitea 外部状态，操作前必须重新同步并 GET 验证。
- taxonomy 与 runtime source 已支持当前字段；每个仓库的 live 标签集合仍须单独同步并 GET 回读，
  不得因 source 能力存在而推定为已同步。
- 共享 `ci-bot` 已退出 manifest 仓库 collaborator。新项目必须先进入
  strict governance manifest，再创建唯一 project agent，
  使用 `gitea-governance.sh check` 做只读 diff，最后以 exact repository 单次 apply；未知仓库只
  report。manager/agent/visibility/protection 任一读回失败均为 `BLOCKED_EXTERNAL`。
- visibility policy：默认 private；public allowlist 就是 governance manifest 里 `classification`
  为 `public-platform` 或 `public-test` 的仓库，以 manifest 为准，不在本文另列。内部应用即使只能在
  内网访问也保持 private；新 public 例外必须先经独立 Issue/PR 修改 manifest。
- `app.ini` 追加段（邮件，详见 [05](05-通知与多人协作.md)）：

```ini
[service]
ENABLE_NOTIFY_MAIL = true

[mailer]
ENABLED = true
PROTOCOL = smtp
SMTP_ADDR = 127.0.0.1
SMTP_PORT = 1025
FROM = "<站点名> Gitea" <gitea@<站点域名>>   # 真实值见 VM 上的 app.ini
```

## 4. act_runner（host 模式，每个仓库一个 runner）

- 二进制 `/usr/local/bin/act_runner`（1.0.7），systemd 托管，运行用户 `gitea-runner`，`HOME` 为 `/opt/act-runner`。
- 有 CI 的仓库各有一个**专用 runner**，只领本仓的任务。另有一个 **Global runner**，给还没有专用 runner 的仓库用：

  | | 专用 runner | Global runner |
  |---|---|---|
  | Gitea 里的作用域 | 单个仓库 | 全平台 |
  | 标签，即 workflow 里的 `runs-on` | `ubuntu-latest` | `global` |
  | 服务 | `act_runner@<编号>.service`，每仓一个 | `act_runner.service` |
  | 配置、注册文件 | `/opt/act-runner/instances/<编号>/` | `/opt/act-runner/` |
  | 任务工作区 | `/opt/act-runner/instances/<编号>/w/<hash>/hostexecutor` | `/opt/act-runner/.cache/act/<hash>/hostexecutor` |

  编号由仓库名算出。哪个编号是哪个仓库，看 `codex/tools/repo-runner.sh status`（命令见 §4.1「回读命令」）。
- **标签要写对**：Gitea 只把任务派给标签匹配的 runner。没有专用 runner 的仓库写 `runs-on: global`；配好专用 runner 之后
  再改成 `runs-on: ubuntu-latest`（步骤见 §4.5）。写了 `ubuntu-latest` 却没有专用 runner 的任务会一直排队（`06` 踩坑 37）。
- 每个 runner 一次只跑一个任务。不同仓库的任务可以同时跑，同一仓库的任务依次跑，用 Global runner 的仓库共用它的一个执行位。
- **不要再注册带 `ubuntu-latest` 的全平台 runner**：有专用 runner 的仓库也会把任务派给它，同一仓库就可能同时跑两个任务，
  而有的仓库在 workflow 里写了固定的端口和共用目录。
- **host 模式含义**：job 直接以 gitea-runner 身份在 VM 上执行 shell。它可以访问批准的
  构建、缓存和制品路径，但不再因此获得在本机启动 PM2/业务数据库的许可。所有 application、
  database 和 long-running smoke mutation 必须先通过固定 host-role guard；`scm-ci` 必须
  确定性拒绝。历史“构建与测试 runtime 同机”只作 legacy 证据，不再接受为新项目默认。
- 任务工作区**每个 workflow 一个哈希目录、跨 run 复用**（checkout 会清理）。
- host executor 的成功、失败和取消路径都必须断言无残留业务 PID、监听端口、临时 DB 或
  deleted cwd；历史某项目占用的 `:3212` 已清理，其 Change 只作为此门禁的回归证据。

### 4.1 时限、并发与资源上限（as-built）

**as-built（2026-12-25 切换到每仓 runner 后读回，#489；`45m` 定于 2026-12-04，#457）**：

| 项 | 当前生效值 | 来源 |
|---|---|---|
| `runner.timeout`（per-job 超时） | `45m` | 各 runner 自己的 `config.yaml` |
| `runner.capacity`（并发） | `1` | 同上 |
| `runner.shutdown_timeout` | `0s` | 内置默认，配置文件未声明 |
| 单个 runner 的上限 | `CPUQuota=800%`、`MemoryMax=6G` | 专用：unit 模板；Global：drop-in `20-global.conf` |
| 全部 runner 合计 | `CPUQuota=900%`、`MemoryMax=11G`、`CPUWeight=50` | `actrunners.slice` |

上限防止一个仓库占满整台 VM；CPU 紧张时先让给 Gitea 与数据库。两个 runner 同时用满 6G 时，先触到合计的 11G。

专用 runner 的配置、unit 模板与 slice 都由 `repo-runner.sh prepare` 写出，**不要手改**：内容和脚本不一致时，
`register`、`preflight`、`start` 都会拒绝执行。Global runner 的文件是手工维护的：

```yaml
# /opt/act-runner/config.yaml 全文；这里的 labels 覆盖注册时的标签，启动时报给 Gitea
runner:
  capacity: 1
  timeout: 45m
  labels:
    - "global:host"
```

**`act_runner.service` 的覆盖方式是 drop-in，不是 `systemctl edit --full`**。下面两段是主机上的真实状态：

```ini
# /etc/systemd/system/act_runner.service.d/10-config.conf（2026-09-05 22:46 创建）
[Service]
ExecStart=
ExecStart=/usr/local/bin/act_runner daemon -c /opt/act-runner/config.yaml
```

```ini
# /etc/systemd/system/act_runner.service.d/20-global.conf（2026-12-25 13:27 创建）
[Service]
Slice=actrunners.slice
CPUQuota=800%
MemoryMax=6G
```

base unit 的 `ExecStart` 仍是不带 `-c` 的原样，drop-in 先清空再重设——这是 systemd 覆盖单值
指令的标准写法，改回去只需删掉这个 drop-in 文件并 `daemon-reload`。

**为什么是 `45m`**：一个业务项目的全量测试步骤在 2026-12-03 已到 1019–1543s，完整 job 最长约 26 分钟；
在此前的 `20m` 下，它的 required CI 在测试全部通过后被截断，`main` 的 push run 也红了。
`45m` 约为 26 分钟的 1.7 倍，能再容纳一次约 50% 的耗时增长（同一份代码的空提交重跑也差约 9%）。
没有取到 1 小时：当时全平台只有一个执行位，更大的值只放大排队代价。改为每仓 runner 之后值没有变，
卡住的任务只影响本仓（见下文「最坏占用」）。
runner 文档所述 Gitea 侧任务超时缺省为 3h（本机未回读，见本节末），`45m` 不会先被它截断。
此前的 `20m`（#228）依据是当时全平台最长合法 run 345s。

**到点时实际发生什么（Linux host executor，act_runner v1.0.7）**：时限从领取 job 起算、覆盖整个 job；
在 Gitea 侧取消 run 走的是同一条取消路径。取消时 runner 只对当前步骤的**直接进程**发 SIGKILL；步骤虽以
`Setpgid` 自成进程组，取消时并不按组杀。runner 先回收这个直接进程，再等步骤的输出管道读完，后一步没有等待上限
（未设 `WaitDelay`），所以：

- 后代进程（测试进程、包装脚本、临时数据库等）不受取消影响，照常运行；
- 只要还有后代持有这条输出管道的写端，job 就结束不了，执行位一直被占。写端全部关闭后，runner 才把该步记为
  `this step has been cancelled: Process completed with exit code -1.`（`-1` 是被信号杀死的直接进程的退出码）。
  之后的记法按取消原因不同：时限到期时日志再记 `Job failed` 与 `context deadline exceeded`，Gitea 上 job 为失败；
  在 Gitea 侧主动取消时，runner 收到服务端的取消结果后取消同一个 job context，步骤同样只杀直接进程、同样要等输出管道，
  Gitea 可能先把 task 标成取消，runner 实际收尾在后；runner 关停的记法见下文「重启只做一次」（已观测到被记成 success）。
  关掉或重定向了输出的后代可能在 job 结束后继续存活，但不再占执行位；
- 持有写端且一直不关闭的后代（例如卡死），会让执行位一直被占。**`runner.timeout` 对这种 job 没有约束力**：
  它只截断「直接进程一死、输出管道随即关闭」的 job，对其余 job 只能等管道关闭后才给出结果。

依据是上游源码（`gitea.com/gitea/runner`，tag `v1.0.7` = `f17b6b9`，`act/container/host_environment.go`
的 `exec` 与 `act/container/util.go` 的 `getSysProcAttr`；tag `v1.0.8` 的进程树修复只覆盖 Windows）
和 live job：2026-12-03 一个业务项目的 job 13:04:32 领取，20m 应在 13:24:32 到点，测试 13:28:39 才全部通过，
teardown 13:30:27 完成，13:30:28 才记为取消。逐行引用见 #457 的 verification。#228 记录的 task 821 在当时生效的
默认 3h 下阻塞 4h19m，与这一机制相容（当时没有记录是谁持有输出管道）。

到点之后直接进程已被回收，但残留进程（通常被 reparent 到 `PID 1`）仍在该 runner 服务的 cgroup 里，执行位仍被占。
`repo-runner.sh status` 把这种情况列为 `residual-process`。
停滞检测见 `06` §1.0.1，处置见 `06` §1.0.2（按进程组清理）；修复列在 README「未实施清单」。

**一个执行位的最坏占用**：`capacity: 1` 意味着一个 job 独占它所在 runner 的执行位，
这也是**为什么工具链必须预装、不能在 job 内现装**（见 §4.3）。单个 job 的占用按它的结束方式分三档：

| job 的情形 | 执行位最多被占多久 |
|---|---|
| 在时限内结束 | 它的实际耗时，不超过 `45m` |
| 到点后仍有后代持有输出管道写端、但会自然退出或关闭输出 | `45m` ＋ 到那时为止的剩余时间（2026-12-03 实例多占约 6 分钟） |
| 到点后有后代持有输出管道写端且一直不关闭（例如卡死） | 无上界，直到人按 `06` §1.0.2 处置 |

排在后面的 job 要等「前面各 job 的剩余实际占用之和」；前面只要有一个落在第三档，就没有有限上界。
专用 runner 上只等本仓自己的 job，Global runner 上要等所有共用它的仓库。残留进程还会占用整台 VM 的 CPU、内存和端口，
所以对别的仓库也不是完全没有影响。

**CI 实测量级**（`gitea.actions.run.read`，2026-09-05，只统计 `success` run）：

| 仓库 | 样本 | 最短 | 中位 | p90 | 最长 |
|---|---|---|---|---|---|
| `admin/aisoft-platform` | 17 | 49s | 55s | — | 57s |
| 业务项目 A | 26 | 61s | 66s | 127s | 345s |
| 业务项目 B | 22 | 236s | 259s | 269s | 296s |

2026-12-03 另有一个业务项目的 required CI（#457，job 级）：两个成功的 job 17m10s、19m08s；被 `20m` 截断的三个 job
测试步骤 1246–1543s，完整 job 约 21–26 分钟。2026-12-25 切换之后（#489）：平台仓 9 个成功的 run 为 281–381s；
一个业务项目跑完整测试的 7 个 run 为 357–475s，合并后跳过测试的 run 约 15s。判断是否停滞时按该仓最近的量级，不按上表。

**回读命令**（VM 内执行，在 Mac 上加 `orb -m <site.orbstack_machine>` 前缀；脚本路径是 `<site.platform_checkout_vm>/codex/tools/repo-runner.sh`）：

```bash
# 全部 runner 的快照，不需要 sudo
bash codex/tools/repo-runner.sh status
# 配置文件；<编号> 从 status 里取
sudo cat /opt/act-runner/config.yaml                       # Global
sudo cat /opt/act-runner/instances/<编号>/config.yaml       # 专用
# 服务启动时间必须晚于配置文件的 mtime，否则新值还没有生效
sudo stat -c '%U:%G %a %y' /opt/act-runner/config.yaml
systemctl show --timestamp=us act_runner -p ActiveEnterTimestamp
```

`status` 对每个 runner 给出五种状态之一：

| `state` | 含义 |
|---|---|
| `service-not-running` | 服务没有运行 |
| `evidence-unreadable` | 证据不全，不能下结论：读不到进程或 cgroup；或者没看到别的进程，但日志读不到，或 cgroup 里有进程表查不到的 PID。隔几秒再读一次 |
| `step-running` | 有步骤进程在跑 |
| `residual-process` | 没有直接子进程，但 cgroup 里还有别的进程，多为到点或取消后的残留 |
| `no-direct-child` | 证据齐全，只剩主进程 |

broker 的 `orbstack.runner.status` 只看得到 `act_runner.service`，也就是 Global runner。它报空闲，不代表专用 runner 空闲。

**`no-direct-child` 也不能证明执行位空闲。** runner 在领取 task 之前就占住执行位，要等本地任务函数返回、结果上报完才释放；
准备 workflow、步骤之间、上报结果时都可能一个步骤进程也没有，读完之后也随时可能领到新 task。
Gitea 后台的 Idle 只按最近活动时间计算，也不能阻止下一次领取。

**停止或重启一个 runner 之前先排空**。以下在 Gitea 界面上的动作都由人执行，没有 typed 操作：

1. 打开 Site Administration → Actions → Runners，找到要停的那个 runner，记下它现在是否已禁用，再禁用它。
   它不再领新任务，已领取的 task 照常跑完；禁用期间的新任务留在队列里，不会丢。别的 runner 不受影响。
2. 在它的详情页等最新分配的 task 结束（成功、失败、取消都算），记下这个 task 的编号。不用等整个 run：还没被领取的 job 要恢复接单后才会跑。
3. 再等至少 60 秒。Gitea 1.26.4 在开始派单时检查禁用状态，分配任务时不再检查，禁用前已在途的领取请求仍可能拿到任务。
4. 间隔 30 秒跑两次 `status`，每次都先刷新详情页。两次都要同时满足：
   - 详情页最新的 task 仍是第 2 步记下的那个，状态是已结束，runner 仍是禁用；
   - `state` 是 `no-direct-child`，`invocation` 两次相同（变了说明服务重启过）；
   - `last_task` 就是那个编号。领取日志要等 runner 解析完 workflow 才打出来，对不上时先查清楚。
     `last_task=none` 表示服务这次启动以来没有领过任务，这时要核对详情页最新 task 的结束时间早于
     `systemctl show <服务> -p ActiveEnterTimestamp`，或者它从来没有分配过 task。
5. 任一项不满足就回到第 2 步重新等。排不空就保留现场，**不强停**（原因见下文「重启只做一次」）。

**禁用状态存在 Gitea 数据库里**，重启服务、重启 VM 或重新上线都不会清除，在线也不代表可以接单。
做完之后在界面上把它恢复成原来的状态，再核对它领到了任务；原本就禁用的保持禁用。

**改值与回滚**（负责人执行或批准；会话只给命令并只读回读）：

- **Global runner**：直接改 `/opt/act-runner/config.yaml`，读回确认，再按上文排空并重启一次。
- **专用 runner**：值写在 `repo-runner.sh` 里，先走 PR 改脚本，合并后按改的是哪一类执行：
  - 只改 `config.yaml` 里的值（时限、标签等）：逐个仓库重跑 `prepare --repo <owner/name> --apply`，再逐个排空并重启一次。
    runner 只在启动时读这个文件，重跑 `prepare` 不影响正在跑的 job。
  - 改 unit 模板或 slice（含全部资源上限）：**先排空，再跑 `prepare`**。这两个文件是共用的，跑第一个仓库的 `prepare`
    就会写入并 `daemon-reload`，新上限可能立即作用到正在跑的 job，调低内存可能直接杀掉它。改 unit 模板要先排空全部专用 runner；
    改 slice 还要排空 Global runner。全部排空后逐个仓库跑 `prepare`、重启、读回上限，再逐个恢复接单。
- Global runner 的上限写在 drop-in `20-global.conf`，改它同样先排空，再写文件并 `sudo systemctl daemon-reload`。

```bash
# 1. 按上面的先后改好配置并读回，排空要停的 runner
# 2. 记下当前服务实例，供重启后核对。<服务> 是 act_runner 或 act_runner@<编号>
systemctl show <服务> -p InvocationID --value
# 3. 只重启一次
sudo systemctl restart <服务>
# 4. 跑上面的回读命令，确认服务在运行、启动时间晚于配置文件
# 5. Gitea 界面把这个 runner 恢复成维护前的状态
# 6. 按下文核对跨越重启窗口的 job
```

**重启只做一次。** runner 关停时会取消正在跑的 job；act_runner v1.0.7 可能把这样被取消的 job 在 Gitea 上记成
**success**：日志末尾是 `this step has been cancelled: Process completed with exit code -1.` 紧接着 `Job succeeded`
与 `context canceled`，required CI 显示为绿，实际测试没有跑完（runner 在结果未定时本应记 failure，但实际出现过 success）。
2026-12-04 应用本节时没有先禁用 runner，又多执行了一次重启，一个业务项目的 PR job 在第 36 秒被取消并记成 success
（#457 verification）。

每次重启之后，找出被重启打断的 job。用第 2 步记下的旧实例 ID 读它领取过的最后一个 task（读系统 journal 需要
`systemd-journal`/`adm` 组或 sudo）：

```bash
journalctl _SYSTEMD_INVOCATION_ID=<旧实例 ID> --no-pager | grep -E 'task [0-9]+ repo is' | tail -1
```

读不到时，用重启前快照里的 `last_task` 和该仓 Gitea 上执行时间与重启窗口重叠的 run 交叉核对。
对这样的 run 看日志里有没有测试完成标记和正常收尾；以 `exit code -1` 后接 `Job succeeded` 收尾、或没有完成标记的，
一律当作没跑过，通知该仓重跑。
`cancelled in progress jobs during shutdown` 这条告警不带 task 号，在 `shutdown_timeout: 0s` 下空闲时也可能出现，
不能单凭它判断有没有 job 被取消。

**Gitea 侧的第二道超时**：`/etc/gitea/app.ini` 的 `[actions]` 只有 `ENABLED = true`，
没有 `[cron.cleanup_actions]` 段，因此 Gitea 1.26.4 的清理 cron 走它自己的内置默认
（调度周期与 `ZOMBIE_TASK_TIMEOUT`/`ENDLESS_TASK_TIMEOUT`）。**这些默认值本次未在本机回读**，
只确认了「没有显式配置」。是否再显式钉住 Gitea 侧这一组值（runner 侧超时失效时的第二道网）
列在 README「未实施清单」。

### 4.2 预装工具链 as-built（`/opt`，2026-09-18 实测）

runner 以 host 模式执行 job，工具链因此是**主机的持久状态**，不随 job 分发。
每个由平台安装的工具链根目录下放一份 `.aisoft-runtime-source` provenance marker，
记录 contract、版本、来源、校验值与回滚方式。

| 路径 | 内容 | 属主 | 大小 | 装于 | marker |
|---|---|---|---|---|---|
| `/opt/node24.18.0` | Node `24.18.0` + npm `11.19.0` | `root:root 755` | 213 MiB | `2026-08-07`（marker 自报，与目录 mtime `2026-08-07 22:36:37 +0800` 一致） | 有，`contract=gitea-runner-node-runtime/v1` |
| `/opt/node22` | Node `22.22.0` + npm `10.9.4` + pnpm `10.28.0` | `gitea-runner:gitea-runner` | 约 115 MiB（历史实测） | `unknown`（原目录 mtime 为 `2026-07-14`，不等于安装日期） | 有（`2026-10-02` 补齐）；来源与安装者仍为 `unknown` |
| `/opt/flutter/3.32.8` | Flutter `3.32.8` + 自举的 Dart | `gitea-runner:gitea-runner` | 见 §4.3 | 见 §4.3 | 有，`contract=gitea-runner-flutter-runtime/v1` |

`/opt/node24.18.0/.aisoft-runtime-source` 的字段形态（其余工具链沿用同一形态）：

```ini
contract=gitea-runner-node-runtime/v1
installed_at=2026-08-07
node_version=24.18.0
node_source=https://nodejs.org/dist/v24.18.0/node-v24.18.0-linux-arm64.tar.xz
node_sha256=58c9520501f6ae2b52d5b210444e24b9d0c029a58c5011b797bc1fe7105886f6
npm_version=11.19.0
npm_source=https://registry.npmjs.org/npm/-/npm-11.19.0.tgz
npm_sha1=…
npm_integrity=sha512-…
rollback=rename-or-remove-/opt/node24.18.0; system-node-and-/opt/node22-unchanged
```

系统自带 `node` 是 `/usr/bin/node` v20.20.2，与上面三个都无关，也不被平台管理。
`/opt/node22` 原先没有 marker；`2026-10-02` 核对各仓当前 main 与 runner
静态配置后保留目录并补齐 marker。当时已知有一个业务项目的
`.gitea/workflows/ci.yml` 在 job PATH 前置 `/opt/node22/bin`，其平台测试也守卫该依赖；
其余项目 workflow 使用 node24，平台 workflow 无直接 node22 引用。消费方以各项目仓的 workflow 为准。
marker 沿用 `contract=gitea-runner-node-runtime/v1` 与 key=value 形状，安装日期、安装者、
上游来源与上游包校验字段均为 `unknown`；`recorded_at=2026-10-02` 仅表示本次记录日期，
`observed_node_binary_sha256` 仅表示当前二进制 hash，不证明安装来源。
动态 profile 执行及 process Secret 环境未纳入盘点，不能把已知消费方列表当成全主机无未知依赖的证明。
真实创建、重复 no-op、精确 marker 回滚后重建均已验证；Node hash、非 marker 文件元数据与
runner 配置元数据前后一致。回滚只删除本次且内容 hash 一致的 marker，保留工具链目录。
逐仓 fixed SHA、静态读取边界与回执见
[node22 来源记录](docs/changes/311-node22-provenance/verification-node22-provenance-261002.md)。

**runner 不注入工具链环境变量**。各 runner 服务的 `Environment=PATH=` 是系统五段默认值，
`config.yaml` 没有 `runner.envs`。消费方 workflow 自己在 job 级 `env:` 里声明需要的变量并把
工具链的 `bin` 前置到 `PATH`。这样每个仓库对自己依赖哪条工具链是显式的，平台侧也不必为了
某一个仓库的需要去重启 runner。

### 4.3 Flutter SDK（按项目需求提供的 runner 能力）

Flutter 是**按项目需求提供的 runner 能力，不是平台默认工具链**：平台只保证下表的固定路径存在、对 `gitea-runner`
可读可执行；哪个项目用它、用哪个版本，由该项目自己的 workflow 声明。新的语言工具链同样按项目需求立案提供。

| 项 | 值 |
|---|---|
| 路径 | `/opt/flutter/3.32.8` |
| 版本 / revision | `3.32.8` / `edada7c56edf4a183c1735310e123c7f923584f1` |
| 随附 Dart | 由 SDK 自举，版本随 Flutter 3.32.8 固定 |
| 属主 / 权限 | `gitea-runner:gitea-runner`，`a+rX` |
| 持久 pub 缓存 | `/opt/act-runner/.pub-cache`（`gitea-runner` 属主，与既有 `.npm` 同级） |
| 安装脚本 | `codex/tools/install-runner-flutter.sh`（幂等，带只读 `--check` 与 `--repair`） |
| 实测占用 | SDK 1.1 GiB；pub 缓存 337 MiB（跑过一次项目移动端构建后） |
| 装于 | 2026-09-18，安装后 `/opt` 使用率 23% |
| marker | `/opt/flutter/3.32.8/.aisoft-runtime-source`，`contract=gitea-runner-flutter-runtime/v1` |

**为什么是 clone 而不是解压官方归档**：主机是 aarch64（`uname -m` = `aarch64`，Ubuntu 26.04），
而 Flutter 官方 Linux 归档**只发 x64**。arm64 的唯一路径是 clone tag 后让 SDK 自举 Dart，
自举要解压 `dartsdk-linux-arm64`，因此主机必须有 `unzip`（本次一并补装）。

**为什么必须预装、不能在 job 内装**：§4.1 的 `capacity: 1` ＋ per-job 超时意味着冷启动
clone 约 1 GiB 可能撞上超时，并在此期间占住本仓的执行位。

**平台合同（消费方怎么用）**：平台只保证上面两个固定路径存在、对 `gitea-runner` 可读可执行。
**runner 不注入 `PATH` 也不注入 `PUB_CACHE`**，消费方 workflow 自己声明。

`PUB_CACHE` 要**显式写**，不要依赖默认值：Dart 的默认 pub cache 是 `$HOME/.pub-cache`，
而各 runner 服务当前都把 `HOME` 设成 `/opt/act-runner`，两者恰好重合——但这是巧合，
`HOME` 一变默认路径就漂走，显式声明才稳定。

```yaml
jobs:
  mobile-verify:
    runs-on: ubuntu-latest
    env:
      PUB_CACHE: /opt/act-runner/.pub-cache
    steps:
      - uses: actions/checkout@v4
      - run: |
          export PATH=/opt/flutter/3.32.8/bin:$PATH
          flutter --version
          flutter pub get
          dart analyze --format=machine .
```

**安装与验证**：

```bash
# 只读核对现状，什么都不写
sudo bash codex/tools/install-runner-flutter.sh --check
# 安装（幂等：已装且 revision 一致时第二次执行零改动，不 clone、不自举）
sudo bash codex/tools/install-runner-flutter.sh
# 权限或 cache 被人改坏时，显式要求重做属主/权限/precache
sudo bash codex/tools/install-runner-flutter.sh --repair
# 以 runner 身份验证
sudo -u gitea-runner env HOME=/opt/act-runner /opt/flutter/3.32.8/bin/flutter --version
sudo -u gitea-runner env HOME=/opt/act-runner /opt/flutter/3.32.8/bin/dart --version
```

**为什么重跑不重做自举**：`flutter --version` 会改写 `bin/cache` 下的时间戳文件，所以「顺手再跑一次
自举」看着无害，实际会让「第二次执行什么都不改」这条性质失效。脚本因此在 revision 一致时跳过
属主、权限、自举与 precache 三步，需要重做时用 `--repair` 显式要求。

**脚本以 root 运行，但安装树属主是 `gitea-runner`**（SDK 要写自己的 `bin/cache`）。这会触发
git 的 dubious-ownership 拒绝（本机 git 2.53.0），所以脚本读 revision 时带
`-c safe.directory=<该路径>`，作用域只限这一个目录，不写任何全局 git 配置。

脚本在 clone 之后断言 `git rev-parse HEAD` 等于钉住的 revision，不等即失败退出；整个 clone 在
staging 目录里完成，失败不会留下半装的树。安装前磁盘使用率达到或超过 80% 直接拒绝。
它全程不碰 act_runner：不改 `config.yaml`、不改 unit、不重启服务。

**升级**：装一个新的并列目录（`/opt/flutter/<新版本>`），验证通过后再改消费方 workflow 的路径，
最后删旧目录。不要原地 `git checkout` 升级——那会让 marker 与实际 revision 漂移，
正是本节要避免的那类问题。

**回滚**：`sudo rm -rf /opt/flutter/3.32.8`；pub 缓存 `sudo rm -rf /opt/act-runner/.pub-cache`。
两者在安装前都不存在，删除即回到安装前状态。`unzip` 保留。

**持久缓存值多少**（2026-09-18 实测，一个项目的 Flutter 移动端，同一份干净 checkout）：

| PUB_CACHE | `flutter pub get` 耗时 | 下载量 |
|---|---|---|
| 空的临时目录（冷） | 10s | 247 MiB |
| `/opt/act-runner/.pub-cache`（热） | 2s | 0 |

**已知限制**：pub.dev 是新的外部依赖，npm 侧 Verdaccio（§5）在 pub 侧没有等价物。
pub.dev 不可达时 job 会红，持久 `PUB_CACHE` 只减少重复下载，不提供离线能力。

### 4.4 平台仓 CI 下载缓存

平台仓 CI 原本有三处外网下载（`actions/checkout` 从 GitHub 克隆、PAT helper 从 `go.dev/dl` 下载 Go 工具链、
`go` 从 `proxy.golang.org` 拉模块），外网断线就让必需检查变红。现在三处都走本地：

| 下载 | 现在从哪取 | 校验 | 缓存未命中时 |
|---|---|---|---|
| checkout | 不再用 `actions/checkout`；`ci.yml` 的 Check out 步骤直接从 `$GITHUB_SERVER_URL`（本 job 所在的 Gitea）`git fetch` 全量分支与 `refs/pull/*/head`，检出 PR head | git 对象哈希；检出后的 HEAD 打印在日志里，合并预览再核对一次 | fetch 最多 3 次；本站 Gitea 不可达时 job 本来就跑不起来 |
| Go 工具链归档 | `$HOME/.cache/aisoft-ci/go-toolchain/` | 每次先复制再按 `codex/tools/gitea-pat-helper/build-lock.json` 的 sha256 与路径规则校验复制件；不符即删（`TOOLCHAIN_CACHE_EVICTED`）并重新下载 | `curl --retry 3 --retry-all-errors`，校验通过后原子写回 |
| Go 模块 | `$HOME/.cache/aisoft-ci/go-mod/`（`GOMODCACHE`） | `go.sum` + 每次 `go mod verify`；填充前后 `go.mod`/`go.sum` 字节不变，否则 `GO_MODULE_INPUTS_CHANGED` | 先 `GOPROXY=off` 试命中，失败才联网，最多 3 次；之后构建与测试一律 `GOPROXY=off` |

`$HOME` 是各 runner 服务给 `gitea-runner` 设的 `/opt/act-runner`，缓存属主就是 runner
用户，不需要 sudo，也不改 `config.yaml`、unit 或 `app.ini`。`GOCACHE`（编译缓存）仍是每次的私有
临时目录，不持久化。缓存目录只有平台仓的 PAT helper 步骤使用；应用项目的 workflow 不受影响。

**冷缓存仍需外网**：缓存目录被删或 runner 重建后，第一次运行仍要访问 `go.dev` 与
`proxy.golang.org`；之后的运行日志出现 `TOOLCHAIN_CACHE_HIT` 与 `GO_MODULE_CACHE_HIT`
才说明这一步没有联网。

**checkout 的凭据**：与 `actions/checkout` 默认行为相同，job token 写进工作区本地 git 配置的
`http.<server>/.extraheader`，供合并预览取 base 尖端；最后一步 `Remove checkout credential`
以 `always()` 删除。host 模式工作区跨 run 复用，所以 Check out 先中止残留的合并、`reset --hard`、
`clean -ffdx` 再检出。

**模块缓存被改过时 job 会红，不会自愈**：host 模式下 PR 代码以 `gitea-runner` 身份运行，
本来就能写它家目录里的任何东西；这里的防线是 `go.sum` 与 `go mod verify`，不是目录权限。
`go mod verify` 报 `dir has been modified` 时，在 Mac 终端执行
`/usr/local/bin/orb -m <site.orbstack_machine> sudo rm -rf /opt/act-runner/.cache/aisoft-ci/go-mod` 后 Re-run，
下一次运行重新填充。工具链归档被改过则会被自动驱逐并重新下载。

**实测**（2026-10-21，Linux arm64 容器，同一个缓存卷）：冷跑 132s、填充约 436 MiB 模块与
61 MiB 归档；热跑 86s、两处都命中；`--network none` 下热跑通过，三次产出的二进制 sha256 相同；
改动缓存里一个模块文件后 `go mod verify` 拒绝、job 失败。runner 上的真实运行见来历表所列 Issue 的 verification。

升级 Go 工具链只改 `build-lock.json`，旧归档留在缓存里不会被选中，可以手工删除。

**回滚**：revert 引入它的 PR（见来历）即恢复每次实时下载。缓存目录可以留着；要删就在 Mac 终端执行
`/usr/local/bin/orb -m <site.orbstack_machine> sudo rm -rf /opt/act-runner/.cache/aisoft-ci`。

### 4.5 给仓库配专用 runner

新仓库不用等这一步：workflow 写 `runs-on: global` 就能跑。任务多、或不想和别的新仓库排队时再配。
下面的命令由负责人在 VM 内以管理员权限执行；`repo-runner.sh` 不加 `--apply` 只打印计划。多步的命令块要整块执行，中途报错就停在那一步：
先查清楚再重跑，不要跳过它往下做。

**先准备**，不影响正在跑的任务。例外：脚本里的 unit 模板或 slice 改过、还没有应用时，先按 §4.1「改值与回滚」排空。

```bash
( set -euo pipefail
  R=<owner/name>
  sudo bash codex/tools/repo-runner.sh prepare   --repo "$R" --apply   # 目录、配置、unit
  sudo bash codex/tools/repo-runner.sh register  --repo "$R" --apply   # 注册到这个仓库；令牌不显示、不落盘
  sudo bash codex/tools/repo-runner.sh preflight --repo "$R" --apply   # 核对注册，用临时服务读回资源上限
)
```

三条都可以重复执行。做完后在该仓库的 Settings → Actions → Runners 页重置注册令牌，它可以重复注册 runner，直到被重置。

**再切换**。同一个仓库同一时刻只能跑一个任务，否则它固定的端口、共用目录与 CI 数据库会冲突。Global 与专用 runner 都能领到这个仓库的任务，
所以要先让仓库静下来，再启动专用 runner。还没有跑过 CI 的仓库只做第 3、4 步。

1. **让仓库静下来**。记下它现在开着哪些触发方式（推送、手动触发、定时触发），通知使用者全部暂停，也不要重跑旧 run。
   等它的 run 全部结束，`global` 与 `ubuntu-latest` 两种标签都算，包括排队中的；没有 runner 能领的那些，直接取消。
2. 跑 `status`，确认原来的 runner 上没有这个仓库的残留：Gitea 显示已取消的任务，进程可能还在。原来的 runner 是 `no-direct-child` 就可以继续；
   是别的状态时按 `06` §1.0.1、§1.0.2 核对那些进程属于哪个仓库，属于这个仓库就等它结束或处置完。
3. 启动专用 runner，再到该仓库的 Runners 页核对它在线、未禁用、标签是 `ubuntu-latest`：

   ```bash
   sudo bash codex/tools/repo-runner.sh start --repo <owner/name> --apply   # 启动、核对标签与上限，再设为开机启动
   ```

   报错就不要换标签：查清后重跑 `start`；决定放弃时按「撤掉」第 2 到 4 步收拾，再恢复第 1 步记下的触发方式。
   输出 `already running` 表示实例早已在运行，Gitea 现在是否还接受它，只能到页面核对。
4. 走一个 PR，把全部 workflow 里的 `runs-on` 改成 `ubuntu-latest`。workflow 名与 job 名不变，必需检查不受影响。
   核对这个 PR 与合并后 `main` 的 run 由专用 runner 领取：`gitea.actions.run.read` 的 `jobs[].runner_name`。
5. **恢复**。其余活动分支先整合 `main`，逐个确认没有旧标签（`git grep 'runs-on' <分支> -- .gitea/workflows .github/workflows`）。
   然后恢复第 1 步记下的每一种触发方式：推送、手动触发、定时触发。有定时触发的，核对下一次按时跑了。
   切换之前的 run 仍然不要重跑，它用的是旧标签；需要时重新推送。

专用 runner 的任务工作区路径不要加长：测试库会把 Unix 套接字放在 `$RUNNER_TEMP` 下，套接字路径最多 107 字节，
所以实例目录用 6 位编号，没有用仓库名。`$HOME` 下的缓存（`.npm`、`.pub-cache` 等）仍由所有仓库共用。

**撤掉一个专用 runner**，顺序与切换时相同：先让仓库静下来，停掉原来的，再换标签。

1. 确认 Global runner 在线、未禁用，然后做「再切换」的第 1 步，同样记下原来开着的触发方式。
2. 按 §4.1 排空这个专用 runner。它禁用之后不用恢复。
3. 停用并清理。编号从 `status` 里取，命令会先核对它与仓库对得上：

   ```bash
   ( set -euo pipefail
     R=<owner/name>
     N=<编号>
     U="act_runner@$N.service"
     D="/etc/systemd/system/$U.d"
     grep -Fx "Repository=$R" "$D/10-repository.conf"
     test "$(ls -A "$D")" = 10-repository.conf || { echo "停下：$D 里还有别的文件，先弄清是谁加的" >&2; exit 1; }
     sudo systemctl disable --now "$U"
     test "$(systemctl show "$U" -p ActiveState --value)" = inactive
     test "$(systemctl show "$U" -p UnitFileState --value)" = disabled
     sudo rm -f "/opt/act-runner/instances/$N/.runner"
     sudo rm "$D/10-repository.conf"
     sudo rmdir "$D"
     sudo systemctl daemon-reload
     echo '已撤掉'
   )
   ```

   没有看到「已撤掉」就是停在了中途。删除 `10-repository.conf` 之前停下的，查清后整块重跑；之后停下的，补跑剩下的几行。
   `.runner` 要删，因为 `register` 只看本地文件，留着作废的凭据会当成已注册；`10-repository.conf` 要删，因为 `status` 靠它列出实例。
4. 在 Gitea 删除这个 runner。
5. 走一个 PR 把 `runs-on` 改回 `global`，核对由 Global runner 领取，再照「再切换」第 5 步恢复第 1 步记下的每一种触发方式。
   还写着 `ubuntu-latest` 的分支一推送就会一直排队。

实例目录里的其他文件留着不影响别的仓库。以后重新接入，从 `prepare` 开始。

**注册文件有问题时**，`register`、`preflight` 与 `start` 会拒绝：

- `registration-incomplete`、`registration-unreadable`：多半是注册中途断了。先在 Gitea 删除同名的离线 runner，再删掉这个 `.runner`，重新 `register`。
- `registration-exposed`：权限不对的，重跑 `register` 会改回 600。仍然报错就说明它不是 `gitea-runner` 的普通文件，先查清是谁放的，不要直接删。
- `instance-running`：`.runner` 没有了而服务还在运行。先按 §4.1 排空并停掉服务，再重新 `register`。

**退回全平台共用一个 runner**：逐个排空并停用全部专用 runner（`sudo systemctl disable --now act_runner@<编号>`），再给 Global runner 的 `labels` 加一行 `"ubuntu-latest:host"`，
排空、重启并核对它领到任务。专用 runner 全部停用之前不要加这个标签。这条路径没有在现场演练过；出问题时缺省是就地修复那个 runner。

**重建 Global runner**（新主机或注册丢失时；没有在现场演练过）。它的文件是手工维护的，由负责人在 VM 内执行。
旧服务还在运行时重新注册，不会替换旧进程，所以要先按 §4.1 排空并停掉；第 3 步的命令会再核对一次。

1. 先给任意一个仓库跑过 `prepare --apply`，它会写出 `actrunners.slice`。
2. 写基础 unit `/etc/systemd/system/act_runner.service`，再写 §4.1 里的 `config.yaml`（属主 `gitea-runner`）与两个 drop-in：

   ```ini
   [Unit]
   Description=Gitea Act Runner
   After=network.target gitea.service

   [Service]
   Type=simple
   User=gitea-runner
   WorkingDirectory=/opt/act-runner
   ExecStart=/usr/local/bin/act_runner daemon
   Restart=always
   RestartSec=2s
   Environment=PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
   Environment=HOME=/opt/act-runner

   [Install]
   WantedBy=multi-user.target
   ```

3. 注册。令牌只经过管道，**不要单独运行生成令牌的命令**，它会把令牌打到终端上。
   服务在运行、第 1、2 步的文件不齐、已有 `.runner`、注册失败，或凭据的属主、权限不对，命令都会停下，不启动服务。
   已有的 `.runner` 先确认作废，在 Gitea 删除旧的 runner，再删这个文件。注册已经成功、停在后面的，不要再注册，查清后补跑剩下的几行。

   ```bash
   ( set -euo pipefail
     A="$(systemctl show act_runner.service -p ActiveState --value)"
     [[ "$A" == inactive || "$A" == failed ]] || { echo "停下：act_runner.service 是 $A，先按 §4.1 排空并停掉" >&2; exit 1; }
     sudo ls /opt/act-runner/config.yaml /etc/systemd/system/act_runner.service /etc/systemd/system/actrunners.slice \
       /etc/systemd/system/act_runner.service.d/10-config.conf /etc/systemd/system/act_runner.service.d/20-global.conf
     sudo test ! -e /opt/act-runner/.runner
     sudo bash -c '
       set -euo pipefail; umask 077; cd /
       runuser -u git -- gitea --config /etc/gitea/app.ini actions generate-runner-token |
         runuser -u gitea-runner -- env -C /opt/act-runner HOME=/opt/act-runner \
           act_runner register -c /opt/act-runner/config.yaml --instance http://localhost:3000 --name "$(hostname)-runner"
       runuser -u gitea-runner -- chmod 600 /opt/act-runner/.runner'
     test "$(sudo stat -c '%U %a' /opt/act-runner/.runner)" = 'gitea-runner 600'     # 不要打印文件内容
     sudo systemctl daemon-reload
     sudo systemctl enable --now act_runner.service
     bash codex/tools/repo-runner.sh status                  # Global 一段的 cpu_max、memory_max 与 §4.1 一致
   )
   ```

4. 在 Gitea 核对它是全平台范围、标签只有 `global`、在线、未禁用，再重置全平台的注册令牌。
5. 用一个写 `runs-on: global` 的仓库跑一次 CI，确认由它领取。

## 5. Verdaccio（弱网救星）

- 全局安装，PM2 托管（`site.orbstack_user` 用户），监听 `0.0.0.0:4873`，上游 `https://registry.npmmirror.com/`。
- 仓库根 `.npmrc`（进 git）：

```ini
registry=<manifest site.npm_registry>
fetch-retries=5
fetch-retry-factor=2
fetch-timeout=120000
```

- 用 `*.orb.local` 主机名而非 `localhost`：**Mac 和 VM 内共用同一份配置**。内网平移时只改这一行。
- Prisma 引擎二进制另有下载渠道，CI 里已设 `PRISMA_ENGINES_MIRROR=https://registry.npmmirror.com/-/binary/prisma`。

### Verdaccio 是 CI 的硬依赖

`4873` 一停，**所有需要下载缓存外新包的 CI 都会以 `ECONNREFUSED` 失败**，而既有闸门不会报警。

- 🚫 **应用仓不得改自己的 `ci.yml` 去绕过 `NPM_CONFIG_REGISTRY`。** 把 registry 指向
  `registry.npmjs.org` 确实能让那条 PR 变绿，但它同时抹掉两样东西：离线安装能力，以及这条故障的
  可见性。要绕过必须先有独立 Issue 和明确授权，不能作为「让 CI 过」的临时手段。
- ✅ 每个装 npm 依赖的项目在**依赖安装之前**跑一次 registry 存活断言，参考实现
  `templates/project/ci/registry-preflight.sh`；它做的是真实取包（packument 加 tarball），
  不读 npm 缓存也不问 pm2。采纳情况由 `aisoft-project-check.sh` 的 `ci-registry-preflight` 回读。
- 🕳️ **暖缓存会把这个故障藏起来**：`npm ci` 命中 runner 的 `/opt/act-runner/.npm/_cacache` 时
  根本不发起网络请求，所以只用既有依赖的 PR 在故障期间照样 20 秒全绿。**不要拿「别的 PR 是绿的」
  当 registry 健康的证据。**
- 🕳️ **`pm2 list` 会说谎**：进程已死时它仍可能显示 `online`。判活三件套见
  [06 踩坑 23](06-运维手册与踩坑集.md#2-踩坑集-编号即正文引用号)。

## 6. Mailpit（邮件捕获，演示层）

- 二进制 `/usr/local/bin/mailpit`（v1.30.4），systemd 托管（User=nobody）：SMTP `0.0.0.0:1025`，UI `0.0.0.0:8025`。
- 捕获**任意收件人**的邮件——Gitea 用户邮箱是假地址也能收到，适合演示与联调。
- 切真实 SMTP：只改 `app.ini [mailer]` 四行，见 [05](05-通知与多人协作.md)。

## 7. `scm-ci` 重建/平移冒烟清单

```bash
# 全服务在位
systemctl status gitea act_runner mailpit "act_runner@*" --no-pager | grep -E "●|Active"
curl -fsS http://127.0.0.1:3000/api/v1/version          # {"version":"1.26.4"}
curl -fsS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:4873/   # 200
curl -fsS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8025/   # 200
# host profile 安装并经独立 change 验收后：
/usr/local/libexec/aisoft/verify-host-role --action run --resource build
set +e
/usr/local/libexec/aisoft/verify-host-role --action start --resource application
test "$?" -eq 20
set -e
# runner：每个仓库一个专用 runner，加一个 Global；都在运行，没有 residual-process
bash codex/tools/repo-runner.sh status
# 合计上限在位：900000 100000 与 11811160064
cat /sys/fs/cgroup/actrunners.slice/cpu.max /sys/fs/cgroup/actrunners.slice/memory.max
```

再到 Gitea 后台 Site Administration → Actions → Runners 逐个核对：全部在线、未禁用；专用 runner 的标签是 `ubuntu-latest`，
全平台范围的只有 Global，标签只有 `global`。每个有 CI 的仓库都要有能匹配其 `runs-on` 的 runner，漏掉的仓库只会排队，不会报错。
专用 runner 与 Global runner 都按 §4.5 重建。

负向 guard 只证明 mutation 会在入口前被拒绝；它不替代 listener/process/database inventory。
历史收口证据只说明当时状态，重建或后续运维仍须重新验证，不能当作永久健康。

## 8. Versioned host profile 与 guard

仓库提供：

- schema：`codex/config/host-role.schema.json`；
- capability catalog：`codex/config/host-capabilities.json`；
- 无 Secret 示例：`templates/hosts/host-profile.example.json`；
- 单一决策入口：`codex/tools/verify-host-role.sh`；
- 只复制版本化文件、不创建 live profile/service/timer 的 installer：
  `codex/install-host-role.sh`。

live profile 固定为 `/etc/aisoft/host-profile.json`，必须由 root 持有，mode 只能是
`400/440/600/640`，父目录也不得 group/other writable。profile 同时绑定
`hostname` 与 `/etc/machine-id`，其 capability 集必须与 catalog 中该 role 完全一致；不能
用环境变量、任意 profile 路径或调用方自报 hostname 绕过。退出码：`0=allow`、`20=deny`、
`30=invalid-profile/request`、`40=identity-mismatch`、`64=usage`。

guard 只给决定，不执行后续命令。应用仓库的 root-owned deploy/start/database wrapper
必须先调用固定安装路径，并仅在退出码 0 时继续；测试中的 fixture 注入不属于安装 CLI
接口。source 或 installer 存在不表示目标主机已配置 live profile，更不表示服务已经迁移或部署。

## 9. Windows 与公司内网目标边界

本册只记录 Mac OrbStack 上的 Linux as-built。公司内网不要求逐机复制这一拓扑，而是复用其职责分离：Gitea、Runner、制品、测试环境、部署控制端和生产运行环境分别建立明确身份与权限。

Windows 新目标使用 Windows x64 Runner、IIS、ASP.NET Core、React `wwwroot`、PostgreSQL、测试 OpenSSH，以及生产 SMB + Kerberos WinRM + JEA。详细设计与实施入口：

- [07-内网与生产平移路线](07-内网与生产平移路线.md)
- [12-Windows平台自动部署方案](12-Windows平台自动部署方案.md)
- [13-项目结果迁移与内网切换实施手册](13-项目结果迁移与内网切换实施手册.md)
- [14-Windows部署与迁移验收清单](14-Windows部署与迁移验收清单.md)

上述内容当前均为目标设计，未在公司环境执行；不得把 Linux 冒烟结果作为 Windows 或生产验收证据。

## 来历

| Issue | 合并 | 一句话 |
|---|---|---|
| #21 | `8d5dae9` | SCM/CI 主机业务 runtime、DB、代理收口，`prod-sim` 退役 |
| #35 | `69251fd` | governance manifest、平台 manager 与每仓 project agent，`ci-bot` 退出 collaborator |
| #201 | `6f6c96e` | Verdaccio 是 CI 硬依赖：registry 存活断言与禁止绕过 |
| #228 | `a790c13` | runner per-job 超时 `20m`、`capacity: 1` |
| #457 | — | per-job 超时 `45m`；Linux host executor 到点不终止进程树、最坏占用 |
| #489 | — | 每个仓库一个专用 runner，原共用 runner 改作 Global，加资源上限；停服务前的收敛核验 |
| #252、#337 | `9a6a9fc`、`c9b5ef4` | 旧试点仓库退出平台治理；一个项目 CI 库保留 |
| #290 | `a2f8854` | 仅 test 的共置例外 |
| #309、#311 | `95c0f19`、`ee5d2ce` | Flutter runner 能力与 as-built 更正；node22 marker 补齐 |
| #370 | `fdf93c1` | 平台仓 CI 本地 checkout、Go 工具链与模块缓存 |
| #403 | — | 本册改为现行合同体 |
