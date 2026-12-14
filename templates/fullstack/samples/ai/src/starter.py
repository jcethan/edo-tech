"""Only accept the declared classification. All other outputs need review."""
import json


def unique_keys(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate key")
    return result


def classify(text, generate):
    if not isinstance(text, str) or not text.strip():
        return "review"
    try:
        result = json.loads(generate(text), object_pairs_hook=unique_keys)
    except (ValueError, TypeError, TimeoutError, ConnectionError, RecursionError):
        return "review"
    if isinstance(result, dict) and set(result) == {"label"} and result["label"] in ("bug", "feature"):
        return result["label"]
    return "review"
