#!/usr/bin/env python3
"""Exact integer verifier for <5, 5, 5> noncommutative matrix multiplication rank over Z.

A witness is a list of bilinear products m_t = (sum u_t[i,j] A[i][j]) * (sum v_t[k,l] B[k][l])
with integer coefficients, together with integer vectors w_t, such that
C[i][l] = sum_t w_t[i,l] * m_t is the product C = A B of two 5x5 matrices for all A and B over
any ring (the entries of A and B need not commute). This holds exactly when the tensor identity

    sum_t u_t[i,j] * v_t[k,l] * w_t[a,b] == [i == a] * [j == k] * [l == b]

holds for all 25 x 25 x 25 = 15,625 index triples (the Brent equations). All of them are
checked here with exact integer arithmetic. metric_value is the number of products (the rank
of the scheme), so smaller is better.

Published baseline: rank 93 (J. Moosbauer and M. Poole, arXiv:2502.04514, Section 5). The
published scheme is pinned by SHA-256 only, because the authors' repository is GPL-3.0; the
self-test runs on a rank-117 scheme made for this folder. See README.md.

Zero third-party dependencies. Never relies on `assert`, so the rejection controls stay
active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

BASELINE = 93
M, N, P = 5, 5, 5
U_LEN = M * N  # 25, entry A[i][j] at index N*i + j
V_LEN = N * P  # 25, entry B[k][l] at index P*k + l
W_LEN = M * P  # 25, entry C[i][l] at index P*i + l
STANDARD_RANK = M * N * P  # 125 products: the schoolbook algorithm
MAX_BYTES = 1_000_000
MAX_TERMS = 2 * STANDARD_RANK  # no useful scheme needs more products than the schoolbook one
MAX_COEFF_ABS = 10**18
TERM_KEYS = (("u", U_LEN), ("v", V_LEN), ("w", W_LEN))
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_RECORD = PROBLEM_DIR / "data" / "baseline.json"
# Canonical SHA-256 (see canonical_sha256) of the published rank-93 scheme: schemes/555m93_lifted.txt
# at commit 3e2d4dd of the authors' repository, re-indexed as README.md describes. The repository
# is GPL-3.0, so the scheme itself is not copied here.
BASELINE_SHA256 = "42c70ee730459558ca943b4a7382fe41d4866aa6a47eec7e793b2d3e98c50970"
PUBLISHED_SHA256 = {
    BASELINE_SHA256: "schemes/555m93_lifted.txt (Moosbauer and Poole), rank 93",
}
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_rank117.json"
EXAMPLE_VALUE = 117

Term = tuple[list[int], list[int], list[int]]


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


def _check_vec(v: Any, size: int, label: str) -> str:
    if not isinstance(v, list) or len(v) != size:
        return f"{label} must be a list of {size} exact integers"
    for idx, x in enumerate(v):
        if not _is_strict_int(x):
            return f"{label}[{idx}] must be an exact integer (got {type(x).__name__})"
        if abs(x) > MAX_COEFF_ABS:
            return f"{label}[{idx}] exceeds the magnitude cap {MAX_COEFF_ABS}"
    return ""


def _parse(doc: Any) -> tuple[str, list[Term]]:
    """Check the shape of a witness. Returns (error, terms); error is "" when the shape is right."""
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    fmt = doc.get("format")
    if not isinstance(fmt, list) or len(fmt) != 3 or any(not _is_strict_int(x) for x in fmt) or fmt != [M, N, P]:
        return f"format must be [{M}, {N}, {P}]", []
    if doc.get("ring") != "Z":
        return "ring must be 'Z'", []
    terms = doc.get("terms")
    if not isinstance(terms, list) or not terms:
        return "terms must be a non-empty list", []
    if len(terms) > MAX_TERMS:
        return f"at most {MAX_TERMS} terms allowed (resource cap)", []
    if "rank" in doc and (not _is_strict_int(doc["rank"]) or doc["rank"] != len(terms)):
        return "rank, when given, must be the exact integer len(terms)", []
    parsed: list[Term] = []
    for t_idx, term in enumerate(terms):
        if not isinstance(term, dict):
            return f"terms[{t_idx}] must be a JSON object", []
        if len(term) != len(TERM_KEYS) or any(key not in term for key, _ in TERM_KEYS):
            return f"terms[{t_idx}] must have exactly the keys u, v and w", []
        for key, size in TERM_KEYS:
            err = _check_vec(term[key], size, f"terms[{t_idx}].{key}")
            if err:
                return err, []
        parsed.append((term["u"], term["v"], term["w"]))
    return "", parsed


def tensor_error(terms: list[Term]) -> str:
    """Return "" when the terms sum exactly to the <5,5,5> matrix multiplication tensor, else the
    first index triple where they do not. Entry (a, b, c) of the tensor is the coefficient of
    A[a] * B[b] in C[c], with A[i][j] at a = 5i + j, B[k][l] at b = 5k + l, C[i][l] at c = 5i + l."""
    total = [0] * (U_LEN * V_LEN * W_LEN)
    for u, v, w in terms:
        us = [(a, x) for a, x in enumerate(u) if x]
        vs = [(b, y) for b, y in enumerate(v) if y]
        ws = [(c, z) for c, z in enumerate(w) if z]
        if not us or not vs or not ws:
            continue
        for a, x in us:
            row = a * V_LEN * W_LEN
            for b, y in vs:
                xy = x * y
                base = row + b * W_LEN
                for c, z in ws:
                    total[base + c] += xy * z
    pos = 0
    for a in range(U_LEN):
        i, j = divmod(a, N)
        for b in range(V_LEN):
            k, l = divmod(b, P)
            hit = P * i + l if j == k else -1
            for c in range(W_LEN):
                want = 1 if c == hit else 0
                if total[pos] != want:
                    return (
                        f"tensor mismatch at A[{i},{j}]*B[{k},{l}] -> C[{c // P},{c % P}]: "
                        f"got {total[pos]}, expected {want}"
                    )
                pos += 1
    return ""


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check an integer bilinear scheme for 5x5 by 5x5 matrix multiplication. Returns (ok, errors, rank)."""
    err, terms = _parse(doc)
    if err:
        return False, [err], 0
    err = tensor_error(terms)
    if err:
        return False, [err], 0
    return True, [], len(terms)


def _leading_sign(vec: list[int]) -> int:
    for x in vec:
        if x:
            return 1 if x > 0 else -1
    return 1


def canonical_sha256(doc: Any) -> str:
    """SHA-256 of a well-formed witness. It does not depend on the order of the terms or on where
    a term carries its signs: in each term u and v are multiplied by -1 when their first non-zero
    entry is negative, and w by the product of those two signs, which leaves the term unchanged.
    Then one line per term (the 25 entries of u, of v and of w, in decimal, joined by single
    spaces), the lines sorted as strings, each followed by a newline."""
    _, terms = _parse(doc)
    lines = []
    for u, v, w in terms:
        su, sv = _leading_sign(u), _leading_sign(v)
        row = [su * x for x in u] + [sv * x for x in v] + [su * sv * x for x in w]
        lines.append(" ".join(str(x) for x in row))
    lines.sort()
    return hashlib.sha256("".join(line + "\n" for line in lines).encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def _unit(size: int, index: int) -> list[int]:
    vec = [0] * size
    vec[index] = 1
    return vec


def _standard_scheme() -> dict[str, Any]:
    """The schoolbook algorithm: one product A[i][j] * B[j][l] for each of the 125 triples (i, j, l)."""
    terms = [
        {"u": _unit(U_LEN, N * i + j), "v": _unit(V_LEN, P * j + l), "w": _unit(W_LEN, P * i + l)}
        for i in range(M)
        for j in range(N)
        for l in range(P)
    ]
    return {"format": [M, N, P], "ring": "Z", "terms": terms}


def _apply_scheme(terms: list[Term], a: list[int], b: list[int]) -> list[int]:
    """Run the scheme on two concrete integer matrices (row-major lists of 25) and return C."""
    c = [0] * W_LEN
    for u, v, w in terms:
        left = sum(x * y for x, y in zip(u, a))
        right = sum(x * y for x, y in zip(v, b))
        product = left * right
        for idx, z in enumerate(w):
            c[idx] += z * product
    return c


def _matmul(a: list[int], b: list[int]) -> list[int]:
    return [sum(a[N * i + j] * b[P * j + l] for j in range(N)) for i in range(M) for l in range(P)]


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _check_record()
    if err:
        return fail(err)
    # Baseline check. The published rank-93 scheme is pinned by hash only (see README.md), so the
    # self-test checks the pinned record and the comparison with the baseline value; the scheme
    # itself is checked with --check-baseline once rebuilt from the upstream file.
    if beats_baseline(BASELINE) or not beats_baseline(BASELINE - 1):
        return fail("beats_baseline must reject the baseline value and accept the next one")
    if not BASELINE < EXAMPLE_VALUE < STANDARD_RANK <= MAX_TERMS:
        return fail("the constants BASELINE, EXAMPLE_VALUE, STANDARD_RANK and MAX_TERMS are out of order")

    standard = _standard_scheme()
    ok, errs, val = verify_candidate(standard)
    if not ok or val != STANDARD_RANK:
        return fail(f"schoolbook algorithm: ok={ok}, val={val}, errs={errs}")

    example, err = _load(EXAMPLE_PATH)
    if err:
        return fail(err)
    ok, errs, val = verify_candidate(example)
    if not ok or val != EXAMPLE_VALUE:
        return fail(f"example witness: ok={ok}, val={val}, errs={errs}")
    if beats_baseline(val) or canonical_sha256(example) in PUBLISHED_SHA256:
        return fail("the example witness must have higher rank than the baseline and must not be the baseline")

    # Second opinion on the index convention: run both schemes on concrete integer matrices and
    # compare with the product computed directly from the definition.
    mat_a = [(3 * t * t + 5 * t + 1) % 17 - 8 for t in range(U_LEN)]
    mat_b = [(7 * t * t + 2 * t + 3) % 19 - 9 for t in range(V_LEN)]
    direct = _matmul(mat_a, mat_b)
    if direct == _matmul(mat_b, mat_a) or direct == [direct[P * l + i] for i in range(M) for l in range(P)]:
        return fail("the test matrices must not commute and their product must not be symmetric")
    for name, doc in (("schoolbook algorithm", standard), ("example witness", example)):
        if _apply_scheme(_parse(doc)[1], mat_a, mat_b) != direct:
            return fail(f"{name} does not multiply the test matrices correctly")

    def clone() -> Any:
        return json.loads(json.dumps(example))

    negatives: dict[str, Any] = {}

    doc = clone()
    doc["terms"] = doc["terms"][:-1]
    doc["rank"] = len(doc["terms"])
    negatives["last term dropped"] = doc

    doc = clone()
    doc["terms"] = doc["terms"][1:]
    doc["rank"] = len(doc["terms"])
    negatives["first term dropped"] = doc

    doc = clone()
    doc["terms"][0]["w"] = [-x for x in doc["terms"][0]["w"]]
    negatives["sign flipped in one term"] = doc

    doc = clone()
    first = next(idx for idx, x in enumerate(doc["terms"][0]["u"]) if x)
    doc["terms"][0]["u"][first] += 1
    negatives["one coefficient off by one"] = doc

    doc = clone()
    doc["terms"][0]["u"][first] += 2
    negatives["one coefficient off by two (still right modulo 2, wrong over Z)"] = doc

    # w given for the transposed product C^T (index 5*l + i): the trace convention of many
    # catalogues, and of the upstream file of the baseline.
    doc = clone()
    for term in doc["terms"]:
        w = term["w"]
        term["w"] = [w[P * i + l] for l in range(P) for i in range(M)]
    negatives["transposed output convention"] = doc

    doc = clone()
    for term in doc["terms"]:
        term["u"], term["v"] = term["v"], term["u"]
    negatives["left and right factors swapped (computes B*A)"] = doc

    doc = clone()
    doc["terms"][0]["u"][0] = bool(doc["terms"][0]["u"][0])
    negatives["bool as coefficient"] = doc

    doc = clone()
    doc["terms"][0]["u"][0] = float(doc["terms"][0]["u"][0])
    negatives["float as coefficient"] = doc

    doc = clone()
    doc["terms"][0]["u"][0] = str(doc["terms"][0]["u"][0])
    negatives["string as coefficient"] = doc

    doc = clone()
    doc["terms"][0]["u"][0] = MAX_COEFF_ABS + 1
    negatives["coefficient over the magnitude cap"] = doc

    doc = clone()
    doc["terms"][0]["v"] = doc["terms"][0]["v"][:-1]
    negatives["vector one entry short"] = doc

    doc = clone()
    doc["terms"][0]["w"] = doc["terms"][0]["w"] + [0]
    negatives["vector one entry long"] = doc

    doc = clone()
    del doc["terms"][0]["w"]
    negatives["term without w"] = doc

    doc = clone()
    doc["terms"][0]["note"] = "extra"
    negatives["term with an extra key"] = doc

    doc = clone()
    doc["terms"][0] = [doc["terms"][0]["u"], doc["terms"][0]["v"], doc["terms"][0]["w"]]
    negatives["term as a list"] = doc

    doc = clone()
    doc["ring"] = "F2"
    negatives["wrong ring F2"] = doc

    doc = clone()
    del doc["ring"]
    negatives["ring missing"] = doc

    doc = clone()
    doc["rank"] = len(doc["terms"]) - 1
    negatives["rank field understated"] = doc

    doc = clone()
    doc["rank"] = True
    negatives["bool as rank"] = doc

    doc = clone()
    doc["format"] = [M, N, P + 1]
    negatives["wrong format"] = doc

    doc = clone()
    doc["format"] = [float(M), float(N), float(P)]
    negatives["format as floats"] = doc

    doc = clone()
    doc["terms"] = []
    negatives["no terms"] = doc

    doc = clone()
    doc["terms"] = (doc["terms"] * 3)[: MAX_TERMS + 1]
    doc["rank"] = len(doc["terms"])
    negatives["more terms than the resource cap"] = doc

    negatives["wrong root type"] = [example]

    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    print(
        f"OK: baseline record (rank {BASELINE}, pinned by hash) consistent, schoolbook rank {STANDARD_RANK} and "
        f"example rank {val} verified, {len(negatives)} rejection controls rejected."
    )
    return 0


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        doc = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_no_nonfinite,
        )
        return doc, ""
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        return None, f"cannot read {path}: {exc}"


def _check_record() -> str:
    """The pinned baseline record must agree with the constants in this file."""
    record, err = _load(BASELINE_RECORD)
    if err:
        return err
    if not isinstance(record, dict):
        return "data/baseline.json must be a JSON object"
    if record.get("format") != [M, N, P] or record.get("ring") != "Z":
        return "data/baseline.json disagrees with this file on the format or the ring"
    if not _is_strict_int(record.get("value")) or record["value"] != BASELINE:
        return "data/baseline.json disagrees with this file on 'value'"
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
        help=f"Fail unless the witness beats the pinned paper baseline {BASELINE}. "
        "scripts/check_witness.py compares with the live record.",
    )
    parser.add_argument(
        "--check-baseline",
        action="store_true",
        help="Also require the witness to be the published rank-93 scheme pinned by SHA-256, "
        "rebuilt from the authors' file as README.md describes.",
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
        print(f"ERROR: valid witness (rank {val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
