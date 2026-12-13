# The five-dimensional kissing problem

Maximize the number of real Euclidean unit vectors such that every distinct pair has inner product at most one half. These vectors are equivalent to tangency directions of congruent nonoverlapping balls around a central ball.

**Baseline:** 40 from the classical D5 root system.

**Next target:** Give 41 directions in real five-dimensional space with pairwise angles at least 60 degrees.

**Opposite bound:** 43, Tomar’s exact semidefinite certificate, Theorem 1.

All 780 pairs pass the exact dot-product test. The integer-direction input is a sufficient certificate format, not a restriction on the real optimization problem. Other exact algebraic constructions may be considered through the maintained proof route; floating-point tolerances are not evidence.

## Witness and verification

JSON with vectors: 1 to 43 arrays of five bounded nonzero integer direction coordinates. The verifier tests the angle after implicit normalization.

The normalized baseline SHA-256 is `7f100b1b3a12466c118787ccd07f51eebe9086d3868d8e5c4b52eda89d886378`.

```sh
python3 -I -O papers/kissing-number-d5/verify.py --self-test
python3 scripts/check_witness.py kissing-number-d5 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Cohn and Rajagopal, §2: D5 roots](https://arxiv.org/abs/2412.00937v3)
- [Version of record](https://doi.org/10.1007/s00454-026-00841-x)
- [Tomar, Theorem 1, upper bound 43](https://doi.org/10.5281/zenodo.23638108)
