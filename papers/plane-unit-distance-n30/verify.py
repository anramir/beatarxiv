#!/usr/bin/env python3
"""Replay a finite BeatArXiv witness with exact arithmetic."""
import argparse
import itertools
import json
from pathlib import Path
import sys

MAX_BYTES=65536
BASELINE=93
MAXIMIZE=True

def square_free(x):
    from math import isqrt
    return type(x) is int and 2<=x<=10000 and all(x%(k*k) for k in range(2,isqrt(x)+1))

def score(doc):
    rs,den,pts=doc.get("radicands"),doc.get("denominator"),doc.get("points")
    if set(doc)!={"radicands","denominator","points"} or not isinstance(rs,list) or len(rs)!=2 or not all(map(square_free,rs)) or rs[0]==rs[1]:
        raise ValueError("expected two distinct bounded square-free radicands")
    if type(den) is not int or not 1<=den<=10**20 or not isinstance(pts,list) or len(pts)!=30:
        raise ValueError("expected a positive bounded denominator and exactly thirty points")
    for p in pts:
        if not isinstance(p,list) or len(p)!=2 or any(not isinstance(q,list) or len(q)!=4 or any(type(z) is not int or abs(z)>10**20 for z in q) for q in p):
            raise ValueError("two bounded four-integer coordinate expansions per point")
    if len({(tuple(x),tuple(y)) for x,y in pts})!=30:
        raise ValueError("points are not distinct")
    mul=[1,rs[0],rs[1],rs[0]*rs[1]]
    count=0
    for p,q in itertools.combinations(pts,2):
        coeff=[0]*4
        for x,y in zip(p,q):
            d=[a-b for a,b in zip(x,y)]
            for i in range(4):
                coeff[0]+=d[i]*d[i]*mul[i]
                for j in range(i+1,4):
                    coeff[i^j]+=2*d[i]*d[j]*mul[i&j]
        if coeff==[den*den,0,0,0]:
            count+=1
    return count

def controls(doc):
    yield dict(doc,points=doc["points"][:-1]+[doc["points"][0]])
    yield dict(doc,radicands=[3,12])
    yield dict(doc,denominator=True)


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
