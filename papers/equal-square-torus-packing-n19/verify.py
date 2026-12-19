#!/usr/bin/env python3
"""Verify nineteen congruent squares packed on the unit square flat torus."""
import argparse
import json
from itertools import product
from pathlib import Path
import sys

BASELINE = 950_000_000
MAXIMIZE = True
MAX_BYTES = 16384
OFFSETS = tuple(product((-1,0,1), repeat=2))


def projection(corners, axis):
    u,v = axis
    vals = [u*x+v*y for x,y in corners]
    return min(vals),max(vals)


def score(doc):
    if set(doc) != {"denominator","squares"}:
        raise ValueError("expected denominator and squares")
    den = doc["denominator"]
    if type(den) is not int or not 1 <= den <= 10**12:
        raise ValueError("denominator must be an integer from 1 to 10^12")
    sq = doc["squares"]
    if not isinstance(sq,list) or len(sq) != 19:
        raise ValueError("expected exactly nineteen squares")
    polygons = []
    area = None
    for entry in sq:
        if not isinstance(entry,list) or len(entry) != 4 or any(type(z) is not int for z in entry):
            raise ValueError("square must be [anchor_x, anchor_y, side_x, side_y]")
        x,y,a,b = entry
        if not (0 <= x < den and 0 <= y < den and abs(a) <= den and abs(b) <= den):
            raise ValueError("anchor must be canonical and side bounded")
        new_area = a*a+b*b
        if new_area == 0 or 19*new_area > den*den or (area is not None and new_area != area):
            raise ValueError("nonpositive, unequal, or geometrically impossible square size")
        area = new_area
        polygons.append((((x,y),(x+a,y+b),(x-b,y+a),(x+a-b,y+a+b)),((a,b),(-b,a))))
    # Extent from the anchor in either coordinate <= |a|+|b| <= den*sqrt(2/19).
    # Two vertices therefore differ by <den in their anchor-relative offsets.
    # Anchors differ by <den; any translation of magnitude >=2 in a coordinate separates.
    for i,(points,axes) in enumerate(polygons):
        for j in range(i,len(polygons)):
            other,other_axes=polygons[j]
            bounds = [(axis,projection(points,axis),projection(other,axis)) for axis in axes+other_axes]
            for dx,dy in OFFSETS:
                if i == j and dx == dy == 0:
                    continue
                for (u,v),(lo,hi),(lo2,hi2) in bounds:
                    shift=den*(u*dx+v*dy)
                    if hi <= lo2+shift or hi2+shift <= lo:
                        break  # boundary contact allowed; interiors are disjoint
                else:
                    raise ValueError(f"squares {i} and {j} have overlapping interiors at translation {(dx,dy)}")
    return (10**9 * 19 * area) // (den*den)


def controls(doc):
    yield {"denominator":doc["denominator"],"squares":[doc["squares"][1]]+doc["squares"][1:]}
    squares=[[2*i,10,2,0] for i in range(17)]+[[0,0,2,0],[39,0,2,0]]
    yield {"denominator":40,"squares":squares}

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
