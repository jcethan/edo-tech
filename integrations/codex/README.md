# 在 Edo 调用岗位

从 Edo 仓库根目录启动新的 Codex CLI 会话。项目须受信任才能加载项目配置。在提示中明确指定已授权任务、岗位名、输入修订和交付物。例如，“请委派 edo-product-researcher，使用 $edo-research-evidence 核对以下两份公开价格快照，给出带日期的差异表”。六岗位按需创建，项目设置最多同时打开两个子岗位。项目经理需要直接协调其他岗位时使用主会话承担该角色，深度上限为一层。

[岗位目录](../../organization/README.md)指向说明文件。Codex 读取 `.codex/agents/*.toml` 和 `.agents/skills/*/SKILL.md`。公司维护 `skills/<类别>/<名称>/SKILL.md`，批准变更后同步同名发现副本并核对 SHA-256。文件中不含认证资料或安装命令。跨项目复用时重新确认项目授权及实际加载路径。

强制只读评审从同一修订启动独立会话，使用 `codex -s read-only -a never` 并限定可用外部工具。父会话须具备合适的权限，子岗位自身不能收紧父会话的沙箱。外部 MCP 写权限另行核对。

保留可恢复会话时记录会话 ID，使用 `codex resume <会话ID>`，通过任务单核对恢复后的授权、修订与下一动作。运行实测与已知限制见[阶段 C 验收](../../reports/phase-c/acceptance.md)。
