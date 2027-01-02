---
issue: 503
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/503
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - authorization
  - security
  - shared-core
  - platform-governance
  - artifact
depends_on: []
branch: change/503-git-scope-capacity
created: 2026-12-31
updated: 2027-01-02
status: pending
---

# Verification · #503 受控推送的精确路径容量

[Issue #503](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/503) · [判级与状态](./summary-git-scope-capacity-261231.md) · [Spec](./spec-git-scope-capacity-261231.md) · [Plan](./plan-git-scope-capacity-261231.md)

## 原稿基线与范围

- 2026-12-31，上海。平台维护仓，站点项目 `aisoft-platform`。受控仓库读回为 `admin/aisoft-platform`，主分支 `main`。首次本地提交前整票 `change_base` 固定为 `34239b8c60dec0394aed29e2bf3f88e3ab454219`，创建时本地 main、origin/main、原远端主干和隔离树起点一致。保留原方案会话的唯一认领树与写者，未移交、未推送。合同版本以本次提交对象及外部交接为准，尚无执行候选 HEAD。
- 站点入口读回 Issue 号 503、ID 2122、`open`，唯一标签 `needs-analysis`。正文 SHA-256 `8d87e8ab6b25190a2115d52ed3b1afbf7a21e0ecf278892e1a653accdadc78d2`。无指派或评论。历史 PR 双遍读取 235 条，空终页均为第 6 页，开放 0 条，合并 231 条，未见本分支。未发现本票其他认领或未满足的前置 Issue。权限和待决项按 Spec 及 Plan V0、V5 处理。
- 路由来源为 `skills/aisoft-platform/references/route-policy.md`，SHA-256 `69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c`。本次合同会话据派单配置为 Codex `gpt-6.3-astra`、`max`，仅记录实际配置。三个本机技能 `issue-session-flow`、`aisoft-platform`、`aisoft-matt-workflow` 均与固定主干同字节。Matt 快照 v1.3.1（`24fe0ef7737efae15c87225755e9f6f5965e4888`）仓内和本机均通过清单核对，读取 `triage`、`to-spec` 和 `to-tickets`。未进入 `implement`。
- 证据分层参考知识库词条《编码智能体测试分层与实机证据》。按平台合同分别记录源码、本地、CI、安装、实际工具会话和现场。未实测项一律 `NOT RUN`。此处不包含私有对象、会话归属原件或业务资料。

## 原稿编制依据

| 核对 | 结果与局限 |
|---|---|
| 立案时旧解析器 | 旧源码、Mac 安装模块、历史使用包样本分别对两组固定输入重现拒绝，共 6 次。另有每份 21 个内存边界样本。42 次线性提交的复核对应当时实测版本，后续文档增量按通报分列为 43 次对照，未重新执行。均不能证明修复通过。 |
| 现行机制 | `aisoft_main_integration.py` 的 `valid_path`、`scope`、`verify_history` 与 `broker.py` 两操作共用的发送前路径已静态核读。未见下游同义 256 条硬限。文档覆盖预检、增补对应、净差异候选及采用提示各有独立职责。没有以真实推送测试。 |
| 发布、安装和兼容 | 现行 1.36.0 为发布记录。固定历史对象 `4021b6f8` 的 1.27.1 与现行历史记录相符，复核随包入口、目标解析及共享模块的来源摘要。站点和项目来源分流见 V6。历史 Mac 字节证据不代表 VM、当前组合或旧 pin 已能通过。 |
| 角色校验 | 对基线 `_validate_roles` 做内存正反检查。Claude、Cursor 作为异方通过语法。Gemini 在任一审查位均拒绝。Codex 自审和任一审查位 `none` 均拒绝。语法不赋予维护层资格。仅核本机跨平台工具帮助和入口定义，未启动任何审查会话。 |
| 原稿待决 | 原稿记录默认异方已停用，当时尚无正式指派。S1 资格和授权、原件保管、预算裁定办法及兼容窗口均待处置。当时未投影、未批准。后续决定见下节。 |

## 2026-12-31 确认点 1 修订核查

原稿 `28c86f13e6e0e81da3e8e351f227c3e0095de25f`，Spec SHA-256 `8b61405043505ad2bb47a28bef85afd6b84462ba44b15e6b921074040a73aa14`。保留原勘查时点和版本。原调度的三项裁定及派单原件私下保留，公开只记适用结论。复核时主干仍为上述基线，原认领未变，Issue 身份、状态、标签与正文摘要同上。本轮仅在同一树修订四稿。

| 核对 | 结果与局限 |
|---|---|
| 人选与查重 | 负责人已指定 Gemini Neon 接替 Claude。受控查阅 269 张 Issue（13 开、256 关）及 235 个 PR 的标题与正文，复核相关治理记录及现行 03、08、ADR 和路由表。检索 Gemini、Neon、存量安全审查及 S1 资格，未见覆盖本票的有效依据。#499 仍在途，`d11b5061` 的 ADR 0005 候选仅适用于生效后新建的普通未绑定票，明确排除 S1。 |
| 资格与执行 | 基线角色正反核对同原稿。Gemini 两个审查位分别触发规则 3，Codex 自审及两个空缺审查位分别触发规则 6、7、9。当时只读工具的型号和强度限制见 `a863c836` 的 Plan V5，未核实际会话。正式异方与独立安全审查路径待平台补齐，未授权外发、未开审。 |
| 保管现状 | #502 仍为 `open / approved`，原勘查 G0 `c522b7a5`，本轮 G1 `e2ab4a3818665313f37574d7fbad8e9f9aa3596a` 仍仅含四稿，未见生效证据。基线纯内存样本只有引用时可被 `records` 解析，`completed` 因缺历史写者拒绝。此反例不能证明私下保管成功。V0 非敏感样本全链 NOT RUN，满足前不请批开工。 |
| 兼容缺口 | 静态核对 #501 `834bf85b` 的 `_references` 不接纳引用和增补同存。基线 `review_candidate.range_data` 会拒绝含合并的历史。按 V0 分别复验实际生效组合，未推定未来版本结果。 |
| 已定计划 | V4 同机至少三轮取最差，2.5 倍仅触发复查，绝对预算待 Ben 依实测裁定。V6 仅认可原站点实核组合。V1 治理提交即停写，T01 完成后新会话重读并核验授权交接。实测、兼容、安装、交接均 NOT RUN。 |
| 本轮合同 | Spec SHA-256 `c1cb9aff64cffb1055cea076e08481b2810cb556403d59d5140f41d030327463`，Plan 语义摘要 `2607d23bef5899773d9ad4af62f2af4e1b2e81e3cc7db2f1af277fde7d25a888`。沿用 24 项精确范围、各表 512 上限、九项 AC、两票依赖和 28 条验证命令。仍为 `spec-review`，无开工或交付授权。 |

## 2026-12-31 合同检查记录

本轮重新运行下表所列合同检查，口径与原稿相同。受限写入后四稿逐字读回，13 个共同字段及 12 处互链一致，路由差异为空。判级预检 `applied=false`，线上复核仍为 `projection-missing`（退出 1），不投影。全仓 229 个变更无文档缺口，本票证据仍为 PENDING。原稿至修订稿仅修改四稿，整票基线至修订稿仅新增同四稿。两段均核 `git diff --check`、路径与范围，未执行实施命令。

### 原稿检查记录

| Command / check | Result | Evidence |
|---|---|---|
| `publish_spec`、`publish_plan` | 已核 | 以受控读回的开放 Issue、当前分支与映射执行平台受限写入，再逐字读回。 |
| `parse_plan` | 已核 | T01、T02 均 pending，前者无依赖，后者仅依赖 T01。分别提取 8、20 条命令。未运行实施命令。 |
| `bash codex/tools/aisoft resolve-documents 503`、`PYTHONPATH=codex/runtime python3 -B -m aisoft_loop.cli resolve-required-documents 503 --repo .` | 退出 0 | 四个必需角色各自唯一且映射到本票同日期文件。 |
| `bash codex/tools/aisoft resolve-route 503 --provider codex` | 退出 0 | 生产 R3 + S1，D4 全版 Spec、必需 Plan，四文档齐。`frontier/max`、`spec-plan`、`full+reverse-proof`、`cross-provider+security`、两次确认，差异为空。 |
| `bash codex/tools/aisoft classify 503` | 退出 0 | 文档预检 OK。拟判 `platform / complex`，`applied=false`。 |
| `bash codex/tools/aisoft classify --verify 503` | 退出 1 | **projection-missing**。远端无类型与复杂度标签，仍仅 `needs-analysis`。本次无投影授权，保留差异，不记通过。 |
| `bash codex/tools/aisoft check-change-documents` 及 `--porcelain` | 退出 0 | 229 个变更，`change-documents` 和 `change-pr-url` 均 PASS，gap 为 0。 |
| `bash codex/tools/aisoft check-change-documents --issue 503 --evidence` | 退出 0 | 九项任务、方法与结论映射齐全。PENDING，九项均 NOT RUN。 |
| 本地交叉核对 | 已核 | 四份共同字段、判级块、十二处互链、九项 AC 与 T01/T02 一致。Spec 24 项互异且逐条通过 `valid_path`，覆盖四稿。两票提取的 28 条命令逐条以 `bash -n -c` 核语法，未执行。Plan 语义摘要为 `d7bc7dba98e9f59de1fa284e3f0075671c3a1a4c667dfe6806954e94182ddbe3`。 |
| T01、T02 | NOT RUN | 仅编制本地候选。没有开始回执、执行记录或完成声明。 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | 部分通过 | T01 治理、停写、重读和本人恢复通过，见下文冻结记录。T02 尚须验证交接及采用提示与实现一致。 |
| AC-2 | NOT RUN | 待候选两表逐项正反对照。 |
| AC-3 | NOT RUN | 待增补、历史授权时序及执行证据复验。 |
| AC-4 | NOT RUN | 待历史锚、逐次路径与完整 DAG 核验。 |
| AC-5 | NOT RUN | 待两操作、竞态、零传输与 NOOP 回执。 |
| AC-6 | NOT RUN | 待基准、峰值、进程和预算裁定。 |
| AC-7 | NOT RUN | 待兼容包与隔离双端回退演练。 |
| AC-8 | NOT RUN | 待冻结候选、安全实测、业务验收、提交演练与正式交付读回。 |
| AC-9 | NOT RUN | 待正式安装、联验和真实来源复核。 |

## 2027-01-02 最小修约与 V0

沿 `a863c83611a63360cc20a0acb8a0590a71a34165` 线性修约，原分支、归属、主线基线和 24 路范围未变。站点只读核实本票仍开放，入口标签及正文摘要同上。T01、T02 均 pending，无开工回执。仅获准修约、本地预检提交与两例隔离验证。

- 路由沿当前规则显式覆盖 `review`。#507 的 `a0fa8365` 仅作决定参照，未合入本基线。旧核查按各自日期保留。AC-8 按新 V5 核实际结果，未派审、未外发。
- 入口核查止于准入。#502 仍为 open / approved，G1 `e2ab4a38` 与主线仅差四稿。本站已登记操作未见适用的首件私存与独立复取入口。基线 `ticket_execution.py` 的 `prepare_ticket` 写本地缓存，`completed` 从持久 `start` 取历史身份并核原件。只留引用无法直接通过，内嵌原件违反本票公开边界。未核到能兼顾两者的已生效等效入口。没有取用邻票原件或用旧合成结果抵扣。
- Spec SHA-256 `0af179718120e09ce9f8ebbc9b954198204e23bb2391818308fa0eb2a85ac9f6`，Plan 语义摘要 `2122155ede2788251956215d01d49c51efd4cd4738175c253473e043753c6156`。两票验证命令原序保留。
- 重新执行上述映射、路由、判级和文档检查。四份角色齐全，R3 + S1 / D4，差异仅 `review`，实际卡为 `human-merge`。判级预检 OK、`applied=false`。`classify --verify` 仍返回 `projection-missing`（退出 1），未投影。全仓 229 项文档无缺口，九项 AC 均 NOT RUN。交叉核对 13 个共同字段、12 处互链、24 路原序、28 条命令语法与两个差异范围，均相符。

| 隔离样本 | 首件顺序及字节 | 恢复、完成及交接 | 独立复取和拒绝条件 |
|---|---|---|---|
| A | NOT RUN，缺适用入口，未启动 | NOT RUN，未产生可交接的完成记录 | NOT RUN，无首件可复取 |
| B | NOT RUN，前例未完成，未启动 | NOT RUN，未接手或恢复 | NOT RUN，未复取或验证拒绝 |

两例均无原件、引用或通过结论。待有适用入口、合法后任及独立只读取证方后按 V0 连续验证。真实开工仍须另批。

### 2027-01-02 后续实证 · SF-503-V0-270102

上表保留修约时点的判断。随后在同一隔离程序 `4f5d37bf5291`（锁 `8d51a24ca9e6`）用非敏感合成票面实调 CLI，连续两例完成 **2/2**。A、B 与独立核验方 V 分属三个原生会话。两例首件各 2169 字节，输出各 2224 字节，标准错误为空，退出码均为 0。每次首改前 V 均核对原件、独立留底、输出、缓存、顺序及权限。

- A 从 `d252ce079505` 启动，本人恢复、完成并停写。B 普通认领被拒，合法接管后从 `c55b1eab2698` 启动，沿用 A 的完成记录并本人恢复。初验误将三份派生视图列为不可变，核实均属预期刷新，未重跑恢复。
- 终点 `9130ffc4ab3f` 保留两例全链。V 实调 `verify_starts`，两份均为 `verified=true`、`completed=true`，复取前后无变化。重复启动、恢复重放、错键、无读权、实际撤权及跨人恢复未完任务均被拒。换件和缺见证仅在最终核验进程中各注入两项只读输入故障，均被拒，未改原件。
- 最终脱敏核验事实 SHA-256 `cc6a179ded381232c2fe5e91328f112737100a377a96c167862d84d70f6a253d`。结果仅限隔离样本，未启用站点，真实任务未启动，九项 AC 仍为 NOT RUN。#507 已合入主线 `e5ad64d9`，交付前须核兼容，本票起点不变。

### 2027-01-02 · 1.38.0 同版 V0 与整票起点

负责人已批准本票单独使用等效入口。整合受保护主线 `a096d3d9` 后，保留原合同 `f8f90547` 的 24 路原序授权和整票起点。真实任务按动作另取短时许可，每次首改前由独立只读方复取。

同版入口 `9f27b72aacdd` 连续完成两份非敏感隔离样本（2/2）。两份首件各 2168 字节，输出各 2223 字节，退出码均为 0。首改前分别复取，原写者各自恢复并完成。前例停写后合法交接，后例保留并消费前例记录。终点 `69f31b264a7e` 独立复取两份均已核实且完成，读前后无变动。普通认领、重复启动、恢复重放、跨人恢复未完成任务、无读权、错键和撤权均被拒绝。换件与缺见证仅在核验进程内以只读输入验证拒绝。

脱敏事实 SHA-256 为 `4e02c22331d6c9205f1cec0e51b6395331c26be8656a624a51d6f25139fd1938`。结论仅限 V0 隔离实证。九项 AC 均为 NOT RUN，未据此认定真实任务完成或站点启用。

```aisoft-execution
{
  "change_base": "34239b8c60dec0394aed29e2bf3f88e3ab454219",
  "tickets": {
    "T01": {
      "start_ref": {
        "issue": 503,
        "key": "c2a56a5a560a5bc80ff96e628ce643b4",
        "sha256": "399cdb0eedaf80f833f5c96858d72260dcae1f16a6fcfea11c707bf37b0d9db7",
        "ticket": "T01",
        "type": "execution-start/v1"
      },
      "base": "96a5390b310c395f29282849880d9237a029ac35",
      "head": "bc6761eeb351343d98cb7de7b5eeae516d870b2e",
      "semantic_hash": "2122155ede2788251956215d01d49c51efd4cd4738175c253473e043753c6156",
      "validation_sha256": "e91f466d7852bd3a9b06d72f8b0cca4e9238235c1fa25848e3a74c30ece7064d",
      "ac": {
        "AC-1": "PASS"
      },
      "checks": [
        {
          "command": "git diff --check",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 1 项退出 0，工作区无空白错误"
        },
        {
          "command": "git diff --cached --check",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 2 项退出 0，暂存区无空白错误"
        },
        {
          "command": "git diff --check \"${TICKET_BASE:?}\" \"${REVIEW_HEAD:?}\"",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 3 项退出 0，T01 起点至 G 无空白错误"
        },
        {
          "command": "git diff --name-status \"${CHANGE_BASE:?}\" \"${REVIEW_HEAD:?}\"",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 4 项退出 0，整票原始对照 58 路，扣除主线后净 8 路"
        },
        {
          "command": "bash codex/tools/aisoft resolve-documents 503",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 5 项退出 0，四份文档映射一致"
        },
        {
          "command": "bash codex/tools/aisoft resolve-route 503 --provider codex",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 6 项退出 0，生产复杂路由与开工策略一致，差异为空"
        },
        {
          "command": "bash codex/tools/aisoft check-change-documents --porcelain",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 7 项退出 0，文档及 PR 地址检查通过"
        },
        {
          "command": "bash codex/tools/aisoft classify 503",
          "result": "PASS",
          "evidence": "G bc6761eeb351 第 8 项退出 0，预检 OK，platform / complex，仅计划"
        },
        {
          "command": "bash codex/tools/aisoft review-candidate 503 T01 --head \"${REVIEW_HEAD:?}\"",
          "result": "PASS",
          "evidence": "同版等效入口核版本和范围，候选摘要 4a0ab3682dc1ae3d465f7d52818227c7273a0cbe2415e86688fd2a19fe360dfc"
        }
      ]
    },
    "T02": {
      "start_ref": {
        "issue": 503,
        "key": "957089aeb2dd5d8d3d9998fbbda41c13",
        "sha256": "9160e6bfb1bba1c997905647d4e63e65cd82a1fdd6ab6afe3325fa2136407502",
        "ticket": "T02",
        "type": "execution-start/v1"
      }
    }
  }
}
```

### 2027-01-02 · T01 治理提交与恢复

确认点 1 后按批准合同 `f8f905478c8a1f0b94b1c83b5b9a6aec76c7ce4a` 执行。T01 起点为 `96a5390b310c395f29282849880d9237a029ac35`。
独立只读方在首改前复取确认原件与留底一致，尚未完成。先以 `723e6a7d372e1dcbf6ccc5d339c54d4f9bffd5e0` 登记引用及图状态，
再单独提交治理变更 G `bc6761eeb351343d98cb7de7b5eeae516d870b2e` 并停写。新回合重读现行规则、合同和 G，核对原树、原写者、
24 路原序及分项授权。Codex 使用仓内技能及 1.38.0 同版等效入口 `9f27b72aacdd`，
本人在 G 仅执行一次 `--resume`，退出 0，返回同一引用。首件与缓存未变。

G 仅改授权第 5 至 8 路。03 规定两表独立计数、锚点和逐次增补，06 区分传输前拒绝与写入不明；
使用合同和采用说明保留旧版每表 256 条的限制，扩容版每表 512 条，预留四份文档后的 508 条只用于估算提示。
本阶段未改运行代码、路由策略、权限或使用包，未证明扩容生效。

八条计划命令均在 G 退出 0。按同版入口另核 `review-candidate`，机械校验通过。整票原始对照含主线变更，
按受保护主线 `a096d3d9d45886ca20986eff66009d5e8d6e9cc8` 核对一次双亲整合及八笔普通提交，净八路。T01 两笔提交净六路，
含两份执行记录和四份治理材料。起始与冻结时均无暂存、未暂存或未跟踪改动。四份忽略文件为首件缓存及三份
派生视图，均已核对，交付无需纳入这些私件。本次命令行写入均已提交，工具对编辑器未保存内容返回 `UNKNOWN`。
未派审，机械结果不作审核结论。T02、CI、业务验收、发布和现场验证均待办。

冻结命令及输出的受控清单 SHA-256 为 `f0d5b0f4ebb7581353ba717d78cf59d800aedeb67ba141cc64c5107b2ae4f283`。以下完成记录仅覆盖 T01 职责。

## 交叉审查

未执行，不记通过。原人选与资格记录仅供追溯，依本轮决定取消强制模型审核及派审前置。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
