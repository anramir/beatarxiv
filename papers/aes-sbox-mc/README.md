# Multiplicative complexity of the FIPS 197 AES 8-bit S-box (`aes-sbox-mc`)

## Problem

Minimize the number of 2-input `AND` gates in an unrestricted Boolean circuit over `{XOR, XNOR, AND, NOT}` that computes the standard FIPS 197 AES 8-bit forward S-box on all 256 byte inputs.

## Live State of the Art

- **Pinned baseline:** **28 AND gates** (124 total gates: 28 AND, 70 XOR, 26 XNOR; AND depth 5). Contributed by Milad Nasr on 2026-09-24 to the NIST Circuit Complexity Repository (`usnistgov/Circuits`, `aes-sbox-a28-ad5-g124-gd27-xx96-26.circ.txt`), superseding Boyar–Peralta's long-standing 32-AND construction and `@umizame`'s 29-AND circuit.
- **Target:** `<= 27` AND gates.
- **Known lower bound:** **13 AND gates**. Every Boolean function of algebraic degree $d$ requires at least $d - 1$ AND gates (Boyar, Peralta, Pochon 2000), so the first 5 AND gates span only polynomials of degree $\le 6$. Because the degree-7 part of the 8 output bits of the FIPS 197 AES S-box has $\mathbb{F}_2$-rank 8, at least 8 additional AND gates are required ($5 + 8 = 13$).

## Witness Format

```json
{
  "inputs": 8,
  "gates": [
    {"op": "XOR", "in": [0, 5]},
    {"op": "AND", "in": [8, 1]}
  ],
  "outputs": [131, 130, 129, 128, 127, 126, 125, 124]
}
```

- Input wires `0..7` are `U0..U7` in MSB-first bit order (`U0` = bit 7, `U7` = bit 0).
- Gate `k` defines wire `8 + k` and may reference only earlier wires `0 .. 7 + k`.
- Allowed ops: `XOR`, `XNOR`, `AND` (2 inputs), `NOT` (1 input).
- `outputs` lists the 8 wire indices for `S0..S7` (MSB-first). `metric_value` is the count of `AND` gates.

## Verification

```bash
python3 -I -O papers/aes-sbox-mc/verify.py --self-test
python3 -I -O papers/aes-sbox-mc/verify.py papers/aes-sbox-mc/data/baseline_and28.json
python3 scripts/check_witness.py aes-sbox-mc <candidate.json>
```
