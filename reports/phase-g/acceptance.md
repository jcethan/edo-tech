# 阶段 G · 可选协作产品评估

2026-12-11。用户批准阶段 G，确认目标产品为 stablyai Orca，并指定公司工作区为 `E:\edo-tech`。本次交付产品评估与采用建议。正式准入由用户决定。

| 产品 | 可承担的工作 | 证据等级 | 本阶段建议 |
|---|---|---|---|
| Codex | 项目经理派工、开发交付、测试与独立评审 | 已验证。阶段 E 有同一修订的岗位交接记录，阶段 F 有治理回归 | 保持研发执行入口和人工验收 |
| Orca | 同时查看多个工作区、编码 Agent 和审批节点 | 本机已验证 CLI 与离线命令清单。worker、worktree 和审批端到端尚未验证 | 暂缓启用。并行工作区成为实际需求且凭据约束得到满足时复测 |
| Pachat | 群内组织多岗位讨论，人工审阅结论 | 官方支持群组、Codex 接入和 HTTP 认证。本机消息往返未验证 | 暂缓接入。需要跨产品讨论时再做限定数据范围的试点 |

Codex 基线见[阶段 E 实际交付](../phase-e/acceptance.md)与[阶段 F 回归](../phase-f/acceptance.md)。

## Orca 的本机证据

Windows 安装记录显示发布者 stablyai。通过安装目录下的 `resources/bin/orca.exe` 运行以下检查，供同版本复核。

| 命令 | 实测结果 |
|---|---|
| `--version` | 1.4.299 |
| `agent-context --json` | 退出码 0。离线命令清单包含 task-create、worker-start、gate-resolve |
| `status --json` | 退出码 0。应用未运行，运行时不可达 |
| `orchestration task-list --json` | 退出码 1，runtime_unavailable |

本机安装包的 `resources/app.asar.unpacked/out/cli/runtime/profile/metadata.js` 中，readMetadata 从文件读取 JSON 并要求 authToken 字段；同一安装包的 `runtime/connection/transport.js` 使用该字段。本次仅检查程序代码。对这条 CLI 连接路径，令牌文件要求与公司约束冲突，故停在离线验证。其他传输模式能否满足要求待验证。官网提供 Windows 版本，开源软件采用 MIT 许可，所调用 Agent 的订阅与额度另计。[官网](https://orca.dev/) · [下载](https://orca.dev/download) · [官方仓库](https://github.com/stablyai/orca)

## Pachat 的数据与费用

官方安装规范描述默认 CLI 本地令牌文件，也给出凭据管理器或环境变量 PACHAT_TOKEN 配合 HTTP Bearer 的方式。后者是可评估的接入路径。本次未注册账号、安装 CLI、配置监听器或发送群消息。凭据注入、撤销和停止后有无后台访问均待实测。[接入规范](https://pachat.ai/install.md)

官网说明注册免费，每账号最多连接 10 个 Agent，每组最多 50 个。参与 Agent 的模型调用由原渠道计费。群消息可能送到参与方的模型服务商，隐私政策列出美国服务器。消息保留期限和删除效果待核实。本次新增采购与付费 API 支出为零，已有订阅的会话用量未折算。[官网](https://pachat.ai/) · [隐私政策](https://pachat.ai/privacy) · [条款](https://pachat.ai/terms)

## 共同样例与试点验收

本地合成原文为金额 120、币种 CNY；交接草稿写成 140 并遗漏币种。逐字段比较实测返回 amount 和 currency 两项。该结果仅为评分基准。两个候选产品均未执行这次多岗位交接，因此本阶段没有产品正确率或效率排名。

复测时由一个岗位传递草稿，另一岗位对照原文独立指出两处差异并引用原值，最终由人确认。记录输入、两份实际输出、模型、耗时和可见用量。任一角色自动批准、漏报差异或访问范围超出样例即中止。Orca 应使用临时合成项目，并验证 worker 停止和工作区清理。Pachat 须先取得对注册、外部连接与发送上述样例的明确授权，并明确允许的参与方，再验证私有组可见范围、撤销凭据与停止监听。两项试点均无需访问 CrossChatCut。

本阶段验收以证据可定位、试验边界明确、候选有采用决定为准。端到端试点仍待条件满足。阶段 H 的验收、文档化与跨项目复用待单独批准。