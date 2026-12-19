# Maximum perimeter of an equilateral diameter-one 16-gon

Maximize the perimeter of a strictly convex equilateral planar n-gon of Euclidean diameter at most one.

- **Baseline:** 3,135,287,888, exact scaled floor of the A16 construction.
- **Next target:** Find a strict convex equilateral 16-gon of diameter at most one with scaled perimeter at least 3,135,287,889.
- **Opposite bound:** 3,136,548,490, floor of 10^9 times 32 sin(π/32).

This certificate uses bounded-degree univariate polynomials and a sign-change bracket within [-1,1]. Exact intervals and polynomial divisibility certify every equality and inequality, not numeric tolerances. Strict local optimality is not global optimality. Finite scoring ticks ignore smaller improvements.

## Witness and verification

JSON with root polynomial, rational bracket, common coordinate denominator polynomial, sixteen pairs of coordinate numerator polynomials in cyclic order, and claimed score. Coefficients are listed in increasing degree order.

The normalized baseline SHA-256 is `f200d63e3828f94776d5f565e98279d696286a349fa177f1c32b6a23add536c2`.

```sh
python3 -I -O papers/convex-equilateral-small-polygon-n16/verify.py --self-test
python3 scripts/check_witness.py convex-equilateral-small-polygon-n16 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Bingane and Audet, Theorem 1 and Figure 6](https://arxiv.org/abs/2105.10618v4)
- [Ayala Hoffmann and Ayala Coppola, §5.2, Proposition 6.2(2) and §6.7](https://arxiv.org/abs/2611.23066v1)
- [Bingane and Audet, version of record](https://doi.org/10.1007/s00013-022-01745-x)
