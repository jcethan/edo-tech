# 渠道成本与任务登记

阶段 C 使用既有 Codex 登录。OpenAI API、第三方订阅与 Codex 产品用量分别核算。模型目录可见性与可用余额应在运行时分别核对。

每个有模型调用的任务记录项目、岗位、模型、推理强度、渠道、输入/缓存/输出 Token、Credits 或账单金额、用量来源、失败重试及停止原因。未取得账单时保留未知值。额度不足且无获准备用时停止。参考[阶段 A 价格快照](../../reports/phase-a/08-risks-and-decisions.md)和[官方费率](https://developers.openai.com/codex/pricing)。
