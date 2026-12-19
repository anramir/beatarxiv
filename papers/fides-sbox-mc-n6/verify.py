#!/usr/bin/env python3
"""Exact truth-table verifier for the Fides-96 6-bit APN S-box multiplicative complexity.

Evaluates an unrestricted Boolean circuit over {XOR, XNOR, AND, NOT} on all 2^6 = 64
inputs in bit-parallel integer arithmetic and counts the number of 2-input AND gates.
Pinned baseline: 11 AND gates (Ivan Besevic, Dec 2026, Zenodo 10.5281/zenodo.25317709,
CC BY 4.0 / MIT, composed with the Lean-certified affine input map from Dillon 2010
to FIDES CHES 2013).

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so every check stays active under `python3 -I -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 11
N_INPUTS = 6
N_OUTPUTS = 6
FULL_MASK = (1 << (1 << N_INPUTS)) - 1  # 64-bit all-ones mask
MAX_BYTES = 1_000_000
MAX_GATES = 10_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_and11.json"

# Exact FIDES-96 (Bilgin et al., CHES 2013) 6-bit APN S-box truth table (0 |-> 54),
# indexed LSB-first: input v = sum_{b=0}^5 x_b * 2^b, output = sum_{b=0}^5 y_b * 2^b.
FIDES_6BIT_TT = (
    54,  0, 48, 13, 15, 18, 35, 53,
    63, 25, 45, 52,  3, 20, 33, 41,
     8, 10, 57, 37, 59, 36, 34,  2,
    26, 50, 58, 24, 60, 19, 14, 42,
    46, 61,  5, 49, 31, 11, 28,  4,
    12, 30, 55, 22,  9,  6, 32, 23,
    27, 39, 21, 17, 16, 29, 62,  1,
    40, 47, 51, 56,  7, 43, 38, 44,
)

ALLOWED_OPS = frozenset({"XOR", "XNOR", "AND", "NOT"})
ALLOWED_ROOT_KEYS = frozenset({"inputs", "gates", "outputs"})
ALLOWED_GATE_KEYS = frozenset({"op", "in"})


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


def _input_truth_vectors() -> list[int]:
    vecs: list[int] = []
    for b in range(N_INPUTS):
        mask = 0
        for x in range(1 << N_INPUTS):
            if (x >> b) & 1:
                mask |= 1 << x
        vecs.append(mask)
    return vecs


def _expected_output_vectors() -> list[int]:
    vecs: list[int] = []
    for b in range(N_OUTPUTS):
        mask = 0
        for x, y in enumerate(FIDES_6BIT_TT):
            if (y >> b) & 1:
                mask |= 1 << x
        vecs.append(mask)
    return vecs


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a 6-bit Boolean circuit for the FIDES-96 S-box. Returns (ok, errors, and_count)."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    extra = sorted(str(k) for k in doc if k not in ALLOWED_ROOT_KEYS)
    if extra:
        return False, [f"unexpected root keys: {extra}"], 0

    n_in = doc.get("inputs")
    if not _is_strict_int(n_in) or n_in != N_INPUTS:
        return False, [f"inputs must be the exact integer {N_INPUTS}"], 0

    gates = doc.get("gates")
    if type(gates) is not list:
        return False, ["gates must be a list"], 0
    if len(gates) > MAX_GATES:
        return False, [f"at most {MAX_GATES} gates allowed (resource cap)"], 0

    outputs = doc.get("outputs")
    if type(outputs) is not list or len(outputs) != N_OUTPUTS:
        return False, [f"outputs must be a list of exactly {N_OUTPUTS} wire indices"], 0

    wires = _input_truth_vectors()
    and_count = 0

    for idx, gate in enumerate(gates):
        if type(gate) is not dict:
            return False, [f"gates[{idx}] must be a JSON object"], 0
        g_extra = sorted(str(k) for k in gate if k not in ALLOWED_GATE_KEYS)
        if g_extra or set(gate.keys()) != ALLOWED_GATE_KEYS:
            return False, [f"gates[{idx}] must have exact keys 'op' and 'in'"], 0
        op = gate["op"]
        if type(op) is not str or op not in ALLOWED_OPS:
            return False, [f"gates[{idx}].op must be one of {sorted(ALLOWED_OPS)}"], 0
        ins = gate["in"]
        expected_arity = 1 if op == "NOT" else 2
        if type(ins) is not list or len(ins) != expected_arity:
            return False, [f"gates[{idx}] ({op}) requires exactly {expected_arity} input wire(s)"], 0
        cur_wire_count = len(wires)
        for pos, w in enumerate(ins):
            if not _is_strict_int(w) or not (0 <= w < cur_wire_count):
                return (
                    False,
                    [f"gates[{idx}].in[{pos}]={w!r} out of range 0..{cur_wire_count - 1}"],
                    0,
                )
        if op == "NOT":
            wires.append(FULL_MASK ^ wires[ins[0]])
        elif op == "XOR":
            wires.append(wires[ins[0]] ^ wires[ins[1]])
        elif op == "XNOR":
            wires.append(FULL_MASK ^ (wires[ins[0]] ^ wires[ins[1]]))
        else:  # AND
            and_count += 1
            wires.append(wires[ins[0]] & wires[ins[1]])

    total_wires = len(wires)
    for pos, w in enumerate(outputs):
        if not _is_strict_int(w) or not (0 <= w < total_wires):
            return False, [f"outputs[{pos}]={w!r} out of range 0..{total_wires - 1}"], 0

    expected = _expected_output_vectors()
    for b in range(N_OUTPUTS):
        if wires[outputs[b]] != expected[b]:
            diff = wires[outputs[b]] ^ expected[b]
            bad_x = (diff & -diff).bit_length() - 1
            return (
                False,
                [f"output bit {b} disagrees with FIDES-96 S-box at input x={bad_x}"],
                0,
            )

    return True, [], and_count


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

    # Negative control 1: replace an AND gate with XOR (wrong truth table)
    bad_op = clone()
    for g in bad_op["gates"]:
        if g["op"] == "AND":
            g["op"] = "XOR"
            break
    # Negative control 2: swap two output wires
    bad_out = clone()
    bad_out["outputs"][0], bad_out["outputs"][1] = bad_out["outputs"][1], bad_out["outputs"][0]
    # Negative control 3: forward wire reference (non-DAG)
    bad_ref = clone()
    bad_ref["gates"][0]["in"][0] = 6
    # Negative control 4: disallowed OR gate
    bad_gate_op = clone()
    bad_gate_op["gates"][0]["op"] = "OR"
    # Negative control 5: bool used as int
    bad_bool = clone()
    bad_bool["gates"][0]["in"][0] = True
    # Negative control 6: wrong inputs count
    bad_in = clone()
    bad_in["inputs"] = 5
    # Negative control 7: extra root key
    bad_extra = clone()
    bad_extra["metric_value"] = 1

    negatives = {
        "AND replaced by XOR": bad_op,
        "swapped outputs": bad_out,
        "forward wire reference": bad_ref,
        "disallowed OR op": bad_gate_op,
        "bool as wire index": bad_bool,
        "wrong inputs count": bad_in,
        "extra root key": bad_extra,
        "root is list": [baseline],
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            print(f"SELF-TEST FAILED: negative control accepted: {name}", file=sys.stderr)
            return 1

    print(f"OK: self-test passed (pinned baseline {BASELINE} ANDs verified on all 64 inputs, {len(negatives)} negative controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to candidate JSON circuit.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative controls.")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless AND count < {BASELINE} (paper baseline only).",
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
        print(f"ERROR: valid circuit ({val} ANDs) does not beat baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
