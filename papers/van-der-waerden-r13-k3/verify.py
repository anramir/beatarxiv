#!/usr/bin/env python3
"""Check a 13-coloring with no monochromatic three-term arithmetic progression."""
import argparse
import json
from pathlib import Path
import sys

MAX_BYTES = 131072
BASELINE = 2390
MAXIMIZE = True


def score(doc):
    colors = doc.get("coloring")
    if set(doc) != {"coloring"} or not isinstance(colors, str) or not 1 <= len(colors) <= 8000:
        raise ValueError("expected a coloring string of 1 to 8000 letters")
    if any(c not in "abcdefghijklm" for c in colors):
        raise ValueError("allowed colors are the letters a through m")
    n = len(colors)
    for d in range(1, (n+1)//2):
        for x in range(n-2*d):
            if colors[x] == colors[x+d] == colors[x+2*d]:
                raise ValueError(f"monochromatic progression: {x+1}, {x+d+1}, {x+2*d+1}")
    return n+1

def controls(doc):
    yield {"coloring": "aaa" + doc["coloring"][3:]}
    yield {"coloring": "n" + doc["coloring"][1:]}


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
