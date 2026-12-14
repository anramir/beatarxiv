# Points with no coplanar quadruple in a 22 × 22 × 22 cube

Place at least 50 points in the 22 × 22 × 22 integer cube with no four coplanar.

Every four distinct points must have nonzero signed tetrahedron volume, tested by an integer determinant. The coordinate bounds are inclusive; cyclic coordinate symmetry is not required.

- Baseline: **49**, [versioned paper](https://arxiv.org/abs/2609.25133v1), Section 4 and the tagged original construction data.
- Opposite bound: **66**. At most three points in each of the 22 planes x = constant.
- [Original witness or attributed source](https://github.com/iwasborninbali/oeis-A280537/blob/oeis-approved-2026-11-14/witnesses/A280537_no4coplanar_cube.txt). CC BY 4.0, original tagged author data (not the third-party OEIS attachment).
- [Tagged original data, Git blob 240aa1b63fba22d630ac9fc116369e839c3fbb10](https://github.com/iwasborninbali/oeis-A280537/blob/oeis-approved-2026-11-14/witnesses/A280537_no4coplanar_cube.txt)

## Verification

Object with key points, a list of distinct integer [x,y,z] triples with each coordinate in [0,n−1]. Score is the length of that list.

`python3 -I -O verify.py --self-test` checks the pinned witness and rejects invalid controls.

The baseline is a construction, not an optimality claim. Any valid integer point set is eligible.
