# Van der Waerden number W(13,3)

W(r,k) is the first interval length forcing a monochromatic k-term arithmetic progression in every r-coloring.

- **Baseline:** 2390 from a checked 2389-point coloring.
- **Next target:** Color [1,2390] without a monochromatic 3-term progression to certify W(13,3) ≥ 2391.
- **Opposite bound:** No useful numerical opposite bound pinned.

Independent exact replay tested 1,425,636 possible progressions. The scope is r=13 only; later improvements to adjacent color counts do not change this baseline.

## Witness and verification

JSON object with coloring, a nonempty string containing only letters a through m, at most 8000 positions. The score is length plus one.

The normalized baseline SHA-256 is `1c88ccafddc9065a967f7527ff938d1338591114ff782cd97aab1cb77078cd03`.

```sh
python3 -I -O papers/van-der-waerden-r13-k3/verify.py --self-test
python3 scripts/check_witness.py van-der-waerden-r13-k3 candidate.json
```

No new record or optimality proof is claimed. The checked fixture verifies the baseline only.

## Sources

- [Roldán-Pensado, Raggi and Garibay, Theorem 1.3 and Table 2](https://arxiv.org/abs/2611.41715v1)
- [Exact author coloring in best[13], pinned commit](https://github.com/mraggi/sidon-ramsey-verification/blob/6f2607208a3315d1db6bd29762575250f7f7c230/vdw/certificates.json)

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
