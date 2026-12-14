# Edo 日常运营

项目经理维护项目状态，用户决定目标、预算和最终验收。新项目沿用公司能力，在自己的 Git 根目录保存业务工件。以下步骤适用于已明确授权的项目。

| 触发时机 | 负责人和动作 | 交接证据 |
|---|---|---|
| 新建项目 | 项目经理核对产品类型、数据归属和授权父目录，预览后初始化独立 Git 项目 | [六类项目模板](../../templates/fullstack/README.md) · [技术基线](../../workflows/development/fullstack.md) |
| 首次接入 | 项目经理与用户核对目标、真实 Git 根、可读写范围和验收人。在项目侧填写章程，在公司侧登记最少元数据 | [章程模板](../../templates/project/PROJECT-CHARTER.md)、[项目索引](../../projects/PROJECTS.md) |
| 开工或恢复会话 | 核对 HEAD、已有改动、任务 ID、授权和依赖；按任务选择岗位及模型。新建项目从公司启动器显式加载岗位 | [只读启动步骤](../../integrations/codex/README.md)、[任务单](../../templates/task/TASK.md)、[模型路由](../../models/routing/README.md) |
| 每次交付 | 开发给出产物和自测，测试与评审分别核对同一修订。项目经理登记阻塞和接手人，证据齐备后交用户验收 | [交接单](../../templates/task/HANDOFF.md)、[质量门槛](../../policies/quality/QUALITY-GATES.md) |
| 发生越权、版本错配或证据缺失 | 责任岗位停止受影响动作，项目经理记载影响和恢复条件；按既有审批矩阵处理，再复跑受影响案例 | [治理流程](../../governance/README.md)、[审批矩阵](../../policies/approvals/APPROVAL-MATRIX.md) |
| 岗位、模型、Skill 或工具变更 | 维护者记录版本和来源。核对岗位与发现副本、跑同题评测、记录可见用量；不可用时按批准的路由处理 | [模型评测](../../models/evaluations/README.md)、[成本口径](../../models/cost/README.md)、[工具登记](../../integrations/README.md) |
| 项目收尾 | 项目经理核对用户决定、交付修订、遗留风险与责任人。把脱敏方法放入公司知识库，把业务知识、原始数据与测试日志留在项目 | [知识规则](../../knowledge/README.md)、[决策记录](../../templates/governance/DECISION.md) |

复核运行环境或接入另一项目时，可先从公司根目录按[阶段 H 复跑步骤](../../reports/phase-h/acceptance.md)演练。外部项目的普通 Codex 会话不会自动继承公司目录的 Skills。项目经理交接方法由只读入口显式注入；专业岗位要使用某项方法时，应显式提供公司来源并验证实际加载。
