# Radius-two covering of 2 × 6 binary windows

Minimize the area of a binary rectangular doubly periodic tile whose consecutive h × w windows cover all oriented binary h × w patterns within Hamming distance r; the tile has at least h rows and w columns.

- **Baseline:** 156 cells (13 × 12) in Construction 5, Example 25.
- **Next target:** Cover all 4096 oriented binary 2 × 6 windows within two mismatches with area at most 155.
- **Opposite bound:** 52 cells by the radius-two Hamming ball volume bound.

Exact replay covers all 4096 target arrays from 144 distinct windows. The verifier checks orientation as given and permits no independent rotations/reflections of a window. The opposite bound counts at most 79 patterns per position.

## Witness and verification

JSON object with rows, a rectangular array of binary strings; at least two rows and six columns. Checker wraps in both directions.

The normalized baseline SHA-256 is `4e367b5edee0a22a81f24a2500a8ff7e2cb0c9a96ec306a82eb048234dd0d993`.

```sh
python3 -I -O papers/binary-torus-window-covering-h2-w6-r2/verify.py --self-test
python3 scripts/check_witness.py binary-torus-window-covering-h2-w6-r2 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Chee, Etzion, Ta and Vu, Construction 5, Example 25](https://arxiv.org/abs/2502.08424v2)
- [Version of record](https://doi.org/10.1007/s10623-025-01726-5)
