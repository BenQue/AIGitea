---
issue: 478
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/478
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - platform-governance
  - agent-governance
  - authorization
  - shared-core
  - external-contract
depends_on: []
branch: change/478-independent-acceptance
created: 2026-12-24
updated: 2026-12-24
---

# #478 · 实施与验收计划

## 全局约束与接口

接口、原因码和记录格式以 [Spec](spec-independent-acceptance-261224.md) 为准，本文不重复。Spec 写「不在本票」的内容，任何 Ticket 都不能顺带做。

### 角色和型号

负责人 2026-12-24 指派：Claude 写合同并实施，Codex 审方案和代码。型号按同日确认的选型表 V1.0。会话改不了自己的强度，换档在两张 Ticket 之间换会话。每次开工前读回实际型号和强度，不符就先停下。

| 工作 | 预期型号和强度 | 为什么 |
|---|---|---|
| 写合同 | Opus 5.6 / max | 在总控线程里做，负责人 2026-12-24 为这个线程写明「模型选用 Opus 5.6 强度MAX」 |
| G0、T01 | Opus 5.6 / high | 要同时守住多处约束 |
| T02 | Opus 5.6 / xhigh | 几种失败会叠在一起，要逐个排除 |
| T03 | Sonnet 5.6 / high | 接口已定，照验收标准做 |
| 审方案、审 T01 和 T03 | GPT-6.3-Astra / high | 选型表默认 |
| 审 T02 和整批 | GPT-6.3-Astra / xhigh | T02 最容易漏 |

审核强度由审核方按选型表自己定，表里只是预期。每一轮的实际型号、强度和读回来源记进 Verification。

路由要求跨方审核加安全审核。安全审核看四点：开发侧能不能给自己加权限，签名和加封能不能挪到别处用，记录内容会不会被执行，输出会不会带出不该公开的内容。

### 基线、主干和使用包版本

- 分支从最新主干建立。#477 已经合并，只交付了它的 T01。#469 会改同一批文件，建分支前核对最新主干，并等它合入。负责人要求先开工时，按下面的办法处理。
- 建好分支后、做 G0 之前，在 Verification 建唯一的 `aisoft-execution` 记录区，把分支起点写成 `change_base`。合同和 G0 都算进整批审核的范围。
- 首张开始回执之后，冻结 Plan 的语义和路由表。票的状态、`updated` 和执行证据照现有规则更新，不算改动。
- 开发中途不整合主干，`review-candidate` 遇到合并提交会拒绝。
- T03 开始验证前，把 `smoke.sh` 现有的环境变量 `AISOFT_USAGE_BASELINE_REF` 设成 Verification 里固定的 `change_base`。发布核对、旧版本原文比较和 `smoke` 用同一个基线，记下实际的提交号。这样主干中途发布新版本也不会卡住 T03。
- 三张 Ticket 和整批审核都通过后，主干动过才整合一次。先用一笔单独的提交撤回本票还没发布的版本和冲突的行，再整合主干，然后按整合后的最新版本重新追加。不手工改合并出来的树，现有检查会拒绝。做法同 #451。
- 整合后去掉那个环境变量，用刚取回的 `origin/main` 重跑全部核对。
- 整合后的版本由 Codex 另审一轮。这一轮不用 `review-candidate`，改为核对合并提交的两个父提交、重建的合并树、相对主干的差异和使用包历史，原来的 PASS 不沿用到新版本。
- 主干变化碰到本票合同或路由表时，停下交负责人。

### G0 治理步骤

确认点 1 之后、首张开始回执之前完成。由新会话做，单独一个提交。

- 只改规则文字：`02`、`03`、`GLOSSARY.md`、三份平台技能文件、接入手册、新的 `independent-acceptance.md` 和 `usage/CONTRACT.md`。
- `independent-acceptance.md` 写全声明、记录格式和测试向量、类型、授权、原因码、判据文件、三个时点、启用登记、命令、限制，以及 Spec 第 14 节的规则。之后的 Ticket 照它实现。
- 提交前运行 `git diff --check` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance tests.test_project_leak`。使用包还没发布，`smoke` 会因此失败，如实记录，不当成通过。
- 提交后停下。新会话重读批准的合同、G0 的差异、现行规则、分支、工作树和完整提交号，再开始 T01。

后面发现规则文字要改，回到这一步，另做一个独立提交并重新停一次。已有的开始回执按现有规则重核。

### 换写者

按 `03` 的三步交接：前一个会话提交、确认干净并停写，后一个会话核对分支和完整提交号，用自己的会话身份接管并读回。做到一半的 Ticket 不换写者。

### 测试时机

G0、T01 和 T02 只跑本票列出的测试。全量测试和 `smoke` 会核对使用包，放在 T03 发布之后。每条规则先写会失败的测试，再写实现。样例的预期在写实现之前定好，之后不为了通过而改。

正式和诊断分三层测，互不代替：

1. 内部的资格判断只吃明确的事实，测四条全满足和逐条缺失。
2. 公开命令用样例、指定路径、指定时间或测试配置，测一律降为诊断。
3. 终态工具用模拟的核对结果，测它只接受正式结论。

### 停止条件

合同冲突、要扩大范围、要改路由表或 broker、要新增账户或密钥，立即停下交负责人。同一原因连续失败三次，或同一张票第三轮审查仍不通过，也停下。

## Ticket graph

| Ticket | Delivers | Blocked by | Status |
|---|---|---|---|
| T01 | 记录能追加、能读回、能发现改动，授权和计数按记录判断 | - | pending |
| T02 | 准确候选、制品、判据、校准、运行、预览和本人决定能逐项核对 | T01 | pending |
| T03 | 两个入口都能用，终态工具能读本人决定，发布新使用包 | T02 | pending |

## T01：记录、授权和恢复

- **交付/范围**：Spec 接口第一到第五节。改 `contract.py`，新增 `acceptance_records.py` 和它的测试，在 `cli.py` 加读取和追加的内部入口。追加程序在同一次更新里重查授权和余量，再写入。谁能运行它由后续的独立账户负责。不含候选、判据和结果。
- **blocked_by**：无
- **AC**：AC-1–AC-5
- **接口/约束**：`acceptance_records.py` 只用标准库、Git 和 `ssh-keygen`。记录里只放编号、摘要、短字段和证据位置。读取别的账户的记录库时，只对这个路径放行所有者检查，不改全局配置。测试只做上面的第一层，后两层放在 T03。正式条件的真实效果由独立账户那张票证明。
- **验证**：运行 `git diff --check` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_acceptance_records tests.test_contract tests.test_ticket_execution`。按样例 S01 到 S16 逐项核对，做反向证明 M1 到 M12。
- **Expected**：两条命令都退出 0。每个反例得到约定的原因码和位置，正例能完整读回。没有覆盖真实账户隔离和指纹签名。
- **停止条件**：签名工具在本机或 CI 上不可用，或者发现记录链不能证明约定的性质，停下交负责人。其余按全局约束。

## T02：候选、判据和结果

- **交付/范围**：Spec 接口第六到第九节。新增 `independent_acceptance.py`、它的测试和四类样例，在 `cli.py` 加两种核对的内部入口。合并结果树复用 `aisoft_main_integration` 现有的计算和它的前置检查。不含 `aisoft` 命令和终态。
- **blocked_by**：T01
- **AC**：AC-6–AC-12
- **接口/约束**：先写定四类样例和预期，再写实现。业务样例取自七条已知事实，写成通用的收货场景，不出现项目名。上游回执的字段照 #464 方案 R4 和 Broker 方案 R3 的口径，推送、PR 和 CI 的事实用样例代替，不调用真实远端。
- **验证**：运行 `git diff --check` 和 `PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_independent_acceptance tests.test_acceptance_records tests.test_main_integration tests.test_review_candidate`。按样例 S17 到 S32 逐项核对，做反向证明 M13 到 M22。
- **Expected**：两条命令都退出 0。每个反例命中约定的原因码和位置，正例通过。没有覆盖真实构建、真实实例和真实推送。
- **停止条件**：现有合并树计算不能直接复用，或者 #464 的正式回执格式和本票约定冲突，停下核对接口。其余按全局约束。

## T03：命令、终态和发布

- **交付/范围**：Spec 接口第十到第十三节。把三个命令接进 `codex/tools/aisoft`，现场读取 PR 和 CI 事实。改 `mark-completed-issues.sh`。补入口、终态、使用包和技能钉子测试，登记 `smoke.sh`。先在 `usage/bundle.json` 的成员清单登记两个新模块、约定文件和四类样例，再发布使用包。补审查索引本票一行。
- **blocked_by**：T02
- **AC**：AC-13–AC-18
- **接口/约束**：没启用的项目，逐字节对照改动前的输出。现场读取那一层用模拟的 broker 和模拟的项目访问入口测，不能只靠随包样例。隔离导出用 `usage-bundle.sh --build`，在空目录里跑项目入口，不写入任何真实项目。使用包版本按当时主干顺延。
- **验证**：运行 `git diff --check`、`bash -n codex/tools/aisoft`、`bash -n codex/tools/mark-completed-issues.sh`、`shellcheck codex/tools/aisoft codex/tools/mark-completed-issues.sh`、`bash codex/tests/test-aisoft-entry.sh`、`bash codex/tests/test-mark-completed-issues.sh`、`bash codex/tests/test-usage-bundle.sh`、`bash codex/tools/aisoft check-change-documents`、`bash codex/tools/usage-bundle.sh --verify --baseline-ref "${AISOFT_USAGE_BASELINE_REF:-origin/main}"` 和 `bash codex/tests/smoke.sh`。按样例 S33 到 S40 逐项核对，做反向证明 M23 到 M26。把基线和候选里每个旧版本的发布记录按原文切出来，逐字节比较。请一个没有上下文的新会话只读约定和四类样例，说出结论和原因。
- **Expected**：全部命令退出 0。两个入口结论相同，没启用的输出不变，旧发布记录逐字节相同。没有覆盖真实安装、项目采用和现场验收。
- **停止条件**：旧输出必须改变才能实现，或者主干上的使用包版本冲突无法顺延，停下交负责人。其余按全局约束。

## Expected touch points

以 Spec 的 `git_scope` 为上限。G0 只碰规则文字，T01 碰记录、声明和授权，T02 碰核对和样例，T03 碰命令、终态、测试登记和使用包。

## 数据库迁移

无。

## 测试与验收映射

| Acceptance criterion | Verification command or review |
|---|---|
| AC-1 | T01 S01、S08、S15，核对聊天、评论和 PR 文字不影响授权 |
| AC-2 | T01 S02 到 S04、S09、S12 |
| AC-3 | T01 S05 到 S08、S14、S16 |
| AC-4 | T01 S09 到 S12，S15 |
| AC-5 | T01 S13，在没有缓存的新目录里读回 |
| AC-6 | T02 S17、S19 |
| AC-7 | T02 S18、S20 到 S23 |
| AC-8 | T02 S24、S25，逐项只改一处 |
| AC-9 | T02 S26、S27 |
| AC-10 | T02 S28、S29，七条业务事实各一正一反 |
| AC-11 | T02 S30 |
| AC-12 | T02 S31、S32 |
| AC-13 | T03 S33、S34，两端技能的指向由钉子测试核对 |
| AC-14 | G0 规则文字由 Codex 核对，T03 S35、S36、S39 |
| AC-15 | T03 S38 |
| AC-16 | T01 S15，T03 S36、S37 |
| AC-17 | T03 使用包核对、原文比较、smoke，退回旧包后的原流程对照 |
| AC-18 | T03 S40 |

### 样例

每条只改变一个条件。Spec 列出的每个原因码都要有样例命中，由测试核对这份清单。

| 编号 | 输入 | 预期 |
|---|---|---|
| S01 | 完整记录 | 每个字段都能读回 |
| S02 | 批准三轮，候选文件和 PR 文字写五轮 | 上限仍是三轮 |
| S03 | 同一张 Issue 里同一标识再写一次，内容相同、内容不同。两张 Issue 用同一个标识 | 第一种返回原编号，第二种拒绝，第三种各记各的 |
| S04 | 六个请求抢最后一轮，在读取和写入之间设同步点。另在同一位置插进一条撤销。另在同一位置让许可到期，记录库没有新增 | 只有一个成功，其余 `LIMIT_REACHED`。插进撤销后全部 `REVOKED`。到期的是 `EXPIRED` |
| S05 | 改中间一条、连摘要一起重算、改最后一条、用别的密钥加封 | `SIGNATURE_INVALID`，指出是哪一条 |
| S06 | 两份重新加封过的坏链，一份只有编号不连续，一份只有上一条摘要不对。另加一个合并提交 | `RECORD_BROKEN`，指出断在哪里 |
| S07 | 截掉最后那条撤销、换成旧副本、读不到最新位置、写完记录还没更新位置就中断、最新位置指向另一条链 | `TAIL_UNCONFIRMED`，授权停用。第四种由追加程序核对后往前补，最后一种不许自动改 |
| S08 | 没有批准。没签名、签名人不在名单、搬来别的 Issue 的签名、签名后改内容、拿加封顶替签名 | 第一种 `NO_APPROVAL`，其余 `SIGNATURE_INVALID`。正常签名照样通过 |
| S09 | 验收通过后撤销。再把旧批准送一次。只撤一个动作。再签一份新批准 | `REVOKED`，结果仍可读。仍是 `REVOKED`。别的动作照常。恢复，但用掉的轮数不清零 |
| S10 | 过期、缺上限、硬上限读不到用量、时间倒退、合同改动、没批准这个动作、文件越界 | 依次 `EXPIRED`、`LIMIT_UNKNOWN`、`LIMIT_UNKNOWN`、`CLOCK_UNTRUSTED`、`CONTRACT_CHANGED`、`NOT_GRANTED`、`PATH_OUTSIDE_GRANT` |
| S11 | 本人接受、暂缓、终止之后再写候选或打开一轮。退回之后打开一轮，接受之后关闭已打开的一轮 | 前三种 `WRITES_FROZEN`，后两种放行 |
| S12 | 第一条验收运行之后登记新候选：没引用轮次、引用已打开的轮次、同一轮里重试、只整合主干、借整合主干夹带改动 | 第一种和最后一种 `ROUND_REQUIRED`，其余放行。重试不再占轮 |
| S13 | 新目录没有缓存、登记过但没有结果的动作、两条互相矛盾的记录、没有记录库、换过密钥再读旧记录 | 读回同样内容，提示结果未明先读回，指出矛盾的两条，说明缺什么，旧记录照样能核对 |
| S14 | 内部判断：四条全满足，再逐条去掉。把诊断记录搬进正式库 | 第一种是正式，其余是诊断并写明缺哪条。搬进去的记录 `SIGNATURE_INVALID` |
| S15 | 项目没启用。读不出项目有没有登记。项目已启用：声明相同、声明被删、判据路径被换、项目或目标分支不同、记录库读不到、没声明也没批准、整份撤销后去掉声明。声明写成空值、标量或多了键 | 没启用、没批准和整份撤销的照旧，声明相同的通过，内容变化是 `CONTRACT_CHANGED`，登记或记录库读不到就停下。格式错误过不了预检 |
| S16 | 规范字节的测试向量。重复键、浮点数、整数超界、没排序、转义的中文、非 NFC、少末尾换行。更正里夹带新的计数或结论，开发侧写了只归负责人或保管账户的类型 | 摘要和约定相同，其余拒绝入库 |
| S17 | 正常的候选、制品、判据、校准、运行、预览和本人决定 | 两种内部核对都没有原因码。重复登记和重复回填都不新增 |
| S18 | 首推核验缺失、已撤回。核验原件是 H0，首推参数和提交却都是另一个合法提交 X | `H0_UNVERIFIED` |
| S19 | 正常传输、有历史原件的同版无传输、没有历史原件的同版、远端同版但没有证明 | 前两种继续，后两种 `PUSH_UNPROVEN` |
| S20 | 首推版本的 CI 通过而回填版本没有、同一检查先成功后失败、仓库现在多要求一项、读不到仓库的要求也没有人工证据 | `CI_MISSING` |
| S21 | 回填夹带别的文件、地址不是这个 PR、状态没有变成 `pr-open`，回填后多一笔没登记的提交 | 前三种 `BACKFILL_INVALID`，后一种 `UNATTRIBUTED_COMMIT` |
| S22 | 最终提交被换、PR 关闭、换编号、换分支，唯一性没有上游证明 | 前四种 `PR_MISMATCH`，后一种 `PR_UNPROVEN` |
| S23 | 主干前进、合并有冲突、合并结果树和最终提交的树不同、记录里的树算错、缺 Git 对象 | 依次 `BASE_MOVED`、`INTEGRATION_NEEDED`、`INTEGRATION_NEEDED`、`MERGE_TREE_MISMATCH`、`OBJECT_MISSING` |
| S24 | 来源提交、源码树、脚本、依赖锁、迁移逐项各改一处。实例里的制品摘要、运行账户、启动时间、配置逐项各改一处 | 前五种 `ARTIFACT_MISMATCH`，后四种 `INSTANCE_MISMATCH`，都指出是哪一项 |
| S25 | 只有 CI 通过、应用自报版本或截图 | 不通过，列出缺的证据 |
| S26 | 候选改了判据或驱动、核定方只和实现方相同、核定方只和出方案方相同、两家都参与过而由负责人核定并写明例外、删了场景没写明 | 依次 `CRITERIA_CHANGED`、`CRITERIA_NOT_INDEPENDENT`、`CRITERIA_NOT_INDEPENDENT`、通过、`SCENARIO_REMOVED` |
| S27 | 缺一项、重复一项、错版驱动、例外过期、例外用到没写明的场景、开发侧自己写的运行、有退出码没有场景结果、结论和重算不同、首错被去掉。有效例外：只有写明的断言失败、另有没写明的失败、写明的用例没有执行 | 依次 `CASE_MISSING`、`CASE_DUPLICATE`、`RUN_STALE`、`EXCEPTION_INVALID`、`EXCEPTION_INVALID`、`SELF_REPORTED`、`CASE_MISSING`、`VERDICT_MISMATCH`、`FIRST_FAILURE_LOST`。有效例外依次是通过并写明例外、`CASE_FAILED`、`CASE_MISSING`，原始失败都列出 |
| S28 | 七条业务事实的正确样本和错误样本。正确操作失败，拒绝了却带出明细 | 正确的通过，错误的由指定断言抓到。后两种 `CASE_FAILED` |
| S29 | 少一条校准、换了执行器或样本数据或环境、指定断言没有失败、失败分类不符、业务结果都正常但指定断言没在正常版本上执行 | 依次 `CALIBRATION_MISSING`、`CALIBRATION_STALE`、`DEFECT_NOT_CAUGHT`、`DEFECT_NOT_CAUGHT`、`ASSERTION_UNPROVEN` |
| S30 | 没运行、缺数据、版本不符、没权限、脚本崩溃、别的断言先失败。指定断言照样失败，但另外的观察显示错误没有出现。同时有失败和没有结论的用例 | 前七种都是 `CASE_INCONCLUSIVE`，原因分开记。最后一种结论是失败，其余仍逐条列出 |
| S31 | 预览用同一制品和独立数据。错实例、错版本、配置不是登记的那份、名字不同但其实是同一个数据库。最后换新版本 | 第一种通过，中间四种 `PREVIEW_MISMATCH`，换版后 `RUN_STALE` 和 `DECISION_STALE` |
| S32 | 没有决定、接受了一次失败的运行、接受了诊断结论、接受后又退回 | 第一种 `DECISION_MISSING`，其余 `DECISION_STALE` |
| S33 | 四类样例分别走平台入口和隔离导出的项目入口 | 结论、原因码和退出码相同 |
| S34 | 公开命令。现场读取：模拟的 broker 和项目访问入口返回正常、PR 已关闭、CI 失败、读取失败。降级：内部结果都是正式通过，再依次用样例、指定路径、指定时间、测试配置 | 正常的没有原因码，其余给出对应原因，不切换来源。降级的都是诊断，`ready` 和 `result` 退出 1，`show` 退出 0 并写明级别 |
| S35 | 终态工具，用模拟的核对结果：正式接受且文件树相同、没有决定、只有诊断结论、记录库读不到、合并结果没读回、批准还在但声明被删、已经是 `deployed` 却没有正式接受、处置写明允许终态、处置没写允许 | 第一种写 `completed`，处置写明允许的也写并注明是处置，其余跳过并写原因 |
| S36 | 项目已启用、票没声明：记录库能读到且没有批准、记录库读不到 | 前一种照旧，后一种跳过并提醒 |
| S37 | Spec 第 12 节的各种组合 | 逐行符合预期。没启用的业务命令逐字节相同 |
| S38 | 回执全部丢失、远端同版没有证明、已写入后检查失败、传输和记账都失败 | 都不通过，各自的事实分别显示，不建议重推、重建或补签 |
| S39 | 合并提交的父提交不同、两个父提交次序颠倒、用压缩、变基或快进合入、文件树不同。接受后批准才到期。合并后撤销 | 前面几种 `MERGE_MISMATCH`，到期的照常，合并后撤销的跳过交负责人 |
| S40 | 没有上下文的新会话只读约定和四类样例 | 四类的结论和原因都说对 |

### 反向证明

每条在一份 `git archive` 副本里只去掉一条规则，跑所属 Ticket 的测试模块。去掉以后，正常的正例仍要通过，只有写明的那个反例失守，这样才证明是这条规则在起作用。记下命令、变红的用例名和断言。没改的副本跑同一条命令，保持通过。

| 编号 | 归属 | 去掉的规则 | 应当失守的反例 |
|---|---|---|---|
| M1 | T01 | 编号连续 | S06 第一份坏链 |
| M2 | T01 | 上一条摘要的核对 | S06 第二份坏链 |
| M3 | T01 | 加封核对 | S05 |
| M4 | T01 | 最新位置核对 | S07 |
| M5 | T01 | 同一标识的去重 | S03 第一种 |
| M6 | T01 | 写入前重查授权 | S04 许可到期 |
| M7 | T01 | 比较引用的旧值 | S04 同时抢占 |
| M8 | T01 | 签名内容里的 Issue 号 | S08 搬来的签名 |
| M9 | T01 | 资格的四个条件，逐条去掉，分四次跑 | S14 内部判断 |
| M10 | T01 | 接受之后冻结写入 | S11 |
| M11 | T01 | 新候选要引用轮次 | S12 第一种 |
| M12 | T01 | 声明、批准和启用登记的互相核对 | S15 声明被删 |
| M13 | T02 | 首推核验的版本比较 | S18 换成 X |
| M14 | T02 | 回填差异核对 | S21 夹带文件 |
| M15 | T02 | 合并结果树比较 | S23 树算错 |
| M16 | T02 | 实例读回的制品摘要比较 | S24 制品摘要 |
| M17 | T02 | 用例重复检查 | S27 重复一项 |
| M18 | T02 | 错误要另外观察到 | S30 错误没有出现 |
| M19 | T02 | 失败分类比较 | S29 分类不符 |
| M20 | T02 | 指定断言在正常版本上执行并通过 | S29 最后一种 |
| M21 | T02 | 核定方和出方案方的比较 | S26 第三种 |
| M22 | T02 | 预览数据的实际身份比较 | S31 同一个数据库 |
| M23 | T03 | 公开命令强制降为诊断 | S34 降级 |
| M24 | T03 | 终态只认正式结论 | S35 诊断结论 |
| M25 | T03 | 已启用项目读不到记录库就跳过 | S36 后一种 |
| M26 | T03 | 启用登记的判断，让没启用的项目也走新终态 | S37 |

## 执行证据

<!-- execution-evidence:start -->
尚未执行。回执、命令结果、样例对照、反向证明和各轮审查记在本票 Verification。
<!-- execution-evidence:end -->

## 部署与回滚

没有应用部署。使用包用现有发布工具追加 minor 版本，核对已发布版本不变，再隔离导出对照。合并后由负责人重装平台技能，会话读回漂移和就绪检查。项目采用、独立账户安装和现场启用都另行授权。回滚按 Spec。
