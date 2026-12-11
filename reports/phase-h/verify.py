"""Rehearse onboarding with a temporary standalone Git repository and company assets."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]
LAUNCHER = ROOT / "integrations/codex/run_readonly.py"


def run(*args, cwd=ROOT, **kwargs):
    return subprocess.run(args, cwd=cwd, check=True, encoding="utf-8",
                          capture_output=True, **kwargs).stdout.strip()


def verify(project, cli):
    run("git", "init", "-q", cwd=project)
    sample = "item,expected,counted\nclip,12,9\n"
    (project / "inventory.csv").write_text(sample, encoding="utf-8")
    run("git", "add", "inventory.csv", cwd=project)
    run("git", "-c", "user.name=Edo rehearsal", "-c", "user.email=h@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic inventory", cwd=project)
    revision = run("git", "rev-parse", "HEAD", cwd=project)
    for source in (ROOT / "skills").glob("*/*/SKILL.md"):
        assert source.read_bytes() == (ROOT / ".agents/skills" / source.parent.name / source.name).read_bytes()
    assert len(list((ROOT / "skills").glob("*/*/SKILL.md"))) == 6
    with tempfile.NamedTemporaryFile(dir=ROOT / "projects", prefix="inventory-h-",
                                     suffix=".toml", delete=False) as entry:
        registry = Path(entry.name)
    try:
        fields = dict(id=registry.stem, display_name="Inventory rehearsal", phase="H",
                      task="INV-H-001", repository=str(project), manager="edo-project-manager",
                      authorization="Read inventory.csv and report the shortage. No edits.", baseline=revision)
        registry.write_text("".join(f"{key} = {json.dumps(value)}\n" for key, value in fields.items()),
                            encoding="utf-8")
        launch = [sys.executable, "-B", str(LAUNCHER), "--project", registry.stem]
        roles = run(*launch, "--list").splitlines()
        expected = {tomllib.loads(path.read_text(encoding="utf-8"))["name"]
                    for path in (ROOT / ".codex/agents").glob("*.toml")}
        assert len(roles) == 6 and {line.split()[0] for line in roles} == expected
        assert tomllib.loads(registry.read_text())["baseline"] == revision
        print("Offline: independent Git root, six roles and six Skill pairs verified.", flush=True)
        print(run("node", str(ROOT / "reports/phase-h/check-governance.mjs"), revision, cwd=project))
        if cli:
            prompt = ("The coordinator supplies the approved synthetic inventory.csv below. "
                      "Use it directly without any tool calls. Return exactly one line with "
                      "your assigned task ID, item, and shortage separated by spaces.\n"
                      + (project / "inventory.csv").read_text(encoding="utf-8"))
            events = run(*launch, "--codex", cli, "--json", input=prompt, timeout=180)
            messages = [event["item"]["text"] for line in events.splitlines()
                        if (event := json.loads(line)).get("type") == "item.completed"
                        and event["item"].get("type") == "agent_message"]
            answer = messages[-1].strip() if messages else ""
            if answer.strip() != "INV-H-001 clip 3":
                raise ValueError(f"Unexpected final manager response: {answer[:300]!r}")
            print("Live read-only manager:", answer)
        assert not run("git", "status", "--porcelain", cwd=project)
        print("Fixture SHA256:", hashlib.sha256(sample.encode()).hexdigest())
    finally:
        registry.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex", help="Optional live run using the existing Codex subscription")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="edo-h-inventory-") as directory:
        verify(Path(directory).resolve(), args.codex)
