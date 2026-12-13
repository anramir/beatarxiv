# Fourteen points with more even distances

Minimize the ratio of the largest to smallest pairwise Euclidean distance among n distinct planar points. Score is the ratio rounded up after multiplying by 10^12.

**Baseline:** 3,315,828,389,057 ticks from the exact rational reconstruction of Cantrell’s 2009 construction.

**Next target:** Give fourteen distinct planar points with a score of at most 3,315,828,389,056 ticks.

**Opposite bound:** 3,151,195,929,925 ticks via the proven D13 bound and monotonicity.

Every one of 91 pairwise squared distances is checked exactly. The opposite comes from D14 ≥ D13 ≥ 3.151195929924547…; its computer-assisted proof is cited rather than rerun. This is d=2, not the d=3 improvement or the Heilbronn triangle objective.

## Witness and verification

JSON with points: fourteen distinct integer coordinate pairs, magnitudes at most 10^40. Uniform scaling leaves the ratio unchanged.

The normalized baseline SHA-256 is `db7fb9a979b004321c77f6ad7e70e03d3d3bcb515b602e0834078864aa15427d`.

```sh
python3 -I -O papers/plane-point-distance-ratio-n14/verify.py --self-test
python3 scripts/check_witness.py plane-point-distance-ratio-n14 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Georgiev et al., Problem 6.50, §30](https://arxiv.org/abs/2511.02864v3)
- [Audet et al., Table 1 and Figure 3](https://doi.org/10.1007/s11590-010-0185-y)
- [Cantrell n=14 construction, Friedman archive](https://erich-friedman.github.io/packing/maxmin/)
- [Jeong v3 Theorem 1(c) and open problems, p. 24](https://hexagonmath.org/pdf/2612.01031v3)
