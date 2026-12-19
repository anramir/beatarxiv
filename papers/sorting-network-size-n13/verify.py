#!/usr/bin/env python3
"""Exact 0-1 principle verifier for 13-channel sorting network size (comparator count).

Exhaustively evaluates all 2^13 = 8,192 binary input vectors in bit-parallel integer
arithmetic. metric_value is the total number of compare-exchange gates (smaller is
better). Pinned baseline: 45 comparators (Knuth TAOCPv3; Bert Dobbelaere SorterHunter
MIT-licensed Sort_13_45_10.json).

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so every check stays active under `python3 -I -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

N_CHANNELS = 13
BASELINE = 45
MAX_COMPARATORS = 500
MAX_BYTES = 1_000_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_size45.json"
ALLOWED_ROOT_KEYS = frozenset({"n", "comparators"})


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


def _initial_wires(n: int) -> list[int]:
    """Build bit-parallel truth vectors for all 2^n binary inputs."""
    total_bits = 1 << n
    wires: list[int] = []
    for i in range(n):
        half = 1 << i
        mask = ((1 << half) - 1) << half
        step = half << 1
        while step < total_bits:
            mask |= mask << step
            step <<= 1
        wires.append(mask)
    return wires


INITIAL_WIRES = tuple(_initial_wires(N_CHANNELS))


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a 13-channel sorting network. Returns (ok, errors, comparator_count)."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    extra = sorted(str(k) for k in doc if k not in ALLOWED_ROOT_KEYS)
    if extra or set(doc.keys()) != ALLOWED_ROOT_KEYS:
        return False, ["root must have exact keys 'n' and 'comparators'"], 0

    n = doc["n"]
    if not _is_strict_int(n) or n != N_CHANNELS:
        return False, [f"n must be the exact integer {N_CHANNELS}"], 0

    raw_comps = doc["comparators"]
    if type(raw_comps) is not list or not raw_comps:
        return False, ["comparators must be a non-empty list of [u, v] pairs"], 0
    if len(raw_comps) > MAX_COMPARATORS:
        return False, [f"at most {MAX_COMPARATORS} comparators allowed (resource cap)"], 0

    comps: list[tuple[int, int]] = []
    for idx, comp in enumerate(raw_comps):
        if type(comp) is not list or len(comp) != 2:
            return False, [f"comparators[{idx}] must be a 2-element list [u, v]"], 0
        u, v = comp
        if not _is_strict_int(u) or not _is_strict_int(v):
            return False, [f"comparators[{idx}] endpoints must be exact integers"], 0
        if not (0 <= u < v < N_CHANNELS):
            return False, [f"comparators[{idx}] must satisfy 0 <= u < v < {N_CHANNELS}"], 0
        comps.append((u, v))

    wires = list(INITIAL_WIRES)
    for u, v in comps:
        a, b = wires[u], wires[v]
        wires[u] = a & b
        wires[v] = a | b

    for i in range(N_CHANNELS - 1):
        if (wires[i] & ~wires[i + 1]) != 0:
            return (
                False,
                [f"network fails to sort all 2^{N_CHANNELS} binary inputs (inversion at wires {i}, {i + 1})"],
                0,
            )

    return True, [], len(comps)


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

    # Negative controls
    bad_drop = clone()
    bad_drop["comparators"].pop()

    bad_rev = clone()
    bad_rev["comparators"][0] = [12, 0]

    bad_oob = clone()
    bad_oob["comparators"][0] = [0, N_CHANNELS]

    bad_bool = clone()
    bad_bool["comparators"][0] = [False, True]

    bad_n = clone()
    bad_n["n"] = 12

    bad_extra = clone()
    bad_extra["size"] = 1

    negatives = {
        "dropped final comparator": bad_drop,
        "reversed endpoints": bad_rev,
        "wire out of range": bad_oob,
        "bool endpoints": bad_bool,
        "wrong n": bad_n,
        "extra key": bad_extra,
        "root is list": [baseline],
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            print(f"SELF-TEST FAILED: negative control accepted: {name}", file=sys.stderr)
            return 1

    print(f"OK: self-test passed (pinned baseline {BASELINE} comparators verified on all 2^{N_CHANNELS} inputs, {len(negatives)} negative controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to candidate JSON network.")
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
        print(f"ERROR: valid network ({val} comparators) does not beat baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
