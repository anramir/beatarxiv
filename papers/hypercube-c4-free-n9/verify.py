#!/usr/bin/env python3
"""Verify a C4-free edge set in the nine-dimensional binary hypercube."""
import argparse
import json
from pathlib import Path
import sys

N = 9
VERTICES = 1 << N
BASELINE = 1532
MAX_BYTES = 100_000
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


def score(doc):
    if (type(doc) is not dict or set(doc) != {"n", "edges"}
            or type(doc["n"]) is not int or doc["n"] != N):
        raise ValueError("expected object with n=9 and edges")
    raw = doc["edges"]
    if type(raw) is not list or len(raw) > N * VERTICES // 2:
        raise ValueError("invalid edge list length")
    edges = set()
    for pair in raw:
        if (type(pair) is not list or len(pair) != 2
                or any(type(v) is not int or not 0 <= v < VERTICES for v in pair)):
            raise ValueError("each edge needs two exact integer endpoints in 0..511")
        u, v = sorted(pair)
        if (u ^ v).bit_count() != 1:
            raise ValueError("edge endpoints must differ in one bit")
        if (u, v) in edges:
            raise ValueError("duplicate undirected edge")
        edges.add((u, v))
    # Each 4-cycle flips two distinct coordinates, each twice.
    for i in range(N):
        for j in range(i + 1, N):
            a, b = 1 << i, 1 << j
            for u in range(VERTICES):
                if u & (a | b):
                    continue
                v, w, z = u | a, u | b, u | a | b
                if all(e in edges for e in ((u, v), (u, w), (v, z), (w, z))):
                    raise ValueError(f"four-cycle through {u}, {v}, {z}, {w}")
    return len(edges)


def self_test():
    if score(load(BASELINE_FILE)) != BASELINE:
        raise ValueError("baseline score does not match its pin")
    for bad in (
        [[0, 1], [0, 2], [1, 3], [2, 3]],
        [[0, 1], [1, 0]],
        [[0, 3]],
        [[False, True]],
    ):
        try:
            score({"n": N, "edges": bad})
        except ValueError:
            continue
        raise ValueError(f"negative control was accepted: {bad!r}")
    print("OK: baseline 1532 and four rejection controls")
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
        if args.require_improvement and value <= BASELINE:
            raise ValueError(f"valid witness scores {value}; need at least {BASELINE + 1}")
        print(json.dumps({"verified": True, "metric_value": value}))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
