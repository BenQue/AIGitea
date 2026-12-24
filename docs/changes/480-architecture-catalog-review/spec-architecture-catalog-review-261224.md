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
git_scope:
  - docs/changes/480-architecture-catalog-review/summary-architecture-catalog-review-261224.md
  - docs/changes/480-architecture-catalog-review/spec-architecture-catalog-review-261224.md
  - docs/changes/480-architecture-catalog-review/plan-architecture-catalog-review-261224.md
  - docs/changes/480-architecture-catalog-review/verification-architecture-catalog-review-261224.md
  - docs/governance/review-evidence-index.md
  - docs/adr/0001-platform-boundary.md
  - architecture/README.md
  - architecture/catalog.json
  - architecture/catalog-releases/2026.09.0/catalog.json
  - architecture/catalog-releases/2026.09.0/profiles/linux-node-postgres-v1.json
  - architecture/catalog-releases/2026.09.0/profiles/linux-node-sqlite-v1.json
  - architecture/catalog-releases/2026.09.0/profiles/linux-node-systemd-postgres-v1.json
  - architecture/catalog-releases/2026.09.0/profiles/small-embedded-sqlite-v1.json
  - architecture/catalog-releases/2026.09.0/profiles/windows-dotnet-postgres-v1.json
  - architecture/profiles/linux-node-postgres-v1.json
  - architecture/profiles/linux-node-sqlite-v1.json
  - architecture/profiles/linux-node-systemd-postgres-v1.json
  - architecture/profiles/small-embedded-sqlite-v1.json
  - architecture/profiles/windows-dotnet-postgres-v1.json
  - architecture/decisions/0002-official-lifecycle-and-state.md
  - architecture/evidence/official-sources.md
  - architecture/fixtures/invalid/expired-exception.json
  - architecture/fixtures/invalid/mutable-oci.json
  - architecture/fixtures/invalid/semver-range.json
  - architecture/fixtures/invalid/unknown-component.json
  - architecture/fixtures/invalid/unknown-field.json
  - architecture/fixtures/profile-checksum/README.md
  - architecture/fixtures/profile-checksum/project.json
  - architecture/fixtures/project-profile/architecture.json
  - architecture/fixtures/project-profile/profiles/example-node-react-postgres-pm2-v1.json
  - architecture/fixtures/valid/dockerfiles/node24.Dockerfile
  - architecture/fixtures/valid/linux-project.json
  - architecture/fixtures/valid/linux-systemd-project.json
  - architecture/fixtures/valid/linux-transition-project.json
  - architecture/fixtures/valid/node-sqlite-container-project.json
  - architecture/fixtures/valid/node-sqlite-native-project.json
  - architecture/fixtures/valid/sqlite-project.json
  - architecture/fixtures/valid/windows-project.json
  - architecture/templates/Dockerfile.example
  - architecture/templates/project-architecture.example.json
  - codex/config/project-leak-baseline.json
  - codex/runtime/aisoft_architecture/cli.py
  - codex/runtime/aisoft_architecture/validator.py
  - codex/runtime/tests/test_architecture_as_built.py
  - codex/runtime/tests/test_architecture_cli.py
  - codex/runtime/tests/test_architecture_dockerfile.py
  - codex/runtime/tests/test_architecture_lock.py
  - codex/runtime/tests/test_architecture_pin.py
  - codex/runtime/tests/test_architecture_profile_checksum.py
  - codex/runtime/tests/test_architecture_schema.py
  - codex/runtime/tests/test_architecture_transitions.py
  - codex/tools/aisoft-project-check.sh
  - codex/tools/aisoft-platform-readiness.sh
  - codex/tests/smoke.sh
  - codex/tests/test-aisoft-entry.sh
  - codex/tests/test-architecture-install.sh
  - codex/tests/test-platform-readiness.sh
  - codex/tests/test-project-check.sh
  - 06-运维手册与踩坑集.md
  - usage/CONTRACT.md
  - usage/bundle.json
branch: change/480-architecture-catalog-review
created: 2026-12-24
updated: 2026-12-24
---

# #480 · 架构目录复审并发布新 revision

## 目标与原因

架构目录 `2026.09.0` 过了复审期，锁定它的项目架构校验全部失败，LocalWMS 的发布构建停在第一步。目标有三个：让校验恢复可用，让目录里的版本和支持期限重新可信，下次到期前有人能看到。

2026-12-24 以 `main` = `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9` 核实：

- 真正开始失败的日期是 2026-11-03，不是 12-06。组件来源的复审日期最早到 11-02，从次日起先报 `SOURCE_REVIEW_OVERDUE`，12-06 起改报 `CATALOG_REVIEW_OVERDUE`。
- 只改日期不行。目录推荐的 `next@16.3.0` 在 npm 官方公告库里命中 19 条公告，其中 5 条是 critical 的远程代码执行，修复版本都更高。`fastify@5.12.3` 命中 2 条。Node 24.18.0 之后有 4 个标为安全更新的 24.x 版本，.NET 10.0.9 之后有 7 个。
- 在副本里存档旧目录并换上新 revision 后，LocalWMS 一个文件不改就通过。SFMDigitalBoard 不再报过期，首个诊断变成它自己原有的 `DOCKERFILE_DECLARATION_REQUIRED`，这条之前被过期错误挡住了。校验器一次只报一条，补上声明后旧 lock 还会报 `LOCK_DRIFT`，要重新生成。

## 范围与非范围

做：

1. 逐个复核 31 个组件的官方来源，更新版本、支持期限、依据和复审日期。
2. 发布新 revision，把 `2026.09.0` 的目录和五份 profile 原样存档。
3. 同步 profiles、夹具、模板、测试日期和文档。
4. 增加到期提醒。
5. 发布新的使用包，把存档一起分发。

不做：

- 不改 LocalWMS、SFMDigitalBoard、NewEMaint 仓库，不替它们升级声明、使用包或构建脚本。
- 不放宽任何校验。当前目录过期仍然失败，EOL、`prohibited`、例外到期规则不变，不传 `--catalog-releases` 时的行为不变。
- 不新增组件、profile 或主版本，不改 profile 的组件槽位、过渡名单和 `version`，不改 schema。
- 不延长平台自定的过渡期限（npm 10、React 18、TypeScript 5 到 2027-01-31，Prisma 5 的迁移期限 2026-11-02）。
- 不改技能、`AGENTS.md`、路由表、broker 和 CI 工作流。`smoke.sh` 只给参考校验加 `--catalog-releases` 参数，不增减检查。
- 不改 `architecture/reference/` 的声明和 lock，不清理目录里已登记的项目名。
- 不更新主机清点记录 `architecture/evidence/inventory.json`，它是 2026-08-03 的观测。

## 方案与决策

**D1 版本号与日期。** 新 revision 按发布当月取号：12 月发布用 `2026.12.0`，跨月用 `2027.01.0`。`published_at` 和每条 `retrieved_at` 写实际复核日。目录和 31 条来源用同一个 `review_by`，等于最早一条复核日加 90 天。这样到期日只有一个，不会再出现来源先于目录过期。安全公告随时处理、patch 每月复审、minor 每季复审的既有规则不变。日期一律按 UTC。

**D2 存档。** `architecture/catalog-releases/2026.09.0/` 收目录和五份 profile，字节取自本票 change_base。它们与两个项目使用包里的副本一致，目录规范化哈希等于两个项目 lock 里的 `catalog_sha256`（`1a2b8cfdf0bd315e5fb1b7c0ff7856861e40ce35e905d3bdbe17902eb537f334`）。`test_architecture_pin.py` 钉住目录哈希和六个文件的字节哈希，以后不再改。

**D3 版本怎么更新。** `preferred` 和 `supported` 组件更新到复核当天同一系列的最新稳定版。系列以组件 ID 为界：Ubuntu 限 24.04 LTS，NGINX 限 1.30 稳定分支，Kysely 限 0.29，其余限同一主版本。组件 ID 和 `state` 不变，`lifecycle.status` 按官方来源更新。`sunset` 和 `prohibited` 是存量过渡事实，版本不动，只更新依据，并注明此后是否有安全更新。新出的主版本只记录，不收录。理由是目录若继续推荐已知有严重漏洞的版本，复审就没有意义。固定旧 revision 的项目不受影响。profile 说明和兼容性文字里的旧版本号同步改。Node 24 镜像用多平台 index digest，Node 22 存量条目用 linux/amd64 子清单 digest，两者不互换。

**D4 初查结果。** 下表是 2026-12-24 的读数，来源为各组件官方页面、npm 与 NuGet 官方源、Docker Hub 官方镜像。实施当天重读，与本表不同的逐条写进 verification，以实施当天为准。

| 组件 | 现在 → 拟定 | 期限结论与说明 |
|---|---|---|
| Ubuntu 24.04 | 24.04.4 → 24.04.5 | 标准支持到 2029-05-31，不变 |
| Ubuntu 26.04 | 不变，仍 `prohibited` | 26.04.1 已发布，缺平台 soak 证据，解禁另立票 |
| Windows Server 2025、IIS | 不变 | 主流支持到 2029-11-13，扩展到 2034-11-14，不变 |
| Node 24 | 24.18.0 → 24.24.0 | 到 2028-04-30 不变。2026-10-20 起进入 Maintenance LTS，状态改为 `maintenance`，仍可作 `preferred` |
| Node 24 镜像 | 24.18.0 → 24.24.0-bookworm-slim | 换新 index digest，状态同上 |
| Node 22 与镜像 | 不变，`sunset` | 到 2027-04-30 不变。22.22.3 之后有多次安全更新，写进依据 |
| npm 11 | 11.19.0 → 11.21.3 | 官方无固定期限。npm 12 已发布，不收录 |
| npm 10 | 不变，`sunset` | 平台期限 2027-01-31 不变 |
| Prisma 7 | 7.9.1 → 7.10.1 | 官方无固定期限。三个包同版本。Prisma 8 已发布，不收录 |
| Prisma 5 | 不变，`sunset` | 迁移期限 2026-11-02 已过，新例外不可能合法，写进依据 |
| Kysely 0.29 | 0.29.5 → 0.29.10 | 官方无固定期限 |
| PostgreSQL 18 | 18.4 → 18.7 | 到 2030-11-14，不变。19 已发布，不收录 |
| PostgreSQL 16 | 16.14 → 16.16 | 到 2028-11-09，不变 |
| SQLite 3 | 3.53.3 → 3.55.0 | 官方无固定期限 |
| Docker Engine 29 | 29.7.1 → 29.10.2 | 官方无固定期限 |
| Docker Compose 5 | 5.1.4 → 5.8.1 | 官方无固定期限 |
| NGINX stable | 1.30.4 → 1.30.9 | 官方无固定期限 |
| .NET 10、ASP.NET Core、EF Core | 10.0.9 → 10.0.16 | 到 2028-11-14，不变 |
| .NET SDK 10 | 10.0.301 → 10.0.405 | 同上 |
| Npgsql EF 10 | 10.0.3 → 10.0.4 | 期限按 EF Core 10 兼容关系取，不是 Npgsql 自己的承诺 |
| Next.js 16 | 16.3.0 → 16.5.3 | Active LTS，无固定期限 |
| Next.js 14 | 不变，`prohibited` | 官方仍列为不支持 |
| Fastify 5 | 5.12.3 → 5.12.10 | 官方期限仍为 TBD。6 还在 RC |
| React 19 | 19.2.8 → 19.3.1 | 无固定期限。旧依据说 19.3.0 不可安装，已过时，改写 |
| React 18 | 不变，`sunset` | 平台期限 2027-01-31 不变 |
| TypeScript 6 | 6.0.2 → 6.0.3 | 无固定期限。7.1 已是最新主线，写进依据 |
| TypeScript 5 | 不变，`sunset` | 平台期限 2027-01-31 不变 |

**D5 旧参考和历史夹具保持原样。** ADR 0007 规定平台不重写旧参考 lock。`architecture/reference/` 的声明和 V1 lock 因此一个字节不动，继续固定 `2026.09.0`，改由存档目录校验，正好作为旧格式加旧 revision 的长期样本。新 revision 的 lock 由测试从 `fixtures/valid/` 现场生成。历史 profile 夹具 `before-prose.json`、`after-prose.json` 也不动，对照存档目录测试，配套新增 `fixtures/profile-checksum/project.json`，内容取自 change_base 的 `node-sqlite-native-project.json`。

**D6 到期提醒。** 提前 30 天。校验器新增一个函数取目录与全部来源中最早的 `review_by`，CLI 新增只读子命令：

```text
aisoft-architecture review-status --catalog <file> [--today YYYY-MM-DD]
{"catalog_revision": "...", "days_left": N, "review_by": "YYYY-MM-DD", "status": "ok|due-soon|overdue"}
```

`days_left` 是到期日减当天（UTC）。大于 30 为 `ok`，0 到 30 为 `due-soon`，小于 0 为 `overdue`，与现有「到期当天仍有效」一致。三种状态都退出 0，目录读不懂时退出 2。`validate` 和 `lock` 的输出不变。两个入口使用它：

| 入口 | 谁看 | `due-soon` | `overdue` |
|---|---|---|---|
| `project-check` | 项目会话 | 声明用的就是当前 revision 时，在 `architecture-lock` 后加一行 `NOTE`，写到期日和剩余天数，不改计数和退出码 | 维持现有 GAP |
| `aisoft-platform-readiness.sh` | 平台维护者 | `CATALOG_REVIEW NOTE`，不改退出码 | `CATALOG_REVIEW GAP`，退出码 1 |

目录损坏、缺字段或日期非法时，子命令退出 2。`project-check` 此时不另加提示，由现有 GAP 报告；readiness 报 `CATALOG_REVIEW GAP unreadable`。固定旧 revision 的项目仍只出落后提示，不出到期提醒。这个提醒只针对目录和来源的复审日期，不覆盖组件 EOL、迁移期限和项目例外到期。

readiness 新增 `--today`，只供测试固定日期，避免目录到期后 CI 自己变红。`--render-readme` 和非 Mac 主机拒绝运行的行为不变。没有选「到期后让 CI 失败」，因为那会挡住无关的 PR。

**D7 治理步骤 G0。** 以下文件属于治理或共享守卫，作为一个独立提交先做，提交后停止，由新会话重读合同、差异和现行规则再继续：ADR 0001 例外表和 `project-leak-baseline.json` 各加存档目录一行（3 处命中，字节不可变），`smoke.sh` 的参数，`usage/CONTRACT.md` 的提醒说明。存档六个文件和钉住它们的 `test_architecture_pin.py` 常量放在同一提交，登记、基线和字节一次对齐。G0 不增加人的确认点。

## Acceptance criteria

- [ ] AC-1 目录定稿当天（即 `published_at`）和最终验收当天，各用一次真实 UTC 日期校验模板和 `fixtures/valid/` 中不带例外的声明，全部通过，结果里的 revision 是新的。带例外的三份过渡夹具用固定测试日期（等于发布日）校验通过。`architecture/reference/` 两份 lock 零 diff，经 `--catalog-releases` 校验通过。
- [ ] AC-2 在 2027-01-31 之前，用本分支的 `aisoft-project-check.sh` 检查两个项目的本机检出，记录检出 SHA，它们一个文件都不改。LocalWMS 的 `architecture-lock` 为 PASS，并有 NOTE 指出固定 `2026.09.0`、落后于当前 revision。SFMDigitalBoard 的首个诊断为它自己的 `DOCKERFILE_DECLARATION_REQUIRED`，不再是 `CATALOG_REVIEW_OVERDUE` 或 `SOURCE_REVIEW_OVERDUE`。这不表示 SFMDigitalBoard 补上声明后就全部通过。
- [ ] AC-3 存档六个文件与 change_base 的 Git blob 逐字节一致，测试钉住哈希，改动任一字节测试变红。`2026.08.3` 存档零 diff。
- [ ] AC-4 31 个组件每个都有本次复核的来源、日期和结论。版本或期限结论有变的逐条列出，与 D4 初查不同的另行标明。`official-sources.md` 同步。受治理的 Next.js、React、Prisma 条目的版本、`integrity` 和发布日期与 npm 官方源读回一致。
- [ ] AC-5 `review-status` 在剩 31、30、0 天和过期 1 天时依次给出 `ok`、`due-soon`、`due-soon`、`overdue`。`project-check` 与 readiness 的提示和失败符合 D6 表格。反向证明：某条来源早于目录到期时以来源为准，去掉这段取最小值的逻辑测试变红。
- [ ] AC-6 架构单元测试、全量单元测试和 `bash codex/tests/smoke.sh` 通过。改过的 shell 脚本逐个通过 `bash -n` 和 ShellCheck，包括 `smoke.sh` 自己。
- [ ] AC-7 新使用包版本通过 `usage-bundle.sh --verify --baseline-ref origin/main`，导出目录里存档的六个文件齐全且字节一致。用导出包构造的合成项目固定 `2026.09.0` 时，项目自带工具的 `project-check` 报 `architecture-lock` PASS 和落后 NOTE。
- [ ] AC-8 `architecture/README.md`、`usage/CONTRACT.md` 和 `06` 写明存档 revision、提醒含义和复审做法。verification 列出下表的下游事项，不替项目开票。

## 接口、数据与兼容性影响

| 对象 | 合并后的结果 | 还要谁做什么 |
|---|---|---|
| LocalWMS 检查（用平台检出） | 恢复通过，提示落后 | 无 |
| LocalWMS 自带工具 `.aisoft/bin/aisoft`（包 1.27.1） | 仍失败，包里还是旧目录 | LocalWMS 升级使用包 |
| LocalWMS 发布构建 | 仍失败，错误变成 `PROJECT_CATALOG_MISMATCH`。`build.mjs` 调平台检出的校验器，但没传 `--catalog-releases` | LocalWMS 自己的票。建议只补这个参数，继续固定 `2026.09.0` |
| LocalWMS 若改为升级声明 | `runner.mjs` 精确比对目标机的 Ubuntu 小版本和 Node 版本，回滚要求前后 lock 哈希相同 | 需先升级目标机并单独评估回滚 |
| SFMDigitalBoard（包 1.8.0） | 用平台检出检查时不再报过期，仍缺 Dockerfile 声明。自带的旧包不支持历史快照，仍报过期 | SFM 自己的票：补声明、重新生成并审阅 lock、升级使用包 |
| SFMDigitalBoard 2027-01-31 起 | 8 条例外和 npm 10 同日到期，会再次失败 | SFM 在此之前完成迁移。本票不延期 |
| NewEMaint | 固定 `2026.08.3`，仍报 `DOCKERFILE_DECLARATION_REQUIRED` | 无，不在本票 |
| 自带 profile 的项目升 revision | profile 里的 `catalog_revision` 也要一起改，再生成 lock | 项目自定 |
| 选择升到新 revision 的项目 | 改用新版本号，或按既有规则写 `as_built` 例外。镜像 digest 不能写 `as_built`，例外也绕不过 EOL 和迁移期限 | 项目自定 |
| 装过架构工具的目标主机 | 重装前漂移检查会报旧 | 部署侧另行安排 |

CLI 只增加子命令，`validate`、`lock`、`explain` 的参数和输出不变。lock 格式不变。

`usage/bundle.json` 与 PR #469、#478 都会追加版本。本票不依赖它们。后合入的一方集成 `main`，保留对方已发布的版本，按下一个可用版本重发自己的，再重跑验证并复审新 head。

## 风险与回滚约束

- 官方版本在实施前可能再变。以实施当天读回为准，差异列入 verification。需要换组件系列、改组件 `state` 或延长期限时停下，交负责人决定。
- 网络或官方源读不到时，该组件记 `NOT RUN`，不沿用旧结论冒充复核，也不发布。
- 已发布的使用包版本和目录 revision 只能追加，不能整体 revert 合并提交。出问题时向前修复：保留全部发布记录和存档，把有错的内容改好，发更高的目录 revision 和使用包版本，再验证旧 pin 和新 pin。提醒功能可以单独回退代码后发新包。项目采用新包后的回退由项目自己办。
- 若验收拖到 2027-01-31 或以后，AC-2 中 SFMDigitalBoard 的预期不再成立，停下重新确认，不延长期限。
- 合并不等于安装。`architecture/install.sh` 只适用目标主机，本票不安装。

## 未决问题

无。D3 的更新口径、D6 的 30 天、AC-2 的改写，以及用平台模板代替 `to-spec`、`to-tickets`，负责人 2026-12-24 在确认点 1 一并批准。
