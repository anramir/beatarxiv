"""Exact verifier for projective-four-general-set-d5-q4."""
from __future__ import annotations
import argparse
import itertools
import json
import sys
from pathlib import Path
from fractions import Fraction

PAPER_BASELINE = 21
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

MUL = ((0,0,0,0),(0,1,2,3),(0,2,3,1),(0,3,1,2))
INV = (0,1,3,2)

def rank4(rows):
    a = [row[:] for row in rows]
    r = 0
    for j in range(6):
        p = next((i for i in range(r,4) if a[i][j]),None)
        if p is None:
            continue
        a[p],a[r] = a[r],a[p]
        a[r] = [MUL[INV[a[r][j]]][v] for v in a[r]]
        for i in range(r+1,4):
            x = a[i][j]
            a[i] = [v^MUL[x][w] for v,w in zip(a[i],a[r])]
        r += 1
        if r == 4:
            return True
    return False

def score(doc):
    if type(doc) is not dict or set(doc) != {"points"}:
        raise ValueError("expected points")
    raw = doc["points"]
    if type(raw) is not list or not 1 <= len(raw) <= 30:
        raise ValueError("invalid point count")
    pts=[]
    for row in raw:
        if type(row) is not list or len(row)!=6 or any(not strict_int(x) or not 0 <= x < 4 for x in row) or not any(row):
            raise ValueError("expected nonzero vectors of length six over GF(4)")
        scalar=INV[next(x for x in row if x)]
        pts.append([MUL[scalar][x] for x in row])
    if len(set(map(tuple,pts))) != len(pts):
        raise ValueError("the same projective point occurs twice")
    for group in itertools.combinations(pts,4):
        if not rank4(group):
            raise ValueError("coplanar projective quadruple")
    return len(pts)

def controls(base):
    p=base["points"]
    return [{"points": [p[0],p[1],p[2],[a^b for a,b in zip(*p[:2])]]},
            {"points": p + [[MUL[2][x] for x in p[0]]]}]


if __name__ == "__main__":
    raise SystemExit(main())
