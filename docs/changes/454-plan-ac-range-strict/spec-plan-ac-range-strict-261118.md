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
updated: 2026-11-18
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

- `ticket_execution.py` 的 AC 提取改为：编号边界只按 ASCII 字母、数字与下划线判断；范围只认两端都是完整 `AC-n`、中间是 `-`、`–` 或 `—`（两侧可有空白）。
- 下列写法一律 `ContractError`，消息说明改用 `AC-a–AC-b` 或逐条列出：
  - 两个编号之间、或编号与裸数字之间出现范围式连接：`至`、`到`、`~`、`～`、`〜`、两个及以上的 `.`、`…`、`to`、`through`、`thru`、`−`、`‒`、`―`；
  - 短横线范围的右端是裸数字（`AC-1–8`）；
  - 不规范的编号（大小写不同、缺连字符或连字符后有空白，如 `ac-1`、`Ac-1`、`AC1`、`AC- 1`）。
- 普通列表与说明照常：`、`、`，`、`,`、`/`、`；`、空白、括号注释、「配合」「以及」等文字。
- 新增回归用例覆盖上述每一类，以及中文紧贴列表解析出完整集合。
- plan 模板 AC 行写明可用的范围写法；同 PR 刷新 change-template-sync digest，发布 1.25.1 补丁版。

非范围：

- 不改写已合并的历史 plan（#451 已关闭，不再被解析）。
- 不新增「plan 各票 AC 并集覆盖 spec 全部 AC」的交叉校验，也不处理「除 AC-5」这类排除语义（现行为多校验，方向安全）。
- 不扫描、不改下游项目的 plan；项目随发布包采用时新行为生效。
- 不改 broker、CI、安装器或技能。

## Acceptance criteria

- [ ] AC-1：四类失败写法各至少一个回归用例，断言 `ContractError` 且消息含改写提示；`AC-1和AC-2`、`以及AC-7` 这类紧贴汉字的列表断言解析出完整集合。
- [ ] AC-2：仓库 `docs/changes/` 下现有全部能被 `parse_plan` 解析的 plan，除 #451 外每票 AC 集合与改动前逐一相同；#451 T02 改为报错。比对脚本与结果记入 verification。
- [ ] AC-3：反向证明：把 AC 提取恢复为旧正则后，AC-1 的新用例至少一条失败；恢复新实现后 `test_ticket_execution` 全绿，完整 `bash codex/tests/smoke.sh` 退出 0。
- [ ] AC-4：plan 模板 AC 行写明范围只用 `AC-a–AC-b` 或逐条列出；`change-template-sync.sh --refresh-digest` 后 digest 检查通过。
- [ ] AC-5：`usage/bundle.json` 只追加 1.25.1（patch），既有 release 不变，`usage-bundle.sh --verify` 通过。

## 风险与回滚约束

- 风险：某个在途 plan 用了合理但被拒的写法，执行入口会报错。这是本票有意的行为，消息给出改写方法；仓库内在途 plan 为零（AC-2 比对覆盖）。
- 风险：编号边界放宽为 ASCII 后，正文里本不想作为编号的 `AC-n` 被纳入（例如说明文字里提到别的 AC）。现行为在有空格时同样纳入，只是让汉字紧贴时一致；方向是多校验。
- 回滚：revert 本 PR 并发布下一个补丁版本恢复旧解析；无数据与状态迁移。

## 接口、数据与兼容性影响

- 函数签名与返回结构不变：`parse_plan(text)['tickets'][tid]['ac']` 仍是排序后的 `AC-n` 列表。
- 兼容性变化仅限：此前静默少取的写法改为 `ContractError`；紧贴汉字的编号由丢失改为纳入。
- 发布包：`ticket_execution.py` 与 plan 模板是成员，补丁版 1.25.1；项目按自己的 pin 采用，旧 pin 合法。

## 未决问题

无。
