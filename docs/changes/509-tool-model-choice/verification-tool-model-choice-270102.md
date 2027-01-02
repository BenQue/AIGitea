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
status: pending
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 验证方案与证据边界

## 基线与范围

- 2027-01-02 14:27:28 上海时间，以原请求 `4aa9b02e6d71` 在 `admin/aisoft-platform` 创建 [#509](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509)，站点 ID 2131。写前 272 张，开放 15、关闭 257。写后 273 张，同题唯一。独立读回 open、仅 needs-analysis、无评论。标题及正文逐字一致，正文 SHA-256 为 `eca47e31c8ae45f41549422a7136b12d227c4c8fa3431317ea3975daae0ae6d0`。
- 首改前重新取回受保护主线，`change_base` 为 `e5ad64d937eb381461e9fccb6ff15fa16990c6f5`。禁止直推和强推，必需检查为 `CI / verify (pull_request)`。同名远端分支不存在，站点 236 个 PR 中无本票匹配。专树 `issue-509-tool-model-choice` 自该起点创建，认领时分支与归属一致，工作树干净。
- 仓外 R1 四稿按清单逐份核对，清单 SHA-256 为 `983429518d5024f9925c304b26a82d5101dc1830353bd080c02f0e8a4acd2069`。#502、#503 已有独立工作树，声明范围与本票分别重叠 5、12 项，整合前按实际版本再核。
- 本次合同与治理使用 Codex。派件与本次运行记录均为 `gpt-6.3-astra`、`max`。Matt v1.3.1 固定快照与技能目录摘要相符，按平台适配核对分诊、Spec 和 Plan。未启动 T01。
- 复用立项前的观察。主线使用包 1.37.0 与既有消费样本 1.27.1 均在参数解析处拒绝两个新工具。现有适配将 provider 计入执行身份，型号和档位的真实值由调用方另核。旧版拒绝结果只能作对照。
- 既有本机目录显示 Antigravity 和 Cursor 都列出 Gemini Neon。Kimi 原生 CLI 可按别名选型，本机配置有七个别名。Orca 对 Kimi 的启动选型查询曾返回 `capability_unsupported`。目录、配置与已装入口不能证明实际运行。临用须按当前能力读回。

## 合同落位

- 2027-01-02，`aisoft classify 509` 文档预检 OK，`resolve-route 509 --provider codex` 命中 R3、D4，八键无差异。证据查询最初无法识别原表头“所需证据”，按模板改为“证据”后读出 6 项 NOT RUN、3 项任务 pending。6 条 AC、任务正文与依赖、36 条精确路径均与 R1 一致。
- [判级评论 27321](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/509#issuecomment-27321) 已逐字读回。站点 `type/platform`、`complexity/complex` 经 `classify --verify 509` 读回 `projected`。先读回 `spec-drafting`，按 Ben 对本票 R1 的启动授权再读回 `approved`，Issue 仍开放且题文未变。确认点 2 尚未办理。

## 执行结果

**以下均为计划，NOT RUN。** 不用真实项目资料做模型试跑。获准后用相同非敏感小任务检查结果。对真实工具只记录必要标识、实际设置与结果，屏蔽私件、会话正文和凭据。

| 项 | 获准后的操作 | 可观察结果 |
|---|---|---|
| V1 同一工具换模型或档位 | 让同一任务在调用之间从 Cursor 的 Grok 切到允许的 GPT，再改受支持档位。用未写入平台源码的兼容新型号做目录变化对照 | 实值随选择变化。只观察切换边界，期间无产品改动。切换前后的任务、原始开工记录、分支 HEAD、工作区差异、写者及 PR 数保持不变。无需额外许可流程 |
| V2 指定工具、续办和交接 | 在同样允许 Gemini 的两个工具中指定 Antigravity 的 gemini-4-neon / high，原席续办。另组仅改变工具，检查新选择。试错工具、档位不符、无实值、旧席并写和合法接替 | 有效请求在目标工具执行，实值与当次请求一致。明确指定不被偏好覆盖。未证明或被禁用时写入为零，其他工具收件为零。后任须持有效归属，旧席不得复用原回执写入 |
| V3 Kimi | 先检查目标入口的选择、续办及读回能力。分别验证明确指定的原生成功样本和不支持、不可核、错档样本 | 拒绝项给出可操作原因，不自动改工具。合成成功和真实成功分列。缺真实正例时 AC-4 保持未完成 |
| V4 兼容和安全 | 历史回执恢复、下个任务、候选、旧 pin、旧权限拒绝、独立验收回避和新包隔离导出。新开发工具尝试充当未获准的核定方 | 旧记录原义可核。活动表和档位归档按原文匹配，技能实际可用。新工具无额外审核、验收、凭据或写库权限。错误归属、越界及资料未获准的场景拒绝 |
| V5 正式交付 | 确认点 2 前只核本地候选和交付流程的隔离样本。获准后分步核第一次 pushed_head、唯一 PR、必要的回填和第二次 pushed_head、最终远端 HEAD 与 CI。人工合并后另核主线 | 缺回执先对账，禁止盲目重复操作。以最终 SHA 对应的实际 CI 为准。普通模型切换不会触发此流程 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | V1 切换前后对照 |
| AC-2 | NOT RUN | V1、V2 实际入口和请求的对应关系 |
| AC-3 | NOT RUN | V2、V3 单写者与原始回执 |
| AC-4 | NOT RUN | V3 原生成功和拒绝分列 |
| AC-5 | NOT RUN | V2、V4 兼容、安全和权限拒绝 |
| AC-6 | NOT RUN | V4、V5 候选、正式交付和采用分阶段记录 |

## 部署验收

本票不授权安装、项目采用、升级或部署。后续记录按源码、本机安装、实际运行、项目锁定版和现场环境分列。旧项目不会因平台主线前进自动获得新能力。

## 遗留风险与未完成项

目标工具实跑、技能安装、产品测试、推送、PR 和 CI 均为 NOT RUN。现有交付入口丢失推送回执的问题由 #464 跟踪，本票不替代该修复。若本次正式交付无法读回，停在相应步骤并对账。独立审核和新批准流程都不作为本票换型条件。
