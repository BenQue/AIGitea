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
    },
    "T02": {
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
        "ticket": "T02",
        "ticket_base": "cbf38dd825827d22c85354622630fb1ca4b5843b",
        "raw_plan_sha256": "b5c8fdadda47b3e6f7ed8f1c471c9a5d264735974f17123450dd32d3ccdba20a",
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
      }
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
| 基线：`bea0489f` 的 `CI / verify (push)`，含全量 smoke | PASS | broker 读回 `success`。本机全量 smoke 由交出方在 scratch 克隆里对 `bea0489f76acbaf5eff1d4a8db1edc21f909dc2f` 运行 `env -u GIT_EDITOR bash codex/tests/smoke.sh`，rc=0，末行 `Codex platform static smoke checks passed`。结果由交出方提供，T02 补记 |

## T01 执行记录

- 接手会话 `061cdc84-2451-48b1-996f-fc3e3b17543e`，`claim-worktree --takeover` 读回 `taken-over`。开工前从会话环境读回了实际型号与强度，与路由和计划的预期相符。接手时 HEAD 为 `ea1f67a902ed208193c683733dc8feee00a5d7c5`，工作树干净。
- 首次 `prepare-ticket 480 T01` 被拒，原因是线上 Issue 标签还是 `needs-analysis`。实施会话没有写标签。交出方补做这一步并读回 `approved` 后，重跑取得开始回执。这期间只读了官方来源，没有改仓库文件。
- 新 revision 为 `2026.12.0`，`published_at` 与全部 `retrieved_at` 为 2026-12-24（UTC），`review_by` 统一为 2027-03-24，即加 90 天。组件 ID、`state`、`support_end`、`eol`、`migrate_by`、profile 的槽位和 `version` 都没有变。Node 24 及其镜像的 `lifecycle.status` 改为 `maintenance`。
- 固定旧 revision 的测试声明从对应存档取组件版本，`2026.08.3` 与 `2026.09.0` 都测。两个参考和历史 profile 夹具对照存档测试。
- 实现提交 `8049b0e142b13247676f5963d68e0578e4f22351`。

### 与 spec D4 不同的条目

31 个组件的拟定版本与 D4 初查逐个相同，没有版本差异。期限有一条来源冲突：

- **EF Core 10**：EF Core 版本页（`learn.microsoft.com/en-us/ef/core/what-is-new/`）写 2028-11-10。.NET 产品生命周期页、支持政策页和发布元数据写 2028-11-14。D4 只写了后者。目录保持 2028-11-14，依据是 ADR-0002「发现来源冲突时，以产品 lifecycle/source release metadata 为主」。这先是交出方按现有 ADR 作的判断。负责人 2026-12-24 21:53（北京时间）在本票线程就此答复「同意」，保留 2028-11-14，并把两个日期都写进依据。Npgsql EF 10 按 EF Core 10 的兼容关系跟随。两个日期都写进目录依据与 `official-sources.md`。

D4 没有写到、复核时另外记下的事实，都不改变结论：

- Ubuntu 24.04 的发行列表把标准支持写成 2029 年 6 月，发行说明写明 2029-05-31，取有具体日期的后者。Ubuntu 26.04 的发行说明写 2031 年 4 月，发行列表写 2031 年 5 月，条目是 `prohibited`，原值不变。
- npm 上 `prisma` 的 `latest` 已指向 8.0.1，`@prisma/client` 与 `@prisma/adapter-pg` 仍是 7.10.1。不固定版本安装会得到不一致的组合，已写进兼容性说明。
- Next.js 16.5.3 的 peer 范围多了 React `^18.2.0`，原文字只写 `^19.0.0`，已改。

### 组件复核记录

复核日期都是 2026-12-24（UTC），全部读到，没有 `NOT RUN`。内容与 `architecture/evidence/official-sources.md` 相同。

| Component | 2026.09.0 → 2026.12.0 | 官方来源 | 结论 |
|---|---|---|---|
| `os.ubuntu.24-04-4` | 24.04.4 → 24.04.5 | <https://documentation.ubuntu.com/release-notes/24.04/>, <https://documentation.ubuntu.com/project/release-team/list-of-releases/> | 24.04.5 released 2026-09-10. Standard support to 2029-05-31, EOL April 2039: unchanged. The release list shows June 2029; the exact date in the release notes governs. |
| `os.ubuntu.26-04` | 26.04, unchanged | <https://documentation.ubuntu.com/project/release-team/list-of-releases/>, <https://documentation.ubuntu.com/release-notes/26.04/> | 26.04.1 released 2026-08-27. Still prohibited: no platform soak evidence. The release list gives standard support to May 2031, the release notes April 2031; the recorded 2031-05-31 is unchanged and gates nothing while the entry is prohibited. Later security updates: yes, see below. |
| `os.windows-server.2025` | build 26100, unchanged | <https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2025>, <https://learn.microsoft.com/en-us/windows/release-health/windows-server-release-info> | Mainstream 2029-11-13, extended 2034-11-14: unchanged. |
| `runtime.node.24` | 24.18.0 → 24.24.0 | <https://nodejs.org/dist/index.json>, <https://raw.githubusercontent.com/nodejs/Release/main/schedule.json>, <https://nodejs.org/en/about/previous-releases> | Security release of 2026-12-07; 24.18.1, 24.22.1 and 24.22.3 were security releases too. Maintenance LTS since 2026-10-20, so `lifecycle.status` becomes `maintenance`. EOL 2028-04-30: unchanged. |
| `runtime.node.22` | 22.22.3, unchanged | <https://nodejs.org/en/download/archive/v22.22.3>, <https://nodejs.org/dist/index.json> | EOL 2027-04-30: unchanged. Five later security releases: 22.23.0, 22.23.2, 22.23.4, 22.23.5, 22.24.0. |
| `package.npm.11` | 11.19.0 → 11.21.3 | <https://registry.npmjs.org/npm/11.21.3> | Published 2026-11-18, highest stable 11.x. No fixed EOL. npm 12.2.3 is `latest` and is not catalogued. |
| `package.npm.10` | 10.0.0, unchanged | <https://docs.npmjs.com/cli/v10/using-npm/changelog/>, <https://registry.npmjs.org/npm/10.0.0> | Platform deadline 2027-01-31: unchanged. Later security updates: yes, through bundled dependencies up to 10.9.11, see below. |
| `orm.prisma.7` | 7.9.1 → 7.10.1 | <https://github.com/prisma/prisma/releases/tag/7.10.1>, Registry [prisma](https://registry.npmjs.org/prisma/7.10.1), [client](https://registry.npmjs.org/%40prisma%2Fclient/7.10.1), [adapter-pg](https://registry.npmjs.org/%40prisma%2Fadapter-pg/7.10.1) | All three published to npm 2026-10-15; the GitHub release is dated 2026-10-19. No fixed EOL. The `prisma` CLI `latest` tag is 8.0.1 (2026-12-22) while client and adapter stay on 7.10.1; Prisma 8 is not catalogued. |
| `orm.prisma.5` | 5.22.0, unchanged | <https://github.com/prisma/prisma/releases/tag/5.22.0> | Final v5 release, so no later security update exists. The platform `migrate_by` 2026-11-02 has passed: no new exception can be valid. |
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
| `framework.next.14` | 14.2.33, unchanged | <https://nextjs.org/support-policy>, <https://registry.npmjs.org/next> | Still unsupported and prohibited. npm marks 14.2.33 deprecated for a security vulnerability. Later security updates: yes, 14.2.34 and 14.2.35, see below. `lifecycle.status` stays `maintenance` only because the schema has no unsupported value. |
| `framework.fastify.5` | 5.12.3 → 5.12.10 | <https://registry.npmjs.org/fastify/5.12.10>, <https://fastify.dev/docs/latest/Reference/LTS/> | Published 2026-12-15. End of LTS still TBD. Advisories: 2 for 5.12.3, none for 5.12.10. 6.0.0 is a release candidate. |
| `frontend.react.19` | 19.2.8 → 19.3.1 | <https://react.dev/versions>, Registry [react](https://registry.npmjs.org/react/19.3.1), [react-dom](https://registry.npmjs.org/react-dom/19.3.1) | Published 2026-10-14. No fixed EOL. The earlier statement that 19.3.0 is not installable no longer holds: it was released 2026-09-09. |
| `frontend.react.18` | 18.3.1, unchanged | <https://github.com/facebook/react/blob/main/CHANGELOG.md>, <https://registry.npmjs.org/react> | Platform deadline 2027-01-31: unchanged. No later 18.x release, so no later security update exists. |
| `toolchain.typescript.6` | 6.0.2 → 6.0.3 | <https://registry.npmjs.org/typescript/6.0.3>, <https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html> | Published 2026-04-16, highest stable 6.x. No fixed EOL. 7.1.2 is `latest` and is not catalogued. |
| `toolchain.typescript.5` | 5.8.3, unchanged | <https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-8.html>, <https://registry.npmjs.org/typescript/5.8.3> | Platform deadline 2027-01-31: unchanged. Later 5.x releases 5.9.2 and 5.9.3. Later security updates: none on record, see below. |
| `oci.node.24-bookworm-slim` | 24.18.0 → 24.24.0 | <https://hub.docker.com/_/node> and Docker Registry V2 manifest | Index `sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202` (amd64, arm64/v8, ppc64le), pushed 2026-12-19, docker-node revision `b2c4882e`. Status and dates follow Node 24. |
| `oci.node.22-bookworm-slim` | 22.22.3, unchanged | <https://hub.docker.com/_/node> and Docker Registry V2 manifest | Index and linux/amd64 child digests read back unchanged. Does not contain the later Node 22 security releases. |

## T02 执行记录

- 同一会话接续 T01，`ticket_base` 为 `cbf38dd825827d22c85354622630fb1ca4b5843b`。实现提交 `e119f83797ec0291cb040643acff47923ad913fe`，之后 `0def4c8c7da1a2fd8946c25da327a62ef1cc4d99` 只把 readiness 测试里一条断言改成显式失败，因为 bash 3.2 下裸 `[[ ]]` 失败不会终止脚本。代码-1 之后的修复在 `db9b92468b1611e16d7e23a3abe21fd122acff90`。下表是最后这个提交上的结果，只有计划原文的单测命令是在 `e119f837` 上运行的。代码-1 修复之前，`origin/main` 一直等于 `change_base`。修复后首轮重跑时，#482 合并，本机 `origin/main` 前进到 `13d9fc890319c67758f1c6ff3f6e630550852218`，smoke 与 3 条 installer 单测被落后闸门拒绝，与本票改动无关。按计划改在独立克隆里重跑，克隆的 HEAD 为修复提交，`origin/main` 固定为 `change_base`。这只证明相对 `change_base` 成立，集成后的结果见「最终集成」。
- 到期日只在 `catalog_review_by` 一处计算，既有的过期判断也改用它。`project-check` 与 readiness 都调用 `review-status`。
- 使用包 `1.32.0`，摘要 `sha256:160f6600e1e661d01d260e44f92552ac39343e9378102f93a3e5c699a27de6c6`，成员 98 变 104，新增的就是六个存档文件。已发布的 40 条记录逐条未变。代码-1 修复后成员有变，`1.32.0` 尚未进入 `origin/main`，按计划只移除本票这条未发布记录，再用原参数重发，摘要是重发后的。
- 先写测试再实现。实现前，`review-status` 的 4 个用例和 readiness 测试都失败。
- 执行中 `test-project-check.sh` 曾报 `unbound variable` 而退出码仍为 0，原因是 macOS 的 bash 3.2 遇到变量后紧跟中文标点会认错名字，EXIT trap 又盖掉了退出码。已改用花括号。因此各脚本都按末行的成功标记判定，不只看退出码。

### 必测结果

| 命令（2026-12-24） | Result | Evidence |
|---|---|---|
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` | PASS | `VERIFIED 1.32.0`，rc=0 |
| `bash codex/tests/test-project-check.sh` | PASS | `project check tests passed (79 cases)` |
| `bash codex/tests/test-platform-readiness.sh` | PASS | `platform readiness tests passed` |
| `bash codex/tests/test-aisoft-entry.sh` | PASS | `test-aisoft-entry: PASS` |
| `PYTHONPATH=codex/runtime python3 -B -m unittest discover -s codex/runtime/tests` | **FAIL（主干原有）** | `Ran 1012 tests`，`errors=1`。唯一的错误是 `test_review_candidate.py` 用相对导入，这种写法加载不了。在 `bea0489f` 的副本里同样失败 |
| 同上，加 `-t codex/runtime` | PASS | smoke 内 `Ran 1032 tests in 401.050s`，`OK`，包含上一行加载不了的模块。另分四片单独跑一遍，318、293、216、205 条，合计 1032 条，0 失败 |
| `bash codex/tests/smoke.sh` | PASS | rc=0，末行 `Codex platform static smoke checks passed.` |
| `shellcheck`，计划列出的七个文件 | PASS | rc=0，无输出 |
| `bash -n`，七个文件逐个 | PASS | 退出 0 |

单测和 smoke 都带 `env -u GIT_EDITOR`。

代码-1 修复之前，另在 Linux 容器（bash 5.2）里跑了受影响的五项，集成后又跑过一次，见「最终集成」：架构单测 106 条、`test-project-check.sh`、`test-architecture-install.sh`、`test-platform-readiness.sh`、`test-aisoft-entry.sh`，都通过。后两项起初失败，在 `bea0489f` 上失败点相同，原因是容器里没有已安装的 broker manifest、自带的 jq 太旧，补上后通过。这不代替 required CI。

**负责人裁决**：计划里的全量单测命令按原文达不到「退出 0」，如实记 FAIL。原因是主干原有的导入写法，`change_base` 上同样失败，文件不在 `git_scope`，plan 也没有改。负责人 2026-12-24 21:53（北京时间）在本票线程答复「同意」，对象是交出方提出的处理：不改计划，如实记录原文命令的 FAIL 及原因，AC-6 用带 `-t codex/runtime` 的结果验收。T02 保持 `in-progress`，不写完成回执。

### 真实项目检查

时间 2026-12-24（UTC），工具为本分支的 `aisoft-project-check.sh`，在 `e119f837` 和代码-1 修复后的提交上各跑一次，结果相同，不传 `--today`。两个检出原本就有未跟踪文件，检查前后 `git status` 与 `git diff HEAD` 相同，HEAD 不变，没有改动任何文件，也没有取回远端。

| 项目 | 检出 | `architecture-lock` 原文 | 整个检查 |
|---|---|---|---|
| LocalWMS | `7386629d8a1c37934031465de0ac36ef7ed336c7` | `PASS: architecture-lock`；`NOTE: architecture-lock — catalog pin 2026.09.0，平台当前 2026.12.0，该 revision 已过 review_by；升级走项目 Issue` | rc=1，`pass=9 gap=1 skip=3`，唯一的 GAP 是它自己的 `ci-registry-preflight` |
| SFMDigitalBoard | `3bb6b78526d66ddf1ca5c098954086561eaf3018` | `GAP: architecture-lock — DOCKERFILE_DECLARATION_REQUIRED：容器交付必须声明全部 Dockerfile。` | rc=1，`pass=5 gap=5 skip=3`，另外四项 GAP 为 `change-documents`、`ci-merge-preview`、`ci-registry-preflight`、`delivery-profile`，都与目录无关 |

### 终验当天复验、边界与反向证明

| 检查 | Result | Evidence |
|---|---|---|
| 终验当天真实 UTC 日期（修复后重跑于 2026-12-24T13:52:25Z，不传 `--today`） | PASS | 模板、四份合法夹具、自带 profile 夹具 6 份，加两份参考 lock，全部 `valid: true`。三份过渡夹具用固定日期通过 |
| `review-status` 边界 | PASS | 剩 31、30、0 天和过期 1 天依次为 `ok`、`due-soon`、`due-soon`、`overdue`，并与同日 `validate` 的结果一致 |
| 来源早于目录到期 | PASS | CLI 与 readiness 都以来源日期为准 |
| 目录损坏、缺字段、日期非法 | PASS | 代码-1 指出初版只检查了部分字段，已修。现在凡是 `validate` 因结构或日期拒绝的目录，子命令都退出 2，readiness 报 `CATALOG_REVIEW GAP unreadable`、退出码 1，`project-check` 只有现有 GAP |
| 当前目录实读 | PASS | `days_left` 90，`review_by` 2027-03-24；readiness 输出 `CATALOG_REVIEW PASS` |
| 反向证明：副本里去掉对来源取最小值的逻辑 | PASS | `test_review_status_uses_the_earliest_source` 四个子例变红，readiness 测试停在 2027-02-01 那一例 |
| 导出目录 | PASS | `--build` 后六个存档文件与仓库逐字节相同。合成项目固定 `2026.09.0`，自带工具报 `PASS: architecture-lock` 和落后 NOTE（`test-aisoft-entry.sh`） |
| 改动范围 | PASS | `change_base` 到 HEAD 的改动都在 `git_scope` 内 |

### 下游事项核对

只读运行，不替项目开票。

| 对象 | 实测 |
|---|---|
| LocalWMS 用平台检出检查 | 通过并提示落后 |
| LocalWMS 自带工具（包 1.27.1） | 仍为 `CATALOG_REVIEW_OVERDUE`，需升级使用包 |
| LocalWMS 发布构建 | 按 `build.mjs` 的参数直接调用校验器，得到 `PROJECT_CATALOG_MISMATCH`，需它自己补 `--catalog-releases`。没有运行构建本身 |
| LocalWMS 升级声明的限制 | `scripts/release/runner.mjs` 第 13、14 行精确比对目标机的 Ubuntu 小版本与 Node 版本，与 spec 相符。回滚的 lock 哈希要求没有重新核对，沿用 spec |
| SFMDigitalBoard 自带工具（包 1.8.0） | 仍为 `CATALOG_REVIEW_OVERDUE` |
| SFMDigitalBoard 2027-01-31 起 | 01-30 为 `DOCKERFILE_DECLARATION_REQUIRED`，01-31 起为 `COMPONENT_EOL`。8 条例外都在 2027-01-31 到期 |
| NewEMaint（`a3ecc09f4b8dd34d6e242362660c0469c78d7097`） | 固定 `2026.08.3`，仍为 `DOCKERFILE_DECLARATION_REQUIRED` |
| 自带 profile 的项目、升到新 revision 的项目、装过架构工具的目标主机 | 没有对应的现场检查，见 spec |

## 代码-1 处置

审查原文由交出方保存，结论 FAIL，审查 head `0a2937b4e94b07e0d59e8f8e2c47ea70d0699452`。修复提交 `db9b92468b1611e16d7e23a3abe21fd122acff90`，都算在 T02 内，T01 的回执没有改动，`prepare-ticket 480 T02 --resume` 重新核对通过。

| 发现 | 处置 |
|---|---|
| F01 `review-status` 放过部分损坏目录 | 已修。先用 `validate_catalog` 的存档模式做全部结构和日期检查，它只跳过「已过复审期」，再算日期。schema 取自目录旁的 `schemas/`，找不到退出 2。先写的反例全部变红后再改：缺 `published_at`、缺组件 `id`、`retrieved_at` 为 2026-02-30、期限顺序颠倒、缺 schema。每个反例同时断言 `validate` 也拒绝。readiness 对前三种和缺 schema 都得到 `GAP unreadable`、退出码 1 |
| F02 存量条目缺安全更新结论 | 已修，见下表。Ubuntu 26.04、npm 10、Next.js 14 都有后续安全更新。TypeScript 5 在官方记录里没有查到，写明这是「没有记录」，不是官方声明 |
| F03 计划原文的全量单测命令 | 负责人 2026-12-24 21:53（北京时间）答复「同意」：不改 plan，原文命令如实记 FAIL 及原因，AC-6 用带 `-t codex/runtime` 的结果验收 |
| N01 EF Core 10 日期 | 交出方先按 ADR-0002 判断保留 2028-11-14，负责人 2026-12-24 21:53（北京时间）答复「同意」。两个日期都写进依据 |
| N02 `--today` 格式 | 已修。`review-status` 与 readiness 只收 `YYYY-MM-DD`，空字符串按用法错误退出 2。旧命令没有改 |
| N03 只换 revision 的测试 | 已修。组件版本改从 `2026.08.3` 存档映射，存档里没有的组件直接报错 |
| N04 既有的裸 `[[ ]]` 断言 | 不在本票，记为残留 |
| N05 文字误导 | 已修。Next.js 14 的依据写明 `maintenance` 只是历史值，起作用的是 EOL 和 `prohibited`。`linux-node-postgres-v1` 的 HTTPS 说法改成 http 或 https。`linux-node-systemd-postgres-v1` 有同一句，一并改了 |

readiness 与 `project-check` 测试的固定日期改为取目录的 `published_at`，下次发布 revision 不用再改。

存量条目在固定版本之后有没有安全更新（2026-12-24 查询）：

| Retained entry | Security updates released after the pinned version | Advisories against the pinned package itself |
|---|---|---|
| Ubuntu 26.04 | Yes. [Ubuntu Security Notices](https://ubuntu.com/security/notices?release=resolute) list 846 notices for 26.04, the newest USN-9923-1 of 2026-12-23. | Not applicable: the pin names a release, and its state depends on the applied updates. |
| Node.js 22.22.3 and its image | Yes: 22.23.0, 22.23.2, 22.23.4, 22.23.5 and 22.24.0 are marked `security` in the official release index. | Not queried. |
| npm 10.0.0 | Yes, through bundled dependencies. The published tarballs were compared: 10.0.0 bundles tar 6.1.15 and cross-spawn 7.0.3, 10.9.11 bundles tar 7.5.22 and cross-spawn 7.0.6. [CVE-2026-24842](https://github.com/advisories/GHSA-34x7-hfp2-rc4v) in tar is fixed in 7.5.7. The [v10 changelog](https://github.com/npm/cli/blob/release/v10/CHANGELOG.md) lists these as dependency updates without a security label, and bundled packages in 10.9.11 still have open advisories. | None. GHSA-3966-f6p6-2qr9 (CVE-2026-0775) once named npm `<= 11.8.0`; it was withdrawn 2026-02-06 with the note that the npm CLI should not be listed as affected. |
| Prisma 5.22.0 | No later v5 release exists. | None. |
| Next.js 14.2.33 | Yes, both later releases: 14.2.34 fixes [GHSA-mwv6-3258-q52c](https://github.com/advisories/GHSA-mwv6-3258-q52c), 14.2.35 completes it as [GHSA-5j59-xgg2-r9c4](https://github.com/advisories/GHSA-5j59-xgg2-r9c4) ([announcement](https://nextjs.org/blog/security-update-2025-12-11)). Nothing followed for 14.x. | 28 for 14.2.33 and still 26 for 14.2.35. |
| React 18.3.1 | No later v18 release exists. | None. |
| TypeScript 5.8.3 | None on record. The later 5.x releases are 5.9.2 and 5.9.3. The [TypeScript repository](https://github.com/microsoft/TypeScript/security/advisories) publishes no advisory, the GitHub Advisory Database has none for the package (reviewed, unreviewed or withdrawn), and the seven closed issues in the 5.9.3 milestone are ordinary fixes. Microsoft makes no explicit statement either way. | None. |

## 最终集成

代码-2 PASS 之后集成主干 `13d9fc890319c67758f1c6ff3f6e630550852218`（#482），用 merge commit，没有变基。`origin/main` 是本机引用，没有取回远端。

| 提交 | 内容 |
|---|---|
| `8a1115cf89fe19b83d4b04bb685849fc1fd80066` | 修 N06，记代码-2 结论 |
| `7eebaa0ae72da1e2a2d89c0c7389a9c7521eb711` | 把 `docs/governance/review-evidence-index.md` 退回 `change_base` 原文，避免合并冲突 |
| `cf62ccc2d90e84234cc7d1f5f3ce93eb45d440de` | 无冲突 merge，提交的树与 `git merge-tree` 的自动结果相同 |
| `891f1a912550f1ce13a6801a03a3b4b16862c748` | 补回 #480 一行。相对主干只多一行，主干原文是新文件的逐字节前缀 |

- **N06**：readiness 测试的合成目录改为同时固定 `package_release` 的 `released_at`。把包的发布日期改成 2027-05-01 作对照，原写法报 `PRISMA_RELEASE_FROM_FUTURE`，新写法通过。
- **推送闸门离线复现**：用源码 runtime 的 `GitRepository.scope` 与 `verify_history` 对真实 `origin/main` 运行，`scope` 61 个路径，`verify_history` 通过，20 个提交、1 个 merge，范围外文件 0 个。它不代替 broker 推送时的校验。
- **使用包**：成员与代码-2 审过的版本相同，`1.32.0` 没有重发，摘要仍是 `sha256:160f6600e1e661d01d260e44f92552ac39343e9378102f93a3e5c699a27de6c6`。已有 40 条记录与主干逐条相同。
- **#482 的新测试**：`test_policy_history.py` 7 条通过。历史路由卡基线只登记旧卡，本票的 summary 不需要登记，没有改别人的文件。

以下结果都在 `891f1a912550f1ce13a6801a03a3b4b16862c748` 上取得，单测和 smoke 带 `env -u GIT_EDITOR`。之后只有本节所在的记录提交。

| 检查（2026-12-24） | Result | Evidence |
|---|---|---|
| 全量单测，带 `-t codex/runtime` | PASS | 分四片 319、293、220、207 条，合计 1039 条，0 失败。smoke 内 `Ran 1039 tests in 806.163s` |
| 计划原文的全量单测命令 | FAIL | 导入错误在集成后仍可复现（只加载 `test_review_candidate.py` 验证），按负责人裁决处理 |
| `smoke.sh` | PASS | rc=0，末行 `Codex platform static smoke checks passed.` |
| `test-project-check.sh` | PASS | `project check tests passed (79 cases)` |
| `test-platform-readiness.sh`、`test-aisoft-entry.sh`、`test-architecture-install.sh` | PASS | rc=0，末行成功标记都在 |
| ShellCheck 与 `bash -n`，七个文件 | PASS | 退出 0 |
| `usage-bundle.sh --verify --baseline-ref origin/main` | PASS | `VERIFIED 1.32.0` |
| `check-change-documents` | PASS | `changes=221 pass=2 gap=0` |
| `aisoft classify --verify 480` | PASS | `result: projected`，`platform`，`complex` |
| LocalWMS（`7386629d8a1c37934031465de0ac36ef7ed336c7`） | PASS | `PASS: architecture-lock` 并提示落后，原文同「真实项目检查」，检出前后不变 |
| SFMDigitalBoard（`3bb6b78526d66ddf1ca5c098954086561eaf3018`） | 符合预期 | `GAP: architecture-lock — DOCKERFILE_DECLARATION_REQUIRED`，检出前后不变 |
| 当天真实 UTC 日期校验 | PASS | 2026-12-24T14:32:05Z，六份声明、三份过渡夹具、两份参考 lock 都是 `valid: true`，存档六个文件与 `change_base` 相同，冻结文件零差异 |
| Linux 容器，bash 5.2 | PASS | 架构单测 108 条、`test_policy_history.py` 7 条和四个 shell 测试。容器补了合成 manifest 与 jq 1.7.1 |
| required CI | NOT RUN | 没有推送 |

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 全部必测 | PASS | 见执行围栏 T01 的 `checks` |
| T01 之后的使用包校验 | PASS | T02 发布 1.32.0 后通过 |
| T02 必测 | 部分 | 见「最终集成」和「T02 执行记录」。计划原文的全量单测命令因主干原有问题退出 1，负责人已裁决处理口径 |
| CI、LocalWMS 发布构建、安装、部署 | NOT RUN | 不在授权内 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | T01 定稿当天与 T02 终验当天都是 2026-12-24（UTC），各用真实日期校验通过，集成后又校验一次。过渡夹具用固定日期通过，参考 lock 零差异并经 `--catalog-releases` 通过 |
| AC-2 | PASS | 见「真实项目检查」，集成后重查结果相同 |
| AC-3 | PASS | T01：六个 blob 与 change_base 相等，哈希测试与反向证明通过，`2026.08.3` 零差异。集成后重新核对相同 |
| AC-4 | PASS | 「组件复核记录」31 行，差异单列。存量条目的安全更新结论按代码-1 F02 补齐。受治理 npm 条目的版本、`integrity`、日期与官方源相符 |
| AC-5 | PASS | 见「终验当天复验、边界与反向证明」和代码-1 F01 的处置 |
| AC-6 | PASS | 集成后架构单测 108 条、带 `-t` 的全量单测 1039 条、smoke、语法检查与 ShellCheck 通过。负责人裁决用带 `-t codex/runtime` 的结果验收。计划原文的命令为 FAIL |
| AC-7 | PASS | 对集成后的主干运行使用包校验、导出目录逐字节对照与合成项目用例通过 |
| AC-8 | PASS | `architecture/README.md` 写存档清单、复审做法与 `review-status`，`usage/CONTRACT.md` 由 G0 写明提醒，`06` §1.0.3 写提醒含义。下游事项见上表 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Claude | Codex（gpt-6.3-astra / high，Herdr `t1np`，只读） | `0a2937b4e94b07e0d59e8f8e2c47ea70d0699452` | FAIL | 阻断 F01、F02、F03，非阻断 N01 到 N05。F01、F02、N02、N03、N05 已修，F03、N01 由负责人裁决，N04 记为残留，见「代码-1 处置」 |
| 代码-2 | Claude | Codex（gpt-6.3-astra / high，Herdr `t1np`，只读） | `3e854e996342d3687f2611b45682a476b98de2e0` | PASS | 新增阻断 0 项。F01、F02、N02、N03、N05 确认已解决，F03、N01 按负责人裁决关闭，N04 接受为残留。新增非阻断 N06，已修，见「最终集成」 |
| 整合复审 | Claude | Codex（gpt-6.3-astra / high，Herdr `t1np`，只读） | `8bcaa3d117281286bf0f96c31f8d08b5a2d4466d` | PASS | 只看代码-2 之后的 5 个提交。新增阻断 0 项，非阻断 0 项。合并树无夹带，净改动 61 个路径与 `git_scope` 相符。审查方没有重跑全量单测、smoke、真实项目检查和 CI |

## 遗留风险与未完成项

- 计划原文的全量单测命令仍为 FAIL，按负责人裁决不改计划。T02 保持 `in-progress`，没有完成回执。
- 审查方没有网络，官方版本和安全更新结论只有实施会话读过。
- N04 残留：`test-platform-readiness.sh` 里既有的裸 `[[ ]]` 断言在 bash 3.2 下可能空过，required CI 用 bash 5。
- 主干已集成到 `13d9fc890319c67758f1c6ff3f6e630550852218`。推送前若再前进，或 `1.32.0` 被占，按 `06` §1.0 再集成、重验并复审。整合复审后经 broker 取回一次，主干没有前进。
- 下游事项见 spec「接口、数据与兼容性影响」，都不在本票实施。
