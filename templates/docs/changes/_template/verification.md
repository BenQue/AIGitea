---
issue: ISSUE_NUMBER
gitea_url: ISSUE_URL
change_type: CHANGE_TYPE
requested_complexity: auto
assessed_complexity: ASSESSED_COMPLEXITY
effective_complexity: complex
contract_effect: CONTRACT_EFFECT
confidence: CONFIDENCE
risk_flags: []
depends_on: []
status: pending
branch: change/ISSUE_NUMBER-SHORT-SLUG
created: YYYY-MM-DD
updated: YYYY-MM-DD
---

# Verification template

<!-- TEMPLATE_CONDITIONAL:
`## 交叉审查` 一节适用于平台仓 complex 变更、绑定了审方案方或审代码方的 Issue，以及承载阶段审查的 Issue；其余整节删除。
`## 部署验收` 一节只适用于实际部署或迁移的变更。不部署的变更**整节删除**，
不要保留标题再填「无」。声明 `verification` 的含义是「这次变更欠一份验证记录」，
不是「这次变更要部署」：判据见 `03` §3「何时声明 `verification`」，合并后的终态
见 `03` §11 的合取表——`deployment_lifecycle: none` 的仓库照样到 `completed`。
-->

## 基线与范围

- Commit SHA:
- 基线：`origin/main` =
- 环境:
- 本记录负责证明的 acceptance criteria:

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| 待执行 | NOT RUN | 待填写 |

命令与输出照实抄。改动前才观测得到的证据（基线状态、改动前后对比、先看着测试红）
只有写在这里才留得下来——改动合并后就无法重放。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 待填写 | 待填写 |

## 交叉审查

平台仓 complex 或绑定了审查角色的 Issue 保留本节（`03` §7「交叉审核」）。每轮一行，`exact head` 写 40 位 SHA。
绑定角色时轮次写 `方案-N`、`代码-N`；方案轮的「实现方」格填出方案方。「审查方」格注明实际型号与推理强度，
对应作者与审查方必须是不同 provider。
承载阶段审查的 Issue 同样保留本节：阶段审查轮次写 `阶段-N`，表下写范围的两个锚点（40 位）与覆盖的 Issue（路由表「审查节奏」）。
首次阶段审查以仓库首个提交为起点锚时，范围包含该提交本身的初始树（按对空树的 diff 审），表下注明。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | 待填写 | 待填写 | 待填写 | NOT RUN | 待填写 |

## 部署验收

仅当本次变更实际部署或迁移时保留本节；否则整节删除。

### 制品与环境

- Artifact:
- Environment:

### 重复部署

- 第一次：NOT RUN
- 第二次：NOT RUN

### 故意失败与回滚

- 失败场景：NOT RUN
- 停止/回滚结果：NOT RUN
- 数据恢复验证：NOT RUN

## 遗留风险与未完成项

合格标准：每条 acceptance criterion 都有一条真实执行过的命令或一次真实观测支撑；
不得把 `NOT RUN` 改写为通过；不可达的环境与未执行项在此显式写明。
