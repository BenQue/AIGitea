---
issue: 454
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/454
change_type: bugfix
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - shared-core
depends_on: []
status: complete
branch: change/454-plan-ac-range-strict
created: 2026-11-18
updated: 2026-11-18
---

# Verification

## 基线与范围

- Commit SHA：代码与发布候选 `2db4fdce41f9d3659e4bfa5bf17d1dad535c3c6b`（Codex R11 PASS 的 head）；其后只有本记录等证据提交。
- 基线：`origin/main` = `7ddd9b4ff252996f1cb8c1f8cb92f0dc13c9a1f7`（2026-11-18、11-19 broker `git.fetch.main` PASS 后读取；2026-11-20 收口时 broker `git.fetch.main` 返回 `HOST_COMMAND_FAILED`，本机 `git ls-remote` 连不上 3000 端口而 broker 的 Gitea API 读取正常，按已知的 macOS 本地网络问题处理，推送前须重新 fetch 核对）。
- 环境：Mac 平台检出 `/Users/benque/MyDocs/AISoftPlatform`；change worktree `/private/tmp/issue-454-plan-ac-range-strict`。
- 执行会话：Claude Code 会话 `183f7dd7-5a72-43b1-b398-955bc8341f01`，get_session 读回 model `claude-opus-5-5`、effort `medium`（至 2026-12-06 集成时仍读回 medium；负责人 2026-11-20 表示已改为 xhigh，会话元数据未反映）。2026-12-06 原 worktree 被系统清掉，按原路径重建并重新认领；集成 main 时误用 rebase，经负责人执行 `reset --hard 99af8596` 恢复后改用 merge commit 集成。路由 effort 为 max，负责人 2026-11-18 选择按 xhigh 执行；会话不能调整自身强度（工具拒绝），本次实际以 medium 完成，偏差记入 summary `override_reason`，交确认点 2 由负责人认定。
- 本记录负责证明的 acceptance criteria：AC-1–AC-5

## 改动前观测

合同期在基线 `7ddd9b4f` 上用现行正则实测（Python 3，`re.findall`）：

| 写法 | 现行解析 |
|---|---|
| `AC-1 至 AC-8` | `AC-1, AC-8` |
| `AC-1 ~ AC-8`、`AC-1～AC-8`、`AC-1..AC-8`、`AC-1 to AC-8`、`AC-1 through AC-8`、`AC-1−AC-8`、`AC-1 ‒ AC-8` | `AC-1, AC-8` |
| `AC-1–8`、`AC-1-8`、`AC-1 至 8` | `AC-1` |
| `AC-1到AC-8` | 空，报 `ticket needs explicit AC identifiers` |
| `AC-1到AC-8、AC-9` | `AC-9` |
| `AC-1和AC-2` | 空 |
| `AC-5，以及AC-7的发布部分` | `AC-5` |
| `ac-1–ac-8`、`AC1–AC8` | 空 |

`docs/changes/` 下 206 份 plan 中 11 份能被 `parse_plan` 解析；逐票检查 AC 字段，只有 #451 T02（`AC-1 至 AC-8。`）落入上表。有执行记录的 #427、#429、#430、#450、#451，其记录 AC 集合与 plan 解析结果一致；#451 只记录了 T01。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| `PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py` | PASS | 三个执行点：R10 修复后、提交 2db4fdce 之前在 worktree 上 Ran 30 OK；2db4fdce 上完整 smoke 通过（smoke 含本测试）；集成后 23cb9208 的未改 git archive 副本上 Ran 30 OK。先看红再实现有回执的两次：T01 首版（Ran 27 FAILED failures=26 errors=1）、T01 修订后（Ran 30 FAILED failures=7 errors=2） |
| 反向证明（git archive 副本，把 `parse_plan` 的 AC 提取换回基线 `7ddd9b4f` 的正则循环） | PASS | 2026-11-20 在 d738db9f 的副本上 Ran 30 FAILED (failures=87, errors=1)；2db4fdce 之后未单独重跑。2026-12-06 在集成后 23cb9208 的副本上重跑：改过的副本 Ran 30 FAILED (failures=87, errors=1)，未改副本 Ran 30 OK（#454 代码与测试在 2db4fdce 与 23cb9208 之间逐字相同，Codex R12 核对）；worktree 未动 |
| 历史 plan 逐票比对（脚本见下文「AC-2 比对脚本」） | PASS | 2026-11-20 在 2db4fdce：基线可解析 12 份 plan（含本票），32 张不变、5 张改为报错；2026-12-06 在集成后 23cb9208：基线可解析 13 份（加入 #457），35 张不变（#457 三票一致）、5 张改为报错。报错的票始终是 #427 T02、#430 T02、#450 T01、#451 T01、#451 T02；四个 Issue 经 broker `gitea.issue.read` 读回均为 closed + completed |
| `bash codex/tools/change-template-sync.sh --verify-digest` | PASS | `sha256:17eabb7955f2362e1cbe8cff271c2c3471c447a5bf05497fa1597d3a9a6c42eb` |
| `bash codex/tools/usage-bundle.sh --verify --baseline-ref 7ddd9b4f…` | PASS | `VERIFIED 1.25.1 sha256:0d034c3c8b92b654582f9d18ca5560ed54f344cfd275c70ef7a62da4156350ff`；既有 33 条 release 不变，只追加 1.25.1 patch（每次代码变化后从基线恢复 bundle.json 重发同号） |
| `AISOFT_USAGE_BASELINE_REF=7ddd9b4f… LC_ALL=C bash codex/tests/smoke.sh` | PASS | 2db4fdce 上 rc=0，Ran 12 + 46 + 849 OK；集成后 23cb9208 上（基线取当时 origin/main 6e34eace）`LC_ALL=C bash codex/tests/smoke.sh` rc=0，Ran 12 + 46 + 849 OK；此前 d36c2863、d87920d6、2e24fe51、d738db9f 各跑一次均 rc=0；另有四次运行因运行期间改动 worktree 而中止，结果不采用 |
| `aisoft classify 454` 文档预检 | PASS | 确认点 1 前读回 OK |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | `AcceptanceRangeTests` 覆盖 Issue 四类写法、Codex R1–R10 全部反例、说明/注释含数字、不可见字符、字段结构（重复/畸形字段头、续行、行内代码）；消息给偏移或票内行号与改写提示，不回显原文；合法列表、范围、注释与说明正例通过 |
| AC-2 | PASS | 见上表历史比对：32 不变，5 张已关闭 Issue 的票改为报错（按负责人裁决 A 修订后的 AC-2） |
| AC-3 | PASS | 反向证明 87 个断言失败 + 1 个错误；候选 head 完整 smoke rc=0 |
| AC-4 | PASS | plan 模板 AC 行写明白名单语法，模板示例本身可被新解析器解析为 `AC-1`；digest 校验通过 |
| AC-5 | PASS | bundle 只追加 1.25.1 patch，`--verify` 通过 |

## AC-2 比对脚本

逐票比对用的脚本全文如下（`python3 -I -B compare-ac.py <候选检出> <基线 codex/runtime>`，基线由 `git archive 7ddd9b4f codex/runtime` 取出）。整份 plan 被新解析器拒绝时，仍按基线解析出的票逐张比较。

```python
"""#454 AC-2: per-ticket comparison of the baseline and candidate AC parsers.

usage: python3 -I -B compare-ac.py <candidate checkout> <baseline codex/runtime>
Tickets come from the baseline parse_plan (a plan the candidate refuses as a
whole is still compared ticket by ticket); each ticket's AC set is recomputed
with the candidate's _ac_field + _acceptance_ids.
"""
import glob, importlib, os, sys
repo, old_rt = sys.argv[1], sys.argv[2]
def load(rt):
    for m in [k for k in sys.modules if k.startswith(('aisoft_loop', 'aisoft_worktree_owner'))]:
        del sys.modules[m]
    sys.path.insert(0, rt); mod = importlib.import_module('aisoft_loop.ticket_execution'); sys.path.pop(0); return mod
old, new = load(old_rt), load(os.path.join(repo, 'codex/runtime'))
same = changed = plans = 0
for f in sorted(glob.glob(os.path.join(repo, 'docs/changes/**/*.md'), recursive=True)):
    try:
        parsed = old.parse_plan(open(f, encoding='utf-8').read())
    except Exception:
        continue
    plans += 1
    for tid, task in parsed['tickets'].items():
        try:
            got = new._acceptance_ids(new._ac_field(tid, task['body']))
        except Exception as e:
            got = 'REFUSED: ' + str(e).split(';')[0]
        if got == task['ac']:
            same += 1
        else:
            changed += 1
            print(os.path.relpath(f, repo).split('/')[2], tid, task['ac'], '->', got)
print(f'plans {plans} tickets same {same} changed {changed}')
```

## 交叉审查

实现方 Claude（claude-opus-5-5，effort medium）；审查方 Codex `gpt-6.2-astra`、`model_reasoning_effort="xhigh"`（负责人 2026-11-19 指定），Herdr 空间「#454 实施审核 · 6.2 xhigh」终端 `t7z`，`-s read-only -a never`，同一只读会话逐轮复审。此前在 gpt-6-astra high 上启动的一轮按负责人要求中断，结论不采用。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 1 | Claude | Codex gpt-6.2-astra xhigh | `9f0b312daaa716e0911045af8918e68e3ccf8a5b` | FAIL | 3 P1（多空白/跨行/点号范围、`AC-  8`/零宽、Markdown 包裹的范围词）+ 2 P2（注释误拒、执行强度记录）+ 1 P3（回显原文）：代码项在 `cb393bcb` 修复；强度见基线节 |
| 2 | Claude | Codex | `d36c2863527261c3a6e29adaf376fa6fd92da79b` | FAIL | 3 P1 + 2 P2，证明黑名单可被持续绕过 → 负责人 2026-11-20 裁决选项 A（白名单语法），`33d806ee` 起重写 |
| 3 | Claude | Codex | `616a6fc78d3647950cca95f28e8c1b0ba30efee0` | FAIL | 重复 AC 字段、Unicode 数字、嵌套括号注释、范围报错无偏移、plan 未同步 → `be98c27d` 修订 plan，`f8a34d30` 修复 |
| 4 | Claude | Codex | `d9d443f67cf9d3be7798800f107a6ca8c169f891` | FAIL | 字段头带空格被截断、结构错误无定位 → `491c193a` |
| 5 | Claude | Codex | `095a153aecccd48b1a16bd118c4465ecab0db1c2` | FAIL | 标签含 `*`、`ıAC`、`__AC__`、有序列表；冒号口径 → `20148d9e`；接受「其他字段里的 AC-n 只算引用」边界 |
| 6 | Claude | Codex | `ae6ae6da01ee3e4442efb0a6be9da0ec3f19aa12` | FAIL | 引用豁免过宽、无冒号标签截断、围栏续行无行号 → `44f22ec1` |
| 7 | Claude | Codex | `c2423be4c6e6530d1493282f5377e944197d7d11` | FAIL | 范围作标签、空白标签、行内代码遮蔽、下划线引用误判、行首 AC 误判 → `7697b1ec` |
| 8 | Claude | Codex | `d87920d6fff6b9c3762bc3a4d2ff12c2c433ee2a` | FAIL | 代码中的 `**:`、标签内零宽字符、复选框列表、全角空格字段头 → `f85504f4` |
| 9 | Claude | Codex | `2e24fe51eb989c67767e28e6262c0137a64b8867` | FAIL | 代码格式的 AC 标签、`pytest` 标签误判；Codex 给出收敛边界（只修标签读取，复杂反引号无法判定即报错） → `008def8e` |
| 10 | Claude | Codex | `d738db9f65d4b6efef6e6f84a301bbf285f4d9b0` | FAIL | 反引号闭合接受更长串的后缀 → `afd46901` |
| 11 | Claude | Codex | `2db4fdce41f9d3659e4bfa5bf17d1dad535c3c6b` | PASS | 发现：无；独立验证 3,905 组反引号序列、81 次整票检查、648 组合法列表 |
| 12（集成） | Claude | Codex（新 Herdr 空间「#454 集成复审 · 6.2 xhigh」终端 `t161`） | `23cb9208d1d0c8559f1580ee2de98cf7cfeff81e` | FAIL | 代码、bundle、digest 与 R11 逐字一致，merge 无交集；3 项证据记录问题（反向证明 SHA、AC-2 缺比对脚本、「每轮先红」措辞）在本节之后的证据提交里更正 |
| 13 | Claude | Codex（终端 `t161`） | `887f0bef67b051158d5301e9cd3db33027d581c2` | FAIL | R12 的反向证明与 AC-2 两项已关闭；单测执行点与「其余轮次」措辞两项在后续证据提交里更正 |
| 14 | Claude | Codex（终端 `t161`） | `49d9fbfb329ecb2e754d9b4445d767c611404399` | PASS | 发现无；R13 两项已关闭。之后仅本行证据提交 |

Codex 只读沙箱下 `smoke.sh`、需临时目录的单测与 `change-template-sync.sh` 不能运行（各轮注明 NOT RUN 或独立复算），这些由实现方在可写 worktree 运行，结果见执行结果表。

## 执行记录

### 计划修订前的历史回执（只作证据，不再用于完成校验）

- 2026-11-19 T01 首次开始：ticket_base `efd37b2878524eaa3d6bab7c095541ac806003bc`，完成 head `d0474fd0f36b9507d1f1acfc4ace7f817cd049f4`，实现为黑名单写法；三条验证命令当时均通过（27 个用例 OK、digest 通过、`VERIFIED 1.25.1 sha256:b8a5d340…`）。
- 2026-11-19 T02 首次开始：ticket_base `e773ab4ccdaa07a00fc75960a3f09176ac476688`。期间自查加固（`e81b97c9`）、Codex R1 修复（`d36c2863`）；`d36c2863` 上完整 smoke 退出 0（12 + 46 + 848 个用例 OK）。
- 2026-11-20 负责人裁决选项 A 后修订 plan（停止条件、T01 范围、T02 Expected），语义摘要随之改变；按执行适配合同，原回执不能静默沿用，T01、T02 按修订后的计划重新开始与记录。

```aisoft-execution
{
  "change_base": "7ddd9b4ff252996f1cb8c1f8cb92f0dc13c9a1f7",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 454,
          "branch": "change/454-plan-ac-range-strict",
          "owner": "183f7dd7-5a72-43b1-b398-955bc8341f01",
          "worktree": "/private/tmp/issue-454-plan-ac-range-strict",
          "provider": "claude",
          "plan_path": "docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md",
          "semantic_hash": "c2ce50954b9d972e01f5bbf9baef7da6eaff935d8d11fde07567fa26427109a9"
        },
        "ticket": "T01",
        "ticket_base": "be98c27def436e37c18c9d80195356110a00e9ce",
        "raw_plan_sha256": "6393a7335a23c9e4bc2f11056e3122f24ccc41e3c4d102f7911cc68fab8aa834",
        "scope": [
          "docs/changes/454-plan-ac-range-strict/summary-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/spec-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/verification-plan-ac-range-strict-261118.md",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "templates/docs/changes/_template/plan.md",
          "codex/config/change-template-sync.json",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/454/issue-454-5c4496dcfe1bb0dd-c2ce50954b9d972e.md",
        "scratch": ".superpowers/sdd/issue-454-5c4496dcfe1bb0dd-c2ce50954b9d972e",
        "policy_sha256": "850b91ae60b311eb6a48e52f372d0bfe1945ba60d9ff5da7bc540ff59183885d",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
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
      "base": "be98c27def436e37c18c9d80195356110a00e9ce",
      "head": "2f216263050b3991c8997deea58cfeb81633ddf5",
      "semantic_hash": "c2ce50954b9d972e01f5bbf9baef7da6eaff935d8d11fde07567fa26427109a9",
      "validation_sha256": "54e1106e18e5cd1183c4c26ff481307d7e77d7064b42df14df52ea574dffd0d9",
      "ac": {
        "AC-1": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS"
      },
      "checks": [
        {
          "command": "PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime -p test_ticket_execution.py",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium per get_session): R3 tests added first: Ran 30 FAILED (failures=7, errors=2) in the new R3/duplicate-field cases; after implementation Ran 30 OK; rerun on HEAD 2f216263 Ran 30 OK"
        },
        {
          "command": "bash codex/tools/change-template-sync.sh --verify-digest",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium per get_session): --refresh-digest --today 2026-11-20 pinned sha256:17eabb7955f2362e1cbe8cff271c2c3471c447a5bf05497fa1597d3a9a6c42eb for the whitelist template line; --verify-digest exit 0 on 2f216263"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium per get_session): bundle restored from 7ddd9b4f and re-released same number: RELEASED 1.25.1 sha256:8a865a736c4d9ab3b728cb1ccb78e75b475b6935ee871cdd844cf212f20b1b17; --verify (also with --baseline-ref 7ddd9b4f) VERIFIED with the same digest"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 454,
          "branch": "change/454-plan-ac-range-strict",
          "owner": "183f7dd7-5a72-43b1-b398-955bc8341f01",
          "worktree": "/private/tmp/issue-454-plan-ac-range-strict",
          "provider": "claude",
          "plan_path": "docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md",
          "semantic_hash": "c2ce50954b9d972e01f5bbf9baef7da6eaff935d8d11fde07567fa26427109a9"
        },
        "ticket": "T02",
        "ticket_base": "d9d443f67cf9d3be7798800f107a6ca8c169f891",
        "raw_plan_sha256": "765900cba7971f592229174a8fefbe20101fca45e0b21b7012b6ee60f990268c",
        "scope": [
          "docs/changes/454-plan-ac-range-strict/summary-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/spec-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md",
          "docs/changes/454-plan-ac-range-strict/verification-plan-ac-range-strict-261118.md",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/tests/test_ticket_execution.py",
          "templates/docs/changes/_template/plan.md",
          "codex/config/change-template-sync.json",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/454/issue-454-5c4496dcfe1bb0dd-c2ce50954b9d972e.md",
        "scratch": ".superpowers/sdd/issue-454-5c4496dcfe1bb0dd-c2ce50954b9d972e",
        "policy_sha256": "850b91ae60b311eb6a48e52f372d0bfe1945ba60d9ff5da7bc540ff59183885d",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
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
      "base": "d9d443f67cf9d3be7798800f107a6ca8c169f891",
      "head": "2db4fdce41f9d3659e4bfa5bf17d1dad535c3c6b",
      "semantic_hash": "c2ce50954b9d972e01f5bbf9baef7da6eaff935d8d11fde07567fa26427109a9",
      "validation_sha256": "766a1ff8241847c25e98e356f7b5687cb8509b0d6e0f2a1f765c7da785630893",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS",
        "AC-3": "PASS",
        "AC-4": "PASS",
        "AC-5": "PASS"
      },
      "checks": [
        {
          "command": "LC_ALL=C bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium): AISOFT_USAGE_BASELINE_REF=7ddd9b4f LC_ALL=C bash codex/tests/smoke.sh on candidate HEAD 2db4fdce41f9d3659e4bfa5bf17d1dad535c3c6b: rc=0, Ran 12 + 46 + 849 tests OK, last line 'Codex platform static smoke checks passed.'; the worktree was not touched during the run"
        },
        {
          "command": "git status --porcelain",
          "result": "PASS",
          "evidence": "2026-11-20 owner 183f7dd7-5a72-43b1-b398-955bc8341f01 (claude-opus-5-5, session effort medium): after the smoke run and after every reverse-proof run (done in git-archive copies outside the worktree) git status --porcelain printed nothing; HEAD stayed 2db4fdce"
        }
      ]
    }
  }
}
```

## 遗留风险与未完成项

- 收敛边界（Codex R9 提出、R11 认可）：AC 字段值按白名单语法；字段结构按「`- **` 行必须是完整字段头、标签不得含 AC、其余行冒号前或列表项内不得出现独立 AC 词、AC 字段单行」判定，行内代码按同长度反引号配对，无法判定即报错。不扩展到任意 Markdown 渲染等价写法或推断正文意图；写在其他字段里的 `AC-n` 只算引用，不进完成校验集合。
- 白名单会拒绝一些合理写法（说明里写数字、注释里写数字、行首写「AC 是…」的列表项等），报错可见并给出改写方法。
- 下游项目用 1.25.0 及更早版本写的 plan 未扫描；项目升到 1.25.1 后，不合语法的在途 plan 会在执行入口报错。
- 执行强度：路由 max，负责人选定 xhigh，实际 medium（见基线节），待确认点 2 认定。
- 收口时 broker `git.fetch.main` 返回 `HOST_COMMAND_FAILED`（本机 git 连不上 Gitea 3000 端口），推送前须恢复并核对 `origin/main`。
- 未执行：broker/installer 重装、发布包在项目中的采用、部署。
