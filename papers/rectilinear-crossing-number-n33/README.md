# Rectilinear crossing number of K_33: fewer than 14634 crossings

## Problem

Put 33 points in the plane so that no three of them lie on one line. Join every two points by a straight segment. That gives 528 segments: a **straight-line drawing** (also called a rectilinear drawing) of the complete graph K_33. Two segments **cross** when they meet at a point that is interior to both; segments that only share an endpoint do not cross. Count the pairs of segments that cross.

The **rectilinear crossing number** of K_33 is the smallest count over all such point sets. It is usually written with a bar over "cr"; this page writes cr(K_33).

**Why this is the same as counting convex quadrilaterals.** A crossing involves two segments with four different endpoints, so each crossing belongs to exactly one set of four points. Four points with no three on a line come in two shapes. If they are in convex position (the corners of a convex quadrilateral), exactly one of the three ways to pair them up gives crossing segments: the two diagonals. If one point lies inside the triangle of the other three, no pairing crosses. So the number of crossings equals the number of 4-point subsets in convex position, and the problem asks for 33 points with as few convex quadrilaterals as possible. For example, 33 points in convex position give the worst case, C(33, 4) = 40920 crossings.

The exact value is known for n up to 27 ([OEIS A014540](https://oeis.org/A014540): ..., 4430, 5250, 6180). The OEIS entry says the next term, n = 28, is 7233 or 7234.

## Baseline

- **Source:** V. H. Gómez Martínez, C. Hernández-Vélez and J. Leaños, *The 3-symmetric Pseudolinear Crossing Number of K_33*, [arXiv:2601.09689](https://arxiv.org/abs/2601.09689) (v1 of 2026-01-14), Section 1: a configuration of 33 points on O. Aichholzer's web page has 14634 crossings, "which implies that 14 626 ≤ cr(K33) ≤ 14 634".
- **Value:** **14634** crossings.
- **Who holds it:** the paper credits the 14634 configuration to Aichholzer's web page *On the Rectilinear Crossing Number* (`http://www.ist.tugraz.at/staff/aichholzer/research/rp/triangulations/crossing/`, accessed by the authors on 2025-08-01). That page could not be opened on 2026-12-20, so who found the configuration and when is **not confirmed here**. The table in the repository `rhyschappell/rcn-records` quotes 14634 as the published value from Aichholzer's table as last modified on 2015-05-26.
- **What the paper itself proves:** among drawings with 3-fold rotational symmetry, 14634 is optimal (its Theorem 1), and its Figure 3 shows such a drawing. That says nothing about drawings without the symmetry.
- **Checked on 2026-12-20:** the Figure 3 drawing (eleven printed seed points and their rotations by 120 and 240 degrees about the origin) was replayed outside this folder with exact arithmetic in Z[√3]: no three points on a line, 14634 crossings.
- **Lower bound:** 14626, from B. M. Ábrego, M. Cetina, S. Fernández-Merchant, J. Leaños and G. Salazar, [arXiv:1102.5065](https://arxiv.org/abs/1102.5065) (v2), Section 6, in the list of lower bounds for the pseudolinear crossing number for 28 ≤ n ≤ 99; the pseudolinear crossing number is at most the rectilinear one.
- **Not proven optimal:** the true value lies between 14626 and 14634.
- **How the sources were read:** on 2026-12-20, through stored copies of the arXiv pages (abstract page of 2026-10-07, PDF of 2026-12-06). They show v1 only; whether a later version exists was not checked.

## Target

Any 33 integer points, no three on a line, with **fewer than 14634** crossings.

The number of crossings of 33 points is always even. Any five points with no three on a line span 1, 3 or 5 convex quadrilaterals, an odd number; every convex quadrilateral lies in 29 of the five-point subsets; so 29 times the number of crossings is a sum of C(33, 5) = 237336 odd numbers, which is even. (This is the rectilinear case of a theorem on drawings of K_n for odd n, credited to Eggleton in R. K. Guy's 1971 survey, as cited in D. Eppstein's note linked in `paper.json`.) So the possible values are 14626, 14628, 14630, 14632 and 14634, a beat means **14632 or fewer**, and reaching 14626 would settle the value.

## What is pinned, and why only a hash

The point set used for the baseline is `records/n033.asc` of [rhyschappell/rcn-records](https://github.com/rhyschappell/rcn-records), a repository of point sets found by computer search. Its table lists 14634 for n = 33 and claims no improvement there. The repository has **no licence file**, so the points are not copied here. A second repository, [pinetail-a/rcn-search](https://github.com/pinetail-a/rcn-search), also has no licence file; its n = 33 point set gave the same count when it was checked on 2026-12-10.

- [`data/baseline.json`](data/baseline.json) records the value 14634, its source, the upstream commit and a SHA-256 of the sorted points.
- [`data/example_cr14652.json`](data/example_cr14652.json) is a valid point set made for this folder, with 14652 crossings: eleven integer points and their images under an integer matrix of order 3, improved by a short hill-climb. It shows the file format and is not a record.
- [`data/pins.json`](data/pins.json) pins both files.

`--self-test` checks the pinned record, the example point set (by three separate counts), 33 points in convex position, small cases with known answers and the rejection controls. It does not replay the 14634 point set, because that set is not in the folder.

Whether the pinned set is the configuration on Aichholzer's page, or the drawing of the paper's Figure 3, is not known. Figure 3 prints eleven seed points and describes the rest by rotation; the paper's licence could not be read on 2026-12-20, so those coordinates are not copied here. If the paper carries a licence that allows it, a maintainer `fix:` PR can pin an integer form of that drawing in full.

### Rebuilding the 14634 point set

Download `records/n033.asc` at the commit in `data/baseline.json` (first line `33`, then 33 lines `x y`), save the following as `asc_to_json.py`, and run it:

```python
import json, sys
tokens = open(sys.argv[1]).read().split()
n, values = int(tokens[0]), [int(t) for t in tokens[1:]]
points = [[values[2 * i], values[2 * i + 1]] for i in range(n)]
json.dump({"n": n, "points": points}, open(sys.argv[2], "w"))
```

```bash
python3 -I asc_to_json.py n033.asc rcn_n033.json
python3 -I -O papers/rectilinear-crossing-number-n33/verify.py --check-baseline rcn_n033.json
```

The file was saved from the upstream repository on 2026-12-10. On 2026-12-20 that saved copy was converted this way and replayed: valid, 14634 crossings, hash as pinned. The download itself was not repeated on 2026-12-20.

## Witness format

```json
{"n": 33, "points": [[-83, 225], [-225, -308], [308, 83], ...]}
```

`points` lists exactly 33 different points `[x, y]` with integer coordinates of absolute value at most 10^18, in any order. The verifier rejects the file if three of the points lie on one line. Keys other than `n` and `points` are ignored.

Integer coordinates lose very little. Which segments cross depends only on the orientation (clockwise or counter-clockwise) of each triple of points, so a drawing can be scaled, sheared or moved by any invertible affine map without changing the count, and a point set with no three points on a line can be moved slightly to rational points and scaled up. A drawing with 3-fold rotational symmetry, for instance, can be written with integers after a change of basis that turns the rotation into the integer matrix `[[0, -1], [1, -1]]` and a small move of the seed points to rational positions.

The verifier computes the orientation of all 5456 triples with exact integer arithmetic, then counts the crossings twice: as pairs of crossing segments (the definition) and as 4-point subsets in convex position. The two counts must agree. No floating-point numbers are used. `metric_value` is the number of crossings. A check takes well under a second; files over 100 kB are rejected.

## Verification

```bash
python3 -I -O papers/rectilinear-crossing-number-n33/verify.py --self-test
python3 -I -O papers/rectilinear-crossing-number-n33/verify.py papers/rectilinear-crossing-number-n33/data/example_cr14652.json
python3 -I -O papers/rectilinear-crossing-number-n33/verify.py --check-baseline <rebuilt-14634-point-set.json>
python3 scripts/check_witness.py rectilinear-crossing-number-n33 <candidate.json>
```
