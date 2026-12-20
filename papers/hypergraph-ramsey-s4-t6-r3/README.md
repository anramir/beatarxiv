# Two-color 3-uniform Ramsey number R(4,6;3)

**Published baseline:** 70 vertices (proves R(4,6;3) ≥ 71). **First target:** 71 vertices (proves R(4,6;3) ≥ 72).

Color every triple of distinct vertices of an n-element set with 0 or 1. No 4 vertices may have all four triples colored 0; no 6 vertices may have all twenty triples colored 1. Score n, which proves R(4,6;3) >= n+1. The target is 71 vertices, not a restatement of the published lower bound R(4,6;3) >= 71.

The colors follow the family definition (`families/hypergraph-ramsey.json`) and the paper: color 0 is the one with no 4-set, color 1 the one with no 6-set.

## Witness and verification

Use a JSON object with integer `vertices` and a `colors` string of 0s and 1s in the order of `itertools.combinations(range(vertices), 3)`. For 70 vertices the string has 54,740 characters.

```sh
python3 -I -O verify.py --self-test
python3 -I -O verify.py --require-improvement candidate.json
```

The verifier accepts any coloring; it does not assume that a witness has a symmetry. For every pair u < v it keeps, per color, a bit mask of the third vertices w > v whose triple {u, v, w} has that color, and it grows sets whose triples all have one color by intersecting these masks, starting from every pair. This is an exhaustive search over all 4-sets for color 0 and all 6-sets for color 1 that only skips sets already known to contain a triple of the other color. A rejected witness is told which vertices form the forbidden set.

The verifier accepts up to 80 vertices per submission (a resource cap). A larger valid coloring can be restricted to 80 of its vertices, which is still a valid witness, and a maintainer can raise the cap. Measured on a shared 4-core machine on 2026-12-20: the 70-vertex baseline replays in about 0.2 seconds, and a full color-1 search of an 80-vertex coloring built to have 4.9 million color-1 5-sets and no color-1 6-set takes about 2 seconds.

## Provenance

Christian Lysenstøen, *New lower bounds for six small hypergraph Ramsey numbers*, [arXiv:2611.25143v1](https://arxiv.org/abs/2611.25143v1) (submitted 2026-11-18), Theorem 1, Table 1 (row R(4,6;3): previous lower bounds 63 and 64, new lower bound 71, order of colouring 70), Proposition 6 and Appendix A (C70). The result and the coloring are the author's.

Earlier values, as the paper gives them: R(4,6;3) ≥ 63 by J. Dybizbański (a 62-vertex coloring, listed on the [Ramsey page of the University of Gdańsk](https://inf.ug.edu.pl/ramsey) and in Radziszowski's dynamic survey *Small Ramsey Numbers*), and R(4,6;3) ≥ 64 by H. Yang (a 63-vertex coloring, [doi:10.5281/zenodo.24301648](https://doi.org/10.5281/zenodo.24301648)). These two colorings were not replayed here. No upper bound is recorded.

The pinned JSON (`data/baseline.json`) expands the 27 published orbit representatives of color 0. The vertices 0..68 are the residues modulo 69 and vertex 69 is the extra fixed point (written ∞ in the paper). The group is G(69,4), the 759 maps x -> 4^i x + b modulo 69, which fix ∞. Color 0 is the union of the orbits (26 orbits of 759 triples and one of 69, in all 19,803 triples); the other 34,937 triples have color 1. The color string has the SHA-256 digest that Section 8 of the paper prints for C70, `f7c37ea5e0b72ad3773b13c0a291697f336998170931f208f6588352ce31c662`, and `verify.py --self-test` checks that digest. The file was rebuilt from the representatives in the paper's text, not copied from the paper's ancillary files. The source is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (the licence shown on the arXiv abstract page on 2026-12-20).

To rebuild the color string from the representatives (`I` stands for ∞):

```python
from itertools import combinations
import hashlib

I = 69
reps = [(0, 1, c) for c in (3, 5, 8, 9, 10, 13, 18, 20, 23, 28, 33, 36, 37, 42, 43, 44, 55, 60, 62)]
reps += [(0, 2, 39), (0, 2, 47), (0, 2, 48), (0, 3, 15), (0, 3, 21), (0, 3, 27), (0, 2, I), (0, 23, I)]
color0 = set()
for rep in reps:
    for i in range(11):  # 4 has multiplicative order 11 modulo 69
        for b in range(69):
            color0.add(tuple(sorted(v if v == I else (pow(4, i, 69) * v + b) % 69 for v in rep)))
colors = "".join("0" if t in color0 else "1" for t in combinations(range(70), 3))
print(len(color0), hashlib.sha256(colors.encode()).hexdigest())
```

Benchmark packaging and independent exact verifier: formalized for BeatArXiv with AI assistance (disclosed). No new bound is claimed.
