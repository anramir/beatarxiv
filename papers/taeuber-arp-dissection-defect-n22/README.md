# Divide a hexagon into nearly equal distinct pieces

Minimize the difference between largest and smallest piece areas, in unit triangles, when a triangular-lattice regular hexagon of side n is partitioned into at least two pairwise noncongruent convex polyiamonds. The piece count is not fixed.

**Baseline:** Defect 12 (areas 960, 972, 972) from Roldán’s three-piece construction.

**Next target:** Partition the side-22 hexagon with defect at most 11.

**Opposite bound:** 1, no perfect side-22 partition according to Roldán’s exhaustive range.

The checker covers all 2,904 elementary triangles without overlap. It identifies pieces up to translation, rotation and reflection. Candidate piece count is not fixed: going below 12 requires more than the three pieces used here.

## Witness and verification

JSON with pieces: polygons given in cyclic boundary order by integer axial vertices [q,r], with max(|q|,|r|,|q+r|) ≤ 22. Supply corners only, omitting straight-edge intermediate points.

The normalized baseline SHA-256 is `d2048f718f4a0eb33238d54092fd7fa41c053d57374cc593f226316373c42266`.

```sh
python3 -I -O papers/taeuber-arp-dissection-defect-n22/verify.py --self-test
python3 scripts/check_witness.py taeuber-arp-dissection-defect-n22 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Roldán, Table 1, Proposition 6.1 and exhaustive perfect-dissection discussion](https://arxiv.org/abs/2612.12915v1)
