# Sort 14 inputs with 50 compare-exchanges

Minimize the number of compare-exchange gates in an input-oblivious network sorting n values. Each gate sends the smaller value to the smaller wire index. There is no separate bound on parallel depth.

**Baseline:** 51 gates, historical bound tabulated by Harder; replay of Dobbelaere’s listed network.

**Next target:** Find a 14-input sorting network with at most 50 comparators.

**Opposite bound:** 50, Tomar’s computer-assisted lower bound.

The zero-one principle reduces correctness to all 16,384 binary inputs. The 51-gate fixture passes every case; omitting its last comparator fails 48. The lower-bound certificate is cited, not re-run here.

## Witness and verification

JSON with comparators, a list of [i,j] pairs, 0 ≤ i < j < 14, in execution order.

The normalized baseline SHA-256 is `76d0e01afd242475e615e90dab15bef656de435a7b64e088438a5cb9df23cb40`.

```sh
python3 -I -O papers/sorting-network-size-n14/verify.py --self-test
python3 scripts/check_witness.py sorting-network-size-n14 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Harder, introductory upper-bound table](https://arxiv.org/abs/2012.04400v3)
- [Dobbelaere, exact 51-gate listing](https://bertdobbelaere.github.io/sorting_networks.html#N14L51D10)
- [Tomar, Theorem 1, lower bound 50](https://doi.org/10.5281/zenodo.23622888)

## Upstream license

```text
MIT License

Copyright (c) 2017 bertdobbelaere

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
