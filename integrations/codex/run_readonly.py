"""Start a read-only Codex CLI session with Edo's six explicitly named roles."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib


ROOT = Path(__file__).resolve().parents[2]
ROLE_IDS = ("project-manager", "product-researcher", "product-designer",
            "developer", "tester", "reviewer")

PROJECT_GUIDANCE = (
    "AGENTS.md",
    "COMPANY.md",
    "policies/approvals/APPROVAL-MATRIX.md",
    "policies/data/DATA-ISOLATION.md",
    "policies/quality/QUALITY-GATES.md",
    "skills/management/edo-plan-handoff/SKILL.md",
)


def project_session(project_id):
    """Resolve the registered checkout and assemble its manager's company guidance."""
    with (ROOT / "projects" / f"{project_id}.toml").open("rb") as stream:
        project = tomllib.load(stream)
    checkout = Path(project["repository"]).resolve(strict=True)
    actual = subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(checkout), "rev-parse", "--show-toplevel"],
        text=True,
    ).strip()
    if Path(actual).resolve() != checkout:
        raise ValueError(f"Registered path must be the Git root: {checkout}")
    with (ROOT / ".codex/agents" / (project["manager"] + ".toml")).open("rb") as stream:
        manager = tomllib.load(stream)
    sections = [f"Edo 公司规范来源根目录为 {ROOT}。规范内的相对路径均以公司仓库为参照。"]
    for name in PROJECT_GUIDANCE:
        sections.append(f"[Edo/{name}]\n" + (ROOT / name).read_text(encoding="utf-8"))
    sections.extend([manager["developer_instructions"],
                     f"项目 {project['display_name']}，阶段 {project['phase']}，任务 {project['task']}。"
                     f"本次范围：{project['authorization']} 本会话只读，交接结果通过会话返回。"])
    return checkout, manager, "\n\n".join(sections)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", help="Native Codex CLI executable (0.174.0 verified)")
    parser.add_argument("--list", action="store_true", help="Inspect role files offline")
    parser.add_argument("--json", action="store_true", help="Emit Codex JSONL events")
    registrations = (ROOT / "projects").glob("*.toml")
    project_ids = sorted(path.stem for path in registrations if path.is_file())
    parser.add_argument("--project", choices=project_ids,
                        help="Start the registered project's read-only manager session")
    args = parser.parse_args()
    cwd = ROOT
    model, effort = "gpt-6.2-sol", "low"
    instructions = None
    if args.project:
        cwd, manager, instructions = project_session(args.project)
        model, effort = manager["model"], manager["model_reasoning_effort"]
    options = ["exec", "--ignore-user-config", "-C", str(cwd), "-s", "read-only",
               "-m", model, "-c", 'model_provider="openai"',
               "-c", 'forced_login_method="chatgpt"', "-c", 'approval_policy="never"',
               "-c", "model_reasoning_effort=" + json.dumps(effort), "-c", "agents.enabled=true"]
    if instructions is not None:
        options.extend(["-c", "developer_instructions=" + json.dumps(instructions, ensure_ascii=False)])
    with (ROOT / ".codex/config.toml").open("rb") as stream:
        limits = tomllib.load(stream)["agents"]
    for key in ("max_depth", "max_concurrent_threads_per_session"):
        options.extend(["-c", f"agents.{key}={int(limits[key])}"])
    for role_id in ROLE_IDS:
        name = f"edo-{role_id}"
        path = ROOT / ".codex/agents" / f"{name}.toml"
        with path.open("rb") as stream:
            role = tomllib.load(stream)
        if role["name"] != name or not role["developer_instructions"].strip():
            parser.error(f"Invalid role definition: {path}")
        if args.list:
            print(name, role["model"], role["model_reasoning_effort"])
        for key, value in (("description", role["description"]), ("config_file", path.as_posix())):
            options.extend(["-c", f"agents.{name}.{key}=" + json.dumps(value, ensure_ascii=False)])
    if args.list:
        return 0
    exe = args.codex or shutil.which("codex.exe" if sys.platform == "win32" else "codex")
    if not exe:
        parser.error("Supply the installed native CLI path with --codex.")
    if args.json:
        options.append("--json")
    # Read the task from stdin. Keep it out of the shell and process arguments.
    return subprocess.run([exe, *options, "-"], cwd=cwd, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
