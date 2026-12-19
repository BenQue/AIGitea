---
issue: 472
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/472
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
confidence: high
status: pending
depends_on: []
branch: change/472-delivery-session-handoff
created: 2026-12-19
updated: 2026-12-19
---

# #472 · 验证与独立审查

## 基线与范围

合同起点为 83cfd735d3810cbd8c2a0ba65ed8d802a5f37731。合同准备与独立方案审查先行，批准后才允许 T01。固定版本、命令和实际结果按阶段追加，报告原文与处置分开。

## 整批基线

```aisoft-execution
{"change_base":"83cfd735d3810cbd8c2a0ba65ed8d802a5f37731","tickets":{}}
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01、T02，AC-1 至 AC-14 | NOT RUN | 等待确认点 1 |
| S01 通信演练、S02 至 S07 反例与历史复核 | NOT RUN | 无演练消息、无运行结论 |
| 最终候选审核、PR CI、合并及安装读回、S08 真实回报 | NOT RUN | 分阶段核实，不提前登记 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high | caa4e1d498bb9fff8f564422a00e767a93d397c7 | FAIL | B1 前置票错误要求后置验收，T01 改为仅完整验 AC-3、AC-4，T02 保留全部十四项。待方案-2 复核。 |
| 方案-2 | Codex | Claude Opus 5.5 high | 9fa7222d77367123cc1468ccd2a6d50e64d416f2 | PASS | B1 已解决，N1–N8 均已处置，未发现新阻断。静态复核首轮至修订版的差异。 |

### 方案-1 处置

审核终端 t1g2，实际强度由调度回读，独立原报告 SHA256 为 9742af653577bddc7a688b5e037c4a9d490899d0235d2d1b332961ac19fa9300。静态审核，未实测通信。

- B1 对照 ticket_execution.py 的 completed 与 prepare_ticket 成立。前置票不能写部分完成，移出所有后置项，不改运行时。末票跨合并证据留待真实读回。
- N1 选择原 T01 写者重读后恢复核验、完成再交新会话 T02。N2 规定治理返修、未发布版本重新生成与停止边界。N3 补唯一整批基线，空票集不构成启动。
- N4 区分同 HEAD 不同阻塞。N5 核对能力表和归档冲突。N6 明确调度核对结果落点。N7 明列报告六项。N8 随确认点 1 核实角色、max 与通信对象、类别、交接和回读权限。

### 方案-2 复核与确认范围

原独立终端 t1g2，实际型号与 high 强度均由调度在 Herdr 状态栏读回。独立原报告 SHA256 为 14cc6a7eb0f21eb99bb0f9a1aa942907aa4c21e60cbfd5d1e6485103b05eba5e。审查只读，未运行测试。出方案方另核实合同解析、任务依赖、14 项覆盖、文档预检与判级。两轮独立原报告由调度保留，以上表中完整提交为准。

- 复核原结论「B1 已解决，N1–N8 均已处置，未发现新阻断。」
- 待确认者知悉：T02 治理返修后若还要改测试须按 Plan 停止裁决。确认点 1 逐项明确原调度和合法执行者（含合法接手）的发送及对应入站回读、S01 和 S05 核对原文交回、S08 结果评论权限。缺项停止相应动作。S08 评论只记录结论、版本与缺口，不含个人会话地址。
- 本次只补审查记录，未改 Spec 和 Plan。方案审查不代表合同启动、通信实测、实现验收或安装成功。
