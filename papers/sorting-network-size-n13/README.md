# Minimum Comparator Count for a 13-Channel Sorting Network

- **Problem ID:** `sorting-network-size-n13`
- **Category:** `cs.DS` | **Difficulty:** `frontier`
- **Live SotA Baseline:** **45** comparators (Knuth TAOCP Vol. 3; Bert Dobbelaere `SorterHunter` MIT-licensed `Sort_13_45_10.json`)
- **Next Target:** `<= 44` comparators
- **Lower Bound:** `>= 43` comparators (Bert Dobbelaere live table, building on Harder 2020 `S(12) = 39`)

## Problem Statement

Find an input-oblivious 13-channel sorting network using at most **44** compare-exchange gates (with no restriction on parallel depth).

Minimum sorting-network size `S(n)` is proven optimal through `n = 12` (`S(11) = 35`, `S(12) = 39`; Harder 2020), making `n = 13` the first open size instance, currently bracketed in `[43, 45]`. The pinned 45-comparator baseline `data/baseline_size45.json` is from Bert Dobbelaere's MIT-licensed `SorterHunter` repository.

## Witness Format

```json
{
  "n": 13,
  "comparators": [[0, 12], [1, 10], "..."]
}
```

Each comparator `[u, v]` must satisfy `0 <= u < v < 13`. Correctness is verified exhaustively across all `2^13 = 8,192` binary inputs via the 0-1 principle. `metric_value` is the number of comparators.

## Verification

```bash
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline_size45.json
```
