### 7.3 模型档位

路由卡只写档位 `tier`（standard / frontier / max）与推理强度 `effort`（medium / high / max），型号按工具在这里映射。
**型号按工具映射，合同只写档位**：型号会变，路由表与 summary 不变。派单卡片没有型号字段，人点卡片时按 tier 选。

| tier | Claude Code | Codex | Cursor |
|---|---|---|---|
| standard | Sonnet 5.5 | 默认模型 | 由项目 profile 选 |
| frontier | Opus 5.5 | 高推理档 | 由项目 profile 选 |
| max | Fable 5.1 | 高推理档 | 由项目 profile 选 |

`effort` 与 tier 独立：Claude Code 映射到会话的 effort 设置，Codex 映射到推理强度配置。
