#!/usr/bin/env python3
"""Replay a finite BeatArXiv witness with exact arithmetic."""
import argparse
import itertools
import json
from pathlib import Path
import sys

MAX_BYTES=65536
BASELINE=61
MAXIMIZE=True

def find_clique(adj,need):
    count=0
    def walk(mask,k):
        nonlocal count
        count+=1
        if count>2_000_000:
            raise ValueError("inconclusive: exhaustive witness check exceeded its node limit")
        if k==0:
            return ()
        if mask.bit_count()<k:
            return None
        left=mask
        colored=[]
        color=0
        while left:
            color+=1
            free=left
            while free:
                bit=free&-free
                i=bit.bit_length()-1
                colored.append((bit,i,color))
                left^=bit
                free=(free^bit)&~adj[i]
        for bit,i,bound in reversed(colored):
            if bound<k:
                return None
            result=walk(mask&adj[i],k-1)
            if result is not None:
                return (i,)+result
            mask^=bit
        return None
    return walk((1<<len(adj))-1,need)

def score(doc):
    n,edges=doc.get("n"),doc.get("edges")
    if set(doc)!={"s","t","n","edges"} or type(doc["s"]) is not int or type(doc["t"]) is not int or (doc["s"],doc["t"])!=(3,13):
        raise ValueError("expected a graph for the (3,13) instance")
    if type(n) is not int or not 1<=n<=70 or not isinstance(edges,list) or len(edges)>n*(n-1)//2:
        raise ValueError("graph exceeds the verifier caps")
    adj=[0]*n
    for e in edges:
        if not isinstance(e,list) or len(e)!=2 or any(type(x) is not int or not 0<=x<n for x in e) or e[0]==e[1]:
            raise ValueError("malformed edge")
        i,j=e
        if adj[i]&(1<<j):
            raise ValueError("duplicate edge")
        adj[i]|=1<<j
        adj[j]|=1<<i
    for i,e in enumerate(adj):
        for j in range(i+1,n):
            if e&(1<<j) and e&adj[j]:
                raise ValueError("contains a triangle")
    all=(1<<n)-1
    witness=find_clique([all^e^(1<<i) for i,e in enumerate(adj)],13)
    if witness is not None:
        raise ValueError(f"contains an independent set: {witness}")
    return n+1

def controls(doc):
    yield dict(doc,n=3,edges=[[0,1],[1,2],[0,2]])
    yield dict(doc,n=13,edges=[])
    yield dict(doc,n=3,edges=[[0,1],[1,0]])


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
