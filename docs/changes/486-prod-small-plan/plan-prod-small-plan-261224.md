---
issue: 486
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/486
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - platform-governance
  - agent-governance
  - shared-core
  - external-contract
depends_on: []
branch: change/486-prod-small-plan
created: 2026-12-24
updated: 2026-12-24
---

# #486 · 实施与验收计划

## 全局约束与接口

接口和兼容规则以 [Spec](spec-prod-small-plan-261224.md) 为准。Spec 写「不在本票」的内容，不能顺带做。

### 分工和型号

负责人 2026-12-24 确认：平台改进由 Claude 写合同并实施，Codex 独立审核，型号按选型表 V1.0。

| 工作 | 预期型号和强度 | 为什么 |
|---|---|---|
| G0、读表和归档、T01 | Opus 5.6 / high | 改的是所有票共用的规则和开工检查 |
| 审整张票 | GPT-6.3-Astra / high | 选型表默认，审核方可以自己升级 |

负责人 2026-12-24 22:52 决定：「同意，审查从现在就这样做。」一张票只审两次，动手前审合同，交 PR 前审整张票，中间的小票不单独审。整张票由一个会话审 `change_base` 到最终 HEAD，合同、规范、安全一起看，最多两轮，第二轮只看修复。交 PR 前，再在 Claude 和 Codex 里各实际跑一遍。

每次开工和每轮审核都读回实际型号和强度，记进 Verification。

### 基线、主干和合并顺序

- 分支从最新主干建立，把起点作为 `change_base` 写进 Verification 的执行记录区，再做 G0。建分支时先核对路由表仍是 `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae`，变了就停，重定补丁。
- 可以和别的票同时开发，但要等 #478、#480 和 #483 都合并以后再合。合并前盘点平台仓在途的票，还有票拿着旧路由表的开始回执，就等它合并。从盘点到合并之间不开新票。
- 开始 T01 以后主干前进的，必测改在独立克隆里跑，把克隆的 `origin/main` 固定为 `change_base`，写进回执。这不代替整合以后的验证。
- #485 合并以前，在 Claude 会话里跑单测要加 `env -u GIT_EDITOR`。
- 本票会改使用包的成员。验证前把 `AISOFT_USAGE_BASELINE_REF` 设成 `change_base`，把 `usage/bundle.json` 的 `releases` 恢复成 `change_base` 的内容，再用发布工具发新版本。
- 整张票审核通过后，主干动过才整合一次。先撤回没发布的版本和冲突的行，再整合主干，按最新版本重新追加，用 `origin/main` 重跑全部核对。整合后有合并提交，`review-candidate` 不接受，由 Codex 照 #482 的办法审净差异。

### 开工前的两步

都在确认点 1 之后、首张开始回执之前。平台规定治理文字单独提交后停下，新会话重读再改代码，所以分给两个会话。

**第一步 G0：规则文字，一笔提交。**

- 路由表用 `git apply --unidiff-zero` 应用下面的补丁，应用后的 SHA-256 必须是 `69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c`。

```diff
diff --git a/skills/aisoft-platform/references/route-policy.md b/skills/aisoft-platform/references/route-policy.md
index fb2a785e..2462268b 100644
--- a/skills/aisoft-platform/references/route-policy.md
+++ b/skills/aisoft-platform/references/route-policy.md
@@ -50 +50 @@ R2 仍先于 R3：development 即使有高风险 flag 也保持现有命中顺
-不据此强制完整 SP 循环或 Matt 每票双轴；文档义务见下文「文档义务」。R2 的 plan 按 provider 默认的 `@plan` 执行；
+不据此强制完整 SP 循环或 Matt 每票双轴；文档义务见下文「文档义务」。R2 和 D6 的 plan 按 provider 默认的 `@plan` 执行；
@@ -122 +122,2 @@ small 不做方案审查，`plan_reviewer` 写 `none`。负责人在确认点 1
-| D5 | R5 | `lite` | `none` |
+| D5 | R5 且 `change_control: development` | `lite` | `none` |
+| D6 | R5 | `lite` | `required` |
@@ -126,2 +127,2 @@ small 不做方案审查，`plan_reviewer` 写 `none`。负责人在确认点 1
-全部映射文档与所有将提交的文件，推送守卫只从已提交的 spec 读取它。`plan: none` 时不写 plan，small 直接按 spec 验收实现；
-`required` 时按 plan 的 Txx 执行，D2/D3 的 route 卡不变，执行入口用本文件「Provider 映射」的 `@plan`。开发阶段 complex
+全部映射文档与所有将提交的文件，推送守卫只从已提交的 spec 读取它。`plan: none` 时不写 plan，开发阶段的 small 直接按 spec 验收实现；
+`required` 时按 plan 的 Txx 执行，D2/D3/D6 的 route 卡不变，执行入口用本文件「Provider 映射」的 `@plan`。开发阶段 complex
@@ -129 +130,3 @@ small 不做方案审查，`plan_reviewer` 写 `none`。负责人在确认点 1
-取 spec 的验收标准；新 D3 由确认点 1 的文档预检拦在批准之前，D2 缺 plan 照旧拒绝。`verification` 不由本表决定（见 `03` §3）。确认点 1 之前 `aisoft classify N` 的「文档预检」行
+取 spec 的验收标准；新 D3 由确认点 1 的文档预检拦在批准之前，D2 缺 plan 照旧拒绝。
+生产阶段（含未声明阶段）的 small 也要 plan（#486），一张 Ticket 就够，用 `prepare-ticket` 开工，不增加审查轮次；同样不追溯：
+已 `approved` 且 `required_docs` 未声明 plan 的 D6 旧合同仍按 spec 直接实现，新合同由文档预检拦在批准之前。`verification` 不由本表决定（见 `03` §3）。确认点 1 之前 `aisoft classify N` 的「文档预检」行
```

- 其余规则文字按 Spec 的范围改：`README.md`、`03`、`04`、`08`、`AGENTS.md`、`GLOSSARY.md`、技能、项目模板、使用合同和指南。只写清阶段，不顺带精简或重排。`project-align.md` 里只提 `git_scope` 的那句一起补上 Plan。
- 逐条看删除行，除了本票要改的句子，一句不删。
- 运行 `git diff --check` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance tests.test_project_leak`，然后停下。
- 从这一笔到下一步做完，本工作树里读路由表的命令都会拒绝，`tests.test_route_policy` 和 `tests.test_policy_history` 会红，这是预期。

**第二步：读表和归档，两笔提交。** 新会话先重读合同、G0 的差异、现行规则、分支和完整提交号。

1. `route_policy.py` 认得新的一行，只改写死的行名和条件、行号的对应关系，以及 `test_route_policy.py` 里因此要变的预期。不做 T01 的事。
2. 把新路由表的原文归档到 `codex/policy-history/`，清单按摘要新增一条，`source_commit` 写上一笔，登记那里的两个解释代码摘要，档位映射沿用已有的一份。测试里补一行条目摘要，已有条目不动。之后不变基。

两笔都提交后运行 `git diff --check` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_policy_history tests.test_route_policy tests.test_change_control tests.test_classification`。

这时用生产 small 的旧用例会红，因为它们没有 Plan。隔离副本里试过：`tests.test_contract` 8 个，`tests.test_required_documents` 1 个，`tests.test_acceptance_evidence` 1 个。把用例名记进 Verification，T01 做完必须全部转绿。前两个模块里的合同状态是 `analyzed`，要改夹具补上 Plan，不能靠放宽旧合同的豁免。`smoke` 会停在使用包核对，也如实记录。同一个会话接着做 T01。

### 停止条件

合同冲突、要扩大范围、要改 small 的判定条件或开发阶段的行为，立即停下交负责人。同一原因连续失败三次，或整张票审了两轮仍有阻断，也停下。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 生产的小改动没有批准的 Plan 就开不了工，旧合同照常做完，发布新使用包 | - | pending |

## T01：开工核对、旧合同和发布

- **交付/范围**：Spec 接口第二、三节。`prepare-ticket` 接受有 Plan 的生产 small，拒绝的情形说明原因。`review-candidate` 对生产 small 默认不列审查轴。`classification.py` 更新生产 small 的最少文档。读合同、开工和单票证据检查读到 Summary 以后，共用一个旧合同判断。发布使用包，补审查索引本票一行。
- **blocked_by**：无
- **AC**：AC-1–AC-9
- **接口/约束**：旧合同的判断和 #444 用同一个函数，按文档义务的行号扩成 D3 和 D6，不另写一套。开发阶段 small 的拒绝说法一字不改。阶段切换只加测试，不改行为。不改检查的先后，不新增对 Plan 里 Issue 号的核对。
- **验证**：运行 `git diff --check`、`PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime`、`bash codex/tools/aisoft check-change-documents`、`bash codex/tests/test-usage-bundle.sh`、`bash codex/tools/usage-bundle.sh --verify --baseline-ref "${AISOFT_USAGE_BASELINE_REF:-origin/main}"` 和 `bash codex/tests/smoke.sh`。按样例 S01 到 S12 逐项核对，做反向证明 M1 到 M6。把基线和候选里每个旧版本的发布记录按原文切出来，逐字节比较。
- **Expected**：全部命令退出 0。每个样例得到约定的结果和原因。没有覆盖真实项目的升级和采用。
- **停止条件**：旧合同和新合同按现有字段分不开，或者开发阶段的输出必须改变才能实现，停下交负责人。其余按全局约束。

## Expected touch points

以 Spec 的 `git_scope` 为上限。G0 只碰规则文字和路由表。第二步碰读表的代码、它的测试和归档。T01 碰开工核对、候选包、旧合同判断、测试和使用包。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | S01、S02 |
| AC-2 | S03、S04 |
| AC-3 | S05 到 S07 |
| AC-4 | S08、S09，`check-change-documents` |
| AC-5 | S10 |
| AC-6 | S11 |
| AC-7 | S12，Codex 逐条核对规则文字 |
| AC-8 | `tests.test_policy_history` |
| AC-9 | 使用包核对、旧版本逐字节比较、全量单测、smoke |

### 样例

| 编号 | 输入 | 预期 |
|---|---|---|
| S01 | 声明生产的项目，small，`resolve-route` | `row: D6`、`spec: lite`、`plan: required`，`required_docs` 有 `plan`。八个键和改动前相同 |
| S02 | 没有声明阶段的 small，分两种：项目的声明里没写阶段，站点清单里查不到这个项目 | 都和 S01 相同 |
| S03 | 生产 small，状态 `analyzed`，没有声明 Plan | 文档预检报缺 Plan，写明 D6 |
| S04 | 声明了 Plan，分两种：文件缺失，有文件但没有 Ticket 图。补齐后再跑 | 前一种文档预检报缺口，后一种 `prepare-ticket` 拒绝。补齐后都通过 |
| S05 | Plan 齐备，三次各改一处：Summary 状态是 `analyzed`，标签不是 `approved`，Issue 已关闭 | 三次都拒绝。状态不对是一条说明，标签和关闭共用一条 |
| S06 | Plan 齐备，合同已批准，没有声明 Verification。Claude 和 Codex 各跑一遍 | 给出开始回执，绑定 Plan、写者和新路由表摘要，记在 Summary。中断后能接着做，完成后认出是末票。候选包没有审查轴，合同写明 `code-review` 的才有 |
| S07 | 生产 small 的两张 Ticket，第二张写明 `blocked_by: T01`，先跑第二张 | 拒绝，说明前一张没完成 |
| S08 | 生产 small，已批准，`required_docs` 没有 Plan | `prepare-ticket` 说明是旧合同、按 Spec 直接做。读合同和单票证据检查都不报缺 Plan |
| S09 | 仓库里全部已有变更 | 0 个缺口 |
| S10 | 开发阶段 small 的四种命令，改动前后各跑一遍。路径、输入和模拟的远端答复都固定 | 除路由表的摘要和路径外逐字节相同 |
| S11 | 开发阶段批准的 small 和 complex，路由卡是一次确认，项目改成生产。另备一份 small，写明覆盖 `confirm` | 前两份拒绝，指出不符的字段。写明覆盖的 small 放行 |
| S12 | 在 `git_scope` 现行的文档里找不分阶段的「small 不写 plan」和同义说法，不含历史和归档 | 没有。把任何一处改回去，测试变红 |

### 反向证明

每条在一份 `git archive` 副本里只去掉一条规则，跑写明的目标用例和对照用例。先写下哪些应当失守再跑，实际失守的要和写下的完全相同，断言原文也要对得上。没改的副本跑同一条命令，全部通过。

| 编号 | 归属 | 去掉的规则 | 应当失守 | 对照仍通过 |
|---|---|---|---|---|
| M1 | T01 | 读表代码里 D5 只限开发阶段，改成 small 都落在 D5 | S01、S02 | S10 |
| M2 | T01 | 文档预检的缺 Plan 检查 | S03 | S05、S06 |
| M3 | T01 | 旧合同按字段豁免 | S08 | S03、S06 |
| M4 | T01 | `prepare-ticket` 只放行生产 small，改成放行全部 small。输入用已批准、带合法 Plan 的开发 small | S10 的 `prepare-ticket` | S06 |
| M5 | T01 | 站点清单里查不到项目时按生产算，把 `resolve_change_control` 最后的缺省值改成开发阶段 | S02 的第二种 | S01、S02 的第一种 |
| M6 | T01 | 生产 small 的候选包默认没有审查轴 | S06 里 Codex 的候选包 | S06 的其余部分 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。回执、命令结果、样例对照、反向证明和各轮审查记在本票 Verification。
<!-- execution-evidence:end -->

## 部署与回滚

没有应用部署。合并后按 `issue-session-flow` 收尾：先快进主 checkout，再由负责人重装平台技能，会话读回漂移。项目升级使用包由各项目自己的票完成。回滚按 Spec。
