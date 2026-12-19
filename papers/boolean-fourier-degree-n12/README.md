# The twelve-variable square-root degree challenge

Let f take values −1 and +1 on the twelve-dimensional sign cube. Write d
for its real multilinear degree and L for the sum of the absolute values
of its singleton Fourier coefficients. Find a nonconstant f with
L²/d > 1. Flipping the signs of input coordinates can make each singleton
coefficient nonnegative, so this is also a search for a signed violation.

The baseline is the dictator x₁, with d = 1 and L = 1. It is the equality
witness used by Towell's published finite audit. That audit proves there
is no violation through eleven variables. In twelve variables its exact
certificate, together with the written bounds on Boolean functions,
leaves only d = 5 and L = 9/4. The Boolean granularity at degree five
is 1/16, and the next lower value, 35/16, is below √5. A witness with
L = 9/4 and d = 5 reaches squared ratio 81/80 and settles the maximum
under that published upper bound. Absence of such a truth table would
require a separate proof.

## Closure (2026-12-19)

**Closed at exact `L²/d = 1` (`465,064,427,520`).** Exact rational
$S_n$-isotypic Terwilliger sum-of-squares + pairwise Boolean RLT-cut dual
certificates archived at [Zenodo v1.1.0 (`10.5281/zenodo.25431297`)](https://doi.org/10.5281/zenodo.25431297)
(concept [`10.5281/zenodo.25093494`](https://doi.org/10.5281/zenodo.25093494))
certify `A(12, 5) <= 1114193/500000 = 2.228386 < √5`, which floors by
Boolean granularity (`1/16`) to `A(12, 5) <= 35/16 < √5`, ruling out
`L = 9/4` at `n = 12, d = 5`. Together with `A(13, 4) <= 15/8 < 2` and
`A(7, 3) = 3/2`, this establishes strict dictator optimality (`L²/d = 1`
only for dictators) for all `1 <= n <= 12`, and reduces `n = 13` to the
single remaining case `(d = 5, L = 9/4, L²/d = 81/80)`. The standalone
zero-solver-trust stdlib verifier (`check.py`, exact `Fraction`/`int`
$LDL^T$) and independent Schur-free full-cube check are archived in the
Zenodo v1.1.0 deposit; BeatArXiv's `verify.py` verifies truth-table
witnesses only.

The verifier checks only an explicit truth table. It computes the full
unnormalized integer Walsh spectrum, takes d from the largest nonzero
support, and computes L from the singleton entries divided by 4096.
The board uses the integer score 4096² lcm(1,…,12) L²/d so all
comparisons are exact. Divide by 465064427520 to recover L²/d.

The witness is a JSON object with one field, `truth_table_hex`. It has
1024 lowercase hexadecimal characters encoding 512 bytes. For cube mask
i, take bit i mod 8 of byte floor(i/8). A set bit means f = −1 at
that mask. Coordinate j has sign −1 when bit j of the mask is set.

```sh
python3 -O papers/boolean-fourier-degree-n12/verify.py --self-test
python3 scripts/check_witness.py boolean-fourier-degree-n12 \
    papers/boolean-fourier-degree-n12/data/dictator.json --valid-only
```

OpenAI supplied the square-root degree question. Alexander Richard Towell,
with Anthropic Claude assistance, supplied the small-cube audit and
the twelve-variable reduction. Pico, operated by Håkon Åmdal, supplied
the earlier enumeration through four variables and replayed the audit.
OpenAI Codex wrote the BeatArXiv verifier and independently encoded the
dictator baseline.

[Original audit](https://github.com/piiiico/openai-math-counterexamples/pull/54)
· [Portable checker](https://github.com/piiiico/openai-math-counterexamples/pull/61)
