#!/usr/bin/env python3
"""Exact verifier for the rectilinear crossing number of K_33 (fewest crossings of a straight-line drawing).

A witness is a set of 33 points of the plane with integer coordinates, no three of them on one
line. Joining every two points by a straight segment gives a straight-line (rectilinear)
drawing of the complete graph K_33. metric_value is the number of pairs of segments that cross
at a point interior to both, so smaller is better. Four points in convex position contribute
exactly one such pair (their two diagonals) and four points with one inside the triangle of
the others contribute none, so the same number counts the 4-point subsets in convex position.
The verifier counts both ways with exact integers and requires the two counts to agree.

Published baseline: 14634 crossings (arXiv:2601.09689v1, Section 1, which credits a 33-point
configuration on O. Aichholzer's web page); published lower bound 14626. The point set pinned
for the baseline comes from a repository with no licence, so only its SHA-256 is kept here;
the self-test runs on a weaker example point set made for this folder. See README.md.

Zero third-party dependencies, integer arithmetic only. Never relies on `assert`, so the
rejection controls stay active under `python -O`.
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

N = 33
BASELINE = 14634
MAX_ABS = 10**18  # cap on |coordinate|
MAX_BYTES = 100_000
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_RECORD = PROBLEM_DIR / "data" / "baseline.json"
# Canonical SHA-256 of a 33-point set with 14634 crossings: records/n033.asc of the repository
# rhyschappell/rcn-records at commit c711665 (no licence, so the points are not copied here).
BASELINE_SHA256 = "38a19941fd82b03c82b1b21b08a6f33318b6e64a1b50387c6d0884e86f24eef8"
PUBLISHED_SHA256 = {
    BASELINE_SHA256: "rcn-records records/n033.asc, 14634 crossings",
}
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_cr14652.json"
EXAMPLE_VALUE = 14652
# Rectilinear crossing numbers of K_5 and K_6 (OEIS A014540), re-derived by exhaustive search
# over small grids in the self-test.
SMALL_MINIMA = {5: (4, 1), 6: (5, 3)}  # points: (grid side, fewest crossings)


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


def orient(a: tuple[int, int], b: tuple[int, int], c: tuple[int, int]) -> int:
    """Twice the signed area of the triangle a, b, c: positive when c is left of the line a -> b."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def sign_table(pts: list[tuple[int, int]]) -> tuple[list[list[list[int]]], tuple[int, int, int] | None]:
    """sign[i][j][k] is +1, -1 or 0 with the sign of orient(p_i, p_j, p_k).

    Also returns the first triple of indices on one line (or with a repeated point), or None."""
    n = len(pts)
    sign = [[[0] * n for _ in range(n)] for _ in range(n)]
    flat = None
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                det = orient(pts[i], pts[j], pts[k])
                if det == 0:
                    if flat is None:
                        flat = (i, j, k)
                    continue
                s = 1 if det > 0 else -1
                sign[i][j][k] = sign[j][k][i] = sign[k][i][j] = s
                sign[j][i][k] = sign[i][k][j] = sign[k][j][i] = -s
    return sign, flat


def count_crossing_pairs(sign: list[list[list[int]]], idx: list[int]) -> int:
    """Pairs of segments with four distinct endpoints among `idx` that cross (the definition).

    Segments ab and cd cross exactly when c and d are on opposite sides of the line ab and a and
    b are on opposite sides of the line cd. The points must be in general position."""
    edges = list(combinations(idx, 2))
    total = 0
    for x, (a, b) in enumerate(edges):
        sab = sign[a][b]
        for c, d in edges[x + 1:]:
            if c == a or c == b or d == a or d == b:
                continue
            if sab[c] != sab[d] and sign[c][d][a] != sign[c][d][b]:
                total += 1
    return total


def count_convex_quadruples(sign: list[list[list[int]]], idx: list[int]) -> int:
    """4-subsets of `idx` in convex position.

    For four points in general position the product of the four orientation signs is +1 when
    they are in convex position and -1 when one lies inside the triangle of the other three."""
    total = 0
    for i, j, k, m in combinations(idx, 4):
        if sign[i][j][k] * sign[i][j][m] * sign[i][k][m] * sign[j][k][m] > 0:
            total += 1
    return total


def count_by_triangles(pts: list[tuple[int, int]]) -> int:
    """C(n, 4) minus the number of (point, triangle) pairs with the point inside the triangle.

    A third count, used only in the self-test; it works from the coordinates and does not use
    sign_table. The points must be in general position."""
    n = len(pts)
    inside = 0
    for a, b, c in combinations(range(n), 3):
        pa, pb, pc = pts[a], pts[b], pts[c]
        for p in range(n):
            if p == a or p == b or p == c:
                continue
            o1 = orient(pa, pb, pts[p])
            o2 = orient(pb, pc, pts[p])
            o3 = orient(pc, pa, pts[p])
            if (o1 > 0 and o2 > 0 and o3 > 0) or (o1 < 0 and o2 < 0 and o3 < 0):
                inside += 1
    return comb(n, 4) - inside


def crossings(pts: list[tuple[int, int]]) -> tuple[str, int]:
    """Return ("", number of crossings) for distinct points in general position, else (reason, 0)."""
    if len(set(pts)) != len(pts):
        return "the points must be distinct", 0
    sign, flat = sign_table(pts)
    if flat is not None:
        i, j, k = flat
        return f"points {i}, {j} and {k} (counted from 0) lie on one line", 0
    idx = list(range(len(pts)))
    by_pairs = count_crossing_pairs(sign, idx)
    by_quadruples = count_convex_quadruples(sign, idx)
    if by_pairs != by_quadruples:
        return f"internal error: {by_pairs} crossing pairs but {by_quadruples} convex 4-subsets", 0
    return "", by_pairs


def _parse(doc: Any) -> tuple[str, list[tuple[int, int]]]:
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    if not _is_strict_int(doc.get("n")) or doc["n"] != N:
        return f"n must be the exact integer {N}", []
    raw = doc.get("points")
    if not isinstance(raw, list):
        return "points must be a list of [x, y] pairs", []
    if len(raw) != N:
        return f"points must list exactly {N} points", []
    pts: list[tuple[int, int]] = []
    for p in raw:
        if not isinstance(p, list) or len(p) != 2:
            return "every point must be a list [x, y] of two integers", []
        for c in p:
            if not _is_strict_int(c):
                return "every coordinate must be an exact integer", []
            if abs(c) > MAX_ABS:
                return f"every coordinate must be at most {MAX_ABS} in absolute value", []
        pts.append((p[0], p[1]))
    return "", pts


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a 33-point set. Returns (ok, errors, number of crossings of its drawing of K_33)."""
    err, pts = _parse(doc)
    if err:
        return False, [err], 0
    err, value = crossings(pts)
    if err:
        return False, [err], 0
    return True, [], value


def canonical_sha256(doc: Any) -> str:
    """SHA-256 of a valid witness: the points sorted by (x, y), one "x y" per line, each line ended by a newline."""
    _, pts = _parse(doc)
    text = "".join(f"{x} {y}\n" for x, y in sorted(pts))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def _lcg(state: int) -> Any:
    """Small deterministic generator for the self-test point sets."""
    while True:
        state = (state * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        yield state >> 33


def _three_counts(pts: list[tuple[int, int]]) -> tuple[str, int]:
    """All three counts on one point set; ("", value) only when they agree."""
    err, value = crossings(pts)
    if err:
        return err, 0
    third = count_by_triangles(pts)
    if third != value:
        return f"triangle count {third} differs from the pair count {value}", 0
    return "", value


def _small_cases() -> str:
    """Cross-checks of the counting code on cases with known answers. Returns "" or the failure."""
    # Points on a parabola are in convex position: every 4-subset crosses once.
    for n in range(4, 13):
        err, value = _three_counts([(i, i * i) for i in range(n)])
        if err or value != comb(n, 4):
            return f"{n} points in convex position: got {value} ({err}), want {comb(n, 4)}"
    # Five points: hull of size 5, 4 and 3 give 5, 3 and 1 crossings.
    five = {
        5: [(0, 0), (4, -1), (7, 3), (3, 8), (-2, 4)],
        3: [(0, 0), (10, 0), (11, 10), (-1, 9), (5, 4)],
        1: [(0, 0), (20, 1), (9, 20), (9, 6), (10, 8)],
    }
    for want, pts in five.items():
        err, value = _three_counts(pts)
        if err or value != want:
            return f"five-point case: got {value} ({err}), want {want}"
    # The counting code alone must reproduce the rectilinear crossing numbers of K_5 and K_6:
    # a count that is too low finds a "better" set in the grid, one that is too high finds none.
    for size, (side, want) in SMALL_MINIMA.items():
        grid = [(x, y) for x in range(side) for y in range(side)]
        sign, _ = sign_table(grid)
        best = None
        for sub in combinations(range(len(grid)), size):
            if any(sign[i][j][k] == 0 for i, j, k in combinations(sub, 3)):
                continue
            value = count_convex_quadruples(sign, list(sub))
            if best is None or value < best:
                best = value
            if value <= want and count_crossing_pairs(sign, list(sub)) != value:
                return f"{size} grid points: the two counts disagree"
            if size == 5 and value not in (1, 3, 5):
                return f"five grid points with {value} crossings (must be 1, 3 or 5)"
        if best != want:
            return f"fewest crossings of {size} points in the {side} x {side} grid: got {best}, known value {want}"
    # Pseudo-random sets: the three counts must agree.
    rnd = _lcg(33)
    checked = 0
    while checked < 12:
        n = 7 + checked % 6
        pts = [(next(rnd) % 2001 - 1000, next(rnd) % 2001 - 1000) for _ in range(n)]
        err, _ = _three_counts(pts)
        if err and "one line" not in err and "distinct" not in err:
            return f"pseudo-random set of {n} points: {err}"
        if not err:
            checked += 1
    return ""


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _check_record()
    if err:
        return fail(err)
    # Baseline check. The published 14634-crossing point set is pinned by hash only (see
    # README.md), so the self-test checks the pinned record and the comparison with the baseline
    # value; the point set itself is checked with --check-baseline once rebuilt from upstream.
    if beats_baseline(BASELINE) or not beats_baseline(BASELINE - 1):
        return fail("beats_baseline must reject the baseline value and accept the next smaller one")
    if not BASELINE < EXAMPLE_VALUE <= comb(N, 4):
        return fail("the constants BASELINE and EXAMPLE_VALUE are out of order")

    err = _small_cases()
    if err:
        return fail(err)

    example, err = _load(EXAMPLE_PATH)
    if err:
        return fail(err)
    ok, errs, val = verify_candidate(example)
    if not ok or val != EXAMPLE_VALUE:
        return fail(f"example witness: ok={ok}, val={val}, errs={errs}")
    if count_by_triangles(_parse(example)[1]) != val:
        return fail("example witness: the triangle count disagrees")
    if beats_baseline(val) or canonical_sha256(example) in PUBLISHED_SHA256:
        return fail("the example witness must not beat the baseline and must not be the baseline")

    # A second positive control: 33 points in convex position give C(33, 4) crossings.
    convex = {"n": N, "points": [[i, i * i] for i in range(N)]}
    ok, errs, val_convex = verify_candidate(convex)
    if not ok or val_convex != comb(N, 4):
        return fail(f"33 points in convex position: ok={ok}, val={val_convex}, errs={errs}")

    def clone() -> Any:
        return json.loads(json.dumps(example))

    pts = example["points"]
    negatives: dict[str, tuple[Any, str]] = {}  # name -> (document, text the error must contain)

    doc = clone()
    doc["points"][2] = [2 * pts[1][0] - pts[0][0], 2 * pts[1][1] - pts[0][1]]
    negatives["third point moved onto the line through the first two"] = (doc, "one line")

    doc = clone()
    doc["points"][3] = [2 * pts[3][0], 2 * pts[3][1]]
    doc["points"][4] = [2 * pts[4][0], 2 * pts[4][1]]
    doc["points"][5] = [pts[3][0] + pts[4][0], pts[3][1] + pts[4][1]]
    negatives["a point at the midpoint of two others"] = (doc, "one line")

    negatives["33 points on one line"] = ({"n": N, "points": [[i, 0] for i in range(N)]}, "one line")
    negatives["33 points on a 3 x 11 grid"] = ({"n": N, "points": [[i % 11, i // 11] for i in range(N)]}, "one line")

    doc = clone()
    doc["points"][7] = list(pts[6])
    negatives["duplicate point"] = (doc, "distinct")

    doc = clone()
    doc["points"].pop()
    negatives["one point removed (32 points)"] = (doc, "exactly")

    doc = clone()
    doc["points"].append([MAX_ABS, MAX_ABS - 1])
    negatives["one point added (34 points)"] = (doc, "exactly")

    doc = clone()
    doc["points"].pop()
    doc["n"] = N - 1
    negatives["32 points with n = 32"] = (doc, "n must be")

    doc = clone()
    doc["n"] = float(N)
    negatives["n as a float"] = (doc, "n must be")

    doc = clone()
    doc["n"] = True
    negatives["n as a bool"] = (doc, "n must be")

    doc = clone()
    del doc["n"]
    negatives["n missing"] = (doc, "n must be")

    doc = clone()
    doc["points"][0][0] = bool(1)
    negatives["bool as coordinate"] = (doc, "exact integer")

    doc = clone()
    doc["points"][0][1] = float(pts[0][1])
    negatives["float as coordinate"] = (doc, "exact integer")

    doc = clone()
    doc["points"][0][1] = pts[0][1] + 0.5
    negatives["half-integer coordinate"] = (doc, "exact integer")

    doc = clone()
    doc["points"][0][1] = str(pts[0][1])
    negatives["string as coordinate"] = (doc, "exact integer")

    doc = clone()
    doc["points"][0][0] = None
    negatives["null as coordinate"] = (doc, "exact integer")

    doc = clone()
    doc["points"][0] = [pts[0][0], pts[0][1], 0]
    negatives["point with three coordinates"] = (doc, "two integers")

    doc = clone()
    doc["points"][0] = {"x": pts[0][0], "y": pts[0][1]}
    negatives["point as an object"] = (doc, "two integers")

    doc = clone()
    doc["points"][0][0] = MAX_ABS + 1
    negatives["coordinate beyond the cap"] = (doc, "at most")

    doc = clone()
    doc["points"][0][0] = -(10**400)
    negatives["huge negative coordinate"] = (doc, "at most")

    doc = clone()
    doc["points"] = " ".join(f"{x} {y}" for x, y in pts)
    negatives["points as one string"] = (doc, "points must be a list")

    doc = clone()
    doc["points"] = [c for p in pts for c in p]
    negatives["points as a flat list of 66 integers"] = (doc, "exactly")

    negatives["no points"] = ({"n": N, "points": []}, "exactly")
    negatives["empty object"] = ({}, "n must be")
    negatives["wrong root type"] = ([example], "root must be")

    for name, (bad, needle) in negatives.items():
        ok, errs, _ = verify_candidate(bad)
        if ok:
            return fail(f"negative control '{name}' was accepted")
        if not errs or needle not in errs[0]:
            return fail(f"negative control '{name}' was rejected for an unexpected reason: {errs}")

    print(
        f"OK: baseline record ({BASELINE}, pinned by hash) consistent, example point set with {val} crossings "
        f"verified by three counts, convex position gives {val_convex}, small cases reproduced, "
        f"{len(negatives)} rejection controls rejected."
    )
    return 0


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        with path.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        doc = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_no_nonfinite,
        )
        return doc, ""
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        return None, f"cannot read {path}: {str(exc)[:200]}"


def _check_record() -> str:
    """The pinned baseline record must agree with the constants in this file."""
    record, err = _load(BASELINE_RECORD)
    if err:
        return err
    if not isinstance(record, dict):
        return "data/baseline.json must be a JSON object"
    for key, want in (("n", N), ("value", BASELINE)):
        if not _is_strict_int(record.get(key)) or record[key] != want:
            return f"data/baseline.json disagrees with this file on {key!r}"
    if record.get("witness_sha256") != BASELINE_SHA256:
        return "data/baseline.json disagrees with BASELINE_SHA256"
    return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness has fewer crossings than the pinned paper baseline {BASELINE}. "
        "scripts/check_witness.py compares with the live record.",
    )
    parser.add_argument(
        "--check-baseline",
        action="store_true",
        help="Also require the witness to be the 14634-crossing point set pinned by SHA-256, rebuilt from "
        "the upstream file as README.md describes.",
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
    if args.check_baseline and (val != BASELINE or canonical_sha256(doc) not in PUBLISHED_SHA256):
        print("ERROR: valid witness, but it is not the published baseline pinned by SHA-256", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness ({val} crossings) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
