#!/usr/bin/env python3
"""Verify eleven positive integers with all subset sums distinct."""
import argparse
import json
from pathlib import Path
import sys

N = 11
BASELINE = 594
MAX_VALUE = 10**9
MAX_BYTES = 16_384
BASELINE_FILE = Path(__file__).resolve().parent / "data" / "baseline.json"


def unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def load(path):
    if not path.is_file():
        raise ValueError("expected a regular file")
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("candidate exceeds byte limit")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_members,
                      parse_constant=reject_constant)


def score(doc):
    if type(doc) is not dict or set(doc) != {"values"}:
        raise ValueError("expected a JSON object with values")
    values = doc["values"]
    if (type(values) is not list or len(values) != N
            or any(type(x) is not int or not 1 <= x <= MAX_VALUE for x in values)):
        raise ValueError("expected eleven positive integers at most 10^9")
    sums = {0}
    for x in values:
        new = {s + x for s in sums}
        if sums & new:
            raise ValueError("two distinct subsets have the same sum")
        sums.update(new)
    return max(values)


def self_test():
    baseline = load(BASELINE_FILE)
    if score(baseline) != BASELINE or score({"values": baseline["values"][::-1]}) != BASELINE:
        raise ValueError("baseline did not verify in both tested orders")
    for bad in (list(range(1, 12)), [0]*11, [True]*11, [1]*10, [1]*11):
        try:
            score({"values": bad})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: Conway–Guy baseline 594 and five rejection controls")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    if not args.self_test and args.candidate is None:
        parser.error("provide a candidate or --self-test")
    try:
        if args.self_test:
            return self_test()
        value = score(load(args.candidate))
        if args.require_improvement and value >= BASELINE:
            raise ValueError(f"valid witness scores {value}; need at most {BASELINE - 1}")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
