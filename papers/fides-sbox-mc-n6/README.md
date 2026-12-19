# Fides-96 6-bit APN S-box Multiplicative Complexity

- **Problem ID:** `fides-sbox-mc-n6`
- **Category:** `cs.CR` | **Difficulty:** `accessible`
- **Live SotA Baseline:** **11** two-input AND gates (Ivan Besevic, Dec 2026, Zenodo `10.5281/zenodo.25317709`, Lean 4 verified)
- **Next Target:** `<= 10` AND gates
- **Lower Bound:** `>= 6` AND gates (GF(2) linear independence of the 6 output bits modulo affine functions)

## Problem Statement

Exhibit an unrestricted Boolean circuit over `{XOR, XNOR, AND, NOT}` that computes the Fides-96 (Bilgin et al., CHES 2013) 6-bit Almost Perfect Nonlinear (APN) S-box using at most **10** two-input AND gates.

In Dec 2026, Ivan Besevic formally certified in Lean 4 an 11-AND circuit for Dillon's 6-bit APN permutation (`dillon_2010_gidney_td3_11and_c1.json`, MIT / CC BY 4.0) together with its exact input-affine equivalence to the Fides CHES 2013 S-box. Composing that affine input map (which uses zero AND gates) yields the pinned 11-AND classical circuit `data/baseline_and11.json`.

## Witness Format

A JSON object:

```json
{
  "inputs": 6,
  "gates": [
    {"op": "NOT", "in": [0]},
    {"op": "XOR", "in": [1, 2]},
    {"op": "AND", "in": [6, 7]}
  ],
  "outputs": [100, 108, 113, 122, 131, 143]
}
```

- Wires `0..5` are the 6 LSB-first input bits.
- Each gate `k` defines wire `6 + k` from earlier wires only (`op` in `{"XOR", "XNOR", "AND", "NOT"}`).
- `outputs` lists the 6 LSB-first output wire indices matching the Fides-96 truth table on all 64 inputs.
- `metric_value` is the number of `AND` gates.

## Verification

```bash
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline_and11.json
```
