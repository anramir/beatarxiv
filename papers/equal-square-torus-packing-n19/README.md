# Pack 19 rotating squares on a flat torus

Maximize the area covered by n congruent squares on the unit square flat torus R²/Z². Squares may independently rotate and cross seams, but their interiors and lattice translates may not overlap.

- **Baseline:** 950,000,000, equivalent to 95% covered area.
- **Next target:** Pack 19 congruent squares at a density of at least 0.950000001.
- **Opposite bound:** 1,000,000,000 by the torus area.

The certificate uses rational coordinates and exact separating-axis tests for periodic images; boundary contact is legal. Density is floored at 10^9 ticks, so improvements below the next tick do not score. The source conjectures the baseline is optimal, but does not prove it.

## Witness and verification

JSON denominator D from 1 to 10^12 and 19 squares [x,y,a,b]. Anchor (x,y) and side vector (a,b) are in units 1/D. The second side is (-b,a).

The normalized baseline SHA-256 is `716f442e27ada23d6567901ae9f8eb993074009741cc1bb3e27b015967cf5b66`.

```sh
python3 -I -O papers/equal-square-torus-packing-n19/verify.py --self-test
python3 scripts/check_witness.py equal-square-torus-packing-n19 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Blair, Santangelo and Machta, §II and Table 1](https://arxiv.org/abs/1110.5348v2)
- [Version of record](https://doi.org/10.1088/1742-5468/2012/01/P01018)
