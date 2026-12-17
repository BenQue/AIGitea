---
issue: 466
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/466
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
depends_on: []
git_scope:
  - docs/changes/466-agents-guidance/summary-agents-guidance-261216.md
  - docs/changes/466-agents-guidance/spec-agents-guidance-261216.md
  - docs/changes/466-agents-guidance/plan-agents-guidance-261216.md
  - docs/changes/466-agents-guidance/verification-agents-guidance-261216.md
  - AGENTS.md
  - templates/project/AGENTS.md
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
branch: change/466-agents-guidance
created: 2026-12-16
updated: 2026-12-16
---

# #466 第一阶段 · 精简两份常驻指令

## 目标与原因

维护者希望模型在获批范围内按证据选择实现方式，普通失败自行排查，避免把完整流程套到 small。项目使用者需要看清本仓版本、阶段、授权和验证入口。平台根文件只管维护仓，项目模板只管采用它的项目。

2026-12-16 负责人在本票来源会话要求「先完成第一阶段的 spec 和 plan，然后交由 claude 进行审核（模型 Opus 5.5 xhigh）。最后把精简前后的 AGENTS.md 给我对比一下，确认后再实施。」据此绑定 Codex 出方案、Claude 审方案。依平台惯例拟由 Codex 实施、未参与实施的 Claude 审最终候选。xhigh 仅指定本次方案审核，不改实现路由。基线 `e8db3f706bddff3abbacf7d7d648795b52c534e9`。

当前仅授权建票、合同、审核与对比。确认点 1 以前不得应用候选。确认点 1 只启动本合同内的工作，确认点 2 前不推送或开 PR。人工合并、安装、项目采用和部署各自独立。

## 范围与非范围

- 仅在获批后按下文两段全文替换根指令和项目模板，保留现有测试。模板只改两节常驻指针，随同一 PR 追加使用发布包 patch 和本票交叉审查索引行。其余写入限本票四份映射文档。
- 不改技能、路由表、模型配置、判级、审批、审查节奏、git_scope 机制、工具、CI、运行时、CLAUDE.md、个人全局指令、已采用项目或部署。不开子 Issue。不承诺节省 token 或提高成功率。
- 两个围栏是待批准的原文，非本次会话指令。每段以首个标题为起点，保留末尾一个 LF，UTF-8。逐字比对，批准后如需调整实质内容先交负责人决定。

## 方案与决策

| 场景 | 候选处理 | 核对依据 |
|---|---|---|
| 只读与实际变更 | 只读评估不启动实施。变更走 Issue 与现有路由 | 03 §1、§2，ADR 0002 D1 |
| small 与 complex | small 不拆票。平台生产阶段 complex 完整版加计划。项目阶段差异单列 | route-policy 的 R1–R5、D1–D5、C1 和执行适配 |
| 自主排错 | 明确批准内自主修复，三次限同根因连续失败，独立的停止条件仍可立即触发 | 03 §8，工程原则，usage/CONTRACT.md §2 |
| 历史与目录 | 删除退出机制来历，详见 ADR 0002。删除根文件的目录枚举，文档导航入口见 README §5。保留技能源与只读归档说明。保留旧命名、适配器和初始化定位，避免为缩短文字而放松 smoke | ADR 0001 D9，04 §1，smoke.sh |
| Git、审查与部署 | 日常线性提交，整合 main 查 06 §1.0。另一方审平台 complex，人合并，部署另授权 | 03 §7，06 §1.0，08 §7 |
| 项目采用 | 前两节按 pin 替换。工具分工和项目事实整段不变 | usage/bundle.json，usage-bundle.py 的 extract_pointer 和 replace_pointer |

思路参考个人知识库词条《规则文件与技能》《工作流与自主 Agent 的取舍》《评估与受限自优化》，以及 [OpenAI 的模型提示指南](https://developers.openai.com/api/docs/guides/latest-model?site_locale=en)。用同一组情景核对规则，模型表现另需实测。平台合同优先。

## Acceptance criteria

- [ ] AC-1 两份文件分别逐字等于本页候选，均小于基线的 5103、5090 字节。根文件不超过 5120 字节。保留 8 个二级标题及现有 smoke 固定项，路由和分册指向可达。
- [ ] AC-2 用下列情景逐项对照现行合同，验证义务、人工确认和升级时机无变化。判级、路由、会话合同测试不改且通过。
- [ ] AC-3 模板仅前两节有 diff。隔离采用新包后两节与新指针一致，其余项目文字不变。旧 pin 仍可核对，指针篡改可检出。两端 CLAUDE.md 继续指向各自 AGENTS.md。
- [ ] AC-4 同 PR 仅追加一个 patch，发布历史及成员清单保持原样。核对新旧发布记录的成员摘要差异和导出结果。未发新版时包校验应失败，发版后通过。
- [ ] AC-5 治理提交独立且完成 STOP 与新会话交接。文档、全量单测、smoke、反向检查、判级投影读回和变更范围核对通过。在 verification 中分层记录，未执行项不报通过。
- [ ] AC-6 独立 Claude 先审本合同和候选全文，意见及处置呈负责人确认。实施后另审实际候选 HEAD，按 03 §7 完成记录核对和审查索引。后续确认与 CI 依原流程。

### 情景与预期

| 输入 | 必须保持的结果 |
|---|---|
| 只读评估或证据不足 | 评估不启动实施。判级不明的变更停在 awaiting-triage |
| 局部恢复型 small，无强制风险 | 简版 spec、无 plan，批准后按 spec 直接执行，必需验证不免除 |
| 平台治理变更 | 完整版、plan、两个确认点、独立治理提交与重读、另一方审查 |
| 开发阶段 complex 分无高风险及有高风险 | 分别简版及完整版，均须 plan。一次启动确认，完成验证、投影与已绑定的审查后才开 PR，阶段审查仍有效 |
| 两种不同原因的普通失败，或同一根因连续三次失败 | 前者在合同内排错，后者交人决定。新安全决策、扩围、验证不可靠等独立停止条件不等待三次 |
| 已批准、绿 CI 或已合并 | 均不得代人合并或推定部署授权，不得跳过凭据、保护分支和回滚要求 |

## 接口、数据与兼容性影响

新指针只随项目主动采用生效，未采用的项目仍按自身 pin。无锁项目用新版平台核对时 platform-pin 为 GAP，若仍用旧指针则 pointer-sections 也为 GAP。包成员和接口、数据、schema、外部操作权限不变。平台仓不新增路线图或现场 E2E 事项。

## 风险与回滚约束

压缩可能掩盖例外，故保留硬门并逐项核对。删除低频但已被检查的关键字会使 smoke 失败，本阶段不改测试。合并前停止交付即可。合并后如需回滚，另走受控变更恢复两份原文，追加恢复包并保持已发布版本不可变。项目侧自行决定采用。

## 未决问题

无技术决策待补。下列两份文字一并提交负责人确认。

## 候选 A · 平台维护仓

```markdown
# AGENTS.md · AISoftPlatform 平台维护层

改动前读 `README.md` 与相关分册。只读评估不启动实施。

## 边界

- 按 ADR 0001 交付标准流程、自定义技能、外部技能 pin 与五类内核代码。项目名及专属值限 D3。换成任一注册项目仍成立吗？否则退回项目仓或抽象出扩展点。应用变更走项目自己的分支和 PR。
- 本地 Gitea 与本机仓库为准，GitHub 只作镜像。Claude 与 Codex 对等、配置独立，新增提供者须兼容两端。

## Issue 与命名

以 Issue 为主键，绑定 exact `change/N-short-description`、工作树 `issue-N-short-description`、`docs/changes/N-short-description/` 与唯一最终 PR。summary 的 `documents` 映射 `<role>-<short-description>-<YYMMDD>.md`。
`change/N`、`docs/changes/N/` 和 `00-summary.md`、`01-spec.md`、`02-plan.md`、`03-verification.md` 仅维护已有对象。

## 判级与确认

- AI 按 `03` §2 判级。small 须恢复或保持合同、局部易回退且可验证。新增功能、功能性更改、schema/数据迁移、外部契约、认证/权限/安全、共享核心、跨模块、CI/制品/部署/回滚、Agent 或平台治理均为 complex。证据不足或冲突留在 `awaiting-triage`。
- 只确认两次，合同启动（`approved`）和提交唯一最终 PR 前。`triage/ready-for-agent` 不授权实施。
- 获批范围内自主实现并补充验证，普通失败（含 CI）自行排查修复。合同冲突、扩围、破坏性迁移、安全决策、外部阻塞或同一根因连续失败三次等按 `03` §8 暂停并交人决定。

## 开发编排

- 依 ADR 0002 查[路由表](skills/aisoft-platform/references/route-policy.md)。大需求先 `grill-me`。`$triage #N` 后用 `$to-spec #N`。small 写简版 spec，批准后直接实现。complex 写完整版 spec，用 `$to-tickets #N` 出 plan，批准后 Codex 用 `$implement #N Txx`，Claude/Cursor 用 `executing-plans`。
- Matt 适配用 `$aisoft-matt-workflow`。初始化见 `04` 和 `$setup-matt-pocock-skills`，tracker 选 `Other`，沿用 `templates/docs/agents/issue-tracker.md`、`templates/docs/agents/triage-labels.md`、`templates/docs/agents/domain.md`。
- `gitea-analyze-change`、`gitea-spec-plan`、`gitea-development-loop`、`gitea-implement-change` 仅作兼容。诊断、非生产部署和回滚规划用 `gitea-platform-ops`。

## Git、合并与部署

- 仅在认领的对应分支线性追加相关提交，整合 main 按 `06` §1.0。complex 候选须由未参与实现的另一方独立审查。确认点 2 后复核范围与验证，经 broker 普通快进推送并开 PR。按 `03` §7 在同一 PR 按合并后状态更新本批路线图与 E2E 行。
- 禁止直推受保护 main、强推、静默安装或更新全局技能、未授权改 live 标签。保留 CI context、测试硬门、不可变制品和回滚能力。自动化止于 PR 候选，由人合并，按流程收尾。部署独立授权。
- AI 可参与开发和测试环境首次部署与回滚验收。生产只运行已验证、版本化、可回滚的确定性脚本。

## 治理文件

改 `AGENTS.md`、技能、Agent 行为、broker 合同或 CI/部署脚本须有 complex spec 明确授权。独立受控提交后停止，新会话重读再改 runtime。单票合同、授权和状态只入本票变更目录。

## 凭据与验证

不打印或提交 token、密码、`.env`、`auth.json` 或 Git 凭据。运维变更写明回滚并真实验证。改 shell 后跑 `bash codex/tests/smoke.sh`、`bash -n` 和 ShellCheck。未运行不得报通过。

## 目录

文档见 `README.md` §5，流程见 `03`，双工具见 `08`。`skills/` 是唯一技能源，`archive/` 只读。
```

## 候选 B · 项目模板

```markdown
# AGENTS.md · <项目名>

<!-- 从 AISoftPlatform templates/project/ 复制后：替换全部 <占位符>，删除本注释。
     前两节是平台常驻指针，除更新事实外不要删改；「工具分工」是平台等价原则，原样保留；
     「项目事实」按项目如实填写。 -->

## 平台声明（常驻指针）

本仓库由 AISoft 平台治理。以本仓 `.aisoft/platform-usage.md` 和 `.aisoft/platform-usage.lock.json` 的 `bundle_version` 为准。平台更新不自动改变本仓合同。按需查 `aisoft-platform` 技能。

- 需求、缺陷与变更先建 Gitea Issue。以编号 N 绑定 `change/N-短描述`、`docs/changes/N-短描述/` 和唯一 PR（`Closes #N`）。summary 的 `documents` 映射 `<role>-<短描述>-<YYMMDD>.md`。纯数字旧名只维护已有对象。
- Gitea 与远端 Git 经本仓 `.aisoft/bin/aisoft-access` 或已登记的站点 broker，禁止绕过治理通道、拼接凭据、直推受保护 main 和强推。最终 PR 只由人合并，部署独立授权。

## 每 Issue 开发路径

`$triage #N` 后写 summary 并按证据判级。每个 Issue 交付 spec。small 限局部、可简单回退、可测且无强制风险的合同恢复或保持，写简版、不写 plan，批准后直接实现。complex 用 `$to-spec #N` 写 spec、`$to-tickets #N` 出 plan，批准后按路由执行 Txx（Codex 用 `$implement #N Txx`，Claude/Cursor 用 `executing-plans`）。

按 `.aisoft/project.json` 或站点治理清单的 `change_control` 执行。

- `production`（默认）采用两次确认。complex 写完整版 spec。`approved` 启动实施，提交唯一最终 PR 前再确认 Issue 和分支。
- `development`（首次生产发布前）同目标按批次立项，按合同追加条目，不同功能和高风险重大变更单独立项。complex 无高风险用简版 spec，有则用完整版。只确认启动，本地验证通过、判级读回 `projected` 并完成所绑定的审查后直接推送本分支并开唯一 PR。

批准范围内自主实现、测试和修复 CI，不重复询问已定事项。合同冲突、扩围、破坏性迁移、安全决策、外部阻塞或同一根因连续失败三次等按合同暂停并交人决定。合并后按流程核对终态、检查文档、清理和归档。

## 工具分工

Claude Code 与 Codex 共用同一平台合同，能力等价、可互换、不分主辅；两个模型互相取长补短、目标一致，
都不各自发明流程。

## 项目事实（按项目填写）

本节固定为下列条目、不超过 2 KB（`aisoft project-check` 的 `agents-budget` 超出时提示）；其余项目规则写进项目文档，
在「项目规则」条目链接，不在本文件展开。

- 技术栈：<语言/框架/数据库>
- 安装：`<命令>` · 测试：`<命令>` · 构建：`<命令>` · 迁移：`<命令>`
- 健康端点：`<路径>`（返回内容含精确 release SHA）
- **交付形态（由本项目的 delivery profile 与本文件声明和实现，平台不强制统一）**：
  <Linux 容器化 | Linux 原生 | Windows | 其它>；
  流程不变量对所有形态一致：不可变制品、测试与生产同字节晋级、部署前备份、健康检查、
  可回滚、生产 script-only。
- 部署方案位置：<项目内 docs/ 或脚本目录路径>（部署步骤、脚本、参数与环境差异都在此声明与实现；
  平台只给环境级原则，不是部署步骤事实源）
- 发布 producer：`release_producer: <local 或 github>`（一个项目只能一种；local = 本机以钉版本 SDK 容器
  构建并本地测试，github = GitHub Actions 构建候选，适用条件见 onboarding-runbook §4.5）
- 发布传输：`transport: <github-release 或 offline-bundle 或 其它>`（已测试发布包进入公司的介质；
  公司侧只核验校验和与 release SHA 并独立授权部署，GitHub 不进入公司信任链）
- 禁改边界：<受保护路径/数据/配置，如 migrations 历史、.env、生产脚本>
- 选用工具与 required CI：<Claude / Codex / Cursor>；<required status contexts>
- 访问来源：<项目自声明（`.aisoft/project.json`） | 站点加固访问>；保护规则证据：<采用 Issue 编号>
- 项目规则：<项目文档链接，如 docs/agents/、docs/adr/、编码规范>
```
