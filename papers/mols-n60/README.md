# Mutually orthogonal Latin squares of order 60

**Published baseline:** 6. **First target:** 7.

Each square is a 60-by-60 array on symbols 0–59, with every symbol exactly once per row and column. Each pair of squares must produce all 3600 ordered pairs when superimposed. There is no symmetry or construction restriction.

Rosin §1 quotes the general upper bound N(n) ≤ n − 1, which is 59 for order 60, and cites nothing sharper for this order. The 2024 table of Miller, Abel, Valkov and Fraser listed N(60) ≥ 5.

## Witness and verification

Use a JSON object with a `squares` array of 60-by-60 arrays, one array per square. Entries are plain integers 0–59 (no `true`/`false`, no `1.0`). Between 1 and 59 squares are accepted; the metric is the number of squares. An optional `"n"` field must equal 60.

```sh
python3 -I -O verify.py --self-test
python3 -I -O verify.py data/baseline.json
python3 -I -O verify.py --require-improvement candidate.json
```

The verifier checks that every row and column of every square is a permutation of 0–59, and that every pair of squares gives 3600 distinct ordered pairs. A file with the maximum of 59 squares needs 1711 pair checks; all of them together took about 0.3 seconds when measured.

## Provenance

Christopher D. Rosin, "Improved Lower Bounds for Mutually Orthogonal Latin Squares (MOLS) at 33 Orders", [arXiv:2611.16299v1](https://arxiv.org/abs/2611.16299v1) (November 2026), Theorem 2.1 and Table 1, row n = 60: 2024 value 5, constructed 6, gain 1, by a quasi-difference matrix. Section 12 ("Order 60: six squares from affine coordinate operations") builds a 68 × 8 quasi-difference matrix over Z26 × Z2 with eight extra symbols.

[Author data](https://github.com/Constructive-Codes/MOLS/blob/8fd0ea0f22c29b60b9c7c7a694bc9ae594e0af05/mols/mols_060_06.txt.gz), compressed SHA-256 `9410a2f1d98b101438a945b123d2a851c5166a20b16c9308e60a218d053dde1f`. The pinned JSON (`data/baseline.json`) converts the published numeric array into the submission format: the header line `60 6` and the `# Square k` comment lines are dropped, and the six squares and their rows are kept in file order with every entry unchanged. The paper states that the large language model OpenAI GPT-6 Astra found all of its MOLS constructions and that each set was verified by code written by the author. This benchmark makes no independent priority claim.

The previous value 5 is the "2024" column of Table 1, taken from A. Miller, R. J. R. Abel, I. Valkov and D. Fraser, "Implementing the MOLS Table for n Up to 500", Symmetry 16 (2024) 1678, [doi:10.3390/sym16121678](https://doi.org/10.3390/sym16121678), Table 4 (N(60) ≥ 5).

To rebuild `data/baseline.json` from the upstream file:

```python
import gzip, json
lines = gzip.open("mols_060_06.txt.gz", "rt", encoding="ascii").read().splitlines()
rows = [[int(t) for t in s.split()] for s in lines if s.strip() and not s.startswith("#")]
n, m = rows[0]
squares = [rows[1 + k * n: 1 + (k + 1) * n] for k in range(m)]
open("baseline.json", "w").write(json.dumps({"squares": squares}, separators=(",", ":")) + "\n")
```

Benchmark packaging and the exact verifier were prepared for BeatArXiv with AI assistance. No new bound is claimed.

## What was and was not checked

- The six squares were replayed on 2026-12-20 with two separate checkers: `verify.py` here, and a separate checker run on the upstream gzip file.
- Searches on 2026-12-20 found no published set of seven MOLS of order 60. The arXiv pages were available only as copies stored on 2026-11-21, and the file list of the author's repository could not be opened, so a newer version or a newer data file cannot be ruled out.
- A verified set of squares is a finite certificate for a lower bound on N(60). It is not peer review and says nothing about the upper bound.

## Upstream data license (MIT)

The normalized baseline data in `data/baseline.json` retains its upstream MIT license (the `LICENSE` file of the author's repository at commit `8fd0ea0f22c29b60b9c7c7a694bc9ae594e0af05`, read on 2026-12-20):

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
