#!/usr/bin/env python3
"""Verify a prism or a cross-incidence witness for two 252-vertex simplices."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

N = 252
BASELINE = 252
MAX_BYTES = 128_000
BASELINE_FILE = Path(__file__).resolve().parent / "data" / "baseline.json"


def unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


def load(path):
    if not path.is_file():
        raise ValueError("expected a regular file")
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("candidate exceeds byte limit")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_members,
                      parse_constant=reject_constant)


def incidence_dimension(rows, n, s, weights):
    if (type(rows) is not list or len(rows) != n
            or any(type(r) is not str or len(r) != n or not set(r) <= {"0","1"}
                   for r in rows)):
        raise ValueError("incidence witness must be a square matrix of binary strings")
    masks = [int(r,2) for r in rows]
    sizes = [r.bit_count() for r in masks]
    if set(sizes) != weights:
        raise ValueError("wrong row weights")
    t = s-1
    if any(k*(n-k) != 2*(n-k)*t+(n+1)*t*t for k in sizes):
        raise ValueError("row weight violates the cross-distance equation")
    for i,j in combinations(range(n),2):
        want = sizes[i]-t*t if sizes[i] == sizes[j] else t*(s+2)
        if (masks[i] & masks[j]).bit_count() != want:
            raise ValueError("incorrect incidence intersection")
    # The first simplex spans the hyperplane, and the second lies in it.
    return n-1


def prism_dimension(n):
    # Coordinates (e_i / sqrt(2), h), h in {0,1}. The first n coordinates
    # sum to 1 / sqrt(2); an orthogonal height contributes one dimension.
    counts = [0,0,0]
    for u,v in combinations(range(2*n),2):
        i,j,h,k = u%n,v%n,u//n,v//n
        squared = int(i!=j) + int(h!=k)
        counts[squared] += 1
    if counts != [0,n*n,n*(n-1)]:
        raise ValueError("unit prism replay failed")
    return n


def score(doc):
    if type(doc) is not dict:
        raise ValueError("expected a JSON object")
    if (set(doc) == {"kind","n"} and doc["kind"] == "unit-prism"
            and type(doc["n"]) is int and doc["n"] == N):
        return prism_dimension(N)
    if set(doc) == {"kind","rows"} and doc["kind"] == "incidence":
        return incidence_dimension(doc["rows"],N,8,{91,175})
    raise ValueError("expected the pinned unit prism or a binary incidence matrix")


def self_test():
    if score(load(BASELINE_FILE)) != BASELINE:
        raise ValueError("baseline score mismatch")
    for bad in ({"kind":"unit-prism","n":251},
                {"kind":"unit-prism","n":252,"height":2},
                {"kind":"incidence","rows":["1"*91+"0"*161]*252}):
        try:
            score(bad)
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: dimension-252 prism and three rejection controls")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    if not args.self_test and args.candidate is None:
        parser.error("provide a candidate or --self-test")
    try:
        if args.self_test:
            return self_test()
        value = score(load(args.candidate))
        if args.require_improvement and value >= BASELINE:
            raise ValueError(f"valid witness scores {value}; need at most {BASELINE - 1}")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
