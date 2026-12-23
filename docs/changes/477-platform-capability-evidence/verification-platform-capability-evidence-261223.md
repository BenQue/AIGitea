---
issue: 477
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/477
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
risk_flags:
  - functional-change
  - cross-module
  - authorization
confidence: high
depends_on: []
status: pending
branch: change/477-platform-capability-evidence
created: 2026-12-23
updated: 2026-12-23
---

# #477 · 验证与审查记录

[Spec 验收标准](spec-platform-capability-evidence-261223.md#ac) · [Plan 验证方法](plan-platform-capability-evidence-261223.md#matrix) · [判级](summary-platform-capability-evidence-261223.md)

## 基线与范围

- 2026-12-23，站点项目 `aisoft-platform`。立项后回读 #477 开放，原文与立票时一致，初始评论 0。无外部阻塞依赖。
- 合同编制基线为 `e8a31437641d8441037dcfafb14ea65bd709a2a4`。受控获取后与本地 main、origin/main 及本工作树初始 HEAD 一致。此值不代替获批后实际 change_base、ticket_base 或待审 HEAD。
- 范围为 A～F 和 G1。送审时已完成需求、判级和合同准备，首轮转人工保管、正式收件待核。第二轮已正式核收，Spec 通过、Plan 有条件通过，尚未批准开发。未执行 T01～T03，未开展真实能力盘点、现场取证、试读、代码审核、CI、安装或部署。历史样本不算本票执行。

### 合同阶段核对

| 核对项 | 实际结果 |
|---|---|
| 受控读回原票、评论和主线 | 正文未改，立项时 `needs-analysis`。单写者认领 `change/477-platform-capability-evidence`，未创建执行回执 |
| `codex/tools/aisoft resolve-route 477 --provider codex` | production，R3、S1、G1、D4，`differences` 为空。路由表 SHA-256 为 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae` |
| `codex/tools/aisoft classify 477` 及判级投影 | 文档预检 OK。按映射 Summary 执行 `codex/tools/aisoft classify --apply 477`，结果 updated。生命周期由受控操作转入 spec-drafting |
| `codex/tools/aisoft classify --verify 477` 和原票回读 | projected。开放票仅有 type/platform、complexity/complex、spec-drafting。[唯一判级记录](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/477#issuecomment-25873)正文一致。Matt 两个分诊标签无受控投影入口，未声称写入 |
| `codex/tools/aisoft check-change-documents --issue 477 --evidence` | 编制时 14 项均有任务、方法和结果行，全部待执行。此次引用诊断不计运行回执 |

## 执行结果

合同批准时尚无实施命令或执行回执。执行时按 [Plan](plan-platform-capability-evidence-261223.md#review) 留存各阶段原始命令、实际输出、退出码、环境、版本、独立预期和反例实得。受限原件保留在原授权位置。记录未执行、失败及后置核收的时点，不用文档预检替代。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | T01 · 正式入口、分来源完整度与对账尚未核验 |
| AC-2 | NOT RUN | T01 · 双向定位和未归类变化尚未核验 |
| AC-3 | NOT RUN | T02 · 六层版本及旧包适用性尚未核验 |
| AC-4 | NOT RUN | T02 · 后置原件与执行范围尚未核验 |
| AC-5 | NOT RUN | T02 · 旧 D3 兼容及历史归属尚未核验 |
| AC-6 | NOT RUN | T02 · 语义关系定位与撤销尚未核验 |
| AC-7 | NOT RUN | T02 · 引用、执行与独立支持去重尚未核验 |
| AC-8 | NOT RUN | T02 · 增量重查与无缓存重建尚未核验 |
| AC-9 | NOT RUN | T02 · 用途授权及撤权重判尚未核验 |
| AC-10 | NOT RUN | T02 · 错误定位和冲突反证尚未核验 |
| AC-11 | NOT RUN | T03 · 四种查询、可见性与无写入尚未核验 |
| AC-12 | NOT RUN | T03 · 独立首答、复用和摘要反证尚未核验 |
| AC-13 | NOT RUN | T03 · 跨会话成本对照及本人实读尚未核验 |
| AC-14 | NOT RUN | T02 · G1 脱敏样本与独立性尚未核验 |

## 交叉审查

[四角色指派与出处](summary-platform-capability-evidence-261223.md#判级结论与职责)已登记。下表的 HEAD 为合同编制基线，未提交的审稿对象单独以文件摘要标识。未进入确认点 1。逐票双轴、整批和安全专项代码审查均未发生。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex（方案） | Claude Opus 5.5 max | e8a31437641d8441037dcfafb14ea65bd709a2a4 | 正式核收待核 | 原答复判 Spec FAIL、Plan 有条件 PASS，整体暂不提交确认点 1。S-1 未解决。未启动复审 |
| 方案-2 | Codex（方案） | Claude Opus 5.5 max | e8a31437641d8441037dcfafb14ea65bd709a2a4 | Spec PASS，Plan 有条件 PASS | 已正式核收。可进入确认点 1。P-1 部分落实，R2-1 与 R2-2 见下。无新增实施授权 |

### 方案-1 原答复与核收边界

2026-12-23，`SF-P1-477-PLAN-R1-261223`。发起方送审前与原答复后核对四文件一致。以下 SHA-256 对应当时的工作树字节，本文为其后追加的记录。

| 对象 | SHA-256 |
|---|---|
| Spec | `80cbe00342ffbad86f392dce15185c7b22b825c1225269f8d9192483a79d4826` |
| Plan | `8124cbe619c41d00fd554a69becb9c74487cddefd42536ec3a306eb1564f5fa1` |
| Summary | `f809a0c6eb0ed9505f35d3f24dee5cd385c709fb524399c444dbdad758ec0c14` |
| Verification（送审前） | `851d123500de3f9ef51928d093e9387697747df2b2fbd19d33825b0c0eebb424` |
| 原会话最终答复正文（按原权限查阅） | `2c26f05929e25a8f3ef4bce65881519deb038f5361a6ddfa3f32a803ab638629` |

Herdr 原任务已送达，原生记录显示 Claude Code 2.1.356、`claude-opus-5-5`、`max`，仅调用 Read、Grep、Glob。发起方读完原答复。共用工具 2.1 对内置计划附件的检查限定 2.1.355，本次 collect 返回「计划附件后主线断开」，未产出正式报告。附件影响未核。保留原任务及历史，不代签、不重派。原答复只作风险输入，未满足正式方案审查收件要求。该轮为静态审查，未实测现场、站点、安装件或任何 AC。

### 方案-1 发现与待处置项

下列为原发现索引及编制方建议，均未据此变更送审合同或作出授权。

- **S-1，阻断**　Spec §6.2.1 尚缺真实来源的用途、字段、接收者、时效与撤权的可执行依据，以及什么范围能排除反证。建议逐来源限定最小可用事实和独立授权条件。Broker 可读不等于获准披露或交模型，重读变化触发重新核实。不能证明当前完整时只报可披露历史。补 T01、E/F 成对样例。
- **P-1**　按题和组隔离读者、固定版本与供料范围，遮断 #472、#474 和候选工作树对旧合同题的答案泄露，授权和成本先明确。
- **P-2、P-3**　固定获准且可复查的确认点 2 记录，分别绑定展示与许可。不要因补记改变首推候选，不默认公开本人原话。建议保留缺实读不首推，严格程度由 Ben 裁决。仅同意提交不代表放弃实读。
- **P-4**　保留三票的建议以 T02 开工前核准旧包历史样本、G1 和站点后置原件为前提。按事实、关联与失效、授权与 G1 分段留证，不折抵九项 AC 或放宽依赖。
- **N-1～N-7**　依次核必要来源与退出码、站点调用授权、T03 与原票返修边界、观察指标归属、证据篇幅、旧 D3 版本与夹具、指派出处。保留逐票文件限制，未扩权或另发评论。

### 方案-1 转人工与方案-2 正式核收

2026-12-23，Ben 明确同意将首轮原任务转人工保管。原答复与留存副本摘要一致。原任务已核实结束，登记为 `manual_released`，只释放认领，窗口、原文及原生历史均保留。首轮正式收件仍待核，第二轮不补签。上方方案-1 及送审稿中关于复审进度的文字均为当时快照。

**方案-2**　`SF-P1-477-PLAN-R2-261223`。新独立会话实际使用 Claude Code 2.1.357、`claude-opus-5-5`、max，只读使用 Glob、Read、Grep，未转派。原请求及最终答复已核对。共用工具正式收件 `match`，无缺项或不匹配，已读完原文。第二轮临时标签已回收，登记释放，Claude 原生历史保留。仅作静态方案审核，未执行任何 Ticket、站点验证或独立试读。

| 核对对象 | SHA-256 |
|---|---|
| Spec（463 行） | `9f475bd9e237fa52f89d8e9e677ab8fa9863363a35a83db129fa3a34464d5bc8` |
| Plan（452 行） | `efdfc7802346c70a6f886115d387846555ec1d566604808902baf871c9e6194e` |
| Summary（与首轮相同） | `f809a0c6eb0ed9505f35d3f24dee5cd385c709fb524399c444dbdad758ec0c14` |
| Verification（本次登记前） | `cfe6edbcaba33dd9041af97a1641055b1b405dd783decdbf009fa7afa8bc0e6f` |
| 方案-2 请求 | `498d5e6ebd827b155030a1099de88d77b8c2a425879badef10988fbe0169e3ed` |
| 方案-2 原文（新任务首份报告，按原权限查阅） | `ececaa3bd998b177f6655604ae886ddc3df2c1c60cab570f46b527d05df219c2` |

**首轮 12 项复核结果。** 已落实 7 项（P-2、P-3、P-4、N-1、N-4、N-5、N-6），等效处理 4 项（S-1、N-2、N-3、N-7），部分落实 1 项（P-1）。S-1 在合同层解决。P-3 认可显式豁免与提交分开，P-4 认可三段覆盖九项 AC、整票核收一次。原话、真实授权和样本可用性仍按各自时点核实。

**确认点 1 前的余项。** Claude 判定无阻断，可以进入确认点 1。以下为原报告索引及编制方核对，仍须在确认候选中呈现原意见，未据此改动被审合同。按 [03 §7](../../../03-Issue-Spec-Plan与单闸门开发流程.md#L410)已达两轮上限，余项交 Ben 裁决。

- **R2-1（重要，P-1）**　[Plan 第 303、310、313 行](plan-platform-capability-evidence-261223.md#L303)须区分通用查询的版本边界和试读准备方的题内隔离。编制方已从 `83cfd735d3810cbd8c2a0ba65ed8d802a5f37731` 核实 [#470 历史记录](../470-platform-doc-center/verification-platform-doc-center-261218.md#L1970)含目标答案。第二题另核 1576–1588、1966–1994、3021 行，第三题另核 3020 行等复盘。两组同样扣留题解，隔离派生信息，核对正式规则不被删减。不得把样本行号写进通用实现。
- **R2-2（确认材料）**　就 [Plan 第 46 行](plan-platform-capability-evidence-261223.md#L46)逐操作列对象、实际返回集合、处理者、模型、允许输出和留存范围。按编制基线的 [Broker 源码](../../../codex/runtime/aisoft_host_access/broker.py#L2084)，按票读评论会带回该票全部可读评论，不能只获准读取两个 ID 后再事后过滤。代码层核对此处不证明已安装版本或授予站点权限。
- **O-1～O-3（可选）**　区分工具定位与获准人员核实语义。提前确认旧包和 G1 材料可得性及授权覆盖，不预读受限内容。试读采用空白上下文并禁用读者工具及 MCP，评分与实施分离。以上均未启动。

<a id="approval-477"></a>

## 确认点 1 · 合同批准与交接起点

2026-12-23，Ben 在 P1 原会话确认修订后的 Spec、Plan 和四项安排，授权完整预检无阻断后批准合同并启动 T01，明确暂不启动 T02。依据为原会话当次直接决定和同版确认候选（SHA-256 `6da20789816cc4612ffe10dab49ff2056b55f0b89a8b550b384d353593025bce`）。原记录按原权限复核。上文的未批准、未复审等文字反映各自时点。

| 批准对象 | SHA-256 |
|---|---|
| Spec | `f6f2931701100751a7b8f374d1ad5e12362ecefa14a24ab4398eb84a00a224c2` |
| Plan 原始全文 | `a038e757806e3464ad83a15cbbb443850f0e67a8a4857bebc33645a93c5c010d` |
| Plan 任务语义 | `bd1cd1658f56e973b4cbde2d00251887d5017cb4c7193ab9060c753eb2a15d06` |
| 候选 Summary | `f809a0c6eb0ed9505f35d3f24dee5cd385c709fb524399c444dbdad758ec0c14` |
| 本次登记前 Verification | `96e174e2231df1f3060bd50bbfd50c36933c1fe117a159813930032f8a93589f` |

[Plan 的两轮处置](plan-platform-capability-evidence-261223.md#review-map)经负责人裁决。R2-1 区分机械核源和同题两组扣留，O-1～O-3 已纳入批准稿。第二轮结论仅适用于原送审字节。未追加第三轮，首轮未补签。

**获准边界**

- R2-2 只在原来源许可、通道和当次身份均可核实时适用。T01 真实盘点用本仓固定 Git，站点集合用隔离材料。后续 #472 所需四个读操作按候选表核准的实际集合办理，整批限受控进程，获准模型仅看职责所需最少片段。未授权读取整仓站点集合、公开原件或跨仓采集。
- 旧包及 G1 的实际可得性和接收方权限仍待核。独立 T01 不依赖这些材料。即使条件补齐也不得据此自动开 T02。
- 独立试读沿用候选的六份首答、复用及反例各一、最多两个重测，准备和评分独立。本次不启动试读。确认点 2 依方案 C 在原确认记录核收，不默认向 #477 写评论。未授权推送、开 PR、合并、安装或部署。

**完整预检原始回执**　从本票认领工作树执行 `codex/tools/aisoft classify 477`，退出 0。核定 [入口的 plan 模式](../../../codex/tools/aisoft#L332)及[未传 --apply 时的返回分支](../../../codex/tools/apply-classification-labels.sh#L425)。本次未写判级标签。

```text
路由 #477: complex-production · frontier/max · spec-plan · verify full+reverse-proof · review cross-provider+security · skills grill-me, to-spec, to-tickets, implement, issue-session-flow · confirm 2
文档预检 #477: OK
{"issue":477,"project":"aisoft-platform","repository":"aisoft-platform","action":"set-classification","applied":false,"change_type":"platform","complexity":"complex"}
```

**执行条件回读**　已安装 Broker 的 `git.fetch.main` 返回 PASS，主线跟踪引用、本地 main 和变更分支批准前 HEAD 一致，整批起点 `e8a31437641d8441037dcfafb14ea65bd709a2a4`。本票四个候选文件均逐字节匹配，正文未变，D4、四角色与路由一致。映射 Summary 生命周期改为 approved。独立调用 `gitea.issue.labels.set` 仅更换本票生命周期，返回 updated / PASS。再读原票为 open、approved、type/platform、complexity/complex，`codex/tools/aisoft classify --verify 477` 返回 projected、applied=false。按 approved 与 production 解析合同、核对身份、16 路径及全部 14 项验收映射通过。以上均不算 T01 实施或行为验证。

**写者边界**　批准及交接由 P1 登记。T01 实施按下方补充决定，由合法接手的唯一写者在干净的合同提交上核实分支、归属和批准，取得并持久化真实开始回执。仅批准合同不产生 T01 完成证据。

### 确认点 1 补充决定 · T01 的实施强度

2026-12-23，Ben 明确要求新建可见的 Codex 实施会话接手原工作树，指定 Astra 6 high。按 [路由覆盖规则](../../../skills/aisoft-platform/references/route-policy.md#L168) 在 [Summary](summary-platform-capability-evidence-261223.md#L30) 登记。仅本次 T01 的 Codex 实施 effort 由 max 改为 high。上方预检为批准时的原始回执，Plan 第 33 行是默认路由，本次以补充决定为准。原批准提交 `02cc5c8f385918385e92e5041e7ac7639468f729` 的 Spec 和 Plan 字节、任务语义、整批起点、四角色及独立审核范围保持不变。T02 与 T03 仍待命。接手者核准实际配置、归属和同一提交后，才可登记真实 start。

**覆盖后预检**　`codex/tools/aisoft resolve-route 477 --provider codex` 的唯一差异为 effort（默认 max，本票 high）。重新执行 `codex/tools/aisoft classify 477`，退出 0，原始回执如下。

```text
路由 #477: complex-production · frontier/high · spec-plan · verify full+reverse-proof · review cross-provider+security · skills grill-me, to-spec, to-tickets, implement, issue-session-flow · confirm 2
文档预检 #477: OK
{"issue":477,"project":"aisoft-platform","repository":"aisoft-platform","action":"set-classification","applied":false,"change_type":"platform","complexity":"complex"}
```

## 后置核收

确认点 2 的本人实读、提交授权、实际推送、PR 头、CI 和人工合并均未发生。后置记录按 [Plan 的分阶段规则](plan-platform-capability-evidence-261223.md#cost) 通过获准渠道关联，不追写既有候选或提前生成完成记录。
