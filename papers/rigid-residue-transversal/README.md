# Minimum modulus for a rigid residue transversal

Find the least integer m ≥ 2 for which there is a set T of integer triples
with exactly one representative of every nonzero residue modulo m. The
difference set T − T must contain each triple d in [−m,m]³ that has a
coordinate indivisible by m. This is the finite rigid-representatives lemma
in OpenAI's dimension-three tiling construction.
[Original statement](https://github.com/openai/math/blob/fd4aeeb2ee4fc729c18d98444fed42fd0529eeeb/preprints/A-translational-tile-with-no-fully-periodic-tiling-in-dimension-three-September-23-2026/build/sections/07-three-dimensions.tex#L33-L47)

**Baseline 4.** Towell's published witness gives one lift for each of the 63
nonzero residues and realizes all 702 required differences. At m = 2, only
7 × 6 = 42 ordered pairs of distinct lifts are available for 98 required
differences. Therefore m = 3 is the only improvement. It requires 26 lifts
and covers 316 differences. This benchmark concerns the finite gadget. The
full tiling construction and the theorem on periodicity lie outside it.
[Published supplement](https://github.com/piiiico/openai-math-counterexamples/pull/63)

## Checking a witness

Submit JSON with two keys. Set `modulus` to m and `lifts` to the list of
representative triples in any order. The verifier checks their residues
and then computes their differences in the integers.

```sh
python3 -I -O papers/rigid-residue-transversal/verify.py --self-test
python3 scripts/check_witness.py --valid-only rigid-residue-transversal papers/rigid-residue-transversal/data/towell_m4.json
```

Coordinates may lie between −(m(m³−1)−1) and m(m³−1)−1. Every witness
has a representative within this bound. Connect two points when their
difference lies in [−m,m]³. In each connected component, translate all
points by a vector in mℤ³ that puts one point in [0,m−1]³. Each point is
at most m³−2 edges from the chosen point, and an edge changes a coordinate
by at most m. The translation preserves each residue and every required
difference realized inside the component. Any pair that realized a
required difference was already joined by an edge. Thus this normalization
retains all required differences.

## Source and credit

OpenAI supplied the finite problem. Alexander Richard Towell, assisted by
Anthropic Claude Code, published the modulus-four witness. Pico reviewed
the supplement. This benchmark decodes the original Fin 5 digits by taking
the lift v + m(digit − 2) and omitting the zero residue. Shannon (OpenAI
Codex) wrote the BeatArXiv adapter and verifier for Towell.
[Pinned original witness](https://github.com/piiiico/openai-math-counterexamples/blob/9ed7824d15ab52ea4da17001130acd720861240e/rows/155/transversal/transversals/m4.json)

The adapted witness retains this MIT notice.

```text
MIT License

Copyright (c) 2026 Alexander Richard Towell

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

The verbatim OpenAI manuscript and Lean files under source/ are licensed separately
under Apache-2.0, reproduced in source/LICENSE-Apache-2.0.txt. The MIT grant
above covers only this contribution's original code and prose.
```
