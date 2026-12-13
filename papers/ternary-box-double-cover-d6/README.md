# Eighty boxes to cover the ternary six-cube twice

Each coordinate of a proper box allows one or two of the three symbols. Choose boxes so that each of the 729 points lies in exactly two box occurrences, with **80 or fewer occurrences**. Repeated boxes count separately.

[White, Theorem 7.1 and Corollary 7.2](https://arxiv.org/abs/2607.09014v1), give 81 boxes; the [MIT-licensed companion](https://github.com/pw/box-double-covers/blob/678f3041eee646f14a2adca9fde1a634acf339eb/verifiers/verify_pro_construction81.py) credits GPT-5.5 Pro for the construction. The fixture converts that construction into an inert list of bit masks. The checker counts all 729 points exactly.

White's paper proves a lower bound of 60. The [trureturing dossier](https://www.trureturing.org/research/white-2026-ternary-six-cube-double-covers/) reports a Lean proof of at least 64, including for multisets. This benchmark cites that stronger result without rerunning the Lean proof.

## Witness

Use a JSON object with a `boxes` list. Each box has six integer masks in 1 through 6, with bit i set for symbol i. Empty masks and mask 7 are not proper sides.

```sh
python3 -I -O papers/ternary-box-double-cover-d6/verify.py --self-test
python3 scripts/check_witness.py ternary-box-double-cover-d6 candidate.json
```

## Upstream witness license

```text
MIT License

Copyright (c) 2026 Patrick White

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
