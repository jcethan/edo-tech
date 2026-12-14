"""Offline end-to-end rehearsal. All generated Git projects are disposable."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "templates/fullstack"
sys.path[:0] = [str(SOURCE), str(ROOT / "integrations/codex")]
import init_project
import project_gate


def run(*args, cwd=ROOT, success=True, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, encoding="utf-8", errors="replace",
                            capture_output=True, timeout=40)
    if (result.returncode == 0) != success:
        raise AssertionError(result.stdout + result.stderr)
    return result.stdout


class StarterTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="edo-k-")
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()

    def generate(self, name, profile, create=True, success=True, env=None):
        args = [sys.executable, "-B", str(SOURCE / "init_project.py"), "--parent", str(self.base),
                "--profile", profile, "--id", name]
        if create:
            args.append("--create")
        output = run(*args, success=success, env=env)
        if success:
            return json.loads(output)

    def test_preview_and_rejections(self):
        preview = self.generate("demo", "web", create=False)
        self.assertFalse(preview["created"])
        self.assertEqual(list(self.base.iterdir()), [])
        for name in ("../demo", "con", "COM1", "two words", "a/b", "."):
            self.generate(name, "web", success=False)
        self.generate("demo", "other", success=False)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_ui_contrast(self):
        colors = json.loads((SOURCE / "common/tokens.json").read_text(encoding="utf8"))["color"]

        def luminance(color):
            values = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in values]
            return sum(a * b for a, b in zip(linear, (0.2126, 0.7152, 0.0722)))

        background = luminance(colors["surface"])
        for role in ("text", "muted", "danger", "accent", "focus"):
            light, dark = sorted([background, luminance(colors[role])], reverse=True)
            self.assertGreaterEqual((light + 0.05) / (dark + 0.05), 3 if role == "focus" else 4.5, role)

    def test_existing_destination(self):
        target = self.base / "demo"
        target.mkdir()
        self.generate("demo", "web", success=False)
        marker = target / "keep"
        marker.write_bytes(b"original")
        self.generate("demo", "saas", success=False)
        self.assertEqual(list(target.iterdir()), [marker])
        self.assertEqual(marker.read_bytes(), b"original")

    def test_nested_project(self):
        run("git", "init", "-q", cwd=self.base)
        self.generate("nested", "ai", success=False)
        self.assertFalse((self.base / "nested").exists())

    def test_interrupted_creation(self):
        with patch.object(subprocess, "run", side_effect=OSError("git unavailable")):
            with self.assertRaises(OSError):
                init_project.create(self.base / "demo", {"src/example.py": "sample"})
        self.assertEqual(list(self.base.iterdir()), [])

    def test_inherited_git_directory(self):
        redirected = self.base / "unrelated.git"
        self.generate("isolated", "web", env=dict(os.environ, GIT_DIR=str(redirected)))
        self.assertFalse(redirected.exists())
        self.assertTrue((self.base / "isolated/.git").is_dir())

    def test_missing_git_root(self):
        with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0)):
            with self.assertRaises(ValueError):
                init_project.create(self.base / "demo", {"src/example.py": "sample"})
        self.assertEqual(list(self.base.iterdir()), [])

    def check_profile(self, profile, expected):
        name = "sample-" + profile
        info = self.generate(name, profile)
        project = self.base / name
        self.assertTrue(info["created"])
        self.assertEqual(project, Path(info["destination"]))
        self.assertEqual(project, Path(run("git", "rev-parse", "--show-toplevel", cwd=project).strip()).resolve())
        for asset in info["files"]:
            path = project / asset
            self.assertTrue(path.is_file(), asset)
            if path.suffix == ".md":
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf8")):
                    self.assertTrue((path.parent / link).is_file(), link)
            if path.suffix == ".json":
                json.loads(path.read_text(encoding="utf8"))
        run("git", "add", ".", cwd=project)
        run("git", "-c", "user.name=K rehearsal", "-c", "user.email=k@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "Synthetic K starter", cwd=project)
        head = run("git", "rev-parse", "HEAD", cwd=project).strip()
        if profile in ("ai", "automation"):
            args = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]
        else:
            args = ["node", "--test", "--test-reporter=tap", "tests/starter.test.mjs"]
        result = subprocess.run(args, cwd=project, capture_output=True, timeout=40)
        output = (result.stdout + result.stderr).decode("utf8", errors="replace")
        self.assertEqual(result.returncode, 0, output)
        if args[0] == "node":
            self.assertIn(f"# pass {expected}", output)
        else:
            self.assertIn(f"Ran {expected} tests", output)
        self.assertEqual(run("git", "status", "--porcelain", cwd=project), "")
        self.assertIn("starter", info["required_checks"])
        self.assertIn("release", info["required_checks"])
        registration = dict(id=name, repository=str(project), baseline=head,
                            task="K-001", required_checks=info["required_checks"])
        self.assertEqual(project_gate.verify_checkout(registration), project)
        evidence = self.base / "evidence"
        evidence.mkdir()
        common = dict(project=name, task="K-001", revision=head)
        delivery = json.dumps(dict(common, actor="fixture-dev", summary="sample")).encode()
        (evidence / "delivery.json").write_bytes(delivery)
        (evidence / "starter.txt").write_bytes(output.encode())
        check = dict(command=subprocess.list2cmdline(args), status="PASS", exit_code=0,
                     sha256=hashlib.sha256(output.encode()).hexdigest())
        test = dict(common, actor="fixture-qa", delivery_sha256=hashlib.sha256(delivery).hexdigest(),
                    checks={"starter": check})
        (evidence / "test.json").write_text(json.dumps(test), encoding="utf8")
        with self.assertRaisesRegex(project_gate.GateError, "Test list differs") as caught:
            project_gate.verify_handoff(registration, evidence)
        self.assertEqual(caught.exception.status, "REWORK")

    def test_web(self):
        self.check_profile("web", 4)

    def test_saas(self):
        self.check_profile("saas", 4)

    def test_desktop(self):
        self.check_profile("desktop", 2)

    def test_mobile(self):
        self.check_profile("mobile", 3)

    def test_ai(self):
        self.check_profile("ai", 3)

    def test_automation(self):
        self.check_profile("automation", 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
