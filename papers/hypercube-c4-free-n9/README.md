# A denser square-free nine-cube

The vertices are nine-bit words. An edge connects two words differing in one bit. Find at least **1,533 edges** without filling all four sides of any square. Every 4-cycle in a binary cube is such a square.

## Bounds and provenance

[Wang, §1](https://arxiv.org/abs/2611.14906v1), proves the maximum among odd-square subgraphs is 1,532 and cites [Bil812's explicit edge list](https://github.com/Bil812/erdos86-q9-c4/blob/1bd61f914cac4a8f61a3e5c6d29712b13a5992c8/edges_q9_1532.txt). Wang traces the corresponding numerical energy to Marinari, Parisi and Ritort. The fixture sorts the undirected edges and stores them as JSON. Its 1,532 edges certify a lower bound for the unrestricted problem. Submit any valid edge set, with no parity requirement.

[Zhou et al., Theorem 1.2](https://arxiv.org/abs/2611.27284v2), give at most 683 edges in each eight-cube. Each of the 18 eight-dimensional facets has at most that many edges, and each edge lies in eight facets. Hence the unrestricted nine-cube maximum is at most floor(18 × 683 / 8) = 1,536.

## Witness

Use a JSON object with `n` equal to integer 9 and `edges` a list of pairs of integers from 0 through 511. The verifier rejects duplicate undirected edges, non-cube edges and full squares.

```sh
python3 -I -O papers/hypercube-c4-free-n9/verify.py --self-test
python3 scripts/check_witness.py hypercube-c4-free-n9 candidate.json
```

## Upstream witness license

```text
MIT License

Copyright (c) 2026 Bil812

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
