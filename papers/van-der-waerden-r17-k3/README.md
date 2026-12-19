# Van der Waerden Number `W(17, 3)`

- **Source:** Younes Mouhib, *More lower bounds for Hales-Jewett and van der Waerden numbers*, [arXiv:2611.22205](https://arxiv.org/abs/2611.22205), Section 6, Table 2: `W(17, 3) > 3620` (previous value in the table: `> 3561`, a recurrence).
- **Problem:** Maximize `n + 1` (the certified lower bound on `W(17, 3)`) via an explicit 17-coloring of `{1, ..., n}` with no monochromatic 3-term arithmetic progression.
- **Pinned baseline:** `W(17, 3) >= 3621` (`data/mouhib_2026_w17_3_3620.json`, the length-3620 coloring from `certificates/vdw/W_17_3_N3620.json` in the author's [certificate repository](https://github.com/ysmouhib/hj-vdw-reproducibility) at commit `e1b4876`, MIT License, Copyright (c) 2026 Younes Mouhib; letters mapped to integers).
- **Current verified record (Lane 2):** `W(17, 3) >= 3920` (`submissions/schubr_3920.json`, length-3919 coloring `W_17_3_3919.txt` by Scott Schubr, [Luminary Oddities ed. 8, Theorem 8.1](https://research.luminaryoddities.org/van-der-waerden-w14-w15-lower-bounds/v/8), CC BY 4.0; [DOI `10.5281/zenodo.24897969`](https://doi.org/10.5281/zenodo.24897969); first appeared ed. 7, 2026-12-05).
- **Next target:** `W(17, 3) >= 3921` (coloring of length `>= 3920`).

The verifier is the `van-der-waerden-r8-k3` verifier with the number of colors and the baseline changed. It checks every 3-term progression with exact integer comparisons.

## Verification

```bash
python3 -I -O papers/van-der-waerden-r17-k3/verify.py --self-test
python3 scripts/check_witness.py van-der-waerden-r17-k3 <candidate.json>
```
