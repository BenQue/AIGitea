---
issue: 466
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/466
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
depends_on: []
status: pending
branch: change/466-agents-guidance
created: 2026-12-16
updated: 2026-12-16
---

# #466 验证记录

## 基线与范围

- broker `git.fetch.main` 后 `origin/main` 为 `e8db3f706bddff3abbacf7d7d648795b52c534e9`。分支 `change/466-agents-guidance`，唯一写者 Codex。
- 基线两份指令分别为 5103 和 5090 字节。候选全文只存于 spec。方案审核不替代实施、CI 或最终交叉审查。

## 执行结果

| 检查 | 结论 | 证据 |
|---|---|---|
| 合同预检（首稿） | PASS | `aisoft classify 466` 文档预检 OK，resolve-route 命中 R3/D4，无 differences，check-change-documents 无 GAP，parse_plan 读到 T01 |
| 首稿内存检查 | PASS | 基线文件与 Git 原文一致。提取两段候选，根 3557 字节，模板 4270 字节。按 smoke.sh 既有规则核对 26 个固定文本项、8 个二级标题。usage-bundle.py 的 replace_pointer 双向还原成功，指针 2756 → 1936 字节。未改实际文件，未跑完整 smoke |
| 治理步骤、真实包构建与隔离采用、全量测试、代码审查 | NOT RUN | 等待确认 |
| 已安装、项目采用、线上环境 | NOT RUN | 不在本票范围 |

## Acceptance criteria 结果

AC-1 至 AC-6 的交付验收尚未执行。

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 / xhigh | e2a929af577e9995ea45cf83b16064d3f2b8db49 | FAIL | B1 补整批基线，B2 纠正目录去向。下方记录处置 |

### 方案-1 的证据与处置

- 2026-12-16，Herdr 可见空间 AISoft #466，终端 t1ck，Claude 会话 `2ad4f769-83c7-4dd7-ba2d-4b6fb11defbf`，任务 `AISoft-466-PLAN-R1`。状态 done，已核对任务、Opus 5.5 与 xhigh。BASE 即上方 origin/main。只读静态评审，未代跑测试。随后同会话复述首轮发现，不另计轮次。
- B1 依 review_candidate.py 把 change_base 写进下方围栏，整批必须包含 G0。B2 核对 README §5 只列文档导航，改正 spec 和候选 A 目录描述。
- N1 模板改为每个 Issue 交付 spec，small 不加技能义务。N2 补回准入问题、应用仓分支、两次确认、运维边界、自动化终点与回滚。N3 补回站点登记与不绕过治理。N4 写明无锁且指针旧的两项 GAP。N5 指定 G0 写者和基线导出方法。另将验收表逐项拆开，核对 Cursor 薄指针继续以项目内合同与 lock 为准。
- 首轮之后本地用三个 provider 各查六个项目路由组合，18 组 spec、plan、确认数均符合预期。仅核对现有路由，不是行为评测。

## 执行证据

确认点 1 之前仅固定整批起点。尚无开始回执，不代表已经执行。后续票据记在同一围栏。

```aisoft-execution
{
  "change_base": "e8db3f706bddff3abbacf7d7d648795b52c534e9",
  "tickets": {}
}
```
