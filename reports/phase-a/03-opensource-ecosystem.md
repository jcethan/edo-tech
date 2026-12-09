# 03-opensource-ecosystem.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 3.1 开源项目评估方法

建议 Edo 采用以下准入评分机制。

| 评估维度 | 建议权重 |
|---|---:|
| 安全性与权限边界 | 20% |
| 实际业务适配度 | 20% |
| 工程质量与可维护性 | 15% |
| Codex 兼容性 | 15% |
| 许可证与商业适用性 | 10% |
| 维护活跃度 | 10% |
| 部署及长期成本 | 5% |
| 社区成熟度 | 5% |

Stars 仅用于辅助判断社区规模。

## 3.2 已调研的 12 个项目

以下数据来自 GitHub 仓库、发行页面及提交记录的本次查询快照。部分页面缓存更新时间不同，数字为近似值。

| 开源项目 | Stars / Issues | 许可证 | 维护及发行证据 | Edo 建议 |
|---|---:|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | 206k / 484 | 多项 Apache-2.0，逐项核实 | 9 月可见提交，无正式 Release | 选择性改造 |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | 37.9k / 1 | MIT，外链另审 | 1,186 次提交，无正式 Release | 作为发现目录 |
| [garrytan/gstack](https://github.com/garrytan/gstack) | 143k / 37 | MIT | [v1.109.2.0](https://github.com/garrytan/gstack/releases)，12 月 8 日 | 重点借鉴 |
| [agentsmd/agents.md](https://github.com/agentsmd/agents.md) | 25.9k / 102 | MIT | [提交记录](https://github.com/agentsmd/agents.md/commits/main/)，无正式 Release | 采用规范 |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | 42k / 96 | MIT | 3,632 次提交，无正式 Release | 选择性改造 |
| [paperclipai/paperclip](https://github.com/paperclipai/paperclip) | 120.5k / 4.1k | MIT | [v2026.1207.0](https://github.com/paperclipai/paperclip/releases)，12 月 8 日 | 借鉴治理 |
| [microsoft/playwright](https://github.com/microsoft/playwright) | 102.1k / 17 | Apache-2.0 | [v1.65.2](https://github.com/microsoft/playwright/releases)，12 月 1 日 | 测试候选 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | 28.1k / 203 | MIT | [0.127.0](https://github.com/promptfoo/promptfoo/releases)，12 月 2 日 | 评测候选 |
| [github/spec-kit](https://github.com/github/spec-kit) | 154.6k / 112 | MIT | [1.4.9](https://github.com/github/spec-kit/releases)，12 月 8 日 | 重点借鉴 |
| [BerriAI/litellm](https://github.com/BerriAI/litellm) | 64.8k / 1.4k | MIT 核心，企业部分另计 | [v1.113.0](https://github.com/BerriAI/litellm/releases)，12 月 8 日 | 暂缓部署 |
| [getzep/graphiti](https://github.com/getzep/graphiti) | 33.4k / 271 | Apache-2.0 | [v0.32.1](https://github.com/getzep/graphiti/releases)，11 月 24 日 | 暂缓部署 |
| [semgrep/semgrep](https://github.com/semgrep/semgrep) | 18.3k / 916 | LGPL-2.1 核心 | [v1.188.0](https://github.com/semgrep/semgrep/releases)，12 月 2 日 | 安全审查候选 |

上述版本均为调研参考版本，没有引入 Edo。所有项目的本机试用结果均为**尚未试用**，引入版本与变更记录为空。

## 3.3 主要用途、依赖和风险

| 项目 | 可吸收的能力 | 依赖与风险 |
|---|---|---|
| anthropics/skills | Skill 编写方法、专业工作流程 | 部分包含脚本及外部依赖，需要逐项审查 |
| awesome-agent-skills | 持续发现成熟技能 | 聚合目录无法保证每个下游项目安全 |
| gstack | 产品分析、设计评审、QA、工程评审 | Git、Bun、Node 等依赖，含自动化执行能力 |
| agents.md | 仓库指导规范 | 主要依赖文字约束 |
| awesome-copilot | 岗位、提示词、研发工作方法 | Copilot 专属机制需要转换和验证 |
| Paperclip | 组织架构、预算、任务和治理 | 后端、数据库、Agent 适配器增加运维成本 |
| Playwright | 浏览器自动化和 E2E 验证 | 浏览器运行时、资源消耗、登录数据风险 |
| Promptfoo | 模型对比、回归评估 | 可能调用外部模型并产生费用 |
| Spec Kit | 需求、规格、计划、任务分解 | CLI、模板和脚本可能修改项目文件 |
| LiteLLM | 多 Provider 路由、成本控制 | 代理服务、密钥管理、企业功能许可 |
| Graphiti | 长期记忆、时序知识图谱 | 图数据库、模型成本、数据隔离 |
| Semgrep | 静态分析、安全规则 | 引擎、规则库和商业服务许可需分别核实 |

## 3.4 最值得 Edo 优先吸收的项目

### 第一优先级：gstack

适合研究其岗位协作方法。

重点吸收：

- 产品方向与功能价值审查。
- 工程设计审查。
- 独立代码评审。
- QA 和异常场景验证。
- 发布前检查。

官方仓库已明确描述 Codex CLI 使用方式，但完整工具链仍有额外依赖。

建议先吸收工作方法，形成 Edo 自有岗位 Skills。

### 第二优先级：GitHub Spec Kit

适合建立规格驱动的研发体系。

```text
产品目标
    ↓
需求规格
    ↓
技术方案
    ↓
任务拆解
    ↓
实施
    ↓
验收证据
```

建议吸收其规格、设计和任务之间的追踪关系。

### 第三优先级：Paperclip

Paperclip 与 Edo 的 AI 原生组织理念高度相关。

值得研究：

- 组织与汇报关系。
- 任务责任归属。
- 预算管理。
- Agent 活动记录。
- 公司级治理。

但第一阶段暂不部署其完整系统。

### 第四优先级：Promptfoo

适合作为阶段 F 及后续模型评估工具候选，尤其适合治理回归案例和同任务模型比较。

### 第五优先级：Playwright

适合 CrossChatCut 的实际用户操作流程验证，但应评估现有测试框架后再决定是否引入。

---

## 3.5 商业使用与许可证

| 许可证 | Edo 准入原则 |
|---|---|
| MIT | 保留必要版权与许可声明 |
| Apache-2.0 | 核对许可证、通知及修改声明要求 |
| LGPL | 核对使用和分发方式 |
| AGPL | 重点审查修改、分发和网络服务义务 |
| 混合许可 | 精确到使用目录和组件 |
| 未知许可 | 暂不引入 |

例如 LiteLLM 的[许可证文件](https://github.com/BerriAI/litellm/blob/main/LICENSE)明确区分企业目录与其他代码。

第三方项目后续必须固定具体版本或提交，记录来源、许可、修改内容和撤销方法。

---
