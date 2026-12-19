#!/usr/bin/env python3
"""Exact 0-1 principle verifier for 21-channel sorting network parallel depth.

Exhaustively evaluates all 2^21 = 2,097,152 binary input vectors in bit-parallel integer
arithmetic. Pinned baseline: depth 12 (100 comparators; Bert Dobbelaere's SorterHunter
catalogue, matching Baddar 2009 / Ehlers-Mueller).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 12
N_CHANNELS = 21
MAX_BYTES = 1_000_000
MAX_LAYERS = 200
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_depth12.json"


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


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check validity of a 21-channel sorting network. Returns (ok, errors, depth)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0

    n = doc.get("n")
    if not _is_strict_int(n) or n != N_CHANNELS:
        return False, [f"n must be the exact integer {N_CHANNELS}"], 0

    layers = doc.get("layers")
    if not isinstance(layers, list) or not layers:
        return False, ["layers must be a non-empty list of parallel comparator layers"], 0
    if len(layers) > MAX_LAYERS:
        return False, [f"at most {MAX_LAYERS} layers allowed (resource cap)"], 0

    parsed_layers: list[list[tuple[int, int]]] = []
    for l_idx, layer in enumerate(layers):
        if not isinstance(layer, list) or not layer:
            return False, [f"layers[{l_idx}] must be a non-empty list of comparators"], 0
        if len(layer) > N_CHANNELS // 2:
            return False, [f"layers[{l_idx}] has too many comparators for {N_CHANNELS} channels"], 0
        used_wires: set[int] = set()
        parsed_layer: list[tuple[int, int]] = []
        for c_idx, comp in enumerate(layer):
            if not isinstance(comp, list) or len(comp) != 2:
                return False, [f"layers[{l_idx}][{c_idx}] must be a 2-element list [u, v]"], 0
            u, v = comp
            if not _is_strict_int(u) or not _is_strict_int(v):
                return False, [f"layers[{l_idx}][{c_idx}] endpoints must be exact integers"], 0
            if not (0 <= u < v < N_CHANNELS):
                return (
                    False,
                    [f"layers[{l_idx}][{c_idx}] must satisfy 0 <= u < v < {N_CHANNELS}"],
                    0,
                )
            if u in used_wires or v in used_wires:
                return (
                    False,
                    [f"layers[{l_idx}] reuses a channel within one parallel layer"],
                    0,
                )
            used_wires.add(u)
            used_wires.add(v)
            parsed_layer.append((u, v))
        parsed_layers.append(parsed_layer)

    wires = _initial_wires(N_CHANNELS)
    for layer in parsed_layers:
        for u, v in layer:
            a, b = wires[u], wires[v]
            wires[u] = a & b
            wires[v] = a | b

    for i in range(N_CHANNELS - 1):
        bad = wires[i] & ~wires[i + 1]
        if bad != 0:
            witness_input = (bad & -bad).bit_length() - 1
            return (
                False,
                [
                    f"network fails to sort binary input {witness_input:0{N_CHANNELS}b} "
                    f"(channel {i} > channel {i + 1})"
                ],
                0,
            )

    return True, [], len(parsed_layers)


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

    bad_drop_layer = clone()
    bad_drop_layer["layers"] = bad_drop_layer["layers"][:-1]

    bad_overlap = clone()
    bad_overlap["layers"][0].append([0, 1])

    bad_bool = clone()
    bad_bool["layers"][0][0] = [False, 7]

    bad_order = clone()
    bad_order["layers"][0][0] = [7, 0]

    bad_n = clone()
    bad_n["n"] = 20

    negatives = {
        "dropped final layer": bad_drop_layer,
        "overlapping wire in layer": bad_overlap,
        "bool as wire index": bad_bool,
        "reversed comparator endpoints": bad_order,
        "wrong channel count": bad_n,
        "wrong root type": [baseline_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    print(f"OK: baseline depth {val} verified, {len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned paper baseline (< {BASELINE} layers).",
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
            f"ERROR: valid witness (depth {val}) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
