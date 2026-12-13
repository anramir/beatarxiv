# Cover all pairs with eight triangular spirals

Minimize the number of bijectively relabeled copies of the prescribed first n sites of Harborth’s triangular spiral that jointly realize every unordered pair as a unit contact.

**Baseline:** Nine published labelings cover all 780 unordered pairs.

**Next target:** Try to cover all 780 label pairs with eight copies of the prescribed spiral.

**Opposite bound:** At least eight layers, since each layer has 98 unit contacts.

Sites begin at (0,0). For ring r start at (0,-r) and take r sites in each direction (1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1), appending each site after moving (the ring’s start is appended last). Unit contacts obey dx²+dx·dy+dy²=1. The paper rules out certain symmetric eight-layer covers only.

## Witness and verification

JSON with layers: a list of permutations of the integers 0 through 39, placed in the defined spiral order.

The normalized baseline SHA-256 is `e69e6d5fe7f92d1e7b1fd43bf61965527a29aaef4cf53094bece67c25a43a4a7`.

```sh
python3 -I -O papers/spiral-complete-pair-cover-n40/verify.py --self-test
python3 scripts/check_witness.py spiral-complete-pair-cover-n40 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Boergens, Theorem 2.1(2)](https://arxiv.org/abs/2612.00238v1)
- [CC BY 4.0 source certificate](https://arxiv.org/src/2612.00238v1/anc/certificates/K40-nine-spirals.json)
