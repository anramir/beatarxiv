# Sorting network depth, 29 channels

- **Source:** Chengu Wang, *Depth-13 Sorting Networks for 28 Channels*, [arXiv:2511.04107](https://arxiv.org/abs/2511.04107), Table 1, row n = 29: upper bound 14 (odd-even merge), lower bound 10 (Codish et al., 2019). The paper's own result is for 27 and 28 channels; it prints no 29-channel network.
- **Problem:** Minimize the number of parallel layers of a comparator network that sorts every input on 29 channels.
- **Baseline:** depth 14. Bert Dobbelaere's [list of sorting networks](https://bertdobbelaere.github.io/sorting_networks_extended.html) gives the same range, 10 to 14, for 29 inputs (read 2026-12-17).
- **Next target:** depth 13.

## What is pinned

A depth-14 network for 29 channels is easy to build, but the construction needs a 16-channel sorting network of depth 9, and the page that lists one shows no licence. So this folder does not copy it:

- [`data/baseline.json`](data/baseline.json) records the value 14, its place in the paper, and the canonical SHA-256 of one depth-14 network (14 layers, 168 comparators).
- [`data/example_batcher_n29_depth15.json`](data/example_batcher_n29_depth15.json) is a format example built for this folder: Batcher's odd-even merge sort on 32 channels with every comparator that touches a channel above 28 deleted. It has depth 15 (171 comparators), one layer worse than the baseline. It is not a record.

The self-test checks the depth-15 example against all 2^29 zero-one inputs, checks that `data/baseline.json` agrees with the hash in `verify.py`, and runs the rejection controls.

## Rebuild the depth-14 network

1. Take the 16-channel network with 61 comparators and 9 layers from Dobbelaere's list and save its layers as `net16.txt`, one layer per line, written as `[(0,5),(1,4),...]`.
2. Run the script below. It puts one copy on channels 0-15 and one on channels 16-31, appends the 5 layers of Batcher's odd-even merge, and deletes every comparator that touches a channel above 28. Deleting the top channels of a sorting network leaves a sorting network.
3. Check the result: `python3 papers/sorting-network-depth-n29/verify.py --check-baseline n29_depth14.json`. It exits 0 only when the network sorts and its canonical hash equals the pin.

```python
import json, re, sys
L16 = [[(int(a), int(b)) for a, b in re.findall(r"\((\d+),(\d+)\)", line)]
       for line in open(sys.argv[1]) if line.strip() and not line.startswith("#")]
layers = [L + [(a + 16, b + 16) for a, b in L] for L in L16]
n, p, k = 32, 16, 16
while k >= 1:
    layers.append([(i + j, i + j + k)
                   for j in range(k % p, n - k, 2 * k)
                   for i in range(min(k, n - j - k))
                   if (i + j) // (2 * p) == (i + j + k) // (2 * p)])
    k //= 2
layers = [sorted([a, b] for a, b in L if b < 29) for L in layers]
json.dump({"n": 29, "layers": [L for L in layers if L]}, open("n29_depth14.json", "w"))
```

The canonical hash is the SHA-256 of the ASCII text `n=29`, then one line per layer with the comparators sorted and written as `u:v` joined by commas, each line ending in a newline.

## Verifier

The verifier is the `sorting-network-depth-n28` verifier with the channel count changed. It runs the same exact bit-parallel 0-1 check over all 2^29 inputs, in 8192 blocks of 2^16 inputs, and takes a few seconds. It also rejects duplicate JSON keys, non-finite constants and extra root keys.

## Verification

```bash
python3 -I -O papers/sorting-network-depth-n29/verify.py --self-test
python3 scripts/check_witness.py sorting-network-depth-n29 <candidate.json>
```
