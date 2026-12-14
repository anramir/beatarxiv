# Genuinely unextendible product basis in 3 × 3 × 4

Minimize the number of nonzero, mutually orthogonal fully product vectors in complex local dimensions a × b × c, whose nonempty orthogonal complement contains no nonzero vector product across any bipartition.

- **Baseline:** 23 states by padding the published three-qutrit construction.
- **Next target:** Give at most 22 states with no product vector in the complement across any of the three cuts.
- **Opposite bound:** 16, Shi, Bai, Zhang, Zhao and Chiribella, Theorem 1 Eq. (10).

The upstream construction is credited to its authors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This adaptation lists exact unnormalized factors and the padding in JSON. The checker certifies Hermitian orthogonality and all three complementary spans via exact hyperplanes and modular rank; failure to certify rank is not proof of rank deficiency. The 3 × 3 × 3 core is already known optimal and is not the challenge.

## Witness and verification

JSON with states, an array of 16–23 rows of three local vectors of lengths 3,3,4. Entries are integers or Gaussian pairs [real,imag], bounded by 10^6 per component.

The normalized baseline SHA-256 is `6ad6411115afb99a9c4b75c3241c57c843d861b600d1fe6e03408182c9fe77be`.

```sh
python3 -I -O papers/genuinely-unextendible-product-basis-a3-b3-c4/verify.py --self-test
python3 scripts/check_witness.py genuinely-unextendible-product-basis-a3-b3-c4 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Shi et al., Table 1 and padding Eq. (4)](https://arxiv.org/abs/2608.12785v1)
- [Shi et al., Theorem 1 and Eq. (10)](https://arxiv.org/abs/2303.02553v1)
- [Version of record for the lower bound](https://doi.org/10.1103/PhysRevResearch.5.033144)
