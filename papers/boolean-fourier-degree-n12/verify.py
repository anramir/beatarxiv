#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify the normalized singleton Fourier sum of a 12-variable Boolean function."""

import argparse
import json
from math import lcm
from pathlib import Path
import sys

DIMENSION = 12
SIZE = 1 << DIMENSION
SCALE = SIZE ** 2 * lcm(*range(1, DIMENSION + 1))
DEGREE_SCALE = SCALE // SIZE ** 2
BASELINE = SCALE
MAX_BYTES = 4096
BASELINE_FILE = Path(__file__).with_name("data") / "dictator.json"


def unique_object(pairs):
    doc = {}
    for key, value in pairs:
        if key in doc:
            raise ValueError(f"duplicate key {key!r}")
        doc[key] = value
    return doc


def reject_nonfinite(value):
    raise ValueError(f"invalid JSON constant {value}")


def load(path):
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"witness exceeds {MAX_BYTES} bytes")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_nonfinite)


def walsh_spectrum(signs):
    """Return the unnormalized transform in bitmask order."""
    spectrum = signs.copy()
    width = 1
    while width < len(spectrum):
        for start in range(0, len(spectrum), 2 * width):
            for lo in range(start, start + width):
                hi = lo + width
                a, b = spectrum[lo], spectrum[hi]
                spectrum[lo] = a + b
                spectrum[hi] = a - b
        width *= 2
    return spectrum


def verify_candidate(doc):
    if not isinstance(doc, dict) or doc.keys() != {"truth_table_hex"}:
        return False, ["expected an object with only truth_table_hex"], 0
    encoded = doc["truth_table_hex"]
    if not isinstance(encoded, str) or len(encoded) != SIZE // 4:
        return False, [f"expected exactly {SIZE // 4} lowercase hex characters"], 0
    try:
        packed = bytes.fromhex(encoded)
    except ValueError:
        return False, ["malformed hex truth table"], 0
    if packed.hex() != encoded:
        return False, ["hex must be lowercase with no whitespace"], 0
    signs = [1 - 2 * ((packed[index // 8] >> (index % 8)) & 1)
             for index in range(SIZE)]
    spectrum = walsh_spectrum(signs)
    degree = max(mask.bit_count() for mask, value in enumerate(spectrum) if value)
    if degree == 0:
        return False, ["constant functions have no score"], 0
    singleton = sum(abs(spectrum[1 << i]) for i in range(DIMENSION))
    return True, [], singleton ** 2 * (DEGREE_SCALE // degree)


def beats_baseline(value):
    return value > BASELINE


def self_test():
    baseline = load(BASELINE_FILE)
    ok, errors, value = verify_candidate(baseline)
    if not ok or value != BASELINE or beats_baseline(value):
        print(f"SELF-TEST FAILED: dictator baseline {errors}, score {value}", file=sys.stderr)
        return 1
    negated = {"truth_table_hex": "55" * (SIZE // 8)}
    parity = {"truth_table_hex": "66" * (SIZE // 8)}
    majority = {"truth_table_hex": "e8" * (SIZE // 8)}
    for name, doc, expected in [
        ("negative dictator", negated, BASELINE),
        ("two-coordinate parity", parity, 0),
        ("three-coordinate majority", majority, 3 * BASELINE // 4),
    ]:
        passed, _, actual = verify_candidate(doc)
        if not passed or actual != expected:
            print(f"SELF-TEST FAILED ({name}): {actual} != {expected}", file=sys.stderr)
            return 1
    for doc in [
        {"truth_table_hex": "00" * (SIZE // 8)},
        {"truth_table_hex": "ff" * (SIZE // 8)},
        {"truth_table_hex": "a" * (SIZE // 4 - 1)},
        {"truth_table_hex": "aa " + "a" * (SIZE // 4 - 3)},
        {"truth_table_hex": "AA" * (SIZE // 8)},
        {"truth_table_hex": "gg" * (SIZE // 8)},
        {"truth_table_hex": True},
        {"truth_table_hex": baseline["truth_table_hex"], "degree": 1},
        [baseline],
    ]:
        if verify_candidate(doc)[0]:
            print("SELF-TEST FAILED: malformed or constant witness accepted", file=sys.stderr)
            return 1
    signs = [1, -1, 1, 1, -1, -1, -1, 1]
    direct = [sum(sign * (-1) ** ((index & mask).bit_count())
                  for index, sign in enumerate(signs)) for mask in range(len(signs))]
    if walsh_spectrum(signs) != direct:
        print("SELF-TEST FAILED: Walsh transform differs from the definition", file=sys.stderr)
        return 1
    print("OK: baseline, exact score controls, and nine rejecting inputs verified")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true",
                        help="require a strict beat of the pinned baseline")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a witness or use --self-test")
    try:
        if not args.candidate.is_file():
            raise ValueError("witness must be a regular file")
        doc = load(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read witness: {exc}", file=sys.stderr)
        return 1
    valid, errors, value = verify_candidate(doc)
    if not valid:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(value):
        print(f"ERROR: valid witness ({value}) does not beat the baseline", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": value}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
