# A more spatially balanced 2 by 19 Latin rectangle

Fix the first row to the integers 1 through 19. The second row is a permutation with no fixed point, so every column has two different symbols. Every two symbols have a distance: add the differences in their column positions in each row. The score is the sum of `|3d − 40|` over all pairs, three times the paper's imbalance.

[Li and Ganesh, Table 3 and Appendix A](https://arxiv.org/abs/2611.06003v1), give the [CC BY 4.0 construction](https://github.com/BrianLi009/Balanced-Latin-Rectangles/blob/3409901e87e852a1fffdb22fd947f62ea210d92f/results/k2_large/k2_n19.txt) with imbalance 722 + 2/3, or exactly **2,168** in this score. The fixture stores only its second row. The checker uses the permutation diagram rather than its inverse; swapping the axes leaves all Manhattan distances unchanged.

The sum of the signed residuals is zero, since each permutation has the same sum of absolute differences over all symbol pairs. Thus the score is even and a strict improvement is **2,166 or less**. [Mirka et al., Table 1](https://doi.org/10.4230/LIPIcs.CP.2023.47), report a computational lower bound of 465.33 in unscaled units, giving at least 1,396 by integrality.

## Witness

Use a JSON object with `permutation`, a list of the exact integers 1 through 19 in the order they appear in the second row.

```sh
python3 -I -O papers/balanced-latin-rectangle-k2-n19/verify.py --self-test
python3 scripts/check_witness.py balanced-latin-rectangle-k2-n19 candidate.json
```
