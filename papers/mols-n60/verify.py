#!/usr/bin/env python3
"""Exact verifier for sets of mutually orthogonal Latin squares (MOLS) of order 60.

A witness is a JSON object {"squares": [S_1, ..., S_m]} with 1 <= m <= 59. It is accepted
when both of the following hold:
  1. Every S_k is a 60 x 60 array of exact integers 0..59 in which every row and every
     column contains each symbol exactly once (a Latin square of order 60).
  2. For every pair k < l, superimposing S_k and S_l gives all 3600 ordered pairs
     (S_k[r][c], S_l[r][c]) exactly once (the two squares are orthogonal).
metric_value is m, the number of squares. A valid witness proves N(60) >= m.

No symmetry, group structure or normal form is assumed: any set of MOLS of order 60 on
the symbols 0..59 is accepted. The cap of 59 squares is the classical bound N(n) <= n - 1.

BASELINE = 6 is the published value: C. D. Rosin, "Improved Lower Bounds for Mutually
Orthogonal Latin Squares (MOLS) at 33 Orders", arXiv:2611.16299v1, Theorem 2.1 and
Table 1, row n = 60 (previous value 5), construction in Section 12. The author's six
squares are pinned in data/baseline.json (SHA-256 in data/pins.json).

Zero third-party dependencies (Python 3.10+ standard library only). Exact integer
checks only. No `assert` is used, so every rejection stays active under `python -O`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from itertools import combinations
from operator import add
from pathlib import Path
from typing import Any

ORDER = 60
CELLS = ORDER * ORDER            # 3600 cells, and 3600 ordered pairs of symbols
MAX_SQUARES = ORDER - 1          # N(n) <= n - 1, so no valid witness has more than 59
BASELINE = 6
# A full set of 59 squares is about 0.62 MB as compact JSON and about 0.83 MB with
# ", " separators, so 2 MB leaves room for whitespace without admitting huge files.
MAX_BYTES = 2_000_000

PROBLEM_DIR = Path(__file__).resolve().parent
PINS_PATH = PROBLEM_DIR / "data" / "pins.json"
BASELINE_REL = "data/baseline.json"
BASELINE_PATH = PROBLEM_DIR / "data" / "baseline.json"

_SYMBOLS = frozenset(range(ORDER))


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r} is not allowed")


def _loads_strict(text: str) -> Any:
    return json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def _flatten_latin(square: Any, k: int) -> tuple[list[int] | None, str]:
    """Return (cells in row-major order, "") for a Latin square, else (None, reason)."""
    if not isinstance(square, list) or len(square) != ORDER:
        return None, f"squares[{k}] must be a list of exactly {ORDER} rows"
    flat: list[int] = []
    for r, row in enumerate(square):
        if not isinstance(row, list) or len(row) != ORDER:
            return None, f"squares[{k}][{r}] must be a list of exactly {ORDER} entries"
        for x in row:
            # `type(x) is int` rejects JSON true/false (bool) and floats such as 1.0.
            if type(x) is not int:
                return None, f"squares[{k}][{r}] has an entry that is not an exact integer"
            if x < 0 or x >= ORDER:
                return None, f"squares[{k}][{r}] has an entry outside 0..{ORDER - 1}"
        if len(set(row)) != ORDER:
            return None, f"squares[{k}] row {r} repeats a symbol"
        flat.extend(row)
    for c in range(ORDER):
        if len(set(flat[c::ORDER])) != ORDER:
            return None, f"squares[{k}] column {c} repeats a symbol"
    return flat, ""


def _orthogonal(scaled_a: list[int], b: list[int]) -> bool:
    """scaled_a holds 60 * a[i]; the codes 60 * a[i] + b[i] must be 3600 distinct values."""
    return len(set(map(add, scaled_a, b))) == CELLS


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check validity only. Returns (ok, errors, metric_value)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0
    if "n" in doc and (type(doc["n"]) is not int or doc["n"] != ORDER):
        return False, [f"optional field n must be the integer {ORDER} when present"], 0
    squares = doc.get("squares")
    if not isinstance(squares, list) or not squares:
        return False, ["squares must be a non-empty list"], 0
    if len(squares) > MAX_SQUARES:
        return False, [f"at most {MAX_SQUARES} squares (N(60) <= 59; also the resource cap)"], 0

    flats: list[list[int]] = []
    for k, square in enumerate(squares):
        flat, reason = _flatten_latin(square, k)
        if flat is None:
            return False, [reason], 0
        flats.append(flat)

    scaled = [[ORDER * x for x in flat] for flat in flats]
    for i, j in combinations(range(len(flats)), 2):
        if not _orthogonal(scaled[i], flats[j]):
            return False, [f"squares[{i}] and squares[{j}] are not orthogonal"], 0
    return True, [], len(flats)


def beats_baseline(value: int) -> bool:
    return value > BASELINE


# ---------------------------------------------------------------------------
# Self-test helpers (small independent constructions used as controls)
# ---------------------------------------------------------------------------

def _cyclic_square(n: int) -> list[list[int]]:
    return [[(r + c) % n for c in range(n)] for r in range(n)]


def _product_pair() -> list[list[list[int]]]:
    """Two orthogonal Latin squares of order 60 = 3 * 4 * 5 by the direct product.

    Over Z_3 and Z_5 use L_a(i, j) = i + a*j with a = 1, 2. Over GF(4), written as
    0..3 with addition = XOR, use L_a(i, j) = i + a*j with a = 1 and a = w, where
    multiplication by w maps 0, 1, 2, 3 to 0, 2, 3, 1. This is independent of the
    published construction and has none of its structure.
    """
    mul_w = (0, 2, 3, 1)
    out = []
    for which in (0, 1):
        a = 1 + which
        square = []
        for r in range(ORDER):
            r3, r4, r5 = r % 3, (r // 3) % 4, r // 12
            row = []
            for c in range(ORDER):
                c3, c4, c5 = c % 3, (c // 3) % 4, c // 12
                v3 = (r3 + a * c3) % 3
                v4 = r4 ^ (c4 if which == 0 else mul_w[c4])
                v5 = (r5 + a * c5) % 5
                row.append(v3 + 3 * v4 + 12 * v5)
            square.append(row)
        out.append(square)
    return out


def _copy(squares: list[list[list[int]]]) -> list[list[list[Any]]]:
    return [[row[:] for row in square] for square in squares]


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    try:
        pins = _loads_strict(PINS_PATH.read_text(encoding="utf-8"))
        raw = BASELINE_PATH.read_bytes()
        if hashlib.sha256(raw).hexdigest() != pins["files"][BASELINE_REL]:
            return fail("data/baseline.json does not match its SHA-256 pin")
        doc = _loads_strict(raw.decode("utf-8"))
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        return fail(f"cannot load the pinned baseline: {exc}")

    ok, errs, value = verify_candidate(doc)
    if not ok or value != BASELINE:
        return fail(f"pinned baseline rejected or wrong value: {errs} {value}")
    if beats_baseline(value):
        return fail("the baseline counted as an improvement")
    base = doc["squares"]

    # Positive controls that do not share the published structure.
    ok, errs, value = verify_candidate({"squares": _product_pair()})
    if not ok or value != 2:
        return fail(f"direct-product pair of order 60 rejected: {errs}")
    ok, errs, value = verify_candidate({"squares": [_cyclic_square(ORDER)]})
    if not ok or value != 1:
        return fail(f"single cyclic Latin square rejected: {errs}")
    ok, errs, value = verify_candidate({"n": ORDER, "squares": base[1:]})
    if not ok or value != BASELINE - 1:
        return fail(f"five of the six pinned squares rejected: {errs}")

    negatives: dict[str, Any] = {}

    bad = _copy(base)
    bad[0][0][0] = bad[0][0][1]
    negatives["repeated symbol in a row"] = {"squares": bad}

    bad = _copy(base)
    bad[2] = [bad[2][0][:] for _ in range(ORDER)]
    negatives["rows fine but columns constant"] = {"squares": bad}

    bad = _copy(base)
    bad[3][5][bad[3][5].index(1)] = True
    negatives["JSON true used as 1"] = {"squares": bad}

    bad = _copy(base)
    bad[3][5][bad[3][5].index(0)] = False
    negatives["JSON false used as 0"] = {"squares": bad}

    bad = _copy(base)
    bad[4][7][bad[4][7].index(1)] = 1.0
    negatives["float 1.0 used as 1"] = {"squares": bad}

    bad = _copy(base)
    bad[1] = [[ORDER if x == 0 else x for x in row] for row in bad[1]]
    negatives["symbol 60 in place of 0 (off by one)"] = {"squares": bad}

    bad = _copy(base)
    bad[1] = [[x - 1 for x in row] for row in bad[1]]
    negatives["symbols -1..58"] = {"squares": bad}

    negatives["the same square twice"] = {"squares": [base[0], base[0]]}

    relabel = [[(x + 1) % ORDER for x in row] for row in base[0]]
    negatives["a square and a relabelled copy of it"] = {"squares": [base[0], relabel]}

    bad = _copy(base)
    bad[5][0], bad[5][1] = bad[5][1], bad[5][0]
    negatives["two rows of one square swapped (still Latin, not orthogonal)"] = {"squares": bad}

    bad = _copy(base)
    bad[5] = [list(col) for col in zip(*bad[0])]
    negatives["transpose of square 0 as a sixth square"] = {"squares": bad}

    negatives["seven squares made by repeating one"] = {"squares": base + [base[0]]}
    negatives["sixty squares (over the cap)"] = {"squares": [base[0]] * ORDER}
    negatives["cyclic square of order 59"] = {"squares": [_cyclic_square(ORDER - 1)]}
    negatives["61 rows"] = {"squares": [base[0] + [base[0][0]]]}
    negatives["row of 61 entries"] = {"squares": [[row + [0] for row in base[0]]]}
    negatives["empty list of squares"] = {"squares": []}
    negatives["squares missing"] = {}
    negatives["root is a list"] = base
    negatives["squares given as an object"] = {"squares": {"0": base[0]}}
    negatives["declared order 59"] = {"n": ORDER - 1, "squares": base}
    negatives["declared order true"] = {"n": True, "squares": base}

    for name, candidate in negatives.items():
        if verify_candidate(candidate)[0]:
            return fail(f"negative control '{name}' was accepted")

    # The two swapped-row and transpose controls must fail on orthogonality, not on shape:
    # each altered square is still a Latin square when checked alone.
    swapped = _copy(base)[5]
    swapped[0], swapped[1] = swapped[1], swapped[0]
    if verify_candidate({"squares": [swapped]}) != (True, [], 1):
        return fail("row-swapped square should be Latin when checked alone")

    # Strict JSON loading: duplicate keys and non-finite constants are refused.
    for name, text in (
        ("duplicate key", '{"squares": [], "squares": []}'),
        ("NaN", '{"squares": NaN}'),
        ("Infinity", '{"squares": [Infinity]}'),
    ):
        try:
            _loads_strict(text)
        except ValueError:
            continue
        return fail(f"strict JSON loader accepted {name}")

    print(
        f"OK: pinned baseline verified ({BASELINE} MOLS of order {ORDER}); 3 other valid "
        f"witnesses accepted; {len(negatives) + 4} rejection controls rejected."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Verify a set of mutually orthogonal Latin squares of order 60.")
    p.add_argument("candidate", nargs="?", type=Path, help="Path to the candidate JSON file.")
    p.add_argument("--self-test", action="store_true",
                   help="Check the pinned baseline and the built-in rejection controls.")
    p.add_argument("--require-improvement", action="store_true",
                   help="Fail unless the witness has more than 6 squares. Compares with the "
                        "pinned paper baseline only; scripts/check_witness.py compares with "
                        "the live record.")
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        p.error("provide a candidate JSON or use --self-test")
    try:
        if not args.candidate.is_file():
            print(f"ERROR: {args.candidate} is not a regular file", file=sys.stderr)
            return 1
        if args.candidate.stat().st_size > MAX_BYTES:
            print(f"ERROR: {args.candidate} exceeds {MAX_BYTES} bytes", file=sys.stderr)
            return 1
        with args.candidate.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            print(f"ERROR: {args.candidate} exceeds {MAX_BYTES} bytes", file=sys.stderr)
            return 1
        doc = _loads_strict(data.decode("utf-8", errors="strict"))
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1
    try:
        ok, errs, val = verify_candidate(doc)
    except (TypeError, ValueError, OverflowError, RecursionError, MemoryError) as exc:
        print(f"ERROR: malformed witness: {exc}", file=sys.stderr)
        return 1
    if not ok:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness ({val} squares) does not beat the paper baseline {BASELINE}",
              file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
