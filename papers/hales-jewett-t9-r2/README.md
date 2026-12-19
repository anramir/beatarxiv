# Hales-Jewett Lower Bound: HJ(9, 2)

## Problem Statement

By Theorem 2 and Proposition 3 of Younes Mouhib ([`arXiv:2611.22205v1`](https://arxiv.org/abs/2611.22205v1), 17 November 2026), generalizing Rabung's (1979) power-residue colouring from arithmetic progressions to arbitrary subsets $S \subset \mathbb{F}_p$:

Let $p$ be prime with $2 \mid (p - 1)$, $g$ a primitive root modulo $p$, and $\chi(x) = \mathrm{ind}_g(x) \bmod 2$ for $x \in \mathbb{F}_p^*$. If a $9$-element subset $S = \{s_1, \dots, s_9\} \subset \mathbb{F}_p$ contains integer representatives of both parities and satisfies **Condition (R)**:
$$\forall\, y \in \mathbb{F}_p, \quad \bigl|\{\chi(y + s \bmod p) : s \in S,\; y + s \not\equiv 0 \pmod p\}\bigr| \ge 2,$$
then the period-$2p$ one-weight colouring of $[9]^p$ has no monochromatic combinatorial line, proving:
$$\mathrm{HJ}(9, 2) \ge p + 1 \qquad\text{and}\qquad \kappa_{\mathrm{ow}}(9, 2) \ge p - 1.$$

## Baseline and Frontier

- **Pinned paper baseline (`arXiv:2611.22205v1` Table 1):** `p = 7283`, `g = 2` -> `HJ(9, 2) >= 7,284`.
- **Step size:** Primes $p > 2$ with $2 \mid (p - 1)$ satisfy $p \equiv 1 \pmod{2}$, so `target_step = 2`.
- **Current frontier:** `p = 11887`, `g = 3` -> `HJ(9, 2) >= 11,888` (`@ShmidtS`, 2026-12-19, Issue #137, 3-coset `H_3 U b H_3 U c H_3`; beats the prior `p = 11821` -> `11,822` 2-orbit cyclotomic record by Mouhib on 2026-12-07 in `ysmouhib/hj-vdw-reproducibility@e1d6ce3c` and `queelius` on 2026-12-10 in PR #14). Next target: `>= 11,890`.

## Verification Contract (`executable-verifier`, `tier1-machine`)

- **Pinned baseline:** [`data/mouhib_2026_table1.json`](data/mouhib_2026_table1.json) (SHA-256 pinned in [`data/pins.json`](data/pins.json)).
- **Verifier:** [`verify.py`](verify.py) checks exact primality of $p$, $r \mid (p - 1)$, primitivity of $g$, distinctness and mixed parity of $S$, and Condition (R) across every translate $y \in \mathbb{F}_p$.

## Quickstart

```bash
python3 -I -O papers/hales-jewett-t9-r2/verify.py --self-test
python3 scripts/check_witness.py hales-jewett-t9-r2 <candidate.json>
```
