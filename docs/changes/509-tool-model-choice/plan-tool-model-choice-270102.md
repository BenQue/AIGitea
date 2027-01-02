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

# #509 实施计划 R1

## 全局约束与接口

一张平台票，一条分支，三项内部任务。先由 Codex 在已认领的专树提交合同和治理改动，停写后由原总控安排全新 Codex 会话接管。不得修改消费项目。模型切换不能引出另一张票、另一条分支或另一个 PR。

1. 正式落位时重核 #509、受保护 main、单一分支和映射、在途重叠及唯一写者。按真实合同投影前核判级和文档。确认点 1 决定本票合同和接入写者。启动前保留首改前起点，不预填开工回执。
2. 获准后先把治理文字、技能入口和相应模板的变更独立提交，原写者停写。新会话按已批准安排核交接、逐件重读后接管。适配新的工具映射与解释器，按 #482 保留旧档案并追加新归档。核新表、解释器和回执相容后再按流程登记 T01。若新表未生效前无法合法登记，先解决本票过渡安排，不假报身份。
3. 工具发现、当前选择、实际值比对复用同一套逻辑。遵守原项目权限与单写者约束。运行结果按版本复用。开发只跑直接关联的快速检查，阶段末集中回归。真实工具只在有对应授权时用新造的非敏感材料。未获准的层次保持 NOT RUN。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 同一任务换型和换档，打通指定 Antigravity，保留续办与单写者交接 | 无 | in-progress |
| T02 | Kimi 原生选型、实际值核对及不支持时明确拒绝 | T01 | pending |
| T03 | 旧票兼容、使用包和受控交付路径 | T01, T02 | pending |

## T01：先把一次换型做通

- **交付/范围**：沿用现有工具选择和任务入口。接通 Antigravity 选型与实值反馈，覆盖 Cursor 同工具多模型及同型号多工具。记录发生变化的实际选择，不重写原开工记录。
- **blocked_by**：无
- **AC**：AC-1、AC-2、AC-3、AC-5
- **接口/约束**：工具不变时选择属于本次运行。更换写者按原合同交接。核定人资格独立于工具可用性。禁止隐藏重派和错误回退。
- **验证**：运行 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_route_policy tests.test_ticket_execution tests.test_independent_acceptance`。按验证稿 V1、V2 对照同一任务前后的写者、实值与 Git 状态，保留拒绝的第一原因。
- **Expected**：同一任务两次切换均不产生仓库写入、重领或额外审批。工具选择、档位和执行事实一致。独立验收权不扩大。
- **停止条件**：命中旧票冲突、任务身份漂移、工具不可精确选择、权限或送材边界不清时停止受影响动作，保留旧任务。

## T02：Kimi 独立选型

- **交付/范围**：核实本机原生启动和续办能力，复用 T01 的项目许可和实值校验。对不支持的选型给出可理解的错误。
- **blocked_by**：T01
- **AC**：AC-3、AC-4
- **接口/约束**：不得给不支持指定型号的上层入口强传选项。用户可以明确选用可核实的原生入口。不得读取或回传凭据，不修改工具全局默认值。
- **验证**：运行 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_ticket_execution`。按 V3 对照原生指定、续办实值和不支持的请求。确认未向其他工具投递。
- **Expected**：同一获准组合可选择且能实核。不支持或失配时只拒绝本组合，保留 T01 结果。不能用失败示例替代成功依据。
- **停止条件**：原生入口不能证明实值时单列该缺口。不扩权、不自动转派。若必须分期发布，先由 Ben 裁定交付范围。

## T03：交付和兼容

- **交付/范围**：归档策略、验证旧票和新旧使用包。准备本票唯一候选，复用原有受控推送和 PR 流程。新工具的选择不会影响报告中原任务身份。
- **blocked_by**：T01, T02
- **AC**：AC-5、AC-6
- **接口/约束**：不修改旧发布物与消费者 pin，不直接合并或部署。正式推送、PR 和后续动作按确认点办理。
- **验证**：运行 `git diff --check`、`bash -n codex/tests/test-usage-bundle.sh`、`shellcheck codex/tests/test-usage-bundle.sh`、`bash -n codex/tests/smoke.sh`、`shellcheck codex/tests/smoke.sh`、`bash codex/tools/change-template-sync.sh --verify-digest`、`bash codex/tools/aisoft check-change-documents`、`PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime`、`bash codex/tests/smoke.sh`。按 V4、V5 分列候选、PR、项目采用。
- **Expected**：阶段检查通过，新包内容可核对，历史和原许可保持。提交前只交付候选及现有验证证据。真实 CI、合并和项目采用不提前签收。
- **停止条件**：保护失效、历史不可核、范围外修改、真实回执不明或安全决策按 03 §8 处理，不重推或重复建 PR。

## Expected touch points

Spec 的清单为候选上限。仅在正式批准后按实际需要落位。T01 涉及治理指引、技能路由、参数解析、回执校验、独立验收资格隔离及定向测试。T02 复用同一入口和测试。T03 涉及发布包、文档、兼容与验收记录。既有共享模块与 #502、#503 按整合时的实际版本核冲突，不共用工作树。

### 供正式落位核对的文字锚点

为了保持历史可核，以下是当前主线上的拟议文字，不是生效配置。已按建议文字计算两份候选归档路径，原件未改。

- 路由表的输入句由“显式执行 provider（`codex`、`claude`、`cursor`）。”改为“显式执行 provider（`codex`、`claude`、`cursor`、`antigravity`、`kimi`）。”。在 cursor 行后依序增列 `antigravity`、`kimi`，两行技能列均先拟用 `implement` 和 `issue-session-flow`。沿用原表格式。将“派单卡片没有型号字段，人点卡片时按 tier 选。”改为“实际工具、模型和原生推理档位由任务选择。允许的换型不改变路由卡，不单独发起 PR。”。
- 08 §7.3 只把“派单卡片没有型号字段，人点卡片时按 tier 选。”改为“任务选择可以明确工具、模型和原生推理档位。”。在该节末尾另起一段写入“Antigravity 和 Kimi 按项目准许的能力映射选择模型和原生推理档位，Cursor 同样按任务选型。用当前工具报告的本次运行实值核对指定组合。模型目录只证明可选。工具、模型或档位与明确要求不符时先提示，禁止静默替换。”
- 拟议路由表摘要 `476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d`，档位小节摘要 `1201599ed3b426a371426fff210270bd996703aca7b3acf0e6cbbc3b7e6f8758`。正式落位前如技能路径不适用或基线变化，按最终文字同步精确路径再确认。保留旧映射，不能用候选摘要代表已生效版本。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T01 · V1 比较切换前后仓库、任务和实际模型 |
| AC-2 | T01 · V1、V2 核对指定入口及错配拒绝 |
| AC-3 | T01、T02 · V2、V3 核对原席恢复与交接 |
| AC-4 | T02 · V3 检查 Kimi 原生成功与拒绝 |
| AC-5 | T01、T03 · V2、V4 旧合同与权限反例 |
| AC-6 | T03 · V4、V5 使用包与分阶段交付 |

## 执行证据

<!-- execution-evidence:start -->
T01 已从 `800e782a` 登记开工。首件、原始回执和各项验证层次见[本票记录](verification-tool-model-choice-270102.md)。
<!-- execution-evidence:end -->

## 部署与回滚

本票不部署。停止采用有问题的使用包，保留上一完整版本和当前工作现场。任何已安装环境的回滚由环境责任方另行核准。
