# Shortest 29-Mark Golomb Ruler G(29)

- **Problem ID:** `golomb-ruler-k29`
- **Category:** `math.NT` | **Difficulty:** `frontier`
- **Live SotA Baseline:** length **623** (Singer 1938 projective plane construction over `GF(29)`; confirmed live in Rokicki & Dogon's Golomb table)
- **Next Target:** length `<= 622`
- **Lower Bound:** length `>= 586` (`G(29) >= G(28) + 1`, where `G(28) = 585` was proved optimal by distributed.net OGR-28 in Nov 2022)

## Problem Statement

Find 29 strictly increasing integers `0 = a_1 < a_2 < ... < a_29 <= 622` such that all `C(29, 2) = 406` pairwise differences `a_j - a_i` (`i < j`) are distinct.

Optimal Golomb rulers are exhaustively proven through 28 marks (`G(28) = 585`), making `k = 29` the first open Golomb ruler order. The pinned baseline `data/baseline_len623.json` is the classical Singer (1938) projective plane difference-set construction over `GF(29)` (Public Domain), matching Rokicki & Dogon's live table entry `29 -> 623`.

## Witness Format

```json
{
  "k": 29,
  "marks": [0, 3, 28, "...", 623]
}
```

`metric_value` is the ruler length `marks[-1]`.

## Verification

```bash
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline_len623.json
```
