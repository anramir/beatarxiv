#!/usr/bin/env python3
"""Check ideal equal-power sets of nine distinct Eisenstein integers per side."""
import argparse
import json
from pathlib import Path
import sys

MAX_BYTES = 1048576
BASELINE = 37
MAXIMIZE = False


def mul(x,y):
    a,b=x
    c,d=y
    return a*c-b*d,a*d+b*c-b*d

def score(doc):
    if set(doc)!={"A","B"}:
        raise ValueError("expected sets A and B")
    a,b=doc["A"],doc["B"]
    if any(not isinstance(s,list) or len(s)!=9 for s in (a,b)):
        raise ValueError("each set must contain nine pairs")
    all_points=a+b
    if any(not isinstance(p,list) or len(p)!=2 or
           any(type(c) is not int or abs(c)>10**6 for c in p) for p in all_points):
        raise ValueError("expected two bounded integer coefficients")
    if len({tuple(p) for p in all_points})!=18:
        raise ValueError("all eighteen elements must be distinct")
    powers=[(1,0)]*18
    for k in range(1,9):
        powers=[mul(q,p) for q,p in zip(powers,all_points)]
        if any(sum(q[i] for q in powers[:9])!=sum(q[i] for q in powers[9:]) for i in (0,1)):
            raise ValueError(f"power sums differ at exponent {k}")
    return max(x*x-x*y+y*y for x,y in all_points)

def controls(doc):
    yield {"A":doc["A"],"B":doc["A"]}
    yield {"A":doc["A"],"B":[[0,0]]+doc["B"][1:]}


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
