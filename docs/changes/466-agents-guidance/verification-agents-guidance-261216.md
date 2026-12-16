---
issue: 466
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/466
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
depends_on: []
status: pending
branch: change/466-agents-guidance
created: 2026-12-16
updated: 2026-12-16
---

# #466 验证记录

## 基线与范围

- broker `git.fetch.main` 后 `origin/main` 为 `e8db3f706bddff3abbacf7d7d648795b52c534e9`。分支 `change/466-agents-guidance`，唯一写者 Codex。
- 基线两份指令分别为 5103 和 5090 字节。批准稿以映射 spec 的两段原文为准。方案审核不替代实施、CI 或最终交叉审查。

## 方案阶段预检（确认点 1 前）

| 检查 | 结论 | 证据 |
|---|---|---|
| 合同预检（首稿） | PASS | `aisoft classify 466` 文档预检 OK，resolve-route 命中 R3/D4，无 differences，check-change-documents 无 GAP，parse_plan 读到 T01 |
| 首稿内存检查 | PASS | 基线文件与 Git 原文一致。提取两段候选，根 3557 字节，模板 4270 字节。按 smoke.sh 既有规则核对 26 个固定文本项、8 个二级标题。usage-bundle.py 的 replace_pointer 双向还原成功，指针 2756 → 1936 字节。未改实际文件，未跑完整 smoke |
| 复审稿 `4a55caf237b22ac37dbc002ea9cd355e84d93133` 合同预检 | PASS | `aisoft classify 466` 文档预检 OK。沙箱首试 broker 状态不可读，主机重跑成功。resolve-route 仍为 R3/D4、differences 为空，check-change-documents 共 214 项、gap=0。parse_plan 与验收解析器读到 T01 对应 AC-1 至 AC-6，records 读回既定 change_base 和空 tickets |
| 复审稿本地核对 | PASS | 基线两份生效文件无 diff。候选 A 3731 字节，B 4334 字节，其中指针 2000 字节。按原 smoke 脚本核对 26 项文本、8 个标题。内存双向 replace_pointer 还原原稿。以现行 resolve_route 对三个 provider 各核对 production 和 development 各自的 small、普通 complex、高风险 complex，共 18 组相符。未试用候选指令 |
| 旧版导出复现 | PASS | `git archive e8db3f70` 解到临时目录，再用 `usage-bundle.sh --platform-root <解包目录> --build <独立空目录>` 导出 1.27.0，摘要 cbee667b90bad02440270a6d67ae159a70b71043aa4e3c8468ef59e5d2af7caf。cmp 模板相同。旧包 --project-status 的 pin、工具、指针、模板四项 PASS |
| #466 远端元数据 | 部分 | broker 回读 type/platform、complexity/complex、spec-review，classify --verify 读回 projected。当前 typed 操作没有独立写入 Matt triage 类别及就绪状态的入口，未写这两个标签，未授权实施 |
| 治理步骤、新版本构建与隔离采用、全量测试、代码审查 | NOT RUN | 等待确认 |
| 已安装、项目采用、线上环境 | NOT RUN | 不在本票范围 |

## 批准与 G0 交接

- 2026-12-16 负责人在来源会话 `01a27eec-21d5-7772-9162-470a9bc49400` 确认「同意，按第二轮审核通过的方案开始实施 #466。」此前 Issue 评论 25020 和本文方案预检描述的是批准前状态。未授权推送、开 PR、合并、安装、真实项目采用或部署。
- **原写者交接记录**。经 broker 取回 main 为上述基线，Issue open。核实 owner、HEAD、工作树和批准稿，`resolve-route 466 --provider codex` 命中 R3/D4、无差异，`classify 466` 文档预检 OK，`check-change-documents` 检查 214 项、gap=0。在方案证据提交 `a5d091b176932e6dd4feb7e681f6dd5fb6964a02` 后，`6cb95afa518baf693020ab1b7320685e79a0f7c8` 仅将 summary.status 改为 approved。broker `gitea.issue.labels.set --number 466 --lifecycle approved` 后 `gitea.issue.read` 读回 approved、complexity/complex、type/platform。未绕过接口补写 Matt 标签。
- **原写者 G0**。从 `git show 4a55caf237b22ac37dbc002ea9cd355e84d93133:docs/changes/466-agents-guidance/spec-agents-guidance-261216.md` 提取两个 markdown 围栏，保留末尾 LF。仅写两份指令，`git diff --check`（含从整批基线检查）、`wc -c`、`shasum -a 256`、Python 字节比较、26 项文字、8 个标题、引用、指针双向还原、六情景静态核对、T01 与 AC 解析和三端 18 组路由检查均通过。起初临时断言只比较 sha256，查 `released_member` 后改为同时核对 pointer_sha256，复验一致。未改测试。
- **原写者反例与 STOP**。`bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main` 改前 VERIFIED 1.27.0，写入后退出 1，只报项目模板不匹配。提交 `861244af0e9693b3bce5d9ed5f3e3bbeb40638e6` 后核对仅两文件、工作树干净并停写，未开始 T01。
- **接手方实核**。新 Codex 会话 `01a27f16-93a2-70f0-9b59-4c281238b3f4`，本轮 `turn_context` 读回 `gpt-6.3-astra` / `max`。重读生效指令、README、03/04/06/08 相关章节、三项平台技能、执行适配、映射文档和 G0 diff。核实原 owner、exact 工作树和分支、G0 HEAD、干净状态及原审批提交，确认 R2 至交接 spec、plan 均未变。执行 `AISOFT_SESSION_ID="$CODEX_THREAD_ID" codex/tools/aisoft claim-worktree --branch change/466-agents-guidance --worktree "$PWD" --takeover` 返回 taken-over，owner 文件读回本会话。broker 再取 main 未变，Issue open、approved，无前置。
- **T01 启动**。本机三个平台技能与对应源码一致。Matt `~/.agents/vendor/mattpocock/current` 的 manifest 与源码相同，`aisoft_loop.matt_snapshot verify` 通过（37 个技能，v1.3.1，`24fe0ef7737efae15c87225755e9f6f5965e4888`）。按 manifest 读取 `skills/engineering/implement/SKILL.md` 执行 `$implement #466 T01`。用 `resolve-documents 466`、`resolve-route 466 --provider codex` 读回四份映射及 R3/D4，无 differences。`prepare-ticket 466 T01 --provider codex` 返回 prepared。下方唯一围栏保留整批基线和回执原值，回执文件 SHA256 为 `87112665a8ab9dd0b4c91225cb17e41a16fad5c10c4411e6ad8256abb59bcbe0`。只改 plan 图中 Status 和执行证据区，`prepare-ticket 466 T01 --provider codex --resume` 再验通过，语义摘要不变。

## T01 复验（接手方，source / local）

### 指令原文与流程

再次用 `git show` 提取方案-2 的 spec，比较工作树、G0 Git 对象和围栏字节。两端 `CLAUDE.md` 均保留 `@AGENTS.md`。按原 smoke 片段核对 26 项文字与 8 个二级标题，分册、路由表、ADR、README §5 和三个初始化模板可达。

| 对象 | 基线 → 现值（字节） | 现值 SHA256 |
|---|---|---|
| AGENTS.md | 5103 → 3731，低于 5120 | `440bedc732660cea22c385d7abc28cf9f4c111bdfbb4aa65995e74f299ad4cf9` |
| templates/project/AGENTS.md | 5090 → 4334 | `62d1598f95bbc5acbc83523792b8c4e690ab5a26504a6158e676308d5504bca5` |
| extract_pointer 两节 | 2756 → 2000，replace_pointer 双向还原全文 | `1ec6ccc871015b19645c5f58943f473711bb65bc9edef2c943734752e3a2052c` |

按 spec 六行逐项对照 03 §1/2/7/8、使用合同 §2、路由表、执行适配。用现有 `resolve_route` 在 Codex、Claude、Cursor 下各试两个阶段的 small、普通 complex、高风险 complex、证据不足，共 24 组。以下为合同静态对照和路由函数检查，未测模型成功率或 token 用量。

| 输入 | 复核结果 |
|---|---|
| 只读、证据不足 | 只读不启动。证据不足各端停在 R1 awaiting-triage。 |
| 局部恢复 | R5/D5，简版 spec、无 plan，批准后直接实现，保留 targeted 验证。 |
| 平台治理 | 本票 R3/D4，完整版、plan、两次确认、G0 后换写者与跨提供者审查。另以 small 请求分别加本票三个风险标记，逐个强制回到 R3/D4。 |
| 开发阶段 complex | 普通为 R2/D3 简版，高风险为 R2/D2 完整版，均有 plan、一次确认、full 验证。保留 projected、已绑定的审查与阶段审查要求。 |
| 失败与升级 | 两个不同普通原因自行排查。同根因连续三次交人，冲突、扩围、安全决策和验证不可靠等条件独立触发。 |
| 已批准、绿 CI、已合并 | 保留人合并、部署另授权、凭据和分支保护、回滚要求。 |

### 版本与隔离采用

- 在交接 HEAD 上重跑 `--verify --baseline-ref origin/main`，退出 1，仅 `templates/project/AGENTS.md` 与 1.27.0 不符。用 `bash codex/tools/usage-bundle.sh --release 1.27.1 --today 2026-12-16 --compatibility patch --notes '精简项目常驻指针，保留原有路由和确认点'` 追加后同命令通过。旧摘要 `sha256:cbee667b90bad02440270a6d67ae159a70b71043aa4e3c8468ef59e5d2af7caf`，新摘要 `sha256:267ed712b3d0767721b2690023e87cc367065a2f4db2097032a4c1d29c142a2e`。
- `usage/bundle.json` 增 649 行、删 0 行。前 36 条发布记录和 97 项成员定义逐项相同，顶层其余值不变。逐个对比相邻两版，唯一变化成员是上述模板，仅 sha256 与 pointer_sha256 两字段变化，均从文件和实际导出重算。两包各导出 393 个文件，只有 AGENTS.md、lock、内嵌发布历史和 provenance.json 改变。提交前导出的新包来源为 G0。提交 1.27.1 后在空目录重做整个导出、采用与负例，结果一致，新包 source_sha 为发布记录提交。旧包从归档导出，不含 Git 元数据，source_sha 为 unknown。
- 所有采用仅限临时目录。将整批基线归档解开，以旧包 `project/` 作本地 Git 仓库，加自定义标题、前缀和项目事实并提交，保留旧锁，无 remote。按状态行核对结果。采用时只替换两节，338 字节前缀与 2049 字节尾部逐字节保留，另更新三份版本元数据。

| 夹具 | platform-pin | tool-provenance | pointer-sections | change-templates |
|---|---|---|---|---|
| 新平台核旧 pin | PASS 1.27.0，另有 patch NOTE | PASS | PASS 1.27.0 | PASS |
| 1.27.1 采用后 | PASS | PASS | PASS 1.27.1 | PASS |
| 采用后篡改指针 | PASS | PASS | GAP | PASS |
| 完整旧包去锁 | GAP | GAP | GAP | PASS |
| 新版工具、旧指针去锁 | GAP | PASS | GAP | PASS |

首次临时断言把无锁预期的两项 GAP 当作全部。检查 `project_status` 和 `tool_provenance` 后确认，无锁会按最新版检查，完整旧包的内嵌发布历史与来源版本也落后。另用新版工具只换回旧指针并去锁，得到相应两项 GAP。两次均逐行核对，未改检查器或测试。

## 执行结果

单测与 smoke 在提交前的 1.27.1 内容上运行，随后按提交核对包、文档和范围。本地环境为 macOS，Python 3.14.4，测试采用 `LC_ALL=C`。发布记录提交 `4021b6f85b246b8b18d8c15a92a9cbd889a2c4d8`，验证与审查提交不改发布成员。包命令均从 `bash codex/tools/usage-bundle.sh` 调用，T01.checks 保存计划命令与证据对应关系。

| 检查 | 结论 | 证据 |
|---|---|---|
| 专项 | PASS | `bash codex/tests/test-usage-bundle.sh` 覆盖历史不可变、指针漂移和三端导出等。`bash codex/tests/test-project-check.sh` 70 例通过。 |
| 全量 runtime | PASS | 首次沙箱中 877 项有 18 个错误，全部为 127.0.0.1 测试夹具 bind 被拒。获执行许可后按原命令完整重跑，877 项全部 OK（240.356 s），退出 0。 |
| 完整 smoke | PASS | 首次外层沙箱禁止 test-aisoft-entry 的 sandbox-exec，预期 64 实得 71，套件退出 1。获执行许可后保留测试自身隔离完整重跑，退出 0，内含 877 项 OK（226.443 s），末行 Codex platform static smoke checks passed。 |
| 判级与文档 | PASS | `codex/tools/aisoft classify 466` 文档预检 OK。`classify --apply 466` 经登记 broker 投影，返回 no-op。`classify --verify 466` 读回 projected，type/platform、complexity/complex。`check-change-documents` 检查 214 项、gap=0。 |
| 范围 | PASS | 从整批基线核对每笔提交和工作树。spec、两份 G0 指令在 T01 未修改，未改技能、runtime、测试或 CI。本票无路线图和现场 E2E 行，按 03 §7 仅在审查通过后新增本票审查索引。 |

临时校验脚本曾把 Matt 目录摘要误作单文件摘要，改用平台自带快照校验器通过。另一次读取 shell 跟踪文本时遇到编码错误，以原始字节重读相同检查通过。Python 3.14 对既有 `test_host_access_complete_reads.py:215` 报转义 SyntaxWarning，未修改测试。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | PASS | 与批准稿逐字节一致，字节预算、标题、文字与入口检查见上表 |
| AC-2 | PASS | 六情景、24 组路由、3 组强制判级反例和原判级、路由、会话测试通过 |
| AC-3 | PASS | 模板双向还原、采用前后前缀与尾部、旧 pin、篡改和无锁逐行核验 |
| AC-4 | PASS | G0 反例、追加一个 patch、历史和成员对照、新旧包导出与验证 |
| AC-5 | PASS | 独立 G0 与交接，定向、全量、反例、文档及判级结果见上。固定提交后的遗漏与范围检查见下文 |
| AC-6 | 实际候选 PASS，待记录核对 | 两轮方案审查和独立代码审查均已完成，索引已登记。记录核对结论及最终 head 按 03 §7 只写 Issue 和确认点 2 候选 |

## 遗留风险与未完成项

**未执行与回滚**。此处止于源码和本地夹具。实际项目采用、全局安装、凭据和保护规则变更、部署均未执行。未推送或开 PR，required CI 和人工合并尚未发生。无数据迁移。合并前可停止交付，合并后若需回滚须另行受控恢复原文并追加恢复版本，保留已发布历史，由各项目自行采用。

### PR 阶段的 CI 证据（2026-12-16）

上段保留提交 PR 前的验证边界。确认点 2 后已创建唯一 PR #467，并在映射摘要回填 `status` 和 `pr_url`。两次推送的 `pushed_head` 均与各自预检的本地提交一致。两轮合并预览的 main 均为本票 `change_base`。

| 检查 | 实测结果 |
|---|---|
| [首推 3135 / 3577](http://gitea-ci.orb.local:3000/admin/aisoft-platform/actions/runs/3135/jobs/3577) | PASS，6 步通过，含完整 smoke 与 Linux helper。耗时 1836 秒。 |
| [回填 3136 / 3578](http://gitea-ci.orb.local:3000/admin/aisoft-platform/actions/runs/3136/jobs/3578) | FAIL，`8f0a636d6090742a0c07d3fa7f546667d4bee497`。smoke 在 mark-completed 通过后，apply-classification 报临时 `repo` 的 Git remote 无法匹配临时清单，步骤退出 4。Linux helper 跳过。 |

**本地对照**。在回填提交单跑 `LC_ALL=C bash codex/tests/test-apply-classification-labels.sh` 通过。对首推和回填两份 `git archive` 各运行同一脚本。每份先正常运行，随后分别模拟两种异常，撤销模拟后再按原样运行。四次正常运行均通过。负例只在临时夹具的 `Merge pull request 601` 阶段改变 Git 查询结果，分别让 `git remote` 读取失败、让 `remote get-url` 返回未登记的测试地址。两份归档的两种负例均复现同一错误和退出码 4。测试文件、判级工具及项目解析脚本与整批基线相同。

**结论与边界**。日志不能区分上述两种成因，正常运行未复现。该用例使用临时仓库、清单和模拟 broker，不读取本票摘要。保留失败记录，不改测试、CI、治理正文或发布包。合并仍须以最新提交的受保护检查为准。

## 固定候选与双轴审查

- 本地 `4021b6f85b246b8b18d8c15a92a9cbd889a2c4d8` 仅提交发布包。补录 plan 进度和验证后固定受审 HEAD `f0db41cf846ae772dc0a9a389ab42661a2063405`。执行围栏内 T01.checks 首项在提交前先检查当时的 HEAD（到发布记录）和工作区，以下是提交后对固定候选的再次核查。
- `codex/tools/aisoft review-candidate 466 T01 --head f0db41cf846ae772dc0a9a389ab42661a2063405` 机械检查 PASS。T01 从 `861244af0e9693b3bce5d9ed5f3e3bbeb40638e6` 起，2 笔提交、3 个路径。整批从 `e8db3f706bddff3abbacf7d7d648795b52c534e9` 起，7 笔线性提交、7 个路径。逐提交无越界，余下第 8 个路径为待追加的审查索引。两端 staged、unstaged、untracked 均空。忽略项只有派生视图、回执、归属元数据和 Python 字节码，回执已归档，无遗漏的交付文件。此检查不能探测未保存的编辑器内容。
- 按 Matt v1.3.1 `skills/engineering/code-review/SKILL.md` 分两个全新 Claude 会话并行阅读固定票据范围。相同候选包 `a87451fd5d04e1bf3538b4215d0b5ac7dd2de1b6d6c9dda48868e44a4efbe1d1`，两份任务收到的 Git diff 均为 49,930 字节，SHA256 `874496b114e62e5b6722155c363f6fc29c92b1a1c06d42944a777158fc36aef3`。核对 `hc get` 的实际任务参数和两份回复，`validate_reviews` 重新校验相同票据 BASE、HEAD、package_sha256 和两轴回执通过。再次比对整批 Git 差异与范围，未变。
- 审查均于 2026-12-16 在 Herdr「AISoft #466 · 实施审核」进行。会话工具限 Read、Grep、Glob，静态审查，测试结果引自实现方。写者用 `herdr-app ls`、`hc get`、`hc read` 核对会话可见、任务送达、`claude-opus-5-5`、状态栏 Opus 5.5 / high，用 `hc wait` 核对 done。此前两个启动进程停在额外目录信任提示，未送达审查任务，已取消，未代答提示。实际审查只在原工作树进行，固定差异随任务提供。

### Standards

`AISoft-466-T01-Standards`，`t1cp`，会话 `8dff90c7-d37c-492d-bcd9-78be7d1dc44a`，done，PASS，2 项 nit。未发现硬性规范违例，生成的 97 项成员快照属于既定格式。建议为未执行和回滚单独分节，并补足计划命令的完整调用。本记录按模板分节并补记命令。

### Spec

`AISoft-466-T01-Spec`，`t1cq`，会话 `332d095f-be58-44f3-9b54-f28ab034b250`，done，PASS，2 项低。建议区分提交前的检查与提交后核对的实际 HEAD，补全 `--project-status` 调用。前者见本节首两项，后者见下文。两轴均无阻断或实现改动。

### 隔离验证命令补录

围栏中的 command 沿用 plan 解析出的键。下列命令以 `$D` 代指隔离目录，`$P` 代指其中旧包的 project 子目录。第二次验证将基线目录复用于两个新空导出目录，基线引用不变。首个 status 在加入自定义事实并本地提交、仍保留旧锁时执行。采用后及仅改坏指针后各执行一次相同命令。两份去锁副本分别来自旧包以及带旧指针的新包。

```bash
git archive e8db3f706bddff3abbacf7d7d648795b52c534e9 | tar -x -C "$D/base"
bash codex/tools/usage-bundle.sh --platform-root "$D/base" --build "$D/before"
bash codex/tools/usage-bundle.sh --build "$D/after"
P="$D/before/project"
bash codex/tools/usage-bundle.sh --project-status "$P"
bash codex/tools/usage-bundle.sh --project-status "$D/old-unlocked"
bash codex/tools/usage-bundle.sh --project-status "$D/latest-unlocked-old-pointer"
bash codex/tools/usage-bundle.sh --adopt "$P"
bash codex/tools/usage-bundle.sh --project-status "$P"
```

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 / xhigh | e2a929af577e9995ea45cf83b16064d3f2b8db49 | FAIL | B1 补整批基线，B2 纠正目录去向。下方记录处置 |
| 方案-2 | Codex | Claude Opus 5.5 / xhigh | 4a55caf237b22ac37dbc002ea9cd355e84d93133 | PASS | 复审确认 B1、B2 均解决，N1–N5 均落实，未发现新阻断。补记复审稿检查见上表 |
| 代码-1 | Codex（T01 为 gpt-6.3-astra / max） | Claude Opus 5.5 / high | f0db41cf846ae772dc0a9a389ab42661a2063405 | PASS | 无阻断，3 条 nit、1 条 low。历史措辞和两份批准稿的提示保留，依据及处置见下文 |

### 方案-1 的证据与处置

- 2026-12-16，Herdr 可见空间 AISoft #466，终端 t1ck，Claude 会话 `2ad4f769-83c7-4dd7-ba2d-4b6fb11defbf`，任务 `AISoft-466-PLAN-R1`。状态 done，已核对任务、Opus 5.5 与 xhigh。BASE 即上方 origin/main。只读静态评审，未代跑测试。随后同会话复述首轮发现，不另计轮次。
- B1 依 review_candidate.py 把 change_base 写进下方围栏，整批必须包含 G0。B2 核对 README §5 只列文档导航，改正 spec 和候选 A 目录描述。
- N1 模板改为每个 Issue 交付 spec，small 不加技能义务。N2 补回准入问题、应用仓分支、两次确认、运维边界、自动化终点与回滚。N3 补回站点登记与不绕过治理。N4 写明无锁且指针旧的两项 GAP。N5 指定 G0 写者和基线导出方法。另将验收表逐项拆开，核对 Cursor 薄指针继续以项目内合同与 lock 为准。
- 首轮之后本地用三个 provider 各查六个项目路由组合，18 组 spec、plan、确认数均符合预期。仅核对现有路由，不是行为评测。

### 方案-2 的证据与处置

同一独立会话，任务 `AISoft-466-PLAN-R2`。整批 BASE 未变，受审 HEAD 见表。Herdr 的 `herdr-app ls` 和 `hc read` 核对到真实可见的 t1ck、任务及 Claude Code 的 “Opus 5.5 with xhigh effort” 运行标识，`hc wait` 返回 done。模型和推理强度由出方案方读终端确认。审查方只读复审文档，没有自行复核 Git 或运行命令。其提出的复审稿字节、预检、票据解析、旧包导出等由出方案方独立核对。此后仅追加本验证记录，未修改受审 spec、plan 或候选。

### 代码-1 的证据与处置

- 2026-12-16，另开 Herdr 可见只读会话 `53e1744f-1d30-4969-a618-7fe745cbbf61`，终端 `t1cr`，任务 `AISoft-466-CODE-R1`，done，PASS。整批 BASE `e8db3f706bddff3abbacf7d7d648795b52c534e9`，HEAD `f0db41cf846ae772dc0a9a389ab42661a2063405`。核对终端收到的整批差异为 93,053 字节，SHA256 `7e52fce2e066c5bbfacbc7e60089b7e8b5ee00cfb491bafac1211cb68d7dc01f`，与范围包一致。派单方核实实际 Opus 5.5 / high，审查方未自行读回推理强度。
- 审查方直接阅读整批差异、四份映射文档、两份指令、分册、ADR、使用合同、路由表及测试源码。逐行核对候选，六情景未见判级、升级、授权或审查要求放宽。模板后两节保留，追加版本及模板摘要字段相符，其余包成员只抽查首尾。G0、交接、基线及方案审查记录自洽。审查方未读 Git 对象或运行命令，字节与摘要、全量成员、实际提交范围、测试、采用、反例和判级读回以实现方证据为准。

| 级别 | 位置与发现 | 处置 |
|---|---|---|
| nit | plan 第 24 行仍写「当前尚未批准」，与执行证据区有时间差 | 保留方案时点的原文，避免改变 T01 语义摘要。启动依据为确认点 1、approved 和交接记录。 |
| nit | summary 第 83 行仍在等启动决定 | 属于批准前的判级说明。确认点 1 仅改 status，已读回 approved。遵守 PASS 后记录范围，本次不改 summary。 |
| low | 根文件删除 ADR 相对链接和 5 KB 自述，smoke 未自动检查 5120 字节 | README §5 保留 ADR 入口。D9 仍有效，本次实测 3731 字节，后续仍需审查预算。本票不改批准稿或测试。 |
| nit | 项目模板第 18 行未写明 project.json 与站点治理清单的优先级 | 沿用使用合同 §2，有项目声明时取其 change_control，否则取站点清单。未改变解析方式，不再改模板。 |

以上四项均不阻断，原样保留受审实现。按 03 §7，本提交只补 verification 和审查索引。票图为送审时的进度快照，记录核对完成前不预记完成。记录核对结论与最终 HEAD 只入 Issue 和确认点 2 候选。

## 执行证据

确认点 1 之前固定整批起点。T01 的 start 为接手后 `prepare-ticket` 生成的原始回执，起始三类工作树状态均为空。

```aisoft-execution
{
  "change_base": "e8db3f706bddff3abbacf7d7d648795b52c534e9",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 466,
          "branch": "change/466-agents-guidance",
          "owner": "01a27f16-93a2-70f0-9b59-4c281238b3f4",
          "worktree": "/Users/benque/.codex/worktrees/aisoft-466/issue-466-agents-guidance",
          "provider": "codex",
          "plan_path": "docs/changes/466-agents-guidance/plan-agents-guidance-261216.md",
          "semantic_hash": "eaaf8b5187c383c938a5d6f4233db28cacd5116a174c9c93c8e6ea7c13d8d8f7"
        },
        "ticket": "T01",
        "ticket_base": "861244af0e9693b3bce5d9ed5f3e3bbeb40638e6",
        "raw_plan_sha256": "b39b8a01abfda2c97ded41c16f0c06683e88730133047308a89474a78c1ba18e",
        "scope": [
          "docs/changes/466-agents-guidance/summary-agents-guidance-261216.md",
          "docs/changes/466-agents-guidance/spec-agents-guidance-261216.md",
          "docs/changes/466-agents-guidance/plan-agents-guidance-261216.md",
          "docs/changes/466-agents-guidance/verification-agents-guidance-261216.md",
          "AGENTS.md",
          "templates/project/AGENTS.md",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/466/issue-466-a1b1cf55c97169f3-eaaf8b5187c383c9.md",
        "scratch": ".superpowers/sdd/issue-466-a1b1cf55c97169f3-eaaf8b5187c383c9",
        "policy_sha256": "e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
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
      "checks": [
        {
          "command": "git diff --name-only e8db3f706bddff3abbacf7d7d648795b52c534e9 HEAD",
          "result": "PASS",
          "evidence": "整批从 e8db3f70 核对到受审提交，另查未暂存、暂存、未跟踪与忽略项"
        },
        {
          "command": "git diff --check e8db3f706bddff3abbacf7d7d648795b52c534e9",
          "result": "PASS",
          "evidence": "整批无空白错误"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --verify --baseline-ref origin/main",
          "result": "PASS",
          "evidence": "VERIFIED 1.27.1，摘要见版本与隔离采用"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --build <空目录>",
          "result": "PASS",
          "evidence": "新包 393 文件，AGENTS.md 全文与模板一致"
        },
        {
          "command": "bash codex/tests/test-usage-bundle.sh",
          "result": "PASS",
          "evidence": "发布包和三端导出用例通过"
        },
        {
          "command": "bash codex/tests/test-project-check.sh",
          "result": "PASS",
          "evidence": "70 cases"
        },
        {
          "command": "git archive <change_base>",
          "result": "PASS",
          "evidence": "将固定的 e8db3f706bddff3abbacf7d7d648795b52c534e9 解到独立空目录"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --platform-root <基线目录> --build <旧包空目录>",
          "result": "PASS",
          "evidence": "BUILT 1.27.0，旧包模板 cmp 一致"
        },
        {
          "command": "--project-status",
          "result": "PASS",
          "evidence": "1.27.0 旧锁和旧指针均通过，另有 patch NOTE"
        },
        {
          "command": "bash codex/tools/usage-bundle.sh --adopt <干净临时项目>",
          "result": "PASS",
          "evidence": "ADOPTED 1.27.1，4 个路径有变化，前后自定义字节保留"
        },
        {
          "command": "--project-status <临时项目>",
          "result": "PASS",
          "evidence": "采用后四项通过，篡改和两种无锁结果见夹具表"
        },
        {
          "command": "PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=codex/runtime python3 -m unittest discover -s codex/runtime/tests -t codex/runtime",
          "result": "PASS",
          "evidence": "877 项全部 OK（240.356 s），退出 0"
        },
        {
          "command": "bash codex/tests/smoke.sh",
          "result": "PASS",
          "evidence": "退出 0，内含 877 项 OK（226.443 s），末行 Codex platform static smoke checks passed"
        },
        {
          "command": "codex/tools/aisoft check-change-documents",
          "result": "PASS",
          "evidence": "214 项，gap=0"
        },
        {
          "command": "codex/tools/aisoft classify 466",
          "result": "PASS",
          "evidence": "文档预检 OK，R3/D4"
        },
        {
          "command": "codex/tools/aisoft classify --verify 466",
          "result": "PASS",
          "evidence": "projected，platform / complex"
        }
      ],
      "validation_sha256": "3ac3a4ab8bdcde7a147a1eef840e398c427767c3415525da636f0b0e5783903f"
    }
  }
}
```
