# Minimum parallel depth of a 21-channel sorting network (`sorting-network-depth-n21`)

## Problem

Minimize the number of parallel comparator layers $D(21)$ in a comparator network on 21 channels (`0..20`) that sorts every input sequence into non-decreasing order. Within each layer, comparators act on pairwise disjoint channel pairs.

## Live State of the Art

- **Pinned baseline:** **12 layers** (100 comparators; Bert Dobbelaere's live *List of Sorting Networks* / `SorterHunter`, MIT license, updated 2026-12-12; matching the depth-12 upper bound of Al-Haj Baddar 2009).
- **Target:** `<= 11` parallel layers.
- **Known lower bound:** **10 layers** (Codish, Cruz-Filipe, Ehlers, Mueller & Schneider-Kamp 2016 proved $D(17) = 10$, which implies $D(21) \ge 10$).
- **Independence:** Unlike $n \in \{18, 19, 20\}$ (which all seek depth 10), improving $D(21)$ from 12 to 11 is open even if $D(18) = 11$ turns out to be optimal.

## Witness Format

```json
{
  "n": 21,
  "layers": [
    [[0, 7], [1, 10], [3, 5]],
    ...
  ]
}
```

Each comparator `[u, v]` must satisfy `0 <= u < v < 21`, and channels may not repeat within a single layer. The verifier exhaustively checks all $2^{21} = 2{,}097{,}152$ binary inputs via the 0-1 principle in bit-parallel integer arithmetic. `metric_value` is `len(layers)`.

## Verification

```bash
python3 -I -O papers/sorting-network-depth-n21/verify.py --self-test
python3 -I -O papers/sorting-network-depth-n21/verify.py papers/sorting-network-depth-n21/data/baseline_depth12.json
python3 scripts/check_witness.py sorting-network-depth-n21 <candidate.json>
```
