# Binary Constant-Weight Code Lower Bound $A(28, 8, 6)$

## Problem Statement

Let $A(n, d, w)$ denote the maximum number of binary words of length $n$ and Hamming weight exactly $w$ such that any two distinct words are at Hamming distance at least $d$.

For $(n, d, w) = (28, 8, 6)$, two weight-6 words are at distance at least 8 exactly when their supports share at most 2 positions. So a code is a family of 6-subsets of a 28-set in which no 3-subset lies in two members (a packing of triples by 6-sets).

- **Baseline:** $A(28, 8, 6) \ge 132$, from W. Echols, [`arXiv:2608.13906`](https://arxiv.org/abs/2608.13906) (v1), Table 1, row $n = 28$, column $(d, w) = (8, 6)$: 131 -> 132.
- **Upper bound (not pinned):** the Johnson bound gives $A(28, 8, 6) \le \lfloor \tfrac{28}{6} \lfloor \tfrac{27}{5} \lfloor \tfrac{26}{4} \rfloor \rfloor \rfloor = 149$.
- **Open target:** exhibit $M \ge 133$ distinct 28-bit words of weight 6 with pairwise Hamming distance at least 8 that `verify.py` accepts and that beats the current record (`python3 scripts/check_witness.py constant-weight-code-n28-d8-w6 <witness.json>`).

## Verification Contract (`executable-verifier`)

- **Verifier:** [`verify.py`](verify.py) checks the declared parameters, exact length $n = 28$, exact Hamming weight $w = 6$, uniqueness, and the Hamming distance of every pair ($\ge 8$). Standard library only, integer arithmetic only.
- **Pinned example:** [`data/example_greedy_code.json`](data/example_greedy_code.json), a 91-word greedy lexicographic code built for this benchmark (SHA-256 in [`data/pins.json`](data/pins.json)). It is weaker than the baseline and only shows the witness format.
- **Published 132-word code: hash only.** The licence of the published code could not be confirmed when this benchmark was written, so the code is not copied here. `data/pins.json` records two SHA-256 hashes of it under `published_witness`. CI therefore does not replay the baseline value 132.
- **Metric:** `A(28, 8, 6) code size`, direction `maximize`, paper baseline `132`, next target `133`.

## Rebuilding the published witness

The paper names a public repository of code files. The scout's record of 2026-12-10 gives the file as `codes/28_8_6_132.txt` in `github.com/williamechols/cwc-seeded-tabu-search` (commit `4f0bf18b094fb15c3634001ea8aed847e8353d1c`): 132 lines, one 28-character 0/1 word per line. To check it:

```bash
sha256sum 28_8_6_132.txt   # expect 31f97af062ee4bdd3108e85f97ff4e57b9d5384e8afa7dd0ddedfc0702f11770
python3 -c 'import json,sys; w=open(sys.argv[1]).read().split(); json.dump({"n":28,"d":8,"w":6,"size":len(w),"codewords":w}, open(sys.argv[2],"w"))' 28_8_6_132.txt echols_132.json
python3 -I -O papers/constant-weight-code-n28-d8-w6/verify.py echols_132.json
```

The verifier prints `"metric_value": 132` and `"matches_published_132_code": true` when the word set is the pinned one (`codeword_set_sha256` = `d58f2a2542080315b5d5570c0dfabccd8b6e8508fe1ccdf4aa613143ad792c61`).

## Quickstart

```bash
python3 -I -O papers/constant-weight-code-n28-d8-w6/verify.py --self-test
python3 -I -O papers/constant-weight-code-n28-d8-w6/verify.py papers/constant-weight-code-n28-d8-w6/data/example_greedy_code.json
```

## What was not checked

The paper's abstract page and Brouwer's table could not be opened on 2026-12-17. The baseline, authors and date come from the scout's record of 2026-12-10. Later papers on constant-weight codes (for example `arXiv:2611.24958`) were not read, so a published value above 132 is not ruled out. See `non_claims` in [`paper.json`](paper.json).

## References

- W. Echols (2026), *New lower bounds for constant-weight codes via seeded bit-swap tabu search*, [`arXiv:2608.13906`](https://arxiv.org/abs/2608.13906).
- A. E. Brouwer, *Bounds for binary constant weight codes* (`Andw.html`), [aeb.win.tue.nl/codes/Andw.html](https://aeb.win.tue.nl/codes/Andw.html).
