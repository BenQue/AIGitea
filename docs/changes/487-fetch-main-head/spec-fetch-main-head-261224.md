---
issue: 487
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/487
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
confidence: high
risk_flags:
  - functional-change
  - shared-core
  - external-contract
depends_on:
  - 483
  - 486
git_scope:
  - docs/changes/487-fetch-main-head/summary-fetch-main-head-261224.md
  - docs/changes/487-fetch-main-head/spec-fetch-main-head-261224.md
  - docs/changes/487-fetch-main-head/plan-fetch-main-head-261224.md
  - docs/changes/487-fetch-main-head/verification-fetch-main-head-261224.md
  - 06-运维手册与踩坑集.md
  - codex/runtime/aisoft_host_access/broker.py
  - codex/runtime/tests/test_host_access.py
  - codex/runtime/tests/test_project_declared_source.py
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
branch: change/487-fetch-main-head
created: 2026-12-24
updated: 2026-12-25
---

# #487 Spec：`git.fetch.main` 返回 `main_head`

## 目标与原因

[ADR 0004](../../adr/0004-model-selection-separation.md) 的 E5 要求，合同执行中整合主线后仍能生成审查候选。候选工具要判断一次整合是否合规，就得知道可信的主线提交号。

现在 `git.fetch.main` 只返回远端名和状态。调用方只能读本地跟踪分支，而它是可以被改动的本地名字，不能当证据。`git.fetch.change` 已经返回 `remote_head`，本票给主线补上对应的字段。

本票是 ADR 0004 批次表的「一乙」，只提供这个事实，不使用它。

## 范围与非范围

**范围**

1. `git.fetch.main` 成功时返回 `main_head`，站点入口与项目入口相同。
2. 取回与读回不一致时明确失败。
3. `06` 写明字段含义、失败处理，以及旧入口没有这个字段时怎么办。
4. 发布使用包，使项目入口能随包取得新行为。

**非范围**

- 不改审查候选工具、`aisoft` 子命令和会话流程技能。
- 不新增操作，不改参数、身份、凭据、推送规则和分支保护。
- 不改 `git.fetch.change`、`git.push.change` 及 #483 新操作的输出。
- 不安装。合并后由负责人在 Mac 和 VM 两台主机重装。

## 方案与决策

| 决定 | 理由 |
|---|---|
| 字段名为 `main_head`，值为 40 位小写提交号 | 与 `git.fetch.change` 的 `remote_head` 对应，又不会被误认为 change 分支的 tip |
| 先取回，再直接向远端读主线，两者相同才返回 | 推送路径已经这样做。只读本地跟踪分支，证明不了远端的状态 |
| 抽出一个内部函数，取回与推送共用 | 避免同一段核对写两遍。推送的行为和错误不变 |
| 不一致时返回既有错误码 `BASE_BRANCH_STALE`，不自动重试 | 推送对同一情形已用这个码。调用方重跑一次即可，不必新增错误码 |
| 只加字段，不改操作名和参数 | 现有调用方不需要改动。两份操作清单也不变 |

**代价**：每次取回主线多一次对远端的只读查询。主线恰好在取回期间前进时，原来会成功，现在会失败一次。

## 接口、数据与兼容性影响

**成功**　在原有字段之外增加：

```json
{"operation": "git.fetch.main", "remote_name": "<远端名>", "main_head": "<40 位提交号>", "status": "PASS"}
```

`main_head` 表示 broker 在本次取回之后直接从远端读到的主线提交，并且等于刚更新的本地跟踪分支。它不证明该提交经过了审查，也不证明之后主线没有再前进。

**失败**　没有成功回执，因此不会出现 `main_head`。

| 情形 | 错误码 | 处理 |
|---|---|---|
| 取回之后主线又前进 | `BASE_BRANCH_STALE` | 重跑。本地跟踪分支可能已更新 |
| 远端返回空、多条、非法提交号或别的分支 | `RESPONSE_SCHEMA_INVALID` | 停下查明，不重试绕过 |
| 取回或读取本身失败 | 沿用现有错误码 | 沿用现有处理 |

**旧入口**　未重装的站点 broker 和旧版使用包不返回这个字段。需要主线提交号作证据的流程，发现字段缺失就停下，要求重装或升级，不改读本地跟踪分支代替。现有只用跟踪分支的流程不受影响。

**`06` 的文字**　加在 §1.0 说明远端名的段落之后，内容固定为：

> **`git.fetch.main` 的返回值**：成功时带 `main_head`，是 broker 本次取回后直接从远端读到的 `main` 的 40 位提交号，并已与本地跟踪分支核对一致。取回期间 `main` 又前进时返回 `BASE_BRANCH_STALE`，没有 `main_head`，重跑即可，此时跟踪分支可能已经更新。需要主线提交号作证据的流程只认这个字段；返回里没有它，说明该入口还是旧版本，停下重装或升级，不改读本地跟踪分支代替。

## Acceptance criteria

- [ ] AC-1 站点入口与项目入口取回成功时，`main_head` 等于远端主线的真实提交，也等于取回后的本地跟踪分支。原有字段的名称和值不变。
- [ ] AC-2 远端名不是 `origin` 时，读取的是该项目声明的远端，`main_head` 正确，其他远端不被访问。
- [ ] AC-3 取回后、读回前主线前进时返回 `BASE_BRANCH_STALE`，没有成功回执。随后重跑成功，并返回新的提交号。
- [ ] AC-4 远端读回为空、多条、短提交号、大写提交号或别的分支名时，返回 `RESPONSE_SCHEMA_INVALID`，没有成功回执。
- [ ] AC-5 操作清单、参数、身份与权限不变。`git.fetch.change`、`git.push.change` 和 #483 新操作的成功与失败输出，同一批样例改动前后一致。推送路径不增加远端调用。
- [ ] AC-6 `06` 按上文写明返回值、失败处理和旧入口的处理。
- [ ] AC-7 使用包追加新版本，已发布的历史逐字节不变。全量单测与 smoke 通过。

## 风险与回滚约束

| 风险 | 处理 |
|---|---|
| 与 #483 改同一处代码和同一册文档，#486 又改了路由表 | 本票在两者合并后才开工。分支已移到含两者的主线，前提逐条核对过，见 verification |
| 抽取共用函数影响推送 | 推送的远端调用次数、顺序和错误码由测试固定，AC-5 做前后对照 |
| 多个会话共用同一份本地仓库，跟踪分支被别的会话更新 | 只比较本次读到的远端值。不一致就失败，不返回猜测值 |
| 合并后有人以为已生效 | 完成记录写明源码合并、使用包发布和两台重装是三件事。重装前站点入口仍是旧行为 |

**回滚**　revert 本 PR，并追加一个新的使用包版本。已重装的主机要再装一次才会恢复旧行为。字段消失后，依赖它的流程会停下，不会放行。

## 未决问题

无。
