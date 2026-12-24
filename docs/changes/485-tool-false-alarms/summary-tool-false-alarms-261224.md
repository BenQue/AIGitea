---
issue: 485
gitea_url: http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/485
change_type: bugfix
requested_complexity: auto
assessed_complexity: small
effective_complexity: small
contract_effect: restore
reason: 两个只读检查工具在正常环境里误拒，恢复它们原本的用途，改动局部，可以直接退回。
risk_flags: []
required_docs:
  - summary
  - spec
documents:
  summary: summary-tool-false-alarms-261224.md
  spec: spec-tool-false-alarms-261224.md
route_provider: claude
route:
  process: small-direct
  tier: standard
  effort: high
  skills: verification-before-completion
  method: debug-first
  verify: targeted
  review: human-merge
  confirm: 2
confidence: high
override_reason: effort 由 R5 的 medium 改为 high。负责人 2026-12-24 确认平台改进按选型表 V1.0，Claude 常规开发用 Sonnet 5.6 / high。
depends_on: []
status: approved
branch: change/485-tool-false-alarms
pr_url:
created: 2026-12-24
updated: 2026-12-24
---

# #485 · 漂移检查和能力查询在正常环境里误报

## 索引

- Issue：http://gitea-ci.orb.local:3000/admin/aisoft-platform/issues/485
- 状态见 front matter `status`，PR 见 `pr_url`，文档见 `documents`。需求、范围、验收与风险只写在 [Spec](spec-tool-false-alarms-261224.md)。

## AI 判级

```yaml
change_type: bugfix
requested_complexity: auto
assessed_complexity: small
effective_complexity: small
contract_effect: restore
reason: 两个只读检查工具在正常环境里误拒，恢复它们原本的用途，改动局部，可以直接退回。
risk_flags: []
required_docs:
  - summary
  - spec
confidence: high
override_reason: effort 由 R5 的 medium 改为 high。负责人 2026-12-24 确认平台改进按选型表 V1.0，Claude 常规开发用 Sonnet 5.6 / high。
```

### 判级证据

- 两处都是既有工具的误拒，修好后回到原来的用途，没有新功能，也不改规则文字、使用包、安装脚本和凭据。
- 能力查询放行的只是 `GIT_EDITOR` 一个名字。它不影响读哪个仓库、对象、索引或配置，工具执行 Git 时本来就清掉所有 `GIT_` 变量。其他变量照旧拒绝，所以没有放宽来源核对。
- 证据可以由差异、定向测试和必需 CI 复现，不需要 Verification。

### 缺失的 acceptance criteria 或决策

- 无。

## 确认点 1

- 负责人 2026-12-24 22:56 在项目线程答复「这两份合同开工 #485 和 #486」。之前 21:48 已同意立一张小票修这两处误报。
- 授权范围是合同内的本地实现、测试和修复，不含推送、建 PR、合并、安装和部署。提交唯一最终 PR 前还要确认点 2。
