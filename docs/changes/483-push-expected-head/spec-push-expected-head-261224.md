---
issue: 483
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/483
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
risk_flags:
  - platform-governance
  - authorization
  - shared-core
  - external-contract
confidence: high
depends_on: []
git_scope:
  - 03-Issue-Spec-Plan与单闸门开发流程.md
  - 06-运维手册与踩坑集.md
  - codex/config/host-access-broker.json
  - codex/runtime/aisoft_host_access/contract.py
  - codex/runtime/aisoft_host_access/broker.py
  - codex/runtime/aisoft_host_access/cli.py
  - codex/runtime/aisoft_host_access/project_cli.py
  - codex/runtime/aisoft_host_access/project_source.py
  - codex/runtime/aisoft_main_integration.py
  - codex/tests/fixtures/manifests/host-access-broker.json
  - codex/tests/test-host-access-broker.sh
  - codex/tests/test-install-host-access-broker.sh
  - codex/runtime/tests/test_host_access.py
  - codex/runtime/tests/test_main_integration.py
  - codex/runtime/tests/test_project_declared_source.py
  - codex/runtime/tests/test_project_source_e2e.py
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
  - docs/changes/483-push-expected-head/summary-push-expected-head-261224.md
  - docs/changes/483-push-expected-head/spec-push-expected-head-261224.md
  - docs/changes/483-push-expected-head/plan-push-expected-head-261224.md
  - docs/changes/483-push-expected-head/verification-push-expected-head-261224.md
branch: change/483-push-expected-head
created: 2026-12-24
updated: 2026-12-24
---

# #483 · Broker 推送前核对指定版本

[需求](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/483) · [Plan](plan-push-expected-head-261224.md) · [判级](summary-push-expected-head-261224.md) · [验证与审查](verification-push-expected-head-261224.md)

## 目标与原因

推送操作 `git.push.change` 只接收分支名。这带来两个缺口：

1. 调用方核对完版本，到 Broker 读当前提交之间，本地可能换成另一个合法提交。Broker 会检查新的提交再推出去。调用方事后能从回执发现，但远端已经变了。
2. 传输报错、远端却已经收到，接着写者记账也失败时，第二个错误会被丢掉。调用方不知道记账也没成功。

本票新增一个带提交号的推送操作。指定的提交对不上就不发送，失败时把两个错误都带出来。[#464](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/464) 用它做两次推送的核对，[#478](http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/478) 用它的回执核对候选。

## 方案与决策

| 决定 | 理由 |
|---|---|
| 新增操作，旧操作原样保留 | Broker 要求实参和合同完全相等。给旧操作加必填参数，所有旧调用都会失败。做成可选参数，忘传的人会悄悄走回老路 |
| 认出写者之后、解析凭据之前核对版本 | 太早，别人能拿它探测当前版本。太晚，拒绝时已经发生了网络请求 |
| 核对通过后固定这个提交，后面全程只用它 | 现有推送路径已经这样做，本票复用，不另写一套 |
| 失败时用固定字段说明四件事，各自照实填，互不推断 | 调用方不用从错误文字里猜，也不会把「远端已是目标」当成「这次写成功了」 |
| 第一个错误由共用的传输代码按发生顺序记下 | 现在先读远端再看传输结果，读远端也失败时，传输错误就被盖掉了 |
| 旧操作的输出也不改，包括丢掉第二个错误 | 现有调用方和测试依赖它。需要完整失败信息的，改用新操作 |

方案来自 Codex 总控时期的 Broker 配套方案 R3，和 2026-12-24 确认的「共同接口」第 1 版。

## 范围与非范围

| 文件 | 变化 |
|---|---|
| `contract.py`、`host-access-broker.json` 和测试用清单 | 登记新操作 |
| `broker.py` | 核对指定版本，补成功回执的两个字段，按固定结构带出失败事实 |
| `aisoft_main_integration.py` | 传输时按发生顺序记下错误，只给新操作用 |
| `cli.py`、`project_cli.py` | 新操作的参数严格检查，失败时输出固定结构 |
| `project_source.py` | 项目入口开放这个操作 |
| `03`、`06` | 写明新操作的语义、错误码和适用时机 |
| 测试、`usage/bundle.json` | 覆盖正例和反例，发布使用包 |

不在本票：

- 不改 `git.push.change` 的参数、回执、错误文字和拒绝规则。
- 不改 `aisoft open-pr`，由 #464 负责。
- 不判断审核够不够，不读 #464 的本地记录，不建 PR，不看 CI。
- 不改凭据、身份、分支保护和写者规则。不强推，不自动重试。
- 不改项目入口的外壳 `codex/tools/aisoft-access`。它收到 `--project` 这类不属于它的参数，照旧自己拒绝，输出里没有 `push`。
- 不安装。合并后由负责人在 Mac 和 VM 两台主机重装。

## 接口、数据与兼容性影响

### 1 操作

| 项目 | 约定 |
|---|---|
| 名称 | `git.push.change.expected` |
| 身份和性质 | 和 `git.push.change` 相同，`project-agent`，写操作 |
| 参数 | `branch` 和 `sha`，都必填，不接受别的参数 |
| `branch` | 规则和旧操作相同 |
| `sha` | 本次唯一允许发送的提交。40 位小写十六进制，不能全是零 |

两个命令行入口先看原始参数。只要有一个选操作的参数指向新操作，包括能认出来的缩写，就按严格方式检查。正文、标题这些参数的值恰好等于新操作的名字时不算。检查内容：

- 每个参数只认写全的名字，只能出现一次，不接受多余的参数。`--sha X` 和 `--sha=X` 两种写法都算。
- 不能同时给出别的操作名，先后顺序都不行。

不合格就拒绝，不执行任何操作。现在的解析器遇到重复参数取最后一个，不先检查，新操作的请求可能变成旧操作。没有参数选新操作时，解析方式不变。

### 2 发送前核对

按顺序做，前一步不过就停：

1. 参数、项目、工作树和远端地址，和旧操作相同。
2. 当前分支是指定的分支，工作树干净。读下 HEAD 和精确分支的版本，先不对外说。
3. 写者，和旧操作相同。
4. `sha`、HEAD 和精确分支三者相同。有一个不同就报 `EXPECTED_HEAD_MISMATCH`，写明指定的提交和读到的不同值。
5. 凭据、身份、主干、历史、范围和远端检查，和旧操作相同。

第 1 到第 4 步不解析凭据，不产生网络请求。和旧操作一样，只支持完整克隆。

第 4 步以后固定这个提交。本地再变，在现有的复核点发现就停，报 `HEAD_MOVED`。始终不改发别的提交，已经发生的写入如实报告。

### 3 成功回执

旧操作有的字段都有，另加两个：

| 字段 | 内容 |
|---|---|
| `branch` | 本次推送的精确分支 |
| `expected_head` | 本次指定的提交 |

`operation` 是新操作的名字。`expected_head`、`head`、`pushed_head` 和 `observed_remote_head` 必须相同。远端已经是这个版本时，`code` 和 `write_status` 都是 `NOOP`，`previous_head` 等于指定的提交，`possible_write` 和 `guard_executed` 是 `false`。

### 4 失败输出

两个入口都把一个 JSON 对象写到标准错误，退出 20。除了现有的 `status`、`code` 和 `message`，新操作另带 `push`：

| 字段 | 内容 |
|---|---|
| `operation`、`branch`、`expected_head` | 本次请求。格式不对的值填 null，不照抄 |
| `first_error` | `stage` 和 `code`，按实际发生的顺序取第一个。外层的 `code` 和它相同 |
| `possible_write`、`write_status` | 本次传输。还没开始传输时是 `false` 和 `NOT_ATTEMPTED` |
| `remote_known`、`observed_remote_head` | 最后一次读目标分支的结果，不包括读主干。没读到时是 `false` 和 null。读到了但没有这个分支时是 `true` 和 null |
| `ledger` | 写者记账，`status` 和 `code`。取值见下 |

`stage` 按出错的步骤填：

| `stage` | 出错的步骤 |
|---|---|
| `arguments` | 参数检查 |
| `local` | 项目、工作树、远端地址、分支、历史和范围 |
| `owner` | 写者 |
| `expected` | 指定的版本 |
| `identity` | 凭据和身份 |
| `remote` | 传输之前读主干和远端分支 |
| `transport` | 推送命令、保护脚本、推送结果行和清理临时文件 |
| `ledger` | 写者记账 |
| `readback` | 传输之后读远端、主干和本地 |

`ledger.status` 的取值：

| 取值 | 含义 |
|---|---|
| `NOT_ATTEMPTED` | 没有走到记账 |
| `UNCHANGED` | 记录里本来就是这个版本，不用写 |
| `RECORDED` | 这次写成功 |
| `FAILED` | 记账报错。再读一次记录，读到的还是旧值 |
| `UNKNOWN` | 记账报错，再读也读不到，或者读到的已经是新值 |

两种都保留记账时的错误码。再读时核对本次要写的字段：固定远端起点看 `original_remote_known` 和 `original_remote_head`，发布记账看 `last_push_head`。下表里的「记账失败」指 `FAILED` 或 `UNKNOWN`，按再读的结果填。

三件事分别照实填写，互不推断。关键情形：

| 情形 | `first_error.stage` | `write_status` | 远端 | `ledger.status` |
|---|---|---|---|---|
| 指定版本不符 | `expected` | `NOT_ATTEMPTED` | 没读 | `NOT_ATTEMPTED` |
| 传输之前发现远端变了 | `remote` | `NOT_ATTEMPTED` | 读到的 | `NOT_ATTEMPTED` |
| 传输之前固定远端起点时记账失败 | `ledger` | `NOT_ATTEMPTED` | 读到的 | 记账失败 |
| 保护脚本拒绝 | `transport` | `REFUSED` | 照实 | 照实。远端恰好已是目标时，现有代码会记账 |
| 传输报错，读远端也失败 | `transport` | `UNKNOWN` | 没读到 | `NOT_ATTEMPTED` |
| 传输报错，远端是别的版本或没有这个分支 | `transport` | `UNKNOWN` | 读到的 | `NOT_ATTEMPTED` |
| 传输报错，远端已是目标，记账成功 | `transport` | `UNKNOWN` | 目标 | `RECORDED` |
| 传输报错，远端已是目标，记账也失败 | `transport` | `UNKNOWN` | 目标 | 记账失败 |
| 推送命令成功，最后一次读目标分支仍失败 | `readback` | `UNKNOWN` | 没读到 | `NOT_ATTEMPTED` |
| 推送命令成功，第一次读远端失败，补读到目标 | `readback` | `UNKNOWN` | 目标 | 照实 |
| 传输成功，记账失败 | `ledger` | `PUBLISHED` | 目标 | 记账失败 |
| 传输成功，记账成功，主干随后前进或复核本地出错 | `readback` | `PUBLISHED` | 目标 | `RECORDED` |
| 没有传输，记账失败 | `ledger` | `NOOP` | 目标 | 记账失败 |
| 没有传输，主干随后前进 | `readback` | `NOOP` | 目标 | `UNCHANGED` 或 `RECORDED` |

远端已经是目标，不能证明是这次写进去的。所以传输报错时 `write_status` 仍然是 `UNKNOWN`。

记账时的磁盘或权限错误，还有传输之后清理临时文件的错误，也按上面处理，不能让它们抹掉已有的传输事实。只有清理临时文件失败时，保留清理前已经确定的 `write_status` 和远端观察结果。

`message` 和 `push` 不带凭据、环境变量、命令行和本机绝对路径。参数出错时，`message` 不照抄收到的值。

### 5 兼容

| 组合 | 预期 |
|---|---|
| 源码已更新，主机没重装 | 已安装的入口拒绝新操作，旧操作照常 |
| 主机已重装，调用方是旧的 | 旧操作照常。会比对源码和安装版本的旧调用方，照原规则拒绝 |
| 安装中断，运行时和操作清单没有配齐 | 新操作不可用。旧操作照常，或者明确拒绝 |
| 安装中断，两者已经配齐 | 新操作可能已经可用 |
| 新旧运行时和清单混配 | 清单校验失败，全部操作拒绝 |
| 项目固定旧使用包 | 项目入口没有新操作，旧操作照常 |

安装中断一律算没装完。重跑安装脚本并核对完整安装以后，才正式启用。新操作被拒绝时，不会自动退回旧操作。没有数据迁移。

## Acceptance criteria

- [ ] AC-1：指定的提交和 HEAD 或精确分支不同时拒绝，写明指定的提交和读到的不同值。不解析凭据，不产生网络请求，传输调用为零，远端不变。不是写者的会话得不到这些值。
- [ ] AC-2：指定的提交正确时，首推和再推都成功。回执里 `expected_head`、`head`、`pushed_head` 和 `observed_remote_head` 相同，并带分支和操作名。
- [ ] AC-3：远端已经是指定的提交时返回 `NOOP`，不报告实际写入。写者记录和远端对不上时照样拒绝。
- [ ] AC-4：核对之后本地换了提交，在下一个复核点停下。发送的始终是指定的提交，已经发生的写入如实报告。
- [ ] AC-5：提交号格式不对，参数重复、缩写、多余，或者和别的操作名混写，都在解析凭据之前拒绝，不执行任何操作。
- [ ] AC-6：传输报错、远端已是目标、记账又失败时，两个入口的输出都能看到这三件事，退出码非零。
- [ ] AC-7：第 4 节表里每种情形的字段都和表相同。第一个错误不会被后来的盖掉。没读到的写未知，不填预期值。输出不带凭据、环境变量、命令行和本机绝对路径。
- [ ] AC-8：旧操作的参数、回执、错误文字和退出码不变，原有测试通过。对照时固定随机值、路径和环境。只有保护脚本相关的摘要会变，因为它算的是共用代码本身。
- [ ] AC-9：站点入口和项目入口对同样的情形输出同样的结构。项目入口只多了这一个操作。
- [ ] AC-10：第 5 节的组合符合预期。`03`、`06` 和实际行为一致。使用包发布新的 minor 版本，已发布的版本不变，全量测试和 smoke 通过。

## 风险与回滚约束

| 风险 | 处理 |
|---|---|
| 调用方一开始就指定了错的提交 | Broker 看不出来。#464 负责从核验记录取值 |
| 别的写者在推送之后又改了远端 | 不在本操作的保证之内。#464 建 PR 前会再读一次远端 |
| 改到所有推送共用的代码 | 新增的记录只给新操作用。旧操作的输出逐字节对照 |
| 主机没重装就开始用 | 明确拒绝，不退回旧操作 |

回滚是装回互相匹配的上一版 Broker 和使用包。依赖新操作的调用方停下，由负责人决定，不自动改用旧操作。已经写入的远端和写者记录不动。

## 未决问题

无。
