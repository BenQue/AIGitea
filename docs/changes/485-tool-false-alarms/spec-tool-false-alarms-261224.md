---
issue: 485
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/485
change_type: bugfix
requested_complexity: auto
assessed_complexity: small
effective_complexity: small
contract_effect: restore
confidence: high
risk_flags: []
depends_on: []
git_scope:
  - codex/tools/check-installed-drift.py
  - codex/tests/fixtures/installed-drift/test-installed-drift.py
  - codex/tools/platform-capabilities.py
  - codex/runtime/aisoft_capabilities/sources.py
  - codex/runtime/tests/test_capability_sources.py
  - docs/changes/485-tool-false-alarms/summary-tool-false-alarms-261224.md
  - docs/changes/485-tool-false-alarms/spec-tool-false-alarms-261224.md
branch: change/485-tool-false-alarms
created: 2026-12-24
updated: 2026-12-24
---

# #485 · 漂移检查和能力查询在正常环境里误报

[需求](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/485) · [判级](summary-tool-false-alarms-261224.md)

## 目标与原因

两个只读工具在正常环境里拒绝工作，不是真的发现了问题。

| 工具 | 现状 | 原因 |
|---|---|---|
| 漂移检查 | 主目录下有别的 change 工作树时，整个检查报 `RESULT ERROR`，原因是 `installer-set-mismatch` | 找安装脚本时没有跳过被 Git 忽略的 `worktrees/`。2026-12-24 在主目录实测，27 个候选里 18 个来自那里 |
| 能力查询 | 带 `GIT_EDITOR` 的会话里一律拒绝。`tests.test_capability_sources` 的 36 项里 3 项失败、26 项出错 | 看到 `GIT_PAGER` 以外的任何 `GIT_` 变量就拒绝。Claude Code 会话自带 `GIT_EDITOR=true` |

第一处让合并后的重装核对没法直接在主目录里跑，#468 收尾时只能另建临时检出。第二处让 #477 交付的查询在 Claude 会话里用不了。

## 范围与非范围

- 漂移检查找安装脚本时，跳过被检查目录最上层的 `worktrees/`。别处同名的目录照旧检查。
- 能力查询的两处环境检查都允许 `GIT_EDITOR` 存在，但不读它的值，也不传给 Git。其他 `GIT_` 变量照旧拒绝。
- 不改安装脚本、它们的指纹和漂移基线，不改使用包、规则文字、凭据和部署。合并后不用重装。
- 不放行别的编辑器或提示类变量。以后真的遇到再说。

## Acceptance criteria

- [ ] AC-1：被检查目录最上层的 `worktrees/` 里有带安装脚本的工作树时，漂移检查的输出和退出码，跟没有它时相同。
- [ ] AC-2：被检查目录自己多出或少了安装脚本，照旧报 `installer-set-mismatch`。放在更深一层、恰好也叫 `worktrees` 的目录里的安装脚本，照旧算多出来。
- [ ] AC-3：设了 `GIT_EDITOR` 时，能力查询的输出和退出码跟没设时逐字节相同。把它设成一个会留下痕迹的脚本，查询以后没有痕迹。
- [ ] AC-4：设了 `GIT_DIR`、`GIT_WORK_TREE`、`GIT_INDEX_FILE`、`GIT_OBJECT_DIRECTORY`、`GIT_ALTERNATE_OBJECT_DIRECTORIES`、`GIT_CONFIG_COUNT`、`GIT_SSH_COMMAND` 中的任何一个，照旧拒绝，错误文字不变。和 `GIT_EDITOR` 同时出现时也拒绝。
- [ ] AC-5：`tests.test_capability_sources` 在带和不带 `GIT_EDITOR` 的会话里都全部通过。漂移检查的测试、全量单测和 smoke 通过。

## 风险与回滚约束

- 漂移检查少看一个目录。`worktrees/` 被 Git 忽略，里面是别的分支的检出，不是本次检查的对象，它们自己的安装脚本由各自的检出去查。
- 回滚就是退回这次合并，没有数据和安装要处理。
