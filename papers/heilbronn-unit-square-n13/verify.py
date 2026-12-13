#!/usr/bin/env python3
"""Verify exact grid-coordinate triangle areas in the unit square."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

SCALE = 10**15
BASELINE = 27019916669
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
    if type(doc) is not dict or set(doc) != {"points"}:
        raise ValueError("expected a JSON object with points")
    points = doc["points"]
    if type(points) is not list or len(points) != 13:
        raise ValueError("expected 13 point pairs")
    if any(type(p) is not list or len(p) != 2
           or any(type(x) is not int or not 0 <= x <= SCALE for x in p)
           for p in points):
        raise ValueError("each point needs two exact grid coordinates in range")
    if len(set(map(tuple, points))) != 13:
        raise ValueError("points must be distinct")
    numerator = min(abs((bx-ax)*(cy-ay)-(by-ay)*(cx-ax))
                    for (ax,ay),(bx,by),(cx,cy) in combinations(points,3))
    return numerator * 10**12 // (2 * SCALE**2)


def self_test():
    baseline = load(BASELINE_FILE)
    if score(baseline) != BASELINE:
        raise ValueError("baseline score mismatch")
    p = baseline["points"]
    if score({"points": [[SCALE-x,y] for x,y in p]}) != BASELINE:
        raise ValueError("reflection changed score")
    for bad in (p[:-1]+[p[0]], p[:-1]+[[-1,0]], p[:-1]+[[True,0]]):
        try:
            score({"points": bad})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: 286 triangles and three rejection controls")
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
        if args.require_improvement and value <= BASELINE:
            raise ValueError(f"valid witness scores {value}; need at least {BASELINE + 1}")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
