#!/usr/bin/env python3
"""Exact verifier for linear [44, 7] codes over GF(9) with large minimum distance.

GF(9) is F_3[w] / (w^2 + 2w + 2). The element b0 + b1*w, with b0 and b1 in {0, 1, 2}, is
written as the integer b0 + 3*b1. So 0, 1, 2 are the prime field F_3, 3 stands for w, addition
works digit by digit mod 3, and the powers w^0, ..., w^7 are 1, 3, 4, 7, 2, 6, 8, 5.

A witness gives 7 generator rows of 44 such integers. It is accepted when the rows are linearly
independent over GF(9); metric_value is then the minimum Hamming weight over all 9^7 - 1 nonzero
codewords, so larger is better. Pinned baseline: minimum distance 31 (arXiv:2611.14433,
Theorem 1).

The minimum is exact. A codeword and its 8 nonzero scalar multiples have the same weight, so it
is enough to visit one message in each class of scalar multiples: the (9^7 - 1) / 8 = 597871
messages whose first nonzero coefficient is 1. Every one of them is visited.

Zero third-party dependencies, integer arithmetic only. Never relies on `assert`, so the
rejection controls stay active under `python -O`.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

Q = 9
N = 44
K = 7
BASELINE = 31
BASELINE_MIN_WEIGHT_WORDS = 2352
MAX_BYTES = 100_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "cochinescu_2026_q9_n44_k7_d31.json"


def _is_strict_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r} is not allowed")


def gf9_add(a: int, b: int) -> int:
    """Sum in GF(9): the two base-3 digits are added mod 3."""
    return (a % 3 + b % 3) % 3 + 3 * ((a // 3 + b // 3) % 3)


def gf9_mul(a: int, b: int) -> int:
    """Product in GF(9) = F_3[w] / (w^2 + 2w + 2), where w^2 = w + 1."""
    a0, a1, b0, b1 = a % 3, a // 3, b % 3, b // 3
    top = a1 * b1  # coefficient of w^2, which is rewritten as w + 1
    return (a0 * b0 + top) % 3 + 3 * ((a0 * b1 + a1 * b0 + top) % 3)


ADD = [[gf9_add(a, b) for b in range(Q)] for a in range(Q)]
MUL = [[gf9_mul(a, b) for b in range(Q)] for a in range(Q)]
NEG = [MUL[2][a] for a in range(Q)]  # 2 is -1
INV = [0] + [next(b for b in range(1, Q) if MUL[a][b] == 1) for a in range(1, Q)]


def rank(rows: list[list[int]]) -> int:
    """Rank over GF(9) by Gaussian elimination."""
    mat = [list(r) for r in rows]
    width = len(mat[0]) if mat else 0
    rk = 0
    for col in range(width):
        pivot = next((i for i in range(rk, len(mat)) if mat[i][col]), None)
        if pivot is None:
            continue
        mat[rk], mat[pivot] = mat[pivot], mat[rk]
        scale = MUL[INV[mat[rk][col]]]
        mat[rk] = [scale[x] for x in mat[rk]]
        for i in range(len(mat)):
            if i != rk and mat[i][col]:
                times = MUL[NEG[mat[i][col]]]
                mat[i] = [ADD[x][times[y]] for x, y in zip(mat[i], mat[rk])]
        rk += 1
        if rk == len(mat):
            break
    return rk


def _span(rows: list[list[int]], n: int) -> list[list[int]]:
    """All 9^len(rows) combinations of the rows, the zero combination first."""
    words = [[0] * n]
    for row in rows:
        multiples = [[MUL[s][x] for x in row] for s in range(Q)]
        words = [[ADD[x][y] for x, y in zip(word, mult)] for word in words for mult in multiples]
    return words


def _normalised(rows: list[list[int]], n: int) -> list[list[int]]:
    """Combinations of the rows whose first nonzero coefficient is 1: (9^len(rows) - 1) / 8 words."""
    words = []
    for i, row in enumerate(rows):
        words.extend([ADD[x][y] for x, y in zip(row, rest)] for rest in _span(rows[i + 1:], n))
    return words


def min_weight(rows: list[list[int]], n: int) -> tuple[int, int]:
    """Return (minimum weight, number of words of that weight) over all nonzero messages.

    One message per class of scalar multiples is visited (first nonzero coefficient 1); the
    count is multiplied by 8 at the end. A nonzero message that maps to the zero word gives
    minimum weight 0, so dependent rows are caught.

    The rows are split into a head and a tail. A normalised message either has a nonzero,
    normalised head part and any tail part, or a zero head part and a normalised tail part.
    For the first kind the weight of head + tail is counted with one AND: coordinate i of a
    head word with value x sets bit 9*i + x, coordinate i of a tail word with value y sets bit
    9*i + (-y), and the two bits meet exactly when x + y = 0 in GF(9).
    """
    head, tail = rows[: len(rows) // 2], rows[len(rows) // 2:]
    best = n + 1
    count = 0
    for word in _normalised(tail, n):
        w = n - word.count(0)
        if w < best:
            best, count = w, 1
        elif w == best:
            count += 1
    shifts = [Q * i for i in range(n)]
    tail_masks = [sum(1 << (s + NEG[y]) for s, y in zip(shifts, word)) for word in _span(tail, n)]
    for word in _normalised(head, n):
        mask = sum(1 << (s + x) for s, x in zip(shifts, word))
        zeros = [(mask & t).bit_count() for t in tail_masks]
        most = max(zeros)
        if n - most < best:
            best, count = n - most, zeros.count(most)
        elif n - most == best:
            count += zeros.count(most)
    return best, (Q - 1) * count


def _naive_min_weight(rows: list[list[int]], n: int) -> tuple[int, int]:
    """Slow reference for the self-test: every nonzero message, one table lookup at a time."""
    best = n + 1
    count = 0
    for message in itertools.product(range(Q), repeat=len(rows)):
        if not any(message):
            continue
        w = 0
        for j in range(n):
            x = 0
            for coeff, row in zip(message, rows):
                x = ADD[x][MUL[coeff][row[j]]]
            if x:
                w += 1
        if w < best:
            best, count = w, 1
        elif w == best:
            count += 1
    return best, count


def _parse(doc: Any) -> tuple[str, list[list[int]]]:
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    for key, want in (("q", Q), ("n", N), ("k", K)):
        if not _is_strict_int(doc.get(key)) or doc[key] != want:
            return f"{key} must be the exact integer {want}", []
    raw = doc.get("generator")
    if not isinstance(raw, list) or len(raw) != K:
        return f"generator must be a list of exactly {K} rows", []
    for r in raw:
        if not isinstance(r, list) or len(r) != N:
            return f"every row must be a list of exactly {N} field elements", []
        if any(not _is_strict_int(x) or not 0 <= x < Q for x in r):
            return f"every entry must be an exact integer in 0..{Q - 1}", []
    return "", raw


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a [44, 7] generator matrix over GF(9). Returns (ok, errors, minimum distance)."""
    err, rows = _parse(doc)
    if err:
        return False, [err], 0
    if rank(rows) != K:
        return False, [f"the {K} rows must be linearly independent over GF(9)"], 0
    d, _ = min_weight(rows, N)
    if d <= 0:
        return False, ["a nonzero message gives the zero codeword"], 0
    return True, [], d


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _field_error() -> str:
    """Check the GF(9) tables against the field axioms and the stated representation."""
    elems = range(Q)
    if MUL[3][3] != 4 or ADD[ADD[MUL[3][3]][MUL[2][3]]][2] != 0:
        return "w^2 must equal w + 1, so that w^2 + 2w + 2 = 0"
    powers = [1]
    for _ in range(8):
        powers.append(MUL[powers[-1]][3])
    if powers != [1, 3, 4, 7, 2, 6, 8, 5, 1]:
        return "powers of w are wrong"
    for a, b, c in itertools.product(elems, repeat=3):
        if ADD[a][b] != ADD[b][a] or ADD[ADD[a][b]][c] != ADD[a][ADD[b][c]]:
            return "GF(9) addition is not commutative and associative"
        if MUL[a][b] != MUL[b][a] or MUL[MUL[a][b]][c] != MUL[a][MUL[b][c]]:
            return "GF(9) multiplication is not commutative and associative"
        if MUL[a][ADD[b][c]] != ADD[MUL[a][b]][MUL[a][c]]:
            return "GF(9) multiplication does not distribute over addition"
    for a in elems:
        if ADD[a][0] != a or MUL[a][1] != a or ADD[a][NEG[a]] != 0 or ADD[ADD[a][a]][a] != 0:
            return "GF(9) has a wrong zero, identity, negative or characteristic"
        if a and (MUL[a][INV[a]] != 1 or any(MUL[a][b] == 0 for b in range(1, Q))):
            return "GF(9) has a wrong inverse or a zero divisor"
    return ""


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _field_error()
    if err:
        return fail(err)
    powers = [1, 3, 4, 7, 2, 6, 8, 5]

    # Small exact cases. The [8, 3, 6] Reed-Solomon code over GF(9) is MDS: 8 * C(8, 6) = 224 words of weight 6.
    rs = [[powers[(i * j) % 8] for i in range(8)] for j in range(3)]
    if min_weight(rs, 8) != (6, 224) or _naive_min_weight(rs, 8) != (6, 224):
        return fail("the [8,3] Reed-Solomon code must have minimum distance 6 with 224 minimum words")
    if min_weight(rs + [[ADD[MUL[4][x]][MUL[7][y]] for x, y in zip(rs[0], rs[1])]], 8)[0] != 0:
        return fail("dependent rows must give minimum weight 0")
    if rank(rs) != 3 or rank(rs + [[ADD[MUL[4][x]][MUL[7][y]] for x, y in zip(rs[0], rs[1])]]) != 3:
        return fail("rank of the Reed-Solomon rows is wrong")
    if min_weight([[1, 0, 0], [0, 1, 0], [0, 0, 1]], 3) != (1, 24):
        return fail("the full space GF(9)^3 must have 24 words of weight 1")
    if min_weight([[3, 0, 5, 5]], 4) != (3, 8) or min_weight([[1, 2, 3, 4], [0, 0, 0, 7]], 4) != (1, 8):
        return fail("codes of dimension 1 and 2 are counted wrongly")

    baseline, err = _load(BASELINE_PATH)
    if err:
        return fail(err)
    ok, errs, val = verify_candidate(baseline)
    if not ok or val != BASELINE:
        return fail(f"baseline: ok={ok}, val={val}, errs={errs}")
    rows = baseline["generator"]
    if min_weight(rows, N) != (BASELINE, BASELINE_MIN_WEIGHT_WORDS):
        return fail(f"the baseline must have {BASELINE_MIN_WEIGHT_WORDS} words of weight {BASELINE}")
    if beats_baseline(val):
        return fail("baseline counted as an improvement")

    # The fast count must agree with the slow reference on subcodes of the baseline.
    sub3 = [rows[0], rows[3], rows[6]]
    sub4 = [r[20:38] for r in rows[2:6]]
    if min_weight(sub3, N) != _naive_min_weight(sub3, N) or min_weight(sub4, 18) != _naive_min_weight(sub4, 18):
        return fail("fast and slow weight counts disagree on a subcode of the baseline")

    def clone() -> Any:
        return json.loads(json.dumps(baseline))

    # The representation matters. The paper prints 0 for zero and the digit e for w^(e-1); feeding
    # those digits in as if they were the integers b0 + 3*b1 gives a different code, of minimum
    # distance 27 with 16 minimum words (also found by an independent full enumeration).
    digit_of = {0: 0, **{p: e + 1 for e, p in enumerate(powers)}}
    doc = clone()
    doc["generator"] = [[digit_of[x] for x in r] for r in rows]
    ok, _, wrong = verify_candidate(doc)
    if not ok or wrong != 27 or min_weight(doc["generator"], N) != (27, 16) or beats_baseline(wrong):
        return fail("the paper's digit notation read as integers must give minimum distance 27, not the baseline")

    negatives: dict[str, Any] = {}
    doc = clone()
    doc["generator"][0] = list(doc["generator"][1])
    negatives["repeated row"] = doc

    doc = clone()
    g = doc["generator"]
    g[0] = [ADD[MUL[3][x]][MUL[5][y]] for x, y in zip(g[1], g[6])]
    negatives["row that is a GF(9) combination of two others"] = doc

    doc = clone()
    g = doc["generator"]
    g[6] = [MUL[7][x] for x in g[2]]
    negatives["row that is a scalar multiple of another"] = doc

    doc = clone()
    doc["generator"][0] = [0] * N
    negatives["zero row"] = doc

    doc = clone()
    doc["generator"].pop()
    negatives["only 6 rows"] = doc

    doc = clone()
    doc["generator"].append([1] * N)
    negatives["8 rows"] = doc

    doc = clone()
    doc["generator"][0].append(1)
    negatives["row too long"] = doc

    doc = clone()
    doc["generator"][0].pop()
    negatives["row too short"] = doc

    doc = clone()
    doc["generator"][0][0] = 9
    negatives["entry 9, outside the field"] = doc

    doc = clone()
    doc["generator"][0][0] = -1
    negatives["negative entry"] = doc

    doc = clone()
    doc["generator"][6][0] = True
    negatives["bool as entry"] = doc

    doc = clone()
    doc["generator"][6][0] = 1.0
    negatives["float as entry"] = doc

    doc = clone()
    doc["generator"][6][0] = "1"
    negatives["string as entry"] = doc

    doc = clone()
    doc["generator"][0] = "".join(str(x) for x in doc["generator"][0])
    negatives["string as row"] = doc

    doc = clone()
    doc["n"] = 43
    negatives["wrong length parameter"] = doc

    doc = clone()
    doc["q"] = 8
    negatives["wrong field parameter"] = doc

    doc = clone()
    doc["k"] = True
    negatives["bool as dimension parameter"] = doc

    doc = clone()
    del doc["generator"]
    negatives["no generator"] = doc

    negatives["wrong root type"] = [baseline]

    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    print(
        f"OK: baseline with minimum distance {val} verified ({BASELINE_MIN_WEIGHT_WORDS} words of that weight), "
        f"field and small-code checks passed, {len(negatives)} rejection controls rejected."
    )
    return 0


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        with path.open("rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        doc = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_no_nonfinite,
        )
        return doc, ""
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        return None, f"cannot read {path}: {exc}"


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
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness (value {val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
