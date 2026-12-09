# 01-environment-audit.md

> 阶段 A 验收归档 · 2026-12-09。以下结论和待审批事项保留调研时状态。阶段 B 已于本次会话获批。

## 1.1 Edo 实际目录检查

当前真实结构如下。

```text
E:\Edo\
└── company\
    └── doc\
        └── Edo-OPC-AI-Company-V2.1.md
```

检查结果：

| 项目 | 实际结果 |
|---|---|
| 根目录 | 存在 |
| 总任务书 | 存在，17,013 字节 |
| Git 仓库 | 尚未初始化 |
| 公司级 AGENTS.md | 未发现 |
| 公司级 `.codex` | 未发现 |
| 公司级 `.agents` | 未发现 |
| 现有公司规范 | 仅发现总任务书 |

### 建议

保留现有 `company/doc` 目录及总任务书原始路径，纳入后续公司文档管理体系。

不需要为了统一目录结构迁移总任务书。

---

## 1.2 CrossChatCut 实际结构

发现一个需要在后续接入时特别注意的问题。

用户提供的路径是：

```text
E:\codexSpaces\CrossChatCut
```

实际 Git 根目录是：

```text
E:\codexSpaces\CrossChatCut\CrossChatCut
```

真实结构如下。

```text
E:\codexSpaces\CrossChatCut\
├── OpenChatCut-Pro-系统需求详细清单.md
├── Pro功能版面与技术模型清单.md
└── CrossChatCut\
    ├── .git\
    ├── .github\
    ├── assets\
    ├── cli\
    ├── config\
    ├── desktop\
    ├── desktop-dist\
    ├── docker\
    ├── node_modules\
    ├── public\
    ├── remotion\
    ├── scripts\
    ├── server\
    ├── shared\
    ├── skills\
    ├── src\
    ├── .env.example
    ├── .env.local
    ├── .mcp.json
    ├── .nvmrc
    ├── docker-compose.yml
    ├── Dockerfile
    ├── LICENSE
    ├── package.json
    ├── package-lock.json
    ├── README.md
    └── README_ZH.md
```

外层目录承担了部分项目资料管理职责，内层目录是实际代码仓库。

### Git 检查结果

| 项目 | 结果 |
|---|---|
| 当前分支 | main |
| 上游分支 | origin/main |
| HEAD | `420c816947190227948a84d1457b116fad09e355` |
| 已修改文件 | 0 |
| 未跟踪文件 | 0 |
| 本地领先 | 0 |
| 本地落后 | 0 |
| Worktree | 1 个 |
| 嵌套 Git 仓库 | 未发现其他仓库 |
| Git Submodule | 未发现 |
| `.env.local` | 已被 Git 忽略 |
| `node_modules` | 已被 Git 忽略 |
| `desktop-dist` | 已被 Git 忽略 |
| `.mcp.json` | 已被 Git 跟踪 |

以上远端比较依据本机已有远程跟踪引用。本次没有执行 `git fetch`，因此不能证明远端服务器当前没有新提交。

### 项目技术栈

根据 [package.json](E:/codexSpaces/CrossChatCut/CrossChatCut/package.json) 实际读取结果：

| 项目 | 结果 |
|---|---|
| 包名称 | `openchatcut` |
| 版本 | `0.2.17` |
| 许可证 | AGPL-3.0-or-later |
| Node.js 要求 | `>=24.22.1 <25` |
| `.nvmrc` | `24.22.1` |
| 前端 | React、TypeScript、Vite |
| 桌面端 | Electron |
| 视频相关 | Remotion、FFmpeg、FFprobe |
| AI 接入 | 多供应商 AI SDK |
| MCP | 存在 SDK 依赖及项目配置 |
| 本地推理 | ONNX Runtime、Transformers 等 |
| 存储 | SQLite 相关组件、S3 SDK |
| 容器 | Dockerfile、Docker Compose |

项目已经具有较复杂的工程体系，包含多个验证脚本及 GitHub Actions 工作流。

### 特别发现

1. 项目内部已有 `skills/openchatcut`。
2. 项目存在 `.mcp.json`，其中声明了 `openchatcut` 服务。
3. 项目已包含六个 GitHub Actions 工作流文件。
4. 项目名称、包名、外层资料名称存在 CrossChatCut 和 OpenChatCut 两种命名。

建议后续登记三个独立字段。

| 字段 | 建议值 |
|---|---|
| Edo 项目标识 | CrossChatCut |
| 当前工程包名 | openchatcut |
| 商业产品名称 | 待用户确认 |

未经批准不统一重命名。

---

## 1.3 本机基础环境

| 环境 | 实际检查结果 | 状态 |
|---|---|---|
| 操作系统 | Windows 10 Enterprise 22H2，19045 | 🟢 |
| CPU | Intel Core i7-4790K @ 4.00GHz | 🟢 |
| 内存 | 约 32GB | 🟢 |
| 显卡 | NVIDIA GeForce GTX 960 | 🟢 |
| Git | 2.37.0.windows.1 | 🟢 |
| Node.js 默认版本 | 22.22.2 | 🟢 |
| Node.js 其他安装 | 24.14.0、24.23.0 等 | 🟢 |
| npm | 12.2.3 | 🟢 |
| VS Code | 1.149.0 | 🟢 |
| Docker | 未找到可用 CLI 或相关服务 | 🟡 |

### Node.js 兼容性问题

当前默认版本：

```text
v22.22.2
```

CrossChatCut 要求：

```text
>=24.22.1 <25
```

本机另有符合要求的版本：

```text
D:\dev\nvm\v24.23.0\node.exe
```

已经实际调用该可执行文件确认版本为 `v24.23.0`。

**建议在阶段 D 为项目选择匹配的 Node.js 环境。** 当前无需重新安装，也不应擅自修改全局默认版本。

---

## 1.4 Codex 本机环境

| 组件 | 实际结果 |
|---|---|
| npm 安装的 Codex CLI | `0.174.0` |
| App 路径下 Codex 可执行文件 | `0.174.0-alpha.17` |
| App Server 进程目录 | 包含 `0.174.0` |
| Windows Codex App 包 | `26.1201.5006.0` |
| 用户配置目录 | `C:\Users\Administrator\.codex` |
| 用户配置文件 | 存在 |
| 用户 AGENTS.md | 存在 |
| 用户 hooks.json | 存在 |
| 用户自定义 agents 目录 | 未发现 |
| 用户 Skills | 已发现 |
| MCP 配置 | 已发现 |
| 模型目录缓存 | 已发现 |

### 当前用户配置摘要

仅提取非敏感配置项。

| 配置项 | 当前值 |
|---|---|
| 默认模型 | `gpt-6-luna` |
| 默认推理强度 | `xhigh` |
| 默认 Provider | `openai` |
| Windows Sandbox | `unelevated` |
| `multi_agent` | true |
| 其他 Provider 定义 | deepseek |

DeepSeek 配置段的存在，只能证明存在配置记录，尚未证明其凭据有效、可用模型范围或计费状态。

### 多 Agent 功能标志

实际执行 `codex features list` 得到：

| 功能 | 生命周期 | 当前值 |
|---|---|---|
| multi_agent | deprecated | true |
| multi_agent_mode | removed | false |
| multi_agent_v2 | stable | false |
| multi_agent_v2_dynamic_tools | under development | false |

这里存在一个值得关注的版本差异。

当前用户仍使用已被标记为 deprecated 的旧功能开关。新版官方文档已经提供 `[agents]` 配置体系。

**阶段 C 应对现有配置进行兼容性验证，不能直接套用网络教程中的旧参数，也不能擅自打开新开关。**

---

## 1.5 Skills 和 MCP

### 已发现的本机 Skills

在用户 `.codex/skills` 中发现 24 个 `SKILL.md` 文件，其中有 18 个顶层非系统技能目录。

主要包括：

| 类别 | 已有能力 |
|---|---|
| 前端 | frontend-design、frontend-skill |
| 设计 | canvas-design、algorithmic-art |
| 文档 | docx、pdf、pptx、xlsx |
| 研发执行 | executing-plans、subagent-driven-development |
| 质量 | systematic-debugging、requesting-code-review、receiving-code-review |
| Git 工作流 | finishing-a-development-branch |
| 其他 | figma、linear、theme-factory、web-artifacts-builder |

当前会话另外提供多个插件和宿主技能，包括 GitHub、OpenAI 官方文档、Superpowers、Cloudflare、Vercel 等。

这些能力需要经过公司级准入盘点才能正式成为 Edo 公共能力。

### 用户配置中的 MCP

| MCP | 检查结果 |
|---|---|
| tvly | 已配置，显式启用 |
| node_repl | 已配置本地启动命令 |
| openchatcut | 存在于项目 `.mcp.json` |

未执行第三方 MCP 连通性测试，未输出任何认证信息。

### 环境检查依据

本次使用的主要只读命令包括：

```powershell
Get-ChildItem -Force
Get-Command git,node,npm,codex,code,docker -All
Get-CimInstance Win32_ComputerSystem
Get-CimInstance Win32_VideoController

git --no-optional-locks status --porcelain=v2 --branch
git rev-parse --show-toplevel HEAD
git branch -a
git worktree list
git submodule status
git rev-list --left-right --count HEAD...origin/main

codex --version
codex features list
codex --help

node -v
npm.cmd -v
git --version
```

部分系统查询在初始沙箱中受到限制，已通过获准的只读查询完成复核。未运行项目构建、业务测试或依赖安装。

---

---

# Edo OPC 公司初始化 · 阶段 A 调研报告

**调研日期：2026 年 12 月 9 日**  
**建设依据：[Edo-OPC-AI-Company-V2.1.md](E:/Edo/company/doc/Edo-OPC-AI-Company-V2.1.md)**  
**当前状态：阶段 A 调研完成，等待阶段 B 批准。**

已完整阅读 V2.1 总任务书，并完成本机环境检查、Codex 官方能力核实、GitHub 开源生态研究、AI 产品调查、多模型可行性分析和组织架构设计。

根据任务书第 0、13 节的文件创建限制，本次八份报告以当前对话为正式交付载体，暂不写入磁盘。批准阶段 B 后，可将报告保存至拟建的 `E:\Edo\reports\phase-a\`。

本次没有修改 CrossChatCut、安装软件、修改 Codex 用户配置、启用付费 API 或创建正式公司资产。

---

# 一、执行摘要

## 1. 核心结论

| 调研事项 | 结论 | 状态 |
|---|---|---|
| Edo 工作空间 | 已存在，目前仅有总任务书及其上级目录 | 🟢 已验证 |
| CrossChatCut | 项目存在，实际 Git 根目录比此前提供的路径多一层 | 🟢 已验证 |
| Git 状态 | main 分支，工作区干净，与本地记录的 origin/main 一致 | 🟢 已验证 |
| Codex CLI | 0.174.0 | 🟢 已验证 |
| Codex App | 26.1201.5006.0 | 🟢 已验证 |
| 自定义 Agent | 官方支持独立岗位定义 | 🔵 官方支持 |
| 不同岗位使用不同模型 | 官方支持，可分别配置模型和推理强度 | 🔵 官方支持 |
| 子 Agent 独立切换模型供应商 | 当前官方机制不支持通过岗位文件覆盖 | 🔴 不支持 |
| Skills | 已存在本机 Skills 和插件能力 | 🟢 已验证 |
| Orca | 已识别高度匹配的开源多 Agent 产品 | 🔵 官方支持 |
| Pachat | 已核实多 Agent 群聊及 Codex 接入能力 | 🔵 官方支持 |
| Docker | 当前环境未找到可用 CLI 或服务 | 🟡 待确认 |
| Node.js | 默认版本与 CrossChatCut 要求不匹配 | 🟠 需要处理 |
| 公司级运营架构 | 建议采用本地文件、Git、Codex 优先方案 | 设计建议 |

### 状态定义

- 🟢 **已验证**：通过本机实际检查取得证据。
- 🔵 **官方支持**：具有官方文档或源码依据，本机尚未完成对应功能实测。
- 🟡 **待确认**：现有证据不足。
- 🔴 **不支持**：明确超出当前官方机制的能力边界。
- 🟠 **风险**：存在兼容性、安全、成本或治理问题。

## 2. 首席技术架构建议

Edo 第一版采用以下技术组合。

| 层级 | 推荐方案 |
|---|---|
| 最终决策 | 用户 |
| 公司管理 | Markdown + Git |
| 项目协调 | Codex 项目经理 Agent |
| 专业执行 | 五个专业 Agent |
| 岗位配置 | Codex Custom Agents |
| 专业能力 | Agent Skills |
| 行为指导 | AGENTS.md |
| 强制权限 | Windows 权限、Codex Sandbox、审批机制、Git 与 CI |
| 任务管理 | 先采用 Markdown 任务记录 |
| 模型管理 | Edo Model Registry |
| 并行开发 | Git Worktree，按需启用 |
| 多 Agent 研发界面 | Orca，待确认后试点 |
| 多观点讨论 | Pachat，待安全审查后试点 |
| 长期治理 | 事件、整改、规范版本和回归案例 |

**建议先利用现有 Codex 能力建立可运行的六岗位组织，再根据实际协作瓶颈引入其他产品。**

---
