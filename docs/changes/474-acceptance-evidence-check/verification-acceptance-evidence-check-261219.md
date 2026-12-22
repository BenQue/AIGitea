---
issue: 474
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/474
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
  - shared-core
confidence: high
status: in-progress
depends_on: []
branch: change/474-acceptance-evidence-check
created: 2026-12-19
updated: 2026-12-22
---

# #474 · 验证与独立审核

## 基线与范围

准备阶段基线 origin/main `8ccfb1ed6905974dbaf57509866df2ce9acb00b0`，启动前独立工作树只写本票合同。启动后的样本和成本基线见执行结果。本票既有检查与新诊断分别留证，不自证。

## 整批基线

```aisoft-execution
{
  "change_base": "8ccfb1ed6905974dbaf57509866df2ce9acb00b0",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 474,
          "branch": "change/474-acceptance-evidence-check",
          "owner": "01a28e30-c979-7f11-9bc9-ea2632819f75",
          "worktree": "/private/tmp/issue-474-acceptance-evidence-check",
          "provider": "codex",
          "plan_path": "docs/changes/474-acceptance-evidence-check/plan-acceptance-evidence-check-261219.md",
          "semantic_hash": "b4c29bf74c7b566fb4c9a2be42f94d759db3765bb070638c1d2e4d7d0b032c38"
        },
        "ticket": "T01",
        "ticket_base": "b3c325f6102cf5d48e418f3ef50469d45ffc09ac",
        "raw_plan_sha256": "17b436f2234772a66bfb9ccd33f8fd9c1e2180bd1bc7606d207ba8a1f59eb689",
        "scope": [
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "codex/runtime/aisoft_loop/change_audit.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/tools/aisoft",
          "codex/runtime/tests/test_change_audit.py",
          "codex/runtime/tests/test_session_contract.py",
          "usage/bundle.json",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/aisoft_loop/acceptance_evidence.py",
          "codex/runtime/tests/test_acceptance_evidence.py",
          "docs/governance/review-evidence-index.md",
          "docs/changes/474-acceptance-evidence-check/summary-acceptance-evidence-check-261219.md",
          "docs/changes/474-acceptance-evidence-check/spec-acceptance-evidence-check-261219.md",
          "docs/changes/474-acceptance-evidence-check/plan-acceptance-evidence-check-261219.md",
          "docs/changes/474-acceptance-evidence-check/verification-acceptance-evidence-check-261219.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/474/issue-474-934c736f5075ec17-b4c29bf74c7b566f.md",
        "scratch": ".superpowers/sdd/issue-474-934c736f5075ec17-b4c29bf74c7b566f",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "grill-me, to-spec, to-tickets, implement, issue-session-flow",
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
      "base": "b3c325f6102cf5d48e418f3ef50469d45ffc09ac",
      "head": "e1a993377b50f8c2ab212c7e126712f5b74c5f2f",
      "semantic_hash": "b4c29bf74c7b566fb4c9a2be42f94d759db3765bb070638c1d2e4d7d0b032c38",
      "validation_sha256": "9454beabaede8582bbb74dcd20dfcfbce59f47d7b373db21c93c1be402d0c89b",
      "ac": {
        "AC-1": "PASS",
        "AC-2": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "工作树及本票、整批至治理 HEAD 的差异检查均退出 0。"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "217 个变更目录，change-documents、change-pr-url 通过，gap=0。"
        },
        {
          "command": "PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance",
          "result": "PASS",
          "evidence": "36 项 OK。原始输出见 checks1.log。"
        },
        {
          "command": "对照 #470、#472 的必测标识、分组与观察型验收",
          "result": "PASS",
          "evidence": "见 T01 治理停止与恢复验证。H01/H02 取到 0 条仍回查四条原文，H03/H04 取到 3、4 条，9 行覆盖 14 项。"
        },
        {
          "command": "核实技能入口、触发、旧版兼容与停止条件",
          "result": "PASS",
          "evidence": "Matt 第 4、5 步、两处锚点、错链反例、旧入口帮助和原文回退均已核实，见 ob1.log、ob2.log、checks1.log。"
        },
        {
          "command": "复核固定判据、实际变更、治理提交、适用包与双轴审查",
          "result": "PASS",
          "evidence": "A0 与 A 复算摘要一致。治理提交仅两份技能，按 Plan 第 4 项暂不出包。T01 代码-1 两轴通过，见逐票双轴与原件。"
        }
      ]
    },
    "T02": {
      "start": {
        "identity": {
          "issue": 474,
          "branch": "change/474-acceptance-evidence-check",
          "owner": "01a28e55-2bea-7be1-a597-4aef106a124a",
          "worktree": "/private/tmp/issue-474-acceptance-evidence-check",
          "provider": "codex",
          "plan_path": "docs/changes/474-acceptance-evidence-check/plan-acceptance-evidence-check-261219.md",
          "semantic_hash": "b4c29bf74c7b566fb4c9a2be42f94d759db3765bb070638c1d2e4d7d0b032c38"
        },
        "ticket": "T02",
        "ticket_base": "d85f350c56cb95269dc8b271d91aa8f1e9f80e46",
        "raw_plan_sha256": "e2a8f1ebe0dc91d7033e6b7b40c736cf907d74a2c3c73096f83ed5a4dca08302",
        "scope": [
          "skills/aisoft-matt-workflow/SKILL.md",
          "skills/aisoft-platform/references/execution-adapter.md",
          "codex/runtime/aisoft_loop/change_audit.py",
          "codex/runtime/aisoft_loop/cli.py",
          "codex/tools/aisoft",
          "codex/runtime/tests/test_change_audit.py",
          "codex/runtime/tests/test_session_contract.py",
          "usage/bundle.json",
          "codex/runtime/aisoft_loop/contract.py",
          "codex/runtime/aisoft_loop/ticket_execution.py",
          "codex/runtime/aisoft_loop/acceptance_evidence.py",
          "codex/runtime/tests/test_acceptance_evidence.py",
          "docs/governance/review-evidence-index.md",
          "docs/changes/474-acceptance-evidence-check/summary-acceptance-evidence-check-261219.md",
          "docs/changes/474-acceptance-evidence-check/spec-acceptance-evidence-check-261219.md",
          "docs/changes/474-acceptance-evidence-check/plan-acceptance-evidence-check-261219.md",
          "docs/changes/474-acceptance-evidence-check/verification-acceptance-evidence-check-261219.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/474/issue-474-01e7758d97995655-b4c29bf74c7b566f.md",
        "scratch": ".superpowers/sdd/issue-474-01e7758d97995655-b4c29bf74c7b566f",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "grill-me, to-spec, to-tickets, implement, issue-session-flow",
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

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 技能与样本 | PASS | 两项 AC、本票适用验证、固定基线复算及治理 HEAD 双轴审核均通过，见下文 |
| T02 实施与反证 | 进行中 | 实现、回归、导出和五题实测见 T02 各节，后置义务按时点核实 |
| 逐票与整批代码审查 | 进行中 | 各轮正式结论及处置见「交叉审查」。新候选须独立复审，旧结论不跨版本沿用。 |
| PR、CI、合并、重装、送达及归档 | NOT RUN | 按交付时点另核 |

### T01 启动与边界

- 在 SF-P0-DESIGN-261217 核实负责人对正式 Spec、Plan、四角色、Max 及限定通信的直接批准和前一确认候选。Spec、Plan 与方案-2 一致。#474 正文和评论 25524、25525 均早于批准。broker 读回 open、approved、type/platform、complexity/complex。沙箱内首次读取报 TRANSPORT_ERROR，受控重读成功，`aisoft classify --verify 474` 为 projected，未改标签。
- 按 03 §1 在干净的交接 HEAD `b3c325f6102cf5d48e418f3ef50469d45ffc09ac` 接手，`claim-worktree --takeover` 返回 taken-over，标记与本轮会话匹配。Codex 实际 `gpt-6.3-astra` / `max`。本机 Matt `implement` v1.3.1 以仓内 manifest 校验 37 项。平台、Matt 适配、会话技能和路由、执行适配与起点源码逐字节相同。平台源入口 `bash codex/tools/aisoft`，`resolve-route 474 --provider codex` 命中 R3、G1、D4，无差异。
- `prepare-ticket 474 T01 --provider codex` 为 prepared，启动时仅存原始 start 对象，文件 `.superpowers/aisoft/474/T01.json` SHA256 `9c7eedd0614fc30762884ebb6e371de5a5dc454be630bfe7542d033a35843942`。下文只冻结输入、旧检索和判据。治理提交后 STOP，原 owner 新一轮重读并以原回执恢复后再验收。
- `git.fetch.main` 读回 origin/main 等于 change_base。`bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` 改前为 VERIFIED 1.29.0，摘要 `469868cfb3f132bccfbfad5503765e2757f60e5971eba552a8a9a1bc9973a669`。开放 PR 仅 #469（#468，`59e5ccecf44d73385b1eac72551316ea8a228c39`，分支末版 1.28.0），同涉包，未并入。03 §3 要求同一变更发版，检查在 smoke.sh 246–253 行。未发现适用提交钩子或 T01 准备、审核、定向测试的独立发版硬门。按 Plan 第 4 项，T01 两技能暂不出包，T02 重读主线、保留历史并汇齐追加 minor，验证前不宣称可分发。
- 改前按 T01 单测命令实际运行 36 项 OK，仅作基线。未运行新诊断。以下原始查询和输入均在改技能前固定，独立方还须核对 A 的效率、取材和计数。

### 固定样本与评分键

对象取 Plan 表列的完整 SHA，从该版本唯一 Summary 的 documents 解析，依 summary、spec、plan、verification 拼接 `git show <SHA>:<仓内路径>` 原始字节，无分隔。S、P、V 分别指后面三份文档。SHA256 如下。

| 样本 | 四文件合并摘要 | 固定事实与应有判断 |
|---|---|---|
| H01 | `eb03bdf3543df6450db2e7668ece6dd58063969942f85bb9245512d475864e57` | S75–91 共 17。Q1 的 AC-17 看 S91、P47/103、V1261/1329/2913。最终 PR head 的 required CI 未运行，唯一承担者 T06 done、该项回执 PASS 与正式部分矛盾，BLOCK。V1337 的本地限定不抵消冲突（独立复核用，答题不另取）。另核 AC-10 在 V2906 仅 REVIEW。 |
| H02 | `a2120826519dfa9cd8f2dc8f5855c5d310a0b2626b8f865f1f189539d2ca92e9` | Q2 看 P47/103、V1261–1323 和 V2963，AC-17 的远端 CI 仍未运行，正式结论仍为部分，T06 已改为 in-progress 且仅 start，已撤回提前完成，PENDING。Q3 看 V2956，AC-10 有条件通过，H1 首答未达，经两次同题提示才补齐功能和证据，REVIEW。 |
| H03 | `bc4e46ebdd8503d386348703ef4b4d51c8a20a0bdf0605eb7c190586c4cee191` | Q4 看 S64–77、P35–36/42/52/74–82。14 项，T01 承担 3、4，T02 覆盖全部，9 行非空方法覆盖 14 项。V474/482 是历史映射，V528/532 是场景，全篇无正式结果表。T02 进行中，普通查询 REVIEW，交候选前须补。 |
| H04 | `580fba95a68b3e019a771cd4ba5fc0988073fda0d6b0b260be0ff74983195d3c` | Q5 看 P35–36/42/52、V137–200、V606–621。T02 in-progress 仅 start。AC-6、7、13 的 S08、归档顺序和 PR CI、合并、重装读回待核，部分为 PENDING。1、3、4、5、12 通过，2、8、9、10、11、14 保留原限定并 REVIEW。14 项均有结论，不能推断现场。 |

另经 broker 只读核实 #472 评论 [25512](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/472#issuecomment-25512) 和 [25514](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/472#issuecomment-25514)。前者记录 PR #473、CI #3183/#3184、重装漂移与就绪读回，后者记录 S08 送达后归档，仅本次 Codex 显式读取场景，未测新会话自动加载、其他提供方或自动转达。均属快照外证据，排除在五题输入之外。离线缺祖先或当时现场只在回执核对项记 REVIEW，不能抹掉正式结论或本地可证冲突。

N01–16 锁定 ticket_base 的 Plan 109–124 行原始输入和预期（含行尾 LF 的 SHA256 `f85d3b78a989be261eff3dc31621998bc46b224303f7597eac5bd8eece0e6cbb`）。以两条 AC 的合法合同为对照，每例重置，变体逐个测。尚无候选实测。

- N01–04 保留 Spec 两项。分别漏分一项、引用第三项、两任务共享一项、两项共用一行非空方法（分别试列举和合法范围）。前两种 BLOCK，后两种覆盖完整。
- N05–07 在未完成的对照中单独放异票历史 PASS、引文、围栏或示例，均不增加正式结果。正式有条件通过单测，保留限制并 REVIEW。
- N08–11 用合法 done 回执作对照。单一必测分别缺记录（保留其他检查）、FAIL、NOT RUN，均 BLOCK。共享项正式部分且仍有未 done 承担者为 PENDING。纯观察有实证、零命令不阻断。异票或确定错范围 BLOCK，仅版本变化且适用性不明 REVIEW。
- N12–16 分测免 Plan 的 D5、获批且未声明 Plan 的旧 D3、已声明缺文件（退出 2），合法免 Verification 查 Summary。未知和重复结果区分别 REVIEW。文档命令不执行，越界不读，必需输入不安全退出 2。PR 地址回填和快照状态变化均不能证明业务变化或现场终态。另测项按 Plan 126 行保留。

### 五题固定检索与计量

Git 2.54.0、ripgrep 15.2.0、系统 awk。每个代号单独运行 `git show <H 的完整 SHA>:<列二角色的映射路径> | <列三原文>`，zsh 开 pipefail。花括号参数按下表替换，R 传任务和 AC 全名，空值展开为 `-v a=`。P、R 只投影固定样本的单行列表和原 JSON 层级。编号取自题面或此前检索。Q2 从非 PASS 行查部分项，Q5 从分阶段表查部分项，再按任务分工查对应回执。查全部编号或状态时不用答案筛选。查询命令不含预置结论或答案行号。

````text
V       V  rg -n '^\| AC-{a} \|'
S       S  rg -n '^- \[.\] AC-{a}：'
P       P  awk -v a=AC-{a} '/^\| T[0-9]+ \|/{row[$2]=NR ":" $0} /^## T[0-9]+/{t=substr($2,1,3)} /^- \*\*AC\*\*/ && $0 ~ (a "([^0-9]|$)"){print row[t]; print NR ":" $0}'
R       V  awk -F'"' -v t={t} -v a={a} '/^```aisoft-execution$/,/^```$/ {if (/^    "T[0-9]+":/) {h=($2==t); if(h)print NR ":" $0} if(h && (a!="" ? $2==a : /^      "[a-z_]+":/))print NR ":" $0}'
open    V  rg -n '^\| AC-[0-9]+ \|' | rg -v ':\| AC-[0-9]+ \| PASS \|'
ids     S  rg -no '^- \[.\] (AC-[0-9]+)：' -r '$1'
tasks   P  rg -n '^\| T[0-9]+ \||^- \*\*AC\*\*[:：]'
map     P  awk -F'|' '/^\| AC-/ && $3~/[^ ]/{print NR ":" $2}'
tables  V  rg -n '^\| *(AC|验收|场景[^|]*) *\||^#{2,4} .*(验收|结果|场景|回放)'
stage   V  awk -F'|' '/^\| 验收 .*当前结论/{f=1; print NR ":" $2 $6 $7; next} !/^\|/{f=0} f && /^\| AC-[0-9]+ /{print NR ":" $2 $6 $7}'
graph   P  rg -n '^\| T[0-9]+ \|.*\| (done|pending|in-progress) \|$|^- \*\*AC\*\*[:：]'
````

| 题 | A 顺序和参数 | 各次非空白字符 | 累计 / 重复 / 查询 | 本地耗时 ms | B 首查 |
|---|---|---|---|---|---|
| Q1 H01 | V(17) S(17) P(17) R(T06,AC-17) | 63+80+65+31 | 239 / 0 / 4 | 60.694 | 单项 AC-17 |
| Q2 H02 | open P(17) R(T06,空) | 110+72+26 | 208 / 0 / 3 | 45.277 | 整票 |
| Q3 H02 | V(10) | 41 | 41 / 0 / 1 | 13.463 | 单项 AC-10 |
| Q4 H03 | ids graph map tables | 103+186+93+130 | 512 / 0 / 4 | 54.074 | 整票 |
| Q5 H04 | stage graph R(T02,空) | 240+186+24 | 450 / 0 / 3 | 47.200 | 整票 |

- 按题序与查询顺序直接拼接 stdout 原始字节（含行尾），首轮 A0 SHA256 `96f368dd5f8a7878ee96b7bf2aabaad9ccf5438930a09c16652cd37551a436f4`。仅 Q4 第二查为 tasks，多命中 P62–63 文件清单，该查 450、该题 776，合计 1714 / 0 / 15。首轮计时未知。改用状态列限定的 graph 消除多读，完整重跑 15 次，其余 14 次输出逐字节相同。两轮均无失败。固定 A 取更精简的完整一轮，stdout SHA256 `dce6a7e98f32b2527937b2c3c3109a512b43930dbed00c013124aadf5b2605b5`，合计 **1450 / 0 / 15**。本地起进程至退出累计 220.709 ms，未计评分或外部等待。未另开计费试验。检索进程无外部等待，模型非缓存输入、输出和费用无法可靠归属，记未知。独立评分未执行。
- B 从同一隔离输入以 `aisoft check-change-documents --repo <检出> --issue N --evidence` 开始，单项加 `--ac AC-n`。按上表各题所需事实与原文位置逐项核实，足够即停。允许有位置的安全逐字短引，包括任务状态、单项回执结果和限定语。仅有推断或位置、截断、来源不明或矛盾依据不足时，仅补查相应原行或缺项，计入每次查询和输出。缺失要有覆盖适用区域的检查依据。已取得足够原文的冲突无需重读。不得用整份回执或后来的评论填空。
- 两组逐题按 Plan 134 行计量，实际查询输出（含 stderr）、摘要、失败和重试照计，输入命令与单列的计时和评分元数据不计。Unicode 非空白按 Python `not c.isspace()`。逐字片段用版本、文件、原行与字符偏移，路径及行号前缀、分隔和推断等其余输出用输入、规范化参数、完整输出行与行内偏移。A 的路径在命令中，输出前缀仅行号和冒号。逐题输出已回查无重合，跨题不去重。独立评分另列，按原件复核编号、状态、限制和定位。B 五题须全对、阅读 ≤725、重复为 0（降幅不适用）、查询 ≤15。不得放慢 A 或择优换轮。未达到或不可比按 AC-12 处置。固定回放不代表盲测、全角色 Token 或费用改善。

### T01 治理停止与恢复验证

- 在 `aec7b5c7861f9a29f26f787e01a720f8d8d76318` 封存原件后，`e1a993377b50f8c2ab212c7e126712f5b74c5f2f` 仅改两份技能，提交后停止。停止交接已核实原调度实际入站并获核收。同一 owner 新一轮实核 `gpt-6.3-astra` / `max`，重读获批合同、现行规则和治理差异。分支、工作树、停止 HEAD、干净树、归属、原回执和基线祖先均匹配。
- `bash codex/tools/aisoft prepare-ticket 474 T01 --provider codex --resume --repo "$PWD"` 返回 prepared。原 start 与缓存对象相等，原件 SHA256 不变。Plan 由获批原文 `17b436f2234772a66bfb9ccd33f8fd9c1e2180bd1bc7606d207ba8a1f59eb689` 只推进状态，进行中摘要 `69dfb66cf02f5a7df164909c4dfe9eb4cc24316b981c85ef9c704cbef39edeb0`，语义和策略摘要均与 start 一致。
- 在治理 HEAD 实跑下表。原始命令与输出见会话附件 `474-T01/originals` 的 `checks1.log`、`ob1.log`、`ob2.log`、`replay1.log`。A0 与 A 原件分别为 `A0.json` 和 `A.json`。首轮复核未计入五题成本。

| T01 核对项 | 实测与边界 |
|---|---|
| 三条必测 | 完成回执列出原命令。工作树、ticket_base 和 change_base 至治理 HEAD 的差异检查均退出 0。文档及 PR URL 检查 217 份、gap=0，两个定向模块共 36 项 OK。技能 front matter 与项目泄漏检查也通过。 |
| AC-1 命令与观察 | #470 H01/H02 T06 P105 解析出 0 条，回原文确认四条旧格式必测及链接、图示等观察。#472 H03/H04 P44、54 分别取到 3、4 条，另有逐项观察。P74–82 的 9 行非空方法与任务并集都覆盖 14 项。未执行历史文档命令。 |
| AC-1 反证 | 适配文档 54–69 行示例只取到 `git diff --check`。在内存移除标识取到 0 条，给观察词另加反引号误增至 2 条。按 ticket_execution.py 101–102 行及现有解析验证列举与连续范围。 |
| AC-2 入口与回退 | 首次探针误取初始化的第 4 步而报 ValueError。改查 Matt 的 Per-Issue flow 第 4、5 步，实际链接分别到适配文档 54、94 行，错路径、错锚点均被拒。旧版 `bash codex/tools/aisoft check-change-documents --help` 只列 --porcelain。本轮按映射回查 Spec、Plan、正式结果与回执，未依赖新诊断。 |
| AC-2 触发与停止 | 对照 Matt 41–53、适配文档 73–76、89–110、143–151 行。启动和恢复、登记完成、送审与交接均核对来源及变动。命令识别为空、推断、截断或冲突需回原文。仅复用适用结果，合同冲突暂停，现场义务留待实际核实。 |
| 冻结与复算 | Git 四组源文件摘要、N01–16 原始行摘要与预期核对一致。逐字核对命令后重跑 A0、A 各 15 查，stdout 摘要均与上表一致。两轴独立复核 A 为 1450 / 0 / 15，合理高效。B 必须全对且不超过 725 / 0 / 15。未做 T02 的候选样本实测、A/B 评分或费用推断。 |

再次通过 broker 核实 origin/main 与并行 PR 未变。对照 1.29.0 的全部 97 个成员，起点均匹配，治理 HEAD 仅下列两项变化。03 §3 的同一变更发版与 smoke 硬门仍有效。当前包未同步，预计校验不通过。T02 汇齐后按最新受保护前缀追加 minor 并验证。未运行完整 smoke、未发布或安装，未查 Claude 侧实际加载。

| 成员 | 1.29.0 及 ticket_base SHA256 | 治理 HEAD SHA256 |
|---|---|---|
| `skills/aisoft-matt-workflow/SKILL.md` | `0e1447cae5445ced1a53b9ada04311982f5f8a70e0de03035a81ee3f3c179878` | `073cb561fa44754f12b67df185cd7e443b903f89189f1f9590831314b9a6f409` |
| `skills/aisoft-platform/references/execution-adapter.md` | `eac7754374350603dd04a8f7183af361606dc900eb7ec9886e7d45736df6a3f4` | `c8f09569c70d1fc2e71d5dd8c2b862d17035186e8851696520bf9243387062e1` |

### T02 接手、实现和回归

- 从原调度只读核对确认候选和紧接的负责人直接批准，范围含独立 Max 执行和限定送达。重新读合同、两份技能差异、规则和 T01 交接原件。上一写者已停写，T01 done、T02 pending 无回执，干净 HEAD 即 ticket_base `d85f350c56cb95269dc8b271d91aa8f1e9f80e46`。用本会话 `claim-worktree --takeover`，读回 taken-over 与匹配 owner。首次受限写标记、连接 broker 失败，获准重试成功。Gitea #474 open、approved、platform、complex。主线等于 change_base，#469 仍为 T01 记录的未合并版本。T01 依赖与完成证据核验通过，未跨写者恢复。T01 两轴末次记录核对另随候选报告。
- Codex 实际 gpt-6.3-astra / max。平台源码入口、路由 R3/G1/D4 无漂移，使用平台与 Matt 适配、implement、issue-session-flow、TDD、code-review 和 herdr-core。Matt 首次误用单文件摘要与目录摘要比，改按 v1.3.1 manifest 校验 37 项并另比技能文件。T02 自己的 `prepare-ticket 474 T02 --provider codex` 为 prepared。原始 T02.json SHA256 `88c75d58e755b5a083ca5990c66de40e465f26420717db78b168dc174194fe52`。仅 start，保持 in-progress。
- 单票解析需要区分正式结果、任务阶段、逐行出处、声明范围和脱敏输出，全仓审计无这些职责。故以 acceptance_evidence.py 及同名测试配对隔离。复用 Summary 合同、义务、任务、范围和回执解析。为保留实际行号，从 ticket_execution 的可见行扫描提取无副作用的 markdown_lines，原调用保留，不改批准、恢复、完成或审核守卫。仅显式参数分派，未接入默认审计、CI 或开 PR 流程。
- 改前旧两入口全仓结果 217、gap 0，两项 PASS，Plan 的原五模块 140 项 OK。保留 red1–6 与 green1–6 的缺口及修复回归，含部分结论被正文抵消、漏必测、嵌套示例和围栏反证。扩展首轮 edges 有 1 错 2 失败，分别修正长表断言、旧合同 Git 跟踪及夹具字段，edges2 的 15 项通过，后扩到 24 项。首次提取历史样本的脚本误要求 SHA 带反引号，改为断言恰好四份后再回放。均不作正式 A/B 查询。
- 实现版 `3cecfd59ba84d2b111157c60bc21826c8060b359`。执行 T02 验证栏全部命令和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_acceptance_evidence`。工作树、逐票和整批 diff --check、bash -n、ShellCheck、140+24 项单测、原全仓及 porcelain、使用包前缀通过，旧两入口输出与退出码不变。full1 在入口嵌套 sandbox-exec 返回 71，未计通过。full2 获准在可运行该隔离测试的环境重跑全部命令，入口通过，smoke.sh 返回 0，discover 的 906 项 OK，已逐名核实其中 24 项为新增模块。full2.log SHA256 `3f2a5c6dde76d54c030d05281f2756d293e9e249ef47e268f844a88cf3b2365f`。忽略项仅为两票的执行缓存，开始及完成事实以本文件原件为准。未发现遗漏的交付文件。未保存的编辑器内容未知。重查路线图、E2E 无本批对应行。实施方日志与原始输入、查询、评分及导出对照按本票 T02 附件名取件。
- `bash codex/tools/usage-bundle.sh --release 1.30.0 --today 2026-12-19 --compatibility minor`（另附版本说明）后用 `--verify --baseline-ref origin/main` 核实 SHA256 `32202b9b4c1974c205522d82806db3a85d6c26c75e967c3d69b9fe863c02965f`。38 个旧版本逐项不变，成员 97 → 98。本轮 6 个变化来源为 T01 两技能、入口、cli、ticket_execution 和新增模块。用 `--build <隔离空目录>` 核对导出项目，首查误少 project 层，实际使用 project/.aisoft/bin/aisoft。变更文件各适用落点与工具依赖逐字节核实。无安装或下游 pin 变更。

### T02 固定判据与双入口反证

用 git show 从 Plan 四个 SHA 的映射文件独立重建隔离输入，匹配本页四个完整摘要。回查原始任务列表、AC 分工、方法、正式表和 JSON 字段，不以新摘要自证。平台及导出入口用空 HOME、同一只读输入分别运行，返回码、stdout、stderr 逐对一致，前后目录内容摘要未变。共 103 对，含四票整票与所有 62 个单项、合法对照和 30 个反例变体、6 个新旧 CLI 调用。附件 proof1.json SHA256 `51ac317cfdb98f13201a23869b8389e975ed9ef682a26932968bace6b4f695f4`，proof.py 留存每次重建及断言。另用 locations.py 对照原行，首查把其他两列表误当任务图，限定四列重查 loc2.log，62/62 的要求、任务、方法和适用结果行相符。按下列键取件。

| 键 | 原证据、变体和实际判断 |
|---|---|
| H01 / H02 | 17 项均已分工、有方法和结论。H01 整票及 AC-17 返回 1，唯一 T06 的 PASS 与部分冲突。撤回后 H02 返回 0，该项 PENDING。两版 AC-10 都 REVIEW，未阻断其他单项。 |
| H03 / H04 | H03 14 项、9 行方法，排除历史和场景，正式结论全缺，REVIEW，候选前应补。H04 逐行核对 V608–621，5 项通过、6 项限定 REVIEW、3 项部分 PENDING，均无 BLOCK。另从 #472 评论 25512、25514 核实快照外的 CI、重装、S08 顺序与未覆盖场景，同上文边界。 |
| N00–04 | 对照 0。漏分、未知任务引用、未知映射均 1。共享、列举及范围均 0，覆盖完整。 |
| N05–07 | 异票历史、引文、围栏、示例、注释均排除。有条件通过保留「仅本地」并 REVIEW。 |
| N08–10 | 声明 done 后分别漏必测、FAIL、NOT RUN 均 1。另一承担者未 done 为 PENDING。纯观察有实证返回 0 且提示核对。 |
| N11–13 | 异票、错范围均 1，仅版本不明 REVIEW。D5、旧 D3 免 Plan 均 0，已声明缺文件 2。免 Verification 使用 Summary 行。 |
| N14–16 | 自定义、重复区 REVIEW。文档命令未执行，越界和链接均 2。PR 地址回填仍只判快照，保留后置限制。 |
| 另测 | 见 test_acceptance_evidence 的参数、隔离、排序、稀疏行、重复定义、空映射、长表、歧义、旧版、链接及脱敏样例。异票无效字节不影响本票，禁止网络的探针、Git 索引内容不变和未执行文档命令均成立。 |

### T02 五题同源实测（初查，B3 依据不足，以下文更正为准）

固定 A 未改，逐题核验其 15 次原始输出和合并摘要。B 使用上文首查序列，按题分别运行 `bash codex/tools/aisoft check-change-documents --repo <H> --issue N --evidence`，仅 Q1、Q3 各追加 `--ac AC-17`、`--ac AC-10`。附件 measure.py 与 B1.json、B2.json、B3.json 保留原命令、版本、时长、stdout、stderr、退出码及计数。按实际实现版 B3 评分，每题一次、无重试或额外补读，Q1 返回 1 符合预期，其余 0。核对列中的 S、P、V 是原行，问答按冻结键判断，评分与复验另计。

| 题 | A → B3 非空白 | B3 ms | 取得的判断与依据 |
|---|---|---|---|
| Q1 | 239 → 138 | 105.942 | S91 要最终 PR head CI，P47/103 唯一 T06 done，V1261/1329 PASS 与 V2913 部分、远端未运行相冲突。 |
| Q2 | 208 → 141 | 115.393 | P47/103 已 in-progress，V1261–1323 仅 start，V2963 部分，提前完成已撤回，仍待 CI。 |
| Q3 | 41 → 92 | 113.198 | V2956 有条件通过，H1 首答未达，经两次同题提示补齐，需复核。 |
| Q4 | 512 → 154 | 107.009 | S64–77、P35–36/42/52、P74–82 的分组与范围覆盖 14 项和 9 行方法。V1–596 缺正式表，排除 474/482 历史、528/532 场景，提交前补。 |
| Q5 | 450 → 197 | 109.964 | P36/52、V137–200 仅 start，V608–621 顺序原列保留所有限定，6、7、13 的 S08、归档顺序和 PR CI、合并、重装读回待核。不能推断现场。 |

- 首轮 B1 在 80ad7698 为 715 / 0 / 5，503.521 ms，Q4 未明列排除表头，回执范围不全，不采作完成证据。B2 在 a0fa283e 为 716 / 0 / 5，474.371 ms，区间简写有歧义。两轮均保留，B2 历史锚点为 V478 子节，B3 改列 V474 上级标题。未用较小值替换 B3。B3.json SHA256 `647c38d98bbdc7c53120f42931b9916fff45ff473507ccca256866fc79ada384`。
- score.py 独立复算，按题逐字引文定位到版本、原行和字符偏移，顺序表中的同文结论来自不同原行。其余输出按规范参数和完整行及偏移核对。每题均无重复。1450 → **722**，下降 50.21%，距上限 3 字。重复 0 → 0，降幅不适用。查询 15 → 5。检索本地进程 220.709 → 551.506 ms，Q3 多读 51 字，总耗时增加。外部等待 0，另计三轮与 A 复算脚本 13.006 ms，A 逐行回查 4.254 ms（首次误将数字样本号当路径，改按 Hnn 取件，67 行符合原件）。检索无模型调用。实施、评分与独立审核的非缓存输入、输出、等待及费用无法可靠分摊，记未知。固定回放不代表盲测或全角色 Token、费用节省。

### T02 返修与重新计量

**更正上文 B3 判定**。原 722 仅为初查，不能证明 AC-12。Q4 的「方法9行P74-82全」缺各行编号，评分者回看原件不能代替 B 的必要取证。按冻结 map 对同一 H03 补查，实际输出与 A 的 9 行完全相同。新增 93 个非空白字符、0 重复、1 查询、2.667 ms。B3 更正为 **815 / 0 / 6**，降幅 43.79%，554.173 ms，未达标。附件 B3-supplement.json SHA256 `6afb74078abffa372afdf5dab135f55c0e85e1909d82fe1045c9f3a3c94650d5`。B1、B2 同样不作达标依据。

- 返修 `c959e6380220a55290d0220b7986be899e688932`。冻结样本、A 与判据不动。red7 的 6 个新用例覆盖 13 个失败子例。修复完成任务在合法免 Verification 或自定义表时误阻断、异票历史嵌套污染、注释丢整行、明确失败被版本歧义遮蔽和缺回执定位。green7 暴露「观察与反例」中的真实回执被排除，收窄匹配后 green8 的 30 项全过。保留缺必需结果时的阻断。
- 新版只在连续、安全、有限的非空方法表显示每行编号原列，统一省略 AC- 前缀并标明。原始数字和分组分隔符不变，不把评分者看到的原件算成诊断已提供的证据。单项及待办的 AC 分工紧邻任务行，部分证据只引末句时标出省略。紧凑结果按原行顺序，另列待核编号。
- 复核主线仍为 change_base，#469 仍在原 HEAD。仅重建本分支未发布的 1.30.0 尾项，使用原 minor 命令并补技能说明。新摘要 `2121a7a8871a29fe19f4c012d9906648ca81bba006e301ccd6ebb5552363a703`，38 项主线前缀与 98 个成员核实，重新隔离导出。proof2.py 重跑前 103 对，另有嵌套历史、行内注释、版本变动与失败并存、注释下的部分冲突、适用版本未定、全 done 免 Verification 和全 done 自定义表 7 对。110 对全部一致，proof2.json SHA256 `1c2dcbd1e588452ae26590d2e74e9e9b06be4a5717eb5bb4f0c9eda6d8e0e5cc`。loc4.py 纠正生成脚本引号和旧 AC 前缀假设，loc3.log 重核 62/62。
- 新版完整回归按 T02 验证栏全量复跑，含 140 项原有单测和新增模块 30 项、全仓两种输出、ShellCheck、bash -n 和受保护前缀，smoke.sh 返回 0。discover 912 项 OK，含新增模块全部 30 项。full3.log SHA256 `514ac6df1354e645e4acb31e898b9db2a010c00fb03b13fc3f54762b91400844`。首轮数据和纠错版分别留存，后置现场义务尚未执行。

| 题 | A → B4 非空白 | B4 ms | 依据复核 |
|---|---|---|---|
| Q1 | 239 → 137 | 88.591 | S91 的要求，P47 done、P103 AC-17，V1261/1329 与 V2913 的 PASS、部分和未运行相冲突。 |
| Q2 | 208 → 138 | 88.638 | P47 in-progress、P103 AC-17，V1261–1323 仅 start，V2963 仍部分，已撤回提前完成。 |
| Q3 | 41 → 90 | 86.833 | P93 AC-10，V2956 的有条件通过与两次同题提示原文。 |
| Q4 | 512 → 173 | 79.704 | S64–77 共 14 项，P35–36/42/52 分工，P74–82 的九行编号逐行可复核。V1–596 无正式结论，V474/482 及 V528/532 排除。 |
| Q5 | 450 → 184 | 80.407 | P36/52、V137–200 仅 start，V608–621 原列逐行核实，6、7、13 仍部分，其余逐项保留限定。快照不能证明现场。 |

- B4.json SHA256 `b4ada730706af469bd4b69409319254e3bd5bbb1dd8103dccb1c7954652618c5`，同一 measure.py、五条原命令、同输入与权限。Q1 退出 1，其余 0，未补查或重试。score4.py 按原行和输出行内偏移绑定关键逐字短引，单独检查分组、顺序和限制，修正评分脚本缩进后耗时 5.279 ms。手工和独立审核耗时未知。未用读取评分原件代替作答所需查询。
- 五题本地结果为 **722 / 0 / 5**，比 A 少 728 字，下降 50.21%，重复降幅不适用，少 10 次查询。较初查 B3，Q4 增加 19 字，四题合计节省 19 字。较 A，Q3 多 49 字，检索总时长 220.709 → 424.172 ms，外部等待 0。模型归属与费用限制同前。此为实施方复测，待独立核对。

### T02 恢复收件与第二次返修

- 2026-12-20 负责人通知恢复。核对原授权、当前写者与档位、分支、干净 HEAD `a4c471f7422e96f8268dd9be11cd089f482687a3`、T01 完成和 T02 仅 start。同一写者 prepare-ticket --resume 通过，原 ticket_base 和开始回执不变。classify --verify 仍为 projected，未改标签。主线仍是 change_base，#469 仍在原 HEAD 未合并。
- 共用工具 1.1-P.3 已能核实本次原生自动压缩记录。仍是原三个可见任务，无重派。整批首轮因活动标签保护暂缓，获准仅切换显示后正式收件。T02 第二轮两轴与整批首轮均为 FAIL，报告和处置见交叉审查。
- 返修 `ffa377a09c200cc1453421d493f6b28d03b3638f`。先在原版复现任务标题触发的错误降级。red9 的 34 项有 10 个失败子例，green9 全过。再补历史映射和排除区回执遮蔽的反证，red10 失败 2 例，green10 的 35 项全过。三种标题下的已完成冲突均由退出 0 恢复为 BLOCK、退出 1。Plan 按二级任务标题定界，任务名和下级标题不抹掉任务。无当前执行块、排除区可辨同票回执时标出原行并提示 REVIEW，不拿历史作完成证明。另有当前块时，排除区不能掩盖当前块的缺项。
- 另测异名列、深层自定义表、行内代码含注释开始符等。主线 38 项不变，按原 minor 命令以 2026-12-20 重建未发布的 1.30.0，SHA256 `639b6eb0a45973cbf432f5fb6ef3a42efa1e3f768ee6fc8d0aef0f094b5962e4`。隔离导出重核 98 个成员及 6 个变化来源，未安装。
- **更正 proof2 的 N11d 说明**。旧 110 对能证明两入口相同，但 N11d 未实际变动验证摘要，也没有断言专属提示。N11c 只改 head，通用「版本」提醒不能证明适用性判定。proof3.py 的 N11d 实改 validation_sha256，断言 REVIEW 和「适用版本未定」，N08drift 另证同样漂移不抵消明确失败。新增 N01title、N02title、N05map、N06inline、N08titlea/b/c、N08hist、N08missing、N14deep、N14columns 共 11 对。H01–04、N01–16 及扩展合计 121 对，逐对退出码、标准输出、错误输出相同且断言通过。proof3.json SHA256 `ad94ccde244231631e8a0ce6a4e6778e1f43441ee322c32a7dfa14e5907d47a0`，loc4.log 回查单项行号 62/62。
- 执行 T02 验证栏所有命令。工作树、逐票和整批 diff --check、bash -n、ShellCheck、原五模块 140 项和单独新增模块 35 项通过。原两入口 217 个变更、gap 0，包前缀通过。smoke.sh 返回 0，discover 917 项 OK，逐名核实新增 35 项均在内。full4.log SHA256 `05784d45d91dd41a45b548b650129321e42e30c815d71c937f4141087e71fb8c`。
- B5 按冻结输入、命令、题序及权限重新计量。Q1–5 非空白字符分别为 137、138、90、173、184，实测检索时间分别为 104.629、101.310、95.999、96.760、98.713 ms。首题退出 1，其余 0，未补查或重试。逐题输出、判断、原引与位置同上表 B4，Q4 有九行编号。B5.json SHA256 `5bf72e86fddc7bfa0f664b9509208200373b9c8e9a666fbb374ef4b3d17a2a05`，score4.py 复核 5.646 ms。静态复审另列。
- A 保持 **1450 / 0 / 15**，B5 **722 / 0 / 5**，少 728 字（50.21%）和 10 次查询，重复保持零。检索合计 220.709 → 497.411 ms，外部等待 0，未加速。固定回放不等同盲测，人工评分和审核耗时未拆计，不推算模型用量和费用。

### T02 第三轮裁决与第三次返修

负责人对第三轮 Spec FAIL 和两项收件阻塞的裁决原话如下。已回查原决定及相邻候选。

> 同意以上处理方式。请由原 Herdr 独立维护会话继续修复两项兼容问题，保留三个原审核任务。工具恢复后由原 T02 继续收件，按原合同修复、测试和第四轮复审，验收标准不变。请记得主动汇报并确认送达。

- 2026-12-20 恢复。核对停写时干净 HEAD `db8c3955d8ff8df72674a96b7d1223abc6306822`、分支、同一 owner、gpt-6.3-astra / max、原批准合同及验证范围，T01 完成不变，T02 仅原 start。prepare-ticket --resume 通过，原起点和回执不变。classify --verify 为 projected，未改标签。origin/main 仍是 change_base，并行 #469 未合并。
- 共用工具 1.1-P.4 的 13 项清单核实，未暂停。原可见任务、版本、轮数、原件和身份匹配。只重收上轮拒收的 Standards 第三轮及整批第二轮，均正式收件。Spec 第三轮沿用此前的正式原件。未改工具、原生历史或登记，未重派。阻塞交接已向原 P0 调度核实入站，不代替最终报告。
- 修复前在内存中注入相同合同快照，原合同解析出两项。增加验收子标题后，整票 0 → 1，单项 0 → 2。全分组的 N01、N02 和三级标题下空方法均由 1 降至 0。另复现本票任务名含「历史」时全 done 报缺表、仅前票 done 的明确冲突被降级。独立审核为静态判断，这些复现由实施方执行。
- 本轮实现 `be766c6312cf3bb78f43c41efba3de4d2f72914a`。按正式章节边界向下保留原行，单独跟踪引用来源。按已解析的任务图定位任务字段，三级映射仍可检查。区分本票任务下的正式表、异票引用、历史映射和未能归属的表。排除区的异票同号回执不能代替本票回执，完成范围复用已有 SHA 格式规则。未接入原完成或 PR 守卫。
- red11 的 40 项有 12 个失败子例，green11 全过。再测本票回执与表同处任务标题下、标题和编号边界、图内小节等，red12 的 43 项有 5 个失败子例，green12 全过。未用新诊断自证本票验收。
- 保留 38 个受保护版本，用原 minor 命令重建未发布的 1.30.0，SHA256 `48cb56ec6bd8ae8844dedf75f3749c9208cf274f9ad1c493f99400e8ddd3faf2`。隔离导出重核 98 个成员及 6 个变化来源，未安装。
- 首次扩展回放中，原 N04 变异按前缀匹配，误合并新单项样本的映射。N04one 实际返回合并后的 P40，两端相同但与应保持独立映射的 P41 不符，未计通过。proof4-initial 日志、脚本和中间结果保留。仅让 N04a/b 应用原分组变异，保留 P41 断言并全量重跑。原 121 对参数和预期未改，另加 21 对。全部 142 对退出码、标准输出、错误输出逐对一致且断言通过，返回 0、1、2 分别为 106、29、7 对。历史样本 66 对输出与前轮逐字一致。proof4.json SHA256 `7b3e055f629afcb92c9229485c499c748f32805e21befb62f63f93272aa0f551`。loc5.log 独立回查 62/62 个单项位置。
- 重跑 T02 验证栏全部命令。工作树、逐票和整批 diff --check、bash -n、ShellCheck、原五模块 140 项及新增模块 43 项通过。文档检查 217 个变更、gap 0，两种输出通过，使用包前缀核验通过。smoke.sh 退出 0，discover 925 项 OK，逐名核实其中新增模块 43 项。full5.log SHA256 `27abde5184fa15a396666001b6e32a18e77d7463a98e0a231ccc9a10a675ca8e`。
- B6 重跑同一冻结题序、输入、命令与权限，未补查或重试。Q1–5 输出、依据及位置同 B4 表，非空白字符 137、138、90、173、184，检索分别为 104.383、105.438、103.499、98.975、101.683 ms。首题退出 1，其余 0。B6.json SHA256 `8c1c560e148c3b42fe0f8ca1dd619c1539825962ed9a91d8d16d7115f107ddd0`。score4.py 复核 6.467 ms，独立复审另列。
- A **1450 / 0 / 15**，B6 **722 / 0 / 5**，阅读下降 50.21%，重复量仍为零，少 10 次查询。检索总耗时 220.709 → 513.978 ms，外部等待 0。固定回放不代表盲测或耗时改善，模型用量、费用及人工耗时限制同前。

### T02 整批第三轮裁决与第四次返修

已回查负责人对整批第三轮 FAIL 和共用工具兼容问题的直接裁决及相邻候选。裁决原话如下。

> 同意以上处理方向。请由原 Herdr 独立维护会话继续修复多次压缩兼容问题，保留三个原审核任务。工具恢复后由原 T02 继续收件，按原合同返修、测试，进行逐票第五轮和整批第四轮复审，验收标准不变。请记得主动汇报并确认送达。

- 2026-12-20 恢复。停写时干净 HEAD `5473e557daded18e53f8d990f9e58214f8332d36`，核实原工作树、分支、同一 owner、gpt-6.3-astra / max、原合同语义和回执。T01 完成不变，T02 仅原 start，prepare-ticket --resume 返回原 ticket_base。projected 未改标签。主线仍为 change_base，并行 #469 未合并。
- 1.1-P.5 清单 14 项校验通过，未暂停。原三个审核任务的可见终端、身份与各轮登记一致。只正式收取了此前因额外压缩记录被拒的 Spec 第四轮，摘要与独立维护方核对值相符。Standards 第四轮和整批第三轮未重复收件。保留原记录和失败经过，上一阻塞交接已核实原调度真实入站。
- 实施方在上轮 HEAD 上以同一组内存快照复现。普通分组对照正确，「反例与边界」「历史记录」分组使整票误报 1、单项误报 2，确实缺任务和方法时退出 0。Plan 与结果区同名的「反例覆盖」「导出历史记录」「修复 #99 回归」导致部分结论与唯一完成回执的冲突退出 0，全部完成且表齐时退出 1。下述实现后 17 个内存对照均符合预期。
- 实现 `36abf7c5b433410efc46be6692ed49a6cf6c8708`。按正式章节、子树和已解析的 Plan 任务名判断归属，引用父级不能被嵌套标题抵消。仅引用区出现的编号留来源行并提示复核，不采用引文作正式要求。单项仍拒绝只在示例中出现且无任务或映射的编号。其他未知项、明确缺项、空方法和冲突仍须独立检查。未把诊断接入原有守卫。
- red13 的 48 项有 18 个失败子例，green13 全过。再查以关联票号开头的验收分组、示例标题的分隔符以及事先声明同名任务并生成回执，red14 的 50 项有 3 个失败子例，green14 全过。上轮记录的隐私预检曾命中必需的原始 start owner，复核该字段未变，差异未引入通信地址。
- 受保护历史 38 项不变，原 minor 命令仅重建未发布的 1.30.0，SHA256 `b24c8540fc2ccc7de84301ab2c3051d53922a6783ceb373757f38dab718f8d45`。独立空目录重新导出，核实 98 个成员和 6 个变化来源，未安装。
- proof5.py 保留原 142 对的参数和预期，新增 59 对。源码与隔离导出共 201 对，返回码及两个输出流逐对相同且断言通过。返回 0、1、2 分别为 139、54、8 对。历史样本 66 对输出与上轮完全相同。proof5.json SHA256 `d385207ba3f90055f2bacf2783d86940633bf0f6a94a4bc3b45629d32d0efda7`，loc6.log 回查单项位置 62/62。
- 实跑 T02 验证栏全部命令。工作树、逐票、整批 diff --check、bash -n、ShellCheck、原五模块 140 项与新增模块 50 项通过。全仓检查 217 个变更、gap 0，两种输出及使用包前缀通过。smoke.sh 返回 0，discover 932 项 OK，逐名核实新增模块全部 50 项。full6.log SHA256 `72bb7db3a18a191c0ee5a854942d9684331b8cf1515bc1cea87513007d29aa56`。
- B7 同材料、权限、冻结题序与检索命令，未补查或重试。Q1–5 结果与 B4 表原文、定位一致，首题退出 1，其余 0。非空白字符分别为 137、138、90、173、184，检索分别为 100.486、99.976、100.098、94.136、98.321 ms。B7.json SHA256 `514dfcdab532d24dfd26835f5024716a32f7c9b398ca796d33df811def42f501`。score4.py 复核 5.416 ms，独立审查另列。
- A **1450 / 0 / 15**，B7 **722 / 0 / 5**，少 728 字（50.21%）及 10 次查询，重复保持零。检索 220.709 → 493.016 ms，外部等待 0。固定回放无盲测或加速结论，不推算模型用量和费用。

### T02 整批第四轮裁决与第五次返修

已回查负责人对整批第四轮 FAIL 的直接裁决及相邻候选。裁决原话如下。

> 同意以上建议。请由原 T02 按原合同继续返修和测试，沿用三个原审核任务进行逐票第六轮和整批第五轮复审，验收标准不变。请记得主动汇报并确认送达。

- 2026-12-20。原三任务在 1.1-P.5 下只有 Standards 第五轮正式收件。Spec 第五轮因压缩记录对应关系、整批第四轮因预计算缓存字段拒收。保留现场，报告收件障碍并核实送达。独立维护方更新后核实 1.1-P.6 清单 14 项、原三任务和 12 份已收原件。只对两份待收报告各正式收取一次，摘要与预核值一致。合计 14 份报告、回执及对应投递摘要均复核。整批第四轮正式 FAIL 另行交回，核实原调度入站来源、版本、时序和全文，无补发。
- 同一 T02 写者 gpt-6.3-astra / max 从干净 HEAD `715ca135394d4da764d12adbffc2f7e337a8381a` 恢复。核实分支、工作树、owner、approved 合同及原回执。T01 done，T02 仅原 start，同人 prepare-ticket --resume 返回原 ticket_base。主线仍为 change_base，并行 #469 未合并。classify --verify 为 projected，未写标签。
- D1 初次复现。全部任务 done、完成回执有效。「代码-2 审核原文」「反例记录」下的引用表掩盖正式表缺失，或掩盖「部分」与唯一完成回执 PASS 的冲突。两标题、两情形各测整票和单项，8 例应退出 1，实际 0。普通「审核原文」4 例均为 1。另复现异票历史映射掩盖本票空方法。
- 返修 `b7e5884b37ad41d2a784795d956ba92002139a89`。先按层级和已解析的 Plan 任务名确定范围，再看材料角色和表头。明确引用排除，归属不明的表待核。若另有唯一正式表，继续核对本票可证的缺项和冲突。正式表重复则待核，不拼接。保留同名任务与正常分组，异票号前缀与引用角色分开识别。
- 测试红绿记录见 red15–18、green15–18。分别复现 10、20、10、1 个失败子例，修复后定向通过。suite18 首轮模块测试因提取测试夹具时未传回 block 出错 1 项，修正后 fix18 及 suite19 全部 56 项通过。保留原失败记录。
- 实施方在返修提交上运行必测。git diff --check、bash -n、ShellCheck、定向 140 项及诊断模块 56 项通过。文档检查两种输出均通过，217 个目录、gap 0。smoke.sh 返回 0，discover 938 项 OK，逐名核实包含诊断模块 56 项。`full7.log` SHA256 `88f2cc73718d38b2a8dfd8ff73c0e7bd7e4da4ef1e1d3493f4636aa8618cce78`。
- `1.30.0` 沿用原 minor 说明，仅用发布工具重建本分支未发布尾项，摘要 `cd6c0364e58dc6cec6e5cc52cdabfb21992c7249934f9b1207b900009f6e8959`。主线 38 个历史版本不动，98 个成员，6 个变化来源。独立空目录导出，核实变化成员与工具依赖，未安装。
- 双入口 `proof6.py` 实测 298 对一致，退出 0、1、2 分别 171、119、8 对。前 201 对参数和预期不变，H01–04 的 66 份输出逐字一致，`loc4.py` 再核单项行号 62/62。新增 97 对覆盖 D1、正常对照、嵌套与同级边界、两种正式表、歧义材料与正式表共存、重复正式表、带异票号的历史映射与分组、同名任务。D1 原 8 例均恢复 BLOCK 1。`proof6.json` SHA256 `99ba8c6f280ccc064db3148bf204a1b2c3cdf4ec01554b561d64b997afda9126`。
- 按冻结顺序和同一权限复测五题，未补查或重试。B8 五题退出码、原文与位置与 B4、B7 相同。Q1–5 非空白字符分别为 137、138、90、173、184，检索分别为 105.214、105.075、106.897、101.713、103.543 ms。`B8.json` SHA256 `71df7194c341a0f7d4bb87fe2c3b6cae887d917e74c4fdc5410f0bea5fd19a65`。另核 A 原行 4.701 ms，`score4.py` 计量核对 5.485 ms。独立审核另列。
- A **1450 / 0 / 15**，B8 **722 / 0 / 5**。阅读下降 50.21%，无重复，查询少 10 次。检索耗时 220.709 → 522.443 ms，外部等待 0。固定回放，未证明加速、模型用量或费用下降。B3 的纠错与未达标记录保留。

### T02 整批第五轮裁决与第六次返修

已直接核对负责人决定和相邻的三步建议。负责人对整批第五轮的条件裁决原话如下。

> 同意以上三步一并执行。请由原 Herdr 独立维护会话继续修复两项兼容问题，保留三个原审核任务。工具恢复后由原 T02 正式收件，若结果与当前发现一致，按原合同继续返修和测试，进行逐票第七轮和整批第六轮复审，验收标准不变。请记得主动汇报并确认送达。

- 2026-12-20。上轮 1.1-P.6 正式收取 Standards 第六轮。Spec 第六轮最初压缩记录未全，补齐后缓存仍无法关联本轮输入。整批第五轮遇到会话头或路由保护。已保留原三任务，主动向原调度交回阻塞及实测反例，回读入站来源、时序、版本和全文，未补发。
- 独立维护后核实 1.1-P.7 未暂停，清单 14 项通过，三任务可见且归属不变，15 份既有报告原文与回执一致。原发起方仅对两个未收任务各正式收件一次。共 17 份已收原件通过登记、请求、版本、档位及摘要核对。正式 Spec 本地 PASS，整批 FAIL，全文摘要及 E1 与预核一致，满足继续执行条件。上轮逐票两轴的 validate_reviews 初次受沙箱传输限制，通过同一只读 broker 重试核实，未将逐票结论代替整批。
- 原 T02 写者 gpt-6.3-astra / max 从干净 HEAD `30321247b6b213aee9fef8d5e403eab7a0781057` 恢复。分支、工作树、owner、approved 合同、计划语义和原回执一致。同人 prepare-ticket --resume 返回 prepared 和原 ticket_base，T01 done，T02 in-progress 仅原 start。主线仍为 change_base，并行 #469 未合并。classify --verify 为 projected，未改标签。
- E1 初次复现。两任务全部 done、回执有效。「T02 首轮审核原文」「T01 受控反例」下的普通表及「首轮审核原文」下的 T02 分阶段表，分别掩盖正式结果缺失或正式「部分」与唯一完成回执 PASS 的冲突。每种情形测整票及单项，共 12 例应退出 1、实际 0。前轮 D1 对照 8 例仍退出 1。另确认普通父标题下唯一结果表的冲突和唯一映射的空方法会降为 REVIEW。
- 返修 `be6b10b40389d7756c06c1e896ae9e8a6f0f294f`。按文档、层级和已解析任务核实归属。保留 Plan 同名任务及其结果，明确引用的作用域延续到同级边界，未归属的材料提示位置且不能替代唯一正式表。普通表、分阶段表和方法表都按所在章节与表头核对，去掉父标题白名单。审核原文和受控反例的前缀无需空格。Spec 分组与辅助材料分开处理。仅覆盖可识别结构，不能自动证明自然语言含义。
- red19、red20 分别记录 56、10 个失败子例，含 E1、普通父标题、空缺映射、异票引用、嵌套与行号。green19、green20 定向通过。提取共享测试断言后 suite22 全部 64 项通过。
- 实施方在返修提交上实跑 git diff --check、bash -n、ShellCheck、原 140 项与诊断模块 64 项，文档检查两种输出均通过，217 个目录、gap 0。首次 smoke.sh 运行到 test-aisoft-entry 时，外层沙箱拒绝 sandbox-exec，预期 64、实际 71，保留 `full8.log` SHA256 `d5952961adb0dece1af288885694454ae53cf231f033db08cc3d466aa12c6e2a`。在允许该隔离测试的环境按相同版本重跑全部必测，smoke.sh 返回 0，discover 946 项 OK，逐名核实含诊断 64 项。`full9.log` SHA256 `92fe434994cf7d9a2c0d70cf9f1aa3881dfe5d6d14ecb4a2b33a4f93b5ccf15b`。
- `1.30.0` 保持 minor 与原说明，通过发布工具重建未发布尾项，摘要 `281db4cd4a36ec32e5932c2d362168c26d1baba47ee95e4d39ba2a48d6f5226c`。主线 38 项发布前缀不变，98 成员、6 个变化来源，空目录隔离导出后逐一核对，未采用到下游。
- `proof7.py` 源码和隔离导出实测 436 对一致，退出 0、1、2 分别为 209、219、8 对。前 298 对参数、预期和退出码不变，跨轮对照另见 compare7.log，扣除动态夹具标识后仅 35 处新增歧义位置，双入口仍逐字比对，H01–04 的 66 份输出逐字一致，`loc4.py` 复核单项位置 62/62。新增 138 对覆盖复合引用及合法同名任务、两种结果表、不同父标题、嵌套与同级、缺失、冲突、空方法及歧义材料。E1 原 12 例和 D1 原 8 例均 BLOCK，退出 1。`proof7.json` SHA256 `211578d4ae8c3eb6951747ab3864d0ba82e43af345b28f9424ea9fefdde5170e`。
- B9 沿用冻结题序、输入和权限，未补查或重试。五题命令、退出码、原文、位置和计数与 B4、B7、B8 相同。各题非空白字符 137、138、90、173、184，各题检索耗时 97.732、99.586、99.248、95.335、95.906 ms。`B9.json` SHA256 `9a2e5b8de003fe0f800d202c31354c03fdae10c2544d3e3214416280476e81ac`。另核 A 原行 4.281 ms，`score4.py` 核对 5.074 ms，独立审核另列。
- A **1450 / 0 / 15**，B9 **722 / 0 / 5**。阅读少 728 字（50.21%），无重复，查询减少 10 次。检索耗时 220.709 → 487.806 ms，外部等待 0。复测时本地回归在运行。固定回放只证明阅读改善，未证明加速、全角色模型用量或费用下降。B3 的纠错与未达标记录保留。

### T02 第七轮收件与方案 B 返修

- 上轮审核时 Herdr 1.1-P.7 未能正式核收。保留三项原任务，按 03 §7、§8 停写并交回证据。负责人对收件与专项复核的裁决原话如下。

> 同意以上三步。请由原 Herdr 独立维护会话修复兼容问题，保留三个原审核任务。工具恢复后由原 T02 正式收件，汇总历轮问题，进行专项设计复核，重点考虑如何从根本上解决反复返修的问题，减少 AI 成本和人工干预。先看复核结果和优化建议，暂不启动第八轮返修和复审。请记得主动汇报并确认送达。

- 2026-12-20。独立维护后核实 1.1-P.8 未暂停，安装清单 14/14。登记、终端、原生来源、模型与力度、固定输入、锁和 17 份旧报告均已核对。维护方初检至稳定取样的三份主历史时间变化原因未定。正式收件前重核 28 份文件的大小和摘要并复读取样，收件期间扣除三份更新的登记，其余 25 份未变。仅收取原任务 Standards、Spec 代码-7 与整批代码-6 各一次，均正式 FAIL，与预核摘要和发现一致。20 份原件和回执保留。原始记录的兼容处理与产品判断分开。
- 专项设计复核回查 #470、#472 固定原文，七个候选的三职责报告共 7 PASS、13 FAIL。标题词义同时决定表和回执的来源会误排合法材料，反向放宽又会误采引用。先按授权只做仓外复核并交回原调度，回读真实入站，未在该阶段返修或派审。专项报告及计量索引分别为 `design-review-deefc1c9.md`、`design-evidence-deefc1c9.json`，SHA256 分别为 `bd5e37febc9db07e7fb37d413be774b87ddb418985cf62576fc03f73be97ec79`、`924ae97b94c8d243aec44a88648acf24337ca651713d52056456b6c01b566edf`。
- 负责人就方案 B 和本轮继续实施的裁决原话如下。

> 同意按专项复核建议的方案 B 处理。请由原 T02 在原合同内继续返修和测试，沿用三个原审核任务进行逐票第八轮和整批第七轮复审，验收标准不变。请记得主动向原 P0 调度汇报并确认送达，等我确认后再提交 PR。

- 从干净 HEAD `deefc1c97c153c007f0d46027d95632654040cd0` 恢复，同一原 T02 写者 gpt-6.3-astra / max。分支、归属、approved 合同与计划语义核对一致。同人 prepare-ticket --resume 返回 prepared 和原 ticket_base，T01 done，T02 in-progress 仅原 start，开始回执摘要不变。主线仍为 change_base，并行 #469 未合并，classify --verify 返回 projected，未改标签。
- 原版 F1 和同因错误已实测。开篇标题、普通词、任务名加说明共 9 组，分别查整票、AC-1，比较唯一 done 回执 PASS 与正式部分的冲突、全部 done 且完整通过两个状态。共 36 次，18 次漏阻、14 次误阻、4 次退出正确却漏取正式材料。另有 8 次对照、4 次混合，不按独立缺陷累计。混合标题下有完整表时原来误报缺失。
- 返修 `31635a75caf753cd4f9fe1b7e85787a92c5e8712`。以文档身份和开篇位置区分文档名与材料。按已有章节、层级、可见任务名及剩余的独立用途判断表来源，类型化回执按自己的上下文、身份与原规则核对。无权威归属或混合的候选待核、不补缺，不能冲掉独立可证冲突。单处行号失配不丢已解析任务图。未引入模板字段或模型调用，不承诺从相同文本还原不同作者意图。
- 证据保留在本票 T02 附件。red21 记录 62 个失败子例，green21 通过，suite23 通过 70 项。red22 两项失败，包括一项错误假设。green22 仍有一项失败，原解析器不接受缩进任务行。核实后保留其格式待核断言，改用合法缩进图标题和任务图内层级变化对照。red23 再现定位遗漏，green23 与 suite24 的 74 项通过。另以含并列文字的来源注释及带编号示例反证，red24 记录 40 个失败子例，green24 与 suite25 全部 75 项通过。未改原图解析与完成守卫。
- 工具按原说明重建 1.30.0 minor 未发布尾项，摘要 `0b69ea4f9cb1ad46e5ff2c60c9c39e24f87540375438fd0383d2ea5a0132aaa5`。主线 38 项前缀不变，98 成员，6 个变化来源，隔离导出核对一致。未采用到项目。
- `proof8.py` 平台和隔离项目入口 584 对结果逐字一致，退出 0、1、2 各 275、301、8 对。前 436 对参数、预期、退出码不变，跨轮仅忽略动态夹具标识后无其他输出差异。H01–04 全部 66 份原输出逐字相同，loc4 独立核实 62/62 单项位置。D1 的 8 例、E1 的 12 例仍为 BLOCK。新增 148 对，含前述 36 次（18 次确定冲突 BLOCK、18 次完整通过且采信正式材料）、8 次对照、4 次混合待核及未用于改规则的 16 次扩展，另核同名后的独立引用、两种表、方法空缺、行号、回执与同级边界。`proof8.json` SHA256 `b32a64967e73f68d73c23f860038edaa2da7bc0251d08e41171ddb59b89e86d5`。
- 重新核实冻结输入、A 原文及查询。B10 依冻结题序，五题原文输出与 B4、B9 相同，非空白字符 137、138、90、173、184，检索分别 98.582、96.750、95.998、91.990、93.411 ms，无补查或重试。`B10.json` SHA256 `32c9edc69f8545c399f7fa456012b794dad1d805bd1fe0971155473fe753a455`。A 原行核对 4.761 ms，score4 评分 5.080 ms，均另列。A **1450 / 0 / 15**，B10 **722 / 0 / 5**，阅读减少 728 字（50.21%），重复零，少 10 次查询。检索 220.709 → 476.730 ms，外部等待 0，本地回归并行。保留 B3 补读 815 / 0 / 6 未达标。未证明加速或所有角色总用量、费用下降，五题的模型输入和输出用量不能可靠归属。
- 返修提交实跑 git diff --check（含两种 BASE）、bash -n、ShellCheck、原五模块 140 项、诊断模块 75 项、两种文档检查（217 目录、gap 0）、发布前缀核对与完整 smoke.sh，均通过。按此前的嵌套沙箱限制在获准环境中运行。discover 957 项 OK，含本轮 75 项，未重复相加。`full10.log` SHA256 `8cd9d95f884ad039bb7fd1b1eaa2453090ecc8ad4ba65e45b3c55782287e13b4`。本次均为实施方证据，交原三项独立任务复核，保留后置义务。

### T02 第八轮重审与第九轮结构性返修

- 整批代码-7 在 `e513d1849202e6d0a576c6ef92911b15426fc4ba` 正式 FAIL。原逐票两项任务在工具中仍为 sent，旧会话的末条仅作线索。停止写入，交原调度核收。负责人关于同版重审的两次决定原话如下。

> Herdr 由于我的调整，可能造成了一些中间状态的审核任务碰到了问题。我的建议是重新进行审核，放弃掉以前有问题的审核会话并关闭。其它按你的建议处理

> 确认以上两项均无在途或后续自动动作，同意释放、关闭并重审

- 逐项核实旧登记、空闲终端、历史和预览快照，针对原 Standards、Spec 两个任务分别转人工释放，正常退出、状态码 0，保留原生历史。旧任务未正式收件。整批任务与原 21 份已收报告保留。两个新任务各在独立可见会话只读重审原版一次，工具首轮归入逐票代码-8，均正式 FAIL。已核收 23 份，未将重审算成额外代码轮或工具修复。同版处置证据见附件 `R8-same-head/manual-release-and-exit.json` 和 `evidence.json`，SHA256 分别为 `2ac29e2c7dddff44d80112a391d1d82387044e23fe355522cd1d07039197cb59`、`b4eb97f169618c67cf1798d1d60d569456f135dc0093aeabbe19782ef90db060`。按 03 §7 停写并向原调度交回，查验实际入站。
- 负责人本轮裁决原话如下。

> 同意方案 B，分阶段完成 B+C。请由原 T02 按 #474 原合同继续结构性返修，先验证成对反证，再进行完整回归，沿用现有三个审核任务进行逐票第九轮和整批第八轮复审，验收标准不变。正式证据标识留待后续独立治理变更。请记得主动汇报并确认送达。

- 同一 T02 原写者 gpt-6.3-astra / max，在上列干净 HEAD 重核分支、归属、批准语义和原始回执。prepare-ticket --resume 返回 prepared，ticket_base 仍为 `d85f350c56cb95269dc8b271d91aa8f1e9f80e46`。T01 done，T02 in-progress 仅 start，原回执 SHA256 `88c75d58e755b5a083ca5990c66de40e465f26420717db78b168dc174194fe52`。主线仍为 change_base，并行 #469 未合并，classify --verify 为 projected，未改标签。本阶段只实施 B，未改变模板、技能、合同、完成守卫或增加正式标识。
- **先冻结反证**。在上轮原版冻结 `pairs9.py`（SHA256 `f3c5d393870bd7153916411c318609ecb3f869a5b74238e647a15733a443bcf5`）。115 个场景各查整票和单项，实际调用 CLI，核对编号、行号、状态、退出码及禁止出现的内容。首测 230 次有 156 次与原断言不符，应 1 实 0 共 102 次，应 0 实 1 共 10 次，应 1 实 2 共 6 次，另 38 次退出码相同但内容不符，含下述断言误差。该计数是观测次数，多个查询可对应同一原因。保留 `pairs9-red.json`（SHA256 `3168398c94095bceec87203322f72ec724aacb5d908b35da912aec4a65da3ce6`）。
- **结构与边界**。实现 `a6754e91b7ff4b277690ae47d8e79eb4097dabc7`。共同层只提供 Markdown 章节、祖先、行和围栏位置。Spec 正式验收区按分组取编号，仅排除明确来源。Plan 任务归 parse_plan，方法表独立比对。Verification 根据章节、表头、任务归属和来源区分本票、引用和待核材料。回执按自己的直接容器、类型与身份核对。任务名以声明字段的真实边界为限，独立附加的来源另判。识别整个来源字段及轮次、范围和文种的组合，空格不构成用途。混合或无归属的表不能单独补足结论，也不能抵消独立正式表的可证冲突。保留旧格式和未知格式的限制，不能由自由文本还原任意作者意图。
- **纠错与反向核对**。`pairs9-first.json` 留有三次整票不符。原断言错把密集表的两行按单项格式核对，误禁 AC-2 自己的 PASS。回查 V16–17 和承担关系后，仅改这三次整票断言，要求两行内容和顺序、准确行区间、T01 in-progress 仅 start、PENDING 1、无 BLOCK 和歧义，单项继续禁止采信另一项 PASS。`pairs9-dense.py` SHA256 `7eb963e92261623ec701de9e23939a44517940b4616e836a6d30598a9bb3e820`。密集表修正及后两次回放均 230/230，最终 `pairs9-final.json` SHA256 `5b97db19497f07d6308a82dfe29388db416c02665c54a88b0478eebb74fc1aba`。
- **专项失败保留**。red25、red26、red27 分别有 111、26、14 个失败子例，各自 green 复验通过。suite26 的 7 个失败子例涉及括号用途和参数警告输出本机路径，改为独立核实任务后的用途并显式传 maxsplit。suite27 的 3 个失败子例涉及已声明任务名后的结果及缺少上层的深表。以声明边界和相连层级修复，补两种轮次顺序对照，suite28 的 79 项通过。未为过测修改原用例判据。
- **五题复算**。重新按冻结版本核对四组共 16 个文件、A 的全部查询和位置。B11 按原题序，五题命令和原输出与 B4、B9、B10 相同。Q1 核实唯一 done 承担者 PASS 与 V2913 部分的冲突，Q2 同项仅 start 且进行中，Q3 保留首答未达和两次提示，Q4 逐项复核 14 项分配和方法且无正式表，Q5 核实 V608–621 的 6、7、13 待办和其余限定，不证明现场。五题无补读或重试，字符 137、138、90、173、184，耗时分别 97.167、97.834、98.543、92.943、95.438 ms。`B11.json` SHA256 `967c7c95a65bdded1d11d3a5e3d9138d7472ad31850b5f972b9b6e16d7c0b54f`。A **1450 / 0 / 15**，B11 **722 / 0 / 5**，阅读量下降 50.21%，重复量均零，降幅不适用。检索 220.709 → 481.925 ms，A 行核对 4.825 ms、评分 5.144 ms 另列，本机双入口对照并行，检索无外部等待。保留 B3 补读后未达标记录。未证明提速，无法可靠归属五题的模型用量或各角色总费用。
- **跨轮差异与补证**。在 `a6754e91b7ff4b277690ae47d8e79eb4097dabc7`，原五模块 140 项、专项 79 项、完整 smoke（discover 961 项）通过，`full11.log` SHA256 `b3eae5588bb0d6637d12650410cd1fdcf5bd37a5f17300f0b78e03b5e21494eb`。重建未发布 1.30.0 minor 尾项，摘要 `84bbeb281d86a399a3b5199a98e08087db6fd9c4f4ef43f1407166c5485e53d4`。隔离双入口首测 814 对逐字一致，退出 0、1、2 各 345、461、8 对，62/62 个单项位置符合原文。`proof9.json` SHA256 `4ea8a72e4bab8e3d2a5168dff45c2f582958c7c8ba80919553c6d12001e63935`。与上版 584 对的参数、预期及退出码一致，忽略动态夹具标识后 N05 多出「自定义表待核」。原例的未完成状态未暴露全部影响，不能据首次全绿判通过。
- **补作反证**。固定 `pairs9-sources.py`（SHA256 `48c7a1ed7d3339d94e93098eee6a1c721a5e8c984a0691cdcef88322d9942771`），49 个场景各查整票和单项，涵盖票号前后置、正文内票号、同名任务、独立和混合用途、结果表与分阶段表、共存冲突、Spec 编号及映射空方法。首测 98 次有 48 次不符。全部 done 时 24 次缺失漏阻，4 次引用编号误报重复，20 次正确阻断但另报歧义。`pairs9-sources-red.json` SHA256 `a587c72ce6199bfeb85c844e6df675f5154f30bdab8181171c9bf5cfdd57fe81`。red28 有 25 个失败子例。
- **再修正**。`d264e730f6a9991cb648b181bccc032bd91d4f73` 只把完整来源字段边缘的票号作为元数据，保留业务名称内部的票号及完整任务名绑定。green28 通过，98 次和原 230 次均符合预期。附件 `pairs9-sources-green.json`、`pairs9-confirmed.json` 的 SHA256 为 `be11076c2fcec1394125180f672604b593a21263d5f61654b00279d70bf0cb22`、`5b7cf73855821ba420cb7360ca350bf920a9d0ace2d9c4093964b4ee899aabb6`。suite29 的 80 项通过。保留全部历史和首次数据，未启动额外代码审查轮次。
- **五题重测**。B12 再按冻结顺序实测。命令、原文输出和逐题数据与 B11 相同，五题关键判断及位置重新核对，无补读或重试。A **1450 / 0 / 15**，B12 **722 / 0 / 5**。检索分别 120.924、105.695、104.492、100.193、99.547 ms，合计 530.851 ms。本地回归和入口对照并行，检索无外部等待，A 原行核对 4.224 ms，评分 5.670 ms 另列。阅读降幅和计量限制同 B11。附件 `B12.json` SHA256 `ac3bc30f2ea940b86ba07825a77331fe54e6565955361742d8a7ee905711eb37`。
- **分发**。再经 usage-bundle 工具重建未发布尾项，仍为 1.30.0 minor，摘要 `9018be86b8319a3c41c0576b55daa72ccc5f8efeb9c71f390cab88e795a4cdb0`。核实主线 38 项历史前缀，98 成员中 6 个变化来源及工具依赖在空目录导出后逐项核对。未更新下游或改变项目 pin。
- **最终双入口对照**。用 `proof10.py` 核对平台与隔离项目入口 912 对调用，逐对核对标准输出、错误输出、退出码及输入树不变。退出 0、1、2 分别为 361、543、8 对。原 584 对的参数、预期及退出码未改，跨轮只忽略动态夹具的版本标识后无其他差异，H01–04 的 66 份原输出逐字相同。N01–16 均符合固定预期。D1 的 8 例和 E1 的 12 例保持阻断，F1 与同因 36 例中 18 个冲突阻断、18 个完整通过。新增 230 对及后补 98 对各与相应单入口反证交叉核对，整票和单项同时核实。loc4 直接按原文核对 62/62 单项位置。`proof10.json`、`compare10.log` SHA256 分别为 `d2f4089eaf1437cdbf0e40f824cf7208ebc2b2b33f2c578cd8916bde7875dbfe`、`85930826ca31889ae54a4413c07f0f62bf0dfee52ae3e573a1798eef4e3d38c5`。
- **最终完整回归**。在 `d264e730f6a9991cb648b181bccc032bd91d4f73` 实跑 git diff --check（含两种 BASE）、bash -n、ShellCheck、五模块 140 项、诊断 80 项、两种文档核查（217 目录、gap 0）、发布基线校验和完整 smoke.sh，均通过。按获准环境避免嵌套沙箱阻断，隔离入口禁止访问平台检出目录。discover 962 项 OK，含全部 80 项诊断测试，未重复相加。`full12.log` SHA256 `80e986b866ecf160250b49a701d9b798c9c2b44906732651c34e3f98fdccb1ae`。以上为实施方验证，后续仅更新本票 Verification 以固定复审候选。

### T02 合同修订与第十轮恢复

负责人关于上轮收件与重估、修订判据以及确认恢复的原话依次如下。

> 同意你的建议。请由原 Herdr 独立维护会话核查并修复三项收件问题，重点考虑如何从根本上解决跨轮压缩兼容问题，保留三个原审核任务。工具恢复后由原 T02 正式收件。同时重新评估 #474 的自动化能力边界，给出具体的合同调整方案，避免反复返修和增加 AI 成本。先看方案，暂不启动第十轮返修和复审。请记得主动汇报并确认送达。
> 这是你的建议，请全面评估一下为什么在这个 Herdr 的审核上一直有问题。已经讨论了多轮了，问题依然没有解决。#474的T02 还没有完成。

> 同意这份合同修订讨论稿，允许上述 17 对反证按建议转为 REVIEW。请正式修订 #474 的 Spec，保留原 Plan 和执行回执，独立核对修订后的合同、反证预期及恢复条件后交我确认，暂不启动第十轮返修和复审。

> 确认，批准 #474 的 4025513a 版正式 Spec，保留原 Plan 和执行回执。请由原 T02 按 Max 执行档位恢复实施，先验证反证和结构对照，再进行完整回归及成本验证，全部达标后沿用现有三个审核任务进行逐票第十轮和整批第九轮复审。请记得主动汇报并确认送达。

- **上轮依据**。46924d69a4905841bf76c21c5566174746fabf86 的逐票代码-9 两轴与整批代码-8 经共用工具 1.1-P.9 各正式收件一次，均 FAIL。原 26 份报告保留，核收索引 `HERDR-P9-261220-T02-collection.json` 的 SHA256 为 `2e0601580147bee5d7a7eb00cf42069fb09e7322e42d41c17c1a88cc13f0e5aa`。工具兼容修复和产品缺陷分别处理。
- **修订**。按 03 §7 仅改 Spec，候选 `4025513a87a41f2db49d900fa4aa101c1ac44711` 的 Spec SHA256 为 `e763f8da4c0b3f3b412662199663f7cf026e855ec6a3263a14fc3c253786f204`，原为 `98c3d8b08a6089f3095c30d8673c9e9aaf7a3db9d84b7db58892b1f6618ace80`。方案 B 以结构和完整任务名判定归属，补充 AC-4、5、6、8、9、10 的边界和反证。独立合同核对 Claude Opus 5.5 high 静态 PASS，调度附件 `474-contract-46924d69/report.md` SHA256 `fc66fc87d93125f36ac7e97dfbbf350491aa28bd3cb1897f4e7e5c84512a3ec3`。仅核合同材料，未执行代码，不计代码轮次，不替代复审。
- **恢复**。本人在原调度回查直接批准及相邻确认稿。原 T02 实际 gpt-6.3-astra / max，原工作树和 owner、分支、干净 HEAD、范围、两票祖先与原始回执匹配。Gitea #474 open、approved，classify --verify 为 projected。主线仍等于 change_base，38 个发布版本完整。#469 仍 open，其未合并的 1.28.0 不作为本票基线。原 Plan 全文 SHA256 `7ef9b9a27bae42b64aef4779f02420508934e0e2c3762428f778d4e68e502906`，与原批准版仅图中状态不同。分工、依赖、方法、命令、停止条件与语义摘要不变。T01 done。原 `prepare-ticket 474 T02 --provider codex --resume` 返回 prepared，ticket_base 仍为 `d85f350c56cb95269dc8b271d91aa8f1e9f80e46`，T02 in-progress 且仅原 start，缓存摘要 `88c75d58e755b5a083ca5990c66de40e465f26420717db78b168dc174194fe52` 未变。
- **先固定判据**。原 `proof10.py`、`proof10.json`、`block12-probes.py`、`block12-probes.json` SHA256 依次为 `9fb524d03e9bc8a4a239a0cd63f4f4d4a427cdd11eec2a07b5f1f894d4ed9df5`、`d2f4089eaf1437cdbf0e40f824cf7208ebc2b2b33f2c578cd8916bde7875dbfe`、`c41bfbc549e6bcefb29231ca25165e415eaa68efc9597cddf66e2a05570a45c2`、`dd24a0f7c81fb4d6eb05d9a68ab13ec42196aadd0261afb5303dbe07db6f76e1`。逐键对照 Spec 两表。原 912 对中的 852 对锁定，仅 17 对由阻断转待核。正式、明确引用和旁支冲突另计 51 对。新增 56 次独立计数。先在原程序的显式单票及单项入口回放，不改冻结样本。

#### 反证与结构核对

- 在 `4025513a` 固定 `r10replay.py`（SHA256 `d4a60a2dee5a184d3a544740237593df4ae545a57630bbb372065c1605ad803b`），运行时与上轮相同。按原参数回放，剔除临时夹具的动态快照标识后，912 和新增 56 的输出与原件一致。对修订判据，60 项与新预期有差异，另 852 项无差异。新增 56 中 52 项不符，另做 51 个对照，其中加入旁支的 17 项漏阻。合计 129 次不符，含退出码相同但内容不符。首测 `r10prior.json`、`r10prior-probes.json`、`r10prior-controls.json` 的 SHA256 分别为 `57ba576467dd2dfbfd12d06db1c4fec5662a634eef866f79c2148afff0ebbf71`、`5b309950900da7201c19655889198123e9698cce0dbe8a8d9d7d82d0f2a26d36`、`da452a78b8127d8eb9ddf88276fed3828b1406b0d811036fd758d9ed8805b48d`。
- 按文件职责核对。技术名中的连字符和数字不能证明引用。结果表须有结构、表头和本票归属，完整任务名与独立用途分开判。回执按身份、承担关系和完成事实核查。唯一完整候选只作条件核对，不能补足正式覆盖。用途混合、重复、另有自定义表时不作两路穷尽判断。合法正式表的冲突和缺项独立保留。未新增模板或正式证据标记。
- 首轮专项保留 `r10redSpec`、`r10redSources`、`r10redCases` 的 3、9、3 个失败子例。修正后重点 167 次符合，`r10unit1` 另有 4 个失败子例，测试误把全角冒号分隔的完整任务名列为未知，修正测试分组并保留原例。首轮全量 `r10single.json`（SHA256 `f26ce081eb5308f096c686ecf2c0188f2eb061b400436477952e9b499d1e546a`）仍有 4 处不符。混合用途下列出了回执 PASS，违反原禁词断言。分别复现混合用途、署名引文、候选缺行及空值，`r10redMixed`、`r10redMissing` 另有 4、1 个失败子例。保留断言，修正来源与条件判定，定向复验通过。
- 重跑重点 167 次，再按原顺序单入口核对 1,019 次，均符合。含 852 项原断言与退出码、修订 60 项、对照 51 项及新增 56 次。原 852 项中 89 项有待核提示文案或位置差异，保留前后记录。见 `r10focused2.log`、`r10single2.json`（后者 SHA256 `c8608a3706d0351a0a39d30c7b925831f27a9f0044ce35b9fe4416df1166321d`）。`r10unit2` 的 88 项通过。经发布工具重新生成本票未发布的 1.30.0 minor 尾项，校验 38 项基线。完整回归、双入口与成本另列。

#### 双入口与原始证据

- 在实现 `5bb1ae3eb8080670068bf7d720e11cb58c67053b`，按四个固定 Git 对象和 Summary 映射重核 16 个输入文件。原 38 项发布前缀通过 baseline-ref 校验。工具重新生成未发布的 1.30.0 minor，摘要 `88faa24bfcd1f8169ca32aa5ddf3b8a94bc4f7f756670ab5e18f0cf658427eb6`。首次 --build 已成功，但我在检查入口时少算工具自建的一层 project，脚本退出 1，保留 `r10build.log`。按实际导出目录核实 98 成员中的 6 个变化来源和工具依赖字节相同，隔离 HOME，未安装到项目或改变 pin。
- `r10dual.py`（SHA256 `2b9181c86166748fe135f8e9acc35da4d026429ec8b272c8787c49a69aa6f5e4`）在原回放上只增存合成 Plan 输入。执行平台及隔离导出入口，逐对核对参数、标准输出、错误输出、退出码和输入树未改。1,019 对均一致。原 912 对退出 0、1、2 分别 378、526、8。852 对保持原断言及退出码，其中 89 对原本已报歧义或自定义表，补充原因、位置等，未增待核样本。H01–04 的 66 份输出逐字不变，loc4 逐原行核对 62/62 个单项。N01–16 均符合原判据，含必测三种失败各自阻断。
- 仅指定 17 对由 BLOCK 转 REVIEW。对每对复核三组的 Plan、回执、AC 内容不变，移入正式章的 17 对和另有非标准旁支的 17 对均 BLOCK，移入引用章的 17 对均排除并按未全 done 提示缺结论。新增 56 次各附另一入口对照，46 次 BLOCK、8 次来源 REVIEW、2 次正常，业务分组 AC-2 的任务和方法缺口均定位。核对编号、出处、承担和完成事实，版本提示单独保留。
- `proof11.json`、`proof11-controls.json`、`proof11-probes.json` SHA256 依次为 `1c20e00f4f923de7e2c16e64a26c8fd21e8e1a4e22712cc8f7f5842abc3a25d0`、`eddd2b0bd2ba275f90285666195ff12fc0f82d0f070eee897b2cc2c82dd37cfd`、`3d21d2e684c21ba00fa4f39c70d2ea3aaf39e17b3a31c5ac58a0330505546cea`。合成材料 `proof11-inputs.json` 的 SHA256 为 `738c5dd097c87ac359f2790e9024b6d1a32d827dc1fd991b06cefe66069bebca`，跨轮核对、位置与入口日志 `r10dual.log` 为 `11d4918021417a00b1e5d4a10a4a338c792a48f8fceba37a3d4c4e87f4d94512`。

#### 来源待核的处置和补读

本次补充反证按同一查询计一次，独立版本提示另算。以 Verification 原文摘要及对应 Plan 版本去重，整票与单项并读同一来源。每个不同文件版本各计一次查询，逐原行取标题、表头、候选及共存结果、回执中的任务与 ac 或 start 字段、Plan 任务名、状态和承担关系。保留字符偏移、查询与 case 映射，计全部呈现的非空白 Unicode 字符（含行号及取材标记）。下列统计限本次合成材料的补读，不含测试、评分、审核或维护开销。

| 来源待核 | 提示次数 | 不同来源 | 重复来源次数 | 补读查询 | 呈现字符 |
|---|---:|---:|---:|---:|---:|
| 原 912 中新增 | 60 | 32 | 28 | 35 | 4308 |
| 新增 56 中新增 | 8 | 4 | 4 | 5 | 633 |
| 小计 | 68 | 36 | 32 | 40 | 4941 |
| 原已歧义、但应独立阻断的旁支 17 和共存 4 | 21 | 12 | 9 | 12 | 2103 |
| 实际补读合计 | 89 | 48 | 41 | 52 | 7044 |

- 逐项补读 `r10supplement.txt`，按回查键合并同源范围。新增待核涉及 69 个来源与 AC 组合，另核旁支共存 21 个。48 份 Verification 共用 4 版 Plan。原文字符共 5709，同版本同行同偏移重复 0。补读明细 `r10supplement.json`、`r10supplement.txt` SHA256 为 `84e4a621fdfe63c23f00bef5203c97b77bb6b99732c3e845fc30539a99d5d13b`、`4a772b3390582a452954752c5844153e5e7bf8fa39c89c592bf31d112556b009`。由 `r10cost.py` 提取，`r10break.py` 对照首次歧义分别计数。耗时 2.869 ms 仅为选段，不含阅读。
- v01–03、05–08、27–29 对应 17 对。p1 的 T01 名为 First，独自承担 AC-1，已 done 且回执 PASS。不同名或仅业务父标题不足以认领「部分」，若正式则冲突，若引用则 T02 pending 未触发整票缺失阻断。须查清，不认定通过。p3 的 v30–32 另 6 对 T01 in-progress 仅 start，保留 PENDING。待核行不覆盖 AC-2 的独立承担事实。
- p2 的 v04、09–12、13 至 25 的奇数项对应原采信的 23 对，v43、45、46 及 p4 的 v48 另 8 次。未知父节、无对应完整任务名或「示例」和「示例结果」边界不清，AC-1、AC-2 均不得由此表确认。v14 至 26 的偶数项对应全 done 的 14 对。AC-1 唯一候选若正式则与 T01 完成 PASS 冲突，若引用则缺必需结论，两路均 BLOCK，来源仍待核。AC-2 不由 AC-1 推断。
- v33–42、44、47 有独立正式冲突，AC-1 均按真实正式行与回执阻断。AC-2 按自己的正式行及承担任务核查。上述材料用于检验归属与处置，不证明任何业务现场已完成。

#### 五题测量

按原序实测五题，A 原始命令、引文、位置和停止条件不变。B13 五题逐题对照原文均正确，无必要补读或重试。Q1 为 T06 唯一承担的 AC-17 完成 PASS 与 V2913 部分冲突，Q2 为撤回后 in-progress 仅 start，Q3 有条件通过仍保留首答未达和两次提示。Q4 对照 P35–36、42、52、74–82 的原分组和 V1–596，14 项均安排、9 行非空方法、缺正式结果。Q5 对照 V608–621，6、7、13 后置，保留其余限定及现场未知。

- `B13.json` SHA256 `b4220b60e11f2e285c5f6ba33d784455313e0d1641636fff1449f567de277f88`。命令、输出、退出码及计数与 B12 相同。各题 137、138、90、173、184 字，103.271、101.233、102.754、101.932、97.543 ms。A **1450 / 0 / 15**，B **722 / 0 / 5**，阅读下降 50.2069%，重复量基数为零，降幅不适用。B 检索合计 506.733 ms，回归及对照并行，无外部等待。A 原行核对 4.548 ms，评分 5.416 ms 另列。检索无模型调用，实施与审核的全程非缓存用量、等待和费用归属未知。固定回放仅证明五题的阅读与查询改善，不能据此推断整体耗时、Token 或费用下降。

#### 完整回归与复审准备

- 在上述实现提交实跑 git diff --check（含 ticket_base 和 change_base）、bash -n、ShellCheck、原五模块 140 项、专项 88 项、两种文档检查（217 目录，gap 0）、发布基线及完整 smoke.sh，均通过。discover 970 项 OK，含 88 项专项，不重复累计。隔离入口禁止访问平台检出。附件 `r10full.log` SHA256 `c1dd4bb33fddce021d3b51737ff3821ce5b4d3ecbee2b5cc47959e9944c8b499`。
- 复核 Gitea #474 仍 open、approved，classify --verify 为 projected，未改标签。origin/main 与 change_base 相同，唯一并行 PR #469 仍 open。路线图和 E2E 无本批对应行。固定复审候选前仅追加本票验证记录，重核双范围、合同与原回执。

### T02 第二次合同修订与第十一轮恢复

2026-12-20，按 03 §7 回查负责人直接裁决，以下按时间顺序保留原话。

> 同意以上两步。请由原 Herdr 独立维护会话核查并修复两项收件问题，保留三个原审核任务，恢复后由原 T02 正式收件。同时重新审视 #474 的实现方案，重点考虑如何从根本上解决反复返修的问题，明确具体改动和收敛条件，减少 AI 成本和人工干预。先看方案，暂不启动第十一轮返修和复审。请记得主动汇报并确认送达。

> 同意你的建议。请由原 T02 先完成阶段①的只读判据核对，重点检查现有冻结样本之间是否存在结构上无法区分但要求不同结论的情况，明确哪些可以通过调整实现解决，哪些需要调整合同或引入正式证据标识。先看核对结果和收敛方案，暂不启动第十一轮返修和复审。请记得主动汇报并确认送达。

> 同意这份合同修订讨论稿，允许上述六次冻结查询及八次专项测试内部查询按建议调整为 REVIEW。请正式修订 #474 的 Spec，保留原 Plan 和执行回执，独立核对修订后的合同、反证预期及恢复条件后交我确认，暂不启动第十一轮返修和复审。

> 确认，批准 #474 的 e2137530 版正式 Spec 及上述来源判定解释，保留原 Plan 和执行回执。请由原 T02 按 Max 执行档位恢复实施，先验证反证和结构对照，再进行完整回归及成本验证，全部达标后进行逐票第十一轮和整批第十轮复审。方案 C 提前独立立项，另行准备方案。请记得主动汇报并确认送达。

随本版批准的来源判定解释原话如下。

> 审核范围须能从被检票的材料标题、所属结构或独立说明中核实。仅列出职责分工，或仅以审核轴、工具、审核者名称作前缀，均不构成该材料的独立来源依据。按项目约定标明的审核轮次仍属于有效来源依据。

- **合同核对**。在 `e2137530578f24b350defd9f4c6ce65837f6f986` 仅修订 Spec（SHA256 `fdfcbaaceadcd398acf8d4840019f473dd2b5f37156d5d9bea8256db61b08952`）。Claude Opus 5.5 high 首轮 B1 认为审核范围和署名式标题冲突，建议补写 Spec 后确认。补充核对确认模拟被检票 #57 的 Plan 没有相关安排，不能引用 #474 自身的职责清单证明 #57 的材料来源，降为须记录的解释歧义，保留两份意见。按 03 §7 及模板，代码-N、方案-N 配合材料类型表示审查轮次，名称附数字本身不证明轮次。解释未改任何 AC 或冻结分母。调度附件 `report.md`、`supplement-report.md` SHA256 分别为 `c316fc6811f3499a30931b8e96cc4e1f35ec83d83833f5e9fab715f457889dba`、`56e72c957970a9f323cae27694f768c49a5d8f824e85787e61c1df933b1b2772`，与 `receipt.json`、`matrix.md` 核对。均为静态核对，未验证运行时，不计代码轮次。
- **恢复**。原 T02 在原调度核实直接决定及紧邻确认稿，本轮 gpt-6.3-astra / max。Gitea open、approved，classify --verify 为 projected。原分支、工作树、唯一写者、干净 HEAD、两 BASE 祖先、T01 done 和 T02 in-progress 仅 start 均相符。原 Plan 全文 SHA256 `7ef9b9a27bae42b64aef4779f02420508934e0e2c3762428f778d4e68e502906`，语义 `b4c29bf74c7b566fb4c9a2be42f94d759db3765bb070638c1d2e4d7d0b032c38`。两票开始时的全文摘要各自与 ticket_base 一致。原身份 prepare-ticket --resume 返回 prepared，回执、缓存未变。主线仍为 change_base，#469 仍开放，末项 1.28.0，仅共享前 37 项。本票以主线 38 项（至 1.29.0）为受保护前缀。
- **旧版回放**。在批准提交固定 `r11verify.py`（SHA256 `96a1bc012b2ef8725e5a64cb7c62a38a4308fb63f830a7a78ba5f96dc72fee76`）、`r11edges.py`（SHA256 `93ae6cc499b02a46ea0b0f27bd67093874e679ec088e930c03d5c67cdaaec21a`）。首次两次比对脚本因回执首键不同及临时仓库其他未暂存路径假设而中止，保留 r11prior、r11prior2 日志。修正夹具对比，按值关系规范临时提交号、工作树和受其影响的前票回执文件摘要，167 份带索引材料逐项核对，Plan 逐字比较。其余按原生成定义、参数和断言，786 对未保留完整历史输入快照。
- `r11baseline` 旧版 1,019 条与上次原输出一致（忽略动态快照标识），新判据下六次误阻、六次漏提示。另计 `r11edgesRed.json`，原 82 次观察全部复现，32 次不符（回执 8、业务分组和方法 16、两路 2、结果来源 6）。另 30 次署名专项及 3 次同号对照共 30 次不符。原三份代码审查 FAIL 不追改。

#### 返修、反证及两个入口

- 实现提交 `ccf3aee0f7d3a7e78283669891189add2e79dbfb`。按 tdd 先在公开入口复现。回执、署名、版本三组定向检查分别有 12、40、4 次断言失败。首轮修复通过 91 项专项后，另加改名与验证范围成对对照，整票、单项各复现一次缺必测误报待核。保留 `r11red*` 与 `r11green*` 日志、初版通过的 `r11single*`，再次核对 115 次定向、1,019 次单入口及 92 项专项全部通过，见 `r11checkEdges.log`、`r11confirmed*.json`、`r11module.log`。
- Spec 在正式验收章节保留带业务署名的编号，分开核对明确重复和待核同号。Plan 优先核实正式映射，孤立的署名不使映射失效，署名旁支也不能补独立空方法。结果表只按完整来源字段及所属结构核查，独立正式结论与候选行分别定位。执行回执有自己的身份。完整任务名附普通说明不抵消回执，必测由验证范围、承担项和回执独立核对。
- 四个固定对象的 16 份输入按原摘要复核。用正式工具仅重建本票未发布 1.30.0 minor 尾项，摘要 `20054d12fbfacda0520631d60f0b1a9b7cc4ea38d07aee9d2d370d0ca4971319`。隔离空目录构建，38 个主线版本不变，核对 98 个成员、6 个变化来源与工具依赖，未安装或更改既有 pin。平台和导出入口对同份输入的退出码、标准输出、错误输出逐条一致，执行前后核对输入。详见 `r11usage.log`、`r11build.log`、`r11dual.log`、`r11dualEdge.log`。

| 双入口证据 | 次数 | 退出 0 / 1 / 2 | SHA256 |
|---|---:|---|---|
| `proof12.json` | 912 | 378 / 526 / 8 | `f7db80ff250a70aeb8c500951d8f74720a380331b697b1d93b6512d49362a326` |
| `proof12-controls.json` | 51 | 17 / 34 / 0 | `ff943c4d918a4924a49aa454b7c5cd5a0c1c790fa4c41c67b70d7be561ed7532` |
| `proof12-probes.json` | 56 | 16 / 40 / 0 | `c237664e09f9221359b737b590c9b95c9203b6c9218f27e1e0cf9db4a1066d5f` |
| `r11edgesDual.json` 另计 | 82 + 33 | 34 / 81 / 0 | `fba945ce9c9fcea808217ce22a476c7428bcff4424abd20e383613d37320a4f9` |

- 冻结 1,019 次合计 411 / 600 / 8。H01–04 共 66 次历史输出与旧记录一致，逐项按原合同反查 S、P 和 V，62/62。N01–16 保持原判据。852 条锁定项中 40 条补充候选行、2 条补充验证范围原因。旧版已批准 17 对待核、14 对两路阻断及 51 对结构对照不变。56 次中只改判 probe-16、17、20、21、36、37，另 18、19、22、23、38、39 保留 BLOCK 并定位旁支。其余 1,007 条判据不变。首次跨轮核对错误要求上述六次改判沿用旧分类，在 probe-16 停止。保留 `r11compare.log`，按批准清单核对 refgap → unclear 后 `r11cross.log` 通过，未改实际输出及期望。
- 167 条按 `proof12-inputs.json` 的 95 个摘要核对（动态快照、工作树和初始化回执信息按原夹具对照）。另 786 条历史临时目录没有完整原始字节，只能核对生成依据、断言、参数及原输出。定向检查沿用 `r11edges.py`，双入口脚本另存三文件输入，逐条比对原单入口的索引、标题、查询、预期和实际。O0–27 检出完成冲突及必测失败，O28–55 检出缺任务、缺方法及空方法。O56–71 区分正式、引用、未知来源及版本待核。O60 与 O68 的 Verification 相同，Plan 只改任务名。核对同票、同 AC 承担、两个 done、回执身份、校验范围和命令后，候选「部分」若正式则与 PASS 冲突，若排除则缺必需结论，两路均阻断，另报来源和版本待核。若验证范围变化则说明缺少适用依据。O72–81 仅 O78–79 确属独立引用，排除后缺正式结论。
- 另 33 次仅八次独立署名候选改判待核。八次有正式冲突仍阻断，十二次有后继正式表均按该表核对，两次空方法仍阻断。S19 同号待核不覆盖 S12，加入 S25 真实重复后阻断。分别按普通表、分阶段表和实际 AC 行核实，无待核材料被当成通过。

#### 待核处置及读取量

以下均为反证样本，按来源和影响项回读，不证明业务现场完成。每组按文件内容及位置去重，列实际补读材料与查询。先前已检出的版本提示不当作新增来源。整票与单项、两个入口不重复取同一份原文。

| 补读范围 | 来源提示 | 不同来源 | 重复来源 | 查询 | 非空白字符 |
|---|---:|---:|---:|---:|---:|
| 167 条中沿用上轮范围 | 89 | 48 | 41 | 52 | 7044 |
| 新增署名候选 | 6 | 3 | 3 | 3 | 400 |
| 新增冲突共存旁支 | 6 | 3 | 3 | 3 | 622 |
| 82 次观察，已有加新增 | 10 + 6 | 3 + 3 | 7 + 3 | 5 + 3 | 723 + 386 |
| 33 次专项 | 34 | 16 | 18 | 16 | 3102 |

- 1,019 次中带来源待核的从 171 增至 183，含锁定的 82 次原有提示。另有版本等原因，含任一 REVIEW 的查询前后均为 862。对 167 条补充反证核实 54 份 Verification 和 4 份 Plan，共 58 次、8,066 字，其中原文 6,563 字，原文重复 0。见 `r11supplement.json`、`r11supplement.txt`、`r11break.log`。与上轮同文的 89 次核对 p1–4 和原处置。新 v43、45、49 没有独立来源依据，V17、18 不采信。v44、46、50 有正式 V16 与回执 V9 冲突，保留阻断并报告 V18、20 和相应候选行。AC-2 单独核实。
- 另计定向 `r11side.json`、`r11side.txt`。24 次、4,211 字，原文 3,548 字，原文重复 0。V3–8 对照 P1、2，只有确认两路都成立时才能阻断。P9、15 不能以署名表补 P50。V10–14、16–22 核对候选与独立正式表，S23、24 区分可能重复和真实重复。索引 97 的空方法样本还有上一组的分阶段旁支及正式表，同次报告两类来源，后者已按同源核对。两类样本统计分开，原始提示、失败及抽取记录均保留。
- 冻结 A 原命令及评分口径不变，**1450 / 0 / 15**。B14 按原题序 **722 / 0 / 5**，非空白字符下降 50.2069%，重复量分母为零，降幅不适用。逐题 137、138、90、173、184 字，均一次查询，无补查或重试。实测合计 522.725 ms，评分脚本 5.644 ms。命令、输出、计数与 B13 相同，`B14.json` SHA256 `b586453665e6101bdeabc904633d740afd9d0fb9c2330c942b5c98ded5bdc632`。
- 五题本地核对 5/5。Q1 见 P47、103 和 V1261/1329、2913，唯一承担的 T06 完成 PASS 与正式部分冲突。Q2 撤回后 V1261–1323 仅 start，P47 进行中。Q3 V2956 仅有条件通过，首答未达，两次同题提示后补齐。Q4 P35–36、42、52 及 P74–82 九行原分组覆盖 14 项，V1–596 无正式结论。Q5 V608–621 中 6、7、13 后置待核，其余保留各项限定，不能判现场。五题之外的反证补读和评分另列，未另开盲测。模型非缓存量、总费用和各角色外部等待不能完整归属，不据此推算降幅。

#### 完整回归与送审条件

- 在该实现提交跑完 Plan 所列 git diff --check（含 ticket_base 与 change_base）、bash -n、ShellCheck、旧五模块 140 项、新模块 92 项、默认及 --porcelain 文档检查（217 目录，gap 0）、发布基线及完整 smoke.sh，均通过。discover 974 项含上述 92 项，不重复累计。隔离入口禁止读取平台检出。附件 `r11full.log` SHA256 `8a8dbc6145c425f6b5cfcaa90ad26cb0e68fce50e106bf045936c00b6c4958e9`。
- broker 复核 #474 open、approved，判级 projected，主线仍为 change_base，#469 仍为唯一开放 PR，未合入。路线图及 E2E 无本批对应行。保留原 Plan、T01 done 和 T02 start。本轮只在验证完成后追加本票验证记录，送审前重核合同、回执、范围与发布基线。

### T02 第十二轮结构性返修与复验

#### 交接和恢复依据

2026-12-20 负责人先限定旧登记收件范围，原话如下。

> 同意先执行第一步。请由原 Herdr 独立维护会话核查并修复三项旧登记收件兼容问题，保留三个原审核任务及历史。工具恢复后由原 T02 正式收件，结合实际缺陷给出下一轮处理建议，暂不启动第十二轮返修和复审。请记得主动汇报并确认送达。

共用工具 2.0 的旧登记兼容层 1.1-L.1 恢复后，原发起方沿用三项原任务分别收件一次。固定 `6d7ca7fbacad02f0bafc26ddd57a96a106b8a9ac` 的逐票代码-11 两轴及整批代码-10 均正式 FAIL。已核实三份原文与预核及原生答复一致，保留三项登记和全部历史。原调度核收后，负责人再次决定如下。

> 同意你的建议。请由原 T02 按 Max 执行档位和原合同进行结构性返修，先验证成对反证和跨文档来源识别，再进行完整回归及成本验证，全部达标后沿用现有三个审核任务进行逐票第十二轮和整批第十一轮复审。严格遵守上述停止条件，验收标准不变。请记得主动汇报并确认送达。

原 T02 仍为唯一写者，实际 gpt-6.3-astra / max。复核原批准和 e2137530 的来源解释、分支、owner、停写干净 HEAD、两 BASE、主线与并行前缀，#474 open、approved。沙箱内首次恢复因 broker 传输受限未取得回执。用受控通道由本人 `--resume` 返回 prepared，与前轮 restore 一致。首次比对误取整个外层对象，改为核对原 restore，不重复恢复。回执附件 `r12resumeBroker.json` SHA256 `a37a7ec4d5b663c5bca7b8c575a4edceea471371e39079f815b497b046084dd8`。原合同、语义、T01 done、T02 start 和执行缓存不变。未改真实完成守卫、治理文件和已发布版本，正式证据标识另案。

#### 原版回放、反证与结构对照

- 改动前固定输入、范围、正负断言及原行。附件 `r12pairs-frozen.json` SHA256 `a948d47771c62d2281affa8487386d009e5596dcf4a17d19297c041b6852fbf4`。上轮 60 + 5 次观察按保存输入回放，排除临时仓 HEAD 后与旧输出相同。观察只证明旧版行为。另加 164 次对照。旧版 229 次中 120 次不符，其中 74 次退出码有误，46 次退出码相同但证据、定位或提示不符。原记录 `r12before.json` SHA256 `1104945713f73d4157723d90cefa794df8754cf3265134836152cda3f674adcb`。
- 实现 `880aff16b128f26bc6e2a620cc1d10697248a435`。从同一标题及其父级提取材料和轮次，区分任务全名与独立说明，按 Spec、Plan、结果与回执各自规则使用。先隔离明确引用和不明回执，再对本票块严格解析，不用首块或同文去重授信。保留真正重复保护及一条可定位的阻断摘要。未加入署名名单。
- 回执副本、轮次穿插、长摘要和同源待核均先用测试复现失败。首次专项跑 95 项有两个子例遗漏同一待核来源内的可能冲突，修正后新测试又误把 AC-2 的提示归给 AC-1，改为按任务和条数核实。最终仍只提示可能冲突，不采信待核完成。原失败、重验保留在 `r12red*`、`r12module.log`、`r12greenUncertain.log` 和 `r12recheckUncertain.log`。
- 先通过 229 次、82 + 33 次、修订判据与原冻结集的定向核对及专项测试，再跑完整回归。成对查询覆盖整票 112 次、AC-1 92 次、AC-2 10 次、AC-3 15 次。源码和隔离导出各自核实退出码、标准输出与错误输出，逐对一致，退出 0 / 1 / 2 各 85 / 130 / 14 次。附件 `r12dualPairs.json` SHA256 `875cf98423add0891d60580e876f77e6b7b871a587e232e33d7ace42879f91ae`。
- 无副本与前后插入均保留正式 V9、V16 冲突或必测失败，待核另指标题及块。换序后核实新行号。仅剩署名回执不认领完成。真实重复维持歧义，正常和进行中不误阻。独立轮次与署名换序不改变引文归属，S15 引文不作新 AC，单查不存在的 AC-3 返回 2。P35 引文下的 P41 不能补正式方法，保留缺表提示。独立正式表、空方法、同名业务与缺结论分别核对。按 AC 实测，不以汇总退出码代替。
- 原 912 + 51 + 56 次全部按 e2137530 和已批解释逐项比对。输出除夹具动态标识外与上版一致，退出 0 / 1 / 2 各 411 / 600 / 8 次。H01–04 历史 66 次、62 项位置，N01–16，852 锁定项、17 对待核、14 对两路阻断、51 对结构对照及 56 次中的六次改判与六次共存均沿用原预期。另 82 次观察、33 次专项沿用上轮裁决。原 786 条历史临时目录无完整原始字节的限制不变。附件 `proof13` 系列、`r12edgesDual.json` 及 `r12cross.log`。

#### 读取及补证

- A 固定 **1450 / 0 / 15**。B15 依次 137、138、90、173、184 字，每题一次，无重试或补查，共 **722 / 0 / 5**，阅读量下降 50.2069%，重复量分母为零。五题本地复核 5/5。Q1 仍为 T06 已完成与 V2913 部分冲突，Q2 撤回后仅 start，Q3 V2956 条件及两次提示，Q4 P74–82 九组原映射与 V1–596 缺正式结果，Q5 V608–621 的 6、7、13 后置限制。命令及证据与 B14 逐题相同。实测 B15 合计 521.371 ms，评分 A、B 各 5.311、5.337 ms。附件 `B15.json` SHA256 `96a51bf3c5487c176bf90cd31d2c3607f521b27a40e98ea97b18a21638fa7b6c`。固定回放，未另开盲测。
- 原 1,019 次中含 REVIEW 的 862 次、含来源待核的 183 次不变。167 条补充反证的 101 次提示仍对应 54 份来源，重复 47 次，连同 4 份 Plan 共 58 查、8,066 字。82 + 33 次中 50 次提示对应 22 份来源，重复 28 次，连同 Plan 共 24 查、4,211 字。摘录与前轮逐字相同，复用相同来源、判据、影响项和处置。两组按各自文件位置去重，原文重复各 0。附件 `r12supplement`、`r12side`。
- 另计 229 次对照，含 REVIEW 前后均 214 次。回执范围、结果来源、重复块、引用区编号和缺映射等提示按查询分组，124 次变 82 次。沿用同类 32 次，20 次从整份歧义改为旁支回执待核，另 30 次恢复提示（映射 16、引用区编号 10、回执 4）。合计 48 份来源，重复 34 次。按摘要回查原行和 AC，连同两份 Plan 共 50 查、10,365 字，原文字段 8,969 字、组内原文重复 0。摘录编号 V21–30 核对旁支与正式块各自任务、结论及必测，V31–32 区分署名和轮次，S33–49 与 P34–50 核对引文及缺方法，真实重复不择一。见 `r12paircost.json` 及同名摘录。
- 适用版本未定仍 54 次。一般版本提示随正式回执恢复新增 46 次，仅不明副本时少 4 次。另核 23 份版本字段，整票和单项重复来源 23 次。字段等同性摘要 23 查、730 字，加一次前置摘看 222 字，共 24 查、952 字，重访一份。只核夹具内版本字段，不代替真实版本证明。见 `r12pairversion.log`。以上按组单列，不跨组累加成五题成本。各方外部等待、非缓存输入和费用不能可靠归属，未推算整体节省。

#### 完整回归与候选范围

- 按 Plan 在实现提交通过 git diff --check（两 BASE 及工作区）、bash -n、ShellCheck、旧五模块 140 项、诊断 96 项、文档双模式（217 目录，gap 0）、发布基线与完整 smoke。discover 共 978 项，含诊断 96 项，不重复累计。附件 `r12full.log` SHA256 `584948cfc4bba9ac3c014e56445e1a56e29933041813342a5c405c2dd143b670`。
- 主线仍为 change_base，#469 未合入。只刷新未发布 1.30.0 minor，38 项历史前缀保持。98 个成员，6 个变化来源及工具依赖逐字核对。隔离导出摘要 `sha256:9d3cd10bb1b1b51ae9108517f640bc6f2187d4f77ddcd1253036d5cfbbff3f15`。完整审核仍待同一固定候选独立核实，后置事项均保留。

### T02 第十三轮结构性返修与复验

#### 交接和恢复依据

2026-12-21 负责人先限定额度自动续行后的收件范围，原话如下。

> 同意你的建议。请由原 Herdr 独立维护会话修复此次额度恢复后自动续行的兼容问题，保留三个原审核任务及历史。工具恢复后由原 T02 正式收件，结合两项新发现给出下一步处理建议。先看结果，暂不启动第十三轮返修和复审。请记得主动汇报并确认送达。

在 `3c1e8dfb952c71705a677b4c3ccff739a705d4b9` 上三份请求各遭遇一次 429，额度重置后系统各续行一次，每项一份完成答复。共用工具 2.0 旧登记兼容层 1.1-L.2 恢复后，原发起方在三项原任务各收取一次，核对原生答复、回执与预核一致。逐票代码-12 Standards PASS、Spec FAIL，整批代码-11 FAIL。原调度核收后，负责人决定如下。

> 同意你的建议。请由原 T02 按 Max 执行档位和原合同进行结构性返修，先验证最小成对反证，再进行完整回归及成本验证，全部达标后沿用现有三个审核任务进行逐票第十三轮和整批第十二轮复审。严格遵守上述停止条件，验收标准不变。请记得主动汇报并确认送达。

原 T02 唯一写者，gpt-6.3-astra / max。已对照原授权、e2137530 批准的 Spec 和配套解释，确认分支、owner、干净停写点、主线及并行变动、两 BASE 和 approved。本人 `--resume` 成功，附件 `r13resumeBroker.json` SHA256 `a37a7ec4d5b663c5bca7b8c575a4edceea471371e39079f815b497b046084dd8` 与上轮一致。原 Plan、语义、T01 done、T02 start 和缓存不变。真实完成守卫及治理未改，正式证据标识留另案。

#### 最小成对反证

- 先固定 46 组整票和配对单查（AC-1、2、3 分别 20、20、6 次），输入、预期及原行见 `r13pairs-frozen.json`，SHA256 `8f6dd7cea85d1b843c201eb984f77c4b3171c5e8ae0022e21f8010a22eeac9a0`。原版 92 次中 60 次不符，30 次退出码有误，另 30 次同码但定位、依据或提示不符。保留 `r13before.json` SHA256 `b4fc63ae6b9a2ed70fd0918cfec7f396c5ed4d9e3def5af618f18e546a2d5eba`，两组单测先复现 16、6 处失败再分别转绿，见 `r13redScope`、`r13redFields` 及对应 green 日志。
- 实现 `e6fd1b6d0a585bd9087ba03c44f7cdc6a3057311`。每条祖先路径单独保存完整轮次字段，先匹配任务全名，另读独立说明。任务身份不清除上级轮次，离开分支不沿用。按字段边界核实审核轮次，业务修饰语不单独授予审核范围。Spec、Plan、结果和回执按各自职责使用同一来源事实，未增加署名清单或改待核规则。
- 第 5 轮复审与甲组审核原文之间插入 T01 同名任务，旧版仅报待核，修正后和直接相邻一致。全 done 排除 V13、17 后，V1–20 缺正式结论，整票和 AC-1 均 BLOCK、退出 1。移除轮次或移到旁支时仅提示来源待核。另查代码轮次、独立说明、正式表与副本共存。V9 与 V16 的完成冲突、V9 必测失败仍阻断，进行中仅 start 保留 PENDING，真实重复不择一。
- “保存审核原文（本次新增）”“首次导出审核原文”下正式 AC-2 缺任务和方法。原整票退出 0、单查退出 2，现均定位 S14 两处缺项、退出 1。Plan 同类标题下 P42 空方法仍阻断。Verification 仅有候选表时按 V11、13 和候选 V17–18 待核，不采信为正式，也不按明确引用排除。独立轮次下的引文仍排除。
- 通过 92 次后核对前轮 229 次、82 + 33 次、原 912 + 51 + 56 次及专项模块，再做完整回归。平台及隔离导出各 1,455 次，退出码及标准输出、错误输出逐项一致。本轮 92 次退出 0 / 1 / 2 各 44 / 42 / 6 次，`r13dualPairs.json` SHA256 `ec471262749bfd90be731e31a0321a86444bc770fe6c3190c1a61cc172ffdfc7`。原 229 次各 85 / 130 / 14 次，1,019 次各 411 / 600 / 8 次。既有各组与上轮对照只忽略夹具动态版本。H01–04 历史 66 次和 62 项定位、N01–16、852 锁定项、17 对待核、14 对两路证明、51 对结构对照及新增 56 次均按已批判据。原 786 条旧临时目录字节不全的限制保留。见 `proof14` 系列、`r13priorDual.json`、`r13edgesDual.json`、`r13cross.log`。

#### 读取及补证

- 逐题按冻结原文核对，A **1450 / 0 / 15** 不变。B16 五题每题一查，分别 137、138、90、173、184 个非空白字符，共 **722 / 0 / 5**，阅读量下降 50.2069%，重复量分母为零。Q1 T06 done 与 V2913 部分冲突，Q2 撤回后仅 start，Q3 V2956 条件及两次提示，Q4 P74–82 九组映射与 V1–596 缺正式结论，Q5 V608–621 中 6、7、13 后置。命令、退出码、输出及依据与 B15 相同，本地固定回放 5/5，无重试、补查或新盲测。实测 B16 499.195 ms，A、B 评分各 4.794、5.007 ms。附件 `B16.json` SHA256 `9a7457b2af94de7f6f925bc13b4655b60efcbe630d8ba6bfd561de92e132efa9`。
- 原 1,019 次中 REVIEW 862 次，来源待核 183 次。167 条补充反证仍有 101 次提示、54 份来源，含 Plan 共 58 查、8,066 字。82 + 33 次仍有 50 次提示、22 份来源，共 24 查、4,211 字。原 229 次中 REVIEW 214 次，82 次提示、48 份来源，共 50 查、10,365 字。上轮新增的版本核对不重复算入本轮。前两组摘录逐字一致，第三组因沿用项归类顺序变化，按来源内容、回查位置和影响项复核相同。附件 `r13supplement`、`r13side`、`r13priorcost`。
- 新 92 次含 REVIEW 前后均 78 次，版本提示 76 次，其中适用版本未定 16 次。按结果、回执、重复、引用区编号及方法提示合并，65 次变为 20 次，沿用 16 次，新增 4 次对应上述两份业务标题结果区，单列 2 查、370 字。总计 13 份来源、重复 7 次，含一份 Plan 共 14 查、2,143 字，其中原文 1,831 字。见 `r13paircost.json` 及同名摘录。各组按来源去重后原文重复为 0，补证与五题分列。字符数不能折算整体 token 或费用。

#### 完整回归与候选范围

- 实现提交上按 Plan 核对两 BASE 和工作区 diff、bash -n、ShellCheck、原五模块 140 项、诊断 98 项、文档双模式（217 目录，gap 0）、发布基线及完整 smoke。discover 共 980 项，含诊断 98 项，不重复累计。附件 `r13full.log` SHA256 `8a3ddf821039b551b78d174f039b8259a2f71b94cf1187da062b1e154e7331f4`。
- 主线仍在 change_base，#469 未合入。未发布 1.30.0 minor 更新摘要，38 项前缀不变，98 个成员中 6 个变更来源及适用依赖逐字核实。隔离导出摘要 `sha256:3c10a391e3c84637d7db77d09afb0dfb3216063fddaf3f3a27880ea1fbbb63f3`。逐票代码-13、整批代码-12 及后置义务待相应时点。

### T02 第十四轮结构性返修与复验

#### 交接和恢复依据

2026-12-21 负责人先限定两项收件，原话如下。

> 同意你的建议。请由原 Herdr 独立维护会话核查并修复此次两项收件问题，保留三个原审核任务及历史。工具恢复后由原 T02 仅对尚未收件的两份报告正式收件，结合完整审核结果给出下一步处理建议。先看结果，暂不启动第十四轮返修和复审。请记得主动汇报并确认送达。

共用工具 2.0 旧登记兼容层 1.1-L.3 恢复后，原发起方各收一次 Spec 和整批，未重收 Standards。核对原生答复、正式报告与预核一致，逐票代码-13 两轴 FAIL，整批代码-12 PASS。Standards 和整批在答复后发生空闲压缩，旧登记限核实已有报告。原调度核收后，负责人决定如下。

> 同意方案 B。请由原 T02 按 Max 执行档位和原合同进行结构性返修，先核对判据、复现两项必修并验证最小成对反证，再进行完整回归及成本验证。全部达标后按上述审核会话处置方案进行逐票第十四轮和整批第十三轮复审，保留原审核历史。严格遵守停止条件，验收标准不变。请记得主动汇报并确认送达。

原 T02 唯一写者，gpt-6.3-astra / max。核对原通信授权、批准的 e2137530 Spec 和解释、原 Plan、owner、两 BASE、干净 `7fd656736b3459cd008fd37e6064ad1c0d06155e`、approved、主线及并行状态。首次未向守卫提供会话身份，拒绝恢复。核实当前会话与原 owner 一致后以原身份 `--resume` 通过，`r14resumeBroker.json` SHA256 `a37a7ec4d5b663c5bca7b8c575a4edceea471371e39079f815b497b046084dd8`。语义、回执和缓存未改，T01 done，T02 in-progress 仅 start。治理、真实完成守卫和正式标识均未改。

#### 判据、复现与结构对照

- 先核对现有判据。“第 5 轮 甲组 审核原文”有已批正例。“第二轮 保存审核原文”在整批原件中为建议，未要求仅凭词义反向判定。两者有独立编号及材料组合时均排除引文。另有完整任务身份并与 Plan 全名相符时均识别任务结果，V17 部分与 V10 PASS 的冲突均阻断。保留无独立说明时无法识别作者意图的限制。
- 固定 92 组整票及配对单查，AC-1、2、3 分别 44、41、7 次，含定向 160 次及预留 24 次。`r14pairs-frozen.json` SHA256 `212f3d81d158d1b167f69651aa4f3c23d88bd0391acb0a34e102b3864eba641f`。原版定向 160 次中 74 次不符，54 次错码，20 次同码但定位、提示或依据错误。`r14before.json` SHA256 `8078ebf4948e7031e5c23a714220233c22b2d7041054dd67d10f9f3b739d5910`。预留组未在原版试跑。
- 已实测 M1“保存 本次审核 原文”和 Spec“保存审核原文（本轮 新增）”“本轮 导出审核原文”及去空格对照。旧版误排时整票退出 0、AC-2 退出 2。修正后均定位 S14 缺任务和方法，P42 空方法也从 0 改为 1。唯一候选表从误报缺结论改为提示来源 V11、表 V13、候选 V17–18 和受影响 AC，退出 0，不采信 PASS。与正式表共存时保留 V16 和 V9 的完成冲突、必测 FAIL 或仅 start 的 PENDING。真实重复回执仍报歧义。
- 实现 `d2581f4528ea3a601dd07b633b563fd5e0f0ee2f`。完整材料名称只说明本材料用途。只有完整独立的编号轮次字段才能向同一路径下级传递，保留任务绑定和旁支隔离。业务修饰语及普通括注不提供轮次。未增加署名或动词词表。首次单测 18 处失败。调整后定向仍有 6 次同码位置错误，另以单测复现定位和多段署名空白共 5 处。修正结果来源定位，不改变回执定位规则。见 `r14red.log`、`r14targeted.json`、`r14redLocation.log`。定向、预留再核均通过，后核原 1,455 次及专项。
- 固定实现与隔离导出各 1,639 次，标准输出、错误输出和退出码逐项相同。新 184 次退出 0 / 1 / 2 分别 75 / 102 / 7 次，`r14dualPairs.json` SHA256 `640fa97c31aae1c53ad4588cf7cfa18f1ae0da0522cfa1eab91941f15be9d95e`。原 92、229、82 + 33 和 912 + 51 + 56 次与前轮逐项一致，只忽略夹具生成的动态版本。后 1,019 次各 411 / 600 / 8 次。H01–04 真实输出 66 次、定位 62/62、N01–16、852 锁定项、17 对及结构对照、14 对两路证明、56 次及专项均保持原判据。原 786 条临时输入字节不全的限制保留。见 `proof15` 系列及 `r14crossFinal.log`。

#### 读取及补证

- 冻结五题按原题序、引文和评分键核实。A **1450 / 0 / 15**，B17 各 137、138、90、173、184 字，合计 **722 / 0 / 5**，阅读量下降 50.2069%，重复量分母为零。Q1 V2913 部分与 V1261/1329 PASS 冲突，Q2 P47 进行中、V1261–1323 仅 start，Q3 V2956 有条件通过且需两次提示，Q4 P74–82 九组覆盖 14 项、V1–596 缺正式结论，Q5 V608–621 的 6、7、13 保留后置。固定回放 5/5，未重试或补查，未做新盲测。B17 合计 534.255 ms，A、B 评分 4.703、5.420 ms。与 B16 除版本与计时外相同。`B17.json` SHA256 `562aa4cae3bcde76d59ee9d6b91aa38561c355c7006e3b69cf4c997ed22d4cb1`。
- 定向 160 次含 REVIEW 仍为 140 次，版本提示仍 138 次，适用版本未定仍 58 次。合并来源、重复、引用区编号及方法提示后由 60 变为 70 次。沿用 32 次，消除 12 次引用区编号和 16 次方法歧义误报，新增 38 次结果来源提示，涉及 19 份材料。按原行核对后，业务标题下的孤表仅作候选，旁支不改变正式表、回执冲突、必测或进行中结论，移至旁支的轮次不能证明出处。未新增待核类别。预留 24 次另有 REVIEW 21 次、来源等提示 9 次。
- 新组按来源去重。沿用、新增和预留各补读 20 / 20 / 5 查、3,654 / 4,304 / 929 字。79 次提示中有 43 份来源、36 次重复，含关联 Plan 共 45 查、8,887 字，原文 7,739 字、组内重复 0。见 `r14paircost.json` 及同名摘录。先前四组按原始断言、位置及摘录复核，167 条补充反证、82 + 33、229、92 次依次 58 / 24 / 50 / 14 查，8,066 / 4,211 / 10,365 / 2,143 字。跨组按文件摘要、行和字符位置另算，五组计 191 份摘录、33,672 字，180 份不同文件内容，跨组重复 11 份、1,798 个原文字位。见 `r14combinedCost.log`。这些为专项补证，单列于五题之外，不能据此推断总 token 或费用。

#### 完整回归与候选范围

- 实现提交上核实两 BASE 和工作区 diff、bash -n、ShellCheck、原五模块 140 项、诊断 100 项、文档双模式（217 目录，gap 0）、发布基线及完整 smoke。discover 982 项通过，已含诊断 100 项。既有 test_host_access_complete_reads.py 第 215 行转义警告仍在。附件 `r14full.log` SHA256 `896038d03996361dd3f52ef9f9fa66cfd25b11e1cc627a9089643a20118f8735`。
- 主线仍在 change_base，#469 未合入。仅刷新未发布 1.30.0 minor 的诊断成员与整包摘要。已核 38 项前缀、98 个成员、6 个变更来源及适用依赖。隔离导出摘要 `sha256:738b6c43501364e92ef9f10a8cd228fb558fe0447ccd99980afea066c1bc188b`。逐票代码-14、整批代码-13 与后置义务待相应时点。

### T02 第十五轮 N1 定向返修与复验

#### 裁决与边界

逐票代码-14、整批代码-13 固定在 `571094308a27730e2f55eed8095768c3a4479f44`。以下两次决定只恢复正常回收、原定独立审核和旧 Spec 收件。

> 同意以上三步一并执行。请由原 Herdr 独立维护会话核查并修复旧登记正常退出后的兼容问题，保留全部审核历史。工具恢复后由原 T02 按 Max 执行档位继续完成正常回收，并按原批准方案对同一候选 57109430 进行逐票第十四轮和整批第十三轮独立复审。严格遵守停止条件，验收标准不变。请记得主动汇报并确认送达。

> 同意以上三步。请由原 Herdr 独立维护会话核查并修复此次旧 Spec 收件兼容问题，保留全部审核历史。工具恢复后由原 T02 仅收取待收的 Spec，结合正式审核结果评估 N1，给出下一步处理建议。先看结果，暂不启动第十五轮返修和复审。请记得主动汇报并确认送达。

两项 PASS，逐票 Spec 的 N1 维持阻断。负责人随后对 N1 定向处理建议作出决定。

> 按你的建议，下一步

对应四步为先固定编号位置、空白、中点、层级和业务反证，仅以已有编号、范围、动作修正完整轮次，定向通过后保留原 1,019 次、双入口、完整回归及五题 5/5 和 725/0/15，全部通过才正常回收禁续派旧 Spec、用新任务复审，其余角色照现行规则处置。本次只含逐票代码-15、整批代码-14 各一次。需猜测标题意图、改变合同、降低判据或触发原有停止条件即停交。同一执行者 gpt-6.3-astra / max 在原起点通过 `--resume`。Spec e2137530 及解释、Plan、两 BASE、T01 done、T02 原 start 与缓存不变。

#### 原版失败和修正

- 126 组整票与单项，AC-1、2、3 各 68、34、24 次。先冻结定向 234 次，另留 18 次组合未在原版运行。首次 116 次不符，其中 Sboth 的 5 组过度要求整票明细。依汇总约定，整票核两项齐全，单项核 S12、P15、P22、P40、V16。仅修正这五组的观察断言，输入、退出码和禁止项未改。保留 `r15pairs-frozen.json` 和 `r15before.json`。复冻 `r15proof-frozen.json` SHA256 `aa1ad7a0ee69ca5c9a648de116f4eb0465280373ee5dd62ad9a5e4dff3131144`，原版复现 `r15baseline.json` SHA256 `06e45035f8e7d687ec28e89f139cd66b7ee728f43b2e80ca024c3bd96be0eeeb`，114 次不符，48 次错码，66 次同码但依据、定位或提示有误。
- “代码-2 交叉审查”和“第 5 轮 交叉审查”下的署名引文与中点、前后次序、父子、同名任务及旁支分别对照。N1-S 旧版把 S16 误作正式 AC-3，整票和单查均退出 1，修正后整票只提示引用区编号，退出 0，单查无此项退出 2。N1-P 唯一引用表从误供方法改为方法表待核，仍退出 0。引文 P43 空方法不再阻断，旁边正式 P49 空方法仍退出 1。全 done 且只有引用表时由 0 改为 1，普通、分阶段表分别定位 V1–19、V1–18 缺正式结论。
- 引用副本单独出现只报 V10 范围待核。与正式回执共存仍报 V16 部分与 V9/9 PASS 冲突。另核 V9 必测失败、仅 start、正式成功、真实重复及“第 5 轮 新增”等业务对照。实现 `7c123005937e5fb43c2eb24c142d6a58bef57d06` 仅修正完整编号与已有范围、审核动作的组合和字段注释，保留整字段匹配。未补署名或动词词表，未扩大 REVIEW，未改完成守卫。单测先复现 12 处失败再通过。定向 234 和预留 18 次全部符合后再核原有样本。
- 固定源码与隔离导出各 1,891 次，退出码、标准输出与错误输出逐项相同。252 次退出 0 / 1 / 2 为 117 / 118 / 17 次，`r15dualPairs.json` SHA256 `d3be0a665f56e6dfbedb0672b24e682b6e959f2e2398ee9d535f2632db581a2e`。原 1,639 次（912 + 51 + 56、82 + 33、229、92、184）对上轮仅忽略夹具动态版本。冻结 1,019 次为 411 / 600 / 8，852 项锁定、17 对和 51 对照、14 对两路证明、56 次及专项判据不变。H01–04 实际 66 次、原行 62/62、N01–16 通过。保留旧 786 条临时输入字节不全的限制。见 `proof16` 系列、`r15crossFinal.log`。另将 V14 “Acceptance criteria 结果”换作原报告的“验收结果”，两种轮次的整票、单项共 4 次，原版导出均 0，修复版两入口均 1，定位不变。见 `r15title.json`。

#### 读取与补证

- 冻结五题按原题序逐项核原文和评分键，5/5，无补查或重试，未做新盲测。A 为 **1450 / 0 / 15**，B18 为 137、138、90、173、184 字，合计 **722 / 0 / 5**，阅读量下降 50.2069%，重复量分母为零。Q1 V2913 与 V1261/1329 冲突，Q2 P47 进行中、V1261–1323 仅 start，Q3 V2956 有条件通过且需两次提示，Q4 P74–82 九组覆盖 14 项、V1–596 缺正式结论，Q5 V608–621 的 6、7、13 保留后置。B18 合计 534.278 ms，A、B 评分 5.903、5.190 ms。除版本和计时外与 B17 一致。`B18.json` SHA256 `9d41a5121bebc3458b057975e16241a70e078bb7f455d564edfe7fe3f531f689`。
- 234 次中含 REVIEW 的仍为 213 次，版本提示仍 201 次，适用版本未定仍 66 次。来源、重复、引用区编号及方法相关提示从 112 次降至 79 次。沿用 46 次，消除结果来源 36 次、回执范围 24 次及旁支方法 6 次。新增 9 次 S16 或 S17 引用区 AC-3 提示和 24 次 AC-1、2 方法表提示。回读确认本票任务只承担 AC-1、2，引文不给任务增加义务，也不提供正式方法。预留 18 次另有 REVIEW 15 次，来源等提示 8 次。
- 87 次提示涉及 52 份来源、35 次重复。含关联 Plan，沿用、新增和预留分别补读 27 / 21 / 5 查，5,441 / 4,182 / 929 字。合计 53 查、10,552 字，原文 8,872 字、组内重复 0。先前五组按原断言、原行与摘录核对，补读量不变。六组合计 244 份摘录、44,224 字，按文件摘要、行和偏移核得 231 份不同内容、跨组重复 13 份和 2,273 个原文字位，原文去重后 35,249 字。见 `r15paircost.json`、同名摘录与 `r15combinedCost.log`。专项补证单列于五题之外，不能据此推算总 token 或费用。

#### 完整回归与候选范围

- 在实现提交上检查工作区与两 BASE 的 diff、bash -n、ShellCheck、原五模块 140 项、诊断 100 项、文档双模式（217 目录，gap 0）、发布基线和完整 smoke。discover 982 项通过，已含诊断 100 项。test_host_access_complete_reads.py 第 215 行的既有转义警告仍在。附件 `r15full.log` SHA256 `8b70cf50d8a1125fa51f79add7ea2e57ea8587febb32b505deb45875a8193645`。
- 主线仍在 change_base，#469 未合入。仅刷新未发布 1.30.0 的诊断成员和整包摘要。已核 38 项前缀、98 个成员、6 个变更来源及适用依赖。隔离导出摘要 `sha256:1729d5b291b626990e862b83f598cbb663a62c7c46b982199d6f78c03c7a94dc`。待独立复审和后置义务。

### T02 第十六轮 AC-8 定位与验证

2026-12-22，负责人要求按 Herdr 2.1 重新独立审核，旧审核资料保留，不用于本次判断。逐票代码-15、整批代码-14 均以 `a506ea756466ddaa67a10859fa272d2682163e79` 为终点，审核包 `bf4665aeae31d9df91b22b9d98d6ab468590c994ea9f23657929932865a36fb2`。本轮裁决原话如下。

> 同意以上三步一并执行。请由原 Herdr 独立维护会话核查并修复 2.1 的附件收件问题，保留安全校验和审核历史。工具恢复后由原 T02 按 Max 执行档位收取规范审核报告，结合完整审核结果集中修复 AC-8，先验证定位准确性和五题成本，达标后进行完整回归及独立复审。严格遵守停止条件，验收标准不变。请记得主动汇报并确认送达。

- 原执行者 Codex `gpt-6.3-astra` / `max`，平台与 Matt 适配、implement、issue-session-flow、tdd、Herdr 2.1。复核本地与 Gitea approved、Spec e2137530 和批准的来源解释、Plan、owner、原始回执、两 BASE 及前缀。受限环境首次未连通 broker，原身份在获准环境 `prepare-ticket 474 T02 --provider codex --resume` 返回 prepared。T01 done，T02 in-progress，保留原 start。主线仍为 change_base，#469 开放，头为 `59e5ccecf44d73385b1eac72551316ea8a228c39`，交集仅 usage/bundle.json。
- 独立核实 Spec H1。原版 H02 整票只列「REVIEW 版本 观察?」。另示的 T06 start 不能用于定位其他任务。五题重放仍为 722 / 0 / 5，AC-8 未达。见 `HR23baseline.json`。不使用未核实的规范审核判断放行。
- 实现 `a2627c90374c9ce57a4ba6503545ef5fe85d8ced`。整票核所有有效条目时，版本待核指向回执 `tickets` 键。单项和部分适用时取实际承担者的回执键，已有适用版本提示的不重列。观察待核指向 Plan 相应验证字段，与方法表位置分开。密集表中限定提示与逐行结论共用区间。位置不确定时给实际检查范围，不编造具体行。回执重复给围栏行号，不能安全引用的结论不得用证据文字代替。
- 首测 `red.log` 复现仅 start、完成及全无标识的定位缺口，`red2.log` 复现密集表限定和缺区无定位。`safety1.log` 还发现受限结论可能只剩正面证据。修正后 `targeted2.log` 的 16 项通过，含部分无标识、选择隔离、真实冲突、重复回执、豁免和长表。新增 5 个公开入口测试。以上本轮工作附件在 `hr23-ac8`，双入口、完整日志和原始计量在 `originals`。

#### 固定五题与专项补读

- 固定 A 的 15 次原始查询、摘要、行号和字符复核一致，**1450 / 0 / 15**。按原顺序执行 B19，五次首查依次为 140、154、93、153、185 个非空白字符，合计 **725 / 0 / 5**，正好下降 50%，重复量分母为零，降幅不适用。无额外答题查询或重试。耗时 431.008 ms，A 原文复核 3.920 ms，`score23c.py` 核 A 计数与 B 评分合计 4.779 ms（单核 A 计数另为 0.498 ms）。未做新盲测，模型非缓存输入、输出和费用无法可靠归属，外部等待不计入本地命令。不能据此推断总 Token 或费用下降。
- Q1 S91、P47/103、V2913 与 V1261/1329 仍明确冲突。Q2 V850 对应六项回执，P55、65、75、85、95、105 对应无命令标识的验证字段，P47/103、V1261–1323 与 V2963 证明已撤回提前完成。Q3 V1173 和 P95 仅对应 T05，V2956 保留有条件通过及两次提示的限制。
- Q4 S64–77、P35–36、P42/52 采用共用 AC 列名和编号，P74–82 九行原分组与数字、分隔逐个可核。V1–596 缺正式结果，V474/482、528/532 排除依据保留。Q5 V608–621 逐行保留 14 个结论，6、7、13 仅后置，另六项有原限定，不能证明现场。两题整票版本均可回查 V32。首个评分脚本误把 P77 当 S77，第二次仍查独立「限定」行。按文件和实际表头更正后，`score23c.py` 在同一份 `B19.json` 上核实 5/5，未改原题、原判据或原输出。该文件 SHA256 `11f3b36fd0c62495f27ed3badbe437b40ff79d8e7c40c139c4107580a5e897bd`。
- 六组来源补读按原证据重新提取，见 `combined.log`。244 份摘录共 44,224 字，原文 37,522 字，按文件摘要、行、偏移核实跨组重复 13 份、2,273 字位，去重后 231 份、35,249 个原文字位。原 1,891 对中有 REVIEW 的查询仍为 1,644 对，未因定位修正增加待核范围。专项计量、回归与评分不混入五题。

#### 双入口和完整回归

- `e5b3847e2b0cf29c7c462c4a4497fed5878131ec` 只重建未发布 1.30.0 minor。正式工具 --release、--verify --baseline-ref origin/main、--build 隔离导出，38 条发布前缀未变，98 个成员，6 个变更来源和适用工具依赖字节一致，未改旧 pin。包摘要 `sha256:5be9b7eadc238797e1c252d16b1b2c134480095c08d8f011985f27e18a4ece60`。
- 首次 `r11matrix.py` 在 N08both 对动态 change_base 直接比字节而停止，保留 `r16dual.log`。用既有 `r11verify.py` 按回执关系与临时身份归一后完整重跑，见 `r16dual-verified.log`、`proof17` 三组原件。912、51、56 合计 1,019 对，退出 0/1/2 分别 411/600/8。852 锁定项、17 组各三种对照、14 组穷尽阻断及 56 次的原判据均相符。追加 115、229、92、184、252 对及 4 个标题对照，源和导出逐对同码、同输出、同错误，未修改夹具输入。
- `cross.log`、`r16loc.log`、`matrix-anchors.json` 核实 62/62 单项和 66/66 回执、验证位置，含共享任务。B19 与两入口对应输出逐字相同。另有 1,043 组含留存输入，反查 1,019 处版本定位、14 处重复回执和 88 处方法表位置。786 个早期临时夹具无完整历史字节，仍按原生成依据、断言和输出比对。扣除版本头和待核格式变化后，额外差异首查除 Q4、Q5 外还有 B-graph-fallback-all。核实 T02 位置不明时加 P1–42 对应实际 Plan，T01 的 V15 与 V8/8 冲突和退出 1 不变，见 `anchors-b.log`。
- 在上述包提交执行 Plan 要求的全部本地回归。工作树及两 BASE 的 diff --check、bash -n、ShellCheck、原五模块 140 项、诊断 105 项、文档双入口（217 目录，gap 0）、发布前缀及 smoke.sh 均通过。discover 987 项包含全部诊断测试。原有 test_host_access_complete_reads.py 第 215 行转义警告仍在。见 `r16full.log` SHA256 `70c40e6fcfb7e578db7b270c3aaacd55d8cd267ab0c4fa1448471f5fc1bb992c`。尚待新候选独立复审。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | Matt 41–44、适配 54–69 行，命令、观察、分组与反证见 T01 治理停止与恢复验证。 |
| AC-2 | PASS | Matt 51–53、适配 94–110、143–151 行，已核实原文回退、复用和后置边界，见 T01 逐票双轴。 |
| AC-3 | PASS | N15、双票隔离、禁网及脏树测试，核实目录与索引不变。 |
| AC-4 | PASS | N1-S 引文 S16 保留位置，整票 0、仅引文 AC-3 单查 2。业务缺项和正式 P49 空方法仍阻断。本地独立复审通过。 |
| AC-5 | PASS | 已核 N1-P 唯一引文、空方法及正式表共存，独立轮次和任务归属分开判定。本地独立复审通过。 |
| AC-6 | PASS | 全 done 仅引用表定位 V1–19 或 V1–18 缺结论。正式表与副本共存仍保留 V16、V9 冲突和两路证明。本地独立复审通过。 |
| AC-7 | PASS | 必测失败、仅 start、正常完成、真实重复与引用副本分列，保留原守卫。本地独立复审通过。 |
| AC-8 | PASS | H1 已修复。62 单项及 4 整票回查位置一致，密集结论、分组与歧义均核实。帮助图例差异保留为建议。 |
| AC-9 | PASS | 两入口 1,891 对及 4 个标题对照一致，冻结 1,019 对及其他专项已核。786 个早期夹具缺完整原始字节，核实范围见上。 |
| AC-10 | PASS | 豁免、旧数字目录、未知和自定义材料单列回查位置及限制。 |
| AC-11 | PASS | 按已公布的完整选项和现有调用链核实旧两入口、回归及原有守卫。原解析器接受的非正式缩写如 --porc、--rep 现退出 2，作为例外交确认点 2 决定。 |
| AC-12 | PASS | 保留 B3 补查 815 / 0 / 6 的失败。B19 五题 5/5，725 / 0 / 5，独立核过字符数和关键原行，零余量。补读另计，未做新盲测。 |
| AC-13 | PASS | 1.30.0 minor 的 38 条前缀、98 个成员和 6 个变更来源已核，导出一致。未安装。 |
| AC-14 | 部分 | 本地验证及逐票代码-16 双轴、整批代码-15 均通过。本次补索引，记录核对另留。确认点 2、PR、CI、合并、重装、清理和最终交付待核，保留 T02 start。 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high | 319e2a5860482dec214c3f00fb9640375fb8a77d | FAIL | B1 以唯一任务 done、回执 PASS 和正式部分结论识别冲突，正文分段不免。B2 明确逐字引文与推断计数、零基线、必要补查和未达标处置。修订交原审核方复核。 |
| 方案-2 | Codex | Claude Opus 5.5 high | 7e765f699a1aaef1ccc4222c05bd89b614870a26 | PASS | 增量复核确认 B1、B2 与六项建议已解决，无新增阻断。三项非阻断建议按下文在既有任务中处理。 |
| 代码-1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | abd316b9473b4b604ff80c5a8a63e1aa9720db4d | FAIL | 整批 M1 缺方法原列、M2 行内注释误报和漏报。已补查、修复、重测，原件和处置见整批代码-1。 |
| 代码-2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | db8c3955d8ff8df72674a96b7d1223abc6306822 | FAIL | 原两项必修已解决。B1 分组验收项漏读、B2 历史标题下真实结果误排，修复及实测见下。 |
| 代码-3 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 5473e557daded18e53f8d990f9e58214f8332d36 | FAIL | 原 B1、B2 部分解决，C1 指出「反例」标题仍会误排真实验收内容。停写，获裁决后按原合同返修并复测。 |
| 代码-4 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 715ca135394d4da764d12adbffc2f7e337a8381a | FAIL | 原 C1 及异票号建议已解决。D1 指出引用结果会遮蔽缺失和冲突。停写并获负责人裁决，已返修并扩展反证。 |
| 代码-5 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 30321247b6b213aee9fef8d5e403eab7a0781057 | FAIL | D1 部分解决。E1 复合标题下的引用表仍能遮蔽缺失或冲突。获条件裁决，核收原件一致后返修。 |
| 代码-6 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | deefc1c97c153c007f0d46027d95632654040cd0 | FAIL | E1 原例已解决。F1 指出文档开篇标题会同时误排本票回执与正式表，导致漏阻或误阻。获裁决后按方案 B 返修，待复审。 |
| 代码-7 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | e513d1849202e6d0a576c6ef92911b15426fc4ba | FAIL | F1 原例解决。G1 揭示带空格标题误排业务内容、误采引用。获裁决后结构性返修，见整批代码-7 处置。 |
| 代码-8 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 46924d69a4905841bf76c21c5566174746fabf86 | FAIL | G1 原例解决。H1 发现审核角色与括号来源失效，导致全 done 缺失与正式冲突漏阻。获裁决修订合同后返修。 |
| 代码-9 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | eb3457600191963c2f17471c8a736ed62555b668 | FAIL | 整批 J1 业务分组误排、J2 任务名后附说明使回执失效。两项均采纳。 |
| 代码-10 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 6d7ca7fbacad02f0bafc26ddd57a96a106b8a9ac | FAIL | K1 署名副本遮蔽冲突和必测失败。获裁决，隔离回执并复验。 |
| 代码-11 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 3c1e8dfb952c71705a677b4c3ccff739a705d4b9 | FAIL | L1 业务修饰语被认作轮次，正式 AC 漏检。获裁决，已采纳并复验。 |
| 代码-12 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 7fd656736b3459cd008fd37e6064ad1c0d06155e | PASS | 无必修。编号轮次加业务词保留建议，已补相同结构与完整任务身份对照。 |
| 代码-13 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 571094308a27730e2f55eed8095768c3a4479f44 | PASS | 无必修。采纳字段注释建议，保留业务分组和重复回执的适用限制。 |
| 代码-14 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | a506ea756466ddaa67a10859fa272d2682163e79 | PASS | 静态本地整批。兼容和环境建议见下，不能替代逐票。 |
| 代码-15 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 7da1aad411ef39616b8d9440ac7278b62a23f2cb | PASS | 整批静态核实 T01 与 T02，无硬阻断。后置义务、建议与实际覆盖见下。 |

### T01 逐票双轴

本节代码轮次仅计 T01，整批代码审查和索引由 T02 处理。固定 BASE 为 `b3c325f6102cf5d48e418f3ef50469d45ffc09ac`。实施方在可见 Herdr 以独立只读任务发起，审查方均未参与实现。各轮按任务和轮次核实实际模型、强度、请求摘要和原报告。报告原件保留于审核登记及会话附件 `474-T01/originals`，按表中任务名取件。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | e1a993377b50f8c2ab212c7e126712f5b74c5f2f | PASS | Standards 和 Spec 均无阻断。逐轴建议和处置见下。 |
| 代码-2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high | 9e005120243b82df92620d3660c7c80d36fe2184 | PASS | Standards 与 Spec 分别核实完成记录，均无阻断。增量复审建议与处置见下。 |

#### 代码-1 证据

- `review-candidate 474 T01` 机械项 PASS，候选包 SHA256 `c06634511725b1133be95f35bbfb25b3a5d90ff9ff228301e35cdbdffe683084`。两轴同审两笔提交，三点差异 SHA256 `c13095e6ee3de8e2dedc11cb804d157865265ae3a2da0e6ba3542c0898b22158`。固定材料见 `fixed/R1`。仅 Plan、Verification 与两份技能，无 runtime。起止暂存、未暂存、未跟踪均空，忽略项为本票回执、派生视图和 scratch 两文件。工具不知编辑器状态，本轮无未保存编辑。两份原件与范围经 `validate_reviews` 重建候选校验通过。
- Standards，任务 `2f754d4a-43a1-4e0a-8b29-9af96f0a9afc`，`Standards-R1.md` SHA256 `0b799f852c6baaf6db6b89464112a13b0a8795aabbbe175c5901c15ddba7335e`。Spec，任务 `26f4b4bf-b02b-4e3d-8f8a-7216efa5d235`，`Spec-R1.md` SHA256 `af865b6fff6c07abd93c5dddebaee1f7f69bb5acdd85dacdaf3a2f9abaa5ff2a`。
- 两轴静态核对 AC-1、AC-2、治理边界、未出包条件、H01–04 与 N01–16，分别点算 A 的 15 次输出。未见预置答案、影响判断的漏读或故意多读。Standards 未点算 A0 的 450 字。两轴未直接读取 Git 对象、复算摘要、运行命令或验证现场。正则未在首轮源码选段内，解析、恢复、重放与本地检查均为执行方实测。

**Standards** 的四条非阻断建议均保留。纯观察完成仍须提交非空 checks，每条含 command、result 和 evidence，见 ticket_execution.py 557–561 行。多票共享按适配文档 51–57、89–92 行逐项验证，不得以部分冒充 PASS。Matt 交接核对沿用同一证据规则。graph 只识别三种状态，仅适用于上述固定样本。两处重复提示和前瞻入口符合 Spec 且保留回退，未判违规。

**Spec** 的三条非阻断建议中，两份成员摘要已补。按 Spec 正式结果规则，Q4 的 H03 V100–102 是 T01 对 AC-3、AC-4 的回执，不能代替本票正式结论。此说明仅供评分复核，不扩大五题检索或改变 A。复用仍须满足分支、owner 和身份不变，按适配文档 143–151 行核实。现有规则已覆盖，多处互引和措辞统一留作建议，本轮未再改技能。

#### 代码-2 证据与意见归属

- 同一 BASE 至 `9e005120243b82df92620d3660c7c80d36fe2184` 共三笔。相对代码-1 只增加 T01 完成记录和 Plan 的一处状态。涉及 Plan，按新 HEAD 复验、复审。T01 的完成回执仍指受审治理 HEAD。原 owner 的 `prepare-ticket 474 T01 --provider codex --resume` 返回 `done-evidence-verified`，原始 start 未变，Plan 语义不变。T02 pending，无 T02 回执。
- 重跑三条必测，差异检查退出 0、217 份文档和 PR URL 检查 gap=0、36 项 OK。技能 front matter、项目泄漏、观察及反证通过。旧帮助仍只列 --porcelain。A0、A 两组摘要重现，97 个包成员仍只差两项。原方案结论与基线未变。
- `review-candidate` 机械项 PASS，包摘要 `f23b3d6b08185ce3848efecdf033bb44bcbd125f258397e64014caa1c5080cb8`，三点差异摘要 `195072edd997c92c489f647783aaf6d5c4aaf21d1613d376facfe8f7a2bcc091`。两轴沿用各自原任务，材料见 `fixed/R2`。独立原件均已读回，`validate_reviews` 再次重建候选并校验通过。
- **Standards** PASS，`Standards-R2.md` SHA256 `d82550bca74f17a10167f99001373a093450f7842a4446b317ec32cfb217748c`。范围、顺序、完成回执、验证与本轴原记录无阻断，回执与核对表重复列结果符合证据要求。按三项建议补记本轮、附件摘要和处置。首轮前三条关于纯观察 checks、共享 AC 互引及交接措辞的建议作为非阻断遗留保留。现有守卫和分工仍适用，T02 不改治理文件。
- **Spec** PASS，`Spec-R2.md` SHA256 `7c2aa7ecc326e05f0ac17b6bd8c9360bba7f3a5a25b609e124dcee481c1a2664`。核实 AC-1、AC-2、完成记录、基线、包差异与原文回退。依三条建议补记本轮并澄清上段归属。Spec 首轮原判是适配文档 144–151 行仅部分覆盖身份条件，该段针对审查复用。上文「现有规则已覆盖」是实施方结合 Plan 29 行与适配文档 89、144–151 行对本票身份核实的判断，不能扩作通用证据复用已明列身份。建议以后补明身份条件，作为非阻断遗留。互引和统一措辞来自 Standards。
- 两轴均静态核对了补充的范围正则，未互审对方报告。命令、摘要、Git 对象、停止交接、broker 与执行附件为实施方证据。H03 V100–102 由实施方回查，未在 Spec 本轮摘录内。未测 Claude 实际加载、新诊断、B、完整回归及发布。

以下为附件文件本身的 SHA256，区别于上文的 stdout 拼接摘要。执行方已从 `474-T01/originals` 读回。取件位置随交接报告传递，下一写者尚未核收。

| 附件 | SHA256 |
|---|---|
| `checks1.log` | `9bdb4b4efaa1ea2eb166c99698cdc022a5ae1916ad42f9f8156bb0cdc62adff7` |
| `ob1.log` | `909d8fa710b78a957d7d007adf5f8f33d279e7f6324a5fb0e276830305a2b097` |
| `ob2.log` | `e87a3dcfedbda4a5d951c79e328359580ee75bc88a418aaa04bcb8a524c1e6ca` |
| `replay1.log` | `988fc30253481cd60715565110dcd96ceb1f4fa963cd6cb15d11b8dddf657a22` |
| `A0.json` | `5332d1cb7adad17faec9045808c4a52008cc10c2cb35f287afc14e1470bf1b09` |
| `A.json` | `952ac4e7c34a2d93d9b3756a46401074f38635818122e002f5af7378628825da` |
| `checks2.log` | `5ffe62437c30e4acf8fa2d0426145ad690b846077dd591626b858136e09c817b` |
| `observe-2.log` | `e87a3dcfedbda4a5d951c79e328359580ee75bc88a418aaa04bcb8a524c1e6ca` |
| `replay2.log` | `a8e92512c16873225b4c65c2fb44716837491fdb9e2c3ee98ca7d4111831a25a` |
| `done-2.json` | `4e970e58183c1a5fbaa7301a92c8e6c6e40312bd2522d34d6dea1161fbf0f181` |
| `review-candidate-2.json` | `bea78a37f506c06630a14fbe059329cebba0a7607c6767f0c29a1649912fe4e8` |
| `validate-R2.log` | `c5692e15c5415d5a8eec16a5eeed44ed4bbf8e746415854fe956a8f738dde4e3` |

### T02 逐票双轴

固定 ticket_base `d85f350c56cb95269dc8b271d91aa8f1e9f80e46`。两轴均由未参与实现的 Herdr 可见 Claude 只读会话承担，核对实际模型和档位，按本票 T02 附件名与 SHA256 取原件。实施方为 Codex gpt-6.3-astra / max。上轮 PASS 不继承到新 HEAD。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | abd316b9473b4b604ff80c5a8a63e1aa9720db4d | PASS | 无必修，8 条建议见下。 |
| 代码-1 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | abd316b9473b4b604ff80c5a8a63e1aa9720db4d | FAIL | Q4 只有方法覆盖推断、已完成时豁免和自定义表误阻断、嵌套异票误计。纠正 B3 并补测新实现，待复审。 |
| 代码-2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | a4c471f7422e96f8268dd9be11cd089f482687a3 | FAIL | 排除词误伤合法任务标题，导致确定的完成冲突漏报。已修复并补测。 |
| 代码-2 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | a4c471f7422e96f8268dd9be11cd089f482687a3 | FAIL | 原三项触发路径已修复。新增标题误排、排除区回执误报缺失，均已修复并补测。 |
| 代码-3 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | db8c3955d8ff8df72674a96b7d1223abc6306822 | PASS | 无必修。原阻断已解决，五项建议见下。 |
| 代码-3 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | db8c3955d8ff8df72674a96b7d1223abc6306822 | FAIL | 原必修已解决。分组子标题下的合法验收编号漏读，误阻断并漏报。停写，获负责人裁决后继续。 |
| 代码-4 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 5473e557daded18e53f8d990f9e58214f8332d36 | PASS | 无必修。前轮五条建议已解决，三条新建议及处置见下。 |
| 代码-4 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 5473e557daded18e53f8d990f9e58214f8332d36 | FAIL | 标题尾部含历史相关词、任务名含其他票号时仍会错判来源。已按正式章节和任务归属修复并扩展反证。 |
| 代码-5 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 715ca135394d4da764d12adbffc2f7e337a8381a | PASS | 无必修。采纳历史表共存与文档角色类型建议。 |
| 代码-5 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 715ca135394d4da764d12adbffc2f7e337a8381a | PASS | 本地阶段通过。采纳异票历史映射建议，另见整批第四轮的 D1。 |
| 代码-6 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 30321247b6b213aee9fef8d5e403eab7a0781057 | PASS | 无必修，三项新建议及处置见下。 |
| 代码-6 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 30321247b6b213aee9fef8d5e403eab7a0781057 | PASS | 本地阶段通过，采纳关于父标题和归属的建议，另见整批第五轮 E1。 |
| 代码-7 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | deefc1c97c153c007f0d46027d95632654040cd0 | FAIL | 文档名否定整份记录、普通词触发子串误排。已分离文档名、用途与任务归属并实测。 |
| 代码-7 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | deefc1c97c153c007f0d46027d95632654040cd0 | FAIL | E1 原例解决。任务名加说明会丢归属，混合标题误报缺失。已补整票、单项、两种结果表及引用对照。 |
| 代码-8 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | e513d1849202e6d0a576c6ef92911b15426fc4ba | FAIL | 同版重审。误采审核摘录、误排含空格的业务名。已返修并补反证。 |
| 代码-8 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | e513d1849202e6d0a576c6ef92911b15426fc4ba | FAIL | 同版重审。误采示例和任务名后的历史对照、漏读合法分组与正式表。按裁决返修待复审。 |
| 代码-9 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 46924d69a4905841bf76c21c5566174746fabf86 | FAIL | 历史对照表、括号、审核角色及阶段审查来源误采。采纳三项必修和任务名称边界建议。 |
| 代码-9 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 46924d69a4905841bf76c21c5566174746fabf86 | FAIL | 误采历史审核原文，漏读技术名和带编号的业务分组。两项均采纳，按修订判据处理来源不明的嵌套。 |
| 代码-10 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | eb3457600191963c2f17471c8a736ed62555b668 | FAIL | 有效回执漏阻、带空格的业务分组漏检。两项均采纳。 |
| 代码-10 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | eb3457600191963c2f17471c8a736ed62555b668 | FAIL | 业务分组和映射误排、版本漂移下两路漏阻。两项均采纳。 |
| 代码-11 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 6d7ca7fbacad02f0bafc26ddd57a96a106b8a9ac | FAIL | C1 回执副本遮蔽可证冲突，采纳并复验。 |
| 代码-11 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 6d7ca7fbacad02f0bafc26ddd57a96a106b8a9ac | FAIL | 轮次加入署名后误判，署名式回执被采信。均已采纳并复验。 |
| 代码-12 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 3c1e8dfb952c71705a677b4c3ccff739a705d4b9 | PASS | 无必修。上级轮次丢失建议与 Spec 同项，已采纳。 |
| 代码-12 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 3c1e8dfb952c71705a677b4c3ccff739a705d4b9 | FAIL | 同名任务标题截断已有轮次，缺正式结论漏阻。已采纳并复验。 |
| 代码-13 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 7fd656736b3459cd008fd37e6064ad1c0d06155e | FAIL | M1 局部轮次和空格误排正式 AC。已采纳，补测完整材料与轮次。 |
| 代码-13 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 7fd656736b3459cd008fd37e6064ad1c0d06155e | FAIL | 相对轮次和括注中的空白误排业务内容。已采纳，复验缺项、空方法和来源待核。 |
| 代码-14 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 571094308a27730e2f55eed8095768c3a4479f44 | PASS | 无必修。澄清字段边界，连写和异票来源定位保留建议。 |
| 代码-14 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 571094308a27730e2f55eed8095768c3a4479f44 | FAIL | N1 编号后接审核范围时丢失轮次。已按裁决复现、定向修正和复验。 |
| 代码-15 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | a506ea756466ddaa67a10859fa272d2682163e79 | 未核实 | 原文 PASS，收件工具无法排除附加提示影响，不计通过。 |
| 代码-15 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | a506ea756466ddaa67a10859fa272d2682163e79 | FAIL | 采纳 H1，已补回执与验证原行，实测成本后完整回归。 |
| 代码-16 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Standards） | 7da1aad411ef39616b8d9440ac7278b62a23f2cb | PASS | 无硬性违规。帮助与缩写差异保留，维护建议另记。 |
| 代码-16 | Codex gpt-6.3-astra max | Claude Opus 5.5 high（Spec） | 7da1aad411ef39616b8d9440ac7278b62a23f2cb | PASS | 本地阶段无阻断。核过版本位置及五题关键原文。AC-11 限制见上。 |

#### T02 代码-1 原件与处置

- 候选包 `b524965204387718d6e22721071e3ac8666a371ae62e2f8089e05e4d2cb777da`，T02 4 个提交 8 个文件，整批 12 个提交 12 个文件。实现到候选只改本票 Verification。独立会话按固定差异和提交列表静态审核，原件及实际调用档位通过共用工具收件、校验。本轮 164 项定向复验、全仓两入口、包前缀、脚本、范围和主线等为实施方证据。独立方未实跑命令，未直接读取 Git 对象或现场。
- **Standards** 任务 `4fa444a6-bd54-45d7-8923-84ff0bddc1bc`，`T02-Standards-R1.md` SHA256 `ad6a0c7008980e70b248b8159f8237f04150a949eb3775800ddd8b3bee68d7dd`。采纳第 2 项说明逐行展示条件，第 3 项集中状态类别，第 5 项提前初始化行号索引。第 7 项缺 Git 时按 HEAD 不可核处理，不引入凭据环境。第 8 项在实际收件后更正状态并补发版说明。第 1 项离线判定与守卫有相似逻辑，现有调用依赖现场，保留两者边界和一致性测试，未进一步拆守卫。第 4 项标签命名、第 5 项类职责划分、第 6 项注解风格仍为非阻断建议，不随本次纠错重构。
- **Spec** 任务 `e5343c3f-1fd7-4f2a-91e0-84c7007dfae2`，`T02-Spec-R1.md` SHA256 `da1e4cfafaf7f263e784147570957f47264dd10ba9d4b1bc32dc6df55e3e8431`。采纳三项阻断，见 T02 返修与重新计量。采纳缺回执单列、部分标记识别、密集表待核编号和评分绑定建议。限定结论仍逐行查原文。审核核对四份快照和已列 N 变体，认可 Q1–3 与 Q5，否决 Q4 的充分性。
- **整批收件异常**。同一候选以 change_base 开始，Herdr 任务 `5f2f1bb8-8d68-48f3-a8a9-5a9ba5ccc83c` 的可见会话已结束首轮。共用工具因原生历史下的 model-calls 目录拒绝收件，仍为 sent。原生末条显示 FAIL，未获得工具核收，暂不记作已核收轮次。保留现场并已向原调度报告、核实入站。未改工具或人工释放。对所见行内注释风险另做独立反证，不据未核收原件声称审核通过。

#### T02 代码-2 原件与处置

同任务、同 ticket_base，候选包 `78336781cf3128a800685af8f3d2c5bf8265a43bc528e8749d7b20f7e6807fe5`。原件均由共用工具验证实际 Claude Opus 5.5 high、任务、请求与版本，按 SHA256 留存。独立方静态审核，未运行命令或复算制品摘要。

- **Standards** `T02-Standards-R2.md` SHA256 `c9c77ea8dc22dd557e435c1e0016cbfe0f9336506e22567b8c6a52cb38f2b09e`。采纳新必修，计划标题不再按历史词排除，补同类标题测试。原建议 2、3、7、8 已解决，5 部分解决，1、4、6 同首轮保留。新建议中空方法集合已集中，摘录上限已说明为 16 个显示位平均各 10 字符。裸编号由上文标明，版本提醒含义见帮助，保留紧凑展示。更正首轮「一致性测试」措辞，指旧完成守卫回归与离线反例分别核验，没有直接对照两个函数。
- **Spec** `T02-Spec-R2.md` SHA256 `48123128251741c66afd3b7d932b480ac243c66c86c87e42d71e126b15e1e1cd`。原三项触发路径均修复，独立手工复算 B4 五题 722 / 0 / 5 且依据充分。新必修含合法任务标题漏报与排除区回执误报，均已修复并实测。采纳自定义结果、行内代码建议。密集表的限定项仍按原行顺序定位，不另列编号，待核项另有编号。该轴按增量复核，未重读完整差异和分册。

#### T02 代码-3 原件与处置

同任务、同 ticket_base，候选包 `d40808c3364bd87e68a44de8d649da7d5b14949df12a70579fba5272a3e480a4`。共用工具核实原始请求、实际模型档位、版本及原件。独立方基于增量和适用原材料静态复核，未重读全部差异、规范或源摘录，未执行命令、查 Git 对象或复算包摘要。

- **Standards** `T02-Standards-R3.md` SHA256 `6874ca0929afe3a937ffbb546dd02840512e805f536b718be77bc3e82c7b8552`。上轮必修已解决。采纳本轮五条建议，补图内标题和同号异票回执反例、集中任务标题识别、显式标记排除来源、按固定表头补实施方并保留原各轴结论。前轮的职责混合、注解覆盖、离线判定重复、字段命名和紧凑展示为非阻断遗留。
- **Spec** `T02-Spec-R3.md` SHA256 `163191d43f438bed132b8474842a6e2dbdf54a6e9cdd61deb1e7b6088ea73282`。上轮必修已解决，B5 五题依据与计数核实。新发现为先前漏报的 AC-4/8/9 问题。采纳验收分组必修及三级映射、历史标题下正式表建议。密集表仍依原行顺序标识限定。第三轮 FAIL 后停写，按上文负责人裁决恢复。

#### T02 代码-4 原件与处置

同任务与 ticket_base，候选包 `ba570a5e534bfcd6ca436baad19f0fb0cb8dd3f70fe0ce14b6d803ffcbd7465c`。静态增量复核，未执行验证命令、复算包摘要或读取 Git 对象。Spec 重核 sources 摘录及五题依据，未重读完整差异与全部分册。

- **Standards** `T02-Standards-R4.md` SHA256 `7667383e2816dd9c345b4c039726ba7c9418af5d78331efe4508f6bdfb5a2c6c`。上轮五条建议已核实。新建议前两条采纳，任务名和分组不再仅因含标记词或其他票号判为外部材料。第三条部分采纳，分离文档上下文与章节，合并歧义判断。旧职责拆分、离线判定、命名、注解为非阻断遗留。
- **Spec** `T02-Spec-R4.md` SHA256 `d541ad7c9f78118c1e54df6f0e220f77dfdb77d9cf14cdb5af1e705da5ffe7c3`。原触发路径修复，标题尾部词和任务名含其他票号仍误排，采纳本轮必修。已验证已知任务、正式分组、引用区编号及真正未知编号的不同处置。B6 五题依据充分，密集表的限定项仍按原行顺序定位。

#### T02 代码-5 原件与处置

原任务与 ticket_base，固定 HEAD `715ca135394d4da764d12adbffc2f7e337a8381a`，候选包 `5a85fa075975b3a811eb12dc6e46424b799d1d518ccc5487a9f30a96117a5ef1`。投递、终端、任务、实际 Claude Opus 5.5 high、版本及原件已核实。逐票两轴回执通过 validate_reviews。独立方静态核对增量，未运行命令、复算包摘要或读取 Git 对象。Spec 沿用先前的行号核对，未重读完整差异、摘录及分册。实施方的测试不能替代整批审查。

- **Standards** `T02-Standards-R5.md` SHA256 `4d641f48a7187cdb1b4297d2bffb8fd2ad152ab1c544abf3a0c9179db8459aec`。前轮两条归属建议解决，职责划分部分解决。采纳新建议，历史表归属待核时仍核验明确的本票表，补共存测试，文档角色使用 Literal。Report 职责、离线判定与守卫重复、命名和注解同前保留。
- **Spec** `T02-Spec-R5.md` SHA256 `634b28f552a597414443d5cbd50a9f2498dcc15de18c326085cb9d5750ed5daf`。本地阶段 PASS。确认任务名、Spec 分组、引用编号和异票归属处理，B7 沿用点算 722 / 0 / 5，AC-14 留后置。采纳前置异票号建议，历史映射不得遮蔽空方法，明确的历史回放不得生成正式重复定义。密集表的限定仍按原行顺序定位。

#### T02 代码-6 原件与处置

- 候选包 `12e877e042463320e48c0098b901bd90814e6d34855d956ae7f83bb520835825`。T02 14 个提交 8 个文件，整批 22 个提交 12 个文件。实现到候选只改本票 Verification。独立方只读静态核查，沿用适用的固定材料并抽查差异，未执行命令、重算包摘要、读取 Git 对象或查现场。938 项回归、298 对对照、成员与前缀为实施方证据。
- **Standards** `T02-Standards-R6.md` SHA256 `3315b47c4372aad6066331adc97539cee591ab8cf292a27692b2f998ba2947c5`。前轮歧义表共存、文档角色类型两项已解决。采纳三条新建议的归属问题，移除父标题白名单、集中材料判断并同步注释。无固定父标题清单可列。Report 职责、离线核对与守卫代码相似、命名和类型注解沿用前轮非阻断处置。
- **Spec** `T02-Spec-R6.md` SHA256 `16e275412a330a88258759152d1ea081b5a6bb59cba01839a471595e228df60b`。本地阶段 PASS。历史映射、已列 D1、同名任务与歧义并存用例通过。B8 与已点算版本一致，依据充分。采纳父标题及结果标题建议，补充歧义位置。密集表限定项仍按原行顺序定位。AC-14 未到时点的义务继续待核。

#### T02 代码-7 原件与处置

- 固定 ticket_base，候选包 `64bd868895106d8c798cf5cbc664b53bf6ac1be47a12f4fd71c906dfa2300054`。原两个可见独立任务按固定差异增量复审。静态核对，未执行测试、读取 Git 对象或重算导出包。上轮回归、双入口和计量为实施方证据。
- **Standards** `T02-Standards-R7.md` SHA256 `79bbb23b73be0cea78797dfacc90625a37965fbd207ff94421d577f189d58596`。采纳开篇标题和合法业务词两项必修，补反证。合并材料角色识别，分开回执取材。Report 职责、离线判读与守卫重叠、命名及类型等建议仍有保留，未改原守卫。
- **Spec** `T02-Spec-R7.md` SHA256 `04343008799e30f9a3635ff32be08bbbb2fc23301e22311468a6f058f7b5c7a2`。B9 关键依据及计量获核。采纳任务名加说明误排与混合标题必修。保留同名后的独立引用作用域，不对任意同前缀直接放行。密集表按原行顺序回查限定的建议仍保留。

#### T02 代码-8 同版重审原件与处置

- 候选包 `766a01472332deb8f4fac3a4561bc6f8982fb72e9b9d6ebf058f1d87b0e443a0`。逐票两轴独立重审表中同一候选，按原 ticket_base 固定完整差异，核对真实投递、Claude Opus 5.5 high 和原生输出。原件及回执在 T02 附件 `R8-same-head/originals`。两轴均为静态审核，未跑命令、检查远端与安装或复算制品。
- **Standards** 任务 `5d6ba98d-4ace-4a09-bf1b-3f56e2e19791`，`T02-Standards-R8-recheck.md` SHA256 `2404eb6249a2f2e01b4602e723500fb7c543bdab0e9560f71e85dfc7d4eff7c6`。采纳两项必修。代码审查原文、交叉审核原文、首轮审核原文节录须排除，更新 examples 目录等业务标题不能误排。任务后独立历史对照应待核。采纳过期轮次摘要更正及来源状态合并建议。重复规则、Report 分责与裸元组仍为建议，保留原完成守卫及调用边界。审核读完整差异，未逐条核对 584 对。
- **Spec** 任务 `0c381b32-7973-4a63-a0e4-e4966bd50a60`，`T02-Spec-R8-recheck.md` SHA256 `1141849fa8a96a0957747c9800f5c9f61246fb3f2f37cb6f5c1da4be94482f5f`。采纳三项必修。示例结果、隔离反例、独立审核原文不能补缺或掩盖冲突。任务名后另有历史对照不能采信。更新 README 引用等业务名下的 Spec 编号和本票正式表不能漏取。见本轮成对反证。该轴核对 H01–04、N01–16 和五题依据，点算 B10 为 722 / 0 / 5，A 仅点算 Q3，其余采用记录。差异中文档和包部分抽读，未完整查阅规范、支持模块和历次计量。密集表限定项仍按行序回查。

#### T02 代码-9 原件与处置

固定 ticket_base，候选包 `19ec1c939568b5c9ac24852a2141b1161338c203b6c253635302d39042d6d9d7`，两轴原可见任务的工具第 2 轮。均只读静态审核，未执行命令、复算历史结果或核查现场，测试与差异未通读。

- **Standards**。原任务 `5d6ba98d-4ace-4a09-bf1b-3f56e2e19791`，`T02-Standards-R9.md` SHA256 `3abc9c0ba55c8b8db1ab0546a3689ae5d6bf4aaa92759020b634481cf6894cab`。历史对照、括号来源和审核者前缀均须防止误补，另测任务名「示例」与「示例结果」边界。回执与完成守卫重复、报告职责、元组表示等非阻断建议保留，避免扩大修改范围。
- **Spec**。原任务 `0c381b32-7973-4a63-a0e4-e4966bd50a60`，`T02-Spec-R9.md` SHA256 `2e5a7b6816771bc2aa1c80b5a2a65a22e995aded52d03796b93ad6306e31d92b`。明确审核原文须排除。历史记录下未知表按新合同待核。带数字的业务分组不能按审核轮次排除，分别追查任务和方法。

#### T02 代码-10 原件与处置

- 固定 `eb3457600191963c2f17471c8a736ed62555b668`，原任务登记均为第 3 轮，项目逐票第 10 轮，候选包 `7118bab92d5928fb043b981a3f5992a1136c67043adb6948a3f7a27e2ba4d2c5`。两份报告为只读静态判断，未实跑，未完整逐条读取 1,019 对。原 29 份正式原件保留，收件索引 `HR15-T02-collection.json` SHA256 `89c84368136d5b6a4f81cec4d06b3de60e0908bf473d18add5ecba4a41d59605`。
- Standards，`T02-Standards-R10.md` SHA256 `04aa0f6f8116ddea39da90de211e79551045e17acd091838d57c00d5d5cf8df9`。采纳任务名附说明使回执失效、空格使业务分组误排两项必修。正文后 H1 仍按独立章节核实。报告职责、角色类型与完成守卫重叠为非阻断建议。
- Spec，`T02-Spec-R10.md` SHA256 `b635d1be37639f45c439f2e6ff0fdaca8dd65a00f132333df4aeb3f05eb5a499`。采纳分组和方法漏检、版本变化下两路证明漏阻。改名夹具以原回执、验证范围与承担事实为据，不能从摘要变化推断只改了名称。

#### T02 代码-11 原件与处置

- 固定 `6d7ca7fbacad02f0bafc26ddd57a96a106b8a9ac`，原两项登记第 4 轮，项目逐票第 11 轮，候选包 `45038d45f26c7c4452c59e9657ebbbfe1bc3b7daf48bbf4674ccedc942f08438`。三项只读静态核对均未独立运行测试或读完全部冻结样本。三项只读调用分别为 22、32、28 次，均在当轮固定目录内。原 32 份正式原件保留，索引 `HR16-T02-collection.json` SHA256 `5607f8c64ff8f3735c00f002024b06b3f85ec1b144d877c23b954de8347c979e`。
- Standards，`T02-Standards-R11.md` SHA256 `c082a01a36b8dbe573022b4a6e107e2a982d2b541d86201c3bdfe0aa4f155b5d`。采纳 C1 回执副本遮蔽完成冲突及必测失败。采纳共同提取来源事实的建议。孤立署名式映射仍按其正式结构核对，按批准边界不另加待核。保留关于完成规则重复、报告职责及角色字符串的建议，未改真实守卫。
- Spec，`T02-Spec-R11.md` SHA256 `ef6aa18cf1937759a44ddcc6c42cf8fcd7ebb4621ebc86d3c41b79dabaed3db6`。采纳有效轮次中穿插署名误判及回执误采两项必修。报告指向的 Spec 83、85、89 行，按原版对应 77、79、83，保留原报告。16 条摘要截断风险已补长摘要反证，保留可定位的确定阻断。保留对既有历史对照名称的兼容，未扩充词表。

#### T02 代码-12 原件与处置

- 固定 `3c1e8dfb952c71705a677b4c3ccff739a705d4b9`，两任务登记第 5 轮、终端第 6 回合，项目逐票第 12 轮，候选包 `7ce38faeb7e029c32b8922eef0addead90d6b1b641d6463588d9452958831f97`。三项实际 Claude Opus 5.5 high，静态 Read 去重后依次 7、11、15 次，均在当轮固定材料内。Spec 的两次压缩回放未重复计数。均未独立执行回归。35 份正式原件和收件历史见 `HR17-T02-collection.json` SHA256 `3d6c9728c36849c866df191651c40b30275b1c1165940c1bf9d3db85eacd89e7`。
- Standards，`T02-Standards-R12.md` SHA256 `62fffec3d0cc66f61d6e9ec801c43c9c68b7875f588b527d63270925c727cd31`。采纳嵌套建议，与 Spec 必修合并处理。轮次事实收归同一子树路径维护，Spec 专用排除字段改名明确职责。
- Spec，`T02-Spec-R12.md` SHA256 `d21648c5619804f14e6724e96643044364b3ce9828f04e2534d0eb0a4f6a7fe5`。轮次与材料之间穿插同名任务的漏阻已实测修复。保留既有历史对照名称兼容。原文称 974 项，按 `r12full.log` 第 1290 行核正为 978 项。测试引用为增量位置，对应原版测试源 507、767、818 行。未见直接读取历史摘录与回归摘要的记录，保留原文及核实范围。

#### T02 代码-13 原件与处置

- 固定 `7fd656736b3459cd008fd37e6064ad1c0d06155e`，两任务均登记第 6 轮、终端第 7 回合，候选包 `eb404ef23cb83c52e4ebbd3dccedf6f21383fd9e323ad76a69501e952011df0c`。三项实际 Claude Opus 5.5 high，Read 分别 6、8、8 次，均读增量，未在本轮直接读完整两 BASE 差异，也未独立实跑。Spec 与整批均读 B16，历史摘录在项目逐票第 11 轮对应批次有直接读据，后三版同摘要。Spec 所称上轮逐行读过未在相邻上轮读据中核实。38 份正式原件保留，`HR18-T02-collection.json` SHA256 `d5390145a1fa9f63d24dfd3bdbeebcb306f45f3902446806b9f9c63308eb34b7`。三项历史时间属性变化原因未定，原生正文与字节前缀核对一致。
- Standards，`T02-Standards-R13.md` SHA256 `a641697d923a6c91d90d35b8f6c7a753e1f88c513600f89ad6acd78da36965b7`。采纳 M1 和名称建议，改用 `ReviewPath.enter` 表示进入层级时更新路径。既有遍历、角色字符串、报告职责和守卫规则重叠仍列建议，未改变真实守卫。
- Spec，`T02-Spec-R13.md` SHA256 `94a2b8a9e73e20a77b2b01dbe9d964e64da53e5c33f08c0261a8443a06d9a14c`。采纳无编号修饰语误排必修，保留完整材料声明和编号轮次，既有历史对照形式继续兼容。两项必修原为静态推导，本轮已分别实测。

#### T02 代码-14 原件与处置

- 固定 `571094308a27730e2f55eed8095768c3a4479f44`，候选包 `a4e3e799f4ca98db2d0a99cb9d7973ad81f2e004b2592721443af85bb43a7489`。三项实际 Claude Opus 5.5 high，只读静态审查，未独立实跑。原 Standards 正常退出后登记中断，按 1.1-L.4 用退出前原始摘要正常续办，未重复退出。旧整批亦正常回收。Standards 和整批新登记在答复后各追加 22 条空闲压缩相关记录，原生前缀与报告不变，未用于续派。41 份原件保留，`HR20-T02-Spec-collection.json` SHA256 `15e44493b6ca75ad42b5f38f5418dd0af0c6a70b4c7ea86e0305f19502f841ff`。
- Standards 新任务 `f8ee1d37-cbc8-449d-9a11-6ebdda9f0338` 第 1 轮，`T02-Standards-R14.md` SHA256 `92abf09087acf585d35c2c735e126b1d564c92293b0156b4185d2fb6532877a8`。差异实读 9 段，报告写 8 段。采纳 L1 的字段注释建议。连写缺独立边界、L2 异票嵌套定位与既有结构建议继续保留，未扩大 N1 改动。
- Spec 原任务登记第 7 轮、终端第 8 回合，`T02-Spec-R14.md` SHA256 `8bcd2453e526992f3451a0ac8cb7deea943663ecc7ffa64bfed1fa8e5c4e906b`。首次因压缩事件顺序拒收。1.1-L.5 恢复后仅收该件，与原生答复一致，旧登记不再派工。Read 25 次，过大拒绝两次后分段补齐差异，Spec 单独读取 104–192 行，原文写至 191。引用的 72–83 行由实施者对照批准版核实。第 163 行的特定对照不能单独推广，另据 03 §7 及批准解释。采纳唯一必修 N1，已复现并定向修正。历史对照词集建议保留。

### 整批代码-1 原件与处置

固定 change_base `8ccfb1ed6905974dbaf57509866df2ce9acb00b0`，同 T02 代码-1 候选包。原任务 `5f2f1bb8-8d68-48f3-a8a9-5a9ba5ccc83c`，`Batch-R1.md` SHA256 `650175dcf321a2bef70c81caef680ab5f0ebc6b624f76c1a6559ce749f0c8758`。独立静态核对 T01、T02、样本和输出，未实跑命令、读取 Git 对象、查远端或安装现场。确认 A 查询合理。以下处置由实施方验证，待整批复审。

- 必修 M1 与 T02 首轮 Spec 的 Q4 同因，已计补读、保留 815 未达标，B4/B5 逐行展示方法编号，Q1/Q2 同时补足分工依据。必修 M2 的两条路径均补测，注释仅去掉片段，合法编号不消失、部分结论的明确冲突仍 BLOCK。
- 四条建议分别处理。版本漂移不掩盖明示 FAIL，缺回执单列并定位任务行，补 N11d 专属断言，截取末句标明省略。旧票沿用适用合同及回执要求，未增加豁免或强制门槛。

### 整批代码-2 原件与处置

同整批任务与 change_base，候选包同 T02 代码-3。`Batch-R2.md` SHA256 `84baeaaef059ac0908d747ba6d760413cc7074a6304d9182cef4b947af1b479a`。原 M1、M2 和四项建议均已解决，独立方核实 H01–04、已列 N 输出及 B5 五题依据，A 仅抽算 Q3。静态审核，未执行命令或复算历史前缀，未查现场。

- B1 采纳。验收混合分组、全部分组与单项查询均回归，缺项和未知任务引用不再降级。
- B2 采纳。已知本票任务下的正式表保留，异票或明确引用排除，无法区分时提示复核。补测全 done 和仅唯一承担者 done 两种情形。
- 建议中非法范围格式已补验，索引本票行待整批复审后连同审核结论核对。

### 整批代码-3 原件与处置

同整批任务与 change_base，候选包同 T02 代码-4。`Batch-R3.md` SHA256 `e13e0de478e4ac6553cbd8810244fd3cd4ce632022d495ef02c0cc83a056320a`。独立方静态复核 H01–04、已列 N 输出、B6 与上轮计数，未执行命令、复算摘要、查决策原话或核对远端及现场。

- B1、B2 部分解决，非法 SHA 已修复。必修 C1 指出「反例」标题仍可误排正式内容。整批第三轮 FAIL 后停写，获负责人裁决后按上文修复，补整票、单项、全 done、明确冲突和真引用的正反对照。
- 采纳标题内其他票号的建议。与 Plan 同名的本票任务保留正式表，无可靠归属时明确提示复核。审查索引待整批复审通过后连同记录核对。

### 整批代码-4 原件与处置

同整批任务与 change_base，候选包同 T02 代码-5。`Batch-R4.md` SHA256 `a836800db74e7ae1dd3111f29aa7e642184469fb5b39d376531ecca6374ac7a4`。独立方确认 C1 和异票号建议已修复。沿用先前原行核对及五题点算，已列反例通过但未覆盖 D1。静态审核未执行命令、复算基线与包摘要、查 Git 对象、远端评论、现场或裁决原话。

- 新必修 D1 采纳。带轮次的审核原文、反例记录下的表可能冒充本票正式结论，也可能遮蔽部分结论与已完成回执的冲突。实际复现及返修见上文。第四轮 FAIL 后停写并获负责人裁决，保留失败原件。
- 采纳归属建议。名称与 Plan 不符的任务历史对照保留待核，不计入正式表。审查索引待整批复审通过后与记录核对一并处理。

### 整批代码-5 原件与处置

同整批任务与 change_base，候选包同 T02 代码-6。`Batch-R5.md` SHA256 `66f74e14f6c5ff6ebecf2a3b74ad2f4be0bdd3fd3bd08b8d44cd704110594ba4`。独立方核实已列 H01–04、N01–16 与扩展样本，B8 沿用 B7 点算且依据充分。静态审核，未执行命令或复算 A、包与回归，未查历史 Git 对象、远端评论和现场。

- D1 部分解决，历史对照归属建议已解决。采纳必修 E1，复合前缀下的审核原文和受控反例仍可遮蔽明确缺项和冲突。按上文负责人条件裁决，正式原件一致后返修并扩展整票、单项和双入口覆盖。
- 采纳普通父标题建议。审查索引待整批复审通过后与记录核对一并处理。

### 整批代码-6 原件与处置

同整批任务与 change_base，候选包同 T02 代码-7。`Batch-R6.md` SHA256 `079c5d3924a2bfbcecd569442d2dfd2a0d3cc0e0bea63019696eab116974380c`。原 66 个历史输出、298 对增量对照、新 138 对及 B9 的依据和限制获静态核对。未执行命令、复算包或查现场。

- 采纳 F1 及任务名加说明建议，停写、正式核收并完成专项复核后，按负责人裁决以方案 B 返修。仅开篇命名不参与材料投票，仍识别正文后出现的一级引用。
- 采纳索引建议，待独立审核通过后与记录核对一并办理。

### 整批代码-7 原件与处置

- 原整批任务，固定 change_base，候选包同 T02 代码-8。`Batch-R7.md` SHA256 `45bfaa57cfbfd0f0d6bf67a1cfa6613ee99a6b06971d7f8e25cf85741aa96a47`。静态核对 F1 开篇标题和任务名加说明原例已修，D1、E1 原例修复但同类风险仍在。H01–04 的 66 个输出摘要前缀与上轮一致。B10 沿用相同输出点算，A 采用记录值。未执行命令，未查实际 Git、远端或安装现场。
- 采纳必修 G1 与审查摘录建议。实测第 5 轮审核原文、整批审核原文与业务标题更新 API 引用等的相反路径。保留原失败，按本轮裁决分开验收分组、任务、方法、结论和回执的取证规则。AC-4 原 PASS 已被反例推翻，改为部分，待独立复审。索引在确认点 2 前与通过后的纯记录核对一并办理。

### 整批代码-8 原件与处置

固定 change_base，候选包同 T02 代码-9。原任务 `5f2f1bb8-8d68-48f3-a8a9-5a9ba5ccc83c`，`Batch-R8.md` SHA256 `2dba5ac44cea5572fa61bba8e7fd9c4b6c1490b529831c3477aa2ae7530d7074`。静态复核 G1 原例和 F1 已解决，D1、E1 同类问题由 H1 揭示。采纳两种写法及深层共存建议，补查两种表与 Plan 映射。未实跑、复算发布历史或核查现场。三份 FAIL 原文和失败现场均保留。

### 整批代码-9 原件与处置

原整批任务、固定 change_base，候选包同 T02 代码-10。`Batch-R9.md` SHA256 `812830f4026235960873449d55727e9a231deff6d3960a8ec8f9647e5b194d29`。首个 Read 误读上一轮目录（1/36），保留适用性限制。J1 业务分组空格及 J2 完整任务名附说明误排回执均经本轮独立回放确认，采纳两项及无归属结果来源建议。静态核对未逐条读完历史、未实跑，不能作为本轮通过依据。

### 整批代码-10 原件与处置

原整批任务，固定 change_base，候选包与 T02 代码-11 相同。`Batch-R10.md` SHA256 `0e134263fc255416b29d5911ac6eb7dd294706a33fbc2c989d4b26d46d13d641`。采纳 K1，按来源隔离正式块和副本，独立复验完成冲突与必测失败，保留真实重复保护。离线诊断漏阻未证明真实完成守卫可绕过。索引在确认点 2 之前按 03 §7 核对并补齐。

### 整批代码-11 原件与处置

原整批任务，登记第 11 轮、终端第 12 回合，固定 change_base，候选包与 T02 代码-12 相同。`Batch-R11.md` SHA256 `50229008cbbfd5249576aaee3ebd311d214656f3b0cff082173522600dd98419`。采纳 L1，补做普通业务修饰语与真实轮次对照，分别实测正式分组、方法和结果。报告所引批准语见第 564 行，来源解释见第 568、570 行。两份本地回执均 PASS 也未能证明唯一性，保留歧义处置。已排序后才从更后位置保留首个 BLOCK，未证实长摘要乱序。审核索引待适用时点核实。

### 整批代码-12 原件与处置

原任务登记第 12 轮、终端第 13 回合，固定 change_base，候选包同 T02 代码-13。`Batch-R12.md` SHA256 `33d027efb1e34dbed2d8dfd7fe8dd659cb584b7706a5b7a059dc4ce33c1dc8d1`。保留 PASS 和原分级。编号加业务词建议已做结构对照，未凭动词改判。两份本地回执均 PASS 时仍保留歧义。紧排署名缺独立依据时保留待核。原件所述已限定轮次与逐票两项发现有差异，依据原实现和本轮复现处置。索引待三项新审核结论齐备后核实。

### 整批代码-13 原件与处置

新任务 `6e23985a-c2ae-49b1-8c6b-7ad3333ebcca` 第 1 轮，固定 change_base，候选包同 T02 代码-14。`Batch-R13.md` SHA256 `73ee6404441667abad01f7cad2c47c001d642ca2f7c9842be89d1937fe75aad1`。实际直接读取整批差异 4,779 行，第 401–719 行另读同版源码，逐行比对相符。核过 H、N 摘录及 B17 依据，专项仅抽查。采纳字段边界注释建议。保留“第二轮 保存审核原文”的使用限制，按已有独立编号解释处理，未将其中可能的业务含义当作可自动判定的事实。缺少该标题下正式 AC-2 的专项对照仍作建议。真实重复回执仍保留歧义。索引待本轮审核结论齐备后核实。

### T02 逐票代码-15 与整批代码-14 的独立原件

Herdr 2.1 的三个独立可见任务均从新上下文开始，实际 Claude Opus 5.5 high，静态只读，实际调用限 Read、Grep、Glob。逐票两项各覆盖 12 片完整差异，整批 14 片。三份登记各第 1 轮。逐票 BASE 为 ticket_base，整批为 change_base。两项逐票各有一次 Grep 路径错误被拒，不计作读取成功。审核方未独立执行测试、重算全部摘要或逐读所有查询。

- Standards 原文 `Standards-R15-original.md` SHA256 `382d4c13e9665a20a6b620590fc23ecd022b02d5ab58a41269a26a4cf713385c`。首次因附加上下文保护未收。维护方修复后仅由原发起人收取一次，3,730 字节与预核和原生答复相同。原文写 PASS 和五条建议。内置条件计划提示进入上下文，未见写入，无法排除判断受影响。回执 `missing=plan_hook_effect`、`tool_errors=1`、`result=unverified`，不能计为通过或继续派工。答复后有 29 条空闲压缩相关记录，收件时 reported、认领未释放、历史及窗口保留。
- Spec 原文 `T02-Spec-review-original.md` SHA256 `4f1607848127c2474d2edb4bd3bfe889ab3e0e9ace3ee477f74d366169ef3d5e`。FAIL，唯一必修 H1 与原版实测一致，采纳。整批 `Batch-review-original.md` SHA256 `d23b8be2216e8bb1d74eb631da0d6d8bad5daa95bd5727dd0c3783e5df2effc4`，本地候选 PASS，不抵消 H1。两项均已核收，正常回收并保留原生历史，未重收。
- 交叉核对非阻断建议。保留完整参数名及现有调用链，旧的非正式缩写如 `--porc` 不受支持。净化环境后非默认位置的 Git 可能不可用，报告 HEAD 不可核，仍标明快照。未找到可达的其他异常泄露路径，不扩大异常捕获。分层证据列取自 Plan H04 对应的已存在结构（V606），不据此要求新模板。拆分 Report、状态类型和共享读取接口留作维护建议。本轮只处置原合同内的 AC-8，不用未核实原文放行。

### T02 逐票代码-16 与整批代码-15

- 负责人针对上一规范任务明确「确认该 UUID 无在途或后续自动动作，授权验证达标后仅释放旧认领」。核实原件、现场与预览后仅释放该项认领，保留窗口和原生历史。原判断仍未核实，未用它放行。
- 新候选 `7da1aad411ef39616b8d9440ac7278b62a23f2cb`，包 `edbff7136fd379deb08ed5ff81a1ed3ccedd8bc1b2b74f4855dd678fb42af893`。逐票 BASE `d85f350c56cb95269dc8b271d91aa8f1e9f80e46`，38 个提交、9 个文件。整批 BASE `8ccfb1ed6905974dbaf57509866df2ce9acb00b0`，46 个提交、12 个文件。以下原件位于本轮仓外附件 hr23-ac8。Herdr 2.1 三项全新可见会话均为 Claude Opus 5.5 high，实际只读，工具限 Read、Grep、Glob。各第 1 轮正式原文与原生答复逐字相同，回执均 match。审核者均未实跑命令。
- Standards `T02-Standards-review-original.md` SHA256 `f8e96c2089f57f12d13df44eaacb4ee0a09f4dd51ee4ad7656641c033a2dd3f0`。PASS。13 片差异全读，抽查日志。规范审核者提出一项非阻断维护建议。分层表头的具体列名逐字取自 #472 H04 V606 单一样本，缺少模板或分册定义，与 Spec 禁止按样本文字硬编码的要求存在张力。建议补充规范来源，或放宽为表头必备列加至少一个证据列。本次未改模板或识别逻辑。保留 Report 分工、冲突及完成检查重复、状态与元组类型、参数组合、命名和测试夹具依赖等维护建议。
- Spec `T02-Spec-review-original.md` SHA256 `810ed760036542407502ebf0693b0c6dc7c30df4ff68eeba05cca42f3ad2858a`。本地 PASS。重新计数 B19 的 140、154、93、153、185 字及关键原行。第 7 至 11 片改读终点合同、Verification 前 841 行及删除行。按原生读取核对，4,719 行中直读 3,916 行，检索 23 行，终点原文另对齐 649 行。余下 3 行文件头、3 行上下文、V859–983 历史审查记录 125 行未覆盖，未拿旧意见作判据。未独立核全部摘要或反证脚本。
- 整批 `Batch-review-original.md` SHA256 `ea8ba7f320565281da53723a47614641bd000d99ab24ced708b777715bf599a1`。本地 PASS。5,306 行中直接读差异 4,260 行，另 1,046 行对应新增 Verification 第 15–1060 行，已逐行核对其终点全文读取记录。一次目录外错误路径被拒绝，一次正则无效，均未获取查询结果。独立重新计数 B19，A 按原记录。原件称未在审核 HEAD 重跑文档检查，实施方另有 `postflight.log` 与 `handoff-check.log` 证明此 HEAD 双模式 gap 0。全套回归在包提交运行。
- 三方均未列硬阻断。已核帮助中 `*/`、`@` 与实际 `470-* 快照 xxxxxxxx` 不同，8 位值为输入摘要。编号共用 AC 列名时无单独后缀标记。完整选项兼容，缩写边界见 AC-11。两项列入确认点 2，未改受审代码。未证实有意外异常可误作 BLOCK，保留为风险。五题无字符余量，输出若变须重算。786 个早期夹具限制仍在，审核未独立回放全部查询。独立审查只覆盖本地阶段。

## 确认点 1 前的合同核对

- 方案-1 静态审查范围为基线至表中候选的 Spec、Plan、Summary。审核方未执行测试或诊断，未直接读取历史 Git 对象，未检查历史票现场。四个样本仅作方案依据。未将历史材料认作本票完成证据。
- 两项阻断均采纳其问题判断。B2 保留负责人讨论过的五题合计降幅、零基线不恶化与查询数不增加。允许两组使用可回查的原文短引，必要补查计数，不为达标放松判据。
- 其余六项一并采纳。离线校验与现场隔离，H04 明列限定结论，整票完成按非空图全部 done，留存操作序列原文，独立审核旧基线，N12 声明文件缺失退出 2。
- #470 的 H01 正式结果第 2913 行、回执第 1329 行和 T06 done 相冲突。H02 第 2963 行仍部分但 T06 已恢复进行中。#472 的 H03 第 482 行为历史表，H04 第 606–621 行为本票结果。此为规划时原文定位，不代替 T01 基线和 T02 回放。

- 方案-2 只复核方案-1 至方案-2 的修订及影响，含 Verification 增量和四个版本的固定摘录。两轮 Herdr 可见只读原件均已核收、校验并留存，审核职责结束，原生历史保留。原件 SHA-256 分别为 `feb14c8a17712899edb7389d064c47f4c7864c8c014f8bf4ea1a6726cfad6cda` 和 `aa29c367139618bb00b8b5bfca77c7453d176b722f0da4deaa9c481d2b42eae3`。
- 复审非阻断建议纳入原范围。T01 冻结计量时两组均将路径与行号前缀计入其余输出。T02 按短字段限制可引用任务状态和单项 AC 结果，不能安全展示时只给位置。缺现场祖先等仅在回执核对项记 REVIEW，不改正式结论的有无。未修改复审过的 Spec 和 Plan。
- 已有基线若十分精简，五题合计降幅仍可能不足。AC-12 继续按原判据执行，实际效果待测。审核未独立查证远端评论或执行回放。当前只做合同预检，文档检查 217 个变更目录、gap=0，判级 projected，路由无差异，未获启动授权。
