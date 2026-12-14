"""Offline cost analysis. No network, credentials or paid execution path."""
import argparse
import hashlib
from decimal import Decimal
import json
from pathlib import Path
import sys
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "evaluations"))
import benchmark

RATES = tomllib.loads(Path(__file__).with_name("rates.toml").read_text(encoding="utf8"))
MILLION = Decimal(1_000_000)


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def integer(value, upper=10**12):
    if type(value) is not int or not 0 <= value <= upper:
        raise ValueError("invalid token count or attempt count")
    return value


def credits(model, usage):
    normal, hit, output = map(Decimal, RATES["credits"][model])
    total = integer(usage["input_tokens"])
    cached = integer(usage["cached_input_tokens"], total)
    generated = integer(usage["output_tokens"])
    return ((total - cached) * normal + cached * hit + generated * output) / MILLION


def summarize(model, lines):
    """Accept the JSONL of ONE Codex parent run. Never retain the message content."""
    usage = None
    for line in lines:
        event = json.loads(line, object_pairs_hook=unique_keys)
        if event["type"] in ("turn.failed", "error"):
            raise ValueError("failed run")
        if event["type"] == "turn.completed":
            if usage is not None:
                raise ValueError("multiple runs")
            usage = event["usage"]
            if not isinstance(usage, dict):
                raise ValueError("missing usage")
    if not isinstance(usage, dict):
        raise ValueError("missing usage")
    cost = credits(model, usage)
    return dict(model=model, channel="codex_chatgpt", estimated_credits=str(cost),
                input_tokens=usage["input_tokens"], cached_input_tokens=usage["cached_input_tokens"],
                output_tokens=usage["output_tokens"])


def compare(rows):
    """Count all attempts with known usage, including answers requiring rework."""
    totals = {}
    for number, row in enumerate(rows, 1):
        if type(row["run"]) is not int or row["run"] != number:
            raise ValueError("invalid run number")
        fields = row.get("correct", [])
        if not isinstance(fields, list) or len(fields) != len(set(fields)) or not set(fields) <= benchmark.EXPECTED.keys():
            raise ValueError("invalid scoring fields")
        expected = "PASS" if len(fields) == len(benchmark.EXPECTED) else "REWORK"
        if row["status"] == "BLOCKED":
            if fields or not row.get("error"):
                raise ValueError("inconsistent blocked record")
        elif row["status"] != expected or (expected == "PASS" and row.get("error")):
            raise ValueError("inconsistent score")
        model = row["model"]
        if (model, row["effort"]) not in benchmark.PROFILES:
            raise ValueError("unknown profile")
        key = (model, row["effort"])
        stats = totals.setdefault(key, dict(attempts=0, passed=0, unknown=0, cost=Decimal(0)))
        stats["attempts"] += 1
        if row["status"] == "PASS":
            stats["passed"] += 1
        if row.get("usage") is None:
            stats["unknown"] += 1
        else:
            stats["cost"] += credits(model, row["usage"])
    if not totals:
        raise ValueError("no runs")
    result = []
    for (model, effort), stats in totals.items():
        per_pass = None
        if stats["passed"] and not stats["unknown"]:
            per_pass = str(stats["cost"] / stats["passed"])
        result.append(dict(model=model, effort=effort, attempts=stats["attempts"],
                           passed=stats["passed"], missing_usage=stats["unknown"],
                           known_credits=str(stats["cost"]), credits_per_pass=per_pass))
    return dict(channel="codex_chatgpt", estimates=result)


def money(value):
    if type(value) not in (int, Decimal):
        raise ValueError("expected a USD number")
    amount = Decimal(value)
    if not amount.is_finite() or not 0 <= amount <= 10**9 or amount.as_tuple().exponent < -9:
        raise ValueError("invalid amount")
    return amount


def forecast(plan):
    """One complete monthly snapshot. Scenarios have no authority to approve spend."""
    if plan["currency"] != "USD" or not isinstance(plan["requests"], list) or not plan["requests"]:
        raise ValueError("expected USD and requests")
    limit = money(plan["limit_usd"])
    current = money(plan["spent_usd"]) + money(plan["reserved_usd"])
    additional = Decimal(0)
    for request in plan["requests"]:
        _, _, output, planning_input = map(Decimal, RATES["usd"][request["model"]])
        incoming = integer(request["input_tokens"], 64000)
        generated = integer(request["output_tokens"], 16000)
        attempts = integer(request["attempts"], 1_000_000)
        if min(incoming, generated, attempts) == 0:
            raise ValueError("unknown bounds")
        additional += (incoming * planning_input + generated * output) * attempts / MILLION
    total = current + additional
    if total > limit:
        status = "STOP"
    elif total >= limit * Decimal("0.8"):
        status = "WARN"
    else:
        status = "WITHIN"
    return dict(status=status, paid_execution=False, projected_usd=str(total),
                additional_usd=str(additional), remaining_usd=str(limit - total))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--samples", type=Path, help="Compare benchmark runs from a JSON snapshot")
    group.add_argument("--plan", type=Path, help="Evaluate a USD scenario file")
    group.add_argument("--codex", choices=RATES["credits"], help="Read one Codex JSONL run from stdin")
    args = parser.parse_args()
    try:
        if args.plan or args.samples:
            data = (args.plan or args.samples).read_text(encoding="utf-8-sig")
            document = json.loads(data, parse_float=Decimal, object_pairs_hook=unique_keys)
            if args.samples and document["prompt_sha256"] != hashlib.sha256(benchmark.PROMPT.encode()).hexdigest():
                raise ValueError("benchmark changed")
            result = forecast(document) if args.plan else compare(document["runs"])
        else:
            result = summarize(args.codex, sys.stdin)
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError):
        result = dict(status="BLOCKED", reason="Invalid or incomplete input", paid_execution=False)
    print(json.dumps(result))
    return int(result.get("status") in ("STOP", "BLOCKED"))


if __name__ == "__main__":
    sys.exit(main())
