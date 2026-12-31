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
updated: 2026-12-31
status: pending
---

# Verification · #503 受控推送的精确路径容量

[Issue #503](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/503) · [判级与状态](./summary-git-scope-capacity-261231.md) · [Spec](./spec-git-scope-capacity-261231.md) · [Plan](./plan-git-scope-capacity-261231.md)

## 基线与范围

- 2026-12-31，上海。平台维护仓，站点项目 `aisoft-platform`。受控仓库读回为 `admin/aisoft-platform`，主分支 `main`。首次本地提交前整票 `change_base` 固定为 `34239b8c60dec0394aed29e2bf3f88e3ab454219`，创建时本地 main、origin/main、原远端主干和隔离树起点一致。保留原方案会话的唯一认领树与写者，未移交、未推送。合同版本以本次提交对象及外部交接为准，尚无执行候选 HEAD。
- 站点入口读回 Issue 号 503、ID 2122、`open`，唯一标签 `needs-analysis`。正文 SHA-256 `8d87e8ab6b25190a2115d52ed3b1afbf7a21e0ecf278892e1a653accdadc78d2`。无指派或评论。历史 PR 双遍读取 235 条，空终页均为第 6 页，开放 0 条，合并 231 条，未见本分支。未发现本票其他认领或未满足的前置 Issue。权限和待决项按 Spec 及 Plan V0、V5 处理。
- 路由来源为 `skills/aisoft-platform/references/route-policy.md`，SHA-256 `69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c`。本次合同会话据派单配置为 Codex `gpt-6.3-astra`、`max`，仅记录实际配置。三个本机技能 `issue-session-flow`、`aisoft-platform`、`aisoft-matt-workflow` 均与固定主干同字节。Matt 快照 v1.3.1（`24fe0ef7737efae15c87225755e9f6f5965e4888`）仓内和本机均通过清单核对，读取 `triage`、`to-spec` 和 `to-tickets`。未进入 `implement`。
- 证据分层参考知识库词条《编码智能体测试分层与实机证据》。按平台合同分别记录源码、本地、CI、安装、实际工具会话和现场。未实测项一律 `NOT RUN`。此处不包含私有对象、会话归属原件或业务资料。

## 编制依据

| 核对 | 结果与局限 |
|---|---|
| 立案时旧解析器 | 旧源码、Mac 安装模块、历史使用包样本分别对两组固定输入重现拒绝，共 6 次。另有每份 21 个内存边界样本。42 次线性提交的复核对应当时实测版本，后续文档增量按通报分列为 43 次对照，未重新执行。均不能证明修复通过。 |
| 现行机制 | `aisoft_main_integration.py` 的 `valid_path`、`scope`、`verify_history` 与 `broker.py` 两操作共用的发送前路径已静态核读。未见下游同义 256 条硬限。文档覆盖预检、增补对应、净差异候选及采用提示各有独立职责。没有以真实推送测试。 |
| 发布、安装和兼容 | 现行 1.36.0 为发布记录。固定历史对象 `4021b6f8` 的 1.27.1 与现行历史记录相符，复核随包入口、目标解析及共享模块的来源摘要。站点和项目来源分流见 V6。历史 Mac 字节证据不代表 VM、当前组合或旧 pin 已能通过。 |
| 角色校验 | 对基线 `_validate_roles` 做内存正反检查。Claude、Cursor 作为异方通过语法。Gemini 在任一审查位均拒绝。Codex 自审和任一审查位 `none` 均拒绝。语法不赋予维护层资格。仅核本机跨平台工具帮助和入口定义，未启动任何审查会话。 |
| 待决 | 现有默认异方停用。须核清 S1 资格和授权、开工原件的合规保管路径、预算裁定方式及兼容窗口。未正式指派、未投影、未批准。 |

## 执行结果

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
| AC-1 | NOT RUN | 待治理独立提交、停写和恢复证据。 |
| AC-2 | NOT RUN | 待候选两表逐项正反对照。 |
| AC-3 | NOT RUN | 待增补、历史授权时序及执行证据复验。 |
| AC-4 | NOT RUN | 待历史锚、逐次路径与完整 DAG 核验。 |
| AC-5 | NOT RUN | 待两操作、竞态、零传输与 NOOP 回执。 |
| AC-6 | NOT RUN | 待基准、峰值、进程和预算裁定。 |
| AC-7 | NOT RUN | 待兼容包与隔离双端回退演练。 |
| AC-8 | NOT RUN | 待双轴、跨方及安全审查、提交演练与正式交付读回。 |
| AC-9 | NOT RUN | 待正式安装、联验和真实来源复核。 |

## 交叉审查

尚无正式审查轮次。依适用条款在每轮记录实际 provider、型号、推理强度、完整版本、原件和处置。未开审不占轮次。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
