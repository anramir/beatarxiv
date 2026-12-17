#!/usr/bin/env python3
"""Exact 0-1 principle verifier for 29-channel sorting network parallel depth.

Exhaustively evaluates all 2^29 = 536,870,912 binary input vectors in bit-parallel integer
arithmetic, in 8192 blocks of 2^16 inputs (the top 13 channels are held constant within a
block). Baseline: depth 14 (arXiv:2511.04107, Table 1, row n = 29, upper bound by odd-even
merge). The depth-14 network is pinned by SHA-256 only (see data/baseline.json); the
self-test checks a depth-15 example built for this folder and the rejection controls.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 14
N_CHANNELS = 29
LOW = 16  # channels 0..15 vary inside a block; channels 16..28 are block constants
MAX_BYTES = 1_000_000
MAX_LAYERS = 40
EXAMPLE_DEPTH = 15
DATA_DIR = Path(__file__).resolve().parent / "data"
EXAMPLE_PATH = DATA_DIR / "example_batcher_n29_depth15.json"
BASELINE_RECORD_PATH = DATA_DIR / "baseline.json"
# Canonical SHA-256 (see canonical_sha256) of the depth-14 network described in data/baseline.json.
BASELINE_SHA256 = "48ebde0e94a2b152fe40218c3ad599830a2a388210e82fce88c2b2dbe681998f"


def _is_strict_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _no_dup_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key {key!r}")
        out[key] = value
    return out


def _no_nonfinite(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant {token!r}")


def load_json(path: Path) -> Any:
    """Read a JSON file with a size cap; duplicate keys and NaN/Infinity are errors."""
    if not path.is_file():
        raise ValueError("not a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"exceeds {MAX_BYTES} bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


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


def parse_layers(doc: Any) -> tuple[list[list[tuple[int, int]]] | None, list[str]]:
    """Structural checks only. Returns (layers, errors)."""
    if not isinstance(doc, dict):
        return None, ["root must be a JSON object"]
    if set(doc) != {"n", "layers"}:
        return None, ["root must have exactly the keys 'n' and 'layers'"]

    n = doc.get("n")
    if not _is_strict_int(n) or n != N_CHANNELS:
        return None, [f"n must be the exact integer {N_CHANNELS}"]

    layers = doc.get("layers")
    if not isinstance(layers, list) or not layers:
        return None, ["layers must be a non-empty list of parallel comparator layers"]
    if len(layers) > MAX_LAYERS:
        return None, [f"at most {MAX_LAYERS} layers allowed (resource cap)"]

    parsed_layers: list[list[tuple[int, int]]] = []
    for l_idx, layer in enumerate(layers):
        if not isinstance(layer, list) or not layer:
            return None, [f"layers[{l_idx}] must be a non-empty list of comparators"]
        if len(layer) > N_CHANNELS // 2:
            return None, [f"layers[{l_idx}] has too many comparators for {N_CHANNELS} channels"]
        used_wires: set[int] = set()
        parsed_layer: list[tuple[int, int]] = []
        for c_idx, comp in enumerate(layer):
            if not isinstance(comp, list) or len(comp) != 2:
                return None, [f"layers[{l_idx}][{c_idx}] must be a 2-element list [u, v]"]
            u, v = comp
            if not _is_strict_int(u) or not _is_strict_int(v):
                return None, [f"layers[{l_idx}][{c_idx}] endpoints must be exact integers"]
            if not (0 <= u < v < N_CHANNELS):
                return None, [f"layers[{l_idx}][{c_idx}] must satisfy 0 <= u < v < {N_CHANNELS}"]
            if u in used_wires or v in used_wires:
                return None, [f"layers[{l_idx}] reuses a channel within the same parallel layer"]
            used_wires.add(u)
            used_wires.add(v)
            parsed_layer.append((u, v))
        parsed_layers.append(parsed_layer)
    return parsed_layers, []


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check validity of a 29-channel sorting network. Returns (ok, errors, depth)."""
    parsed_layers, errors = parse_layers(doc)
    if parsed_layers is None:
        return False, errors, 0

    # Exhaustive 0-1 principle check over all 2^29 binary inputs, one block of 2^16 at a time.
    comparators = [c for layer in parsed_layers for c in layer]
    low_wires = _initial_wires(LOW)
    all_ones = (1 << (1 << LOW)) - 1
    high = N_CHANNELS - LOW
    for block in range(1 << high):
        wires = list(low_wires)
        for j in range(high):
            wires.append(all_ones if (block >> j) & 1 else 0)
        for u, v in comparators:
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

    return True, [], len(parsed_layers)


def canonical_sha256(doc: Any) -> str | None:
    """SHA-256 of 'n=29' and one line per layer, comparators sorted and written as u:v."""
    parsed_layers, _ = parse_layers(doc)
    if parsed_layers is None:
        return None
    text = f"n={N_CHANNELS}\n" + "".join(
        ",".join(f"{u}:{v}" for u, v in sorted(layer)) + "\n" for layer in parsed_layers
    )
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def self_test() -> int:
    try:
        example_doc = load_json(EXAMPLE_PATH)
        record = load_json(BASELINE_RECORD_PATH)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"SELF-TEST FAILED (cannot load data): {exc}", file=sys.stderr)
        return 1

    if (
        not isinstance(record, dict)
        or record.get("value") != BASELINE
        or record.get("witness_canonical_sha256") != BASELINE_SHA256
    ):
        print("SELF-TEST FAILED: data/baseline.json disagrees with the pinned baseline", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(example_doc)
    if not ok or val != EXAMPLE_DEPTH:
        print(f"SELF-TEST FAILED (example): ok={ok}, val={val}, errs={errs}", file=sys.stderr)
        return 1
    if beats_baseline(val) or beats_baseline(BASELINE) or not beats_baseline(BASELINE - 1):
        print("SELF-TEST FAILED: improvement test is wrong", file=sys.stderr)
        return 1
    if canonical_sha256(example_doc) == BASELINE_SHA256:
        print("SELF-TEST FAILED: example collides with the baseline pin", file=sys.stderr)
        return 1

    def clone() -> Any:
        return json.loads(json.dumps(example_doc))

    # Negative controls
    bad_drop_layer = clone()
    bad_drop_layer["layers"] = bad_drop_layer["layers"][:-1]

    bad_drop_comparator = clone()
    bad_drop_comparator["layers"][-1] = bad_drop_comparator["layers"][-1][1:]

    bad_wire_conflict = clone()
    bad_wire_conflict["layers"][0] = bad_wire_conflict["layers"][0] + [[0, 2]]

    bad_duplicate = clone()
    bad_duplicate["layers"][0] = bad_duplicate["layers"][0] + [bad_duplicate["layers"][0][0]]

    bad_bool = clone()
    bad_bool["layers"][0][0] = [False, True]

    bad_reversed = clone()
    bad_reversed["layers"][0][0] = [1, 0]

    bad_out_of_range = clone()
    bad_out_of_range["layers"][0][0] = [0, N_CHANNELS]

    bad_wrong_n = clone()
    bad_wrong_n["n"] = 28

    bad_bool_n = clone()
    bad_bool_n["n"] = True

    bad_extra_key = clone()
    bad_extra_key["depth"] = 1

    bad_too_many_layers = clone()
    bad_too_many_layers["layers"] = bad_too_many_layers["layers"] * 3

    negatives = {
        "dropped final layer": bad_drop_layer,
        "dropped one comparator": bad_drop_comparator,
        "wire conflict in same layer": bad_wire_conflict,
        "duplicate comparator in a layer": bad_duplicate,
        "bool as int": bad_bool,
        "reversed comparator endpoints": bad_reversed,
        "channel out of range": bad_out_of_range,
        "wrong channel count": bad_wrong_n,
        "bool channel count": bad_bool_n,
        "extra root key": bad_extra_key,
        "too many layers": bad_too_many_layers,
        "wrong root type": [example_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    for name, text in {
        "duplicate JSON key": '{"n": 28, "n": 29, "layers": [[[0, 1]]]}',
        "non-finite JSON constant": '{"n": NaN, "layers": [[[0, 1]]]}',
    }.items():
        try:
            json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)
        except ValueError:
            continue
        print(f"SELF-TEST FAILED: loader accepted {name}", file=sys.stderr)
        return 1

    print(
        f"OK: example depth {val} verified against all 2^{N_CHANNELS} inputs, baseline pin "
        f"consistent, {len(negatives) + 2} rejection controls rejected."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument(
        "--require-improvement",
        action="store_true",
        help="Fail unless the witness beats the pinned paper baseline (depth < 14).",
    )
    p.add_argument(
        "--check-baseline",
        action="store_true",
        help="Fail unless the witness is the pinned depth-14 baseline network (canonical SHA-256).",
    )
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.candidate is None:
        p.error("provide a candidate JSON or use --self-test")
    try:
        doc = load_json(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(doc)
    if not ok:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.check_baseline and (val != BASELINE or canonical_sha256(doc) != BASELINE_SHA256):
        print("ERROR: valid witness, but it is not the pinned depth-14 baseline network", file=sys.stderr)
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
