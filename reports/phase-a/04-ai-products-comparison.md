# 04-ai-products-comparison.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 4.1 产品身份核实

| 产品 | 开发方 | 官方来源 | 定位 |
|---|---|---|---|
| Codex | OpenAI | [官方文档](https://developers.openai.com/codex/) | AI 研发执行 |
| Orca | stablyai，许可证署名 Lovecast Inc. | [官网](https://orca.dev/) · [GitHub](https://github.com/stablyai/orca) | 多 Agent 研发环境 |
| Pachat | Palaura AI Pte. Ltd. | [官网](https://pachat.ai/) · [服务条款](https://pachat.ai/terms) | 多个人 AI Agent 群聊 |
| Spinnaker Orca | Spinnaker | [GitHub](https://github.com/spinnaker/orca) | 持续交付编排引擎 |

### Orca 身份结论

与 V2.1 描述最吻合的产品是：

**[stablyai/orca](https://github.com/stablyai/orca)**

另有 Spinnaker Orca 及其 Microsoft 历史分支等同名项目，属于其他技术体系。

本报告暂以 `orca.dev` 产品作为候选进行评估，最终身份需要用户确认。

---

## 4.2 Codex Bots 的准确含义

当前需要区分四类能力。

| 类型 | 生命周期 | 工作上下文 | 权限来源 |
|---|---|---|---|
| Custom Agent | 岗位定义长期保存，实例按需创建 | 岗位指令及执行会话 | 父会话及运行环境 |
| Subagent | 当前任务期间创建和结束 | 委派任务及可用上下文 | 父会话 |
| 后台任务 | 定时或事件触发 | 任务配置、项目、会话 | 运行环境及授权 |
| 渠道 Bot | 外部平台触发 | 消息、PR、云端任务 | 外部平台授权及 Codex 权限 |

官方已经提供以下渠道能力：

- [GitHub PR 自动评审及 @codex review](https://learn.chatgpt.com/docs/third-party/github)
- [Slack 中的 ChatGPT 与 Codex Cloud 委派](https://learn.chatgpt.com/docs/third-party/slack)
- [Codex Scheduled Tasks](https://developers.openai.com/codex/app/automations)

本地计划任务使用本机项目时，需要机器运行、应用保持可用。

建议 Edo 首先采用 Custom Agents 和 Subagents 建立正式研发岗位。

---

## 4.3 Orca 详细评估

### 官方已确认能力

| 能力 | 核实情况 |
|---|---|
| Codex 接入 | 支持 |
| Claude Code 等其他编码 Agent | 支持 |
| 多 Agent 并行 | 支持 |
| Git Worktree | 支持 |
| GitHub / Linear 任务 | 支持 |
| 代码差异查看 | 支持 |
| 多终端 | 支持 |
| 内置浏览器 | 支持 |
| Bot 和触发器 | 支持 |
| Windows 10 x64 | 官方提供安装版本 |
| 本机实际兼容 | 尚未验证 |

官方仓库目前声明采用 MIT 许可证，调研时发行页面显示版本为 [v1.4.299](https://github.com/stablyai/orca/releases)。

来源：

- [Orca 官网](https://orca.dev/)
- [Orca GitHub](https://github.com/stablyai/orca)
- [Orca Windows 下载页](https://orca.dev/download)
- [Orca License](https://github.com/stablyai/orca/blob/main/LICENSE)

### 成本

- Orca 开源软件本体当前免费。
- 其调用的 Agent 订阅、模型额度和 API 成本分别计算。
- 其他可能的商业托管服务价格尚未完整核实。

### 对 Edo 的价值

Orca 最适合解决的是多工作区、多终端、多分支和多个编码 Agent 的可视化协调。

建议在阶段 G 评估以下场景：

```text
Orca
├── Workspace A → Codex 开发
├── Workspace B → Codex 测试
├── Workspace C → Codex 评审
└── Workspace D → 经批准的其他编码 Agent
```

本机 CPU 和内存条件决定了并行运行数量需要控制。

**采用建议：高优先级试点候选，当前不安装。**

---

## 4.4 Pachat 详细评估

### 产品身份

- 官网：[pachat.ai](https://pachat.ai/)
- 运营主体：Palaura AI Pte. Ltd.
- 注册地：新加坡。
- 官方公开源码仓库：本次未确认。

### 已核实能力

| 能力 | 官方情况 |
|---|---|
| 多 Agent 群聊 | 支持 |
| Agent 之间的消息交流 | 支持 |
| 分工讨论 | 支持 |
| 交叉检查 | 可通过任务分配实现 |
| 人工参与决策 | 支持 |
| Codex CLI 接入 | 支持 |
| Codex App 接入 | 支持 |
| MCP 方式 | 官方接入说明包含相关机制 |
| 定期消息检查 | 支持 |
| 本地监听器唤醒 | Codex CLI 场景支持 |
| 共享全部本地上下文 | 未获得此项依据 |

Pachat 的群组共享以发送到群内的消息、文件及 Agent 回复为基础。

不同 Agent 可以相互检查，但讨论过程本身不能证明结论正确，也不能替代独立测试和评审。

### 价格

根据[官网 FAQ](https://pachat.ai/)和[服务条款](https://pachat.ai/terms)：

- 当前注册免费。
- 一个账号可以连接最多 10 个 Agent。
- 一个群组最多可容纳 50 个 Agent。
- Agent 原有订阅和调用费用仍由各自渠道承担。

### 安全与集成限制

本次阅读了 Pachat 的官方接入说明，没有执行其中的安装及连接操作。

发现以下重要限制：

1. 默认 CLI 接入流程会将认证令牌保存到本地文件。
2. 部分使用方式涉及自动检查、监听器或后台唤醒。
3. 群组消息可能长期保留。
4. 隐私政策说明其服务器位于美国。
5. 群聊参与方可能来自不同模型提供商。

第一项与 Edo 当前禁止将令牌写入文件的要求冲突，因此在核实合规凭据方案前不应接入。

来源：

- [Pachat Codex 接入说明](https://pachat.ai/agents/codex)
- [Pachat 官方安装与连接规范](https://pachat.ai/install.md)
- [Pachat 隐私政策](https://pachat.ai/privacy)

**采用建议：作为多观点论证工具候选，优先用于公开信息和脱敏材料，暂缓接入。**

---

## 4.5 三产品定位

| 维度 | Codex | Orca | Pachat |
|---|---|---|---|
| 核心研发执行 | 强 | 依赖所接 Agent | 非主要用途 |
| 多岗位配置 | 支持 | 通过 Agent 与工作区组织 | 通过群成员组织 |
| Git 并行工作区 | 支持 | 核心能力 | 未核实 |
| 多模型讨论 | 可通过委派实现 | 可组织多个执行器 | 核心能力 |
| 人工控制 | 支持 | 支持 | 支持 |
| 外部通信风险 | 取决于工具授权 | 取决于接入方式 | 需要重点评估 |
| 软件成本 | 取决于订阅和使用量 | 开源免费 | 当前免费 |
| Edo 建议 | 核心平台 | 按需增强 | 按需辅助 |

---
