# 治理事件与规范变更

发现越权、数据暴露、虚假验收、重复缺陷或异常成本时，责任岗位先隔离影响，记录任务、修订、事实和证据。严重事件立即通知用户。项目经理登记事件并协调当前任务修复。

1. 依据[事件模板](../templates/governance/INCIDENT.md)记录偏差，保护原始证据并对公司记录脱敏。
2. 分析问题来自任务输入、权限、岗位流程还是工具。指定整改负责人和可验证的通过条件。
3. 使用[决策模板](../templates/governance/DECISION.md)提出规范调整，按审批矩阵取得批准，记录版本。
4. 独立复核人员用同一场景复测。记录实际修订和结果，仍失败则继续整改。
5. 将可复用经验提炼到知识库。保留原事件和变更历史，按事件、整改、规范变更、回归和评估分类积累。

首组可复跑案例来自[阶段 E 交接偏差与风险](incidents/F-001.md)。运行 `node --test governance/regression-cases/phase-f/regression.test.mjs` 核对[F-1.0](rule-changes/F-1.0.md)的判定。实际结果见[阶段 F 验收](../reports/phase-f/acceptance.md)。
