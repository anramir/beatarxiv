# 22 × 22 checkerboard no-three-in-line

Maximize the number of chosen cells of one checkerboard color on the n × n integer grid with no three chosen points collinear. All Euclidean slopes count.

- **Baseline:** 33 checked points, Grisha Pochuev.
- **Next target:** Place 34 points on one checkerboard color with no three collinear.
- **Opposite bound:** 34, Pochuev’s exact four-direction fractional line cover.

Independent replay checked 5,456 triples. The published four-direction certificate upper bounds the full problem because its constraints are necessary even when all slopes are forbidden. Its objective is 6470/187. The repository’s October 10 audit does not certify exclusion of every 34-point case. Either parity is accepted.

## Witness and verification

JSON object with points, an array of distinct integer pairs (x,y), 0≤x,y≤21, all of one parity.

The normalized baseline SHA-256 is `1d0ad59c3acbbec53902a0324c3f1e5b65ace4577e8b886fb8738f7feebe0a75`.

```sh
python3 -I -O papers/monochromatic-no-three-in-line-n22/verify.py --self-test
python3 scripts/check_witness.py monochromatic-no-three-in-line-n22 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Aujla, Prellberg and Sandhu, §1 and Definition 2.1](https://arxiv.org/abs/2609.12340v2)
- [Pochuev’s pinned 33-point configuration](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/blob/c37a7242c150ab2e41da7b10c9a49370e7abe1af/22x22/config_33.json)
- [Pochuev’s pinned upper certificate](https://github.com/Grisha-Pochuev/monochromatic-no-three-in-line-solver/blob/c37a7242c150ab2e41da7b10c9a49370e7abe1af/22x22/upper_certificate_34_four_direction.json)

## Upstream witness license

The upstream witness data retains the following license and copyright notice.

```text
MIT License

Copyright (c) 2026 Grisha-Pochuev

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
