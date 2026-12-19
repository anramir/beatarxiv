#!/usr/bin/env python3
"""Exact verifier for one-fold covering designs C(36, 6, 2).

Checks that a list of distinct 6-element blocks on {1, ..., 36} covers every one of the
C(36, 2) = 630 unordered pairs of points at least once. metric_value is the number of
blocks (smaller is better). Pinned baseline: 46 blocks (Arhan Canli / Quantavane, Nov 2026,
CC BY 4.0, Lean 4 kernel-verified, improving the prior record of 47).

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so every check stays active under `python3 -I -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

V = 36
K = 6
T = 2
TOTAL_PAIRS = V * (V - 1) // 2  # 630
BASELINE = 46
MAX_BLOCKS = 1000
MAX_BYTES = 1_000_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_b46.json"
ALLOWED_ROOT_KEYS = frozenset({"v", "k", "t", "blocks"})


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
    """Verify a (36, 6, 2) covering design. Returns (ok, errors, block_count)."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    extra = sorted(str(k) for k in doc if k not in ALLOWED_ROOT_KEYS)
    if extra:
        return False, [f"unexpected root keys: {extra}"], 0

    for key, want in (("v", V), ("k", K), ("t", T)):
        val = doc.get(key)
        if not _is_strict_int(val) or val != want:
            return False, [f"{key} must be the exact integer {want}"], 0

    blocks = doc.get("blocks")
    if type(blocks) is not list or not blocks:
        return False, ["blocks must be a non-empty list"], 0
    if len(blocks) > MAX_BLOCKS:
        return False, [f"at most {MAX_BLOCKS} blocks allowed (resource cap)"], 0

    seen_blocks: set[tuple[int, ...]] = set()
    covered: set[tuple[int, int]] = set()
    for b_idx, block in enumerate(blocks):
        if type(block) is not list or len(block) != K:
            return False, [f"blocks[{b_idx}] must be a list of exactly {K} integers"], 0
        pts: list[int] = []
        for p_idx, pt in enumerate(block):
            if not _is_strict_int(pt) or not (1 <= pt <= V):
                return False, [f"blocks[{b_idx}][{p_idx}]={pt!r} must be an integer in 1..{V}"], 0
            pts.append(pt)
        if len(set(pts)) != K:
            return False, [f"blocks[{b_idx}] contains duplicate points"], 0
        canon = tuple(sorted(pts))
        if canon in seen_blocks:
            return False, [f"blocks[{b_idx}] duplicates an earlier block"], 0
        seen_blocks.add(canon)
        for i in range(K):
            pi = canon[i]
            for j in range(i + 1, K):
                covered.add((pi, canon[j]))

    if len(covered) != TOTAL_PAIRS:
        for i in range(1, V + 1):
            for j in range(i + 1, V + 1):
                if (i, j) not in covered:
                    return (
                        False,
                        [f"pair ({i}, {j}) is not covered ({len(covered)}/{TOTAL_PAIRS} pairs covered)"],
                        0,
                    )
        return False, [f"only {len(covered)}/{TOTAL_PAIRS} pairs covered"], 0

    return True, [], len(blocks)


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

    # Negative control 1: drop one block (leaves uncovered pair)
    bad_drop = clone()
    bad_drop["blocks"].pop()
    # Negative control 2: duplicate block
    bad_dup = clone()
    bad_dup["blocks"].append(list(bad_dup["blocks"][0]))
    # Negative control 3: duplicate point inside a block
    bad_pt_dup = clone()
    bad_pt_dup["blocks"][0][1] = bad_pt_dup["blocks"][0][0]
    # Negative control 4: 0-indexed point out of range
    bad_zero = clone()
    bad_zero["blocks"][0][0] = 0
    # Negative control 5: block size 7 instead of 6
    bad_k = clone()
    bad_k["blocks"][0].append(36)
    # Negative control 6: bool as point
    bad_bool = clone()
    bad_bool["blocks"][0][0] = True
    # Negative control 7: extra key
    bad_extra = clone()
    bad_extra["metric_value"] = 1

    negatives = {
        "dropped one block": bad_drop,
        "duplicate block": bad_dup,
        "duplicate point in block": bad_pt_dup,
        "point 0 out of range": bad_zero,
        "oversized block": bad_k,
        "bool as point": bad_bool,
        "extra key": bad_extra,
        "root is list": [baseline],
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            print(f"SELF-TEST FAILED: negative control accepted: {name}", file=sys.stderr)
            return 1

    print(f"OK: self-test passed (pinned baseline {BASELINE} blocks covers all {TOTAL_PAIRS} pairs, {len(negatives)} negative controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to candidate JSON covering design.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative controls.")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless block count < {BASELINE} (paper baseline only).",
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
        print(f"ERROR: valid covering design ({val} blocks) does not beat baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
