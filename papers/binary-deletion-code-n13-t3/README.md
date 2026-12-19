# Binary three-deletion-correcting codes of length 13 (`binary-deletion-code-n13-t3`)

## Problem

Maximize the number of codewords in a binary code $C \subseteq \{0, 1\}^{13}$ capable of correcting up to $t = 3$ symbol deletions. By Levenshtein (1966), $C$ corrects $t$ deletions if and only if no two distinct codewords share a common subsequence of length $n - t = 10$.

## Live State of the Art

- **Pinned baseline:** **16 codewords** (Weindel & Heckel, `arXiv:2504.00613`, Table 2 & Figure 15; tied by ReduMIS, OnlineMIS, and their LLM-discovered priority function on the 8,192-vertex 3-deletion conflict graph).
- **Target:** `>= 17` codewords.
- **Known upper bound:** **24 codewords** (LP relaxation upper bound from Table 2 of `arXiv:2504.00613`, following Kulkarni & Kiyavash 2013).

## Witness Format

```json
{
  "n": 13,
  "t": 3,
  "codewords": [
    "0000000000000",
    "1111111111111",
    ...
  ]
}
```

All codewords must be distinct 13-character binary strings over `{'0', '1'}`. The verifier generates all distinct length-10 subsequences of every codeword and rejects on any collision. `metric_value` is `len(codewords)`.

## Verification

```bash
python3 -I -O papers/binary-deletion-code-n13-t3/verify.py --self-test
python3 -I -O papers/binary-deletion-code-n13-t3/verify.py papers/binary-deletion-code-n13-t3/data/baseline_m16.json
python3 scripts/check_witness.py binary-deletion-code-n13-t3 <candidate.json>
```
