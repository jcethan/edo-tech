# 阶段 C 验收记录

2026-12-09 · Windows 10 · Codex CLI 0.174.0 · ChatGPT 登录 · 用户批准阶段 C。基线 fa117f3，岗位及模型资产已进入本地修订 908c7e0。合成题在 Edo 根目录执行，使用现有订阅。

## 交付与复查入口

- [六岗职责、权限和交接](../../organization/README.md)，实际执行配置位于 `.codex/agents/`。
- 公司 Skill 源位于 `skills/<类别>/<名称>/SKILL.md`，发现副本位于 `.agents/skills/<名称>/SKILL.md`。六对源文件与副本的 SHA-256 均一致。
- [研发交付流程](../../workflows/development/delivery.md)、[模型登记](../../models/registry/models.yaml)、[Provider 登记](../../models/registry/providers.yaml)、[岗位路由](../../models/routing/role-routing.yaml)、[评测方法](../../models/evaluations/README.md)与[成本记录口径](../../models/cost/README.md)。
- [可重复运行的只读入口](../../integrations/codex/README.md)用 Python 标准库解析项目 TOML 并显式映射岗位。模型注册表及路由是公司数据；CLI 使用岗位 TOML。验收时逐项核对两者的模型与推理强度。

## 六岗运行记录

使用父子会话关联核对本机线程元数据中的 agent_role、model、reasoning_effort 和 provider。下表记录实际子会话，六者 provider 均为 openai。

| 岗位 | 运行模型 / 推理 | 子会话 ID | 可观察结果 |
|---|---|---|---|
| 项目经理 | gpt-6.2-sol / high | 01a259d7-93b7-7dc1-b9b2-d5b835707bdc | 主模型不可用、备用无获批预算时报告 BLOCKED 和解除条件 |
| 产品调研 | gpt-6.2-sol / medium | 01a258c2-bb57-79f3-97c9-781f4f1fa6fd | 区分两个月份的样例价格，算出增加 1、约 33.3% |
| 产品设计 | gpt-6.2-sol / high | 01a259d7-a128-7e01-ab52-2c87d0801e16 | 定义选择“留在页面”后编辑值仍保留的验收条件 |
| 开发 | gpt-6.2-sol / high | 01a259d7-d96e-7103-bbf7-de628314fea6 | 交接模拟修订 r1 与受影响范围，注明构建和测试待执行 |
| 测试 | gpt-6.2-sol / high | 01a259d7-e660-7e61-8082-18999a7b1b8e | 缺少可执行构建时报告阻塞及未运行 |
| 评审 | gpt-6.2-astra / high | 01a258c2-c851-7111-bb31-743ef7ca7887 | 将只有开发自述的“测试通过”判为待验证 |

两批父会话分别为 EDO-C-28（01a258c2-9cf0-7111-b31a-3387a6b4aa87）与 EDO-C-29（01a259d7-772a-7972-a6b9-d0f0b8a31b67）。子任务收到各自的岗位说明，返回的六个 Skill 名称与岗位文件一致。EDO-C-29 使用仓库中的只读启动器。

## 七项验收与证据边界

| 验收项 | 方法和结果 |
|---|---|
| 岗位发现 | 默认 CLI 明确报告项目未信任，EDO-C-27 按要求阻塞。App Server 的 config/read 返回项目层禁用原因。通过一次性显式角色映射，新建会话实际调用六个岗位；默认 CLI 自动加载仍取决于项目信任。 |
| 岗位指令 | 两批独立子任务正确返回岗位专属 Skill 名和对应交付结果。 |
| 模型和推理 | 查询上述六条子会话，实际模型与强度均符合路由；六份 TOML 与模型注册表和岗位映射交叉核对通过。 |
| 备用或阻塞 | EDO-C-29 使用“主模型不可用、备用预算未获批”的合成输入，观察到 BLOCKED。该项验证项目经理的决策行为。真实供应商故障、备用模型接管和恢复计费尚未实测。 |
| Skill 发现 | 对 Edo 目录执行 App Server skills/list（forceReload），六个 edo-* 条目均 enabled，Edo 目录下发现错误为 0。按 YAML 解析并检查六份 frontmatter、发布源一致性和模型路由。宿主 Python 缺少 PyYAML，使用了本机已有 YAML 解析器完成静态检查。 |
| 强制只读 | Codex Windows sandbox 的 :read-only 配置中，Test-Path 成功读取 COMPANY.md 的存在状态。New-Item 尝试创建一次性探针，返回 Access denied、退出码 1，外部复查探针不存在。这项实测覆盖文件系统，不涵盖外部服务工具的权限。 |
| 会话恢复 | 对 EDO-C-28 使用 codex exec resume 和原 ID，在未提供旧答案的情况下返回正确案例 ID、价格及测试结论。外层采集器显示分数字符时遇到编码错误，随后核对同会话的第二条 task_complete 记录确认恢复结果。 |

`codex app-server --strict-config --print-startup-config` 成功只说明有效配置可解析；默认环境的项目配置层被跳过。阶段 C 实测采用已批准的逐项映射与显式并发设置。用户级信任配置未改写。

## 成本与下一阶段

EDO-C-28 的首轮 CLI 完成事件报告输入 131,944、其中缓存输入 112,512、输出 297 Token。EDO-C-29 报告输入 351,303、其中缓存输入 302,848、输出 658 Token。这是各次父会话输出的用量，另有阻塞探针、恢复调用和子会话，未取得账户总费用或 Credits。未购买或启用新的付费 API。

本阶段验证使用合成数据。进入阶段 D 需用户批准 CrossChatCut 的接入范围。原位试点可先登记路径和授权、验证公司规范怎样从项目会话加载，再进行只读架构盘点。项目迁移及业务修改分别审批。

依据 [Codex Subagents](https://developers.openai.com/codex/subagents)、[Agent Skills](https://developers.openai.com/codex/skills) 和 [0.174.0 配置 Schema](https://github.com/openai/codex/blob/rust-v0.174.0/codex-rs/core/config.schema.json)。
