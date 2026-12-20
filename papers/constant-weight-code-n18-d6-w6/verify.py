#!/usr/bin/env python3
"""Exact verifier for binary constant-weight codes with n = 18, d = 6, w = 6.

A(18, 6, 6) is the largest number of binary words of length 18 and Hamming weight
exactly 6 such that any two distinct words are at Hamming distance at least 6.

A candidate file is a JSON object
    {"n": 18, "d": 6, "w": 6, "size": <optional int>, "codewords": [...]}
Each codeword is an 18-character string of the characters 0 and 1, or an integer in
[0, 2^18) that stands for the word given by its 18-digit binary expansion. The two
forms may be mixed. The key "codewords_uint32" is accepted in place of "codewords"
(not together with it). Other keys, such as "source" or "note", are ignored.

Checks, all in exact integer arithmetic:
  1. n, d and w are the integers 18, 6 and 6 (JSON true/false and floats are refused).
  2. Every codeword has length 18 and Hamming weight exactly 6.
  3. The codewords are pairwise distinct.
  4. Every pair of codewords is at Hamming distance at least 6 (all pairs are tested).
  5. "size", when present, is an integer equal to the number of codewords.
The metric value is the number of codewords. More is better.

Resource caps: the file may hold at most MAX_BYTES bytes and at most MAX_CODEWORDS
words. The word cap does not shut out any valid code: each word of weight 6 contains
15 sets of 4 positions, two words that share such a set are at distance at most 4, and
18 positions have only 3060 sets of 4, so a valid code has at most 3060 / 15 = 204 words.

BASELINE_SIZE = 133 is the value in C. D. Rosin, "Automated Discovery of Improved
Constant Weight Binary Codes", arXiv:2603.00174v1, Table 1, row (n, d, w) = (18, 6, 6)
(prior 132, new 133). The 133-word code published with that paper is pinned in
data/rosin_a18_6_6_133.json (MIT License, Copyright (c) 2026 Christopher Rosin) and is
replayed by --self-test.

Python 3.10+ standard library only. No floating point. No `assert`, so every check
stays active under `python -O`.

Usage:
    python3 -I -O verify.py --self-test
    python3 -I -O verify.py candidate.json
    python3 -I -O verify.py --require-improvement candidate.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

TARGET_N = 18
TARGET_D = 6
TARGET_W = 6
BASELINE_SIZE = 133

MAX_BYTES = 200_000
MAX_CODEWORDS = 1024

PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_REL = "data/rosin_a18_6_6_133.json"
BASELINE_PATH = PROBLEM_DIR / BASELINE_REL
PINS_PATH = PROBLEM_DIR / "data" / "pins.json"
# SHA-256 of the bytes of data/rosin_a18_6_6_133.json (also recorded in data/pins.json).
BASELINE_FILE_SHA256 = "fb3ca7fc1c8b7b025d7c236031fb58941987900508c4eaa3804d2b7728414286"


def _is_strict_int(x: Any) -> bool:
    """True for an exact integer; False for bool, float, str and everything else."""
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


def load_strict(text: str) -> Any:
    """Parse JSON, refusing duplicate keys and NaN/Infinity."""
    return json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def read_json_file(path: Path) -> Any:
    """Read a regular file of at most MAX_BYTES bytes as strict UTF-8 JSON.

    Raises OSError, ValueError (this covers bad UTF-8 and bad JSON) or RecursionError.
    """
    if not path.is_file():
        raise ValueError("not a regular file")
    if path.stat().st_size > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    with open(path, "rb") as fh:
        raw = fh.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"file exceeds {MAX_BYTES} bytes")
    return load_strict(raw.decode("utf-8"))


def _short(item: Any) -> str:
    text = repr(item)
    return text if len(text) <= 48 else text[:45] + "..."


def _parse_word(item: Any, n: int) -> int | None:
    """Return the word as an integer bitmask, or None if the item is not a word of length n."""
    if _is_strict_int(item):
        if 0 <= item < (1 << n):
            return item
        return None
    if type(item) is str and len(item) == n and all(c in "01" for c in item):
        return int(item, 2)
    return None


def check_code(
    doc: Any, n: int = TARGET_N, d: int = TARGET_D, w: int = TARGET_W
) -> tuple[list[str], int]:
    """Check a constant-weight code. Returns (errors, number of codewords).

    The list of errors is empty exactly when the document is a valid code for (n, d, w).
    """
    if type(doc) is not dict:
        return ["root must be a JSON object"], 0
    for key, expected in (("n", n), ("d", d), ("w", w)):
        val = doc.get(key)
        if not _is_strict_int(val) or val != expected:
            return [f'"{key}" must be the integer {expected}, got {_short(val)}'], 0

    has_plain = "codewords" in doc
    has_uint = "codewords_uint32" in doc
    if has_plain and has_uint:
        return ['give "codewords" or "codewords_uint32", not both'], 0
    if not has_plain and not has_uint:
        return ['missing "codewords" list'], 0
    raw = doc["codewords"] if has_plain else doc["codewords_uint32"]
    if type(raw) is not list or not raw:
        return ["codewords must be a non-empty list"], 0
    if len(raw) > MAX_CODEWORDS:
        return [f"at most {MAX_CODEWORDS} codewords are read (resource cap)"], 0

    words: list[int] = []
    first_index: dict[int, int] = {}
    for idx, item in enumerate(raw):
        val = _parse_word(item, n)
        if val is None:
            return [
                f"codeword[{idx}] is not a 0/1 string of length {n} or an integer in "
                f"[0, 2^{n}): {_short(item)}"
            ], 0
        weight = val.bit_count()
        if weight != w:
            return [f"codeword[{idx}] has weight {weight}, expected {w}"], 0
        if val in first_index:
            return [f"codeword[{idx}] repeats codeword[{first_index[val]}]"], 0
        first_index[val] = idx
        words.append(val)

    if "size" in doc:
        size = doc["size"]
        if not _is_strict_int(size) or size != len(words):
            return [f'"size" is {_short(size)} but the file holds {len(words)} codewords'], 0

    m = len(words)
    for i in range(m):
        wi = words[i]
        for j in range(i + 1, m):
            dist = (wi ^ words[j]).bit_count()
            if dist < d:
                return [
                    f"codeword[{i}] and codeword[{j}] are at Hamming distance {dist}, below {d}"
                ], 0
    return [], m


def beats_baseline(value: int) -> bool:
    return value > BASELINE_SIZE


def _move_ones(word: str, count: int) -> str:
    """Move the first `count` ones of a 0/1 string onto its first `count` zeros."""
    ones = [i for i, c in enumerate(word) if c == "1"][:count]
    zeros = [i for i, c in enumerate(word) if c == "0"][:count]
    chars = list(word)
    for i in ones:
        chars[i] = "0"
    for i in zeros:
        chars[i] = "1"
    return "".join(chars)


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    # 1. The pinned 133-word code: file hash, then a full replay.
    try:
        pins = read_json_file(PINS_PATH)
        actual_sha = hashlib.sha256(BASELINE_PATH.read_bytes()).hexdigest()
        baseline = read_json_file(BASELINE_PATH)
    except (OSError, ValueError, RecursionError) as exc:
        return fail(f"cannot read the pinned data: {exc}")
    files = pins.get("files") if type(pins) is dict else None
    if type(files) is not dict or files.get(BASELINE_REL) != actual_sha:
        return fail("data/pins.json does not match the pinned baseline file")
    if actual_sha != BASELINE_FILE_SHA256:
        return fail("the pinned baseline file does not match the hash in verify.py")
    errs, size = check_code(baseline)
    if errs or size != BASELINE_SIZE:
        return fail(f"pinned baseline did not replay to {BASELINE_SIZE}: {errs} size={size}")
    if beats_baseline(size) or not beats_baseline(BASELINE_SIZE + 1):
        return fail("improvement test is wrong at the baseline")
    base = baseline["codewords"]
    if any(type(x) is not str for x in base):
        return fail("pinned baseline codewords must be 0/1 strings")

    def doc_of(codewords: list[Any], **extra: Any) -> dict[str, Any]:
        doc: dict[str, Any] = {"n": TARGET_N, "d": TARGET_D, "w": TARGET_W, "codewords": codewords}
        doc.update(extra)
        return doc

    # 2. Positive controls.
    as_ints = [int(x, 2) for x in base]
    mixed = [x if i % 2 else int(x, 2) for i, x in enumerate(base)]
    positives: dict[str, tuple[Any, int]] = {
        "baseline as integers": (doc_of(as_ints), BASELINE_SIZE),
        "baseline with strings and integers mixed": (doc_of(mixed, size=BASELINE_SIZE), BASELINE_SIZE),
        "baseline under the key codewords_uint32": (
            {"n": TARGET_N, "d": TARGET_D, "w": TARGET_W, "codewords_uint32": as_ints},
            BASELINE_SIZE,
        ),
        "baseline with coordinates reversed and words reversed": (
            doc_of([x[::-1] for x in reversed(base)]),
            BASELINE_SIZE,
        ),
        "baseline without its last word": (doc_of(base[:-1]), BASELINE_SIZE - 1),
        "a single word": (doc_of([base[0]]), 1),
    }
    for name, (doc, want) in positives.items():
        errs, size = check_code(doc)
        if errs or size != want:
            return fail(f"positive control '{name}' gave {errs} size={size}, expected {want}")
    fano = ["1101000", "0110100", "0011010", "0001101", "1000110", "0100011", "1010001"]
    errs, size = check_code({"n": 7, "d": 4, "w": 3, "size": 7, "codewords": fano}, 7, 4, 3)
    if errs or size != 7:
        return fail(f"Fano plane code A(7,4,3) = 7 was rejected: {errs}")
    errs, size = check_code({"n": 1, "d": 2, "w": 1, "codewords": ["1"]}, 1, 2, 1)
    if errs or size != 1:
        return fail(f"one-bit code was rejected: {errs}")

    # 3. Negative controls. Each must be rejected, and for the reason named.
    first = base[0]
    one_at = first.index("1")
    zero_at = first.index("0")
    weight5 = first[:one_at] + "0" + first[one_at + 1:]
    weight7 = first[:zero_at] + "1" + first[zero_at + 1:]
    at_distance_2 = _move_ones(first, 1)
    at_distance_4 = _move_ones(first, 2)
    if at_distance_2 in base or at_distance_4 in base:
        return fail("internal: a distance control collides with a baseline word")
    high_bit = (1 << TARGET_N) | (int(first, 2) & ~(1 << (TARGET_N - 1 - one_at)))
    negatives: dict[str, tuple[Any, str]] = {
        "duplicated word": (doc_of(base + [base[0]]), "repeats"),
        "duplicated word, once as string and once as integer": (
            doc_of(base + [int(base[5], 2)]),
            "repeats",
        ),
        "word of weight 5": (doc_of([weight5] + base[1:]), "weight 5"),
        "word of weight 7": (doc_of([weight7] + base[1:]), "weight 7"),
        "two words at distance 4": (doc_of(base + [at_distance_4]), "Hamming distance 4"),
        "two words at distance 2": (doc_of(base + [at_distance_2]), "Hamming distance 2"),
        "JSON true as a codeword": (doc_of([True] + base[1:]), "codeword[0] is not"),
        "float as a codeword": (doc_of([float(as_ints[0])] + base[1:]), "codeword[0] is not"),
        "19-character word": (doc_of([first + "0"] + base[1:]), "codeword[0] is not"),
        "17-character word": (doc_of([first[:-1]] + base[1:]), "codeword[0] is not"),
        "integer with bit 18 set (a 19-bit word)": (doc_of([high_bit] + base[1:]), "codeword[0] is not"),
        "negative integer": (doc_of([-1] + base[1:]), "codeword[0] is not"),
        "word with a character other than 0 and 1": (
            doc_of(["2" + first[1:]] + base[1:]),
            "codeword[0] is not",
        ),
        "word given as a list of positions": (doc_of([[0, 1, 2, 3, 4, 5]]), "codeword[0] is not"),
        "declared d = 4": ({**doc_of(base), "d": 4}, '"d" must be'),
        "declared w = 5": ({**doc_of(base), "w": 5}, '"w" must be'),
        "declared n = 19": ({**doc_of(base), "n": 19}, '"n" must be'),
        "n given as the float 18.0": ({**doc_of(base), "n": 18.0}, '"n" must be'),
        "n missing": ({"d": TARGET_D, "w": TARGET_W, "codewords": base}, '"n" must be'),
        "declared size 134 for 133 words": (doc_of(base, size=BASELINE_SIZE + 1), '"size" is'),
        "size given as true": (doc_of([base[0]], size=True), '"size" is'),
        "both codeword keys": (doc_of(base, codewords_uint32=as_ints), "not both"),
        "no codeword key": ({"n": TARGET_N, "d": TARGET_D, "w": TARGET_W}, "missing"),
        "empty codeword list": (doc_of([]), "non-empty list"),
        "codewords given as an object": (doc_of({"0": first}), "non-empty list"),
        "more words than the cap": (doc_of([first] * (MAX_CODEWORDS + 1)), "resource cap"),
        "list at the root": ([doc_of(base)], "root must be"),
    }
    for name, (doc, reason) in negatives.items():
        errs, size = check_code(doc)
        if not errs or size != 0:
            return fail(f"negative control '{name}' was accepted")
        if reason not in errs[0]:
            return fail(f"negative control '{name}' was rejected for another reason: {errs[0]}")
    errs, _ = check_code({"n": True, "d": 2, "w": 1, "codewords": ["1"]}, 1, 2, 1)
    if not errs:
        return fail("JSON true was accepted as n = 1")
    count = len(negatives) + 1

    # 4. The strict JSON reader.
    bad_texts = {
        "duplicate JSON key": '{"n": 18, "n": 18, "d": 6, "w": 6, "codewords": []}',
        "NaN": '{"n": NaN}',
        "Infinity": '{"n": Infinity}',
        "truncated JSON": '{"n": 18, "d": 6',
    }
    for name, text in bad_texts.items():
        try:
            load_strict(text)
        except ValueError:
            count += 1
            continue
        return fail(f"strict reader accepted: {name}")

    print(
        f"OK: self-test passed (pinned {BASELINE_SIZE}-word A(18,6,6) code replayed, "
        f"{len(positives) + 2} positive controls accepted, {count} rejection controls rejected)."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify a binary constant-weight code with n = 18, d = 6, w = 6."
    )
    parser.add_argument("candidate", nargs="?", type=Path, help="Path to a candidate JSON code file.")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Replay the pinned baseline and run the built-in positive and negative controls.",
    )
    parser.add_argument(
        "--require-improvement",
        action="store_true",
        help=f"Fail unless the code has more than {BASELINE_SIZE} words. This compares with the "
        "pinned paper baseline only; scripts/check_witness.py compares with the live record.",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.candidate is None:
        parser.error("provide a candidate JSON file or use --self-test")

    try:
        doc = read_json_file(args.candidate)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"ERROR: cannot read {args.candidate}: {exc}", file=sys.stderr)
        return 1

    errs, size = check_code(doc)
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(size):
        print(
            f"ERROR: valid code of size {size} does not beat the paper baseline {BASELINE_SIZE}",
            file=sys.stderr,
        )
        return 1
    print(json.dumps({"verified": True, "metric_value": size}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
