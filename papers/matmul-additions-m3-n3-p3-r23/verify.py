#!/usr/bin/env python3
"""Exact symbolic verifier for rank-23 3x3 matrix multiplication addition count.

Symbolically evaluates a straight-line bilinear program in the exact free module over Z
(A-linear forms in Z^9, B-linear forms in Z^9, and non-commutative bilinear forms in Z^81
with basis a_{ij} * b_{kl}). Verifies that:
  1. Every multiplication instruction computes an A-linear form times a B-linear form
     (non-commutative order preserved), and at most 23 multiplications are used.
  2. Outputs C11..C33 equal the exact symbolic product sum_{k=1}^3 a_{ik} * b_{kj},
     certifying validity over every non-commutative ring.
  3. metric_value is the exact number of binary add/sub instructions (smaller is better).

Pinned baseline: 55 additions (Greg Sidebottom, arXiv:2610.27451, Oct 2026; Apache-2.0
artifact Zenodo 10.5281/zenodo.21240904, i19-55adds-slp.txt).

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert`, so every check stays active under `python3 -I -O`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

M = 3
N = 3
P = 3
MAX_RANK = 23
BASELINE = 55
MAX_INSTRUCTIONS = 500
MAX_COEFF_ABS = 1_000_000_000
MAX_BYTES = 1_000_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_adds55.json"

A_NAMES = tuple(f"a{i}{j}" for i in range(1, M + 1) for j in range(1, N + 1))
B_NAMES = tuple(f"b{i}{j}" for i in range(1, N + 1) for j in range(1, P + 1))
C_NAMES = tuple(f"C{i}{j}" for i in range(1, M + 1) for j in range(1, P + 1))
INPUT_NAMES = frozenset(A_NAMES) | frozenset(B_NAMES)

ALLOWED_ROOT_KEYS = frozenset({"m", "n", "p", "rank", "instructions"})
ALLOWED_OPS = frozenset({"add", "sub", "mul", "copy", "zero"})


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


def _valid_symbol(name: Any) -> bool:
    return type(name) is str and 1 <= len(name) <= 32 and name.replace("_", "").isalnum()


def _expected_c_vector(i: int, j: int) -> tuple[int, ...]:
    vec = [0] * 81
    for k in range(1, N + 1):
        ai = (i - 1) * N + (k - 1)
        bj = (k - 1) * P + (j - 1)
        vec[ai * 9 + bj] = 1
    return tuple(vec)


EXPECTED_OUTPUTS = {
    f"C{i}{j}": _expected_c_vector(i, j)
    for i in range(1, M + 1)
    for j in range(1, P + 1)
}


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a rank-<=23 3x3 matmul straight-line program. Returns (ok, errors, add_count)."""
    if type(doc) is not dict:
        return False, ["root must be a JSON object"], 0
    if set(doc.keys()) != ALLOWED_ROOT_KEYS:
        return False, ["root must have exact keys 'm', 'n', 'p', 'rank', 'instructions'"], 0

    for key, want in (("m", M), ("n", N), ("p", P), ("rank", MAX_RANK)):
        val = doc[key]
        if not _is_strict_int(val) or val != want:
            return False, [f"{key} must be the exact integer {want}"], 0

    insts = doc["instructions"]
    if type(insts) is not list or not insts:
        return False, ["instructions must be a non-empty list"], 0
    if len(insts) > MAX_INSTRUCTIONS:
        return False, [f"at most {MAX_INSTRUCTIONS} instructions allowed (resource cap)"], 0

    env: dict[str, tuple[str, tuple[int, ...]]] = {}
    for idx, name in enumerate(A_NAMES):
        v = [0] * 9
        v[idx] = 1
        env[name] = ("A", tuple(v))
    for idx, name in enumerate(B_NAMES):
        v = [0] * 9
        v[idx] = 1
        env[name] = ("B", tuple(v))

    add_count = 0
    mul_count = 0

    for idx, ins in enumerate(insts):
        if type(ins) is not dict:
            return False, [f"instructions[{idx}] must be a JSON object"], 0
        op = ins.get("op")
        if type(op) is not str or op not in ALLOWED_OPS:
            return False, [f"instructions[{idx}].op must be one of {sorted(ALLOWED_OPS)}"], 0

        out = ins.get("out")
        if not _valid_symbol(out):
            return False, [f"instructions[{idx}].out must be a valid identifier string"], 0
        if out in INPUT_NAMES:
            return False, [f"instructions[{idx}] cannot overwrite input symbol {out!r}"], 0

        if op == "zero":
            if set(ins.keys()) != {"op", "out"}:
                return False, [f"instructions[{idx}] (zero) must have exact keys 'op', 'out'"], 0
            env[out] = ("AB", (0,) * 81)
        elif op == "copy":
            if set(ins.keys()) != {"op", "out", "a", "a_neg"}:
                return False, [f"instructions[{idx}] (copy) must have exact keys 'op', 'out', 'a', 'a_neg'"], 0
            a = ins["a"]
            a_neg = ins["a_neg"]
            if type(a) is not str or a not in env:
                return False, [f"instructions[{idx}] references undefined symbol {a!r}"], 0
            if type(a_neg) is not bool:
                return False, [f"instructions[{idx}].a_neg must be a boolean"], 0
            kind, vec = env[a]
            env[out] = (kind, tuple(-x for x in vec) if a_neg else vec)
        elif op in ("add", "sub"):
            if set(ins.keys()) != {"op", "out", "a", "a_neg", "b"}:
                return False, [f"instructions[{idx}] ({op}) must have exact keys 'op', 'out', 'a', 'a_neg', 'b'"], 0
            a = ins["a"]
            b = ins["b"]
            a_neg = ins["a_neg"]
            if type(a) is not str or a not in env:
                return False, [f"instructions[{idx}] references undefined symbol {a!r}"], 0
            if type(b) is not str or b not in env:
                return False, [f"instructions[{idx}] references undefined symbol {b!r}"], 0
            if type(a_neg) is not bool:
                return False, [f"instructions[{idx}].a_neg must be a boolean"], 0
            ka, va = env[a]
            kb, vb = env[b]
            if ka != kb:
                return False, [f"instructions[{idx}] cannot combine {ka}-form and {kb}-form"], 0
            sa = -1 if a_neg else 1
            sb = -1 if op == "sub" else 1
            res = tuple(sa * x + sb * y for x, y in zip(va, vb))
            if any(abs(c) > MAX_COEFF_ABS for c in res):
                return False, [f"instructions[{idx}] exceeded coefficient magnitude cap"], 0
            env[out] = (ka, res)
            add_count += 1
        else:  # mul
            if set(ins.keys()) != {"op", "out", "a", "b"}:
                return False, [f"instructions[{idx}] (mul) must have exact keys 'op', 'out', 'a', 'b'"], 0
            a = ins["a"]
            b = ins["b"]
            if type(a) is not str or a not in env:
                return False, [f"instructions[{idx}] references undefined symbol {a!r}"], 0
            if type(b) is not str or b not in env:
                return False, [f"instructions[{idx}] references undefined symbol {b!r}"], 0
            ka, va = env[a]
            kb, vb = env[b]
            if ka != "A" or kb != "B":
                return (
                    False,
                    [f"instructions[{idx}] (mul) must multiply an A-form by a B-form, got {ka}*{kb}"],
                    0,
                )
            prod = tuple(va[r] * vb[c] for r in range(9) for c in range(9))
            if any(abs(c) > MAX_COEFF_ABS for c in prod):
                return False, [f"instructions[{idx}] exceeded coefficient magnitude cap"], 0
            env[out] = ("AB", prod)
            mul_count += 1
            if mul_count > MAX_RANK:
                return False, [f"multiplication count exceeded rank limit {MAX_RANK}"], 0

    for cname in C_NAMES:
        if cname not in env:
            return False, [f"missing required output symbol {cname!r}"], 0
        kind, vec = env[cname]
        if kind != "AB" or vec != EXPECTED_OUTPUTS[cname]:
            return False, [f"output {cname} does not match the exact symbolic non-commutative product"], 0

    return True, [], add_count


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

    # Negative control 1: flip sign on one addition (breaks symbolic identity)
    bad_sign = clone()
    for ins in bad_sign["instructions"]:
        if ins["op"] == "add":
            ins["op"] = "sub"
            break

    # Negative control 2: add a 24th multiplication (exceeds rank 23)
    bad_rank = clone()
    bad_rank["instructions"].append({"op": "mul", "out": "M24", "a": "a11", "b": "b11"})

    # Negative control 3: multiply B-form * A-form (violates non-commutative order!)
    bad_order = clone()
    bad_order["instructions"].insert(0, {"op": "mul", "out": "bad_ba", "a": "b11", "b": "a11"})

    # Negative control 4: overwrite input symbol
    bad_overwrite = clone()
    bad_overwrite["instructions"].insert(0, {"op": "copy", "out": "a11", "a": "a12", "a_neg": False})

    # Negative control 5: drop output C33
    bad_missing = clone()
    bad_missing["instructions"] = [x for x in bad_missing["instructions"] if x["out"] != "C33"]

    # Negative control 6: bool for rank
    bad_bool = clone()
    bad_bool["m"] = True

    # Negative control 7: integer for a_neg
    bad_neg_type = clone()
    for ins in bad_neg_type["instructions"]:
        if "a_neg" in ins:
            ins["a_neg"] = 0
            break

    negatives = {
        "flipped add to sub": bad_sign,
        "24th multiplication": bad_rank,
        "non-commutative B*A product": bad_order,
        "overwrite input symbol": bad_overwrite,
        "missing C33 output": bad_missing,
        "bool as dimension": bad_bool,
        "int as a_neg": bad_neg_type,
        "root is list": [baseline],
    }
    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            print(f"SELF-TEST FAILED: negative control accepted: {name}", file=sys.stderr)
            return 1

    print(f"OK: self-test passed (pinned baseline {BASELINE} additions, rank <= {MAX_RANK} symbolically verified over Z<A,B>, {len(negatives)} negative controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to candidate JSON SLP.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative controls.")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless additions < {BASELINE} (paper baseline only).",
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
        print(f"ERROR: valid SLP ({val} additions) does not beat baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
