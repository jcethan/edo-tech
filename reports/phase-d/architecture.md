# CrossChatCut 原位架构盘点

2026-12-09 · 任务 CCC-D-001 · 本地 main 修订 `420c816947190227948a84d1457b116fad09e355`。下表提供维护人员可在原仓库复核的入口。结论基于源码、已跟踪清单与包配置的静态读取。

## 编辑、执行与数据流

| 边界 | 已核对的连接 | 原仓库定位 |
|---|---|---|
| 浏览器入口与编辑器 | HTML 入口加载 React App。编辑器 store 组合命令构造器、工程 reducer 与历史 reducer。涉及撤销、时间线或命令语义的工作从这三处追踪。 | [应用入口](E:/codexSpaces/CrossChatCut/CrossChatCut/src/main.tsx:4) · [编辑器状态](E:/codexSpaces/CrossChatCut/CrossChatCut/src/editor/store.ts:5) |
| Web 与桌面宿主 | Vite 配置与 Electron 内嵌服务都导入服务端插件集合。桌面主进程选择开发地址或启动内嵌服务，部分变更需要分别考虑两种宿主。 | [Vite](E:/codexSpaces/CrossChatCut/CrossChatCut/config/vite.config.ts:6) · [桌面入口](E:/codexSpaces/CrossChatCut/CrossChatCut/desktop/main.ts:359) · [内嵌服务](E:/codexSpaces/CrossChatCut/CrossChatCut/desktop/embedded-server.ts:75) |
| 工程持久化 | 前端编辑器依赖工程保存协调模块。服务端有工程存储路由和 SQLite 实现。CLI 可直接面向本机工程库，工作目录与工程数据目录需要分别识别。 | [前端保存](E:/codexSpaces/CrossChatCut/CrossChatCut/src/editor/useEditorProjectPersistence.ts:13) · [服务端路由](E:/codexSpaces/CrossChatCut/CrossChatCut/server/project-store-http.ts) · [SQLite](E:/codexSpaces/CrossChatCut/CrossChatCut/server/storage/sqlite-store.ts) · [CLI](E:/codexSpaces/CrossChatCut/CrossChatCut/cli/main.ts) |
| 产品内 Agent | 前端包含工具、审批与运行状态；服务端执行器调用 API turn，另有 Codex、Copilot、Claude Code 执行及恢复模块。公司岗位与产品内 Agent 各有自己的配置及生命周期。 | [前端运行时](E:/codexSpaces/CrossChatCut/CrossChatCut/src/agent/runtime.ts) · [服务端执行](E:/codexSpaces/CrossChatCut/CrossChatCut/server/agent-runs/executor.ts:2) · [恢复用例](E:/codexSpaces/CrossChatCut/CrossChatCut/server/agent-runs/codex-turn-recovery.verify.ts) |
| 导出与渲染 | UI 工作流构造文件和视频导出器；视频操作区分浏览器及服务端路径。Remotion 入口注册根组件，渲染脚本使用 renderer。导出问题应记录所选路径、实际宿主和媒体条件。 | [导出入口](E:/codexSpaces/CrossChatCut/CrossChatCut/src/export/useExportWorkflow.ts) · [视频操作](E:/codexSpaces/CrossChatCut/CrossChatCut/src/export/videoExportOperation.ts) · [渲染入口](E:/codexSpaces/CrossChatCut/CrossChatCut/remotion/index.ts:4) · [渲染脚本](E:/codexSpaces/CrossChatCut/CrossChatCut/remotion/render.mjs:6) |

## 工程入口与试点限制

- 包名为 openchatcut，版本 0.2.17，许可声明为 AGPL-3.0-or-later。npm 脚本分别提供 dev、build、desktop:dev、occ、test、verify:affected 等入口。[包配置](E:/codexSpaces/CrossChatCut/CrossChatCut/package.json)
- 工程要求 Node `>=24.22.1 <25`，.nvmrc 指定 24.22.1。本机默认 Node 实测 22.22.2；已安装的 24.23.0 满足包声明。后续若批准执行项目命令，应在新进程中先核对实际 node 路径与版本。[版本文件](E:/codexSpaces/CrossChatCut/CrossChatCut/.nvmrc)
- 外层保存项目需求文档，内层为唯一已登记的代码仓库。工程另有产物目录、依赖目录和本地环境文件。项目的 MCP 配置受 Git 跟踪，阶段 D 仅查验文件名及跟踪状态。CLI 的工程库、现有用户素材与凭据均不在试点读取范围。
- Git 中可见六个工作流文件和多组 verify 脚本。本次确认其入口存在。应用启动、构建、业务测试、渲染及外部服务的运行结论留给相应任务。

## 阶段 E 可选的小任务

可选择时间码换算作为首个协作样例。输入可用合成的帧率和帧数，验收结果可算出，便于开发、测试和评审对同一修订分别给出证据。已有[实现](E:/codexSpaces/CrossChatCut/CrossChatCut/src/editor/timecode.ts)和[验证入口](E:/codexSpaces/CrossChatCut/CrossChatCut/src/editor/timecode.verify.ts)。此处只确定可选范围，尚未判定存在缺陷。
