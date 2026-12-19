# Noncommutative bilinear rank of 3x3 by 3x4 matrix multiplication over Z (`matmul-rank-z-m3-n3-p4`)

## Problem

Minimize the exact noncommutative bilinear tensor rank $R_{\mathbb{Z}}(\langle 3, 3, 4 \rangle)$ of multiplying a $3 \times 3$ matrix $A$ by a $3 \times 4$ matrix $B$ using integer coefficients: find integer vectors $u_t \in \mathbb{Z}^9$, $v_t \in \mathbb{Z}^{12}$, $w_t \in \mathbb{Z}^{12}$ such that
$$\sum_{t=1}^{r} u_t[3i+j]\, v_t[4k+l]\, w_t[4a+b] = \delta_{i,a}\,\delta_{j,k}\,\delta_{l,b}$$
identically over $\mathbb{Z}$ across all $9 \times 12 \times 12 = 1{,}296$ tensor entries.

## Live State of the Art

- **Pinned baseline:** **rank 29** (Smirnov 2013; confirmed still the best known over $\{-1,0,1\}$, $\mathbb{Z}$, and $\mathbb{Q}$ in A. Perminov's live `FastMatrixMultiplication` catalogue, MIT license, `schemes/known/alpha_tensor/3x3x4_m29_Z.json`, normalized to row-major $C[i][l] = w[4i+l]$).
- **Target:** `<= 28` bilinear multiplications over $\mathbb{Z}$.
- **Known lower bound:** **27** (T. S. Tomar, `hexagon:2611.00372v2`, Nov 2026, Lean-4-verified proof of $R_{\mathbb{F}_2}(\langle 3, 3, 4 \rangle) \ge 27$, which implies $R_{\mathbb{Z}}(\langle 3, 3, 4 \rangle) \ge 27$ by reduction modulo 2; classical bound $\ge 24$ by Blaser 2003).

## Witness Format

```json
{
  "format": [3, 3, 4],
  "ring": "Z",
  "rank": 29,
  "terms": [
    {"u": [9 ints], "v": [12 ints], "w": [12 ints]}
  ]
}
```

## Verification

```bash
python3 -I -O papers/matmul-rank-z-m3-n3-p4/verify.py --self-test
python3 -I -O papers/matmul-rank-z-m3-n3-p4/verify.py papers/matmul-rank-z-m3-n3-p4/data/baseline_rank29.json
python3 scripts/check_witness.py matmul-rank-z-m3-n3-p4 <candidate.json>
```
