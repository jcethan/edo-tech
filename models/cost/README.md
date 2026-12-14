# 渠道成本与任务登记

阶段 C 使用既有 Codex 登录。OpenAI API、第三方订阅与 Codex 产品用量分别核算。模型目录可见性与可用余额应在运行时分别核对。

每个有模型调用的任务记录项目、岗位、模型、推理强度、渠道、输入/缓存/输出 Token、Credits 或账单金额、用量来源、失败重试及停止原因。未取得账单时保留未知值。额度不足且无获准备用时停止。参考[阶段 A 价格快照](../../reports/phase-a/08-risks-and-decisions.md)和[官方费率](https://developers.openai.com/codex/pricing)。

## 阶段 J · 复算与预算检查

在公司根目录运行，使用 Python 3.11+ 标准库。前两条复算已归档的合成评测和美元预算情景，第三条执行离线测试。

```powershell
$py = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $py -B models/cost/usage.py --samples reports/phase-j/samples.json
& $py -B models/cost/usage.py --plan reports/phase-j/scenario.json
& $py -B reports/phase-j/verify.py
```

订阅统计使用[标准费率快照](rates.toml)。一份 Codex 父会话的 JSONL 可通过标准输入交给 `usage.py --codex gpt-6.2-sol`。传入当次实际模型，先确认上游启动器退出成功。只在内存中处理事件，避免保存原始会话。只接受一条有效的 turn.completed；失败事件、缺失用量、重复完成或缓存大于总输入均会阻塞。多轮或委派会话需要单独核对各轮与子岗用量，避免重复归集。模型选档示例见[启动器](../../integrations/codex/README.md)。

`--samples` 按请求配置分组。有用量的失败和返工都计入总额，分母为七字段全部通过的次数。无通过记录或有缺失用量时，单次合格成本为 null。样本序号、题目摘要和评分一致性会被检查；脱敏结果无法还原原始答复。

`--plan` 使用[单月模拟](../../reports/phase-j/scenario.json)的结构。输入美元数字，按同一月份填写上限、已花费和当前在途预留。新请求列表覆盖本次新增调用、重试和备用，不重复计算已有预留。每项声明模型、单次输入上界、含推理的输出上界、尝试次数。只支持本表的短文本档，单次最多 64,000 输入、16,000 输出。更多模态、存储、工具、税费和其他附加费须另行估算。

| 结果 | 操作 |
|---|---|
| WITHIN | 模拟占用低于 80% |
| WARN | 模拟占用达到 80% 至 100%，含恰好用尽。复核本月剩余额度 |
| STOP | 预计超限，退出 1，停止这批计划 |
| BLOCKED | 缺少价格、预算、用量边界或输入无效，退出 1，补齐再算 |

80% 是试算预警线。上限和预留来自调用方提供的单份快照。所有情景均返回 paid_execution=false。预算 E 尚未批准任何付费额度，程序无外部支付通道或共享账本。具体价格、适用条件与月度建议见[阶段 J 价格调查](../../reports/phase-j/pricing.md)。
