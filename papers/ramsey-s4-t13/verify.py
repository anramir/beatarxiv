#!/usr/bin/env python3
"""Exact verifier for classical Ramsey number R(4, 13) (baseline 139 from arXiv:2603.09172; upper bound 256 from Radziszowski's survey DS1 rev. 18).

A witness is a simple graph on n vertices with no clique of size 4 and no independent set of
size 13. Such a graph certifies R(4, 13) >= n + 1, and metric_value is n + 1.

Both searches are exhaustive and use exact integer bitsets only:
  1. K_4: depth-first clique search on the graph. It visits at most one node per clique of
     size <= 3, so at most 1 + 160 + 12720 + 669920 nodes for n <= 160.
  2. Independent 13-set: clique search on the complement graph, branch and bound with a
     greedy colouring bound (a set that is covered by c cliques of the graph holds no
     independent set larger than c).

Resource cap: the independent-set search counts one work unit for every vertex it colours.
If the count passes MAX_SEARCH_WORK the candidate is REJECTED with an error. The budget never
causes an acceptance; it only stops a hostile or very hard input from running for minutes.
The pinned 138-vertex baseline needs 4,850,872 units, about a tenth of the budget.

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so rejection controls remain active under `python -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

CLIQUE_S = 4
IND_T = 13
BASELINE = 139  # R(4, 13) >= 139 from a 138-vertex K_4-free graph with no independent 13-set
MAX_BYTES = 1_000_000
MAX_N = 160
MAX_SEARCH_WORK = 50_000_000  # work units for the independent-set search; exceeding it rejects
BASELINE_FILE = Path(__file__).resolve().parent / "data" / "nagda_raghavan_thakurta_r413_n138.json"


class SearchBudgetExceeded(Exception):
    """Raised when the independent-set search passes its work budget."""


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


def _load_json(path: Path) -> Any:
    """Read a JSON file strictly: size cap before decoding, no duplicate keys, no NaN/Infinity."""
    if not path.is_file():
        raise ValueError("not a regular file")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    raw = path.read_bytes()
    if len(raw) > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def _find_clique(adj: list[int], k: int) -> list[int] | None:
    """Return a k-clique as a list of vertex indices, or None if no k-clique exists."""
    n = len(adj)

    def _search(cand: int, remaining: int, chosen: list[int]) -> list[int] | None:
        if remaining == 0:
            return list(chosen)
        if cand.bit_count() < remaining:
            return None
        while cand:
            lsb = cand & -cand
            v = lsb.bit_length() - 1
            cand ^= lsb
            chosen.append(v)
            hit = _search(cand & adj[v], remaining - 1, chosen)
            if hit is not None:
                return hit
            chosen.pop()
            if cand.bit_count() < remaining:
                return None
        return None

    return _search((1 << n) - 1, k, [])


def _find_clique_bounded(adj: list[int], k: int, max_work: int) -> list[int] | None:
    """Exhaustive k-clique search with a greedy colouring bound and an exact work budget.

    Returns a k-clique, or None if no k-clique exists. Raises SearchBudgetExceeded when more
    than max_work vertices have been coloured; the caller must then reject the candidate.
    """
    n = len(adj)
    work = [0]

    def _search(cand: int, remaining: int, chosen: list[int]) -> list[int] | None:
        if remaining == 0:
            return list(chosen)
        size = cand.bit_count()
        if size < remaining:
            return None
        work[0] += size
        if work[0] > max_work:
            raise SearchBudgetExceeded()
        # Greedy colouring: each colour class is a set of pairwise non-adjacent vertices, so a
        # clique takes at most one vertex from each class. order lists the vertices class by
        # class; bound[i] is the number of classes used by order[0..i].
        order: list[int] = []
        bound: list[int] = []
        uncoloured = cand
        colours = 0
        while uncoloured:
            colours += 1
            free = uncoloured
            while free:
                lsb = free & -free
                v = lsb.bit_length() - 1
                free &= ~(lsb | adj[v])
                uncoloured ^= lsb
                order.append(v)
                bound.append(colours)
        if colours < remaining:
            return None
        for idx in range(len(order) - 1, -1, -1):
            # Here cand is exactly order[0..idx], which holds no clique larger than bound[idx].
            if bound[idx] < remaining:
                return None
            v = order[idx]
            chosen.append(v)
            hit = _search(cand & adj[v], remaining - 1, chosen)
            if hit is not None:
                return hit
            chosen.pop()
            cand ^= 1 << v
        return None

    return _search((1 << n) - 1, k, [])


def verify_candidate(doc: Any, max_work: int = MAX_SEARCH_WORK) -> tuple[bool, list[str], int]:
    """Validate a simple graph on n vertices with no K_4 and no independent set of size 13. Returns (ok, errors, n + 1)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0

    s = doc.get("s")
    t = doc.get("t")
    n = doc.get("n")
    if not _is_strict_int(s) or s != CLIQUE_S:
        return False, [f"s must be exact integer {CLIQUE_S}"], 0
    if not _is_strict_int(t) or t != IND_T:
        return False, [f"t must be exact integer {IND_T}"], 0
    if not _is_strict_int(n) or n < 1 or n > MAX_N:
        return False, [f"n must be an exact integer in 1..{MAX_N}"], 0

    edges_raw = doc.get("edges")
    if not isinstance(edges_raw, list):
        return False, ["edges must be a list of [u, v] pairs"], 0
    max_edges = n * (n - 1) // 2
    if len(edges_raw) > max_edges:
        return False, [f"simple graph on {n} vertices has at most {max_edges} edges"], 0

    adj = [0] * n
    seen: set[tuple[int, int]] = set()
    for idx, edge in enumerate(edges_raw):
        if not isinstance(edge, list) or len(edge) != 2:
            return False, [f"edges[{idx}] must be a 2-element list [u, v]"], 0
        u, v = edge
        if not _is_strict_int(u) or not _is_strict_int(v):
            return False, [f"edges[{idx}] endpoints must be exact integers"], 0
        if u < 0 or u >= n or v < 0 or v >= n:
            return False, [f"edges[{idx}] endpoints must be in 0..{n - 1}"], 0
        if u == v:
            return False, [f"edges[{idx}] is a self-loop [{u}, {v}]"], 0
        canon = (u, v) if u < v else (v, u)
        if canon in seen:
            return False, [f"duplicate edge {list(canon)}"], 0
        seen.add(canon)
        adj[u] |= 1 << v
        adj[v] |= 1 << u

    clique = _find_clique(adj, CLIQUE_S)
    if clique is not None:
        return False, [f"graph contains K_{CLIQUE_S} on vertices {clique}"], 0

    full = (1 << n) - 1
    comp = [full ^ adj[v] ^ (1 << v) for v in range(n)]
    try:
        ind_set = _find_clique_bounded(comp, IND_T, max_work)
    except SearchBudgetExceeded:
        return False, [
            f"independent-set search passed the work budget of {max_work} units before finishing; "
            "the graph is NOT accepted (resource cap, fails closed)"
        ], 0
    if ind_set is not None:
        return False, [f"graph contains independent set of size {IND_T} on vertices {sorted(ind_set)}"], 0

    return True, [], n + 1


def beats_baseline(value: int) -> bool:
    return value > BASELINE


def self_test() -> int:
    try:
        baseline_doc = _load_json(BASELINE_FILE)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"SELF-TEST FAILED: cannot load baseline {BASELINE_FILE.name}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(baseline_doc)
    if not ok or val != BASELINE:
        print(f"SELF-TEST FAILED (baseline): ok={ok} val={val} errs={errs}", file=sys.stderr)
        return 1

    if beats_baseline(val):
        print("SELF-TEST FAILED: baseline counted as an improvement", file=sys.stderr)
        return 1

    base_edges = [list(e) for e in baseline_doc["edges"]]
    base_n = baseline_doc["n"]

    def _doc(edges: Any, n: Any = base_n, s: Any = CLIQUE_S, t: Any = IND_T) -> dict[str, Any]:
        return {"s": s, "t": t, "n": n, "edges": edges}

    # Removing the single edge [0, 1] leaves an independent 13-set through vertices 0 and 1.
    removed = [0, 1]
    # Adding the single non-edge [0, 3] closes a K_4 with the edge [1, 5] (0 and 3 are both
    # adjacent to 1 and to 5).
    added = [0, 3]
    if removed not in base_edges or added in base_edges or [3, 0] in base_edges:
        print("SELF-TEST FAILED: the pinned baseline is not the expected graph", file=sys.stderr)
        return 1

    # Each control: (name, document, text that the first error must contain).
    negatives: list[tuple[str, Any, str]] = [
        ("one edge removed", _doc([e for e in base_edges if e != removed]), "independent set of size 13"),
        ("one edge added", _doc(base_edges + [added]), "contains K_4"),
        ("n one too large (isolated vertex)", _doc(base_edges, n=base_n + 1), "independent set of size 13"),
        ("n one too small", _doc(base_edges, n=base_n - 1), "endpoints must be in"),
        ("duplicate edge", _doc(base_edges + [base_edges[0]]), "duplicate edge"),
        ("duplicate edge reversed", _doc(base_edges + [base_edges[0][::-1]]), "duplicate edge"),
        ("self-loop", _doc([[0, 0]] + base_edges), "self-loop"),
        ("bool as int", _doc([[False, True]] + base_edges[1:]), "exact integers"),
        ("float endpoint", _doc([[0, 1.0]] + base_edges[1:]), "exact integers"),
        ("bool n", _doc([], n=True), "n must be"),
        ("n above the cap", _doc([], n=MAX_N + 1), "n must be"),
        ("wrong s", _doc(base_edges, s=3), "s must be"),
        ("wrong t", _doc(base_edges, t=12), "t must be"),
        ("3-element edge", _doc([[0, 1, 2]] + base_edges[1:]), "2-element list"),
        ("too many edges", _doc(base_edges, n=2), "at most 1 edges"),
        ("wrong root type", base_edges, "root must be"),
    ]
    for name, doc, expect in negatives:
        bad_ok, bad_errs, _ = verify_candidate(doc)
        if bad_ok:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1
        if not bad_errs or expect not in bad_errs[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' failed for another reason: {bad_errs}", file=sys.stderr)
            return 1

    # The work budget must reject, never accept: the valid baseline with a tiny budget fails.
    cap_ok, cap_errs, _ = verify_candidate(baseline_doc, max_work=1000)
    if cap_ok or not cap_errs or "work budget" not in cap_errs[0]:
        print(f"SELF-TEST FAILED: a passed work budget did not reject: ok={cap_ok} errs={cap_errs}", file=sys.stderr)
        return 1

    print(f"OK: baseline R(4,13) >= {val} verified, {len(negatives) + 1} rejection controls rejected.")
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
        doc = _load_json(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(doc)
    if not ok:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness ({val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1

    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
