---
issue: 454
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/454
change_type: bugfix
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - shared-core
depends_on: []
git_scope:
  - docs/changes/454-plan-ac-range-strict/summary-plan-ac-range-strict-261118.md
  - docs/changes/454-plan-ac-range-strict/spec-plan-ac-range-strict-261118.md
  - docs/changes/454-plan-ac-range-strict/plan-plan-ac-range-strict-261118.md
  - docs/changes/454-plan-ac-range-strict/verification-plan-ac-range-strict-261118.md
  - codex/runtime/aisoft_loop/ticket_execution.py
  - codex/runtime/tests/test_ticket_execution.py
  - templates/docs/changes/_template/plan.md
  - codex/config/change-template-sync.json
  - usage/bundle.json
  - docs/governance/review-evidence-index.md
branch: change/454-plan-ac-range-strict
created: 2026-11-18
updated: 2026-11-20
---

# plan AC 字段遇到不认识的写法要报错

## 目标与原因

`parse_plan` 从每张票的 `- **AC**：` 字段提取 AC 集合，完成记录校验要求 `entry.ac` 恰好等于这个集合全 PASS。
现行正则 `\bAC-([0-9]+)\b(?:\s*[-–—]\s*AC-([0-9]+)\b)?` 对不认识的写法静默少取，完成闸门随之少校验，且不报任何错。
#451 T02 写 `AC-1 至 AC-8`，只解析出 AC-1 与 AC-8，完成记录少校验六条。

实测的静默失败：

1. 非短横线范围只取首尾：`至`、`到`（带空格）、`~`、`～`、`..`、`to`、`through`、`−`（U+2212）、`‒`。
2. 省略前缀的范围只取首个：`AC-1–8`、`AC-1-8`、`AC-1 至 8`。
3. 紧贴汉字的编号整个丢失：Python `\b` 把汉字算单词字符，`AC-1和AC-2` 为空，`以及AC-7` 漏掉 AC-7，`AC-1到AC-8、AC-9` 只得 AC-9。
4. 形似编号被忽略：`ac-1`、`AC1`、`AC- 1`。

原则：不猜语义，认不出就大声失败，提示作者改写。

## 范围与非范围

范围：

- `ticket_execution.py` 的 AC 提取改为白名单语法（2026-11-20 负责人裁决选项 A，取代原先的黑名单写法；Codex R1、R2 证明黑名单每轮都能被绕过）：
  - AC 字段必须以编号列表开头。列表项是 `AC-n` 或 `AC-a–AC-b`（`n`、`a`、`b` 为不以 0 开头的 ASCII 数字；范围只用 `-`、`–` 或 `—`，两侧可有空白），每项后可带一个括号注释 `（…）` 或 `(…)`；项与项之间用 `、`、`，`、`,`、`；`、`;`、`/` 或空白分隔。
  - 列表之后可以接说明文字。括号注释与说明文字（NFKC 归一化后）不得含任何数字，所以说明里写不出第二个编号。
  - 整个字段不得含不可见格式字符（Unicode Cf 类）。
  - 每张票恰好一个 `AC` 字段，且只占一行：结构判定前先 NFKC 并去掉 Cf 字符；票内每个以 `- **` 开头的行必须按原文以 `- **` 开头，并是完整字段头：闭合的加粗标签、标签可见文字去空白后非空、紧跟冒号，且标签可见文字里不得出现独立的 AC 一词（含 `AC-n`）；标签内的行内代码（同长度反引号成对）按其文字计入标签、其中的 `**:` 不结束标签，反引号无法配对时报错；其余行去掉规范 `AC-n` 引用后，第一个冒号之前、或列表项（含复选框）内容中不得出现独立的 AC 一词（ASCII 字母边界、不分大小写）；AC 字段头之后到下一个完整字段头之前只允许空行（含围栏在内的任何非空行都算续行）；字段头必须恰好一个且为规范写法 `- **AC**：` 或 `- **AC**:`，否则报错并给出票内行号；有续行时报错并给出续行行号；空字段报偏移 0；写在其他字段里的 AC 编号只是引用，不进入完成校验集合；单个编号最多 6 位数字；数字判定用 `str.isdigit()`（含 ①、❽ 等 Unicode 数字）；括号注释按配对读取一层外层括号，内部可含成对括号。
  - 不满足以上任一条一律 `ContractError`，消息给出字段内偏移和改写提示（`AC-a–AC-b` 或逐条列出），不回显字段原文。
  - 据此，`AC-1 至 AC-8`、`AC-1–8`、`ac-1`、`AC1`、`` `AC-1` ``、`AC-1和AC-2`、`AC-1；配合 AC-6/AC-7`、`AC-1（2 个样例）` 都会报错；作者改写为纯列表即可。
- 新增回归用例覆盖：Codex R1、R2 的全部反例报错；合法列表、范围、括号注释与不含数字的说明照常解析。
- plan 模板 AC 行写明可用的范围写法；同 PR 刷新 change-template-sync digest，发布 1.25.1 补丁版。

非范围：

- 不改写已合并的历史 plan（#451 已关闭，不再被解析）。
- 不新增「plan 各票 AC 并集覆盖 spec 全部 AC」的交叉校验，也不处理「除 AC-5」这类排除语义（现行为多校验，方向安全）。
- 不扫描、不改下游项目的 plan；项目随发布包采用时新行为生效。
- 不改 broker、CI、安装器或技能。

## Acceptance criteria

- [ ] AC-1：Issue 列出的四类失败写法、Codex R1/R2 的反例、编号夹在说明文字里（如 `AC-1和AC-2`）与不可见字符各有回归用例，断言 `ContractError` 且消息含改写提示、不含字段原文；合法列表、范围、括号注释与不含数字的说明断言解析出完整集合。
- [ ] AC-2：仓库 `docs/changes/` 下现有全部能被 `parse_plan` 解析的 plan 逐票比对改动前后结果：AC 字段符合白名单语法的票集合不变；不符合的票改为报错，逐条列出并核对对应 Issue 已合并关闭（不再被执行入口读取）。比对脚本与结果记入 verification。
- [ ] AC-3：反向证明：把 AC 提取恢复为旧正则后，AC-1 的新用例至少一条失败；恢复新实现后 `test_ticket_execution` 全绿，完整 `bash codex/tests/smoke.sh` 退出 0。
- [ ] AC-4：plan 模板 AC 行写明范围只用 `AC-a–AC-b` 或逐条列出；`change-template-sync.sh --refresh-digest` 后 digest 检查通过。
- [ ] AC-5：`usage/bundle.json` 只追加 1.25.1（patch），既有 release 不变，`usage-bundle.sh --verify` 通过。

## 风险与回滚约束

- 风险：某个在途 plan 用了合理但被拒的写法，执行入口会报错。这是本票有意的行为，消息给出改写方法；仓库内在途 plan 为零（AC-2 比对覆盖）。
- 风险：白名单会拒绝一些合理但不规范的写法（例如说明里写「2FA」「3D」或注释里写数字）。这是有意的：报错可见且消息给出改写方法，比静默少校验安全。
- 回滚：revert 本 PR 并发布下一个补丁版本恢复旧解析；无数据与状态迁移。

## 接口、数据与兼容性影响

- 函数签名与返回结构不变：`parse_plan(text)['tickets'][tid]['ac']` 仍是排序后的 `AC-n` 列表。
- 兼容性变化：不符合白名单语法的 AC 字段（含此前静默少取的写法，以及在说明文字或括号注释里写数字的写法）改为 `ContractError`。已合并关闭的历史 plan 不再被执行入口读取，不改写。
- 发布包：`ticket_execution.py` 与 plan 模板是成员，补丁版 1.25.1；项目按自己的 pin 采用，旧 pin 合法。

## 未决问题

无。
