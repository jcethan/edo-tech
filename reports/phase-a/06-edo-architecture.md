# 06-edo-architecture.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 6.1 Edo 最终组织架构建议

```mermaid
flowchart TB
    H["用户<br/>创始人 · 最终决策者"]
    H --> C["Edo 公司级管理与治理"]

    C --> R["组织与岗位"]
    C --> S["Skills 与知识"]
    C --> G["规范与质量治理"]
    C --> M["模型与成本"]
    C --> I["产品集成与开源生态"]

    C --> P["项目管理体系"]

    P --> A["CrossChatCut 项目经理 Agent"]
    P --> B["未来项目经理 Agent"]

    A --> A1["产品调研 Agent"]
    A --> A2["产品设计 Agent"]
    A --> A3["开发 Agent"]
    A --> A4["测试 Agent"]
    A --> A5["独立评审 Agent"]

    A4 --> Q["质量证据"]
    A5 --> Q
    Q --> H
```

公司级负责公共资产、制度和能力管理。

每个项目拥有独立的六岗位团队实例，各项目之间共享经过批准的专业能力，并分别保存业务资料和交付记录。

## 6.2 六岗位职责与权限

| 岗位 | 核心交付物 | 默认权限建议 | 明确禁止 |
|---|---|---|---|
| 项目经理 | 计划、任务、状态、汇报 | 项目管理资料写入 | 自批重大变更、代替评审 |
| 产品调研 | 来源报告、竞品矩阵 | 公开资料检索、调研文档写入 | 编造事实、擅自上传业务资料 |
| 产品设计 | PRD、流程、原型、验收标准 | 产品设计资产写入 | 擅改战略、修改业务代码 |
| 开发 | 代码、技术方案、自测证据 | 授权代码范围写入 | 越范围重构、擅自发布 |
| 测试 | 测试用例、缺陷、测试报告 | 测试资产及隔离环境 | 无证据报告通过 |
| 评审 | 问题清单、风险、评审结论 | 被评审资产只读 | 自审自批、擅改被审代码 |

后续每个岗位均按任务书第 5 节建立完整岗位说明，包括使命、输入、输出、Skills、执行步骤、模型、权限、审批、质量门槛、交接及失败处理。

---

## 6.3 Edo 最终目录结构建议

以下为阶段 A 定稿建议，尚未创建。

```text
E:\Edo\
│
├── README.md
├── AGENTS.md
├── COMPANY.md
├── .gitignore
│
├── company\
│   └── doc\
│       └── Edo-OPC-AI-Company-V2.1.md   [现有]
│
├── management\
│   ├── strategy\
│   ├── operations\
│   ├── finance\
│   └── administration\
│
├── organization\
│   ├── roles\
│   ├── agents\
│   ├── responsibilities\
│   └── permissions\
│
├── skills\
│   ├── research\
│   ├── product\
│   ├── development\
│   ├── testing\
│   ├── review\
│   ├── management\
│   └── governance\
│
├── policies\
│   ├── security\
│   ├── quality\
│   ├── git\
│   ├── data\
│   └── approvals\
│
├── workflows\
│   ├── research\
│   ├── product\
│   ├── development\
│   ├── testing\
│   ├── review\
│   └── delivery\
│
├── knowledge\
│   ├── engineering\
│   ├── product\
│   ├── operations\
│   └── lessons-learned\
│
├── templates\
│   ├── project\
│   ├── task\
│   ├── product\
│   ├── engineering\
│   ├── testing\
│   └── governance\
│
├── models\
│   ├── registry\
│   ├── routing\
│   ├── evaluations\
│   └── cost\
│
├── integrations\
│   ├── codex\
│   ├── orca\
│   ├── pachat\
│   └── candidates\
│
├── ecosystem\
│   ├── discovery\
│   ├── evaluations\
│   ├── adopted\
│   └── rejected\
│
├── governance\
│   ├── incidents\
│   ├── corrections\
│   ├── rule-changes\
│   ├── regression-cases\
│   └── evaluations\
│
├── projects\
│   └── PROJECTS.md
│
├── shared\
├── archive\
├── reports\
│   └── phase-a\
│
├── .codex\                         [阶段 C]
│   ├── config.toml
│   └── agents\
│
└── .agents\                        [阶段 C]
    └── skills\
```

该方案保留 V2.1 的目录规划和现有总任务书，补充了实际产品配置与公司资产之间的对应关系。

### 核心资产关系

| 资产 | 存放位置 | 作用 |
|---|---|---|
| 公司章程 | COMPANY.md | 定义公司 |
| 执行指导 | AGENTS.md | 指导 Codex |
| 岗位职责 | organization/roles | 定义岗位 |
| 专业能力 | skills | 长期维护 |
| 执行配置 | .codex/agents | 供 Codex 调用 |
| 技能发现 | .agents/skills | 供 Codex 发现 |
| 强制规范 | policies | 定义边界及实施要求 |
| 项目索引 | projects/PROJECTS.md | 登记项目 |
| 模型策略 | models | 模型选择和成本 |
| 治理证据 | governance | 事件、整改和回归 |

---

## 6.4 CrossChatCut 接入方案

### 方案一：原位保留，Edo 登记引用（推荐）

```text
E:\Edo\
└── projects\
    └── PROJECTS.md
             │
             └── 引用
                 E:\codexSpaces\CrossChatCut\
```

建议登记：

```yaml
project_id: crosschatcut
display_name: CrossChatCut

workspace_root: 'E:\codexSpaces\CrossChatCut'
repository_root: 'E:\codexSpaces\CrossChatCut\CrossChatCut'

integration_mode: external-reference
```

优点：

- 保留现有开发环境。
- 不破坏 Git、脚本及 IDE 路径。
- 便于逐步验证公司能力。
- 可以分别管理公司与项目仓库。

缺点是公司级指导规范和技能需要显式接入。

### 方案二：批准后迁移

```text
E:\Edo\projects\CrossChatCut\
```

迁移前需要检查：

- 两层目录和外部需求文档。
- Git 根目录及远程引用。
- Node.js 和依赖目录。
- VS Code 工作空间。
- Docker 构建上下文、卷和环境文件。
- Electron 与脚本路径。
- MCP 服务地址和连接配置。
- 本地缓存与用户数据。
- 工作区信任设置。
- 公司仓库与独立项目仓库之间的关系。

当前尚未具备迁移批准。

### 方案三：管理资料与业务仓库分离

```text
E:\Edo\projects\CrossChatCut\
├── project.yaml
├── management\
├── tasks\
├── decisions\
└── acceptance\

E:\codexSpaces\CrossChatCut\CrossChatCut\
└── 实际代码仓库
```

该方案适合后续统一项目管理，但必须解决项目敏感资料进入公司仓库的问题。

**建议先采用方案一，在阶段 D 再评估是否扩展为方案三。**

---

## 6.5 研发工作流

```mermaid
flowchart TD
    U["用户提出目标"] --> PM["项目经理拆解任务"]
    PM --> R["产品调研"]
    R --> D["产品设计与需求确认"]
    D --> V["设计及技术评审"]
    V --> A{"关键方案获批"}
    A -->|否| D
    A -->|是| DEV["开发实施"]
    A -->|是| TP["测试设计与准备"]
    DEV --> T["独立测试"]
    TP --> T
    DEV --> CR["独立代码评审"]
    T --> Q{"质量门槛满足"}
    CR --> Q
    Q -->|否| F["整改与返工"]
    F --> DEV
    Q -->|是| H["用户验收"]
    H --> END["完成与知识沉淀"]
```

任务状态严格采用 V2.1 定义。

```text
PENDING
READY
RUNNING
BLOCKED
TESTING
REVIEWING
APPROVAL
REWORK
DONE
```

项目经理负责维护统一任务状态。测试和评审分别提交证据。

DONE 必须能够追溯到交付物、实际版本、验证记录和必要的批准记录。

---
