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
depends_on: []
branch: change/472-delivery-session-handoff
created: 2026-12-19
updated: 2026-12-19
---

# #472 · 交付计划

## 全局约束与接口

- 只在批准后由一名合法写者在 change/472-delivery-session-handoff 工作树执行。原调度仅跟踪、核收和按授权安排后续，Claude 方案审核与实现审核分开，均在可见独立会话内。按 03 §1 完成交接，先核对干净树、完整 HEAD、合法 owner 与授权，票前记录 change_base、ticket_base 和 prepare-ticket 开始回执，固定候选后走现行双轴与整批交叉审核。分支未推送前按 06 §1.0 处理上游变化，重检基线与并行 #468 是否冲突。
- 确认点 1 同时核对实施角色、R3 max 及指定目标的明确通信许可。演练仅一条逻辑消息，真实收尾单独一条，必要的阻塞另报。发送端须能核实负责人的直接授权。没有授权或目标、读取能力不足，保留缺口停止对应步骤，不自动调用其他通道。
- 批准前仅编合同和独立方案审核。实施中的治理修改独立提交后立即停止。fresh run 先重读批准合同、治理差异、规则、当前分支、HEAD 与归属。未完成的 T01 只能由原合法 owner 恢复核验，不跨会话冒用原身份。需换写者时只能首票前或已完成回执入档的票间按三步交接。不能同时满足停止与身份规则时暂停裁决，不跳过 T01 证据或启动 T02。
- 每票及修复后核对范围和证据，执行 review-candidate，Standards 与 Spec 两轴读取同一固定范围。证据、命令、实际角色、来源、漏项与处置写在本票现有记录。每次治理返修仍遵守停止要求。普通失败在授权内纠正，合同冲突、范围或权限变化、不可信验证、同因连续失败三次按 03 §8 停止。方案审查最多两轮，代码审查第三轮仍 FAIL 交负责人。
- 不提前登记完成。验收跨阶段时记录每阶段的实际义务，后置证据未发生保持部分或 NOT RUN，不能用演练填最终 PASS。收尾结果以实际 PR、CI、Issue 与会话读回为准，不为补写远端结果循环改 HEAD。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 统一交付、回报和恢复规则，发布包一致 | - | pending |
| T02 | 反证、历史回放、通信演练、候选验证和真实交接 | T01 | pending |

## T01：执行规范与回报规则

- **交付/范围**：仅修改 Spec 所列三份技能源、usage/bundle.json 及本票必要记录。保留已有结构和硬门，按下表核对变更前后，提交受控步骤。
- **blocked_by**：无
- **AC**：AC-1、AC-2、AC-3、AC-4、AC-5、AC-6、AC-7、AC-8、AC-9、AC-11、AC-12、AC-13、AC-14
- **接口/约束**：遵循全局约束。本票仅验规则、发布包及既有守卫，后续行为由 T02 逐项验证。技能只使用能力名和目标参数，不写个人会话 ID。发布工具以受保护主线完整 SHA 锚定既有历史，基线 1.27.1 时拟发 1.28.0 minor，同期占用则以最新 minor 顺延、重审实际差异，禁止改旧版。
- **验证**：按 Spec 各项对照旧版，确认 Matt 规划阶段引用可达，检查派单、无后续任务、换写者、两处归档描述及错误示例没有冲突。运行 `git diff --check`、`PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate`。以 bash codex/tools/usage-bundle.sh --release 配合版本、实施日期、minor 和发布说明追加版本。执行 `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`，记录对应完整 SHA，复核旧版本前缀、成员集合与变化摘要。
- **Expected**：旧规则中无条件直接归档只适用于明确独立场景。受调度末票有报告和送达条件，实际能力不足时有恢复办法。接口与原测试正常，成员摘要变化只来自三份预期文件。这里只核实规则，不称为实际送达。
- **停止条件**：受控提交后 STOP，按全局约束 fresh run 复核并完成 T01 适用审核和证据后才能推进。发布历史漂移、旧技能冲突需改范围、身份不符时停止。

## T02：验收、候选与交接

- **交付/范围**：在现有 test_session_contract.py 补正反例。完成下列回放、通信演练、最终回归、审核记录与本票交付。仅改测试、本票记录和规定的交叉审核索引。无运行时实现。
- **blocked_by**：T01
- **AC**：AC-1、AC-2、AC-3、AC-4、AC-5、AC-6、AC-7、AC-8、AC-9、AC-10、AC-11、AC-12、AC-13、AC-14
- **接口/约束**：遵循全局约束。按当前合法会话能力执行 S01，S02 至 S07 不向真实环境注入故障。S08 在实际合并后验证。仅执行本次涉及的承诺，不触发后续派单。
- **验证**：按下列映射和场景逐项核实。运行 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance tests.test_route_policy tests.test_ticket_execution tests.test_review_candidate`、`git diff --check`、`bash codex/tools/aisoft check-change-documents`、`bash codex/tests/smoke.sh`。使用 usage-bundle.sh --build 向独立空临时目录导出并比较各声明落点的受影响成员。核对起始与最终文件范围，完成确认点 2 前整批审查和必要复验。远端与合并后按下文核实。
- **Expected**：测试在正确文本通过，删改关键义务的独立副本失败。完整 smoke、导出、回放及获准的通信演练有依据。到提交候选时真实合并结果仍待核；最终证据齐备前不填整票 done。
- **停止条件**：按全局条件。若缺目标授权、回读无法区分实际来源、前置回执不可信或测试需要修改运行时，不得报过，记录准确阻塞和已取得的证据。禁止代合并及静默安装。

## Expected touch points

| 任务 | 文件与核对位置 |
|---|---|
| T01 | execution-adapter.md 的 Txx、恢复、审查、持久证据；aisoft-matt-workflow/SKILL.md 第 4 步；issue-session-flow/SKILL.md 能力表、交接、派单、调度清扫、收尾及错误示例；usage/bundle.json |
| T02 | codex/runtime/tests/test_session_contract.py，docs/governance/review-evidence-index.md 本票一行 |
| 共用 | 本票四份映射文档按阶段维护，合同语义不得静默改变。正式履行时根据 summary 解析，具体路径以 Spec 为准 |

## 数据库迁移

无。

## 测试与验收映射

| 验收 | 独立核对方法与反证 |
|---|---|
| AC-1 | 固定 #470 合并对象。旧 T01 对应基线，T02 至 T04 协同交付，T05 至 T06 验收。列出原 AC 到新任务的多对多对应，核对并集恰为 1 至 17，保留首答隔离、历史反例和 PR 后置检查。故意移除一项应检出缺口 |
| AC-2 | 从 README §5 按 #444 追到路由、ticket_execution、test_ticket_execution、手册与旧 D3 条件。保留 H1 首答漏项与补证差别，已知答案只计复核 |
| AC-3、AC-4 | 同一有效职责复用。用 #470 代码-2 PASS 与同版逐票 FAIL、后续新 HEAD 举反例，不能相互替代 |
| AC-5 | 复核 #451、#454、#470 T06 撤回记录，区分解析完整、测试实跑、远端状态和原文保真 |
| AC-6、AC-7 | S01、S03、S08。核对源端发出、目标实际入站和归档顺序，调度独立记录 |
| AC-8、AC-9 | S02、S04。确认受理无证明、重试上限和重复消息处理 |
| AC-10 | S05。由调度持有的授权记录独立补查 |
| AC-11、AC-12 | S06、S07。对照独立、丢地址、合法交接、错误写者 |
| AC-13、AC-14 | 前述命令、现行 C1 与平台两次确认、未授权发送、归档不需人确认、实际安装读回及 S08。核对历史前缀、旧 pin 和项目不自动采用 |

### 证据与场景

在现有合同测试中限定目标章节，沿用正例和内存变体检查，分别删除或反转规划引用、同范围限制、回报目标继承、末票主动报告、送达前禁止归档、补发上限和恢复去重。对旧版或反向变体确认新增断言能失败。禁止改用户检出制造故障。文本存在与真实行为分别记。反例回放逐项记录输入、期望、实际判断、来源和未覆盖项，独立审核方复核。

| 编号 | 输入与可观察预期 |
|---|---|
| S01 实发 | 确认点 1 已许可且原调度与发送身份都能核实。冻结技能候选 SHA，在真实执行会话按候选规则自行触发一条「#472 演练，禁止派单」消息，带唯一演练标识。记录发送前目标锚点、发送结果、目标新入站与来源、回读时间。调度独立比对，不要求回复。禁止归档在用会话。只证明演练路径 |
| S02 未证实 | 受理成功但无目标记录、缺权限或失去地址的样本，判为未证实并保留现场。拒绝冒充已送达 |
| S03 旧报告 | 混入旧候选、同编号异仓、引用、非授权来源、演练与正式混淆。只有原目标中可核验的本次入站可用 |
| S04 中断 | 超时但实际到达则不重发。明确未到达可补发一次，再失败保留。结果不明或次数未知不补发。重复到达仅核收一次，模拟后续派单数不得增加 |
| S05 真实历史 | 原调度查本批已关闭的 #470，从派单、归档记录、PR #471、两类 CI 和终态独立还原，区分未找到报告与证明从未发送。保留 H1 与生产多问题遗漏。标明最近可靠来源和未核实项，不能重开历史任务 |
| S06 独立 | 用户直接开票正常收尾，受调度丢地址不能冒用该路径 |
| S07 交接 | 已完成票间换写者，继承目标、已发状态和恢复依据，原写者停写。拒绝未完成票跨写者恢复。无真实交接则只记样本 |
| S08 正式 | 实际收尾后在没有用户提醒发送的情况下发最终报告，目标按真实合并 SHA 与来源读回，执行者确认后才可归档。调度独立比对归档前最后有效进展、送达与归档顺序及是否曾需提醒。事后补查不能算主动成功 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。保留启动回执、范围、角色、验证及引用。方案审查见本票 Verification。
<!-- execution-evidence:end -->

## 部署与回滚

无应用部署。确认点 2 前核对变更与原始证据，必要的记录核对结论按路由表写入候选与 Issue 评论。获提交授权后按受控入口建立唯一 PR，逐次核实推送与最终 HEAD 的 CI / verify (pull_request)，不能用 push 事件代替。无法取得所需回执时按现行合同暂停。人合并后核实 merge、关闭状态、对应 CI、终态和文档。按 issue-session-flow 维护层规则由负责人重装，核对漂移与 readiness 后再清理及执行 S08。若 #472 的执行者仍使用旧会话上下文，显式读取合并版规则，注明实际来源，不声称新会话已自动加载。合并后以 Gitea、原会话和调度核收记录补齐真实结论，不改写已合并版本。异常按 Spec 回滚，未运行保留 NOT RUN。
