# 公司建设进度

| 阶段 | 决定和范围 | 证据或验收入口 |
|---|---|---|
| A 调研 | 用户于 2026-12-09 批准阶段 A 并提供公司仓库地址 | [八份报告索引](../README.md) |
| B 基础工作空间 | 用户明确回复“批准阶段B”。建设本地规范、模板、索引并归档报告 | [批准的交付清单](../reports/phase-a/07-implementation-roadmap.md) |
| C 岗位运行配置 | 用户明确回复“批准阶段C”。按阶段 C 清单建立并验证岗位、Skills、工作流与模型注册表 | [阶段 C 验收记录](../reports/phase-c/acceptance.md) |
| D 原位只读试点 | 用户明确回复“批准阶段D”，GitHub 仓库事务暂缓；本次授权对象为 CrossChatCut | [项目接入与验收记录](../reports/phase-d/acceptance.md) |
| E 实际研发协作 | 用户明确回复“批准阶段E”。以合成时间码样例验证同一修订上的开发、测试和评审交接 | [任务单](../reports/phase-e/task.md) · [阶段 E 验收](../reports/phase-e/acceptance.md) |
| F 治理回归 | 用户明确回复“批准阶段F”。复现交接偏差、修正规则表述并验证整改前后判定 | [阶段 F 验收](../reports/phase-f/acceptance.md) |
| G 产品选型 | 用户批准阶段 G，并确认 Orca 指 stablyai 产品。完成本地与文档评估，两个候选均暂缓接入 | [阶段 G 验收记录](../reports/phase-g/acceptance.md) |
| H 验收与复用 | 用户批准阶段 H。第二项目采用独立合成 Git 仓库；技术证据提交用户最终验收 | [阶段 H 验收](../reports/phase-h/acceptance.md) · [运营手册](operations/README.md) |
| I 研发安全与质量 | 2026-12-14 用户回复“批准阶段I，预算E”。项目启动校验、交接证据和权限验证 | [阶段 I 验收](../reports/phase-i/acceptance.md) · [交付检查](../governance/rule-changes/I-1.0.md) |
| J 模型效率与成本 | 2026-12-14 用户批准阶段 J。已交付主会话选档、同题实测和成本模拟，预算 E 待决定 | [阶段 J 验收](../reports/phase-j/acceptance.md) · [供应商与预算](../reports/phase-j/pricing.md) |
| K 全栈技术与模板 | 2026-12-14 用户批准阶段 K。六类项目初始化、技术组合、UI 规范与交接演练 | [选型基线](../workflows/development/fullstack.md) · [阶段 K 验收](../reports/phase-k/acceptance.md) |

本地 Git 与既有私有仓库关联。B 阶段实施前，本地与远端 main 指向 34ef94e（Initial commit）。项目经理以文件清单、Git 修订、验收结果向用户汇报。用户决定进入下一阶段时记录决定、范围和日期。

公司战略、运营、财务和行政资料随实际工作建立。经营决策使用[决策记录](../templates/governance/DECISION.md)，涉及客户、账单或凭据的信息按[数据隔离规则](../policies/data/DATA-ISOLATION.md)处理。

## V3.0 设计决策

2026-12-14 · [V3-001 全栈研发范围、授权与模型预算](V3-001.md)。用户已确认 1E、2B、3C。预算选 E，完成模型调研和成本评估后再确定付费 API 上限。
