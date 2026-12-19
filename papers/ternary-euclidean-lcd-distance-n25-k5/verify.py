"""Exact verifier for ternary-euclidean-lcd-distance-n25-k5."""
from __future__ import annotations
import argparse
import itertools
import json
import sys
from pathlib import Path
from fractions import Fraction

PAPER_BASELINE = 14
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

N = 25
K = 5

def gram_rank(matrix):
    a = [row[:] for row in matrix]
    row = 0
    for k in range(len(a)):
        pivot = next((i for i in range(row,len(a)) if a[i][k]), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        a[row] = [(v*a[row][k]) % 3 for v in a[row]]
        for i in range(row+1,len(a)):
            f = a[i][k]
            a[i] = [(v-f*w) % 3 for v,w in zip(a[i],a[row])]
        row += 1
    return row

def score(doc):
    if type(doc) is not dict or set(doc) != {"generator"}:
        raise ValueError("expected a generator matrix")
    G = doc["generator"]
    if type(G) is not list or len(G) != K or any(type(row) is not list or len(row) != N or any(not strict_int(x) or not 0 <= x < 3 for x in row) for row in G):
        raise ValueError(f"expected {K} by {N} canonical ternary entries")
    gram = [[sum(u*v for u,v in zip(row,col))%3 for col in G] for row in G]
    if gram_rank(gram) != K:
        raise ValueError("generator Gram matrix is singular over F3")
    best = N
    for msg in itertools.product(range(3), repeat=K):
        if not any(msg):
            continue
        w = sum(sum(a*b for a,b in zip(msg,column))%3 != 0 for column in zip(*G))
        best = min(best,w)
    return best

def controls(base):
    G = base["generator"]
    return [{"generator": [G[0],*G[:-1]]}, {"generator": [[True,*G[0][1:]],*G[1:]]}]


if __name__ == "__main__":
    raise SystemExit(main())
