---
issue: 480
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/480
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - functional-change
  - shared-core
  - external-contract
  - platform-governance
depends_on: []
branch: change/480-architecture-catalog-review
created: 2026-12-24
updated: 2026-12-24
---

# #480 · 实施计划

## 全局约束与接口

- 合同以 [spec](spec-architecture-catalog-review-261224.md) 为准，D1 到 D7 的决定两票共用。
- 实施用 Claude Opus 5.6 / high，代码审查由 Codex 只读进行。开工前读回实际型号和强度。
- 同一时刻一个写者，顺序执行，不开并行实现。只读查官方来源可以并行。
- **治理步骤 G0 在首张开始回执之前完成。** 先集成一次 `origin/main`，把集成后的提交记为 `change_base` 并跑通基线。`change_base` 不取 G0 提交，最终审查才能覆盖治理差异。再按 spec D7 做一个独立提交，单独跑通泄漏守卫、存档哈希测试和 smoke 里那两条参考校验，然后停止。新会话接管工作树，重读合同、G0 差异和现行规则后继续。
- 首张回执之前在 verification 写入带 `change_base` 的执行围栏。两票的记录追加进同一个围栏。
- 首张回执之后不集成 `main`，候选历史保持线性。若执行期间别的合并让本机 `origin/main` 前进，两票的必测改在 scratch 独立克隆里跑，把克隆的 `origin/main` 固定为 `change_base`，并在回执里写明。这只证明相对 `change_base` 成立，不代替下面的最终集成验证。两票完成并通过代码审查后，若 `main` 已前进或发布号被占，按 `06` §1.0 集成、重发使用包、重跑验证，并请 Codex 复审新 head。
- 从 G0 改动使用包成员起，到 T02 发布新版本为止，使用包校验以及依赖它的 `test-project-check.sh`、`test-aisoft-entry.sh` 和 smoke 都会失败，这是预期。它们只作为 T02 的必测。
- 除 G0 列出的文件外不改治理文件，不改技能、`AGENTS.md`、路由表、broker 和 CI 工作流。
- 共同停止条件：需要换组件系列、改组件 `state`、延长平台期限、改 schema 或动 `git_scope` 之外的文件；官方来源读不到；验收拖过 2027-01-30；同一根因连续失败三次。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 逐项复核后的新 revision 可用，旧 revision 走存档 | - | done |
| T02 | 到期前看得到提醒，新使用包可分发，整批验收通过 | T01 | in-progress |

## T01：逐组件复核并发布新 revision

- **交付/范围**：逐个读官方来源，更新 `catalog.json`、`official-sources.md` 和 `decisions/0002` 的复审说明。同步五份 profile、合法与非法夹具、模板、测试常量，改写 `architecture/README.md` 的存档清单和复审做法。存档已由治理步骤建好，本票只核对。不含提醒和使用包发布。
- **blocked_by**：无
- **AC**：AC-1、AC-3、AC-4
- **接口/约束**：按 spec 的 D1 到 D5。参考 lock、历史 profile 夹具和 `tampered-lock.json` 字节不动。固定旧 revision 的测试声明，组件版本从对应存档目录取，不能只换 revision 字符串。三份过渡夹具的例外日期要落在新测试日期之后、平台期限之内。Prisma 5 的期限边界用例单独取日期，不随整体后移。未知 revision 用例不能用可能成为正式版本的号。`mutable-oci` 用例里的 digest 前缀断言跟着新值改，否则会空过。非法夹具仍须触发原定诊断。
- **验证**：运行 `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -p 'test_architecture*.py'` 和 `bash codex/tests/test-architecture-install.sh`。另对照六个存档文件与 change_base 的原始字节和目录规范化哈希，确认旧存档与参考 lock 零 diff。目录定稿当天用真实 UTC 日期校验模板和不带例外的合法夹具，留下当天原文。若提交前跨日，更新 `published_at` 与固定测试日期后重跑。逐项把官方来源读数与目录条目核对并记录。反向证明：在副本里改存档任一字节，存档测试变红。
- **Expected**：两条命令退出 0。存档零差异。31 行复核记录齐全，有变的逐条列出。定稿当天的真实日期校验通过。未覆盖使用包、真实项目检出和最终验收当天的复验。
- **停止条件**：见全局约束。任一组件的官方结论与 spec 的期限结论冲突时停下。

## T02：到期提醒、使用包与整批验收

- **交付/范围**：校验器新增取最早到期日的函数，CLI 新增 `review-status`，`project-check` 增加 NOTE，readiness 增加 `CATALOG_REVIEW` 行和 `--today`，`06` 补说明。把六个存档文件加入使用包成员，用 `usage-bundle.sh --release` 发布 `origin/main` 最新版本的下一个 minor，兼容级别 minor，说明写明新 revision、存档和提醒。`test-project-check.sh` 的对齐夹具改为用当前合法声明现场生成 lock。跑整批验证，读回两个真实项目，补齐 verification 和审查索引行。不改任何项目仓库。
- **blocked_by**：T01
- **AC**：AC-1、AC-2、AC-5、AC-6、AC-7、AC-8
- **接口/约束**：按 spec 的 D6。到期日只在一处计算，两个入口都调用子命令。NOTE 不改 `result:` 计数和退出码，`validate`、`lock`、`explain` 输出不变。发布后成员再变时，先确认该版本号尚未进入 `origin/main`，只移除本票这条未发布记录，再用原参数重发。已发布的记录保持原样。readiness 测试的每个调用点都给固定日期。检查真实项目只读，前后各读一次 `git status` 并对照。
- **验证**：先写失败的测试再实现，发布使用包后运行 `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main`、`bash codex/tests/test-project-check.sh`、`bash codex/tests/test-platform-readiness.sh`、`bash codex/tests/test-aisoft-entry.sh`、`PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests`、`bash codex/tests/smoke.sh` 和 `shellcheck codex/tests/smoke.sh codex/tests/test-aisoft-entry.sh codex/tests/test-architecture-install.sh codex/tests/test-platform-readiness.sh codex/tests/test-project-check.sh codex/tools/aisoft-platform-readiness.sh codex/tools/aisoft-project-check.sh`。互不依赖的几条同时跑。改过的脚本逐个做语法检查。用最终验收当天的真实 UTC 日期复验模板和不带例外的合法夹具。用本分支的检查脚本检查 LocalWMS 与 SFMDigitalBoard 的本机检出，记录检出版本、日期和原文。逐条核对下游事项表。反向证明：在副本里去掉对组件来源取最小值的逻辑，边界测试变红。
- **Expected**：七条命令退出 0，语法检查逐个通过。四个边界日期的状态与 spec 一致，来源早于目录到期时以来源为准，目录损坏时两个入口按 spec 报告。LocalWMS 的 `architecture-lock` 通过并提示落后，SFMDigitalBoard 的首个诊断是 Dockerfile 声明缺口，两个检出的状态前后一致。项目自身的其它缺口会让整个检查退出非零，如实记录，不算本票失败。未覆盖 LocalWMS 发布构建和任何安装。
- **停止条件**：见全局约束。需要改现有诊断码或计数，或项目出现合同之外的 `architecture-lock` 诊断时停下。

## Expected touch points

- G0：`architecture/catalog-releases/2026.09.0/`、`test_architecture_pin.py`、`docs/adr/0001-platform-boundary.md`、`codex/config/project-leak-baseline.json`、`codex/tests/smoke.sh`、`usage/CONTRACT.md`。
- T01：`architecture/` 其余文件（`reference/` 与历史夹具除外）、`codex/runtime/tests/test_architecture_*.py`、`codex/tests/test-architecture-install.sh`。
- T02：`codex/runtime/aisoft_architecture/cli.py` 与 `validator.py`、两个检查脚本及其测试、`test-aisoft-entry.sh`、`06-运维手册与踩坑集.md`、`usage/bundle.json`、verification、`docs/governance/review-evidence-index.md`。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T01 的定稿当天真实日期校验、过渡夹具单元测试与参考校验，T02 的最终验收当天复验 |
| AC-2 | T02 的两个真实检出只读检查 |
| AC-3 | T01 的字节对照、存档哈希测试与反向证明 |
| AC-4 | T01 的逐组件官方来源读回记录。Codex 在最终代码审查时另行抽查，不作为 T01 完成条件 |
| AC-5 | T02 的边界测试、两个检查脚本的测试与反向证明 |
| AC-6 | T02 的全量单元测试、smoke、逐个语法检查与 ShellCheck |
| AC-7 | T02 的使用包校验、导出目录核对与合成项目用例 |
| AC-8 | T02 的文档与下游事项核对 |

## 执行证据

<!-- execution-evidence:start -->
T01 完成，记录见 verification 的执行围栏。T02 代码-2 PASS，已集成主干并重验，等整合复审。F03、N01 已由负责人裁决。见 verification「最终集成」。
<!-- execution-evidence:end -->

## 部署与回滚

不部署、不安装。回滚见 spec「风险与回滚约束」。
