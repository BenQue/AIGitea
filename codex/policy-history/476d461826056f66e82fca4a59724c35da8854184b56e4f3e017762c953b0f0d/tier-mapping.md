### 7.3 模型档位

路由卡只写档位 `tier`（standard / frontier / max）与推理强度 `effort`（medium / high / max），型号按工具在这里映射。
**型号按工具映射，合同只写档位**：型号会变，路由表与 summary 不变。任务选择可以明确工具、模型和原生推理档位。

| tier | Claude Code | Codex | Cursor |
|---|---|---|---|
| standard | Sonnet 5.5 | 默认模型 | 由项目 profile 选 |
| frontier | Opus 5.5 | 高推理档 | 由项目 profile 选 |
| max | Fable 5.1 | 高推理档 | 由项目 profile 选 |

`effort` 与 tier 独立：Claude Code 映射到会话的 effort 设置，Codex 映射到推理强度配置。

Antigravity 和 Kimi 按项目准许的能力映射选择模型和原生推理档位，Cursor 同样按任务选型。用当前工具报告的本次运行实值核对指定组合。模型目录只证明可选。工具、模型或档位与明确要求不符时先提示，禁止静默替换。
