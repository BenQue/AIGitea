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
git_scope:
  - docs/changes/509-tool-model-choice/summary-tool-model-choice-270102.md
  - docs/changes/509-tool-model-choice/spec-tool-model-choice-270102.md
  - docs/changes/509-tool-model-choice/plan-tool-model-choice-270102.md
  - docs/changes/509-tool-model-choice/verification-tool-model-choice-270102.md
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 08-双工具共存与实施.md
  - GLOSSARY.md
  - skills/aisoft-platform/references/route-policy.md
  - skills/aisoft-platform/references/execution-adapter.md
  - skills/aisoft-platform/references/project-align.md
  - skills/issue-session-flow/SKILL.md
  - templates/project/AGENTS.md
  - templates/docs/changes/_template/summary.md
  - codex/config/change-template-sync.json
  - usage/CONTRACT.md
  - usage/USER-GUIDE.md
  - codex/runtime/aisoft_loop/route_policy.py
  - codex/runtime/aisoft_loop/cli.py
  - codex/runtime/aisoft_loop/ticket_execution.py
  - codex/runtime/aisoft_loop/contract.py
  - codex/runtime/aisoft_loop/review_candidate.py
  - codex/runtime/aisoft_loop/independent_acceptance.py
  - codex/tools/usage-bundle.py
  - codex/runtime/tests/test_route_policy.py
  - codex/runtime/tests/test_ticket_execution.py
  - codex/runtime/tests/test_review_candidate.py
  - codex/runtime/tests/test_independent_acceptance.py
  - codex/runtime/tests/test_session_contract.py
  - codex/runtime/tests/test_contract.py
  - codex/runtime/tests/test_policy_history.py
  - codex/tests/test-usage-bundle.sh
  - codex/tests/smoke.sh
  - codex/policy-history/manifest.json
  - codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/route-policy.md
  - codex/policy-history/476d461826056f66e82fca4a59724c35da8854184b56e4f3e017762c953b0f0d/tier-mapping.md
  - usage/bundle.json
branch: change/509-tool-model-choice
created: 2027-01-02
updated: 2027-01-02
---

# #509 工具、模型和推理档位的任务选择

合同 R1。Ben 已选定本票使用 Codex，治理提交和运行时适配分两个会话办理。

## 目标与原因

开发者希望用当前有额度、适合任务的模型继续工作。今天，Orca 能列出多个模型，平台的 `resolve-route`、`prepare-ticket` 及续办入口却只认三个工具。回执固定了工具、原任务和写者，助手还不能自己证明真实运行型号。若派单时猜测工具、续办时套用旧默认值，就可能跑错模型。

用户需要切换运行选择，同时保留开发进度。**换模型不产生 Git 变更，不要求单独的 PR。** 一个任务原本不需要提交代码时，换型后仍然如此。

## 范围与非范围

- 同一选择逻辑用于新任务、下一轮、同一写者续办及已授权的写者交接。先交付 Antigravity，再处理 Kimi。现有 Cursor 用于多模型和跨工具验证。
- 批准实施后才可按上述精确清单修改共享治理文字、路由表、技能适配、模板、运行时、测试及新版使用包。限定于选择、实值反馈、旧版兼容和对应交付检查。只改必要文件。
- 不建新调度器、模型审批流或自有模型目录，不恢复强制互审。不修改在途票、历史回执、旧发布包、项目配置、账号和凭据。不自动补装工具、迁移任务、跨工具转发材料或调用付费模型。
- #509 交付改动本身按一个 Issue、一条分支、一个最终 PR 办理。项目采用新版仍按该项目的升级流程办理。两者均不得成为已支持工具内日常换型的手续。

## 方案与决策

### 选择规则

1. 先取本次明确指定，再取任务已有选择，最后才考虑用户偏好。取工具当前能力与项目许可的交集。明确指定不成立时给出原因和可选项，等待重新选择，不选另一个工具、相似型号或低档代跑。
2. 三项独立选择。换工具后刷新模型列表，换模型后刷新原生档位。适用组合可直接沿用。原档位在新模型中不存在时说明原因，不能猜测相近档位。无分档能力的模型在没有明确强度要求且项目允许时可用，显示“不适用”。未知和不适用分开。
3. 普通偏好可以随时改。选定后在下一次安全的模型调用边界生效，不中断正在写入的调用。已开始的动作记原实值，新动作记新实值。换型不影响授权范围，不要求重领、重新开工、清空记录或再走确认点。
4. 若任务明确锁定工具、模型或强度，普通偏好无权覆盖。负责人明确替换指定时只核本次差异。保留原决定及生效边界。历史八键合同按原义执行，不把 High 自动等同于 max，也不凭名称推定 xhigh 与 extra-high 等价。

### 三种常见操作

| 用户动作 | 平台应该怎么做 |
|---|---|
| 在同一个 Cursor 任务把 Grok 换成可用 GPT，或只改推理档位 | 复用原会话和唯一写者。核实新设置生效，继续上一次工作。无需编辑 Summary、Plan 或路由表 |
| 同一个 Gemini 型号既可走 Antigravity，也可走 Cursor | 保留明确选择的工具。对新任务按指定选择。跨工具续办涉及写权时，前任停写后才按原任务获准范围接管，保留原分支和交接依据 |
| Kimi 当前入口不能精确选型，或有选项但看不到实际值 | 提示具体缺口。若独立原生入口满足项目许可和精确选型要求，可由用户明确选用。不得自动切到其他模型、其他工具或偏好账户 |

### 接口、运行实值和写权

- 沿用显式工具 ID 与八键流程卡。实际模型和原生档位属于用户当次运行选择，放在工具现有会话或派单选项里，不作为 Git 合同身份、任务语义摘要或全局路由摘要的一部分。优先复用现有可用型号发现与启动接口。工具已能识别的新型号不需要平台代码维护名单。
- 从目标工具本次运行反馈中取实值，关联同一任务、会话和调用。目录、默认设置、派单参数和模型自述都不能单独证明实际生效。显式选择须在首次受影响写入前核对，缺证或错配时显示请求值、已知实值、原因及可选操作。只阻止受影响的写入。用户可恢复上一组合或重新选择，不自动回退。
- 只在发生切换或偏差时复用原运行记录留最小事实。不得因切换创建新的 Git 文件、权限令牌或另一套签核记录。现有证据保留，写入行为与模型选择分开。
- 同一工具换模型不改变执行身份。切换会话或工具而涉及写权变化时，先确认前任停写、原合同允许、原分支和任务进度一致。合法后任才能接手。旧写者不得恢复写入。未完成任务不允许冒用旧身份续跑。当前合同不允许跨方接管时保留现场，只说明需改的那一项，不自动改旧合同。
- 工具可用于开发并不授予其独立验收核定权。保留原有核定方范围及回避检查。不能靠同一任务换模型或工具取得独立性。
- 技能沿用现有固定版本和单一来源。新工具优先复用可读的项目级技能及现有计划与完成检查入口。按工具证明实际路径与内容。未能读到对应技能就提示缺口，不能假设安装或修改用户全局配置。

## Acceptance criteria

- [ ] AC-1 同一 Cursor 会话依次使用两个项目允许的模型，再只换档位。实值与选择对应。Issue、分支、工作树归属、启动回执和进度不变。切换本身产生零 Git 差异、零新票、零新 PR、零额外确认。工具目录中新出现的兼容型号可选，无需改平台版本。
- [ ] AC-2 Antigravity 的指定 Gemini Neon High 在新任务及原席续办中均能精确运行。Cursor 同名模型可另选，不可替代 Antigravity。同型号在两条入口中的实际工具可区分。指定不可用、项目禁用、未知档位、静默降档及实际不符均在受影响写入前被发现。
- [ ] AC-3 同工具换型不触发交接。有写者变化的获准交接只保留一个写者，保留原历史与任务起点。旧席并写、未授权接管和冒用旧回执均拒绝。既有任务不自动换席。
- [ ] AC-4 Kimi 原生入口能精确指定项目许可的型号并读回实际运行配置。对不支持的启动选项、无可核档位、选型不符分别提示。缺少成功实跑时只报告 Kimi 未完成，不以拒绝测试替代。
- [ ] AC-5 新旧入口的技能展开、路由、候选、范围和实际安全检查有效。开发工具列表扩展不会放宽独立验收核定资格，模型切换不改变授权。历史八键卡、回执和锁定版可按原义核验，无自动模型互审。
- [ ] AC-6 新版使用包能在隔离副本复现对应能力，旧包及旧 pin 不变。代码交付保留候选核验、受控推送、唯一 PR、CI 和人工合并。正式交付和项目采用证据按各自授权后补，不在确认点 2 之前要求真实推送。

## 风险与回滚约束

未能取到可靠实值、量纲冲突、使用权不足或材料不允许送入目标工具时，保留任务现场和已完成结果，明确哪一项不可用。实际组合不符时不得继续写入。恢复先前工具必须由用户选择并复核写权。候选不兼容则停发新版，已采用项目按原项目流程回退至上一完整有效包，不撤销旧记录，不重置分支。

## 接口、数据与兼容性影响

沿用 ADR 0002 和当前八键路由，承接 ADR 0004 的历史可读与不静默换型要求。本次不启用六键格式，不发布全局模型选型表。工具接入与型号变化分开。与 #502、#503 重叠的运行时和使用包在落位前核实际主线和分工，不向其他票写入。若活动路由摘要变化使在途票无法按旧合同恢复，先解决该兼容问题再发布。

若接入实际需要现有范围外的宿主插件、全局安装或权限，先给出最小缺口。不能因此默认切换工具或扩大本票。

## 未决问题

无。
