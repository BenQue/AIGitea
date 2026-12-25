# 04 · Matt 编排与自动化迁出说明

> 现行合同：本册定义 Matt 技能在平台流程里的位置、判级输出的字段与标签变更规则，以及已迁出的 VM 自动化引擎今后从哪里重建。每条 Issue 由 Mac 上的交互会话（或协调者派单的线程）按路由做到唯一最终 PR。平台维护和生产项目由人确认启动和提交 PR，开发阶段仅确认启动，最终均由人合并；没有无人值守的执行引擎（[ADR 0002](docs/adr/0002-deterministic-development-flow.md)）。删除清单与重建形状见 [迁出说明](archive/automation-engine-exit-261020.md)。

## 1. 设计原则

- Matt `triage → to-spec → to-tickets` 对齐平台需求与计划阶段，执行入口由 [路由表](skills/aisoft-platform/references/route-policy.md)
  的显式 provider 映射决定，保持现有默认分工。上游技能原文不改，平台合同通过 adapter 约束其副作用。
- Issue、summary、Spec 和适用的 Plan 构成执行合同。开发阶段的 small（D5）免 Plan，生产（含未声明阶段）的 small（D6）和全部 complex 都要 Plan。开发普通 D3 用简版 Spec，开发高风险 D2 和生产 D4 用完整版。仅 #444 前已批准且未声明 Plan 的 D3 旧合同可按 Spec 合成 T01，详见[路由表「文档义务」](skills/aisoft-platform/references/route-policy.md#文档义务)和 [03 §6](03-Issue-Spec-Plan与单闸门开发流程.md#6-复杂变更路径)。
- 人确认启动且会话复核 `approved` 后，在 `change/N-short-description` 本地原子提交，有计划时每次只做一张前置已完成的 Txx。提交 PR 前完成本地验证、文档检查、判级读回 `projected` 及适用审查。
- 未声明交付阶段或读取失败按生产处理。平台和生产项目等确认点 2 才能推送与提 PR。只有明确声明 `change_control: development` 时按 C1 执行，`approved` 同时授权该 Issue 确切分支 push 与唯一 PR，满足条件即提交。开发阶段默认阶段审查，已指定或绑定的逐票审查仍要执行。
- 平台仓的推送、PR 和判级投影走 broker。项目按[使用合同](usage/CONTRACT.md)选择受控访问来源，项目自声明来源用 `aisoft-access`。按[治理配置](codex/config/gitea-governance.json)与[工作流](.gitea/workflows/ci.yml)，平台 PR 看 `CI / verify (pull_request)`，主线 `CI / verify (push)` 和技能、Linux 专题里的旧 test 示例均不能替代。项目仓看自己的保护规则与工作流，缺现场读回标待核。
- Claude Code 与 Codex 对等，共用同一合同；平台仓 complex 由未参与实现的一方只读交叉审查。
- 最终 PR 只由人合并；生产部署不由任何会话执行。

### 仓库初始化

仓库初始化先完成 AISoftPlatform onboarding，并用 `$aisoft-matt-workflow` 校验 Issue、权限、受保护 `main`、required CI、文档和部署边界；随后调用 `$setup-matt-pocock-skills`，tracker 选择 `Other`，直接使用 `templates/docs/agents/` 下的 `issue-tracker.md`、`triage-labels.md` 与 `domain.md`，不得另建一套 Gitea 模板。

### Matt 源码适配

保持上述确定性流程。完整快照中的 `implement-spec` 默认不启用其写入编排；
`pr` 提供 Summary/Evidence/Merge Danger 内容，提交遵循上面的阶段授权和受控访问规则；
`retro` 仅由人明确选择 Matt 来源后运行，输出待审候选，不自动改规则或持续自调用。
新项目采用 [GLOSSARY.md](GLOSSARY.md)；旧 CONTEXT 文档按 [domain 合同](docs/agents/domain.md) 保留业务规则与引用。
每个 ticket 按自身 AC 验证，全部完成后再做整个 spec 的完整性检查；已有合同决策不重复询问。
Txx 执行视图、frontier 与恢复、Matt 本地候选提交后的固定范围审查及整批 change_base，
统一见 [execution-adapter](skills/aisoft-platform/references/execution-adapter.md)。
它不把每票 Matt 双轴义务扩给 small/SP，也不替代平台 complex 最终另一 provider 的实际新 HEAD 审查。
治理独立提交后停止，fresh run 重读后继续同一批准范围，不增加启动确认。

## 2. 判级输出

判级由 `$triage` 与平台判级规则（`codex/runtime/aisoft_loop/classification.py` 的强制 complex 规则）完成，结果写进映射 summary 的 front matter 与 `## AI 判级` 块：

```yaml
change_type: bugfix # bugfix | feature | docs | test | refactor | maintenance | platform | security | reliability | data
requested_complexity: auto # auto | small | complex
assessed_complexity: small # small | complex | needs-human-decision
effective_complexity: small # small | complex；needs-human-decision 时省略
contract_effect: restore # restore | unchanged | add | change | unclear
reason: 恢复已经明确的既有行为
risk_flags: []
required_docs:
  - summary
document_slug: restore-login-flow
confidence: high # high | medium | low
override_reason:
```

会话（或任何判级工具）必须按强制风险规则和显式标签优先级复核结果，再执行互斥标签变更：

- 明确 small：只保留一个 `type/*` 和 `complexity/small`；简版 spec、生产（含未声明阶段）要求的 plan 与文档预检完整时写入 `approved`，否则进入 `awaiting-triage`。
- 明确 complex：只保留一个 `type/*` 和 `complexity/complex`；production 进入 `spec-drafting`，
  spec 与路由表「文档义务」要求的 plan 完整、文档预检 OK 后才可写入 `approved`；development 同样
  先写 spec，plan 按「文档义务」，合同完整后可写入 `approved`。
- `assessed_complexity: needs-human-decision`、`contract_effect: unclear`、低置信度冲突或风险边界不明：移除两个 complexity 标签，保持 `awaiting-triage`。
- Issue 显式要求 `complexity/complex` 时不得降级；显式 `complexity/small` 触发强制复杂规则时必须覆盖为 complex，并在 summary 和 Issue 评论记录 `override_reason`。

平台仓的判级投影由 `codex/tools/apply-classification-labels.sh` 从 summary 读取并经 broker 写入，合并前读回 `projected`（见 `03`）。

## 3. 迁出的自动化引擎

| 原组件 | 状态 | 去向 |
|---|---|---|
| analyzer 轮询（VM 定时器 + analyzer 脚本） | 已删除 | 判级在会话里完成；阶段 2 可在 Mac 上用只读 `codex exec` / `claude -p` 跑候选（ADR 0002 D3） |
| Loop controller、provider adapter、verifier、state | 已删除 | 会话按路由卡的确认次数执行；重建只在 Mac 上，产出止于 PR 候选 |
| routine 自动合并 | 已删除 | 合并永远是人（ADR 0002 D4） |
| VM profile 与 `install-vm` 安装面 | 已删除 | VM 只保留 broker 安装面；旧单元与状态由负责人清理 |

无人值守的实现（阶段 3）只有满足 ADR 0002「重开条件」三条后才可以开 Issue 讨论，且只对 `small-direct` 开放。

## 来历

| Issue | 合并 | 一句话 |
|---|---|---|
| #352 | `8162fe7` | Matt v1.3.1 快照：`implement-spec` 写入编排禁用、`pr` 只出候选、`retro` 只出待审候选 |
| #391 | `08be6f4` | VM 上的 analyzer 轮询、Loop controller、provider adapter、routine 合并与 `install-vm` 退出 |
| #403 | — | 本册改为现行合同体 |
