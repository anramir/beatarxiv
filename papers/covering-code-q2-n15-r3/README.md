# Binary covering code K_2(15, 3) (`covering-code-q2-n15-r3`)

## Problem

Minimize the number of codewords $M$ of a binary code $C \subseteq \{0, 1\}^{15}$ with covering radius at most $R = 3$, meaning every word in $\{0, 1\}^{15}$ lies within Hamming distance $3$ of at least one codeword in $C$.

## Live State of the Art

- **Pinned baseline:** **104 codewords** (Quantavane / Arhan Canli, 2026-12-12, `arhancanli/quantavane-lean-records`, `K15_3_9414860_M104.txt`, Lean 4 kernel-verified, CC BY 4.0). Improves the 38-year-old upper bound of 112 by Honkala & Hamalainen (*IEEE Trans. Inform. Theory* 34, 1988).
- **Target:** `<= 103` codewords.
- **Known lower bound:** **70 codewords** (Gerzson Keri, *Tables for Bounds on Covering Codes*; the raw sphere-covering bound is $\lceil 2^{15} / 576 \rceil = 57$).

## Witness Format

```json
{
  "q": 2,
  "n": 15,
  "radius": 3,
  "codewords": [
    [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    ...
  ]
}
```

Each codeword must be a 15-element list of exact integers `0` or `1`, all distinct. The verifier checks all $2^{15} = 32{,}768$ binary words exactly. `metric_value` is `len(codewords)`.

## Verification

```bash
python3 -I -O papers/covering-code-q2-n15-r3/verify.py --self-test
python3 -I -O papers/covering-code-q2-n15-r3/verify.py papers/covering-code-q2-n15-r3/data/baseline_m104.json
python3 scripts/check_witness.py covering-code-q2-n15-r3 <candidate.json>
```
