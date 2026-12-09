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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", help="Native Codex CLI executable (0.174.0 verified)")
    parser.add_argument("--list", action="store_true", help="Inspect role files offline")
    parser.add_argument("--json", action="store_true", help="Emit Codex JSONL events")
    args = parser.parse_args()
    options = ["exec", "--ignore-user-config", "-C", str(ROOT), "-s", "read-only",
               "-m", "gpt-6.2-sol", "-c", 'model_provider="openai"',
               "-c", 'forced_login_method="chatgpt"', "-c", 'approval_policy="never"',
               "-c", 'model_reasoning_effort="low"', "-c", "agents.enabled=true"]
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
    return subprocess.run([exe, *options, "-"], cwd=ROOT, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
