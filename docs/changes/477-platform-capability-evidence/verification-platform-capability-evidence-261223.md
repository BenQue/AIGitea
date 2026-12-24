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

## 2026-12-24 收口裁决：本票仅交付 T01

Ben 于 2026-12-24 裁决：#477 只交付 T01，即获准固定 Git 上的 list、正式入口枚举与历史双向定位；本票正式验收范围仅原 AC-1、AC-2，继续满足 T01 的 A1～A8、V0/V1 及适用授权、安全和质量要求。原 AC-3～AC-14 移交由 Claude 另立的新票承接（含 AC-13 本人实读随原 T03 移交）；这些事项未启动、未交付，保留 NOT RUN，不计通过、豁免或推送许可，本会话不代立新票。为完整保全原三票合同、任务语义和 T01 原始执行证据，Plan 全文、既有 git_scope 清单及原 start/base/head 均不改；T02、T03 在原图保留 pending，仅表示原拆票未执行，已不属于本次 PR 的交付范围。git_scope 保留为原授权文件上限，不授权本次实施后续功能。本段为现行交付与验收裁决，取代下文原三票合交及全部14项本票验收的安排；原条款、失败、审核与残余留作历史和后续移交依据。以整批起点 e8a31437641d8441037dcfafb14ea65bd709a2a4 到新候选完成适用检查和未参与实现的 Claude 独立整批审核后，停在确认点2；不整合主干、不改路由，推送与建 PR 等 Ben 单独明确授权。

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
| AC-1 | PASS | T01 · ce83cbeb 固定候选的六条必测与 R2 双轴 PASS；来源枚举、去重、缺口、未知分母见 T01 核收节 |
| AC-2 | PASS | T01 · ce83cbeb 固定候选的双向定位、孤立/改名/退役/旧目录/多对多反例与 R2 Spec PASS；限制见 T01 核收节 |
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

### T01 代码审核轮次

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| T01-代码-1 | Codex gpt-6-astra/high | Claude Opus 5.5/high，Standards 与 Spec 独立会话 | e6bb23d5c027895ddc04dc0ac64fa0fa91329f83 | Standards FAIL；Spec FAIL；Security PASS（材料访问受限） | 两轴均发现固定输入依赖漂移与部分查询语义阻断；导航去重、延期来源、原行及防御反例一并修复，待第 2 轮核收。原文与运行边界见本文末尾 |
| T01-代码-2 | Codex gpt-6-astra/high | Claude Opus 5.5/high，原 Standards / Spec 独立会话 | ce83cbeb99884787f94545716b5a752c497d5012 | Standards PASS；Spec PASS；Security PASS | 完整材料现可读；原阻断已修复，非阻断残余及独立验证边界见 T01 核收节 |
| T01-代码-3 | Codex gpt-6-astra/high | Claude Opus 5.5/high，原 Standards / Spec 独立会话 | bd72fe01007526c434012a757b5effda04c109d7 | Standards PASS；Spec PASS；Security PASS | 完成状态候选通过；两轴逐行核 Plan/Verification 差异并复用未变化的 R2 代码判断；原残余不变，新增非阻断观察见下文 |

### 仅 T01 收口后的独立核验

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| T01-代码-4 | Codex gpt-6-astra/high | Claude Opus 5.5/high，独立 Standards 与 Spec 会话 | 7198d828481727995cd09dc5a252df5181763ec6 | Standards FAIL；Spec PASS（末两项检查未核）；Security PASS | B1：smoke 的合成 manifest 硬门失败，保持真实失败。原方案与前三轮历史不清零；本次修复待复验复审 |
| 整批-1 | Codex gpt-6-astra/high | Claude Opus 5.5/high，独立 Standards 与 Spec 会话 | 7198d828481727995cd09dc5a252df5181763ec6 | Standards 轴 FAIL；Spec 轴 PASS（末两项检查未核） | 两轴覆盖 change_base e8a31437641d8441037dcfafb14ea65bd709a2a4 至本候选。不能以 Spec 的有限 PASS 抵消 B1，也不据此进入确认点2 |
| T01-代码-5 | Codex gpt-6-astra/high | Claude Opus 5.5/high，原收口 Standards 与 Spec 独立会话 | bc6fa3f833028f9a05501617bc2bf04b2ce30553 | Standards PASS；Spec PASS；Security PASS | B1 已实质修复，12 项同版检查 PASS；原失败及残余保留，未核项与首推前提解读进入确认点2 |
| 整批-2 | Codex gpt-6-astra/high | Claude Opus 5.5/high，原收口 Standards 与 Spec 独立会话 | bc6fa3f833028f9a05501617bc2bf04b2ce30553 | Standards 轴 PASS；Spec 轴 PASS | 覆盖 e8a31437641d8441037dcfafb14ea65bd709a2a4 至本候选；仅 T01，尚未获推送或 PR 许可 |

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

## T01 接手与启动 · 2026-12-23

SF-P1-477-T01-HIGH-261223。实际 Codex `gpt-6-astra / high`，已由本会话元数据读回。执行者 `01a2a371-5620-7912-b0d3-6b2cff691245`，按原交接授权接手同一工作树。claim 返回 taken-over，owner 读回一致。HEAD 为 `624fa99546ffc269f83428fe289011350f4b527d`，启动 staged/unstaged/untracked 均为空。主线 fresh fetch 后仍为整批基线，原票 open/approved，classify 文档预检 OK、applied=false，verify 为 projected。

已读当前 README、AGENTS、03、06、08、路由及执行适配与本票合同。实际技能为安装的 Matt v1.3.1 implement，commit `24fe0ef7737efae15c87225755e9f6f5965e4888`，目录摘要与 manifest 一致。首轮误将目录摘要作单文件摘要比较，改用既有目录算法后核对通过，未修改安装。路由唯一差异为 Ben 明确批准的 effort=high。原 Spec、Plan 及语义摘要与批准一致。

受限环境的 Broker 预检及首次 prepare-ticket 返回 TRANSPORT_ERROR；首次 claim 因 .git 只读未写入。逐项通过单次主机权限后成功，未扩大持久授权。失败的 prepare-ticket 未生成目录或回执；仅一次成功 prepared。工具回执 scope 是整票上限，本次实际写范围仅 Plan 的 T01 五个工程文件及必要共用记录。未运行验收、未审核，AC-1/AC-2 保留 NOT RUN，T02/T03 禁止启动。

原始 start：`.superpowers/aisoft/477/T01.json`；保全副本：`/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/T01-start-original.json`；SHA-256 `733b0433dbb5379fc09c62a44144dae0c2a8dda955b8b834cff7fd6bd42ec7d1`。整批 change_base 与首票 ticket_base 分开记录。

```aisoft-execution
{
  "change_base": "e8a31437641d8441037dcfafb14ea65bd709a2a4",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 477,
          "branch": "change/477-platform-capability-evidence",
          "owner": "01a2a371-5620-7912-b0d3-6b2cff691245",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-477-platform-capability-evidence",
          "provider": "codex",
          "plan_path": "docs/changes/477-platform-capability-evidence/plan-platform-capability-evidence-261223.md",
          "semantic_hash": "bd1cd1658f56e973b4cbde2d00251887d5017cb4c7193ab9060c753eb2a15d06"
        },
        "ticket": "T01",
        "ticket_base": "624fa99546ffc269f83428fe289011350f4b527d",
        "raw_plan_sha256": "a038e757806e3464ad83a15cbbb443850f0e67a8a4857bebc33645a93c5c010d",
        "scope": [
          "codex/tools/platform-capabilities.py",
          "codex/runtime/aisoft_capabilities/__init__.py",
          "codex/runtime/aisoft_capabilities/sources.py",
          "codex/runtime/aisoft_capabilities/permissions.py",
          "codex/runtime/aisoft_capabilities/evidence.py",
          "codex/runtime/aisoft_capabilities/report.py",
          "codex/runtime/tests/test_capability_sources.py",
          "codex/runtime/tests/test_capability_evidence.py",
          "codex/runtime/tests/test_capability_query.py",
          "README.md",
          "docs/platform-capabilities.md",
          "docs/governance/review-evidence-index.md",
          "docs/changes/477-platform-capability-evidence/summary-platform-capability-evidence-261223.md",
          "docs/changes/477-platform-capability-evidence/spec-platform-capability-evidence-261223.md",
          "docs/changes/477-platform-capability-evidence/plan-platform-capability-evidence-261223.md",
          "docs/changes/477-platform-capability-evidence/verification-platform-capability-evidence-261223.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/477/issue-477-7277f7fb897c8693-bd1cd1658f56e973.md",
        "scratch": ".superpowers/sdd/issue-477-7277f7fb897c8693-bd1cd1658f56e973",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "grill-me, to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider+security",
          "confirm": "2"
        },
        "source_evidence": {
          "codex/vendor/mattpocock/v1.2.2/manifest.json": {
            "sha256": "a7e1ccccdc1ccc3d0c9af8ec0e7788cf3ac7bc0c308aaaa011ccc493c5d216da",
            "tag": "v1.2.2",
            "commit": "8b36d4fb2635b3c21998dcd8144439c9e5ba7302"
          },
          "codex/vendor/mattpocock/v1.3.1/manifest.json": {
            "sha256": "7cbdaa40307eed3258eddc1019db7f0927864b70d48cd382e202be1e7214e3dd",
            "tag": "v1.3.1",
            "commit": "24fe0ef7737efae15c87225755e9f6f5965e4888"
          },
          "codex/vendor/superpowers/v7.0.0/manifest.json": {
            "sha256": "ad9a021021ce607b35d6aa4e54bf3fb6ef572b148e08966bdf7200293629f692",
            "tag": "v7.0.0",
            "commit": "bb92a77741419a4ab5f06e711a283343f1ada0c3"
          }
        },
        "model_configuration": "not observed by helper; caller records actual model/effort in verification"
      },
      "necessary_ignored": {
        ".superpowers/aisoft/477/review-evidence/R1/manifest.json": {
          "sha256": "237969db1ccef1d9abe2f5ab958b16a6d6da699503e7c60881451b62c778bfbf",
          "disposition": "archived-in-verification"
        },
        ".superpowers/aisoft/477/review-evidence/R2/reports-manifest.json": {
          "sha256": "c8dff29a85d8e7e8e3e9833ba37a62018a3d77438a01ebdb10c1126c8cb86232",
          "disposition": "archived-in-verification"
        },
        ".superpowers/aisoft/477/review-evidence/R3/reports-manifest.json": {
          "sha256": "302ec44cf1ca0b47e03444761a2f8f7afe6849dacc764827b0151f6014038b59",
          "disposition": "archived-in-verification"
        },
        ".superpowers/aisoft/477/review-evidence/close-261224/R1/reports-and-authorization-manifest.json": {
          "sha256": "004ab4feac28c494fe89c724e4be8e4ed417acf6358d082eb7568026f5444502",
          "disposition": "archived-in-verification"
        },
        ".superpowers/aisoft/477/review-evidence/close-261224/R2/reports-validation-manifest.json": {
          "sha256": "0516fa8e0f98e82eaa80c4218fc0af5fcb386a6a21cdef68de150b4b248a5e46",
          "disposition": "archived-in-verification"
        }
      },
      "base": "624fa99546ffc269f83428fe289011350f4b527d",
      "head": "ce83cbeb99884787f94545716b5a752c497d5012",
      "semantic_hash": "bd1cd1658f56e973b4cbde2d00251887d5017cb4c7193ab9060c753eb2a15d06",
      "validation_sha256": "4a7a2a3cb840b62f89feb8040ec65c13d6b1ee38d0acd6ac62e4bd10c69b3019",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/R2-final-required-1.log"
        },
        {
          "command": "git diff --cached --check",
          "result": "PASS",
          "evidence": "/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/R2-final-required-2.log"
        },
        {
          "command": "git diff --check \"${TICKET_BASE:?}\" \"${REVIEW_HEAD:?}\"",
          "result": "PASS",
          "evidence": "/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/R2-final-required-3.log"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/R2-final-required-4.log"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_capability_sources tests.test_contract tests.test_change_audit",
          "result": "PASS",
          "evidence": "/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/R2-final-required-5.log"
        },
        {
          "command": "python3 -B codex/tools/platform-capabilities.py list --at e8a31437641d8441037dcfafb14ea65bd709a2a4 --source git --format json",
          "result": "PASS",
          "evidence": "/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/R2-final-required-6.log"
        }
      ],
      "reviews": {
        "Standards": {
          "result": "PASS",
          "task": "e5d404eb-0d00-436a-aa09-c7ef940094c0",
          "sha256": "7631493a48b2827ee66fdab893f2f905f7bf970389d290ffa201684a68c179f0"
        },
        "Spec": {
          "result": "PASS",
          "task": "e3648fe4-6d09-407e-97b3-303a1bb09943",
          "sha256": "5d8a6e25a7f8b832201cd73a732422ea89b7c0624e7503b11951a51418e22b13"
        },
        "Security": {
          "result": "PASS",
          "same_report_as": "Standards"
        },
        "head": "ce83cbeb99884787f94545716b5a752c497d5012",
        "provider": "claude",
        "model": "claude-opus-5-5",
        "effort": "high",
        "boundary": "静态审核；测试为 Codex 作者实跑"
      },
      "completion_state_review": {
        "head": "bd72fe01007526c434012a757b5effda04c109d7",
        "round": 3,
        "Standards": {
          "result": "PASS",
          "task": "e5d404eb-0d00-436a-aa09-c7ef940094c0",
          "sha256": "ca1386981be1fe3bc9a3f1882f4d5d029a9d419486c7da03188b96ec3f2ecd6c",
          "report": "/Users/benque/.local/share/herdr-review/private/e5d404eb-0d00-436a-aa09-c7ef940094c0/R3.md"
        },
        "Spec": {
          "result": "PASS",
          "task": "e3648fe4-6d09-407e-97b3-303a1bb09943",
          "sha256": "91fa69363a95d8faf01a8f02e946620ccd9c55c03e8e02ea3e6cec05b31828ee",
          "report": "/Users/benque/.local/share/herdr-review/private/e3648fe4-6d09-407e-97b3-303a1bb09943/R3.md"
        },
        "Security": {
          "result": "PASS",
          "same_report_as": "Standards"
        },
        "provider": "claude",
        "model": "claude-opus-5-5",
        "effort": "high",
        "boundary": "本轮只核状态/记录；同代码 R2 审查复用；测试为 Codex 作者实跑"
      }
    }
  }
}
```


### T01 实施与独立来源对照（待代码审核）

本节追加于原启动记录之后，不改变前述合同阶段、方案审核与未执行时点。执行方仍为当前真实 Codex 会话，实际 `gpt-6-astra / high`。本票仅 T01；T02/T03 未启动，未生成其回执，未做试读或真实站点集合扫描。

**实现范围。** 五个工程文件：`codex/tools/platform-capabilities.py`、`codex/runtime/aisoft_capabilities/{__init__,sources,permissions}.py`、`codex/runtime/tests/test_capability_sources.py`。复用现有合同 resolver，通过固定 Git blob 的私有临时文档快照调用，不执行目标树代码，不切用户分支。`list --source git --format json` 是真实入口；无站点 CLI、后台服务、安装、缓存、模型调用或写请求。临时快照结束即删除。`--project/provider/environment` 只记请求场景；缺少采用证据时保持 unknown。

**独立对照。** 证据根为本机 `/Users/benque/.codex/visualizations/2026/12/23/01a2a371-5620-7912-b0d3-6b2cff691245/477-T01/`。`independent-baseline-complete.json` 由工具之外的 Git 原生命令、README 原行及 bundle JSON 枚举，`independent-reconciliation-complete.json` 对照输出原生键，六组 exact 集合均相等。固定树始终为 `e8a31437641d8441037dcfafb14ea65bd709a2a4`，未硬编码分母。

| 来源 | 独立分母与实得 | 去向与限制 |
|---|---|---|
| 正式功能入口 | 16 / 16 | 全部仅定位；深查 0，行为验证分母未知 |
| README 本地导航 | 90 / 90 | 固定对象可定位，不访问外链 |
| 变更目录 | 217 / 217 | 2 个有显式链接候选，215 个待归类；不按标题猜归属 |
| 全部可达提交 | 1866 / 1866 | 含 252 个可达合并；逐提交对第一父提交取差异。464 有路径候选，1402 待归类；可达不等于受保护线上已核 |
| 当前发布成员声明 | 98 / 98 | 98 个独立来源对象；未证明安装或使用 |
| 历史发布成员声明 | 3036 / 3036 | 39 个版本的声明，按 version/source/target/mode 去重；不将声明摘要算成字节核验 |
| 指定工程来源路径 | 181 / 181 | 根 Markdown、skills、codex/tools、codex/runtime、usage；19 有导航关系、162 待归类。完整历史差异另覆盖其余路径 |

**修正记录。** 初版独立清单只含首父链 254 提交、220 合并，不能覆盖合同的全部可达合并历史。自检后增加嵌套合并反例（先失败，再通过），改为全部可达提交并重新独立枚举。旧 `independent-baseline.json`、`list-initial.json` 和对账保留为过程证据，不用作最终查全依据。另增加历史成员退役反例；补正必要映射或当前发布成员缺失时返回 1（安全部分结果），不是 0。所有这些均发生在首次代码送审之前。

| A 组 | 预期、唯一变化及实得 | 证据 |
|---|---|---|
| A1 | 固定本仓树，工具外六组集合逐键相等；真实站点集合不在本次授权，未枚举 | independent-baseline-complete / independent-reconciliation-complete；真实 list 输出 |
| A2 | 旧目录与合法未声明 Verification 可定位；删除已声明文件、重复目录、同号异仓均保留缺口且不强归类 | test_legacy_directory_uses_pinned_history、test_existing_resolver_reports_declared_and_optional_documents、test_missing_required_file_is_one_gap_and_not_a_pass、test_declared_mapping_collision_cannot_hide_a_second_directory、test_conflicting_mapping_and_other_repository_number_do_not_join |
| A3 | 去导航仍保留实现差异；无票号提交、改名、删除、仅文档、嵌套合并、历史退役成员、一来源多入口均保留原生对象并去重 | test_missing_navigation_preserves_independent_implementation_history、test_rename_retirement_document_only_and_orphan_changes_are_not_lost、test_nested_merge_history_is_not_limited_to_first_parent、test_historical_release_members_survive_removed_current_declaration、test_one_source_can_link_two_features_without_duplicate_source_count |
| A4 | 仅隔离集合回执。Issue/PR 分型；已核空集合 0/0 与无总数 0/null 区分；漏页、上限、权限不足、集合变化均不能查全 | collection_*、test_empty_collection_is_known_empty_only_with_stable_total；无真实站点集合或业务项目访问 |
| A5 | 相同 Git 对象反复生成除观察时间外一致；隔离仓 status/HEAD 不变，无 Git 网络或写命令，异常标准输出为空。没有真实远端写入，故不虚构远端审计 | test_rebuild_is_identical_and_never_changes_repository、真实 CLI 错误路径测试；临时文件由上下文回收 |
| A6 | 同一 #474 固定对象经可信诊断对应原映射；只改隔离 spec 即显示工作区异版；换成 symlink 即拒绝；前版 parser 无 evidence 选项，明确静态“不支持”，不运行历史代码 | A6-fixed-diagnostic.txt、A6-dirty-diagnostic.txt、A6-reconciliation.json；旧工具树 d85f350c56cb95269dc8b271d91aa8f1e9f80e46；诊断不证明后置核收 |
| A7 | 拒绝权限先于取数；外部 URL/逃逸链接不跟随；跨仓声明不合并；GIT_DIR、伪造授权参数、未知提交同一安全错误，stdout 为空 | permission_denied、unapproved_full_response、symlink_and_external_links、CLI unsafe/forged 测试；无 T02 撤权重判 |
| A8 | 同样固定事实加项目条件仍 unknown；移除可靠总数，denominator=null 且 complete=false；不根据隐藏对象构造降级信息 | test_cli_project_filter_cannot_claim_current_effectiveness、test_collection_counts_are_typed_deduplicated_and_require_independent_total |

**验证状态。** 指定 Python 套件当前 84 项 PASS，原始输出 `targeted-tests.log`；文档预检 PASS（changes=218，pass=2，gap=0）。全量 runtime、固定提交 diff、review-candidate 与独立代码审核另在后续追加确切版本和结果。此前 79、81 项通过是中间版本；新增反例 red/green 原始输出保留在本会话，不覆盖成初次通过。当前 AC-1/AC-2 的核收仍待同版独立审核，T02/T03 各 AC 保留 NOT RUN。


### T01 第 1 轮正式收件及修复（未核收）

- Standards/安全：task `e5d404eb-0d00-436a-aa09-c7ef940094c0`，terminal `t1mz`，原生 `a59570a0-0de3-4f40-92b7-2ce99bbaec41`。原文 SHA-256 `6f5e98b66220338651c27972b6f2646cde7177ebfecb50c1bf5652f417c71c49`。Standards FAIL（M1、M2 阻断）；Security PASS 无阻断，但未读完整材料，不能当成完整候选审核已通过。
- Spec：task `e3648fe4-6d09-407e-97b3-303a1bb09943`，terminal `t1n0`，原生 `953325a2-0974-4063-b0ae-e7839c30b9ca`。原文 SHA-256 `f139c5147eac17ad2e5ac2d352f2f39bb2e9da6a6fe852c4b73e19704db0cb96`。FAIL（F1、F2 阻断，F3/F4 中等及 F5）。
- 两者均由共用工具 `collect --keep` 正式收取并全文读完。工具读回实际 `claude-opus-5-5/high`、仅 Read/Grep/Glob、delivered=true、无代理转派、无 compact/mismatch。报告本身没有声称读取到强度；high 来自共用工具的原生运行核对，不改写其原话。两会话为本票复审短留，历史保留。
- **运行偏差**：Read 被限制在执行工作树，无法读取工作树之外的证据根，所以第 1 轮没有审到完整补丁、日志、独立对照及 A6 原件，只审了当前文件。不能把该轮算作 V0/V1 全面复核。已将同一批获准材料逐字节复制到忽略目录 `.superpowers/aisoft/477/review-evidence/R1/`，含 `manifest.json` 校验，不复制私人会话或扩大资料范围。R2 必须读到完整固定范围。
- 六条必测的固定候选结果实际全部 PASS，`R1-required-results.json` 与 1～6 日志绑定 e6bb23d5 完整 SHA。全量 runtime 首次 1011 tests 因 loopback 沙箱限制出现 18 个 PermissionError；固定候选权限复验 1014 tests / 320.150s / OK。两份日志保留。该执行证据不代替独立审查。

| 发现 | 实施处置与反例（待同版复审） |
|---|---|
| Standards M1 / Spec F1 | 保持 resolver 源码不变；在独立、有限时/字节的可信进程调用。只把固定树文档、策略、技能和清单作为输入，当前可信解析器实现另记摘要；核心依赖不匹配或策略格式不支持时列 resolver-version-limited。AISOFT 主机覆盖不进入该进程，Git 子进程环境收窄。加入带 route_provider 的固定输入、脏策略、主机 development 覆盖和历史不兼容策略反例 |
| M2 / F2 | 对安全、已授权来源保留 partial，读取/对象/树/导航/历史上限、缺对象、浅历史、重复入口分别成 gap，受影响类别 complete=false、分母 null、退出 1。非法提交、身份、危险路径仍统一退出 2。保留已读来源，不把缺口改成通过 |
| Spec F3 / F4 | 导航按目标对象去重，同时保留 origins 和关系次数；断链带文件/锚点/行缺失原因。外部及越界链接只显示 out-of-scope 与原行，不回显 URL。README 延期清单逐行保留。真实固定树导航由旧 90 条关系修正为 62 个对象、90 条关系，延期 13 行 |
| Standards L1/L2/L3/L4/L5，Spec F5 | 空 releases 等异常安全兜底；授权先取数反例改 patch 真正的 Popen；非标题行引用不吸收后续不相干章节；解析器 Git 路径在隔离进程加固；Cc/Cf 控制字符拒绝并测默认 Markdown；发布成员定位实际 source 原行；空差异归 empty；被抑制名称仍在内部区分改名但不输出其摘要 |
| 已知边界 | Permission 默认仅用于受控 Git / 隔离测试接缝，未接站点；各级声明不证明安装、当前权限或行为生效。T02 撤权、证据判定和 T03 试读仍 NOT RUN。安全输出存在性不可区分继续优先于披露细节 |

指定套件修复后已一次实跑 93 项 PASS（R2-targeted.log）；其后仅补进程组超时回收与实现摘要范围，将在新固定候选完整复验。初始导入红灯、五个行为挑战失败和修复首轮四个失败分别保留 R2-new-tests-red、R2-challenges-red、R2-sources-first；其后 32 项、带路由反例与 93 项通过分开记录。当前仍无 T01 done，未放行 T02。

R1 审核证据副本清单归档摘要：`237969db1ccef1d9abe2f5ab958b16a6d6da699503e7c60881451b62c778bfbf`，路径 `.superpowers/aisoft/477/review-evidence/R1/manifest.json`。本次候选守卫首次因缺少 ignored 处置拒绝（未送审）；现将 byte-identical 副本的清单及处置显式存入本票 execution，原 start 不变。R2 继续以完整新候选核六条必测。


### T01 核收记录 · R2 PASS 后完成状态提交

本节时间：2026-12-23T16:16:43.189967+00:00。仅 T01 的 AC-1/AC-2；主结果表由初始 NOT RUN 更新为 PASS，前述历史段与原审查报告不改。其余 12 项 AC、T02/T03、试读、CI、PR、合并和部署未执行，不作整票完成。

- 实施者仍为 `01a2a371-5620-7912-b0d3-6b2cff691245`，`gpt-6-astra/high`，分支/工作树和原始 start 未变。
- change_base `e8a31437641d8441037dcfafb14ea65bd709a2a4`；ticket_base `624fa99546ffc269f83428fe289011350f4b527d`；实施与六条必测完成锚点 `ce83cbeb99884787f94545716b5a752c497d5012`。该范围已由原两轴 R2 静态审查 PASS。
- R2 原文均正式 collect --keep、完整读回，工具核实际 `claude-opus-5-5/high`、只读、无转派/压缩/型号偏差。报告自身未读回强度，high 是发起方共用工具的原生核实。Standards SHA `7631493a48b2827ee66fdab893f2f905f7bf970389d290ffa201684a68c179f0`；Spec SHA `5d8a6e25a7f8b832201cd73a732422ea89b7c0624e7503b11951a51418e22b13`。原件位于前述两个任务的 private/R2.md；阅览副本及摘要见 `.superpowers/aisoft/477/review-evidence/R2/reports-manifest.json`。
- 六条必测在完整 ce83cbeb 候选均 PASS；指定套件 93 tests。全量 1023 tests / 434.585s / OK，启动代码版 b812e3ed，随后到 ce83cbeb 只有 ignored 证据归档记录（已核完整差异），无代码或测试变更。原守卫的缺 ignored 处置拒绝、一次误传短 SHA 的拒绝均未生成候选；改用归档记录及完整 SHA 后机械 PASS。
- 工具外原件对照与当前输出九项一致：16 正式入口、217 目录、1866 可达提交含 252 合并、98 当前成员、3036 历史成员、62 导航对象/90 关系、13 延期行，以及 source 原行。实际读取 16,771,861 / 33,554,432 字节。作者做了完整集合对账；Spec 独立数过 16/62/90/13，其他数量没有声称由审核方独立复算。
- A3 补充隔离合批（两票、发布与提交说明无票号、共享合并）PASS，摘要见 R2-A3-batch-challenge.json；原夹具为临时目录已回收，报告明确这不是审核方的独立实跑。A6 同票 #474 仅核固定文档诊断及隔离反例，不核任何 T02 原件。
- 本次只将 Plan 的 T01 图状态同步为 done，并保存 completed 所需的 start/base/head/semantic/validation/AC/checks。由于包含 Plan 状态，按现行路由规则由原两轴核对新固定候选，计 T01-代码-3；不冒充“仅 Verification”的免计轮次核对。核对结束前本地交接状态保持待最终记录核验，不放行下一票。

**R2 非阻断残余，保留原判断。** Standards 将旧 route 卡兼容门、非法发布清单整单拒绝列为 Low；Spec 将历史解析依赖不同时，未带 route_provider 的旧合同未充分显示版本受限列为 Medium，但明确不阻断本次 e8a3 的 AC-1/AC-2。其他 Low 包括：无片段且首行 front matter 的整文件链接只扫描首行；含敏感词锚点可能误判树外；worker 故障在目录级过度标成版本受限；某些文档 SourceGap 会使整组目录退到 not-read；非规范旧目录与模板的缺口口径；非法清单或非 UTF-8 保守退出 2。仅有逐子进程期限、无全局时间上限；个别被抑制的延期标题可回原行。以上不隐去、不扩成已修复；后续如获准使用历史版本，应先核适用影响，本会话不启动 T02 或额外实现。

**审核与实测界限。** 两轴仅 Read/Grep/Glob，无 Git/测试执行。完整 patch、日志和当前源文件现已读到；HEAD/clean、patch 摘要绑定来自本会话机械核验包，审核方未独立算哈希或执行 Git。Standards 只独立抽核部分数字；Spec 的独立计数范围如上。安全专项 PASS 只覆盖本次 T01 只读查询，未外推站点授权或下游生效。


### T01 第 3 轮核收与本地完成

本轮固定 BASE `624fa99546ffc269f83428fe289011350f4b527d`、HEAD `bd72fe01007526c434012a757b5effda04c109d7`。原 Standards 与 Spec 会话已正式收取并全文读回第 3 轮原文：Standards PASS、Spec PASS，Standards 单列 Security PASS；没有阻断。实际 `claude-opus-5-5/high` 由共用工具核实，两任务 delivered=true、只读 Read/Grep/Glob、无转派/压缩/型号偏差。报告自身没有从元数据独立读回 high，原话保留。

两轴逐行核对 ce83..bd72 的 Plan/Verification 差异，并对比五个工程文件的 patch blob 索引未变，故复用 R2 代码/测试/行为与安全判断；本轮没有再做代码审查或独立实跑。start 原文、change_base 与 ticket_base 区分、六条精确 command、实现 head=ce83、AC-1/AC-2 PASS、其他十二项 NOT RUN、原 FAIL 历史及残余均得到核对。作者守卫 `review-candidate-R3.json` 机械 PASS（含 done 完成结构），同版六条 `R3-required-results.json` 全 PASS，指定93项、真实CLI原件与R2相同。首次沙箱 typed Issue 读返回 TRANSPORT_ERROR，单次必要权限复验成功，没有改变合同或身份。

完成结构继续绑定已审实现锚点 ce83；本轮状态审查结果另存 completion_state_review，不把当前记录提交冒充已跑代码版。1023项全量仍为此前同代码作者实跑，未重复执行。SHA/clean/祖先关系/validation摘要由作者机械工具核实，审核方未执行Git或计算哈希；独立计数与未复算边界沿用R2。

**原文与新增观察。** 第3轮原文位于两个既有任务的 private/R3.md，摘要见 execution 的 completion_state_review；逐字副本清单 `.superpowers/aisoft/477/review-evidence/R3/reports-manifest.json` 已归档。Standards 没有新增 Low，补充 Info：通用异常兜底、U+2028/2029、兼容为假路径未直接测试及 Permission 默认布尔等仍按R2原报告保留，绝未标成已修复。Spec 新增非阻断 Low：Plan 引言“三个 Ticket 均未开始”是批准时快照，实时以图中 T01 done、T02/T03 pending 为准；不修改合同语义。历史版本兼容 Medium 仍未解决，任何后续历史查询须先核其影响，本票不扩修或启动后续票。

**收口。** T01 的 AC-1/AC-2 已完成，仍不是 #477 整票完成。此提交仅追加本票 Verification，按 route-policy 由同原两轴对最终 HEAD 做纯记录核对、不增加代码审查轮次；核对结果及最终 HEAD 只进入本地交接包，不回写仓库、不发公开评论、不启动确认点2/PR。收件收尾后即停，T02/T03 未 prepare、未试读或取样；无 push、PR、merge、部署、安装、路由或写者变更。审核回收和原生历史的实际结果留本地交接包。


### 2026-12-24 接续、裁决出处与首次整批失败

本次接续标识 `SF-P1-477-T01-CLOSE-261224`。同一原写者、gpt-6-astra/high、原树与分支从 `e0f14f60c545a67e279e0ef279fe2ce41bb973c5` 干净续接；受控 fetch 后 origin/main 仍为 `e8a31437641d8441037dcfafb14ea65bd709a2a4`，未整合主干。原 Plan 完整 SHA-256 `9efe32d149fcc507a25b03bf5c39a534f11dc5b1a27c7ebd11dc23bc402bfcd8`、任务语义、git_scope 和 start 均不改，未 prepare 或 resume，原起点与完成史完整保留。新裁决由三份正文承接，机械兼容不代替独立合同判断。

**直接授权出处。** 原始用户消息在本会话 `01a2a371-5620-7912-b0d3-6b2cff691245`、回合 `01a2a730-d837-7002-a450-8d5d3ad08d45`（2026-12-24）。获准摘录副本 `477-T01-close-261224/direct-user-close-instruction.md` 的 SHA-256 为 `80d490879b48a2be868abe2c1e8e787e0f62255d9b3f6ed906011f4fe0ecd165`，原话包括“Plan 和 Summary 的 git_scope 一个字节都不改”“AC-1、AC-2 在本票验收，AC-3 到 AC-14 移交 Claude 另立的新票”“审过就停在确认点 2。推送和建 PR 等 Ben 单独说。”审核阅览副本在上述 close-261224/R1 目录。P1 准备稿（摘要 0b69fe56155cc4fe237af65d6aa068a4fb7770d3119fbb2e1009b4e595db42bb）的删票/缩路径建议被当前直接裁决取代，不作为已执行结果。

**验收分流的含义。** AC-13 及原 Spec §6.4 / Plan 本人实读的首推条件随 T03 移交，已不属于本次仅 T01 的验收及提交前提；这是明确的交付范围调整，不记本人实读通过或豁免，不代替确认点2。原文保留，后续另票须自行核准。本票只在 e8a31437641d8441037dcfafb14ea65bd709a2a4 固定树验证 AC-1/AC-2；CLI 虽接受其他完整提交，历史解析依赖不一致且无 route_provider 的旧目录未充分标记版本受限，这一 Medium/Low 残余须进入确认材料与移交清单，不能宣称历史查询普遍有效。

**7198d828 实测。** 本次前十项检查 PASS，包含六条必测、93项指定套件、真实JSON与默认Markdown list、整批差异、文档及 usage-bundle VERIFIED 1.30.0。JSON 与原R3只差 observed_at，事实一致而非逐字节相同。第12项 classify --verify 477 为 projected、applied=false。第11项 smoke 真实 FAIL，耗时633.979秒：其中1023项runtime在313.585秒内OK，但后置#380硬门命中本票测试251/255/442行的manifest字面路径，退出1，此后smoke步骤未运行。12项命令/退出码和原日志在本会话附件 `477-T01-close-261224/close-validation.json` 与 close-check-01..12.log；原失败绝不被runtime通过抵消。

**独立收件。** Standards/安全任务 `74c13de3-d2a8-4af9-ad8d-00fd37e2ef99`、Spec任务 `83ee124d-02a8-49e5-8a42-f20be990fbf7` 均为未参与实施的新可见只读会话，实际claude-opus-5-5/high由工具核实，Read/Grep/Glob、无转派/压缩/型号偏差。Standards原文SHA `1357b04f4de0c405e3f5918f0503ac9ad7719f3141bac59cf98a484775fa21c6`，Spec原文SHA `17c6f68e95d42d5f602bd060f7afad783797caece00806699a679c9de01b6abc`，均已正式collect并全文读回，私有原件为对应任务的R1.md。Spec读到投递时前十项快照，末两项记待核；Standards随后读到完整失败结果。两轴只做静态判断，Git/摘要/测试是作者机械与实跑证据。完整补丁full-index格式与守卫默认格式不同，摘要不能跨格式直接比较。

**B1处置及停止条件。** 三处实际只写临时合成树，未读真实manifest；仍按硬门失败处理。范围内修复改为从现有 codex/tests/fixtures/manifests 的冻结JSON读取并解码，以最小字段覆盖生成临时检出的副本；不改smoke、不加豁免、不改runtime、不删断言或只拆字符串躲门。36个原测试名与130个断言调用未变，36项定向验证通过，原封不动抽出的#380守卫块退出0；仍须新候选完整复验，当前不据此签完。Standards曾建议对第3轮已PASS后出现第4轮FAIL保守交Ben裁决，该建议原样保留；本次按Ben明确恢复所含必要复验、原03 §8普通失败自主修复办理测试夹具修正，不涉及规则/权限裁决。#380同因失败计1，原历史不清零；后续任何明确停止条件照旧执行。

**非阻断发现。** 除原Medium/Low/Info全部保留，本轮新增：默认Markdown缺少gaps说明、查无匹配时正文只有空列表（Low）；CR/LF之外的Unicode分隔符可能影响原行号（Info）；首推实读移交和裁决出处现补充说明。未交付README导航、使用包分发或后续命令，不能宣传为已分发/可从导航发现。新票未立，本会话不代立；移交落点与历史兼容限制明确交负责人。#474离线诊断的REVIEW版本提示属于需回查原件的观察，不是自动阻断或自动通过。


### 2026-12-24 同版复验与整批核收 · 仅 T01

**新候选证据。** 原完成结构仍锚定 ce83，保留为历史；当前代码与测试候选为 `bc6fa3f833028f9a05501617bc2bf04b2ce30553`。其六条必测及全部 12 项适用检查均已实跑 PASS，完整命令、退出码与日志清单在本会话 `477-T01-close-261224/R2/complete-validation.json`。check-01～11 包含工作区/暂存/逐票/整批 diff、文档与 porcelain、93 项指定套件、真实 JSON 与默认 Markdown list、usage-bundle VERIFIED 1.30.0、classify projected（applied=false）；第12项为完整 `bash codex/tests/smoke.sh`。完整 smoke 耗时597.274秒，退出0，包含1023项runtime（291.047秒），结尾为 static smoke checks passed；不把内部重复套件相加，不借用7198失败运行中的runtime结果。真实查询固定 e8a3，结果事实与原版一致，只观察时间不同。

**本轮原件。** 两任务已正式 collect --keep 并全文读完。Standards/安全原件 `/Users/benque/.local/share/herdr-review/private/74c13de3-d2a8-4af9-ad8d-00fd37e2ef99/R2.md`，SHA-256 `371774aabec0bcc934c3ab2a950cee0cc33197e8219b54bb0b421cc250e3158e`；Spec原件 `/Users/benque/.local/share/herdr-review/private/83ee124d-02a8-49e5-8a42-f20be990fbf7/R2.md`，SHA-256 `61335e0c3e2a421259809443cf1bfce4070ca2586f62b8b632d4e376738ed4b1`。可读副本与同版验证摘要归 `.superpowers/aisoft/477/review-evidence/close-261224/R2/reports-validation-manifest.json`，摘要已记入 necessary_ignored。工具 observations 为 match、delivered=true，实际 claude-opus-5-5/high，仅 Read/Grep/Glob，无转派、压缩、型号或权限偏差。报告自身不能读回 high；不改写其表述。

**独立结论及边界。** Standards、Spec 逐票及整批均 PASS，Standards 单列 Security PASS。两轴逐行核修复、夹具来源、36个测试名与130个断言，并核 smoke 完整结束及同版日志。四个runtime、Plan及其余合同没有变；B1 fixed，裁决出处已补。Git、摘要、clean、祖先和测试执行由作者实测；审核方只读静态核对，没有独立执行 Git/测试/CLI、计算哈希，未独立复算所有历史总数，A3/A6已回收夹具不能重跑。未宣称站点、安装、下游或远端CI通过。

**残余与确认点2。** 前轮所有 Medium/Low/Info 保留。新观察：合成夹具的被测键多由测试覆盖，实际只在临时仓写入；#380正则不识别变量形式的目标路径，两轴确认这是实际采用统一合成来源而非只拆字符串。若未来收紧门禁需要正式豁免，另行授权，不改本票smoke。当前版本同版证据已在本节补齐，不重写ce83完成史。历史解析依赖不一致且无route_provider的旧目录仍未充分标版本受限；验收仅针对固定e8a3，不承诺任意历史版本。默认Markdown未显示gaps、空匹配说明、原行及其他已列限制继续移交，未分发或增加README导航。

两轴均认为第3轮已PASS，未触发“第3轮仍FAIL”，本轮未找到明确合同冲突；原保守升级建议和#380同因失败1次保留。两轴同时指出“AC-13及原首推实读前提一并移交”是作者对Ben六条裁决的解释，原指令没有逐字写出首推前提；确认点2材料必须请Ben明确这一点，不能记作已批准豁免。T02/T03保持pending，AC-3～AC-14仍NOT RUN，Claude另票未立，当前会话不代立。

**后续仅记录核对。** 本次只补映射Verification和审查证据索引本票一行，按route-policy由同两原审核会话核最终HEAD的纯记录差异，不增加代码审查轮次。最终记录核对、回收和完整HEAD只进入本地确认点2材料，不回写形成循环、不写Issue评论。本轮没有推送、PR、合并、主干整合、安装或部署授权；完成后停。
