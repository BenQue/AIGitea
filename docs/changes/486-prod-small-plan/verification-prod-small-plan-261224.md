---
issue: 486
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
depends_on: []
branch: change/486-prod-small-plan
created: 2026-12-24
updated: 2026-12-24
---

# #486 · 验证与审查记录

[Spec](spec-prod-small-plan-261224.md) · [Plan](plan-prod-small-plan-261224.md) · [判级](summary-prod-small-plan-261224.md)

## 基线与范围

- 写合同时的主干：`13d9fc890319c67758f1c6ff3f6e630550852218`，是 #482 的合并。实施的基线在建分支时另记。
- 本记录负责证明 AC-1 到 AC-9。项目升级和采用不在本票。

## 确认点 1

- 负责人 2026-12-24 21:48 同意治1提前做，22:56 在项目线程答复「这两份合同开工 #485 和 #486」。确认前已说明，这里用简版 Spec 加 Plan，和 R13 写的完整版 Spec 不同。
- 方案审查两轮，第 2 轮 PASS，两条建议已采纳。之后只按负责人 22:52 的决定改了审查安排，没有再送审。
- 授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。提交唯一最终 PR 前还要确认点 2。

## 整批基线

分支从下面的起点建立。合同迁入、G0、读表和归档都算进整张票审核的范围。

```aisoft-execution
{
  "change_base": "13d9fc890319c67758f1c6ff3f6e630550852218",
  "tickets": {}
}
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| 待执行 | NOT RUN | 合同尚未批准 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 合同尚未批准 |
| AC-2 | NOT RUN | 合同尚未批准 |
| AC-3 | NOT RUN | 合同尚未批准 |
| AC-4 | NOT RUN | 合同尚未批准 |
| AC-5 | NOT RUN | 合同尚未批准 |
| AC-6 | NOT RUN | 合同尚未批准 |
| AC-7 | NOT RUN | 合同尚未批准 |
| AC-8 | NOT RUN | 合同尚未批准 |
| AC-9 | NOT RUN | 合同尚未批准 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude（合同） | Codex `gpt-6.3-astra` / high（只读，Herdr `t1nx`） | `f4b5ede75f3844fe9d9004cc9159603a9c57ae28` | FAIL | 7 处阻断，逐条对照代码核实都成立，已改，见下。原文 SHA-256 `3129cad6633e4bf51206e7571e6494cefc1a3e37de84f95c9e1fe3444d4654e8` |
| 方案-2 | Claude（合同） | Codex `gpt-6.3-astra` / high（同一只读会话） | `825a0bca826aac2e6719c48736aacd93f28bcf03` | PASS | 方案-1 的 7 处阻断都已解决，没有新的阻断。审查方撤回了归档来源的旧建议，同意用读表代码那一笔。2 条非阻断建议都已采纳：例外只限 `confirm` 不同的 small 卡，旧合同在读到 Summary 以后才判断。原文 SHA-256 `6ded7b232e0f12dac73bae03fde08dd2270e178f565bfaac35e68c65fcad12ec` |

### 方案-1 的处置

| 发现 | 处置 |
|---|---|
| B1 Plan 缺「执行证据」标题，解析不了 | 已补。`parse_plan` 能读出 T01 和九条 AC |
| B2 治理文字和运行时放在同一步 | 拆成两步。规则文字单独一笔后停下，新会话重读再改读表的代码并归档，都在首张回执之前 |
| B3 漏了 `review-candidate`，Codex 跑生产 small 会多出双轴审查 | 两个文件列入范围，默认不列审查轴，合同写明要的照列 |
| B4 样例的检查顺序和现有代码不符 | 先查批准再查 Plan，顺序不改。缺 Plan 由文档预检报。没有 Ticket 图由 `prepare-ticket` 拒绝。不新增对 Plan 里 Issue 号的核对 |
| B5 回执写进 Plan 就读不回来 | 没有声明 Verification 时只记在 Summary |
| B6 写明覆盖 `confirm` 的旧卡仍会放行 | 写成例外，切换阶段时由负责人逐张决定，S11 两种都测 |
| B7 验证顺序和反向证明走不通 | 分步写明哪些测试该红。反向证明改成先写下应当失守的用例，再核对 |
| 合并名单少了 #480，范围少了三份文档 | 都已补上 |

两步的先后在隔离副本里试过。只改规则文字时，三个治理测试模块通过，`test_route_policy` 和 `test_policy_history` 变红。读表的代码改好以后，`test_change_control`、`test_classification` 通过，`test_contract` 有 8 个、`test_required_documents` 有 1 个、`test_acceptance_evidence` 有 1 个用例仍红，都是没有 Plan 的生产 small。`test_ticket_execution`、`test_review_candidate` 不受影响。

## 遗留风险与未完成项

实施、测试、代码审查、合并和安装都没有开始。
