# Seven mutually orthogonal Latin squares of order 74

Each row and column of a Latin square uses each symbol exactly once. When you superimpose two orthogonal squares, all ordered pairs of symbols occur exactly once. Find **seven** 74-by-74 squares with this property for every pair.

[Rosin, Theorem 2.1 and §8.2](https://arxiv.org/abs/2611.16299v1), gives six and credits GPT-6 Astra for the construction. The pinned JSON preserves the cell order and symbols of the [upstream text witness](https://github.com/Constructive-Codes/MOLS/blob/8fd0ea0f22c29b60b9c7c7a694bc9ae594e0af05/mols/mols_074_06.txt.gz). The verifier checks 888 row and column permutations and 15 pairs in that baseline.

The general upper bound is 73. Relabel the symbols in each square so the first row is 0 through 73. In the second row of the first column, each square has a nonzero symbol, and no two squares can have the same symbol there: the resulting equal-symbol pair would repeat a pair from the first row. Thus at most 73 squares can be mutually orthogonal. This is not a claim that 73 is the best theoretical upper bound.

## Witness

Use a JSON object with a `squares` list of 74-by-74 matrices of exact integers 0 through 73.

```sh
python3 -I -O papers/mols-n74/verify.py --self-test
python3 scripts/check_witness.py mols-n74 candidate.json
```

## Upstream witness license

```text
MIT License

Copyright (c) 2026 Christopher Rosin

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
