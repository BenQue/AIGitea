# AISoftPlatform 术语表

本表解释既有术语；权限、状态转换与验收规则以链接的合同为准。

| 术语 | 定义 | 合同来源 |
|---|---|---|
| Issue | 需求、缺陷或平台变更的唯一追踪主键 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| Change | 同一 Issue 的分支、语义文档、worktree 和唯一最终 PR 所组成的交付单元 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 语义文档 | summary 的 documents 映射所解析出的 summary、spec、plan、verification 等文档 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 路由合同 | 一条 Issue 怎么开发由确定性的表决定，不由模型自由决定；与执行引擎分离 | [ADR 0002](docs/adr/0002-deterministic-development-flow.md) |
| 路由表 | `aisoft-platform` 技能的 `references/route-policy.md`：判级结果到路由卡的唯一映射，只钉必用与禁用技能 | [路由表](skills/aisoft-platform/references/route-policy.md) |
| 路由卡 | summary front matter 的 `route:` 块（process、tier、effort、skills、method、verify、review、confirm），确认点 1 显示为「路由」行；人可覆盖并写 `override_reason` | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| process | 路由卡的开发路径：`awaiting-triage`、`small-direct`、`complex-development`、`complex-production` | [路由表](skills/aisoft-platform/references/route-policy.md) |
| tier / effort | 模型档位（standard、frontier、max）与推理强度（medium、high、max）；合同只写档位，型号按工具映射 | [双工具](08-双工具共存与实施.md) |
| `change_control` | 仓库的交付阶段：complex 变更在 `development` 与缺省 `production` 都要求 plan（#444），`development` 无高风险 flag 时用简版 spec；small 用简版 spec，只在 `production`（含未声明）要求 plan（#486）；所有 Issue 都有 spec。`development` 即首次生产发布前的开发阶段：批次 Issue、route 卡 `confirm: 1` | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 合成 T01 | #444 之前已批准、未声明 plan 的 development complex 旧合同把 spec 的全部验收标准当作一个 ticket `T01` 实现 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 确认点 1 / 确认点 2 | 两个人工确认：合同/启动确认（持久化 `approved`）与提交唯一最终 PR 前确认；都不授权合并或部署。开发阶段（`confirm: 1`）只有确认点 1，`approved` 同时授权 push 与唯一最终 PR | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 执行引擎 | 把路由卡执行到 PR 候选的程序；VM 上的版本已退出，今后只在 Mac 上分阶段重建，产出止于 PR 候选 | [ADR 0002](docs/adr/0002-deterministic-development-flow.md) |
| 角色绑定 | summary 顶层可选的 `roles` 为一张 Issue 指派出方案、审方案、实现、审代码四个角色。适用于开发阶段项目的开发类 Issue；已发布项目与日常运维默认不绑定，负责人明确指派时在合同中注明出处 | [路由表](skills/aisoft-platform/references/route-policy.md#角色可选) |
| 方案审查 | 绑定角色的 complex 在确认点 1 前由不同于出方案方的 provider 只读审查合同，最多两轮，未解决的发现由负责人在该点裁决；small 的审方案方填 `none` | [流程](03-Issue-Spec-Plan与单闸门开发流程.md#6-复杂变更路径) |
| 交接（换写者） | 交出方提交并停写；接手方核对分支、HEAD 与干净的工作树，用自己的会话 id 执行 `claim-worktree --takeover` 并读回 `taken-over`；此后只有接手方可写 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md#换写者交接) |
| 交叉审核 | 平台仓 complex 必做的独立代码审查，生产阶段逐票进行。已绑定时由 `roles.code_reviewer` 只读审实现方的候选 head；确认点 2 前取得结论，开发阶段绑定了审代码方时在开 PR 前完成；第 3 轮仍 FAIL 交负责人裁决 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md#7-最终-pr提交确认与-merge-policy) |
| 审查节奏 | 代码审查按仓库交付阶段与判级分三档：开发阶段只做阶段审查；生产 small 不逐票审；生产 complex 照旧：平台仓逐票交叉审查，项目仓按路由（R3 跑 `code-review`，R4 是 `human-merge`） | [路由表](skills/aisoft-platform/references/route-policy.md#审查节奏) |
| 阶段审查 | 开发阶段在规划阶段收口、负责人指定的里程碑与首次生产发布前，由另一方只读审查上次阶段审查以来 `main` 的累计 diff；切换到 `production` 之前必做 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md#阶段审查开发阶段) |
| 记录核对 | 逐票代码审查 PASS 之后只改 verification（平台仓另加审查证据索引本票一行）的提交，由同一审查会话核对只动记录、与原输出一致，不再算一轮 | [路由表](skills/aisoft-platform/references/route-policy.md#审查节奏) |
| 独立业务验收 | 可选能力：由独立的一方按冻结的判据验收同一份制品，负责人试用后签名决定。项目登记启用、票也声明 `acceptance` 才生效，和代码审查互不替代 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| 记录库 | 独立业务验收放在候选外的 Git 仓库，存批准、冻结判据的记录、结果、计数和本人决定，正式记录都由保管账户加封 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| 保管账户 | 负责写入并加封验收记录的独立账户，开发会话用不了 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| 正式 / 诊断 | 验收记录的来源级别 `formal` / `diagnostic`，和业务结论分开输出。诊断结论不能用来交验、放行合并或写终态 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| Controller | 已退出：VM 上加载合同、选择任务并管理远端交付状态的编排程序；现由会话按两个确认点执行 | [编排](04-Agent编排与定时任务.md) |
| Provider | 可承担出方案、审方案、实现或审代码的模型提供者。实现方由 `route_provider` 决定；审查独立性按 provider id 判定，另开会话不会改变该 id | [双工具](08-双工具共存与实施.md) |
| Frontier ticket | Ticket graph 中前置依赖均已完成、当前可执行的任务 Txx | [编排](04-Agent编排与定时任务.md) |
| approved | 合同与启动已获批准的 Issue 状态 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| AWAITING_PR_CONFIRMATION | 已备好最终 PR 候选、等待提交确认的持久状态 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| READY_FOR_REVIEW | 最终 PR 已完成要求的验证，等待人工审阅及合并的状态 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| source / local / CI / installed / live | 分别指源码、局部执行、持续集成、实际安装与现场运行的证据层次 | [总纲](README.md) |
| Matt snapshot | 按上游 release 固定 tag、commit、完整技能目录和 manifest 的快照 | [双工具](08-双工具共存与实施.md) |
| 现行合同 / 来历 | 分册体例：开头一段说本册现在管什么，文末一张表记哪个 Issue 在哪个合并里带来了什么 | [总纲](README.md) |
