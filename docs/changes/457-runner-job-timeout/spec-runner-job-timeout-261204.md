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
git_scope:
  - docs/changes/457-runner-job-timeout/summary-runner-job-timeout-261204.md
  - docs/changes/457-runner-job-timeout/spec-runner-job-timeout-261204.md
  - docs/changes/457-runner-job-timeout/plan-runner-job-timeout-261204.md
  - docs/changes/457-runner-job-timeout/verification-runner-job-timeout-261204.md
  - 01-基础设施-VM-Gitea-Runner.md
  - 06-运维手册与踩坑集.md
  - README.md
branch: change/457-runner-job-timeout
created: 2026-12-04
updated: 2026-12-04
---

# Spec · #457 调高 runner per-job 超时并更正到点语义

## 目标与原因

gitea-ci 上实例级 act_runner 的 `runner.timeout` 是 `20m`（#228）。一个业务项目的全量测试步骤已到
1019–1543 秒，job 17–26 分钟，2026-12-03 起它的 required CI 在测试全部通过后被
`context deadline exceeded` 取消，`main` 自己的 push run 也红了。

本票做三件事：

1. 把 `runner.timeout` 调到能容纳该项目全量测试的值，并更新 `01` §4.1 的 as-built、取值理由与回读命令。
2. 核实并写清「到点不终止步骤进程」的真实语义：时限对正常结束的慢 job 有效，对卡死的 job 没有约束力。
3. 写清调高时限对共用执行位（`capacity: 1`）最坏占用时长的影响。

## 方案与决策

**取值 `45m`**。依据（实测见 verification）：

- 已观测最长的完整 job 约 26 分钟（测试步骤 1543s）。同一天内该步骤耗时在 1019–1543s 之间，
  其中内容相同的空提交重跑也差约 9%（1246s 对 1355s）；不排除用例本身仍在增长。
- `45m` 是 26 分钟的约 1.7 倍，能再容纳一次约 50% 的耗时增长；该项目另有缩短测试的项目侧 Issue，
  两者互不依赖，本值不以那边成功为前提。
- 上界取「不到 1 小时」：执行位是全平台共用的唯一一个，一个能正常结束的慢 job 最多把其他仓的 CI
  推迟 45 分钟。比它更大的值换不来更多容纳能力，只放大排队代价。
- 仍远低于 Gitea 侧 `ENDLESS_TASK_TIMEOUT` 的内置默认 3h，不会先被 Gitea 侧截断。

**到点语义（已由源码与 live 日志核实）**：act_runner v1.0.7（`gitea.com/gitea/runner` tag v1.0.7，
`f17b6b9fc3cdf32b046e96d6aa1e85398d91c9a4`）的 Linux host executor 用 `exec.CommandContext` 启动
每个步骤，步骤进程以 `Setpgid` 自成进程组。超时到点时 Go 只对**直接进程**发 SIGKILL，不杀进程组；
步骤的 stdout/stderr 是 Go 侧的管道，未设 `WaitDelay`，`cmd.Wait()` 要等管道的所有写端关闭才返回。
所以到点后：

- 后代进程不受影响，照常运行；
- 持有输出管道写端的后代全部退出（或关闭输出）后，该步才被记为 cancelled，退出码 `-1` 是被信号杀死的直接进程；时限到期时 job 随后记为失败（`context deadline exceeded`）；
- 持有写端的后代如果卡死不退出，执行位被无限期占住，`runner.timeout` 不提供任何上界。

上游 v1.0.8 的修复（`cmd.Cancel` 杀进程树 + `WaitDelay`）只覆盖 Windows。

**处置方向**：本票只把上述语义写进 `01` §4.1、`06` 踩坑与 §1.0.1/§1.0.2，并在 README「未实施清单」登记
「Linux host executor 到点不终止进程树」这一缺口。修复（升级 runner 到含 Linux 修复的版本，或平台侧看门狗）
是新的能力，向负责人提议另立 Issue，本票不建票、不实现。

## 范围与非范围

**范围**：

- `01` §4.1：as-built 表与配置全文改为 `45m`（以负责人 VM 读回为准）、取值理由、超时语义、最坏占用时长、
  应用与回滚命令、回读命令；§4.1 实测量级表补该业务项目一行；§4.3 引用 `20m` 的句子同步；来历表加一行。
- `06`：§1.0.1 判定表的「停滞」阈值改为引用 `01` §4.1 的每仓实测与超时值；§1.0.2 补「按进程组杀」；
  踩坑表新增一行。
- `README.md` §8「未实施清单」加一行。
- 本票的 summary、spec、plan、verification。

**非范围**：

- 不改 `capacity`，不改 Gitea `app.ini`，不钉 Gitea 侧清理超时（已在未实施清单）。
- 不升级 act_runner，不写看门狗，不新增 broker typed 操作。
- 不改任何项目的 workflow 或测试。
- 会话不在 VM 上改配置、不重启服务；VM 动作由负责人执行。

## Acceptance criteria

- [ ] AC-1 `01` §4.1 的 as-built 表与配置全文写 `runner.timeout: 45m`，注明读回日期；写出取值理由（已观测最长 job、浮动幅度、倍数、上界理由）。
- [ ] AC-2 `01` §4.1 写出 Linux host executor 的到点语义（只杀直接进程、后代照常运行、全部退出后才记 cancelled 且退出码 -1、卡死则无上界），引用上游 tag 与 commit、源文件，以及 live job 证据；删除「把一次停滞的代价截到 20 分钟」这一不成立的表述。
- [ ] AC-3 `01` §4.1 写出共用执行位的最坏占用：正常结束的慢 job 上界约为超时值，到点后仍可能多占到后代自然退出为止，卡死则无上界；以及排队对其他仓的影响。
- [ ] AC-4 `01` §4.1 给出应用、回滚与回读命令：改值前后各确认 `execution.child_count == 0`，读回配置内容、服务重启时间晚于配置修改时间、`-c` 仍在 `ExecStart`。
- [ ] AC-5 `06` §1.0.1 的停滞阈值不再写死「全平台 345s」；§1.0.2 写明按进程组清理；踩坑表新增一行记录本次现象、根因与处置。
- [ ] AC-6 README「未实施清单」登记 Linux host executor 到点不终止进程树的缺口，承载写「无」，合同指向 `01` §4.1。
- [ ] AC-7 负责人在 VM 上应用 `45m` 并重启后，会话读回：配置为 `45m`、服务 `ActiveEnterTimestamp` 晚于配置 mtime、`orbstack.runner.status` 为 `PASS` 且服务 active；读回结果写进 verification 与 Issue 评论。
- [ ] AC-8 反向证明：verification 同时记录改动前的有效时限证据（20m 下被截断的 job）与改动后的证据（读回 `45m`；条件允许时再加一个耗时超过 20 分钟仍成功的 job）。
- [ ] AC-9 `bash codex/tests/smoke.sh` 通过；`aisoft check-change-documents` 通过；`aisoft classify --verify 457` 读回 `projected`；未参与实现的另一方提供者对候选 head 只读交叉审查 PASS。

## 风险与回滚约束

- **重启会杀掉正在跑的 job**：重启前必须读到 `execution.child_count == 0`，否则等待或与负责人商定。
- **配置写错导致 runner 起不来**：全平台 CI 停摆。应用后立即读回 `service.active_state` 与一次空闲判定；
  回滚是把值改回 `20m` 再重启，命令写在 `01` §4.1。
- **排队代价变大**：一个能在时限内结束的 job 对排在后面的其他仓最多多占 25 分钟（`45m` 对 `20m`），已写进文档，属已知取舍。
- 文档回滚：revert 本 PR。VM 值与文档不一致时以 VM 读回为准，并立即修文档。

## 接口、数据与兼容性影响

- 无接口、schema 或数据变化。
- 影响面是全平台所有使用 gitea-ci runner 的仓库：此前在 20m 被截断的 job 现在可以跑完；
  原本在 20m 内结束的 job 行为不变。
- 不影响 Gitea 侧任何超时；45m 低于其 3h 内置默认。

## 未决问题

无。是否另立 Issue 修复 Linux host executor 的进程树终止，是向负责人提出的建议，不改变本票实现方向。
