"""Preview or create one standalone Edo project without installing dependencies."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

HERE = Path(__file__).resolve().parent
PROFILES = tomllib.loads((HERE / "profiles.toml").read_text(encoding="utf8"))
DOCS = ("project/PROJECT-CHARTER.md", "product/PRD.md", "engineering/TECHNICAL-DESIGN.md",
        "task/TASK.md", "testing/TEST-REPORT.md", "engineering/REVIEW-REPORT.md", "task/HANDOFF.md")


def destination(parent, name):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", name) or re.fullmatch(
        r"con|prn|aux|nul|com[0-9]|lpt[0-9]", name
    ):
        raise ValueError("Use a non-reserved lowercase ID of 1–48 letters, digits or hyphens")
    parent = parent.resolve(strict=True)
    if not parent.is_dir() or any((p / ".git").exists() for p in (parent, *parent.parents)):
        raise ValueError("Choose an existing parent outside a Git checkout")
    target = parent / name
    if os.path.lexists(target):
        raise FileExistsError(f"Destination already exists: {target}")
    return target


def render(name, profile):
    spec = PROFILES[profile]
    sample = spec["sample"]
    use_python = sample in ("ai", "automation")
    command = "python -B -m unittest discover -s tests -v" if use_python else "node --test tests/starter.test.mjs"
    fields = dict(name=name, profile=profile, stack=spec["stack"], boundary=spec["boundary"],
                  acceptance=spec["acceptance"], command=command,
                  checks=json.dumps(spec["checks"]))
    files = {}
    for source, target in (("README.md.in", "README.md"), ("AGENTS.md.in", "AGENTS.md"),
                           ("architecture.md.in", "docs/architecture.md"), ("ignore.in", ".gitignore")):
        files[target] = (HERE / "common" / source).read_text(encoding="utf8").format(**fields)
    for relative in DOCS:
        data = (HERE.parent / relative).read_text(encoding="utf8")
        if relative == "task/HANDOFF.md":
            data = data.replace("[F-1.0 复核方法](../../governance/rule-changes/F-1.0.md)",
                                "Edo F-1.0 复核方法和 I-1.0 交付检查")
        files["docs/" + Path(relative).name] = data
    if not use_python:
        files["docs/ui.md"] = (HERE / "common/ui.md").read_text(encoding="utf8")
        files["ui/tokens.json"] = (HERE / "common/tokens.json").read_text(encoding="utf8")
    folder = HERE / "samples" / sample
    if use_python:
        sources = ["src/starter.py", "tests/test_starter.py"]
    else:
        sources = ["src/starter.mjs", "tests/starter.test.mjs"]
    if sample == "http":
        sources.append("contracts/openapi.json")
    for path in sources:
        files[path] = (folder / path).read_text(encoding="utf8")
    return files


def create(target, files):
    # Publish only a fully materialized tree, with its own local Git root.
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".edo-init-") as temp:
        staging = Path(temp) / "checkout"
        for name, text in files.items():
            path = staging / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf8", newline="\n")
        # Keep machine policy, but never inherit another worktree's storage paths.
        redirects = {"GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                     "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE"}
        env = {k: v for k, v in os.environ.items() if k.upper() not in redirects}
        subprocess.run(["git", "init", "--template=", "-q", "-b", "main"],
                       cwd=staging, env=env, check=True)
        metadata = staging / ".git"
        if not metadata.is_dir() or metadata.is_symlink():
            raise ValueError("Local Git metadata missing")
        actual = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], cwd=staging,
                                         env=env, encoding="utf8").rstrip("\r\n")
        if Path(actual).resolve() != staging.resolve():
            raise ValueError("Unexpected Git root")
        if os.path.lexists(target):
            raise FileExistsError(f"Destination already exists: {target}")
        staging.rename(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--profile", choices=PROFILES, required=True)
    parser.add_argument("--create", action="store_true", help="Create the previewed project locally")
    args = parser.parse_args()
    try:
        target = destination(args.parent, args.id)
        files = render(args.id, args.profile)
        if args.create:
            create(target, files)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(json.dumps(dict(created=args.create, destination=str(target), profile=args.profile,
                          files=sorted(files), required_checks=PROFILES[args.profile]["checks"])))


if __name__ == "__main__":
    main()
