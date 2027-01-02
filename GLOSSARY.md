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
| tier / effort | 八键路由卡中的能力档位（standard、frontier、max）与推理强度（medium、high、max），用于合同和历史核对。工具侧选型不回写这两项 | [双工具](08-双工具共存与实施.md) |
| `change_control` | 仓库的交付阶段：complex 变更在 `development` 与缺省 `production` 都要求 plan（#444），`development` 无高风险 flag 时用简版 spec；small 用简版 spec，只在 `production`（含未声明）要求 plan（#486）；所有 Issue 都有 spec。`development` 即首次生产发布前的开发阶段：批次 Issue、route 卡 `confirm: 1` | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 合成 T01 | #444 之前已批准、未声明 plan 的 development complex 旧合同把 spec 的全部验收标准当作一个 ticket `T01` 实现 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 确认点 1 / 确认点 2 | 两个人工确认：合同/启动确认（持久化 `approved`）与提交唯一最终 PR 前确认；都不授权合并或部署。开发阶段（`confirm: 1`）只有确认点 1，`approved` 同时授权 push 与唯一最终 PR | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| 执行引擎 | 把路由卡执行到 PR 候选的程序；VM 上的版本已退出，今后只在 Mac 上分阶段重建，产出止于 PR 候选 | [ADR 0002](docs/adr/0002-deterministic-development-flow.md) |
| 角色绑定 | 可按任务指定 `planner` 和 `implementer`。缺省时按 `route_provider` 执行，不要求审核人 | [路由表](skills/aisoft-platform/references/route-policy.md#角色可选) |
| 交接（换写者） | 交出方提交并停写；接手方核对分支、HEAD 与干净的工作树，用自己的会话 id 执行 `claim-worktree --takeover` 并读回 `taken-over`；此后只有接手方可写 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md#换写者交接) |
| 候选验证 | 在固定版本核对范围、功能、实际安全检查和待处理风险。模型意见只能作为补充 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md#7-最终-pr提交确认与-merge-policy) |
| 独立业务验收 | 可选能力：由独立的一方按冻结的判据验收同一份制品，负责人试用后签名决定。项目登记启用、票也声明 `acceptance` 才生效 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| 记录库 | 独立业务验收放在候选外的 Git 仓库，存批准、冻结判据的记录、结果、计数和本人决定，正式记录都由保管账户加封 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| 保管账户 | 负责写入并加封验收记录的独立账户，开发会话用不了 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| 正式 / 诊断 | 验收记录的来源级别 `formal` / `diagnostic`，和业务结论分开输出。诊断结论不能用来交验、放行合并或写终态 | [约定](skills/aisoft-platform/references/independent-acceptance.md) |
| Controller | 已退出：VM 上加载合同、选择任务并管理远端交付状态的编排程序；现由会话按两个确认点执行 | [编排](04-Agent编排与定时任务.md) |
| Provider | 开发路由中由 `route_provider` 指定的执行工具，同一工具可提供多个模型 | [路由表](skills/aisoft-platform/references/route-policy.md#provider-映射) |
| 模型与原生推理档位 | 选定工具中的具体型号及其推理强度。按项优先取本次指定，其次沿用已有选择，缺项采用默认。无分档时沿用原生设置 | [日常选型](08-双工具共存与实施.md#日常选型) |
| 工具反馈 | 工具提供的当前选型信息，仅供参考。缺少反馈不阻塞工作 | [本次选择与默认值](skills/aisoft-platform/references/execution-adapter.md#本次选择与默认值) |
| Frontier ticket | Ticket graph 中前置依赖均已完成、当前可执行的任务 Txx | [编排](04-Agent编排与定时任务.md) |
| approved | 合同与启动已获批准的 Issue 状态 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| AWAITING_PR_CONFIRMATION | 已备好最终 PR 候选、等待提交确认的持久状态 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| READY_FOR_REVIEW | 最终 PR 已完成要求的验证，等待人工审阅及合并的状态 | [流程](03-Issue-Spec-Plan与单闸门开发流程.md) |
| source / local / CI / installed / live | 分别指源码、局部执行、持续集成、实际安装与现场运行的证据层次 | [总纲](README.md) |
| Matt snapshot | 按上游 release 固定 tag、commit、完整技能目录和 manifest 的快照 | [双工具](08-双工具共存与实施.md) |
| 现行合同 / 来历 | 分册体例：开头一段说本册现在管什么，文末一张表记哪个 Issue 在哪个合并里带来了什么 | [总纲](README.md) |
