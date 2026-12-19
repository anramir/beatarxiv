#!/usr/bin/env python3
"""Check a doubly periodic binary 2x6 Hamming-radius-two covering tile."""
import argparse
import json
from pathlib import Path
import sys

MAX_BYTES = 1048576
BASELINE = 156
MAXIMIZE = False


from itertools import combinations

def score(doc):
    rows = doc.get("rows")
    if set(doc) != {"rows"} or not isinstance(rows,list) or not 2 <= len(rows) <= 682:
        raise ValueError("expected a tile with at least two rows")
    if not isinstance(rows[0],str):
        raise ValueError("expected binary row strings")
    m,n = len(rows),len(rows[0])
    if n < 6 or m*n > 4096 or any(not isinstance(s,str) or len(s)!=n or set(s)-{"0","1"} for s in rows):
        raise ValueError("expected a rectangular binary tile of width at least six and area at most 4096")
    windows=set()
    for i,top in enumerate(rows):
        bottom=rows[(i+1)%m]
        top,bottom=top+top[:5],bottom+bottom[:5]
        for j in range(n):
            windows.add(int(top[j:j+6]+bottom[j:j+6],2))
    single=[1<<i for i in range(12)]
    masks=[0]+single+[a|b for a,b in combinations(single,2)]
    covered={w^d for w in windows for d in masks}
    if len(covered)!=4096:
        missing=next(w for w in range(4096) if w not in covered)
        raise ValueError(f"uncovered 12-bit row-major window {missing:012b}")
    return m*n

def controls(doc):
    yield {"rows": ["0"*len(s) for s in doc["rows"]]}
    yield {"rows": doc["rows"][:-1]+[doc["rows"][-1][:-1]]}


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
