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
| T01 一次性 YAML 与分组核对，改前 | FAIL（预期） | 缺 `concurrency`，3 项 FAIL，rc=1 |
| T01 同一核对，改后 | PASS | workflow 名、job key、事件不变；组名与 spec D6 逐字一致；同一 PR 两个提交组名相同，另一 PR 与两个主干提交各不相同，rc=0。按 `a \|\| b` 语义代入，不是 Gitea 实跑 |
| T01 `env -u GIT_EDITOR bash codex/tests/smoke.sh` | PASS | rc=0，`Ran 1039 tests in 487.169s`，末行 `Codex platform static smoke checks passed.` |
| T02–T06 | NOT RUN | 待接手会话实施 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T01 三行结果；真实取消属 AC-2，未运行 |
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
    }
  }
}
```
