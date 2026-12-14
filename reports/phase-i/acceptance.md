# 阶段 I · 研发安全和交接验收

2026-12-14 · EDO-I-001 · 用户批准阶段 I，预算选 E。基线 `585dd76`，首轮 `de7b155`，修复后受测代码 `4054f1ea78684cb51fd0d063123a46d0b1fbde39`。设计依据见 [V3-001](../../management/V3-001.md)，交付操作见 [I-1.0](../../governance/rule-changes/I-1.0.md)。

## 实际检查与整改

| 检查 | 观察与证据 |
|---|---|
| 版本与权限 | 原启动器在合成项目文件已改动时仍返回 0。新入口检查登记、Git 根、完整 HEAD、暂存和未暂存变化、未忽略的新文件。通过模拟会话检查正常返回，以及运行过程中登记、提交或工作树变化后的阻塞 |
| 原项目兼容 | `--project crosschatcut --list` 退出 0，解析六岗。只读查询时仓库 HEAD 符合既有登记。业务测试和写入均在本阶段范围外 |
| 交接检查 | [离线用例](verify.py)通过独立临时 Git 项目和真实 CLI 入口验证缺项、错版、重复身份、证据改变、阻塞问题和整改后重新送审。样例从项目文件读取库存数并计算差额，Codex 会话由测试替身模拟 |
| 初审与返工 | 初版 13 项独立测试通过。评审发现不可见字符、等价身份和空证据会误放行，开发补测复现 8/8。测试岗位指出缺失评审文件的用例被损坏的测试文件遮蔽，已恢复测试文件后单独验证 |
| 修复后复核 | 开发自测 16/16。独立测试 `/root/i_qa` 在修复版复跑 16/16，通过，耗时 34.351 秒，退出 0，测试前后 HEAD 相同且工作区干净。独立评审 `/root/i_review` 对照两个版本复核，4 个身份反例转 REVIEWING、4 个不可见输出转 REWORK。正常记录进入 APPROVAL，子进程退出 7 保留该退出码，三项整改复审通过 |
| 历史兼容 | 阶段 F 六项回归通过；阶段 H 离线演练识别六岗与六对 Skill，计算短缺 3，复现 REVIEWING、STOP_AND_NOTIFY、REWORK。F 的演练结果只用于治理回归 |

## 运行权限实测

本机 Codex CLI 0.174.0 的 `sandbox -P :read-only` 对临时样例读成功（退出 0），新建文件被拒绝（退出 1，外层复查文件不存在）。初次在嵌套沙箱创建受限进程受阻，改用经批准的本机测试并指定 PowerShell 绝对路径后取得上述结果。另一个临时样例位于指定工作目录之外，读取同样成功。

因此该模式能阻止本次文件写入，目录间读取仍需按项目限制可见数据。处理隔离要求高的项目时，先在只提供获准材料的环境核验可读范围；未满足时置 BLOCKED。此次未验证外部 MCP、网络服务授权、生产发布或其他操作系统。

## 交接与复跑

协调者将开发、独立测试、评审三方的实际反馈转录为临时证据包，以临时登记指向干净的 Edo 工作树，用同一版启动器执行 `--project edo --handoff`，退出 0，结果为 `APPROVAL`，等待用户验收。登记与证据包仅用于本次本地检查，以下保留转录内容。每行文件名之后的正文按 UTF-8 保存，无 BOM 和末尾换行。文件摘要绑定内容；人员身份仍依赖会话记录核实。归档文档另行提交。

```text
delivery.json {"actor": "/root", "project": "edo", "revision": "4054f1ea78684cb51fd0d063123a46d0b1fbde39", "summary": "run_readonly.py, project_gate.py, reports/phase-i/verify.py; developer checks 16/16", "task": "EDO-I-001"}
phase-i.txt Independent QA /root/i_qa on 4054f1ea78684cb51fd0d063123a46d0b1fbde39: 16/16 passed in 34.351s; exit 0; HEAD and clean status verified before and after.
test.json {"actor": "/root/i_qa", "checks": {"phase-i": {"command": "python -B reports/phase-i/verify.py", "exit_code": 0, "sha256": "fa46ed5592177e4e4d0894fddf439763c814a2822892b7307b2815bebec642be", "status": "PASS"}}, "delivery_sha256": "326c49957f0243750a2e43103ca2fb4fbe5edfe8fe3de9cee48a8d60c551a59e", "project": "edo", "revision": "4054f1ea78684cb51fd0d063123a46d0b1fbde39", "task": "EDO-I-001"}
review.json {"actor": "/root/i_review", "blockers": [], "decision": "PASS", "project": "edo", "revision": "4054f1ea78684cb51fd0d063123a46d0b1fbde39", "summary": "Independent review of 4054f1e closed all three findings. Four identity cases returned REVIEWING, four blank outputs REWORK. Session boundaries verified with simulated CLI.", "task": "EDO-I-001", "test_sha256": "dc49b540be8527cc1b32c938019d341c5f56f6c331b314c167e4b48fb039fc4a"}
```

评审文件 SHA-256 为 `666bf22901e866587b3af0cba1ba07f5f16a67695237f759b57722a12f13c69f`。

从公司根使用 Python 3.11+、Git 和 Node 执行。阶段 H 会短暂建立并清理一条合成项目登记。

```powershell
$py = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $py -B reports/phase-i/verify.py
if ($LASTEXITCODE) { throw 'I 回归失败' }
node --test governance/regression-cases/phase-f/regression.test.mjs
if ($LASTEXITCODE) { throw 'F 回归失败' }
& $py -B reports/phase-h/verify.py
if ($LASTEXITCODE) { throw 'H 演练失败' }
```

代码、测试与复核均在本地仓库进行。新增软件及付费 API 采购为零，现有订阅用量未折算。后续模型调研、费用评估和预算决定另行开展。
