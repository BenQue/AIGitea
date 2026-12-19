---
issue: 474
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/474
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
  - shared-core
confidence: high
depends_on: []
git_scope:
  - skills/aisoft-matt-workflow/SKILL.md
  - skills/aisoft-platform/references/execution-adapter.md
  - codex/runtime/aisoft_loop/change_audit.py
  - codex/runtime/aisoft_loop/cli.py
  - codex/tools/aisoft
  - codex/runtime/tests/test_change_audit.py
  - codex/runtime/tests/test_session_contract.py
  - usage/bundle.json
  - codex/runtime/aisoft_loop/contract.py
  - codex/runtime/aisoft_loop/ticket_execution.py
  - codex/runtime/aisoft_loop/acceptance_evidence.py
  - codex/runtime/tests/test_acceptance_evidence.py
  - docs/governance/review-evidence-index.md
  - docs/changes/474-acceptance-evidence-check/summary-acceptance-evidence-check-261219.md
  - docs/changes/474-acceptance-evidence-check/spec-acceptance-evidence-check-261219.md
  - docs/changes/474-acceptance-evidence-check/plan-acceptance-evidence-check-261219.md
  - docs/changes/474-acceptance-evidence-check/verification-acceptance-evidence-check-261219.md
branch: change/474-acceptance-evidence-check
created: 2026-12-19
updated: 2026-12-19
---

# #474 · P0-3 单票验收证据检查与按需读取

## 目标与原因

[负责人需求](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/474) · 一张主要 Issue、一个分支和唯一最终 PR。#470 的 T06 曾将未完成的 AC-17 登记为 PASS，#472 首次审核时只有场景和历史材料，缺本票逐项结论。期望执行者审核前发现这些问题，接手者能以一次查询定位当前证据，审核者仍可回到原文，无新增人工审批。

## 方案与决策

沿用已讨论的方案 B，在既有入口增加显式诊断。独立工具会复制合同解析，默认强制接入会改变旧调用及历史票行为，均不采用。

## 范围与非范围

| 文件或范围 | 原状 → 本票变化 |
|---|---|
| 两份技能（git_scope 前两项） | Matt 的 Per-Issue flow 明确必测命令标识与观察型验证，引用执行适配。执行适配补查询时机、已有结果复用、冲突和旧工具处理。只写通用入口，保持 Codex 与 Claude 等价 |
| change_audit.py、cli.py、codex/tools/aisoft | 现有全仓文档审计之外增加显式单票只读路径、错误定位与单 AC 筛选。shell 限用法及既有转发，旧行为不变 |
| test_change_audit.py、test_session_contract.py | 前者覆盖结构、接口、隔离、兼容和反例，后者按需检查技能入口结构。不要逐字钉句子和项目名 |
| contract.py、ticket_execution.py | 优先直接复用。只有内部接口不足时抽取无副作用读取函数，保留原调用、格式、摘要与完成判断。不得更改原批准、身份、恢复或完成守卫 |
| acceptance_evidence.py 与 test_acceptance_evidence.py | 只有诊断解析不能简洁地留在原模块时配对新增，记录理由，新增运行时成员随包分发 |
| usage/bundle.json | 使用发布工具追加完整成员版本，保持主线历史前缀和既有项目 pin |
| 本票四份文档和 review-evidence-index 本票行 | 复用既有记录及审查索引。基线未发现对应路线图或 E2E 行，交付前按 03 §7 复查，出现范围外必改项先停下裁决 |

不改 AGENTS.md、模板、历史票、生产 small 规则、上游 vendor、项目仓、broker、鉴权、CI、部署或全局通信规则。不建独立验收系统、持久清单、缓存、MCP、自动服务。不加入自动批准、执行、复测、联网查询、模型调用或收集个人会话的能力。不得在运行时硬编码历史样本或项目专属值。

## 接口、数据与兼容性影响

1. 在保留 --repo 的 aisoft check-change-documents 上新增组合 `--issue N --evidence`，可再带 `--ac AC-n`。N 和 n 为正整数的规范十进制表示。新增选项拒绝重复、缺配、未知编号、非法值及与 --porcelain 混用。不得静默回落全仓。旧命令含 --porcelain 的输出、退出码和现有调用链不变。
2. 只读指定检出的本票，按现有 Summary front matter 和 documents、required_docs、合法历史映射取材。不以正文或模型输出改写义务。允许列目录定位及读取必要仓库规则和本地 Git 身份，不读其他票正文、不递归历史或执行文档内容。拒绝跨目录、越界、链接逃逸、歧义身份及不安全读取。标明输入版本与工作区差异，不把脏树等同 HEAD。无现场证据只报告快照；例如 pr-open 和 in-progress 不推断远端未完成。
3. 输出按编号稳定排序。默认计数、异常、待核范围和相对路径行号，长表限制展示并显式报剩余数和查询入口。单项只展开该 AC 的要求、任务、验证方法、结果与证据位置，保留影响该项的全局歧义。不输出整个回执、owner、个人地址、完整档案、私有日志或凭据。只展示允许的短字段，可给出带来源行号的逐字短引，如正式结论和限制，区分于工具推断。可能敏感或无法可靠截取时只给位置。
4. 退出 0 表示诊断完成且本次范围无 BLOCK，1 表示有 BLOCK，2 表示参数、对象、必需输入缺失或不安全等使诊断不能成立。单项退出码只覆盖所选项和适用全局错误。存在 REVIEW、PENDING 时不得宣称全部完成。只供 AI 在现有检查节点处置，严禁接成旧 CLI、CI、开 PR 或任务完成的新闸门。

### 判定规则

- 固定 Spec 正式验收章节中的显式编号为全集。按 parse_plan 的任务 AC 并集和「测试与验收映射」首列分别比对，复用合法分隔和范围约定。允许跨任务、跨行和分组引用。只在当前适用结构可可靠解析时，重复正式定义、未知编号、明确缺项或空映射报 BLOCK。仅检查有无方法，不判断其充分性。
- 结果仅认本票正式结果区的「AC / 结论 / 证据」和任务分阶段验收区含「验收 / 当前结论」及分层证据列的表。以章节、表头及列名识别，不按票号、固定行号或全文检索。忽略历史映射、引文、注释、示例、围栏、反例及审核原文，重复或无法区分的结果区给 REVIEW，不拼接猜测。合法免 Plan 或无需 Verification 不强求补造，按路由及声明执行，旧合同、无编号或未知格式明确未覆盖。
- 不新增阶段字段。任务有完成声明才检查对应完成义务。正式结果缺失在普通查询报 REVIEW，未发生的义务报 PENDING。调用者在准备交确认点 2 时，若合同明确要求逐项结论且未备齐，必须先补证，工具不凭状态字符串猜测候选阶段。整票完成只指可解析的非空任务图中全部任务 done。此时缺必需结论才报 BLOCK，只有部分任务 done 仍按普通查询处理。没有可识别命令时提示观察型或格式待核，不从自然语言猜测漏跑。
- 复用 records 和已有完成规则的可离线核对部分。明确同一范围的必测缺失、失败、NOT RUN 或回执身份矛盾且已声称完成，报 BLOCK。正式结论为「部分」且该 AC 只有一个承担任务、已 done 且其完成回执中该 AC 为 PASS 时，必报 BLOCK，正文分段说明不能抵消。仅有 start 且进行中或另有未 done 的承担任务时，该部分义务报 PENDING。多个承担任务均 done 但责任不明、条件通过或其他歧义报 REVIEW。不得用跨版本、异职责、仅演练的结果抵消缺口。原有合法开始回执不等于完成声明。
- 离线比对原始任务号、承担关系、状态、回执对应编号与明确的结果、同范围必测记录。不可把当前临时目录与历史 worktree 的不同当作矛盾，不直接调用依赖现场的 completed 校验。缺少 Git 祖先、当时 policy、身份现场等仅将该项列 REVIEW，不掩盖本地可证的冲突，也不改变真实恢复与完成守卫。
- 只比较已有明确标识的版本或范围，版本变化或无可靠执行版本提示复核。回执 head 不证明每条测试的实际版本。纯记录、PR 地址回填、集成主线仍按原合同重核。工具不能证明测试真实执行、审核原文保真或业务正确，保留独立审核、人工合并和部署权限。不得用本票工具单独证明本票通过。

## Acceptance criteria

- [ ] AC-1：两份技能明确可执行必测命令、观察型验收和分组映射的编写规则，正式命令与举例分开。
- [ ] AC-2：技能明确任务定位、原文回查、有效证据复用、后置边界与无新能力时的原流程，不依赖运行时已实现。
- [ ] AC-3：指定单票只读且输入可追溯，其他票正文、环境凭据与网络不参与诊断，无持久写入或命令执行。
- [ ] AC-4：Spec、任务并集和验证映射核对准确，支持共享任务、分组及合法范围。
- [ ] AC-5：两种正式结果表准确识别，历史和反例不污染覆盖率。缺失、歧义分别说明。
- [ ] AC-6：明确的完成冲突能定位，合法进行中、条件限制和后置义务不误报。
- [ ] AC-7：复用既有命令及回执规则，区分缺必测与无命令，不削弱原守卫。
- [ ] AC-8：单项查询可回到要求、任务、方法、结论和真实来源行。摘要、错误和退出码符合接口。
- [ ] AC-9：Plan 的 H01 至 H04 与 N01 至 N16 逐项符合预期，明确错误无漏检，合法样本无误阻断。
- [ ] AC-10：历史合同、免 Plan 和无 Verification 合法路径兼容，未覆盖项不冒充通过。
- [ ] AC-11：原命令、输出、退出码、CI、写者、审核、确认和部署授权不变。无新增人工维护材料。
- [ ] AC-12：按 Plan 冻结的五题完成同条件比较，逐题关键判断全对，报告阅读、重复量、调用、目标差异和实测边界。五题合计阅读、重复量各下降至少 50%（A 为零时只要求 B 为零），查询总数不增加。任一项未达或不可比则 AC-12 不通过，按 Plan 处置，报告本身不能替代达标。
- [ ] AC-13：发布包经过基线、分发和隔离运行核实，旧发布和项目 pin 不变，两入口同输入诊断等价。
- [ ] AC-14：本地与反证、独立审查、唯一 PR 最终检查、合并终态、安装读回和正式送达按时点分别有据，未发生的保留待核。

## 风险与回滚约束

风险是范围误识别、候选与现场混用、工具反过来给自己放行以及新旧发布不匹配。按固定版本和独立判据验证。误报或漏报先修复，无法可靠判定则显式待核，不得为满足指标降低既定判据。合并前线性修正，合并后暂停使用新选项，沿用原流程，必要时另走受控修复及新版本。无数据迁移，不回写已发布历史或自动安装。

## 未决问题

无。确认点 1 决定是否按此合同启动，不提前授权。
