# Fit two 252-vertex unit simplices into 251 dimensions

Each of the two groups of 252 points must have all its internal distances equal to 1. Across the groups, each distance must be either 1 or a common second distance greater than 1, with both distances attained in the full set. The target is **dimension 251**, which is already needed by either simplex alone.

[Pervutinskiy and Musin, Theorem 2](https://arxiv.org/abs/2612.17329v1), give dimension 252 by placing two copies of a unit simplex on parallel hyperplanes one unit apart. The pinned prism description replays all 126,756 pairs: 63,504 unit distances and 63,252 distances of √2. The first simplex spans 251 dimensions, and the perpendicular height adds one.

To certify dimension 251, [Theorem 6 and §2.3](https://arxiv.org/abs/2612.17329v1) reduce the task to a 252-by-252 binary incidence matrix indicating the short cross-distances. The only permitted distance ratio parameter is s=8 (long squared distance 8/7). Rows have weights 91 or 175, with both weights present. Two rows intersect in 42, 70, or 126 positions for low–low, mixed, or high–high weights, respectively. These conditions verify the geometry: with the first simplex centered at the origin, each second-simplex point is one seventh of the sum of the first-simplex vertices indexed by its incidence row. The row weights and intersections give the required two distances within that same 251-dimensional hyperplane.

## Witness

Submit a JSON object with `kind` set to `incidence` and `rows` holding 252 strings of 252 binary digits. There is no symmetry or fixed block-size pattern beyond the stated row and intersection checks.

```sh
python3 -I -O papers/two-distance-equal-simplices-n252/verify.py --self-test
python3 scripts/check_witness.py two-distance-equal-simplices-n252 candidate.json
```
