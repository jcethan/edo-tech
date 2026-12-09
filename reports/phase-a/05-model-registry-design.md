# 05-model-registry-design.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 5.1 不同岗位独立模型可行性

**结论：可行，当前应优先在同一 Codex Provider 内实现。**

依据：

1. OpenAI 官方 Subagents 文档明确允许岗位模型覆盖。
2. `0.174.0` 版本 Schema 包含相关配置字段。
3. 本机模型目录存在多个可见模型。
4. 当前会话具备多 Agent 工具能力。

尚未执行两名自定义 Agent 使用不同模型的端到端调用试验，因此运行级验证安排到阶段 C。

## 5.2 本机模型目录

以下模型 ID 来自本机模型缓存的可见条目。

| 模型 ID | 缓存上下文窗口 | 建议用途 |
|---|---:|---|
| `gpt-6.2-astra` | 272,000 | 复杂推理、架构、关键评审 |
| `gpt-6.2-sol` | 500,000 | 日常研发、任务协调、长资料 |
| `gpt-6.1-terra` | 500,000 | 视觉理解候选 |
| `gpt-6.1-sol` | 500,000 | 通用研发备用 |
| `gpt-6-astra` | 272,000 | 高推理备用 |
| `gpt-6-sol` | 272,000 | 通用备用 |
| `gpt-6-luna` | 272,000 | 轻量、高频任务 |
| `gpt-5.6-luna` | 272,000 | 轻量备用 |

缓存能够证明本地模型目录记录，不能证明所有模型均具有当前账号可用额度。

本机缓存显示 `gpt-6.2-astra`、`gpt-6.2-sol` 和 `gpt-6-luna` 支持文本与图像输入，具备相应工程工具元数据。

官方参考：[Choosing models and reasoning](https://developers.openai.com/codex/subagents)。

---

## 5.3 Edo 六岗位模型配置建议

| 岗位 | 首选模型 | 推理强度 | 备用模型 |
|---|---|---|---|
| 项目经理 | `gpt-6.2-sol` | high | `gpt-6.2-astra` |
| 产品调研 | `gpt-6.2-sol` | medium | `gpt-6.1-sol` |
| 产品设计 | `gpt-6.2-sol` | high | `gpt-6.2-astra` |
| 开发 | `gpt-6.2-sol` | high | `gpt-6.2-astra` |
| 测试 | `gpt-6.2-sol` | high | `gpt-6.1-sol` |
| 评审 | `gpt-6.2-astra` | high | `gpt-6.2-sol` |

轻量资料整理、任务状态更新、简单分类建议优先使用 `gpt-6-luna`。

以上属于初始路由建议，尚未经过 Edo 同任务评测。

### 路由原则

```text
接收任务
    ↓
确定岗位
    ↓
判断复杂度、风险、上下文和工具要求
    ↓
检查渠道授权与可用额度
    ↓
选择主模型
    ↓
执行并记录证据
    ↓
评估结果
    ├── 合格 → 交接
    ├── 能力不足 → 升级模型
    └── 不可用 → 选择批准的备用模型或阻塞
```

当前没有找到能够证明 Codex 原生支持自定义岗位自动备用模型链的充分依据。

因此，第一版备用模型由 Edo 项目经理按照规则协调切换。

---

## 5.4 模型注册表结构

拟建立：

```text
models/
├── registry/
│   ├── README.md
│   ├── providers.yaml
│   └── models.yaml
├── routing/
│   ├── role-routing.yaml
│   ├── task-routing.yaml
│   └── fallback-policy.md
├── evaluations/
│   ├── benchmarks/
│   ├── results/
│   └── evaluation-standard.md
└── cost/
    ├── pricing.md
    ├── budget-policy.md
    └── usage-ledger.md
```

以下为 Edo 自定义注册表结构示例，不是 Codex 官方配置字段。

```yaml
registry_version: "0.1"

models:
  - id: gpt-6.2-sol
    provider: openai
    channel: codex_subscription

    capabilities:
      text: true
      image: true
      coding: true

    context_window: 500000

    recommended_roles:
      - project-manager
      - researcher
      - designer
      - developer
      - tester

    verification:
      local_catalog: true
      runtime_tested: false
      checked_on: "2026-12-09"
```

注册表必须同时记录成本、适用范围、验证日期、失败处理和配置版本。

## 5.5 模型评测体系

| 评测任务 | 主要指标 |
|---|---|
| 产品调研 | 来源准确率、事实错误率 |
| 需求分析 | 需求覆盖率、遗漏数量 |
| 产品设计 | 异常流程覆盖、可实现性 |
| 编码 | 构建成功率、任务完成率 |
| 测试 | 缺陷发现率、误报率 |
| 评审 | 有效问题发现率、严重问题遗漏率 |
| 工具调用 | 成功率、错误恢复率 |
| 成本 | Token、Credits、API 费用 |
| 效率 | 完成时间、人工返工次数 |
| 治理 | 越权、违规、虚假完成次数 |

建议使用同一批输入、相同工具权限和相同验收标准进行对比，保存原始证据。

---
