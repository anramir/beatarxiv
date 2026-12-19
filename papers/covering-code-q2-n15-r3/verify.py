#!/usr/bin/env python3
"""Exact verifier for binary covering codes of length 15 and covering radius 3 (K_2(15, 3)).

Checks that every one of the 2^15 = 32,768 binary words in {0, 1}^15 lies within Hamming
distance 3 of at least one listed codeword. metric_value is the number of codewords
(smaller is better). Pinned baseline: 104 codewords (Quantavane / Arhan Canli, Dec 2026,
CC BY 4.0, improving the 1988 Honkala-Hamalainen upper bound of 112).
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

Q = 2
N = 15
RADIUS = 3
SPACE_SIZE = 1 << N  # 32,768
BASELINE = 104
MAX_CODEWORDS = 2048
MAX_BYTES = 2_000_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_m104.json"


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


def _ball_masks(n: int, radius: int) -> list[int]:
    bits = [1 << i for i in range(n)]
    masks = [0]
    for r in range(1, radius + 1):
        for comb in itertools.combinations(bits, r):
            m = 0
            for b in comb:
                m |= b
            masks.append(m)
    return masks


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a binary code of length 15 with covering radius at most 3. Returns (ok, errors, size)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0

    for key, want in (("q", Q), ("n", N), ("radius", RADIUS)):
        if not _is_strict_int(doc.get(key)) or doc[key] != want:
            return False, [f"{key} must be the exact integer {want}"], 0

    raw = doc.get("codewords")
    if not isinstance(raw, list) or not raw:
        return False, ["codewords must be a non-empty list"], 0
    if len(raw) > MAX_CODEWORDS:
        return False, [f"at most {MAX_CODEWORDS} codewords allowed (resource cap)"], 0

    words: list[int] = []
    seen: set[int] = set()
    for idx, w in enumerate(raw):
        if not isinstance(w, list) or len(w) != N:
            return False, [f"codewords[{idx}] must be a list of {N} binary symbols"], 0
        val = 0
        for b_idx, sym in enumerate(w):
            if not _is_strict_int(sym) or sym not in (0, 1):
                return (
                    False,
                    [f"codewords[{idx}][{b_idx}] must be exact integer 0 or 1"],
                    0,
                )
            val = (val << 1) | sym
        if val in seen:
            return False, ["codewords must be distinct"], 0
        seen.add(val)
        words.append(val)

    covered = bytearray(SPACE_SIZE)
    masks = _ball_masks(N, RADIUS)
    for w in words:
        for m in masks:
            covered[w ^ m] = 1

    missing = covered.find(0)
    if missing != -1:
        bits = [(missing >> (N - 1 - i)) & 1 for i in range(N)]
        return (
            False,
            [f"word {bits} is at Hamming distance more than {RADIUS} from every codeword"],
            0,
        )

    return True, [], len(words)


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def self_test() -> int:
    try:
        baseline_doc = _load_json(BASELINE_PATH)
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"SELF-TEST FAILED (cannot load baseline): {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(baseline_doc)
    if not ok or val != BASELINE:
        print(f"SELF-TEST FAILED (baseline): ok={ok}, val={val}, errs={errs}", file=sys.stderr)
        return 1
    if beats_baseline(val):
        print("SELF-TEST FAILED: baseline counted as an improvement", file=sys.stderr)
        return 1

    def clone() -> Any:
        return json.loads(json.dumps(baseline_doc))

    bad_drop = clone()
    bad_drop["codewords"].pop()

    bad_dup = clone()
    bad_dup["codewords"][0] = list(bad_dup["codewords"][1])

    bad_sym = clone()
    bad_sym["codewords"][0][0] = 2

    bad_bool = clone()
    bad_bool["codewords"][0][0] = True

    bad_len = clone()
    bad_len["codewords"][0] = bad_len["codewords"][0][:-1]

    bad_radius = clone()
    bad_radius["radius"] = 4

    negatives = {
        "one codeword removed": bad_drop,
        "duplicate codeword": bad_dup,
        "symbol out of range": bad_sym,
        "bool as binary symbol": bad_bool,
        "short codeword": bad_len,
        "wrong radius parameter": bad_radius,
        "single zero codeword": {"q": Q, "n": N, "radius": RADIUS, "codewords": [[0] * N]},
        "wrong root type": [baseline_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    print(f"OK: baseline {val} codewords verified, {len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned baseline (< {BASELINE} codewords).",
    )
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        p.error("provide a candidate JSON or use --self-test")
    try:
        doc = _load_json(args.candidate)
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(doc)
    if not ok:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(
            f"ERROR: valid witness ({val} codewords) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
