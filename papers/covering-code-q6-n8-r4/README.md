# Covering code K_6(8, 4): fewer than 166 codewords

## Problem

Take all words of length 8 over the alphabet {0, ..., 5}; there are 6^8 = 1679616 of them. A set C of such words has **covering radius at most 4** when every word of the space differs from some codeword of C in at most 4 positions, in other words agrees with it in at least 4 positions. K_6(8, 4) is the smallest possible size of such a set.

Small example of the same idea: the two binary words 000 and 111 cover all eight words of length 3 within distance 1, so K_2(3, 1) = 2.

## Baseline

- **Source:** M. Marosi, *New upper and lower bounds on covering codes K_q(n,R) for alphabets of size 5 <= q <= 21*, [arXiv:2608.19872](https://arxiv.org/abs/2608.19872) (v3 of 2026-09-02), Table 1, row K_6(8, 4).
- **Value:** a code with **166** codewords, found by the author's local search (Section 4 of the paper) and printed in its Appendix C. The same row lists the previous bounds as 46-216, from the tables of G. Keri; there the upper bound 216 comes from the general inequality K_q(n+1, R) <= q K_q(n, R) and the lower bound 46 is credited to Haas, Halupczok and Schlage-Puchta (2009).
- **Not proven optimal:** the true value lies between 46 and 166.

## Target

Any code of **165 or fewer** words of {0, ..., 5}^8 with covering radius at most 4.

## What is pinned, and why only a hash

The author publishes the code as `paper/covering/anc/K6_8_4_M166.txt` in [Mapika/coldcase](https://github.com/Mapika/coldcase). That repository has no licence file and its README states no licence, so the code is **not copied here**. Instead:

- [`data/baseline.json`](data/baseline.json) records the value 166, the upstream commit (`56a8cce68ec3`), the SHA-256 of the upstream file and a SHA-256 of the sorted codewords.
- [`data/example_m1296.json`](data/example_m1296.json) is a valid code made for this folder: the 1296 words (a, b, c, d, 0, 0, 0, 0). Any word agrees with one of them in its first four positions. It shows the file format and gives the self-test a real code to check.
- [`data/pins.json`](data/pins.json) pins both files.

To replay the baseline yourself, download the upstream file (166 lines of eight digits 0-5) at the commit in `data/baseline.json`, save the following as `txt_to_json.py`, and run it:

```python
import json, sys
words = [[int(c) for c in line.strip()] for line in open(sys.argv[1]) if line.strip()]
json.dump({"q": 6, "n": 8, "radius": 4, "codewords": words}, open(sys.argv[2], "w"))
```

```bash
python3 -I txt_to_json.py K6_8_4_M166.txt baseline_m166.json
python3 -I -O papers/covering-code-q6-n8-r4/verify.py --check-baseline baseline_m166.json
```

This was done on 2026-12-20 with a copy of the upstream file saved on 2026-12-10: the converted code matched the pinned hash and verified with 166 codewords. Its covering radius is exactly 4, and removing any single codeword leaves some word uncovered.

## Witness format

```json
{"q": 6, "n": 8, "radius": 4, "codewords": [[0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 0], ...]}
```

Codewords must be distinct lists of eight integers in 0..5, at most 1296 of them (the size of the trivial code above). `metric_value` is the number of codewords.

## How the check works

The verifier keeps one bit for each of the 1679616 words, inside a single Python integer. It starts with the codewords marked. One round marks every word that differs from a marked word in exactly one position, so after one round the marked words are those within distance 1 of the code, and after four rounds those within distance 4. The witness is accepted only if every word is then marked; otherwise the verifier names a word that is too far from the code. Integers only. The work does not depend on the number of codewords and takes a fraction of a second.

The self-test compares this routine with the plain definition (every word against every codeword) on 108 small cases, and uses it to re-derive six small known values such as K_2(4, 1) = 4 and K_3(3, 1) = 5 by exhaustive search.

## Verification

```bash
python3 -I -O papers/covering-code-q6-n8-r4/verify.py --self-test
python3 -I -O papers/covering-code-q6-n8-r4/verify.py --check-baseline <published-baseline.json>
python3 scripts/check_witness.py covering-code-q6-n8-r4 <candidate.json>
```
