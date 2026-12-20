# Matrix multiplication rank of `<5, 5, 5>` over Z: fewer than 93 products

## Problem

Multiplying two 5x5 matrices straight from the definition uses 125 products of one entry of A with one entry of B. A **bilinear scheme** does it with fewer: it forms r products

    m_t = (integer combination of the entries of A) * (integer combination of the entries of B),   t = 1, ..., r,

and then writes every entry of C = AB as an integer combination of m_1, ..., m_r. The entries of A and B are never assumed to commute, so the scheme can be applied to block matrices and used recursively. The smallest possible r is the **rank** of the 5x5 matrix multiplication tensor over Z, written R_Z(<5, 5, 5>). Strassen's 1969 scheme for 2x2 matrices, with 7 products where the definition uses 8, is the first example of the idea.

## Baseline

- **Source:** J. Moosbauer and M. Poole, *Flip Graphs with Symmetry and New Matrix Multiplication Schemes*, [arXiv:2502.04514](https://arxiv.org/abs/2502.04514) (v1 of 2025-02-06), Section 5 (Results). The paper has no table; Section 5 reports a scheme of rank 93 for n = 5, found with the cyclic group C3 imposed as a symmetry, and says that all schemes found could be lifted to coefficients in Z as described in its Section 6.
- **Value:** **93** products. The introduction gives the previous bounds: 97 over arbitrary fields (Kauers and Moosbauer, [arXiv:2212.01175](https://arxiv.org/abs/2212.01175), Table 1) and 94 over F_2 only (Arai, Ichikawa and Hukushima, ISSAC 2024).
- **Still the best value found on 2026-12-20:** the catalogue at [fmm.univ-lille.fr](https://fmm.univ-lille.fr/) (row `<5x5x5:93>`, Moosbauer and Poole 2025), A. Perminov's [rank table](https://github.com/dronperminov/FastMatrixMultiplication/blob/master/docs/ranks.md) (93 in the ZT, Z and Q columns, copy of 2026-11-28) and Table 2 of AlphaEvolve ([arXiv:2506.13131](https://arxiv.org/abs/2506.13131): best known 93, AlphaEvolve 93) all show 93. Web searches for a scheme with 92 products found none.
- **Not proven optimal.** Bläser's general lower bound 5n²/2 − 3n, as quoted in the abstract of [arXiv:1206.1530](https://arxiv.org/abs/1206.1530), gives 47.5 at n = 5, so the rank is at least 48. Sharper lower bounds may exist and were not searched for.

## Target

Any exact integer scheme for the product of two 5x5 matrices with **92 or fewer** products.

## What is pinned, and why only a hash

The authors publish the scheme as `schemes/555m93_lifted.txt` in [jakobmoosbauer/symmetric-flips](https://github.com/jakobmoosbauer/symmetric-flips). That repository is under the **GPL-3.0** licence, so the scheme is **not copied here**. Instead:

- [`data/baseline.json`](data/baseline.json) records the value 93, the upstream commit (`3e2d4dd8acf8`), the SHA-256 of the upstream file and a SHA-256 of the scheme in this folder's format.
- [`data/example_rank117.json`](data/example_rank117.json) is a valid scheme made for this folder. The indices are split into the blocks {0, 1}, {2, 3}, {4}; each of the 8 products of two 2x2 blocks uses Strassen's seven products, and the other 61 scalar products are taken directly: 8 * 7 + 61 = 117. It shows the file format, gives the self-test a real scheme to check, and is not a record.
- [`data/pins.json`](data/pins.json) pins both files.

`--self-test` checks the pinned record, the schoolbook scheme with 125 products, the example scheme and the rejection controls. It does not replay the published scheme, because that scheme is not in the folder.

### Rebuilding the published scheme

The upstream file has one product per line, written as three factors `(combination of a's) (combination of b's) (combination of c's)`; three of its 93 lines are negated as a whole, `-( ... )`. `a<x><y>` is A[x][y] and `b<x><y>` is B[x][y], counted from 1. The file uses the trace convention, in which `c<x><y>` stands for the output entry **C[y][x]**, so the c indices are swapped on the way in. Download the file at the commit in `data/baseline.json`, save the following as `txt_to_json.py`, and run it:

```python
import json, re, sys
terms = []
for line in open(sys.argv[1]):
    if not line.strip():
        continue
    vecs = {"a": [0] * 25, "b": [0] * 25, "c": [0] * 25}
    for sign, coef, var, x, y in re.findall(r"([+-]?)\s*(\d*)\s*([abc])([1-5])([1-5])", line):
        row, col = (int(y), int(x)) if var == "c" else (int(x), int(y))  # c<x><y> is the output entry C[y][x]
        vecs[var][5 * (row - 1) + (col - 1)] += (-1 if sign == "-" else 1) * int(coef or 1)
    if line.lstrip().startswith("-("):  # a whole term written as -( ... ): put the sign on the c factor
        vecs["c"] = [-x for x in vecs["c"]]
    terms.append({"u": vecs["a"], "v": vecs["b"], "w": vecs["c"]})
json.dump({"format": [5, 5, 5], "ring": "Z", "rank": len(terms), "terms": terms}, open(sys.argv[2], "w"))
```

```bash
python3 -I txt_to_json.py 555m93_lifted.txt moosbauer_poole_rank93.json
python3 -I -O papers/matmul-rank-z-m5-n5-p5/verify.py --check-baseline moosbauer_poole_rank93.json
```

`--check-baseline` accepts the file only if it is a valid scheme of rank 93 whose canonical hash equals the pinned one. The hash is taken after sorting the terms and after moving signs so that the first non-zero entry of each `u` and each `v` is positive, so it does not depend on the order of the lines or on which factor carries a sign.

This was done on 2026-12-20 with the copy of the upstream file saved on 2026-12-10 (same file hash): the converted scheme matched the pinned hash and verified with 93 products. All its coefficients lie between -2 and 2. A second, stricter converter that accounts for every character of the file gave the same hash. The upstream repository itself was not downloaded again on 2026-12-20.

## Witness format

```json
{"format": [5, 5, 5], "ring": "Z", "rank": 93,
 "terms": [{"u": [25 integers], "v": [25 integers], "w": [25 integers]}, ...]}
```

Term t stands for the product m_t = (sum of `u[5i+j]` * A[i][j]) * (sum of `v[5k+l]` * B[k][l]), and C[i][l] is the sum over t of `w[5i+l]` * m_t, with all indices counted from 0. `rank` is optional and must equal the number of terms. Each term has exactly the keys `u`, `v` and `w`. Extra keys at the top level, such as a description, are ignored.

The verifier adds up the 93 (or however many) rank-one tensors and compares all 25 x 25 x 25 = 15,625 entries with the matrix multiplication tensor, using integers only. These are the Brent equations: the coefficient of A[i][j] * B[k][l] in C[a][b] must be 1 when j = k, i = a and l = b, and 0 otherwise. `metric_value` is the number of terms.

Limits: files up to 1 MB, at most 250 terms, coefficients at most 10^18 in absolute value. Booleans, floats and strings are not accepted as coefficients. Many catalogues, like the upstream file, store `w` for the transposed product; such a file is rejected until re-indexed.

## Verification

```bash
python3 -I -O papers/matmul-rank-z-m5-n5-p5/verify.py --self-test
python3 -I -O papers/matmul-rank-z-m5-n5-p5/verify.py papers/matmul-rank-z-m5-n5-p5/data/example_rank117.json
python3 -I -O papers/matmul-rank-z-m5-n5-p5/verify.py --check-baseline <published-scheme.json>
python3 scripts/check_witness.py matmul-rank-z-m5-n5-p5 <candidate.json>
```
