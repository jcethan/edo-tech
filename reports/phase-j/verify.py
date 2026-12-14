"""Offline tier, scoring and cost regressions. No model calls."""
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / name) for name in ("integrations/codex", "models/cost", "models/evaluations")]
import benchmark
import run_readonly
import usage


class RoutingTests(unittest.TestCase):
    def test_tiers(self):
        for tier, model, effort, delegate in (
            (None, "gpt-6.2-sol", "low", True),
            ("routine", "gpt-6.2-sol", "medium", False),
            ("complex", "gpt-6.2-sol", "high", True),
            ("critical", "gpt-6.2-astra", "high", True),
        ):
            args = ["run_readonly.py", "--codex", "fixture"]
            if tier:
                args.extend(["--tier", tier])
            with self.subTest(tier=tier), patch.object(sys, "argv", args), \
                    patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
                self.assertEqual(run_readonly.main(), 0)
                cmd = run.call_args.args[0]
                self.assertEqual(cmd[cmd.index("-m") + 1], model)
                self.assertIn(f'model_reasoning_effort="{effort}"', cmd)
                self.assertIn("agents.enabled=" + json.dumps(delegate), cmd)
                self.assertEqual(sum(".config_file=" in arg for arg in cmd), 6 if delegate else 0)
                for option in ('forced_login_method="chatgpt"', 'approval_policy="never"', "read-only"):
                    self.assertIn(option, cmd)

    def test_strict_score(self):
        answer = benchmark.EXPECTED
        self.assertEqual(len(benchmark.score(json.dumps(answer))), 7)
        self.assertEqual(benchmark.score("plain text"), [])
        self.assertEqual(benchmark.score(json.dumps(dict(answer, extra=1))), [])
        self.assertNotIn("admit", benchmark.score(json.dumps(dict(answer, admit=[1, 0]))))

    def test_snapshot(self):
        snapshot = json.loads(Path(__file__).with_name("samples.json").read_text(encoding="utf8"))
        self.assertEqual(hashlib.sha256(benchmark.PROMPT.encode()).hexdigest(), snapshot["prompt_sha256"])
        self.assertEqual(len(snapshot["runs"]), 10)
        for row in snapshot["runs"]:
            if row["status"] != "BLOCKED":
                self.assertGreater(usage.credits(row["model"], row["usage"]), 0)

    def test_cost_per_pass(self):
        row = dict(model="gpt-6.2-sol", effort="medium", status="PASS",
                   usage=dict(input_tokens=1000, cached_input_tokens=0, output_tokens=0))
        row.update(run=1, correct=list(benchmark.EXPECTED))
        report = usage.compare([row, dict(row, run=2, status="REWORK", correct=[])])["estimates"][0]
        self.assertEqual(Decimal(report["credits_per_pass"]), Decimal("0.1"))
        blocked = dict(row, run=2, status="BLOCKED", usage=None, correct=[], error="quota")
        self.assertIsNone(usage.compare([row, blocked])["estimates"][0]["credits_per_pass"])
        with self.assertRaises(ValueError):
            usage.unique_keys([("spent_usd", 100), ("spent_usd", 0)])

    def test_failed_stream(self):
        tokens = dict(input_tokens=1000, cached_input_tokens=0, output_tokens=100)
        answer = dict(type="item.completed", item=dict(type="agent_message", text=json.dumps(benchmark.EXPECTED)))
        done = dict(type="turn.completed", usage=tokens)
        for code, events in ((0, [answer, done, dict(type="error", message="quota")]),
                             (0, [dict(type="turn.failed"), answer, done]),
                             (1, [answer, done]), (0, [done]), (0, [answer, dict(type="turn.completed")])):
            with self.subTest(events=len(events), code=code):
                output = "\n".join(map(json.dumps, events))
                result = subprocess.CompletedProcess([], code, output, "")
                with patch.object(subprocess, "run", return_value=result):
                    row = benchmark.measure("fake", ROOT, "gpt-6.2-sol", "high")
                self.assertEqual(row["status"], "BLOCKED")
                self.assertEqual(row.get("usage"), tokens if done in events else None)

    def test_invalid_snapshot(self):
        path = Path(__file__).with_name("samples.json")
        for field, value in (("status", "PASS"), ("run", 1)):
            sample = json.loads(path.read_text(encoding="utf8"))
            sample["runs"][2][field] = value
            with self.assertRaises(ValueError):
                usage.compare(sample["runs"])

    def test_stop_on_failed_turn(self):
        with patch.object(benchmark, "measure", return_value={"status": "BLOCKED", "error": "quota"}) as call:
            self.assertEqual(len(benchmark.run_profiles("fake", ROOT)["runs"]), 1)
            call.assert_called_once()

    def test_cache(self):
        data = dict(input_tokens=1000, cached_input_tokens=400, output_tokens=100)
        line = json.dumps(dict(type="turn.completed", usage=data))
        report = usage.summarize("gpt-6.2-sol", [line])
        self.assertEqual(report["estimated_credits"], "0.056")
        for lines in ([], [line, line], [line, '{"type":"turn.failed"}'],
                      ['{"type":"turn.completed","usage":null}', line]):
            with self.assertRaises(ValueError):
                usage.summarize("gpt-6.2-sol", lines)
        with self.assertRaises(ValueError):
            usage.credits("gpt-6.2-sol", dict(data, cached_input_tokens=1001))

    def setUp(self):
        self.plan = json.loads(Path(__file__).with_name("scenario.json").read_text(encoding="utf8"))

    def test_estimate(self):
        result = usage.forecast(self.plan)
        self.assertEqual(result["additional_usd"], "17.28")
        self.assertEqual(result["status"], "WITHIN")
        self.assertFalse(result["paid_execution"])
        self.plan["spent_usd"] = 2
        self.plan["reserved_usd"] = 1
        self.assertEqual(usage.forecast(self.plan)["status"], "WARN")
        self.plan["requests"][0]["attempts"] += 60
        self.assertEqual(usage.forecast(self.plan)["status"], "STOP")

    def test_stop_exit(self):
        for limit in (0, None, -1, True):
            plan = dict(self.plan, limit_usd=limit)
            with patch.object(sys, "argv", ["usage.py", "--plan", "placeholder"]), \
                    patch.object(Path, "read_text", return_value=json.dumps(plan)), patch("builtins.print"):
                self.assertEqual(usage.main(), 1)

    def test_unknown_price_or_bound(self):
        for key, value in (("model", "unknown"), ("input_tokens", 64001),
                           ("attempts", 0), ("output_tokens", False)):
            plan = dict(self.plan, requests=[dict(self.plan["requests"][0], **{key: value})])
            with self.assertRaises((KeyError, ValueError)):
                usage.forecast(plan)


if __name__ == "__main__":
    unittest.main(verbosity=2)
