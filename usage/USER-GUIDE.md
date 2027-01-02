# AISoft 平台 · 新用户使用手册

已接入项目、准备交第一张需求，直接看[第一张 Issue 怎么走](#第一张-issue-怎么走)。刚开始接入，可以在 AI 工具里说「带我上手 AISoft 平台」，让它按[上手指南](../skills/aisoft-platform/references/getting-started.md)逐步核对。

## 平台替你管什么

AI 负责按证据判级、整理合同、实现和验证。你可以按自己的角色找到要核对的事项。

| 你的角色 | 从哪里开始 | 什么时候需要你 |
|---|---|---|
| 负责人 | [新项目先规划](#新项目先规划) | 写清交付目标和验收标准，按阶段确认，决定是否合并 |
| 开发者 | [准备工具](#准备开发工具) | 提交 Issue，核对 AI 判级、合同范围和测试证据 |
| 维护者 | [接入项目](#维护者要先做的几件事) | 核对凭据、分支保护、采用版本和实际检查项 |
| 验证与运维 | [第一张 Issue 怎么走](#第一张-issue-怎么走) | 核对固定提交，核对 CI、终态与部署授权 |

- **远端访问走同一个 typed 操作引擎**：AI 不拼 token、不传 URL。新项目默认用项目自己的非管理员凭据，由本机 Git 凭据助手提供；需要「AI 拿不到凭据」这层隔离的项目，可以选用平台站点加固访问，即本机安装的 host-access broker。

## 准备开发工具

| 开发工具 | 登录 | 项目技能目录 | 技能包来源 |
|---|---|---|---|
| Claude Code | 运行 `claude` 按提示登录 | `.claude/skills/` | Matt 用平台 marketplace 插件，superpowers 用官方市场 |
| Codex | 运行 `codex` 按提示登录 | `.agents/skills/` | Matt 随项目提供，superpowers 用官方市场 |
| Cursor | 运行 `cursor-agent login` | `.cursor/skills/` 与 `.cursor/rules/` | Matt 和 superpowers 随项目提供 |
| Antigravity、Kimi | 各用自己的登录方式 | 共用项目的 `.agents/skills/` | 复用项目已有的 Matt 和平台技能 |

平台技能随项目提供。Antigravity 和 Kimi 可直接使用项目中的 `.agents/skills/implement/SKILL.md` 和 `.agents/skills/issue-session-flow/SKILL.md`。在已获准按计划实施的项目中，把 N 和 Txx 换成实际编号，明确告诉工具“请用项目技能 implement 执行 #N Txx，完成前用 issue-session-flow 核验”。无需另装品牌专用技能。

### 按任务选择工具、模型和推理强度

在派单或当前会话中直接说出想改的项。只改点名的项，其余沿用已有选择，缺项才取默认。明确要求更新默认时才长期调整。

| 你可以这样说 | 效果 |
|---|---|
| 这次新任务用 Antigravity，模型选 Gemini Neon，effort 用 High。 | 同时指定三项，只对本次任务生效 |
| 本次在 Cursor 里只把模型换成 Grok。 | 保留已有推理强度，也可指定 Cursor 提供的其他模型 |
| 本次只把 effort 改为 High。 | 保留原工具和模型 |
| 这次新任务用 Kimi。 | 在 Kimi 原生入口选型，无需转到其他工具 |

主控优先选最高或次高能力模型，日常协调用次高档，关键决策用最高档。普通开发默认用常用开发模型和 High。没有分档时沿用原生设置。工具明确不支持时会说明可选项，不擅自替换。有反馈可供参考，缺少反馈不影响继续工作。

同一工具内换型或换档，原任务和写者不变，不改 Git 或路由卡，无需重领、另行审批、试跑、逐次取证、新建 Issue 或 PR。更换写者按既有流程交接。

## 维护者要先做的几件事

这些需要管理员权限，如果你不是维护者，请找维护者完成。采用平台**不需要在平台仓登记你的项目**。

1. 在本地 Gitea 准备仓库：`main` 受保护（禁止直推与强推、合并只许人、启用 required CI），并给项目建一个非管理员的 Write 身份。PAT scope 至少要有 `read:user`、`write:issue`、`write:repository`。用管理员会话读回保护规则，把结果写进项目的采用 Issue。
2. 把平台使用发布包采用进项目，选上你用的工具，并写好 `.aisoft/project.json`。
3. 可选：项目需要站点加固访问时，在你的 Mac 和 OrbStack VM 上安装 host-access broker，并经平台仓 Issue 登记项目。

你自己要做一件事：在终端里把项目身份配进 Git 凭据助手。AI 不代填 token。

完成的标志：在项目目录里运行 `.aisoft/bin/aisoft project-check`，没有 `GAP:` 行，依赖保护规则的检查显示 `MANUAL` 并指向采用 Issue；然后让 AI 帮你读回一次外部技能包版本。

## 新项目先规划

完成发布包采用后，如果项目还没有可维护实现，先显式启动 Matt `grill-me`，从已有想法或需求材料整理项目简报、
路线图和当前阶段。已有回答直接沿用：**当前阶段详细，下一阶段有轮廓，远期保留方向**。

| 所用工具 | 在项目会话中显式启动 |
|---|---|
| Claude Code | 指定插件技能：`请使用 mattpocock-skills:grill-me，按平台滚动阶段规划方法梳理这个新项目。` |
| Codex | 输入：`$grill-me 按平台滚动阶段规划方法梳理这个新项目，沿用已有材料。` |
| Cursor | 指定项目技能：`请使用项目 .cursor/skills/grill-me/SKILL.md，按平台滚动阶段规划方法梳理这个新项目。` |
| Antigravity、Kimi | `请使用项目 .agents/skills/grill-me/SKILL.md，按平台滚动阶段规划方法梳理这个新项目。` |

规划入口登记在项目 AGENTS 的「项目规则」，建议为 `docs/planning/README.md`；小项目可把三份资料合成一个文件。
资料由规划 Issue 写入，多 Issue 阶段的实现会话只链接它；只有一张 Issue 时由该 Issue 兼任。
详细方法与最小模板见 [滚动阶段规划](../skills/aisoft-platform/references/greenfield-planning.md)。已有代码继续走项目对齐或增量 Issue。
尚未采用时先整理本地笔记，再完成接入；每张 Issue 仍须有合同，确认次数按交付阶段确定。规划中的“当前阶段”不决定交付权限。

## 第一张 Issue 怎么走

**1. 提需求，写出能检查的结果。** 例如「导出列表时保留当前筛选条件。选中一个仓库后，导出行数应与该仓库结果数一致」。创建 Issue 时带上 `needs-analysis`，走 triage 入口则选 `triage/needs-triage`。在对应仓库让 AI 执行 `$triage #N`。先看它判定的影响、风险、复杂度与路由卡。材料不足或冲突时停在 `awaiting-triage`，补清再判。

**2. 核对采用版本与交付阶段。** 项目先查 `.aisoft/platform-usage.lock.json` 的 `bundle_version`，读项目随包的 `.aisoft/platform-usage.md`。平台最新源码不会替项目升级。有 `.aisoft/project.json` 时从它读 `change_control`，否则查治理配置中的本仓条目。对照下表选择一行。

| 情境 | 人确认几次 | complex 合同与验证 |
|---|---|---|
| 维护平台仓 | 两次，启动、提交 PR | 完整 Spec + Plan，按风险验证行为、权限和功能反例 |
| 首次投产前，明确 `development` | 一次，只确认启动（C1） | 普通 D3 简版 Spec，高风险 D2 完整 Spec，两者都要 Plan 和测试 |
| 已投产项目 `production` | 两次，启动、提交 PR | 完整 Spec + Plan，高风险另做反证 |
| 未声明或读取失败 | 按生产，两次 | 同生产。先查实际合同、分支保护、工作流和部署生命周期，未知项标待核，不能套用 C1 |

**3. 看合同，再回复「确认」。** 例如「确认启动 #N」，把 N 换成实际编号。AI 把摘要与文档映射写进 summary。每张 Issue 都有 Spec，列目标、范围、可测验收和 `git_scope`。按上表核对复杂需求的 Plan。small 用简版 Spec，开发阶段（D5）免 Plan，生产或未声明阶段（D6）要 Plan，一张 Ticket 就够。声明的文档不能省略。涉及现场观测、部署或迁移时，核对 verification。无需安排模型互审。确认前检查 `aisoft classify N` 的文档预检为 OK。确认后写入 `approved`，AI 复核后才动手。仅有 `triage/ready-for-agent` 不够。

> **生产的小改动也要 Plan**　#470 评论 25433 记录的生产目标是每个独立问题单独立 Issue，先批准 Spec 和 Plan 才开发。#486 起路由表 D6 按此执行，生产 small 也要 Plan。项目以自己采用的发布包为准，升级前仍按旧包。若实际要求与采用合同冲突，暂停并交负责人裁决，不能擅自开工。

**4. 核验候选，按第 2 步决定是否再回复。** AI 在同一分支实现、测试并修复，完成本地验证、文档检查，读回 `aisoft classify --verify N` 为 `projected`。列出未运行项和剩余风险。开发与提交不要求外部模型。负责人可独立安排第三方意见或 PR 安全审核。

- **一次确认**时，`approved` 同时授权本 Issue 的确切分支 push 和唯一最终 PR。以上条件满足后 AI 直接提 PR 并通知你，无需再回「开」。
- **两次确认**时，AI 停在 `AWAITING_PR_CONFIRMATION`。确认候选符合合同后，在明确绑定 Issue 和分支的对话中回「开」，例如「确认提交 #N、分支 change/N-short-description 的唯一最终 PR」，以实际编号与分支为准。此后才可推送、提 PR。

**5. 等最终提交的必需检查全绿，由人审核合并。** PR 写 `Closes #N`。检查失败由原会话在合同内修复并重验，变更提交后重新核对验证结果与 CI。依赖满足、进入 `READY_FOR_REVIEW` 后仍由人决定合并。人工合并单独计算，用户试用和验收反馈不授予提交、合并或部署权限。

- 平台仓按[治理配置](../codex/config/gitea-governance.json)和[工作流](../.gitea/workflows/ci.yml)检查 `CI / verify (pull_request)`。合并后主线的 `CI / verify (push)` 不能替代它。技能和 Linux 专题里旧的 test 示例不适用于平台。
- 项目查自己受保护分支的必需项和工作流，不沿用平台检查名。只有配置、缺服务端读回时，现场状态仍待核。

**6. 合并后读回，再收尾。** AI 核实实际合并提交及 Issue 关闭，先看终态计划，核准目标后用计划给出的固定编号执行，再做文档检查、清理与归档，无需另一次人工确认。平台仓 `deployment_lifecycle: none`，收尾到 `completed`。项目仅在 `required_docs` 含 `verification` 且生命周期为 `application-deploy` 时等待部署链路验证成功写 `deployed`，其余按计划到 `completed`，已部署的不降级。源码合并或完成标签不能证明安装、项目采用或部署。部署始终单独授权。

### 常见疑问

- **旧合同没有 Plan 能接着做吗？** 只有两种可以。#444 之前已批准且 summary 的 `required_docs` 未声明 Plan 的 D3 旧合同可沿用合成 `T01`，按 Spec 验收。已批准且同样未声明 Plan 的生产 small 旧合同按 Spec 直接做。已声明就必须交付。新 D3、新 D6 和所有 D2 缺 Plan 都要停。
- **开发阶段能把几件事写在一起吗？** 同一功能或一组相关改动可合成一张批次 Issue，逐项写验收。独立功能和重大变更分开。首次投产前须合入切换阶段的专门 Issue。
- **试用时发现新需求怎么办？** 把复现条件和预期结果反馈给原会话。合同内缺陷由它修复，扩围或权限冲突先停下，独立需求另立 Issue。

## 想深入时读什么

- [平台使用合同](CONTRACT.md) §1–2 解释采用与流程，项目内以锁定版本为准。
- [路由表](../skills/aisoft-platform/references/route-policy.md)列出文档义务、角色与交付要求。
- [03](../03-Issue-Spec-Plan与单闸门开发流程.md) §1、§7、§11 说明交付阶段、PR 和终态。[08 的日常选型](../08-双工具共存与实施.md#日常选型)说明任务偏好与路由卡档位的区别。
