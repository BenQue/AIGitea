---
issue: 496
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/496
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - external-contract
  - security
  - shared-core
  - platform-governance
depends_on: []
branch: change/496-pr-list-capacity
created: 2026-12-26
updated: 2026-12-26
status: in-progress
---

# Verification · #496 完整 PR 清单

[Issue #496](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/496) · [判级与依据](./summary-pr-list-capacity-261226.md) · [Spec](./spec-pr-list-capacity-261226.md) · [Plan](./plan-pr-list-capacity-261226.md)

## 基线与范围

- 合同起点 `origin/main` 与工作树初始 HEAD 均为 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。此处仅记录起点。尚无实施候选、实审 HEAD、推送回执或 PR。
- 建票前基线（北京时间 2026-12-26 20:21:38，已安装站点入口）。`all` 与 `closed` 均退出 20，stdout 为空，stderr 为 `READ_SCAN_BOUND` 完整输出越界，stderr SHA-256 前缀均为 `3871b98bd22a`。`open` 退出 0，双遍终页均为 1，条数为 0，stdout / stderr SHA-256 前缀分别为 `37517e5f3dc6`、`7ed29264dc57`。对应立项保管目录下 `read-checks.json` 和三组 `pre-issue-<state>.stdout/.stderr`。仅为旧故障观察，不证明完整历史、取得当前发布许可或候选已达标。
- 负责记录 AC-1～AC-8。实现、独立复核、真实提交与 CI、另批现场各按发生阶段追加。每项注明命令、预期、实际、版本、环境、退出码、原件定位、摘要与限制。正文和敏感数据只在获准位置保存。不得用合同检查代替执行证据。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 · V0/V1 判据、版本、治理差异与交接 | in-progress | 已接手并取得开始回执，见下方 T01 开始记录。 |
| T02 · V1/V2 旧版对照、混合及边界样本 | NOT RUN | 尚无候选和实测。 |
| T02 · V3 完整性、回执、CLI 与告警 | NOT RUN | 待获准执行。 |
| T02 · V4 资源、隔离、时间及拒绝路径 | NOT RUN | 未测峰值，未启动并发或压力测试。 |
| T02 · V5 范围、回归、整票与包历史 | NOT RUN | 等待固定版本。 |
| T02 · V6 隔离推演、V7 源码逆向与再应用 | NOT RUN | 待获准执行。 |
| 确认点 2 后的查重、H0、原号、H1、事件 CI 与人工合并 | NOT RUN | 无提交或合并事实。 |
| V7 合并后逐机核实、回退和重装 | NOT RUN | 另需安装及现场许可。 |

### 资源证据记录方法

依 Spec D3、Plan V4。逐次保存组别、样本/版本摘要、重复序号、系统/解释器、PID、每遍实收字节、最大页、输出字节、原始回执摘要、内部和端到端耗时、并发交集、各进程峰值及单位、同次四峰之和、预期与实得、拒绝位置和结论。每组三次，保留失败、缺项、中位数及最差值。触及 80% 记录原因、余量与处置。不得将静态估算、虚拟时钟或 CI 的其他主机结果当成本机实测。

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | T02 · 旧版拒绝与新版完整成功、500 条逐项对账。 |
| AC-2 | NOT RUN | T02 · 三项各自少一、等于、超一字节，计入空终页与换行。 |
| AC-3 | NOT RUN | T02 · 双遍、计数、完整性及漂移。 |
| AC-4 | NOT RUN | T02 · 三状态、分页、4,950 条与非法数据。 |
| AC-5 | NOT RUN | T02 · CLI、双流、读者兼容及损坏拒收。 |
| AC-6 | NOT RUN | T02 · 峰值 RSS、两路隔离、时限、观察线与权限反证。 |
| AC-7 | NOT RUN | T01 的判据和交接、T02 的完整候选、回归、逆向验证、提交推演及复核分别记录。 |
| AC-8 | NOT RUN | 合并后另批逐机进行。实际提交端、其他主机及下游采用分别判断。 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|

跨提供方审核为 `NOT RUN`。上表只收真实跨方轮次。同提供方的隔离会话采用下节列示的甲票专项安排。

## 甲票专项复核与负责人裁决

| 环节 | 当前结论 | 取证要求 |
|---|---|---|
| A · 方案第 1 轮 | FAIL | 2026-12-26。出方案方 Codex，独立只读复核方 Codex A（`gpt-6.3-astra` / `max`）。A-R1-01、A-R1-02 阻断确认点 1，A-R1-03～06 为补强建议。详见下节。 |
| A · 方案第 2 轮 | PASS | 2026-12-26。原独立只读 Codex A（`gpt-6.3-astra` / `persistent`）。首轮六项全部解决，原两项阻断解除。两项后续核验见本节末，均不阻断确认点 1。 |
| B · 候选 | NOT RUN | 逐票完整 BASE 和 HEAD，Standards 与 Spec 分列，再列整票覆盖及遗漏检查。 |
| C · S1 安全 | NOT RUN | 与 B 一一对齐冻结版本，单列安全反例、实测原件、未覆盖项与结论。 |
| Ben · 确认点 1 | 已批准 | 2026-12-26。批准本版合同和 R3 甲票安排，按 Plan 启动 T01、满足交接条件后接续 T02。详见下方启动记录。 |
| Ben · 确认点 2 | 未批准 | 分列实际复核局限和风险、适用时的历史缺口与竞态、唯一 PR 与限定回填授权。 |

原报告、实际模型与强度、角色回避和覆盖范围依 Plan V5 核实。若仅追加合规记录，原复核者对最终版的核对留在确认材料和本票评论，不在本文件递归追加。专项签发与建票许可不代替上述结论。

### A · 方案第 1 轮核收

- 依据 Summary 所引 R3 甲票专项决定。标识 `SF-P1-496-CODEX-A-R1-261226`。发送与收件均核实原生会话身份、实际模型和推理强度。复核者未参与方案、调度、实施或交付，不兼任 B、C。报告原文由 P1 按标识保管，SHA-256 为 `18256724aa76c076ca8c311e049b644c430e5899d45e2f4184f69777ec9867fe`。
- 送审起点 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。四份合同均为该起点上未提交文件，按文件摘要核实，不将起点当作包含合同的提交。送审清单 SHA-256 为 `acb7af501de24f2c031e5674b2e86505e60989edd9e60d15acf5ab43609a85ac`。送审及收件时四文件均一致。本次核收后只补本节及 A 的结果行，Plan 执行证据区保留送审时点。
- 送审文件摘要（SHA-256）如下。

| 文件 | 送审原版 |
|---|---|
| Summary | `1a72e16a45406076340c345d9cc28ca4564e6eab29c322e24667bb9a023de680` |
| Spec | `887271304e2175fa3a03b1ce0c6ffdea4d45d5010ff7c661e80536ef0d7ca479` |
| Plan | `4ccbe7886193955e75302df5ba1405460565911f7591f36b30c5d7fb3030e896` |
| Verification | `1f1ab05c9f0a6ed86c564f65d0f97ced7dd832bf3a9a609b168b022a6de0153f` |

| 发现 | 首轮意见 | 核收时处置 |
|---|---|---|
| A-R1-01 · 高 | T01 治理提交即停，尚缺原写者重读、核验、落完成回执及更新任务图的明确顺序。含 Plan 的提交不满足纯记录核对条件。 | 阻断，未解决。不得让 T02 接手未完成票。 |
| A-R1-02 · 高 | 创建入口可直接返回已有 PR。原号、分支、H0、正文等相符不足以判明创建归属。 | 阻断，未解决。来源不明应停写对账，不回填、不二推、不补发。 |
| A-R1-03 · 中 | 累计多一字节与最后数据页余额不足须分别构造，区分计划字节和实收字节。 | 非阻断，待合同完善。 |
| A-R1-04 · 中 | 补默认分块传输路径的资源测量，避免替代传输遗漏缓冲和拼接峰值。 | 非阻断，待合同完善。 |
| A-R1-05 · 低 | 区分本票实际取证对象与共享实现的动态项目、仓库、身份绑定。 | 非阻断，待合同完善。 |
| A-R1-06 · 中 | 推演主线前进时的线性历史限制和已完成票祖先关系，保留强制入口停点。 | 非阻断，待合同完善。 |

本轮只判断合同。资源预算、80% 观察线、S1 分工与 AC-8 后置安排获认可，未作实施验证。结论为 **暂不进入确认点 1**。方案复核已用 1 轮，余 1 轮。未启动二轮、B、C 或开发。未执行的跨提供方审核、验收和授权仍按上表分别记录。

### A · 方案第 2 轮核收

**2026-12-26，PASS。** 按 R3 甲票专项决定复核修订后的正式合同。首轮结论保留，以下为本版结论。原 A 已完成两轮，未决的确认点 1 阻断为零。此前因缺本轮冻结清单而暂停的版本核验未形成正式结论，补齐清单后在原会话接续本轮。

- 原生会话和原报告均已核实。原 A 声明未参与编写、调度、实施或交付，不兼任 B、C。送达和核收时均读回模型 `gpt-6.3-astra`、`reasoningEffort=persistent`。按实登记，保留 Summary 原路由和首轮实际配置。
- 标识 `SF-P1-496-CODEX-A-R2-261226`。原文与送审副本由 P1 按标识保管。报告 SHA-256 为 `0fc06b5cc293a7627293ec57388326564ad013f06404d353df0acb68812f8b24`，冻结清单 SHA-256 为 `6cf5063a093d96ec8db78d376008046a7672538709b9ef26722a144db9478dbb`。
- 工作树起点、收件时 HEAD 与主线均为 `1430cc42a4d8af1ed89a7513d626afa3511ef633`。以下四份未提交文件按字节核收，Plan 语义摘要为 `ddb1839ba000f9df1b5d5d3ccadf45b8accbf3ccbef2b107f9a866b15292ec12`。收件后仅在本文件补本轮结果行和本节，Spec、Plan、Summary 保留送审原文。原文中的待复核说明反映送审时点。

| 文件 | 本轮送审 SHA-256 |
|---|---|
| Summary | `1a72e16a45406076340c345d9cc28ca4564e6eab29c322e24667bb9a023de680` |
| Spec | `7ccef63afa9cd7ca8bed2498bcaf46eb24dff2b91323e8486b5874b4c18ecb8c` |
| Plan | `6cc124d3204e34608adf7528ef119e1ef12d70f0c87a4629cdaf34fc0fde2ea3` |
| Verification | `04efda523d9455223a71836fc9c5c5fea852c3351906e93f1bb03928a2caa8fb` |

| 首轮发现 | 本轮认定 | 核验依据 |
|---|---|---|
| A-R1-01 · 高 | 阻断解除 | Plan V0、V5。治理提交 G 后停写，原写者重读并恢复。G 实审通过后形成完成记录 R。R 含 Plan 状态变化，须再次实审，交接另核。 |
| A-R1-02 · 高 | 阻断解除 | Plan V6。调用、实际 POST 和原号归属分别取证。无法排除旧项或其他来源时只读对账，禁止回填、二推或补发。 |
| A-R1-03 · 中 | 已解决 | Plan V2。分开验证第二遍空终页与最后数据页的拒绝位置。 |
| A-R1-04 · 中 | 已解决 | Plan V4。离线驱动实际默认分块读取、缓冲和拼接，计入资源测量。 |
| A-R1-05 · 低 | 已解决 | Plan V3、V4。现场限本票，以第二个合成项目核共享读取的动态授权绑定。 |
| A-R1-06 · 中 | 已解决 | Plan V5。主线前进时同时核祖先关系、线性历史与完整范围，冲突在改写或推送前停。 |

**两项非阻断意见均采纳。** 沿已审合同执行，由 P1 随交接传达，原件和实得结果留待 T02 记录。

| 发现 | 适用环节及处置 | 当前状态 |
|---|---|---|
| A-R2-01 · 中 | V6、AC-7。离线核 H1 后实质 CI 返修。回填将 Summary 置为 `pr-open`，现有候选检查要求 `approved`。需改代码或测试时先查能否合法重新实审，入口不接受即停写，保留原号和真实状态交 Ben。不得倒改状态、删地址、沿用旧结论或跳过复审。正常 H1 限定核对仍按原约定。 | NOT RUN |
| A-R2-02 · 低 | V2、AC-2。第一遍完整输出达到 8,388,609 字节而拒绝时，留两遍计划输入长度、第一遍实收和第二遍未请求事实。另用仅第二遍越界的样本核两遍实收及拒绝位置。 | NOT RUN |

本轮仅为独立方案复核。现有程序、测试文本和历史原件只支持设计判断。八项验收、B 候选复核、C 独立安全复核、跨提供方审核及实际提交均未执行。确认点 1 待 Ben 决定专项适用、合同与启动，确认点 2 及安装另行办理。

## 确认点 1 · 合同与启动

2026-12-26，Ben 在原 P1 会话直接批准本版 Spec、Plan 及 R3 甲票安排，授权按 T01 → T02 交接、独立复核和验收。A-R2-01、A-R2-02 随既定 V6、V2 落实。候选材料 SHA-256 为 `dd21c29821b8eb3f6164b6c4f1fb51f8f8ecf03f3a589c581f27f79e61597a5e`。原件由原 P1 保管。批准前再次核对分支、四文档、Issue、原件和主线，文档预检 OK，判级读回 `projected`。

| 批准前文件 | SHA-256 |
|---|---|
| Summary | `1a72e16a45406076340c345d9cc28ca4564e6eab29c322e24667bb9a023de680` |
| Spec | `7ccef63afa9cd7ca8bed2498bcaf46eb24dff2b91323e8486b5874b4c18ecb8c` |
| Plan | `6cc124d3204e34608adf7528ef119e1ef12d70f0c87a4629cdaf34fc0fde2ea3` |
| Verification | `d0a57582ad7b98fc006a075cb28d891885c56d28370e2e526761904dfe3cbc70` |

本次只登记批准和整票起点。T01、T02 的开始与完成回执分别由实际写者取得。实施、交接与 B、C 复核按批准的 Plan 办理，执行会话仅向原 P1 回报本票获准事项。确认点 2 前不得推送或创建 PR，合并由人操作，安装及现场核验另批。

### T01 开始记录

2026-12-26 22:41（北京时间），T01 由独立的原生 Codex 执行会话接手，实际配置为 `gpt-6.3-astra / max`。原写者已停写，没有在途操作。接手时工作树干净，合同提交 `83d3ae71ddfd78f3b3030cabb9eb57ced6519314` 为本票 `ticket_base`，唯一父提交为整票 `change_base`。主线与整票起点相同，未见同号远端分支。核实 Issue 开放且为 `approved`，正文、评论和批准版本一致，判级读回 `projected`，文档检查无缺口。

- 执行入口取自已核验的 Matt v1.3.1（`24fe0ef7737efae15c87225755e9f6f5965e4888`）的 `implement`。平台、Matt 适配及 `issue-session-flow` 的本机副本与合同提交的对应源文件一致。执行回执列出仓内快照，其中的历史版本未用于执行。
- `bash codex/tools/aisoft claim-worktree --branch change/496-pr-list-capacity --worktree "$PWD" --takeover` 退出 0，返回 `taken-over`，归属读回与下方写者一致。`bash codex/tools/aisoft prepare-ticket 496 T01 --provider codex` 退出 0，返回 `prepared`。原始回执与缓存逐项一致，已核策略、九个范围路径及 Plan 全文和语义摘要。原件见 T01 会话保管目录 `496-T01-G` 中的 `10-takeover.stdout`、`11-owner-readback.json`、`12-prepare.stdout` 和 `13-start.json`，最后一份 SHA-256 为 `00b42573b9bdb47ec66d0b77739c2175a876f55f399b7fff5cc0addf55d6384b`。
- 此次仅登记 T01 `in-progress` 和开始回执。Plan 执行证据段保留送审时点，当前任务状态见任务图。T01 仅承担 AC-7 的治理与交接部分，治理提交后须停写。固定版本验证、B 和 C 的同版复核、完成记录及交接尚待办理。T02 仍为 `pending`。

## 执行回执

```aisoft-execution
{
  "change_base": "1430cc42a4d8af1ed89a7513d626afa3511ef633",
  "tickets": {
    "T01": {
      "start": {
        "identity": {
          "issue": 496,
          "branch": "change/496-pr-list-capacity",
          "owner": "01a2b2c8-dbd0-7f70-a694-f6b206a1ff92",
          "worktree": "/Users/benque/MyDocs/AISoftPlatform/worktrees/issue-496-pr-list-capacity",
          "provider": "codex",
          "plan_path": "docs/changes/496-pr-list-capacity/plan-pr-list-capacity-261226.md",
          "semantic_hash": "ddb1839ba000f9df1b5d5d3ccadf45b8accbf3ccbef2b107f9a866b15292ec12"
        },
        "ticket": "T01",
        "ticket_base": "83d3ae71ddfd78f3b3030cabb9eb57ced6519314",
        "raw_plan_sha256": "6cc124d3204e34608adf7528ef119e1ef12d70f0c87a4629cdaf34fc0fde2ea3",
        "scope": [
          "docs/changes/496-pr-list-capacity/summary-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/spec-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/plan-pr-list-capacity-261226.md",
          "docs/changes/496-pr-list-capacity/verification-pr-list-capacity-261226.md",
          "06-运维手册与踩坑集.md",
          "codex/runtime/aisoft_host_access/broker.py",
          "codex/runtime/tests/test_host_access_complete_reads.py",
          "usage/bundle.json",
          "docs/governance/review-evidence-index.md"
        ],
        "initial_state": {
          "staged": {},
          "unstaged": {},
          "untracked": {}
        },
        "derived_plan": ".superpowers/aisoft/496/issue-496-11089565b7bb9d16-ddb1839ba000f9df.md",
        "scratch": ".superpowers/sdd/issue-496-11089565b7bb9d16-ddb1839ba000f9df",
        "policy_sha256": "69fdfa9bcb05d69f68d0958ba5e06321bb23988ec9bc6398f4af1d516a85c48c",
        "route": {
          "process": "complex-production",
          "tier": "frontier",
          "effort": "max",
          "skills": "to-spec, to-tickets, implement, issue-session-flow",
          "method": "spec-plan",
          "verify": "full+reverse-proof",
          "review": "cross-provider+security",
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
