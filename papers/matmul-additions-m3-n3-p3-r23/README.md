# Minimum Additions for Rank-23 3x3 Matrix Multiplication over Z

- **Problem ID:** `matmul-additions-m3-n3-p3-r23`
- **Category:** `cs.SC` | **Difficulty:** `frontier`
- **Live SotA Baseline:** **55** binary additions/subtractions (Greg Sidebottom, `arXiv:2610.27451`, Oct 2026; Apache-2.0 Zenodo `10.5281/zenodo.21240904`)
- **Next Target:** `<= 54` additions

## Problem Statement

Find a standard-basis straight-line bilinear program over `Z` (valid over every non-commutative ring, with no change of basis) that multiplies two `3 x 3` matrices `A` and `B` using at most **23** bilinear products `P_k * Q_k` and at most **54** binary additions/subtractions.

In October 2026 (`arXiv:2610.27451`), Greg Sidebottom achieved **55** additions (13 on the `A` side, 14 on the `B` side, and 28 on the `C` side), improving the prior standard-basis record of 56 (Sun 2026). The pinned baseline `data/baseline_adds55.json` is converted from the Apache-2.0 artifact `i19-55adds-slp.txt` on Zenodo (`10.5281/zenodo.21240904`).

## Witness Format

```json
{
  "m": 3,
  "n": 3,
  "p": 3,
  "rank": 23,
  "instructions": [
    {"op": "sub", "out": "aw0", "a": "a13", "a_neg": false, "b": "a23"},
    {"op": "mul", "out": "M1", "a": "P1", "b": "Q1"},
    {"op": "copy", "out": "C11", "a": "cw11", "a_neg": false}
  ]
}
```

- Predefined inputs are `a11..a33` (`A`-linear forms) and `b11..b33` (`B`-linear forms).
- Allowed ops: `add`, `sub` (1 addition each), `mul` (`A`-form times `B`-form in non-commutative order; at most 23 total), `copy` (free wire alias / unary negation), and `zero` (free zero bilinear form).
- Outputs `C11..C33` are verified by exact symbolic polynomial identity over `Z<A, B>`. `metric_value` is the count of `add`/`sub` instructions.

## Verification

```bash
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline_adds55.json
```
