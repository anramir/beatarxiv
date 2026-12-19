#!/usr/bin/env python3
"""Exact verifier for doubly periodic binary 2x7 Hamming-radius-2 torus window covering.

Checks that a rectangular binary torus of dimensions H x W (H >= 2, W >= 7) covers all
2^14 = 16,384 oriented 2 x 7 binary patterns within Hamming distance 2 via its wrapped
2 x 7 windows. Pinned baseline: 506 cells (23 x 22 torus; Chee, Etzion, Ta, Vu,
arXiv:2502.08424v2, Construction 5 & Example 26).
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 506
WIN_H = 2
WIN_W = 7
RADIUS = 2
WIN_BITS = WIN_H * WIN_W  # 14
SPACE_SIZE = 1 << WIN_BITS  # 16,384
MAX_BYTES = 1_048_576
MAX_AREA = 16_384
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline.json"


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


def _ball_masks() -> list[int]:
    single = [1 << i for i in range(WIN_BITS)]
    masks = [0] + single
    for a, b in itertools.combinations(single, 2):
        masks.append(a | b)
    return masks


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a doubly periodic binary tile for (2x7, 2) window covering. Returns (ok, errors, area)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0
    if set(doc.keys()) != {"rows"}:
        return False, ["JSON object must contain only the 'rows' key"], 0

    rows = doc.get("rows")
    if not isinstance(rows, list) or len(rows) < WIN_H:
        return False, [f"rows must be a list of at least {WIN_H} binary strings"], 0
    if len(rows) > MAX_AREA // WIN_W:
        return False, ["too many rows (resource cap)"], 0
    if not isinstance(rows[0], str):
        return False, ["each row must be a binary string over '0' and '1'"], 0

    h = len(rows)
    w = len(rows[0])
    if w < WIN_W:
        return False, [f"tile width must be at least {WIN_W}"], 0
    if h * w > MAX_AREA:
        return False, [f"tile area {h * w} exceeds cap {MAX_AREA}"], 0

    for idx, row in enumerate(rows):
        if not isinstance(row, str) or len(row) != w:
            return False, [f"rows[{idx}] must be a string of length {w}"], 0
        if any(ch not in ("0", "1") for ch in row):
            return False, [f"rows[{idx}] must contain only '0' and '1'"], 0

    windows: set[int] = set()
    for i, top_raw in enumerate(rows):
        bot_raw = rows[(i + 1) % h]
        top = top_raw + top_raw[: WIN_W - 1]
        bot = bot_raw + bot_raw[: WIN_W - 1]
        for j in range(w):
            windows.add(int(top[j : j + WIN_W] + bot[j : j + WIN_W], 2))

    covered = bytearray(SPACE_SIZE)
    masks = _ball_masks()
    for pat in windows:
        for m in masks:
            covered[pat ^ m] = 1

    missing = covered.find(0)
    if missing != -1:
        return (
            False,
            [f"uncovered 14-bit row-major 2x7 window {missing:0{WIN_BITS}b}"],
            0,
        )

    return True, [], h * w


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

    rows = baseline_doc["rows"]
    negatives: dict[str, Any] = {
        "all-zero tile": {"rows": ["0" * len(s) for s in rows]},
        "jagged row length": {"rows": rows[:-1] + [rows[-1][:-1]]},
        "width too narrow": {"rows": ["010101", "101010"]},
        "height too short": {"rows": [rows[0]]},
        "non-binary character": {"rows": ["2" + rows[0][1:]] + rows[1:]},
        "extra root key": {"rows": rows, "extra": 1},
        "wrong root type": [baseline_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    print(f"OK: baseline area {val} verified, {len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned paper baseline (< {BASELINE} cells).",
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
            f"ERROR: valid witness (area {val}) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
