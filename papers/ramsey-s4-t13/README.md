# Ramsey Number `R(4, 13)`

- **Source:** Ansh Nagda, Prabhakar Raghavan and Abhradeep Thakurta, *Reinforced Generation of Combinatorial Structures: Ramsey Numbers*, [arXiv:2603.09172](https://arxiv.org/abs/2603.09172) (v5, 21 April 2026, CC BY 4.0), Table 1 in Section 1.1, row `r = 4`, column `s = 13`: 139. The paper gives the previous bound as 138 (Exoo and Tatarevic 2015, arXiv:1504.02403).
- **Problem:** Maximize `n + 1` via an explicit simple graph on `n` vertices with no `K_4` and no independent set of size 13. Such a graph certifies `R(4, 13) >= n + 1`.
- **Pinned baseline:** `R(4, 13) >= 139` (`data/nagda_raghavan_thakurta_r413_n138.json`). The graph has 138 vertices, 3,011 edges and 11,033 triangles.
- **Next target:** `R(4, 13) >= 140` (a graph on `>= 139` vertices).
- **Other side:** `R(4, 13) <= 256` (Angeltveit and McKay, as listed in Table Ib of Radziszowski's dynamic survey *Small Ramsey Numbers*, DS1 revision 18 of 24 April 2026). The same revision lists the lower bound 139 in Table Ia with the reference [NaRT].

## Where the pinned graph comes from

The paper points to the directory `ramsey_number_bounds/improved_bounds` of the [google-research repository](https://github.com/google-research/google-research/tree/master/ramsey_number_bounds/improved_bounds) for its adjacency matrices. The pinned file was converted from the file `R(4, 13) >= 139.txt` in that directory at commit `cd1487a` (a 0/1 matrix printed by numpy, SHA-256 `c50a55389d2c69b4cc7c1304639b2af67f16fd1a4a866870b87f907d41b69c54`). The conversion reads every `0`/`1` character in row-major order, checks that the 138 x 138 matrix is symmetric with a zero diagonal, and writes each pair `u < v` with a 1 as an edge `[u, v]`, sorted, as one line of compact JSON.

To rebuild the pinned file from the upstream matrix:

```python
import json
text = open("R(4, 13) >= 139.txt", encoding="ascii").read()
digits = [c for c in text if c in "01"]
n = 138
rows = [digits[i * n:(i + 1) * n] for i in range(n)]
edges = [[i, j] for i in range(n) for j in range(i + 1, n) if rows[i][j] == "1"]
doc = {"s": 4, "t": 13, "n": n, "edges": edges}
open("nagda_raghavan_thakurta_r413_n138.json", "w").write(json.dumps(doc, separators=(",", ":")) + "\n")
```

Credit for the graph goes to the authors of the paper. The repository's README releases its datasets under CC BY 4.0 and its source files under Apache-2.0, and its LICENSE file is Apache-2.0; the paper itself is CC BY 4.0.

## Verifier

`verify.py` follows the `ramsey-s6-t8` verifier: it reads the same witness shape, rejects loops, duplicate edges (in either direction), booleans, floats and out-of-range vertices, and then runs two exhaustive searches on exact integer bitsets.

1. `K_4`: a depth-first clique search on the graph.
2. Independent 13-set: a clique search on the complement graph. Because this search is much deeper than the sibling's, it uses a greedy colouring bound: a vertex set that is covered by `c` cliques of the graph cannot hold an independent set larger than `c`.

Two resource caps keep a hostile file from running for minutes:

- `n <= 160`.
- The independent-set search counts one work unit for each vertex it colours and stops with an error after 50,000,000 units. The pinned baseline needs 4,850,872 units. The cap only ever rejects. It does reject some valid graphs that are hard for this search and far below the record, for example four disjoint copies of the 17-vertex Paley graph (68 vertices). A real witness that runs into either cap needs a maintainer `fix:` PR for the verifier.

Measured on a shared 4-core machine: self-test about 2.7 s, replay of the baseline about 1.9 s, a search that runs into the work cap 12 to 19 s.

The self-test replays the pinned graph and rejects 17 controls. Among them: the baseline with the single edge `[0, 1]` removed (an independent 13-set appears), with the single edge `[0, 3]` added (a `K_4` appears on `0, 1, 3, 5`), with `n` set one too high (the extra isolated vertex completes an independent 13-set) and one too low, with a duplicate edge, a loop, a boolean and a float endpoint, and the valid baseline run with a work budget of 1,000 units.

## Verification

```bash
python3 -I -O papers/ramsey-s4-t13/verify.py --self-test
python3 scripts/check_witness.py ramsey-s4-t13 <candidate.json>
```
