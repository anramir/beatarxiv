"""Exact verifier for grid-no-four-coplanar-3d-n21."""
from __future__ import annotations
import argparse
import itertools
import json
import sys
from pathlib import Path
from fractions import Fraction

PAPER_BASELINE = 47
DIRECTION = "maximize"
MAX_BYTES = 800_000

def strict_int(x):
    return type(x) is int

def no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result

def no_constant(_token):
    raise ValueError("non-finite JSON constant")

def load(path):
    if not path.is_file():
        raise ValueError("not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("witness is too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=no_constant)

def beats(value):
    return value < PAPER_BASELINE if DIRECTION == "minimize" else value > PAPER_BASELINE

def self_test():
    base = load(Path(__file__).parent / "data" / "baseline.json")
    value = score(base)
    if value != PAPER_BASELINE or beats(value):
        raise ValueError("bad baseline score")
    for invalid in controls(base):
        try:
            score(invalid)
        except ValueError:
            continue
        raise ValueError("accepted negative control")
    print(f"OK: baseline score {value}; rejected negative controls")
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            return self_test()
        if args.candidate is None:
            parser.error("provide a JSON witness or --self-test")
        value = score(load(args.candidate))
        if args.require_improvement and not beats(value):
            raise ValueError("valid witness is not a strict improvement")
    except (OSError, ValueError, RecursionError, OverflowError) as exc:
        print(f"ERROR: {str(exc)[:240]}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": value}, separators=(",", ":")))
    return 0

N = 21

def score(doc):
    if type(doc) is not dict or set(doc) != {"points"}:
        raise ValueError("expected points")
    pts = doc["points"]
    if type(pts) is not list or not 1 <= len(pts) <= 3*N:
        raise ValueError("invalid point count")
    if any(type(p) is not list or len(p) != 3 or any(not strict_int(x) or not 0 <= x < N for x in p) for p in pts):
        raise ValueError("point outside integer cube")
    if len(set(map(tuple, pts))) != len(pts):
        raise ValueError("duplicate point")
    for a, b, c, d in itertools.combinations(pts, 4):
        u, v, w = (tuple(y-x for x, y in zip(a, p)) for p in (b, c, d))
        cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        if sum(x*y for x, y in zip(cross, w)) == 0:
            raise ValueError(f"coplanar quadruple: {a}, {b}, {c}, {d}")
    return len(pts)

def controls(base):
    return [{"points": base["points"] + [[0,0,0]]},
            {"points": [[True,0,0]] + base["points"][1:]}]


if __name__ == "__main__":
    raise SystemExit(main())
