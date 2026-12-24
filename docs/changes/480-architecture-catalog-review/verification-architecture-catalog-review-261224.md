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
status: pending
branch: change/480-architecture-catalog-review
created: 2026-12-24
updated: 2026-12-24
---

# #480 · 验证记录

## 基线与范围

- 基线：`origin/main` = `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`
- 环境：负责人的 Mac。写合同的会话读回为 `claude-opus-5-6` / `high`。
- 本记录负责证明 spec 的全部 8 条验收标准。
- 确认点 1：负责人 2026-12-24 20:46（北京时间）在本票线程答复「批准」，对象是合同提交 `284403aa34c577fa5d1f748fb55a31a4b0bfaf24` 与随附四点（版本更新、提前 30 天提醒、改写 AC-2、模板代替 `to-spec` 和 `to-tickets`）。只授权合同内实施，不含推送、PR、合并、安装和部署。

## 方案阶段核实（2026-12-24）

以下只支撑合同，不算验收结果。

| 检查 | 结果 |
|---|---|
| LocalWMS 声明与 lock 按不同日期校验现有目录 | 10-20 与 11-02 通过；11-03、12-05 报 `SOURCE_REVIEW_OVERDUE`；12-06 报 `CATALOG_REVIEW_OVERDUE` |
| 在 scratch 副本里存档 `2026.09.0`、只换 revision 和日期后，以 2026-12-24 校验 LocalWMS | 传 `--catalog-releases` 时 `valid: true`，固定 `2026.09.0`、当前 `2026.12.0`；不传时 `PROJECT_CATALOG_MISMATCH` |
| 同一副本校验 SFMDigitalBoard | 12-24 报 `DOCKERFILE_DECLARATION_REQUIRED`；2027-02-01 报 `COMPONENT_EOL`（npm 10） |
| 目录哈希 | 平台 `catalog.json`、两个项目 lock 的 `catalog_sha256` 都是 `1a2b8cfdf0bd315e5fb1b7c0ff7856861e40ce35e905d3bdbe17902eb537f334` |
| 两个项目使用包里的目录与两份 profile | 与 change_base 逐字节一致 |
| 级联范围 | 副本里只换目录和 profiles 时，架构测试 101 条中大面积失败，涉及 spec `git_scope` 列出的夹具和测试 |
| 基线架构测试 | `Ran 101 tests in 14.229s`，`OK` |
| npm 官方公告批量接口 | `next@16.3.0` 命中 19 条，其中 critical 5 条；`fastify@5.12.3` 命中 2 条；查询的 `next@16.5.3`、`fastify@5.12.10` 未命中 |
| 在 scratch 克隆里提交存档、新 revision 并模拟发布 1.31.0（只换 revision 和日期，未换组件版本） | `usage-bundle.sh --verify`、`test-usage-bundle.sh`、`test-aisoft-entry.sh`、`test-installer-source-guard.sh`、`test-platform-readiness.sh` 退出 0；`check-project-leak.py` 因存档 3 处命中未登记失败；`test-project-check.sh`、`test-architecture-install.sh` 因固定 revision 与日期失败；`test-installed-drift.sh` 到 110 秒限时前 30 个用例通过、无失败，未跑完 |
| 用该克隆的 `aisoft-project-check.sh` 检查两个真实检出 | LocalWMS `PASS: architecture-lock` 并提示固定 `2026.09.0`；SFMDigitalBoard `GAP: architecture-lock — DOCKERFILE_DECLARATION_REQUIRED`；两者另有与本票无关的 GAP |
| 官方版本读数 | 见 spec D4。来源：nodejs.org、npm 与 NuGet 官方源、dotnet/core 发布清单、postgresql.org、sqlite.org、nginx.org、GitHub 官方发布页、Docker Hub 官方镜像、Ubuntu 与 Microsoft 官方页 |

LocalWMS 与 SFMDigitalBoard 用的是本机检出，只读，未取回远端，SFMDigitalBoard 检出停在 `3bb6b78`。

`to-spec`、`to-tickets` 带 `disable-model-invocation`，只能由人触发，本会话没有调用，spec 与 plan 按平台模板写成。这一替代负责人在确认点 1 批准。

## 方案核对

本票未绑定 `roles`，这不是正式的角色方案审查，只作确认点 1 的参考。

| 轮次 | 审查方 | 核对对象 | 结论 | 发现与处置 |
|---|---|---|---|---|
| 1 | Codex `gpt-6.3-astra` / high（Herdr `t1nb`，只读，工具读回相符） | `42a9aa09b6708725d0e92b7705ff2219815d3a44` | FAIL | 7 条阻断、5 条非阻断，全部采纳，处置见下 |
| 2 | 同上，同一会话 | `bdc21b5024b257dd3fbda650e8288b52dd55602f` | FAIL | F04、N01 两条阻断，N02 到 N05 非阻断，F07 待负责人确认。均已采纳，处置见下 |

第 1 轮处置：

- F01 提醒票的必测依赖未发布的使用包：原 T02、T03 合并为一票，依赖使用包的测试只在发布后跑。
- F02 重写旧参考 lock 违反 ADR 0007：参考文件不动，改由存档目录校验，四个文件移出 `git_scope`。
- F03 缺治理步骤：新增 G0 独立提交并停止，补 `platform-governance`。原 D7「去掉目录里的项目名」取消，避免第二次治理改动。
- F04 2027-01-31 的时间上限：AC-1 分开真实日期与固定日期，AC-2 写明截止日，真实日期终验归 T02。
- F05 整体 revert 违反发布历史只追加：改为向前修复。
- F06 「只剩」不准确：改为首个诊断，并写明之后还有 `LOCK_DRIFT`。
- F07 两个必用技能由模板替代：写进 `override_reason`，提请负责人在确认点 1 确认。
- F08 到 F12：改掉裸 `git show`，补发布参数与 ShellCheck 命令，写清组件系列与状态的区别、异常路径、提醒覆盖范围和下游边界。

第 2 轮剩余两条阻断和四条非阻断也已采纳，改在第 2 轮之后，**修改后的文字没有再送审**：

- F04 真实日期证据：T01 也承担 AC-1，定稿当天校验一次，T02 终验当天再校验一次。
- N01 并行发版：执行期间 `origin/main` 前进时，必测在固定到 `change_base` 的独立克隆里跑，最终集成时再对真实主干验证。写清同号重发的条件。
- N02 到 N05：固定 `change_base` 的取法，统一「组件 `state`」措辞，改正守卫理由，Codex 抽查列为后置审查。

第 2 轮确认 `git_scope` 的 61 个路径没有漏列或明显多列，G0、T01、T02 的执行顺序走得通。

审查方没有网络，spec D4 的官方版本与期限未经第二方核实，实施当天重读，代码审查时抽查。

## 整批基线

```aisoft-execution
{
  "change_base": "bea0489f76acbaf5eff1d4a8db1edc21f909dc2f",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 480,
          "branch": "change/480-architecture-catalog-review",
          "owner": "061cdc84-2451-48b1-996f-fc3e3b17543e",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-480-architecture-catalog-review",
          "provider": "claude",
          "plan_path": "docs/changes/480-architecture-catalog-review/plan-architecture-catalog-review-261224.md",
          "semantic_hash": "0ddfb37d7780c7e3ee7c4092f954223ec115d680054e21cb717723d6ab22a0a9"
        },
        "ticket": "T01",
        "ticket_base": "ea1f67a902ed208193c683733dc8feee00a5d7c5",
        "raw_plan_sha256": "804c131b9b688f9f4609a9144307fb1384a5cd938ec2c413c22d108c2f1bbaeb",
        "scope": [
          "docs/changes/480-architecture-catalog-review/summary-architecture-catalog-review-261224.md",
          "docs/changes/480-architecture-catalog-review/spec-architecture-catalog-review-261224.md",
          "docs/changes/480-architecture-catalog-review/plan-architecture-catalog-review-261224.md",
          "docs/changes/480-architecture-catalog-review/verification-architecture-catalog-review-261224.md",
          "docs/governance/review-evidence-index.md",
          "docs/adr/0001-platform-boundary.md",
          "architecture/README.md",
          "architecture/catalog.json",
          "architecture/catalog-releases/2026.09.0/catalog.json",
          "architecture/catalog-releases/2026.09.0/profiles/linux-node-postgres-v1.json",
          "architecture/catalog-releases/2026.09.0/profiles/linux-node-sqlite-v1.json",
          "architecture/catalog-releases/2026.09.0/profiles/linux-node-systemd-postgres-v1.json",
          "architecture/catalog-releases/2026.09.0/profiles/small-embedded-sqlite-v1.json",
          "architecture/catalog-releases/2026.09.0/profiles/windows-dotnet-postgres-v1.json",
          "architecture/profiles/linux-node-postgres-v1.json",
          "architecture/profiles/linux-node-sqlite-v1.json",
          "architecture/profiles/linux-node-systemd-postgres-v1.json",
          "architecture/profiles/small-embedded-sqlite-v1.json",
          "architecture/profiles/windows-dotnet-postgres-v1.json",
          "architecture/decisions/0002-official-lifecycle-and-state.md",
          "architecture/evidence/official-sources.md",
          "architecture/fixtures/invalid/expired-exception.json",
          "architecture/fixtures/invalid/mutable-oci.json",
          "architecture/fixtures/invalid/semver-range.json",
          "architecture/fixtures/invalid/unknown-component.json",
          "architecture/fixtures/invalid/unknown-field.json",
          "architecture/fixtures/profile-checksum/README.md",
          "architecture/fixtures/profile-checksum/project.json",
          "architecture/fixtures/project-profile/architecture.json",
          "architecture/fixtures/project-profile/profiles/example-node-react-postgres-pm2-v1.json",
          "architecture/fixtures/valid/dockerfiles/node24.Dockerfile",
          "architecture/fixtures/valid/linux-project.json",
          "architecture/fixtures/valid/linux-systemd-project.json",
          "architecture/fixtures/valid/linux-transition-project.json",
          "architecture/fixtures/valid/node-sqlite-container-project.json",
          "architecture/fixtures/valid/node-sqlite-native-project.json",
          "architecture/fixtures/valid/sqlite-project.json",
          "architecture/fixtures/valid/windows-project.json",
          "architecture/templates/Dockerfile.example",
          "architecture/templates/project-architecture.example.json",
          "codex/config/project-leak-baseline.json",
          "codex/runtime/aisoft_architecture/cli.py",
          "codex/runtime/aisoft_architecture/validator.py",
          "codex/runtime/tests/test_architecture_as_built.py",
          "codex/runtime/tests/test_architecture_cli.py",
          "codex/runtime/tests/test_architecture_dockerfile.py",
          "codex/runtime/tests/test_architecture_lock.py",
          "codex/runtime/tests/test_architecture_pin.py",
          "codex/runtime/tests/test_architecture_profile_checksum.py",
          "codex/runtime/tests/test_architecture_schema.py",
          "codex/runtime/tests/test_architecture_transitions.py",
          "codex/tools/aisoft-project-check.sh",
          "codex/tools/aisoft-platform-readiness.sh",
          "codex/tests/smoke.sh",
          "codex/tests/test-aisoft-entry.sh",
          "codex/tests/test-architecture-install.sh",
          "codex/tests/test-platform-readiness.sh",
          "codex/tests/test-project-check.sh",
          "06-运维手册与踩坑集.md",
          "usage/CONTRACT.md",
          "usage/bundle.json"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/480/issue-480-bb5eea6bcd2d3eb5-0ddfb37d7780c7e3.md",
        "scratch": ".superpowers/sdd/issue-480-bb5eea6bcd2d3eb5-0ddfb37d7780c7e3",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "high",
          "skills": "to-spec, to-tickets, executing-plans, verification-before-completion",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider",
          "confirm": "2"
        },
        "source_evidence": {
          "codex/vendor/mattpocock/v1.2.2/manifest.json": {
            "sha256": "a7e1ccccdc1ccc3d0c9af8ec0e7788cf3ac7bc0c308aaaa011ccc493c5d216da",
            "tag": "v1.2.2",
            "commit": "8b36d4fb2635b3c21998dcd8144439c9e5ba7302"
          },
          "codex/vendor/mattpocock/v1.3.1/manifest.json": {
            "sha256": "7cbdaa40307eed3258eddc1019db7f0927864b70d48cd382e202be1e7214e3dd",
            "tag": "v1.3.1",
            "commit": "24fe0ef7737efae15c87225755e9f6f5965e4888"
          },
          "codex/vendor/superpowers/v7.0.0/manifest.json": {
            "sha256": "ad9a021021ce607b35d6aa4e54bf3fb6ef572b148e08966bdf7200293629f692",
            "tag": "v7.0.0",
            "commit": "bb92a77741419a4ab5f06e711a283343f1ada0c3"
          }
        },
        "model_configuration": "not observed by helper; caller records actual model/effort in verification"
      },
      "base": "ea1f67a902ed208193c683733dc8feee00a5d7c5",
      "head": "8049b0e142b13247676f5963d68e0578e4f22351",
      "semantic_hash": "0ddfb37d7780c7e3ee7c4092f954223ec115d680054e21cb717723d6ab22a0a9",
      "validation_sha256": "3b49a8c4d38ea6dcba8078ae0be94196e028a24a1a700bad71859cb5447d6241",
      "ac": {
        "AC-1": "PASS",
        "AC-3": "PASS",
        "AC-4": "PASS"
      },
      "checks": [
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests -p 'test_architecture*.py'",
          "result": "PASS",
          "evidence": "Ran 102 tests in 16.839s，OK。基线 101 条，新增 1 条 Prisma 5 期限精确边界。"
        },
        {
          "command": "bash codex/tests/test-architecture-install.sh",
          "result": "PASS",
          "evidence": "architecture installer idempotence: PASS，退出 0。"
        },
        {
          "command": "六个存档文件对照 change_base 的 Git blob，并计算目录规范化哈希",
          "result": "PASS",
          "evidence": "六个 blob id 逐个相等，目录规范化哈希 1a2b8cfdf0bd315e5fb1b7c0ff7856861e40ce35e905d3bdbe17902eb537f334。"
        },
        {
          "command": "参考目录、2026.08.3 存档、两份历史 profile 与 tampered-lock.json 对 change_base 取差异",
          "result": "PASS",
          "evidence": "零差异。"
        },
        {
          "command": "定稿当天用真实 UTC 日期校验模板与不带例外的合法夹具",
          "result": "PASS",
          "evidence": "2026-12-24T13:02:13Z，不传 --today，模板、四份合法夹具和自带 profile 夹具共 6 份 valid true，catalog_revision 2026.12.0。三份过渡夹具用 --today 2026-12-24 通过。两份参考 lock 经 --catalog-releases 通过。"
        },
        {
          "command": "31 个组件的官方来源读数与目录条目核对",
          "result": "PASS",
          "evidence": "见「组件复核记录」。28 项脚本对照原始响应全部相符，其余结论由人工阅读页面得出。"
        },
        {
          "command": "反向证明：在副本里给存档文件追加一个字节",
          "result": "PASS",
          "evidence": "改 catalog.json 与 windows profile 各一次，test_published_snapshots_are_unchanged 都变红，恢复后变绿。"
        },
        {
          "command": "published_at",
          "result": "PASS",
          "evidence": "这是计划「验证」字段里的字段名，不是命令，按完成闸门的原文匹配登记。核对内容：复核、定稿与实现提交都在 2026-12-24（UTC），没有跨日，published_at 与固定测试日期无需更新重跑。"
        }
      ]
    }
  }
}
```

批准后 #469 合并，`origin/main` 从 `2bd448c7` 前进到 `bea0489f`，使用包到 1.31.0。本分支从未推送，也没有开始回执，于是在 G0 之后变基到新主干，`change_base` 随之取 `bea0489f`。两个主干之间 `architecture/` 零 diff，存档字节不受影响。合同四份文档在变基前后内容相同，批准时的合同提交 `284403aa` 对应变基后的 `dfab81c2`。

## 治理步骤 G0

提交 `1189551b1c0a4c6b72b8c3bea845f0d698a540e6`（变基前为 `8e8d9e23`，以下结果都在变基后重跑），11 个文件，都在 spec D7 之内。提交后写者停止，由新会话接手。

| 检查（2026-12-24） | Result | Evidence |
|---|---|---|
| 存档六个文件与 change_base 的 Git blob | PASS | 六个 blob id 逐个相等，目录规范化哈希为 `1a2b8cfdf0bd315e5fb1b7c0ff7856861e40ce35e905d3bdbe17902eb537f334` |
| `python3 -B codex/tests/check-project-leak.py` | PASS | `5 baseline files, 15 hits; site 7 files, 29 hits`，原为 4 个文件、12 处 |
| 架构单元测试（含存档哈希） | PASS | `Ran 101 tests in 16.232s`，`OK` |
| `test_project_leak.py` | PASS | `OK` |
| smoke 里的两条参考校验，单独运行 | PASS | windows、sqlite 均 rc=0，日期 2026-09-05 |
| `bash codex/tests/test-architecture-install.sh` | PASS | `architecture installer idempotence: PASS` |
| `bash -n` 与 ShellCheck（`smoke.sh`） | PASS | 退出 0 |
| `usage-bundle.sh --verify --baseline-ref origin/main` | FAIL（预期） | 只报 `usage/CONTRACT.md` 与 1.31.0 不一致，T02 发布后消除 |
| 基线：`bea0489f` 的 `CI / verify (push)`，含全量 smoke | PASS | broker 读回 `success`。本机全量 smoke 在 scratch 克隆里另跑，结果由 T02 补记 |

## T01 执行记录

- 接手会话 `061cdc84-2451-48b1-996f-fc3e3b17543e`，`claim-worktree --takeover` 读回 `taken-over`。型号由会话环境读回为 `claude-opus-5-6`，`CLAUDE_EFFORT=high`，与预期相符。接手时 HEAD 为 `ea1f67a902ed208193c683733dc8feee00a5d7c5`，工作树干净。
- 首次 `prepare-ticket 480 T01` 被拒，原因是线上 Issue 标签还是 `needs-analysis`。实施会话没有写标签。交出方补做这一步并读回 `approved` 后，重跑取得开始回执。这期间只读了官方来源，没有改仓库文件。
- 新 revision 为 `2026.12.0`，`published_at` 与全部 `retrieved_at` 为 2026-12-24（UTC），`review_by` 统一为 2027-03-24，即加 90 天。组件 ID、`state`、期限字段、profile 的槽位和 `version` 都没有变。Node 24 及其镜像的 `lifecycle.status` 改为 `maintenance`。
- 固定旧 revision 的测试声明从对应存档取组件版本，`2026.08.3` 与 `2026.09.0` 都测。两个参考和历史 profile 夹具对照存档测试。
- 实现提交 `8049b0e142b13247676f5963d68e0578e4f22351`。

### 与 spec D4 不同的条目

31 个组件的拟定版本与 D4 初查逐个相同，没有版本差异。期限有一条来源冲突：

- **EF Core 10**：EF Core 版本页（`learn.microsoft.com/en-us/ef/core/what-is-new/`）写 2028-11-10。.NET 产品生命周期页、支持政策页和发布元数据写 2028-11-14。D4 只写了后者。目录保持 2028-11-14，依据是 ADR-0002「发现来源冲突时，以产品 lifecycle/source release metadata 为主」。这是交出方按现有 ADR 作的判断，不是负责人的新裁决，交出方另行告知负责人。Npgsql EF 10 按 EF Core 10 的兼容关系跟随。两个日期都写进目录依据与 `official-sources.md`。

D4 没有写到、复核时另外记下的事实，都不改变结论：

- Ubuntu 24.04 的发行列表把标准支持写成 2029 年 6 月，发行说明写明 2029-05-31，取有具体日期的后者。Ubuntu 26.04 的发行说明写 2031 年 4 月，发行列表写 2031 年 5 月，条目是 `prohibited`，原值不变。
- npm 上 `prisma` 的 `latest` 已指向 8.0.1，`@prisma/client` 与 `@prisma/adapter-pg` 仍是 7.10.1。不固定版本安装会得到不一致的组合，已写进兼容性说明。
- Next.js 16.5.3 的 peer 范围多了 React `^18.2.0`，原文字只写 `^19.0.0`，已改。

### 组件复核记录

复核日期都是 2026-12-24（UTC），全部读到，没有 `NOT RUN`。内容与 `architecture/evidence/official-sources.md` 相同。

| Component | 2026.09.0 → 2026.12.0 | 官方来源 | 结论 |
|---|---|---|---|
| `os.ubuntu.24-04-4` | 24.04.4 → 24.04.5 | <https://documentation.ubuntu.com/release-notes/24.04/>, <https://documentation.ubuntu.com/project/release-team/list-of-releases/> | 24.04.5 released 2026-09-10. Standard support to 2029-05-31, EOL April 2039: unchanged. The release list shows June 2029; the exact date in the release notes governs. |
| `os.ubuntu.26-04` | 26.04, unchanged | <https://documentation.ubuntu.com/project/release-team/list-of-releases/>, <https://documentation.ubuntu.com/release-notes/26.04/> | 26.04.1 released 2026-08-27. Still prohibited: no platform soak evidence. The release list gives standard support to May 2031, the release notes April 2031; the recorded 2031-05-31 is unchanged and gates nothing while the entry is prohibited. |
| `os.windows-server.2025` | build 26100, unchanged | <https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2025>, <https://learn.microsoft.com/en-us/windows/release-health/windows-server-release-info> | Mainstream 2029-11-13, extended 2034-11-14: unchanged. |
| `runtime.node.24` | 24.18.0 → 24.24.0 | <https://nodejs.org/dist/index.json>, <https://raw.githubusercontent.com/nodejs/Release/main/schedule.json>, <https://nodejs.org/en/about/previous-releases> | Security release of 2026-12-07; 24.18.1, 24.22.1 and 24.22.3 were security releases too. Maintenance LTS since 2026-10-20, so `lifecycle.status` becomes `maintenance`. EOL 2028-04-30: unchanged. |
| `runtime.node.22` | 22.22.3, unchanged | <https://nodejs.org/en/download/archive/v22.22.3>, <https://nodejs.org/dist/index.json> | EOL 2027-04-30: unchanged. Five later security releases: 22.23.0, 22.23.2, 22.23.4, 22.23.5, 22.24.0. |
| `package.npm.11` | 11.19.0 → 11.21.3 | <https://registry.npmjs.org/npm/11.21.3> | Published 2026-11-18, highest stable 11.x. No fixed EOL. npm 12.2.3 is `latest` and is not catalogued. |
| `package.npm.10` | 10.0.0, unchanged | <https://docs.npmjs.com/cli/v10/using-npm/changelog/>, <https://registry.npmjs.org/npm/10.0.0> | Platform deadline 2027-01-31: unchanged. Later releases up to 10.9.11; no advisory for the npm package at 10.0.0. |
| `orm.prisma.7` | 7.9.1 → 7.10.1 | <https://github.com/prisma/prisma/releases/tag/7.10.1>, Registry [prisma](https://registry.npmjs.org/prisma/7.10.1), [client](https://registry.npmjs.org/%40prisma%2Fclient/7.10.1), [adapter-pg](https://registry.npmjs.org/%40prisma%2Fadapter-pg/7.10.1) | All three published to npm 2026-10-15; the GitHub release is dated 2026-10-19. No fixed EOL. The `prisma` CLI `latest` tag is 8.0.1 (2026-12-22) while client and adapter stay on 7.10.1; Prisma 8 is not catalogued. |
| `orm.prisma.5` | 5.22.0, unchanged | <https://github.com/prisma/prisma/releases/tag/5.22.0> | Final v5 release, no advisory. The platform `migrate_by` 2026-11-02 has passed: no new exception can be valid. |
| `orm.kysely.0-29` | 0.29.5 → 0.29.10 | <https://github.com/kysely-org/kysely/releases/tag/v0.29.10>, <https://registry.npmjs.org/kysely> | Published 2026-12-17, `latest`, engines node `>=22.0.0`. No support table. |
| `database.postgresql.18` | 18.4 → 18.7 | <https://www.postgresql.org/support/versioning/>, <https://www.postgresql.org/docs/release/18.7/> | Released 2026-11-12 with security fixes. Final release 2030-11-14: unchanged. 19 was released 2026-11-19 and is not catalogued. |
| `database.postgresql.16` | 16.14 → 16.16 | <https://www.postgresql.org/support/versioning/>, <https://www.postgresql.org/docs/release/16.16/> | Released 2026-11-12 with security fixes. Final release 2028-11-09: unchanged. |
| `database.sqlite.3` | 3.53.3 → 3.55.0 | <https://sqlite.org/changes.html> | Released 2026-12-07. No fixed EOL. |
| `container.docker-engine.29` | 29.7.1 → 29.10.2 | <https://docs.docker.com/engine/release-notes/29/> | Released 2026-12-10 with a security fix. No fixed EOL. |
| `container.compose.5` | 5.1.4 → 5.8.1 | <https://github.com/docker/compose/releases/tag/v5.8.1> | Released 2026-11-27 with checksums, provenance and SBOM. No fixed EOL. |
| `proxy.nginx.1-30` | 1.30.4 → 1.30.9 | <https://nginx.org/en/download.html>, <https://nginx.org/en/CHANGES-1.30> | Stable, released 2026-12-09 with security fixes. No fixed EOL. |
| `runtime.dotnet.10` | 10.0.9 → 10.0.16 | <https://github.com/dotnet/core/blob/main/release-notes/10.0/releases.json> | Released 2026-12-08; all seven releases after 10.0.9 are security releases. EOL 2028-11-14: unchanged. |
| `toolchain.dotnet-sdk.10` | 10.0.301 → 10.0.405 | same metadata | Latest SDK, ships with runtime 10.0.16. EOL as above. |
| `framework.aspnet-core.10` | 10.0.9 → 10.0.16 | same metadata | EOL as above. |
| `orm.ef-core.10` | 10.0.9 → 10.0.16 | <https://learn.microsoft.com/en-us/ef/core/what-is-new/>, NuGet feed `microsoft.entityframeworkcore` | Published 2026-12-08. 2028-11-14 kept; see the conflict note below. |
| `orm.npgsql-ef.10` | 10.0.3 → 10.0.4 | <https://www.nuget.org/packages/Npgsql.EntityFrameworkCore.PostgreSQL/10.0.4> | Published 2026-11-20, depends on EF Core `[10.0.15, 11.0.0)`. Date follows EF Core 10, not a promise by Npgsql. |
| `framework.iis.server-2025` | unchanged | <https://learn.microsoft.com/en-us/windows-server/administration/server-core/server-core-roles-and-services> | `Web-Server` role; lifecycle inherits Windows Server 2025. |
| `framework.next.16` | 16.3.0 → 16.5.3 | <https://registry.npmjs.org/next/16.5.3>, <https://nextjs.org/support-policy> | Published 2026-12-17. Active LTS, no fixed EOL. Advisories: 19 (5 critical) for 16.3.0, none for 16.5.3. Peers now also accept React `^18.2.0`. |
| `framework.next.14` | 14.2.33, unchanged | <https://nextjs.org/support-policy>, <https://registry.npmjs.org/next> | Still unsupported and prohibited. npm marks 14.2.33 deprecated for a security vulnerability; 14.2.35 is the last 14.x release. |
| `framework.fastify.5` | 5.12.3 → 5.12.10 | <https://registry.npmjs.org/fastify/5.12.10>, <https://fastify.dev/docs/latest/Reference/LTS/> | Published 2026-12-15. End of LTS still TBD. Advisories: 2 for 5.12.3, none for 5.12.10. 6.0.0 is a release candidate. |
| `frontend.react.19` | 19.2.8 → 19.3.1 | <https://react.dev/versions>, Registry [react](https://registry.npmjs.org/react/19.3.1), [react-dom](https://registry.npmjs.org/react-dom/19.3.1) | Published 2026-10-14. No fixed EOL. The earlier statement that 19.3.0 is not installable no longer holds: it was released 2026-09-09. |
| `frontend.react.18` | 18.3.1, unchanged | <https://github.com/facebook/react/blob/main/CHANGELOG.md>, <https://registry.npmjs.org/react> | Platform deadline 2027-01-31: unchanged. No later 18.x release, no advisory. |
| `toolchain.typescript.6` | 6.0.2 → 6.0.3 | <https://registry.npmjs.org/typescript/6.0.3>, <https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html> | Published 2026-04-16, highest stable 6.x. No fixed EOL. 7.1.2 is `latest` and is not catalogued. |
| `toolchain.typescript.5` | 5.8.3, unchanged | <https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-8.html>, <https://registry.npmjs.org/typescript/5.8.3> | Platform deadline 2027-01-31: unchanged. Later 5.x releases up to 5.9.3; no advisory for 5.8.3. |
| `oci.node.24-bookworm-slim` | 24.18.0 → 24.24.0 | <https://hub.docker.com/_/node> and Docker Registry V2 manifest | Index `sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202` (amd64, arm64/v8, ppc64le), pushed 2026-12-19, docker-node revision `b2c4882e`. Status and dates follow Node 24. |
| `oci.node.22-bookworm-slim` | 22.22.3, unchanged | <https://hub.docker.com/_/node> and Docker Registry V2 manifest | Index and linux/amd64 child digests read back unchanged. Does not contain the later Node 22 security releases. |

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 全部必测 | PASS | 见执行围栏 T01 的 `checks` |
| T01 之后的使用包校验 | FAIL（预期） | T02 发布后消除 |
| T02 | NOT RUN | 未开始 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 部分 | T01：定稿当天真实日期校验、过渡夹具与参考 lock 通过。最终验收当天的复验归 T02 |
| AC-2 | NOT RUN | 未实施 |
| AC-3 | PASS | T01：六个 blob 与 change_base 相等，哈希测试与反向证明通过，`2026.08.3` 零差异 |
| AC-4 | PASS | T01：「组件复核记录」31 行，差异单列，受治理 npm 条目的版本、`integrity`、日期与官方源相符 |
| AC-5 | NOT RUN | 未实施 |
| AC-6 | NOT RUN | 未实施 |
| AC-7 | NOT RUN | 未实施 |
| AC-8 | NOT RUN | 未实施 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex | 待填写 | NOT RUN | 待填写 |

## 遗留风险与未完成项

- 全部验收标准未执行。
- 下游事项见 spec「接口、数据与兼容性影响」，都不在本票实施。
