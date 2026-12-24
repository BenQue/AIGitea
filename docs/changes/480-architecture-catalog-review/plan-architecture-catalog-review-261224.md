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
depends_on: []
branch: change/480-architecture-catalog-review
created: 2026-12-24
updated: 2026-12-24
---

# #480 · 实施计划

## 全局约束与接口

- 合同以 [spec](spec-architecture-catalog-review-261224.md) 为准，D1 到 D7 的决定三票共用。
- 实施用 Claude Opus 5.6 / high，代码审查由 Codex 只读进行。开工前读回实际型号和强度。
- 同一时刻一个写者，顺序执行，不开并行实现。只读查官方来源可以并行。
- 首张开始回执之前集成一次 `origin/main` 并跑通基线。首张回执之后不再集成，候选历史保持线性。发布号若被别的合并占用，停下按平台规则处理。
- 首张回执之前在 verification 写入带 `change_base` 的执行围栏。三票的记录都追加进同一个围栏。
- 使用包成员在 T01、T02 中变化，T03 才发布新版本。因此 T01、T02 只跑定向测试，全量单元测试和 smoke 放在 T03。
- 不改技能、`AGENTS.md`、路由表、broker 和 CI 工作流，没有独立治理步骤。
- 共同停止条件：需要换主版本、改组件状态、延长平台期限、改 schema 或动 `git_scope` 之外的文件；官方来源读不到；同一根因连续失败三次。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 旧目录原样存档，新 revision 经逐项复核后可用 | - | pending |
| T02 | 到期前三十天在项目检查和平台体检里看得到 | T01 | pending |
| T03 | 新使用包可分发，整批验收通过 | T01, T02 | pending |

## T01：存档旧目录并发布复核后的新 revision

- **交付/范围**：先从 change_base 存档目录和五份 profile，再逐个读官方来源，更新 `catalog.json`、`official-sources.md` 和 `decisions/0002` 的复审说明。同步 profiles、夹具、模板、合成参考、测试常量、泄漏基线和 ADR 0001 例外表，改写 `architecture/README.md` 的存档清单和复审做法。不含到期提醒和使用包发布。
- **blocked_by**：无
- **AC**：AC-1、AC-3、AC-4
- **接口/约束**：按 spec 的 D1 到 D5、D7。先存档再改当前目录。合成参考 lock 用库函数生成 V1，不手改。历史 profile 夹具和 `tampered-lock.json` 字节不动。固定旧 revision 的测试声明，组件版本从对应存档目录取，不能只换 revision 字符串。`mutable-oci` 用例里的 digest 前缀断言要跟着新值改，否则会空过。
- **验证**：运行 `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -p 'test_architecture*.py'`，再运行 `bash codex/tests/test-architecture-install.sh`。另用 `git show` 对照六个存档文件的字节，用当天日期跑全部合法夹具、模板和参考，逐项把官方来源读数与目录条目核对并记录。反向证明：在副本里改存档任一字节，存档测试变红。
- **Expected**：两条命令退出 0。存档零差异。31 行复核记录齐全，有变的逐条列出。使用包校验此时会因成员已变而失败，属预期，留到 T03。未覆盖真实项目检出。
- **停止条件**：见全局约束。任一组件的官方结论与 spec 的期限结论冲突时停下。

## T02：到期前的提醒

- **交付/范围**：校验器新增取最早到期日的函数，CLI 新增 `review-status`，`project-check` 增加 NOTE，readiness 增加 `CATALOG_REVIEW` 行和 `--today`，配套测试与 `usage/CONTRACT.md`、`06` 的说明。不改 `validate`、`lock`、`explain` 的输出。
- **blocked_by**：T01
- **AC**：AC-5
- **接口/约束**：按 spec 的 D6。到期日只在一处计算，两个入口都调用子命令，不各写一份。NOTE 不改 `result:` 计数和退出码。固定旧 revision 的声明不出到期提醒，仍只出落后提示。
- **验证**：先写失败的测试，再实现。运行 `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -p 'test_architecture*.py'`、`bash codex/tests/test-project-check.sh`、`bash codex/tests/test-platform-readiness.sh`。反向证明：在副本里去掉对组件来源取最小值的逻辑，边界测试变红。
- **Expected**：三条命令退出 0。四个边界日期的状态与 spec 一致。来源早于目录到期的用例以来源为准。未覆盖真实项目检出。`test-project-check.sh` 若只因使用包版本未发布而失败，记录原文，在 T03 复跑。
- **停止条件**：见全局约束。需要改现有诊断码或计数时停下。

## T03：发布使用包并整批验收

- **交付/范围**：把六个存档文件加入使用包成员，发布新版本。在 `test-aisoft-entry.sh` 增加合成项目固定 `2026.09.0` 的用例。跑全量验证，读回两个真实项目，补齐 verification 和审查索引行。不改任何项目仓库。
- **blocked_by**：T01、T02
- **AC**：AC-2、AC-6、AC-7、AC-8
- **接口/约束**：版本取 `origin/main` 最新发布的下一个 minor。已发布的版本保持原样。检查真实项目只读，前后各读一次 `git status` 并对照。
- **验证**：先运行 `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` 和 `bash codex/tests/test-aisoft-entry.sh`，再运行 `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests` 和 `bash codex/tests/smoke.sh`，后两条互不依赖，可以同时跑。改过的 shell 脚本由 smoke 内的语法检查和 ShellCheck 覆盖。然后用本分支的检查脚本分别检查 LocalWMS 与 SFMDigitalBoard 的本机检出，记录命令、日期和原文。逐条核对下游事项表。
- **Expected**：四条命令退出 0。LocalWMS 的 `architecture-lock` 通过并提示落后。SFMDigitalBoard 只剩 Dockerfile 声明缺口。两个检出的 `git status` 前后一致。整个 `project-check` 可能因项目自身的其它缺口退出非零，如实记录，不算本票失败。未覆盖 LocalWMS 发布构建和任何安装。
- **停止条件**：见全局约束。项目出现本票合同之外的 `architecture-lock` 诊断时停下。

## Expected touch points

- T01：`architecture/`、`docs/adr/0001-platform-boundary.md`、`codex/config/project-leak-baseline.json`、`codex/runtime/tests/test_architecture_*.py`、`codex/tests/test-architecture-install.sh`、`codex/tests/smoke.sh` 的固定日期。`test-project-check.sh`、`test-aisoft-entry.sh` 的固定日期与固定 revision 用例也在此票改。
- T02：`codex/runtime/aisoft_architecture/cli.py` 与 `validator.py`、两个检查脚本及其测试、`usage/CONTRACT.md`、`06-运维手册与踩坑集.md`。
- T03：`usage/bundle.json`、`codex/tests/test-aisoft-entry.sh`、verification、`docs/governance/review-evidence-index.md`。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T01 的架构单元测试与当天日期校验 |
| AC-2 | T03 的两个真实检出只读检查 |
| AC-3 | T01 的字节对照、存档哈希测试与反向证明 |
| AC-4 | T01 的逐组件官方来源读回记录，Codex 代码审查抽查 |
| AC-5 | T02 的边界测试、两个检查脚本的测试与反向证明 |
| AC-6 | T03 的全量单元测试与 smoke |
| AC-7 | T03 的使用包校验与合成项目用例 |
| AC-8 | T03 的文档与下游事项核对 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。
<!-- execution-evidence:end -->

## 部署与回滚

不部署、不安装。回滚见 spec「风险与回滚约束」。
