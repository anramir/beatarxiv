# Snake-in-the-box in dimension 10: a snake longer than 379

## Problem

Take the corners of a 10-dimensional cube: the 1024 strings of ten bits, two corners being **adjacent** when they differ in exactly one bit. A **snake** is a path along the edges of the cube that never comes back next to itself: its corners are all different, and two corners of the path are adjacent only when one directly follows the other on the path. In graph terms it is an **induced path** (a path with no chords) in the hypercube graph Q_10. Its **length** is the number of edges, one less than the number of corners.

The **snake-in-the-box problem** (Kautz, 1958) asks for the longest snake in the n-dimensional cube. The answer is known for n up to 8: 1, 2, 4, 7, 13, 26, 50, 98 ([OEIS A099155](https://oeis.org/A099155)). Dimension 9 has its own benchmark, [`snake-in-the-box-n9`](../snake-in-the-box-n9/).

## Baseline

- **Source:** P. Orland, L. Fagan, M. Tarquini, D. Passaro, M. Manko, E. Heyes, A. Gruen, G. Butbaia, J. Tan and S. Gukov, *New Snake-in-the-Box Records via Snakepit Surgery and Learned Construction*, [arXiv:2607.15270](https://arxiv.org/abs/2607.15270) (v3 of 2026-09-30), Table 1, row n = 10.
- **Value:** a snake of length **379**. The same row gives the previous record, 376 (Ace, 2025).
- **Not proven optimal:** the optimum is known only through dimension 8. The paper's Eq. (7) (from Huang's sensitivity theorem) limits a snake in Q_10 to 512 corners, so the true maximum lies between 379 and 511. Sharper published upper bounds may exist and were not looked up.
- **Checked on 2026-12-17:** the table row was read from a stored copy of the arXiv HTML of v3; whether a later version exists could not be checked that day. The live table at [minortriad.com/snake](https://minortriad.com/snake/) showed 379 for dimension 10.

## Target

Any snake in the 10-dimensional cube with **380 or more** edges.

## What is pinned

The authors publish their record snakes in `record_snakes.csv.zip` in [Math-AI-Caltech/Snake-in-the-Box](https://github.com/Math-AI-Caltech/Snake-in-the-Box). That repository has **no licence file**, so none of its snakes is copied here.

- [`data/baseline.json`](data/baseline.json) records the value 379, its source, and the SHA-256 of one published length-379 snake (a row with n = 10 of the upstream CSV at the commit named there).
- [`data/example_length201.json`](data/example_length201.json) is a valid snake of length 201 made for this folder by a short random depth-first search. It shows the file format and is not a record.
- [`data/pins.json`](data/pins.json) pins both files.

`--self-test` checks the pinned record, the example snake, the known optima in dimensions 1 to 4 by exhaustive search, and the rejection controls. It does not replay the published snake, because that snake is not in the folder.

The paper's Appendix E announces one length-379 snake in Q_10. Its sequence could not be read on 2026-12-17, so it is not copied here. If it can be transcribed from the paper under the paper's licence, a maintainer `fix:` PR can pin it in full, as was done for dimension 9.

### Rebuilding the published snake

Download the archive at the commit in `data/baseline.json`, unzip it, save the following as `row_to_json.py`, and run it. The column names `n` and `actions` are the ones the dimension 9 benchmark used on 2026-12-10.

```python
import csv, hashlib, json, sys
csv.field_size_limit(10**9)
PIN = "4190c684ba56ab322caa8c3a704dfed1bb095e1fd18e0688e8b0ccf61b55df5f"
with open(sys.argv[1], newline="") as fh:
    for row in csv.DictReader(fh):
        steps = [int(t) for t in row["actions"].split()]
        text = " ".join(str(t) for t in steps) + "\n"
        if int(row["n"]) == 10 and hashlib.sha256(text.encode("ascii")).hexdigest() == PIN:
            json.dump({"n": 10, "transitions": steps}, open(sys.argv[2], "w"))
            break
    else:
        sys.exit("no row matches the pinned hash")
```

```bash
python3 -I row_to_json.py record_snakes.csv csv_length379.json
python3 -I -O papers/snake-in-the-box-n10/verify.py --check-baseline csv_length379.json
```

The pinned snake was saved from the upstream archive on 2026-12-10 and replayed with this verifier on 2026-12-17: valid, length 379, hash as pinned. The download itself was not repeated on 2026-12-17.

## Witness format

```json
{"n": 10, "transitions": [4, 3, 7, 6, 2, 3, 9, 4, ...]}
```

The path starts at corner 0 (all bits zero). Each entry of `transitions` is the position, from 0 to 9, of the bit flipped at that step. Starting at corner 0 loses nothing, because flipping a fixed set of bits everywhere moves any corner to corner 0 and maps snakes to snakes.

The verifier walks the path and rejects it if a corner is visited twice, or if any two corners that are not consecutive on the path differ in exactly one bit. It uses integers only. `metric_value` is the number of transitions. Files over 100 kB or with more than 1023 transitions are rejected.

A closed loop (a *coil*) is not accepted: its last step returns to the start. Coils have their own records and are a separate problem.

## Verification

```bash
python3 -I -O papers/snake-in-the-box-n10/verify.py --self-test
python3 -I -O papers/snake-in-the-box-n10/verify.py papers/snake-in-the-box-n10/data/example_length201.json
python3 scripts/check_witness.py snake-in-the-box-n10 <candidate.json>
```
