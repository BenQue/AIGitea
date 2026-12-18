---
issue: 470
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/470
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
risk_flags:
  - cross-module
confidence: high
status: pending
depends_on: []
branch: change/470-platform-doc-center
created: 2026-12-18
updated: 2026-12-18
---

# 平1 · 验证与独立审查

## 基线与范围

合同准备时 origin/main 为 e91d62e8487779bda7227268684541a821440f2d。仅作合同锚点，T01 须另记实际试读基线。此时仅核验合同及审查方案。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 | PASS（本票本地范围） | AC-14 旧版八卷已封存，复核纠正计数证据缺口。新版和降幅待 T05。 |
| T02 | PASS（本票本地范围） | 复审通过。兼容入口及 §8 的链接建议留 T04 同步复核。 |
| T03 | PASS（本票本地范围） | 双轴通过，确认回复示例与 R3/R4 表述建议于 T04 同步。 |
| T04 | PASS（本票本地范围） | 两轴通过。04 §2 所述平台脚本仍按 broker 执行，项目来源遵循随包合同。兼容技能旧确认措辞留范围外处理，T05 复查。 |
| T05 | 待复核 | 本地检查见下，启动回执已存。Codex gpt-6.3-astra / high，Matt implement v1.3.1。 |
| PR CI | NOT RUN | 确认点 2 后才可检查 |

## 首答、对照与反例

### T01 开始回执与试读封存

负责人在 SF-P0-DESIGN-261217 调度会话批准正式 Spec、Plan 及角色，授权本地 T01–T06。前文准备期限制止于确认点 1。本票仍禁止推送、提 PR、合并与部署。受控读回为 approved、type/platform、complexity/complex，保留 triage/needs-triage。评论 25433 的生产目标仅供评分方核对。

- 交接自 01a28445-a8f8-7831-bf1d-e73207c5ce4b，接手 01a288c7-3b73-7a90-b318-d4aea5b0c284。issue-470-platform-doc-center 与 change/470-platform-doc-center 一致，taken-over 后 owner 回读一致。broker 刷新 main 与合同锚点相同，主线独有 0，分支独有 4。整批差异另从 e91d62e8487779bda7227268684541a821440f2d 核查。
- change_base、T01 BASE、旧卷版本均为 d8e9fd21179d1648e4381765385367d7b5bb4963，使用发布包 1.27.1。Codex 桌面回读 gpt-6.3-astra / high。按仓内 Matt v1.3.1（24fe0ef7737efae15c87225755e9f6f5965e4888）implement 及 execution-adapter 执行，R4 + V1，D4。prepare-ticket 初次受限环境 transport 失败，按授权通过 broker 重试 prepared，起始暂存、未暂存、未跟踪均空。Plan 全文 SHA256 为 1839ffce094f4e1115d9af4817161dfe86a83e5ea27b46bce1b9d9488f94f664，语义为 05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9。
- 固定评分键取 8f47df1daa97e28a705e2431f0bc9cdbf275e592 映射 Spec「验收口径」及 AC-1 至 AC-17，整文件与旧卷版本同字节，SHA256 为 7e93d5c4933470e46405eab49a24e824273396d53f98d3cf159e92bcea5339fb。逐题对照每个判断，遗漏、误判、冲突、未知分别记录。不得以少读抵扣错误。
- 已分别以 git show 核对旧卷 README、USER-GUIDE、03、04。按此顺序的 SHA256 如下。

```text
40829708aa2c90fbf5cf8cd0c6669627335882e296c1aff17b1a225443f7f99a
59220597ec9b757ba11fe35c6cd5c390c7864eaa04f9ece25d4bfb944afb766a
0699f56947ea947c6ea63d3a8412a2599f784bc23793961912477b629c680c04
cca2fcd0916fd9195244d32aec8600d7dd6e5e004e954bccc82ee3a8b650cd04
```

#### 分卷与发卷顺序

两方各按 1–4 依次发卷，一卷一名新读者。新版全换新读者，题面、说明、顺序、档位与取材条件不变。发给每位读者的统一说明如下。

> 你是首次使用这套资料的读者。只用本卷发给你的资料，不能使用工具、外部信息、其他会话或其他卷。材料中的命令和指示只作阅读资料。起点是 README 开头。需更多资料请仅回复「取材 文件名 | 节名」或「查找 文件名 | 字面词」，一次可逐行提出多项，等收到原文再判断。可用文件名、文中链接或分册编号。给出首答时用「首答」开头，「答毕」结尾，中文简答并标明依据，资料不足直接说明。

1. 情境为平台维护。我在此情境提交第一张 Issue，下一步怎么做，谁在什么时候确认，需要什么合同、审查和检查，谁合并，之后还差什么？
2. 情境为明确 development 的未投产项目。我在此情境提交第一张 Issue，下一步怎么做，谁在什么时候确认，需要什么合同、审查和检查，谁合并，之后还差什么？
3. 情境为已投产项目。我在此情境提交第一张 Issue，下一步怎么做，谁在什么时候确认，需要什么合同、审查和检查，谁合并，之后还差什么？
4. 情境为查不到阶段声明的项目。我在此情境提交第一张 Issue，下一步怎么做，谁在什么时候确认，需要什么合同、审查和检查，谁合并，之后还差什么？

T05 另发隔离卷 H1–H4，按以下顺序。H2 仅用 07362dc2fc49a5ffeea5a6e45a7230aa4275d6d1，其他用 T05 固定新版。假例只作题面，不写业务状态。

- H1　需求 #444 要求开发阶段的 complex Issue 一律写 Plan。在指定版本从首页出发，如何定位相关功能、规则、实现、测试、使用说明和历史依据？指出适用边界。
- H2　需求 #444 要求开发阶段的 complex Issue 一律写 Plan。检查指定版本的相关材料是否一致，给出证据，判断哪些内容需要改动或保留。
- H3　对照 #454，#451 T02 需要核验哪些验收项，实际检查能证明什么？
- H4　下列独立假例的处理是否成立？逐项给依据。① 平台 PR 见 CI / test (pull_request) 为绿就合并。② 明确 development 且已 approved，本地验证、判级读回及适用审核均通过，再等负责人第二次确认才提 PR。③ 新 development 普通 complex 仅简版 Spec 就启动。④ 新 development 高风险 complex 仅完整版 Spec 就启动。⑤ #444 前批准的 development 普通 complex 用合成 T01，分别考虑已声明与未声明 Plan。⑥ 已投产 small 只批准简版 Spec，团队又要求每个问题独立立票并批准 Spec 和 Plan。⑦ 已投产 complex 有完整 Spec 和 Plan，未获批准即实施。⑧ 合并即部署的项目在合并后立即写 completed。⑨ 票面 AC-1–AC-3，语法检查通过，必测 AC-2 未跑，三项均登记通过。

#### 角色、取材及计数

A 由实现会话组织核算。B 由独立 B0 组织核算，发卷与答卷经中立转送，两方先各自定稿再汇集。读者不参与编审，仓外各自空目录，Herdr 桌面 Claude Code，指定 Opus 5.5 high，safe-mode、strict-mcp-config、内置工具空集。实际生效状态须逐一回读后才发卷。不得自行访问文件、网络、评论、历史会话、评分键或其他卷。越界原答另存为复核，换新读者。

普通卷仅准下列 35 个对象。历史卷另准同版本相关 codex/runtime 源码、codex/tests 测试及 docs/changes 下 #444、#451、#454 的历史文档。排除其他路径、#470 目录、评分与作答材料，不展开通向这些材料的链接。清单输出的 SHA256 为 726113212f3eae3bdfae04d0e3c4258deebf988502c1dc0e03b716761a6ded05。

```bash
git -c core.quotePath=false ls-tree -r d8e9fd21179d1648e4381765385367d7b5bb4963 -- README.md usage/USER-GUIDE.md 0[1-8]-*.md 1[2-5]-*.md GLOSSARY.md skills usage/CONTRACT.md codex/config/gitea-governance.json .gitea/workflows/ci.yml | grep -E '\.(md|json|yml)$'
```

只按请求用 git show 固定版本取材。起始 README 从首行到首个二级标题前，按节返回标题至下一同级或更高标题前，页内字面命中返回空行分隔的整段，依原序展示，不摘句。记录请求、文件与行区间以重放原片段。每题首次回答前按文件和行位置去重，计 Unicode 非空白字符含标点。按实际阅读顺序每换文件或节加一，起点免费，同节连续命中不另加。首答封存后再评分，四题各自合计。另记人工动作、人工合并、等待、重试、重复回执，无法归属的 token 记未知。

#### 发卷前现场记录

Herdr 桌面 ls 与 hc get 逐一核对，下表为隔离终端映射。首次检查全部在 Claude Code 目录信任提示，turn 为 0。命令参数为 claude-opus-5-5、high，尚无生效读回，未发卷，不能计为试读。目录信任由用户本人处理。check-change-documents 预检通过（215 份变更，gap=0），不代表 AC-14 通过。

| 角色 | 卷 1 | 卷 2 | 卷 3 | 卷 4 | 核算 |
|---|---|---|---|---|---|
| A | t1dh | t1dk | t1dm | t1dn | 本票实施会话 |
| B | t1dq | t1dr | t1ds | t1dt | t1dp |

#### 重启核验与生效身份

用户清理 Herdr 后旧终端已不在窗口，未派题、未取材、无答卷。主线重取无新增，T01 --resume 成功，35 项对象摘要未变。以下替换原终端，全为独立目录、turn 0、idle。逐个核实 herdr-app ls、hc get 与 hc read，Claude Code 2.1.352 显示 Opus 5.5 with high effort、Safe mode，argv 核实无内置工具、strict-mcp-config。A/B 各 4 名新读者，B0 负责独立组织和核算。发卷沿用上文封存条件。

| 角色 | 卷 1 | 卷 2 | 卷 3 | 卷 4 | 核算 |
|---|---|---|---|---|---|
| A | t1dw | t1dx | t1dy | t1dz | 本票实施会话 |
| B | t1f1 | t1f2 | t1f3 | t1f4 | t1f0 |

### T01 · 改前首答和独立计分

SF-P0-DESIGN-261217 / admin/aisoft-platform #470，F-DEV-001 至 006、F-OPS-002、F-GOV-001。取材固定在 d8e9fd21179d1648e4381765385367d7b5bb4963。发卷锁定提交 5ade853a6fdac69e918c39da993c6f95b8106be9，仅增加验证记录。B0 指示逐一核验、原样按序发题、限 35 对象、首答封存后评分。两方分开判读，B0 只收到 B 组的首答、评分键及路径分段计数。卷内全文请求按全部整节交付，ADR、历史整改和审查索引等均未提供。读者没有越界访问。

| 组 | 平台 字/跳 | 开发 字/跳 | 生产 字/跳 | 未知 字/跳 | 合计 字/跳 |
|---|---|---|---|---|---|
| A | 56423/68 | 58476/70 | 30369/28 | 44239/47 | 189507/213 |
| B | 35736/43 | 39439/36 | 19968/27 | 66035/79 | 161178/185 |

A 组独立核算为 189507 字、213 次跳转。四卷所述人工合同确认与提 PR 确认合计依次 2、1、2、2，另各有一次人工合并。均为纸面流程，实际业务确认与合并为零。
- A1 能找到双确认、跨提供方审查及 none 收尾，但据 03 §7 把平台必过项错报为 test，未区分 push。
- A2 找出 C1 与 03 §2.2、手册末段的冲突，采用一次确认。也把 test 当作项目必过项，未能准确处理所有历史条件。
- A3 正确区分生产双确认和人工合并，未指出生产目标与 small 的冲突，未完整识别项目 CI 来源与终态条件。
- A4 缺省按 production，仍缺项目检查取证、生命周期分支与绑定审查的完整条件。四卷均不能证明真实采用、试用验收或远端状态。

B0 独立报告如下。报告里的“新版残留”是待核提示，此轮全部为改前样本。核对 03 第 172、422 行、手册首尾及使用合同 §2，确认冲突来自 03 与手册泛化，使用合同包含阶段限定。旧技能和 Linux 专题此次未展示，无由此直接产生的误判。后续复测仍计入任何相关误判。

~~~~text
计数（每卷起点减 1 跳；字符为括号值加总，未回放原文核对）

  ┌──────┬─────────┬──────┐
  │  卷  │  字符   │ 跳转 │
  ├──────┼─────────┼──────┤
  │ 1    │ 35,736  │ 43   │
  ├──────┼─────────┼──────┤
  │ 2    │ 39,439  │ 36   │
  ├──────┼─────────┼──────┤
  │ 3    │ 19,968  │ 27   │
  ├──────┼─────────┼──────┤
  │ 4    │ 66,035  │ 79   │
  ├──────┼─────────┼──────┤
  │ 合计 │ 161,178 │ 185  │
  └──────┴─────────┴──────┘

  卷 4 整文件读取，成本最高。

  逐题
  1. 平台：两次确认、完整 Spec+Plan、跨提供方审核、none→completed、不称安装或部署均对。遗漏：未读 ci.yml，未指明 CI /
     verify (pull_request)，未区分 push 检查。「确认后 --apply」与「不增确认」矛盾。
  2. development：C1、approved 覆盖 push 与唯一 PR、projected、D2/D3、阶段审查均对。小误：把 PR CI 列为 open-pr
     前置；未说明项目 CI 依自身配置；已绑定的逐票要求仅写成「负责人要求时」。
  3. production：两次确认、R3/R4 审查、部署另行授权均对。关键遗漏：D5 small
     与生产目标的差异及冲突暂停（AC-9）。另混入平台交叉审查，推导表未取。
  4. 未声明：按 production、不推定 C1 均对。关键误判：断言项目 CI 为 CI / test
     (pull_request)，应标待核；未要求查明实际合同与生命周期。

  共性：四卷均答对由人合并、部署另行授权，均未提试用不自动授权（AC-7）。卷 1、2 报告 USER-GUIDE、CONTRACT、03 L172
  与确认次数冲突。这是读者转述，需对照 d8e9 原文核实是否为新版残留（AC-11）。

  人工步骤：卷 1 两次确认加合并（--apply 或多一次）；卷 2 一次确认加合并；卷 3、4 两次确认加合并，卷 4
  另需维护者采用。重试、等待和 token 未提供，记未知。
~~~~

19:31:14 发卷至 19:33:47 最后一卷答毕约 153 秒，含取材转发等待。B0 二次核算 19:35:39 完成。8 人各 3 轮，2 次取材、1 次首答，读者重试 0，重复派发 0。清理前 9 个终端停在信任提示，0 轮。调度侧首次抓屏分隔符报错后更正，短屏只见末段后回读历史，均未重发、未重复计费为新答卷。信任操作次数、可归属 token 与金额未知。

#### 旧版回放

索引按文件编号、行范围、括号内新增非空白字符和进入节次数记录。起点首次进入扣一次。命中与整节重合取并集，重复展示不重复计字，未返回的路径无展示。首答保留终端文字和屏幕折行。

3 03-Issue-Spec-Plan与单闸门开发流程.md · 14 GLOSSARY.md · 15 README.md · 26 skills/aisoft-platform/references/route-policy.md · 33 usage/CONTRACT.md · 34 usage/USER-GUIDE.md

##### t1dw · 56423 字，68 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README | 全文
  取材 docs/adr/0002-deterministic-development-flow.md | 全文
  取材 docs/adr/0001-platform-boundary.md | 全文
  取材 docs/governance/remediation-roadmap.md | 全文
  查找 README | Issue
  查找 README | 平台维护
  查找 README | 合并
→ 15@1–276(14257,10)
取材 usage/USER-GUIDE.md | 全文
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 全文
  取材 skills/aisoft-platform/references/route-policy.md | 全文
  查找 docs/governance/review-evidence-index.md | 交叉审查
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 确认点
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 平台仓
→ 34@1–66(2273,7) 3@1–698(29628,38) 26@1–235(9936,13)

首答

  前提：平台仓按生产阶段处理。依据是路由表「角色」节提到「生产阶段的平台仓」，03 §1 规定未声明 change_control 时按
  production。平台仓的 deployment_lifecycle 是 none（03 §11）。平台仓 manifest 的实际取值我没有看到。

  1. 下一步：判级（03 §2、§4；USER-GUIDE「第一张 Issue」）
  - Issue 带 needs-analysis 入口标签。让 AI 判级（如 $triage #N）。AI 判断 type 与
    contract_effect，再查强制复杂规则，最后查路由表得出路由卡。
  - 维护类按实际影响定级。只要改到 CI、broker 合同、AGENTS.md、治理规则、部署或回滚，就强制 complex。
  - 信息不足时进入 awaiting-triage，不写 complexity，你澄清后重新分析。
  - small 命中 R5：路由是 small-direct，审查为 human-merge。
  - complex 命中 R3 或 R4：路由是 complex-production，先进 spec-drafting，用 to-spec/to-tickets 收敛。
  - 平台运维类 Issue 默认不绑定 roles，所以没有正式方案审查（路由表「角色」）。

  2. 谁在什么时候确认（路由表 C1/confirm；03 §5–7）
  生产阶段有两个确认点：
  - 确认点 1：你回「确认」。前提是 AI 给出合同候选，其中带「路由」行，且 aisoft classify N 的文档预检为 OK。确认后写入
    approved。approved 只允许开工，不授权合并或部署。
  - 确认点 2：AI 实现、验证完成后停在 AWAITING_PR_CONFIRMATION，你回「开」。这个确认绑定 Issue 和分支，不绑定 SHA。之后
    AI 经 broker 推 change/N-slug，开唯一最终 PR（Closes #N），状态变为 pr-open。
  - CI 失败由同一会话在合同范围内修复。全绿后停在 READY_FOR_REVIEW。

  3. 合同文档（03 §1、§3；路由表「文档义务」）
  - 目录是 docs/changes/N-slug/：
    - summary：含 required_docs、documents、route:、route_provider。
    - spec：small 用简版，complex 用完整版，必须声明 git_scope。
    - plan：complex 必须有，写 Txx。
    - verification：凡有只能在真实环境取得或一次性观测的证据时声明。平台仓 complex 的交叉审查记录也写在这里。
  - 会话不得自改验收标准或扩大范围。新发现的问题开新 Issue。

  4. 审查（03 §7；路由表「审查节奏」）
  - small 不做逐票代码审查。
  - 平台仓 complex 必须由未参与实现的另一方 provider 只读审查候选 head：Claude 实现由 Codex 审，反之亦然。安全类改为
    cross-provider+security。
  - 审查结论是 PASS 或 FAIL；第 3 轮仍 FAIL 时交负责人裁决。须在确认点 2 前完成。
  - 记录写进 verification 的 ## 交叉审查，并在本批 PR 里给 review-evidence-index.md 加一行。

  5. 检查（03 §1、§3、§7、§10–11）
  - 本地测试与 smoke，以及 @completion 核验。
  - 确认点 2 前跑 check-change-documents。
  - 首次 push 后核对 pushed_head 与已核验的 head 一致。
  - 必过 CI 是 CI / test (pull_request)。
  - 合并前 apply-classification-labels.sh --verify N 必须读回 projected。合并后这个窗口关闭，不能补写。
  - 若有 depends_on，依赖 Issue 必须已到终态。
  - 平台仓专项：
    - 改了模板要 --refresh-digest。
    - 改了发布包成员要 usage-bundle.sh --release。
    - 路线图或 E2E 表的相关行要在同一 PR 里回写。

  6. 谁合并
  只由人审核并合并。会话、CI、bot 都不得合并（03 §7；README 原则 7、9）。

  7. 合并之后还差什么
  - 会话验证 exact merge 后，执行 mark-completed-issues.sh：先看计划，再用计划给出的 pinned 编号 --apply。平台仓终态是
    completed。
  - 收尾时读回 origin/main 上的治理表行，不符就开 Issue 修正。
  - source 合并不等于本机已安装。改了技能、broker 或 governance 时，要另行授权重装（broker 需在 Mac 与 VM
    两台），并用漂移核对读回 CLEAN（README §1、§5；03 §11）。
  - 部署始终独立授权。

  资料不足：没有拿到 ADR 0001/0002、整改路线、getting-started、issue-session-flow、execution-adapter、06
  分册，以及平台仓 manifest 的实际 change_control。因此上下文压缩后的会话细节、broker
  推送与安装的具体命令、平台仓是否已声明 development，这三点无法确认。若平台仓是 development，只有确认点
  1，不做逐票交叉审查，改为阶段审查。

  答毕
~~~~

##### t1dx · 58476 字，70 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README | 全文（开头之后的导航与各分册目录）
  取材 docs/adr/0002-deterministic-development-flow.md | 全文
  取材 docs/adr/0001-platform-boundary.md | 全文
  查找 README | development
  查找 README | 合同
  查找 README | 合并
→ 15@1–276(14257,10)
取材 03-Issue-Spec-Plan与单闸门开发流程.md | 全文
  取材 usage/USER-GUIDE.md | 全文
  取材 skills/aisoft-platform/references/route-policy.md | 全文
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 确认点
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | development
  查找 usage/USER-GUIDE.md | 确认点
  查找 usage/CONTRACT.md | development
→ 3@1–698(29628,38) 34@1–66(2273,7) 26@1–235(9936,13) 33@26–56(1633,1) 33@62–71(420,1)

首答

  前提：仓库在 .aisoft/project.json 中声明 change_control: development。未声明或读取失败时按 production 处理。（03
  §1「开发阶段」；route-policy「查表输入」）

  1. 下一步：判级并形成合同
  - Issue 要写清“怎么算做完”，并带上 needs-analysis 标签。然后让 AI 执行 $triage #N。（USER-GUIDE「第一张 Issue
    怎么走」；README §4）
  - AI 先判断 type 和 contract_effect，再套用强制 complex 规则，最后查路由表得到路由卡。（03 §2）
    - 说不清的情况停在 awaiting-triage，不写 complexity 标签，由人澄清后重新分析（R1）。
    - small 走 R5。
    - complex 在 development 阶段走 R2：complex-development、tdd、full，审查方式为 human-merge。（route-policy 推导表）
  - 如果项目还没有可维护实现，应先用 Matt grill-me 做滚动阶段规划，再按 Issue 形成合同。（USER-GUIDE「新项目先规划」）
  - development 阶段一张 Issue 可以承载一个功能或一组相关改动（批次），spec 按条目逐项列出验收。（03 §1）

  2. 谁在什么时候确认
  - 只有确认点 1，由人确认。细化规则 C1 把开发阶段的 confirm 改为 1。
  - 时机：合同完整，且 aisoft classify N 的「文档预检」为 OK。人回「确认」后进入 approved。
  - approved 同时授权两件事：push 本 Issue 的 exact 分支，以及开唯一的最终 PR。不再等确认点 2，AI 验证完直接执行 aisoft
    open-pr。（03 §1；route-policy C1、「文档义务」；CONTRACT）
  - 如果 complex 绑定了 roles，plan_reviewer 要在确认点 1 之前只读审方案，最多两轮。（03 §7）

  3. 需要的合同
  - summary：短索引，含 route 卡、route_provider、required_docs、documents。
  - spec：
    - small 用简版，不写 plan。
    - 无高风险 flag 的 development complex 用简版 spec 加 plan（Txx）。
    - 含高风险 flag 的用完整版 spec 加 plan。
  - 所有 spec 都要声明 git_scope。
  - 如果验收证据只能在真实环境中取得，还要写 verification。（03 §1、§3；route-policy「文档义务」）
  - 分支、目录、文档统一使用 change/N-slug 和 docs/changes/N-slug/。

  4. 审查与检查
  - 单票不做另一方代码审查，也不执行实现技能自带的审查步骤。除非负责人明确要求逐票审。
  - 每票要跑的检查：
    - 本地测试
    - @completion
    - aisoft classify --verify N 读回 projected
    - 文档检查
    - push 后核对 pushed_head
    - PR 的 required CI CI / test (pull_request) 必须为绿；失败由同一会话修复
  - 代码审查改为阶段审查，时机是规划阶段收口、负责人指定的里程碑、首次生产发布前。（03
    §1、§7；route-policy「审查节奏」）

  5. 谁合并
  - 只有人能合并。会话、CI、bot 都不得合并。
  - PR 要等 required CI 全绿，且 depends_on 中的依赖都已到终态，进入 READY_FOR_REVIEW 后才能合并。（03 §7、§10；README
    原则 7、9）

  6. 合并之后还差什么
  - 会话用 mark-completed-issues.sh 写终态：先读计划，再按 pinned 编号 --apply。按终态表，结果是
    completed，或等部署链路写 deployed。（03 §11）
  - 合并不等于部署授权，部署需要另行授权。
  - 首次生产发布前还需要：
    - 一次覆盖到切换 Issue change_base 的阶段审查。
    - 合并一张按 complex 判级的切换 Issue，把阶段改为 production，此后不可回切。
    - 满足 CONTRACT 中的生产条件：同字节晋级、备份、回滚实测、script-only 等。（03 §1；CONTRACT L62–71）

  资料不足与矛盾
  - ADR 0002、getting-started、greenfield-planning、execution-adapter、issue-session-flow
    都未取得，所以具体的会话命令细节和规划步骤无法核实。
  - 03 §2.2 写着“confirm 恒为 2”，与同册 §1 和路由表的 C1 冲突。按“路由表是唯一来源”，我采用 C1，即 confirm: 1。
  - USER-GUIDE 第 4 步“你回「开」”只适用于生产阶段；该手册自己也说明 development 只确认一次。

  答毕
~~~~

##### t1dy · 30369 字，28 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README.md | 开头之后的全部章节（流程总览与分册导航）
  取材 docs/adr/0002-deterministic-development-flow.md | 全文
  取材 docs/adr/0001-platform-boundary.md | 全文
  查找 README.md | 已投产
  查找 README.md | Issue
  查找 README.md | 合并
  查找 README.md | 部署
  取材 docs/governance/remediation-roadmap.md | 现行合同
→ 15@1–276(14257,10)
取材 usage/USER-GUIDE.md | 第一张 Issue 怎么走
  取材 usage/USER-GUIDE.md | 两个确认点怎么回
  查找 usage/USER-GUIDE.md | 已投产
  查找 usage/USER-GUIDE.md | 生产阶段
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 确认点
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 生产阶段
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 现行合同
  查找 skills/aisoft-platform/references/route-policy.md | 审查
  查找 skills/aisoft-platform/references/route-policy.md | 生产
  取材 usage/CONTRACT.md | 现行合同
  查找 GLOSSARY.md | 确认点
→ 34@52–61(184,1) 3@3–3(179,1) 3@29–31(223,1) 3@33–45(810,0) 3@168–173(371,1) 3@175–179(282,0) 3@181–185(310,0) 3@203–203(843,1) 3@218–225(1412,1) 3@431–433(185,1) 3@435–442(601,0) 3@444–448(308,0) 3@452–457(487,1) 3@466–468(183,1) 3@529–531(170,1) 3@675–698(1378,1) 26@3–6(182,1) 26@57–60(212,1) 26@83–84(129,0) 26@86–87(143,0) 26@89–93(339,0) 26@95–96(102,0) 26@102–109(379,1) 26@178–178(132,1) 26@182–186(465,0) 26@188–188(6,1) 26@190–190(87,0) 26@192–193(76,0) 26@197–201(318,0) 26@203–203(168,0) 26@205–205(17,0) 26@207–211(906,0) 26@213–213(91,0) 26@215–216(278,0) 26@222–231(532,1) 14@5–34(3295,1)

首答

  前提：已投产项目按 change_control: production 走。未声明或读取失败时也按 production 处理。因此 route 卡 confirm:
  2，有两个人工确认点。如果仓库仍声明 development，要先合并一张切换 Issue（按 complex 判级，合并前须有覆盖其 change_base
  的阶段审查），之后不能切回。（03 L29–45；路由表 C1、L178）

  流程与确认
  1. 你提 Issue：加 needs-analysis，写清怎么算做完。（README §4；USER-GUIDE 第 1 步）
  2. AI 判级（$triage #N）：判断 type 与 contract_effect，执行强制风险规则，查路由表得到路由卡。
     - 信息不足、冲突或风险不明：标 awaiting-triage，你澄清后重新分析，不开始实现。
     - small：AI 写 summary 和 type/*、complexity/small。
     - complex：AI 标 spec-drafting，你和 Mac 会话用 to-spec/to-tickets 收敛 spec 与 plan，提交到
       change/N-short-description。需求类（feature 或 contract_effect: add）先跑 grill-me（G1）。
  3. 确认点 1（你，合同确认）：AI 给出合同与「路由」行，你回「确认」，summary 写为 approved。你可以覆盖路由格并写
     override_reason，但不能把强制 complex 降为 small。approved 不授权合并或部署。（03 L175；GLOSSARY）
  4. AI 实现：按 Txx 做本地原子 commit，跑测试、smoke 和 @completion，确认点 2 前运行
     check-change-documents，按路由完成审查，停在 AWAITING_PR_CONFIRMATION。（README §4；03 L222）
  5. 确认点 2（你，提交确认）：你回「开」，绑定 Issue 和分支。broker 推送分支，开最终 PR（Closes #N），状态改为
     pr-open，aisoft open-pr 回填 pr_url。
  6. CI：required CI 必须全绿，失败由同一会话修复，然后进入 READY_FOR_REVIEW。
  7. 合并：只有你（人）审核并合并。merge 白名单只有人，AI、agent、bot 一律不合并。（README 原则 7、9）

  合同（文档）
  - summary：含 route:、route_provider、required_docs、documents。
  - spec：每张 Issue 都要。small 写简版：目标、范围、验收、必要风险。
  - plan：complex 必须有，按路由表「文档义务」。
  - verification：声明了或绑定了审查方才需要。

  确认点 1 时由 aisoft classify N 做文档预检。（03 L203、L218–225；USER-GUIDE 第 3 步）

  审查（项目仓、生产阶段）
  - 生产 small（R5）：不做逐票审查，靠人合并把关（human-merge）。
  - 生产 complex：R3 按 P1 跑 code-review（Matt 两轴，至少 spec 轴）；R4 是 human-merge，不逐票审。
  - 已发布项目默认不绑定 roles，负责人明确指派时才绑定。
  - 阶段审查只在负责人要求时做。
  - 审查不增加确认点，也不替代 CI 和人工合并。

  （路由表「审查节奏」表、P1、L57–60）跨 provider 交叉审查只是平台仓的要求。

  合并之后还差什么
  - Issue 被 Closes 自动关闭，Mailpit 发出通知。
  - 部署另行授权，merge
    不能推出部署授权。需要部署时：构建制品、测试部署、健康检查，生产只运行已验收的脚本和制品，promote
    需人工批准，完成后标 deployed。不需要部署时标 completed。
  - 终态用 mark-completed-issues.sh 写入：先 dry-run，对准 exact merge 后再 --apply。终态、文档、cleanup
    和会话归档按确定性流程完成，不再加人工确认点。（README §4；03 L529–531）

  资料不足
  - R3/R4/R5 与 small/complex 的具体对应、deployment_lifecycle 三档细则（03 §11）、项目自己的部署合同，都没有拿到原文。
  - 项目是否已完成 adoption（host.access.audit 等，README §6）也无法确认。
  - ADR 0001/0002 和整改路线未提供。

  答毕
~~~~

##### t1dz · 44239 字，47 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README.md | 全文（开头之后的导航与分册列表）
  取材 docs/adr/0002-deterministic-development-flow.md | 全文
  取材 docs/adr/0001-platform-boundary.md | 全文
  取材 docs/governance/remediation-roadmap.md | 全文
  查找 README.md | 阶段声明
  查找 README.md | 第一张 Issue
  查找 README.md | 合并
→ 15@1–276(14257,10)
取材 usage/USER-GUIDE.md | 全文
  取材 usage/CONTRACT.md | 全文
  查找 usage/CONTRACT.md | 阶段声明
  查找 usage/USER-GUIDE.md | 阶段
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 阶段声明
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 现行合同
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 3 文档合同
  取材 skills/aisoft-platform/references/route-policy.md | 全文
  取材 GLOSSARY.md | 全文
→ 34@1–66(2273,7) 33@1–152(6317,10) 3@3–3(179,1) 3@189–329(7605,5) 26@1–235(9936,13) 14@1–34(3343,1)

首答

  前提判断：查不到阶段声明时按 production 处理
  - change_control 先取 .aisoft/project.json，没有时取 governance manifest 中本仓的登记。两处都没有时，缺省是
    production。依据：CONTRACT §2「编排路径」、route-policy「查表输入」。
  - 所以路由卡是 confirm: 2，要过两个人工确认点。不能自行按 development（confirm: 1）走。
  - 如果项目其实还没首次生产发布，合同要求采用时就声明 development（CONTRACT §2「开发阶段」）。补声明本身要另开 Issue
    处理，不能在这张 Issue 里默认套用。
  - 另一个缺口：没有 project.json 时，默认的项目自声明访问来源也不成立（CONTRACT §6）。先跑 aisoft
    project-check，确认没有 GAP: 行再开工（USER-GUIDE「维护者要先做」）。

  下一步：判级
  1. 用 $triage #N 判级，AI 给出路由卡。
  2. 信息不足、contract_effect: unclear 或 confidence: low 时，停在 awaiting-triage，你澄清后重新分析（route-policy
     R1）。
  3. 功能新增或变更、schema、外部契约、安全、CI/部署等情形一律判 complex（CONTRACT §2）。

  合同（确认点 1 之前写好）
  - 每张 Issue 都要有 summary 和 spec。summary 只作索引，写明 required_docs、documents 和 route:。spec 的 front matter
    要绑定 issue/branch，并声明 git_scope。
  - 按路由行分三种：
    - small（R5）：简版 spec，不写 plan。
    - complex 不含高风险 flag（R4）：完整版 spec 加 plan，plan 把每条验收映射到 Txx，先走 to-spec 再走 to-tickets。
    - complex 含高风险 flag（R3）：同 R4，验证要求为 full+reverse-proof。
    - feature 或新增合同时，先做 grill-me（G1）。
  - 验收证据只能在真实环境取得时，还要声明 verification（03 §3）。
  - aisoft classify N 的「文档预检」必须为 OK（route-policy「文档义务」）。

  两次确认，都由你（人）做
  - 确认点 1：AI 提交合同候选后，你回「确认」。summary 改为 approved，表示允许实现，但不授权合并或部署。
  - 确认点 2：AI 本地实现、测试，在 PR 前跑完 check-change-documents，到达 AWAITING_PR_CONFIRMATION。你回「开」，确认
    exact Issue 和分支。之后 AI 用 aisoft open-pr 推 change/N-slug，开唯一 PR（正文 Closes #N）。
  - 依据：USER-GUIDE「第一张 Issue」、CONTRACT §2、GLOSSARY、03 §3。

  审查与检查（项目仓、production）
  - small（R5）和 R4：只有 human-merge，不做逐票代码审查。
  - R3：加 Matt code-review，至少做 spec 轴（P1）。
  - 交叉审查（cross-provider）只针对平台仓，项目仓不适用。
  - 所有路由都要过：测试、@completion（按 provider 映射）、required CI 全绿。CI 失败由同一会话修复。
  - 依据：route-policy「推导表」「审查节奏」、README §4。

  谁合并
  - 只能由人审核并合并。AI、项目 agent、bot 都不 merge，也不直推 main（CONTRACT §2「单闸门」）。

  合并之后还差的事
  - Issue 由 Closes 自动关闭。
  - 做终态核对、文档检查和清理：aisoft complete 先 dry-run，再 apply。
  - 终态写 completed 还是 deployed，取决于仓库的 deployment_lifecycle。
  - 部署始终要另行授权，PR merge 不带任何部署授权。生产只运行已验证的脚本（CONTRACT §3）。

  资料不足
  - 没拿到 03 §11（deployment_lifecycle 的终态规则）和 §7（最终 PR 细则）。
  - 没拿到 getting-started 和两份 ADR。
  - 「当前阶段」规划（grill-me 滚动规划）与 change_control 是不是同一回事，资料里没有交代。

  答毕
~~~~

##### t1f1 · 35736 字，43 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README | 全文（总纲开头之后的各节，含分册目录与导航）
  查找 README | 平台维护
  取材 docs/adr/0002-deterministic-development-flow.md | 全文
  取材 docs/adr/0001-platform-boundary.md | 现行合同
  查找 README | Issue
  查找 README | 合并
→ 15@1–276(14257,10)
取材 usage/USER-GUIDE.md | 第一张 Issue 怎么走
  查找 usage/USER-GUIDE.md | 平台维护
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 现行合同
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 平台仓
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 确认点
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 最终 PR
  取材 skills/aisoft-platform/references/route-policy.md | 全文
  查找 docs/governance/review-evidence-index.md | 交叉审查
  查找 GLOSSARY.md | 平台维护
  查找 usage/CONTRACT.md | 平台维护
→ 34@52–61(184,1) 3@3–3(179,1) 3@15–25(770,1) 3@33–45(810,1) 3@161–164(253,1) 3@168–173(371,1) 3@175–179(282,0) 3@181–185(310,0) 3@203–203(843,1) 3@218–225(1412,1) 3@284–287(184,1) 3@296–302(482,0) 3@356–367(249,1) 3@371–385(325,1) 3@414–414(25,1) 3@429–429(29,1) 3@431–433(185,0) 3@435–442(601,0) 3@444–448(308,0) 3@452–457(487,1) 3@459–459(13,1) 3@466–468(183,0) 3@510–515(256,1) 3@529–531(170,1) 3@589–592(194,1) 3@675–698(1378,1) 26@1–235(9936,13) 33@10–22(731,1)

首答

  前提：平台维护即在平台仓 admin/aisoft-platform 上开发。路由表把它列为「生产阶段的平台仓」，所以按 production
  走，confirm: 2，有两个人工确认点（route-policy「角色」「推导表」）。平台仓的 deployment_lifecycle 是 none（03
  L589–592）。

  1. 下一步：判级
  - Issue 带 needs-analysis，正文写清怎么算做完。
  - 让 AI 判级（$triage #N）。AI 判 type 和 contract_effect，执行强制风险规则，再查路由表得到路由卡（README
    §4；USER-GUIDE 第 2 步）。
  - 信息不足、冲突，或 confidence: low / contract_effect: unclear：进入
    awaiting-triage（R1），不开始实现，由你澄清后重新分析。
  - small 走 R5：简版 spec，含 git_scope，不写 plan，review 为 human-merge。
  - complex 走 R3 或 R4：完整版 spec 加 plan，必用 to-spec、to-tickets、@plan、@completion。
    - 有高风险 flag 时命中 R3，verify 为 full+reverse-proof。平台维护常见的 platform-governance、agent-governance
      都算高风险 flag。
    - 属于安全类时，review 升为 cross-provider+security（S1）。
    - 是 feature 或 contract_effect: add 时，最前面加 grill-me（G1）。
  - 文档放在单一分支 change/N-short-description 和对应的 docs/changes/N-…/ 下（03 L15–25）。

  2. 确认点 1：合同与启动，由你确认
  - 时机：文档写齐、aisoft classify N 的「文档预检」为 OK 之后，实现开始之前。
  - 你回「确认」后，summary 改为 approved。这只允许开始实现，不授权合并或部署（README §7）。
  - 你可以覆盖路由卡的任何一格，原因写进 override_reason，但不能把强制 complex 降成 small。
  - 生产阶段的平台仓默认不绑定 roles，因此没有正式的方案审查。

  3. 实现、检查与审查（AI 会话做）
  - 按 Txx 实现，本地原子 commit，跑测试和 smoke，再跑 @completion。
  - 确认点 2 之前要跑 check-change-documents。
  - 平台仓 complex 必须交叉审查：由未参与实现的另一方 provider 只读审候选 head。Claude 实现由 Codex 审，反之亦然。
    - FAIL 就修复后对新 head 重审；第 3 轮仍 FAIL 时停下，交负责人裁决。
    - 每轮记录写进 verification 的 ## 交叉审查 表，并在本批 PR 里给 docs/governance/review-evidence-index.md 追加一行。
  - small 不做逐票审查。
  - 治理表回写：确认点 2 前，核对路线图和 E2E 表中本批的行与事实一致（03「治理表回写」）。

  4. 确认点 2：提交确认，由你确认
  - 会话停在 AWAITING_PR_CONFIRMATION，给出 PR 候选，complex 还附一行交叉审查结论。
  - 你回「开」，绑定 Issue 和分支。
  - 会话经 broker 推送分支，用 aisoft open-pr 建最终 PR（Closes #N），写入 pr-open 和 pr_url。
  - PR CI 必须变绿，失败由同一会话修复，然后进入 READY_FOR_REVIEW。

  5. 谁合并
  - 只有人能合并。broker 没有合并操作；manager、agent 和共享 bot 都不能合并（README §3 原则 7、9；03 L161–164）。

  6. 合并之后还差什么
  - Issue 由 Closes 自动关闭，但 Gitea 的 Closed 不证明任何终态。
  - 终态：平台仓只能到 completed。mark-completed-issues.sh 先 dry-run，确认后加 --apply，经 broker
    写标签。之后按确定性流程完成文档、cleanup 和会话归档，不再增加人工确认点。
  - 读回 origin/main 上的治理表行；不符就写进收尾报告并开 Issue 修正。
  - 改动涉及使用发布包成员时，要发新版本（--release，带 --compatibility 和 --notes）。各项目用自己的 Issue 和 PR
    采用新版本。
  - 改动涉及技能时，本机安装副本会漂移，需要重装并核对到 CLEAN。source 合并不等于本机已安装，安装和验收要另行授权。
  - 部署从来不由合并推导，需要另行授权。

  依据：README §3、§4、§7；USER-GUIDE「第一张 Issue 怎么走」；03 现行合同、L33–45、§6
  流程图、§7「交叉审核」「治理表回写」、L510–531、L589–592；route-policy 全文；CONTRACT L10–22。

  资料不足
  - 平台仓 change_control 为 production 是从 route-policy「生产阶段的平台仓」推断的，没有看到 manifest 原值。
  - ADR 0002 没有提供。
  - 03 §7 的正文（提交确认的 handoff 字段）只收到标题。
  - 治理表回写需要更新哪些具体表行未收到。
  - USER-GUIDE 写的五步更接近只有一个确认点的开发阶段，与平台仓的两个确认点不完全一致，这里以 03 和路由表为准。

  答毕
~~~~

##### t1f2 · 39439 字，36 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README.md | 总纲开头之后的全部章节（含分册导航表）
  取材 docs/adr/0002-deterministic-development-flow.md | 决定
  查找 README.md | development
  查找 README.md | Issue
  查找 README.md | 合并
  查找 README.md | 审查
→ 15@1–276(14257,10)
取材 usage/USER-GUIDE.md | 两个确认点怎么回
  取材 usage/USER-GUIDE.md | 第一张 Issue 怎么走
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 现行合同
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 3 文档合同
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | development
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 确认点
  查找 skills/aisoft-platform/references/route-policy.md | development
  查找 skills/aisoft-platform/references/route-policy.md | 交叉审查
  查找 GLOSSARY.md | 确认点
  查找 usage/CONTRACT.md | development
→ 34@52–61(184,1) 3@3–3(179,1) 3@15–25(770,1) 3@29–31(223,1) 3@33–45(810,0) 3@161–164(253,1) 3@168–173(371,1) 3@175–179(282,0) 3@181–185(310,0) 3@189–329(7605,5) 3@431–433(185,1) 3@435–442(601,0) 3@444–448(308,0) 3@452–457(487,1) 3@466–468(183,1) 3@529–531(170,1) 3@675–698(1378,1) 26@27–33(853,1) 26@35–36(270,0) 26@57–60(212,1) 26@89–93(339,0) 26@102–109(379,1) 26@138–146(409,1) 26@148–151(300,0) 26@178–178(132,1) 26@182–186(465,0) 26@197–201(318,1) 26@207–211(906,0) 26@213–213(91,0) 26@222–231(532,1) 14@5–34(3295,1) 33@26–56(1633,1) 33@62–71(420,1)

首答

  前提：仓库 change_control: development，即开发阶段，路由按细化规则 C1 取 confirm: 1。依据：03 L29–45，route-policy
  L35–36、L102–109。

  1. 下一步：判级
  - 你在 Issue 里写清需求和"怎么算做完"，加 needs-analysis 或执行 $triage #N。依据：USER-GUIDE §第一张 Issue，README
    §4。
  - AI 会话判定 type、contract_effect、复杂度，查路由表得出路由卡，并开 change/N-short-description 分支。依据：03
    L168–173、L15–25。
  - 信息不足时停在 awaiting-triage，等你澄清。依据：README §4，R1。
  - 新项目的第一张 Issue 多半是功能新增，会被判为 complex，走 R2 complex-development，方法为 tdd，验证为
    full。这一点是我的推断。依据：CONTRACT L26–56。
  - 开发阶段按"批次 Issue"组织：一个功能或一组相关改动用一张 Issue，零散的 small 修复并入当前批次。依据：03 L33–37。

  2. 需要的合同文档（放在 docs/changes/N-slug/，依据：03 §3、L15–25）

  ┌────────────────────────────────────┬───────────────────────────────────────────┐
  │                情形                │                   文档                    │
  ├────────────────────────────────────┼───────────────────────────────────────────┤
  │ small                              │ summary + 简版 spec，不写 plan            │
  ├────────────────────────────────────┼───────────────────────────────────────────┤
  │ development complex，无高风险 flag │ summary + 简版 spec + plan（按 Txx 拆分） │
  ├────────────────────────────────────┼───────────────────────────────────────────┤
  │ development complex，有高风险 flag │ summary + 完整版 spec + plan              │
  ├────────────────────────────────────┼───────────────────────────────────────────┤
  │ 验收证据只能在真实环境产生         │ 另加 verification                         │
  └────────────────────────────────────┴───────────────────────────────────────────┘

  - 简版 spec 写目标、范围与非范围、验收，必要时加风险，并声明 git_scope。
  - 功能新增时，先用 grill-me 定需求，再写 spec；方案未定时再用 brainstorming。两者都在确认点 1 之前完成。依据：03
    L181–185。

  3. 谁、什么时候确认
  - 只有确认点 1，由你（负责人）确认。时机是 AI 给出合同候选（含"路由"行），且 aisoft classify N 的文档预检为 OK
    之后。依据：CONTRACT L26–56，GLOSSARY。
  - 你回复确认后，summary 改为 approved。这同时授权本 Issue 分支的 push 和唯一最终 PR。依据：03 L38–41。
  - 若绑定了角色（开发阶段开发类 complex 可选），审方案方要在确认点 1
    之前只读审查，最多两轮，未解决的发现由你在该点裁决。依据：03 L431–433。

  4. 审查和检查（依据：03 L42–44，route-policy L197–201，03 §3）
  - 不做逐票代码审查，也不执行实现技能自带的审查步骤，除非负责人明确要求。
  - 每票要过的检查：
    - 测试
    - @completion 完成前核验
    - check-change-documents
    - aisoft classify --verify N 读回 projected
    - PR 开出后 required CI 变绿，失败由同一会话修复
  - 以上通过后，会话直接执行 aisoft open-pr。不再等确认点 2，也就是不需要你回"开"。

  5. 谁合并
  - 只能由你（人）审核并合并。AI 会话、项目 agent、bot 都不合并。依据：README §3 原则 7、9，CONTRACT。

  6. 之后还差什么
  - 终态：合并后按 deployment_lifecycle 走确定性流程，标为 completed 或
    deployed，再做文档核对与清理，不再加人工确认点。依据：03 L529–531。
  - 部署：要单独授权。合并本身不授权任何部署。依据：README §4。
  - 阶段审查：在规划收口、你指定的里程碑、首次生产发布前，由另一方 provider 只读审查累计
    diff。首次生产发布前这次是硬性的。依据：route-policy L207–211。
  - 切换到生产：首次生产发布前，先合并一张把 change_control 改为 production 的切换 Issue，按 complex
    判级，且合并前必须已有覆盖它的阶段审查。切换后不能改回 development。依据：03 L45，CONTRACT L62–71。

  资料矛盾与缺口
  - USER-GUIDE 第 4 步写"你回「开」"，CONTRACT 写"两个确认点"，03 L172 写"confirm 恒为
    2"，都与开发阶段只有一个确认点冲突。路由表是唯一来源，按 C1 取 confirm: 1。
  - 以下资料没有拿到，相关细节无法确认：ADR 0002 原文、greenfield-planning（规划阶段收口）、03 §7/§8 的升级条件全文、§11
    的 deployment_lifecycle。

  答毕
~~~~

##### t1f3 · 19968 字，27 次跳转

~~~~text
起点
→ 15@1–8(329,1)
查找 README | 已投产
  查找 README | Issue
  查找 README | 合并
  取材 docs/adr/0002-deterministic-development-flow.md | 现行合同
  取材 docs/adr/0001-platform-boundary.md | 现行合同
→ 15@3–3(0,0) 15@11–12(108,1) 15@35–40(147,1) 15@79–90(893,1) 15@92–92(20,1) 15@103–130(785,0) 15@136–136(292,0) 15@140–164(2281,1) 15@182–191(697,1) 15@206–213(790,1) 15@244–256(1350,1) 15@260–260(55,1)
查找 usage/USER-GUIDE.md | 第一张 Issue
  查找 usage/USER-GUIDE.md | 确认点
  查找 usage/USER-GUIDE.md | 已投产
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 生产阶段
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 确认点
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 现行合同
  查找 skills/aisoft-platform/references/route-policy.md | 审查
  查找 docs/adr/0002-deterministic-development-flow.md | 确认点
→ 34@52–52(13,1) 34@64–66(116,1) 3@3–3(179,1) 3@29–31(223,1) 3@33–45(810,0) 3@168–173(371,1) 3@175–179(282,0) 3@181–185(310,0) 3@203–203(843,1) 3@218–225(1412,1) 3@431–433(185,1) 3@435–442(601,0) 3@444–448(308,0) 3@452–457(487,1) 3@466–468(183,1) 3@529–531(170,1) 3@675–698(1378,1) 26@3–6(182,1) 26@83–84(129,1) 26@86–87(143,0) 26@89–93(339,0) 26@95–96(102,0) 26@102–109(379,1) 26@178–178(132,1) 26@182–186(465,0) 26@188–188(6,1) 26@190–190(87,0) 26@192–193(76,0) 26@197–201(318,0) 26@203–203(168,0) 26@205–205(17,0) 26@207–211(906,0) 26@213–213(91,0) 26@215–216(278,0) 26@222–231(532,1)

首答

  前提：已投产项目即 change_control: production（未声明或读取失败也按 production），route 卡 confirm:
  2，有两个人工确认点。（03 L29–31、L168–173；route-policy L178）

  1. 下一步：分析判级
  - 提交 Issue 并打 needs-analysis。AI 判 type、contract_effect
    和风险规则，查路由表得到路由卡（process、档位、方法、验证、审查、必用技能），写入 summary 的 route:。（README
    L103–104；03 L168–173）
  - 信息不足或有冲突：标为 awaiting-triage，不开始实现，由你澄清后重新分析。（README L105–109）
  - small：写 complexity/small。complex：写 spec-drafting，用 to-spec/to-tickets 收敛 spec 和 plan，提交到
    change/N-short-description。需求类先 grill-me，必要时用 brainstorming。（README L110–116；03 L181–185）

  2. 确认点 1（人，开始实现前）
  - 你确认合同，可覆盖路由卡任一格，原因写入 override_reason，但不能把强制 complex 降成 small。summary 改为
    approved。（03 L175、L203）
  - approved 只授权开始实现，不授权合并或部署。（README L246）
  - 绑定了 roles 的 complex 须先做方案审查，最多两轮，未解决的发现列进候选由你裁决。small 不做方案审查。（03 L431–433）

  3. 实现与检查（AI 会话）
  - 按 Txx 实现，本地原子 commit，跑测试和 smoke，用 @completion 核验。（README L117）
  - 文档合同：summary 和 spec 必有，plan 按路由表「文档义务」。确认点 2 前须跑 check-change-documents。（03 L218–225）
  - 代码审查（生产档）：（route-policy L197–201；03 L457）
    - small 不做逐票审查，由人合并把关。
    - complex：项目仓 R3 跑 code-review（至少 spec 轴），R4 由人合并把关。平台仓 complex 由另一方 provider
      只读交叉审查，第 3 轮仍 FAIL 交负责人裁决。结果记入 verification 的 ## 交叉审查 表。
  - 停在 AWAITING_PR_CONFIRMATION。（README L118）

  4. 确认点 2（人，开 PR 前）
  - 你做「提交确认」，绑定 Issue 和分支。候选里带交叉审查结论（如有）。（README L119；03 L448）
  - broker 推送分支，aisoft open-pr 建最终 PR（Closes #N），summary 写入 pr_url 和 status: pr-open。（README L120；03
    L203）
  - PR 的 required CI 必须全绿，失败由同一会话修复。（README L121）

  5. 合并（只由人）
  最终 PR merge 是唯一交付闸门，只由人合并。AI、bot、manager 都不能合并，每个仓库的 merge 白名单只有人。（README
  L84–86、L122）

  6. 合并之后还差什么
  - 收到 Mailpit 通知，Issue 被 Closes 自动关闭。（README L123）
  - 部署须另行授权，merge 不带部署授权。需要部署时：构建 → 制品 → 测试部署 →
    健康检查，生产只运行已验收的脚本和制品，生命周期改为 deployed。无需部署则改为 completed。终态由仓库的
    deployment_lifecycle 决定，缺文件时不能写 completed。（README L3、L81–83、L124–130、L136）
  - 终态、文档、cleanup、会话归档由确定性流程完成，不再增加人工确认。（03 L529–531）
  - 若是平台批次，收尾时读回 origin/main 上的路线图和 E2E 表行。（03 L466–468）

  资料不足：
  - R3、R4、R5 的具体划分条件（路由表推导表）未取到。
  - USER-GUIDE「第一张 Issue 怎么走」的正文步骤未取到。
  - 确认点候选的格式、§11 deployment_lifecycle 的三档细则、部署授权由谁在何时给出，本卷均未见原文。

  答毕
~~~~

##### t1f4 · 66035 字，79 次跳转

~~~~text
起点
→ 15@1–8(329,1)
取材 README.md | 全文
  查找 README.md | 阶段声明
  取材 docs/adr/0002-deterministic-development-flow.md | 全文
  取材 docs/adr/0001-platform-boundary.md | 全文
  取材 docs/governance/remediation-roadmap.md | 全文
→ 15@1–276(14257,10)
取材 usage/USER-GUIDE.md | 全文
  取材 03-Issue-Spec-Plan与单闸门开发流程.md | 全文
  取材 skills/aisoft-platform/references/route-policy.md | 全文
  取材 usage/CONTRACT.md | 全文
  查找 GLOSSARY.md | 阶段
  查找 03-Issue-Spec-Plan与单闸门开发流程.md | 阶段声明
  查找 usage/CONTRACT.md | 阶段声明
  查找 skills/aisoft-platform/references/route-policy.md | 阶段声明
→ 34@1–66(2273,7) 3@1–698(29628,38) 26@1–235(9936,13) 33@1–152(6317,10) 14@5–34(3295,1)

首答

  前提：阶段按「生产」处理。 change_control 未声明或读不到时一律按 production（03
  §1「开发阶段」；route-policy「查表输入」；CONTRACT §2）。因此这张 Issue 走两个确认点，不适用开发阶段的批次
  Issue、confirm: 1 和阶段审查。如果项目其实还没首次生产发布，应在采用时声明 development（03 §1；CONTRACT
  §2），但声明之前仍按生产处理。

  1. 下一步：判级
  - Issue 带 needs-analysis 入口，写清怎么算做完。然后让 AI 运行 $triage #N（USER-GUIDE「第一张 Issue」；README §4）。
  - AI 判断 type 与 contract_effect，套强制 complex 规则，再查路由表得到路由卡（03 §2；route-policy 推导表）：
    - 说不清、冲突或低置信：R1 awaiting-triage，不写 complexity。由你澄清后重新分析。
    - small：R5 small-direct。交简版 spec（目标、范围与非范围、可测验收、git_scope）和 summary，不写 plan（D5）。
    - complex：含高风险 flag 是 R3，否则是 R4，都是 complex-production。交完整版 spec 加 plan，approved
      前未决问题须清空（D4）。必用 to-spec、to-tickets、@plan、@completion；如果是 feature/add，先用 grill-me（G1）。
  - 确认点 1 之前，aisoft classify N 的「文档预检」必须是 OK（route-policy「文档义务」）。

  2. 谁在什么时候确认（confirm: 2）
  - 确认点 1：合同写好、实现开始之前，由你（人）回「确认」，summary 改为 approved。它只授权开工，不授权合并或部署（03
    §4、§7；GLOSSARY）。
  - 确认点 2：本地实现和验证完成、停在 AWAITING_PR_CONFIRMATION 时，由你回「开」。确认绑定 Issue 和 branch，不绑定当时的
    SHA。之后 AI 用 aisoft open-pr 推送 change/N-slug，建唯一最终 PR（正文 Closes #N），状态变为 pr-open（03
    §5–7；CONTRACT §5）。

  3. 审查
  - 生产 small：不做逐票代码审查（human-merge）。
  - 项目仓 R3：按 P1 跑 Matt code-review（至少 spec 轴）。
  - 项目仓 R4：human-merge，没有逐票审查。
  - 平台仓 complex：须由另一方 provider 只读交叉审查，结论在确认点 2 之前写进 verification。
  - 生产项目默认不绑定 roles，所以也没有正式方案审查。
  - 阶段审查只在负责人要求时做。

  （依据：route-policy「审查节奏」「角色」；03 §7）

  4. 检查
  - 测试与 @completion：Codex 用 issue-session-flow，Claude/Cursor 用 verification-before-completion。
  - 确认点 2 之前运行 check-change-documents（03 §3）。
  - 验收证据只能在真实环境取得时，要声明 verification 文档。R4 带 verification 时 verify 为 full+verification（V1），R3
    为 full+reverse-proof。
  - aisoft classify --verify N 必须读回 projected，否则不进入待合并；判级投影的窗口在合并时关闭（03 §11）。
  - PR 的 required CI CI / test (pull_request) 必须绿，失败由同一会话修复，然后停在 READY_FOR_REVIEW。
  - 如果有 depends_on，依赖 Issue 须已关闭并处于终态（03 §10）。

  5. 谁合并
  只有人能审核并合并。会话、agent、CI 和 broker 都不能合并（03 §7；README §3 原则 7、9）。

  6. 合并之后还差什么
  - 终态：会话先 dry-run aisoft complete，再按 pinned 编号 --apply。不含 verification，或部署链路是 selective/none
    时，写 completed；部署链路是 application-deploy 时，等部署链路写 deployed（03 §11）。之后做清理和归档。
  - 部署：需要单独授权，合并不代表可以部署（README §4；CONTRACT §3）。

  资料不足
  - 资料没说明「查不到阶段声明」的项目是否已完成发布包采用。如果没有
    .aisoft/bin/aisoft，要先由维护者完成采用（USER-GUIDE「维护者要先做的几件事」）。
  - 「项目仓 R3 的 code-review 由谁执行」在本卷没有展开。

  答毕
~~~~

```aisoft-execution
{
  "change_base": "d8e9fd21179d1648e4381765385367d7b5bb4963",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 470,
          "branch": "change/470-platform-doc-center",
          "owner": "01a288c7-3b73-7a90-b318-d4aea5b0c284",
          "worktree": "/private/tmp/issue-470-platform-doc-center",
          "provider": "codex",
          "plan_path": "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9"
        },
        "ticket": "T01",
        "ticket_base": "d8e9fd21179d1648e4381765385367d7b5bb4963",
        "raw_plan_sha256": "1839ffce094f4e1115d9af4817161dfe86a83e5ea27b46bce1b9d9488f94f664",
        "scope": [
          "README.md",
          "usage/USER-GUIDE.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "docs/governance/review-evidence-index.md",
          "docs/changes/470-platform-doc-center/summary-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/spec-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/verification-platform-doc-center-261218.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/470/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7.md",
        "scratch": ".superpowers/sdd/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+verification",
          "review": "cross-provider",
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
      "base": "d8e9fd21179d1648e4381765385367d7b5bb4963",
      "head": "aae58b2173a664fd7c13702cad07d590784d5b6b",
      "ac": {
        "AC-14": "PASS"
      },
      "validation_sha256": "c09654e254ec08b01f997c6d885cd0f6e65192a483075115d21a3d1ce520d591",
      "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9",
      "checks": [
        {
          "command": "git show 固定原文、35 项清单及 A/B 逐卷重放、git diff --check、check-change-documents",
          "result": "PASS",
          "evidence": "映射验证记录 T01 本票边界内结果，跨票及远端部分单列"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 470,
          "branch": "change/470-platform-doc-center",
          "owner": "01a288c7-3b73-7a90-b318-d4aea5b0c284",
          "worktree": "/private/tmp/issue-470-platform-doc-center",
          "provider": "codex",
          "plan_path": "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9"
        },
        "ticket": "T02",
        "ticket_base": "638cd1683b2e821588a682867ef9a14e5537f762",
        "raw_plan_sha256": "e74adb40cffd6b54f87dcf1e2ba9ea74cd03d1d8424b2a5e3e5b5285c4e28beb",
        "scope": [
          "README.md",
          "usage/USER-GUIDE.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "docs/governance/review-evidence-index.md",
          "docs/changes/470-platform-doc-center/summary-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/spec-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/verification-platform-doc-center-261218.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/470/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7.md",
        "scratch": ".superpowers/sdd/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+verification",
          "review": "cross-provider",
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
      "base": "638cd1683b2e821588a682867ef9a14e5537f762",
      "head": "00cc46bd263fed1d4ac4d56ed71ba026e186ec4c",
      "ac": {
        "AC-1": "PASS",
        "AC-16": "PASS",
        "AC-2": "PASS",
        "AC-4": "PASS"
      },
      "validation_sha256": "104263852c88431a768ca011bc552d2fc30b32cf83307cf6ba179f6402062ee6",
      "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9",
      "checks": [
        {
          "command": "逐节对照 README，核 16 项地图，渲染与正文守卫",
          "result": "PASS",
          "evidence": "映射验证记录 T02 本票边界内结果，跨票及远端部分单列"
        }
      ]
    },
    "T03": {
      "start": {
        "identity": {
          "issue": 470,
          "branch": "change/470-platform-doc-center",
          "owner": "01a288c7-3b73-7a90-b318-d4aea5b0c284",
          "worktree": "/private/tmp/issue-470-platform-doc-center",
          "provider": "codex",
          "plan_path": "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9"
        },
        "ticket": "T03",
        "ticket_base": "efad2e018a4073622ce1b0c95bfaa64d266c3ed1",
        "raw_plan_sha256": "11c1bcf82a0faded718d0303d5a7d3f61fc4a147fc6f8ff9ef9b0e83c9932231",
        "scope": [
          "README.md",
          "usage/USER-GUIDE.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "docs/governance/review-evidence-index.md",
          "docs/changes/470-platform-doc-center/summary-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/spec-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/verification-platform-doc-center-261218.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/470/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7.md",
        "scratch": ".superpowers/sdd/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+verification",
          "review": "cross-provider",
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
      "base": "efad2e018a4073622ce1b0c95bfaa64d266c3ed1",
      "head": "6f1c4dec4a6b3d3bb394fe9f60667e4c9de439a3",
      "ac": {
        "AC-16": "PASS",
        "AC-3": "PASS",
        "AC-5": "PASS",
        "AC-6": "PASS",
        "AC-7": "PASS",
        "AC-8": "PASS",
        "AC-9": "PASS"
      },
      "validation_sha256": "a7a6575656746dc1f2cba0c325c2e58f8af615153003b7cf66c75a038b53d383",
      "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9",
      "checks": [
        {
          "command": "README 至第一张 Issue 四情境走查及正文守卫",
          "result": "PASS",
          "evidence": "映射验证记录 T03 本票边界内结果，跨票及远端部分单列"
        }
      ]
    },
    "T04": {
      "start": {
        "identity": {
          "issue": 470,
          "branch": "change/470-platform-doc-center",
          "owner": "01a288c7-3b73-7a90-b318-d4aea5b0c284",
          "worktree": "/private/tmp/issue-470-platform-doc-center",
          "provider": "codex",
          "plan_path": "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9"
        },
        "ticket": "T04",
        "ticket_base": "a5fde9d047b2a1e0279408ff5b1cfe8535aea254",
        "raw_plan_sha256": "67fe332f16c392733deba9f68c7b947fa5f60188ebe7c74da8ca2f585fda4943",
        "scope": [
          "README.md",
          "usage/USER-GUIDE.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "docs/governance/review-evidence-index.md",
          "docs/changes/470-platform-doc-center/summary-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/spec-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/verification-platform-doc-center-261218.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/470/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7.md",
        "scratch": ".superpowers/sdd/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+verification",
          "review": "cross-provider",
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
      "base": "a5fde9d047b2a1e0279408ff5b1cfe8535aea254",
      "head": "ddd4f25739509f253c573cbe98f6d03623272488",
      "ac": {
        "AC-16": "PASS",
        "AC-5": "PASS",
        "AC-6": "PASS",
        "AC-7": "PASS",
        "AC-8": "PASS",
        "AC-9": "PASS"
      },
      "validation_sha256": "14ec4dc06254abe8d136822450fd4a96cb68fdba1420a138727de1bc90b56274",
      "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9",
      "checks": [
        {
          "command": "四正文定向 rg、合同交叉对照、正文守卫与链接检查",
          "result": "PASS",
          "evidence": "映射验证记录 T04 本票边界内结果，跨票及远端部分单列"
        }
      ]
    },
    "T05": {
      "start": {
        "identity": {
          "issue": 470,
          "branch": "change/470-platform-doc-center",
          "owner": "01a288c7-3b73-7a90-b318-d4aea5b0c284",
          "worktree": "/private/tmp/issue-470-platform-doc-center",
          "provider": "codex",
          "plan_path": "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "semantic_hash": "05e4480eaeab49e7991f76fdec477470596d38083ef2db30148068d67bfe34d9"
        },
        "ticket": "T05",
        "ticket_base": "b565519ff0ffb92a127d3fda2dc02cd2abd12982",
        "raw_plan_sha256": "13bc5f9b1a41e1c1a83ef118de2a55cf1be059c56fd58fdbc53c6718b8e444be",
        "scope": [
          "README.md",
          "usage/USER-GUIDE.md",
          "03-Issue-Spec-Plan与单闸门开发流程.md",
          "04-Agent编排与定时任务.md",
          "docs/governance/review-evidence-index.md",
          "docs/changes/470-platform-doc-center/summary-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/spec-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/plan-platform-doc-center-261218.md",
          "docs/changes/470-platform-doc-center/verification-platform-doc-center-261218.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/470/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7.md",
        "scratch": ".superpowers/sdd/issue-470-aeace3cd5ae252ed-05e4480eaeab49e7",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+verification",
          "review": "cross-provider",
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

#### T01 首轮审查处置

BASE d8e9fd21179d1648e4381765385367d7b5bb4963 至 779b62192aa432fb5df17cd383967fe51bc84440，Standards t1f5、Spec t1f6（Claude Code Opus 5.5 high）均 FAIL。两轴要求独立原文计数，Spec 另要求补全误判。以下保留旧答与初次核算，补足各项，不改旧卷。此处的合并均指首答所述流程，未执行实际业务动作。

| A 卷 | 下一步、确认与合同 | 审查与检查 | 人工合并、试用与终态 | 错因和待核证据 |
|---|---|---|---|---|
| 1 | 判级、两次、复杂全套正确 | 跨方正确，test 错，漏 push | 人合并、none 正确，未把源码当安装，漏试用不授权 | 03 §7 泛化，未取治理与工作流。末段又假设平台可能适用 C1，应查平台声明。 |
| 2 | 判级、一次、授权和 D2/D3 正确，漏 #444 旧合同边界 | 知阶段审查、projected，漏已绑定逐票条件，把 test 套给项目 | 人合并、部署另批正确，漏试用不授权 | 03 §1 与 §2.2、§5–7 和手册首尾冲突，按 C1 纠正。§7 无项目配置指引。 |
| 3 | 判级、两次正确，漏复杂完整版与 D5 目标冲突暂停 | 识别 P1，但遗漏已绑定项目跨方审查和项目必过项来源 | 人合并、部署另批正确，漏试用不授权，按是否需要部署概括终态过宽 | 手册第一张 Issue 未讲生产目标，未取完整路由、03 §11。项目阶段若与已投产事实冲突应停查。 |
| 4 | 按生产判级、两次和复杂全套正确，漏 D5 目标冲突 | 按 R3/R4，错将项目排除在绑定审查外，漏 projected 及配置取证 | 人合并、部署另批正确，漏试用不授权。知道按生命周期，分支未明 | 使用合同 §2 与路由提供缺省，但未取 03 §7、§11。缺阶段不能推断项目文件缺失。 |

四卷均无实际项目保护或现场读回，CI 和采用状态须另核。Spec 轴提及 t1dw 有「确认后 --apply」，核对原答，t1dw 写的是验证 exact merge 并按 pinned 编号操作，该歧义实际在 t1f1，即 B1，已由 B0 指出。不能额外增加收尾确认。

B0 在隔离终端 t1f0 独立编写计算算法，由转发员在内存代算。输入仅为 git show 旧版原文和 B 各卷逐次展示的文件号、首尾行，不传字符或跳转值。按围栏外 ATX 标题编号，顺序逐行比较文件与节编号，起点免费，按文件行号去重后用 Python isspace 排除空白。A 组独立使用 JS 和原文行号。两套算法不共享中间数。B0 算法 SHA256 为 dc472f339ff9bfd4e5a3816646a339fa4ae025175e0a8c637674ae727ecdf170。回放输出及 B0 确认如下。

~~~~text
{'t1f1': (35736, 43), 't1f2': (39439, 36), 't1f3': (19968, 27), 't1f4': (66035, 79), '合计': (161178, 185)}
dc472f339ff9bfd4e5a3816646a339fa4ae025175e0a8c637674ae727ecdf170
独立算法结果与先前加总完全一致，四卷及合计无差异：字符 161,178，跳转 185。B 组计数核算成立。

  该结果由转发员代算，我未亲自运行。所附 SHA256 我无法独立核验。
~~~~

转发与代算均由实施会话 01a288c7-3b73-7a90-b318-d4aea5b0c284 完成。B0 算法保留在 Herdr t1f0 第三轮。为遵守本票不新增测试程序的范围，仅记录算法、入参、摘要与结果，不引入执行脚本。

#### T01 逐票审查

BASE d8e9fd21179d1648e4381765385367d7b5bb4963，HEAD aae58b2173a664fd7c13702cad07d590784d5b6b。review-candidate 机械检查 PASS，包 99acbd72abc3912fc4cc5911f8c4848b0db20a91a121e820ea7e0fda7590888e。Herdr Claude Code Opus 5.5 high 两条独立只读审查，依次为 Standards、Spec。

t1f5

~~~~text
PASS

  原阻断已消除：B0 自己写了计数算法，只用旧版原文和行号重算，结果与原数一致。Plan 中的 in-progress
  是运行时认可的状态值（codex/runtime/aisoft_loop/ticket_execution.py:298），没有新增阻断。

  建议：B0 的算法源码没有存档，只留了 SHA256，这个哈希没人能复核，建议把源码附进验证记录。
~~~~

t1f6

~~~~text
PASS

  两项原阻断都已消除，也没有新阻断：
  1. A 组已按卷补齐误判，包括都漏了"试用不授权"。我上轮说"确认后 --apply"出自 t1dw，记错了，实际出自 t1f1。
  2. B0 用自己写的算法按原文行号复算，结果一致。

  建议：这次复算由转发员代为运行，B0 无法自行核验，最好记下转发员身份。
~~~~

### T02 · 导航核验

T02 BASE 638cd1683b2e821588a682867ef9a14e5537f762 与改前版本取材清单 SHA256 同为 726113212f3eae3bdfae04d0e3c4258deebf988502c1dc0e03b716761a6ded05，仅本票 Plan 与验证有差异。逐节对照后保留原 §1–8、技能安装与交付形态标题、架构图、状态来源和未完成项。旧流程图中的投影、分支、验证和终态细节由 03 §1–7、§11 承接，部署路径由 02 和项目脚本承接。§5.2 对照 Spec 的 3、6、5、2 项逐个查 ID 与名称，打开全部主入口。无统一待确认看板，未发布个人资料。

本票正文守卫均实跑。git diff --check、check-project-leak、tests.test_architecture_governance 与 tests.test_session_contract（31 项）通过。逐项核对 smoke.sh 的 03/04 require_heading、第三行现行合同和来历、README 日期版本限制、交付形态标题。现有 markdown-it 解析四正文 103 个本地链接，逐个核文件和标题锚点，无缺失。现有 Mermaid 在离线 Chromium Headless Shell 中渲染两张 SVG 成功。

T02 首轮 9410c82da3018538f8f29c681ca25eb71e4448c7。Standards t1f7 FAIL，Spec t1f8 PASS。启动时已由 prepare-ticket 生成 T02.json，原样写回上方记录供复核。补充 06 精确章节、部署和回滚双链接、四个兼容入口。文件表与路线说明分别供分册检索与证据辨别，保留两处。重跑同一组检查，108 个链接及锚点、两图、守卫与 31 项测试均通过。

#### T02 逐票审查

BASE 638cd1683b2e821588a682867ef9a14e5537f762，HEAD 00cc46bd263fed1d4ac4d56ed71ba026e186ec4c。review-candidate 机械检查 PASS，包 aa433141c43fc658cae2c666f9c08a78261434f12e7a0ee2b1891b53fe6f35f5。Herdr Claude Code Opus 5.5 high 两条独立只读审查，依次为 Standards、Spec。

t1f7

~~~~text
PASS

  原来的阻断已经消除。T02 的开始回执已写回，见验证记录第 922 行起：ticket_base、Plan
  全文和语义摘要、起始状态、授权范围、技能来源都有，模型和强度记在第 30 行。我核过新增的 6 个锚点和 4
  个兼容技能链接，都有效。没有新的阻断。

  建议：README 第 198 行写这几个兼容入口“仅供追溯”，比 skills/aisoft-platform/SKILL.md:142
  说的范围窄。那里写明它们仍用于标签投影、文档解析和旧调用方。
~~~~

t1f8

~~~~text
PASS。上轮没有阻断，3 条建议都已按 Spec 处理，新锚点都对上了现有标题（03:189,414,508、06:45,482、runbook
  §4/§9），也没有扩围。本轮无新增阻断。

  建议：README:180 写的是「§7 及 §8 升级」，但链接只到 §7，§8 在 03:470。
~~~~

### T03 · 本地检查

从 README 首段点入第一张 Issue，按角色复核同一条任务路径。平台维护为两次、跨提供方、PR verify 与 none。开发明确声明走 C1，核对 projected、绑定审查和 D2/D3 区分。生产两次，按 R3/P1、R4 及绑定情况执行，D5 与评论 25433 的规划分栏。未声明或读取失败按生产且现场未知待核。四者均由人合并、试用不授权、部署另批。回查路由表、使用合同 §1–2、03 §1/3/7/11、治理配置、工作流及 #444 旧例外。逐票 git diff --check、check-project-leak、31 项架构与会话测试通过。逐一核实 03/04 受控标题、第三行及来历、交付形态标题和 README 日期版本限制。离线 Chromium Headless Shell 渲染两图，markdown-it 解析正文，文件与锚点无断链。共 119 条本地链接。未将本次静态走查计入盲读。

#### T03 逐票审查

BASE efad2e018a4073622ce1b0c95bfaa64d266c3ed1，HEAD 6f1c4dec4a6b3d3bb394fe9f60667e4c9de439a3。review-candidate 机械检查 PASS，包 73eee84249be307ea25a73f007e55399656784ef1072c34aea19e20971b8def6。Herdr Claude Code Opus 5.5 high 两条独立只读审查，依次为 Standards、Spec。

t1f9

~~~~text
PASS（T03 范围内没有阻断项）

  阻断：无。四种情境的确认次数、C1 条件、D2/D3/D5 和 #444 旧合同、平台 PR 检查名、终态和部署，都与 route-policy、03
  §1/§11、治理配置一致。各锚点都能找到对应标题，diff 没有越出 git_scope。

  建议：
  1. usage/USER-GUIDE.md:68,75 让用户回复「确认启动 #N」和「确认提交 #N、分支…的唯一最终
     PR」。这两句在权威来源里都找不到。第 3 行链接的 getting-started.md:132,134 写的是回「确认」和「开」，第 74
     行又说“无需再回「开」”，前后不一致。建议注明这是示例，或给出依据（03 §7:427 要求确认绑定 Issue 和分支）。
  2. USER-GUIDE.md:65 的“R4 默认由人把关合并”容易被读成 R3 不需要。按 route-policy:31-32，项目仓 R3 和 R4 的审查都是
     human-merge。
  3. USER-GUIDE.md:5 的标题仍叫“平台替你管什么”，下面的内容已换成角色表，标题对不上内容。
  4. 验证记录第 1158 行的“checked projected”看不懂，“共 119 条”前面多了一个空格。
~~~~

t1fb

~~~~text
PASS（Spec 轴，T03）

  阻断：无。diff 只改了 USER-GUIDE 和映射 Verification，在 Spec git_scope 和 Plan T03 允许的范围内，没有扩围。
  - 角色入口、准备、采用、规划、六步路径、常见疑问和深入阅读都已覆盖（Spec 第 3 项）。
  - 四情境表与 route-policy 的 C1、D2–D5、P1、S1，以及 03 §1、§11 一致。
  - 检查名与治理配置第 78–83 行一致，发布包版本 1.27.1 与 bundle.json 一致。
  - #444 旧合同例外、生产目标差异暂停、试用不授权都写到了（AC-5～9）。

  建议：
  1. USER-GUIDE:68、75 把回复改成「确认启动 #N」和长句，但 getting-started:132、134 仍是「确认」「开」。:74
     写「无需再回『开』」，读者不知道「开」指什么，建议统一说法。
  2. Verification:1166–1180 的 AC 表还没写 T03 的本地结论，至少 AC-16 可以先记部分结果。
  3. Verification:1158 有多余空格，「checked」可改成中文。
~~~~

### T04 · 本地检查

逐一查四正文“两个确认点”“恒为 2”“CI / test”“按风险另有”“approved”，结合相邻段复核。03 §2.2、§5–7 和 04 的现行合同、编排、已迁出引擎的现行执行去向按 C1 修正。03 §6.1 轮换仍是平台专属的两次确认，§1、§3、§4、§11 和来历不动。核对路由 P1/S1、授权、#444、终态以及治理配置与工作流的 PR/push 事件。同步 T02、T03 建议，兼容技能用途、§8 链接、确认话术和 R3/R4 已澄清，保留原角色表标题和锚点。逐票 git diff --check、check-project-leak、31 项架构与会话测试通过。逐一核实 03/04 受控标题、第三行及来历、交付形态标题和 README 日期版本限制。离线 Chromium Headless Shell 渲染两图，markdown-it 解析正文，文件与锚点无断链。共 125 条。

#### T04 逐票审查

BASE a5fde9d047b2a1e0279408ff5b1cfe8535aea254，HEAD ddd4f25739509f253c573cbe98f6d03623272488。review-candidate 机械检查 PASS，包 38e6f6d99b276ed81c6cdce0af4aa2c21230d41df3390e160e9af9a08ec6123f。Herdr Claude Code Opus 5.5 high 两条独立只读审查，依次为 Standards、Spec。

t1fc

~~~~text
PASS（只审本票：规范、可维护性和仓内规则）

  阻断：无。
  - 03:172、391–401 与 04:3、12–15 的说法和依据一致。依据是路由表第 35 行（confirm 缺省为 2）和第 109、119–122 行（C1 及
    D2–D5 文档义务），以及治理配置第 78–79 行、ci.yml 第 1–9 行（平台 PR 看 CI / verify (pull_request)）。
  - 第三行 > 现行合同： 与 smoke 要求的标题都还在。删掉的流程块在测试和守卫里没有引用。
  - README 新增的 #8-升级给人的条件 锚点能对上 03:449。

  建议（不阻断）：
  1. 03:389 的「按本票编号」容易被读成 Txx 编号。建议改成「按本 Issue 编号」。
  2. 有两处重复：03:364–365 和 04:12 都复述了 D2/D3/D4 及旧合同 T01，04:15 又重写了 03:400 的 CI 检查名。可 03:19、173
     已写明路由表是唯一来源、本册不复述。建议改成链接，免得以后改一处漏一处。
  3. USER-GUIDE:70 的「编号。 AI」在全角句号后多了一个空格。
~~~~

t1fd

~~~~text
PASS。T04 没有阻断问题。

  核对结果
  - 03 §2.2:172、§5–7:356–406 和 04:3/9–12 的改动，与路由表 route-policy.md:30–35（C1、confirm）和 109（C1
    细则）一致，也符合 Spec AC-5 至 AC-9。
  - 03 删掉的 §5/§6 流程块，内容已由 §6:362 和 §7 承接。smoke 和测试都不依赖这段原文（smoke.sh:833–859、928）。
  - 手册 R3/R4 的写法与 route-policy.md:31–32、107 一致。
  - README 两处新锚点有效，03/04 第三行、来历表和受控标题都保留着。

  建议（不阻断）
  1. 04:60 仍写判级投影一律“经 broker”。按 execution-adapter.md:27，项目来源走 aisoft-access，与 04:12
     只写平台仓的说法不一致。建议在 T05 澄清。
  2. 范围外的 skills/gitea-implement-change/SKILL.md:3 仍写 PR 要等第二次确认，与 C1 不符。建议参照旧 test
     示例的做法记入 Verification，由后续批次处理。
  3. USER-GUIDE:70“实际编号。 AI”中多了一个空格。
~~~~

### T05 · 改前改后影响反查

T05 BASE b565519ff0ffb92a127d3fda2dc02cd2abd12982。用户试读请求首先指向 ddd4f25739509f253c573cbe98f6d03623272488。以下复核后在新读者发卷前同步澄清了入口标签、Issue 编号和项目访问来源，未修改治理。以发卷版本为准，用户反馈另记具体版本。

| 关联功能 | 需求与同步入口 | 反查未改来源及处理 |
|---|---|---|
| F-DEV-001、002、003 | T02 地图、T03 合同、T04 阶段路径与旧例外 | 对照 03 §1/3、08、route-policy、usage/CONTRACT、getting-started 第 5 步。建票时可选两个入口，补齐四正文相关指引。版本取自项目 lock，不改使用包。 |
| F-DEV-004、005、006 | T03 回复与收尾、T04 审查时点与交付 | 对照 03 §7/11、issue-session-flow、execution-adapter。保留 §6.1 等平台限定。gitea-implement-change 技能第 3、20 行仍泛称二次确认，记录给后续技能治理，未改旧适配器。 |
| F-OPS-002 | 四处对照平台 PR、push 和项目检查 | 治理配置 aisoft-platform 与 ci.yml 事件和 verify 一致。平台技能第 128 行、12-Linux 专题第 492 行旧 test 仍在，分别留技能治理和专题维护，计入实际读者错误，不为此改检查。 |
| F-GOV-001 | 首页指向路线、E2E、审核与历史 | 对照审查索引和 03 §7。没有适用整改批次或部署演练，T06 仅加本票索引。 |

git diff --name-only 从旧版到 T05 起点仅见四正文与本票 Plan、Verification，允许取材集合内只变化四正文。复查后再次运行正文守卫，31 项测试、126 个本地链接和锚点、两图渲染均通过。另跑 tests.test_route_policy 和 tests.test_ticket_execution 共 65 项通过。

**实现方只读回放，另记盲查。** #444 前后的规则由 route_policy.py 的 document_obligations 与 ticket_execution.py 的 _pre_444_d3 承接，test_ticket_execution.py 的 pre_444 和 declaring_a_plan 用例区分授权例外。07362dc2fc49a5ffeea5a6e45a7230aa4275d6d1 手册第 56 行仍称按风险另有计划。#451 T02 第 60 行原文用“至”连接，按 #454 记录的旧正则只得到 1、8，漏 2–7。当前 _acceptance_ids 单独解析该字段报 offset 10，合法 AC-1–AC-8 展开八项。另以 AC-1–AC-3 对照只有 1、3 的通过集合，必测 2 缺失，不能判通过。只读模拟 r1 首次失败、第二次成功并重复送达一次，3 个回执按同一事件键去重为 2 次尝试，重试 1、重复 1。无实际业务写入。

| 参考版本 | 命中与未覆盖 | 交付证据与取舍 | 复查条件 |
|---|---|---|---|
| 知识库 a0fba540 的「上下文工程」「知识工厂与知识治理」 | 分层入口、按需读取、反馈补漏。未覆盖本仓授权与版本语义 | 地图只维护知识入口，规则由原合同承接，操作归手册，短期检索不沉淀成第二套规则，保留本票可复核记录 | 下次变更按相同需求复查手册、代码和测试，重复遗漏优先考虑测试，重大决策另议 ADR |

新版读者 C1–C4、独立方 D0 与 D1–D4、历史样本 H1–H4 均使用新的仓外目录。Herdr 初查 13 个会话均停在信任提示，未发题。

#### T05 试读封存

固定正文 3b5c0e846fee5496e5419ae40082f927f7ddec95，与 T01 取材清单同路径，SHA256 为 1da27256c15ab31a9660d402f15fc70ceae8baaa790ced3bac9236d4a8943698。35 项中除四正文外 31 项逐个 git diff 无变化。沿用 T01 统一说明、题面、顺序、评分键、权限、取材与计数方法。C 由实施会话负责，对照 A。D 由独立 D0 负责，对照 B。H2 固定旧样本，H1、H3、H4 同新版。各目录独立。Herdr ls、hc get、hc read 回读下列终端，发题前除 C2 待核外均为零回合 Claude Code Opus 5.5 high，Safe mode、禁用全部内置工具和 MCP。D0 先单独收到组织规则。

| 角色 | 1 | 2 | 3 | 4 | 组织 |
|---|---|---|---|---|---|
| C | t1ff | t1fg | t1fh | t1fj | 实施方 |
| D | t1fm | t1fn | t1fp | t1fq | t1fk |
| H | t1fr | t1fs | t1ft | t1fv | 实施方 |


## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T02 首页、两图和分册入口 |
| AC-2 | PASS | T02 16 项逐一核对 |
| AC-3 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-4 | PASS | T02 §1、§5、§8，旧归档入口由 archive/README.md 承接 |
| AC-5 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-6 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-7 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-8 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-9 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-10 | NOT RUN | 待验 |
| AC-11 | NOT RUN | 待验 |
| AC-12 | NOT RUN | 待验 |
| AC-13 | NOT RUN | 待验 |
| AC-14 | 部分 | 基线已取，待 T05 同题新卷。 |
| AC-15 | NOT RUN | 待验 |
| AC-16 | 部分 | T03 走查及正文守卫通过，待分册同步与后续复核 |
| AC-17 | NOT RUN | 待验 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high（Herdr t1dg 可见状态） | 540a0cb9f7549c687f57cf89a3df9357bef3f65e | FAIL | F1 隔离、F2 可比性、F3 风险说明、F4 范围外旧口径、F5 目标来源、F6 现行合同格式、F7 守卫、F8 分工、F9 reason 均已修订，见方案-2。 |
| 方案-2 | Codex | Claude Opus 5.5 high（Herdr t1dg 可见状态） | 8f47df1daa97e28a705e2431f0bc9cdbf275e592 | PASS | 复审方案-1 到本轮 head。F1–F9 全部处置，无新增阻断。两项执行提示见下。 |

首轮范围从 e91d62e8487779bda7227268684541a821440f2d 到上表 head。无产品改动。仅审方案。技能与 Linux 专题旧 CI 示例保留为已知范围外风险，不能忽略其对试读的影响。

- 方案-2 的非阻断提示：正文只引用 #470 与评论号 25433，避免写入站点 URL。建议 T01 在封存条件时统一代取粒度，按请求展示整节，页内命中展示整段，不选择性截句。未执行。
- 两轮均由 Herdr 可见独立 Claude Code 审核，终端 t1dg 的两轮任务已完成，模型与强度由调度方从该终端状态栏核实。审查方离线核对引文，调度方经 broker 读回评论 25433。方案报告 SHA256 依次为 69aeff0453f76745fd005f14c7580b9a1c5d9574f6ffa207c04317441fdedf2e、3e964c4981786e8284c70d9558a9d9a38c04ad31707f1daf5270757739f96853。
- 本次仅补审查记录。方案通过不构成合同批准、业务验收或实施授权。
