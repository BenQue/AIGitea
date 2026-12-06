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

- 合同以映射 spec 为准。Q1–Q5 与适用范围补充已由负责人在 2026-12-06 答复，定案见 spec「已确认的决定」，「未决问题」为无；本计划按定案执行。
- change_base 为 `0ea0126ba9adf15d80b402a810546ed89b78558f`，见 spec「授权与基线」，也写在 verification「执行记录」的 `aisoft-execution` 围栏里。首张开始回执之前 `origin/main` 前进时，可以把从未推送的分支 rebase 到新 `main`，同步更新这几处并重跑文档预检；首张开始回执之后不再集成 `main`，需要集成就停下升级。
- 实现 provider 为 codex。治理步骤 G0 按本计划执行；T01、T02 的入口是 `$implement #460 Txx`，完成核验 `issue-session-flow`。Txx 是唯一任务合同；G0 不是票，不生成开始回执。
- 顺序：确认点 1 → 交接 1 → G0 → STOP → 交接 2 → T01 → T02。路由表文件的字节 SHA256 写进 `prepare-ticket` 的开始回执，`review-candidate` 与依赖票的完成校验都会复核它，所以路由表与全部治理文字只在 G0 改，T01、T02 都不再改；需要改就停下升级。
- 写者与交接：确认点 1 之前写者是出方案会话。批准后出方案会话把 summary 改为 `approved`，经 broker `gitea.issue.labels.set` 把 Issue 生命周期标签设为 `approved` 并读回，提交后按 spec「交接三步」交给 Codex 会话做 G0。G0 commit 后 STOP，由全新 Codex 会话按三步 takeover 后做 T01、T02。每次交接把交出 head 与 takeover 读回记进 verification。verification 的 `aisoft-execution` 围栏在确认点 1 之前已写入 change_base 与空的 `tickets`，`review-candidate` 从它读整批 BASE；T01、T02 的开始回执与完成记录都追加进这一个围栏，不另起。T01 完成时追加完成记录并把 Ticket graph 标 done；T02 是末票，形成候选时保持 in-progress。
- 审查：审方案与审代码的会话都只读，不写 worktree；任务书只给合同、被审产物与 exact head，不转交出方案或实现会话的上下文。开审查会话的一方把审查方的原样输出交给当时的写者，由写者记进 verification `## 交叉审查`，轮次写 `方案-N`、`代码-N`。
- 验证分层：全量单测与完整 smoke 依赖发布包与源码一致（`codex/runtime/tests/project_source_fixture.py` 的采用夹具先校验最新发布），只在 T02 发布之后跑。G0、T01 只跑定向检查，不把定向通过写成全量通过。
- 推送与 PR 不早于确认点 2。带 `roles` 的推送范围在 T01 用源码 runtime 离线复现，已安装 broker 的读回留到确认点 2 之后的首次推送。
- 型号与推理强度按 spec「本票试跑编排」，实际读回写进 verification；与路由 effort 不一致的部分以负责人在确认点 1 的裁决为准，写进 summary `override_reason`，路由卡不改。
- 停止条件：合同冲突；需要改 spec「不纳入」里的文件、在 G0 之后改治理文字、接入新 provider 或扩大权限；首张开始回执之后需要集成 `main`（包括发布版本号被占用）；Herdr 或权限不可用；同一根因连续三次失败。

## 治理步骤 G0（不是票）

在确认点 1 之后、首张开始回执之前，由交接 1 接手的 Codex 会话独立应用全部治理文字。

交付与范围：先在 `codex/runtime/tests/test_session_contract.py` 加钉子用例，覆盖交接三步与 `--takeover`、确认点 1 的「角色」「方案审查」两行、开发阶段审代码在开 PR 之前、路由表「角色（可选）」的适用范围（开发阶段项目的开发类 Issue；已发布项目与日常运维默认不绑定，负责人明确说明除外）、两条规则、只在 complex 审方案与两轮上限，以及未绑定时默认分工的正向断言（Claude 实现由 Codex 审，Codex 实现由 Claude 审）；带变异反证，确认改文字前失败。再按 spec「要改的」表改 `route-policy.md`、`03`、`issue-session-flow`、`aisoft-platform`、`08`、GLOSSARY 与两份模板；模板改完运行 `bash codex/tools/change-template-sync.sh --refresh-digest`。审查证据索引只改说明（绑定角色时轮次写 `方案-N`、`代码-N`），本票一行留到 T02 的记录提交。不改 runtime 与发布包。

约束：route 八键、推导表、细化规则与文档义务表不变；被技能与模板引用的小节标题不改（`03`「change worktree 的单写者归属」「交叉审核（平台仓 complex，ADR 0001 D6）」、`08` §7.3）；不新增 smoke 的 `grep -Fq`；新文字不出现任何项目名。

验证（结果记进 verification 的「治理步骤 G0」行）：

- `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v`：改文字前一次、改后一次。
- `bash codex/tools/change-template-sync.sh --verify-digest`
- `rg -n '当前默认 Claude 实现' 03-Issue-Spec-Plan与单闸门开发流程.md`
- `codex/tools/aisoft resolve-route 460 --provider codex`
- `git diff --check 0ea0126ba9adf15d80b402a810546ed89b78558f`

预期：钉子测试改文字前失败、改后全部通过，用例内改坏任一被钉短语时断言失败；digest 通过；rg 无输出（退出码 1）；路由读回 R3、G1，`differences` 为空；diff 没有空白错误。

停止：G0 独立 commit 后 STOP，由全新 Codex 会话按交接三步接手；需要改被引用的标题或「不纳入」里的文件时停下升级。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | runtime：roles 解析与九条校验、测试与反向证明、本票 summary 写入 roles、推送范围离线复现 | - | in-progress |
| T02 | 发布首个包含 #460 的版本、全量验证、判级投影、Claude 只读审代码与证据 | T01 | pending |

## T01：roles 解析与校验

- **交付/范围**：`contract.py` 的 `MAPPING_FIELDS` 加 `roles`，`validate_route` 在没有 `route_provider` 或 route 卡为 `awaiting-triage` 时拒绝 `roles`，否则调用角色校验；`route_policy.py` 加角色键常量与 spec 九条规则的校验，第 7 条的平台仓判断沿用 `repository_context`，错误信息点名违反的规则；`test_route_policy.py` 与 `test_contract.py` 加正例（含 small 的审方案方为 `none`）、每条规则至少一个失败用例（第 1 条含 `confidence: low` 仍写 complex 的反例，第 7 条含平台仓与路由 review 两个来源，第 9 条两个方向各一个）、不写 `roles` 的回归用例，以及 Python 角色键与路由表「角色（可选）」表的漂移守卫。测试通过后把确认点 1 批准的角色绑定（planner claude、plan_reviewer codex、implementer codex、code_reviewer claude）写进本票 summary 并提交；再在干净工作树上运行验证的最后一条命令，它从 HEAD 的映射 summary 用新 runtime 解析、校验并逐项比对四个角色，再对同一 SHA 运行源码 runtime 的推送范围闸门。完成时把完成记录追加进 verification 已有的 `aisoft-execution` 围栏，Ticket graph 标 done。不改 `PROVIDERS`、`cli.py`、其它 runtime 模块与治理文字。
- **blocked_by**：无
- **AC**：AC-2
- **接口/约束**：规则与取值按 spec「接口、数据与兼容性影响」；校验只读 summary front matter，不从安装目录、技能可见性或会话环境猜 provider；既有用例的断言不改。
- **验证**：
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_route_policy.py -v`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_contract.py -v`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_required_documents.py -v`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_session_contract.py -v`
  - 反向证明：临时去掉第 6 条（审代码方不等于实现方）的判断，重跑上面第一条命令，对应用例失败；恢复后再跑通过，变异不提交。
  - `codex/tools/aisoft check-change-documents`
  - `codex/tools/aisoft resolve-route 460 --provider codex`
  - `python3 -B -c 'import subprocess, sys; from pathlib import Path; sys.path.insert(0, "codex/runtime"); from aisoft_loop.contract import parse_front_matter, validate_route; from aisoft_main_integration import GitRepository; git = lambda *a: subprocess.check_output(["git", *a], text=True); assert git("status", "--porcelain") == "", "worktree not clean"; h = git("rev-parse", "HEAD").strip(); fm = parse_front_matter(git("show", h + ":docs/changes/460-multi-model-roles/summary-multi-model-roles-261206.md")); validate_route(fm, repo=Path(".").resolve()); want = {"planner": "claude", "plan_reviewer": "codex", "implementer": "codex", "code_reviewer": "claude"}; assert fm.get("roles") == want, ("roles", fm.get("roles")); r = GitRepository("."); s = r.scope(h, "change/460-multi-model-roles"); r.verify_history(head=h, main=git("rev-parse", "origin/main").strip(), original=None, remote=None, paths=s.paths, history_head=s.history_head, history_paths=s.history_paths); print("roles+scope PASS", h, fm["roles"], len(s.paths))'`
- **Expected**：定向单测全部通过，既有用例未改断言；反向证明只红在第 6 条用例；带 `roles` 的本票 summary 通过文档检查；resolve-route 读回 R3、G1，与 summary 的路由卡一致；最后一条命令打印 `roles+scope PASS`、T01 提交的 SHA、四个角色与范围路径数，角色与确认点 1 批准的一致，SHA、角色与结果记进完成记录。工作树不干净或提交里没有这四个角色时它不打印 PASS（确认点 1 之前已在没有 `roles` 的提交上实测，见 verification）。不覆盖全量单测、发布包与 smoke（在 T02）。
- **停止条件**：需要改 `PROVIDERS`、`cli.py`、其它 runtime 模块、broker 或治理文字时停下升级；其余同全局。

## T02：发布、全量验证与审代码

- **交付/范围**：发布前经 broker `git.fetch.main` 读回 `origin/main`。最新版本仍是 1.25.1 时用 `bash codex/tools/usage-bundle.sh --release 1.26.0 --today <实施日期> --compatibility minor --notes <一句话>` 追加发布，实际版本记进 summary 与 verification；1.26.0 已被占用就停下升级（spec「风险与回滚约束」的发布包版本一条），不集成 `main`，不改写已记录的提交。跑全量单测与完整 smoke；`aisoft classify 460` 看计划、`--apply` 投影、`--verify` 读回；形成候选 head 后由全新只读 Claude Opus 5.5 high 会话审 change_base 到候选 head 的全量 diff 与证据，FAIL 修复后对新 head 重审。审代码任务书固定为：只读，不运行写入命令；读 spec、plan 与 change_base 到候选 head 的全量 diff；逐条对照 spec 的全部验收标准（AC-8 里记下本次代码审查的部分除外，由记录核对覆盖）与「接口、数据与兼容性影响」的九条规则；输出 PASS 或 FAIL 与发现清单，每条写文件与行、严重度和理由。开会话的一方只填 BASE 与候选 HEAD，不增删要求，并把审查方的原样输出交给写者。PASS 之后写者依据原样输出只追加记录提交（verification 与审查证据索引的本票一行）。记录提交之后，同一只读审查会话核对受审 head 到最终 head 的完整 diff：只动这两份文件，记下的结论、head 与发现和原输出一致，没有改写更早的结论；给出「记录核对」PASS 或 FAIL，并写明核对的最终 head。这条结论放进确认点 2 候选与 Issue 评论，不回写仓库。把各阶段的型号、推理强度、轮次、结论与交接读回写进 verification；整理确认点 2 候选，写明受审 head、记录提交、最终 head 与记录核对结论，停在 `AWAITING_PR_CONFIRMATION`。T02 形成候选时保持 in-progress。
- **blocked_by**：T01
- **AC**：AC-1、AC-3、AC-4、AC-5、AC-6、AC-7、AC-8、AC-9
- **接口/约束**：发布包只追加，不改已发布条目与成员集合；审代码会话不写 worktree，不继承出方案或实现会话的上下文；未运行的检查写 NOT RUN；不 push、不建 PR。
- **验证**：
  - `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`
  - `bash codex/tools/change-template-sync.sh --verify-digest`
  - `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -v`
  - `bash codex/tests/smoke.sh`
  - `codex/tools/aisoft classify --verify 460`
  - 审代码：全新只读 Claude 会话对受审 head 给出 PASS，记录型号、推理强度、BASE/HEAD 与发现处置；记录提交之后，同一会话核对受审 head 到最终 head 的完整 diff，给出记录核对结论并写明最终 head。
- **Expected**：发布包校验通过且只多一个版本；digest 通过；全量单测通过且既有用例断言未改；smoke 退出码 0；判级两个维度读回 projected；代码审查 PASS；记录核对 PASS，写明的最终 head 等于当前 HEAD。不覆盖 required CI、安装、live 与已安装 broker 的推送读回。
- **停止条件**：代码审查两轮后仍有阻断发现、记录核对 FAIL、发现需要改合同，或 `origin/main` 上 1.26.0 已被占用时停下升级；其余同全局。

## Expected touch points

- G0：`skills/aisoft-platform/references/route-policy.md`、`skills/aisoft-platform/SKILL.md`、`skills/issue-session-flow/SKILL.md`、`03-Issue-Spec-Plan与单闸门开发流程.md`、`08-双工具共存与实施.md`、`GLOSSARY.md`、`templates/docs/changes/_template/summary.md`、`templates/docs/changes/_template/verification.md`、`codex/config/change-template-sync.json`、`codex/runtime/tests/test_session_contract.py`、`docs/governance/review-evidence-index.md`（说明）、本目录 verification。
- T01：`codex/runtime/aisoft_loop/contract.py`、`codex/runtime/aisoft_loop/route_policy.py`、`codex/runtime/tests/test_route_policy.py`、`codex/runtime/tests/test_contract.py`、本目录 summary、plan（Ticket graph 状态）与 verification。
- T02：`usage/bundle.json`、`docs/governance/review-evidence-index.md`（本票一行）、本目录 summary、plan 与 verification。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T02 全量单测（既有用例断言不改）、smoke 里的 `test-aisoft-entry.sh` 与 check-change-documents；G0 默认分工正向钉子 |
| AC-2 | T01 角色用例、漂移守卫与第 6 条反向证明；干净工作树上从 T01 提交读回四个角色，并对同一 SHA 离线复现推送范围闸门 |
| AC-3 | G0 合同钉子测试与变异反证、rg 旧表述；T02 全量单测复跑钉子；代码审查逐文件核对一致性 |
| AC-4 | G0 合同钉子测试（确认点 1 两行、确认点 2 行、开发阶段审代码时机）；代码审查 |
| AC-5 | G0 合同钉子测试（交接三步）；两次交接的 `taken-over` 读回与 owner 标记，记入 verification |
| AC-6 | 代码审查核对 `08` §7.4 清单；T01 确认 `PROVIDERS` 与 `--provider` 取值未变 |
| AC-7 | T02 发布包校验、digest 校验、全量单测与完整 smoke |
| AC-8 | verification 的交叉审查表（方案轮与代码轮）、各阶段型号与推理强度读回；审查证据索引一行；记录核对结论（确认点 2 候选与 Issue 评论） |
| AC-9 | T02 判级读回；G0 STOP 与两次交接记录；首张开始回执在 G0 之后；推送与 PR 在确认点 2 之前为 NOT RUN |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。实际记录 ticket_base、起始状态、provider/入口来源、验证结果、candidate_head、
审查范围与 findings；引用本 Issue 映射 verification，不另建证据权威。
<!-- execution-evidence:end -->

语义摘要仅排除图中的 Status 单元、updated 与这段成对标识的执行证据；原始全文摘要另存审计。

## 部署与回滚

没有部署影响。回滚见 spec「风险与回滚约束」：合并前追加 revert 提交；合并后开新 Issue 追加修正版发布包，不改已发布历史。
