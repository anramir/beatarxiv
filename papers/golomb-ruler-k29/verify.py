#!/usr/bin/env python3
"""Exact verifier for 29-mark Golomb rulers (G(29)).

Checks that a candidate JSON file gives 29 strictly increasing integers starting at 0
whose C(29, 2) = 406 pairwise differences are all distinct. metric_value is the ruler
length (the largest mark; smaller is better). Pinned baseline: 623 (Singer 1938
projective plane construction over GF(29), Public Domain; matches Rokicki & Dogon's
live table entry 29 -> 623).

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so every check stays active under `python3 -I -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

K_MARKS = 29
TOTAL_DIFFS = K_MARKS * (K_MARKS - 1) // 2  # 406
BASELINE = 623
MAX_MARK = 1_000_000
MAX_BYTES = 100_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_len623.json"
ALLOWED_ROOT_KEYS = frozenset({"k", "marks"})


def _is_strict_int(x: Any) -> bool:
    return type(x) is int


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r} is not allowed")


def _load_json(path: Path) -> Any:
    if not path.is_file():
        raise ValueError(f"{path} is not a regular file")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"{path} exceeds {MAX_BYTES} bytes")
    with path.open("rb") as fh:
        raw = fh.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"{path} exceeds {MAX_BYTES} bytes")
    return json.loads(
        raw.decode("utf-8"),
        object_pairs_hook=_no_dup_pairs,
        parse_constant=_no_nonfinite,
    )


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a 29-mark Golomb ruler. Returns (ok, errors, length)."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    if set(doc.keys()) != ALLOWED_ROOT_KEYS:
        return False, ["root must have exact keys 'k' and 'marks'"], 0

    k = doc["k"]
    if not _is_strict_int(k) or k != K_MARKS:
        return False, [f"k must be the exact integer {K_MARKS}"], 0

    marks = doc["marks"]
    if type(marks) is not list or len(marks) != K_MARKS:
        return False, [f"marks must be a list of exactly {K_MARKS} integers"], 0

    for idx, m in enumerate(marks):
        if not _is_strict_int(m):
            return False, [f"marks[{idx}]={m!r} must be an exact integer"], 0
        if not (0 <= m <= MAX_MARK):
            return False, [f"marks[{idx}]={m} out of range 0..{MAX_MARK}"], 0

    if marks[0] != 0:
        return False, [f"marks[0] must be 0, got {marks[0]}"], 0

    for idx in range(1, K_MARKS):
        if not marks[idx - 1] < marks[idx]:
            return False, [f"marks must be strictly increasing at index {idx}"], 0

    seen: dict[int, tuple[int, int]] = {}
    for j in range(1, K_MARKS):
        mj = marks[j]
        for i in range(j):
            d = mj - marks[i]
            if d in seen:
                pi, pj = seen[d]
                return (
                    False,
                    [f"repeated difference {d}: marks[{pj}]-marks[{pi}] and marks[{j}]-marks[{i}]"],
                    0,
                )
            seen[d] = (i, j)

    if len(seen) != TOTAL_DIFFS:
        return False, [f"expected {TOTAL_DIFFS} distinct differences, got {len(seen)}"], 0

    return True, [], marks[-1]


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def self_test() -> int:
    try:
        baseline = _load_json(BASELINE_PATH)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"SELF-TEST FAILED: cannot load baseline: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(baseline)
    if not ok or val != BASELINE:
        print(f"SELF-TEST FAILED: baseline check failed: ok={ok}, val={val}, errs={errs}", file=sys.stderr)
        return 1
    if beats_baseline(val) or not beats_baseline(BASELINE - 1):
        print("SELF-TEST FAILED: beats_baseline logic error", file=sys.stderr)
        return 1

    def clone() -> Any:
        return json.loads(json.dumps(baseline))

    # Negative control 1: create repeated difference (make last gap equal to first gap = 3)
    bad_diff = clone()
    bad_diff["marks"][-1] = bad_diff["marks"][-2] + (bad_diff["marks"][1] - bad_diff["marks"][0])
    # Negative control 2: drop one mark
    bad_len = clone()
    bad_len["marks"].pop()
    # Negative control 3: non-zero start
    bad_start = clone()
    bad_start["marks"] = [m + 1 for m in bad_start["marks"]]
    # Negative control 4: unsorted marks
    bad_order = clone()
    bad_order["marks"][1], bad_order["marks"][2] = bad_order["marks"][2], bad_order["marks"][1]
    # Negative control 5: bool as mark
    bad_bool = clone()
    bad_bool["marks"][0] = False
    # Negative control 6: wrong k
    bad_k = clone()
    bad_k["k"] = 28
    # Negative control 7: extra key
    bad_extra = clone()
    bad_extra["length"] = 1

    negatives = {
        "repeated difference": bad_diff,
        "28 marks instead of 29": bad_len,
        "non-zero starting mark": bad_start,
        "unsorted marks": bad_order,
        "bool as mark": bad_bool,
        "wrong k": bad_k,
        "extra key": bad_extra,
        "root is list": [baseline],
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            print(f"SELF-TEST FAILED: negative control accepted: {name}", file=sys.stderr)
            return 1

    print(f"OK: self-test passed (pinned baseline length {BASELINE} with {TOTAL_DIFFS} distinct differences verified, {len(negatives)} negative controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to candidate JSON ruler.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative controls.")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless length < {BASELINE} (paper baseline only).",
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.print_usage(sys.stderr)
        return 2
    try:
        doc = _load_json(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(doc)
    if not ok:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid ruler (length {val}) does not beat baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
