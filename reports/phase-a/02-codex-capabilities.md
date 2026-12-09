# 02-codex-capabilities.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 2.1 当前官方能力矩阵

本次查阅了 OpenAI 当前官方文档，并通过 GitHub 读取 `rust-v0.174.0` 对应的配置 Schema。

| 能力 | 官方情况 | 本机验证情况 |
|---|---|---|
| Custom Agents | 支持 | 尚未创建岗位实例 |
| Subagents | 支持 | 当前会话具备相关工具 |
| 并行 Agent | 支持 | 未执行并行试验 |
| 不同 Agent 使用不同模型 | 支持 | 已确认版本 Schema |
| 不同推理强度 | 支持 | 已确认模型缓存及 Schema |
| 自定义 Agent 覆盖 Provider | 不支持 | 官方明确限制 |
| 自定义 Agent 独立覆盖沙箱 | 不支持 | 官方明确限制 |
| 自定义 Agent 独立覆盖 MCP | 不支持 | 官方明确限制 |
| 会话恢复 | 支持 | CLI 命令存在 |
| 会话分叉 | 支持 | CLI 命令存在 |
| Agent 管理中心 | 支持 | `codex agents` 命令存在 |
| Skills | 支持 | 本机已发现 |
| AGENTS.md | 支持 | 用户级文件存在 |
| 项目级配置 | 支持 | Edo 尚未配置 |
| MCP | 支持 | 已存在配置 |
| 后台计划任务 | 支持 | 未创建 |
| 原生岗位自动备用模型 | 未找到明确支持依据 | 待验证 |

主要官方依据：

- [OpenAI Subagents](https://developers.openai.com/codex/subagents)
- [OpenAI Configuration Reference](https://developers.openai.com/codex/config-reference)
- [Codex 0.174.0 发布说明](https://github.com/openai/codex/releases/tag/rust-v0.174.0)
- [Codex 0.174.0 配置 Schema](https://github.com/openai/codex/blob/rust-v0.174.0/codex-rs/core/config.schema.json)

## 2.2 Custom Agents

官方支持两种主要岗位配置位置。

```text
用户级
~/.codex/agents/

项目级
.codex/agents/
```

每个独立 Agent TOML 文件必须包含以下字段。

| 字段 | 用途 |
|---|---|
| `name` | 岗位名称 |
| `description` | 岗位能力描述 |
| `developer_instructions` | 岗位执行要求 |

可以配置的模型相关字段包括：

- `model`
- `model_reasoning_effort`
- `model_reasoning_summary`
- `model_verbosity`

### 示例设计

以下仅用于展示官方支持的配置结构，尚未创建文件。

```toml
name = "edo-reviewer"
description = "Independently review changes and evidence."

developer_instructions = """
Review the supplied revision independently.
Report findings with concrete evidence.
Do not approve unverified work.
"""

model = "gpt-6.2-astra"
model_reasoning_effort = "high"
```

### 关键限制

根据[官方 Subagents 文档](https://developers.openai.com/codex/subagents)，子 Agent 继承父会话的权限、Provider、MCP 和审批设置。

因此，以下设计不能作为可靠的权限隔离手段：

```text
主 Agent 拥有写权限
    └── 评审 Agent 在岗位文件中声明只读
```

如果需要强制只读，应使用独立受限会话或其他实际生效的权限边界。

这是 Edo 后续安全架构的重要依据。

---

## 2.3 多 Agent 生命周期

官方支持的协作过程包括：

```text
主 Agent 接收任务
        ↓
创建专业子 Agent
        ↓
并行处理独立工作
        ↓
等待或追加指令
        ↓
收集结果
        ↓
关闭子 Agent
        ↓
主 Agent 汇总
```

本机 CLI 同时具备：

```text
codex agents
codex resume
codex fork
codex exec
codex review
codex queue
```

建议 Edo 将岗位身份和工作记录持久化到文件中。

Agent 会话负责执行，岗位定义、任务状态、交接记录和证据由 Edo 持续保存。

这样即使会话结束、模型切换或产品替换，组织仍然可以恢复工作。

参考：[Codex CLI Reference](https://developers.openai.com/codex/cli/reference)。

---

## 2.4 Skills 发现机制

依据[OpenAI Skills 官方文档](https://developers.openai.com/codex/skills)，标准 Skill 采用如下结构。

```text
example-skill/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── scripts/
├── references/
└── assets/
```

其中核心文件为 `SKILL.md`，其他组成部分按需使用。

官方主要发现路径包括：

| 范围 | 路径 |
|---|---|
| 当前工作目录 | `$CWD/.agents/skills` |
| 项目祖先目录 | 向上至仓库根目录的 `.agents/skills` |
| 项目根目录 | `$REPO_ROOT/.agents/skills` |
| 用户级 | `$HOME/.agents/skills` |

本机另有实际使用中的 `.codex/skills` 与插件技能目录，需要保留现状，后续验证兼容加载行为。

### Edo 需要区分两类目录

```text
E:\Edo\skills\
```

公司长期维护的技能源资产。

```text
E:\Edo\.agents\skills\
```

Codex 官方发现路径之一。

两者需要建立受控发布关系，避免重复维护或未经审查自动加载。

---

## 2.5 AGENTS.md 生效范围

官方加载顺序大致如下。

```text
用户级 AGENTS.md
        ↓
当前项目根目录 AGENTS.md
        ↓
当前工作目录沿途的 AGENTS.md
        ↓
更具体的岗位与任务要求
```

同一目录中还存在 `AGENTS.override.md` 优先规则。

参考：[Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md)。

### 对 Edo 的实际影响

由于当前 CrossChatCut 位于：

```text
E:\codexSpaces\CrossChatCut\CrossChatCut
```

它不会因为 Edo 创建了：

```text
E:\Edo\AGENTS.md
```

就自动继承 Edo 全部公司规范。

阶段 D 需要明确设计接入方式，例如经批准的项目指导文件、显式任务引用或受控配置。

---

## 2.6 MCP、沙箱和审批

官方支持用户级、受信任项目级 MCP 配置，以及工具允许和禁用列表。

主要依据：

- [OpenAI MCP](https://developers.openai.com/codex/mcp)
- [OpenAI Permissions](https://developers.openai.com/codex/permissions)
- [OpenAI Configuration Reference](https://developers.openai.com/codex/config-reference)

建议建立以下治理层级。

| 控制方式 | 是否具备技术强制能力 |
|---|---|
| 岗位说明 | 否 |
| AGENTS.md | 否 |
| Skills | 否 |
| 沙箱 | 是，取决于实际配置 |
| OS 文件权限 | 是 |
| MCP 工具权限 | 是，取决于配置和服务端 |
| Git 分支保护 | 是，配置后生效 |
| CI 必需检查 | 是，配置后生效 |
| 用户审批 | 取决于实际审批机制 |

当前尚未为 Edo 配置专属强制权限体系。

---
