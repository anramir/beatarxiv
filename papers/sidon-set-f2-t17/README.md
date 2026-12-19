# Sidon sets in F_2^17: more than 288 points

## Problem

Work in F_2^17, the 131072 bit strings of length 17, where addition is bitwise XOR. A set S is a **Sidon set** when the sums a + b of two distinct elements of S are all different. Equivalently, no four distinct elements of S add up to zero. How large can S be?

Small example in F_2^4: {0, 1, 2, 4, 8, 15} is a Sidon set (its 15 pairwise XORs are all different), while {1, 2, 4, 7} is not, since 1 + 2 = 4 + 7.

## Baseline

- **Source:** D. Thornburgh, *On generalizing cryptographic results to Sidon sets in F_2^n*, [arXiv:2501.11184](https://arxiv.org/abs/2501.11184) (v1, 2025-01-19), Theorem 5.6: for odd n there is a Sidon set in F_2^(2n-1) of size 2^(n-1) + 2 floor((2^(n/2+1) + 1)/4) + 1.
- **Value:** with n = 9 the formula gives 256 + 22 + 1 = **279** in dimension 17. The paper states the formula, not this number.
- **Context:** I. Czerwinski and A. Pott, *On large Sidon sets*, [arXiv:2411.12911v3](https://arxiv.org/abs/2411.12911v3), Table 2, lists 278 for dimension 17 (inverse-function row) and the upper bound 510.

## Current verified record (Lane 2)

- **Source:** Yassir Essai, *New Binary Sidon Set Lower Bounds (OEIS A394031), Exact [N, K, 5]_2 Linear Codes, and an Infinite Family in GF(2)^(4k+1)*, [PALOMAR-2026-12-07-000049-v1](https://data.palomar-registry.org/entries/PALOMAR-2026-12-07-000049-v1.json) (2026-12-07, MIT license; archived at [`PalomarArchive/axiom-archivist--sidon-a394031--721c4db02dd1`](https://github.com/PalomarArchive/axiom-archivist--sidon-a394031--721c4db02dd1/tree/97a2ce34611f7177ca19861ee8d165759ea84054)).
- **Witness:** [`submissions/essai_288.json`](submissions/essai_288.json) holds **288** points in F_2^17 (`a394031_n17_m288_x3.txt`, also Lean 4 verified in Palomar Registry).

## Target

Any Sidon set in F_2^17 with **289 or more** points.

## What is pinned

[`data/thornburgh_thm56_t17_size279.json`](data/thornburgh_thm56_t17_size279.json) holds 279 points. The paper prints no point set, so this one was **built for this benchmark** by following the construction behind the theorem: take the multiplicative subgroup of order 2^9 + 1 = 513 in F_(2^18) (represented with x^18 + x^3 + 1), which is a Sidon set in F_2^18; keep its points in the affine hyperplane that contains the most of them (279 of 513); translate that hyperplane to a linear one and drop one coordinate. The result is a Sidon set in F_2^17 with exactly the size the theorem promises.

The pinned set is maximal: a check over all 131072 vectors found none that can be added. A larger set therefore has to be different, not an extension.

## Witness format

```json
{"t": 17, "points": [0, 37, 65, 260, 554, ...]}
```

Points are distinct integers in 0..131071, at most 1024 of them (the upper bound is 510). The verifier computes the XOR of every pair and rejects the witness if any value repeats. Integers only. `metric_value` is the number of points.

## Verification

```bash
python3 -I -O papers/sidon-set-f2-t17/verify.py --self-test
python3 scripts/check_witness.py sidon-set-f2-t17 <candidate.json>
```
