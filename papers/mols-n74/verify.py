#!/usr/bin/env python3
"""Check pairwise orthogonality of Latin squares at order 74."""
import argparse
import copy
import json
from pathlib import Path
import sys

N = 74
BASELINE = 6
MAX_BYTES = 2_000_000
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
    if type(doc) is not dict or set(doc) != {"squares"}:
        raise ValueError("expected an object with squares")
    squares = doc["squares"]
    if type(squares) is not list or not 1 <= len(squares) <= N - 1:
        raise ValueError("expected one to 73 squares")
    flat = []
    for index, square in enumerate(squares):
        if type(square) is not list or len(square) != N:
            raise ValueError(f"square {index} must have 74 rows")
        for row in square:
            if (type(row) is not list or len(row) != N
                    or any(type(x) is not int or not 0 <= x < N for x in row)
                    or len(set(row)) != N):
                raise ValueError(f"invalid Latin row in square {index}")
        if any(len(set(col)) != N for col in zip(*square)):
            raise ValueError(f"invalid Latin column in square {index}")
        flat.append([x for row in square for x in row])
    for i, left in enumerate(flat):
        for j in range(i):
            seen = bytearray(N * N)
            for a, b in zip(left, flat[j]):
                key = N * a + b
                if seen[key]:
                    raise ValueError(f"squares {i} and {j} are not orthogonal")
                seen[key] = 1
    return len(flat)


def self_test():
    baseline = load(BASELINE_FILE)
    if score(baseline) != BASELINE:
        raise ValueError("baseline score mismatch")
    first = baseline["squares"][0]
    bad_row = copy.deepcopy(first)
    bad_row[0][0] = bad_row[0][1]
    bad_column = copy.deepcopy(first)
    bad_column[0][0], bad_column[0][1] = bad_column[0][1], bad_column[0][0]
    bad_boolean = copy.deepcopy(first)
    bad_boolean[0][0] = True
    for invalid in ([first, first], [bad_row], [bad_column], [bad_boolean]):
        try:
            score({"squares": invalid})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: six order-74 squares and four rejection controls")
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
