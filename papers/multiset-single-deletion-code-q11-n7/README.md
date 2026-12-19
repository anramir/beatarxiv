# Eleven-symbol, length-seven multiset single-deletion codes

Maximize the size of a family of length-n multisets over q symbols such that no two codewords can become the same multiset after deleting one occurrence. Order is ignored and repeated symbols are allowed.

- **Baseline:** 1,768 length-seven multisets in one cyclic checksum class.
- **Next target:** Find at least 1,769 length-seven multisets whose one-deletion shadows are pairwise disjoint.
- **Opposite bound:** 3,105, instantiated defect-weight fractional bound from v3 §9.2 Eq. (67).

The pinned class uses sum(i*c_i) ≡ 0 mod 11. All 8,008 possible deletion shadows occur once; this does not prove maximum size because shadow sizes differ. The v4 eventual optimality theorem does not settle this finite instance.

## Witness and verification

JSON with words, an array of 11-entry nonnegative integer multiplicity vectors, each summing to seven.

The normalized baseline SHA-256 is `8182a7768ea4f904a82b30414213d30090652e770e15ec922e8ac3c2421b6d45`.

```sh
python3 -I -O papers/multiset-single-deletion-code-q11-n7/verify.py --self-test
python3 scripts/check_witness.py multiset-single-deletion-code-q11-n7 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Zabokritskiy, Proposition 2.3 and Eq. (2.2)](https://arxiv.org/abs/2607.13733v4)
- [Earlier explicit fractional upper bound, §9.2 Eq. (67)](https://arxiv.org/abs/2607.13733v3)
