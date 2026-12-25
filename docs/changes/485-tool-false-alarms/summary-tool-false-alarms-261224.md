---
issue: 485
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/485
change_type: bugfix
requested_complexity: auto
assessed_complexity: small
effective_complexity: small
contract_effect: restore
reason: 两个只读检查工具在正常环境里误拒，恢复它们原本的用途，改动局部，可以直接退回。
risk_flags: []
required_docs:
  - summary
  - spec
documents:
  summary: summary-tool-false-alarms-261224.md
  spec: spec-tool-false-alarms-261224.md
route_provider: claude
route:
  process: small-direct
  tier: standard
  effort: high
  skills: verification-before-completion
  method: debug-first
  verify: targeted
  review: human-merge
  confirm: 2
confidence: high
override_reason: effort 由 R5 的 medium 改为 high。负责人 2026-12-24 确认平台改进按选型表 V1.0，Claude 常规开发用 Sonnet 5.6 / high。
depends_on: []
status: pr-open
branch: change/485-tool-false-alarms
pr_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/pulls/491
created: 2026-12-24
updated: 2026-12-25
---

# #485 · 漂移检查和能力查询在正常环境里误报

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/485
- 状态见 front matter `status`，PR 见 `pr_url`，文档见 `documents`。需求、范围、验收与风险只写在 [Spec](spec-tool-false-alarms-261224.md)。

## AI 判级

```yaml
change_type: bugfix
requested_complexity: auto
assessed_complexity: small
effective_complexity: small
contract_effect: restore
reason: 两个只读检查工具在正常环境里误拒，恢复它们原本的用途，改动局部，可以直接退回。
risk_flags: []
required_docs:
  - summary
  - spec
confidence: high
override_reason: effort 由 R5 的 medium 改为 high。负责人 2026-12-24 确认平台改进按选型表 V1.0，Claude 常规开发用 Sonnet 5.6 / high。
```

### 判级证据

- 两处都是既有工具的误拒，修好后回到原来的用途，没有新功能，也不改规则文字、使用包、安装脚本和凭据。
- 能力查询放行的只是 `GIT_EDITOR` 一个名字。它不影响读哪个仓库、对象、索引或配置，工具执行 Git 时本来就清掉所有 `GIT_` 变量。其他变量照旧拒绝，所以没有放宽来源核对。
- 证据可以由差异、定向测试和必需 CI 复现，不需要 Verification。

### 缺失的 acceptance criteria 或决策

- 无。

## 确认点 1

- 负责人 2026-12-24 22:56 在项目线程答复「这两份合同开工 #485 和 #486」。之前 21:48 已同意立一张小票修这两处误报。
- 授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。提交唯一最终 PR 前还要确认点 2。

## 确认点 2

- 总控会话 2026-12-25 09:47 在项目线程问：「要我提交 #478 的 PR，等它合并后再提交 #485 的 PR 吗？」负责人 10:20 答复：「按你的建议办」。#478 已合并（PR 490），轮到本票。
- 授权范围是整合主干、提交唯一最终 PR 和修它的 CI，不含合并、安装和部署。

## 执行结果

2026-12-24 实施并验证，代码提交 `cbe207f3d6a159e0be57aaa98f373e9aa1265185`。下表的验证都在这个提交上跑。其后只增加本节。

### 改动

- 漂移检查：找安装脚本时跳过被检查目录最上层的 `worktrees/`。
- 能力查询：两处环境检查放行 `GIT_EDITOR` 这一个名字。
- 能力查询的命令行入口：它自己的 `git` 子进程原先继承调用方环境，现在去掉所有 `GIT_` 变量。上面判级证据里“执行 Git 时本来就清掉所有 `GIT_` 变量”，改之前对这一处不成立，改后成立。不去掉的话，放行后 `GIT_EDITOR` 会传给 Git。
- 新增测试 6 项：能力查询 4 项，漂移检查 2 项。

### 先失败后通过

- 改实现前：能力测试带 `GIT_EDITOR` 时原 36 项是 3 项失败、26 项出错，去掉后全过。主目录用 `--source-only` 实跑报 `installer-set-mismatch`。新增的 AC-1、AC-3 测试失败。
- AC-2 和 AC-4 的反例改实现前就应当通过。另在临时副本里故意改坏三次确认它们拦得住：跳过任意深度的 `worktrees`、让 `GIT_EDITOR` 传给 Git、接受全部 `GIT_` 变量，对应测试都失败。

### 命令与结果

| 命令 | 结果 |
|---|---|
| `git diff --check` | 通过 |
| `python3 -B -m unittest tests.test_capability_sources`（带 `GIT_EDITOR=true`） | 40 项 OK |
| 同上，`env -u GIT_EDITOR` | 40 项 OK |
| `bash codex/tests/test-installed-drift.sh` | 48 项 OK |
| `env -u GIT_EDITOR` 全量单测 | 1036 项 OK |
| `env -u GIT_EDITOR bash codex/tests/smoke.sh` | 通过，rc 0 |
| 漂移检查实跑（`--source-only`，主目录之外的临时检出，最上层 `worktrees/` 里有 6 个安装脚本） | 起点版本 `RESULT ERROR`、`installer-set-mismatch`；本分支 `RESULT PASS` |
| 能力查询实跑（本会话，带 `GIT_EDITOR`） | markdown 与 json 都返回 0，16 个条目，没有缺口 |

没有跑：漂移检查对本机真实安装面的核对。本票不安装，实跑只用 `--source-only`。

### AC 对照

| AC | 结果 | 依据 |
|---|---|---|
| AC-1 | 通过 | 加上含全部安装脚本和一个多余脚本的最上层 `worktrees/` 前后，安装态与 `--source-only` 的输出和退出码逐字节相同 |
| AC-2 | 通过 | 少一个安装脚本（副本放在最上层 `worktrees/` 里也不算）、`codex/worktrees/` 里多一个，都报 `installer-set-mismatch`；别处多一个由原有测试覆盖 |
| AC-3 | 通过 | 带与不带的 markdown 输出和退出码逐字节相同；json 只差 `observed_at` 这个时钟字段。留痕脚本没有运行，记录环境的 `git` 替身没有收到 `GIT_EDITOR` |
| AC-4 | 通过 | 七个变量单独和加 `GIT_EDITOR` 都拒绝，两层错误文字不变 |
| AC-5 | 通过 | 见上表 |

### 整合主干

2026-12-25 整合到 `89565f1791b8bc2555d5f55c3a4e98a2ad6f0119`（#480 合并），普通合并提交 `5d8809f3538b07c110ef6e01ccb39f48535e7731`，无冲突。下表在这个合并提交上重跑，其后只增加本小节。

| 命令 | 结果 |
|---|---|
| `python3 -B -m unittest tests.test_capability_sources`（带 `GIT_EDITOR=true`） | 40 项 OK |
| 同上，`env -u GIT_EDITOR` | 40 项 OK |
| `bash codex/tests/test-installed-drift.sh` | 48 项 OK |
| `env -u GIT_EDITOR` 全量单测 | 1043 项 OK |
| `env -u GIT_EDITOR bash codex/tests/smoke.sh` | 通过，rc 0 |
| `git diff --check`（工作树与相对主干） | 通过 |
| `bash codex/tools/aisoft check-change-documents` | 通过 |

相对 `89565f17` 的净差异仍是本票 7 个文件。

2026-12-25 再次整合到 `8ee64a02af1691db80853e01a6397640f7434d5d`（#478 合并），普通合并提交 `e31c0c3156251f4ceb597b96fc76ec72f4582a3b`，无冲突，两边没有相同的文件。下表在这个合并提交上重跑，其后只增加文档记录。

| 命令 | 结果 |
|---|---|
| `python3 -B -m unittest tests.test_capability_sources`（带 `GIT_EDITOR=true`） | 40 项 OK |
| 同上，`env -u GIT_EDITOR` | 40 项 OK |
| `bash codex/tests/test-installed-drift.sh` | 48 项 OK |
| `env -u GIT_EDITOR` 全量单测 | 1454 项 OK |
| `env -u GIT_EDITOR bash codex/tests/smoke.sh` | 通过，rc 0 |
| `git diff --check`（工作树与相对主干） | 通过 |
| `bash codex/tools/aisoft check-change-documents` | 通过 |
| `bash codex/tools/aisoft classify --verify 485` | `projected` |

相对 `8ee64a02` 的净差异仍是本票 7 个文件。
