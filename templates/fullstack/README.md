# 初始化独立项目

适用于用户已批准的新项目。先看[技术组合与交付条件](../../workflows/development/fullstack.md)，保护现有项目和业务数据。生成器使用 Python 3.11+ 与支持 `git init -b` 的本地 Git。Web、SaaS、桌面、移动样例需要支持内置测试运行器和 Response.json 的 Node.js，本机已验证 24.23.0。

## 1. 预览

从公司根执行。以下父目录仅作示例，需替换为已有、位于 Git 工作树之外且获准写入的目录。项目 ID 为 1–48 个小写字母、数字或连字符，首位为字母，避开 Windows 设备名。

```powershell
$py = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$parent = 'E:\ProductWorkspaces'
$projectId = 'sample-inventory'
$profile = 'saas'
& $py -B templates/fullstack/init_project.py --id $projectId --profile $profile --parent $parent
```

默认只打印目标、文件和检查清单。选一种主类型。混合产品在架构决策中补其他平台的适用检查，避免重复初始化。

| 参数 | 可执行样例 | 仍需项目实现与实测 |
|---|---|---|
| web | 读取任务的 HTTP 处理函数与 OpenAPI 契约 | 页面、真实登录、数据适配及端到端流程 |
| saas | 同一处理函数，核对租户、所有者及最小返回字段 | 成员授权、数据库约束、跨租户集成测试及迁移 |
| desktop | 按窗口授权的文档操作 | Electron 宿主、IPC 来源、真实文件、更新与签名 |
| mobile | 草稿和保存回执协调 | 持久化、同步冲突、目标真机和签名包 |
| ai | 离线分类结果的结构校验与人工接手 | 获准模型、数据范围、任务评测与费用控制 |
| automation | SQLite 事务、幂等重放和冲突拒绝 | 调度、异常恢复、远端副作用对账 |

## 2. 创建与本地验证

核对预览和授权范围后执行。创建过程在同一父目录临时组装文件，校验独立 Git 根后再放入目标目录。目标已存在则停止。工具只初始化 main 分支，首次提交、依赖安装和远端操作由具体项目决定。

```powershell
& $py -B templates/fullstack/init_project.py --id $projectId --profile $profile --parent $parent --create
if ($LASTEXITCODE) { throw '初始化失败，保留现有目录并核对提示' }
Push-Location -LiteralPath (Join-Path $parent $projectId)
try {
    if ($profile -in @('ai', 'automation')) {
        & $py -B -m unittest discover -s tests -v
    } else {
        node --test tests/starter.test.mjs
    }
    if ($LASTEXITCODE) { throw '样例测试未通过' }
} finally {
    Pop-Location
}
```

各项目生成独立的 README、AGENTS、架构草案、七份研发模板、忽略规则、样例源码与测试。界面项目另含组件规范和设计变量，Web/SaaS 另有接口文件。模板阶段只运行标准库样例。框架、SDK、数据库及依赖锁在具体产品确定后评估和建立。

## 3. 项目经理交接

1. 填写章程和 PRD，按真实业务目标确认验收条件。把当前任务、允许路径、输入版本、失败信号和下一责任人写入任务单。每次只加载相关需求、模块和测试，保留公司规范。选档参考[阶段 J](../../models/routing/README.md)。
2. 在项目侧建立首个获准提交，将真实 Git 根、完整修订、项目经理、任务和授权写入[公司登记](../../integrations/codex/README.md)，核对[项目索引](../../projects/PROJECTS.md)。生成目录中的 AGENTS.md 提供本地指引，引用公司岗位和 Skill 时走显式入口。
3. 将 README 的 required_checks 作为初始清单，按批准范围增加检查，并把每项绑定到命令或可复核操作。样例成功只算 starter。独立测试和评审完成后执行 [I-1.0 交付检查](../../governance/rule-changes/I-1.0.md)。若缺少签名环境、设备或业务证据，记录阻塞与接手人。
4. 代码、数据与证据归项目侧。公司只保留必要索引、可复用方法和脱敏结果。交付版本、权限和费用发生变化时按审批矩阵办理。
