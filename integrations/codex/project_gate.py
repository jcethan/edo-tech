"""Offline project preflight and evidence checks for the Edo read-only launcher."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tomllib
import unicodedata


class GateError(Exception):
    def __init__(self, status, reason):
        super().__init__(reason)
        self.status = status


def present(value):
    # Ignore whitespace, formatting controls and isolated combining marks.
    return isinstance(value, str) and any(unicodedata.category(c)[0] in "LNPS" for c in value)


def registration(root, project_id):
    directory = root / "projects"
    path = directory / f"{project_id}.toml"
    if path.resolve(strict=True).parent != directory.resolve():
        raise GateError("BLOCKED", "Registration must be inside projects/")
    with path.open("rb") as stream:
        project = tomllib.load(stream)
    for field in ("id", "display_name", "task", "phase", "authorization", "baseline", "repository"):
        if not present(project.get(field)):
            raise GateError("BLOCKED", f"Missing registration field: {field}")
    if project["id"] != project_id or project.get("manager") != "edo-project-manager":
        raise GateError("BLOCKED", "Registration ID or manager mismatch")
    if not Path(project["repository"]).is_absolute():
        raise GateError("BLOCKED", "Expected an absolute repository path")
    return project


def verify_checkout(project):
    checkout = Path(project["repository"]).resolve(strict=True)

    def git(*args):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(checkout), *args],
            stderr=subprocess.PIPE, encoding="utf-8",
        ).rstrip("\r\n")

    if Path(git("rev-parse", "--show-toplevel")).resolve() != checkout:
        raise GateError("BLOCKED", "Registered directory is not the Git root")
    head = git("rev-parse", "--verify", "HEAD")
    if head != project["baseline"]:
        raise GateError("BLOCKED", f"HEAD differs from registered baseline: {head}")
    if git("status", "--porcelain=v1", "--untracked-files=all", "--ignore-submodules=none"):
        raise GateError("BLOCKED", "Uncommitted project changes detected")
    return checkout


def evidence(directory, filename):
    path = directory / filename
    if path.resolve(strict=True).parent != directory or not path.is_file() or path.is_symlink():
        raise GateError("BLOCKED", "Expected a regular evidence file in the handoff directory")
    data = path.read_bytes()
    if not present(data.decode("utf-8-sig")):
        raise GateError("REWORK", f"Empty evidence: {filename}")
    return data, hashlib.sha256(data).hexdigest()


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise GateError("BLOCKED", "Duplicate JSON field")
        result[key] = value
    return result


def verify_handoff(project, directory):
    required = project.get("required_checks")
    if not isinstance(required, list) or not required:
        raise GateError("BLOCKED", "Register required_checks before handoff")
    for name in required:
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", name):
            raise GateError("BLOCKED", "Invalid check name")
    if len(set(required)) != len(required):
        raise GateError("BLOCKED", "Register distinct required_checks before handoff")

    directory = directory.resolve(strict=True)
    binding = dict(project=project["id"], task=project["task"], revision=project["baseline"])
    actors = set()

    def report(name):
        data, digest = evidence(directory, name + ".json")
        record = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_fields)
        if not isinstance(record, dict) or any(record.get(k) != v for k, v in binding.items()):
            raise GateError("REWORK", f"Project, task or revision mismatch: {name}")
        actor = record.get("actor")
        if not isinstance(actor, str) or not re.fullmatch(r"[A-Za-z0-9_/@.:-]+", actor.strip()):
            raise GateError("REVIEWING", f"Expected a stable account or session ID: {name}")
        identity = actor.strip().casefold()
        if identity in actors or not any(c.isalnum() for c in identity):
            raise GateError("REVIEWING", f"Missing or reused identity: {name}")
        actors.add(identity)
        return record, digest

    delivery, delivery_hash = report("delivery")
    if not present(delivery.get("summary")):
        raise GateError("REWORK", "Missing delivery summary")
    test, test_hash = report("test")
    if test.get("delivery_sha256") != delivery_hash:
        raise GateError("REWORK", "Test does not reference this delivery")
    checks = test.get("checks")
    if not isinstance(checks, dict) or set(checks) != set(required):
        raise GateError("REWORK", "Test list differs from the registered checks")
    for name in required:
        result = checks[name]
        if (not isinstance(result, dict) or not present(result.get("command"))
                or result.get("status") != "PASS" or type(result.get("exit_code")) is not int
                or result["exit_code"] != 0):
            raise GateError("REWORK", f"Missing or unsuccessful test: {name}")
        _, digest = evidence(directory, name + ".txt")
        if result.get("sha256") != digest:
            raise GateError("REWORK", f"Changed test output: {name}")
    review, review_hash = report("review")
    if review.get("test_sha256") != test_hash:
        raise GateError("REWORK", "Review does not reference this test report")
    if review.get("blockers") != [] or review.get("decision") == "REWORK":
        raise GateError("REWORK", "Resolve review findings and repeat verification")
    if review.get("decision") != "PASS" or not present(review.get("summary")):
        raise GateError("REVIEWING", "Independent review pending")
    return dict(binding, status="APPROVAL", review_sha256=review_hash)
