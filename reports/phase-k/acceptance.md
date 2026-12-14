# 阶段 K · 全栈架构与项目模板验收

2026-12-14，用户批准阶段 K。任务 EDO-K-001，起点 9cfb6ec。初版 ae1c241，修订 afb1755，受测代码 `8895ea2fdd2af40987facc1210d421523a91a9c1`。选型、使用说明和本记录单独归档。

[平台组合及版本依据](../../workflows/development/fullstack.md) · [初始化说明](../../templates/fullstack/README.md) · [生成器](../../templates/fullstack/init_project.py) · [复跑脚本](verify.py)

## 结果

开发在 Windows、Git 2.37.0.windows.1、Node.js 24.23.0、Python 3.12.16 下运行。使用独立临时 Git 项目和合成输入，逐个验证输出、Markdown 链接、JSON 可解析性、首次本地提交、样例检查和工作区状态。初版独立测试通过 10/10。评审要求整改后补充用例并重跑，开发最终通过 13/13。

| 类型 | 样例执行数 | 覆盖范围 |
|---|---:|---|
| Web、SaaS | 4 + 4 | 复用同一读取处理器。访问范围、响应字段、缓存、参数和存储错误，以及接口状态码集合 |
| 桌面 | 2 | 窗口级授权映射、授权撤销与路径误用 |
| 移动 | 3 | 账号与编辑标识、过时回执、保存失败和重复回执 |
| AI | 3 | 严格结构、重复字段、超时、连接中断和异常结构降级 |
| 自动化 | 3 | 本地幂等、同键异参、调用者的事务和自定义行工厂 |

共 19 次样例用例执行，包含 Web/SaaS 的复用。每种模板都对照本次 Git HEAD 运行 I-1.0 的项目和交接检查函数。仅提供 starter 一项，六次均因缺少其余必测项返回 REWORK。产品交付还需补相应业务证据。

生成器默认预览无写入，拒绝已有目录、保留名、非法路径和嵌套工作树。Git 失败或未产生独立仓库时临时目录回收。五组颜色对浅色背景的静态对比度为正文 15.58、次要文字 7.40、强调 7.69、错误 6.94、焦点 8.79。实际页面的键盘操作、读屏、缩放和多主题仍需产品侧验证。

## 返工与复核

首评指出四类问题。初始化隔离宿主 Git 目录指向并确认真实根；SQLite 以保存点隔离自身操作，游标按元组读取；AI 分类器将连接中断及深层 JSON 交人工复核；移动端拒绝空白或错误类型的回执标识。测试中的环境变量改为仅传入目标子进程。

独立测试 `/root/i_qa` 对修复后提交复跑 13/13，耗时 11.205 秒，退出 0，测试前后版本一致且工作区干净。19 次样例执行全部通过，去重为 15 个用例。独立评审 `/root/i_review` 复核 Git 环境和失败处理，另跑 AI、自动化与移动端 9/9，确认四项整改可关闭。公司门禁返回 APPROVAL，等待用户最终验收。

## 复跑与限制

```powershell
$py = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
& $py -B reports/phase-k/verify.py
if ($LASTEXITCODE) { throw '阶段 K 验收未通过' }
```

模板交付覆盖开工文件、标准库样例和验收契约。生产技术栈的安装与编译、OpenAPI 全量规范校验、真实登录、数据库迁移与恢复、实际网络服务、签名发布和原生真机均未执行。AI 样例使用本地替身，预算 E 延续。本阶段新增依赖安装及付费 API 支出为零，订阅用量未折算。

## 本次公司代码送审

协调者按独立反馈转录证据，在干净的受测提交上用临时公司登记执行阶段 I 的离线门禁。项目为 edo，必测项为 phase-k，验证的是本次模板交付。以下记录按文件名后正文的 UTF-8 原始字节、无末尾换行计算摘要，最后一行是门禁输出。

```text
delivery.json {"actor": "/root", "project": "edo", "revision": "8895ea2fdd2af40987facc1210d421523a91a9c1", "summary": "templates/fullstack and reports/phase-k/verify.py; developer checks 13/13", "task": "EDO-K-001"}
phase-k.txt Independent QA at 8895ea2: 13/13 OK in 11.205s, exit 0. Six projects ran 19 passing tests including four repeated HTTP cases. All six incomplete bundles returned REWORK.
review.json {"actor": "/root/i_review", "blockers": [], "decision": "PASS", "project": "edo", "revision": "8895ea2fdd2af40987facc1210d421523a91a9c1", "summary": "Independent review at 8895ea2 closed four findings: Git root isolation, SQLite savepoint, AI failure handling and mobile identifiers.", "task": "EDO-K-001", "test_sha256": "f763a1bfde59082fb19c7621a6e22ec24619108ca0034217d7701704384a231b"}
test.json {"actor": "/root/i_qa", "checks": {"phase-k": {"command": "python -B reports/phase-k/verify.py", "exit_code": 0, "sha256": "433a676c993ab6a9e5111d9aa9bbff7eb9a50ff58911fe56b4498347d854dd22", "status": "PASS"}}, "delivery_sha256": "617cbfd354f2f91a74b931195f15873751023c254133d2b1ca4d7d12c41fc41f", "project": "edo", "revision": "8895ea2fdd2af40987facc1210d421523a91a9c1", "task": "EDO-K-001"}
{"project": "edo", "task": "EDO-K-001", "revision": "8895ea2fdd2af40987facc1210d421523a91a9c1", "status": "APPROVAL", "review_sha256": "13ca74d03e0c783958408a2c3be2fc755dd06172dfb82a729c90f49eead31c15"}
```
