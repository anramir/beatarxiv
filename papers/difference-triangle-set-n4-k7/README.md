# Difference triangle sets: scope $m(4, 7)$ (`difference-triangle-set-n4-k7`)

## Problem

An $(n, k)$ difference triangle set (DTS) is a collection of $n$ rows, where row $i$ is a strictly increasing list of $k + 1$ integers $0 = a_{i,0} < a_{i,1} < \dots < a_{i,k}$, such that all $n \cdot k(k+1)/2$ within-row differences $a_{i,j} - a_{i,h}$ ($0 \le h < j \le k$) are pairwise distinct across the entire array. The **scope** is the largest entry $\max_{i,j} a_{i,j}$, and $m(n, k)$ is the smallest achievable scope.

This benchmark fixes $n = 4$ and $k = 7$: 4 rows, 8 marks per row (leading zero omitted in the JSON witness), and 112 distinct differences.

## Baseline

- **Source:** M. Shehadeh, W. Kingsford and F. R. Kschischang, *New Difference Triangle Sets by an FPGA-Based Search Technique*, [`arXiv:2502.19517v2`](https://arxiv.org/abs/2502.19517v2), Table I, row $(n, k) = (4, 7)$.
- **Value:** $m(4, 7) \le$ **134** (previous best quoted by the paper: 135).
- **Pinned witness:** [`data/dts_n4_k7_s134_rows123_paper_row4_search.json`](data/dts_n4_k7_s134_rows123_paper_row4_search.json), SHA-256 pinned in [`data/pins.json`](data/pins.json). **It is not the paper's array byte for byte.** Rows 1 to 3 are the rows of the paper's $(4, 7)$ array in Appendix A. The paper's fourth row was lost in text extraction of the paper (the HTML and PDF text show only three rows of that array), so the fourth row here (`9 22 54 68 75 110 126`) was found by a backtracking search over marks up to 134 that avoids the 84 differences of rows 1 to 3. The result is a valid $(4, 7)$ DTS with the paper's scope, 134; the value is the paper's, the array is a completion.
- **Lower bound:** $m(4, 7) \ge 124$ (Shearer 1999, linear programming; counting bound is 112).

## Target

Any $(4, 7)$ difference triangle set with scope **133 or less**.

## Witness format

A JSON object with one required key, `rows`: a list of exactly 4 rows, each a list of exactly 7 strictly increasing positive integers (the leading zero of each row is omitted). Optional string keys `source`, `url` and `notes` are allowed (at most 300 characters each); anything else is rejected, as are booleans, floats, entries above 100000, and files larger than 8192 bytes.

```json
{"rows": [[5, 43, 49, 82, 119, 123, 134], [17, 25, 65, 96, 120, 122, 132], ...]}
```

## Commands

```bash
python3 -I -O papers/difference-triangle-set-n4-k7/verify.py --self-test
python3 -I -O papers/difference-triangle-set-n4-k7/verify.py papers/difference-triangle-set-n4-k7/data/dts_n4_k7_s134_rows123_paper_row4_search.json
python3 -I -O papers/difference-triangle-set-n4-k7/verify.py --check-baseline papers/difference-triangle-set-n4-k7/data/dts_n4_k7_s134_rows123_paper_row4_search.json
python3 scripts/check_witness.py difference-triangle-set-n4-k7 my_candidate.json
```

The verifier uses exact integers only, prints `{"verified": true, "metric_value": scope, ...}` on success, and exits non-zero on any error. Its `--require-improvement` flag requires scope $< 134$ (the pinned paper baseline value); `scripts/check_witness.py` compares against the live record. `--check-baseline` matches the pinned array above, not the paper's printed array.

## Not claimed

- 134 is the best published value found for $(4, 7)$, taken from Table I of `arXiv:2502.19517v2`; it is not a proven minimum.
- The pinned array is not the paper's printed array: its fourth row was completed by search. Anyone with the paper's PDF can replace it in a later record by the printed fourth row; the scope stays 134.
- The LP lower bound 124 is quoted from Shearer (1999) and is not recomputed by the verifier.
- A verified finite certificate is not journal peer review.

## References

- M. Shehadeh, W. Kingsford, F. R. Kschischang (2025), *New Difference Triangle Sets by an FPGA-Based Search Technique*, [`arXiv:2502.19517v2`](https://arxiv.org/abs/2502.19517v2).
- J. B. Shearer (1999), *Improved LP lower bounds for difference triangle sets*, Electron. J. Combin. 6, #R31.
- J. B. Shearer (2008), *Difference triangle set constructions*, IBM Research Report RC24623.
- C. J. Colbourn, J. H. Dinitz (eds.) (2007), *Handbook of Combinatorial Designs*, 2nd ed., Part VI, Chapter 19.
