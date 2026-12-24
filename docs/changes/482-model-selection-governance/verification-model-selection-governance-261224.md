---
issue: 482
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/482
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - functional-change
  - platform-governance
  - agent-governance
depends_on: []
status: pending
branch: change/482-model-selection-governance
created: 2026-12-24
updated: 2026-12-24
---

# #482 验证记录

## 基线与范围

- 基线：2026-12-24 经 broker `git.fetch.main` 后，`origin/main` = `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`，作为 change_base。
- 环境：本机 Mac，worktree `worktrees/issue-482-model-selection-governance`。
- 合同起草会话：Claude Code，`get_session self` 读回 `claude-opus-5-6` / `high`（2026-12-24）。
- 本记录证明 AC-1 至 AC-6。合同已批准。

## 批准与型号记录

- 确认点 1：负责人 2026-12-24 在 AIGitea 项目线程「审核模型选型实施设计 R1」回复「同意并批准」，对应的问题是批准 #482 合同并开始本地实现，同时允许 T01 在切不到 Sonnet 5.6 时改用 Opus 5.6 / high。消息标识 `cmsg_01XBx4ZKP7wpjum5fhJ75idASno8EqZMQeZUtcHz8mCuJL`。
- T01 初选为 Sonnet 5.6 / high。开工前尝试切换本会话型号，被客户端钩子拒绝，提示须由用户在型号菜单中选择。按上述预授权，T01 目标改为 Opus 5.6 / high。
- 批准时重新取回主线，仍为 change_base。

## 起草阶段盘点

以下为 2026-12-24 的只读观察，T02 前须复核。

**历史路由卡**　主干共 35 张，22 张带 provider，其中 19 张 `effort: max`，#457、#470、#477 为 `high`。设计所写的 34、21、19 取自 `e8a31437`，差异来自 #477 合并。全部 35 份 Summary 的状态都是 `pr-open`，不能据此判断是否在途。

**历史回执中的路由表摘要**

| 摘要前 12 位 | 来源提交 | 出现次数 | 处理 |
|---|---|---|---|
| `e589e3f45d68` | `305978d2`（现行） | 14 | 本票存快照 |
| `503c0259104b` | `c2d4190e` | 2 | 可从 git 取回，不补存 |
| `850b91ae60b3` | `2ab74678` | 4 | 同上 |
| `184608fd3d35` | `9e03f834` | 10 | 同上 |

**平台仓在途合同**

| Issue | 状态 | 路由表摘要 | 核实程度 |
|---|---|---|---|
| #468 | 已批准，实现中 | 现行 | 已核实工作树文件，会话回执未核实 |
| #480 | 合同起草中，未批准 | 现行 | 已核实工作树文件 |
| #478 | 合同准备中 | 不适用 | 只读到 Issue 正文，未见工作树 |

**项目所用使用包**　取自各项目本机检出的远端跟踪主线，没有重新联网取回，可能落后。各项目在途合同未核实。

| 项目 | 版本 | 跟踪提交 | 技能落点 |
|---|---|---|---|
| HSDB | 1.8.0 | `36ab5b5`（2026-12-20） | `.agents`、`.claude` |
| LocalWMS | 1.27.1 | `da0cdac5`（2026-12-24） | `.agents`、`.claude` |
| SFMDigitalBoard | 1.8.0 | `3bb6b78`（2026-10-21） | `.agents`、`.claude`、`.cursor` |
| NewEMaint | 1.2.0 | `a3ecc09f`（2026-12-11） | 未见 |

**设计归档**　原件 SHA-256 `d4868095c7f9b601756282cc4827ae15d95aff83973488d5d86eaa3f1702545b`，归档件 `12c122dfbb3772b0473405619d007f670647de1c110fe8e58d8735b1ae4fa426`。差异只有链接，仓内链接改为相对路径，四处仓外链接改为文字说明。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01、T02 全部验证 | NOT RUN | 合同未批准 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 待核 | 未开始 |
| AC-2 | 待核 | 未开始 |
| AC-3 | 待核 | 未开始 |
| AC-4 | 待核 | 未开始 |
| AC-5 | 待核 | 起草阶段盘点已记录，待复核 |
| AC-6 | 待核 | 未开始 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex GPT-6.3-Astra / high（计划） | 待填写 | NOT RUN | 实现完成后进行 |

设计稿的两轮 Codex 审核发生在立票之前，对象是设计文件，不计入本表轮次。

## 执行记录

```aisoft-execution
{
  "change_base": "2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9",
  "tickets": {}
}
```

## 遗留风险与未完成项

- 设计修订 4 写入第 2 轮条件后未再送审。
- 各项目在途合同未盘点，项目版本未联网核对。
- required CI、合并后检查均未发生。
