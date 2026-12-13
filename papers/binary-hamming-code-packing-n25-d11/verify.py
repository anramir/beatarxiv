#!/usr/bin/env python3
"""Verify unrestricted length-25 binary codes of minimum distance 11."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys

BASELINE = 65
MAX_BYTES = 16_384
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
    if type(doc) is not dict or set(doc) != {"words"}:
        raise ValueError("expected a JSON object with words")
    words = doc["words"]
    if type(words) is not list or not 1 <= len(words) <= 96:
        raise ValueError("expected one to 96 codewords")
    if any(type(x) is not int or not 0 <= x < (1 << 25) for x in words):
        raise ValueError("words must be exact 25-bit nonnegative integers")
    if len(set(words)) != len(words):
        raise ValueError("duplicate codeword")
    for left, right in combinations(words, 2):
        if (left ^ right).bit_count() < 11:
            raise ValueError("two words differ in fewer than 11 bit positions")
    return len(words)


def self_test():
    if score(load(BASELINE_FILE)) != BASELINE:
        raise ValueError("baseline score mismatch")
    for bad in ([0, 1], [0, 0], [True], [1 << 25]):
        try:
            score({"words": bad})
        except ValueError:
            continue
        raise ValueError("negative control was accepted")
    print("OK: 65 codewords and four rejection controls")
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
