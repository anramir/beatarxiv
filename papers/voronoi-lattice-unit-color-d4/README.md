# Color four-dimensional space with at most 42 lattice colors

Minimize the index of a full-rank sublattice in a Euclidean lattice in dimension d such that the distance between any two distinct same-color Voronoi cells strictly exceeds the cell diameter. Colors are cosets. Scaling then yields a proper coloring for unit distance.

**Baseline:** 43 colors, Ivanov–Glushkova Theorem 3.1.

**Next target:** Certify a Voronoi-lattice coloring with at most 42 colors avoiding unit distance.

**Opposite bound:** At least 11 colors even for unrestricted unit-distance coloring. Davies, Theorem 1.1 and Table 1, transfer the measurable lower bound of DeCorte, de Oliveira Filho and Vallentin to unrestricted colorings in dimension four. The same lower bound applies to the restricted lattice class.

The verifier proves that diameter is below the separation of all same-color cells, with no assumed symmetry. This is a constructive subclass of all Euclidean unit-distance colorings; a valid 42-color certificate improves the unrestricted upper bound too.

## Witness and verification

JSON gram and basis: exact 4×4 integer matrices, Gram positive definite and basis rows of the coloring sublattice; vectors: four to fifteen nonzero integral outer-cell test vectors; directions: pairs [translation, support normal], each integral four-vectors. See README for finite caps and separation proof.

The normalized baseline SHA-256 is `8e9d24931d4b16a00238aa1af3a166baad4a33a59337b9c06422c59a568f5cfc`.

```sh
python3 -I -O papers/voronoi-lattice-unit-color-d4/verify.py --self-test
python3 scripts/check_witness.py voronoi-lattice-unit-color-d4 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Ivanov and Glushkova, Proposition 2.3, Theorem 3.1 and §6](https://arxiv.org/abs/2609.20436v1)
- [Author MIT data and source](https://github.com/ivaleo/Chromatic)
- [Davies, Theorem 1.1 and Table 1](https://arxiv.org/abs/2610.12301v1)

## Why the verifier is sound

An integer vector v supplies the two necessary inequalities ±2vᵀQx ≤ vᵀQv for its actual Voronoi cell. Their intersection P is a bounded, centrally symmetric outer polytope once four independent normals exist. Enumerating all independent four-facet intersections gives every vertex. Put D² = 4 max_{x vertex of P} xᵀQx: this upper-bounds the squared diameter.

For translations w in the coloring sublattice, if wᵀQw > 4D² then the reverse triangle inequality gives separation > D automatically. To enumerate the remaining vectors, (w_i)² ≤ (Q⁻¹)_{ii}·4D² bounds each coordinate, and integer cofactors test lattice membership exactly. The verifier checks one sign representative from each remaining ±w pair. If n is a submitted direction, the gap nᵀQw−2 max_{x in P} nᵀQx divided by √(nᵀQn) is a lower bound on separation. It is compared strictly to D by squaring positive quantities. A scale with cell diameter < 1 and same-color cell separation > 1 then exists.

The candidate may choose any rational Gram (clear its denominators), any full-rank basis, and any finite outer/support proof within the documented input caps. Certificates with more than 15 defining vector pairs, more than 128 support vectors, a coordinate window outside ±16, or more than 200,000 integer translations in the bounding box are left inconclusive. Overflow or numerical tolerance is not used.

## Upstream license

```text
MIT License

Copyright (c) 2025 Leonid Ivanov / Леонид Иванов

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
