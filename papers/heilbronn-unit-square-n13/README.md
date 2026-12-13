# Larger smallest triangle among thirteen points in a square

Place 13 distinct points in the closed unit square. The target is to make every triangle they form have area at least **0.027019916670**.

Karpov found the arrangement in 2011; [Stead refined its coordinates](https://math.tejstead.com/heilbronn/square/13/). The baseline is the [pinned MIT companion fixture](https://github.com/spiralulam/heilbronn/blob/21eb39efa94f36ec7019e63ee97e52d0110f839b/best-known-configurations/config_n13.json) to [Sudermann-Merx, Appendix B](https://arxiv.org/abs/2603.11107v3). Padding the published decimals to a common denominator of 10^15 gives an exact minimum triangle area of 0.027019916669111101000446039172. The checker evaluates all 286 triples with integer determinants.

The score is the floor of 10^12 times the exact minimum area. The baseline scores 27,019,916,669; aim for at least 27,019,916,670. A smaller, sub-tick improvement to the exact area does not clear the benchmark target.

Deleting points can only raise the minimum triangle area. [Orden's computer-assisted nine-point preprint](https://aixiv.online/abs/2611.02313) reports an optimum of (9√65 − 55)/320, yielding the upper bound 54,875,999,170 ticks for thirteen points. The older [exact eight-point result](https://doi.org/10.1007/s11424-022-1220-7) gives a looser upper bound of 72,376,424,318 ticks. The witness checker does not rerun either upper-bound proof.

## Witness

Use an object with a `points` list of 13 distinct pairs of integers in 0 through 10^15. Divide each coordinate by 10^15 to get its location.

```sh
python3 -I -O papers/heilbronn-unit-square-n13/verify.py --self-test
python3 scripts/check_witness.py heilbronn-unit-square-n13 candidate.json
```

## Upstream witness license

```text
MIT License

Copyright (c) 2026 Nathan Sudermann-Merx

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
