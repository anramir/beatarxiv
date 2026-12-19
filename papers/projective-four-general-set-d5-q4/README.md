# Size of a four-general set in PG(5,4) (closed at exact 21)

Closed at exact `M_3(5, 4) = 21`: no 22-point four-general set exists in `PG(5, 4)`.

Use homogeneous coordinates over GF(4), not arithmetic modulo 4. Test distinct projective points and rank four for every quadruple. The original 21-point construction is Francesco Pavese’s; `arXiv:2610.03272v1` pins the climb question, and Thomas Feulner (2012/2014) proved the nonexistence of the equivalent linear `[22, 16, 5]_4` code.

- Baseline (verified exact maximum): **21**, [versioned paper](https://arxiv.org/abs/2610.03272v1), Sections 6–7 and Appendix A (reproduces Pavese’s construction).
- Opposite bound (matching upper bound): **21**, Thomas Feulner, *Classification and nonexistence results for linear codes with prescribed minimum distances*, *Designs, Codes and Cryptography* 70(1–2), 127–138 (2014; online 2012, [DOI `10.1007/s10623-012-9700-8`](https://doi.org/10.1007/s10623-012-9700-8)), and Feulner's Bayreuth PhD dissertation ([URN `urn:nbn:de:bvb:703-epub-42-1`](https://epub.uni-bayreuth.de/id/eprint/42/), Table 6.2 p. 140 and `cd/results/ub4.html`), proving no linear `[22, 16, 5]_4` code exists.
- [Original witness or attributed source](https://doi.org/10.1007/s10801-025-01383-w). Normalized point data independently rebuilt from Pavese’s formula as specified in the CC BY 4.0 arXiv paper.
- [Pavese, original 21-point construction, Theorem 4.6 d=3](https://doi.org/10.1007/s10801-025-01383-w)
- [Current Grassl [22,16] code bounds, 4 to 5 (predates incorporation of Feulner 2012/2014)](https://www.codetables.de/BKLC/BKLC.php?k=16&n=22&q=4)

## Verification

Object with key points: list of nonzero vectors, six entries from 0 to 3; 2 means ω, 3 means ω+1, ω²=ω+1. Proportional vectors denote the same point.

`python3 -I -O verify.py --self-test` checks the pinned witness and rejects invalid controls.

Closed at 21: BeatArXiv's stdlib verifier replays Pavese's 21-point set locally; Feulner's computer-assisted nonexistence proof for linear `[22, 16, 5]_4` codes is externally published and not replayed by `verify.py`.
