---
issue: 482
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/482
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - functional-change
  - platform-governance
  - agent-governance
depends_on: []
git_scope:
  - docs/changes/482-model-selection-governance/summary-model-selection-governance-261224.md
  - docs/changes/482-model-selection-governance/spec-model-selection-governance-261224.md
  - docs/changes/482-model-selection-governance/plan-model-selection-governance-261224.md
  - docs/changes/482-model-selection-governance/verification-model-selection-governance-261224.md
  - docs/changes/482-model-selection-governance/evidence/implementation-design-r4.md
  - codex/policy-history/manifest.json
  - codex/policy-history/e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae/route-policy.md
  - codex/policy-history/e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae/tier-mapping.md
  - codex/runtime/tests/fixtures/route-cards-baseline.json
  - codex/runtime/tests/test_policy_history.py
  - docs/adr/0004-model-selection-separation.md
  - docs/adr/0002-deterministic-development-flow.md
  - README.md
  - docs/governance/review-evidence-index.md
branch: change/482-model-selection-governance
created: 2026-12-24
updated: 2026-12-24
---

# #482 Spec：冻结八键基线并确立选型分离 ADR

## 目标与原因

负责人已确认把“用什么型号和推理强度”从八键路由卡中分出来，单独成表维护。实施设计修订 4 见[本票证据](evidence/implementation-design-r4.md)，以下简称设计。它已经 Codex 两轮只读审核，第 2 轮为 PASS WITH CONDITIONS，三项条件已写入修订 4，写入后未再送审。

本票是设计 §8.1 的批次一。它先留住现行规则的原件和历史卡的原值，再把已确认的决定写成 ADR。没有这两样，后续改解析工具时无法证明旧合同的含义没有变。

本票合并后，日常开合同的方式不变，仍写八键卡。

## 范围与非范围

**范围**

1. 现行路由表与旧档位映射的逐字节快照、来源登记和核对测试。
2. 主干 `2bd448c7` 上全部 35 张历史路由卡的原值登记和核对测试。
3. 新 ADR 0004，以及 ADR 0002 和 README 中的一处指引。
4. 设计修订 4 归档，在途合同、回执摘要和项目版本的盘点记录。

**非范围**

- 不实现六键解析、批准比对、主线整合后的候选、选型表发布、写入格式声明，也不启用任何项目。
- 不改路由表、技能、模板、运行时代码、`usage/` 和 broker。因此不发布使用包，不需要重装。
- 不定义授权记录格式。#478 正在定义同类记录，后续批次须与它共用一套。
- 不修改历史合同、回执和在途分支。

## 方案与决策

1. **快照位置**　放在 `codex/policy-history/<路由表摘要>/`，含 `route-policy.md` 与 `tier-mapping.md`。后者是 `08` §7.3 整节原文。本票不把它们加入使用包，等批次二有工具读取时再随包分发。
2. **登记清单**　`manifest.json` 记录每份快照的格式、路径、摘要、来源提交、映射编号，以及当时解释它的 `contract.py`、`route_policy.py` 摘要。只登记无法从快照本身推出的内容。
3. **先归档再修改**　测试要求当前路由表和 `08` §7.3 的内容都已在清单登记。以后修改这两处而没有同时归档，测试会失败并给出处理办法。这是本票新增的约束，对应设计 §6.1“归档是每次更新的步骤”。
4. **历史卡登记**　登记 Issue、文件、provider、八个键的原值和 `override_reason` 的摘要。测试逐张比对。`override_reason` 只存摘要，避免重复保存负责人原话。新合同不需要登记。
5. **旧摘要不补快照**　历史回执另有三个更早的路由表摘要，相关合同都已合并。原文可从 git 提交取回，本票只记录对应关系，不补存。在途合同 #468、#480 使用的都是现行摘要。
6. **ADR 而不是改路由表**　方向写进新 ADR，ADR 0002 D1 只加一句指引。路由表一个字都不改，在途合同的回执不受影响。

### ADR 0004 必须写明的决定

| 编号 | 决定 |
|---|---|
| E1 | 开发路由管流程、技能、方法、验证、审查和确认。选型表管角色起点、型号、强度和升级范围。两者独立发版 |
| E2 | 普通开发在验收证据充分时，实际配置未核实也可完成并披露。独立审核、人工特别指定和合同明确要求的配置必须核实 |
| E3 | 项目具备兼容能力并自行声明启用后，Codex 与 Claude 用六键合同，Cursor 参与的合同暂留八键 |
| E4 | 批准时绑定版本，长期保留快照和兼容读取。缺可靠快照的在途合同优先在原环境完成 |
| E5 | 首张回执后整合主线，由候选工具识别合规整合。先单独交付主线 SHA，再启用该检查 |
| E6 | 会话切不到计划的较低配置时，可在确认点 1 逐票预授权常规升级范围内的更高配置，必核项除外 |
| E7 | 工具只能证明记录结构，不能证明负责人授权。授权记录与 #478 共用一套格式 |
| E8 | 选型表版本由负责人确认。已批准合同不随新默认变化，不静默换型或降档 |

ADR 还须写明：各决定的出处和日期；**生效条件**，即 ADR 0002 D1 与八键规则在活动路由表切换前完全有效；后续批次表，每批各自立票并确认；暂停和回退原则。首版选型表 V1.0 的正文由后续批次发布，ADR 不复制表格。

## Acceptance criteria

- [ ] AC-1 快照中的 `route-policy.md` 与 `tier-mapping.md` 和来源提交的对应内容逐字节一致。目录名等于路由表摘要。改动任一快照的一个字节，测试失败并指出文件。
- [ ] AC-2 清单登记了格式、路径、摘要、来源提交、映射编号和解释代码摘要。当前路由表或 `08` §7.3 的内容未登记时，测试失败，并提示先归档。
- [ ] AC-3 基线含主干 `2bd448c7` 的全部 35 张路由卡，其中 22 张带 provider。改动任一登记卡的任一路由键、provider 或 `override_reason`，或删除该卡，测试失败并指出 Issue。新增一张未登记的卡不影响结果。
- [ ] AC-4 ADR 0004 写明 E1 至 E8、出处、生效条件、后续批次和回退原则，并明确切换前八键规则照旧有效。ADR 0002 与 README 有指向它的入口。
- [ ] AC-5 设计修订 4 已归档并记录原件与归档件摘要。验证记录列出在途合同、历史回执摘要和各项目主线所用版本，每项标明已核实、未核实或不适用。
- [ ] AC-6 路由表、技能、模板、`usage/`、运行时代码和 broker 相对 change_base 没有改动。使用包核对、全量单测和 smoke 通过。

## 风险与回滚约束

| 风险 | 处理 |
|---|---|
| 新的归档约束让其他在途票意外变红 | 只有修改路由表或 `08` §7.3 才会触发。已核对 #468、#480 没有修改这两处，#478 的 Issue 正文写明不改路由表。其他票在本票之后修改时，按失败提示归档 |
| 历史合同按正常流程补记时改到登记字段 | 登记的只有路由键、provider 和覆盖理由。这些内容合并后不应改动。确需更正时，在同一变更更新基线并说明 |
| ADR 编号被别的票先用 | 编号冲突时停下，改用下一个编号须先更新本 spec 的 `git_scope`，并在候选中说明 |
| 首张回执后主线前进 | 实现期间不整合主线。准备提交时如需整合，用 merge commit，并对新 HEAD 复审。现行候选工具不支持整合后生成候选，这正是 E5 要解决的问题 |
| 设计归档件含本机路径 | 归档件已去掉本机绝对路径，正文文字不变，两份摘要都有记录 |

**回滚**　整个 PR 可直接 revert。没有数据、安装或部署影响。

## 接口、数据与兼容性影响

- 不改变任何命令、参数、合同字段或解析结果。
- 新增两类只由测试读取的数据文件。批次二会读取 `codex/policy-history/`，届时可以扩展清单字段，已登记的快照不改。
- 对维护者新增一条要求：修改路由表或 `08` §7.3 时，同一变更要归档新内容。
- 对项目没有影响，不需要升级使用包。

## 未决问题

无。
