# Binary linear [78, 24] codes: minimum distance above 24

## Problem

A binary linear **[n, k] code** is a k-dimensional subspace of F_2^n. It is given by a generator matrix: k linearly independent rows of n bits, whose 2^k sums (XORs of subsets of rows) are the codewords. The **minimum distance** d is the smallest number of ones in a nonzero codeword. For fixed n and k, larger d means better error correction.

Small example: the [7, 4] Hamming code has d = 3.

This benchmark fixes n = 78 and k = 24 and asks for the largest d.

## Baseline

- **Source:** C. Yu, S. Zhu, H. Chen, Y. Li and X. Zhang, *New record-breaking binary linear codes constructed from group codes*, [arXiv:2412.15551](https://arxiv.org/abs/2412.15551) (v1, 2024-12-20), Table 1, row v_2: the group code C(v_2) is a [78, 54, 6] code and its dual is a [78, 24, 24] code, against the best known [78, 24, 22] in the tables the paper cites. Table 2 gives the group parameters (n_1, k_1, n_2, k_2, m) = (2, 1, 13, 3, 3) for this row. Table 3 lists further codes obtained from the [78, 24, 24] code by puncturing, shortening and extending.
- **Value:** minimum distance **24**. Replayed here by enumerating all 2^24 codewords: 20696 of them have weight 24.
- **Tables:** on 2026-12-20 [codetables.de](https://www.codetables.de/BKLC/BKLC.php?q=2&n=78&k=24) showed lower bound 22 (a subcode of a [78, 25, 22] code) and upper bound 26 for this cell, so the table had not yet taken up the paper's 24.
- **Search for a better value (2026-12-20):** web searches for a [78, 24] binary code with distance 24 or 25 found only this paper. Three 2026 papers of new binary codes were opened (arXiv:2609.37056, arXiv:2612.07669, arXiv:2612.07889); their new codes have lengths from 108 upwards, so none touches this cell.

## Target

Any binary linear [78, 24] code with minimum distance **25 or more**. The upper bound 26 leaves room for two steps.

## What is pinned, and why only a hash

The authors publish the generator matrix in the file `Generator matrices` of [Yucong1234/New_binary_linear_codes](https://github.com/Yucong1234/New_binary_linear_codes). That repository has no licence file, so the matrix is **not copied here**. Instead:

- [`data/baseline.json`](data/baseline.json) records the value 24, the upstream commit (`c20c57df175e`), the SHA-256 of the upstream file and a SHA-256 of the code's reduced row echelon form, which is the same for every generator matrix of the code.
- [`data/example_d17.json`](data/example_d17.json) is a valid [78, 24] code made for this folder. Row i is the i-th unit vector on the first 24 coordinates followed by the first 54 bits of SHA-256 of the text `linear-code-min-distance-q2-n78-k24 example seed 8 row i` (i = 0, ..., 23). Its minimum distance is 17. It shows the file format and gives the self-test a real code to enumerate.
- [`data/pins.json`](data/pins.json) pins both files.

To replay the baseline yourself, download the upstream file at the commit in `data/baseline.json` (it is a Magma printout of several codes), save the following as `magma_to_json.py`, and run it:

```python
import json, re, sys
text = open(sys.argv[1]).read()
block = text[text.index("[78, 24, 24]"):]
rows = ["".join(r.split()) for r in re.findall(r"\[([01\s]+)\]", block)]
rows = [r for r in rows if len(r) == 78][:24]
json.dump({"q": 2, "n": 78, "k": 24, "generator": rows}, open(sys.argv[2], "w"))
```

```bash
python3 -I magma_to_json.py "Generator matrices" baseline_d24.json
python3 -I -O papers/linear-code-min-distance-q2-n78-k24/verify.py --check-baseline baseline_d24.json
```

The block was extracted from the upstream file on 2026-12-10. On 2026-12-20 that saved block matched the pinned hash and verified with minimum distance 24; the upstream repository itself was not opened again that day.

## Witness format

```json
{"q": 2, "n": 78, "k": 24, "generator": ["1000...1100", "0100...0101", ...]}
```

Exactly 24 rows, each a string of exactly 78 characters `0` or `1`. The verifier checks that the rows are linearly independent and then visits all 2^24 - 1 nonzero codewords: it lists the 4096 sums of the first 12 rows and the 4096 sums of the last 12 rows, and takes the smallest weight over all pairs. Nothing about the code is assumed, so any [78, 24] code is checked the same way. Integers only; about one second. `metric_value` is that minimum distance.

The family `linear-code-min-distance` also holds codes over larger fields, whose witnesses list field elements as integers; see each benchmark's own README.

## Verification

```bash
python3 -I -O papers/linear-code-min-distance-q2-n78-k24/verify.py --self-test
python3 -I -O papers/linear-code-min-distance-q2-n78-k24/verify.py --check-baseline <published-baseline.json>
python3 scripts/check_witness.py linear-code-min-distance-q2-n78-k24 <candidate.json>
```
