# Hales-Jewett Lower Bound: HJ(6, 4)

## Problem Statement

By Theorem 2 and Proposition 3 of Younes Mouhib ([`arXiv:2611.22205v1`](https://arxiv.org/abs/2611.22205v1), 17 November 2026), generalizing Rabung's (1979) power-residue colouring from arithmetic progressions to arbitrary subsets $S \subset \mathbb{F}_p$:

Let $p$ be prime with $4 \mid (p - 1)$, $g$ a primitive root modulo $p$, and $\chi(x) = \mathrm{ind}_g(x) \bmod 4$ for $x \in \mathbb{F}_p^*$. If a $6$-element subset $S = \{s_1, \dots, s_6\} \subset \mathbb{F}_p$ contains integer representatives of both parities and satisfies **Condition (R)**:
$$\forall\, y \in \mathbb{F}_p, \quad \bigl|\{\chi(y + s \bmod p) : s \in S,\; y + s \not\equiv 0 \pmod p\}\bigr| \ge 2,$$
then the period-$2p$ one-weight colouring of $[6]^p$ has no monochromatic combinatorial line, proving:
$$\mathrm{HJ}(6, 4) \ge p + 1 \qquad\text{and}\qquad \kappa_{\mathrm{ow}}(6, 4) \ge p - 1.$$

## Baseline and Frontier

- **Pinned paper baseline (`arXiv:2611.22205v1` Table 1):** `p = 31469`, `g = 2` -> `HJ(6, 4) >= 31,470`.
- **Step size:** Primes $p > 4$ with $4 \mid (p - 1)$ satisfy $p \equiv 1 \pmod{4}$, so `target_step = 4`.
- **Current frontier:** `p = 38833`, `g = 5` -> `HJ(6, 4) >= 38,834` (`@ShmidtS`, 2026-12-19, Issue #137, 3-coset `H_2 U b H_2 U c H_2`; beats the prior Generalized Rabung record `p = 36277` -> `36,278` by Mouhib on 2026-12-07 and `queelius` on 2026-12-10). Next target: `>= 38,838`. **Scope note:** This benchmark scores single-prime Generalized Rabung certificates (`p + 1`) only. Y. Mouhib's repository (`ysmouhib/hj-vdw-reproducibility`, commit `e1d6ce3c`) separately reports a non-Rabung polychromatic blow-up lower bound `HJ(6, 4) >= 253,512` (block `R6_503`), which is outside the Generalized Rabung certificate format verified here.

## Verification Contract (`executable-verifier`, `tier1-machine`)

- **Pinned baseline:** [`data/mouhib_2026_table1.json`](data/mouhib_2026_table1.json) (SHA-256 pinned in [`data/pins.json`](data/pins.json)).
- **Verifier:** [`verify.py`](verify.py) checks exact primality of $p$, $r \mid (p - 1)$, primitivity of $g$, distinctness and mixed parity of $S$, and Condition (R) across every translate $y \in \mathbb{F}_p$.

## Quickstart

```bash
python3 -I -O papers/hales-jewett-t6-r4/verify.py --self-test
python3 scripts/check_witness.py hales-jewett-t6-r4 <candidate.json>
```
