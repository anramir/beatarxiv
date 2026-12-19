#!/usr/bin/env python3
"""Exact truth-table verifier for the FIPS 197 AES 8-bit S-box multiplicative complexity.

Evaluates an unrestricted Boolean circuit over {XOR, XNOR, AND, NOT} on all 2^8 = 256
inputs in bit-parallel integer arithmetic and counts the number of 2-input AND gates.
Input wires 0..7 are U0..U7 (MSB-first: U0 is bit 7, U7 is bit 0) and outputs are S0..S7
(MSB-first), matching NIST FIPS 197 and the NIST Circuit Complexity repository.
Pinned baseline: 28 AND gates (Milad Nasr, 2026-09-24; NIST usnistgov/Circuits).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 28
N_INPUTS = 8
N_OUTPUTS = 8
FULL_MASK = (1 << (1 << N_INPUTS)) - 1  # 256-bit all-ones mask
MAX_BYTES = 1_000_000
MAX_GATES = 10_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_and28.json"

# Exact FIPS 197 AES forward S-box lookup table (256 byte values).
AES_SBOX = (
    0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
    0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
    0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
    0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
    0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
    0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
    0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
    0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
    0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
    0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
    0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
    0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
    0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
    0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
    0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
    0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)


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


def _input_and_target_masks() -> tuple[list[int], list[int]]:
    inputs = [
        sum(((v >> (7 - i)) & 1) << v for v in range(1 << N_INPUTS))
        for i in range(N_INPUTS)
    ]
    targets = [
        sum(((AES_SBOX[v] >> (7 - i)) & 1) << v for v in range(1 << N_INPUTS))
        for i in range(N_OUTPUTS)
    ]
    return inputs, targets


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a {XOR, XNOR, AND, NOT} circuit for the AES 8-bit S-box. Returns (ok, errors, and_count)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0

    n_in = doc.get("inputs")
    if not _is_strict_int(n_in) or n_in != N_INPUTS:
        return False, [f"inputs must be the exact integer {N_INPUTS}"], 0

    gates = doc.get("gates")
    if not isinstance(gates, list):
        return False, ["gates must be a list"], 0
    if len(gates) > MAX_GATES:
        return False, [f"at most {MAX_GATES} gates allowed (resource cap)"], 0

    outputs = doc.get("outputs")
    if not isinstance(outputs, list) or len(outputs) != N_OUTPUTS:
        return False, [f"outputs must be a list of {N_OUTPUTS} wire indices"], 0

    wires, targets = _input_and_target_masks()
    and_count = 0

    for g_idx, gate in enumerate(gates):
        if not isinstance(gate, dict):
            return False, [f"gates[{g_idx}] must be a JSON object"], 0
        op = gate.get("op")
        ins = gate.get("in")
        if not isinstance(ins, list):
            return False, [f"gates[{g_idx}].in must be a list of wire indices"], 0
        cur_wire = N_INPUTS + g_idx

        if op in ("XOR", "XNOR", "AND"):
            if len(ins) != 2:
                return False, [f"gates[{g_idx}] ({op}) must have exactly 2 inputs"], 0
            u, v = ins
            if not _is_strict_int(u) or not _is_strict_int(v):
                return False, [f"gates[{g_idx}] wire indices must be exact integers"], 0
            if not (0 <= u < cur_wire and 0 <= v < cur_wire):
                return False, [f"gates[{g_idx}] references out-of-range wire index"], 0
            if op == "XOR":
                wires.append(wires[u] ^ wires[v])
            elif op == "XNOR":
                wires.append((wires[u] ^ wires[v]) ^ FULL_MASK)
            else:
                wires.append(wires[u] & wires[v])
                and_count += 1
        elif op == "NOT":
            if len(ins) != 1:
                return False, [f"gates[{g_idx}] (NOT) must have exactly 1 input"], 0
            u = ins[0]
            if not _is_strict_int(u) or not (0 <= u < cur_wire):
                return False, [f"gates[{g_idx}] references invalid wire index"], 0
            wires.append(FULL_MASK ^ wires[u])
        else:
            return False, [f"gates[{g_idx}].op must be 'XOR', 'XNOR', 'AND', or 'NOT'"], 0

    total_wires = len(wires)
    for out_idx, w in enumerate(outputs):
        if not _is_strict_int(w) or not (0 <= w < total_wires):
            return False, [f"outputs[{out_idx}] is not a valid wire index"], 0
        if wires[w] != targets[out_idx]:
            return False, [f"output bit S{out_idx} does not match FIPS 197 AES S-box"], 0

    return True, [], and_count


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

    first_and = next(i for i, g in enumerate(baseline_doc["gates"]) if g["op"] == "AND")

    bad_and_to_xor = clone()
    bad_and_to_xor["gates"][first_and]["op"] = "XOR"

    bad_bool = clone()
    bad_bool["gates"][0]["in"][0] = False

    bad_op = clone()
    bad_op["gates"][first_and]["op"] = "OR"

    bad_cycle = clone()
    bad_cycle["gates"][0]["in"] = [0, 8]

    bad_outputs = clone()
    bad_outputs["outputs"] = bad_outputs["outputs"][::-1]

    bad_inputs = clone()
    bad_inputs["inputs"] = 7

    negatives = {
        "replaced AND with XOR": bad_and_to_xor,
        "bool as wire index": bad_bool,
        "disallowed OR gate": bad_op,
        "forward/cyclic wire reference": bad_cycle,
        "reversed output bit order": bad_outputs,
        "wrong input count": bad_inputs,
        "wrong root type": [baseline_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    print(f"OK: baseline {val} AND gates verified, {len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned baseline (< {BASELINE} AND gates).",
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
            f"ERROR: valid witness ({val} AND gates) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
