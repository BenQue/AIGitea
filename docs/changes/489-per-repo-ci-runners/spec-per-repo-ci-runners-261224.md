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
updated: 2026-12-25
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

**D2 共用 runner 停用，不与新 runner 同时接单。** Gitea 官方文档写明：仓库有了自己的 runner 后，仍可能使用实例级 runner。
两者同时接单就保证不了「一仓一任务」。「没有任务在跑」的本地快照证明不了可以安全停服务（`01` §4.1），
所以切换以 Gitea 侧禁用为界，禁用期间的新任务留在队列里，不会丢：

1. 全部仓库先完成准备、注册与预检，新实例不启动，共用 runner 照常工作。
2. 负责人在 Gitea 管理页禁用共用 runner，按 `01` §4.1「排空」等它已领取的任务收尾，再做下面的收敛核验。
3. 启动全部新实例。负责人在各仓的 runner 页核对新实例没有处于禁用状态；曾经回退过的，在这一步逐个恢复接单。
   然后逐个核对在线、配置与资源上限。此时共用 runner 的服务仍在运行，但已不接单。
4. 全部核对通过，且当期有任务的仓库已由新实例实际领取到任务，才停止并停用共用 runner 的服务，使虚拟机重启后也不会恢复接单。

**收敛核验**：Gitea 在开始派单时检查禁用状态，分配任务时不再检查，所以禁用前已在途的领取请求仍可能在禁用后拿到任务。
禁用生效后至少等 60 秒（v1.0.7 的领取请求超时为 5 秒），再间隔 30 秒读两次：两次的最新分配任务相同且已结束，
服务实例 ID 不变，没有步骤进程，cgroup 只剩主进程。任一项不满足就重新等待，证据不能闭合时不停服务。

**禁用状态会保留**：它存在 Gitea 数据库里，重启服务或重新上线都不会清除，在线也不代表可以接单。每次恢复接单都要单独核对。

第 3 步有实例启动失败时停在原地并报告，**不自动恢复共用 runner**：已启动的仓库照常工作，失败的仓库只是排队，
由负责人决定修好它还是整体回退。回退与切换对称：先在 Gitea 侧禁用全部新实例，逐个排空并做收敛核验，再停新实例，
启动共用 runner 的服务，最后在 Gitea 侧恢复它接单并核对它实际领取到任务。排不空就保留现场，不强停。共用 runner 的目录、注册文件与 unit 原样保留。

**D2a 停用后改作 Global runner（负责人 2026-12-25 追加）。** 切换完成后，原共用 runner 改为只带标签 `global`，重新启动并启用，
给还没有专用 runner 的新仓库使用。专用 runner 继续带 `ubuntu-latest`。任务只会派给标签完全匹配的 runner，
所以两者不会抢同一个任务，6 个已有仓库的 workflow 不用改。新仓库的 workflow 写 `runs-on: global`；
有了专用 runner 之后改回 `ubuntu-latest`。Global runner 与专用 runner 共用 `actrunners.slice` 的资源上限，自己同样一次只跑一个任务。
没有采用「给 6 个仓库换专用标签、Global 保留 `ubuntu-latest`」：那要在 5 个业务仓各立一张 CI 变更票。
代价是新仓库若写成 `ubuntu-latest` 又没有专用 runner，任务仍会一直排队。项目模板 `templates/project/ci/ci.yml` 是使用发布包成员，
改成 `runs-on: global` 另立票处理，在那之前由接入步骤写明。

**D3 覆盖范围。** 平台 Gitea 上任一活动分支含 `.gitea/workflows/` 或 `.github/workflows/`、且有任务会匹配 `ubuntu-latest`
的仓库。T03 逐仓写明纳入或排除的原因，对照仓库总表、runner 领取日志与当时排队中的任务，并列出其他能匹配同一标签的
实例级或用户级 runner，由负责人核对。清单没有核对完就不切换。以后的新仓库在首个 CI 之前由负责人运行一次准备与注册。

**D4 目录与用户。** 沿用 `gitea-runner` 用户和 `HOME=/opt/act-runner`，工具链与依赖缓存（`.npm`、`.pub-cache`、
`.cache/aisoft-ci`）位置不变。每个实例在 `/opt/act-runner/instances/<id>/` 下有自己的配置、注册文件、任务工作目录
（`host.workdir_parent`）和 actions 缓存目录（`cache.dir`）。后两项留空时会落在共用的 `$HOME/.cache` 下，必须显式分开。
`$HOME` 下仍然共用的写目录由 T03 逐仓检查能否并发使用。

**D5 资源上限。** 用 systemd 设置，数值依据当日实测（业务仓测试运行中：CPU 平均约 5.6 核、峰值 6.7 核，匿名内存最高约 2.7 GB；
共用 runner 七天内存峰值 8.0 GiB，含页缓存；VM 上限 10 核、16 GB，由三台 VM 共享）：

| 对象 | 设置 | 作用 |
|---|---|---|
| 每个实例 `act_runner@<id>.service` | `Slice=actrunners.slice`、`CPUQuota=800%`、`MemoryMax=6G`；runner 配置 `capacity: 1`、`timeout: 45m` | 单个仓库占不满整台 VM |
| 全部实例合计 `actrunners.slice` | `CPUQuota=900%`、`MemoryMax=11G`、`CPUWeight=50` | 合计有上限；CPU 紧张时先让 Gitea 与数据库 |

两个实例各用满 6G 时先触到合计的 11G。上限只约束 `gitea-ci` 里的 runner，不给另外两台 VM 预留资源。
实测表明数值不合适时，可以在 T04 内调整并记录依据，不算改合同；取消上限则要停下升级。

**D6 平台 `ci.yml` 自动取消。** 加 workflow 级配置，表达式固定为：

```yaml
concurrency:
  group: platform-ci-${{ github.event.pull_request.number || github.sha }}
  cancel-in-progress: true
```

Gitea 1.26.4 在服务端按 run 的事件内容求值，并按仓库隔离分组。同一 PR 的 run 同组，新的取消旧的；
不同 PR、不同的 `main` 提交各自成组，push 与 PR 不会同组，保留 #397 要的主干记录。workflow 名、job 名与触发事件不变，
必需检查 `CI / verify (pull_request)` 不受影响。本票仍以平台仓自己的一次真实推送为准。

**D7 工具。** 新增 `codex/tools/repo-runner.sh`，在 VM 内运行。写操作缺省只打印计划，加 `--apply` 才执行，
用文件锁互斥，可以重复执行；不调用 Gitea 的禁用或启用，那是人在界面上的动作。

| 子命令 | 权限 | 行为 |
|---|---|---|
| `status` | 只读，不需要 root | 逐个列出 Global runner 与各实例，区分五种情况：服务未运行、证据不可读、没有直接子进程、有残留进程、有任务在跑。不输出「空闲」或「已排空」的结论。证据不全时不报「没有直接子进程」。附服务实例 ID、内存、OOM 计数与最近领取的任务 |
| `prepare --repo O/N` | root | 建实例目录、配置、unit 模板与 slice；不注册、不启动 |
| `register --repo O/N` | root | 在本机取该仓的注册令牌，经标准输入交给 `act_runner register`。已注册时核对仓库、名称与标签一致，注册记录完整，属主与权限正确才算完成，否则报错。没有注册记录而实例在运行时拒绝 |
| `preflight --repo O/N` | root | 核对该仓实例已注册、unit 有效；用同一 slice 与同样上限的临时服务读回上限生效 |
| `start --repo O/N` | root | 只启动这一个实例，读不到服务状态就停下，核对 Gitea 已按预期的名称与标签接受它、上限生效，最后才设为开机启动。实例早已在运行时，接受记录是服务启动时的，如实说明现在没有核对。核对不过时原样留着并报错，不停它，因为它可能已经领到任务 |

`cutover`、`retire-shared`、`rollback` 三个子命令只用于 T04 的一次性切换，切换完成后由 T05 移除：原共用 runner 已改作 Global，
它们会误停它。同时 `preflight` 从「清单」改为「单个仓库」，清单文件与「有未列出的实例就拒绝」随之去掉，因为不再有批量操作。
T04 用的是 T02 提交 `63604ca3` 的版本。脚本不提供停止实例的命令，停止前的排空步骤写在 `01` §4.1。

**注册令牌与运行凭据分开处理。** 注册令牌只存在于脚本内存与管道，不进命令行参数、日志或任何文件
（v1.0.7 的交互注册从标准输入逐项读取，已由源码核实）。注册后 `.runner` 里的运行凭据必须落盘，
属主为 `gitea-runner`、权限 600，内容不打印。

## 范围与非范围

**范围**：front matter `git_scope` 所列文件，以及负责人在 `gitea-ci` 与 Gitea 管理页上按合同执行的准备、注册与切换。

**非范围**：

- 不改使用发布包成员，不发新版本。因此 broker 的 `orbstack.runner.status` 仍只认原来的 `act_runner.service`，
  它现在说的是 Global runner，看不到专用 runner。判断 runner 忙闲改用 `repo-runner.sh status`，`06` 写明；
  broker 侧的扩展登记到 README「未实施清单」，等下一张改 broker 的票带上。接入手册的「首个 CI」步骤也是发布包成员，处理方式相同。
- 不修 #459（到点或取消后不杀进程树、关停假绿），不做 #455、#456（临时目录回收）。
- 不改任何业务仓库的 workflow 或测试；不升级 act_runner；不改 Gitea `app.ini`；不给任何仓库配第二个 runner。
- 不改每仓独立系统用户。所有任务仍以同一个 `gitea-runner` 用户运行，隔离程度与现在相同。

## Acceptance criteria

- [ ] AC-1 `ci.yml` 的 `concurrency` 与 D6 逐字一致，三个 context 组成部分不变。用同 PR、不同 PR、两个不同 `main` 提交四种输入证明分组正确。smoke 通过。
- [ ] AC-2 live：平台仓同一 PR 在旧 run 未完成时再次推送，旧 run 结论为 cancelled，新 run 通过；`gitea.commit.status.read` 按最新完整 SHA 读到 `CI / verify (pull_request)` 为 success。旧 run 已自然完成时记为未覆盖，另推一次。
- [ ] AC-3 live：本票合并后 `main` 的 push run 正常跑完。证据在合并后写进 Issue 评论，确认点 2 之前保持 NOT RUN。
- [ ] AC-4 `repo-runner.sh` 的测试覆盖：缺省只出计划、重复执行、非法仓库名、并发执行互斥、未准备、未注册或标签不符时拒绝、启动失败或核对不过时不设开机启动且不碰别的 runner、中断后重跑、五种 `status` 情况、已移除的子命令报未知命令；用假令牌检查子进程参数、标准输出、错误输出与失败后的文件都不含令牌。测试接入 smoke 的执行区。切换用的子命令（排空核对、迟到领取、部分失败停在原地、回退自身失败等）在 T02 提交 `63604ca3` 上测过，随 T05 一起移除。
- [ ] AC-5 盘点表逐仓写明纳入或排除原因、固定端口、固定共用目录、`$HOME` 下的共用写目录与写死的 runner 路径；没有未处置的跨仓冲突；负责人已核对。
- [ ] AC-6 live：切换后共用 runner 在 Gitea 侧禁用、服务停用；之后按 D2a 只带 `global` 标签重新启用，读回标签、在线状态与资源归属，且除 6 个专用 runner 外没有别的 runner 带 `ubuntu-latest`。清单内每个仓库只有一个可接单的 runner，作用域与标签正确、在线、未被禁用；当期有任务的仓库读回实际领取者。至少两个仓库的任务执行时间有重叠且由各自的 runner 领取；同一仓库先后触发的两个任务没有重叠。
- [ ] AC-7 live：实例服务的 cgroup 位于 `actrunners.slice` 之下，`cpu.max`、`memory.max`、`cpu.weight` 与 D5 一致；两仓任务重叠期间 `memory.events` 的 oom 与 oom_kill 不增加，服务没有重启。
- [ ] AC-8 live：记录改前与改后的排队与执行时间，统计口径见 verification。改后平台仓在自己没有前序任务时，触发到领取不超过 1 分钟（至少 3 次）；与平台任务重叠的业务仓 run，执行时间中位数不超过改前基线中位数的 1.3 倍（先按至少 2 次判定，第 3 次在下次自然重叠后补记；负责人 2026-12-25 决定）。改前基线取该仓 12-25 测试提速之后、切换之前完整跑了测试的 run（至少 3 次）；跳过测试的 run 与开发机休眠期间的 run 不计。
- [ ] AC-9 live：切换按 D2 的顺序做收敛核验，读回正确的服务状态、禁用状态与实际领取者；逐个核对跨越窗口的任务，没有丢失，也没有被打断却记为 success。虚拟机重启后自动启动的只有 6 个新实例与 Global runner，由 unit 的启用状态证明。不做现场回退演练（负责人 2026-12-25 决定），`rollback` 只由测试覆盖，现场从未运行过，并已随 T05 移除。
- [ ] AC-10 `01` 写明每仓 runner 与 Global runner 的 as-built、两种标签的用法、新增仓库步骤、排空与回退，并更新重建冒烟清单；`06` 的运维入口、忙闲判定、残留归属与清理复核改用新实例与 `status`，新增踩坑「仓库没有 runner 时任务一直排队」；README 未实施清单登记两处缺口；#456 收到路径变化的评论。
- [ ] AC-11 `aisoft check-change-documents` 通过；`aisoft classify --verify 489` 读回 `projected`；未参与实现的另一方提供者对整张票只读审查 PASS。整票审查 PASS 由负责人 2026-12-25 豁免：他 21:28（+08:00）在项目聊天答复「#489无需再审；批准#492」（消息 id `cmsg_01XBx4ZKP7wpjum5fhJ75idAW3aZa2exVWkHR3VkG95aiy`）；三次审查结论都是 FAIL，第 3 次之后的修改没有再审。前两项不豁免。

## 风险与回滚约束

- **切换影响全部仓库的 CI**：禁用共用 runner 到新实例就绪之间，所有仓库的新任务都在排队。选任务少的时段执行。回退步骤见 D2，不涉及数据。
- **标签写错**：没有专用 runner 的仓库写成 `ubuntu-latest`，任务会一直排队且没有报错；写成 `global` 就能跑。由 `01`、`06` 写明，模板另票修改。
- **`cutover`、`retire-shared`、`rollback` 是一次性迁移命令**：原共用 runner 改作 Global 之后，它们会误停或误用它。T05 已从工具中移除，见 D7。
- **漏掉仓库**：它的任务会一直排队且没有报错。由 AC-5 拦在切换之前；发现遗漏时补一次准备与注册即可。
- **多个重任务同时跑会互相拖慢**：总负载可能高于现在，本机其他会话的测试也共用同一颗 CPU。由 D5 的上限和 AC-8 的实测约束；
  AC-8 不达标时先调权重。
- **异常处置统一**：调权重后仍不达标，或出现 OOM、服务自行重启、任务异常取消，都立即停止验收，不再继续切换，保留现场并报告，
  缺省就地修复新 runner，继续按每仓独立 runner 运行（负责人 2026-12-25 决定）；只有负责人另行要求时才回退。
  回退一律按 D2 排空，任何情况下都不强停。
- **OrbStack 环境不支持某项 cgroup 控制**：`preflight` 读不回就停下，不带着无效的上限切换。
- **取消或到点后的残留进程**（#459 的已知缺陷）：后代进程不退出时，所在仓库的执行位会一直被占，最长没有上限，残留还会占用共享的 CPU、内存、端口和缓存。
  自动取消会让这种情况更常见。影响范围从全平台缩小到单个仓库，处置照 `06` §1.0.2。
- **共用缓存并发写入**：以前只有一个任务在写，以后不同仓库会同时写 `$HOME` 下的缓存。T03 先查，T04 在重叠运行后核对缓存完整性。
- **令牌**：仓库级注册令牌可以重复注册 runner，直到被重置。由负责人本人执行，注册完成后在仓库设置页重置。

## 接口、数据与兼容性影响

- 无 schema 或数据变化。对各仓库的 workflow 没有接口变化：标签、`HOME`、工具链路径与缓存路径不变。
- `$RUNNER_TEMP` 与工作目录的绝对路径改变。旧目录 `/opt/act-runner/.cache/act` 保留不动，本票不清理；#456 的回收范围须改为按实例计算。
- `orbstack.runner.status` 的输出格式不变，含义变为「Global runner 的状态」。

## 未决问题

无。D2a 由负责人 2026-12-25 追加。D2（停用共用 runner）、D4（沿用同一系统用户）与「broker 探针暂不扩展」是三处取舍，请负责人在确认点 1 一并确认。
