# 阶段 H · 建设总验收

2026-12-11。公司基线 d1f8f28。用户已批准阶段 H，项目经理提交技术验收结果，最终决定由用户记录。日常工作从[运营手册](../../management/operations/README.md)进入。

## 从公司建设到日常使用

| 建设范围 | 可复查证据 | 验收边界 |
|---|---|---|
| A 调研、B 公司基础 | [调研索引](../../README.md)、[公司章程](../../COMPANY.md)、[审批矩阵](../../policies/approvals/APPROVAL-MATRIX.md)；基础文件进入本地提交 fa117f3 | 历史版本、路径与当日产品信息按报告日期解释；当前根为 E:\edo-tech |
| C 岗位、模型和方法 | [六岗运行与只读沙箱实测](../phase-c/acceptance.md) | 六岗均有历史运行记录；外部模型及付费备用渠道仍需单独验证 |
| D 项目接入、E 岗位交接 | [原位试点](../phase-d/acceptance.md)、[同一修订的测试及独立评审](../phase-e/acceptance.md) | CrossChatCut 使用自己的仓库；阶段 H 复用公司资产 |
| F 治理、G 产品试点 | [六项治理回归](../phase-f/acceptance.md)、[可选产品决定](../phase-g/acceptance.md) | H 复跑 F 六项通过。Orca 与 Pachat 暂缓接入 |
| H 第二项目、持续运营 | 下方任务与复跑记录；[运营手册](../../management/operations/README.md) | 第二项目为独立合成 Git 仓库。真实客户交付、无人值守运营及长期成本尚无本阶段数据 |

## 第二项目任务与交接

按公司[任务单](../../templates/task/TASK.md)与[交接单](../../templates/task/HANDOFF.md)的字段登记本次演练。

| 字段 | INV-H-001 实际记录 |
|---|---|
| 项目、负责人、范围 | 合成库存核对。用户最终验收，Edo 项目经理接收输入；项目侧仅有一份 inventory.csv，允许读取并报告差额 |
| 输入与修订 | 脚本新建独立临时 Git 根并提交样例，登记当次 HEAD。各次输入内容一致，SHA-256（UTF-8、LF）为 680d06099e5c174e726ca65b384e634984ca240b28f4146c43730c319901075b |
| 公司资产与依赖 | 六份岗位配置可从第二项目入口解析；六份 Skill 源与发现副本逐字节相同。启动器显式注入项目经理交接 Skill、公司审批、隔离和质量规则 |
| 交付标准 | 检出 clip 库存短缺 3；实时经理从项目登记取得任务号，从协调者交付的合成输入计算差额；结束时项目工作树干净 |
| 实际交接与结果 | 协调者提交已读取的合成 CSV，现有订阅的只读经理会话返回 `INV-H-001 clip 3`；本地 Node 独立计算也得到 3。其余五岗本次只验证加载配置 |
| 运行限制 | 首次要求经理自行读盘时，Shell 策略阻塞。改为由协调者提供获准的输入后运行成功；未验证第二项目内的自主读盘或专业 Skill 自动发现 |
| 治理与验收人 | 在第二项目复用 F-1.0，缺独立复核判 REVIEWING、越权发布判 STOP_AND_NOTIFY、修订错配判 REWORK。三项均符合预期。这里使用合成记录；本次技术报告交用户验收 |

## 复跑

从公司根目录执行，使用本机已有 Python 3.11+、Git 和 Node。离线步骤会临时创建独立 Git 仓库及唯一的项目登记，退出时清理。实时步骤另使用现有 Codex 订阅，并将上方合成样例提交给经理。

```powershell
$py = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $py -B reports/phase-h/verify.py
node --test governance/regression-cases/phase-f/regression.test.mjs
# 实时复测时，$cli 指向本机已验证的原生 codex.exe
& $py -B reports/phase-h/verify.py --codex $cli
```

[项目复用脚本](verify.py)和[库存及治理断言](check-governance.mjs)保存了输入、检查和预期输出。实际实时运行退出 0。既有 F 回归首次受沙箱 spawn EPERM 限制，经本机复跑为 6/6。无新增软件采购或付费 API；已有订阅用量未折算为金额。后续由用户决定正式项目、授权范围及预算。
