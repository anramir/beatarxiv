# 66 binary words of length 25 at minimum distance 11

Pick as many length-25 bit strings as possible so that any two differ in at least 11 positions. The verified baseline has **65** words; the target is **66**.

[Ota, Osa and Harada, Proposition 3.1 and §4](https://arxiv.org/abs/2610.11609v1), give the baseline. Its pinned JSON is a format conversion of the authors' [CC BY 4.0 ancillary list](https://arxiv.org/src/2610.11609v1/anc/code_25_65_11.txt), in the same order. The verifier checks all 2,080 unordered pairs. It does not require a linear code or a fixed weight.

Appending an even parity bit turns any eligible length-25 code into a length-26 code of minimum distance at least 12. Puncturing one bit gives the converse implication. The upper bound of 96 comes from [Gijswijt, Mittelmann and Schrijver, Table 1](https://arxiv.org/abs/1005.4959) for the equivalent length-26 problem.

## Witness

Supply a JSON object with a `words` list. Encode each word as one integer from 0 through 2^25−1, with implicit leading zeros.

```sh
python3 -I -O papers/binary-hamming-code-packing-n25-d11/verify.py --self-test
python3 scripts/check_witness.py binary-hamming-code-packing-n25-d11 candidate.json
```
