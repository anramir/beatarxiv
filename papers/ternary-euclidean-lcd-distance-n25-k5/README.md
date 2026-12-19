# Minimum Hamming distance of a ternary [25,5] Euclidean LCD code

Find a ternary [25,5] Euclidean LCD code with minimum nonzero weight at least 15.

The matrix rows generate the code. Nonsingularity of the Gram matrix over GF(3) forces full row rank and a trivial intersection with the Euclidean dual. The verifier checks all nonzero messages.

- Baseline: **14**, [versioned paper](https://arxiv.org/abs/2601.20600v2), Proposition 4.1, C3,4, and Table 1.
- Opposite bound: **15**. Upper bound for all linear codes in the Grassl/Brouwer table for [25,5] over GF(3).
- [Original witness or attributed source](https://arxiv.org/abs/2601.20600v2). CC BY 4.0; published generator matrix transcribed to compact JSON and attributed to the authors.
- [Journal version of the baseline](https://doi.org/10.3934/amc.2026048)
- [Grassl/Brouwer ordinary-code bounds](https://www.codetables.de/BKLC/BKLC.php?q=3&n=25&k=5)
- [November 2026 hull comparison, Appendix B](https://doi.org/10.3390/axioms15110848)

## Verification

Object with key generator: k rows of n integers from 0 to 2. Score is minimum nonzero Hamming weight of the generated code. The Gram matrix must be nonsingular over GF(3).

`python3 -I -O verify.py --self-test` checks the pinned witness and rejects invalid controls.

The known ordinary linear code of distance 15 is not an LCD witness: its independently replayed hull dimension is 5.
