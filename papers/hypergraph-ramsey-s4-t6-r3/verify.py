#!/usr/bin/env python3
"""Exact verifier for the two-color 3-uniform Ramsey number R(4,6;3).

A witness colors every 3-subset of {0, ..., n-1} with 0 or 1 so that no 4 vertices have all
four of their triples colored 0 and no 6 vertices have all twenty of their triples colored 1.
Such a coloring on n vertices proves R(4,6;3) >= n + 1; the metric is n.  Baseline: the
70-vertex coloring C_70 of Lysenstoen (arXiv:2611.25143v1, Theorem 1 and Proposition 6).

The search is exhaustive over all vertex subsets and assumes no symmetry of the coloring.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from itertools import combinations
from math import comb
from pathlib import Path
from typing import Any

FORBIDDEN_0 = 4  # no 4 vertices with every triple colored 0
FORBIDDEN_1 = 6  # no 6 vertices with every triple colored 1
BASELINE = 70  # vertices of the pinned coloring (proves R(4,6;3) >= 71)
MAX_VERTICES = 80  # resource cap: bounds the exhaustive search
MAX_BYTES = 200_000  # resource cap: 80 vertices need 82,160 color characters
ROOT = Path(__file__).resolve().parent
BASELINE_FILE = ROOT / "data" / "baseline.json"
PINS_FILE = ROOT / "data" / "pins.json"
# SHA-256 of the 54,740-character color string of C_70, as printed in Section 8 of the paper.
PAPER_COLORS_SHA256 = "f7c37ea5e0b72ad3773b13c0a291697f336998170931f208f6588352ce31c662"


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


def _upper_masks(n: int, colors: str) -> tuple[list[list[int]], list[list[int]]]:
    """Return (rows0, rows1): rowsC[u][v], for u < v, is the bitmask of all w > v such that
    the triple {u, v, w} has color C.  Triples are read in combinations(range(n), 3) order."""
    rows0 = [[0] * n for _ in range(n)]
    rows1 = [[0] * n for _ in range(n)]
    for (u, v, w), ch in zip(combinations(range(n), 3), colors):
        if ch == "1":
            rows1[u][v] |= 1 << w
        else:
            rows0[u][v] |= 1 << w
    return rows0, rows1


def _extend(rows: list[list[int]], clique: list[int], crows: list[list[int]], cand: int, size: int) -> list[int] | None:
    """Grow `clique` (increasing vertices, every triple inside it in the class) to `size`.

    `cand` is the bitmask of all w > clique[-1] such that clique + [w] still has every triple
    in the class; `crows` is [rows[u] for u in clique]."""
    missing = size - len(clique)
    if missing == 1:
        if cand:
            return clique + [(cand & -cand).bit_length() - 1]
        return None
    rest = cand
    while rest.bit_count() >= missing:
        low = rest & -rest
        w = low.bit_length() - 1
        rest ^= low
        # x stays a candidate iff x > w, clique + [x] is fine, and {u, w, x} is in the class
        # for every u already chosen; then every triple of clique + [w, x] is in the class.
        nxt = rest
        for row in crows:
            nxt &= row[w]
        if missing == 2:
            if nxt:
                return clique + [w, (nxt & -nxt).bit_length() - 1]
        elif nxt.bit_count() >= missing - 1:
            hit = _extend(rows, clique + [w], crows + [rows[w]], nxt, size)
            if hit is not None:
                return hit
    return None


def _find_monochromatic(rows: list[list[int]], n: int, size: int) -> list[int] | None:
    """Return `size` vertices whose triples all lie in the class described by `rows`, or None.

    Every pair u < v is tried as the two smallest vertices, so the search is complete for any
    coloring.  `size` must be at least 3."""
    if n < size:
        return None
    for u in range(n):
        row_u = rows[u]
        for v in range(u + 1, n):
            cand = row_u[v]
            if cand.bit_count() >= size - 2:
                hit = _extend(rows, [u, v], [row_u, rows[v]], cand, size)
                if hit is not None:
                    return hit
    return None


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check validity only. Returns (ok, errors, metric_value = number of vertices)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0
    n = doc.get("vertices")
    colors = doc.get("colors")
    if not _is_strict_int(n) or not 1 <= n <= MAX_VERTICES:
        return False, [f"vertices must be an exact integer in 1..{MAX_VERTICES} (resource cap)"], 0
    if not isinstance(colors, str):
        return False, ["colors must be a string of 0s and 1s"], 0
    if len(colors) != comb(n, 3):
        return False, [f"colors must have exactly C({n},3) = {comb(n, 3)} characters, got {len(colors)}"], 0
    if colors.replace("0", "").replace("1", ""):
        return False, ["colors may contain only the characters 0 and 1"], 0
    rows0, rows1 = _upper_masks(n, colors)
    bad = _find_monochromatic(rows0, n, FORBIDDEN_0)
    if bad is not None:
        return False, [f"vertices {bad} have every triple colored 0 (color-0 {FORBIDDEN_0}-set)"], 0
    bad = _find_monochromatic(rows1, n, FORBIDDEN_1)
    if bad is not None:
        return False, [f"vertices {bad} have every triple colored 1 (color-1 {FORBIDDEN_1}-set)"], 0
    return True, [], n


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def _load_bytes(path: Path) -> bytes:
    if not path.is_file():
        raise OSError("not a regular file")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    return data


def _parse(data: bytes) -> Any:
    text = data.decode("utf-8", errors="strict")
    return json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def _recolor(n: int, colors: str, subset: tuple[int, ...], color: str) -> str:
    """Return `colors` with every triple inside `subset` set to `color`."""
    inside = set(subset)
    out = list(colors)
    for i, triple in enumerate(combinations(range(n), 3)):
        if inside.issuperset(triple):
            out[i] = color
    return "".join(out)


def _restrict(n: int, colors: str, keep: int) -> str:
    """Return the coloring induced on vertices 0..keep-1."""
    return "".join(ch for (_, _, w), ch in zip(combinations(range(n), 3), colors) if w < keep)


def self_test() -> int:
    try:
        raw = _load_bytes(BASELINE_FILE)
        pins = _parse(_load_bytes(PINS_FILE))
        doc = _parse(raw)
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"SELF-TEST FAILED: cannot load pinned data: {exc}", file=sys.stderr)
        return 1
    if not isinstance(pins, dict) or not isinstance(pins.get("files"), dict):
        print("SELF-TEST FAILED: data/pins.json has no files table", file=sys.stderr)
        return 1
    if hashlib.sha256(raw).hexdigest() != pins["files"].get("data/baseline.json"):
        print("SELF-TEST FAILED: data/baseline.json does not match its pinned SHA-256", file=sys.stderr)
        return 1
    ok, errs, val = verify_candidate(doc)
    if not ok or val != BASELINE:
        print(f"SELF-TEST FAILED (baseline): ok={ok} val={val} errs={errs}", file=sys.stderr)
        return 1
    n = doc["vertices"]
    colors = doc["colors"]
    if hashlib.sha256(colors.encode("ascii")).hexdigest() != PAPER_COLORS_SHA256:
        print("SELF-TEST FAILED: baseline color string differs from the digest printed in the paper", file=sys.stderr)
        return 1
    if beats_baseline(val):
        print("SELF-TEST FAILED: the baseline counted as an improvement", file=sys.stderr)
        return 1

    # Positive control: an induced sub-coloring of a valid coloring is valid.
    small = {"vertices": 40, "colors": _restrict(n, colors, 40)}
    ok, errs, val = verify_candidate(small)
    if not ok or val != 40 or beats_baseline(val):
        print(f"SELF-TEST FAILED (induced 40-vertex coloring): ok={ok} val={val} errs={errs}", file=sys.stderr)
        return 1

    last = tuple(range(n - FORBIDDEN_1, n))
    negatives = {
        "4 vertices, all triples 0": {"vertices": 4, "colors": "0000"},
        "6 vertices, all triples 1": {"vertices": 6, "colors": "1" * 20},
        "color-0 4-set planted on vertices 11, 29, 47, 69": {
            "vertices": n, "colors": _recolor(n, colors, (11, 29, 47, 69), "0")},
        "color-1 6-set planted on the last six vertices": {
            "vertices": n, "colors": _recolor(n, colors, last, "1")},
        "one color missing (off by one)": {"vertices": n, "colors": colors[:-1]},
        "vertex count off by one": {"vertices": n + 1, "colors": colors},
        "bool as int": {"vertices": True, "colors": ""},
        "float vertex count": {"vertices": 70.0, "colors": colors},
        "character other than 0 or 1": {"vertices": 3, "colors": "2"},
        "underscore inside the color string": {"vertices": 4, "colors": "1_01"},
        "colors as a list": {"vertices": 4, "colors": [1, 0, 1, 1]},
        "over the vertex cap": {
            "vertices": MAX_VERTICES + 1, "colors": "0" * comb(MAX_VERTICES + 1, 3)},
        "wrong root type": [n, colors],
    }
    for name, bad_doc in negatives.items():
        if verify_candidate(bad_doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1
    print(f"OK: pinned {BASELINE}-vertex coloring verified (R(4,6;3) >= {BASELINE + 1}), "
          f"{len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help="Fail unless the witness beats the pinned paper baseline "
             "(not the live record; scripts/check_witness.py checks that).",
    )
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON or use --self-test")
    try:
        doc = _parse(_load_bytes(args.candidate))
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1
    ok, errs, val = verify_candidate(doc)
    if not ok:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness ({val} vertices) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
