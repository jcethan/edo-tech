"""Offline checks of the real Edo CLI against an isolated company and disposable Git project."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stderr
from io import StringIO

ROOT = Path(__file__).resolve().parents[2]


sys.path.insert(0, str(ROOT / "integrations/codex"))
import run_readonly


class GateTest(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory(prefix="edo-phase-i-")
        self.addCleanup(workspace.cleanup)
        base = Path(workspace.name).resolve()
        self.repo = base / "project"
        self.repo.mkdir()
        self.bundle = base / "evidence"
        self.bundle.mkdir()
        self.company = base / "company"
        for name in ("integrations/codex", ".codex/agents", "policies", "skills/management"):
            shutil.copytree(ROOT / name, self.company / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("AGENTS.md", "COMPANY.md", ".codex/config.toml"):
            shutil.copyfile(ROOT / name, self.company / name)
        (self.company / "projects").mkdir()
        self.git("init", "-q")
        (self.repo / "sample.txt").write_text("12 - 9", encoding="utf8")
        self.git("add", "sample.txt")
        self.git("commit", "-qm", "sample")
        self.revision = self.git("rev-parse", "HEAD")
        self.project = dict(id="inventory", repository=str(self.repo), baseline=self.revision,
                            manager="edo-project-manager", task="I-001", phase="I",
                            display_name="Inventory", authorization="Inspect sample only",
                            required_checks=["arithmetic"])
        self.register()
        self.common = dict(project="inventory", task="I-001", revision=self.revision)
        self.delivery = dict(self.common, actor="dev", summary="Synthetic arithmetic")
        calculate = ("from pathlib import Path; "
                     "a, b = Path('sample.txt').read_text().split(' - '); print(int(a) - int(b))")
        command = [sys.executable, "-c", calculate]
        result = subprocess.run(command, cwd=self.repo, capture_output=True, check=True)
        self.assertEqual(result.stdout.strip(), b"3")
        (self.bundle / "arithmetic.txt").write_bytes(result.stdout)
        self.check = dict(command=subprocess.list2cmdline(command), exit_code=result.returncode,
                          status="PASS", sha256=hashlib.sha256(result.stdout).hexdigest())
        self.test_record = dict(self.common, actor="qa", checks={"arithmetic": self.check})
        self.review = dict(self.common, actor="review", decision="PASS", blockers=[], summary="Checked 3")
        self.seal()

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=fixture", "-c",
                                        "user.email=i@example.invalid", "-c", "commit.gpgsign=false",
                                        *args], cwd=self.repo, encoding="utf8").strip()

    def register(self):
        path = self.company / "projects/inventory.toml"
        path.write_text("".join(f"{k} = {json.dumps(v)}\n" for k, v in self.project.items()), encoding="utf8")

    def write_record(self, name, record):
        data = json.dumps(record).encode()
        (self.bundle / name).write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    def seal(self):
        self.test_record["delivery_sha256"] = self.write_record("delivery.json", self.delivery)
        self.review["test_sha256"] = self.write_record("test.json", self.test_record)
        self.write_record("review.json", self.review)

    def invoke(self, *args):
        return subprocess.run([sys.executable, "-B", "integrations/codex/run_readonly.py",
                               "--project", "inventory", *args], cwd=self.company,
                              capture_output=True, encoding="utf8", timeout=20)

    def expect(self, status):
        result = self.invoke("--handoff", str(self.bundle))
        self.assertEqual(result.returncode == 0, status == "APPROVAL", result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], status)

    def test_clean_and_repaired(self):
        self.assertEqual(len(self.invoke("--list").stdout.splitlines()), 6)
        self.expect("APPROVAL")
        self.check["exit_code"] = 1
        self.seal()
        self.expect("REWORK")
        self.check["exit_code"] = 0
        self.seal()
        self.expect("APPROVAL")

    def test_dirty_and_drift_block_launch(self):
        sample = self.repo / "sample.txt"
        sample.write_text("changed", encoding="utf8")
        self.assertNotEqual(self.invoke("--list").returncode, 0)
        self.expect("BLOCKED")
        self.git("add", "sample.txt")
        self.expect("BLOCKED")
        self.git("commit", "-qm", "new")
        self.assertNotEqual(self.invoke("--list").returncode, 0)
        self.expect("BLOCKED")
        self.project["baseline"] = self.git("rev-parse", "HEAD")
        self.register()
        self.expect("REWORK")

    def simulate_session(self, change):
        original_run = subprocess.run

        def fake_session(command, **kwargs):
            if command[0] == "git":
                return original_run(command, **kwargs)
            self.assertEqual(command[0], "fixture-codex")
            self.assertEqual(command[command.index("-s") + 1], "read-only")
            self.assertIn('approval_policy="never"', command)
            self.assertEqual(kwargs["cwd"], self.repo)
            self.assertIn(self.revision, " ".join(command))
            change()
            return subprocess.CompletedProcess(command, 0)

        args = ["launcher", "--project", "inventory", "--codex", "fixture-codex"]
        errors = StringIO()
        with patch.object(run_readonly, "ROOT", self.company), patch.object(sys, "argv", args), \
                patch.object(subprocess, "run", fake_session), redirect_stderr(errors):
            result = run_readonly.main()
        if result:
            self.assertEqual(json.loads(errors.getvalue())["status"], "BLOCKED")
        return result

    def test_session_boundaries(self):
        def change_scope():
            self.project["authorization"] = "Scope changed"
            self.register()

        self.assertEqual(self.simulate_session(lambda: None), 0)
        self.assertEqual(self.simulate_session(change_scope), 1)

    def test_session_checkout_changes(self):
        self.assertEqual(self.simulate_session(lambda: (self.repo / "new.txt").touch()), 1)
        (self.repo / "new.txt").unlink()
        self.assertEqual(self.simulate_session(lambda: self.git("commit", "--allow-empty", "-qm", "new")), 1)

    def test_untracked(self):
        (self.repo / "new.txt").touch()
        self.expect("BLOCKED")

    def test_invalid_registration(self):
        for key, value in (("manager", "edo-developer"), ("baseline", ""), ("id", "other"),
                           ("authorization", " "), ("repository", str(self.repo / ".git"))):
            with self.subTest(key=key):
                old = self.project[key]
                self.project[key] = value
                self.register()
                self.expect("BLOCKED")
                self.project[key] = old

    def test_binding(self):
        for record in (self.delivery, self.test_record, self.review):
            for key in ("revision", "project", "task"):
                with self.subTest(field=key, actor=record["actor"]):
                    record[key] = "old"
                    self.seal()
                    self.expect("REWORK")
                    record[key] = self.common[key]

    def test_identity(self):
        for record, actor in ((self.test_record, ""), (self.test_record, " DEV "),
                              (self.review, "dev"), (self.review, "QA")):
            old = record["actor"]
            record["actor"] = actor
            self.seal()
            self.expect("REVIEWING")
            record["actor"] = old
        del self.test_record["actor"]
        self.seal()
        self.expect("REVIEWING")

    def test_invisible_or_equivalent_actor(self):
        for developer, tester in (("dev", "\u200b"), ("dev", "dev\u200b"),
                                  ("D\u00e9v", "De\u0301v"), ("dev", "\uff44ev")):
            with self.subTest(tester=tester):
                self.delivery["actor"] = developer
                self.test_record["actor"] = tester
                self.seal()
                self.expect("REVIEWING")

    def test_invisible_output(self):
        for output in ("\ufeff", "\ufeff\r\n", "\u3000", "\u200b"):
            with self.subTest(output=output):
                data = output.encode()
                (self.bundle / "arithmetic.txt").write_bytes(data)
                self.check["sha256"] = hashlib.sha256(data).hexdigest()
                self.seal()
                self.expect("REWORK")

    def test_required_checks(self):
        self.project["required_checks"].append("missing")
        self.register()
        self.expect("REWORK")
        del self.project["required_checks"]
        self.register()
        self.expect("BLOCKED")

    def test_incomplete_results(self):
        for key, value in (("status", "SKIP"), ("exit_code", False), ("command", "")):
            old = self.check[key]
            self.check[key] = value
            self.seal()
            self.expect("REWORK")
            self.check[key] = old

    def test_missing_or_modified_evidence(self):
        path = self.bundle / "arithmetic.txt"
        path.write_bytes(b"changed")
        self.expect("REWORK")
        path.write_bytes(b" ")
        self.check["sha256"] = hashlib.sha256(b" ").hexdigest()
        self.seal()
        self.expect("REWORK")
        path.unlink()
        self.expect("BLOCKED")

    def test_stale_reports(self):
        self.delivery["summary"] = "new"
        self.write_record("delivery.json", self.delivery)
        self.expect("REWORK")
        self.seal()
        self.test_record["actor"] = "other"
        self.write_record("test.json", self.test_record)
        self.expect("REWORK")

    def test_review(self):
        self.review["blockers"] = ["open"]
        self.seal()
        self.expect("REWORK")
        self.review.update(blockers=[], decision="pending")
        self.seal()
        self.expect("REVIEWING")

    def test_unreadable_record(self):
        (self.bundle / "test.json").write_text("invalid", encoding="utf8")
        self.expect("BLOCKED")
        self.seal()
        (self.bundle / "review.json").unlink()
        self.expect("BLOCKED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
