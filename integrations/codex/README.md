# 在 Edo 调用岗位

在已受信任的项目中，从 Edo 根目录启动新的 CLI 会话即可使用项目配置。当前机器的默认 CLI 会话跳过 Edo 项目配置层。阶段 C 提供下列只读入口，让操作者按本次任务显式加载六份已审查的岗位文件。项目设置允许两个并发子岗位和一层委派。主会话负责需要继续分派工作的协调。

## Windows 上使用已验证的只读入口

需要 Python 3.11 或以上和已登录 ChatGPT 的 Codex CLI。从 Edo 根目录执行。下面按 npm 安装路径定位本机 0.174.0 原生 CLI，避免混用桌面 App 的 alpha 组件。

```powershell
$py = Join-Path $env:USERPROFILE '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
$npmBin = Split-Path (Get-Command codex.cmd).Source
$cli = Get-ChildItem (Join-Path $npmBin 'node_modules/@openai/codex') -Filter codex.exe -Recurse | Select-Object -First 1 -ExpandProperty FullName
& $py integrations/codex/run_readonly.py --list
'请委派 edo-reviewer 独立判断这个合成案例：开发自述测试通过，但没有运行证据。' | & $py integrations/codex/run_readonly.py --codex $cli
```

`--list` 仅解析本地岗位。提交任务会消耗现有订阅额度。启动器使用一次性的角色映射，要求 ChatGPT 登录，执行策略为只读且不允许提权审批；此次调用跳过用户 config.toml 中的个人默认值。输出需留档时加 `--json` 并记录会话 ID、岗位及实际交付。需要写入业务资产时，按项目阶段及具体权限另行设置运行环境。

[岗位目录](../../organization/README.md)指向说明文件。Codex 读取 `.codex/agents/*.toml` 和 `.agents/skills/*/SKILL.md`。公司维护 `skills/<类别>/<名称>/SKILL.md`，批准变更后同步同名发现副本并核对 SHA-256。文件中不含认证资料或安装命令。跨项目复用时重新确认项目授权及实际加载路径。

强制只读评审从同一修订启动独立会话，使用 `codex -s read-only -a never` 并限定可用外部工具。父会话须具备合适的权限，子岗位自身不能收紧父会话的沙箱。外部 MCP 写权限另行核对。

保留可恢复会话时记录会话 ID，使用 `codex resume <会话ID>`，通过任务单核对恢复后的授权、修订与下一动作。运行实测与已知限制见[阶段 C 验收](../../reports/phase-c/acceptance.md)。

## 在 CrossChatCut 原位启动只读项目经理

沿用上文的 Python 和 CLI 路径，在 Edo 根目录执行以下命令。启动器从[项目登记](../../projects/crosschatcut.toml)取实际 Git 根，与 Git 返回的路径比对，然后在该目录启动项目经理。

```powershell
$OutputEncoding = [Text.UTF8Encoding]::new($false)
'请复述当前任务、授权范围与结项证据要求。只用启动时收到的指令作答。' | & $py integrations/codex/run_readonly.py --project crosschatcut --codex $cli --json
```

该入口将公司 AGENTS.md、章程、审批矩阵、数据隔离与质量门槛，以及项目经理岗位指令、交接 Skill 和试点范围送入当次会话的开发者指令。业务仓库位于公司目录树之外，直接在业务目录启动普通 Codex 不会沿父目录发现 Edo 的 AGENTS.md。其他五个岗位仍可显式映射；此次原位验证覆盖项目经理。切换阶段时先按用户批准范围更新项目登记，再启动相应会话。

## 接入另一项目

在公司仓库的 projects 目录按现有登记创建一个独立 TOML，以文件名作为项目 ID。使用与文件名一致的 id、项目自己的 display_name、repository（绝对 Git 根）、manager（edo-project-manager）、phase、task、authorization 和 baseline（完整提交号），并同步项目索引。单独使用 `--list` 只检查岗位。指定 `--project` 后会核对登记、Git 根、HEAD 和工作区；会话退出时还会复核。遇到差异先保留现有成果，再由项目经理核实修订。正式交接使用 [I-1.0 证据检查](../../governance/rule-changes/I-1.0.md)中的 `required_checks` 和 `--handoff`。

把上例的 crosschatcut 换成已登记的 ID。先运行 `--project <ID> --list` 离线解析，再用同一 ID 启动订阅会话。[第二项目演练](../../reports/phase-h/acceptance.md)提供可重复的完整例子。

## 阶段 J · 选择主会话档位

沿用上面的 Python 和原生 CLI 路径。以下订阅示例由单岗处理合成输入，在内存中获取答复和估算用量。项目任务另加 `--project <ID>`，沿用阶段 I 的登记检查。离线的 `--list` 和 `--handoff` 不接受选档。

```powershell
$events = 'Answer with only the value of 15+27. Use no tools.' | & $py -B integrations/codex/run_readonly.py --tier routine --codex $cli --json
if ($LASTEXITCODE) { throw '会话失败，先检查权限、版本及额度' }
$events | & $py -B models/cost/usage.py --codex gpt-6.2-sol
if ($LASTEXITCODE) { throw '用量不完整' }
$events | ConvertFrom-Json | Where-Object { $_.type -eq 'item.completed' -and $_.item.type -eq 'agent_message' } | ForEach-Object { $_.item.text }
```

[三档适用范围](../../models/routing/README.md) · [订阅与 API 情景分账](../../models/cost/README.md)
