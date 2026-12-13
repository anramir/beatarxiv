# Eleven integers with distinct subset sums below 594

Choose eleven positive integers so that all 2,048 subsets, including the empty subset, have different sums. Minimize the largest integer. **Next target: 593 or less.**

The Conway–Guy recurrence in [Shen, §1](https://arxiv.org/abs/2612.17291v1) gives the pinned baseline, whose largest element is 594. The checker replays every subset sum using exact integers. Shen's machine-checked classification for candidates sharing at least nine elements with this set does not rule out an improvement with a different set. The checker imposes no overlap condition.

[Costa and Della Fiore](https://arxiv.org/abs/2609.27941v1) give a lower bound by hypercube bandwidth: sum the central binomial coefficients of rows 0 through 10 of Pascal's triangle to get 526. The optimum is therefore between 526 and 594, inclusive.

## Witness

Use a JSON object with a `values` list of eleven positive integers, in any order. The checker accepts integers up to 10^9, comfortably above any potentially improving value.

```sh
python3 -I -O papers/distinct-subset-sums-n11/verify.py --self-test
python3 scripts/check_witness.py distinct-subset-sums-n11 candidate.json
```
