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
updated: 2026-12-24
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
| T01–T06 | NOT RUN | 合同未批准，尚未实施 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 尚未实施 |
| AC-2 | NOT RUN | 尚未实施 |
| AC-3 | NOT RUN | 尚未实施 |
| AC-4 | NOT RUN | 尚未实施 |
| AC-5 | NOT RUN | 尚未实施 |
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
