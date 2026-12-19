#!/usr/bin/env python3
"""Check a monochromatic no-three-in-line set on the 22 by 22 checkerboard."""
import argparse
import json
from pathlib import Path
import sys

MAX_BYTES = 131072
BASELINE = 33
MAXIMIZE = True


from math import gcd

def score(doc):
    points = doc.get("points")
    if set(doc) != {"points"} or not isinstance(points, list) or not 1 <= len(points) <= 242:
        raise ValueError("expected 1 to 242 points")
    seen = set()
    parity = None
    for p in points:
        if not isinstance(p, list) or len(p) != 2 or any(type(i) is not int or not 0 <= i < 22 for i in p):
            raise ValueError("point must have two integer coordinates from 0 to 21")
        if tuple(p) in seen:
            raise ValueError("duplicate point")
        seen.add(tuple(p))
        current = (p[0] + p[1]) % 2
        if parity is not None and parity != current:
            raise ValueError("points do not share one checkerboard parity")
        parity = current
    # A line through any one point has a unique primitive, unoriented direction.
    for i, (x, y) in enumerate(points):
        directions = set()
        for u, v in points[i+1:]:
            dx, dy = u-x, v-y
            d = gcd(dx, dy)
            if dx < 0 or dx == 0 and dy < 0:
                d = -d
            direction = (dx//d, dy//d)
            if direction in directions:
                raise ValueError(f"collinear triple through {(x,y)}")
            directions.add(direction)
    return len(points)

def controls(doc):
    yield {"points": [[0,0],[1,1],[2,2]]}
    yield {"points": [[0,0],[1,2]]}
    yield {"points": [doc["points"][0]] * 2}


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def reject_constant(_):
    raise ValueError("non-finite JSON constant")


def read_witness(path):
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("expected a regular JSON file within the byte cap")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file exceeds byte cap")
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                     parse_constant=reject_constant)
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    return obj


def beats_baseline(value):
    return value > BASELINE if MAXIMIZE else value < BASELINE


def self_test():
    fixture = Path(__file__).resolve().parent / "data" / "baseline.json"
    witness = read_witness(fixture)
    value = score(witness)
    if value != BASELINE or beats_baseline(value):
        raise ValueError("baseline scored incorrectly")
    for candidate in controls(witness):
        try:
            score(candidate)
        except ValueError:
            continue
        raise ValueError("negative control accepted")
    print(f"OK: baseline {value}; negative controls rejected.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            return self_test()
        if args.candidate is None:
            parser.error("supply a candidate JSON file or --self-test")
        value = score(read_witness(args.candidate))
        if args.require_improvement and not beats_baseline(value):
            raise ValueError(f"valid witness ({value}) does not improve the pinned baseline")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
