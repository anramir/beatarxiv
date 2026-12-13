# An eight-symbol superpermutation shorter than 46,173

Minimize the length of a linear word over n symbols containing every permutation of those symbols as a contiguous length-n substring.

**Baseline:** 46,233 from the Ashlock–Tillotson factorial-sum construction in Engen–Vatter Proposition 2.2.

**Next target:** Find a word of at most 46,172 letters containing all 40,320 permutations as substrings.

**Opposite bound:** 46,134, Halfar, as tracked by the Superpermutation Almanac.

The older paper baseline is not the current record. Tholsh’s 46,173-letter witness has 40,320 distinct permutation windows, 56 repeated permutation windows and 5,790 windows with repeated symbols. Its published lower bound is cited, not independently rerun.

## Witness and verification

JSON object containing word, a string of digits 0 through 7. Use ordinary contiguous substrings, without wrapping.

The normalized baseline SHA-256 is `5b16f67d8463590e9c0189a86ea8f6694ace4240591a6508707fbb0d1841197c`.

```sh
python3 -I -O papers/superpermutation-length-n8/verify.py --self-test
python3 scripts/check_witness.py superpermutation-length-n8 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Engen and Vatter §2 and Proposition 2.2](https://arxiv.org/abs/1810.08252v4)
- [Theo H. (Tholsh), W-0078](https://superpermutations.com/w/W-0078)
- [Almanac n=8, bounds and attribution](https://superpermutations.com/n/8)
- [License for Almanac data](https://creativecommons.org/licenses/by/4.0/)
