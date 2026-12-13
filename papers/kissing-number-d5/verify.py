#!/usr/bin/env python3
"""Replay a finite BeatArXiv witness with exact arithmetic."""
import argparse
import itertools
import json
from pathlib import Path
import sys

MAX_BYTES=65536
BASELINE=40
MAXIMIZE=True

def score(doc):
    pts=doc.get("vectors")
    if set(doc)!={"vectors"} or not isinstance(pts,list) or not 1<=len(pts)<=43:
        raise ValueError("expected one to 43 directions")
    norms=[]
    for p in pts:
        if not isinstance(p,list) or len(p)!=5 or any(type(x) is not int or abs(x)>10**20 for x in p) or not any(p):
            raise ValueError("each direction has five bounded exact integers, not all zero")
        norms.append(sum(x*x for x in p))
    for i,j in itertools.combinations(range(len(pts)),2):
        d=sum(a*b for a,b in zip(pts[i],pts[j]))
        if d>0 and 4*d*d>norms[i]*norms[j]:
            raise ValueError(f"directions {i} and {j} are less than 60 degrees apart")
    return len(pts)

def controls(doc):
    yield {"vectors":doc["vectors"]+[[2*v for v in doc["vectors"][0]]]}
    yield {"vectors":[[0,0,0,0,0]]}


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
