# A stronger lower bound for R(3,13)

A graph without a triangle or independent thirteen-set proves a lower bound of its order plus one.

**Baseline:** 61 from AlphaEvolve’s published sixty-vertex graph.

**Next target:** Give a graph on at least 61 vertices with no triangle and no independent thirteen-set, certifying R(3,13) ≥ 62.

**Opposite bound:** 68, Goedgebeur and Radziszowski, EJC 20(1).

The baseline contains 60 vertices and 349 edges; the checker tests all triangle closures and exhaustively searches for a 13-clique in its complement using a proven proper-coloring bound. Exceeding the node cap is inconclusive, never success. No symmetry requirement on candidate graphs. Proof of the cited upper bound was not rerun.

## Witness and verification

JSON with s=3, t=13, n in 1..70, and edges: lists [u,v] on zero-based labels, without loops or repeated unordered pairs.

The normalized baseline SHA-256 is `fbcba71cf9a98bfce0b2253c8458e7bd6d67cb633989f6bbf620a8fe809f845c`.

```sh
python3 -I -O papers/ramsey-s3-t13/verify.py --self-test
python3 scripts/check_witness.py ramsey-s3-t13 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Nagda, Raghavan and Thakurta, §1.1](https://arxiv.org/abs/2603.09172v2)
- [Goedgebeur and Radziszowski, upper bound 68](https://arxiv.org/abs/1210.5826)
- [Pinned Google Research source matrix](https://raw.githubusercontent.com/google-research/google-research/0d94f8c4d92678ce5f7a0eacae725f79174cfb03/ramsey_number_bounds/improved_bounds/R%283%2C%2013%29%20%3E%3D%2061.txt)
- [Upstream Apache-2.0 license](https://github.com/google-research/google-research/blob/0d94f8c4d92678ce5f7a0eacae725f79174cfb03/LICENSE)

The upstream matrix is from Google Research under the Apache License, Version 2.0. This fixture changes serialization only; the repository LICENSE supplies the same license text.
