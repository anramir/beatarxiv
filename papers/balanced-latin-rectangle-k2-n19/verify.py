#!/usr/bin/env python3
"""Verify the scaled spatial imbalance of a 2 by 19 Latin rectangle."""
import argparse
import json
from pathlib import Path
import sys

BASELINE = 2168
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
    if type(doc) is not dict or set(doc) != {"permutation"}:
        raise ValueError("expected a JSON object with permutation")
    p = doc["permutation"]
    if (type(p) is not list or len(p) != 19
            or any(type(x) is not int or not 1 <= x <= 19 for x in p)
            or len(set(p)) != 19):
        raise ValueError("expected a permutation of the exact integers 1 through 19")
    if any(i == x for i,x in enumerate(p,1)):
        raise ValueError("a column repeats its symbol")
    return sum(abs(3*(j-i+abs(p[i]-p[j]))-40)
               for i in range(19) for j in range(i+1,19))


def self_test():
    baseline = load(BASELINE_FILE)
    if score(baseline) != BASELINE:
        raise ValueError("baseline score mismatch")
    p = baseline["permutation"]
    for bad in (p[:-1]+[p[0]], list(range(1,20)), p[:-1]+[True]):
        try:
            score({"permutation": bad})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: scaled imbalance 2168 and three rejection controls")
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
            raise ValueError(f"valid witness scores {value}; need at most {BASELINE - 2}")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
