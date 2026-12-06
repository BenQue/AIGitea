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
  - codex/runtime/tests/test_contract.py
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
- change_base 是 broker `git.fetch.main` 读回的 `origin/main`。开票时为 `6e34eace94088c159030102c46200d36567a74dc`；第 1 轮方案审查期间 #454 合并，2026-12-06 再次 fetch 后为 `0ea0126ba9adf15d80b402a810546ed89b78558f`。本分支从未推送，合同提交已重放到它之上，change_base 以它为准。基线最新发布包为 1.25.1。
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
3. **方案审查放在确认点 1 之前，不加人的确认点。** 绑定了角色的 complex Issue 必做，small 不做（Q1，校验第 9 条）。最多两轮；两轮后仍有分歧，原样列进确认点 1 候选，由人在批准时一并裁决。负责人在确认点 1 才首次指派或改变审方案方时，先完成方案审查，再更新同一确认点的候选。
4. **「审查方不是作者」按 provider 判定（Q5）。** 同一 provider 新开的会话不算另一方。本地模型即使经某个 CLI 宿主运行，也登记为独立的 provider id，规则不用改。
5. **记录沿用交叉审查表。** 不改表头，不新增节。绑定了角色时轮次写 `方案-1`、`代码-1` 区分两类，方案轮的「实现方」一格写出方案方。没有工具解析这张表，改表头只会让新旧文档不一致。
6. **钉子放在合同钉子测试。** `codex/tests/smoke.sh` 的 `grep -Fq` 钉子是只减不增的棘轮（`codex/tests/smoke-pin-baseline.json` 当前为 80）。关键短语改由 `codex/runtime/tests/test_session_contract.py` 钉住，它随 smoke 运行，并带变异反证。
7. **AGENTS.md 与 ADR 0001 不改。** 它们写的是「complex 平台变更由未参与实现的一方独立审查」，与角色绑定一致；只有 `03` §7 写死了默认分工。
8. **绑定审查角色就要声明 `verification`。** 审查结论由另一个模型给出，按 `03` §3「何时声明 `verification`」本来就欠一份验证记录。runtime 把这条从靠作者判断变成校验。
9. **只用于开发阶段项目的开发类 Issue。** 开发阶段指仓库 `change_control: development`，即首次生产发布之前（`03` §1「开发阶段」）；开发类指新增或变更功能与能力的 Issue，写合同的会话为它提出角色绑定。已发布版本的项目（`change_control: production`，包括平台仓）默认不绑定；日常运维类 Issue（诊断、CI 与 runner 维护、依赖与配置调整、部署、回滚与事故处置）也不绑定；两者都沿用现行流程。负责人明确说明时，可以为特定 Issue 指派，合同写明负责人原话的出处。这一条写进路由表「角色（可选）」的「适用范围」，是写合同时的判断。runtime 不按 `change_type` 或 `change_control` 判断适用范围，只校验写了的绑定：`change_type` 与开发、运维的划分不一一对应（本票是 `platform`），负责人的明确说明也不在 front matter 里。
10. **不绑定时默认分工不变。** 实现方取 `route_provider`；平台仓 complex 没有绑定审代码方时，Claude 实现由 Codex 审，Codex 实现由 Claude 审（负责人 2026-10-20 决定）。`03` §7 删掉写死的「当前默认 Claude 实现」，保留这对默认搭配，并由钉子测试正向钉住。
11. **没有确认点 2 时，审代码在开 PR 之前。** route 卡 `confirm: 1`（开发阶段）且绑定了审代码方时，审代码在 `aisoft open-pr` 之前完成，结论写进 verification，并按确认点 2 候选的格式写进 PR 通知。
12. **治理文字在第一张开始回执之前应用。** `prepare-ticket` 把路由表文件的字节 SHA256 写进开始回执，`review-candidate` 与依赖票的完成校验都会复核它。哪张票改了路由表，它自己和后续票的回执就都失配。所以全部治理文字放在确认点 1 之后、首张票之前的治理步骤 G0 里独立应用，commit 后 STOP；全新会话按交接三步接手，再按新摘要出票（plan「治理步骤 G0」）。
13. **整批 BASE 在确认点 1 之前落盘。** `review-candidate` 只认 verification `aisoft-execution` 围栏里的 change_base，不从票的 BASE 推导；Codex 用 Matt `implement` 时，T01 完成前就要生成审查候选。所以围栏在确认点 1 之前写入 change_base 与空的 `tickets`，各票的开始回执与完成记录追加进同一围栏。

## 范围与非范围

### 要改的

| 文件 | 改动 |
|---|---|
| `skills/aisoft-platform/references/route-policy.md` | 在「Provider 映射」之后新增「角色（可选）」节：适用范围（开发阶段项目的开发类 Issue；已发布项目与日常运维默认不绑定；负责人明确说明时可以指派）、四个角色的表、`roles` 写法示例、不写时的缺省与默认分工、两条规则、方案审查的时机（只在 complex）与轮次、开发阶段审代码的时机、与 `verification` 的关系；「必用与禁用」的全局审查义务不变 |
| `03-Issue-Spec-Plan与单闸门开发流程.md` | §1 单写者归属下新增「换写者（交接）」；§6 流程在 spec-review 一步注明方案审查；§7「交叉审核」删掉写死的「当前默认 Claude 实现」，改为按 `route_provider` 与 `roles` 决定实现方与审查方，保留未绑定时的默认搭配，新增方案审查段，记录段加轮次前缀；来历表加一行 |
| `skills/issue-session-flow/SKILL.md` | 单写者节补交接一段（确认点 1 的批准包括由当前写者开可见的接手会话）；派单节补审查会话任务书一条；确认点 1 在路由行下加「角色」「方案审查」两行（只在绑定 `roles` 时出现）；确认点 2 的「交叉审查」行写明按 `roles.code_reviewer`；`confirm: 1` 时审代码在 `aisoft open-pr` 之前、结论进 PR 通知 |
| `skills/aisoft-platform/SKILL.md` | 「工具分工」加一句，指向路由表「角色（可选）」 |
| `08-双工具共存与实施.md` | 现行合同行与 §1 补按角色分工和方案审查一步；新增 §7.4「接入新 provider（含本地模型）」，至少列路由表 Provider 映射、`route_policy.PROVIDERS`、`codex/runtime/aisoft_loop/cli.py` 两处 `--provider` 取值、`08` §7.3 型号映射、发布包与安装落点、回归测试；来历表加一行 |
| `GLOSSARY.md` | 新增「角色绑定」（含适用范围）「方案审查」「交接（换写者）」三条；「交叉审核」「Provider」两条按角色更新 |
| `templates/docs/changes/_template/summary.md` | 正文说明加一段 `roles` 写法；front matter 不放占位符 |
| `templates/docs/changes/_template/verification.md` | `## 交叉审查` 的条件与说明：绑定了审查角色的 Issue 也保留本节；轮次前缀 |
| `codex/config/change-template-sync.json` | 模板改动后用 `--refresh-digest` 刷新 |
| `codex/runtime/aisoft_loop/contract.py` | `MAPPING_FIELDS` 加 `roles`；`validate_route` 拒绝没有 `route_provider` 或判级未定的 `roles`，其余调用角色校验 |
| `codex/runtime/aisoft_loop/route_policy.py` | 新增角色键常量与 `roles` 校验（规则见「接口、数据与兼容性影响」） |
| `codex/runtime/tests/test_route_policy.py` | 角色绑定的正例、每条规则的失败用例、与路由表「角色（可选）」表的漂移守卫 |
| `codex/runtime/tests/test_contract.py` | `roles` 映射的解析用例（`MAPPING_FIELDS`）；既有断言不改 |
| `codex/runtime/tests/test_session_contract.py` | 钉住技能与路由表里的交接、确认点 1 两行、开发阶段审代码时机、两条规则与默认分工，带变异反证 |
| `usage/bundle.json` | 追加首个包含 #460 的 minor 版本（拟 1.26.0，基线最新为 1.25.1）；T02 发布前 fresh 读回 `origin/main`，1.26.0 被占用时按「风险与回滚约束」停下升级；实际版本记在 summary 与 verification |
| `docs/governance/review-evidence-index.md` | 说明加轮次前缀（G0）；追加本票一行（T02 的记录提交） |
| 本目录四份映射文档 | 本票合同与证据 |

以上 20 个 exact 路径是全部 git_scope。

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
| 交接 1 | 无 | 出方案会话交给 Codex 会话 | 不适用 | 出方案会话把 summary 改为 `approved`、经 broker 把 Issue 生命周期标签设为 `approved` 并读回、提交，记下 head 后停写；Codex 会话 `claim-worktree --takeover`，读回 `taken-over` |
| 治理步骤 G0 | implementer | 该 Codex 会话，Herdr 可见窗格（Q3） | gpt-6.2-astra / xhigh（Q4） | 按 plan「治理步骤 G0」改治理文字与钉子测试，独立 commit 后 STOP |
| 交接 2 | 无 | G0 会话交给全新 Codex 会话 | 不适用 | 同交接三步，读回 `taken-over` |
| 实现 | implementer | 全新 Codex 会话，Herdr 可见窗格 | gpt-6.2-astra / xhigh（Q4） | `$implement #460 T01`，完成记录后 `$implement #460 T02` |
| 审代码 | code_reviewer | 全新 Claude Code 会话，只读，不继承出方案上下文；由本线程会话在 Herdr 代开 | Opus 5.5 / high（Q4） | 任务书用 plan T02 的固定写法，只填 BASE 与候选 HEAD；修复后对新 head 重审；记录提交之后由同一会话核对完整 diff，给出记录核对结论 |
| 确认点 2 | 人 | 负责人 | 不适用 | 「交叉审查」行写审代码结论、受审 head、最终 head 与记录核对结论 |

本票的角色绑定：planner claude、plan_reviewer codex、implementer codex、code_reviewer claude。平台仓是生产阶段，按决策 9 默认不绑定；本票是负责人明确要求的首次试跑（2026-12-06 线程里的提案、「开 issue」与 Q1–Q5 答复），属于「已确认的决定」第 7 条的明确说明。现行 runtime 会把 `roles` 当成不支持的 front matter，所以 T01 落地解析器之后才写进本票 summary，写入后用新 runtime 读回，值必须与确认点 1 批准的一致。在此之前，确认点 1 的「角色」「方案审查」两行按「确认点格式」的过渡写法给出。各阶段的实际型号、推理强度、轮次与结论逐阶段记进 verification。

## Acceptance criteria

- [ ] AC-1 兼容：不写 `roles` 的 summary，`aisoft resolve-route`、`aisoft check-change-documents`、`aisoft classify` 的文档预检与两个确认点的格式都和改动前一致；平台仓 complex 未绑定时的默认分工（Claude 实现由 Codex 审，Codex 实现由 Claude 审）不变；`codex/runtime/tests` 的既有用例不改断言即通过；按模板生成 summary 的 `codex/tests/test-aisoft-entry.sh` 照常通过。
- [ ] AC-2 校验：`roles` 按「接口、数据与兼容性影响」的九条规则校验，每条至少一个失败用例（第 1 条含 `confidence: low` 但仍写 complex 的反例，第 7 条含平台仓与路由 review 两个来源，第 9 条两个方向各一个），错误信息点名违反的是哪一条；合法绑定（含 small 的审方案方为 `none`）通过；Python 的角色键集合与路由表「角色（可选）」表一致，两边漂移时测试失败；本票 summary 写入四个角色后经新 runtime 校验与读回，值与确认点 1 批准的一致；带 `roles` 的 summary 经源码 runtime 离线复现推送范围闸门放行。
- [ ] AC-3 文档一致：路由表、`03` §1/§6/§7、两个技能、两份模板、`08` 与 GLOSSARY 对角色、适用范围、未绑定时的默认分工、两条规则、方案审查的时机与轮次、交接步骤和记录格式的表述一致；`03` 不再写死「当前默认 Claude 实现」；合同钉子测试钉住关键短语（含默认分工的正向断言），删掉或改坏任一被钉短语时测试失败。
- [ ] AC-4 确认点：确认点 1 候选在绑定 `roles` 时含「角色」与「方案审查」两行，未绑定时格式不变；确认点 2 的「交叉审查」行按 `roles.code_reviewer`；`confirm: 1` 时审代码在 `aisoft open-pr` 之前完成、结论进 PR 通知；确认点的数量与授权含义不变。
- [ ] AC-5 交接：`03` §1 与 `issue-session-flow` 写明交接三步与 `--takeover`；本票的两次交接（出方案会话到 G0 会话、G0 会话到全新实现会话）真实执行，每次读回 `taken-over`，owner 标记换成接手会话的 id，交出方此后不再写这个 worktree。
- [ ] AC-6 新 provider：`08` §7.4 列出接入新 provider（含本地模型）要补的各处，至少含路由表 Provider 映射、`route_policy.PROVIDERS`、`cli.py` 两处 `--provider` 取值、`08` §7.3 型号映射、发布包与安装落点、回归测试；本票 `PROVIDERS` 与 `--provider` 取值不变。
- [ ] AC-7 发布：使用发布包追加首个包含 #460 的 minor 版本（拟 1.26.0），既有历史与成员集合不变，实际版本记进 summary 与 verification；模板 digest 已刷新；`usage-bundle.sh --verify`、`change-template-sync.sh --verify-digest`、`codex/runtime/tests` 全量单测与 `bash codex/tests/smoke.sh` 通过；安装与项目采用保持未执行。
- [ ] AC-8 试跑：本票按「本票试跑编排」完成。方案审查不超过两轮，结论写进确认点 1 候选；实现由 Codex 经交接接手；代码审查由全新的只读 Claude 会话对实际候选 head 给出 PASS，其后只追加记录提交，同一会话核对记录提交的完整 diff 后给出记录核对结论并写明最终 head（放进确认点 2 候选与 Issue 评论，不回写仓库）；每个阶段的实际型号、推理强度、轮次与结论记入 verification 与审查证据索引。
- [ ] AC-9 闸门：exact scope、文档预检 OK、判级投影读回 `projected`；治理步骤 G0 独立 commit 后 STOP，全新会话重读后继续，首张开始回执在 G0 之后生成；最终停在确认点 2 之前，推送与 PR 不早于确认点 2。

Issue 正文 AC-1 至 AC-6 与本节的对应：AC-1→AC-1，AC-2→AC-2，AC-3→AC-3 与 AC-5，AC-4→AC-4，AC-5→AC-7，AC-6→AC-8。AC-6 与 AC-9 来自 Issue「要做的」第 5 条与平台闸门。

## 场景与反例

| 场景 | 按新合同应当发生什么 | 必须排除的误读 |
|---|---|---|
| summary 没写 `roles` | 一切照旧；平台仓 complex 照旧由另一方审代码，Claude 实现由 Codex 审，Codex 实现由 Claude 审 | 不因新规则要求历史或新 Issue 补写 `roles`，也不把默认审查方换成第三个 provider |
| 日常运维 Issue（如 CI 修复），判级为 complex | 默认不绑定，沿用现行流程，不做方案审查 | 不因为是 complex 就要求绑定角色或审方案 |
| 已发布项目（`change_control: production`，包括平台仓）的开发类 Issue | 默认不绑定，沿用现行流程；平台仓 complex 照旧由另一方审代码 | 不因为是开发类 Issue 就绑定角色或审方案 |
| 负责人明确要求某个已发布项目的 Issue 使用角色绑定（本票即此例） | 可以绑定，合同写明负责人原话的出处 | 不把会话自己的判断、路由结果或「看起来适合」当成负责人的明确说明 |
| 负责人为一个 small 任务手工指派角色 | `plan_reviewer` 写 `none`，不做方案审查，确认点 1 写「方案审查: 未绑定」 | 不把未绑定当成缺项 |
| 绑定了角色的 complex Issue 写了 `plan_reviewer: none`，或 small Issue 绑定了审方案方 | 校验失败（第 9 条）；small 也想审方案，就按现行规则显式要求 complex | 不靠作者自觉补审，也不给 small 加方案审查 |
| 判级未定（`awaiting-triage`），包括 `confidence: low` 但仍写着 complex | 校验失败（第 1 条），判级定了再绑定 | 不按写着的 complex 要求方案审查或 verification |
| 平台仓 complex 把 route 的 review 覆盖成 `human-merge`，并写 `code_reviewer: none` | 校验失败（第 7 条） | 不靠路由覆盖跳过平台仓的审代码义务 |
| 开发阶段项目（`confirm: 1`）绑定了审代码方 | 审代码在 `aisoft open-pr` 之前完成，结论写进 verification 并带进 PR 通知 | 不因没有确认点 2 就省掉或推迟审代码 |
| T02 发布前发现 `origin/main` 已发布 1.26.0 | 停下升级，写明哪些开始回执、完成记录与审查要重建，负责人裁决后再发布 | 不在已有回执的分支上集成 `main`，也不 rebase 后沿用旧回执 |
| 负责人在确认点 1 才首次给 complex Issue 指派审方案方 | 先完成方案审查，再更新同一确认点的候选 | 不先批准、后补审 |
| 方案审查两轮仍 FAIL | 未解决的发现原样列进确认点 1 候选，人批准时裁决 | 不开第三轮，也不由出方案方自行认定通过 |
| 人在确认点 1 改了实现方 | 按新 provider 重新解析路由卡，`route_provider` 与 `roles.implementer` 一起改，差异写 `override_reason` | 不只改一处让两者冲突 |
| 审代码与实现同为 codex，只是另开会话 | 校验失败（第 6 条） | 不把同一 provider 的新会话当另一方 |
| 实现中途发现合同要改，或 G0 之后还要改治理文字 | 按现行规则停下升级给人 | 不由实现方或出方案方自行改已批准的合同，也不在票里改路由表 |
| 交接后出方案会话发现 spec 笔误 | 通知当前写者，由写者改或交回 | 不自己进 worktree 改 |
| 本地模型经 Codex CLI 运行 | 先按 `08` §7.4 登记为独立 provider，才能绑定角色 | 不写成 `codex` 冒充另一方 |
| 项目仍 pin 旧版本却写了 `roles` | 旧 runtime 报 `unsupported front matter syntax` | 不绕过解析器；先采用新版本 |

以上是文本合同审议，不是模型行为实验；本票真实跑一遍的部分见 AC-8。

## 风险与回滚约束

- 主要风险是把角色读成新的权限来源或第二套确认点。文字写明角色只决定由谁做，不授予权限，确认点不变；由钉子测试、方案审查与代码审查核对。
- 审查独立性被同一 provider 的新会话掏空：规则按 provider 判定，runtime 校验。平台仓 complex 的审代码义务不随路由覆盖改变（第 7 条）。
- 旧 runtime 读到 `roles` 失败：见下节「兼容性」。本票自己的 summary 在 T01 落地解析器之后才写 `roles`。
- 治理文件与开始回执：路由表的字节摘要进开始回执，所以全部治理文字在治理步骤 G0 独立受控应用、commit 后 STOP，G0 之后不再改。全新会话按交接三步 takeover，重读批准合同、治理 diff、当前规则与 worktree/owner/HEAD 后再出票，原批准持续有效。
- 验证分层：全量单测与完整 smoke 依赖发布包与源码一致（采用夹具先校验最新发布），所以只在 T02 发布之后跑；G0、T01 只跑定向检查，不把定向通过写成全量通过。
- 推送：确认点 2 之前不推送、不建 PR。带 `roles` 的 summary 能否过推送范围闸门，T01 提交之后在干净工作树上从同一 SHA 读回四个角色，再用源码 runtime 对它离线复现；已安装 broker 的真实读回在确认点 2 获批后的首次推送时取得，此前记 NOT RUN。
- 审代码与最终 head：实质改动都在受审 head 之前提交（审查证据索引的说明在 G0）。PASS 之后写者依据审查方的原样输出只追加记录提交（verification 与证据索引的本票一行）。同一只读审查会话再核对受审 head 到最终 head 的完整 diff：只动这两份文件，记录与原输出一致，没有改写更早的结论；给出记录核对结论并写明最终 head。这条结论放进确认点 2 候选与 Issue 评论，不回写仓库，免得为记下它的 SHA 再追加提交。
- 推理强度：路由 effort 为 max。实现会话按 Q4 用 Codex xhigh，审代码按负责人全局规则用 Claude high。负责人在确认点 1 的裁决写进 `override_reason`，路由卡不改；实际读到的值如实记录，不由会话自行认定已满足。
- 发布包版本与 `main` 前进：`review-candidate` 要求 change_base 到候选 head 是线性历史，开始回执又钉住各票的 BASE。所以首张开始回执之前 `origin/main` 前进时，可以把从未推送的分支 rebase 到新 `main`，同步更新 change_base（本 spec「授权与基线」、plan 与 verification 的执行记录围栏）并重跑文档预检；首张开始回执之后不再集成 `main`。T02 发布前 fresh 读回 `origin/main`：1.26.0 没被占用就照常发布；已被占用就停下升级，写明哪些开始回执、完成记录与审查要重建，由负责人裁决后再发布，不手工拼接别人的 release 条目。确认点 2 之后首次推送遇到 `BASE_BRANCH_STALE` 时按现行推送规则集成，结果记进 verification。实际版本以 verification 为准。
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

1. 有 `roles` 就必须有 `route_provider` 与 route 卡，且 route 卡 `process` 不是 `awaiting-triage`（判级定了再绑定）。
2. 键恰好是 `planner`、`plan_reviewer`、`implementer`、`code_reviewer` 四个。
3. `planner`、`implementer` 取 `route_policy.PROVIDERS`；`plan_reviewer`、`code_reviewer` 取 `PROVIDERS` 或 `none`。
4. `implementer` 等于 `route_provider`。
5. `plan_reviewer` 不是 `none` 时不等于 `planner`。
6. `code_reviewer` 不是 `none` 时不等于 `implementer`。
7. 平台仓的 complex（判断与路由细化规则 S1、P1 相同，取自 summary 的 `gitea_url`），或 route 卡 `review` 为 `cross-provider`、`cross-provider+security` 时，`code_reviewer` 不能是 `none`。
8. `plan_reviewer` 或 `code_reviewer` 不是 `none` 时，`required_docs` 必须含 `verification`。
9. route 卡 `process` 为 `complex-development` 或 `complex-production` 时，`plan_reviewer` 不能是 `none`；为 `small-direct` 时必须是 `none`。

是否绑定 `roles` 由写合同的会话按路由表「适用范围」判断，或由负责人明确指派；runtime 不校验适用范围（不按 `change_type` 或 `change_control` 判断）。不写 `roles` 时一切照旧：没有角色约束，不做正式方案审查；平台仓 complex 由未参与实现的另一方审代码，Claude 实现由 Codex 审，Codex 实现由 Claude 审。

### 确认点格式

确认点 1 只在 summary 绑定了 `roles` 时，在路由行下面加两行：

```text
角色: 出方案 <provider> · 审方案 <provider|none> · 实现 <provider> · 审代码 <provider|none>
方案审查: <审查方 型号/推理强度 · 第 N 轮 · PASS/FAIL；未解决的发现逐条列出；未绑定写「未绑定」>
```

- 负责人在确认点 1 才首次指派或改变 complex Issue 的审方案方时，先完成方案审查，再更新同一确认点的候选。
- 确认点 2 的「交叉审查」行在绑定了 `roles` 时，审查方取 `roles.code_reviewer`；没绑定时照旧。
- route 卡 `confirm: 1`（开发阶段，没有确认点 2）且绑定了审代码方时，审代码在 `aisoft open-pr` 之前完成，结论写进 verification，并按确认点 2 候选的「交叉审查」行格式写进 PR 通知。
- 本票的过渡写法：解析器在 T01 才落地，确认点 1 时本票 summary 还没有 `roles`。两行由当前写者取自「本票试跑编排」的绑定与 verification 的方案审查记录；T01 写入 summary 后读回，必须与批准的值一致。

### 交接三步

1. 交出方提交全部改动，工作树干净，记下 exact branch 与 40 位 HEAD，然后停止写入；交接说明写明这两项与下一步。
2. 接手方核对 branch、HEAD 与工作树都和交接说明一致，再用自己的会话 id 执行 `claim-worktree --takeover`，读回 `taken-over`；此后每次 broker 推送带自己的会话 id。
3. 交出方不再写这个 worktree，旧会话 id 推送会被 `WORKTREE_OWNER_MISMATCH` 拒绝；要再写，由当前写者按同样步骤交回。

交接放在票与票之间：进行中的票不跨写者 `--resume`，接手方从已完成并有执行记录的票之后继续（execution-adapter）。

### 兼容性

- summary 的解析器只有一个：`contract.parse_front_matter`。首个包含 #460 的发布包版本（拟 1.26.0）之前的 runtime 读到 `roles` 会报 `unsupported front matter syntax`，所以项目要先采用这个版本再写 `roles`；已采用项目继续 pin 原版本，行为不变。
- broker 的推送范围守卫（`codex/runtime/aisoft_main_integration.py` 的 `scope()`）只用正则读 summary 的 `issue`、`branch`、`status`、`gitea_url`、`pr_url` 与 `documents` 里的 `spec`，不调用上述解析器；`roles` 的四个键都不叫 `spec`。T01 提交之后从同一 SHA 读回四个角色，再用源码 runtime 对它离线复现（`GitRepository.scope` 与 `verify_history`）；已安装 broker 的真实读回在确认点 2 获批后的首次推送时取得。
- 模板只加说明，不改 front matter 字段；按模板生成 summary 的测试不受影响。
- 没有 API、数据迁移或部署影响；broker 操作表、manifest、标签集合不变。使用包成员集合不变，只追加一个 minor 版本。

合并后的维护层动作不在本票授权内：负责人在 Mac 重装技能（`skills/` 与 `codex/runtime/` 有改动），会话读回 `check-installed-drift.sh` 与 `aisoft-platform-readiness.sh`，结论写成 Issue 评论。

## 已确认的决定

负责人 2026-12-06 在项目线程答复 Q1–Q5，原话：「Q1 方案审查只要复杂项目才需要。还有一点非常重要，这个多模型方案只会用于项目开发过程中。日常运维的 issues，不建议这么复杂。或者对于特定任务可以手工指派。其它按建议」。确认点 1 候选发出后，负责人同日在项目对话补充适用范围，原话：「我建议当前多模型协作方案只用于新项目的开发。已经发布版本的项目先不要使用这个方案。除非我明确说明。」据此定案如下，上文已按定案改写。

1. **Q1 方案审查只在 complex 做。** 绑定了角色的 Issue，路由卡 `process` 为 complex 时必须绑定审方案方，并在确认点 1 之前完成方案审查；small 不做，`plan_reviewer` 写 `none`。写成校验第 9 条。小任务也想审方案，就按现行规则显式要求 complex。
2. **适用范围：只用于开发类 Issue。** 「开发」指新增或变更功能与能力的 Issue。日常运维 Issue 默认不绑定，沿用现行流程；负责人可以为特定任务手工指派（写进 Issue 正文、派单任务书或确认点 1 的答复）。项目阶段的限制见第 7 条，两条合起来写进路由表「角色（可选）」的「适用范围」，见决策 9。
3. **Q2 两层都可以选用。** runtime 对平台仓与项目仓一视同仁，不写 `roles` 时行为不变；项目要先采用首个包含 #460 的发布包版本。按第 7 条，默认只有开发阶段的项目绑定；平台仓已是生产阶段，默认不绑定。
4. **Q3 选 A。** 确认点 1 的批准同时授权当前写者开可见的实现会话，本票由出方案会话在 Herdr 开 Codex 会话；任务书自包含，负责人随时能接管，信任与登录提示由负责人处理。没有可见会话能力时，按 `issue-session-flow`「派单」把任务书交给人。
5. **Q4 型号与推理强度。** 审方案 Codex gpt-6.2-astra / xhigh；实现 Codex gpt-6.2-astra / xhigh；审代码另开只读的 Claude Opus 5.5 / high 会话，不与出方案会话共用上下文。与路由 effort max 的差异由负责人在确认点 1 裁决，写进 `override_reason`。
6. **Q5 按 provider 判定「审查方不是作者」。** 同一 provider 新开的会话不算另一方；以后的本地模型即使经某个 CLI 宿主运行，也登记成独立的 provider id。
7. **只用于还没发布版本的新项目（适用范围补充）。** 「新项目的开发」对应开发阶段，即仓库 `change_control: development`、首次生产发布之前；「已经发布版本的项目」对应生产阶段 `change_control: production`，包括平台仓。生产阶段的项目默认不绑定角色，沿用现行流程；负责人明确说明时可以为特定 Issue 绑定，合同写明负责人原话的出处。本票在平台仓，属于负责人明确要求的首次试跑（见「本票试跑编排」）。runtime 不按 `change_control` 判断，理由见决策 9。

## 未决问题

无。
