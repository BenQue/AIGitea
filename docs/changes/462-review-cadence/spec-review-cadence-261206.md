---
issue: 462
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/462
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
  - shared-core
depends_on:
  - 460
git_scope:
  - docs/changes/462-review-cadence/summary-review-cadence-261206.md
  - docs/changes/462-review-cadence/spec-review-cadence-261206.md
  - docs/changes/462-review-cadence/plan-review-cadence-261206.md
  - docs/changes/462-review-cadence/verification-review-cadence-261206.md
  - skills/aisoft-platform/references/route-policy.md
  - skills/aisoft-platform/references/execution-adapter.md
  - skills/aisoft-platform/references/greenfield-planning.md
  - skills/aisoft-platform/SKILL.md
  - skills/aisoft-matt-workflow/SKILL.md
  - skills/issue-session-flow/SKILL.md
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 08-双工具共存与实施.md
  - GLOSSARY.md
  - docs/agents/issue-tracker.md
  - templates/docs/agents/issue-tracker.md
  - templates/docs/changes/_template/verification.md
  - codex/config/change-template-sync.json
  - codex/runtime/aisoft_loop/review_candidate.py
  - codex/runtime/tests/test_review_candidate.py
  - codex/runtime/tests/test_session_contract.py
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
branch: change/462-review-cadence
created: 2026-12-06
updated: 2026-12-06
---

# Spec：代码审查按风险分档，开发阶段改为阶段审查

## 目标与原因

负责人 2026-12-06 在项目线程问：「关于代码审核，我觉得是否每个 issue 都进行审核的频次过高？是否在开发进行一阶段后，再进行审核？」协调会话提议按风险分档：开发阶段的项目单个 Issue 只跑自测和 CI，到阶段节点做一次整体审核；生产项目的 small 并进阶段审核；生产项目的 complex 与平台仓的流程规则、发布包改动保留逐个审核。阶段审核要定清触发点、范围和修复归属。负责人回复「可以」，同意开票，等 #460 合并后再实现。

现行合同（2026-12-06 核对 `main` = `0ea0126b`）里，开发阶段的审查分散在四处，而且都是逐票或更细：

1. Codex 按计划执行时用 Matt `implement`，它每张 Txx 收尾都跑一次两轴 `/code-review`（两个并行子代理）；`execution-adapter`「Matt 候选与双轴审查」给这类执行单元规定了固定候选的审查程序，`review-candidate` 的候选包对 `implement` 入口固定列出 Standards、Spec 两轴。
2. Claude、Cursor 的 superpowers `executing-plans` 收尾跑一次整分支终审。
3. 路由表「默认入口」把 `requesting-code-review` 或 Matt `code-review` 列为项目仓的代码审查入口，会话常把它当成每票必做。
4. #460 给开发阶段项目加可选角色绑定，其中 `code_reviewer` 让每张开发类 Issue 在开 PR 之前再做一次另一方代码审查。

同时没有「一个阶段审一次」的规则：阶段审查何时做、审哪段 diff、谁来修、记在哪里都没有落点。首次生产发布之前也没有任何一次独立审查是必做的。

本票把代码审查写成一张按风险分档的规则，开发阶段的逐票审查改为阶段审查，生产阶段与平台仓的逐票审查保持不变。

### 思路来源

负责人知识库（只读）词条「编码智能体的验证与信任」：门槛可以分层，静态检查、测试、实机运行、风险评估逐层通过；不让模型评判自己的结果，优先用能立即运行的外部裁判；审查发现的问题回头变成一条规则或一个检查。本票据此让开发阶段每票只靠测试与 required CI 这类外部裁判，把独立审查集中到阶段节点，并在阶段审查里记下可以变成测试或 lint 的同类发现。

### 授权与基线

- 2026-12-06 负责人在项目线程对按风险分档的提议回复「可以」，并同意开 Issue、等 #460 合并后实现。本 spec 是那份提议的正式合同，确认点 1 批准后生效。
- change_base 是 broker `git.fetch.main` 读回的 `origin/main`。开票时为 `0ea0126ba9adf15d80b402a810546ed89b78558f`。#460 于 2026-12-06 由负责人合并（PR #463），再次 fetch 读回 `3a4e95d6e261b9ba84436e737adb1672fbe1ad2a`；本分支从未推送、也没有开始回执，三笔合同提交 rebase 到它之上，change_base 以它为准，本 spec 的引用与 `git_scope` 已对齐 #460 合并后的实际文字。基线最新发布包为 1.26.0。
- exact branch `change/462-review-cadence`，worktree `/private/tmp/issue-462-review-cadence`。确认点 1 之前的写者是本线程的 Claude Code 会话 `6505f88a-5c7c-4edf-88bc-d420bbb51172`（claim 结果 `created`）。
- 硬前置 #460：两票都改路由表、`03` §7、`issue-session-flow` 与 `test_session_contract.py`，并且路由表的字节摘要会进入开始回执。

### 证据分层

| 层 | 本票能证明什么 | 当前状态 |
|---|---|---|
| 源码合同 | 路由表、分册、技能、执行适配与 tracker 模板对三档、阶段审查三件事和与 #460 的对齐写法一致；钉子测试通过并经变异反证 | 未开始 |
| runtime | 开发阶段 complex 的候选包不再列审查轴；其它路由的候选包不变 | 未开始 |
| 发布包 | 追加一个版本，历史不变 | NOT RUN |
| required CI | 远端 `CI / verify (pull_request)` | NOT RUN，PR 之后才有 |
| 安装 | Mac 上两侧技能落点的实际字节 | 合并后由负责人重装再读回，不在本票授权内 |
| 项目采用 | 开发阶段项目真正跑一次阶段审查 | 不在本票范围；第一次实际阶段审查的结果反过来校准本规则 |

## 方案与决策

1. **按仓库交付阶段与判级分三档。** 开发阶段（`change_control: development`，路由 R2 与开发阶段的 R5）、生产 small（`production` 且 R5）、生产 complex（`production` 且 R3、R4，平台仓全部 complex 都在这一档）。平台仓是生产阶段，它的流程规则、技能、发布包改动按强制 complex 判级，所以「平台仓逐个审核」不需要另写一档，在生产 complex 一档里点名即可。
2. **开发阶段每票不做代码审查。** 不做另一方独立审查，也不执行实现技能自带的审查步骤：Matt `implement` 末尾的 `/code-review`、superpowers `executing-plans` 的整分支终审，以及按默认入口另跑的 `requesting-code-review` 或 Matt `code-review`。每票只跑测试、`@completion` 核验与 required CI。开发阶段含高风险 flag 的 Issue 同样不逐票审；负责人明确要求某张 Issue 逐票审时照办，写进它的合同。
3. **生产 small 不变。** 现在就不逐票审（`human-merge`）；做阶段审查时它们计入累计范围。生产阶段仓库不设强制的阶段审查触发点，负责人要求时才做，所以本票不给生产 small 新增任何必做的审查。
4. **生产 complex 不变。** 平台仓照旧由另一方只读交叉审查（`03` §7，S1 时加安全审查）；项目仓 R3 照旧按 P1 跑 `code-review`；项目仓 R4 照旧 `human-merge`。路由表 R1–R5、细化规则与 review 列一字不改。
5. **阶段审查的触发点。** 开发阶段有三个：规划阶段收口（greenfield-planning §5 的阶段结果核对）、负责人指定的里程碑、首次生产发布前。第三个是硬性的：把 `change_control` 切到 `production` 的 Issue（`03` §1）合并之前，必须已有一次阶段审查覆盖到它的 change_base，阻断发现已修复或由负责人裁决接受。这样任何代码进入生产之前都至少经过一次独立审查。
6. **阶段审查的范围。** 上次阶段审查的终点锚到本次终点锚之间 `main` 的累计 diff。终点锚取开审时 broker `git.fetch.main` 读回的 `origin/main`，两个锚点写 40 位 SHA。首次阶段审查的起点是仓库首个提交，或负责人指定并写明理由的提交（例如导入既有代码时）。累计 diff 太大时可以按模块或 Issue 拆成几份审查包，每份都要 PASS。生产阶段做阶段审查时，已逐票审过的改动不再逐行审，只看跨 Issue 影响。
7. **修复归属。** 承载阶段审查的 Issue 的会话负责修，审查方只读。阻断发现属于被审 Issue 已批准合同之内（与 spec 或验收不符的缺陷）时在承载 Issue 里修，开发阶段批次 Issue 按 `03` §1 先追加条目、验收与 `git_scope`；需要改合同、加功能或属于下一阶段的发现开新 Issue，记进阶段记录的剩余缺口。复审只看修复 diff 与上一轮发现；两轮后仍 FAIL，把剩余发现交负责人裁决。反复出现的同类发现另记一条测试或 lint 规则候选，由人决定是否采纳。
8. **承载与记录。** 阶段审查由一张 Issue 承载：规划阶段的收口 Issue、切换到 `production` 的 Issue，或负责人要求时开的审查 Issue。承载 Issue 在 `required_docs` 声明 `verification`，记录写进它映射的 `verification` 的 `## 交叉审查` 表，轮次写 `阶段-N`，表下写范围的两个锚点与覆盖的 Issue。规划阶段记录模板加一行「阶段审查」，写范围、审查方、结论与记录位置，下一次阶段审查从这里取起点。不新建跨 Issue 的记录文件，不新增 summary 字段。
9. **审查方。** 不是被审代码的实现 provider，按 provider 判定（与 #460 一致）。实现 provider 取各 Issue summary 的 `route_provider`，绑定 `roles` 时取 `roles.implementer`。范围里有多个实现 provider 时，按 Issue 分给各自的另一方，或交给不在其中的第三个已登记 provider。型号按 tier `frontier`（`08` §7.3）。
10. **与 #460 对齐。** 开发阶段的 `roles.code_reviewer` 缺省为 `none`，由阶段审查覆盖；负责人明确要求逐票审时才绑定。#460 的九条校验不变：开发阶段 R2 的 review 是 `human-merge`，第 7 条本来就允许 `none`，所以不需要改 runtime 校验。`plan_reviewer`（方案审查）不在本票范围，照 #460 执行。
11. **runtime 只改一处。** `review-candidate` 的候选包对 `implement` 入口或含 `code-review` 的路由固定列出 Standards、Spec 两轴。路由 `process` 为 `complex-development` 时改为空列表，其余不变，机械检查（祖先、净 diff、遗漏、身份）照旧。这样工具输出与「开发阶段每票不审」一致，不让会话照着候选包去跑审查。
13. **保留的逐票审查加两条（负责人在确认点 1 选 B）。** 只管记入 verification `## 交叉审查` 表的代码审查轮次，即 `03` §7「交叉审核」与绑定了 `code_reviewer` 的逐票审查；方案审查（#460）与阶段审查（决策 7）各按自己的规则。第一条，第 3 轮仍 FAIL 时写者停下，把剩余发现、各轮结论与建议交负责人裁决：继续修复并复审、接受为非阻断并记为 residual，或改合同；裁决原话写进 verification，之后的轮次照常记录。第二条，PASS 之后只改本 Issue 映射 verification 与审查证据索引本票一行的提交，不再算一轮审查，由同一只读审查会话做记录核对：diff 只动这两份文件、记录与审查原输出一致、没有改写更早的结论。记录核对结论与它核对的最终 head 写进确认点 2 候选与 Issue 评论，不回写仓库。集成 `main` 之后的复审不在这一条里，照旧审。
12. **治理文字在首张开始回执之前应用。** 路由表的字节摘要进开始回执，所以全部治理文字放在确认点 1 之后、首张票之前的治理步骤 G0 里独立应用，commit 后 STOP；全新会话接手后再做 runtime 与发布（plan「治理步骤 G0」）。负责人后来批准并入 #460 代码-1 的两条技能措辞 nit，由 T01 与 T02 之间的独立受控步骤 G1 应用（见「已确认的决定」第 5 条）；G1 不改路由表、plan 的语义内容与 `git_scope`，已有回执不受影响。交叉审查代码-1 的 6 条发现由负责人裁决在 T02 进行中的独立受控步骤 G2 修复（见「已确认的决定」第 6 条），约束与 G1 相同，并且 T02 沿用原开始回执。代码-2 指出单 Issue 阶段那条没修完，由同一批准范围内的独立受控步骤 G3 补完（见「已确认的决定」第 6 条）。

## 范围与非范围

### 要改的

| 文件 | 改动 |
|---|---|
| `skills/aisoft-platform/references/route-policy.md` | 新增「审查节奏」一节：两种审查的定义、三档表、阶段审查三件事、承载与记录、审查方、与角色绑定；「必用与禁用」的全局义务加一条开发阶段阶段审查，「禁用与限制」加一条开发阶段不执行实现技能自带的审查步骤；「默认入口」代码审查一行注明开发阶段改为阶段审查；#460 的「角色（可选）」注明开发阶段 `code_reviewer` 缺省 `none`；「审查节奏」写决策 13 的轮次上限与记录核对 |
| `03-Issue-Spec-Plan与单闸门开发流程.md` | §1「开发阶段」的必行流程差异由三处改为四处，加「代码审查改为阶段审查」，「单向切换到生产」加阶段审查前置；§7「交叉审核」加决策 13 的轮次上限与记录核对；§7 在「交叉审核」之后新增「阶段审查（开发阶段）」小节，写触发点、范围、修复、记录，审查规则引用路由表；来历表加一行；G2 在该小节补首次阶段审查包含首个提交的初始树，并把生产 complex 按仓库分写：平台仓逐票交叉审查，项目仓 R3 跑 `code-review`、R4 是 `human-merge` |
| `skills/aisoft-platform/references/execution-adapter.md` | 「Matt 候选与双轴审查」与「逐票与整批审查」写明开发阶段只保留 BASE、候选与遗漏检查，不做两轴审查与整批终审，审查由阶段审查覆盖；G2 加例外：绑定了 `roles.code_reviewer` 的 Issue 仍在 `aisoft open-pr` 之前完成那次审查 |
| `skills/aisoft-platform/references/greenfield-planning.md` | §5 阶段结果核对加阶段审查；§7「当前阶段记录」模板加「阶段审查」一行；G2 写明单 Issue 阶段的阶段审查不进它自己的 PR，合并后另行承载；G3 收紧为合并后由本阶段的收口 Issue 或负责人指定的审查 Issue 承载，不推迟到下一阶段收口 |
| `skills/aisoft-platform/SKILL.md` | 「执行与审查适配」一句与「外部技能包边界」表的 task-done 一行注明开发阶段改为阶段审查；G1 把「会话本身的编排」里的「一 Issue 一会话」改为一个 Issue 会话只处理一个 Issue、写者可按合同交接；G2 在「执行与审查适配」一句加绑定了 `roles.code_reviewer` 的 Issue 除外 |
| `skills/aisoft-matt-workflow/SKILL.md` | Codex 执行 Txx 的步骤注明开发阶段跳过 Matt `implement` 的 `/code-review` 一步 |
| `skills/issue-session-flow/SKILL.md` | 调度会话的阶段收口安排阶段审查；`confirm: 1` 一节注明开发阶段开 PR 前不做逐票代码审查；确认点 2 的「交叉审查」行带记录核对结论，「只在这些情况暂停」加交叉审查第 3 轮仍 FAIL；G1 把「派单」的「唯一的例外」改为两种例外，写明只读审查会话由当前写者或负责该 Issue 的会话开；G2 分开写启动时机：方案审查在确认点 1 之前开，代码审查与阶段审查按已批准合同开 |
| `08-双工具共存与实施.md` | §5 技能映射表 `implement` 一行注明开发阶段不做两轴审查；来历表加一行 |
| `GLOSSARY.md` | 新增「阶段审查」「审查节奏」「记录核对」三条，「交叉审核」一条补「生产阶段逐票」与第 3 轮交负责人；G2 把「审查节奏」的生产 complex 按仓库分写 |
| `docs/agents/issue-tracker.md`、`templates/docs/agents/issue-tracker.md` | Matt 候选两轴审查一句补开发阶段例外，两份保持同字节；G2 改为只跳过逐票审查与实现技能自带的审查，绑定了 `roles.code_reviewer` 的 Issue 仍在开 PR 前完成那次审查 |
| `codex/runtime/aisoft_loop/review_candidate.py` | `review_axes` 在路由 `process` 为 `complex-development` 时为空列表 |
| `codex/runtime/tests/test_review_candidate.py` | 开发阶段 complex 的候选包不列审查轴；生产 `implement` 入口仍列两轴；变异反证 |
| `codex/runtime/tests/test_session_contract.py` | 钉住三档、阶段审查三件事、首次生产发布前的硬性前置、开发阶段不执行实现技能自带审查、生产 complex 与平台仓逐票审查不变（正向断言）、第 3 轮交负责人与记录核对，带变异反证；G2 加钉代码-1 的 6 条：审查会话的启动时机、单 Issue 阶段、项目仓 R4 仍是 `human-merge`、绑定的审代码不被跳过、首次范围含首个提交、阻断发现的处置与记录不改写 |
| `usage/bundle.json` | 按规则追加一个发布版本（#460 之后的下一个未占用版本，预计 1.27.0） |
| `templates/docs/changes/_template/verification.md`、`codex/config/change-template-sync.json` | 模板开头的条件注释与「交叉审查」节说明加：承载阶段审查的 Issue 保留本节，轮次写 `阶段-N`，表下写范围两个锚点与覆盖的 Issue；G2 加首次以首个提交为起点锚时包含其初始树；改完刷新模板 digest |
| `docs/governance/review-evidence-index.md` | 本票交叉审查一行（平台仓没有必做的阶段审查，说明不改） |
| 本目录四份映射文档 | 合同与证据 |

### 不纳入

- 不改路由表推导表 R1–R5、细化规则、文档义务表、route 八键与取值闭集，不改 `route_policy.py` 与 `contract.py`，现有 route 卡解析结果不变。
- 不加阶段审查的自动化工具或机器闸门（例如在切换 Issue 上自动核对阶段审查记录）。试运行先靠合同与钉子测试，第一次实际阶段审查之后再决定要不要做成检查。
- 不改人的确认点、合并与部署授权，不改 `AGENTS.md` 与 ADR 0001（它们写的是「complex 平台变更由未参与实现的一方独立审查」，本票不动）。
- 不改外部技能包原文，只在平台合同里约束用法。
- 不追溯历史 Issue。进行中的 Issue 按批准时的合同完成，包括已批准、绑定了 `code_reviewer` 的 Issue。
- 不在本票跑一次真实的阶段审查。
- 轮次上限不追溯：已有轮次的历史记录不改，进行中的 Issue 从下一轮起适用。

## Acceptance criteria

- [ ] AC-1 三档：路由表「审查节奏」写全两种审查的定义、三档表、阶段审查三件事、承载与记录、审查方；R1–R5、细化规则、文档义务表与 route 八键取值闭集逐字不变，`resolve-route` 对既有 Issue 的读回不变。
- [ ] AC-2 开发阶段：路由表、`03`、`execution-adapter`、三个技能、`08` 与 tracker 模板一致写明开发阶段单个 Issue 只跑测试、`@completion` 与 required CI，不做另一方审查，也不执行实现技能自带的审查步骤；负责人明确要求时可以逐票审。
- [ ] AC-3 硬性前置：`03` §1「单向切换到生产」与路由表写明切换到 `production` 的 Issue 合并前，必须有一次覆盖到它 change_base 的阶段审查，阻断发现已修复或由负责人裁决接受。
- [ ] AC-4 生产不变：`03` §7「交叉审核」、路由表 review 列、P1、S1 的逐票审查义务字面不变；钉子测试正向钉住「生产 complex 与平台仓逐票审查」。
- [ ] AC-5 记录：阶段审查记在承载 Issue 的 verification `## 交叉审查` 表，轮次写 `阶段-N`，表下写两个 40 位锚点与覆盖的 Issue；greenfield-planning 的阶段记录模板有「阶段审查」一行；change 的 verification 模板写明承载阶段审查的 Issue 保留「交叉审查」节，模板 digest 已刷新并通过校验。
- [ ] AC-6 runtime：路由 `process` 为 `complex-development` 时 `review-candidate` 的 `review_axes` 为空列表；`complex-production` 的 `implement` 入口与含 `code-review` 的路由仍是 Standards、Spec；机械检查不变；单测覆盖三种情况，并经变异反证。
- [ ] AC-7 与 #460 一致：路由表「角色（可选）」注明开发阶段 `code_reviewer` 缺省 `none`、由阶段审查覆盖；#460 的九条校验与既有测试不改断言。
- [ ] AC-8 发布与回归：发布包追加一个版本，`usage-bundle.sh --verify --baseline-ref origin/main` 通过；全量单测与 `bash codex/tests/smoke.sh` 通过；两份 issue-tracker 同字节。
- [ ] AC-9 流程：治理文字只在 G0 改，G0 独立 commit 后 STOP，首张开始回执在 G0 之后；平台仓 complex 交叉审查由 Codex 只读完成并记入 verification 与审查证据索引；判级投影读回 `projected`；推送与 PR 不早于确认点 2。
- [ ] AC-10 轮次与记录核对：路由表「审查节奏」、`03` §7「交叉审核」、`issue-session-flow` 与 GLOSSARY 一致写明，记入交叉审查表的代码审查第 3 轮仍 FAIL 时交负责人裁决（三种裁决），PASS 之后只改 verification 与审查证据索引本票一行的提交只做记录核对、不计轮次，记录核对结论进确认点 2 候选与 Issue 评论；集成 `main` 之后的复审照旧；钉子测试钉住并经变异反证。

## 场景与反例

| 场景 | 应当 | 不应当 |
|---|---|---|
| 开发阶段项目的批次 Issue，Codex 按 `$implement #N Txx` 执行 | 每张 Txx 跑测试与验证，固定候选、查遗漏；跳过 `/code-review`；Issue 收尾跑 `@completion` 与 required CI 后开 PR | 每张 Txx 派两个审查子代理；开 PR 前再找另一方审一遍 |
| 开发阶段项目的批次 Issue，Claude 用 `executing-plans` 执行 | 各 Task 跑测试；收尾不做整分支终审，跑 `verification-before-completion` 与 CI | 照技能默认派一个终审子代理 |
| 开发阶段 Issue 含 `security` flag | 照样不逐票审；负责人明确要求时逐票审，写进合同 | 会话自行决定加审 |
| 开发阶段一个规划阶段全部 Issue 合并 | 收口 Issue 承载阶段审查：范围 = 上次锚点到当前 `origin/main`，另一方只读审，阻断发现由收口 Issue 修 | 不审就进入下一阶段；把修复塞给已关闭 Issue 的会话 |
| 把 `change_control` 切到 `production` 的 Issue | 合并前已有覆盖到其 change_base 的阶段审查，阻断发现已修复或负责人裁决接受 | 未经任何独立审查就切换并发布 |
| 阶段范围里有 Codex 和 Claude 各自实现的 Issue | Codex 实现的部分由 Claude 审，Claude 实现的部分由 Codex 审；或交给不在其中的第三个已登记 provider | 由 Codex 一次审完全部（其中一部分是它自己写的） |
| 阶段审查发现需要新功能才能解决 | 开新 Issue，记进阶段记录的剩余缺口 | 在承载 Issue 里扩范围 |
| 生产项目的 small Issue | 照旧不逐票审，`human-merge` | 为它新开阶段审查；把它升成 complex 来审 |
| 平台仓的 complex（规则、技能、发布包、runtime） | 照旧由另一方逐票交叉审查 | 以「平台改动也可以阶段审」为由跳过 |
| 已批准且绑定了 `code_reviewer` 的进行中 Issue | 按批准时的合同完成 | 中途删掉审代码一步 |
| 平台仓 complex 交叉审查第 3 轮仍 FAIL | 写者停下，把剩余发现、各轮结论与建议交负责人裁决，裁决原话写进 verification | 自行继续第 4、第 5 轮；自行把阻断发现降为非阻断 |
| 交叉审查 PASS 之后只追加 verification 与证据索引一行 | 同一审查会话做记录核对，不计轮次 | 为记录提交再开一轮完整审查 |
| 交叉审查 PASS 之后集成了 `main` | 照旧复审集成后的 head | 当成记录提交只做核对 |
| 开发阶段 `review-candidate` 候选包 | `review_axes` 为空，机械检查照常 | 列出 Standards、Spec 引导会话去审 |

## 风险与回滚约束

- **缺陷在阶段内累积。** 开发阶段每票不审，问题可能到阶段审查才暴露，修复成本更高。缓解：测试与 required CI 每票照跑；阶段可按模块拆审查包；首次生产发布前的阶段审查是硬性的，代码进入生产前至少有一次独立审查；第一次实际阶段审查之后按结果校准。
- **累计 diff 太大，审查质量下降。** 缓解：允许拆审查包，每份都要 PASS；起点可由负责人指定。
- **规则被误读成「平台仓也可以阶段审」。** 缓解：生产 complex 一档点名平台仓，钉子测试正向钉住逐票审查不变。
- **与 #460 的文字冲突。** 本票在 #460 合并后重放到新 `main`，按合并后的实际文字对齐。只要需要改 #460 已定的决定（九条校验、方案审查、交接），就停下交负责人，不在本票改。
- **治理文件与开始回执。** 全部治理文字在 G0 改，commit 后 STOP；G0 之后需要再改治理文字就停下升级。
- **发布包版本。** 版本在 T02 发布时按 `origin/main` 上最新已发布版本取下一个；版本号在开始回执之后被占用时停下升级，不改写已记录的提交。
- **回滚。** 合并前追加 revert 提交即可。合并后回滚要开新 Issue，追加一个修正版本的发布包恢复逐票审查文字，不改已发布历史；runtime 改动只影响候选包的 `review_axes`，可单独还原。

## 接口、数据与兼容性影响

### 路由表「审查节奏」（G0 写入，措辞以 G0 实际文字为准）

两种审查：

- **逐票审查**：一张 Issue 开最终 PR 之前，另一方 provider 只读审它自己的 diff。
- **阶段审查**：在阶段节点，另一方 provider 只读审上次阶段审查以来 `main` 的累计 diff。

两种都不授予权限，不增加人的确认点，不替代 required CI 与人的合并。

| 档 | 条件 | 逐票审查 | 阶段审查 |
|---|---|---|---|
| 开发阶段 | `change_control: development` | 不做；只跑测试、`@completion` 与 required CI，也不执行实现技能自带的审查步骤；负责人明确要求时才做 | 必做；首次生产发布前硬性 |
| 生产 small | `production` 且 R5 | 不做（`human-merge`） | 负责人要求时做，计入累计范围 |
| 生产 complex | `production` 且 R3、R4，包括平台仓全部 complex | 照旧：平台仓按 review 列另一方交叉审查；项目仓 R3 按 P1 跑 `code-review` | 负责人要求时做，已逐票审过的只看跨 Issue 影响 |

阶段审查的触发点、范围、修复、承载与记录、审查方按「方案与决策」第 5 至第 9 条写。

### 阶段审查记录格式

承载 Issue 的 `verification` 沿用 `03` §7 的固定表，轮次写 `阶段-N`：

```text
| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
| 阶段-1 | <被审范围的实现 provider> | <审查方 provider、型号与推理强度> | <终点锚 40 位> | PASS/FAIL | <发现与处置> |

审查范围：<起点锚 40 位>..<终点锚 40 位>（main）；覆盖 Issue：#a、#b；审查包：<如拆分，逐份列出>
```

规划阶段记录模板新增一行：

```text
- 阶段审查：<范围两个锚点>、<审查方>、<结论>、<记录位置>（开发阶段必填；首次生产发布前必须覆盖到切换 Issue 的 change_base）
```

### runtime

`review_candidate.review_candidate()` 输出的 `review_axes`：

| 路由 `process` | 执行入口或技能 | `review_axes` |
|---|---|---|
| `complex-development` | 任意 | `[]` |
| `complex-production` | `implement` 或含 `code-review` | `["Standards", "Spec"]`（不变） |
| 其它 | 其它 | `[]`（不变） |

`validate_reviews` 的逻辑不变：轴为空时只接受空的审查列表。

### 兼容性

- 不写新 front matter 字段，不改 summary 模板，现有 summary 与 route 卡解析不变。
- 已采用的项目按自己 pin 的发布包执行；升级到新版本后，开发阶段才按新规则不再逐票审。
- 已在途、按旧合同批准的 Issue 照旧完成。

## 已确认的决定

1. 2026-12-06 负责人对按风险分档的提议回复「可以」：开发阶段改为阶段审查；生产 small 并进阶段审查；生产 complex 与平台仓的流程规则、发布包改动保留逐个审核；阶段审查定清触发点、范围与修复归属；等 #460 合并后实现。
2. 本 spec 对提议的具体读法：开发阶段连实现技能自带的审查步骤也不做（决策 2）；生产 small 不新增必做审查（决策 3）；首次生产发布前的阶段审查是硬性的（决策 5）；开发阶段 `code_reviewer` 缺省 `none`（决策 10）。确认点 1 的候选逐条列出这几点，负责人批准时未提异议。
3. 2026-12-06 负责人在本票线程回复「按你的推荐 B，本会话的复杂程度，我认为推理强度 xhigh 是可以接受的。」：批准合同，选 B，保留的逐票审查加第 3 轮交负责人与记录核对两条，写为决策 13 与 AC-10。
4. 同一回复裁决推理强度：路由 effort 仍为 max，本票各会话按 xhigh 执行可以接受，写进 summary `override_reason`，路由卡不改。
5. 2026-12-06 负责人在 #460 线程回复「两件需要我定的按你的建议。」，回应 #460 写者的建议：代码-1 的前两条技能措辞 nit 交 #462 顺带改，第 3 条 docstring 留给下一个动 `route_policy.py` 的批次。前两条是 `skills/issue-session-flow/SKILL.md` 的「唯一的例外」容易读成只有当前写者能开审查会话，以及 `skills/aisoft-platform/SKILL.md` 的「一 Issue 一会话」与换写者的表述不一致。治理文字已在 G0 冻结，二者由 T01 与 T02 之间的独立受控步骤 G1 应用；G1 同时补齐 G0 漏改、本 spec「要改的」已写明的两处：`aisoft-platform` 的 task-done 一行与 GLOSSARY「交叉审核」的「生产阶段逐票」。
6. 2026-12-07 负责人在本票线程回复「A」，回应交叉审查代码-1 FAIL（6 条 P2）后给出的两个选项：在本票加独立受控步骤 G2 修完 6 条、路由表不动，之后重发 1.27.0、重跑全量单测、smoke 与判级读回，再交 Codex 第 2 轮。G2 不改路由表、plan 的语义内容、summary 与 `git_scope`，T01 完成记录与 T02 开始回执照旧有效；代码-1 第 3、5 条要求的澄清写在 `03` 与模板，不进路由表。交叉审查代码-2 判第 2 条仍未解决（§5 允许把审查推迟到下一阶段收口），它属于这次批准要修完的 6 条，由独立受控步骤 G3 补完，约束与 G2 相同；代码-2 新增的 P3（1.27.0 发布说明扩大了逐票交叉审查范围）在 T02 同号重发时改发布说明。

## 未决问题

无。确认点 1 的唯一未决项（保留的逐票审查是否加轮次上限）已由负责人选 B，见「已确认的决定」第 3 条。
