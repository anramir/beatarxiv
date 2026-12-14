# Sidon–Ramsey number SR(8)

SR(k) is the least positive n such that [1,n] cannot be partitioned into at most k sets, each having distinct unordered pair sums including repeated summands. A partition of [1,N] certifies SR(k) ≥ N+1.

- **Baseline:** 82, from a partition of [1,81].
- **Next target:** Partition [1,82] into at most eight Sidon sets to certify SR(8) ≥ 83.
- **Opposite bound:** 86, Espinosa-García and Pellicer, Theorem 4.1.

The replay checked all 453 unordered sums including doubling; it is not a reproduction of the search. Current checks also covered the ANP2 SR(8) frontier. The finite cap N≤512 does not constrain any valid witness given the published upper bound.

## Witness and verification

JSON object with `parts`, a list of one to eight nonempty integer groups that partition [1,N]. Score N+1.

The normalized baseline SHA-256 is `93d93918b3e440135148b3bb7e73525b8e0277b8d15861d878d54cf99b6a229d`.

```sh
python3 -I -O papers/sidon-ramsey-k8/verify.py --self-test
python3 scripts/check_witness.py sidon-ramsey-k8 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Roldán-Pensado, Raggi and Garibay, Table 1 and §5.5](https://arxiv.org/abs/2611.41715v1)
- [Espinosa-García and Pellicer, Theorem 4.1](https://doi.org/10.1016/j.dam.2025.07.002)
- [Authors’ certificate 8.parts at pinned commit](https://github.com/mraggi/sidon-ramsey-verification/blob/6f2607208a3315d1db6bd29762575250f7f7c230/lower_partitions.json)

## Upstream witness license

The upstream witness data retains the following license and copyright notice.

```text
MIT License

Copyright (c) 2026 Edgardo Roldán, Miguel Raggi and Tania Garibay

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
