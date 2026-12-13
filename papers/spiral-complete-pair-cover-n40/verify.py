#!/usr/bin/env python3
"""Replay a finite BeatArXiv witness with exact arithmetic."""
import argparse
import itertools
import json
from pathlib import Path
import sys

MAX_BYTES=65536
BASELINE=9
MAXIMIZE=False

def score(doc):
    layers=doc.get("layers")
    if set(doc)!={"layers"} or not isinstance(layers,list) or not 1<=len(layers)<=9:
        raise ValueError("expected at most nine labelings")
    sites=[(0,0)]
    r=1
    while len(sites)<40:
        x,y=0,-r
        for dx,dy in ((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)):
            for _ in range(r):
                x,y=x+dx,y+dy
                sites.append((x,y))
        r+=1
    sites=sites[:40]
    contacts=[]
    for i,j in itertools.combinations(range(40),2):
        x,y=sites[i][0]-sites[j][0],sites[i][1]-sites[j][1]
        if x*x+x*y+y*y==1:
            contacts.append((i,j))
    pairs=set()
    for layer in layers:
        if not isinstance(layer,list) or len(layer)!=40 or any(type(i) is not int for i in layer) or set(layer)!=set(range(40)):
            raise ValueError("each layer must be a permutation of the 40 labels")
        pairs.update(tuple(sorted((layer[i],layer[j]))) for i,j in contacts)
    if len(pairs)!=780:
        missing=next(p for p in itertools.combinations(range(40),2) if p not in pairs)
        raise ValueError(f"pair {missing} does not touch in any layer")
    return len(layers)

def controls(doc):
    yield {"layers":doc["layers"][:-1]}
    yield {"layers":[[0]*40]+doc["layers"][1:]}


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
