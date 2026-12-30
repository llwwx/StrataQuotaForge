"""Allocate an exact sample budget while respecting per-class bounds."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "StrataQuotaForge"
TAGLINE = "Allocate an exact sample budget while respecting per-class bounds."


def _targets(data, items):
    if "target_weights" not in data:
        return {k: values[0] for k, values in items.items()}
    weights = data["target_weights"]
    if not isinstance(weights, dict) or weights.keys() != items.keys():
        raise ValueError("target_weights must cover exactly the declared stratum IDs")
    return {k: integer(weights[k], 1, 10**9) for k in sorted(weights)}


def analyze(data, base_dir):
    rr = rows(data, "strata")
    budget = integer(data["budget"], 0, 100000)
    items = {}
    for r in rr:
        k = r["id"]
        n = integer(r["available"], 0, 10**9)
        lo = integer(r.get("min", 0), 0, n)
        hi = integer(r.get("max", n), lo, n)
        if not isinstance(k, str) or not k or k in items:
            raise ValueError("invalid or duplicate stratum")
        items[k] = (n, lo, hi)
    if not items:
        raise ValueError("need strata")
    minimum = sum(lo for _, lo, _ in items.values())
    maximum = sum(hi for _, _, hi in items.values())
    targets = _targets(data, items)
    total = sum(targets.values())
    if not minimum <= budget <= maximum:
        return report(
            False,
            {"budget": budget, "minimum_feasible": minimum, "maximum_feasible": maximum},
            {"reason": "budget outside feasible bounds"},
        )
    quotas = {k: lo for k, (_, lo, _) in items.items()}
    # Compare exact integer proportional deficits; heap enforces deterministic lexical ties.
    import heapq

    heap = [
        (-(budget * targets[k] - quotas[k] * total), k)
        for k, (_, _, hi) in items.items()
        if quotas[k] < hi
    ]
    heapq.heapify(heap)
    for _ in range(budget - minimum):
        _, k = heapq.heappop(heap)
        _, _, hi = items[k]
        quotas[k] += 1
        if quotas[k] < hi:
            heapq.heappush(heap, (-(budget * targets[k] - quotas[k] * total), k))
    result = report(
        True,
        {"budget": budget, "allocated": sum(quotas.values()), "strata": len(items)},
        {
            "quotas": {k: quotas[k] for k in sorted(quotas)},
            "available": {k: v[0] for k, v in sorted(items.items())},
        },
    )
    if "target_weights" in data:
        result["details"]["target_weights"] = targets
        result["summary"]["at_upper_bound"] = sum(quotas[k] == items[k][2] for k in items)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
