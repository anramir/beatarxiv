# Radius-two covering of 2 x 7 binary torus windows (`binary-torus-window-covering-h2-w7-r2`)

## Problem

Minimize the area $H \times W$ of a doubly periodic binary tile ($H \ge 2$, $W \ge 7$) whose cyclically wrapped $2 \times 7$ windows cover all $2^{14} = 16{,}384$ oriented binary $2 \times 7$ patterns within Hamming distance $r = 2$.

## Live State of the Art

- **Pinned baseline:** **506 cells** ($23 \times 22$ torus; Construction 5 & Example 26 of Chee, Etzion, Ta & Vu, `arXiv:2502.08424v2` / *Designs, Codes and Cryptography* 2025, DOI `10.1007/s10623-025-01726-5`, built from cumulative cyclic shifts of the length-22 `(7, 1)`-CS `1111001010110010000110`).
- **Target:** area `<= 505`.
- **Known lower bound:** **155 cells** (sphere-covering bound $\lceil 2^{14} / (1 + 14 + \binom{14}{2}) \rceil = \lceil 16384 / 106 \rceil = 155$).

## Witness Format

```json
{
  "rows": [
    "1111001010110010000110",
    "1110010101100100001101",
    ...
  ]
}
```

All rows must be equal-length strings over `{'0', '1'}` with `H >= 2`, `W >= 7`, and `H * W <= 16384`. `metric_value` is `H * W`.

## Verification

```bash
python3 -I -O papers/binary-torus-window-covering-h2-w7-r2/verify.py --self-test
python3 -I -O papers/binary-torus-window-covering-h2-w7-r2/verify.py papers/binary-torus-window-covering-h2-w7-r2/data/baseline.json
python3 scripts/check_witness.py binary-torus-window-covering-h2-w7-r2 <candidate.json>
```
