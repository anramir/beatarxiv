#!/usr/bin/env python3
"""Verify binary covering arrays of strength three with 21 columns."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

BASELINE = 19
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
    if type(doc) is not dict or set(doc) != {"rows"}:
        raise ValueError("expected a JSON object with rows")
    rows = doc["rows"]
    if type(rows) is not list or not 8 <= len(rows) <= 256:
        raise ValueError("expected 8 through 256 rows")
    if any(type(r) is not str or len(r) != 21 or not set(r) <= {"0", "1"} for r in rows):
        raise ValueError("each row needs exactly 21 binary digits")
    bits = [[ord(x) - 48 for x in r] for r in rows]
    for a, b, c in combinations(range(21), 3):
        covered = 0
        for r in bits:
            covered |= 1 << ((r[a] << 2) | (r[b] << 1) | r[c])
            if covered == 255:
                break
        if covered != 255:
            raise ValueError(f"at least one pattern is missing in columns {a}, {b}, {c}")
    return len(rows)


def self_test():
    baseline = load(BASELINE_FILE)
    if score(baseline) != BASELINE:
        raise ValueError("baseline score mismatch")
    rows = baseline["rows"]
    for bad in (rows[1:], [r[0]*2+r[2:] for r in rows], [rows[0][1:]]+rows[1:]):
        try:
            score({"rows": bad})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: 19 rows and three rejection controls")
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
