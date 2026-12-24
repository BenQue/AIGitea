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
status: pending
branch: change/478-independent-acceptance
created: 2026-12-24
updated: 2026-12-24
---

# #478 · 验证与审查记录

[Spec](spec-independent-acceptance-261224.md) · [Plan](plan-independent-acceptance-261224.md) · [判级](summary-independent-acceptance-261224.md)

## 基线与范围

- 方案审查的基线：`e8a31437641d8441037dcfafb14ea65bd709a2a4`，草稿写在这个主干的隔离副本里。
- 审查期间主干前进到 `2bd448c7c69b1554ba4b7416b98c8d31f5ffcae9`，是 #477 的合并。和本票范围只交集审查证据索引一个文件，使用包仍是 1.30.0。
- 实施的基线：`bea0489f76acbaf5eff1d4a8db1edc21f909dc2f`，是 #468 的合并（PR #469，2026-12-24 20:47）。使用包是 1.31.0。它改过的文件有六个也在本票范围里。路由表和本票合同没有变。
- 请负责人确认的是下表「待确认」一列。确认后如有改动，先更新再迁移，迁移后逐份核对字节。本记录和 Summary 的改动逐处写明。

| 文件 | 第 2 轮受审内容的 SHA-256 | 待确认内容的 SHA-256 |
|---|---|---|
| Spec | `5649e1f20ef454d97573044c8433ccf5e2e82e9c75c19a66cd53ce7ad34e8d76` | `f021f591826c199ea3be44495ef4002d000c90e334f531bd90ba2f0379d5de6f` |
| Plan | `015c2d793194c6b483d1bf0300fbd14e3fe0d3bdd2e81f41fd794febabb6f3c1` | `043b160024bac02798a09ae53caf30700b02d78aebee4e5d2ad07f5040a38bc3` |


本记录负责证明 AC-1 到 AC-18。真实账户隔离、指纹签名、真实构建和真实推送不在本票。

## 确认点 1

- 负责人 2026-12-24 18:14 在项目线程「接任软件工厂蓝图总控」答复「都按建议」，同意合同和五件事，条件是限定核对没有新的阻断。
- 限定核对找出 4 处，改好后复核 PASS。负责人 2026-12-24 19:41 答复「按定稿开工」。
- 批准的内容就是上表「待确认」一列。授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。
- 2026-12-24 20:51 用 `aisoft classify --apply 478` 投影判级，`--verify` 读回 `projected`。流程标签经 broker 改为 `approved`，读回 `approved`、`complexity/complex`、`type/platform`。

## 整批基线

分支从上面的实施基线建立。合同迁入和 G0 都算进整批审核的范围。

```aisoft-execution
{
  "change_base": "bea0489f76acbaf5eff1d4a8db1edc21f909dc2f",
  "tickets": {}
}
```

## 立项前的可行性试验

2026-12-24 在隔离副本里用一次性脚本完成，不算任何 AC 的结论。

| 试了什么 | 看到什么 |
|---|---|
| 在裸 Git 仓库里追加记录，再重复写入同一标识 | 新增一次，重复返回原编号 |
| 六个请求同时占用最后一轮，没有设同步点 | 一个成功，五个被拒 |
| 记录加封、本人签名、最新位置和规范字节 | 见下方输出，每种改动都被发现 |
| 用 P-256 和 Ed25519 密钥签名，再核对 | 正确内容通过。Ed25519 另试了改内容和换命名空间，都不通过 |
| CI 主机上的 `ssh-keygen` 和 Git | 都有，版本 OpenSSH 10.2p1、Git 2.53.0 |
| 现行工具读到带声明的 Summary | 路由、回填、证据检查和文档解析退出 2。判级和终态退出 0，但跳过不写。文档检查报 1 个 GAP。推送的范围读取照常 |
| 对主干最近 12 个合并重算合并结果树 | 12 次都和实际合并后的树相同。10 个的最后一笔提交只改 `pr_url` 和 `status`，2 个在回填后还有记录提交 |
| 计划里的单元测试和命令在改动前运行 | 全部通过。`smoke.sh` 没有在这一步运行 |
| 主干和本票各自发了新使用包版本，再运行 T03 的发布核对 | 用本票起点作基线通过，用新主干作基线被拦下 |

加封试验的完整输出。脚本 `proto2.py` 只放在本机临时目录，SHA-256 是 `6ffa5b8282d480116da9f1781e61be9d395f3a6a7d7ebe11ff2c578c1441829a`，用的是一次性密钥：

```text
intact                                    ok
changed one record, digests untouched      SIGNATURE_INVALID seal at 3
changed developer record, relinked         SIGNATURE_INVALID seal at 2
changed and resealed with another key      SIGNATURE_INVALID seal at 1
middle record removed, relinked            SIGNATURE_INVALID seal at 2
last record (the revocation) missing       TAIL_UNCONFIRMED
old copy with its own old head vs new head TAIL_UNCONFIRMED
approval signed by someone else            SIGNATURE_INVALID owner at 1
canonical check duplicate key refused: duplicate key
canonical check float refused: type
canonical check escaped non-ascii refused: not canonical
canonical check unsorted refused: not canonical
canonical check no newline refused: not canonical
canonical check decomposed refused: string
vector b'{"a":"\xe6\x94\xb6\xe8\xb4\xa7 \\"20\\"\\\\\\n\\t\\u0001","n":[1,true,-5],"z":null}\n' c1430dbf412a402edff8af667d944dedf2b70087445f0b240ea00e6982d7780e
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| `git diff --check`（G0 两笔提交各一次） | PASS | 退出 0 |
| `env -u GIT_EDITOR PYTHONPATH=codex/runtime python3 -B -m unittest tests.test_session_contract tests.test_architecture_governance tests.test_project_leak`（G0 两笔提交各一次） | PASS | 各 49 项 |
| `bash codex/tests/smoke.sh`（G0 第一笔） | FAIL | 退出 1，停在使用包核对：5 个成员和 1.31.0 不一致，要等 T03 发布新版本。它后面的检查没有跑到。第二笔没有重跑 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 合同尚未批准 |
| AC-2 | NOT RUN | 合同尚未批准 |
| AC-3 | NOT RUN | 合同尚未批准 |
| AC-4 | NOT RUN | 合同尚未批准 |
| AC-5 | NOT RUN | 合同尚未批准 |
| AC-6 | NOT RUN | 合同尚未批准 |
| AC-7 | NOT RUN | 合同尚未批准 |
| AC-8 | NOT RUN | 合同尚未批准 |
| AC-9 | NOT RUN | 合同尚未批准 |
| AC-10 | NOT RUN | 合同尚未批准 |
| AC-11 | NOT RUN | 合同尚未批准 |
| AC-12 | NOT RUN | 合同尚未批准 |
| AC-13 | NOT RUN | 合同尚未批准 |
| AC-14 | NOT RUN | 合同尚未批准 |
| AC-15 | NOT RUN | 合同尚未批准 |
| AC-16 | NOT RUN | 合同尚未批准 |
| AC-17 | NOT RUN | 合同尚未批准 |
| AC-18 | NOT RUN | 合同尚未批准 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Claude | Codex（gpt-6.3-astra / high，只读） | `4860c6867ae1972eca63e4fbe56a44dc7fb534a7`，草稿副本里的提交 | FAIL | 8 项阻断、6 项重要、2 项小问题，全部采纳，处置见下表 |
| 方案-2 | Claude | Codex（gpt-6.3-astra / high，只读） | `d2e6e95af6a3474553c8c284c69301de3eb2a238`，草稿副本里的提交 | FAIL | 第 1 轮的 16 项里 9 项已解决、7 项部分解决。剩 5 组要在开工前写清，另有措辞和样例建议，处置见第二张表。达到两轮上限，交负责人在确认点 1 裁决 |
| 方案-2 后的限定核对 | Claude | Codex（gpt-6.3-astra / high，只读，新会话） | `694a1c48b86510a28db5fc087202a6da2c4976b6`，草稿副本里的提交 | FAIL | 只核对第 2 轮之后的改动，负责人 2026-12-24 18:14 同意加这一次。B3、B5 已解决，另有 4 处开工前要改，处置见第三张表 |
| 限定核对的复核 | Claude | Codex（gpt-6.3-astra / high，只读，同一会话） | `321a2122e081bb9d5220641e33177f239b1aab66`，草稿副本里的提交 | PASS | 只确认上面几处改没改对。全部改对，没有带出新的矛盾。Spec 和 Plan 之后没有再改 |
| G0 规则文字 | Claude | Codex（gpt-6.3-astra / high，只读） | `fcb8efddf5ee0cd33b484da1d0be5b075232e258` | PASS-WITH-NITS | 没有阻断。十二处措辞意见采纳十一处，另写定时间格式，并把加封限定在正式记录。不采纳一处：兼容表不写「用真实旧回执验证」，那是本票的验证要求，已在 Spec 第 12 节和 S37 |
| G0 规则文字的复核 | Claude | Codex（gpt-6.3-astra / high，只读，同一会话） | `73c08049d5b06e685a76d0b2bddaf6b8c8a9616f` | PASS | 只核对第二笔改动。都改到位，更早的规则没有删改 |

方案阶段四次的型号、强度和只读权限，都由共用审核工具从审查会话的原始记录读回，与要求一致。原文 SHA-256 依次是 `b90f3054b9ab5d23eb0598ea7e804584e699ca22a5e04eb33e3fdc8b1b42b29b`、`cd1e368848bcbcfe2626b59ba4adaca5accfb550dbfd11fe0665b97cf5496583`、`c47ef5d73aee54c5ad8aa9c92b0c498d74c86dc9f737553cad94fad392f9fde6` 和 `4ee50a5c2b60e1f215fd9784ecf9b08fe358ba668e30475fc08aa544d4b0d6fe`。

G0 两次的原文 SHA-256 依次是 `f7740bfd7793a80e539aae2a30fee262d98d4d40741393b5f5f43be2c18ea781` 和 `1e2f3108a1f04ac9ea1a93d0c409b7e3040bfe437f0275365e6d9ba39f407c93`。型号、强度和只读权限从审查会话的原始记录读回，和要求一致。

### 第 1 轮的处置

| 发现 | 处置 | 落在哪里 |
|---|---|---|
| F01 正式结论的条件不足 | 采纳。来源资格、当前有效性和业务结论分开，正式改为四个条件 | Spec 2、13，S14 |
| F02 签名没保护顺序和时间 | 采纳。保管账户整条加封，最新位置另存，写死规范字节 | Spec 3，S05 到 S07、S16 |
| F03 授权规则不完整 | 采纳。加授权表，重查和占用在同一次更新里 | Spec 5，S04、S09 到 S12 |
| F04 声明和批准没有绑定 | 采纳。分三种情况互相核对 | Spec 1，S15 |
| F05 上游回执条件不足 | 采纳。加上游事实表，补首推核验和唯一 PR | Spec 6，S18、S19、S22 |
| F06 制品和预览证明不了 | 采纳。每个事实写明和什么比，预览改由保管账户写 | Spec 7，S24、S31 |
| F07 校准可能只是有人填写 | 采纳。冻结预期，另外观察错误，断言要有对照 | Spec 8，S26 到 S30 |
| F08 终态条件 | 采纳。分三个时点，加「合并后处置」。部署钩子的办法在第 2 轮后又改了，见下表 | Spec 9、11，S35、S36、S39 |
| F09 Plan 冻结的说法 | 采纳。冻结语义，状态照常推进，先固定起点 | Plan 基线一节 |
| F10 使用包并行发布 | 采纳。发布前可指定本票起点作基线，整合后另审 | Plan 基线一节 |
| F11 探索、保留期等要求 | 采纳。写进约定文件，执行留给后续票 | Spec 14 |
| F12 兼容组合 | 采纳。实测旧工具后改成组合矩阵 | Spec 12，S37 |
| F13 样例和反向证明的缺口 | 采纳。补到 40 个样例，反向证明也补齐 | Plan |
| F14 发布步骤 | 采纳。写明成员登记、现场读取层测试和原文比较 | Plan T03 |
| F15 型号出处 | 采纳。写明负责人原话，G0 改回 high | Plan 角色一节 |
| F16 基线和申请稿来源 | 采纳。两个基线分开写，申请稿以 R2 为准 | 本文基线一节 |

### 第 2 轮剩余发现的处置

| 发现 | 审查方的意见 | 处置 |
|---|---|---|
| B1 终态仍能绕过 | 声明消失又读不到记录库时不能当成没启用，部署钩子能绕过，合并后处置权限过宽 | 采纳。启用登记放进 root 管理的站点配置，证明不了没启用就停。会调用部署钩子的项目首版不能启用，钩子不改。处置要写明允不允许写终态。负责人 2026-12-24 18:14 同意允许，条件是由负责人签明，并注明不是验收通过 |
| B2 正式资格和保管账户、测试正例冲突 | 保管账户自己要能写，测试也要能验证正式通过 | 采纳。级别只在读取时判断。测试分内部判断、公开命令和终态工具三层 |
| B3 返修额度、验收授权和冻结不清 | 首次交验前后怎么算、验收许可、恢复条件 | 采纳。验收单列一项许可。第一条验收运行之后的新候选要引用轮次 |
| B4 制品和业务结果的比较项 | 启动时间没有可比的来源，重跑和沿用校准有歧义，例外能免什么没写，核定例外要裁决 | 采纳前三项的文字。两家都参与过时由负责人本人核定，负责人 2026-12-24 18:14 同意 |
| B5 主干中途发布会卡住 T03 | 独立核对命令仍固定用主干 | 采纳。命令改读同一个环境变量，整合按 #451 的先例写明 |
| 措辞 9 处 | 整数边界、幂等范围、位置恢复、首推有效期、CI 清单、决定前的显示、合并后的到期、内容摘要、PR 编号 | 全部采纳 |
| 样例和反向证明 12 处 | 有的反例会先被别的规则拦住，证明不了它声称的规则 | 全部采纳。反向证明拆到 26 条，每条写明应当失守的反例 |
| 文件范围 | 建议补 `02` 和接入手册 | 采纳。因为不改钩子，去掉钩子和它的测试 |
| 不同步 Verification 模板 | 理由成立，但和申请稿 R2 不同 | 负责人 2026-12-24 18:14 同意不改 |

### 限定核对发现的处置

| 发现 | 处置 |
|---|---|
| 取消启用登记可能放行在途票 | 采纳。切换之前逐票核实，证明不了就不切换。读不出登记状态时，终态工具跳过并提醒 |
| T01 要测还没交付的公开命令 | 采纳。S14 只测内部判断，公开命令的降级移到 T03 的 S34 |
| 有效例外能豁免什么没写清 | 采纳。只豁免写明的业务断言失败，用例仍要执行，原始失败保留，结论写明带了例外 |
| M6 证明不了写入前重查授权 | 采纳。S04 增加许可到期、记录库没有新增的反例，M6 单独对应它 |
| 两处非阻断文字 | 采纳。写明 #477 已合并，三项决定改为负责人已同意。另补回「签发资格」 |

## 遗留风险与未完成项

全部实施、测试、代码审查、合并、安装和现场启用都没有开始。
