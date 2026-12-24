---
issue: 483
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/483
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - platform-governance
  - authorization
  - shared-core
  - external-contract
depends_on: []
branch: change/483-push-expected-head
created: 2026-12-24
updated: 2026-12-24
---

# #483 · 实施与验收计划

## 全局约束与接口

接口、字段和错误码以 [Spec](spec-push-expected-head-261224.md) 为准。Spec 写「不在本票」的内容，任何 Ticket 都不能顺带做。

### 分工和型号

负责人 2026-12-24 确认：平台改进由 Claude 写合同并实施，Codex 独立审核，型号按选型表 V1.0。会话改不了自己的强度，换档在 Ticket 之间换会话。

| 工作 | 预期型号和强度 | 为什么 |
|---|---|---|
| G0、T01、T02 | Opus 5.6 / high | 改的是所有推送共用的代码，要同时守住多处约束 |
| 审 T01、T02 和整批 | GPT-6.3-Astra / high | 选型表默认，审核方可以自己升级 |

每次开工和每轮审核都读回实际型号和强度，记进 Verification。安全审核看三点：不是写者能不能探测版本，失败输出会不会带出不该公开的内容，项目入口的权限有没有变宽。

### 基线、主干和使用包版本

- 分支从最新主干建立，把起点作为 `change_base` 写进 Verification 的执行记录区，再做 G0。
- 首张开始回执之后，冻结 Plan 的语义和路由表。票的状态、`updated` 和执行证据照现有规则更新。
- 开发中途不整合主干。每张票开始验证前，把 `AISOFT_USAGE_BASELINE_REF` 设成 `change_base`，发布核对、旧版本原文比较和 `smoke` 用同一个基线。
- 两张票都会改使用包的成员。没发布就跑采用使用包的测试，会先失败。所以每张票验证前，先把 `usage/bundle.json` 里的 `releases` 恢复成 `change_base` 的内容，保留成员登记，再用发布工具发本票的新版本。两次用同一个版本号，已发布的历史一字不动。
- 整批审核通过后，主干动过才整合一次。先用一笔单独的提交撤回本票没发布的版本和冲突的行，再整合主干，按最新版本重新追加，用 `origin/main` 重跑全部核对，由 Codex 另审整合后的版本。做法同 #451。

### G0 治理步骤

确认点 1 之后、首张开始回执之前，由新会话做，单独一个提交。

- 改 `03` 的推送闸门一行和 `06` 的推送语义、错误码表。写定操作名、参数、身份和错误含义，新操作什么时候用，旧操作仍然有效，主机没重装时会被拒绝。
- 这一步只改文字，不动运行时。T01 按写定的文字实现。
- 提交前运行 `git diff --check` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_project_leak`。
- 提交后停下。新会话重读批准的合同、G0 的差异、现行规则、分支、工作树和完整提交号，再开始 T01。

### 停止条件

合同冲突、要扩大范围、要改旧操作或写者规则，立即停下交负责人。同一原因连续失败三次，或同一张票第三轮审查仍不通过，也停下。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 新操作能用，指定的提交对不上就不发送 | - | pending |
| T02 | 失败时四件事都说得清，两个入口一致，发布新使用包 | T01 | pending |

## T01：新操作和版本核对

- **交付/范围**：Spec 第一到第三节。登记操作，两份清单同步，参数检查，版本核对，成功回执的两个字段。项目入口开放这个操作。测试里写死的操作数量由 34 改成 35。失败输出先沿用现有结构。发布使用包。
- **blocked_by**：无
- **AC**：AC-1–AC-5
- **接口/约束**：版本核对放在认出写者之后、解析凭据之前。核对通过后复用现有的固定和传输路径。旧操作的分支一行都不改语义。
- **验证**：运行 `git diff --check`、`bash codex/tools/usage-bundle.sh --verify --baseline-ref "${AISOFT_USAGE_BASELINE_REF:-origin/main}"`、`bash codex/tests/test-host-access-broker.sh` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_project_declared_source tests.test_main_integration tests.test_worktree_owner`。按样例 S01 到 S11 逐项核对，做反向证明 M1 到 M5。
- **Expected**：全部命令退出 0。发送前核对没过的样例，传输调用为零，也没有解析凭据，次数在子进程和请求的边界上数。没有覆盖真实远端和已安装的 Broker。
- **停止条件**：不改旧操作就做不到，停下交负责人。其余按全局约束。

## T02：失败输出、两个入口和发布

- **交付/范围**：Spec 第四、五节。共用的传输代码按发生顺序记下错误，两个入口按固定结构输出。重新发布使用包，补审查索引本票一行。
- **blocked_by**：T01
- **AC**：AC-6–AC-10
- **接口/约束**：记错误顺序只给新操作用，不改变传输的走法。旧操作的输出用改动前后同一批样例对照，随机值、路径和环境固定下来。故障用假的传输和记账制造，不碰真实远端。安装中断和回退在临时安装根目录里做，不碰 `/usr/local`。包装脚本里写死了 `/usr/local`，测试要确认加载的是临时目录里的文件。
- **验证**：运行 `git diff --check`、`bash codex/tests/test-host-access-broker.sh`、`bash codex/tests/test-install-host-access-broker.sh`、`PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_host_access tests.test_main_integration tests.test_project_declared_source tests.test_project_source_e2e tests.test_worktree_owner`、`bash codex/tools/aisoft check-change-documents`、`bash codex/tools/usage-bundle.sh --verify --baseline-ref "${AISOFT_USAGE_BASELINE_REF:-origin/main}"` 和 `bash codex/tests/smoke.sh`。按样例 S12 到 S26 逐项核对，做反向证明 M6 到 M11。把基线和候选里每个旧版本的发布记录按原文切出来，逐字节比较。
- **Expected**：全部命令退出 0。Spec 第四节的每种失败情形，字段都和表里相同。没有覆盖真实安装、重装后的读回和真实推送。
- **停止条件**：旧输出必须改变才能实现，停下交负责人。其余按全局约束。

## Expected touch points

以 Spec 的 `git_scope` 为上限。G0 只碰 `03` 和 `06`。T01 碰操作登记、核对和解析。T02 碰传输代码的错误记录和失败输出。两张票都重发使用包。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T01 S01 到 S03 |
| AC-2 | T01 S04、S05 |
| AC-3 | T01 S06 |
| AC-4 | T01 S07 |
| AC-5 | T01 S08 到 S11 |
| AC-6 | T02 S12、S13 |
| AC-7 | T02 S14 到 S19 |
| AC-8 | T02 S20 |
| AC-9 | T02 S13、S21 |
| AC-10 | T02 S22 到 S26，`03` 和 `06` 由 Codex 核对 |

### 样例

每条只改变一个条件。

| 编号 | 输入 | 预期 |
|---|---|---|
| S01 | 指定 H0，HEAD 和分支都是另一个合法提交 X。X 能通过后面全部检查 | `EXPECTED_HEAD_MISMATCH`，写明 H0 和 X。凭据解析、网络请求和传输都是零次，远端不变 |
| S02 | 指定的提交等于 HEAD，读精确分支时得到 X | 同上，写明分支上读到的 X |
| S03 | 不是写者的会话，指定一个格式合法、不同于 HEAD 的提交 | 报写者不符，输出里没有 HEAD 和分支的提交号 |
| S04 | 首推，指定的提交等于 HEAD | `PUBLISHED`，四个版本相同，带分支和操作名 |
| S05 | 再推一个新提交 | `PUBLISHED`，`previous_head` 是上一次的提交 |
| S06 | 远端已经是指定的提交，写者记录分别是一致的、对不上的 | 前者 `NOOP`，`possible_write` 和 `guard_executed` 是 `false`。后者拒绝 |
| S07 | 版本核对通过后把 HEAD 换成 X，分别在主干检查前、保护脚本运行时、推送命令返回后 | 三种都停下。第一种没有传输，第二种保护脚本拒绝，远端都不变。第三种只发布了 H0，回执如实写已写入。任何一种都不发送 X |
| S08 | 提交号缺失、短写、大写、全零 | 参数检查时拒绝，凭据解析为零次 |
| S09 | 提交号格式合法，但不存在，或者是标签、树 | `EXPECTED_HEAD_MISMATCH`，凭据解析为零次 |
| S10 | 新操作的 `--sha` 或 `--branch` 给两次，后一个是对的。用缩写，多带一个参数。两种写法各试一遍 | 参数检查时拒绝 |
| S11 | 新旧操作名混写，两种先后顺序，各自带上后一个操作能接受的参数。只用旧操作名，带重复参数。旧操作的正文恰好等于新操作的名字 | 混写都拒绝，两个操作都没有被调用。后两种的结果和改动前相同 |
| S12 | 传输报错，远端读到目标，记账失败，再读记录还是旧值 | `first_error` 是传输，`write_status` 是 `UNKNOWN`，远端是目标，`ledger` 是 `FAILED` 带错误码 |
| S13 | S12 分别走站点入口和项目入口的命令行 | 两边 `push` 的每个字段都和 S12 的预期相同，都退出 20 |
| S14 | 传输报错，四种读回：一直失败，第一次失败、第二次读到目标，读到别的版本，读到没有这个分支 | 第一个错误都是传输。远端分别是未知、目标、别的版本，以及 `remote_known` 为 `true` 而版本是 null |
| S15 | 记账时磁盘或权限出错，分别在传输报错之后、传输成功之后。再读记录时读不到，或者读到的已经是新值。传输之后清理临时文件失败 | 传输事实都还在。再读是旧值时 `ledger` 是 `FAILED`，读不到或已经是新值时是 `UNKNOWN`。只有清理失败时，保留清理前已经确定的 `write_status` 和远端观察结果 |
| S16 | 没有传输，记账失败，写者记录里事先没有这个版本。没有传输，主干随后前进。传输之前固定远端起点时记账失败 | 和 Spec 第四节的表相同 |
| S17 | 推送命令成功，最后一次读目标分支仍失败，或者第一次失败、补读到目标。传输成功后，读主干失败，读本地 HEAD 失败，本地 HEAD 变了 | 第一个错误都是 `readback`。前两种 `write_status` 是 `UNKNOWN`，补读到目标时远端和记账照实填写。其余是 `PUBLISHED`，回执还在 |
| S18 | 保护脚本拒绝，远端分别不是目标、恰好是目标 | `REFUSED`，记账照实 |
| S19 | 失败信息里放进假的凭据、环境变量、命令行和本机绝对路径。参数检查时给一个不合格的值 | 输出里都没有 |
| S20 | 旧操作的成功、无传输和各种拒绝，固定随机值、路径和环境 | 标准输出、标准错误和退出码与改动前逐字节相同。例外只有 `guard_program_sha256`、`guard_hook_sha256` 和 `guard_argv` 里的程序摘要，失败文字里的同名字段一样处理 |
| S21 | 项目入口的操作清单 | 只多了新操作。维护类操作仍然拒绝 |
| S22 | 旧清单配新运行时，新清单配旧运行时 | 清单校验失败，全部拒绝 |
| S23 | 旧的已安装入口收到新操作 | 明确拒绝，没有调用旧操作 |
| S24 | 在临时安装根目录里，在换操作清单之前停下、之后停下，再各重跑一遍 | 之前停下时新操作不可用。之后停下时两种结果都可以，但都不算装完。重跑并核对完整以后可用 |
| S25 | 在临时安装根目录里装回上一版 | 新操作被拒绝，旧操作照常 |
| S26 | 隔离导出的项目入口跑一遍 S04 和 S12。旧使用包的入口收到新操作 | 前者结果和源码入口相同，后者拒绝 |

### 反向证明

每条在一份隔离副本里只去掉一条规则，只跑写明的样例和它的正例。先确认没改的副本通过。去掉以后，正例仍要通过，只有写明的反例失守。改过的副本不跑发布核对、全量测试和 smoke，那三项只在没改过的完整候选上跑。

| 编号 | 归属 | 去掉的规则 | 应当失守的反例 |
|---|---|---|---|
| M1 | T01 | 指定的提交和本地两个版本的比较。HEAD 和分支相等的检查留着 | S01 |
| M2 | T01 | 先认写者再比版本，改成反过来 | S03 |
| M3 | T01 | 版本比较放在解析凭据之前，改到之后 | S01 的凭据次数 |
| M4 | T01 | 新操作的重复参数检查 | S10 参数给两次那种 |
| M5 | T01 | 不能和别的操作名混写，连同它触发的重复检查一起去掉 | S11 混写那种 |
| M6 | T02 | 保留第二个错误 | S12 和 S13 |
| M7 | T02 | 按发生顺序取第一个错误，改成取最后一个 | S14 前两种 |
| M8 | T02 | 没读到就写未知，改成填指定的提交 | S14 第一种 |
| M9 | T02 | 传输报错时保持 `UNKNOWN`，改成见到目标就算写入 | S12 和 S13 的 `write_status` |
| M10 | T02 | 磁盘错误也按记账失败处理 | S15 里磁盘或权限出错的子例 |
| M11 | T02 | 固定结构只给新操作用 | S20 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。回执、命令结果、样例对照、反向证明和各轮审查记在本票 Verification。
<!-- execution-evidence:end -->

## 部署与回滚

没有应用部署。合并后由负责人在 Mac 和 VM 两台主机重装 Broker，会话读回已安装的操作清单和漂移检查，再由 #464 做联验。回滚按 Spec。
