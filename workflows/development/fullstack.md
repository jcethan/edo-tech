# K-1 · 全栈技术选型与交付基线

2026-12-14 发布资料快照，适用于新项目立项。项目经理先确认用户要完成的具体操作、运行平台、数据归属、离线要求、安装限制、运维预算和恢复目标，再从[初始化入口](../../templates/fullstack/README.md)选组合。现有项目先沿用已验证的技术栈，升级单独评估。

## 平台与兼容性

| 产品 | 建议起点 | 适用边界与版本依据 |
|---|---|---|
| Web | Node.js 26.15.0 LTS、Next.js 16.5.1 App Router、React 19.3.1、TypeScript 7.0.2 | 需要登录、服务端渲染或 API 时用同一部署单元。静态内容可直接静态输出。Next 16 为 Active LTS，项目接入先验证编译器、组件和插件。 [Next 支持策略](https://nextjs.org/support-policy) · [安装要求](https://nextjs.org/docs/app/getting-started/installation) · [React](https://react.dev/versions) · [npm React](https://registry.npmjs.org/react/latest) · [TypeScript](https://registry.npmjs.org/typescript/latest) |
| SaaS | Web 组合 + PostgreSQL 19.0，已有扩展仅支持 18 时评估 18.7 | 19 的官方支持期至 2031-11-19，18 至 2030-11-14。新大版本先核对托管服务、驱动、备份工具和扩展。 [PostgreSQL 版本政策](https://www.postgresql.org/support/versioning/) |
| 桌面 | Electron 45.7.0 + React，主进程使用 Electron 内置 Node 24.23.0 | 适合需要复用 Web 界面和本地文件能力的项目。对体积、内存和启动时间设目标机预算。官方维护最近三条稳定主线，各用最新次版本。 [发行列表](https://releases.electronjs.org/) · [支持周期](https://www.electronjs.org/docs/latest/tutorial/electron-timelines) |
| 移动 | Expo 58.1.3、SDK 58 配套 React Native 0.88 | RN 独立稳定线已到 0.89。Expo 项目以 SDK 支持的原生组合为准。需特殊系统扩展时先做独立原型。 [Expo 58 公告](https://expo.dev/changelog/sdk-58) · [Expo 包](https://registry.npmjs.org/expo/latest) · [RN 版本](https://reactnative.dev/versions) |
| AI | 确有独立 Python 库或计算进程需要时选 CPython 3.15.3 | Web 产品可先复用现有服务端。3.15 处于缺陷修复期，计划支持至 2031-10。依赖缺少目标平台轮包时先验证受支持的兼容线。 [Python 下载](https://www.python.org/downloads/) · [版本状态](https://devguide.python.org/versions/) |
| 自动化 | Python 单次作业，单机事务可用 SQLite | 多主机竞争写入时采用共享事务存储并复测锁与失败恢复。只在确有计划运行需求并获授权时接入调度器。 [SQLite 标准库](https://docs.python.org/3/library/sqlite3.html) |

Node 26 预计 2027-10-20 进入维护期、2029-04-30 结束支持。Node 24 处于维护期，计划 2028-04-30 结束支持。本机用 Node 24.23.0 与 Python 3.12.16 验证标准库样例。表中框架组合是选型候选，落项须补目标 OS 和实际锁文件的构建证据。[Node 下载](https://nodejs.org/en/download) · [Node 发布计划](https://raw.githubusercontent.com/nodejs/Release/main/schedule.json)

## 依赖决策与升级

1. 记录版本、官方发行说明、维护截止、许可证、运行权限、安装脚本、可替代方案及撤回成本。预发布版仅用于获准试验。外部安装、联网和发布按[审批矩阵](../../policies/approvals/APPROVAL-MATRIX.md)执行。
2. 按仓库选择一种包管理器，固定运行时和直接依赖，提交与平台匹配的可重现依赖锁。npm 项目从空依赖目录用 npm ci 验证，Python 项目固定解释器和传递依赖并验证完整性。空模板只依赖标准库。[npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/)
3. 立项、发布和支持期变化时复核官方版本。安全修复优先处理。升级分开提交工具链、运行时和业务行为变化，执行相同回归与旧数据恢复演练。记录上一个可运行构建、回退触发条件和责任人。

## 让一次业务操作贯穿各层

以读取一条任务为例，页面处理加载、空、失败和重试；传输层校验参数；服务端从验证过的身份中取得用户和租户；用例核对权限；存储查询包含租户、所有者和资源 ID；返回对象只含公开字段。业务模块拥有自己的写接口与数据迁移。默认同仓、单一部署，按领域分模块。只有独立扩缩、不同运行时或数据隔离有明确证据时拆服务，并评估网络失败与运维成本。

- **前端** 按业务能力组织页面和组件。共享接口类型、设计变量与测试约定。服务端专有配置留在服务端。页面端同时处理权限变化、过时请求和重试恢复。界面约定见[组件规范](../../templates/fullstack/common/ui.md)与[设计变量](../../templates/fullstack/common/tokens.json)。
- **API** 先写接口契约，再做处理器和调用端。记录方法、路径、输入上限、身份、状态码、幂等与兼容策略。保留旧调用方需要的字段。写操作使用业务唯一约束或幂等键，重试返回同一业务结果。分页有稳定排序。错误采用 problem+json，内部细节只进入获准脱敏日志。[OpenAPI 3.2.1](https://spec.openapis.org/oas/v3.2.1.html) · [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html)
- **认证与授权** 登录采用受维护的 OIDC 实现，验证签发方、受众、有效期和请求绑定。浏览器会话使用安全 Cookie、适用的 SameSite 及防跨站请求保护；原生客户端使用外部浏览器和授权码加 PKCE。每次访问均在服务端核对资源范围与角色，拒绝时避免泄露其他租户数据。验证撤权、过期、退出与换号。[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html) · [OAuth 安全实践](https://www.rfc-editor.org/rfc/rfc9700.html) · [原生应用](https://www.rfc-editor.org/rfc/rfc8252.html)
- **数据** 租户表以租户和业务键构造唯一约束，外键保持同租户。对敏感表评估行级安全，用实际应用角色验证策略。迁移采用新增兼容字段、分批回填与核验、切换读写、观察后清理的顺序。上线前在隔离库恢复备份，核对行数、业务约束、可恢复时间点和耗时。不可逆清理另行批准。[PostgreSQL 行安全](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) · [备份与恢复](https://www.postgresql.org/docs/current/backup.html)
- **端侧** 桌面端启用上下文隔离和渲染进程沙箱，主进程校验消息来源，仅向界面暴露必要操作。移动端为本地草稿绑定账号与版本，测试断网、旧回执、系统终止进程和本地数据清理。[Electron 安全指南](https://www.electronjs.org/docs/latest/tutorial/security) · [OWASP MASVS](https://mas.owasp.org/MASVS/)
- **AI 与作业** 把供应商调用和业务决策分开。先校验授权、数据分类和预算，模型输出需经过结构和业务校验。任务有唯一标识、截止时间、重试上限及人工接手方式。远端写入发生超时时先凭请求标识对账。单机记录只能证明本地提交。预算依据见[阶段 J](../../reports/phase-j/pricing.md)。

## UI、测试和交付

Web 以 WCAG 2.2 AA 为验收目标，组件记录对比度、可见焦点、可访问名称、键盘顺序与缩放结果。模板提供语义变量和按钮、输入、列表、弹窗契约。原生端另按平台验证辅助功能。通用组件放项目内，跨项目提取前先核对业务依赖、许可及数据边界。[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [弹窗交互参考](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/)

| 交付检查 | 最低可观察证据 |
|---|---|
| 本地与构建 | 类型检查、静态检查、单元测试、干净环境构建。记录运行时、锁文件、提交与工件摘要 |
| 接口与数据 | 契约与实际响应、认证失败、越权拒绝、幂等重放、迁移和回退；用合成数据隔离外部依赖 |
| 端到端 | 一个主要用户目标从入口到持久化再重开，另测失败恢复。交互产品补目标设备与辅助技术验证 |
| 安全 | 检查凭据处理、依赖与许可证、身份与最小权限。按项目选取适用的 [ASVS 5.0.0](https://asvs.owasp.org/) 或 MASVS 条目并留证 |
| release | 在隔离环境核对构建、启动、日志脱敏、健康指标、失败阈值和回退。桌面和移动核对签名与升级。正式发布另行审批 |

项目经理把适用检查预先登记到 required_checks，明确每个 ID 的步骤和成功信号。测试和评审分别核对冻结提交。对照[阶段 I 门禁](../../governance/rule-changes/I-1.0.md)收集三方证据，运行通过后交人验收。任何实际构建、真机、外部接入、恢复演练缺失均按实记录。
