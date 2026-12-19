# The twelve-variable square-root degree challenge

**Closed at $L^2/d=1$** with exact score `465064427520`.
Here $f$ maps the twelve-dimensional sign cube to $\{-1,1\}$, $d$ is its
positive real multilinear degree and $L$ is the sum of the absolute values
of its singleton Fourier coefficients. Reflecting coordinates makes all
singletons nonnegative without changing the degree. The dictator $x_1$
has $L=d=1$.

## Evidence for the optimum

[Ryutaro Yonezu (31 October 2026)](https://doi.org/10.5281/zenodo.23825016)
proved the square-root inequality through twelve variables. His preprint
predates the audit on which this benchmark was based. It rules out a strict
improvement over the dictator.

[Towell's original audit](https://doi.org/10.5281/zenodo.25093495) excluded
a violation through eleven inputs. At twelve it left one candidate,
$d=5$ and $L=9/4$. The [closure recorded on 19 December](https://github.com/beatarxiv/beatarxiv/pull/140)
uses [Towell's version 1.1.0](https://doi.org/10.5281/zenodo.25431297),
which gives $A(12,5)\le 35/16$ and proves that only signed dictators
attain the maximum. Here $A(n,d)$ is the largest $L$ in dimension $n$
at degree at most $d$.

[Version 1.2.0](https://doi.org/10.5281/zenodo.25433070) gives the sharp
value $A(12,5)=17/8$ and strictness for nondictators through fifteen
variables. Its ten-input degree-five example extends to twelve by ignoring
the last two inputs. The verifier scores this example `420011311104`,
which is $289/320$ of the baseline. The degree-five result sharpens an
upper bound without changing the board score.

The upper bounds use written arguments and separate exact calculations.
These preprints and deposits do not imply journal review. Towell used
Antigravity (Shannon, Gemini 4 Neon) for version 1.1.0 and OpenAI Codex
(Shannon) for version 1.2.0.

## Checking a truth table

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
