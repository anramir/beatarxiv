#!/usr/bin/env python3
"""Exact verifier for binary covering codes of length 16 and covering radius 3 (K_2(16, 3)).

Checks that every one of the 2^16 = 65,536 binary words in {0, 1}^16 lies within Hamming
distance 3 of at least one listed codeword. metric_value is the number of codewords
(smaller is better). Pinned baseline: 180 codewords (Arhan Canli / Quantavane, Dec 2026,
CC BY 4.0, Lean 4 verified, improving Keri's 1995 upper bound of 192).

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so every check stays active under `python3 -I -O`.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

Q = 2
N = 16
RADIUS = 3
SPACE_SIZE = 1 << N  # 65,536
BASELINE = 180
MAX_CODEWORDS = 4096
MAX_BYTES = 2_000_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_m180.json"
ALLOWED_ROOT_KEYS = frozenset({"q", "n", "r", "codewords"})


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


def _ball_offsets() -> list[int]:
    offsets = [0]
    for w in range(1, RADIUS + 1):
        for comb in itertools.combinations(range(N), w):
            m = 0
            for b in comb:
                m |= 1 << b
            offsets.append(m)
    return offsets


BALL_OFFSETS = _ball_offsets()


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a binary covering code for K_2(16, 3). Returns (ok, errors, size)."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    extra = sorted(str(k) for k in doc if k not in ALLOWED_ROOT_KEYS)
    if extra:
        return False, [f"unexpected root keys: {extra}"], 0

    for key, want in (("q", Q), ("n", N), ("r", RADIUS)):
        val = doc.get(key)
        if not _is_strict_int(val) or val != want:
            return False, [f"{key} must be the exact integer {want}"], 0

    raw_words = doc.get("codewords")
    if type(raw_words) is not list or not raw_words:
        return False, ["codewords must be a non-empty list"], 0
    if len(raw_words) > MAX_CODEWORDS:
        return False, [f"at most {MAX_CODEWORDS} codewords allowed (resource cap)"], 0

    words: list[int] = []
    seen: set[int] = set()
    for idx, item in enumerate(raw_words):
        if type(item) is str:
            if len(item) != N or not (set(item) <= {"0", "1"}):
                return False, [f"codewords[{idx}] must be a {N}-bit 0/1 string"], 0
            val = int(item, 2)
        elif _is_strict_int(item):
            if not (0 <= item < SPACE_SIZE):
                return False, [f"codewords[{idx}] integer out of range 0..{SPACE_SIZE - 1}"], 0
            val = item
        else:
            return False, [f"codewords[{idx}] must be a {N}-bit string or exact integer"], 0
        if val in seen:
            return False, [f"codewords[{idx}] is a duplicate codeword"], 0
        seen.add(val)
        words.append(val)

    covered = bytearray(SPACE_SIZE)
    for w in words:
        for off in BALL_OFFSETS:
            covered[w ^ off] = 1

    uncovered = covered.find(0)
    if uncovered != -1:
        return (
            False,
            [f"word {uncovered:016b} is not within Hamming distance {RADIUS} of any codeword"],
            0,
        )

    return True, [], len(words)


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

    # Negative control 1: drop one codeword (must leave uncovered words)
    bad_drop = clone()
    bad_drop["codewords"].pop()
    # Negative control 2: duplicate a codeword
    bad_dup = clone()
    bad_dup["codewords"].append(bad_dup["codewords"][0])
    # Negative control 3: wrong length codeword
    bad_len = clone()
    bad_len["codewords"][0] = "0" * 15
    # Negative control 4: bool as parameter
    bad_bool_q = clone()
    bad_bool_q["q"] = True
    # Negative control 5: bool as codeword
    bad_bool_w = clone()
    bad_bool_w["codewords"][0] = False
    # Negative control 6: wrong n
    bad_n = clone()
    bad_n["n"] = 15
    # Negative control 7: extra key
    bad_extra = clone()
    bad_extra["metric_value"] = 1

    negatives = {
        "dropped one codeword": bad_drop,
        "duplicate codeword": bad_dup,
        "15-bit codeword": bad_len,
        "bool q parameter": bad_bool_q,
        "bool codeword": bad_bool_w,
        "wrong n": bad_n,
        "extra key": bad_extra,
        "root is list": [baseline],
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            print(f"SELF-TEST FAILED: negative control accepted: {name}", file=sys.stderr)
            return 1

    print(f"OK: self-test passed (pinned baseline {BASELINE} words covers all {SPACE_SIZE} vectors, {len(negatives)} negative controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to candidate JSON code.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative controls.")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless size < {BASELINE} (paper baseline only).",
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
        print(f"ERROR: valid code ({val} words) does not beat baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
