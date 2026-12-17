#!/usr/bin/env python3
"""Exact verifier for (n, k) difference triangle sets with n = 4 rows and k = 7.

An (n, k) difference triangle set (DTS) is a list of n rows. Row i is a strictly
increasing list of integers 0 = a_i0 < a_i1 < ... < a_ik. Take every difference
a_ij - a_ih with h < j inside each row: that gives n * k * (k + 1) / 2 positive
integers, and all of them must be different, across the whole array and not only
inside one row. (A single row with this property is a Golomb ruler.)

The scope is the largest entry of the array. Smaller is better; m(n, k) denotes
the smallest possible scope.

A candidate file lists each row WITHOUT its leading zero, the way the source
paper prints them: {"rows": [[a_11, ..., a_1k], ..., [a_n1, ..., a_nk]]}.

Zero third-party dependencies (Python 3.10+ standard library only). Every number
is a Python integer; there is no floating point anywhere. The verifier never
relies on `assert`, so every check stays active under `python -O`.

Usage:
    python3 -I -O verify.py --self-test
    python3 -I -O verify.py candidate.json
    python3 -I -O verify.py --require-improvement candidate.json
    python3 -I -O verify.py --check-baseline candidate.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

NROWS = 4
K = 7
PAPER_BASELINE = 134
# SHA-256 of the pinned baseline array in canonical text form (see `canonical_text`).
# The pinned array has the paper's scope (134) but is not byte-for-byte the paper's array:
# rows 1-3 are from arXiv:2502.19517v2 Appendix A, row 4 was completed by a search.
BASELINE_SHA256 = "c38bff15ccafc2834bc861d009e731cfef56899969dad540c8889911b729d003"
TRIVIAL_LOWER_BOUND = NROWS * K * (K + 1) // 2

PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_REL = "data/dts_n4_k7_s134_rows123_paper_row4_search.json"
BASELINE_PATH = PROBLEM_DIR / BASELINE_REL
PINS_PATH = PROBLEM_DIR / "data" / "pins.json"

MAX_BYTES = 8192
MAX_ENTRY = 100_000
MAX_META_CHARS = 300
META_KEYS = ("source", "url", "notes")
ALLOWED_KEYS = frozenset(("rows",) + META_KEYS)


def _is_strict_int(x: Any) -> bool:
    return type(x) is int


def check_dts(rows: Any, nrows: int, k: int) -> tuple[list[str], int]:
    """Check an (nrows, k) DTS given without leading zeros. Returns (errors, scope)."""
    if type(rows) is not list or len(rows) != nrows:
        return [f'"rows" must be a list of exactly {nrows} rows'], 0
    seen: dict[int, tuple[int, int, int]] = {}
    scope = 0
    for r, row in enumerate(rows):
        if type(row) is not list or len(row) != k:
            return [f"row {r} must be a list of exactly {k} integers (leading zero omitted)"], 0
        for x in row:
            if not _is_strict_int(x):
                return [f"row {r} contains a value that is not an exact integer: {x!r}"], 0
            if x < 1 or x > MAX_ENTRY:
                return [f"row {r} entry {x} is outside 1..{MAX_ENTRY}"], 0
        marks = [0] + row
        for j in range(1, k + 1):
            if not marks[j - 1] < marks[j]:
                return [f"row {r} is not strictly increasing at position {j - 1}"], 0
        for j in range(1, k + 1):
            for h in range(j):
                d = marks[j] - marks[h]
                if d in seen:
                    pr, ph, pj = seen[d]
                    return [
                        f"difference {d} appears twice: row {pr} marks {ph},{pj} and row {r} marks {h},{j}"
                    ], 0
                seen[d] = (r, h, j)
        if row[-1] > scope:
            scope = row[-1]
    if len(seen) != nrows * k * (k + 1) // 2:
        return ["internal count of differences is wrong"], 0
    return [], scope


def canonical_text(rows: list[list[int]]) -> str:
    """Rows sorted in increasing order, entries joined by "," and rows by ";"."""
    return ";".join(",".join(str(x) for x in row) for row in sorted(rows))


def rows_sha256(rows: list[list[int]]) -> str:
    return hashlib.sha256(canonical_text(rows).encode("ascii")).hexdigest()


def verify_candidate(doc: Any, require_improvement: bool = False) -> tuple[bool, list[str], int]:
    """Return (ok, errors, scope). `ok` is True only for a valid (NROWS, K) DTS."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    extra = sorted(str(key) for key in doc if key not in ALLOWED_KEYS)
    if extra:
        return False, [f"unexpected keys: {extra}"], 0
    for key in META_KEYS:
        if key in doc and (type(doc[key]) is not str or len(doc[key]) > MAX_META_CHARS):
            return False, [f"{key} must be a string of at most {MAX_META_CHARS} characters"], 0
    errors, scope = check_dts(doc.get("rows"), NROWS, K)
    if errors:
        return False, errors, 0
    if require_improvement and not scope < PAPER_BASELINE:
        errors.append(f"scope {scope} does not strictly beat the paper baseline {PAPER_BASELINE}")
    return not errors, errors, scope


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate key {key!r}")
        out[key] = value
    return out


def _reject_constant(name: str) -> Any:
    raise ValueError(f"non-finite number {name} is not allowed")


def _reject_float(text: str) -> Any:
    raise ValueError(f"non-integer number {text} is not allowed")


def parse_json_bytes(raw: bytes) -> tuple[Any, str]:
    """Parse candidate bytes strictly. Returns (doc, error); error is "" on success."""
    if len(raw) > MAX_BYTES:
        return None, f"file is larger than {MAX_BYTES} bytes"
    try:
        text = raw.decode("utf-8", errors="strict")
        doc = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_constant,
            parse_float=_reject_float,
        )
    except (ValueError, UnicodeDecodeError, RecursionError) as exc:
        return None, f"not valid JSON: {exc}"
    return doc, ""


def load_candidate(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"file is larger than {MAX_BYTES} bytes"
        with open(path, "rb") as fh:
            raw = fh.read(MAX_BYTES + 1)
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    return parse_json_bytes(raw)


def _fail(msg: str) -> int:
    print(f"SELFTEST FAILED: {msg}", file=sys.stderr)
    return 1


def _exists_2_2_with_scope(scope: int) -> bool:
    """Exhaustive search: is there a (2, 2) DTS whose largest entry is at most `scope`?"""
    pairs = [[a, b] for a in range(1, scope + 1) for b in range(a + 1, scope + 1)]
    for first in pairs:
        for second in pairs:
            if not check_dts([first, second], 2, 2)[0]:
                return True
    return False


def self_test() -> int:
    # 1. Pinned files are intact.
    try:
        pins = json.loads(PINS_PATH.read_text(encoding="utf-8"))["files"]
        for rel, expected in sorted(pins.items()):
            actual = hashlib.sha256((PROBLEM_DIR / rel).read_bytes()).hexdigest()
            if actual != expected:
                return _fail(f"SHA-256 mismatch for {rel}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return _fail(f"cannot read pinned data: {exc}")
    if BASELINE_REL not in pins:
        return _fail(f"pins.json must pin {BASELINE_REL}")
    if PAPER_BASELINE < TRIVIAL_LOWER_BOUND:
        return _fail("baseline is below the counting bound n*k*(k+1)/2, which is impossible")

    # 2. The difference check reproduces small known facts.
    if check_dts([[1, 4, 9, 11]], 1, 4) != ([], 11):
        return _fail("the Golomb ruler 0,1,4,9,11 must be a (1,4) DTS of scope 11")
    if check_dts([[1, 7], [2, 5]], 2, 2) != ([], 7):
        return _fail("rows 0,1,7 and 0,2,5 must be a (2,2) DTS of scope 7")
    if _exists_2_2_with_scope(6) or not _exists_2_2_with_scope(7):
        return _fail("exhaustive search must find m(2,2) = 7")

    # 3. The pinned baseline witness verifies with exactly the paper's baseline scope.
    doc, err = load_candidate(BASELINE_PATH)
    if err:
        return _fail(f"baseline witness: {err}")
    ok, errs, scope = verify_candidate(doc)
    if not ok or scope != PAPER_BASELINE:
        return _fail(f"baseline witness must verify with scope {PAPER_BASELINE}: {errs} {scope}")
    rows = doc["rows"]
    if rows_sha256(rows) != BASELINE_SHA256:
        return _fail("baseline witness SHA-256 disagrees with BASELINE_SHA256")
    ok, _, scope_rev = verify_candidate({"rows": rows[::-1]})
    if not ok or scope_rev != scope or rows_sha256(rows[::-1]) != rows_sha256(rows):
        return _fail("reordering rows must keep the scope and the canonical hash")

    # 4. Negative controls: each of these must be rejected.
    if verify_candidate(doc, require_improvement=True)[0]:
        return _fail("the baseline witness passed --require-improvement")

    def variant(r: int, c: int, value: Any) -> dict[str, Any]:
        new_rows = [list(row) for row in rows]
        new_rows[r][c] = value
        return {"rows": new_rows}

    # Copy a difference from row 1 into row 0: last entry := previous entry + (first gap of row 1).
    clash = variant(0, K - 1, rows[0][K - 2] + rows[1][0])
    rejected: list[tuple[str, Any]] = [
        ("repeated difference across rows", clash),
        ("duplicated row", {"rows": [rows[0]] + rows[:-1]}),
        ("one row missing", {"rows": rows[:-1]}),
        ("one row too many", {"rows": rows + [[x + 5000 for x in rows[0]]]}),
        ("row one entry short", {"rows": [rows[0][:-1]] + rows[1:]}),
        ("explicit leading zero", {"rows": [[0] + rows[0][:-1]] + rows[1:]}),
        ("row not increasing", {"rows": [rows[0][::-1]] + rows[1:]}),
        ("equal neighbours", variant(0, 1, rows[0][0])),
        ("boolean entry", variant(0, 0, True)),
        ("float entry", variant(0, 0, float(rows[0][0]))),
        ("string entry", variant(0, 0, str(rows[0][0]))),
        ("negative entry", variant(0, 0, -rows[0][0])),
        ("oversized entry", variant(0, K - 1, MAX_ENTRY + 1)),
        ("rows is a tuple-like string", {"rows": canonical_text(rows)}),
        ("missing rows", {"source": "x"}),
        ("extra key", {"rows": rows, "scope": 1}),
        ("claimed score key", {"rows": rows, "metric_value": 1}),
        ("non-string metadata", {"rows": rows, "notes": 5}),
        ("root is a list", rows),
        ("root is null", None),
    ]
    for name, bad in rejected:
        if verify_candidate(bad)[0]:
            return _fail(f"negative control accepted: {name}")
    body = json.dumps(rows)
    raw_controls = [
        ("duplicate key", ('{"rows": ' + body + ', "rows": ' + body + "}").encode()),
        ("float literal", ('{"rows": ' + body.replace("[[", "[[1.0, ", 1) + "}").encode()),
        ("exponent literal", b'{"rows": [[1e2]]}'),
        ("NaN constant", b'{"rows": NaN}'),
        ("truncated JSON", b'{"rows": [[1, 2'),
        ("invalid UTF-8", b'{"rows": "\xff"}'),
        ("deep nesting", b"[" * 3000),
        ("oversized file", b'{"rows": [' + b" " * MAX_BYTES + b"]}"),
    ]
    for name, raw in raw_controls:
        bad_doc, err = parse_json_bytes(raw)
        if not err:
            return _fail(f"negative control parsed: {name}")
    print(
        f"OK: self-test passed (n={NROWS}, k={K}, pinned baseline scope {PAPER_BASELINE}, "
        f"{len(rejected) + len(raw_controls) + 1} negative controls rejected)."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=f"Exact ({NROWS},{K}) difference triangle set verifier.")
    parser.add_argument("candidate", nargs="?", type=Path, help='JSON file {"rows": [[...], ...]}')
    parser.add_argument("--self-test", action="store_true", help="run built-in positive and negative checks")
    parser.add_argument("--require-improvement", action="store_true",
                        help=f"also require scope < {PAPER_BASELINE} (the paper baseline)")
    parser.add_argument("--check-baseline", action="store_true",
                        help="require the candidate to be the pinned baseline witness (SHA-256 match) with the baseline scope")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.print_usage(sys.stderr)
        return 2
    doc, err = load_candidate(args.candidate)
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1
    ok, errors, scope = verify_candidate(doc, require_improvement=args.require_improvement)
    if ok and args.check_baseline:
        if rows_sha256(doc["rows"]) != BASELINE_SHA256:
            ok, errors = False, ["array is not the pinned baseline witness (SHA-256 mismatch)"]
        elif scope != PAPER_BASELINE:
            ok, errors = False, [f"pinned witness has scope {scope}, expected {PAPER_BASELINE}"]
    if not ok:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(json.dumps({
        "verified": True,
        "metric_value": scope,
        "metric_name": "dts_scope",
        "n": NROWS,
        "k": K,
        "differences_checked": NROWS * K * (K + 1) // 2,
        "paper_baseline": PAPER_BASELINE,
        "beats_paper_baseline": scope < PAPER_BASELINE,
        "rows_sha256": rows_sha256(doc["rows"]),
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
