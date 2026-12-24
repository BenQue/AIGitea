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

- 基线：`origin/main` = `13d9fc890319c67758f1c6ff3f6e630550852218`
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

## 文档依据

- 仓库级 runner 的作用域，以及「仓库有自己的 runner 后仍可能使用实例级 runner」：<https://docs.gitea.com/usage/actions/runner/>
- `generate-runner-token --scope {owner}/{repo}`：<https://docs.gitea.com/administration/command-line/>，与本机 1.26.4 的 `--help` 一致。
- `concurrency` 自 1.26.0 起支持：<https://blog.gitea.com/release-of-1.26.0/>
- v1.0.7 的配置键 `runner.file`、`cache.dir`、`host.workdir_parent`：本机 `act_runner generate-config` 输出，三项都在；后两项留空时分别落在 `$HOME/.cache/actcache` 与 `$HOME/.cache/act/`。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01–T06 | NOT RUN | 合同未批准，尚未实施 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 到 AC-11 | NOT RUN | 尚未实施 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 合同审查 | Claude（合同作者） | 待填写 | 待填写 | NOT RUN | 待填写 |
| 1 | 待填写 | 待填写 | 待填写 | NOT RUN | 待填写 |
