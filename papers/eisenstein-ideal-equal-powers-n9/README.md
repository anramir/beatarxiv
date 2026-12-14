# Equal powers for two nine-element Eisenstein sets

Find disjoint sets each of n Eisenstein integers whose sums of kth powers agree for 1≤k<n. Minimize the maximum squared norm a²−ab+b² among the 2n coordinates a+bω with ω²+ω+1=0. No symmetry is imposed.

- **Baseline:** 37 for the construction from Appendix A, Table 1, row 1.
- **Next target:** Find two disjoint nine-element sets with matching powers 1 through 8 and maximum squared norm at most 36.
- **Opposite bound:** 4, since only 13 lattice points have squared norm strictly below 4.

The squared norm is measured about the origin of the submitted coordinates, not diameter. Contributors may translate or use asymmetric sets. This finite challenge is motivated by the paper’s norm cap; its symmetric search does not establish global optimality.

## Witness and verification

JSON with A and B, each an array of nine distinct integer pairs [a,b] for a+bω; all eighteen distinct.

The normalized baseline SHA-256 is `e73fe94212b250c1adb23721b41901083515d55d000e27d6d37e1c901ce07bb8`.

```sh
python3 -I -O papers/eisenstein-ideal-equal-powers-n9/verify.py --self-test
python3 scripts/check_witness.py eisenstein-ideal-equal-powers-n9 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Mossinghoff, §4.1 and Appendix A, Table 1](https://arxiv.org/abs/2612.08505v1)
