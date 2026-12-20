#!/usr/bin/env python3
"""Exact verifier for small 6-ary covering codes of length 8 and covering radius 4 (K_6(8, 4)).

K_q(n, R) is the smallest size of a code C in {0, ..., q-1}^n such that every word of the
space is within Hamming distance R of some codeword. A witness lists the codewords; it is
accepted when all 6^8 = 1679616 words are covered within distance 4. metric_value is the
number of codewords, so smaller is better. Published baseline: 166 codewords
(arXiv:2608.19872, Table 1). The upstream file carries no licence, so only its SHA-256 is
pinned here; see README.md.

Zero third-party dependencies, integer arithmetic only. Never relies on `assert`, so the
rejection controls stay active under `python -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

Q = 6
N = 8
RADIUS = 4
BASELINE = 166
MAX_CODEWORDS = Q ** (N - RADIUS)  # 1296: the trivial code (a, b, c, d, 0, 0, 0, 0) already has this size
MAX_BYTES = 500_000
PROBLEM_DIR = Path(__file__).resolve().parent
BASELINE_RECORD = PROBLEM_DIR / "data" / "baseline.json"
BASELINE_SHA256 = "46c6a41e910e8ddb281ecccfbab0cda3249ef45c061026d3b08a94a4696dc95a"
EXAMPLE_PATH = PROBLEM_DIR / "data" / "example_m1296.json"
EXAMPLE_VALUE = 1296
# Classical small optima (q, n, R) -> K_q(n, R), re-derived by exhaustive search in the self-test.
SMALL_OPTIMA = {(2, 3, 1): 2, (2, 4, 1): 4, (2, 4, 2): 2, (3, 2, 1): 3, (4, 2, 1): 4, (3, 3, 1): 5}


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


def _decode(text: str) -> Any:
    return json.loads(text, object_pairs_hook=_no_dup_pairs, parse_constant=_no_nonfinite)


def _bit(word: tuple[int, ...], q: int) -> int:
    """Position of a word in the bit set: (w_0, ..., w_{n-1}) is bit number sum w_i * q^i."""
    return sum(s * q ** i for i, s in enumerate(word))


def far_set(code: list[tuple[int, ...]], q: int, n: int, radius: int) -> int:
    """Bit set of the words at Hamming distance more than `radius` from every codeword.

    The q^n words are the bits of one Python integer. `near` starts as the code itself. One
    round replaces `near` by the set of words within distance 1 of it: for each position i,
    every word that differs from a word of `near` in position i only is added. After r rounds
    `near` is exactly the set of words within distance r of the code, so `radius` rounds
    decide the question. The work does not depend on the number of codewords.
    """
    size = q ** n
    full = (1 << size) - 1
    near = 0
    for word in code:
        near |= 1 << _bit(word, q)
    for _ in range(radius):
        if near == full:
            break
        grown = near
        for i in range(n):
            step = q ** i  # changing symbol i by one moves a word by `step` bits
            block = q * step
            # The words whose symbol in position i is 0: `step` bits set, then (q - 1) * step
            # bits clear, repeated over the whole space. The division is exact (geometric sum).
            zero_here = ((1 << step) - 1) * (full // ((1 << block) - 1))
            line = 0
            for v in range(q):  # words of `near` with symbol v in position i, moved to symbol 0
                line |= (near >> (v * step)) & zero_here
            for v in range(q):  # then copied to every symbol in position i
                grown |= line << (v * step)
        near = grown
    return full & ~near


def first_uncovered(code: list[tuple[int, ...]], q: int, n: int, radius: int) -> tuple[int, ...] | None:
    """Return a word at distance > radius from every codeword, or None when the code covers q^n."""
    far = far_set(code, q, n, radius)
    if far == 0:
        return None
    idx = (far & -far).bit_length() - 1  # lowest set bit
    return tuple((idx // q ** i) % q for i in range(n))


def _far_set_by_definition(code: list[tuple[int, ...]], q: int, n: int, radius: int) -> int:
    """The same set as far_set, straight from the definition (every word against every codeword).

    Only used by the self-test, on small spaces, as an independent reference for far_set."""
    far = 0
    for word in itertools.product(range(q), repeat=n):
        if all(sum(a != b for a, b in zip(word, c)) > radius for c in code):
            far |= 1 << _bit(word, q)
    return far


def _smallest_cover(q: int, n: int, radius: int, limit: int) -> int:
    """Smallest size up to `limit` of a code with covering radius <= radius, by exhaustive search
    with first_uncovered as the only test (0 when there is none). Adding a fixed word to every
    codeword keeps the covering radius, so the all-zero word may be assumed to be in the code."""
    words = list(itertools.product(range(q), repeat=n))
    for size in range(1, limit + 1):
        for rest in itertools.combinations(words[1:], size - 1):
            if first_uncovered([words[0], *rest], q, n, radius) is None:
                return size
    return 0


def _parse(doc: Any) -> tuple[str, list[tuple[int, ...]]]:
    if not isinstance(doc, dict):
        return "root must be a JSON object", []
    for key, want in (("q", Q), ("n", N), ("radius", RADIUS)):
        if not _is_strict_int(doc.get(key)) or doc[key] != want:
            return f"{key} must be the exact integer {want}", []
    raw = doc.get("codewords")
    if not isinstance(raw, list) or not raw:
        return "codewords must be a non-empty list", []
    if len(raw) > MAX_CODEWORDS:
        return f"at most {MAX_CODEWORDS} codewords are accepted (resource cap)", []
    code: list[tuple[int, ...]] = []
    for w in raw:
        if not isinstance(w, list) or len(w) != N:
            return f"every codeword must be a list of {N} symbols", []
        if any(not _is_strict_int(s) or not 0 <= s < Q for s in w):
            return f"every symbol must be an exact integer in 0..{Q - 1}", []
        code.append(tuple(w))
    if len(set(code)) != len(code):
        return "codewords must be distinct", []
    return "", code


def verify_candidate(doc: Any) -> tuple[bool, list[str], int]:
    """Check a 6-ary code of length 8 with covering radius at most 4. Returns (ok, errors, size)."""
    err, code = _parse(doc)
    if err:
        return False, [err], 0
    missing = first_uncovered(code, Q, N, RADIUS)
    if missing is not None:
        return False, [f"word {list(missing)} is at distance more than {RADIUS} from every codeword"], 0
    return True, [], len(code)


def canonical_sha256(doc: Any) -> str:
    """SHA-256 of a valid witness: the codewords as digit strings, sorted, one per line."""
    _, code = _parse(doc)
    text = "\n".join(sorted("".join(str(s) for s in w) for w in code))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def beats_baseline(value: int) -> bool:
    return value < BASELINE


def _pseudo_random_code(q: int, n: int, size: int, seed: int) -> list[tuple[int, ...]]:
    """A fixed, reproducible list of `size` words (a linear congruential generator; no `random`)."""
    state = seed
    code = []
    for _ in range(size):
        word = []
        for _ in range(n):
            state = (state * 6364136223846793005 + 1442695040888963407) % (1 << 64)
            word.append((state >> 33) % q)
        code.append(tuple(word))
    return code


def self_test() -> int:
    def fail(msg: str) -> int:
        print(f"SELF-TEST FAILED: {msg}", file=sys.stderr)
        return 1

    err = _check_record()
    if err:
        return fail(err)
    # Baseline check. The published 166-word code is pinned by hash only (see README.md), so the
    # self-test checks the pinned record and the comparison with the baseline value; the code
    # itself is checked with --check-baseline once rebuilt from the upstream file.
    if beats_baseline(BASELINE) or not beats_baseline(BASELINE - 1):
        return fail("beats_baseline must reject the baseline value and accept the next smaller one")
    if not BASELINE < EXAMPLE_VALUE <= MAX_CODEWORDS:
        return fail("the constants BASELINE, EXAMPLE_VALUE and MAX_CODEWORDS are out of order")

    # Small exact cases for the covering routine.
    rep3 = [(0, 0, 0), (1, 1, 1)]  # binary repetition code, covering radius 1
    ham3 = [(a, b, (a + b) % 3, (a + 2 * b) % 3) for a in range(3) for b in range(3)]  # perfect ternary Hamming code
    if first_uncovered(rep3, 2, 3, 1) is not None or first_uncovered(ham3, 3, 4, 1) is not None:
        return fail("a perfect code must cover the whole space")
    if first_uncovered(rep3[:1], 2, 3, 1) is None or first_uncovered(ham3[:-1], 3, 4, 1) is None:
        return fail("a perfect code with one codeword removed must leave a word uncovered")
    if first_uncovered(ham3, 3, 4, 0) is None or first_uncovered([(0, 0, 0)], 2, 3, 3) is not None:
        return fail("covering radius 0 and full radius are handled wrongly")
    missing = first_uncovered(rep3[:1], 2, 3, 1)
    if missing is None or sum(x != y for x, y in zip(missing, rep3[0])) <= 1:
        return fail("the reported uncovered word must be far from every codeword")

    # far_set against the definition, on reproducible codes in small spaces and every radius.
    compared = 0
    for q, n in ((2, 6), (3, 4), (4, 3), (5, 3), (6, 2), (6, 3)):
        for size in (1, 2, 5, 9):
            code = _pseudo_random_code(q, n, size, seed=1000 * q + 10 * n + size)
            for radius in range(n + 1):
                if far_set(code, q, n, radius) != _far_set_by_definition(code, q, n, radius):
                    return fail(f"far_set disagrees with the definition for q={q}, n={n}, R={radius}, code {code}")
                compared += 1

    # The checker alone must reproduce small known optima: a checker that is too lax finds a
    # smaller "covering code", one that is too strict finds none of the right size.
    for (q, n, radius), want in SMALL_OPTIMA.items():
        got = _smallest_cover(q, n, radius, want + 1)
        if got != want:
            return fail(f"K_{q}({n}, {radius}): exhaustive search with first_uncovered gives {got}, known value {want}")

    example, err = _load(EXAMPLE_PATH)
    if err:
        return fail(err)
    ok, errs, val = verify_candidate(example)
    if not ok or val != EXAMPLE_VALUE:
        return fail(f"example witness: ok={ok}, val={val}, errs={errs}")
    if beats_baseline(val) or canonical_sha256(example) == BASELINE_SHA256:
        return fail("the example witness must be larger than the baseline and must not be the baseline")

    def clone() -> Any:
        return json.loads(json.dumps(example))

    negatives: dict[str, Any] = {}
    doc = clone()
    doc["codewords"].pop()
    negatives["one codeword removed"] = doc

    doc = clone()
    doc["codewords"][0] = list(doc["codewords"][1])
    negatives["duplicate codeword"] = doc

    doc = clone()
    doc["codewords"].append(list(doc["codewords"][0]))
    negatives["one codeword repeated at the end (also over the cap)"] = doc

    doc = clone()
    doc["codewords"][0][0] = Q
    negatives["symbol out of range"] = doc

    doc = clone()
    doc["codewords"][0][0] = -1
    negatives["negative symbol"] = doc

    doc = clone()
    doc["codewords"][0] = doc["codewords"][0][:-1]
    negatives["short codeword"] = doc

    doc = clone()
    doc["codewords"][0] = doc["codewords"][0] + [0]
    negatives["long codeword"] = doc

    doc = clone()
    doc["codewords"][0][0] = True
    negatives["bool as symbol"] = doc

    doc = clone()
    doc["codewords"][0][0] = 1.0
    negatives["float as symbol"] = doc

    doc = clone()
    doc["codewords"][0] = "00000000"
    negatives["string as codeword"] = doc

    doc = clone()
    doc["radius"] = RADIUS + 1
    negatives["wrong radius parameter"] = doc

    doc = clone()
    doc["q"] = Q + 1
    negatives["wrong alphabet parameter"] = doc

    doc = clone()
    doc["n"] = float(N)
    negatives["length as a float"] = doc

    doc = clone()
    del doc["radius"]
    negatives["radius missing"] = doc

    # The 216 words (a, b, c, 0, 0, 0, 0, 0) have covering radius 5, not 4.
    negatives["covering radius 5 instead of 4"] = {
        "q": Q, "n": N, "radius": RADIUS,
        "codewords": [[a, b, c, 0, 0, 0, 0, 0] for a in range(Q) for b in range(Q) for c in range(Q)],
    }
    negatives["single codeword"] = {"q": Q, "n": N, "radius": RADIUS, "codewords": [[0] * N]}
    negatives["six constant words"] = {"q": Q, "n": N, "radius": RADIUS, "codewords": [[a] * N for a in range(Q)]}
    negatives["empty code"] = {"q": Q, "n": N, "radius": RADIUS, "codewords": []}
    negatives["wrong root type"] = [example]

    for name, bad in negatives.items():
        if verify_candidate(bad)[0]:
            return fail(f"negative control '{name}' was accepted")

    for name, text in (
        ("duplicate JSON key", '{"q": 6, "q": 6, "n": 8, "radius": 4, "codewords": []}'),
        ("non-finite constant", '{"q": 6, "n": 8, "radius": NaN, "codewords": []}'),
    ):
        try:
            _decode(text)
        except ValueError:
            continue
        return fail(f"the JSON reader accepted a file with a {name}")

    print(
        f"OK: baseline record ({BASELINE}, pinned by SHA-256 only) consistent, example code with {val} codewords "
        f"verified, {compared} small cases matched the definition, {len(SMALL_OPTIMA)} small optima reproduced, "
        f"{len(negatives) + 2} rejection controls rejected."
    )
    return 0


def _load(path: Path) -> tuple[Any, str]:
    try:
        if not path.is_file():
            return None, f"{path} is not a regular file"
        if path.stat().st_size > MAX_BYTES:
            return None, f"{path} exceeds {MAX_BYTES} bytes"
        return _decode(path.read_text(encoding="utf-8")), ""
    except (OSError, ValueError, UnicodeDecodeError, RecursionError) as exc:
        return None, f"cannot read {path}: {exc}"


def _check_record() -> str:
    """The pinned baseline record must agree with the constants in this file."""
    record, err = _load(BASELINE_RECORD)
    if err:
        return err
    if not isinstance(record, dict):
        return "data/baseline.json must be a JSON object"
    if not _is_strict_int(record.get("value")) or record["value"] != BASELINE:
        return "data/baseline.json disagrees with BASELINE"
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
        help="Also require the witness to be the published baseline itself (matched by SHA-256; see README.md).",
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
    if args.check_baseline and (val != BASELINE or canonical_sha256(doc) != BASELINE_SHA256):
        print("ERROR: valid witness, but it is not the published baseline pinned by SHA-256", file=sys.stderr)
        return 1
    if args.require_improvement and not beats_baseline(val):
        print(f"ERROR: valid witness (value {val}) does not beat the paper baseline {BASELINE}", file=sys.stderr)
        return 1
    print(json.dumps({"verified": True, "metric_value": val}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
