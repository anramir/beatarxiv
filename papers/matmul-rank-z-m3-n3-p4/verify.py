#!/usr/bin/env python3
"""Exact integer verifier for <3, 3, 4> noncommutative matrix multiplication rank over Z.

Checks exact equality across all 9 x 12 x 12 = 1,296 entries of the tensor of the product
of a 3x3 matrix A and a 3x4 matrix B over Z (no floating-point arithmetic). Pinned
baseline: rank 29 (Smirnov 2013; MIT catalogue copy in Perminov FastMatrixMultiplication).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 29
M, N, P = 3, 3, 4
U_LEN = M * N  # 9, entry A[i][j] at index N*i + j
V_LEN = N * P  # 12, entry B[k][l] at index P*k + l
W_LEN = M * P  # 12, entry C[i][l] at index P*i + l
MAX_BYTES = 5_000_000
MAX_TERMS = 200
MAX_COEFF_ABS = 10**18
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_rank29.json"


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


def _check_vec(v: Any, size: int, label: str) -> list[str]:
    if not isinstance(v, list) or len(v) != size:
        return [f"{label} must be a list of {size} exact integers"]
    for idx, x in enumerate(v):
        if not _is_strict_int(x):
            return [f"{label}[{idx}] must be an exact integer (got {type(x).__name__})"]
        if abs(x) > MAX_COEFF_ABS:
            return [f"{label}[{idx}] exceeds magnitude cap {MAX_COEFF_ABS}"]
    return []


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check validity of a <3,3,4> integer bilinear decomposition. Returns (ok, errors, rank)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0

    fmt = doc.get("format")
    if not isinstance(fmt, list) or fmt != [M, N, P] or any(not _is_strict_int(x) for x in fmt):
        return False, [f"format must be [{M}, {N}, {P}]"], 0

    ring = doc.get("ring")
    if ring != "Z":
        return False, ["ring must be 'Z'"], 0

    terms = doc.get("terms")
    if not isinstance(terms, list) or not terms:
        return False, ["terms must be a non-empty list"], 0
    if len(terms) > MAX_TERMS:
        return False, [f"at most {MAX_TERMS} terms allowed (resource cap)"], 0

    rank_field = doc.get("rank")
    if rank_field is not None:
        if not _is_strict_int(rank_field) or rank_field != len(terms):
            return False, ["rank field must match len(terms) as an exact integer"], 0

    parsed: list[tuple[list[int], list[int], list[int]]] = []
    for t_idx, term in enumerate(terms):
        if not isinstance(term, dict):
            return False, [f"terms[{t_idx}] must be a JSON object"], 0
        for key, size in (("u", U_LEN), ("v", V_LEN), ("w", W_LEN)):
            errs = _check_vec(term.get(key), size, f"terms[{t_idx}].{key}")
            if errs:
                return False, errs, 0
        parsed.append((term["u"], term["v"], term["w"]))

    for a_idx in range(U_LEN):
        i, j = divmod(a_idx, N)
        for b_idx in range(V_LEN):
            k, l = divmod(b_idx, P)
            expected_c = (i * P + l) if j == k else -1
            for c_idx in range(W_LEN):
                total = 0
                for u, v, w in parsed:
                    ua = u[a_idx]
                    if ua == 0:
                        continue
                    vb = v[b_idx]
                    if vb == 0:
                        continue
                    wc = w[c_idx]
                    if wc == 0:
                        continue
                    total += ua * vb * wc
                want = 1 if c_idx == expected_c else 0
                if total != want:
                    return (
                        False,
                        [
                            f"tensor mismatch at A[{i},{j}]*B[{k},{l}] -> C[{c_idx // P},{c_idx % P}]: "
                            f"got {total}, expected {want}"
                        ],
                        0,
                    )

    return True, [], len(parsed)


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

    bad_drop = clone()
    bad_drop["terms"] = bad_drop["terms"][:-1]
    bad_drop["rank"] = len(bad_drop["terms"])

    bad_bool = clone()
    bad_bool["terms"][0]["u"][0] = True

    bad_float = clone()
    bad_float["terms"][0]["u"][0] = 0.0

    bad_ring = clone()
    bad_ring["ring"] = "F2"

    bad_rank_mismatch = clone()
    bad_rank_mismatch["rank"] = 28

    bad_format = clone()
    bad_format["format"] = [3, 4, 3]

    bad_transposed = clone()
    for term in bad_transposed["terms"]:
        w = term["w"]
        term["w"] = [w[P * i + l] for l in range(P) for i in range(M)]

    bad_sign = clone()
    bad_sign["terms"][0]["w"] = [-x for x in bad_sign["terms"][0]["w"]]

    negatives = {
        "dropped term": bad_drop,
        "bool as int": bad_bool,
        "float coeff": bad_float,
        "wrong ring F2": bad_ring,
        "rank field mismatch": bad_rank_mismatch,
        "wrong format": bad_format,
        "transposed output convention": bad_transposed,
        "sign flipped in one term": bad_sign,
        "wrong root type": [baseline_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    print(f"OK: baseline rank {val} verified, {len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned paper baseline (< {BASELINE}).",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON or use --self-test")

    try:
        doc = _load_json(args.candidate)
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    ok, errs, val = verify_candidate(doc)
    if not ok:
        for err in errs:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.require_improvement and not beats_baseline(val):
        print(
            f"ERROR: valid witness (rank {val}) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1

    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
