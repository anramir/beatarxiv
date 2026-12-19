# Length of a binary cyclic (11,2) covering sequence

Find a cyclic word of at most 63 bits that comes within Hamming distance two of every 11-bit word.

For each cyclic starting position take the n consecutive bits, wrapping at the end, and mark all words at Hamming distance at most two. Every n-bit word must be marked.

- Baseline: **64**, [versioned paper](https://arxiv.org/abs/2505.23881v1), Table 1 and the CPro1 author witness.
- Opposite bound: **31**. Sphere counting: ceil(2^11/(1+11+binom(11,2))) = 31.
- [Original witness or attributed source](https://github.com/Constructive-Codes/CPro1/blob/827f02b4048fc96a6b79f0970c87ca5a54f31f40/designs/covering-sequence/result-11-2-64-seed1000.txt). Apache-2.0, CPro1 author artifact; converted from tab-separated text to a JSON string.
- [CPro1 author witness, Git blob eeba52fb54dbc3a70ce101a5e5067ac893082c67](https://github.com/Constructive-Codes/CPro1/blob/827f02b4048fc96a6b79f0970c87ca5a54f31f40/designs/covering-sequence/result-11-2-64-seed1000.txt)

## Verification

Object with one key word, holding a binary string. Read n-bit windows cyclically. Score is the number of bits in the string.

`python3 -I -O verify.py --self-test` checks the pinned witness and rejects invalid controls.

This is a cyclic word, not an unrestricted covering code or a two-dimensional covering array. The existence witness does not prove optimality.
