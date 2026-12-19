"""Exact verifier for binary-cyclic-covering-sequence-n12-r2."""
from __future__ import annotations
import argparse
import itertools
import json
import sys
from pathlib import Path
from fractions import Fraction

PAPER_BASELINE = 127
DIRECTION = "minimize"
MAX_BYTES = 800_000

def strict_int(x):
    return type(x) is int

def no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result

def no_constant(_token):
    raise ValueError("non-finite JSON constant")

def load(path):
    if not path.is_file():
        raise ValueError("not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("witness is too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=no_constant)

def beats(value):
    return value < PAPER_BASELINE if DIRECTION == "minimize" else value > PAPER_BASELINE

def self_test():
    base = load(Path(__file__).parent / "data" / "baseline.json")
    value = score(base)
    if value != PAPER_BASELINE or beats(value):
        raise ValueError("bad baseline score")
    for invalid in controls(base):
        try:
            score(invalid)
        except ValueError:
            continue
        raise ValueError("accepted negative control")
    print(f"OK: baseline score {value}; rejected negative controls")
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    try:
        if args.self_test:
            return self_test()
        if args.candidate is None:
            parser.error("provide a JSON witness or --self-test")
        value = score(load(args.candidate))
        if args.require_improvement and not beats(value):
            raise ValueError("valid witness is not a strict improvement")
    except (OSError, ValueError, RecursionError, OverflowError) as exc:
        print(f"ERROR: {str(exc)[:240]}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": value}, separators=(",", ":")))
    return 0

N = 12
R = 2

def score(doc):
    if type(doc) is not dict or set(doc) != {"word"}:
        raise ValueError("expected a word object")
    word = doc["word"]
    if type(word) is not str or not N <= len(word) <= 8192 or any(x not in "01" for x in word):
        raise ValueError("expected a bounded binary word")
    cyclic = word + word[:N - 1]
    masks = [0] + [1 << i for i in range(N)]
    masks += [(1 << i) | (1 << j) for i, j in itertools.combinations(range(N), R)]
    seen = bytearray(1 << N)
    for i in range(len(word)):
        u = int(cyclic[i:i + N], 2)
        for mask in masks:
            seen[u ^ mask] = 1
    if 0 in seen:
        raise ValueError(f"uncovered window {seen.index(0):0{N}b}")
    return len(word)

def controls(base):
    return [{"word": base["word"][1:]}, {"word": base["word"] + "2"}]


if __name__ == "__main__":
    raise SystemExit(main())
