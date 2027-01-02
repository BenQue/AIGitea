---
issue: 509
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
reason: 扩展共享开发入口和执行选择，影响技能路由、恢复、权限边界和使用包。
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
depends_on: []
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 实施计划 R2

## 全局约束与接口

2027-01-02 按 Ben 决定简化本票。R1 见 `1f56c231cee069a18e10886eeb3f333dade049df`。旧 T01 自 `800e782a942e08b63cecc2119e6673b57e50e2e0` 开工后停写，未完成。T02、T03 未启动。原逐次实值、模型资格、缺证停写及 V1–V3 实跑要求已撤回，原任务图和验收计划由下列 R2 内容取代。保留原记录，不复用旧开工回执，不追记通过。

沿用整票首改前 `change_base` 和 36 条路径。保留五工具解释器及旧策略原件。新任务只依赖已落地的入口，不依赖撤回的实跑。原写者提交本地修约后，以 `prepare-ticket 509 T04 --provider codex` 单独登记实际起点。治理文件独立提交后立即停写，交总控，后续按原流程重读。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T04 | 用现有技能说明多模型选择与覆盖，更新项目指引和本地使用包摘要 | 无 | done |

## T04：统一日常选型和技能用法

- **交付/范围**：修订执行适配、会话技能、项目落点、项目指针与使用说明，按原机制同步本地使用包成员摘要。
- **blocked_by**：无
- **AC**：AC-1、AC-2、AC-3
- **接口/约束**：按 Spec R2 通过已有工具选型。保留原任务、身份、授权、资料边界、CI 与人工合并。不新建入口或验证系统，不改任何消费项目。
- **验证**：仅核对文件、引用、历史原件及实际改动路径，执行 `git diff --check` 和 `bash codex/tools/aisoft check-change-documents --issue 509 --evidence --repo "$PWD"`。按 Ben 决定不运行测试、调用模型或新增测试。
- **Expected**：技能和项目说明一致，工具与技能来源明确。原卡和旧记录可核，差异与合同格式无误，新摘要只追加。
- **停止条件**：越界、写者变化、安全边界不清或合同冲突按 03 §8 处理。治理提交后停写，不推送、开 PR、安装或部署。

## Expected touch points

本票四稿、execution-adapter、issue-session-flow、project-align、项目 AGENTS 模板、03、08、术语表、使用合同与用户指南、使用包清单。保留原 `git_scope`，不扩大路径。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T04 · 逐项对照默认与覆盖示例、缺少反馈和明确不支持的处理 |
| AC-2 | T04 · 对照既有 provider 映射、技能路径、卡和写者边界 |
| AC-3 | T04 · 核对四稿、开工原件、差异范围和本地使用包摘要 |

## 执行证据

<!-- execution-evidence:start -->
T04 从 `9271c956` 登记开工，原写者重读独立治理提交 `bb969f16` 后完成 R2 的三项静态核对。开工原件、范围和未执行项见[本票记录](verification-tool-model-choice-270102.md)。
<!-- execution-evidence:end -->

## 部署与回滚

本轮不部署。消费项目保留原锁定版本，若需更正，保留原件按项目流程另行处理。
