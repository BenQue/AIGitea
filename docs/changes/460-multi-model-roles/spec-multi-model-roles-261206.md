---
issue: 460
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/460
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - shared-core
  - external-contract
depends_on: []
git_scope:
  - docs/changes/460-multi-model-roles/summary-multi-model-roles-261206.md
  - docs/changes/460-multi-model-roles/spec-multi-model-roles-261206.md
  - docs/changes/460-multi-model-roles/plan-multi-model-roles-261206.md
  - docs/changes/460-multi-model-roles/verification-multi-model-roles-261206.md
  - skills/aisoft-platform/references/route-policy.md
  - skills/aisoft-platform/SKILL.md
  - skills/issue-session-flow/SKILL.md
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 08-双工具共存与实施.md
  - GLOSSARY.md
  - templates/docs/changes/_template/summary.md
  - templates/docs/changes/_template/verification.md
  - codex/config/change-template-sync.json
  - codex/runtime/aisoft_loop/contract.py
  - codex/runtime/aisoft_loop/route_policy.py
  - codex/runtime/tests/test_route_policy.py
  - codex/runtime/tests/test_session_contract.py
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
branch: change/460-multi-model-roles
created: 2026-12-06
updated: 2026-12-06
---

# Spec：按 Issue 绑定角色的多模型协作开发

## 目标与原因

负责人 2026-12-06 在项目线程提出：「当前可以使用 Claude 进行开发任务的方案和规划，交给 Codex 进行审核。批准后，再交给 Codex 进行开发和测试。模型并不一定要固定这个顺序，未来我们应该还有导入更多模型，甚至本地模型来提高效率和质量。」试运行先按这个框架执行，避免过度设计。

现行合同有四处挡在前面（2026-12-06 核对 `main` = `6e34eace`）：

1. summary 只有一个 `route_provider`，它只决定实现方的执行技能。谁写方案、谁审方案、谁审代码，合同里没有落点。
2. `03` §7「交叉审核」写死「当前默认 Claude 实现、Codex 只读审查」。改由 Codex 实现时只有一句「就由 Claude 审」，没有按 Issue 记录的绑定。
3. 确认点 1 之前没有正式的方案审查。`spec-review` 只是可选状态；#450、#451 都做过 Claude 审方案，但没有记录格式，也没有轮次上限。
4. 换写者的机制已经在代码里：`claim-worktree --takeover` 让新会话接手 worktree，旧会话 id 再推送会被 broker 以 `WORKTREE_OWNER_MISMATCH` 拒绝。技能与分册都没写这一步，治理步骤 STOP 后的 fresh run 一直靠会话记忆来做。

本票只补最小的一层：一个可选的角色绑定、两条规则、确认点 1 之前的方案审查与它的记录格式、以后接入新 provider 的清单。不新增人的确认点，不做编排器，不接入新 provider。

### 思路来源

负责人知识库（只读）的两个词条：

- 「多模型协作」：核查者用不同模型或至少新开上下文，只给它契约和产出；协作靠文件交接，不靠聊天传话；逻辑任务和每一次派发要分开，以免过期的工人覆盖新结果。词条引用的卡兹克流程里，模型审查最多两轮，过不去就交给人决定。本票的「审查方不是作者」「一次一个写者」「最多两轮后交人」分别来自这几条，第三条用已有的 owner 标记与 `--takeover` 落地。
- 「Harness 运行框架」：任务契约、验证与回执由运行环境保证，不靠提示词。本票把角色写进 summary，并由 runtime 校验，而不是只写在任务书里。

### 授权与基线

- 2026-12-06 负责人在项目线程回复「开 issue」，同意按线程里的提案开票。本票是那份提案的正式合同，也是它的首次试跑。提案里的选择在确认点 1 批准后才生效。
- broker `git.fetch.main` 后 `origin/main` 为 `6e34eace94088c159030102c46200d36567a74dc`，作为 change_base。
- exact branch `change/460-multi-model-roles`，worktree `/private/tmp/issue-460-multi-model-roles`。确认点 1 之前的写者是出方案方 Claude Code 会话 `fc5965e6-b665-4541-811e-945261411707`（claim 结果 `created`）。
- 无硬前置。

### 证据分层

| 层 | 本票能证明什么 | 当前状态 |
|---|---|---|
| 源码合同 | 路由表、分册、技能与模板写明角色、两条规则、方案审查与交接，彼此一致；合同钉子测试通过并经变异反证 | 未开始 |
| runtime | `roles` 的解析与校验；不写 `roles` 的 summary 行为不变 | 未开始 |
| 发布包 | 追加一个版本，历史不变；隔离导出的三端技能与源码同字节 | NOT RUN |
| required CI | 远端 `CI / verify (pull_request)` | NOT RUN，PR 之后才有 |
| 安装 | Mac 上两侧技能落点的实际字节 | 合并后由负责人重装再读回，不在本票授权内 |
| 试跑会话 | 本票各阶段由哪个 provider、什么型号与推理强度、几轮、什么结论 | 逐阶段记入 verification |
| live | 其他项目采用新版本并用上角色绑定 | 不在本票范围 |

静态源码、发布包、安装、试跑会话与 live 分别报告，不互相推断。

## 方案与决策

1. **角色写在 summary 顶层，不进 route 卡。** route 八键是闭集，路由表已写明「provider 写入 summary 顶层 `route_provider`，不加入 route 八键」。`roles` 与 `route_provider` 同级；实现方仍由 `route_provider` 决定执行技能，`roles.implementer` 必须与它相同。
2. **交接链，不设固定编排者。** 平台的 Claude 与 Codex 对等。一个既写方案又改代码的固定编排者就不再是「未参与实现的一方」，审查独立性会被打破。谁来开下一个会话不限（当前写者、协调会话或人都可以），开会话的一方不写别人的 worktree，也不替审查方下结论；写者之间用已有的 `--takeover` 交接。
3. **方案审查放在确认点 1 之前，不加人的确认点。** 绑定了角色的 complex Issue 必做，small 不做（Q1，校验第 9 条）。最多两轮；两轮后仍有分歧，原样列进确认点 1 候选，由人在批准时一并裁决。
4. **「审查方不是作者」按 provider 判定（Q5）。** 同一 provider 新开的会话不算另一方。本地模型即使经某个 CLI 宿主运行，也登记为独立的 provider id，规则不用改。
5. **记录沿用交叉审查表。** 不改表头，不新增节。绑定了角色时轮次写 `方案-1`、`代码-1` 区分两类，方案轮的「实现方」一格写出方案方。没有工具解析这张表，改表头只会让新旧文档不一致。
6. **钉子放在合同钉子测试。** `codex/tests/smoke.sh` 的 `grep -Fq` 钉子是只减不增的棘轮（`codex/tests/smoke-pin-baseline.json` 当前为 80）。关键短语改由 `codex/runtime/tests/test_session_contract.py` 钉住，它随 smoke 运行，并带变异反证。
7. **AGENTS.md 与 ADR 0001 不改。** 它们写的是「complex 平台变更由未参与实现的一方独立审查」，与角色绑定一致；只有 `03` §7 写死了默认分工。
8. **绑定审查角色就要声明 `verification`。** 审查结论由另一个模型给出，按 `03` §3「何时声明 `verification`」本来就欠一份验证记录。runtime 把这条从靠作者判断变成校验。
9. **只用于开发类 Issue。** 开发类指新增或变更功能与能力的 Issue，写合同的会话为它提出角色绑定；日常运维类 Issue（诊断、CI 与 runner 维护、依赖与配置调整、部署、回滚与事故处置）默认不绑定，沿用现行流程；负责人可以为特定任务手工指派。这一条写进路由表「角色（可选）」的「适用范围」，是写合同时的判断。runtime 不按 `change_type` 判断是否开发类，只校验写了的绑定，因为 `change_type` 与开发、运维的划分不一一对应（本票是 `platform`）。

## 范围与非范围

### 要改的

| 文件 | 改动 |
|---|---|
| `skills/aisoft-platform/references/route-policy.md` | 在「Provider 映射」之后新增「角色（可选）」节：适用范围（开发类 Issue；日常运维默认不绑定；可手工指派）、四个角色的表、`roles` 写法示例、不写时的缺省、两条规则、方案审查的时机（只在 complex）与轮次、与 `verification` 的关系 |
| `03-Issue-Spec-Plan与单闸门开发流程.md` | §1 单写者归属下新增「换写者（交接）」；§6 流程在 spec-review 一步注明方案审查；§7「交叉审核」去掉写死的默认分工，改为按 `route_provider` 与 `roles` 决定实现方与审查方，新增方案审查段，记录段加轮次前缀；来历表加一行 |
| `skills/issue-session-flow/SKILL.md` | 单写者节补交接一段（确认点 1 的批准包括由当前写者开可见的接手会话）；派单节补审查会话任务书一条；确认点 1 在路由行下加「角色」「方案审查」两行（只在绑定 `roles` 时出现）；确认点 2 的「交叉审查」行写明按 `roles.code_reviewer` |
| `skills/aisoft-platform/SKILL.md` | 「工具分工」加一句，指向路由表「角色（可选）」 |
| `08-双工具共存与实施.md` | 现行合同行与 §1 补按角色分工和方案审查一步；新增 §7.4「接入新 provider（含本地模型）」；来历表加一行 |
| `GLOSSARY.md` | 新增「角色绑定」（含适用范围）「方案审查」「交接（换写者）」三条；「交叉审核」「Provider」两条按角色更新 |
| `templates/docs/changes/_template/summary.md` | 正文说明加一段 `roles` 写法；front matter 不放占位符 |
| `templates/docs/changes/_template/verification.md` | `## 交叉审查` 的条件与说明：绑定了审查角色的 Issue 也保留本节；轮次前缀 |
| `codex/config/change-template-sync.json` | 模板改动后用 `--refresh-digest` 刷新 |
| `codex/runtime/aisoft_loop/contract.py` | `MAPPING_FIELDS` 加 `roles`；`validate_route` 拒绝没有 `route_provider` 的 `roles`，并调用角色校验 |
| `codex/runtime/aisoft_loop/route_policy.py` | 新增角色键常量与 `roles` 校验（规则见「接口、数据与兼容性影响」） |
| `codex/runtime/tests/test_route_policy.py` | 角色绑定的正例、每条规则一个失败用例、与路由表「角色（可选）」表的漂移守卫 |
| `codex/runtime/tests/test_session_contract.py` | 钉住技能与路由表里的交接、确认点 1 两行与两条规则，带变异反证 |
| `usage/bundle.json` | 追加 1.26.0 / minor；实施时以 fresh `origin/main` 的最新版本为准，被占用就顺延 |
| `docs/governance/review-evidence-index.md` | 说明加轮次前缀；追加本票一行 |
| 本目录四份映射文档 | 本票合同与证据 |

以上 19 个 exact 路径是全部 git_scope。

### 不纳入

- 不接入本地模型或任何新 provider，`route_policy.PROVIDERS` 仍是 codex、claude、cursor。
- 不做编排器、自动派发或无人值守执行。派发仍是人点卡片，或人授权的可见会话。
- 不改两个确认点、合并与部署授权；不新增 `route/*` 或 lifecycle 标签，不要求写 `spec-review` 标签。
- 不改 `AGENTS.md`、ADR、`execution-adapter`、broker、manifest、安装器、CI 与部署脚本。
- 不按模型统计审查命中率（「多模型协作」词条提到的长期做法）；本票只保证记录可追溯，以后要统计再立案。
- 不追溯改写历史 Issue 的 summary 或审查记录。

### 本票试跑编排

| 阶段 | 角色 | 由谁 | 型号 / 推理强度 | 方式 |
|---|---|---|---|---|
| 出方案 | planner | 本线程 Claude Code 会话 `fc5965e6` | Opus 5.5 / max，确认点 1 前用 `get_session` 读回 | 写四份映射文档，本地 commit |
| 审方案 | plan_reviewer | 全新 Codex 会话，Herdr 可见窗格 | gpt-6.2-astra / xhigh（Q4） | `-s read-only -a never`；任务书只给 Issue、四份文档与 exact head；最多两轮 |
| 确认点 1 | 人 | 负责人 | 不适用 | 在线程里批准合同、角色与方案审查结论 |
| 交接 | 无 | 出方案会话交给 Codex 实现会话 | 不适用 | 出方案会话提交 `approved`、记下 head 后停写；Codex 会话 `claim-worktree --takeover`，读回 `taken-over` |
| 实现 | implementer | Codex 会话，Herdr 可见窗格（Q3） | gpt-6.2-astra / xhigh（Q4） | `$implement #460 Txx`；T01 后 STOP，由全新 Codex 会话 takeover 续跑 |
| 审代码 | code_reviewer | 全新 Claude Code 会话，只读，不继承出方案上下文；由本线程会话在 Herdr 代开 | Opus 5.5 / high（Q4） | 任务书用 plan T03 的固定写法，只填 BASE 与候选 HEAD；修复后对新 head 重审 |
| 确认点 2 | 人 | 负责人 | 不适用 | 「交叉审查」行写审代码结论 |

本票的角色绑定：planner claude、plan_reviewer codex、implementer codex、code_reviewer claude。现行 runtime 会把 `roles` 当成不支持的 front matter，所以 T02 落地解析器之后才写进本票 summary，写入后用新 runtime 读回。各阶段的实际型号、推理强度、轮次与结论逐阶段记进 verification。

## Acceptance criteria

- [ ] AC-1 兼容：不写 `roles` 的 summary，`aisoft resolve-route`、`aisoft check-change-documents`、`aisoft classify` 的文档预检与两个确认点的格式都和改动前一致；`codex/runtime/tests` 的既有用例不改断言即通过；按模板生成 summary 的 `codex/tests/test-aisoft-entry.sh` 照常通过。
- [ ] AC-2 校验：`roles` 按「接口、数据与兼容性影响」的九条规则校验，每条至少一个失败用例（第 9 条两个方向各一个），错误信息点名违反的是哪一条；合法绑定（含审查角色为 `none`）通过；Python 的角色键集合与路由表「角色（可选）」表一致，两边漂移时测试失败。
- [ ] AC-3 文档一致：路由表、`03` §1/§6/§7、两个技能、两份模板、`08` 与 GLOSSARY 对角色、适用范围、两条规则、方案审查的时机与轮次、交接步骤和记录格式的表述一致；`03` 不再写死「当前默认 Claude 实现、Codex 只读审查」；合同钉子测试钉住关键短语，删掉或改坏任一被钉短语时测试失败。
- [ ] AC-4 确认点：确认点 1 候选在绑定 `roles` 时含「角色」与「方案审查」两行，未绑定时格式不变；确认点 2 的「交叉审查」行按 `roles.code_reviewer`；确认点的数量与授权含义不变。
- [ ] AC-5 交接：`03` §1 与 `issue-session-flow` 写明交接三步与 `--takeover`；本票出方案方到实现方的交接真实执行一次，读回 `taken-over`，owner 标记换成实现会话的 id，出方案会话此后不再写这个 worktree。
- [ ] AC-6 新 provider：`08` §7.4 列出接入新 provider（含本地模型）要补的各处；本票 `PROVIDERS` 不变。
- [ ] AC-7 发布：使用发布包追加一个 minor 版本（拟 1.26.0），既有历史与成员集合不变；模板 digest 已刷新；`usage-bundle.sh --verify`、`change-template-sync.sh --verify-digest` 与 `bash codex/tests/smoke.sh` 通过；安装与项目采用保持未执行。
- [ ] AC-8 试跑：本票按「本票试跑编排」完成。方案审查不超过两轮，结论写进确认点 1 候选；实现由 Codex 经交接接手；代码审查由全新的只读 Claude 会话对实际候选 head 给出 PASS；每个阶段的实际型号、推理强度、轮次与结论记入 verification 与审查证据索引；T02 之后本票 summary 写入 `roles`，经新 runtime 校验通过。
- [ ] AC-9 闸门：exact scope、文档预检 OK、判级投影读回 `projected`；治理步骤独立 commit 后 STOP，fresh run 重读后继续；最终停在确认点 2 之前。

Issue 正文 AC-1 至 AC-6 与本节的对应：AC-1→AC-1，AC-2→AC-2，AC-3→AC-3 与 AC-5，AC-4→AC-4，AC-5→AC-7，AC-6→AC-8。AC-6 与 AC-9 来自 Issue「要做的」第 5 条与平台闸门。

## 场景与反例

| 场景 | 按新合同应当发生什么 | 必须排除的误读 |
|---|---|---|
| summary 没写 `roles` | 一切照旧，平台仓 complex 照旧由另一方 provider 审代码 | 不因新规则要求历史或新 Issue 补写 `roles` |
| 日常运维 Issue（如 CI 修复），判级为 complex | 默认不绑定，沿用现行流程，不做方案审查 | 不因为是 complex 就要求绑定角色或审方案 |
| 负责人为一个 small 任务手工指派角色 | `plan_reviewer` 写 `none`，不做方案审查，确认点 1 写「方案审查: 未绑定」 | 不把未绑定当成缺项 |
| 绑定了角色的 complex Issue 写了 `plan_reviewer: none`，或 small Issue 绑定了审方案方 | 校验失败（第 9 条）；small 也想审方案，就按现行规则显式要求 complex | 不靠作者自觉补审，也不给 small 加方案审查 |
| 方案审查两轮仍 FAIL | 未解决的发现原样列进确认点 1 候选，人批准时裁决 | 不开第三轮，也不由出方案方自行认定通过 |
| 人在确认点 1 改了实现方 | 按新 provider 重新解析路由卡，`route_provider` 与 `roles.implementer` 一起改，差异写 `override_reason` | 不只改一处让两者冲突 |
| 审代码与实现同为 codex，只是另开会话 | 校验失败 | 不把同一 provider 的新会话当另一方 |
| 实现中途发现合同要改 | 按现行规则停下升级给人 | 不由实现方或出方案方自行改已批准的合同 |
| 交接后出方案会话发现 spec 笔误 | 通知当前写者，由写者改或交回 | 不自己进 worktree 改 |
| 本地模型经 Codex CLI 运行 | 先按 `08` §7.4 登记为独立 provider，才能绑定角色 | 不写成 `codex` 冒充另一方 |
| 项目仍 pin 旧版本却写了 `roles` | 旧 runtime 报 `unsupported front matter syntax` | 不绕过解析器；先采用新版本 |

以上是文本合同审议，不是模型行为实验；本票真实跑一遍的部分见 AC-8。

## 风险与回滚约束

- 主要风险是把角色读成新的权限来源或第二套确认点。文字写明角色只决定由谁做，不授予权限，确认点不变；由钉子测试、方案审查与代码审查核对。
- 审查独立性被同一 provider 的新会话掏空：规则按 provider 判定，runtime 校验。
- 旧 runtime 读到 `roles` 失败：见下节「兼容性」。本票自己的 summary 在 T02 之后才写 `roles`。
- 治理文件：T01 独立受控应用、commit 后 STOP；全新会话按交接三步 takeover，重读批准合同、治理 diff、当前规则与 worktree/owner/HEAD 后继续，原批准持续有效。
- 推理强度：路由 effort 为 max。实现会话按 Q4 用 Codex xhigh，审代码按负责人全局规则用 Claude high。负责人在确认点 1 的裁决写进 `override_reason`，路由卡不改；实际读到的值如实记录，不由会话自行认定已满足。
- 发布包版本：并行批次可能先占用 1.26.0。后合并的一方集成 `main` 后把 `usage/bundle.json` 退回 `main` 原文，再重发自己的版本，不手工拼接别人的 release 条目。
- 派发依赖 Herdr 与负责人处理的信任、登录提示。Herdr 或权限不可用时报告具体障碍，不改用不可见的会话，也不声称已完成。
- 回滚：未合并前在本分支追加 revert 提交。合并后回退开新 Issue，追加修正版发布包，不改已发布历史；回退前先确认没有采用新版本的项目写了 `roles`（本票自己的 summary 要一并去掉 `roles`），否则旧解析器会拒绝那些 summary。
- 停止条件：需要新引擎、新 provider、扩大权限或修改「不纳入」里的文件时停下升级；smoke 暴露本票范围外必须同步的钉子时按范围扩张处理；同一根因连续三次失败时停下。

## 接口、数据与兼容性影响

### summary 的 `roles` 块

```yaml
route_provider: codex
roles:
  planner: claude
  plan_reviewer: codex
  implementer: codex
  code_reviewer: claude
route:
  process: complex-production
```

`roles` 是 front matter 里第三个允许的嵌套映射（另两个是 `documents` 与 `route`），写法相同：两空格缩进的标量。它不进 `## AI 判级` YAML，也不进 route 八键。

校验规则，任一不满足即 `ContractError`，信息点名违反的那一条：

1. 有 `roles` 就必须有 `route_provider` 与 route 卡。
2. 键恰好是 `planner`、`plan_reviewer`、`implementer`、`code_reviewer` 四个。
3. `planner`、`implementer` 取 `route_policy.PROVIDERS`；`plan_reviewer`、`code_reviewer` 取 `PROVIDERS` 或 `none`。
4. `implementer` 等于 `route_provider`。
5. `plan_reviewer` 不是 `none` 时不等于 `planner`。
6. `code_reviewer` 不是 `none` 时不等于 `implementer`。
7. route 卡 `review` 为 `cross-provider` 或 `cross-provider+security` 时，`code_reviewer` 不能是 `none`。
8. `plan_reviewer` 或 `code_reviewer` 不是 `none` 时，`required_docs` 必须含 `verification`。
9. route 卡 `process` 为 `complex-development` 或 `complex-production` 时，`plan_reviewer` 不能是 `none`；为 `small-direct` 或 `awaiting-triage` 时必须是 `none`。

是否绑定 `roles` 由写合同的会话按路由表「适用范围」判断，或由负责人手工指派；runtime 不校验适用范围。不写 `roles` 时一切照旧：没有角色约束，不做正式方案审查，平台仓 complex 由未参与实现的另一方 provider 审代码。

### 确认点格式

确认点 1 只在 summary 绑定了 `roles` 时，在路由行下面加两行：

```text
角色: 出方案 <provider> · 审方案 <provider|none> · 实现 <provider> · 审代码 <provider|none>
方案审查: <审查方 型号/推理强度 · 第 N 轮 · PASS/FAIL；未解决的发现逐条列出；未绑定写「未绑定」>
```

确认点 2 的「交叉审查」行在绑定了 `roles` 时，审查方取 `roles.code_reviewer`；没绑定时照旧。

### 交接三步

1. 交出方提交全部改动，工作树干净，记下 exact branch 与 40 位 HEAD，然后停止写入；交接说明写明这两项与下一步。
2. 接手方核对 branch、HEAD 与工作树都和交接说明一致，再用自己的会话 id 执行 `claim-worktree --takeover`，读回 `taken-over`；此后每次 broker 推送带自己的会话 id。
3. 交出方不再写这个 worktree，旧会话 id 推送会被 `WORKTREE_OWNER_MISMATCH` 拒绝；要再写，由当前写者按同样步骤交回。

交接放在票与票之间：进行中的票不跨写者 `--resume`，接手方从已完成并有执行记录的票之后继续（execution-adapter）。

### 兼容性

- summary 的解析器只有一个：`contract.parse_front_matter`。1.26.0 之前的 runtime 读到 `roles` 会报 `unsupported front matter syntax`，所以项目要先采用新版本再写 `roles`；已采用项目继续 pin 原版本，行为不变。
- broker 的推送范围守卫（`aisoft_main_integration.py` 的 `scope()`）只用正则读 summary 的 `issue`、`branch`、`status`、`gitea_url`、`pr_url` 与 `documents` 里的 `spec`，不调用上述解析器；`roles` 的四个键都不叫 `spec`。所以合并前带 `roles` 的本票 summary 也能经已安装的 broker 推送。实施时用一次真实推送读回确认。
- 模板只加说明，不改 front matter 字段；按模板生成 summary 的测试不受影响。
- 没有 API、数据迁移或部署影响；broker 操作表、manifest、标签集合不变。使用包成员集合不变，只追加一个 minor 版本。

合并后的维护层动作不在本票授权内：负责人在 Mac 重装技能（`skills/` 与 `codex/runtime/` 有改动），会话读回 `check-installed-drift.sh` 与 `aisoft-platform-readiness.sh`，结论写成 Issue 评论。

## 已确认的决定

负责人 2026-12-06 在项目线程答复 Q1–Q5，原话：「Q1 方案审查只要复杂项目才需要。还有一点非常重要，这个多模型方案只会用于项目开发过程中。日常运维的 issues，不建议这么复杂。或者对于特定任务可以手工指派。其它按建议」。据此定案如下，上文已按定案改写。

1. **Q1 方案审查只在 complex 做。** 绑定了角色的 Issue，路由卡 `process` 为 complex 时必须绑定审方案方，并在确认点 1 之前完成方案审查；small 不做，`plan_reviewer` 写 `none`。写成校验第 9 条。小任务也想审方案，就按现行规则显式要求 complex。
2. **适用范围：只用于开发类 Issue。** 「开发」指新增或变更功能与能力的 Issue，不是 `change_control: development` 阶段；生产阶段的开发 Issue 同样适用，本票就是。日常运维 Issue 默认不绑定，沿用现行流程；负责人可以为特定任务手工指派（写进 Issue 正文、派单任务书或确认点 1 的答复）。写进路由表「角色（可选）」的「适用范围」，见决策 9。
3. **Q2 两层都可以选用。** 平台仓与项目仓都可以写 `roles`，不写时行为不变；项目要先采用 1.26.0。
4. **Q3 选 A。** 确认点 1 的批准同时授权当前写者开可见的实现会话，本票由出方案会话在 Herdr 开 Codex 会话；任务书自包含，负责人随时能接管，信任与登录提示由负责人处理。没有可见会话能力时，按 `issue-session-flow`「派单」把任务书交给人。
5. **Q4 型号与推理强度。** 审方案 Codex gpt-6.2-astra / xhigh；实现 Codex gpt-6.2-astra / xhigh；审代码另开只读的 Claude Opus 5.5 / high 会话，不与出方案会话共用上下文。与路由 effort max 的差异由负责人在确认点 1 裁决，写进 `override_reason`。
6. **Q5 按 provider 判定「审查方不是作者」。** 同一 provider 新开的会话不算另一方；以后的本地模型即使经某个 CLI 宿主运行，也登记成独立的 provider id。

## 未决问题

无。
