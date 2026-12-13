#!/usr/bin/env python3
"""Check exact double coverage of a ternary six-cube by proper boxes."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

POINTS = 3**6
BASELINE = 81
MAX_BYTES = 64_000
BASELINE_FILE = Path(__file__).resolve().parent / "data" / "baseline.json"
MEMBERS = {mask: [s for s in range(3) if mask & (1 << s)] for mask in range(1, 7)}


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
    if type(doc) is not dict or set(doc) != {"boxes"}:
        raise ValueError("expected an object with boxes")
    boxes = doc["boxes"]
    if type(boxes) is not list or not 1 <= len(boxes) <= 2 * POINTS:
        raise ValueError("invalid number of box occurrences")
    counts = bytearray(POINTS)
    for box in boxes:
        if (type(box) is not list or len(box) != 6
                or any(type(m) is not int or m not in MEMBERS for m in box)):
            raise ValueError("each box needs six proper nonempty masks")
        for a,b,c,d,e,f in product(*(MEMBERS[m] for m in box)):
            index = ((((a*3+b)*3+c)*3+d)*3+e)*3+f
            counts[index] += 1
            if counts[index] > 2:
                raise ValueError("a point is covered more than twice")
    if counts.count(2) != POINTS:
        raise ValueError("a point is covered fewer than twice")
    return len(boxes)


def self_test():
    baseline = load(BASELINE_FILE)
    boxes = baseline["boxes"]
    if score(baseline) != BASELINE:
        raise ValueError("baseline score mismatch")
    for bad in (boxes[1:], boxes+[boxes[0]], [[7]*6]+boxes[1:]):
        try:
            score({"boxes": bad})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: 81 proper boxes and three rejection controls")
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
