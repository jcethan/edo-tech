# 阶段 J · 模型价格与多供应商路由

2026-12-14 查询。以下是发布方公开标价和本次选择的候选型号。实测覆盖本机 Codex 的合成任务；外部 API 的账号可用性、数据条款适配、质量和延迟均待验证。

## 两种计量口径

Codex Standard 模式按每百万 Token 折算 Credits。CLI 的 input_tokens 已含缓存命中，按未命中输入 × 输入价 + 命中输入 × 缓存价 + 输出 × 输出价，再除以百万。以下折算不代表账户扣款。方案、速度档位、额外用量与信用额度会影响实际消耗。[Codex 标准计量表](https://learn.chatgpt.com/docs/pricing)

| 配置 | 输入 | 缓存输入 | 输出 |
|---|---:|---:|---:|
| GPT-6 Luna | 2.5 | 0.25 | 12.5 |
| GPT-6.2 Sol | 50 | 2.5 | 250 |
| GPT-6.2 Astra、GPT-6.3 Astra | 200 | 10 | 1000 |

下表为短上下文标准文本 API，单位为美元/百万 Token。最后一列供本地情景测算，按每次输入均无缓存命中估算。型号与来源逐行对应。

| API 模型 | 普通输入 | 缓存读取 | 输出 | 规划输入 |
|---|---:|---:|---:|---:|
| [gpt-6-luna](https://developers.openai.com/api/docs/pricing) | 0.10 | 0.01 | 0.50 | 0.125 |
| [gpt-6.2-sol](https://developers.openai.com/api/docs/pricing) | 2 | 0.10 | 10 | 2.50 |
| [gpt-6.2-astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra) | 8 | 0.40 | 40 | 10 |
| [gpt-6.3-astra](https://developers.openai.com/api/docs/guides/latest-model) | 8 | 0.40 | 40 | 10 |
| [claude-sonnet-5-5](https://platform.claude.com/docs/en/about-claude/pricing) | 2 | 0.10 | 10 | 2.50 |
| [claude-opus-5-5](https://platform.claude.com/docs/en/about-claude/pricing) | 4 | 0.20 | 20 | 5 |
| [gemini-4-carbon](https://aistudio.google.com/docs/pricing) | 4 | 0.20 | 20 | 4 |
| [deepseek-flash](https://api-docs.deepseek.com/quick_start/pricing/) | 0.30 | 0.006 | 1.20 | 0.30 |
| [deepseek-v4-pro](https://api-docs.deepseek.com/quick_start/pricing/) | 1.32 | 0.044 | 3.96 | 1.32 |

OpenAI 计入 30 分钟缓存写入，Claude 计入 5 分钟写入。更长保留期费用另算。[OpenAI 缓存](https://developers.openai.com/api/docs/guides/prompt-caching) · [Claude 模型标识](https://platform.claude.com/docs/en/about-claude/models/overview)

Google 按无缓存标准输入，思考 Token 计入输出；官方已列出 2027-01-12 的缓存计价变更。DeepSeek 采用峰时上界，非高峰费率为其一半。试点前复核别名实际版本、服务区域及当期费率。[Gemini 价格](https://aistudio.google.com/docs/pricing) · [DeepSeek 时段和别名](https://api-docs.deepseek.com/quick_start/pricing/)

## 按任务选择候选

| 任务与验收依据 | 已有订阅路径 | 经批准后同题验证的候选 |
|---|---|---|
| 事实整理、结构化提取，字段齐全、来源可定位 | routine；可计算项先用脚本 | DeepSeek Flash、Luna。先复测结构化输出 |
| 全栈开发与测试设计，编译通过、关键行为实测 | complex；按依赖派工 | Claude Sonnet、DeepSeek V4 Pro |
| UI 视觉与交互，多状态截图和异常恢复 | 先用现有获准岗位 | Gemini 4 Carbon、GPT-6.3 Astra，补实际图像与工具评测 |
| 跨模块架构、重大变更、独立评审，关键缺陷零漏报 | critical；复核独立身份 | Claude Opus、GPT-6.3 Astra，需另证实可用性 |

这些是待验证的分工建议，不能据此给供应商排名。只从已批准的数据范围、地区、模型版本和预算内选择；所有必测项及关键风险均通过后，再比较合格交付成本、耗时和人工返工。仅因主模型失败而更换数据接收方需要重新核对授权。候选评测失败时保留失败记录，恢复原有获准渠道或报告 BLOCKED。

## 额外 API 预算建议

建议先维持现有订阅。若需要付费对照实验，可考虑一次为期一个月、**最多 25 美元**的文本试点，待用户决定。依据为每月 100 次常规、20 次复杂调用，各增加 20% 重试余量，共 144 次。每次输入按 24,000 Token 估算，接近这轮空目录合成测试的较高读数。输出按 2,000 Token 规划，属于假设。Sol 每次 0.08 美元，Astra 每次 0.32 美元，合计 17.28 美元。按同样负载换成 Sonnet 与 Opus 则为 13.44 美元。两个方案各自使用同一批任务；若全部双跑合计为 30.72 美元，会超过建议上限。

这个情景只覆盖短文本单次模型请求。真实项目的多轮工具调用、长上下文、税费、汇率和存储有额外影响。一次交付可能含多次请求。新增付费使用前应取得供应商、数据范围、有效期、预算与停止条件的授权。实际接入还需支持并发原子预留、结算和失败重试对账。当前工具处理给定的预算快照，无法控制外部平台的直接消费。[模拟输入](scenario.json) · [成本工具](../../models/cost/README.md)
