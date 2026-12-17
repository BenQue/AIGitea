---
issue: 468
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/468
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: change
confidence: high
risk_flags:
  - agent-governance
  - platform-governance
depends_on: []
status: pending
branch: change/468-ff-local-main
created: 2026-12-17
updated: 2026-12-17
---

# #468 收尾快进本机主 checkout · 验证记录

## 基线与范围

- Commit SHA：交叉审查的 exact head 记在「交叉审查」表。
- 基线：开票时 broker `git.fetch.main` 读回 `origin/main` = `e91d62e8487779bda7227268684541a821440f2d`，worktree 由它创建，也是 change_base。
- 环境：Mac 本机，worktree `/private/tmp/issue-468-ff-local-main`，branch `change/468-ff-local-main`。
- 本记录负责证明的 acceptance criteria：AC-1 至 AC-7 的真实执行结果。

## 会话记录

按阶段一行，记录实际读回，不写计划值。

| 阶段 | 会话 | provider | 型号 / 推理强度（读回） | 范围或 head | 结果 |
|---|---|---|---|---|---|
| 写合同 | Claude Code `e1e85071-2e27-498b-8916-2189dfe3ac27`（桌面会话 `local_d459cbd0-eb23-429c-bdbb-46c8820af9ae`） | claude | `claude-opus-5-5` / `xhigh`（2026-12-17 `get_session self` 读回） | change_base 起的四份映射文档 | 进行中，停在确认点 1 |

## 方案阶段核实（确认点 1 前）

- 根因读证：`codex/runtime/aisoft_host_access/broker.py` 的 `_git` 对 `git.fetch.main` 只执行 `git fetch <remote> refs/heads/main:refs/remotes/<remote>/main` 并返回含 `remote_name` 与 `checkout` 的回执；`project_source.py` 注明项目来源复用同一 `HostAccessBroker`。`codex/tools/aisoft` 的 `--repo` 缺省为当前 git 顶层目录。`06` 踩坑 20 记录全部 installer 在源 checkout 落后 upstream 时拒装。
- 本次开票时的回执：`{"checkout": "/Users/benque/MyDocs/AISoftPlatform", "operation": "git.fetch.main", "project": "aisoft-platform", "remote_name": "origin", "status": "PASS"}`。
- 开票正文更正：初稿写了「`git branch -d change/N-…` 因 HEAD 不含 merge 而报未合并」。在会话 scratchpad 的临时仓库里实测：`git worktree add -b change/1-x origin/main` 会把 upstream 设为 `origin/main`，本地 `main` 落后 2 个提交时 `git branch -d change/1-x` 只警告「has been merged to 'refs/remotes/origin/main', but not yet merged to HEAD」并以 0 退出删除。这条后果不成立，已用 broker `gitea.issue.update` 从正文删去，spec 也未采用。
- Matt `triage`、`to-spec`、`to-tickets` 在本机 Claude 插件里标为 `disable-model-invocation`，会话不能调用。判级按 `03` §2 与路由表写进 summary 并发判级评论；spec 与 plan 按平台 change 模板直接编写。路由卡 skills 按路由表照录。

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| broker `gitea.issue.list --state open`（查重） | PASS | 开放 Issue 为 #464、#459、#456、#455，没有同题 |
| broker `gitea.issue.create`（入口标签 `triage/needs-triage`） | PASS | Issue #468 已建，http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/468 |
| broker `gitea.issue.update --number 468` | PASS | 删去 `git branch -d` 那条不成立的后果，见上节 |
| broker `git.fetch.main` | PASS | `origin/main` = `e91d62e8487779bda7227268684541a821440f2d` |
| `codex/tools/aisoft change-name 468 ff-local-main` | PASS | `change/468-ff-local-main` |
| `claim-worktree --branch change/468-ff-local-main --worktree /private/tmp/issue-468-ff-local-main`（`AISOFT_SESSION_ID` 为写合同会话 id） | PASS | `"result": "created"`，session `e1e85071-2e27-498b-8916-2189dfe3ac27` |
| `codex/tools/aisoft resolve-route 468 --provider claude` | PASS | `matched_rules` R3，`differences` 为空；`policy_sha256` `e589e3f45d68c9ae9968f81888d3793accd50023df9dad60211f64eab77cb9ae` |
| `codex/tools/aisoft classify 468`（文档预检） | PASS | 「文档预检 #468: OK」；路由行与 summary 一致；计划 `set-classification` platform/complex，未写入 |
| `codex/tools/aisoft check-change-documents` | PASS | `result: changes=215 pass=2 gap=0` |
| runtime `parse_plan` | PASS | T01 依赖无，AC-1 至 AC-7，5 条命令 |
| 写合同会话的预演（不替代 T01 的独立演练）：scratchpad 临时仓库按「情景与预期」五个情景跑候选 A 的命令 | PASS | 落后且干净：三条成立，`Fast-forward`，`## main...origin/main`，merge 祖先退出 0；已一致：`Already up to date.`；在 `side` 分支：第一条拦下；未跟踪文件：`?? scratch.txt` 第二条拦下；本地领先：`merge-base --is-ancestor` 退出 1 |
| 写合同会话的预演：把候选 A 套到 scratchpad 里的技能副本，统计收尾节内各钉子短语出现次数 | PASS | 候选 A 的 13 个关键短语、第 9 步报告、「第 7 步不能省」与第 1 步两个既有钉子各出现 1 次；快进出现在 `aisoft complete --project <id> --range <range>` 之前；技能内步骤引用为第 1、3–6、7、6 步，与新编号一致 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | 待 G0 |
| AC-2 | NOT RUN | 待 G0 |
| AC-3 | NOT RUN | 待 G0 |
| AC-4 | NOT RUN | 待 G0 |
| AC-5 | NOT RUN | 待 T01 |
| AC-6 | NOT RUN | 待 T01 |
| AC-7 | NOT RUN | 待 G0 与 T01 |

## 交叉审查

平台仓 complex，按 `03` §7「交叉审核」由未参与实现的 Codex 只读审查。

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 代码-1 | Claude | 待填写 | 待填写 | NOT RUN | 待填写 |

## 遗留风险与未完成项

- 合并后的真实快进在本票收尾时第一次执行，结果写进收尾报告，不在本记录内。
- 安装、required CI、push 与 PR 均未运行。

## 执行证据

```aisoft-execution
{
  "change_base": "e91d62e8487779bda7227268684541a821440f2d",
  "tickets": {}
}
```
