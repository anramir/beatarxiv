# Binary Covering Code K_2(16, 3)

- **Problem ID:** `covering-code-q2-n16-r3`
- **Category:** `cs.IT` | **Difficulty:** `accessible`
- **Live SotA Baseline:** **180** codewords (Arhan Canli / Quantavane, Dec 2026, Lean 4 verified, CC BY 4.0)
- **Next Target:** `<= 179` codewords
- **Lower Bound:** `>= 115` codewords (Gerzson Keri, Tables for Bounds on Covering Codes)

## Problem Statement

Find a binary covering code of length `n = 16` and covering radius `R = 3` with at most **179** codewords: a set of binary strings in `{0, 1}^16` such that every one of the `2^16 = 65,536` binary words lies within Hamming distance at most 3 of at least one codeword.

In December 2026, Arhan Canli (Quantavane) lowered the long-standing 1995 upper bound of 192 (Hamalainen, Honkala, Litsyn & Ostergard) down to **180** with a Lean 4 kernel-verified code (`K16_3X_1030084787_M180.txt`, CC BY 4.0), pinned here in `data/baseline_m180.json`.

## Witness Format

```json
{
  "q": 2,
  "n": 16,
  "r": 3,
  "codewords": ["0000001101000011", "..."]
}
```

Each codeword may be a 16-character `0`/`1` string or an exact integer in `0..65535`. `metric_value` is the number of distinct codewords.

## Verification

```bash
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline_m180.json
```
