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
branch: change/457-runner-job-timeout
created: 2026-12-04
updated: 2026-12-04
---

# Implementation plan · #457 runner per-job 超时

## 全局约束与接口

- 取值固定为 `45m`，到点语义与处置方向以 spec「方案与决策」为准；改值、改语义都是合同冲突，停下升级。
- 会话不在 VM 上写任何东西、不重启服务。VM 应用与回滚由负责人执行；会话只给命令并只读读回。
- 文档里不出现项目名，业务项目按 `01` §4.1 既有写法匿名（「业务项目 C」）。
- `06` 踩坑编号是跨 PR 共享的手工编号，提交前与推送前各对照一次 `origin/main` 的最大编号。
- Txx 是唯一任务身份；执行入口为 `executing-plans`，完成核验用 `verification-before-completion`。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | `01` §4.1/§4.3、`06` §1.0.1/§1.0.2/踩坑、README §8 的文档改动 | - | done |
| T02 | 负责人应用 `45m` 后的读回与反向证明，回填 as-built 日期与 verification | T01 | done |
| T03 | 全量 smoke、文档检查、判级投影与 cross-provider 交叉审查 | T02 | done |

## T01：文档改动

- **交付/范围**：按 spec 范围改 `01-基础设施-VM-Gitea-Runner.md`、`06-运维手册与踩坑集.md`、`README.md`。
  as-built 表先写 `45m` 与「待读回」日期占位，T02 回填真实日期。
- **blocked_by**：无。
- **AC**：AC-1、AC-2、AC-3、AC-4、AC-5、AC-6。
- **接口/约束**：见全局约束。
- **验证**：`rg -n "20m|截到 20 分钟|345s" 01-基础设施-VM-Gitea-Runner.md 06-运维手册与踩坑集.md` 逐条复核残留是否属于历史叙述；
  `bash codex/tests/smoke.sh`。
- **Expected**：现行合同句里不再有 `20m` 作为当前值、不再有「截到 20 分钟」；历史叙述（#228、踩坑 25）保留原值；smoke 通过。
- **停止条件**：smoke 的文档钉子要求改动范围外的文件；合同冲突。

## T02：VM 应用后的读回与反向证明

- **交付/范围**：负责人按 `01` §4.1 应用后，会话只读读回并写 verification、回填 as-built 日期；Issue 评论记录读回。
- **blocked_by**：T01。
- **AC**：AC-1（日期）、AC-7、AC-8。
- **接口/约束**：读回只用 broker `orbstack.runner.status`、`orb -m gitea-ci systemctl show` 与负责人回传的 `sudo` 输出。
- **验证**：`orbstack.runner.status`；`systemctl show act_runner -p ActiveEnterTimestamp -p ExecStart`；负责人回传 `sudo cat /opt/act-runner/config.yaml` 与 `sudo stat -c %y`。
- **Expected**：配置 `timeout: 45m`、`capacity: 1`；重启时间晚于 mtime；runner `PASS`、active。不覆盖：一个超过 45m 的 job 被截断（不构造）。
- **停止条件**：负责人尚未应用 → 状态 `BLOCKED_EXTERNAL`，不写读回；读回与预期不符 → 停下报告。

## T03：闸门与交叉审查

- **交付/范围**：全量 smoke、`check-change-documents`、`classify --apply/--verify`、Codex 只读交叉审查，结论写入 verification。
- **blocked_by**：T02。
- **AC**：AC-9。
- **接口/约束**：交叉审查用 GPT Astra 6.2 high，经 Herdr 可见会话，空间「AISoftPlatform #457 审核」，审查固定候选 head。
- **验证**：`bash codex/tests/smoke.sh`；`codex/tools/aisoft check-change-documents`；`codex/tools/aisoft classify --verify 457`。
- **Expected**：smoke 退出 0；文档检查 PASS；两个维度 `projected`；审查 PASS 或发现已处置。
- **停止条件**：同一根因连续三次失败；审查发现超出合同。

## Expected touch points

- T01：`01-基础设施-VM-Gitea-Runner.md`、`06-运维手册与踩坑集.md`、`README.md`。
- T02/T03：本目录四份映射文档。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | diff review `01` §4.1；T02 读回日期 |
| AC-2 | diff review `01` §4.1 对照 verification 的源码与 job 证据 |
| AC-3 | diff review `01` §4.1 |
| AC-4 | diff review `01` §4.1 命令；T02 负责人按它执行的回传 |
| AC-5 | diff review `06`；对照 `origin/main` 踩坑最大编号 |
| AC-6 | diff review README §8 |
| AC-7 | T02 读回输出 |
| AC-8 | verification 的改动前/后证据 |
| AC-9 | T03 命令输出与交叉审查记录 |

## 执行证据

<!-- execution-evidence:start -->
- T01：provider claude，入口 `executing-plans`，会话读回 model claude-opus-5-5、effort high；`aisoft prepare-ticket 457 T01 --provider claude`
  回执 `ticket_base` = `1619a1510c81dc1e01afc2ffe3e647a7537811a9`；提交 `af2f37cf`。
- T01 Ruling：实现中发现 broker `orbstack.runner.status` 用 `ps --ppid <main_pid>` 只数直接子进程，到点后直接进程已被回收、
  残留进程挂到 `PID 1`，`child_count` 会读成 0 而执行位仍被占。spec 的空闲前提（`child_count == 0`）因此不充分；
  在 `01` §4.1 回读/改值命令与 `06` §1.0.1/§1.0.2 增加读 `act_runner.service` 的 `cgroup.procs`（只剩主进程才算空闲），
  不改 broker（非范围），broker 侧按 cgroup 计数并入 README 未实施清单同一行。依据：broker.py `--ppid`、VM 只读读回
  `KillMode=control-group`、`cgroup.procs` 无需 sudo 可读。若判断错：多一条无害的只读检查。
- T02 Ruling：负责人应用时 1 分钟内重启两次，第二次取消了 LocalWMS PR 516 的 job 3279，act_runner 把它记成 success（假绿）。
  决定：立即通知 LocalWMS 调度会话与 #515 会话重跑；把「只重启一次、误重启后用 journal 核对并重跑」写进 `01` §4.1 改值步骤，
  `06` 加踩坑 36，README 未实施清单同一行补这一缺陷。理由：它是本票改值步骤（AC-4）的直接风险，证据只在本次出现；
  修复（runner 升级）仍属另立 Issue 的提议。若判断错：文档多一段告警，无运行影响。
- T03 交叉审查 R1（Codex gpt-6.2-astra high，只读，Herdr 空间「AISoftPlatform #457 审核」terminal t15k，HEAD `41ddd5b6`）：FAIL，
  P1×2、P2×5、P3×1，全部接受并修复：快照不能证明执行位空闲（改写 `01` 回读说明、`06` §1.0.1 首行与例外段，重启加 Gitea Idle 与重启后核对）；
  按进程组清理前核对归属（`06` §1.0.2）；管道等待措辞收窄、#228 改为「相容」（`01`、踩坑 35、spec）；排队举例写明条件；
  重启后 journal 核对改为读上一实例最后领取、注明 journal 权限、措辞改「可能记成 success」；broker 用完整路径、sed 零匹配提示；
  verification 时间、属主权限 NOT RUN、AC 表与 Issue 评论定位；源码表补 run_context.go 与 ExitError 措辞、443 行。spec 只改措辞，AC 不变。
- T03 交叉审查 R2（同一会话，HEAD `c703dc9d`）：FAIL。P1：Gitea 1.26.4 可禁用 runner（已核上游 `models/actions/runner.go` `IsDisabled`、
  `routers/api/actions/runner/runner.go` 派任务前重读、VM `gitea --version` 1.26.4），改为先禁用排空再重启、读回后启用；
  P2：无上界统一为「持有输出管道写端且一直不关闭」（`01` 三档表与排队段、README）、#228 统一为「相容」；journal 核对改按旧实例
  `_SYSTEMD_INVOCATION_ID`（VM 上试读可用）并给出读不到时的交叉核对；取消原因分开写（步骤退出码、deadline、Gitea 取消/关停）；
  verification 交叉审查表填入 R1/R2、AC-4 改为静态核对并注明现场只走了早期版本；`06` §1.0.2 区分 run 已结束与执行位已释放。
  P3：激活时间改用 `--timestamp=us`。全部接受，spec 只改措辞、AC 不变。
- T03 交叉审查 R3（同一会话，HEAD `0a77bc9f`）：FAIL。P1：排空只等已领取的 task/job、记录并恢复 runner 维护前启用状态；
  P2：改值步骤补第 0 步改值前快照；补 Gitea 主动取消的记法、假绿限定为关停；verification R1 行改为「处置见 R2」；
  P3：`Wait()` 返回时机措辞。全部接受，AC 不变。
- T03 交叉审查 R4（同一会话，HEAD `b3290df6`）：FAIL。P1：禁用生效后从 Gitea runner 详情页核对最新分配的 task，不用旧 `last_task`
  （broker 认的领取日志晚于实际领取）；P3：AC-4 快照执行者分开写。全部接受，AC 不变。
- T03 交叉审查 R5（同一会话，HEAD `b401d6eb`）：PASS。smoke 在 `b401d6eb` 全绿；`check-change-documents` PASS；`classify --verify` projected。
  另记负责人 20:23 后补读：属主权限 `gitea-runner:gitea-runner 644`，mtime 20:01:12.79（第二次 sed 重写，内容不变）。
<!-- execution-evidence:end -->

## 部署与回滚

VM 配置改动不是应用部署，但需要回滚预案：把 `/opt/act-runner/config.yaml` 的 `timeout` 改回 `20m` 并重启 `act_runner`，
重启前同样确认 `execution.child_count == 0`。命令写在 `01` §4.1，证据写在 verification。
