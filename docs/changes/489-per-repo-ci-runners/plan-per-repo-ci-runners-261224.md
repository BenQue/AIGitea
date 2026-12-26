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
branch: change/489-per-repo-ci-runners
created: 2026-12-24
updated: 2026-12-25
---

# Implementation plan · #489 每仓 runner 与自动取消

## 全局约束与接口

- 取舍以 spec「方案与决策」D1–D7 为准。会话在 VM 上只做只读读回；`repo-runner.sh` 的全部 `--apply`、Gitea 侧禁用与恢复由负责人执行。
- 会话不接触注册令牌，不要求负责人粘贴令牌或 `.runner` 内容。
- 平台分册、脚本与测试里不写业务项目名；仓库清单放在 VM 上，仓内只写匿名称呼与平台仓自己。
- 不改使用发布包成员。每票提交前用 `usage/bundle.json` 的成员清单核对改动文件。
- 本机同时有其他会话在跑测试：全量单测与 smoke 分片时，同时运行的测试进程不超过 4 个。
- `06` 的踩坑编号与 #480、#483、#487 共享，整合时从 `origin/main` 重建自己的行。
- 合入顺序不固定，先完成的先合；`06` 与 README 的重叠由后合的一方逐行整合。
- 审查只做两次：确认点 1 之前审合同，确认点 2 之前审整张票，各最多两轮。
- 执行入口 `executing-plans`，完成核验 `verification-before-completion`。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 平台 `ci.yml` 自动取消（治理步骤，独立提交后停止） | - | done |
| T02 | `repo-runner.sh`、测试与 smoke 接入 | T01 | done |
| T03 | 仓库盘点与冲突检查，负责人核对 | T01 | done |
| T04 | 现场准备、注册、切换、回退演练与实测 | T02, T03 | done |
| T05 | `01`、`06`、README 的 as-built 与缺口登记 | T04 | done |
| T06 | 全量闸门、整票审查、确认点 2 候选 | T05 | pending |

## T01：平台 `ci.yml` 自动取消

- **交付/范围**：在 `.gitea/workflows/ci.yml` 加 workflow 级 `concurrency` 与一段说明注释。只改这一个文件和本票文档。
- **blocked_by**：无。
- **AC**：AC-1。
- **接口/约束**：表达式与 spec D6 逐字一致；`name`、job key、触发事件不动。
- **验证**：解析 YAML 核对 concurrency 与三个 context 组成部分；用一次性脚本按上游求值规则代入同 PR、不同 PR、两个不同主干提交，列出组名；`bash codex/tests/smoke.sh`。
- **Expected**：workflow 名仍为 CI，job key 仍为 verify；只有同一 PR 的组名相同；smoke 退出码为零。不覆盖真实取消，留给最终 PR 上的读回。
- **停止条件**：独立提交后 STOP，由 fresh run 重读合同、治理 diff 与规则后继续。

## T02：`repo-runner.sh`、测试与 smoke 接入

- **交付/范围**：新增 `codex/tools/repo-runner.sh` 与 `codex/tests/test-repo-runner.sh`，接入 `codex/tests/smoke.sh` 的语法、ShellCheck 与执行区。
- **blocked_by**：T01。
- **AC**：AC-4。
- **接口/约束**：子命令与缺省只出计划的行为见 spec D7，切换与回退的步骤边界见 D2。测试用临时根目录和假的 `systemctl`、`act_runner`、`gitea` 命令，不碰真实服务。先写失败用例再写实现。
- **验证**：`bash -n codex/tools/repo-runner.sh`；`shellcheck codex/tools/repo-runner.sh codex/tests/test-repo-runner.sh`；`bash codex/tests/test-repo-runner.sh`；在 VM 上只读运行 status。
- **Expected**：测试在 Mac 自带的 bash 与 CI 的 bash 上都通过；删掉残留检查、两次读数比对、标签核对或「部分失败停在原地」任一处，对应用例变红；`status` 与 `orbstack.runner.status` 对共用 runner 的读数一致。
- **停止条件**：独立提交后 STOP；令牌无法只经标准输入传递时停下报告。

## T03：仓库盘点与冲突检查

- **交付/范围**：按 spec D3 列出仓库并写明纳入或排除原因，逐个记录 `runs-on`、固定端口、固定共用目录、`$HOME` 下的共用写目录与清理动作、写死的 runner 路径，写入 verification。只读。
- **blocked_by**：T01。
- **AC**：AC-5。
- **接口/约束**：读各仓已取回的远端分支，不进入其他会话的 worktree，不改业务仓。
- **验证**：对各仓活动分支 git grep 两类 workflow 目录与 CI 脚本；runner 日志里近期领取过任务的仓库都在清单内；负责人在管理页核对仓库总表、排队任务与现有 runner 列表。
- **Expected**：清单与日志、管理页一致。没有跨仓冲突；有冲突时列出处置。
- **停止条件**：跨仓冲突需要改业务仓的 workflow，或发现另有能匹配同一标签的 runner 时停下，交负责人决定。

## T04：现场切换与实测

- **交付/范围**：负责人按命令执行准备、注册、预检与切换；会话只读读回并记录排队与执行时间。
- **blocked_by**：T02、T03。
- **AC**：AC-6、AC-7、AC-8、AC-9。
- **接口/约束**：步骤与顺序见 spec D2，每一步先读回再走下一步。依次为切换、读回、回退、读回、再切换。每次停服务之前都要有 Gitea 侧禁用、排空与收敛核验的证据；每次恢复接单都要核对禁用状态已解除。
- **验证**：repo-runner.sh status；cgroup 归属与 cpu.max、memory.max、cpu.weight、memory.events 读回；gitea.actions.run.read 里 jobs[] 的 runner_name 与起止时间；跨越窗口的任务逐个核对日志完成标记；重叠运行后核对共用缓存。
- **Expected**：每仓任务由自己的 runner 领取，两仓任务时间重叠，上限生效且没有 OOM，耗时满足 AC 的阈值。不覆盖：三个以上重任务同时跑的情形，如实记录。
- **停止条件**：排空证据不足、上限读不回、有任务无人领取、出现 OOM、服务自行重启或任务异常取消、耗时阈值在调权重后仍不满足。处置见 spec「异常处置统一」。

## T05：文档 as-built 与缺口登记

- **交付/范围**：`01` §4 与重建冒烟清单改为每仓 runner，「排空」一段补收敛核验；`06` 的运维入口、忙闲判定、残留归属、清理复核与一条踩坑；README 未实施清单两行；给 #456 评论目录变化。
- **blocked_by**：T04。
- **AC**：AC-10。
- **接口/约束**：数值以 T04 读回为准；历史叙述保留原值；README 按分册约定不手写日期版本。
- **验证**：`rg -n '唯一执行位|共用执行位|capacity: 1|act_runner\.service|orbstack\.runner\.status|为 Idle' 01-基础设施-VM-Gitea-Runner.md 06-运维手册与踩坑集.md README.md` 逐条复核。
- **Expected**：现行合同句不再把共用 runner 写成现状，也不再用旧探针判断新实例。
- **停止条件**：需要改使用发布包成员才能自洽时停下。

## T06：闸门与审查

- **交付/范围**：全量 smoke、文档检查、判级投影、整票只读审查、审查证据索引一行、确认点 2 候选。最终 PR 上读回自动取消与必需检查；合并后读回主干 run，写进 Issue 评论。
- **blocked_by**：T05。
- **AC**：AC-2、AC-3、AC-11。
- **接口/约束**：审查方为 Codex，经 Herdr 可见会话，只读，固定候选 head，最多两轮。
- **验证**：`bash codex/tests/smoke.sh`；`codex/tools/aisoft check-change-documents`；`codex/tools/aisoft classify --verify 489`；gitea.actions.run.read 读最终 PR 的两个 head；gitea.commit.status.read 读最新 head。
- **Expected**：前三项通过；旧 head 的 run 为 cancelled，最新 head 的 run 与必需检查为 success。主干 run 只在合并后才有证据。
- **停止条件**：同一根因连续失败三次；审查发现超出合同。

## Expected touch points

- T01：`.gitea/workflows/ci.yml`。T02：`codex/tools/repo-runner.sh`、`codex/tests/test-repo-runner.sh`、`codex/tests/smoke.sh`。
- T05：`01-基础设施-VM-Gitea-Runner.md`、`06-运维手册与踩坑集.md`、`README.md`。T06：`docs/governance/review-evidence-index.md`。
- 各票：本目录四份映射文档。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | YAML 解析与分组核对；`bash codex/tests/smoke.sh` |
| AC-2 | 最终 PR 两个 head 的 `gitea.actions.run.read`；最新 head 的 `gitea.commit.status.read` |
| AC-3 | 合并后主干 run 读回，写进 Issue 评论 |
| AC-4 | `bash codex/tests/test-repo-runner.sh`，含反向证明 |
| AC-5 | 盘点表与负责人核对记录 |
| AC-6 | `repo-runner.sh status`；管理页 runner 列表；run 的 `jobs[].runner_name` 与起止时间 |
| AC-7 | cgroup 归属、上限与 `memory.events` 读回 |
| AC-8 | 改前改后耗时表 |
| AC-9 | 回退与切回两次读回；跨窗口任务核对表；unit 启用状态 |
| AC-10 | 文档复核 |
| AC-11 | 文档检查、判级读回、审查记录 |

## 执行证据

<!-- execution-evidence:start -->
T01 完成，记录见 verification 的执行围栏。
T02 完成，记录见 verification 的执行围栏。提交后按合同停止。
T04 的现场回退演练由负责人 2026-12-25 取消，AC-9 已在 spec 改写。上文 T04 与「部署与回滚」里关于回退演练的步骤不再执行；
正文保留原样，因为改动它会使已完成票的执行记录失效。
T03 完成，记录见 verification 的执行围栏。负责人用只读查询代替逐页核对。提交后停止，T04 由新会话接手。
T04 完成，记录见 verification 的执行围栏。AC-8 的样本数按负责人 2026-12-25 的决定，第 3 次待补记。
T05 完成，记录见 verification 的执行围栏。同时精简了 `repo-runner.sh`，依据见 spec D7。脚本提交后按治理规则停止，T06 由新会话接手。
<!-- execution-evidence:end -->

## 部署与回滚

改动落在 `gitea-ci` 的 CI 服务，不涉及应用部署。切换与回退按 spec D2，T04 现场各演练一次；
「部分实例启动失败」只在测试里覆盖，不在现场故意制造。共用 runner 的文件至少保留到合并后两周，删除另行决定。
