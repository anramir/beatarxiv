#!/usr/bin/env python3
"""Exact verifier for binary constant-weight codes A(n, d, w) (target: A(28, 8, 6)).

Verifies that a candidate JSON file encodes a set of M distinct binary codewords
(each as an integer bitmask in [0, 2^n) or a 0/1 string of length n) such that:
  1. Every codeword has exact Hamming weight w.
  2. Every pair of distinct codewords has exact Hamming distance >= d.

BASELINE_SIZE = 132 is the paper baseline for A(28, 8, 6) (arXiv:2608.13906v1, Table 1,
row n = 28, column (d, w) = (8, 6): 131 -> 132). The published 132-word code is not
redistributed here because its licence could not be confirmed; data/pins.json holds only
its SHA-256 hashes. The self-test checks a self-built 91-word greedy code
(data/example_greedy_code.json, SHA-256 pinned) plus built-in controls. For every accepted
witness the verifier prints codeword_set_sha256 (SHA-256 of the sorted 28-character 0/1
strings, one per line, each followed by a newline) and whether it equals the pinned hash
of the published code.

Zero third-party dependencies (Python 3.10+ standard library only).
Never relies on `assert` so rejection controls remain active under `python -O`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

PROBLEM_DIR = Path(__file__).resolve().parent
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_greedy_code.json"
EXAMPLE_REL = "data/example_greedy_code.json"
EXAMPLE_SIZE = 91
PINS_PATH = PROBLEM_DIR / "data" / "pins.json"
TARGET_N = 28
TARGET_D = 8
TARGET_W = 6
BASELINE_SIZE = 132
# SHA-256 of the published 132-word code as sorted 0/1 strings, one per line with "\n".
PUBLISHED_SET_SHA256 = "d58f2a2542080315b5d5570c0dfabccd8b6e8508fe1ccdf4aa613143ad792c61"
MAX_BYTES = 5_000_000
MAX_CODEWORDS = 5_000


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


def _parse_word(item: Any, n: int) -> int | None:
    if _is_strict_int(item):
        if 0 <= item < (1 << n):
            return item
        return None
    if isinstance(item, str) and len(item) == n and set(item) <= {"0", "1"}:
        return int(item, 2)
    return None


def verify_code(
    doc: Any,
    expected_n: int = TARGET_N,
    expected_d: int = TARGET_D,
    expected_w: int = TARGET_W,
) -> tuple[bool, list[str], dict[str, Any]]:
    """Verify a binary constant-weight code exhaustively over all pairs."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], {}

    errors: list[str] = []
    for k, exp in (("n", expected_n), ("d", expected_d), ("w", expected_w)):
        val = doc.get(k)
        if not _is_strict_int(val) or val != exp:
            errors.append(f"{k} must equal {exp}, got {val!r}")

    raw_words = doc.get("codewords_uint32")
    if raw_words is None:
        raw_words = doc.get("codewords")
    if isinstance(raw_words, list) and len(raw_words) > MAX_CODEWORDS:
        return False, errors + [f"at most {MAX_CODEWORDS} codewords (resource cap)"], {}
    if not isinstance(raw_words, list) or not raw_words:
        return False, errors + ["codewords (or codewords_uint32) must be a non-empty list"], {}

    if errors:
        return False, errors, {}

    words: list[int] = []
    seen: set[int] = set()
    for idx, item in enumerate(raw_words):
        val = _parse_word(item, expected_n)
        if val is None:
            errors.append(f"codeword[{idx}] invalid for n={expected_n}: {item!r}")
            break
        if val.bit_count() != expected_w:
            errors.append(
                f"codeword[{idx}] has weight {val.bit_count()}, expected {expected_w}"
            )
            break
        if val in seen:
            errors.append(f"codeword[{idx}] is a duplicate: {val}")
            break
        seen.add(val)
        words.append(val)

    if errors:
        return False, errors, {}

    declared_size = doc.get("size")
    if declared_size is not None and (not _is_strict_int(declared_size) or declared_size != len(words)):
        return False, [f"declared size {declared_size!r} != actual codeword count {len(words)}"], {}

    min_dist = expected_n + 1
    m = len(words)
    for i in range(m):
        wi = words[i]
        for j in range(i + 1, m):
            dist = (wi ^ words[j]).bit_count()
            if dist < min_dist:
                min_dist = dist
            if dist < expected_d:
                return (
                    False,
                    [f"pair ({i}, {j}) has Hamming distance {dist} < {expected_d}"],
                    {"size": m, "min_distance_found": dist},
                )

    canon = "".join(format(x, f"0{expected_n}b") + "\n" for x in sorted(words))
    set_sha = hashlib.sha256(canon.encode("ascii")).hexdigest()
    on_target = (expected_n, expected_d, expected_w) == (TARGET_N, TARGET_D, TARGET_W)
    summary = {
        "n": expected_n,
        "d": expected_d,
        "w": expected_w,
        "size": m,
        "min_distance": min_dist if m >= 2 else expected_n,
        "beats_baseline_132": on_target and m > BASELINE_SIZE,
        "codeword_set_sha256": set_sha,
        "matches_published_132_code": on_target and set_sha == PUBLISHED_SET_SHA256,
    }
    return True, [], summary


def self_test() -> int:
    # Pinned example: self-built greedy lexicographic code (91 words, below the baseline 132).
    pins = json.loads(
        PINS_PATH.read_text(encoding="utf-8"),
        object_pairs_hook=_no_dup_pairs,
        parse_constant=_no_nonfinite,
    )
    expected_sha = pins["files"][EXAMPLE_REL]
    actual_sha = hashlib.sha256(EXAMPLE_PATH.read_bytes()).hexdigest()
    if actual_sha != expected_sha:
        print("SELF-TEST FAIL: example code SHA-256 mismatch", file=sys.stderr)
        return 1
    if pins["published_witness"]["codeword_set_sha256"] != PUBLISHED_SET_SHA256:
        print("SELF-TEST FAIL: published-code hash in pins.json differs from verify.py", file=sys.stderr)
        return 1

    example = json.loads(
        EXAMPLE_PATH.read_text(encoding="utf-8"),
        object_pairs_hook=_no_dup_pairs,
        parse_constant=_no_nonfinite,
    )
    ok, errs, info = verify_code(example)
    if (
        not ok
        or info["size"] != EXAMPLE_SIZE
        or info["min_distance"] < TARGET_D
        or info["beats_baseline_132"]
        or info["matches_published_132_code"]
    ):
        print(f"SELF-TEST FAIL: pinned example code check failed: {errs} {info}", file=sys.stderr)
        return 1

    # Positive control: exact small constant-weight code A(7, 4, 3) = 7 (Fano plane blocks)
    fano = {
        "n": 7,
        "d": 4,
        "w": 3,
        "size": 7,
        "codewords": [
            "1101000",
            "0110100",
            "0011010",
            "0001101",
            "1000110",
            "0100011",
            "1010001",
        ],
    }
    ok, errs, info = verify_code(fano, expected_n=7, expected_d=4, expected_w=3)
    if not ok or info["size"] != 7 or info["min_distance"] != 4:
        print(f"SELF-TEST FAIL: valid Fano A(7,4,3) rejected: {errs} {info}", file=sys.stderr)
        return 1

    # Negative control A: distance violation (two words at distance 2 < 4)
    bad_dist = json.loads(json.dumps(fano))
    bad_dist["codewords"].append("1110000")
    bad_dist["size"] = 8
    if verify_code(bad_dist, expected_n=7, expected_d=4, expected_w=3)[0]:
        print("SELF-TEST FAIL: distance violation wrongly accepted", file=sys.stderr)
        return 1

    # Negative control B: wrong weight
    bad_wt = json.loads(json.dumps(fano))
    bad_wt["codewords"][0] = "1111000"
    if verify_code(bad_wt, expected_n=7, expected_d=4, expected_w=3)[0]:
        print("SELF-TEST FAIL: wrong Hamming weight wrongly accepted", file=sys.stderr)
        return 1

    # Negative control C: duplicate codeword
    bad_dup = json.loads(json.dumps(fano))
    bad_dup["codewords"][1] = bad_dup["codewords"][0]
    if verify_code(bad_dup, expected_n=7, expected_d=4, expected_w=3)[0]:
        print("SELF-TEST FAIL: duplicate codeword wrongly accepted", file=sys.stderr)
        return 1

    # Negative control D: JSON true used as the integer 1 (as a parameter and as a codeword)
    bad_bool = json.loads(json.dumps(fano))
    bad_bool["codewords"][0] = True
    if verify_code(bad_bool, expected_n=7, expected_d=4, expected_w=3)[0]:
        print("SELF-TEST FAIL: boolean codeword wrongly accepted", file=sys.stderr)
        return 1
    if verify_code({"n": True, "d": 2, "w": 1, "codewords": [1]}, expected_n=1, expected_d=2, expected_w=1)[0]:
        print("SELF-TEST FAIL: boolean parameter wrongly accepted", file=sys.stderr)
        return 1

    # Negative control E: the example code with one word moved to distance 6 from another
    bad_ex = json.loads(json.dumps(example))
    w0 = bad_ex["codewords"][0]
    ones = [i for i, c in enumerate(w0) if c == "1"]
    zeros = [i for i, c in enumerate(w0) if c == "0"]
    chars = list(w0)
    for i in ones[:3]:
        chars[i] = "0"
    for i in zeros[:3]:
        chars[i] = "1"
    bad_ex["codewords"].append("".join(chars))
    bad_ex["size"] = len(bad_ex["codewords"])
    if verify_code(bad_ex)[0]:
        print("SELF-TEST FAIL: distance-6 pair in the example code wrongly accepted", file=sys.stderr)
        return 1

    # Negative control F: wrong length (27-character words) and wrong declared parameters
    bad_len = json.loads(json.dumps(example))
    bad_len["codewords"] = [w[:-1] for w in bad_len["codewords"]]
    if verify_code(bad_len)[0]:
        print("SELF-TEST FAIL: 27-character words wrongly accepted", file=sys.stderr)
        return 1
    bad_par = json.loads(json.dumps(example))
    bad_par["d"] = 6
    if verify_code(bad_par)[0]:
        print("SELF-TEST FAIL: wrong declared d wrongly accepted", file=sys.stderr)
        return 1

    print("OK: self-test passed (pinned 91-word example A(28,8,6) code and Fano A(7,4,3)=7 verified, 8 rejection controls rejected).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify a binary constant-weight code A(28, 8, 6).")
    parser.add_argument("code_json", nargs="?", type=Path, help="Path to candidate JSON code file.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in positive and negative controls.")
    parser.add_argument("--require-improvement", action="store_true", help="Fail unless size >= 133. Compares with the pinned paper baseline only; scripts/check_witness.py compares with the live record.")
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.code_json is None:
        parser.print_help(sys.stderr)
        return 2

    try:
        if not args.code_json.is_file():
            print(f"ERROR: {args.code_json} is not a regular file", file=sys.stderr)
            return 1
        if args.code_json.stat().st_size > MAX_BYTES:
            print(f"ERROR: {args.code_json} exceeds {MAX_BYTES} bytes", file=sys.stderr)
            return 1
        doc = json.loads(
            args.code_json.read_text(encoding="utf-8"),
            object_pairs_hook=_no_dup_pairs,
            parse_constant=_no_nonfinite,
        )
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        print(f"ERROR: failed to read {args.code_json}: {exc}", file=sys.stderr)
        return 1

    ok, errs, summary = verify_code(doc)
    if not ok:
        print("VERIFICATION FAILED:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1

    summary = {"verified": True, "metric_value": summary["size"], **summary}
    print(json.dumps(summary, indent=2))
    if args.require_improvement and not summary["beats_baseline_132"]:
        print(f"NOTE: valid A(28,8,6) code of size {summary['size']}, does not beat 132.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
