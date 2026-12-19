#!/usr/bin/env python3
"""Replay a rigid residue transversal by exact integer differences."""
from __future__ import annotations

import argparse
import json
import sys
from itertools import permutations, product
from pathlib import Path

BASELINE = 4
# Compact triples suffice even at the normalization limit described in the README.
MAX_BYTES = 8192
BASELINE_FILE = Path(__file__).resolve().parent / "data" / "towell_m4.json"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_token):
    raise ValueError("JSON numbers must be finite")


def load_witness(path):
    if not path.is_file():
        raise ValueError("witness must be a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"witness exceeds {MAX_BYTES} bytes")
    return json.loads(
        raw.decode("utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant
    )


def verify_witness(doc):
    if not isinstance(doc, dict) or doc.keys() != {"modulus", "lifts"}:
        raise ValueError("expected a JSON object with modulus and lifts")
    modulus = doc["modulus"]
    if type(modulus) is not int or not 2 <= modulus <= BASELINE:
        raise ValueError(f"modulus must be an integer from 2 through {BASELINE}")
    lifts = doc["lifts"]
    if not isinstance(lifts, list) or len(lifts) != modulus**3 - 1:
        raise ValueError("supply one lift for each nonzero residue")

    bound = modulus * (len(lifts) - 1) + modulus - 1
    residues = set()
    for lift in lifts:
        if not isinstance(lift, list) or len(lift) != 3:
            raise ValueError("each lift must be a triple")
        if any(type(coordinate) is not int or abs(coordinate) > bound for coordinate in lift):
            raise ValueError(f"coordinates must be integers between {-bound} and {bound}")
        residue = tuple(coordinate % modulus for coordinate in lift)
        if residue == (0, 0, 0) or residue in residues:
            raise ValueError("zero or duplicate residue")
        residues.add(residue)

    differences = {
        (x1 - y1, x2 - y2, x3 - y3)
        for (x1, x2, x3), (y1, y2, y3) in permutations(lifts, 2)
    }
    required = {
        vector
        for vector in product(range(-modulus, modulus + 1), repeat=3)
        if any(coordinate % modulus for coordinate in vector)
    }
    missing = required - differences
    if missing:
        raise ValueError(f"{len(missing)} differences missing, including {min(missing)}")
    return modulus, len(required)


def self_test():
    baseline = load_witness(BASELINE_FILE)
    if verify_witness(baseline) != (BASELINE, 702):
        raise ValueError("baseline replay disagrees with the published witness")

    lifts = baseline["lifts"]
    # Canonical lifts preserve every residue but do not cover the required box.
    canonical = [[value % BASELINE for value in row] for row in lifts]
    controls = [
        (dict(baseline, lifts=canonical), "differences missing"),
        (dict(baseline, lifts=[lifts[1], *lifts[1:]]), "duplicate residue"),
        (dict(baseline, lifts=[[True, *lifts[0][1:]], *lifts[1:]]), "coordinates must be integers"),
        (dict(baseline, lifts=lifts[:-1]), "supply one lift"),
    ]
    for witness, expected in controls:
        try:
            verify_witness(witness)
        except ValueError as exc:
            if expected in str(exc):
                continue
            raise
        raise ValueError(f"self-test accepted invalid witness ({expected})")
    print(f"OK: modulus {BASELINE} baseline and {len(controls)} rejection controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path, nargs="?")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--require-improvement", action="store_true")
    args = parser.parse_args()
    if args.self_test == (args.witness is not None):
        parser.error("give a witness or --self-test")
    try:
        if args.self_test:
            self_test()
        else:
            modulus, checked = verify_witness(load_witness(args.witness))
            if args.require_improvement and modulus >= BASELINE:
                raise ValueError("witness does not improve on the baseline")
            print(json.dumps({"verified": True, "metric_value": modulus, "checked": checked}))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
