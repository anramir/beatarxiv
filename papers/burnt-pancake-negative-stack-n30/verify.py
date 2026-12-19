#!/usr/bin/env python3
"""Check burnt prefix flips from (-1,...,-30) to (1,...,30)."""
import argparse
import json
from pathlib import Path
import sys

MAX_BYTES = 131072
BASELINE = 47
MAXIMIZE = False


def score(doc):
    flips = doc.get("flips")
    if set(doc) != {"flips"} or not isinstance(flips, list) or not 1 <= len(flips) <= 4096:
        raise ValueError("expected 1 to 4096 flips")
    stack = list(range(-1,-31,-1))
    for k in flips:
        if type(k) is not int or not 1 <= k <= 30:
            raise ValueError("each flip must be an integer prefix length from 1 to 30")
        stack[:k] = [-x for x in reversed(stack[:k])]
    if stack != list(range(1,31)):
        raise ValueError("flips did not produce the positive ordered stack")
    return len(flips)

def controls(doc):
    yield {"flips": doc["flips"][:-1]}
    yield {"flips": [31]}
    yield {"flips": [True]}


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
