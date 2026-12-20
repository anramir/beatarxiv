# Binary Constant-Weight Code Lower Bound $A(18, 6, 6)$

## Problem Statement

Let $A(n, d, w)$ denote the maximum number of binary words of length $n$ and Hamming weight exactly $w$ such that any two distinct words are at Hamming distance at least $d$.

For $(n, d, w) = (18, 6, 6)$, two weight-6 words are at distance at least 6 exactly when their supports share at most 3 positions. So a code is a family of 6-subsets of an 18-set in which no 4-subset lies in two members (a packing of 4-subsets by 6-sets).

- **Baseline:** $A(18, 6, 6) \ge 133$, from C. D. Rosin, [`arXiv:2603.00174`](https://arxiv.org/abs/2603.00174) (v1), Table 1, row $(n, d, w) = (18, 6, 6)$: Prior 132, New 133, Method "Bit-Swap Tabu". The prior value 132 is the entry of Brouwer's table that the paper cites.
- **Upper bound (not checked here):** Brouwer's table lists $A(18, 6, 6) \le 183$. A simple count gives 204: each word holds 15 sets of 4 positions, no set may repeat, and there are 3060 such sets.
- **A claim without a code:** Brouwer's page records that a 1978 paper (Best, Brouwer, MacWilliams, Odlyzko and Sloane, *Bounds for binary codes of length less than 25*) claimed $A(18, 6, 6) \ge 144$, that no such code could later be reconstructed, and that the table therefore lists 133. This benchmark follows the table: a value counts only with a code that replays.
- **Open target:** exhibit $M \ge 134$ distinct 18-bit words of weight 6 with pairwise Hamming distance at least 6 that `verify.py` accepts and that beats the current record (`python3 scripts/check_witness.py constant-weight-code-n18-d6-w6 <witness.json>`).

## Verification Contract (`executable-verifier`)

- **Pinned baseline:** [`data/rosin_a18_6_6_133.json`](data/rosin_a18_6_6_133.json), the 133-word code published with the paper (file `codes/code-18-6-6-133.txt` in [github.com/Constructive-Codes/CWBC](https://github.com/Constructive-Codes/CWBC), commit `09e0d03a6ee5d2518e1656df86be631748588947`), SHA-256 pinned in [`data/pins.json`](data/pins.json). CI replays it.
- **Verifier:** [`verify.py`](verify.py) checks the declared parameters, exact length $n = 18$, exact Hamming weight $w = 6$, that the words are distinct, and the Hamming distance of every pair ($\ge 6$). Standard library only, integer arithmetic only.
- **Metric:** `A(18, 6, 6) code size`, direction `maximize`, paper baseline `133`, next target `134`.

## Witness format

```json
{"n": 18, "d": 6, "w": 6, "size": 133, "codewords": ["001000001110101000", "..."]}
```

Each codeword is an 18-character string of `0` and `1`, or an integer in $[0, 2^{18})$ that stands for the word given by its 18-digit binary expansion. `size` is optional; when present it must equal the number of codewords. The file may hold at most 200,000 bytes and 1024 codewords (no valid code has more than 204).

## Rebuilding the pinned file from the upstream file

The upstream file has 133 lines, each with 18 digits separated by spaces. The pinned JSON keeps the upstream line order and joins the digits of each line.

```bash
sha256sum code-18-6-6-133.txt   # expect a55975015d173116fd4b8acfe7acbd2e956962b2f6d3cedbe8178917bf8c8a19
python3 -c 'import json,sys; w=["".join(l.split()) for l in open(sys.argv[1]) if l.strip()]; json.dump({"n":18,"d":6,"w":6,"size":len(w),"codewords":w}, open(sys.argv[2],"w"))' code-18-6-6-133.txt rosin_133.json
python3 -I -O papers/constant-weight-code-n18-d6-w6/verify.py rosin_133.json
```

The verifier prints `{"verified": true, "metric_value": 133}`.

## Quickstart

```bash
python3 -I -O papers/constant-weight-code-n18-d6-w6/verify.py --self-test
python3 -I -O papers/constant-weight-code-n18-d6-w6/verify.py papers/constant-weight-code-n18-d6-w6/data/rosin_a18_6_6_133.json
```

## What was and was not checked

On 2026-12-20 the paper's Table 1, Brouwer's table and the licence page of the author's repository were read through a web reader. It served stored copies of the paper (2026-10-14) and of the table (2026-12-19). The table copy lists 133 for this cell. Five later 2026 papers were checked (three in full, two by their abstracts) and none gives an $n = 18$ lower bound. The file list of the author's repository could not be opened that day, and the pinned code is the copy taken on 2026-12-10. See `non_claims` in [`paper.json`](paper.json).

## Upstream data license (MIT)

The code in `data/rosin_a18_6_6_133.json` comes from the repository named above and keeps its upstream MIT license:

> MIT License
>
> Copyright (c) 2026 Christopher Rosin
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

## References

- C. D. Rosin (2026), *Automated Discovery of Improved Constant Weight Binary Codes*, [`arXiv:2603.00174`](https://arxiv.org/abs/2603.00174). Data and code: [github.com/Constructive-Codes/CWBC](https://github.com/Constructive-Codes/CWBC).
- A. E. Brouwer, *Bounds for binary constant weight codes* (`Andw.html`), [aeb.win.tue.nl/codes/Andw.html](https://aeb.win.tue.nl/codes/Andw.html).
