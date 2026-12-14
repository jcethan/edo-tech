# 阶段 J · 模型效率与成本验收

2026-12-14。用户批准阶段 J，预算 E。任务 EDO-J-001，基线 941fdd6，开发首版 e089524，最终受测代码 `8ecd88432e26c7ac07dc3ebfd3a7b34628768f84`。交付状态为 APPROVAL，等待用户验收。

[三档路由](../../models/routing/README.md) · [费用统计及复跑](../../models/cost/README.md) · [九个 API 型号的报价与候选](pricing.md) · [十次请求记录](samples.json)

## 同题实测

在 Windows 下使用本机 Codex CLI 0.174.0、已有 ChatGPT 登录、临时空 Git 工作区、只读模式。没有传入业务代码或内部报告。相同的英文合成题一次包含价格核算、三方交接、区间边界、字符串约束、保存失败和并发预算，要求返回七个字段。每项必须精确匹配，包括布尔值与整数类型。所有字段均正确才算通过。题目和预期见[评测脚本](../../models/evaluations/benchmark.py)。

| 请求配置 | 通过 / 尝试 | 两次耗时（秒） | 已知 Credits 折算合计 | 每次通过折算 |
|---|---|---|---:|---:|
| GPT-6.2 Sol medium | 2/2 | 8.19、11.70 | 1.70959 | 0.854795 |
| GPT-6.2 Sol high | 2/2 | 13.81、8.42 | 1.82538 | 0.912690 |
| GPT-6.2 Astra high | 2/2 | 8.19、10.06 | 8.22180 | 4.110900 |
| GPT-6 Luna medium | 0/2 | 8.05、9.12 | 0.09186 | 无合格样本 |
| GPT-6.3 Astra high | 阻塞 2 次 | 7.41、7.34 | 未取得 | 未取得 |

首轮依次测五个配置，末项未完成。在原题上补测 6.3 Astra，错误分类为 model_unavailable；它在本机目录可见，此 CLI 路径的可用性待复核。接着逆序复测其余四项。Luna 首轮未通过严格判分，未保存原答复，第二轮证实字段集合不符。零个通过字段可能源于整份格式被拒绝。脚本通过请求参数指定模型和强度，没有独立核实服务端最终模型或账单。实测后迭代了错误分类、失败停止和汇总校验，原题摘要一致。归档依据为当时脱敏结果，后续修复通过离线模拟复测。

Sol medium 本组每次通过折算比 high 少约 6.34%。两轮缓存不同，未缓存首轮相差约 0.10%，不足以归因于推理档位。两轮均通过的三个配置中，日常单岗先选 medium，跨模块工作用 high，关键复核保留 Astra。真实项目编码、视觉设计、复杂工具调用和长期返工率仍待评测。拟议的 30% 节省目标尚未证实。两次阻塞缺用量，无法给出完整实付金额。

## 入口、成本与停止条件

- `--tier routine` 以新入口在临时目录执行独立算术烟测，15 + 27 返回 42，启动和用量分析均退出 0。CLI 输入 23,530、缓存输入 0、输出 5，约 1.17775 标准 Credits。这个开销说明简单计算适合直接使用本地脚本。该次另计，未混入十次对照。
- 原始六岗配置保留。日常单岗关闭委派；高复杂度与关键任务可委派。阶段 I 的原有检查在 e089524 上独立通过 16/16，后续修复只涉及评测与计量。
- 四家供应商、九个 API 型号均限于公开资料和离线测算。按 144 次短文本尝试，示例预计 17.28 美元。25 美元是待讨论的试点上限，预算 E 仍有效。离线工具对输入快照执行 80% 预警和超额停止，无外部扣款、实时并发预留或付费渠道切换。
- 开发初版通过 8 项，独立评审发现失败事件仍可能被判成功、用量丢失和得分冲突。七个失败反例在本地复现。修复后开发和独立测试均为 11/11，独立评审关闭三项。遇到失败流停止后续模型，保留可信用量，缺项记未知。脚本阻塞退出 1 的路径通过代码复核。

## 送审记录

由协调者转录三方结果。在干净的受测提交上，以临时登记调用 [阶段 I 门禁](../../governance/rule-changes/I-1.0.md)，退出 0。以下前四行为文件名及其原文，按 UTF-8、不带末尾换行计算；末行为门禁返回值。归档文档另行提交。

```text
delivery.json {"actor": "/root", "project": "edo", "revision": "8ecd88432e26c7ac07dc3ebfd3a7b34628768f84", "summary": "Routing, benchmark and cost analysis; offline tests 11/11", "task": "EDO-J-001"}
phase-j.txt Independent QA at 8ecd884: 11/11 OK in 0.027s; sample analysis and USD simulation exited 0.
review.json {"actor": "/root/i_review", "blockers": [], "decision": "PASS", "project": "edo", "revision": "8ecd88432e26c7ac07dc3ebfd3a7b34628768f84", "summary": "Independent re-review at 8ecd884 passed: failed-stream stop, known usage retention and score validation confirmed offline.", "task": "EDO-J-001", "test_sha256": "faf284ddf197da744e667113f928b320b6243a6c0427d56f43f6c9847d813b71"}
test.json {"actor": "/root/i_qa", "checks": {"phase-j": {"command": "python -B reports/phase-j/verify.py", "exit_code": 0, "sha256": "5bb9a54a238e9b204545aa7997fb720375791cf81c2ec6da9955e9847a273eb9", "status": "PASS"}}, "delivery_sha256": "02c406bfdeb11e32390a5e70b68d500ff4db4cc7fc013d493ab996c0d8cbc454", "project": "edo", "revision": "8ecd88432e26c7ac07dc3ebfd3a7b34628768f84", "task": "EDO-J-001"}
{"project": "edo", "task": "EDO-J-001", "revision": "8ecd88432e26c7ac07dc3ebfd3a7b34628768f84", "status": "APPROVAL", "review_sha256": "ba256468550558971dc7bfdef1fd90dbe814d9b0b67802f79f56df729b802332"}
```
