# Zarankiewicz Number `z(13, 19; 3, 3)`

- **Source:** Abhishek Saurabh, *Five improved lower bounds for Zarankiewicz numbers $z(m,n;3,3)$*, [arXiv:2608.26603](https://arxiv.org/abs/2608.26603) (2026-08-27).
- **Problem:** Maximize the number of `1`-entries in a `13 × 19` binary matrix containing no `3 × 3` all-ones submatrix (`K_{3,3}`-free bipartite graph on `13 + 19` vertices).
- **Status:** `closed` (exact value `z(13, 19; 3, 3) = 120`)
- **Pinned baseline:** `118` (`data/saurabh_2026_z_13_19_118.json`, from the arXiv ancillary `witnesses.json`).
- **Current verified record (Lane 2):** `120` (`submissions/fedorenko_120.json`, from Oleg Fedorenko, [aiXiv:2610.02726](https://aixiv.online/abs/2610.02726) / [DOI `10.5281/zenodo.23637633`](https://doi.org/10.5281/zenodo.23637633) / [`Oleg-Fedorenko/zarankiewicz-13x19`](https://github.com/Oleg-Fedorenko/zarankiewicz-13x19), CC-BY-4.0, 2026-10-25). Earlier, deleting 3 size-6 columns from Koyar Afrasyab's `13 × 22` 137-edge matrix ([arXiv:2608.08154](https://arxiv.org/abs/2608.08154) Appendix B) already yielded `119`.
- **Matching upper bound (externally certified):** `120` — Oleg Fedorenko ([DOI `10.5281/zenodo.23637633`](https://doi.org/10.5281/zenodo.23637633), [`Oleg-Fedorenko/zarankiewicz-13x19`](https://github.com/Oleg-Fedorenko/zarankiewicz-13x19)) rules out `121` ones via 32,602 exact rational Farkas certificates and strict DRAT/LRAT SAT proofs (with 3.4 GB of whole-profile DRAT proofs archived on Zenodo and 577 GB of sub-cube proofs kept on request). Alan Fuller independently reproduced and verified the minimal Collins et al. foundation bounds in CakeML (`cake_lpr`) and audited 2,000 of the Farkas certificates with zero errors (reported in [Issue #121](https://github.com/beatarxiv/beatarxiv/issues/121)). Prior published upper bounds were `125` (compiled in [arXiv:2605.01120](https://arxiv.org/abs/2605.01120)) and `122`.
- **Scope note:** BeatArXiv's stdlib verifier independently replays the `120`-ones lower-bound witness locally; the 577 GB upper-bound certificate is externally certified and not replayed by `verify.py`.
- **Next target:** `120` (closed; no 121-ones matrix exists).

## Verification

```bash
python3 -I -O papers/zarankiewicz-m13-n19-s3-t3/verify.py --self-test
python3 scripts/check_witness.py zarankiewicz-m13-n19-s3-t3 <candidate.json>
```
