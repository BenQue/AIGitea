---
issue: 460
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/460
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - shared-core
  - external-contract
depends_on: []
branch: change/460-multi-model-roles
created: 2026-12-06
updated: 2026-12-06
---

# 按 Issue 绑定角色的多模型协作开发 · 实施计划

## 全局约束与接口

- 合同以映射 spec 为准。Q1–Q5 已由负责人在 2026-12-06 答复，定案见 spec「已确认的决定」，「未决问题」为无；本计划按定案执行。
- 实现 provider 为 codex：执行入口 `$implement #460 Txx`，完成核验 `issue-session-flow`。Txx 是唯一任务合同。
- 写者与交接：确认点 1 之前写者是出方案会话。批准后按 spec「交接三步」交给 Codex 实现会话；T01 之后的 STOP 由全新 Codex 会话再按三步 takeover。每次交接把交出 head 与 takeover 读回记进 verification。
- 审查：审方案与审代码的会话都只读，不写 worktree；任务书只给合同、被审产物与 exact head，不转交出方案或实现会话的上下文。结论由当时的写者记进 verification `## 交叉审查`，轮次写 `方案-N`、`代码-N`。
- 治理：T01 改的路由表、技能、分册与模板属于治理文件。T01 独立 commit 后 STOP；fresh run 重读批准合同、治理 diff、当前规则与 exact worktree/owner/HEAD 后继续 T02，原批准持续有效。
- 模板 digest 在 T01 刷新；发布包在 T03 一次发布。T01、T02 期间完整 smoke 会在发布包闸门变红，这两张票只跑各自的定向检查。
- 型号与推理强度按 spec「本票试跑编排」，实际读回写进 verification；与路由 effort 不一致的部分以负责人在确认点 1 的裁决为准，写进 summary `override_reason`，路由卡不改。
- 停止条件：合同冲突；需要改 spec「不纳入」里的文件、接入新 provider 或扩大权限；Herdr 或权限不可用；同一根因连续三次失败。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 治理文字：路由表角色节、03 交接与交叉审核、两个技能、两份模板与 digest、08、GLOSSARY、合同钉子测试 | - | pending |
| T02 | runtime：roles 解析与九条校验、测试与反向证明，本票 summary 写入 roles | T01 | pending |
| T03 | 发布 1.26.0、全量验证、判级投影、Claude 只读审代码与证据 | T02 | pending |

## T01：治理文字与合同钉子

- **交付/范围**：先在 `codex/runtime/tests/test_session_contract.py` 加钉子用例（交接三步与 `--takeover`、确认点 1 的「角色」「方案审查」两行、路由表「角色（可选）」的适用范围、两条规则、只在 complex 审方案与两轮上限），带变异反证，确认它在改文字前失败；再按 spec「要改的」表改 `route-policy.md`、`03`、`issue-session-flow`、`aisoft-platform`、`08`、GLOSSARY 与两份模板；模板改完运行 `bash codex/tools/change-template-sync.sh --refresh-digest`。不改 runtime、发布包与审查证据索引。
- **blocked_by**：无
- **AC**：AC-3、AC-4、AC-5、AC-6
- **接口/约束**：route 八键、推导表、细化规则与文档义务表不变；被技能与模板引用的小节标题不改（`03`「change worktree 的单写者归属」「交叉审核（平台仓 complex，ADR 0001 D6）」、`08` §7.3）；不新增 smoke 的 `grep -Fq`；新文字不出现任何项目名。
- **验证**：
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v`：改文字前跑一次，改后再跑一次。
  - `bash codex/tools/change-template-sync.sh --verify-digest`
  - `rg -n '当前默认 Claude 实现' 03-Issue-Spec-Plan与单闸门开发流程.md`
  - `git diff --check 6e34eace94088c159030102c46200d36567a74dc`
- **Expected**：钉子测试改文字前失败、改后全部通过，用例内改坏任一被钉短语时断言失败；digest 校验通过；rg 无输出（退出码 1）；diff 没有空白错误。不覆盖 runtime 校验、发布包与完整 smoke。
- **停止条件**：治理 commit 后 STOP，由全新 Codex 会话按交接三步 takeover 后继续 T02；需要改被引用的标题或「不纳入」里的文件时停下升级。

## T02：roles 解析与校验

- **交付/范围**：`contract.py` 的 `MAPPING_FIELDS` 加 `roles`，`validate_route` 在没有 `route_provider` 时拒绝 `roles`，有时调用角色校验；`route_policy.py` 加角色键常量与 spec 九条规则的校验，错误信息点名违反的规则；`test_route_policy.py` 加正例（含 small 的审方案方为 `none`）、每条规则至少一个失败用例（第 9 条两个方向各一个）、不写 `roles` 的回归用例，以及 Python 角色键与路由表「角色（可选）」表的漂移守卫。测试通过后把本票的角色绑定（planner claude、plan_reviewer codex、implementer codex、code_reviewer claude）写进本票 summary，用新 runtime 读回。不改 `PROVIDERS` 与其它 runtime 模块。
- **blocked_by**：T01
- **AC**：AC-1、AC-2、AC-8
- **接口/约束**：规则与取值按 spec「接口、数据与兼容性影响」；校验只读 summary front matter，不从安装目录、技能可见性或会话环境猜 provider；既有用例的断言不改。
- **验证**：
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`
  - 反向证明：临时去掉第 6 条（审代码方不等于实现方）的判断，运行 `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_route_policy.py -v`，对应用例失败；恢复后再跑通过，变异不提交。
  - `codex/tools/aisoft check-change-documents`
  - `codex/tools/aisoft resolve-route 460 --provider codex`
- **Expected**：全部单测通过，既有用例未改断言；反向证明只红在第 6 条用例；带 `roles` 的本票 summary 通过文档检查；resolve-route 读回 R3、G1，与 summary 的路由卡一致。不覆盖发布包与 smoke 的其余闸门。
- **停止条件**：需要改 `PROVIDERS`、其它 runtime 模块或 broker 时停下升级；其余同全局。

## T03：发布、全量验证与审代码

- **交付/范围**：用 `bash codex/tools/usage-bundle.sh --release 1.26.0 --today <实施日期> --compatibility minor --notes <一句话>` 追加发布（以 fresh `origin/main` 的最新版本为准，被占用就顺延）；跑完整 smoke；`aisoft classify 460` 看计划、`--apply` 投影、`--verify` 读回；形成候选 head 后由全新只读 Claude Opus 5.5 high 会话审 change_base 到候选 head 的全量 diff 与证据，FAIL 修复后对新 head 重审。审代码任务书固定为：只读，不运行写入命令；读 spec、plan 与 change_base 到候选 head 的全量 diff；逐条对照 AC-1 至 AC-9 与 spec「接口、数据与兼容性影响」的九条规则；输出 PASS 或 FAIL 与发现清单，每条写文件与行、严重度和理由。开会话的一方只填 BASE 与候选 HEAD，不增删要求；把各阶段的型号、推理强度、轮次、结论与交接读回写进 verification，在 `docs/governance/review-evidence-index.md` 说明里加轮次前缀并追加本票一行；整理确认点 2 候选，停在 `AWAITING_PR_CONFIRMATION`。
- **blocked_by**：T02
- **AC**：AC-7、AC-8、AC-9
- **接口/约束**：发布包只追加，不改已发布条目与成员集合；审代码会话不写 worktree，不继承出方案或实现会话的上下文；未运行的检查写 NOT RUN；不 push、不建 PR。
- **验证**：
  - `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`
  - `bash codex/tools/change-template-sync.sh --verify-digest`
  - `bash codex/tests/smoke.sh`
  - `codex/tools/aisoft classify --verify 460`
  - 审代码：全新只读 Claude 会话对最终候选 head 给出 PASS，记录型号、推理强度、BASE/HEAD 与发现处置。
- **Expected**：发布包校验通过且只多一个版本；digest 通过；smoke 退出码 0；判级两个维度读回 projected；代码审查 PASS。不覆盖 required CI、安装与 live。
- **停止条件**：代码审查两轮后仍有阻断发现、或发现需要改合同时停下升级；其余同全局。

## Expected touch points

- T01：`skills/aisoft-platform/references/route-policy.md`、`skills/aisoft-platform/SKILL.md`、`skills/issue-session-flow/SKILL.md`、`03-Issue-Spec-Plan与单闸门开发流程.md`、`08-双工具共存与实施.md`、`GLOSSARY.md`、`templates/docs/changes/_template/summary.md`、`templates/docs/changes/_template/verification.md`、`codex/config/change-template-sync.json`、`codex/runtime/tests/test_session_contract.py`、本目录 verification。
- T02：`codex/runtime/aisoft_loop/contract.py`、`codex/runtime/aisoft_loop/route_policy.py`、`codex/runtime/tests/test_route_policy.py`、本目录 summary 与 verification。
- T03：`usage/bundle.json`、`docs/governance/review-evidence-index.md`、本目录 summary、plan 与 verification。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T02 全量单测（既有用例断言不改）；T03 smoke 里的 `test-aisoft-entry.sh` 与 check-change-documents |
| AC-2 | T02 `test_route_policy.py` 的角色用例、漂移守卫与第 6 条反向证明 |
| AC-3 | T01 合同钉子测试与变异反证；T01 rg 旧表述；代码审查逐文件核对一致性 |
| AC-4 | T01 合同钉子测试（确认点 1 两行、确认点 2 行）；代码审查 |
| AC-5 | T01 合同钉子测试（交接三步）；交接时 claim 的 `taken-over` 读回与 owner 标记，记入 verification |
| AC-6 | 代码审查核对 `08` §7.4 清单；T02 确认 `PROVIDERS` 未变 |
| AC-7 | T03 发布包校验、digest 校验与完整 smoke |
| AC-8 | verification 的交叉审查表（方案轮与代码轮）、各阶段型号与推理强度读回；T02 本票 summary 带 roles 的文档检查 |
| AC-9 | T03 判级读回；push 前 scope 由 broker 校验；T01 STOP 与 fresh run 的交接记录 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。实际记录 ticket_base、起始状态、provider/入口来源、验证结果、candidate_head、
审查范围与 findings；引用本 Issue 映射 verification，不另建证据权威。
<!-- execution-evidence:end -->

语义摘要仅排除图中的 Status 单元、updated 与这段成对标识的执行证据；原始全文摘要另存审计。

## 部署与回滚

没有部署影响。回滚见 spec「风险与回滚约束」：合并前追加 revert 提交；合并后开新 Issue 追加修正版发布包，不改已发布历史。
