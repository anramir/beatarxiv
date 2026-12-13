# An 18-row binary covering array with 21 columns

In any three columns of the array, every pattern from 000 through 111 must appear in at least one row. The target is **18 rows** over 21 columns.

The 19-row baseline takes the first 21 columns of the [Chateauneuf–Kreher construction listed by Smolen](https://github.com/chrispbsmolen/ca-tools/blob/42dafb1c08630cb6eb08112c91bfa21247ab808c/table/arrays/CA_19_3_22_2.txt). The source array is CC BY 4.0. The fixture changes its format to JSON and drops the last column; all 1,330 triples of remaining columns pass.

[Hiess and Kampel, Corollary 1](https://arxiv.org/abs/2510.17596v1), establish that 20 binary columns already require at least 18 rows. Deleting a column proves the same lower bound for 21 columns. An 18-row witness would close the gap.

## Witness

Submit a JSON object with a `rows` list of 21-character binary strings. Repeated rows are permitted and counted.

```sh
python3 -I -O papers/covering-array-t3-k21-v2/verify.py --self-test
python3 scripts/check_witness.py covering-array-t3-k21-v2 candidate.json
```
