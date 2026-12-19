---
issue: 474
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/474
change_type: platform
requested_complexity: auto
assessed_complexity: complex
effective_complexity: complex
contract_effect: add
risk_flags:
  - agent-governance
  - platform-governance
  - external-contract
  - shared-core
confidence: high
status: pending
depends_on: []
branch: change/474-acceptance-evidence-check
created: 2026-12-19
updated: 2026-12-19
---

# #474 · 验证与独立审核

## 基线与范围

准备基线 origin/main `8ccfb1ed6905974dbaf57509866df2ce9acb00b0`，独立工作树只写本票合同。正式启动后才按批准版本封存样本和成本基线。本票既有检查与新诊断分别留证，不自证。

## 整批基线

```aisoft-execution
{"change_base":"8ccfb1ed6905974dbaf57509866df2ce9acb00b0","tickets":{}}
```

## 执行结果

| Command / check | Result | Evidence |
|---|---|---|
| T01 技能与样本、T02 实施与反证 | NOT RUN | 负责人尚未批准启动 |
| 历史回放、成本、发布包、代码审查及回归 | NOT RUN | 方案审核不证明实现 |
| PR、CI、合并、重装、送达及归档 | NOT RUN | 按交付时点另核 |

## Acceptance criteria 结果

| AC | 结论 | 证据 |
|---|---|---|
| AC-1 | NOT RUN | T01 待启动 |
| AC-2 | NOT RUN | T01 待启动 |
| AC-3 | NOT RUN | T02 待启动 |
| AC-4 | NOT RUN | T02 待启动 |
| AC-5 | NOT RUN | T02 待启动 |
| AC-6 | NOT RUN | T02 待启动 |
| AC-7 | NOT RUN | T02 待启动 |
| AC-8 | NOT RUN | T02 待启动 |
| AC-9 | NOT RUN | T02 待启动 |
| AC-10 | NOT RUN | T02 待启动 |
| AC-11 | NOT RUN | T02 待启动 |
| AC-12 | NOT RUN | T02 待启动 |
| AC-13 | NOT RUN | T02 待启动 |
| AC-14 | NOT RUN | T02 待启动 |

## 交叉审查

| 轮次 | 实现方 | 审查方 | exact head | 结论 | 发现与处置 |
|---|---|---|---|---|---|
| 方案-1 | Codex | Claude Opus 5.5 high | 319e2a5860482dec214c3f00fb9640375fb8a77d | FAIL | B1 以唯一任务 done、回执 PASS 和正式部分结论识别冲突，正文分段不免。B2 明确逐字引文与推断计数、零基线、必要补查和未达标处置。修订交原审核方复核。 |
| 方案-2 | Codex | Claude Opus 5.5 high | 7e765f699a1aaef1ccc4222c05bd89b614870a26 | PASS | 增量复核确认 B1、B2 与六项建议已解决，无新增阻断。三项非阻断建议按下文在既有任务中处理。 |

## 确认点 1 前的合同核对

- 方案-1 静态审查范围为基线至表中候选的 Spec、Plan、Summary。审核方未执行测试或诊断，未直接读取历史 Git 对象，未检查历史票现场。四个样本仅作方案依据。未将历史材料认作本票完成证据。
- 两项阻断均采纳其问题判断。B2 保留负责人讨论过的五题合计降幅、零基线不恶化与查询数不增加。允许两组使用可回查的原文短引，必要补查计数，不为达标放松判据。
- 其余六项一并采纳。离线校验与现场隔离，H04 明列限定结论，整票完成按非空图全部 done，留存操作序列原文，独立审核旧基线，N12 声明文件缺失退出 2。
- #470 的 H01 正式结果第 2913 行、回执第 1329 行和 T06 done 相冲突。H02 第 2963 行仍部分但 T06 已恢复进行中。#472 的 H03 第 482 行为历史表，H04 第 606–621 行为本票结果。此为规划时原文定位，不代替 T01 基线和 T02 回放。

- 方案-2 只复核方案-1 至方案-2 的修订及影响，含 Verification 增量和四个版本的固定摘录。两轮 Herdr 可见只读原件均已核收、校验并留存，审核职责结束，原生历史保留。原件 SHA-256 分别为 `feb14c8a17712899edb7389d064c47f4c7864c8c014f8bf4ea1a6726cfad6cda` 和 `aa29c367139618bb00b8b5bfca77c7453d176b722f0da4deaa9c481d2b42eae3`。
- 复审非阻断建议纳入原范围。T01 冻结计量时两组均将路径与行号前缀计入其余输出。T02 按短字段限制可引用任务状态和单项 AC 结果，不能安全展示时只给位置。缺现场祖先等仅在回执核对项记 REVIEW，不改正式结论的有无。未修改复审过的 Spec 和 Plan。
- 已有基线若十分精简，五题合计降幅仍可能不足。AC-12 继续按原判据执行，实际效果待测。审核未独立查证远端评论或执行回放。当前只做合同预检，文档检查 217 个变更目录、gap=0，判级 projected，路由无差异，未获启动授权。
