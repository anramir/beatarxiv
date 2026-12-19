# Order of a 4-chromatic induced unit-distance graph of girth 5

Find at most 26 points whose full unit-distance graph has girth five and chromatic number four.

Use the full Euclidean unit-distance graph, so non-edges must be certified away from distance one. Girth is exactly five. The checker uses a rational contraction proof of the embedding, then checks four-colorability and exhaustively rules out three colors within a fixed work limit.

- Baseline: **43**, [versioned paper](https://arxiv.org/abs/2611.10735v1), Theorem 1 and the exact author supplement.
- Current verified record (Lane 2): **27**, [`submissions/yang_27.json`](submissions/yang_27.json), from Wanli Yang, *A 27-Vertex 4-Chromatic Girth-5 Faithful Unit-Distance Graph in R^2* ([DOI `10.5281/zenodo.24552277`](https://doi.org/10.5281/zenodo.24552277), 2026-11-26, CC BY 4.0; `CERTIFIED_G27_PROOF.json` re-packaged with 50x50 anchored Jacobian inverse for `verify.py`).
- Opposite bound: **21**. 21, the abstract graph lower bound of Exoo and Goedgebeur (2019), as cited by Shukla §4.
- [Original witness or attributed source](https://doi.org/10.5281/zenodo.24036368). CC BY 4.0 per Zenodo record; unmodified certificate43.json by Chandan Shukla.
- [Exact original CC BY 4.0 certificate archive](https://doi.org/10.5281/zenodo.24036368)

## Verification

Graph, two fixed anchor vertices, exact rational coordinate box, approximate inverse of the square anchored Jacobian, and a proper four-coloring; see data/baseline.json.

`python3 -I -O verify.py --self-test` checks the pinned witness and rejects invalid controls.

The supported isolation format verifies square anchored systems. This is a certificate-format limitation, not an extra rigidity condition on the mathematical problem. Larger three-color proofs may need a different proof format.
