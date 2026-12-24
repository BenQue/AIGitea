"""Skill and runbook phrases the session flow depends on.

Moved out of test_routine_merge.py when the routine merge operation left main
(#391, ADR 0002); the routine broker and eligibility tests went with it.
"""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).parents[2]


class SessionContractTests(unittest.TestCase):
    # #379: one skill source for every provider. These pins used to exist twice
    # (an English Codex copy and a Chinese Claude copy); they now guard the
    # single merged text under skills/.
    SESSION_FLOW = "skills/issue-session-flow/SKILL.md"
    PLATFORM = "skills/aisoft-platform/SKILL.md"
    ROUTE_POLICY = "skills/aisoft-platform/references/route-policy.md"
    EXECUTION_ADAPTER = "skills/aisoft-platform/references/execution-adapter.md"
    ISSUE_FLOW = "03-Issue-Spec-Plan与单闸门开发流程.md"
    CONFIRM_1 = "## 确认点 1：合同/启动"
    CONFIRM_2 = "## 确认点 2：准备提交最终 PR"
    COMPLETION = "## 收尾（人确认已合并后执行）"
    COORDINATION = "## 跨项目协调工作区（可选）"

    def test_session_flow_keeps_only_contract_start_and_pr_confirmations(self):
        content = self._source(self.SESSION_FLOW)
        self.assertIn(self.CONFIRM_1 + "\n", content)
        self.assertIn(self.CONFIRM_2 + "\n", content)
        # #391: routine merge left main, so the auto-merge authorization marker must not return.
        self.assertNotIn("允许受控自动合并", content)
        self.assertNotIn("routine-auto", content)
        self.assertNotIn("是否确认归档", content)
        self.assertNotIn("confirm archival", content)

    def test_development_phase_keeps_only_confirmation_point_1(self):
        # #440: route confirm 1 (change_control development) skips confirmation point 2.
        content = self._source(self.SESSION_FLOW)
        self._require(
            self._section(content, self.CONFIRM_2),
            "**开发阶段跳过本节**：route 卡 `confirm: 1`",
            "读回 `projected` 后直接 `aisoft open-pr`",
        )
        self._require(
            self._section(content, self.CONFIRM_1),
            "开发阶段 route 卡 `confirm: 1` 时它另外授权本 Issue exact 分支的 push 与唯一最终 PR，仍不授权 merge 或 deploy。",
        )
        policy = self._source("skills/aisoft-platform/references/route-policy.md")
        self._require(policy, "| C1 | `change_control: development` | confirm 改为 `1` |",
                      "`complex-production` 只能配 `confirm: 2`。")

    def _source(self, relative_path):
        return (ROOT.parent / relative_path).read_text(encoding="utf-8")

    def _section(self, content, heading):
        self.assertIn(heading + "\n", content)
        return content.split(heading + "\n", 1)[1].split("\n## ", 1)[0]

    def _require(self, content, *rules):
        normalized = " ".join(content.split())
        for rule in rules:
            self.assertIn(rule, normalized)

    def _assert_confirmation_permissions(self, content):
        autonomy = self._section(content, "## approved 之后默认自主推进")
        self._require(
            autonomy,
            "确认点 2 通过后同样不再询问 push、唯一最终 PR 与 PR CI 修复。",
            "只有合同/启动确认不授权 push 或建 PR。",
        )
        before_pr_confirmation = autonomy.split("确认点 2 通过后", 1)[0]
        self.assertNotRegex(
            before_pr_confirmation.lower(), r"push|(?<![a-z])pr(?![a-z])|pull request"
        )
        self._require(
            self._section(content, self.CONFIRM_1),
            "它只授权合同内实现、测试和修复，不授权提交 PR、merge 或 deploy。",
        )
        self._require(
            self._section(content, self.CONFIRM_2),
            "在人确认之前不 push、不建 PR。",
            "候选文本不得包含自动合并 marker。",
            "PR 在 required CI 全绿后停在 `READY_FOR_REVIEW` 等人 merge。",
        )

    def _assert_classification_readback(self, content):
        self._require(
            self._section(content, self.CONFIRM_2),
            "`aisoft classify --verify N`",
            "用 exact Issue 编号，不用 `--range`。",
            "不是 `projected` 就不要进入待合并",
            "读到 `projection-missing` 或 `projection-mismatch` 就修复合同内的投影",
            "其它不可读结果作为 blocker 报告。",
            "`projection-window-closed` 是遗漏的证据，不是补写或覆盖的许可。",
        )
        self._require(self._section(content, self.COMPLETION), "不补写、不加 override")

    def _assert_terminal_apply(self, content):
        self._require(
            self._section(content, self.COMPLETION),
            "确认 merge commit **真实存在**于 `<target>`，",
            "`aisoft complete --project <id> --range <range>`",
            "`commits` 是这个 range 实际覆盖的 merge",
            "逐 Issue 行的 `commit` 是产出它的那条",
            "核对它就是第 1 步认定的那个 merge",
            "不是就说明范围瞄错了，重跑之前不要往下走",
            "用计划回给的 `pinned` 编号，不再传 `--range`",
            "--apply <pinned>",
            "`required_docs`",
            "`deployment_lifecycle`",
            "两个条件都由工具读取，不要自己判断该写 `completed` 还是 `deployed`",
            "计划里出现你不认识的 `reason` 时读 `detail`，它写着依据，绝不推断已部署。",
        )

    def _assert_backfill_paths(self, content):
        # #391: the Controller path left with the VM Loop; the session path is the only one.
        backfill = self._section(content, "## PR URL 回填")
        self.assertNotIn("Controller", backfill)
        self._require(
            backfill,
            # #408: one command opens the PR; backfill-pr-url stays for manual repair.
            "`aisoft open-pr N --title <标题> --body-file <正文文件>`",
            "不合格时不发任何 broker 请求",
            "同一 change 已有开放 PR 时 broker 返回原 PR，回填已是同值时不再提交",
            "用 broker `gitea.pull.create` 建 PR 后必须运行",
            "`aisoft backfill-pr-url N --pr-url <实际 PR URL>`",
            "把 PR 的 URL 写进映射 summary 的 `pr_url` 并把 `status` 推进到 `pr-open`，只提交这一份文档",
            "并经 broker 推送同一个 change 分支",
            "`pr_url` 只写在 summary 里，spec、plan 与 verification 不带它",
            "PR 存在之前留空、保持真实的 PR 前状态",
            "summary 没有声明 `pr_url` 或已经声明了另一个值时，工具拒绝并要求人决定",
            "回填后对更新过的 checkout 运行 `check-change-documents`。",
        )

    def _assert_shared_onboarding(self, content):
        development = self._section(content, "## 7. 会话开发接入")
        self._require(
            development,
            "所选工具的技能验收完成后启用",
            "push 与建 PR 只在第二确认点（最终 PR 提交确认）明确授权后经 broker 进行",
            "第一确认点仅批准合同/启动，不授权 push、PR、merge 或部署",
            "没有第二确认点，`approved` 同时授权本 Issue 分支的 push 与唯一最终 PR，仍不授权 merge 或部署",
        )
        self.assertNotIn("routine", development)
        acceptance = self._section(content, "## 8. 接入验收")
        self._require(
            acceptance,
            "每个所选工具（Claude、Codex）独立完成至少一个明确标注的真实 pilot",
            "一侧验收不替代另一侧",
        )
        completion = acceptance.split("### 合并后收尾\n", 1)[1].split("\n### ", 1)[0]
        self._require(
            completion,
            "证明 exact merge commit 已在主干后",
            "核对第一行 `commits` 与逐 Issue 的 `commit` 就是本次 exact merge",
            "用计划回给的 `pinned` Issue 编号运行",
            "--apply <pinned>",
            "不再传 `--range`",
            "终态判定由工具读取映射 summary 的 `required_docs` 与 manifest 的 `deployment_lifecycle`",
            "只有前者含 `verification` 且后者为 `application-deploy` 才等待部署",
            "`none` 与缺省 `application-deploy-selective` 到 `completed`",
            "`verification` 不等于部署",
        )

    def _assert_single_writer_push_readback(self, content):
        configuration = self._section(content, "## 3. 配置与认证")
        self._require(
            configuration,
            "每个 change 使用自己的 `issue-N-short-description` 隔离 worktree",
            "任何 commit 前 `git branch --show-current` 必须等于 exact `change/N-short-description`",
            "创建后立即用 `claim-worktree --branch <branch> --worktree <worktree>` 绑定本会话",
            "每次 broker push 透传同一个 `AISOFT_SESSION_ID`",
            "push 后必须核对返回的 `pushed_head` 与确认点 2 已验证的 SHA 相等，任何不匹配立即停止",
            "另一会话不得替该 worktree rebase/commit/checkout",
            "`scan-worktrees --repo <checkout>` 只读盘点",
        )

    def _assert_coordination_workspace(self, content):
        # #451: an optional coordination workspace is a legal place to coordinate,
        # never an access source, a second dispatcher or a writer for other projects.
        self._require(
            self._section(content, self.COORDINATION),
            "不授予任何访问权",
            "对其他项目缺省只读",
            "目标还没有 Issue 时写「待建票」，不编造编号",
        )

    def _assert_rejects_mutations(self, validator, content, mutations):
        for rule, replacement in mutations:
            with self.subTest(rule=rule, replacement=replacement):
                self.assertIn(rule, content)
                mutated = content.replace(rule, replacement, 1)
                self.assertNotEqual(mutated, content)
                with self.assertRaises(AssertionError):
                    validator(mutated)

    def _check_role_contract(self, path, heading, mutations):
        section = self._section(self._source(path), heading)

        def validate(content):
            self._require(content, *(phrase for phrase, _ in mutations))

        validate(section)
        self._assert_rejects_mutations(validate, section, mutations)

    def test_writer_handoff_requires_three_steps(self):
        mutations = (
            ("交出方提交全部改动，确认工作树干净", "交出方留下未提交的改动"),
            ("记下 exact branch、40 位 HEAD 与下一步，然后停写", "只转告下一步"),
            ("接手方核对 branch、HEAD 与干净的工作树", "接手方只核对 branch"),
            ("用自己的会话 id 执行 `claim-worktree --takeover`", "沿用交出方的会话 id"),
            ("读回 `taken-over`", "忽略接手结果"),
            ("交出方不得再写这个 worktree", "交出方可继续写这个 worktree"),
            ("旧会话 id 推送会被 `WORKTREE_OWNER_MISMATCH` 拒绝", "旧会话 id 仍可推送"),
        )
        for path, heading in (
            (self.SESSION_FLOW, "## change worktree 的单写者归属"),
            (self.ISSUE_FLOW, "#### 换写者（交接）"),
        ):
            with self.subTest(path=path):
                self._check_role_contract(path, heading, mutations)

    # #472: scope the checks to the instruction the reader will actually use.
    # These are contract tests, not evidence of a live message or archive.
    def test_planning_slices_by_deliverable_before_implementation(self):
        flow = self._section(self._source("skills/aisoft-matt-workflow/SKILL.md"), "## Per-Issue flow")
        link = "(../aisoft-platform/references/execution-adapter.md#拆票原则)"

        def validate(content):
            self.assertIn("\n4. ", content)
            planning, boundary, _ = content.split("\n4. ", 1)[1].partition("\n5. ")
            self.assertTrue(boundary)
            self._require(planning, "$to-tickets #N", "Apply the shared", link)

        validate(flow)
        self._assert_rejects_mutations(validate, flow, (
            (link, ""),
            ("Apply the shared", "Ignore the shared"),
            (link, "\n5. " + link),
        ))
        self._check_role_contract(self.EXECUTION_ADAPTER, "### 拆票原则", (
            ("可独立交付", "文件数量"),
            ("优先合为一票", "必须分票"),
            ("保留全部 AC", "仅保留部分 AC"),
            ("隔离要求", ""),
            ("不能为了启动下一票提前写 done", "可提前写 done"),
        ))
        self._check_role_contract(self.EXECUTION_ADAPTER, "## 开始、摘要与恢复", (
            ("追到已知历史例外", "不查历史例外"),
            ("记录首答漏项和补证", "用补证覆盖首答"),
        ))

    def test_review_reuse_requires_the_same_scope_and_valid_evidence(self):
        self._check_role_contract(self.EXECUTION_ADAPTER, "## 逐票与整批审查", (
            ("逐票审查与整批审查不能相互替代", "逐票审查替代整批审查"),
            ("固定 BASE/HEAD", "同一 HEAD"),
            ("范围、职责和适用合同都相同", "职责可以不同"),
            ("分支和 owner 未变", "分支不限"),
            ("无新反证时，复用有效审查", "有反证仍可复用"),
            ("旧 PASS 不能直接沿用", "旧 PASS 可直接沿用"),
            ("原审查会话核对", "免核对"),
        ))
        self._check_role_contract(self.EXECUTION_ADAPTER, "## 持久证据与治理交接", (
            ("首答、失败和审查原文", "最后结论"),
            ("部分验证不能记作完整 PASS", "部分验证可记 PASS"),
        ))

    def test_delegated_handoff_keeps_the_target_and_attempt_history(self):
        self._check_role_contract(self.SESSION_FLOW, "## 派单", (
            ("原调度会话的准确标识", "会话标题"),
            ("授权出处和报告责任", ""),
            ("不能改按独立开票处理", "改按独立开票处理"),
        ))
        self._check_role_contract(self.SESSION_FLOW, "## change worktree 的单写者归属", (
            ("不得跨写者 `--resume`", "可跨写者 `--resume`"),
            ("传递原调度目标", "另选会话"),
            ("已发消息、补发次数", "最后一次结果"),
            ("原写者停写、停发", "原写者继续发送"),
            ("复核授权覆盖自己后继承回报进度", "接手后从头发送"),
            ("不重置同一次交付", "重置次数"),
        ))
        self._check_role_contract(self.SESSION_FLOW, self.CONFIRM_1, (
            ("不能代替负责人的直接授权", "凭地址即可回报"),
        ))

    def test_report_delivery_precedes_archive_even_on_the_last_ticket(self):
        self._check_role_contract(self.SESSION_FLOW, "## 只在这些情况暂停", (
            ("及时按下文「送达与归档」", "等调度提醒后再按下文「送达与归档」"),
            ("收尾未完成时只能报告进展或阻塞", "收尾前任意回报"),
            ("不能发最终报告", "可以发最终报告"),
        ))
        closeout = self._section(self._source(self.SESSION_FLOW), self.COMPLETION)
        delivery = self._section(closeout, "### 送达与归档").split("\n### ", 1)[0]
        steps = (
            ("核实权限和目标", ("消息类别及回读的直接授权", "只向该原调度会话发送", "不能替代送达")),
            ("发送前查重", ("仓库、Issue、报告种类和完整交付 SHA", "任务、阶段和具体事件", "已有相符消息不重发")),
            ("回读送达", ("实际入站的消息原文", "派单或合法交接链上的执行者", "已读标志均不足", "无需用户或调度回复")),
            ("失败或中断先查收", ("超时也先查原目标", "仅当明确未送达", "尚未补发且授权仍有效",
                                  "最多自动补发一次", "补发后仍须回读", "保留现场，不补发")),
            ("归档前复核", ("仅在全部收尾条件满足", "最终报告已核实送达后归档", "不重复收尾或发信")),
        )

        def validate(content):
            intro, *items = re.split(r"(?m)^(?=\d+\. \*\*)", content)
            self._require(intro, "完成内容", "交付版本", "完整 merge SHA", "验证结果与证据入口",
                          "问题处置", "待决事项", "下一步", "明确独立的 Issue 无需调度地址",
                          "即使是末票", "主动向原调度发送最终报告", "不等提醒", "不能替代最终报告或触发归档")
            self.assertEqual(len(items), len(steps))
            for number, (item, (step, rules)) in enumerate(zip(items, steps), 1):
                self.assertTrue(item.startswith(f"{number}. **{step}。**"), step)
                self._require(item, *rules)

        validate(delivery)
        self._assert_rejects_mutations(validate, delivery, (
            ("明确独立的 Issue 无需调度地址", "所有 Issue 都无需调度地址"),
            ("主动向原调度发送最终报告", "等调度催促"),
            ("不能替代最终报告或触发归档", "演练也可触发归档"),
            ("3. **回读送达。**", "3. **归档前复核。**"),
            ("已核实送达后归档", "先归档再核实"),
            ("最多自动补发一次", "反复自动补发"),
            ("仅当明确未送达", "暂未查到就重发"),
        ) + tuple((rule, "") for _, rules in steps for rule in rules))

    def test_dispatcher_recovers_missing_reports_without_repeating_work(self):
        self._check_role_contract(self.SESSION_FLOW, "### 调度恢复与核收", (
            ("只补查已派发但缺回报的已知项", "重新扫描所有项目"),
            ("已关闭 Issue", "仅开放 Issue"),
            ("重复报告只核收一次", "每次到达都重新核收"),
            ("不得因收到回报自动批准、派新任务", "收报自动派单"),
            ("未找到报告不能断定从未发送", "未找到即证明未发"),
            ("补查也不能算主动送达", "补查可替代主动送达"),
        ))

    def test_role_policy_scope_and_review_rules(self):
        self._check_role_contract(self.ROUTE_POLICY, "## 角色（可选）", (
            ("开发阶段项目的开发类 Issue", "所有项目的 Issue"),
            ("已发布项目与日常运维 Issue 默认不绑定", "已发布项目与日常运维 Issue 默认绑定"),
            ("负责人明确说明时可以为特定 Issue 指派", "会话可以自行指派"),
            ("审查方与对应作者必须是不同 provider", "同一 provider 可以自审"),
            ("同一 worktree 同一时刻只有一个写者", "同一 worktree 可以有多个写者"),
            ("绑定角色的 complex 必须在确认点 1 之前完成方案审查", "确认点 1 之后再审方案"),
            ("small 不做方案审查，`plan_reviewer` 写 `none`", "small 也做方案审查"),
            ("最多两轮", "不限轮次"),
            ("未解决的发现原样列进确认点 1 候选，由负责人裁决", "未解决的发现由作者裁决"),
        ))

    def test_role_review_keeps_unbound_provider_pairings(self):
        mutations = (
            ("平台仓 complex 未绑定审代码方时", "所有项目未绑定审代码方时"),
            ("Claude 实现由 Codex 审", "Claude 实现由 Claude 审"),
            ("Codex 实现由 Claude 审", "Codex 实现由 Codex 审"),
        )
        for path, heading in (
            (self.ROUTE_POLICY, "## 角色（可选）"),
            (self.ISSUE_FLOW, "### 交叉审核（平台仓 complex，ADR 0001 D6）"),
        ):
            with self.subTest(path=path):
                self._check_role_contract(path, heading, mutations)

    def test_bound_roles_in_confirmations_and_development_pr(self):
        self._check_role_contract(self.SESSION_FLOW, self.CONFIRM_1, (
            ("只在 summary 绑定了 `roles` 时，在路由行下面加两行", "所有候选都加两行"),
            ("角色: 出方案 <provider> · 审方案 <provider|none> · 实现 <provider> · 审代码 <provider|none>",
             "角色: <provider>"),
            ("方案审查: <审查方 型号/推理强度 · 第 N 轮 · PASS/FAIL", "方案审查: <已审"),
        ))
        self._check_role_contract(self.SESSION_FLOW, self.CONFIRM_2, (
            ("绑定了审代码方时，审代码在 `aisoft open-pr` 之前完成", "开 PR 后再审代码"),
            ("结论写进 verification，并按「交叉审查」行格式写进 PR 通知", "只在会话里报告结论"),
            ("「交叉审查」行的审查方取 `roles.code_reviewer`", "「交叉审查」行的审查方取实现方"),
        ))

    # #462: code review by risk tier. The development stage moves per-Issue review to
    # stage review; production complex, the platform repository included, keeps it.
    REVIEW_CADENCE = "## 审查节奏"

    def _check_file_phrases(self, path, mutations):
        content = self._source(path)

        def validate(text):
            self._require(text, *(phrase for phrase, _ in mutations))

        validate(content)
        self._assert_rejects_mutations(validate, content, mutations)

    def test_review_cadence_tiers(self):
        self._check_role_contract(self.ROUTE_POLICY, self.REVIEW_CADENCE, (
            ("| 开发阶段 | `change_control: development` |", "| 开发阶段 | `change_control: production` |"),
            ("不执行实现技能自带的审查步骤", "照常执行实现技能自带的审查步骤"),
            ("| 生产 small | `production` 且 R5 | 不做（`human-merge`） |",
             "| 生产 small | `production` 且 R5 | 逐票审 |"),
            ("| 生产 complex | `production` 且 R3、R4，包括平台仓全部 complex | 照旧",
             "| 生产 complex | `production` 且 R3、R4，不含平台仓 | 照旧"),
            ("Matt `implement` 末尾的 `/code-review`、superpowers `executing-plans` 的整分支终审",
             "Matt `implement` 末尾的 `/code-review`"),
            ("开发阶段含高风险 flag 的 Issue 同样不逐票审", "开发阶段含高风险 flag 的 Issue 照旧逐票审"),
        ))
        self._check_role_contract(self.ROUTE_POLICY, "## 必用与禁用", (
            ("平台仓 complex 由未参与实现的另一方提供者只读交叉审查", "平台仓 complex 改为阶段审查"),
            ("开发阶段的仓库按「审查节奏」做阶段审查", "开发阶段的仓库照常逐票审查"),
        ))
        self._check_role_contract(self.ROUTE_POLICY, "## 角色（可选）", (
            ("开发阶段的 `code_reviewer` 缺省为 `none`，由「审查节奏」的阶段审查覆盖",
             "开发阶段的 `code_reviewer` 缺省为另一方 provider"),
        ))

    def test_stage_review_trigger_scope_fixer_and_record(self):
        self._check_role_contract(self.ROUTE_POLICY, self.REVIEW_CADENCE, (
            ("**触发点**：规划阶段收口", "**触发点**：负责人想起时"),
            ("把 `change_control` 切到 `production` 的 Issue 合并之前，必须已有一次覆盖到它 change_base 的阶段审查",
             "把 `change_control` 切到 `production` 的 Issue 合并之后补一次阶段审查"),
            ("上次阶段审查的终点锚到本次终点锚之间 `main` 的累计 diff", "本 Issue 的 diff"),
            ("两个锚点都写 40 位 SHA", "锚点写分支名"),
            ("承载阶段审查的 Issue 的会话负责修复，审查方只读", "审查方负责修复"),
            ("需要改合同、加功能或属于下一阶段的发现开新 Issue", "需要改合同的发现在承载 Issue 里一并改"),
            ("复审只看修复 diff 与上一轮发现，两轮后仍 FAIL 交负责人裁决", "复审不限轮次"),
            ("轮次写 `阶段-N`", "轮次写 `R-N`"),
            ("不是被审代码的实现 provider", "可以是被审代码的实现 provider"),
        ))
        self._check_role_contract(self.ISSUE_FLOW, "### 开发阶段（首次生产发布前）", (
            ("两个阶段的必行流程有以下四处不同", "两个阶段的必行流程有以下三处不同"),
            ("**代码审查改为阶段审查。** 单个 Issue 不做另一方代码审查，也不执行实现技能自带的审查步骤",
             "**代码审查改为阶段审查。** 单个 Issue 照常逐票审查"),
            ("切换 Issue 合并之前，必须已有一次覆盖到它 change_base 的阶段审查", "切换 Issue 合并之后再补阶段审查"),
        ))
        self._check_role_contract(self.ISSUE_FLOW, "### 阶段审查（开发阶段）", (
            ("平台仓按上一节逐票交叉审查", "平台仓也改为阶段审查"),
        ))
        planning = "skills/aisoft-platform/references/greenfield-planning.md"
        self._check_role_contract(planning, "## 5. 核对结果并滚动调整", (
            ("开发阶段（`change_control: development`）的阶段收口同时做一次阶段审查", "阶段收口不做审查"),
        ))
        self._check_role_contract(planning, "## 7. 最小模板", (
            ("- 阶段审查：<范围两个锚点、审查方、结论、记录位置；开发阶段必填", "- 阶段审查：<可选"),
        ))
        self._check_role_contract("templates/docs/changes/_template/verification.md", "## 交叉审查", (
            ("承载阶段审查的 Issue 同样保留本节", "承载阶段审查的 Issue 删除本节"),
            ("阶段审查轮次写 `阶段-N`", "阶段审查轮次随意"),
        ))

    def test_per_issue_review_round_cap_and_record_check(self):
        self._check_role_contract(self.ROUTE_POLICY, self.REVIEW_CADENCE, (
            ("第 3 轮仍 FAIL 时写者停下，把剩余发现、各轮结论与建议交负责人裁决", "第 3 轮仍 FAIL 时写者继续修复"),
            ("继续修复并复审、接受为非阻断并记为 residual，或改合同", "继续修复并复审"),
            ("不再算一轮审查，由同一审查会话做记录核对", "照常算一轮完整审查"),
            ("集成 `main` 之后的复审照旧算一轮", "集成 `main` 之后只做记录核对"),
        ))
        self._check_role_contract(self.ISSUE_FLOW, "### 交叉审核（平台仓 complex，ADR 0001 D6）", (
            ("第 3 轮仍 FAIL 时停下交负责人裁决", "第 3 轮仍 FAIL 时继续"),
            ("只做记录核对、不计轮次", "照常计轮次"),
        ))
        self._check_role_contract(self.SESSION_FLOW, "## 只在这些情况暂停", (
            ("交叉审查第 3 轮仍 FAIL", "交叉审查不限轮次"),
        ))
        self._check_role_contract(self.SESSION_FLOW, self.CONFIRM_2, (
            ("未绑定时开发阶段不做逐票代码审查，由阶段审查覆盖", "未绑定时开发阶段照常逐票审查"),
            ("记录核对结论与最终 head", "最终 head"),
        ))

    def test_development_stage_skips_skill_reviews(self):
        self._check_role_contract(self.EXECUTION_ADAPTER, "## Matt 候选与双轴审查", (
            ("开发阶段（路由 `process` 为 `complex-development`）只做第 1–4 步，不做第 5–6 步的两轴审查",
             "开发阶段照常做两轴审查"),
        ))
        self._check_role_contract(self.EXECUTION_ADAPTER, "## 逐票与整批审查", (
            ("开发阶段不做逐票与整批代码审查", "开发阶段照常做逐票与整批代码审查"),
        ))
        self._check_file_phrases("skills/aisoft-matt-workflow/SKILL.md", (
            ("skip Matt `implement`'s `/code-review` step and both axes",
             "run Matt `implement`'s `/code-review` step on both axes"),
        ))
        for path in ("docs/agents/issue-tracker.md", "templates/docs/agents/issue-tracker.md"):
            with self.subTest(path=path):
                self._check_file_phrases(path, (
                    ("skip per-ticket code review and the implementing skill's own reviews, including Matt `implement`'s `/code-review` step",
                     "keep per-ticket code review"),
                ))
        self._check_file_phrases(self.PLATFORM, (
            ("开发阶段不做逐票代码审查，改为阶段审查", "开发阶段照常逐票代码审查"),
        ))
        self._check_file_phrases("08-双工具共存与实施.md", (
            ("开发阶段不做两轴审查", "开发阶段照常两轴审查"),
        ))
        self._check_file_phrases("GLOSSARY.md", (
            ("| 审查节奏 |", "| 审查频率 |"),
            ("| 阶段审查 |", "| 阶段检查 |"),
            ("| 记录核对 |", "| 记录复审 |"),
        ))
        self._check_role_contract(self.SESSION_FLOW, "## 何时开调度会话", (
            ("调度会话安排阶段审查", "调度会话直接进入下一阶段"),
        ))

    def test_review_session_opener_and_one_issue_per_session(self):
        # #462 G1: the two wording findings from #460 code review round 1.
        self._check_role_contract(self.SESSION_FLOW, "## 派单", (
            ("例外有两种", "唯一的例外"),
            ("只读审查会话由当前写者或负责该 Issue 的会话开", "只读审查会话只能由当前写者开"),
            # #462 G2 (code-1 finding 1): plan review opens before approval (#460).
            ("方案审查在确认点 1 之前开", "方案审查在批准之后开"),
            ("代码审查与阶段审查按已批准合同开", "代码审查与阶段审查随时可开"),
        ))
        self._check_file_phrases(self.PLATFORM, (
            ("一个 Issue 会话只处理一个 Issue，写者可按合同交接", "一 Issue 一会话"),
        ))

    def test_platform_skill_and_glossary_name_review_tiers(self):
        # #462 G1: two spec rows that G0 left out.
        self._check_file_phrases(self.PLATFORM, (
            ("局部 complete 不替代平台最终另一 provider 新 HEAD 审查；开发阶段由阶段审查覆盖",
             "局部 complete 不替代平台最终另一 provider 新 HEAD 审查"),
        ))
        self._check_file_phrases("GLOSSARY.md", (
            ("平台仓 complex 必做的独立代码审查，生产阶段逐票进行", "平台仓 complex 必做的独立代码审查"),
        ))

    # #462 G2: the six findings of cross-provider code review round 1 (代码-1).
    def test_production_project_r4_stays_human_merge(self):
        # Finding 3: production complex keeps the route's review per repository.
        self._check_role_contract(self.ISSUE_FLOW, "### 阶段审查（开发阶段）", (
            ("项目仓按路由，R3 按 P1 跑 `code-review`，R4 是 `human-merge`，不新增逐票审查",
             "项目仓 R3、R4 都逐票审查"),
        ))
        self._check_file_phrases("GLOSSARY.md", (
            ("项目仓按路由（R3 跑 `code-review`，R4 是 `human-merge`）", "项目仓 R3、R4 都逐票审"),
        ))

    def test_bound_code_reviewer_survives_development_skip(self):
        # Finding 4: skipping skill reviews never drops a bound Issue-level review.
        bound = "an Issue that binds `roles.code_reviewer` still completes that review before `aisoft open-pr`"
        for path in ("docs/agents/issue-tracker.md", "templates/docs/agents/issue-tracker.md"):
            with self.subTest(path=path):
                self._check_file_phrases(path, (
                    (bound, "an Issue that binds `roles.code_reviewer` skips that review too"),
                ))
        self._check_role_contract(self.EXECUTION_ADAPTER, "## 逐票与整批审查", (
            ("绑定了 `roles.code_reviewer` 的 Issue 仍在 `aisoft open-pr` 之前完成那次审查",
             "绑定了 `roles.code_reviewer` 的 Issue 同样不审"),
        ))
        self._check_file_phrases(self.PLATFORM, (
            ("绑定了 `roles.code_reviewer` 的 Issue 除外", "绑定了 `roles.code_reviewer` 的 Issue 同样不审"),
        ))

    def test_single_issue_stage_and_first_stage_review_scope(self):
        # Finding 2: a single-Issue stage cannot carry a review of its own PR.
        planning = "skills/aisoft-platform/references/greenfield-planning.md"
        self._check_role_contract(planning, "## 5. 核对结果并滚动调整", (
            ("阶段审查不进它自己的 PR", "阶段审查随它自己的 PR 交付"),
            ("「阶段审查」一行写「待合并后审查」", "「阶段审查」一行留空"),
            # #462 G3 (code-2): the stage still closes with its own review.
            ("合并后由本阶段的收口 Issue 或负责人指定的审查 Issue 承载", "合并后计入下一阶段收口的累计范围"),
            ("不推迟到下一阶段收口", "可以推迟到下一阶段收口"),
        ))
        section = self._section(self._source(planning), "## 5. 核对结果并滚动调整")
        self.assertNotIn("计入下一次阶段审查", section)
        # Finding 5: the first review from the root commit covers that commit's tree.
        self._check_role_contract(self.ISSUE_FLOW, "### 阶段审查（开发阶段）", (
            ("范围包含该提交本身的初始树", "范围从该提交之后开始"),
        ))
        self._check_role_contract("templates/docs/changes/_template/verification.md", "## 交叉审查", (
            ("范围包含该提交本身的初始树", "范围从该提交之后开始"),
        ))

    def test_blocking_findings_and_record_integrity(self):
        # Finding 6: AC-3 blocking disposition and AC-10 record integrity.
        resolved = ("阻断发现已修复或由负责人裁决接受", "阻断发现可在发布后处理")
        self._check_role_contract(self.ROUTE_POLICY, self.REVIEW_CADENCE, (
            resolved,
            ("记录与审查原输出一致，没有改写更早的结论", "记录可以按新结论改写"),
        ))
        self._check_role_contract(self.ISSUE_FLOW, "### 开发阶段（首次生产发布前）", (resolved,))

    def test_session_flow_requires_exact_classification_readback_before_pr(self):
        content = self._source(self.SESSION_FLOW)
        self._assert_confirmation_permissions(content)
        self._assert_classification_readback(content)

    def test_session_flow_pins_the_verified_merge_before_terminal_apply(self):
        self._assert_terminal_apply(self._source(self.SESSION_FLOW))

    def test_platform_skill_has_one_session_pr_backfill_path(self):
        self._assert_backfill_paths(self._source(self.PLATFORM))

    def test_shared_onboarding_keeps_second_confirmation_and_manifest_lifecycle(self):
        self._assert_shared_onboarding(self._source("skills/aisoft-platform/references/onboarding-runbook.md"))

    def test_shared_provider_document_requires_single_writer_claim_and_push_readback(self):
        self._assert_single_writer_push_readback(self._source("08-双工具共存与实施.md"))

    def test_confirmation_contract_rejects_early_push_authorization(self):
        self._assert_rejects_mutations(
            self._assert_confirmation_permissions,
            self._source(self.SESSION_FLOW),
            (
                ("必需的更宽闸门、判级投影。", "必需的更宽闸门、判级投影、push 与唯一最终 PR。"),
                ("只有合同/启动确认不授权 push 或建 PR。", ""),
                ("不授权提交 PR、merge 或 deploy。", "也授权提交 PR、merge 与 deploy。"),
            ),
        )

    def test_classification_contract_rejects_unprojected_or_closed_writes(self):
        self._assert_rejects_mutations(
            self._assert_classification_readback,
            self._source(self.SESSION_FLOW),
            (
                ("不是 `projected` 就不要进入待合并", "任一维度可读就进入待合并"),
                ("用 exact Issue 编号，不用 `--range`。", "用会移动的 `--range`。"),
                ("不是补写或覆盖的许可。", "可以补写或覆盖。"),
                ("不补写、不加 override", "补写并加 override"),
            ),
        )

    def test_terminal_contract_rejects_unproved_or_floating_merge(self):
        self._assert_rejects_mutations(
            self._assert_terminal_apply,
            self._source(self.SESSION_FLOW),
            (
                ("`commits` 是这个 range 实际覆盖的 merge", "commit 数量对得上即可"),
                ("重跑之前不要往下走", "继续往下走"),
                ("--apply <pinned>", "--apply --range <range>"),
                ("不再传 `--range`", "仍然传 `--range`"),
                ("`required_docs`", "可选文档"),
                ("`deployment_lifecycle`", "provider 推断"),
                ("两个条件都由工具读取，不要自己判断", "两个条件由 provider 推断，自行决定"),
                ("时读 `detail`", "时自行猜测标签"),
                ("绝不推断已部署", "可以推断已部署"),
            ),
        )

    def test_backfill_contract_rejects_ambiguous_ownership(self):
        self._assert_rejects_mutations(
            self._assert_backfill_paths,
            self._source(self.PLATFORM),
            (
                ("不合格时不发任何 broker 请求", "不合格时照样发请求"),
                ("只提交这一份文档", "提交所有文档"),
                ("`pr_url` 只写在 summary 里", "`pr_url` 写在任意文档里"),
                ("并经 broker 推送同一个 change 分支", "并直接推送"),
                ("工具拒绝并要求人决定", "工具覆盖旧值"),
                ("PR 存在之前留空、保持真实的 PR 前状态", "PR 存在之前填好并设为 pr-open"),
            ),
        )

    def test_shared_onboarding_contract_rejects_provider_or_lifecycle_shortcuts(self):
        self._assert_rejects_mutations(
            self._assert_shared_onboarding,
            self._source("skills/aisoft-platform/references/onboarding-runbook.md"),
            (
                ("第二确认点（最终 PR 提交确认）明确授权", "第一确认点明确授权"),
                ("第一确认点仅批准合同/启动", "第一确认点同时授权 push"),
                ("一侧验收不替代另一侧", "一侧验收替代另一侧"),
                ("独立完成至少一个明确标注的真实 pilot", "继承共享 synthetic 结果"),
                ("`deployment_lifecycle`", "provider inference"),
                ("且后者为 `application-deploy`", "或后者为 `application-deploy`"),
                ("不再传 `--range`", "仍然传 `--range`"),
            ),
        )

    def test_shared_provider_contract_rejects_unverified_push(self):
        self._assert_rejects_mutations(
            self._assert_single_writer_push_readback,
            self._source("08-双工具共存与实施.md"),
            (
                ("claim-worktree --branch <branch> --worktree <worktree>", "claim-worktree"),
                ("每次 broker push 透传同一个 `AISOFT_SESSION_ID`", "每次 push 创建新 session id"),
                ("SHA 相等，任何不匹配立即停止", "SHA 可不同，继续创建 PR"),
            ),
        )


    def test_coordination_workspace_grants_no_access_and_stays_read_only(self):
        content = self._source(self.SESSION_FLOW)
        self._assert_coordination_workspace(content)
        self._assert_rejects_mutations(
            self._assert_coordination_workspace,
            content,
            (
                ("不授予任何访问权", "授予目录内项目的访问权"),
                ("对其他项目缺省只读", "对其他项目缺省可写"),
                ("目标还没有 Issue 时写「待建票」，不编造编号", "目标还没有 Issue 时先填一个编号"),
            ),
        )

    def test_adoption_entry_points_follow_adr_0003(self):
        # #451: adoption needs no platform registration (ADR 0003).
        self.assertNotIn(
            "已登记、已采用", self._source("skills/aisoft-platform/references/greenfield-planning.md")
        )
        self.assertNotIn(
            "exact manifest project, protected", self._source("skills/aisoft-matt-workflow/SKILL.md")
        )
        self._require(self._source(self.PLATFORM), "它的项目目录不是第三种访问来源")

    # #468: the merge only moves the remote-tracking ref, while the closing tools,
    # the installers and new sessions read the main checkout's working tree. The
    # session fast-forwards that checkout first, and stops instead of repairing it.
    # G1 (code-1): the remote comes from the fetch receipt from step 1 on, the
    # clean check lists untracked files whatever the local config says, and the
    # merge refuses to overwrite ignored local files.
    # G2 (code-2): the target is pinned once from the full remote-tracking ref,
    # so a same-named tag or local branch cannot capture it, and success means
    # HEAD equals that target, whatever the configured upstream says.
    # G3 (code-3): the ancestor check reads HEAD, not the short name main that
    # a same-named tag would capture, and a stop restarts from step 1 so a
    # stale target is never reused.
    FAST_FORWARD = (
        ("快进本机主 checkout", "整理本机主 checkout"),
        ("`git worktree list` 的第一行", "任意一个 worktree"),
        ("远端名取它回执的 `remote_name`", "远端名一律用 `origin`"),
        ("`<remote>` 不一定是 `origin`", "`<remote>` 就是 `origin`"),
        ("`git rev-parse --verify 'refs/remotes/<remote>/main^{commit}'`", "`git rev-parse <remote>/main`"),
        ("不用短名 `<remote>/main`", "可以用短名 `<remote>/main`"),
        ("确认 merge commit **真实存在**于 `<target>`", "确认 merge commit **真实存在**于 `origin/main`"),
        ("当前分支是 `main`", "当前分支不限"),
        ("`git status --porcelain --untracked-files=all` 没有输出", "`git status --porcelain` 没有输出"),
        ("`git merge-base --is-ancestor HEAD <target>` 退出 0",
         "`git merge-base --is-ancestor main <target>` 退出 0"),
        ("`git merge --ff-only --no-overwrite-ignore <target>`", "`git merge --ff-only --no-overwrite-ignore <remote>/main`"),
        ("被忽略的本地文件与合并进来的路径重名时它报错而不覆盖", "被忽略的本地文件会被覆盖"),
        ("成功后读回 `git rev-parse HEAD` 等于 `<target>`", "成功后读回 `git status -sb` 不含 `behind`"),
        ("只写进报告，不作判据", "不含 `behind` 才算成功"),
        ("任一条不成立或 merge 报错就停下", "任一条不成立也继续"),
        ("等人处理后从第 1 步重新开始", "等人处理后从本步继续"),
        ("重新固定 `<target>`", "沿用原来的 `<target>`"),
        ("**不 stash、不 reset、不切分支、不提交**", "必要时 stash 或 reset"),
        ("不碰任何 change worktree", "顺带快进 change worktree"),
        ("列明 CI、主 checkout 快进读回、终态", "列明 CI、终态"),
        ("第 7 步不能省", "第 6 步不能省"),
    )
    FAST_FORWARD_STEP = "`git merge --ff-only --no-overwrite-ignore <target>`"
    TERMINAL_DRY_RUN = "`aisoft complete --project <id> --range <range>`"

    def _assert_fast_forward_precedes_terminal(self, completion):
        normalized = " ".join(completion.split())
        self.assertLess(normalized.index(self.FAST_FORWARD_STEP), normalized.index(self.TERMINAL_DRY_RUN))

    def test_completion_fast_forwards_main_checkout_before_terminal_tools(self):
        self._check_role_contract(self.SESSION_FLOW, self.COMPLETION, self.FAST_FORWARD)
        completion = self._section(self._source(self.SESSION_FLOW), self.COMPLETION)
        self._assert_fast_forward_precedes_terminal(completion)
        moved = completion.replace(self.FAST_FORWARD_STEP, "", 1) + "\n" + self.FAST_FORWARD_STEP
        with self.assertRaises(AssertionError):
            self._assert_fast_forward_precedes_terminal(moved)
        self._check_role_contract(self.SESSION_FLOW, "## 平台适配", (
            ("第 6 步重装读回只适用于平台仓", "第 5 步重装读回只适用于平台仓"),
        ))
        self._check_file_phrases(self.SESSION_FLOW, (
            ("fetch 只移动远端跟踪分支，主 checkout 的 `main` 与工作树还停在合并前", "fetch 之后主目录就是最新的"),
            ("那可能是人或别的会话的工作，停下报告", "先 stash 再快进"),
            ("| 收尾不快进本机主 checkout |", "| 收尾不清理主目录 |"),
        ))

    def test_onboarding_and_issue_flow_fast_forward_before_terminal_plan(self):
        self._check_role_contract("skills/aisoft-platform/references/onboarding-runbook.md", "## 8. 接入验收", (
            ("先按 `issue-session-flow` 收尾第 2 步把本机主 checkout 的 `main`", "先运行"),
            ("快进到远端，前置条件不满足就停下报告", "快进到远端，条件不满足时先整理主目录"),
        ))
        self._check_role_contract(self.ISSUE_FLOW, "### 谁推进 `completed`", (
            ("再把本机主 checkout 的 `main` 快进到远端（收尾工具读的是", "再直接"),
            ("前置条件与停法见 `issue-session-flow` 收尾第 2 步", "条件自定"),
            ("主 checkout 快进、终态、文档、cleanup 与会话归档在 merge 后按确定性流程完成",
             "终态、文档、cleanup 与会话归档在 merge 后按确定性流程完成"),
        ))


    # #486: only a development-phase small goes without a plan. Each pair is the
    # phrase in force and the phase-free wording it replaced; the scan below also
    # refuses new sentences that say it again without naming a phase.
    PRODUCTION_SMALL_PLAN = {
        ISSUE_FLOW: (
            ("small 用简版 spec，开发阶段不写 plan，生产（含未声明阶段）加 plan（#486）；", "small 用简版 spec、不写 plan；"),
            ("开发阶段的 small 不增票图，", "small 不增票图，"),
            ("生产（含未声明阶段）的 small 按 plan 执行，一张 Ticket 就够，", ""),
            ("开发阶段按 D5 免 Plan。生产（含未声明阶段）按 D6 另写 Plan，一张 Ticket 就够，", "按 D5 免 Plan。"),
            ("批准后用 `prepare-ticket` 开工，已批准且 `required_docs` 未声明 Plan 的旧合同仍按 Spec 直接做。", ""),
            ("生产（含未声明阶段）的 small 也要 Plan：路由表 D5 限定开发阶段，新增 D6；", ""),
        ),
        "04-Agent编排与定时任务.md": (
            ("开发阶段的 small（D5）免 Plan，生产（含未声明阶段）的 small（D6）和全部 complex 都要 Plan。",
             "small 免 Plan，complex 都要 Plan。"),
            ("简版 spec、生产（含未声明阶段）要求的 plan 与文档预检完整时", "简版 spec 与文档预检完整时"),
        ),
        "08-双工具共存与实施.md": (
            ("small 保持 small-direct，开发阶段直接按 spec 实现，生产（含未声明阶段）按 plan 执行；", "small 保持 small-direct；"),
            ("small 用简版 spec，开发阶段不写 plan，生产（含未声明阶段）并有 `plan-*`；", "small 用简版 spec、不写 plan，"),
        ),
        "AGENTS.md": (
            ("small 写简版 spec，开发阶段批准后直接实现，生产（含未声明阶段）再用 `$to-tickets #N` 出 plan，批准后按 Txx 执行。",
             "small 写简版 spec，批准后直接实现。"),
        ),
        "GLOSSARY.md": (
            ("small 用简版 spec，只在 `production`（含未声明）要求 plan（#486）；", ""),
        ),
        "README.md": (
            ("summary 和简版 Spec，生产（含未声明阶段）另写 Plan", "summary 和简版 Spec"),
        ),
        PLATFORM: (
            ("small 用简版 spec，开发阶段不写 plan，生产（含未声明阶段）加 plan（#486），", "small 用简版 spec、不写 plan，"),
            ("small 出简版，开发阶段跳过 `$to-tickets`，生产（含未声明阶段）照常 `$to-tickets`，", "small 出简版并跳过 `$to-tickets`，"),
            ("complex 与生产（含未声明阶段）的 small 都补 plan，开发阶段的 small 不写）", "complex 都补 plan，small 不写）"),
            ("small 写简版 spec，开发阶段不写 plan，生产（含未声明阶段）另写 plan，", "small 只写简版 spec、不写 plan，"),
        ),
        ROUTE_POLICY: (
            ("| D5 | R5 且 `change_control: development` | `lite` | `none` |", "| D5 | R5 | `lite` | `none` |"),
            ("| D6 | R5 | `lite` | `required` |", ""),
            ("R2 和 D6 的 plan 按 provider 默认的 `@plan` 执行", "R2 的 plan 按 provider 默认的 `@plan` 执行"),
            ("`plan: none` 时不写 plan，开发阶段的 small 直接按 spec 验收实现；", "`plan: none` 时不写 plan，small 直接按 spec 验收实现；"),
            ("D2/D3/D6 的 route 卡不变", "D2/D3 的 route 卡不变"),
            ("生产阶段（含未声明阶段）的 small 也要 plan（#486），一张 Ticket 就够，用 `prepare-ticket` 开工，不增加审查轮次；", ""),
        ),
        EXECUTION_ADAPTER: (
            ("开发阶段的 small 按 small-direct 执行简版 spec，不因这些接口增加票图或双轴审查；",
             "small 按 small-direct 执行简版 spec，不因这些接口增加票图或双轴审查。"),
            ("生产（含未声明阶段）的 small 用简版 spec 加映射 plan，一张 Ticket 就够", ""),
            ("生产 small 默认也不做第 5–6 步，`review_axes` 为空；合同写明要 `code-review` 的照列（#486）。", ""),
        ),
        "skills/aisoft-platform/references/greenfield-planning.md": (
            ("生产（含未声明阶段）的 small 也要另写 plan（#486），只有开发阶段的 small 不写。", ""),
        ),
        "skills/aisoft-platform/references/onboarding-runbook.md": (
            ("`required_docs` 未声明 plan 的生产 small 旧合同按 spec 直接实现（#486）。", ""),
        ),
        "skills/aisoft-platform/references/project-align.md": (
            ("按路由表「文档义务」要 plan 的（含生产阶段的 small，#486）另带一份 plan。", ""),
        ),
        "skills/aisoft-matt-workflow/SKILL.md": (
            ("and so does every production small (#486; an undeclared phase counts as production, and one ticket is enough);"
             " a development-phase small owes none.", ""),
            ("A production small skips the same step and axes unless its contract names `code-review` (#486).", ""),
            ("a development-phase small does not acquire a ticket graph merely by using this adapter",
             "small does not acquire a ticket graph or Matt two-axis review merely by using this adapter"),
        ),
        SESSION_FLOW: (
            ("（生产阶段的 small 也要 plan，未声明阶段按生产，#486）", ""),
        ),
        "skills/gitea-analyze-change/SKILL.md": (
            ("to `summary` and `spec` for a development-phase `small`, to `summary`, `spec`, and `plan` for a production `small`",
             "to `summary` and `spec` for `small`"),
            ("table applies only to a development-phase small.", "table applies only to small."),
        ),
        "skills/gitea-spec-plan/SKILL.md": (
            ("with no plan in the development phase and with the plan in production (#486;", "and no plan;"),
        ),
        "skills/gitea-development-loop/SKILL.md": (
            ("for production `small` (an undeclared phase counts as production), require a plan (#486);", ""),
            ("for a legacy, development-phase small, approved production small that never declared a plan,",
             "for a legacy, small,"),
            (" The synthetic `T01` only selects the work; `prepare-ticket` issues no receipt for a legacy production small.", ""),
        ),
        "skills/gitea-implement-change/SKILL.md": (
            ("for complex work and for a production small (#486; an undeclared phase counts as production)", "for complex work"),
            (" An approved production small whose summary `required_docs` omits `plan` is a legacy contract (#486):"
             " implement it straight from its spec.", ""),
            (" A production small keeps the TDD and test steps but skips the code-review step unless its contract names"
             " `code-review` (#486).", ""),
        ),
        "templates/project/AGENTS.md": (
            ("写简版，`development` 不写 plan、批准后直接实现，`production`（含未声明）另出 plan、批准后执行 Txx。",
             "写简版、不写 plan，批准后直接实现。"),
        ),
        "usage/CONTRACT.md": (
            ("`development` 的 small 不写 plan（平台路由表「文档义务」，#436），`production`（含未声明）的 small 要写 plan，",
             "small 不写 plan（平台路由表「文档义务」，#436）。"),
        ),
        "usage/USER-GUIDE.md": (
            ("small 用简版 Spec，开发阶段（D5）免 Plan，生产或未声明阶段（D6）要 Plan，一张 Ticket 就够。",
             "small 按现行 D5 用简版 Spec、免 Plan，"),
            ("#486 起路由表 D6 按此执行，生产 small 也要 Plan。", "发布包 1.27.1 的 D5 仍允许 small 免 Plan，差异待治1处理。"),
            ("已批准且同样未声明 Plan 的生产 small 旧合同按 Spec 直接做。", ""),
            ("新 D3、新 D6 和所有 D2 缺 Plan 都要停。", "新 D3 和所有 D2 缺 Plan 都要停。"),
        ),
    }
    SMALL_WITHOUT_PLAN = re.compile(
        r"不(?:再|另)?写|不增|不用|不要|不需|无需|免|跳过|直接(?:按|做|实现)|straight from|\bno plan\b|without a plan"
        r"|does not acquire|\bskips?\b|`?plan: none", re.IGNORECASE)
    PLAN_WORDS = re.compile(r"plan|to-tickets|票图|ticket|直接(?:按|做|实现)|straight from", re.IGNORECASE)
    PHASE_WORDS = re.compile(r"开发阶段|生产|development|production", re.IGNORECASE)
    # A phase that belongs to the complex half of the sentence says nothing about the small.
    COMPLEX_PHASE = re.compile(r"(?:development|production|生产|开发阶段)[ 的]*complex", re.IGNORECASE)

    def _phase_free_small_rules(self, text):
        """Sentences saying a small goes without a plan and naming no phase."""
        joined = re.sub(r"\n(?!\s*(?:[-*|#>`]|\d+\.\s|\n|$))\s*", " ", text)
        found = []
        for sentence in re.split(r"[。；\n]|;\s|\.\s", joined):
            if (re.search(r"(?<![a-z-])small(?![a-z-])", sentence) and self.SMALL_WITHOUT_PLAN.search(sentence)
                    and self.PLAN_WORDS.search(sentence) and not self.PHASE_WORDS.search(self.COMPLEX_PHASE.sub("", sentence))):
                found.append(sentence.strip())
        return found

    def test_486_s12_every_current_document_names_the_phase(self):
        for path, pairs in self.PRODUCTION_SMALL_PLAN.items():
            with self.subTest(path=path):
                self.assertEqual(self._phase_free_small_rules(self._source(path)), [])
                self._check_file_phrases(path, pairs)
        self.assertNotIn("待治1", self._source("usage/USER-GUIDE.md"))

    def test_486_s12_scan_catches_phase_free_wording(self):
        source = self._source(self.ISSUE_FLOW)
        for sentence in ("small 用简版 spec、不写 plan。", "small 免 Plan，complex 都要 Plan。",
                         "small 按 D5 用简版 Spec、免 Plan。", "small 不写 plan，production complex 用完整版 spec 加 plan。",
                         "small 写简版 spec，批准后直接实现。",
                         "small 出简版并跳过 `$to-tickets`。", "small 不增票图。", "small 不需要另出 plan。",
                         "For small write the short spec and no plan.",
                         "A small is implemented straight from its spec."):
            with self.subTest(sentence=sentence):
                self.assertEqual(len(self._phase_free_small_rules(source + "\n\n" + sentence + "\n")), 1)

if __name__ == "__main__":
    unittest.main()
