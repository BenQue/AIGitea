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
updated: 2026-12-19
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
      }
    }
  }
}
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 技能与样本 | 进行中 | 原对象及检索基线已封存，技能改后验证和独立审核待执行 |
| T02 实施与反证 | NOT RUN | 依赖 T01 完成及调度核收 |
| 新诊断回放、A/B 比较、新包、代码审查及完整回归 | NOT RUN | 方案审核不证明实现 |
| PR、CI、合并、重装、送达及归档 | NOT RUN | 按交付时点另核 |

### T01 启动与边界

- 在 SF-P0-DESIGN-261217 核实负责人对正式 Spec、Plan、四角色、Max 及限定通信的直接批准和前一确认候选。Spec、Plan 与方案-2 一致。#474 正文和评论 25524、25525 均早于批准。broker 读回 open、approved、type/platform、complexity/complex。沙箱内首次读取报 TRANSPORT_ERROR，受控重读成功，`aisoft classify --verify 474` 为 projected，未改标签。
- 按 03 §1 在干净的交接 HEAD `b3c325f6102cf5d48e418f3ef50469d45ffc09ac` 接手，`claim-worktree --takeover` 返回 taken-over，标记与本轮会话匹配。Codex 实际 `gpt-6.3-astra` / `max`。本机 Matt `implement` v1.3.1 以仓内 manifest 校验 37 项。平台、Matt 适配、会话技能和路由、执行适配与起点源码逐字节相同。平台源入口 `bash codex/tools/aisoft`，`resolve-route 474 --provider codex` 命中 R3、G1、D4，无差异。
- `prepare-ticket 474 T01 --provider codex` 为 prepared，上方仅存原始 start 对象，文件 `.superpowers/aisoft/474/T01.json` SHA256 `9c7eedd0614fc30762884ebb6e371de5a5dc454be630bfe7542d033a35843942`。下文只冻结输入、旧检索和判据。治理提交后 STOP，原 owner 新一轮重读并以原回执恢复后再验收。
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

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | T01 改后待核 |
| AC-2 | NOT RUN | T01 改后待核 |
| AC-3 | NOT RUN | T02 待启动 |
| AC-4 | NOT RUN | T02 待启动 |
| AC-5 | NOT RUN | T02 待启动 |
| AC-6 | NOT RUN | T02 待启动 |
| AC-7 | NOT RUN | T02 待启动 |
| AC-8 | NOT RUN | T02 待启动 |
| AC-9 | NOT RUN | T02 待启动 |
| AC-10 | NOT RUN | T02 待启动 |
| AC-11 | NOT RUN | T02 待启动 |
| AC-12 | NOT RUN | T02 待启动 |
| AC-13 | NOT RUN | T02 待启动 |
| AC-14 | NOT RUN | T02 待启动 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high | 319e2a5860482dec214c3f00fb9640375fb8a77d | FAIL | B1 以唯一任务 done、回执 PASS 和正式部分结论识别冲突，正文分段不免。B2 明确逐字引文与推断计数、零基线、必要补查和未达标处置。修订交原审核方复核。 |
| 方案-2 | Codex | Claude Opus 5.5 high | 7e765f699a1aaef1ccc4222c05bd89b614870a26 | PASS | 增量复核确认 B1、B2 与六项建议已解决，无新增阻断。三项非阻断建议按下文在既有任务中处理。 |

## 确认点 1 前的合同核对

- 方案-1 静态审查范围为基线至表中候选的 Spec、Plan、Summary。审核方未执行测试或诊断，未直接读取历史 Git 对象，未检查历史票现场。四个样本仅作方案依据。未将历史材料认作本票完成证据。
- 两项阻断均采纳其问题判断。B2 保留负责人讨论过的五题合计降幅、零基线不恶化与查询数不增加。允许两组使用可回查的原文短引，必要补查计数，不为达标放松判据。
- 其余六项一并采纳。离线校验与现场隔离，H04 明列限定结论，整票完成按非空图全部 done，留存操作序列原文，独立审核旧基线，N12 声明文件缺失退出 2。
- #470 的 H01 正式结果第 2913 行、回执第 1329 行和 T06 done 相冲突。H02 第 2963 行仍部分但 T06 已恢复进行中。#472 的 H03 第 482 行为历史表，H04 第 606–621 行为本票结果。此为规划时原文定位，不代替 T01 基线和 T02 回放。

- 方案-2 只复核方案-1 至方案-2 的修订及影响，含 Verification 增量和四个版本的固定摘录。两轮 Herdr 可见只读原件均已核收、校验并留存，审核职责结束，原生历史保留。原件 SHA-256 分别为 `feb14c8a17712899edb7389d064c47f4c7864c8c014f8bf4ea1a6726cfad6cda` 和 `aa29c367139618bb00b8b5bfca77c7453d176b722f0da4deaa9c481d2b42eae3`。
- 复审非阻断建议纳入原范围。T01 冻结计量时两组均将路径与行号前缀计入其余输出。T02 按短字段限制可引用任务状态和单项 AC 结果，不能安全展示时只给位置。缺现场祖先等仅在回执核对项记 REVIEW，不改正式结论的有无。未修改复审过的 Spec 和 Plan。
- 已有基线若十分精简，五题合计降幅仍可能不足。AC-12 继续按原判据执行，实际效果待测。审核未独立查证远端评论或执行回放。当前只做合同预检，文档检查 217 个变更目录、gap=0，判级 projected，路由无差异，未获启动授权。
