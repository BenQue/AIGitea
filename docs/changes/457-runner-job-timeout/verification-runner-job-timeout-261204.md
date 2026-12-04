---
issue: 457
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/457
change_type: reliability
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - ci-change
depends_on: []
status: passed
branch: change/457-runner-job-timeout
created: 2026-12-04
updated: 2026-12-04
---

# Verification · #457 runner per-job 超时

## 基线与范围

- Commit SHA：交叉审查与 smoke 的候选 `b401d6ebcd2b85c6d5e375e975d7248d670c9487`；之后只追加本记录与 plan 的证据提交
- 基线：`origin/main` = `7ddd9b4f`（2026-12-04 broker `git.fetch.main` 读回）
- 环境：Mac 平台检出；gitea-ci VM（只读）；act_runner `gitea-runner version v1.0.7`
- 本记录负责证明的 acceptance criteria：AC-2 的事实依据、AC-7、AC-8、AC-9

## 改动前证据（合并后不可重放）

### 服务与执行位（2026-12-04 只读读回）

| Command / check | Result | Evidence |
|---|---|---|
| `orb -m gitea-ci bash -lc '/usr/local/bin/act_runner --version'` | PASS | `gitea-runner version v1.0.7` |
| `orb -m gitea-ci systemctl show act_runner -p ExecStart -p ActiveEnterTimestamp -p MainPID` | PASS | `ExecStart` 含 `daemon -c /opt/act-runner/config.yaml`；`ActiveEnterTimestamp=Mon 2026-11-23 00:28:07 CST`；`MainPID=528` |
| `ls -l /etc/systemd/system/act_runner.service.d/` | PASS | `10-config.conf`，`root root`，`Sep 5 22:46`，与 `01` §4.1 记录一致 |
| `cat /opt/act-runner/config.yaml`（会话身份，无 sudo） | 不可读 | `Permission denied`：会话读不到配置原文，原文读回须负责人 `sudo` |
| 负责人执行 `orb -m gitea-ci sudo cat /opt/act-runner/config.yaml`（2026-12-04，改值前） | PASS | `runner:` / `capacity: 1` / `timeout: 20m`，与 `01` §4.1 旧 as-built 一致 |
| 负责人执行 `orb -m gitea-ci sudo stat -c '%y' /opt/act-runner/config.yaml`（改值前） | PASS | `2026-09-05 22:46:24.180971195 +0800`，即文件创建时间，未被改过 |
| broker `orbstack.runner.status` | PASS | `execution.child_count 0`、`service.active_state active`、`main_pid 528` |

### 20m 时限下被截断的 job（反向证明的「改动前」一侧）

broker `--project localwms --operation gitea.actions.job.logs.read --job 3269`（2026-12-04 读回，返回体
`truncated: true`，保留首 16359 字节与尾 49078 字节）：

| 时间（UTC） | 日志行 |
|---|---|
| 13:04:32.087 | `gitea-ci-runner(version:v1.0.7) received task 3027 of job test` |
| 13:24:32 | 20m 时限应到点（无日志行） |
| 13:24:32 之后 | 测试输出继续，broker 摘录（中段被截断）里到点后有 443 行带时间戳的记录，含 teardown 与最终状态行 |
| 13:28:39.211 | `[checks] 全部通过 → 整体退出码 0` |
| 13:30:27.962 | `[with-test-postgres] teardown ok: no postgres process, no listening port, no temp datadir` |
| 13:30:28.134 | `##[error]this step has been cancelled: Process completed with exit code -1.` |
| 13:30:28.870 | `Job failed` |
| 13:30:28.914 | `context deadline exceeded` |

Issue #457 正文另列同一项目的 run 2852–2857（经 `gitea.actions.run.read` 读回）：成功的最长一个
19 分 08 秒，失败的最短一个 21 分 00 秒。有效时限落在这两者之间，与配置的 `20m` 一致。

### 到点语义的源码依据

上游 `https://gitea.com/gitea/runner`（原 `gitea/act_runner`，已改名），tag `v1.0.7` =
`f17b6b9fc3cdf32b046e96d6aa1e85398d91c9a4`，与 VM 二进制自报版本一致：

| 位置 | 事实 |
|---|---|
| `internal/app/run/runner.go:199` | `context.WithTimeout(ctx, r.cfg.Runner.Timeout)`：整个 job 共用一个截止时间 |
| `act/container/host_environment.go:316` | `exec.CommandContext(ctx, f)`，未设 `cmd.Cancel`、未设 `cmd.WaitDelay`：到点只对直接进程发 SIGKILL |
| `act/container/host_environment.go:320–322`；`act/runner/run_context.go:212,247` | `cmd.Stdout`/`cmd.Stderr` 是 `common.NewLineWriter` 生成的 writer 而非文件，Go 为它建管道；`Cmd.Wait()` 先回收进程、再等管道拷贝结束（Go 1.26 `os/exec`） |
| `act/container/host_environment.go:354–358` | executor 从 `*exec.ExitError` 取退出码；被信号杀死的进程 `ExitCode()` 为 `-1` |
| `act/container/host_environment.go:383` | 出错且 ctx 已结束时包装成 `this step has been cancelled: ...` |
| `act/container/util.go` `getSysProcAttr` | 非 TTY 时 `Setpgid: true`：步骤自成进程组，但取消时不按组杀 |
| `act/container/host_environment.go:457–458` `terminateRunningProcesses` | `runtime.GOOS != "windows"` 时直接返回：Linux 没有收尾杀进程 |
| `internal/pkg/config/config.go` | `allocate_pty` 缺省 `false`；本机配置未声明，走上面的非 TTY 分支 |

tag `v1.0.8`（`c749e52bb712bf8029bc8d9193297e32740305c6`，提交说明「kill Windows step process tree on cancel
to avoid hang (#1011)」）加了 `cmd.Cancel` 杀进程树与 `cmd.WaitDelay = 10s`，**只在
`runtime.GOOS == "windows"` 分支**。更新的 tag 本次未核对。

与 live 日志逐条对得上：到点后测试进程（直接进程的后代）照常输出 4 分钟；`with-test-postgres` 的
teardown 正常执行，说明包装脚本没有被杀；最后一个管道写端关闭、输出拷贝结束后 `Wait()` 才返回，退出码 `-1`。
#228 记录的 task 821 在默认 3h 时限下阻塞 4h19m，与这一机制相容（当时没有记录是谁持有输出管道）。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| 改值前空闲快照（会话只读） | PASS | 2026-12-04 20:00:16 +0800：`orbstack.runner.status` `child_count 0`、`last_task` 3036（19:51:04 +0800 领取）；`cgroup.procs` 只有主进程 `528`。快照不能证明执行位空闲（见 `01` §4.1），job 3278 恰在 20:00:16 结束 |
| 第一次重启前空闲快照（会话只读） | PASS | 约 20:00:39 +0800（`last_task.age_seconds` 575，晚于 20:00:27 改值、早于 20:00:42 第一次重启）连续三次：`child_count 0`、cgroup 只有 `528`、`last_task` 仍是 3036 |
| 负责人 `orb -m gitea-ci sudo sed -i 's/^  timeout: 20m$/  timeout: 45m/' /opt/act-runner/config.yaml` | PASS | 无输出（预期） |
| 负责人 `orb -m gitea-ci sudo cat /opt/act-runner/config.yaml`（改值后、重启前） | PASS | `runner:` / `capacity: 1` / `timeout: 45m` |
| 负责人 `sudo systemctl restart act_runner` | PASS | 由下一行读回证明 |
| `orb -m gitea-ci systemctl show act_runner -p MainPID -p ActiveState -p SubState -p ActiveEnterTimestamp -p ExecStart` | PASS | `ActiveEnterTimestamp=Fri 2026-12-04 20:00:42 CST`；`MainPID=1580803`；`active/running`；`ExecStart` 仍为 `act_runner daemon -c /opt/act-runner/config.yaml` |
| broker `orbstack.runner.status`（重启后） | PASS | `status PASS`，`service.active_state active`，`main_pid 1580803`；重启后 20:01:01 +0800 领取 LocalWMS task 3037 |
| 第一次重启（20:00:42）没有杀掉 job | PASS | task 3036 = LocalWMS run 2862 / job 3278（PR 516 前一提交 `9bfc676e`）于 20:00:16 结束，日志 `[checks] 全部通过 → 整体退出码 0`、`Job succeeded`，早于重启 26 秒 |
| **第二次重启（20:01:36–37）杀掉了一个 job** | **FAIL（操作事故）** | journal：20:01:01 新主进程 1580803 领 task 3037；20:01:36 `Stopping`、20:01:37 `cancelled in progress jobs during shutdown`、新主进程 1582688。task 3037 = LocalWMS PR 516 head `3f747b7` 的 run 2863 / job 3279：36 秒，测试跑到 `test/zone-putaway-http.test.mjs`，日志末尾 `##[error]this step has been cancelled: Process completed with exit code -1.` / `Job succeeded` / `context canceled`，Gitea `conclusion: success`。**假绿**。20:0x 已通知 LocalWMS W2 调度会话与 #515 会话重跑 |
| 当前生效状态（第二次重启后） | PASS | `ActiveEnterTimestamp=Fri 2026-12-04 20:01:37 CST`，`MainPID=1582688`，`NRestarts=0`；`cgroup.procs` 只有 1582688；`orbstack.runner.status` `child_count 0`；配置仍是 `timeout: 45m`（文件未再改） |
| 负责人 `orb -m gitea-ci sudo stat -c '%y' /opt/act-runner/config.yaml`（改值后，第一次读） | PASS | `2026-12-04 20:00:27.057224349 +0800`：晚于改值前 mtime，早于第一次重启 20:00:42 |
| 负责人 `orb -m gitea-ci sudo stat -c '%U:%G %a %y' /opt/act-runner/config.yaml`（20:23 后再读） | PASS | `gitea-runner:gitea-runner 644 2026-12-04 20:01:12.789789861 +0800`：属主权限与改动前一致；mtime 变为 20:01:12.79，是 20:01:12 第二次执行同一条 `sed`（锚定 `20m` 已无匹配，内容不变，GNU `sed -i` 仍重写文件）。仍早于当前服务实例激活时间 `20:01:37.629998`（`systemctl show --timestamp=us`），回读判据成立；负责人同时再读 `sudo cat` 仍为 `capacity: 1` / `timeout: 45m` |
| 配置文件属主与权限 | PASS | 见上一行：`gitea-runner:gitea-runner 644` |
| `bash codex/tests/smoke.sh`（HEAD `b401d6ebcd2b85c6d5e375e975d7248d670c9487`，交叉审查 R5 PASS 的候选） | PASS | 46 个 runtime 测试 `OK`、`Codex platform static smoke checks passed.`、rc=0。此前 `af2f37cf` 红于站点值守卫、`efac076f` 红于 README 版本号守卫，均已修复；`5624d9c8` 全绿 |
| `aisoft check-change-documents` | PASS | `result: changes=210 pass=2 gap=0`（每次提交后复跑） |
| `aisoft classify --apply 457` / `--verify 457` | PASS | 2026-12-04 确认点 1 后 apply；verify 读回 `result: projected`、`reliability` / `complex`；最终 head 上复读见下一次提交 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | `01` §4.1 as-built 表与配置全文为 `45m`、读回日期 2026-12-04；「为什么是 `45m`」段（diff review，交叉审查 R1 已核） |
| AC-2 | PASS | `01` §4.1「到点时实际发生什么」段；旧句「截到 20 分钟」已删；依据见上文源码表与 job 3269 |
| AC-3 | PASS | `01` §4.1「共用执行位的最坏占用」三档表与排队段 |
| AC-4 | PASS（静态） | `01` §4.1 回读、改值（第 0 步改值前快照）、回滚命令，快照局限，Gitea 禁用排空（只等已领取的 task、恢复维护前状态），按旧实例 ID 的重启后核对。现场按当时的早期版本取了改值前快照：会话只读快照见上表「改值前空闲快照」一行，负责人另自行调用一次 broker 读回 `child_count 0`；负责人执行了 sed、配置回读与重启（见上表，未先禁用 runner、重启了两次）；排空与重启后核对的新步骤只做了静态核对与命令试读（`--timestamp=us`、`_SYSTEMD_INVOCATION_ID` 在 VM 上无 sudo 可读），未在一次真实重启中走完 |
| AC-5 | PASS | `06` §1.0.1 阈值改引 `01` §4.1 实测、例外段；§1.0.2 归属核对与按进程组清理；踩坑 35、36（`origin/main` 最大编号 34） |
| AC-6 | PASS | README「未实施清单」新增一行，承载「无」，指向 `01` §4.1 与 `06`「CI 停滞判定」 |
| AC-7 | PASS | 配置 `45m`、属主权限 `gitea-runner:gitea-runner 644`、最新 mtime 20:01:12.79 早于当前实例激活 20:01:37.63、`ExecStart` 带 `-c`、runner `PASS`；Issue 评论 http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/457#issuecomment-22423  |
| AC-8 | PASS | 改动前：负责人 `sudo cat` 读回 `20m`、job 3269 在 20m 被截断；改动后：读回 `45m` 与重启时间。可选增强「超过 20 分钟仍成功的 job」本次未取得 |
| AC-9 | PASS | smoke 全绿（`b401d6eb`）、`check-change-documents` PASS、`classify --verify` `projected`、交叉审查 R5 PASS（`b401d6eb`）；本记录提交后的最终 head 只改本文件与 plan |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude（Opus 5.5 high） | Codex（`gpt-6.2-astra`，`model_reasoning_effort=high`，只读沙箱；Herdr 空间「AISoftPlatform #457 审核」terminal t15k，状态栏读回 GPT-6.2-Astra high） | `41ddd5b6661989a69100c1c3752a20e6ce75bfc7` | FAIL | P1×2（快照当空闲证明；进程组清理缺归属核对）、P2×5、P3×1，实现方在 `c703dc9d` 提交第一轮处置，逐项复核结果见 R2 |
| 2 | 同上 | 同上（同一会话） | `c703dc9d35ad28d75c96d69eaacb92243a395c97` | FAIL | R1-2、R1-6 已解决；P1：Gitea 1.26.4 可禁用 runner，「没有排空手段」写错；P2：无上界措辞未统一、journal 核对未绑定服务实例、取消原因混写、本表与 AC 记录矛盾；P3：激活时间精度。实现方在 `0a77bc9f` 提交处置，逐项复核结果见 R3 |
| 3 | 同上 | 同上（同一会话） | `0a77bc9f52c150964ce253e31a69b040dc6bce06` | FAIL | R2 的 journal 实例绑定与时间精度已解决；P1：排空应只等已领取的 task/job，并恢复维护前启用状态；P2：改值前快照缺步、Gitea 主动取消的交叉引用落空、R1 行与 R2 冲突；P3：`Wait()` 返回时机措辞。实现方在 `b3290df6` 提交处置，复核见 R4 |
| 4 | 同上 | 同上（同一会话） | `b3290df695f067b0fd57d44a9c55a637596a1ecd` | FAIL | R3 五项中四项已解决；P1：禁用后须从 Gitea runner 详情页核对最新分配的 task，不能用旧 `last_task`；P3：AC-4 快照执行者归属。实现方在 `b401d6eb` 提交处置，复核见 R5 |
| 5 | 同上 | 同上（同一会话） | `b401d6ebcd2b85c6d5e375e975d7248d670c9487` | **PASS** | R4 的 P1、P3 已解决，本次增量未发现新问题；结论行由审查方按要求原样复述「结论：PASS b401d6eb…」 |

## 遗留风险与未完成项

- Linux host executor 到点不终止进程树：本票只文档化，不修复；修复建议另立 Issue（待负责人决定）。
- 不构造「超过 45m 被截断」的 job：那会占住全平台唯一执行位 45 分钟以上。
- 应用时多执行了一次重启，导致 LocalWMS PR 516 一个 job 假绿（见上表）。已据此在 `01` §4.1 写明「只重启一次」与误重启后的核对办法，`06` 加踩坑 36，README 未实施清单同一行补上「关停取消被记成 success」。修复属上游/另立 Issue，本票不做。
