# Ninety-four unit distances among thirty planar points

Maximize the number of unordered pairs of distinct planar points separated by Euclidean distance exactly one.

**Baseline:** 93, published by Ágoston and Pálvölgyi; separately reconstructed witness from Leaps in Bounds.

**Next target:** Place thirty points in the real plane so that at least 94 pairs are at distance exactly one.

**Opposite bound:** 110, Alexeev–Mixon–Parshall upper-bound table.

All 435 pairs were checked exactly. The published upper bound was not rerun. The fixture is not an improvement and is not attributed as Ágoston–Pálvölgyi’s original points.

## Witness and verification

JSON radicands [a,b] of two distinct square-free integers between 2 and 10,000, positive integer denominator d, and thirty points each containing two integer vectors [c0,c1,c2,c3], one per coordinate. Coordinate equals (c0+c1√a+c2√b+c3√(ab))/d. Magnitudes and denominator capped at 10^20.

The normalized baseline SHA-256 is `dffb4f3440f6802d9f3c2d5b0958ee26fba1fba9c8fe8abdab412a89ed371b7e`.

```sh
python3 -I -O papers/plane-unit-distance-n30/verify.py --self-test
python3 scripts/check_witness.py plane-unit-distance-n30 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Alexeev, Mixon and Parshall, 30-point lower/upper table](https://arxiv.org/abs/2412.11914v2)
- [Ágoston and Pálvölgyi, historical construction](https://arxiv.org/abs/2006.06285)
- [Pinned fixture (Git blob dfc62038d4a1b44db4d5b6f7863c877a402e2224)](https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/unit-distance/unit-distance-30-lower-93.txt)

## Upstream witness license

```text
MIT License

Copyright (c) 2025 Daniel Munro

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
