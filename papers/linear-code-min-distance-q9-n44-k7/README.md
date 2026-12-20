# Linear [44, 7] codes over GF(9): minimum distance above 31

## Problem

A linear **[n, k] code over GF(9)** is a k-dimensional subspace of GF(9)^n, given by a generator matrix of k independent rows. Its 9^k codewords are all GF(9)-combinations of the rows, and its **minimum distance** d is the smallest number of nonzero coordinates in a nonzero codeword. This benchmark fixes n = 44 and k = 7 and asks for the largest d.

Small example: the [8, 3] Reed-Solomon code over GF(9) has d = 6.

## Baseline

- **Source:** S. Cochinescu, *New linear codes over GF(7), GF(8) and GF(9) from quasi-cyclic codes and Construction X*, [arXiv:2611.14433](https://arxiv.org/abs/2611.14433) (v2 of 2026-11-13), Theorem 1 and Table 1, row [44, 7, 31] over GF(9); the construction is in Section 3.5.
- **Value:** minimum distance **31**, with 2352 codewords of that weight. The table gives 30 as the previous lower bound and 34 as the upper bound.
- **Tables:** on 2026-12-20 [codetables.de](https://www.codetables.de/BKLC/BKLC.php?q=9&n=44&k=7) showed lower bound 30 and upper bound 34 for this cell, so the table had not yet taken up the paper's 31. Its code of distance 30 is a [45, 7, 31] code with one coordinate removed.

## Target

Any linear [44, 7] code over GF(9) with minimum distance **32 or more**.

## What is pinned

[`data/cochinescu_2026_q9_n44_k7_d31.json`](data/cochinescu_2026_q9_n44_k7_d31.json) holds the author's generator matrix, converted from `code.txt` of the Zenodo record [10.5281/zenodo.24112844](https://doi.org/10.5281/zenodo.24112844) (version v1, *A linear [44, 7, 31] code over GF(9)*), which is mirrored in the folder `q9-n44-k7-d31` of [cochinescu/linear-code-records](https://github.com/cochinescu/linear-code-records). The Zenodo record is published under **CC BY 4.0**, and the repository README puts the generator matrices and texts under the same licence. The conversion only rewrites each entry `w^i` as an integer, as described below.

How the file was obtained: the rows were read from the repository page of `code.txt` and written back in the file's own layout. The result is 1316 bytes long and has MD5 `4b2668246cbe464e9e1dc4d1a3659656`, the value the Zenodo record lists for `code.txt`; its SHA-256 is `a0115eb6f60a994f7ae192cb39af614daeb3f8ab316f036f154316a26882d364`.

As a cross-check, the matrix was also rebuilt from Section 3.5 of the paper: rows x^i (g1 | g2 | g3) for i = 0, ..., 5 with circulants of size 14, each followed by 0 0, and a seventh row that is constant on each block (1, then w^7, then w^6) followed by 1 1. The rebuild and the author's file agree entry by entry.

## Witness format

```json
{"q": 9, "n": 44, "k": 7, "generator": [[4, 6, 6, 1, 2, 7, ...], ...]}
```

GF(9) is F_3[w] / (w^2 + 2w + 2), the same field as in the paper. The element b0 + b1 w, with b0 and b1 in {0, 1, 2}, is written as the integer b0 + 3 b1. So 0, 1, 2 are the prime field, 3 stands for w, addition works digit by digit mod 3, and the powers w^0, ..., w^7 are 1, 3, 4, 7, 2, 6, 8, 5. A witness has exactly 7 rows of exactly 44 integers in 0..8.

The paper prints its polynomials in another notation: the digit 0 is zero and a digit e from 1 to 8 stands for w^(e-1). Those digits are not the integers used here. Read as integers, the paper's digits give a different code, of minimum distance 27; the self-test checks this.

The verifier first checks that the rows have rank 7 over GF(9). It then takes the smallest codeword weight over the 597871 messages whose first nonzero coefficient is 1. This is exact for all 9^7 - 1 nonzero codewords, because a codeword and its 8 nonzero scalar multiples have the same weight and every class of multiples has one such message. Integers only; well under a second. `metric_value` is that minimum distance. The self-test checks the field tables against the field axioms, the [8, 3, 6] Reed-Solomon code, a slow reference count on subcodes of the baseline, and the count of 2352 minimum-weight words.

The family `linear-code-min-distance` also holds binary codes, whose witnesses give rows as bit strings, and codes over GF(8); see each benchmark's own README.

## Verification

```bash
python3 -I -O papers/linear-code-min-distance-q9-n44-k7/verify.py --self-test
python3 scripts/check_witness.py linear-code-min-distance-q9-n44-k7 <candidate.json>
```
