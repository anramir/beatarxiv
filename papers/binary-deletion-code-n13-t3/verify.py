#!/usr/bin/env python3
"""Exact verifier for binary 3-deletion-correcting codes of length 13.

Checks that a set of distinct binary strings of length 13 has pairwise disjoint sets of
length-10 subsequences, which is necessary and sufficient to correct up to 3 deletions
(Levenshtein 1966). metric_value is the number of codewords (larger is better). Pinned
baseline: 16 codewords (Weindel & Heckel, arXiv:2504.00613, Table 2 & Figure 15).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

N = 13
T = 3
BASELINE = 16
MAX_CODEWORDS = 1024
MAX_BYTES = 1_000_000
BASELINE_PATH = Path(__file__).resolve().parent / "data" / "baseline_m16.json"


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


def _delete_t_subsequences(word_int: int, n: int, t: int) -> set[int]:
    """Return all distinct binary subsequences of length n - t obtained by t deletions."""
    cur = {word_int}
    length = n
    for _ in range(t):
        nxt: set[int] = set()
        for w in cur:
            for i in range(length):
                lo = w & ((1 << i) - 1)
                hi = w >> (i + 1)
                nxt.add(lo | (hi << i))
        cur = nxt
        length -= 1
    return cur


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Verify a binary 3-deletion-correcting code of length 13. Returns (ok, errors, size)."""
    if not isinstance(doc, dict):
        return False, ["root must be a JSON object"], 0

    if not _is_strict_int(doc.get("n")) or doc["n"] != N:
        return False, [f"n must be the exact integer {N}"], 0
    if not _is_strict_int(doc.get("t")) or doc["t"] != T:
        return False, [f"t must be the exact integer {T}"], 0

    raw = doc.get("codewords")
    if not isinstance(raw, list) or not raw:
        return False, ["codewords must be a non-empty list of binary strings"], 0
    if len(raw) > MAX_CODEWORDS:
        return False, [f"at most {MAX_CODEWORDS} codewords allowed (resource cap)"], 0

    parsed: list[tuple[str, int]] = []
    seen_words: set[str] = set()
    for idx, cw in enumerate(raw):
        if not isinstance(cw, str) or len(cw) != N:
            return False, [f"codewords[{idx}] must be a binary string of length {N}"], 0
        if any(ch not in ("0", "1") for ch in cw):
            return False, [f"codewords[{idx}] must contain only '0' and '1'"], 0
        if cw in seen_words:
            return False, [f"duplicate codeword {cw!r}"], 0
        seen_words.add(cw)
        parsed.append((cw, int(cw, 2)))

    sub_owner: dict[int, str] = {}
    for cw, val in parsed:
        for sub in _delete_t_subsequences(val, N, T):
            prev = sub_owner.get(sub)
            if prev is not None:
                return (
                    False,
                    [
                        f"codewords {prev!r} and {cw!r} share length-{N - T} subsequence "
                        f"{sub:0{N - T}b}"
                    ],
                    0,
                )
            sub_owner[sub] = cw

    return True, [], len(parsed)


def beats_baseline(value: int) -> bool:
    return value > BASELINE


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

    bad_collision = clone()
    bad_collision["codewords"].append("0000000000001")  # shares 0^10 with 0^13

    bad_dup = clone()
    bad_dup["codewords"].append(bad_dup["codewords"][0])

    bad_len = clone()
    bad_len["codewords"][0] = "0" * (N - 1)

    bad_char = clone()
    bad_char["codewords"][0] = "2" + "0" * (N - 1)

    bad_bool = clone()
    bad_bool["t"] = True

    bad_param = clone()
    bad_param["t"] = 2

    negatives = {
        "conflicting 3-deletion codeword": bad_collision,
        "duplicate codeword": bad_dup,
        "wrong codeword length": bad_len,
        "non-binary symbol": bad_char,
        "bool as t parameter": bad_bool,
        "wrong deletion count t": bad_param,
        "empty codewords": {"n": N, "t": T, "codewords": []},
        "wrong root type": [baseline_doc],
    }
    for name, doc in negatives.items():
        if verify_candidate(doc)[0]:
            print(f"SELF-TEST FAILED: negative control '{name}' was accepted", file=sys.stderr)
            return 1

    print(f"OK: baseline {val} codewords verified, {len(negatives) + 1} rejection controls rejected.")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", nargs="?", type=Path)
    p.add_argument("--self-test", action="store_true")
    p.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the witness beats the pinned baseline (> {BASELINE} codewords).",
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
            f"ERROR: valid witness ({val} codewords) does not beat the paper baseline {BASELINE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
