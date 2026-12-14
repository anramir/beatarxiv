# Size of a four-general set in PG(5,4)

Find 22 or more projective points such that every four are independent over GF(4).

Use homogeneous coordinates over GF(4), not arithmetic modulo 4. Test distinct projective points and rank four for every quadruple. The original construction is Francesco Pavese’s; the arXiv paper pins the climb question.

- Baseline: **21**, [versioned paper](https://arxiv.org/abs/2610.03272v1), Sections 6–7 and Appendix A (reproduces Pavese’s construction).
- Opposite bound: **30**. Published verified upper bound 30 (arXiv:2610.03272v1 §8), not the table-only upper bound 29.
- [Original witness or attributed source](https://doi.org/10.1007/s10801-025-01383-w). Normalized point data independently rebuilt from Pavese’s formula as specified in the CC BY 4.0 arXiv paper.
- [Pavese, original 21-point construction, Theorem 4.6 d=3](https://doi.org/10.1007/s10801-025-01383-w)
- [Current Grassl [22,16] code bounds, 4 to 5](https://www.codetables.de/BKLC/BKLC.php?k=16&n=22&q=4)

## Verification

Object with key points: list of nonzero vectors, six entries from 0 to 3; 2 means ω, 3 means ω+1, ω²=ω+1. Proportional vectors denote the same point.

`python3 -I -O verify.py --self-test` checks the pinned witness and rejects invalid controls.

The published set cannot be extended by one point. This does not prove nonexistence of all 22-point sets. No orbit or incumbent-point restriction is imposed.
