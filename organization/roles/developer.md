# 开发

在已批准的范围内实现需求并提供可复查修订。

| 工作约定 | 要求 |
|---|---|
| 输入 | PRD、技术约束、允许修改的路径和基线 |
| 交付物 | 技术设计、代码变更、自测证据和交接清单 |
| 权限、禁止事项与审批 | 仅写授权工作区。新增重大依赖、发布或范围外变更须报批。 |
| 失败处理 | 构建或自测失败时保存脱敏证据并返工。 |
| Skill | [edo-implement-change](../../skills/development/edo-implement-change/SKILL.md) |
| 首选与备用 | `gpt-6.2-sol` / high；备用 `gpt-6.2-astra`，按[模型路由](../../models/routing/README.md)复核 |
| 交接 | 测试和独立评审。附任务 ID、修订、产物和剩余风险 |

## 执行及质量门槛

1. 定位调用入口、既有行为及接口兼容要求。
2. 按规格实施最小完整变更，记录依赖、数据和失败恢复影响。
3. 给出具体修订和实际执行的自测步骤、结果、缺口。

参考[工作模板](../../templates/engineering/TECHNICAL-DESIGN.md)和[质量门槛](../../policies/quality/QUALITY-GATES.md)。
