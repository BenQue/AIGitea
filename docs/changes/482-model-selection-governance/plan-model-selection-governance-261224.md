---
issue: 482
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/482
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - functional-change
  - platform-governance
  - agent-governance
depends_on: []
branch: change/482-model-selection-governance
created: 2026-12-24
updated: 2026-12-24
---

# #482 实施计划

## 全局约束与接口

- 合同依据为映射 spec。只改 spec `git_scope` 列出的文件。路由表、技能、模板、`usage/`、运行时代码和 broker 不改。
- 写者为 Claude，一个 worktree 同一时刻一个写者。首张开始回执之后不整合主线，需要整合时停在提交前处理。
- 全量单测与 smoke 用 `env -u GIT_EDITOR` 运行，避免会话自带的编辑器变量造成假失败。
- T02 含治理文字，安排在最后。T02 提交后停止写入。审查要求修改 T01 的测试时，由新会话重读合同、治理差异和当前规则后处理。
- 各票型号按选型表 V1.0。型号不够用时可在常规范围内升级并记录原因。
- 停止条件：合同冲突、需要改范围外文件、ADR 编号冲突、同一根因连续失败三次，以及 `03` §8 的其他条件。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 策略快照、来源清单、历史卡基线和核对测试 | - | pending |
| T02 | ADR 0004、两处指引和盘点记录 | T01 | pending |

## T01：策略快照与历史卡基线

- **交付/范围**：新增 `codex/policy-history/` 下三份文件、历史卡基线和 `test_policy_history.py`。先写测试并看到失败，再写数据。不改任何现有代码。
- **初选型号**：Sonnet 5.6
- **初选强度**：high
- **选型理由**：断言和数据格式都已决定，属常规开发。会话切不到该配置时，请求在确认点 1 预授权用 Opus 5.6 / high 执行本票。
- **blocked_by**：无
- **AC**：AC-1、AC-2、AC-3
- **接口/约束**：测试只读仓库文件和 Git 对象，不联网。失败信息写明文件或 Issue，以及处理办法。来源提交在浅检出中取不到时，用清单中的摘要核对，不得跳过全部断言。
- **验证**：先运行 `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_policy_history.py`，再运行 `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_route_policy.py`。反向证明在临时副本中进行，逐一改快照字节、改映射、改当前路由表、改当前映射章节、改登记卡的强度、改 provider、改覆盖理由、删卡、增加新卡，记录每次结果。
- **Expected**：两组测试通过。前八种改动各自失败并指出对象，增加新卡仍通过。它不证明以后的六键解析正确。
- **停止条件**：发现主干已有卡与登记数量不符且无法解释，或必须修改现有代码才能通过。

## T02：ADR 0004 与盘点

- **交付/范围**：写 ADR 0004，ADR 0002 状态节加一句指引，README 导航表加一行，在 verification 补全盘点。不改 ADR 0002 的决定正文。
- **初选型号**：Opus 5.6
- **初选强度**：high
- **选型理由**：架构决定的表述要兼顾现行规则、已确认决定和后续批次，按架构设计角色取默认值。
- **blocked_by**：T01
- **AC**：AC-4、AC-5、AC-6
- **接口/约束**：ADR 逐条对应 spec 的决定表，不新增决定，不复制选型表。README 不写日期和版本号。
- **验证**：运行 `bash codex/tools/aisoft check-change-documents`、`bash codex/tools/usage-bundle.sh --verify`、`env -u GIT_EDITOR LC_ALL=C bash codex/tests/smoke.sh`、`git diff --check 2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9 HEAD`。逐条对照 spec 决定表与 ADR 正文，打开新增链接核对目标，并列出相对 change_base 的改动文件，确认范围外没有改动。
- **Expected**：命令均退出零。使用包仍为改动前的最新版本。smoke 含全量单测。远端 CI 要等 PR 建立后才有结果。
- **停止条件**：ADR 需要写入负责人没有确认过的决定，或与 #478 已批准的授权记录设计冲突。

## Expected touch points

- T01：`codex/policy-history/`、`codex/runtime/tests/test_policy_history.py`、`codex/runtime/tests/fixtures/route-cards-baseline.json`。
- T02：`docs/adr/0004-model-selection-separation.md`、`docs/adr/0002-deterministic-development-flow.md`、`README.md`、映射 verification。
- 交叉审查通过后：映射 verification 与 `docs/governance/review-evidence-index.md` 的本票一行。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | test_policy_history 的快照用例与字节反证 |
| AC-2 | test_policy_history 的登记用例，未归档改动的反证 |
| AC-3 | test_policy_history 的历史卡用例，改值、删卡与新增卡的反证 |
| AC-4 | 对照 spec 决定表逐条审阅 ADR，核对两处入口 |
| AC-5 | 重算归档件摘要，审阅盘点表的来源与状态 |
| AC-6 | 改动文件清单、使用包核对、全量单测与 smoke |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。实际记录写入映射 verification。
<!-- execution-evidence:end -->

## 部署与回滚

无部署。回滚为 revert 本 PR。
