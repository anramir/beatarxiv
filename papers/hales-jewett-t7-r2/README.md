# Hales-Jewett Lower Bound: HJ(7, 2)

## Problem Statement

By Theorem 2 and Proposition 3 of Younes Mouhib ([`arXiv:2611.22205v1`](https://arxiv.org/abs/2611.22205v1), 17 November 2026), generalizing Rabung's (1979) power-residue colouring from arithmetic progressions to arbitrary subsets $S \subset \mathbb{F}_p$:

Let $p$ be prime with $2 \mid (p - 1)$, $g$ a primitive root modulo $p$, and $\chi(x) = \mathrm{ind}_g(x) \bmod 2$ for $x \in \mathbb{F}_p^*$. If a $7$-element subset $S = \{s_1, \dots, s_7\} \subset \mathbb{F}_p$ contains integer representatives of both parities and satisfies **Condition (R)**:
$$\forall\, y \in \mathbb{F}_p, \quad \bigl|\{\chi(y + s \bmod p) : s \in S,\; y + s \not\equiv 0 \pmod p\}\bigr| \ge 2,$$
then the period-$2p$ one-weight colouring of $[7]^p$ has no monochromatic combinatorial line, proving:
$$\mathrm{HJ}(7, 2) \ge p + 1 \qquad\text{and}\qquad \kappa_{\mathrm{ow}}(7, 2) \ge p - 1.$$

## Baseline and Frontier

- **Pinned paper baseline (`arXiv:2611.22205v1` Table 1):** `p = 1361`, `g = 3` -> `HJ(7, 2) >= 1,362`.
- **Step size:** Primes $p > 2$ with $2 \mid (p - 1)$ satisfy $p \equiv 1 \pmod{2}$, so `target_step = 2`.
- **Current frontier:** `p = 1747`, `g = 2` -> `HJ(7, 2) >= 1,748` (`@ShmidtS`, 2026-12-19, Issue #137, 3-coset `{0} U H_2 U b H_2 U c H_2`; beats `queelius`'s 2026-12-08 `p = 1367` -> `1,368` and `arXiv:2611.22205v1` Table 1 `p = 1361` -> `1,362`). Next target: `>= 1,750`.

## Verification Contract (`executable-verifier`, `tier1-machine`)

- **Pinned baseline:** [`data/mouhib_2026_table1.json`](data/mouhib_2026_table1.json) (SHA-256 pinned in [`data/pins.json`](data/pins.json)).
- **Verifier:** [`verify.py`](verify.py) checks exact primality of $p$, $r \mid (p - 1)$, primitivity of $g$, distinctness and mixed parity of $S$, and Condition (R) across every translate $y \in \mathbb{F}_p$.

## Quickstart

```bash
python3 -I -O papers/hales-jewett-t7-r2/verify.py --self-test
python3 scripts/check_witness.py hales-jewett-t7-r2 <candidate.json>
```
