#!/usr/bin/env python3
"""Exact verifier for snake-in-the-box in dimension 10 (longest induced path in the 10-cube).

The corners of the 10-dimensional cube are the integers 0..1023 read as 10-bit strings; two
corners are adjacent when they differ in exactly one bit. A snake is a path along cube edges
that is induced (chordless): its corners are distinct, and two corners of the path are
adjacent in the cube only when they are consecutive on the path. A witness lists the bit
flipped at each step, starting from corner 0. metric_value is the number of steps (edges),
so larger is better. Published baseline: 379 (arXiv:2607.15270, Table 1). The published
length-379 snake is pinned by SHA-256 only, because the authors' record_snakes.csv has no
licence; the self-test runs on a shorter example snake made for this folder. See README.md.

Zero third-party dependencies, integer arithmetic only. Never relies on `assert`, so the
rejection controls stay active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

DIMENSION = 10
BASELINE = 379
MAX_STEPS = (1 << DIMENSION) - 1  # a path through distinct corners has at most 2^10 - 1 edges
MAX_BYTES = 100_000
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_RECORD = PROBLEM_DIR / "data" / "baseline.json"
# Canonical SHA-256 of one published length-379 snake: a row with n = 10 of record_snakes.csv at
# upstream commit 46c7653 (no licence, so the snake itself is not copied here).
BASELINE_SHA256 = "4190c684ba56ab322caa8c3a704dfed1bb095e1fd18e0688e8b0ccf61b55df5f"
PUBLISHED_SHA256 = {
    BASELINE_SHA256: "record_snakes.csv, a row with n = 10 and length 379",
}
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_length201.json"
EXAMPLE_VALUE = 201
# Longest snakes in dimensions 1..4 (OEIS A099155), re-derived by exhaustive search in the self-test.
SMALL_MAXIMA = {1: 1, 2: 2, 3: 4, 4: 7}


def _is_strict_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r} is not allowed")


def check_snake(n: int, steps: list[int]) -> str:
    """Return "" when `steps` (bit positions in 0..n-1, flipped in turn from corner 0) trace a
    snake in the n-cube, else the reason. The caller has already checked the entry types."""
    corner = 0
    position = {0: 0}
    corners = [0]
    for i, bit in enumerate(steps):
        if not 0 <= bit < n:
            return f"step {i} flips bit {bit}, outside 0..{n - 1}"
        corner ^= 1 << bit
        if corner in position:
            return f"corner {corner} is visited twice (after steps {position[corner]} and {i + 1})"
        position[corner] = i + 1
        corners.append(corner)
    for i, c in enumerate(corners):
        for bit in range(n):
            j = position.get(c ^ (1 << bit))
            if j is not None and j != i - 1 and j != i + 1:
                return f"corners {i} and {j} of the path are adjacent in the cube but not consecutive (a chord)"
    return ""


def _parse(doc: Any) -> tuple[str, list[int]]:
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    if not _is_strict_int(doc.get("n")) or doc["n"] != DIMENSION:
        return f"n must be the exact integer {DIMENSION}", []
    steps = doc.get("transitions")
    if not isinstance(steps, list) or not steps:
        return "transitions must be a non-empty list of bit positions", []
    if len(steps) > MAX_STEPS:
        return f"at most {MAX_STEPS} transitions: a path cannot visit more than {MAX_STEPS + 1} corners", []
    for t in steps:
        if not _is_strict_int(t) or not 0 <= t < DIMENSION:
            return f"every transition must be an exact integer in 0..{DIMENSION - 1}", []
    return "", steps


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a snake in the 10-cube. Returns (ok, errors, number of edges)."""
    err, steps = _parse(doc)
    if err:
        return False, [err], 0
    err = check_snake(DIMENSION, steps)
    if err:
        return False, [err], 0
    return True, [], len(steps)


def canonical_sha256(doc: Any) -> str:
    """SHA-256 of a valid witness: the transitions in decimal, joined by single spaces, then a newline."""
    _, steps = _parse(doc)
    return hashlib.sha256((" ".join(str(t) for t in steps) + "\n").encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _longest_snake(n: int) -> int:
    """Exhaustive search for the longest snake in the n-cube, using check_snake as the only test."""
    best = 0
    stack: list[list[int]] = [[0]]  # by symmetry the first step may flip bit 0
    while stack:
        steps = stack.pop()
        if len(steps) > best:
            best = len(steps)
        for bit in range(n):
            longer = steps + [bit]
            if not check_snake(n, longer):
                stack.append(longer)
    return best


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _check_record()
    if err:
        return fail(err)
    # Baseline check. The published length-379 snake is pinned by hash only (see README.md), so
    # the self-test checks the pinned record and the comparison with the baseline value; the
    # snake itself is checked with --check-baseline once rebuilt from the upstream file.
    if beats_baseline(BASELINE) or not beats_baseline(BASELINE + 1):
        return fail("beats_baseline must reject the baseline value and accept the next one")
    if not EXAMPLE_VALUE < BASELINE <= MAX_STEPS:
        return fail("the constants EXAMPLE_VALUE, BASELINE and MAX_STEPS are out of order")

    # The checker alone must reproduce the known optima in small cubes: a checker that is too
    # lax finds a longer "snake", one that is too strict finds a shorter one.
    for n, want in SMALL_MAXIMA.items():
        got = _longest_snake(n)
        if got != want:
            return fail(f"longest snake in dimension {n}: search with check_snake gives {got}, known value {want}")

    example, err = _load(EXAMPLE_PATH)
    if err:
        return fail(err)
    ok, errs, val = verify_candidate(example)
    if not ok or val != EXAMPLE_VALUE:
        return fail(f"example witness: ok={ok}, val={val}, errs={errs}")
    if beats_baseline(val) or canonical_sha256(example) in PUBLISHED_SHA256:
        return fail("the example witness must be shorter than the baseline and must not be the baseline")

    def clone() -> Any:
        return json.loads(json.dumps(example))

    steps = example["transitions"]
    negatives: dict[str, Any] = {}

    doc = clone()
    doc["transitions"].append(steps[-1])
    negatives["last step undone (corner visited twice)"] = doc

    # One more step that lands next to an earlier corner without revisiting any corner.
    chord_step = -1
    for bit in range(DIMENSION):
        if "chord" in check_snake(DIMENSION, steps + [bit]):
            chord_step = bit
            break
    if chord_step < 0:
        return fail("could not build the chord control from the example")
    doc = clone()
    doc["transitions"].append(chord_step)
    negatives["one more step that touches an earlier corner (chord)"] = doc

    negatives["three sides of a square (chord)"] = {"n": DIMENSION, "transitions": [0, 1, 0]}
    negatives["closed square (returns to the start)"] = {"n": DIMENSION, "transitions": [0, 1, 0, 1]}
    negatives["same bit twice"] = {"n": DIMENSION, "transitions": [3, 3]}

    doc = clone()
    doc["transitions"] = steps[:10] + steps[11:]
    negatives["one step deleted from the middle"] = doc

    doc = clone()
    doc["n"] = DIMENSION - 1
    negatives["dimension understated"] = doc

    doc = clone()
    doc["n"] = DIMENSION + 1
    negatives["dimension overstated"] = doc

    doc = clone()
    doc["n"] = float(DIMENSION)
    negatives["dimension as a float"] = doc

    doc = clone()
    doc["transitions"][5] = DIMENSION
    negatives["bit position out of range"] = doc

    doc = clone()
    doc["transitions"][5] = -1
    negatives["negative bit position"] = doc

    doc = clone()
    doc["transitions"][0] = bool(doc["transitions"][0])
    negatives["bool as bit position"] = doc

    doc = clone()
    doc["transitions"][5] = float(doc["transitions"][5])
    negatives["float as bit position"] = doc

    doc = clone()
    doc["transitions"][5] = str(doc["transitions"][5])
    negatives["string as bit position"] = doc

    doc = clone()
    doc["transitions"] = " ".join(str(t) for t in steps)
    negatives["transitions as one string"] = doc

    negatives["no transitions"] = {"n": DIMENSION, "transitions": []}
    negatives["more transitions than the cube has corners"] = {"n": DIMENSION, "transitions": [0, 1] * 512}
    negatives["wrong root type"] = [example]

    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    print(
        f"OK: baseline record ({BASELINE}, pinned by hash) consistent, example snake of length {val} verified, "
        f"optima in dimensions 1..4 reproduced, {len(negatives)} rejection controls rejected."
    )
    return 0


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        doc = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_no_nonfinite,
        )
        return doc, ""
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        return None, f"cannot read {path}: {exc}"


def _check_record() -> str:
    """The pinned baseline record must agree with the constants in this file."""
    record, err = _load(BASELINE_RECORD)
    if err:
        return err
    if not isinstance(record, dict):
        return "data/baseline.json must be a JSON object"
    for key, want in (("dimension", DIMENSION), ("value", BASELINE)):
        if not _is_strict_int(record.get(key)) or record[key] != want:
            return f"data/baseline.json disagrees with this file on {key!r}"
    if record.get("witness_sha256") != BASELINE_SHA256:
        return "data/baseline.json disagrees with BASELINE_SHA256"
    return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned paper baseline {BASELINE}. "
        "scripts/check_witness.py compares with the live record.",
    )
    parser.add_argument(
        "--check-baseline",
        action="store_true",
        help="Also require the witness to be the published length-379 snake pinned by SHA-256: a row of the "
        "authors' record_snakes.csv, rebuilt as README.md describes.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON or use --self-test")

    doc, err = _load(args.candidate)
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1
    ok, errs, val = verify_candidate(doc)
    if not ok:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.check_baseline and (val != BASELINE or canonical_sha256(doc) not in PUBLISHED_SHA256):
        print("ERROR: valid witness, but it is not a published baseline pinned by SHA-256", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness (length {val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
