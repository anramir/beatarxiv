#!/usr/bin/env python3
"""Check a partition of an initial interval into at most eight Sidon sets."""
import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path
import sys

MAX_BYTES = 16384
BASELINE = 82
MAXIMIZE = True

def score(doc):
    parts = doc.get("parts")
    if set(doc) != {"parts"} or not isinstance(parts,list) or not 1 <= len(parts) <= 8:
        raise ValueError("expected one to eight parts")
    points=[]
    for group in parts:
        if not isinstance(group,list) or not 1 <= len(group) <= 512:
            raise ValueError("each part must be a nonempty list of at most 512 points")
        if any(type(x) is not int or not 1 <= x <= 512 for x in group):
            raise ValueError("points must be integers from 1 to 512")
        points.extend(group)
    if len(points)>512 or sorted(points)!=list(range(1,len(points)+1)):
        raise ValueError("parts must partition [1,N] without gaps or duplicates")
    for i,group in enumerate(parts):
        seen=set()
        for a,b in combinations_with_replacement(group,2):
            t=a+b
            if t in seen:
                raise ValueError(f"repeated sum {t} in part {i+1}")
            seen.add(t)
    return len(points)+1

def controls(doc):
    yield {"parts":[[1,2,3]]}
    yield {"parts":[[1],[3]]}
    yield {"parts":[[1],[1]]}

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
