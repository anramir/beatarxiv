# One-Fold Covering Design C(36, 6, 2)

- **Problem ID:** `covering-design-v36-k6-t2`
- **Category:** `math.CO` | **Difficulty:** `accessible`
- **Live SotA Baseline:** **46** blocks (Arhan Canli / Quantavane, Nov 2026, Lean 4 kernel-verified, CC BY 4.0)
- **Next Target:** `<= 45` blocks
- **Lower Bound:** `>= 43` blocks (Schonheim bound 42 + non-existence of an affine plane of order 6 [Tarry 1900]; a 2026 SAT/DRAT study by Yildiz & Urgen reports `>= 44`)

## Problem Statement

Find a collection of at most **45** distinct 6-element blocks from `{1, ..., 36}` such that every one of the `C(36, 2) = 630` unordered pairs appears in at least one block.

On 5 November 2026, Arhan Canli (Quantavane) improved the upper bound from 47 down to **46** with a Lean 4 kernel-verified design (`C_36_6_2_46.lean`, CC BY 4.0), pinned here in `data/baseline_b46.json`.

## Witness Format

```json
{
  "v": 36,
  "k": 6,
  "t": 2,
  "blocks": [[1, 2, 4, 6, 11, 17], "..."]
}
```

Each block must contain 6 distinct integers in `1..36`, and blocks must be distinct. `metric_value` is the number of blocks.

## Verification

```bash
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline_b46.json
```
