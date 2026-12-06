"""Skill and runbook phrases the session flow depends on.

Moved out of test_routine_merge.py when the routine merge operation left main
(#391, ADR 0002); the routine broker and eligibility tests went with it.
"""
from pathlib import Path
import unittest


ROOT = Path(__file__).parents[2]


class SessionContractTests(unittest.TestCase):
    # #379: one skill source for every provider. These pins used to exist twice
    # (an English Codex copy and a Chinese Claude copy); they now guard the
    # single merged text under skills/.
    SESSION_FLOW = "skills/issue-session-flow/SKILL.md"
    PLATFORM = "skills/aisoft-platform/SKILL.md"
    ROUTE_POLICY = "skills/aisoft-platform/references/route-policy.md"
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
            "确认 merge commit **真实存在**于 `origin/main`。",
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


if __name__ == "__main__":
    unittest.main()
