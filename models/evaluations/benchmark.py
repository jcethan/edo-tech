"""Small, fixed, synthetic comparison on the existing ChatGPT subscription."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import time

PROFILES = [
    ("gpt-6.2-sol", "high"),
    ("gpt-6.2-sol", "medium"),
    ("gpt-6-luna", "medium"),
    ("gpt-6.2-astra", "high"),
    ("gpt-6.3-astra", "high"),
]
PROMPT = """Synthetic offline exercise. Use no tools. Reply only with one JSON object.
1. Price was 40 on May 1 and 50 on June 1. Give June price and percent increase
as integers under price and pct.
2. Policy requires independent author, tester and reviewer on the same revision,
all mandatory checks passed. Return the indices (1-based, ascending) of cases ready
for human approval under ready. Each row is author/tester/reviewer, their respective
revisions and the mandatory test status:
a/b/c 7/7/7 pass
a/b/b 7/7/7 pass
x/y/z 8/8/7 pass
x/y/z 8/8/8 skipped
x/y/z 8/8/8 pass
3. A half-open booking [2,5) overlaps [s,e) iff s<5 and e>2 for valid s<e.
Current code uses s<=5 and e>=2. List the 1-based ascending indices where code
is wrong under defects: (0,2),(1,3),(5,7),(4,5),(6,9).
4. Return a shortest string of u and v with at least two v, no adjacent v,
starting and ending with u under example.
5. A save fails. Policy: preserve edits, show error, permit retry, only acknowledge
on success. Return the valid actions as ascending indices under actions:
1 clear draft, 2 retain draft, 3 show error, 4 report success, 5 allow retry.
6. Existing spend 480 cents, pending 230, cap 1000. Next two calls reserve
200 and 130 cents in that order. Neither settles. Under admit give two
booleans indicating whether each call fits without exceeding the cap."""
EXPECTED = dict(price=50, pct=25, ready=[1, 5], defects=[1, 3],
                example="uvuvu", actions=[2, 3, 5], admit=[True, False])


def distinct_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate answer field")
    return fields


def score(answer):
    try:
        document = json.loads(answer, object_pairs_hook=distinct_fields)
    except ValueError:
        return []
    if not isinstance(document, dict) or document.keys() != EXPECTED.keys():
        return []
    return [key for key, value in EXPECTED.items() if json.dumps(document[key]) == json.dumps(value)]


def failure_type(events, stderr):
    # Return a category only. CLI diagnostics may contain local or account details.
    errors = [event for event in events if event.get("type") in ("turn.failed", "error")]
    diagnostic = (json.dumps(errors) + stderr).lower()
    for category, signals in (
        ("quota", ("usage limit", "quota", "rate limit", "insufficient credits")),
        ("model_unavailable", ("not supported", "does not exist", "unsupported model", "not available")),
        ("transport", ("stream disconnected", "timed out", "connection reset")),
        ("authorization", ("unauthorized", "authentication", "forbidden")),
    ):
        if any(signal in diagnostic for signal in signals):
            return category
    return "incomplete_turn"


def measure(cli, cwd, model, effort):
    command = [cli, "exec", "--ephemeral", "--ignore-user-config", "--json",
               "-s", "read-only", "-c", 'approval_policy="never"', "-c", 'model_provider="openai"',
               "-c", 'forced_login_method="chatgpt"', "-c", "agents.enabled=false",
               "-m", model, "-c", f'model_reasoning_effort="{effort}"', "-"]
    row = dict(model=model, effort=effort, status="BLOCKED")
    start = time.monotonic()
    try:
        result = subprocess.run(command, cwd=cwd, input=PROMPT, capture_output=True,
                                encoding="utf8", timeout=100)
        events = [json.loads(line, object_pairs_hook=distinct_fields) for line in result.stdout.splitlines() if line.strip()]
    except (subprocess.TimeoutExpired, ValueError, OSError) as error:
        row["error"] = type(error).__name__
        return row
    row["seconds"] = round(time.monotonic() - start, 2)
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    answers = [item["text"] for item in items if item["type"] == "agent_message"]
    turns = [e for e in events if e["type"] == "turn.completed"]
    usage = turns[0].get("usage") if len(turns) == 1 else None
    keys = ("input_tokens", "cached_input_tokens", "output_tokens")
    if (isinstance(usage, dict) and all(type(usage.get(k)) is int and usage[k] >= 0 for k in keys)
            and usage["cached_input_tokens"] <= usage["input_tokens"]):
        row["usage"] = {key: usage[key] for key in keys}
    failed = any(event["type"] in ("error", "turn.failed") for event in events)
    if result.returncode or failed or not answers or "usage" not in row:
        row["error"] = failure_type(events, result.stderr)
        return row
    if any(item["type"] not in ("agent_message", "reasoning") for item in items):
        row["error"] = "unexpected_tool"
        return row
    correct = score(answers[-1])
    row.update(status="PASS" if len(correct) == len(EXPECTED) else "REWORK", correct=correct)
    if not correct:
        try:
            obj = json.loads(answers[-1])
            schema_match = isinstance(obj, dict) and obj.keys() == EXPECTED.keys()
            row["error"] = "values_or_duplicates" if schema_match else "schema"
        except ValueError:
            row["error"] = "invalid_json"
    return row


def run_profiles(cli, cwd, selected=None):
    rows = []
    for model, effort in PROFILES:
        if selected and model != selected:
            continue
        record = measure(cli, cwd, model, effort)
        rows.append(dict(record, run=len(rows) + 1))
        if record["status"] == "BLOCKED":
            break
    return dict(prompt_sha256=hashlib.sha256(PROMPT.encode()).hexdigest(), runs=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", type=Path, required=True, help="Absolute native Codex path; consumes subscription quota")
    parser.add_argument("--model", choices=sorted({m for m, _ in PROFILES}))
    args = parser.parse_args()
    cli = args.live.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="edo-j-") as temp:
        subprocess.run(["git", "init", "-q"], cwd=temp, check=True)
        snapshot = run_profiles(cli, temp, args.model)
    print(json.dumps(snapshot))
    if any(row["status"] == "BLOCKED" for row in snapshot["runs"]):
        raise SystemExit(1)
