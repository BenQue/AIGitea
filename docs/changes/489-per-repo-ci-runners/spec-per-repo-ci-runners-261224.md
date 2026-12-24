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
git_scope:
  - docs/changes/489-per-repo-ci-runners/summary-per-repo-ci-runners-261224.md
  - docs/changes/489-per-repo-ci-runners/spec-per-repo-ci-runners-261224.md
  - docs/changes/489-per-repo-ci-runners/plan-per-repo-ci-runners-261224.md
  - docs/changes/489-per-repo-ci-runners/verification-per-repo-ci-runners-261224.md
  - .gitea/workflows/ci.yml
  - codex/tools/repo-runner.sh
  - codex/tests/test-repo-runner.sh
  - codex/tests/smoke.sh
  - 01-基础设施-VM-Gitea-Runner.md
  - 06-运维手册与踩坑集.md
  - README.md
  - docs/governance/review-evidence-index.md
branch: change/489-per-repo-ci-runners
created: 2026-12-24
updated: 2026-12-24
---

# Spec · #489 每个仓库单独一个 CI runner，自动取消被取代的平台 PR 流水线

## 目标与原因

全平台共用一个实例级 act_runner（`capacity: 1`），任何仓库的任务都占住唯一执行位。2026-12-24 晚，平台流水线
执行 4 到 5 分钟，排队 26 到 33 分钟，因为执行位约 85% 的时间在跑一个业务仓。负责人当日提出：
「可以多开几个吗？至少各平台单独配一个」。

共用一个 runner 是历史默认，不是设计决定：`capacity: 1` 是 act_runner 内置默认值，#228 写配置文件时照抄，
此后 #309、#457 只记录或沿用。没有查到因隔离、凭据或资源而必须共用的决定。

本票做两件事：

1. 每个有 CI 的仓库有自己的 runner，仓库之间不排队；同一仓库同一时刻仍只跑一个任务。
2. 平台仓的 PR 有新提交时，取消被取代的旧 run。现在每个平台 PR 至少跑两次（建 PR、回填 `pr_url`），第一次没有用处。

能改善多少：平台仓的排队预计降到只等自己前面的任务。占任务量约七成的业务仓主要在等自己前面的任务，
本票对它改善有限，要靠它自己缩短测试。

## 方案与决策

**D1 每仓一个仓库级 runner。** 用仓库级注册令牌注册，标签仍是 `ubuntu-latest:host`，各仓 workflow 不用改。
不采用「把共用 runner 的 `capacity` 调大」：act_runner 不能按仓库限额，任务最多的仓库会占满全部执行位，
同一仓库的多个任务也会同时跑，而有的仓库在 workflow 里写了固定的共用目录。

**D2 共用 runner 停用，不与新 runner 并存。** Gitea 官方文档写明：仓库有了自己的 runner 后，仍可能使用实例级 runner。
两者并存就保证不了「一仓一任务」。切换顺序是先为全部仓库备好并注册（不启动），再在空闲窗口停掉共用 runner、
启动各仓 runner。共用 runner 的目录、注册文件与 unit 原样保留，供回退。

**D3 覆盖范围。** 平台 Gitea 上所有在默认分支有 `.gitea/workflows/` 且使用 `ubuntu-latest` 的仓库，
由 T03 盘点，负责人用管理页核对。盘点外的仓库在停用共用 runner 之后没有 runner 可用，任务会一直排队，
所以清单没有核对完就不切换。以后的新仓库在首个 CI 之前由负责人运行一次准备与注册命令。

**D4 目录与用户。** 沿用 `gitea-runner` 用户和 `HOME=/opt/act-runner`，工具链与依赖缓存（`.npm`、`.pub-cache`、
`.cache/aisoft-ci`）位置不变。每个实例在 `/opt/act-runner/instances/<id>/` 下有自己的配置、注册文件、任务工作目录
（`host.workdir_parent`）和 actions 缓存目录（`cache.dir`）。后两项缺省落在共用的 `$HOME/.cache` 下，
多个进程不能共用同一个 actions 缓存目录，必须显式分开。

**D5 资源上限。** 用 systemd 设置，数值依据当日实测（业务仓测试运行中：CPU 平均约 5.6 核、峰值 6.7 核，匿名内存约 2.4 GB；
共用 runner 七天内存峰值 8.0 GiB，含可回收的页缓存；VM 上限 10 核、16 GB，由三台 VM 共享）：

| 对象 | 设置 | 作用 |
|---|---|---|
| 每个实例 | `capacity: 1`、`timeout: 45m`、`CPUQuota=800%`、`MemoryMax=6G` | 单个仓库占不满整台 VM |
| 全部实例合计（`act-runners.slice`） | `CPUQuota=900%`、`MemoryMax=11G`、`CPUWeight=50` | 给 Gitea、数据库和 broker 留出余量 |

实测表明数值不合适时，可以在 T04 内调整并记录依据，不算改合同；取消上限则要停下升级。

**D6 平台 `ci.yml` 自动取消。** 加 workflow 级 `concurrency`，组名取 PR 编号，没有 PR 编号时取提交 SHA，
`cancel-in-progress: true`。同一 PR 的新 run 取消旧 run；`main` 的每次合并各自成组，不会互相取消，
保留 #397 要的主干记录。workflow 名、job 名与触发事件不变，必需检查 `CI / verify (pull_request)` 不受影响。
Gitea 自 1.26.0 支持 `concurrency`（本机 1.26.4）；本机另一仓库同样的写法当日已两次取消旧 run。
本票仍以平台仓自己的一次真实推送为准，不照 GitHub 的行为假定。

**D7 工具。** 新增 `codex/tools/repo-runner.sh`，在 VM 内运行，子命令：

| 子命令 | 权限 | 行为 |
|---|---|---|
| `status` | 只读，不需要 root | 逐个列出共用 runner 与各实例：服务状态、直接子进程数与最长时长、cgroup 内残留进程数、内存当前值与峰值、最近领取的任务 |
| `prepare --repo O/N` | root | 建实例目录、配置、unit 模板与 slice；幂等；不注册、不启动 |
| `register --repo O/N` | root | 在本机取仓库级令牌并注册；令牌不打印、不落盘、不进命令行参数；已注册则不动 |
| `cutover --repos-file F` | root | 核对清单内全部实例已注册、共用 runner 空闲，再停用共用 runner 并启动全部实例；任一步失败自动恢复共用 runner |
| `rollback` | root | 核对各实例空闲，停用全部实例，恢复共用 runner |

所有写操作缺省只打印计划，加 `--apply` 才执行。读到任务在跑时拒绝停服务：关停 runner 会让进行中的任务被记成 success（#459）。

## 范围与非范围

**范围**：front matter `git_scope` 所列文件，以及负责人在 `gitea-ci` 上按合同执行的准备、注册与切换。

**非范围**：

- 不改使用发布包成员，不发新版本。因此 broker 的 `orbstack.runner.status` 仍只认原来的 `act_runner.service`，
  切换后它会报告该服务未运行。判断 runner 忙闲改用 `repo-runner.sh status`，`06` 写明；broker 侧的扩展登记到
  README「未实施清单」，等下一张改 broker 的票带上。接入手册的「首个 CI」步骤同样是发布包成员，处理方式相同。
- 不修 #459（到点不杀进程树、关停假绿），不做 #455、#456（临时目录回收）。实例目录改变后，#456 的回收路径要按实例计算，写进 Issue 评论。
- 不改任何业务仓库的 workflow 或测试；不升级 act_runner；不改 Gitea `app.ini`；不给任何仓库配第二个 runner。
- 不改每仓独立系统用户。所有任务仍以同一个 `gitea-runner` 用户运行，隔离程度与现在相同。

## Acceptance criteria

- [ ] AC-1 `ci.yml` 有 D6 的 `concurrency`，三个 context 组成部分不变；smoke 通过。
- [ ] AC-2 live：平台仓同一 PR 连续两次推送，第一次 run 的结论为 cancelled，第二次 run 通过，PR head 的必需检查为绿。
- [ ] AC-3 live：合并后 `main` 的 push run 正常跑完。组名对不同提交互不相同，由静态检查证明。
- [ ] AC-4 `repo-runner.sh` 的测试覆盖：缺省只出计划、幂等、非法仓库名拒绝、有任务在跑时拒绝切换与回退、清单中有未注册实例时拒绝切换、
  切换中途失败自动恢复共用 runner、输出与落盘文件不含令牌；测试接入 smoke 的执行区。
- [ ] AC-5 盘点清单列出全部应配 runner 的仓库及其固定端口与固定共用目录，负责人已核对；跨仓库没有未处置的冲突。
- [ ] AC-6 live：切换后共用 runner 停用，清单内每个仓库的实例为 active；至少两个仓库的任务执行时间有重叠，且分别由各自的 runner 领取。
- [ ] AC-7 live：每个实例与 slice 的 CPU、内存上限在 cgroup 中读回生效。
- [ ] AC-8 live：记录改前与改后的排队与执行时间。改后平台仓在自己没有前序任务时，触发到领取不超过 1 分钟（至少 3 次）；
  与平台任务重叠的业务仓 run，执行时间中位数不超过改前安静时段中位数（571 秒）的 1.3 倍（至少 3 次）。
- [ ] AC-9 live：执行一次真实回退再切回，两次都读回正确状态；期间没有任务丢失或被误记为 success。
- [ ] AC-10 `01` 写明每仓 runner 的 as-built、新增仓库的步骤与回退命令；`06` 的忙闲判定改用 `status`，并记录「仓库没有 runner 时任务一直排队」；README 未实施清单登记两处缺口。
- [ ] AC-11 `aisoft check-change-documents` 通过；`aisoft classify --verify 489` 读回 `projected`；未参与实现的另一方提供者对整张票只读审查 PASS。

## 风险与回滚约束

- **切换影响全部仓库的 CI**：只在空闲窗口执行，失败自动恢复共用 runner；手动回退是一条命令，不涉及数据。
- **漏掉仓库**：它的任务会一直排队且没有报错。用 AC-5 的核对拦在切换之前；发现遗漏时补一次准备与注册即可。
- **多个重任务同时跑会互相拖慢**：总负载可能高于现在，本机其他会话的测试也共用同一颗 CPU。由 D5 的上限和 AC-8 的实测约束；
  AC-8 不达标时先调权重，仍不达标就回退并报告。
- **OrbStack 环境不支持某项 cgroup 控制**：AC-7 读不回就停下，不带着无效的上限切换。
- **被取消的任务可能多占执行位几分钟**（#459 的已知缺陷）：只影响本仓库自己的下一个任务。
- **令牌**：仓库级注册令牌可以重复注册 runner，直到被重置。由负责人本人执行，注册完成后在仓库设置页重置。

## 接口、数据与兼容性影响

- 无 schema 或数据变化。对各仓库的 workflow 没有接口变化：标签、`HOME`、工具链路径与缓存路径不变。
- `$RUNNER_TEMP` 与工作目录的绝对路径改变。平台盘点会检查有没有仓库写死 `/opt/act-runner/.cache/act`。
- `orbstack.runner.status` 的输出格式不变，含义变为「原共用 runner 的状态」。

## 未决问题

无。D2（停用共用 runner）、D4（沿用同一系统用户）与「broker 探针暂不扩展」是三处取舍，请负责人在确认点 1 一并确认。
