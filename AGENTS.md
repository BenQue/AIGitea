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

- 依 ADR 0002 查[路由表](skills/aisoft-platform/references/route-policy.md)。大需求先 `grill-me`。`$triage #N` 后用 `$to-spec #N`。small 写简版 spec，开发阶段批准后直接实现，生产（含未声明阶段）再用 `$to-tickets #N` 出 plan，批准后按 Txx 执行。complex 写完整版 spec，用 `$to-tickets #N` 出 plan，批准后 Codex 用 `$implement #N Txx`，Claude/Cursor 用 `executing-plans`。
- Matt 适配用 `$aisoft-matt-workflow`。初始化见 `04` 和 `$setup-matt-pocock-skills`，tracker 选 `Other`，沿用 `templates/docs/agents/issue-tracker.md`、`templates/docs/agents/triage-labels.md`、`templates/docs/agents/domain.md`。
- `gitea-analyze-change`、`gitea-spec-plan`、`gitea-development-loop`、`gitea-implement-change` 仅作兼容。诊断、非生产部署和回滚规划用 `gitea-platform-ops`。

## Git、合并与部署

- 仅在认领的对应分支线性追加相关提交，整合 main 按 `06` §1.0。按合同验证范围、功能与安全。开发和交付不依赖模型互审，外部意见或独立 PR 安全审核由负责人另选。确认点 2 后复核范围与验证，经 broker 普通快进推送并开 PR。按 `03` §7 在同一 PR 按合并后状态更新本批路线图与 E2E 行。
- 禁止直推受保护 main、强推、静默安装或更新全局技能、未授权改 live 标签。保留 CI context、测试硬门、不可变制品和回滚能力。自动化止于 PR 候选，由人合并，按流程收尾。部署独立授权。
- AI 可参与开发和测试环境首次部署与回滚验收。生产只运行已验证、版本化、可回滚的确定性脚本。

## 治理文件

改 `AGENTS.md`、技能、Agent 行为、broker 合同或 CI/部署脚本须有 complex spec 明确授权。独立受控提交后停止，新会话重读再改 runtime。单票合同、授权和状态只入本票变更目录。

## 凭据与验证

不打印或提交 token、密码、`.env`、`auth.json` 或 Git 凭据。运维变更写明回滚并真实验证。改 shell 后跑 `bash codex/tests/smoke.sh`、`bash -n` 和 ShellCheck。未运行不得报通过。

## 目录

文档见 `README.md` §5，流程见 `03`，双工具见 `08`。`skills/` 是唯一技能源，`archive/` 只读。
