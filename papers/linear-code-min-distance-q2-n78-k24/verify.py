#!/usr/bin/env python3
"""Exact verifier for binary linear [78, 24] codes with large minimum distance.

A witness gives 24 generator rows as bit strings of length 78. It is accepted when the rows
are linearly independent over F_2; metric_value is then the minimum Hamming weight over all
2^24 - 1 nonzero codewords, computed by full enumeration, so larger is better. Published
baseline: minimum distance 24 (arXiv:2412.15551, Table 1, row v_2). The upstream file carries
no licence, so only a SHA-256 of the baseline code is pinned here; see README.md.

The enumeration makes no assumption about the code. Every codeword is a ^ b with a in the span
of the first 12 rows and b in the span of the last 12 rows, and all 2^12 * 2^12 pairs are
visited; only the empty combination is left out.

Zero third-party dependencies, integer arithmetic only. Never relies on `assert`, so the
rejection controls stay active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from itertools import repeat
from operator import xor
from pathlib import Path
from typing import Any

Q = 2
N = 78
K = 24
BASELINE = 24
MAX_BYTES = 100_000
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_RECORD = PROBLEM_DIR / "data" / "baseline.json"
BASELINE_SHA256 = "6c463a151cc0b2ea6b6cffb148a6784c818dbed5c069e77b3ed2e0a88e4eb046"
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_d17.json"
EXAMPLE_VALUE = 17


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


def reduced_basis(rows: list[int], n: int) -> list[int]:
    """Reduced row echelon form over F_2 (pivots taken from the most significant bit down)."""
    basis: list[int] = []
    rows = list(rows)
    for bit in range(n - 1, -1, -1):
        mask = 1 << bit
        pivot = next((r for r in rows if r & mask), None)
        if pivot is None:
            continue
        rows.remove(pivot)
        rows = [r ^ pivot if r & mask else r for r in rows]
        basis = [b ^ pivot if b & mask else b for b in basis]
        basis.append(pivot)
    return basis


def span(rows: list[int]) -> list[int]:
    """All 2^len(rows) XOR combinations; entry i is the XOR of the rows picked by the bits of i."""
    out = [0]
    for r in rows:
        out += [x ^ r for x in out]
    return out


def min_distance(rows: list[int]) -> int:
    """Minimum Hamming weight over all 2^k - 1 non-empty XOR combinations of the k rows.

    Full enumeration with no assumption on the rows: a combination picks a subset of the first
    k // 2 rows (XOR a) and a subset of the other rows (XOR b), and every pair of subsets is
    visited exactly once. Only the pair of two empty subsets is skipped, and it is skipped by
    position, not by value, so dependent rows give 0. Returns -1 for an empty list of rows.
    """
    half = len(rows) // 2
    left = span(rows[:half])
    right = span(rows[half:])
    weight = int.bit_count
    # Empty subset on the left: every non-empty subset on the right.
    best = min(map(weight, right[1:]), default=-1)
    # Non-empty subset on the left: every subset on the right, the empty one included.
    for a in left[1:]:
        w = min(map(weight, map(xor, repeat(a), right)))
        if best < 0 or w < best:
            best = w
    return best


def min_distance_gray(rows: list[int]) -> int:
    """Slow reference used by the self-test: Gray-code walk through all non-empty combinations."""
    word = 0
    best = -1
    for i in range(1, 1 << len(rows)):
        word ^= rows[(i & -i).bit_length() - 1]
        w = word.bit_count()
        if best < 0 or w < best:
            best = w
    return best


def _parse(doc: Any) -> tuple[str, list[int]]:
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    for key, want in (("q", Q), ("n", N), ("k", K)):
        if not _is_strict_int(doc.get(key)) or doc[key] != want:
            return f"{key} must be the exact integer {want}", []
    raw = doc.get("generator")
    if not isinstance(raw, list) or len(raw) != K:
        return f"generator must be a list of exactly {K} rows", []
    rows: list[int] = []
    for r in raw:
        if not isinstance(r, str) or len(r) != N or any(c not in "01" for c in r):
            return f"every row must be a string of exactly {N} characters 0 or 1", []
        rows.append(int(r, 2))
    if len(reduced_basis(rows, N)) != K:
        return f"the {K} rows must be linearly independent over F_2", []
    return "", rows


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a binary [78, 24] generator matrix. Returns (ok, errors, minimum distance)."""
    err, rows = _parse(doc)
    if err:
        return False, [err], 0
    d = min_distance(rows)
    if d < 1:
        # Cannot happen after the rank check; kept so a zero codeword can never be accepted.
        return False, [f"the {K} rows must be linearly independent over F_2"], 0
    return True, [], d


def canonical_sha256(doc: Any) -> str:
    """SHA-256 of the code itself: its reduced row echelon basis, one 78-bit row per line.

    Any generator matrix of the same code (same coordinate order) gives the same digest.
    """
    _, rows = _parse(doc)
    text = "\n".join(format(r, f"0{N}b") for r in reduced_basis(rows, N))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _decode(raw: bytes) -> tuple[Any, str]:
    """Strict JSON decoding: size cap, UTF-8, no duplicate keys, no NaN or Infinity."""
    if len(raw) > MAX_BYTES:
        return None, f"input exceeds {MAX_BYTES} bytes"
    try:
        doc = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_no_nonfinite,
        )
    except (ValueError, RecursionError) as exc:  # UnicodeDecodeError is a ValueError
        return None, f"not valid JSON for this verifier: {type(exc).__name__}: {str(exc)[:200]}"
    return doc, ""


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        with path.open("rb") as handle:
            raw = handle.read(MAX_BYTES + 1)
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    doc, err = _decode(raw)
    if err:
        return None, f"cannot read {path}: {err}"
    return doc, ""


def _check_record() -> str:
    """The pinned baseline record must agree with the constants in this file."""
    record, err = _load(BASELINE_RECORD)
    if err:
        return err
    if not isinstance(record, dict):
        return "data/baseline.json must be a JSON object"
    for key, want in (("q", Q), ("n", N), ("k", K), ("value", BASELINE)):
        if not _is_strict_int(record.get(key)) or record[key] != want:
            return f"data/baseline.json disagrees with this file on {key!r}"
    if record.get("witness_sha256") != BASELINE_SHA256:
        return "data/baseline.json disagrees with BASELINE_SHA256"
    return ""


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _check_record()
    if err:
        return fail(err)

    # Small exact cases: the [7,4,3] Hamming code, its [8,4,4] extension, repetition codes.
    ham = [0b1000011, 0b0100101, 0b0010110, 0b0001111]
    ext = [(r << 1) | (r.bit_count() & 1) for r in ham]
    if min_distance(ham) != 3 or min_distance(ext) != 4 or min_distance([0b11111]) != 5:
        return fail("small codes must have minimum distances 3, 4 and 5")
    if min_distance([0b11, 0b01]) != 1 or min_distance([]) != -1:
        return fail("the full space F_2^2 has minimum distance 1 and no rows give -1")
    if min_distance(ham + [ham[0] ^ ham[1]]) != 0 or min_distance([ham[2], ham[2]]) != 0:
        return fail("dependent rows must give minimum weight 0")
    if min_distance([ham[0], ham[0], ham[1], ham[3]]) != 0 or min_distance([ham[0], ham[1], ham[3], ham[3]]) != 0:
        return fail("rows that are dependent inside one half must give minimum weight 0")
    if len(reduced_basis(ham + [ham[0] ^ ham[1]], 7)) != 4 or reduced_basis([0b110, 0b011], 3) != [0b101, 0b011]:
        return fail("row reduction over F_2 is wrong")
    if span([0b01, 0b10, 0b11]) != [0, 1, 2, 3, 3, 2, 1, 0]:
        return fail("span must list the XOR of every subset of the rows")

    # Strict decoding: duplicate keys, non-finite constants, bad UTF-8, deep nesting, size.
    bad_inputs = {
        "duplicate key": b'{"q": 2, "q": 2, "n": 78, "k": 24, "generator": []}',
        "NaN": b'{"q": NaN}',
        "Infinity": b'{"q": 2, "n": Infinity}',
        "minus Infinity": b'{"q": 2, "n": -Infinity}',
        "invalid UTF-8": b'{"q": 2, "note": "\xff\xfe"}',
        "truncated": b'{"q": 2, "n": 78',
        "deep nesting": b"[" * 90_000,
        "integer with too many digits": b'{"q": ' + b"9" * 5000 + b"}",
        "oversized input": b" " * (MAX_BYTES + 1),
    }
    for name, raw in bad_inputs.items():
        if not _decode(raw)[1]:
            return fail(f"malformed input '{name}' was decoded without an error")
    if _decode(b'{"q": 2}') != ({"q": 2}, ""):
        return fail("a plain JSON object must decode")

    example, err = _load(EXAMPLE_PATH)
    if err:
        return fail(err)
    err, example_rows = _parse(example)
    if err:
        return fail(f"example witness: {err}")
    # The fast scan and the Gray-code reference must agree on subcodes of the example,
    # with even and odd numbers of rows.
    for take in (1, 2, 9, 12, 13):
        sub = example_rows[-take:]
        if min_distance(sub) != min_distance_gray(sub):
            return fail(f"fast scan and Gray-code reference disagree on a subcode of dimension {take}")
    ok, errs, val = verify_candidate(example)
    if not ok or val != EXAMPLE_VALUE:
        return fail(f"example witness: ok={ok}, val={val}, errs={errs}")
    if beats_baseline(val) or canonical_sha256(example) == BASELINE_SHA256:
        return fail("the example witness must be below the baseline and must not be the baseline")
    if beats_baseline(BASELINE) or not beats_baseline(BASELINE + 1):
        return fail("only values above the baseline count as an improvement")

    def clone() -> Any:
        return json.loads(json.dumps(example))

    # A different generator matrix of the same code has the same digest.
    doc = clone()
    g = doc["generator"]
    g[0] = format(int(g[0], 2) ^ int(g[1], 2), f"0{N}b")
    g.reverse()
    if canonical_sha256(doc) != canonical_sha256(example):
        return fail("the digest must not depend on the choice of generator matrix")
    # A different code has a different digest.
    doc = clone()
    g = doc["generator"]
    g[0] = g[0][:-1] + ("1" if g[0][-1] == "0" else "0")
    if canonical_sha256(doc) == canonical_sha256(example):
        return fail("the digest must change when the code changes")

    negatives: dict[str, Any] = {}
    doc = clone()
    doc["generator"][0] = doc["generator"][1]
    negatives["repeated row"] = doc

    doc = clone()
    g = doc["generator"]
    g[0] = format(int(g[1], 2) ^ int(g[2], 2) ^ int(g[3], 2), f"0{N}b")
    negatives["dependent row"] = doc

    doc = clone()
    doc["generator"][0] = "0" * N
    negatives["zero row"] = doc

    doc = clone()
    doc["generator"].pop()
    negatives["only 23 rows"] = doc

    doc = clone()
    doc["generator"].append("1" * N)
    negatives["25 rows"] = doc

    doc = clone()
    doc["generator"][0] = doc["generator"][0] + "1"
    negatives["row too long"] = doc

    doc = clone()
    doc["generator"][0] = doc["generator"][0][:-1]
    negatives["row too short"] = doc

    doc = clone()
    doc["generator"][0] = "2" + doc["generator"][0][1:]
    negatives["symbol 2 in a row"] = doc

    doc = clone()
    doc["generator"][0] = " " + doc["generator"][0][1:]
    negatives["blank in a row"] = doc

    doc = clone()
    doc["generator"][0] = int(doc["generator"][0], 2)
    negatives["integer as row"] = doc

    doc = clone()
    doc["generator"][0] = [int(c) for c in doc["generator"][0]]
    negatives["list as row"] = doc

    doc = clone()
    doc["generator"] = {str(i): r for i, r in enumerate(doc["generator"])}
    negatives["object as generator"] = doc

    doc = clone()
    del doc["generator"]
    negatives["no generator"] = doc

    doc = clone()
    doc["n"] = 79
    negatives["wrong length parameter"] = doc

    doc = clone()
    doc["k"] = 23
    negatives["wrong dimension parameter"] = doc

    doc = clone()
    doc["q"] = 4
    negatives["wrong field parameter"] = doc

    doc = clone()
    doc["q"] = True
    negatives["bool as parameter"] = doc

    doc = clone()
    doc["n"] = 78.0
    negatives["float as parameter"] = doc

    negatives["wrong root type"] = [example]
    negatives["empty object"] = {}

    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    print(
        f"OK: example code with minimum distance {val} verified by full enumeration "
        f"(baseline {BASELINE} is pinned by SHA-256 only), small codes and strict decoding checked, "
        f"{len(negatives)} rejection controls rejected."
    )
    return 0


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
        help="Also require the witness to be the published baseline itself (matched by SHA-256; see README.md).",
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
    if args.check_baseline and (val != BASELINE or canonical_sha256(doc) != BASELINE_SHA256):
        print("ERROR: valid witness, but it is not the published baseline pinned by SHA-256", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness (value {val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
