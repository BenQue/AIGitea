---
issue: 496
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/496
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - external-contract
  - security
  - shared-core
  - platform-governance
depends_on: []
branch: change/496-pr-list-capacity
created: 2026-12-26
updated: 2026-12-26
status: in-progress
---

# Verification · #496 完整 PR 清单

[Issue #496](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/496) · [判级与依据](./summary-pr-list-capacity-261226.md) · [Spec](./spec-pr-list-capacity-261226.md) · [Plan](./plan-pr-list-capacity-261226.md)

## 基线与范围

- 合同起点 `origin/main` 与工作树初始 HEAD 均为 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。当时尚无实施候选、实审 HEAD、推送回执或 PR。后续 T01 治理版本及核收见下文。
- 建票前基线（北京时间 2026-12-26 20:21:38，已安装站点入口）。`all` 与 `closed` 均退出 20，stdout 为空，stderr 为 `READ_SCAN_BOUND` 完整输出越界，stderr SHA-256 前缀均为 `3871b98bd22a`。`open` 退出 0，双遍终页均为 1，条数为 0，stdout / stderr SHA-256 前缀分别为 `37517e5f3dc6`、`7ed29264dc57`。对应立项保管目录下 `read-checks.json` 和三组 `pre-issue-<state>.stdout/.stderr`。仅为旧故障观察，不证明完整历史、取得当前发布许可或候选已达标。
- 负责记录 AC-1～AC-8。实现、独立复核、真实提交与 CI、另批现场各按发生阶段追加。每项注明命令、预期、实际、版本、环境、退出码、原件定位、摘要与限制。正文和敏感数据只在获准位置保存。不得用合同检查代替执行证据。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 · V0/V1/V5 治理部分 | PASS | 见 T01 治理完成记录。完成对象为 G2，仅含 AC-7 治理部分。R 复审和实际交接另核。 |
| T02 · V1/V2 旧版对照、混合及边界样本 | NOT RUN | 尚无候选和实测。 |
| T02 · V3 完整性、回执、CLI 与告警 | NOT RUN | 待获准执行。 |
| T02 · V4 资源、隔离、时间及拒绝路径 | NOT RUN | 未测峰值，未启动并发或压力测试。 |
| T02 · V5 范围、回归、整票与包历史 | NOT RUN | 等待固定版本。 |
| T02 · V6 隔离推演、V7 源码逆向与再应用 | NOT RUN | 待获准执行。 |
| 确认点 2 后的查重、H0、原号、H1、事件 CI 与人工合并 | NOT RUN | 无提交或合并事实。 |
| V7 合并后逐机核实、回退和重装 | NOT RUN | 另需安装及现场许可。 |

### 资源证据记录方法

依 Spec D3、Plan V4。逐次保存组别、样本/版本摘要、重复序号、系统/解释器、PID、每遍实收字节、最大页、输出字节、原始回执摘要、内部和端到端耗时、并发交集、各进程峰值及单位、同次四峰之和、预期与实得、拒绝位置和结论。每组三次，保留失败、缺项、中位数及最差值。触及 80% 记录原因、余量与处置。不得将静态估算、虚拟时钟或 CI 的其他主机结果当成本机实测。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | T02 · 旧版拒绝与新版完整成功、500 条逐项对账。 |
| AC-2 | NOT RUN | T02 · 三项各自少一、等于、超一字节，计入空终页与换行。 |
| AC-3 | NOT RUN | T02 · 双遍、计数、完整性及漂移。 |
| AC-4 | NOT RUN | T02 · 三状态、分页、4,950 条与非法数据。 |
| AC-5 | NOT RUN | T02 · CLI、双流、读者兼容及损坏拒收。 |
| AC-6 | NOT RUN | T02 · 峰值 RSS、两路隔离、时限、观察线与权限反证。 |
| AC-7 | 部分通过 | T01 的 G2 治理验证及同版实审通过。R 复验与实审、实际交接、T02 完整候选、回归、逆向验证、提交推演及整票复核均待核。 |
| AC-8 | NOT RUN | 合并后另批逐机进行。实际提交端、其他主机及下游采用分别判断。 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|

跨提供方审核为 `NOT RUN`。上表只收真实跨方轮次。同提供方的隔离会话采用下节列示的甲票专项安排。

## 甲票专项复核与负责人裁决

| 环节 | 当前结论 | 取证要求 |
|---|---|---|
| A · 方案第 1 轮 | FAIL | 2026-12-26。出方案方 Codex，独立只读复核方 Codex A（`gpt-6.3-astra` / `max`）。A-R1-01、A-R1-02 阻断确认点 1，A-R1-03～06 为补强建议。详见下节。 |
| A · 方案第 2 轮 | PASS | 2026-12-26。原独立只读 Codex A（`gpt-6.3-astra` / `persistent`）。首轮六项全部解决，原两项阻断解除。两项后续核验见本节末，均不阻断确认点 1。 |
| B · T01 治理候选 | Standards PASS，Spec PASS | G、G2 各按原起点完成一轮同版实审，详见下文。R、T02 和整票未审。 |
| C · T01 治理 S1 安全 | PASS | G、G2 与 B 同版，分别完成一轮独立安全复核。R、T02 和整票未审。 |
| Ben · 确认点 1 | 已批准 | 2026-12-26。批准本版合同和 R3 甲票安排，按 Plan 启动 T01、满足交接条件后接续 T02。详见下方启动记录。 |
| Ben · 确认点 2 | 未批准 | 分列实际复核局限和风险、适用时的历史缺口与竞态、唯一 PR 与限定回填授权。 |

原报告、实际模型与强度、角色回避和覆盖范围依 Plan V5 核实。若仅追加合规记录，原复核者对最终版的核对留在确认材料和本票评论，不在本文件递归追加。专项签发与建票许可不代替上述结论。

### A · 方案第 1 轮核收

- 依据 Summary 所引 R3 甲票专项决定。标识 `SF-P1-496-CODEX-A-R1-261226`。发送与收件均核实原生会话身份、实际模型和推理强度。复核者未参与方案、调度、实施或交付，不兼任 B、C。报告原文由 P1 按标识保管，SHA-256 为 `18256724aa76c076ca8c311e049b644c430e5899d45e2f4184f69777ec9867fe`。
- 送审起点 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。四份合同均为该起点上未提交文件，按文件摘要核实，不将起点当作包含合同的提交。送审清单 SHA-256 为 `acb7af501de24f2c031e5674b2e86505e60989edd9e60d15acf5ab43609a85ac`。送审及收件时四文件均一致。本次核收后只补本节及 A 的结果行，Plan 执行证据区保留送审时点。
- 送审文件摘要（SHA-256）如下。

| 文件 | 送审原版 |
|---|---|
| Summary | `1a72e16a45406076340c345d9cc28ca4564e6eab29c322e24667bb9a023de680` |
| Spec | `887271304e2175fa3a03b1ce0c6ffdea4d45d5010ff7c661e80536ef0d7ca479` |
| Plan | `4ccbe7886193955e75302df5ba1405460565911f7591f36b30c5d7fb3030e896` |
| Verification | `1f1ab05c9f0a6ed86c564f65d0f97ced7dd832bf3a9a609b168b022a6de0153f` |

| 发现 | 首轮意见 | 核收时处置 |
|---|---|---|
| A-R1-01 · 高 | T01 治理提交即停，尚缺原写者重读、核验、落完成回执及更新任务图的明确顺序。含 Plan 的提交不满足纯记录核对条件。 | 阻断，未解决。不得让 T02 接手未完成票。 |
| A-R1-02 · 高 | 创建入口可直接返回已有 PR。原号、分支、H0、正文等相符不足以判明创建归属。 | 阻断，未解决。来源不明应停写对账，不回填、不二推、不补发。 |
| A-R1-03 · 中 | 累计多一字节与最后数据页余额不足须分别构造，区分计划字节和实收字节。 | 非阻断，待合同完善。 |
| A-R1-04 · 中 | 补默认分块传输路径的资源测量，避免替代传输遗漏缓冲和拼接峰值。 | 非阻断，待合同完善。 |
| A-R1-05 · 低 | 区分本票实际取证对象与共享实现的动态项目、仓库、身份绑定。 | 非阻断，待合同完善。 |
| A-R1-06 · 中 | 推演主线前进时的线性历史限制和已完成票祖先关系，保留强制入口停点。 | 非阻断，待合同完善。 |

本轮只判断合同。资源预算、80% 观察线、S1 分工与 AC-8 后置安排获认可，未作实施验证。结论为 **暂不进入确认点 1**。方案复核已用 1 轮，余 1 轮。未启动二轮、B、C 或开发。未执行的跨提供方审核、验收和授权仍按上表分别记录。

### A · 方案第 2 轮核收

**2026-12-26，PASS。** 按 R3 甲票专项决定复核修订后的正式合同。首轮结论保留，以下为本版结论。原 A 已完成两轮，未决的确认点 1 阻断为零。此前因缺本轮冻结清单而暂停的版本核验未形成正式结论，补齐清单后在原会话接续本轮。

- 原生会话和原报告均已核实。原 A 声明未参与编写、调度、实施或交付，不兼任 B、C。送达和核收时均读回模型 `gpt-6.3-astra`、`reasoningEffort=persistent`。按实登记，保留 Summary 原路由和首轮实际配置。
- 标识 `SF-P1-496-CODEX-A-R2-261226`。原文与送审副本由 P1 按标识保管。报告 SHA-256 为 `0fc06b5cc293a7627293ec57388326564ad013f06404d353df0acb68812f8b24`，冻结清单 SHA-256 为 `6cf5063a093d96ec8db78d376008046a7672538709b9ef26722a144db9478dbb`。
- 工作树起点、收件时 HEAD 与主线均为 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。以下四份未提交文件按字节核收，Plan 语义摘要为 `ddb1839ba000f9df1b5d5d3ccadf45b8accbf3ccbef2b107f9a866b15292ec12`。收件后仅在本文件补本轮结果行和本节，Spec、Plan、Summary 保留送审原文。原文中的待复核说明反映送审时点。

| 文件 | 本轮送审 SHA-256 |
|---|---|
| Summary | `1a72e16a45406076340c345d9cc28ca4564e6eab29c322e24667bb9a023de680` |
| Spec | `7ccef63afa9cd7ca8bed2498bcaf46eb24dff2b91323e8486b5874b4c18ecb8c` |
| Plan | `6cc124d3204e34608adf7528ef119e1ef12d70f0c87a4629cdaf34fc0fde2ea3` |
| Verification | `04efda523d9455223a71836fc9c5c5fea852c3351906e93f1bb03928a2caa8fb` |

| 首轮发现 | 本轮认定 | 核验依据 |
|---|---|---|
| A-R1-01 · 高 | 阻断解除 | Plan V0、V5。治理提交 G 后停写，原写者重读并恢复。G 实审通过后形成完成记录 R。R 含 Plan 状态变化，须再次实审，交接另核。 |
| A-R1-02 · 高 | 阻断解除 | Plan V6。调用、实际 POST 和原号归属分别取证。无法排除旧项或其他来源时只读对账，禁止回填、二推或补发。 |
| A-R1-03 · 中 | 已解决 | Plan V2。分开验证第二遍空终页与最后数据页的拒绝位置。 |
| A-R1-04 · 中 | 已解决 | Plan V4。离线驱动实际默认分块读取、缓冲和拼接，计入资源测量。 |
| A-R1-05 · 低 | 已解决 | Plan V3、V4。现场限本票，以第二个合成项目核共享读取的动态授权绑定。 |
| A-R1-06 · 中 | 已解决 | Plan V5。主线前进时同时核祖先关系、线性历史与完整范围，冲突在改写或推送前停。 |

**两项非阻断意见均采纳。** 沿已审合同执行，由 P1 随交接传达，原件和实得结果留待 T02 记录。

| 发现 | 适用环节及处置 | 当前状态 |
|---|---|---|
| A-R2-01 · 中 | V6、AC-7。离线核 H1 后实质 CI 返修。回填将 Summary 置为 `pr-open`，现有候选检查要求 `approved`。需改代码或测试时先查能否合法重新实审，入口不接受即停写，保留原号和真实状态交 Ben。不得倒改状态、删地址、沿用旧结论或跳过复审。正常 H1 限定核对仍按原约定。 | NOT RUN |
| A-R2-02 · 低 | V2、AC-2。第一遍完整输出达到 8,388,609 字节而拒绝时，留两遍计划输入长度、第一遍实收和第二遍未请求事实。另用仅第二遍越界的样本核两遍实收及拒绝位置。 | NOT RUN |

本轮仅为独立方案复核。现有程序、测试文本和历史原件只支持设计判断。八项验收、B 候选复核、C 独立安全复核、跨提供方审核及实际提交均未执行。确认点 1 待 Ben 决定专项适用、合同与启动，确认点 2 及安装另行办理。

## 确认点 1 · 合同与启动

2026-12-26，Ben 在原 P1 会话直接批准本版 Spec、Plan 及 R3 甲票安排，授权按 T01 → T02 交接、独立复核和验收。A-R2-01、A-R2-02 随既定 V6、V2 落实。候选材料 SHA-256 为 `dd21c29821b8eb3f6164b6c4f1fb51f8f8ecf03f3a589c581f27f79e61597a5e`。原件由原 P1 保管。批准前再次核对分支、四文档、Issue、原件和主线，文档预检 OK，判级读回 `projected`。

| 批准前文件 | SHA-256 |
|---|---|
| Summary | `1a72e16a45406076340c345d9cc28ca4564e6eab29c322e24667bb9a023de680` |
| Spec | `7ccef63afa9cd7ca8bed2498bcaf46eb24dff2b91323e8486b5874b4c18ecb8c` |
| Plan | `6cc124d3204e34608adf7528ef119e1ef12d70f0c87a4629cdaf34fc0fde2ea3` |
| Verification | `d0a57582ad7b98fc006a075cb28d891885c56d28370e2e526761904dfe3cbc70` |

本次只登记批准和整票起点。T01、T02 的开始与完成回执分别由实际写者取得。实施、交接与 B、C 复核按批准的 Plan 办理，执行会话仅向原 P1 回报本票获准事项。确认点 2 前不得推送或创建 PR，合并由人操作，安装及现场核验另批。

### T01 开始记录

2026-12-26 22:41（北京时间），T01 由独立的原生 Codex 执行会话接手，实际配置为 `gpt-6.3-astra / max`。原写者已停写，没有在途操作。接手时工作树干净，合同提交 `83d3ae71ddfd78f3b3030cabb9eb57ced6519314` 为本票 `ticket_base`，唯一父提交为整票 `change_base`。主线与整票起点相同，未见同号远端分支。核实 Issue 开放且为 `approved`，正文、评论和批准版本一致，判级读回 `projected`，文档检查无缺口。

- 执行入口取自已核验的 Matt v1.3.1（`24fe0ef7737efae15c87225755e9f6f5965e4888`）的 `implement`。平台、Matt 适配及 `issue-session-flow` 的本机副本与合同提交的对应源文件一致。执行回执列出仓内快照，其中的历史版本未用于执行。
- `bash codex/tools/aisoft claim-worktree --branch change/496-pr-list-capacity --worktree "$PWD" --takeover` 退出 0，返回 `taken-over`，归属读回与下方写者一致。`bash codex/tools/aisoft prepare-ticket 496 T01 --provider codex` 退出 0，返回 `prepared`。原始回执与缓存逐项一致，已核策略、九个范围路径及 Plan 全文和语义摘要。原件见 T01 会话保管目录 `496-T01-G` 中的 `10-takeover.stdout`、`11-owner-readback.json`、`12-prepare.stdout` 和 `13-start.json`，最后一份 SHA-256 为 `00b42573b9bdb47ec66d0b77739c2175a876f55f399b7fff5cc0addf55d6384b`。
- 此次仅登记 T01 `in-progress` 和开始回执。Plan 执行证据段保留送审时点，当前任务状态见任务图。T01 仅承担 AC-7 的治理与交接部分，治理提交后须停写。固定版本验证、B 和 C 的同版复核、完成记录及交接尚待办理。T02 仍为 `pending`。

### T01 治理完成记录

**本次只核 AC-7 的治理部分。** 完成对象为 G2。下方回执保留原始 `start`，五项检查均绑定原 `ticket_base` 和 G2。R 的复验、同版实审和实际交接按 Plan V0 ⑥～⑧另记。T02 仍为 `pending`。

| 版本 | 完整提交号 | 已核事实 |
|---|---|---|
| T01 起点 | `83d3ae71ddfd78f3b3030cabb9eb57ced6519314` | 已批合同，整票起点仍为 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。 |
| 开始记录 | `1f57985814f44849a1e3d645d6e0bb75f1a496fc` | 仅 Plan、Verification 登记状态和原始回执。 |
| G | `30f85d5c66a5762a8bc80bb40f19726c61165bee` | 仅 06 增加 49 行。提交即停，下一回合原身份恢复并完成首轮验证。 |
| G2 | `cebc9420222bf70d10ec8637042b928db81270e5` | 唯一父为 G。仅 06 增加 5 行，补明身份响应与 PR 页超限可能同报错。再次停写，下一回合原身份恢复、重验。 |

#### 写者验证

原写者为原生 Codex，实际 `gpt-6.3-astra / max`。沿用开始记录中已核验的 `implement` 及平台适配。两次 `bash codex/tools/aisoft prepare-ticket 496 T01 --provider codex --resume` 均退出 0，返回 `prepared`。身份、策略、语义、原件、缓存和唯一执行区一致。两轮均核实主线未漂移、提交线性、无范围外改动或遗漏，四份忽略文件仅为执行缓存和派生视图。编辑器未保存内容为 `UNKNOWN`。

原件按写者保管目录相对定位，摘要均为 SHA-256。首版 `496-T01-G-resume/30-index.json` 为 `9198edc0208e675fa1e37374b631ec1aaed006ff1463fbf5af6eb2d37849656a`。修订版 `496-T01-G2-resume/核收/04-证据索引.json` 为 `aaf1a3ec702fe6fd904887433886c359b62d6bf0e0141fdd9d1e5626094fef3d`。以下路径相对修订版目录。

- 停写和恢复见 `private/08-resume-preflight.json`、`private/09-resume.stdout`。G2 于北京时间 2026-12-26 23:23:05 提交，23:23:32 结束该回合。23:23:55 原写者开启新回合，23:26:04 恢复完成。
- 五项依 Plan T01 原序在本机工作树根执行。首版见 `496-T01-G-resume/15-five.json`，均退出 0。G2 于 23:26:23–23:26:25 实跑，见 `review/15-five.json`（`1cb504082b3fca2b9f6cdb360630a40d8517132db2821ed8add3340d64b2a9b4`）。下方 `checks` 逐项列命令、实得和文件前缀，后缀 `.cmd/.started/.finished/.rc/.stdout/.stderr` 分别保留命令、起止时间、退出码和双流。三项格式检查无输出，路径仅 06、Plan、Verification，文档及 PR 地址检查均通过，符合预期。五项 stderr 为空。
- `bash codex/tools/aisoft review-candidate 496 T01 --head "${REVIEW_HEAD:?}"` 以 G2 完整号执行，退出 0。`private/21-review-candidate.stdout` 包标识为 `3a48a3b237109a632edbff58f71ada028d4aba4f42a2d0237fbb1e4fd4a0abe6`，票内差异摘要为 `7cab3cc315ece9db092576ab64ab77d12a1af6f15b40052663c3fa603f7e892d`。机械检查 PASS，独立结论另列。G2 暂存与送审差异的摘要差别仅来自文件头的中文路径转义。
- `review/16-existing-regression.stderr` 两项回归通过。`review/17-handoff.py`、`review/18-handoff-checked.json` 记录十项临时 Git 反例。未完成、缺一项或全部必测、非祖先 HEAD、原 owner 与缓存不符、他人直接恢复、换主后恢复旧票，七例由程序拒绝。记录和缓存共同偏离独立原件、R 未实审、交出后换版三例由交接核查拦停。十例均未产生后票回执。真实接手正例未运行。
- `review/19-diagnostic.py`、`review/20-diagnostic-checked.json` 与逐例双流覆盖旧版受限读取。28 组中 12 组成功，16 组按预期拒绝。身份响应、首个数据页、第二遍空终页超限时，同一传输条件下错误输出相同，已发 PR 页请求各为 0、1、4。声明超限时未读正文。无可靠阶段证据不得据此判为清单容量问题。既有测试文件第 215 行出现转义 `SyntaxWarning`，脚本退出 0。模拟响应未覆盖真实网络解帧。
- `review/29-V1-G2.json` 核对三种状态既有双流、06、样本和独立挑战安排。旧版 `all/closed` 仅证实完整输出越界，`open` 仅证实当时开放项为空。未重取真实清单。扩容、资源与并发实测、整票复核、CI、安装和现场查重均未核收。

#### 同版实审与处置

两轮各以原 T01 起点至表列完整 HEAD 实审。原 P1 核实 B、C 为不同的原生 Codex 只读会话，两轮实际均为 `gpt-6.3-astra / max`。原跨提供方审核仍为 `NOT RUN`，同提供方共同盲区及负责人裁决保留。下表以 P1 本票开发核收目录为根，每行列报告相对路径和 SHA-256。

| 实审对象 | 角色与原件 | 结论及可核位置 |
|---|---|---|
| G · 第 1 轮 | `04-T01-G实审/B/独立复核原文.md` · `ee6919126bebb310c1e6bcfcec148a881da8ff8e3f768684000e6e58c0e7aab2` | Standards PASS，Spec PASS。第五节 B-G-01 低，身份与分页可出现相同诊断。 |
| G · 第 1 轮 | `04-T01-G实审/C/独立复核原文.md` · `067b57107bfceb20354645efd50ea83af444ae253a26403ef9cccf6519304d28` | S1 PASS。第四节 C-G-01 非阻断，身份超限时可能尚无 PR 请求。 |
| G2 · 第 2 轮 | `07-T01-G2实审/B/独立复核原文.md` · `df2b45b8f2ee013325c6b36ebe92fba16fcb6ea30781883051d5ed6356bc84a3` | Standards PASS，Spec PASS。第四、五节独立空集样本 12 组，三个失败位置分别请求 0、1、2 页。B-G-01 已解决，无新增。 |
| G2 · 第 2 轮 | `07-T01-G2实审/C/独立复核原文.md` · `9539e85998e1237c533a644d31e060954be953ed2b478f8a8383801e308e3302` | S1 PASS。第三至六节独立 17 组，4 组成功、13 组按预期拒绝，覆盖身份与分页独立限额、期限和完整性。C-G-01 已解决，无新增。 |

两轮联合核收见对应目录的 `joint-receipt.json`，G 为 `8b10cd89efaa9ce6f62379197ca7da3cbb648144ae0ae392dfa8f94967e8d263`，G2 为 `726f3fef0e7867a7d121bc16431a112683b986c5d9015aaef8ec395babd002af`。两条首轮建议合并为一次受控返修，见 06 第 260–264 行。误指向未形成的 R 时，双方均在对象核对阶段停止，见 `07-T01-G2实审` 下 B、C 各自的 `early-stopped.md`，不计实审轮次。更正后 B 核写者固定范围、正式包和原件，未取得 P1 另制清单。C 另核 P1 冻结清单。P1 对齐两方原文的完整提交对、包标识和差异摘要。

两方均独立重跑前四项。B 在隔离副本重跑本票文档检查，全仓结果核写者原件。C 的第五项及交接套件核写者原件。独立审核仅覆盖相应治理版本。R 含 Plan，仍须从原起点完整复审，另核 G2 到 R 的限定差异。完成回执本身不放行交接。

**预算。** 截至本次登记前四个已结束的主执行回合共 2,448,426 毫秒，本回合另计。首次预警线为累计 4 小时。自主实质返修已用 1/4，余 3 批。审核、调度另计，新增付费 0。Token 按执行回合可观察值在受控记录中分列。两轮实审均无阻断，确认点 2 未批准。

## 执行回执

```aisoft-execution
{
  "change_base": "1430cc42a4d8af1ed89a7513d626afa3511ef633",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 496,
          "branch": "change/496-pr-list-capacity",
          "owner": "01a2b2c8-dbd0-7f70-a694-f6b206a1ff92",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-496-pr-list-capacity",
          "provider": "codex",
          "plan_path": "docs/changes/496-pr-list-capacity/plan-pr-list-capacity-261226.md",
          "semantic_hash": "ddb1839ba000f9df1b5d5d3ccadf45b8accbf3ccbef2b107f9a866b15292ec12"
        },
        "ticket": "T01",
        "ticket_base": "83d3ae71ddfd78f3b3030cabb9eb57ced6519314",
        "raw_plan_sha256": "6cc124d3204e34608adf7528ef119e1ef12d70f0c87a4629cdaf34fc0fde2ea3",
        "scope": [
          "docs/changes/496-pr-list-capacity/summary-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/spec-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/plan-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/verification-pr-list-capacity-261226.md",
          "06-运维手册与踩坑集.md",
          "codex/runtime/aisoft_host_access/broker.py",
          "codex/runtime/tests/test_host_access_complete_reads.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/496/issue-496-11089565b7bb9d16-ddb1839ba000f9df.md",
        "scratch": ".superpowers/sdd/issue-496-11089565b7bb9d16-ddb1839ba000f9df",
        "policy_sha256": "69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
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
      "base": "83d3ae71ddfd78f3b3030cabb9eb57ced6519314",
      "head": "cebc9420222bf70d10ec8637042b928db81270e5",
      "semantic_hash": "ddb1839ba000f9df1b5d5d3ccadf45b8accbf3ccbef2b107f9a866b15292ec12",
      "validation_sha256": "f5042af4f537c715cfd5c5ff1eeaaf7b6e34005ef19e6f30809588fb85d29702",
      "ac": {
        "AC-7": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "496-T01-G2-resume/review/11-worktree（退出 0，无输出）"
        },
        {
          "command": "git diff --cached --check",
          "result": "PASS",
          "evidence": "496-T01-G2-resume/review/12-staged（退出 0，无输出）"
        },
        {
          "command": "git diff --check \"${TICKET_BASE:?}\" \"${REVIEW_HEAD:?}\"",
          "result": "PASS",
          "evidence": "496-T01-G2-resume/review/13-ticket-check（退出 0，无输出）"
        },
        {
          "command": "git diff --name-status \"${TICKET_BASE:?}\" \"${REVIEW_HEAD:?}\"",
          "result": "PASS",
          "evidence": "496-T01-G2-resume/review/14-ticket-names（退出 0，仅 06、Plan、Verification 三项 M）"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "496-T01-G2-resume/review/15-documents（退出 0，changes=227 pass=2 gap=0）"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 496,
          "branch": "change/496-pr-list-capacity",
          "owner": "01a2b327-47ad-7952-a76c-8ba30c886a87",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-496-pr-list-capacity",
          "provider": "codex",
          "plan_path": "docs/changes/496-pr-list-capacity/plan-pr-list-capacity-261226.md",
          "semantic_hash": "ddb1839ba000f9df1b5d5d3ccadf45b8accbf3ccbef2b107f9a866b15292ec12"
        },
        "ticket": "T02",
        "ticket_base": "48f321266b3472a0145155f00b2409d12b09fdfc",
        "raw_plan_sha256": "3536a7e3145009de78b3b9b8d3e03790506f51fce3f6d7aa7f2a454f9f40e8e7",
        "scope": [
          "docs/changes/496-pr-list-capacity/summary-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/spec-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/plan-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/verification-pr-list-capacity-261226.md",
          "06-运维手册与踩坑集.md",
          "codex/runtime/aisoft_host_access/broker.py",
          "codex/runtime/tests/test_host_access_complete_reads.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/496/issue-496-7ef5bb6e66752c7d-ddb1839ba000f9df.md",
        "scratch": ".superpowers/sdd/issue-496-7ef5bb6e66752c7d-ddb1839ba000f9df",
        "policy_sha256": "69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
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
      }
    }
  }
}
```

## T01 完成记录 R 的复验与第 3 轮专项复核

2026-12-27，原 P1 核收本轮结论。前文的待审、未执行和预算读数保留各自登记时点。以下只记录 [Plan V0 ⑥](./plan-pr-list-capacity-261226.md#t01-停写恢复和交接顺序) 的结果。**AC-7 整项仍为部分通过。**

- 原始 `ticket_base` 为 `83d3ae71ddfd78f3b3030cabb9eb57ced6519314`，实审 HEAD 为 R `cee43461fe3901c217db1af66946edf4d64e803e`。四笔线性提交依次为开始记录、G、G2、R，净变更仅 06、Plan、Verification。完整票内差异 SHA-256 为 `91236c5cce5591ede06de34e6c0ddaef30420ae0174a5f6fd677fd93f233fdec`。
- R 的唯一父及 T01 完成对象均为 G2 `cebc9420222bf70d10ec8637042b928db81270e5`。另核 G2 至 R 仅有 Plan 的 T01 状态推进及本票 Verification，差异 SHA-256 为 `8a492b3a048ef0d0ea9f7a72bccecdd1557ec13133e4a8f10f8dfa5d6ab83e75`。两段差异依次见写者保管目录 `496-T01-R/` 下的 `private/30-ticket-diff.stdout` 和 `private/29-record-diff.stdout`。

### 原写者复验

原生 Codex 写者实际为 `gpt-6.3-astra / max`，沿用开始记录所列执行入口与版本。以下时间为北京时间 2026-12-26，路径相对写者的 `496-T01-R/`。命令、时间、退出码及双流按同名前缀保存，见 `核收/03-R证据索引.json`，SHA-256 为 `f00edf2ce400cf07de4e6496519894932145eecfb027c93ff8d54d0c78091cdf`。

| 实核项 | 预期与实际 | 原件及 SHA-256 |
|---|---|---|
| 23:49:31–32 原身份恢复 | `bash codex/tools/aisoft prepare-ticket 496 T01 --provider codex --resume` 退出 0，如期返回 `done-evidence-verified`。已逐项核清原始 `start`、归属及四份缓存和派生文件，任务语义未变。 | `private/20-resume.stdout` · `9a995f6d943ccc00eb34142d76823106625e71e6654d9be418488b80143671b1` |
| 23:49:50–54 五项必测 | 在本票工作树根取上述原起点和 R，依 Plan 第 57 行原序实跑。五项均退出 0，stderr 为空。三项格式检查无输出，范围仅上述三项 M，文档检查为 `changes=227 pass=2 gap=0`，均符合预期。 | `review/21-worktree` 至 `review/25-documents`，汇总 `review/27-five-R.json` · `94af4789558077978c479bf4cfc6ffdec65ccf36bdbac892608fd4e9038d3913` |
| 23:50:22–24 固定候选 | `bash codex/tools/aisoft review-candidate 496 T01 --head "${REVIEW_HEAD:?}"` 绑定 R，退出 0，机械检查 PASS。包标识为 `a4b12b5b206ea0b07a139b0e5fc8f0e9ce1bfd901ff5b3fadc9f665e5685b0b6`。 | `private/28-review-candidate.stdout` · `c6fabfc91b1ca6ea96898fdc88d47bb14228f0600a45d8a9dd9d3294442206b5` |

### 版本提示与独立核查

`bash codex/tools/aisoft check-change-documents --issue 496 --evidence` 退出 0，快照 `551b812d`，提示 `REVIEW V207版本`。写者 `496-T01-R/` 下 `private/26-evidence.stdout` 的 SHA-256 为 `1596a295de16afc0c8ac0d78a73e39b8e9b397cec560e160075861ee2c16bb18`。V207 指 R 当时 Verification 第 207 行 `"T01": {`，即执行回执的任务起始行。按 [版本诊断逻辑](../../../codex/runtime/aisoft_loop/acceptance_evidence.py#L1143) 需人工核实版本。已核第 208–268 行原始 `start`、第 269–275 行起点、完成对象、两项摘要及 AC、第 276–302 行五项命令和结果。与 G2 的核收版本和 `496-T01-G2-resume/review/` 下 11 至 15 各项原件一一对应，未以 R 重跑替换。未发现版本、语义或证据错配。

**C-R-01 非阻断，保留交接复核。** B、C 分别在隔离副本挑战 9 项、6 项变体。两方均观察到把完成对象换为旧 G 或 R 自身、把证据换成其他版本的非空说明时，[完成校验](../../../codex/runtime/aisoft_loop/ticket_execution.py#L531) 仍可返回真。祖先关系及非空描述不足以确认指定的 G2 和证据位置。两方均另核实际提交、身份与原件后接受本次记录。交接仍须独立比对这些事实。

### 同版结论与限制

原 P1 确认原 B、C 为不同的独立只读原生 Codex 会话，实际配置均为 `gpt-6.3-astra / max`。两方均覆盖上述完整票内范围及 G2 至 R 的限定差异。以下路径相对 P1 本票开发核收目录 `09-T01-R实审/`。联合核收 `joint-receipt.json` 的 SHA-256 为 `b7af606d08606dc2e41dcab6e10f2abc8cbb39986e603ec4c34164ae80c48139`。

| 角色 | 本轮结论与实核边界 | 原文、行号与 SHA-256 |
|---|---|---|
| B 技术 | Standards PASS，Spec PASS。核完整差异、范围、状态、完成依据及反例，重跑前四项和隔离副本本票文档检查，全仓结果核原件。无新增整改项。 | `B/独立复核原文.md` 第 57–95、125–228、245–281 行 · `548d9c0c1353eb8dfb0081ad55801e17804a9e319424879dbc8b49aee3847e87` |
| C 安全 | S1 PASS。核资源、权限、完整性、恢复和证据，重跑前四项，第五项及 G2 交接和诊断样本核原件。C-R-01 处置见上。 | `C/独立复核原文.md` 第 38–50、52–117、119–129 行 · `dafd0ecf67a5715d04af9785c385d383f2bbfa8b4d03d345961e189a19fcf87c` |

A 首轮 FAIL、二轮 PASS 及 G、G2 两轮结论保留。此前 R 尚未形成时的对象核对不计实审。B 双轴和 C S1 本次各为 T01 第 3 轮，阻断均为零。跨提供方审核 `NOT RUN`，同提供方共同盲区及实际风险待负责人在确认点 2 裁决。前五个已结束的主执行回合累计 3,245,062 毫秒，本回合另计，未达 4 小时首次预警。自主实质返修 1/4，余 3 批。调度、审核另计，Token 按可得原件分列，新增付费 0。

本轮未覆盖真实交接、T02、整票实审、正式提交与 CI、安装或现场 AC-8。旧版与模拟限制保留，编辑器未保存内容为 `UNKNOWN`。完成回执只覆盖 G2 的 AC-7 治理份额。按 V0、V5，原 B、C 仍须核对追加记录和最终版本，P1 核实交接条件后方可接手。
