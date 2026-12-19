# Van der Waerden Number `W(8, 3)`

- **Source:** Younes Mouhib, *More lower bounds for Hales-Jewett and van der Waerden numbers*, [arXiv:2611.22205](https://arxiv.org/abs/2611.22205) (2026-11-17).
- **Problem:** Maximize `n + 1` (the certified lower bound on `W(8, 3)`) via an explicit 8-coloring of `{1, ..., n}` with no monochromatic 3-term arithmetic progression.
- **Pinned baseline:** `W(8, 3) >= 523` (`data/mouhib_2026_w8_3_522.json`, length-522 coloring from the arXiv ancillary `W_8_3_N522.json`).
- **Previous verified record (Lane 2):** `W(8, 3) >= 535` (`submissions/amaru_535.json`, length-534 coloring by Luca Amaru, 2026-11-24, [Leaps in Bounds](https://leapsinbounds.org/constants/van-der-waerden-8-3/), MIT license; [DOI `10.5281/zenodo.24538011`](https://doi.org/10.5281/zenodo.24538011)).
- **Current verified record (Lane 2):** `W(8, 3) >= 568` (`submissions/gusanidas_568.json`, length-567 coloring by Gusanidas, 2026-12-10, [Leaps in Bounds](https://github.com/daniel-munro/leaps-in-bounds/blob/2c31a220eb37ba71a8dc1e6a85135c487e6c778a/certificates/van-der-waerden/van-der-waerden-8-3-lower-568.yml), MIT license).
- **Next target:** `W(8, 3) >= 569` (coloring of length `>= 568`).

## Verification

```bash
python3 -I -O papers/van-der-waerden-r8-k3/verify.py --self-test
python3 scripts/check_witness.py van-der-waerden-r8-k3 <candidate.json>
```
