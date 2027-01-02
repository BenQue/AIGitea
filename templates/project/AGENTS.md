# AGENTS.md · <项目名>

<!-- 从 AISoftPlatform templates/project/ 复制后：替换全部 <占位符>，删除本注释。
     前两节是平台常驻指针，除更新事实外不要删改；「工具分工」是平台等价原则，原样保留；
     「项目事实」按项目如实填写。 -->

## 平台声明（常驻指针）

本仓库由 AISoft 平台治理。以本仓 `.aisoft/platform-usage.md` 和 `.aisoft/platform-usage.lock.json` 的 `bundle_version` 为准。平台更新不自动改变本仓合同。按需查 `aisoft-platform` 技能。

- 需求、缺陷与变更先建 Gitea Issue。以编号 N 绑定 `change/N-短描述`、`docs/changes/N-短描述/` 和唯一 PR（`Closes #N`）。summary 的 `documents` 映射 `<role>-<短描述>-<YYMMDD>.md`。纯数字旧名只维护已有对象。
- Gitea 与远端 Git 经本仓 `.aisoft/bin/aisoft-access` 或已登记的站点 broker，禁止绕过治理通道、拼接凭据、直推受保护 main 和强推。最终 PR 只由人合并，部署独立授权。

## 每 Issue 开发路径

`$triage #N` 后写 summary 并按证据判级。每个 Issue 交付 spec。small 限局部、可简单回退、可测且无强制风险的合同恢复或保持，写简版，`development` 不写 plan、批准后直接实现，`production`（含未声明）另出 plan、批准后执行 Txx。complex 用 `$to-spec #N` 写 spec、`$to-tickets #N` 出 plan，批准后查项目锁定版路由表，用所选工具对应的技能执行 Txx。

工具、模型和 effort 可逐项指定。本次点名的项优先，其余沿用已有选择，缺项才用默认。仅在明确要求时更新默认。主控优先选最高或次高能力模型，日常协调用次高档，关键决策用最高档。普通开发默认用常用开发模型和 High。没有分档时沿用原生设置。工具明确不支持时说明可选项，不擅自替换。反馈仅供参考，缺少反馈不阻塞。

Antigravity 和 Kimi 与 Codex 共用项目 `.agents/skills/`，按计划执行时显式指定 `implement`，完成前用 `issue-session-flow`。同一工具内换型或换档保留原任务、写者和回执，不改 Git 或路由卡，无需重领、额外许可、试跑、逐次取证、另开 Issue 或 PR。换写者按 `issue-session-flow` 交接。

按 `.aisoft/project.json` 或站点治理清单的 `change_control` 执行。

- `production`（默认）采用两次确认。complex 写完整版 spec。`approved` 启动实施，提交唯一最终 PR 前再确认 Issue 和分支。
- `development`（首次生产发布前）同目标按批次立项，按合同追加条目，不同功能和高风险重大变更单独立项。complex 无高风险用简版 spec，有则用完整版。只确认启动，本地验证通过、判级读回 `projected` 后直接推送本分支并开唯一 PR。

批准范围内自主实现、测试和修复 CI，不重复询问已定事项。合同冲突、扩围、破坏性迁移、安全决策、外部阻塞或同一根因连续失败三次等按合同暂停并交人决定。合并后按流程核对终态、检查文档、清理和归档。

## 工具分工

项目选用的工具共用同一平台合同。Claude Code 与 Codex 地位对等。工具与模型独立选择，显式指定优先。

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
- 选用工具与 required CI：<项目允许的开发工具>；<required status contexts>
- 访问来源：<项目自声明（`.aisoft/project.json`） | 站点加固访问>；保护规则证据：<采用 Issue 编号>
- 项目规则：<项目文档链接，如 docs/agents/、docs/adr/、编码规范>
