# 07-implementation-roadmap.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 7.1 阶段实施路线

| 阶段 | 建设内容 | 核心验收标准 | 当前状态 |
|---|---|---|---|
| A | 环境与生态调研 | 有事实依据、来源、架构和风险 | 已交付 |
| B | 公司基础空间 | 目录、Git、制度、模板可追溯 | 等待批准 |
| C | 六岗位与模型体系 | 可发现、可调用、可验证 | 未开始 |
| D | CrossChatCut 试点 | 正确识别项目、规范和权限 | 未开始 |
| E | 多 Agent 实际协作 | 完整交接及独立评审 | 未开始 |
| F | 治理与回归 | 违规可发现、整改可复测 | 未开始 |
| G | 第三方产品试点 | 有成本、安全和效果证据 | 未开始 |
| H | 公司级验收 | 可在第二个项目重复使用 | 未开始 |

## 7.2 阶段 B 拟创建文件清单

阶段 B 建议采用最小可运行基础结构。

### 根目录

```text
README.md
COMPANY.md
AGENTS.md
.gitignore
```

### 公司管理和组织规范

```text
management/README.md
organization/README.md
organization/responsibilities/RACI.md
organization/permissions/PERMISSION-MATRIX.md
```

### 公司政策

```text
policies/README.md
policies/security/SECURITY.md
policies/quality/QUALITY-GATES.md
policies/git/GIT-POLICY.md
policies/data/DATA-ISOLATION.md
policies/approvals/APPROVAL-MATRIX.md
```

### 基础模板

```text
templates/project/PROJECT-CHARTER.md
templates/task/TASK.md
templates/task/HANDOFF.md
templates/product/PRD.md
templates/engineering/TECHNICAL-DESIGN.md
templates/testing/TEST-REPORT.md
templates/engineering/REVIEW-REPORT.md
templates/governance/INCIDENT.md
templates/governance/DECISION.md
```

### 公司索引和治理入口

```text
projects/PROJECTS.md
governance/README.md
ecosystem/README.md
integrations/README.md
knowledge/README.md
```

### 阶段 A 报告归档

```text
reports/phase-a/01-environment-audit.md
reports/phase-a/02-codex-capabilities.md
reports/phase-a/03-opensource-ecosystem.md
reports/phase-a/04-ai-products-comparison.md
reports/phase-a/05-model-registry-design.md
reports/phase-a/06-edo-architecture.md
reports/phase-a/07-implementation-roadmap.md
reports/phase-a/08-risks-and-decisions.md
```

合计拟新增 **36 个文件**，另包含本地 Git 初始化所需的仓库元数据。

阶段 B 不需要提前创建大量空目录占位文件。其他规划目录可以随实际资产产生逐步建立。

### 阶段 B 验收标准

- 现有总任务书原始内容和路径保持完整。
- 公司定位及组织原则与 V2.1 一致。
- 公司规范能够说明职责、权限和审批边界。
- 基础任务与交接模板完整。
- Git 管理范围明确，排除敏感资产。
- 阶段 A 八份报告完成归档。
- 没有修改 CrossChatCut。
- 没有覆盖用户 Codex 配置。
- 没有关联或推送远程仓库。

---

## 7.3 阶段 C 实施重点

建立六个正式岗位定义。

```text
organization/roles/
├── project-manager.md
├── product-researcher.md
├── product-designer.md
├── developer.md
├── tester.md
└── reviewer.md
```

建立对应的 Codex 配置。

```text
.codex/agents/
├── edo-project-manager.toml
├── edo-product-researcher.toml
├── edo-product-designer.toml
├── edo-developer.toml
├── edo-tester.toml
└── edo-reviewer.toml
```

阶段 C 的重点验证项目：

1. 岗位是否能够被实际发现。
2. 岗位是否加载预期指令。
3. 不同模型和推理强度是否实际生效。
4. 模型不可用时能否正确阻塞或切换。
5. Skills 是否按预期发现。
6. 受限会话能否实现真实权限隔离。
7. 独立会话和恢复机制是否保留必要状态。

所有实际运行结果以届时证据为准。

---

## 7.4 阶段 D—H 验收要求

| 阶段 | 建议实际验证任务 |
|---|---|
| D | 仅基于 CrossChatCut 现有资料完成一次项目接入和只读架构盘点 |
| E | 完成一个经批准的小型研发任务，验证开发、测试、评审交接 |
| F | 使用隔离案例验证越权、虚假完成、遗漏证据等治理行为 |
| G | 使用非敏感试验资料比较 Codex、Orca、Pachat |
| H | 以第二个独立项目验证岗位、Skills、模板、治理的复用性 |

---
