# Thirty-two trifferent ternary words of length ten

Choose length-ten strings over 0, 1 and 2. For any three distinct strings, at least one position must show all three different symbols. The target is **32 words**.

The verified 31-word baseline is from [the December 7 Agentic Information Theory attempt](https://github.com/gokhanmergen/agentic-information-theory/blob/5e473192621f690f022f47a8b588d60c8a4ed478/attempts/list-decoding-zero-error-capacity/2026-12-07-claude-opus-5-5-t10-31-orbit-search.md), credited to Claude Opus 5.5. Its CC BY 4.0 list of base-3 integers was converted into strings ordered least-significant digit first. This package replays the construction by checking all 4,495 triples. Negation symmetry was used for the source construction, but it is not a rule for entries.

[Kurz](https://arxiv.org/abs/2310.13563v1) proves that 27 words are optimal at length nine. For any length-ten code with at least 41 words, choose a coordinate and keep the words with its two most common symbols. This retains at least 28 words. Since that coordinate separates no triple among those words, remove it: all triples are still separated, and their words remain distinct (otherwise a triple containing a duplicated pair would not separate). That contradicts the length-nine maximum. The upper bound at length ten is thus 40.

## Witness

Submit a JSON object with a `words` list of distinct ten-character strings over `012`.

```sh
python3 -I -O papers/ternary-trifferent-code-n10/verify.py --self-test
python3 scripts/check_witness.py ternary-trifferent-code-n10 candidate.json
```
