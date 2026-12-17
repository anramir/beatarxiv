# BeatArXiv scout ledger

Built 2026-12-17 by tools/merge.py from raw/*.jsonl. Full records (sources, checker plans, provenance logs) are in ledger.jsonl.

Counts: vetted 229, already-on-board 4, lead 190, rejected 101, witness_in_hand 178

Attractiveness 5 = small gap, cheap exact check, compute likely helps. "Best" is the best value known anywhere (table or later paper), which can be better than the arXiv paper's value; the target is to beat "Best".

## Vetted (229)

| A | Problem | Dir | arXiv (where) | Paper | Best (source) | Other side | Target | Witness |
|---|---|---|---|---|---|---|---|---|
| 5 | superpermutation-n8 | min |  Superpermutation Almanac word W-0078 (n… | 46173 | 46173 (Superpermutation Almanac front page and…) | 46134 | 46172 | in hand: witnesses/superpermutation-n8/46173-the… |
| 5 | superpermutation-n7 | min |  Superpermutation Almanac W-0021; Superp… | 5905 | 5905 (Superpermutation Almanac front page and…) | 5899 | 5904 | not in hand: 5,905 words: attachments 5905_7_so… |
| 5 | jobshop-makespan-instancetai10010006 | min | 2611.17682 Table 5 (agent solver best, 16 cores) a… | 524812 | 523503 (https://github.com/ScheduleOpt/benchmar…) | 522907 | 523502 | in hand: witnesses/jobshop-makespan-instancetai_… |
| 5 | fjsp-makespan-instancedpp05a | min | 2504.16106 Table 9 (solution), Table 6 and Table 1… | 2199 | 2199 (https://github.com/ScheduleOpt/benchmar…) | 2195 | 2198 | in hand: witnesses/fjsp-makespan-instancedpp05a/… |
| 5 | fjsp-makespan-instancedpp06a | min | 2504.16106 Table 8 (solution), Table 6 and Table 1… | 2169 | 2169 (https://github.com/ScheduleOpt/benchmar…) | 2164 | 2168 | in hand: witnesses/fjsp-makespan-instancedpp06a/… |
| 5 | fjsp-makespan-instancebehnke57 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 386 | 386 (this paper (schedule re-checked here). …) | 385 | 385 | in hand: witnesses/fjsp-makespan-instancebehnke5… |
| 5 | fjsp-makespan-instancebehnke58 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 394 | 394 (this paper (schedule re-checked here). …) | 392 | 393 | in hand: witnesses/fjsp-makespan-instancebehnke5… |
| 5 | fjsp-makespan-instancebehnke59 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 394 | 394 (this paper (schedule re-checked here). …) | 392 | 393 | in hand: witnesses/fjsp-makespan-instancebehnke5… |
| 5 | fjsp-makespan-instancebehnke39 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 387 | 387 (this paper (schedule re-checked here). …) | 384 | 386 | in hand: witnesses/fjsp-makespan-instancebehnke3… |
| 5 | fjsp-makespan-instancebehnke35 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 213 | 213 (this paper (schedule re-checked here). …) | 211 | 212 | in hand: witnesses/fjsp-makespan-instancebehnke3… |
| 5 | constant-weight-code-n36-d4-w5-q2 | max | 2611.24958 Table 1, row (36,4,5) (Section 1) | 11207 | 11247 (https://aeb.win.tue.nl/codes/Andw.html …) | 11397 | 11248 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 5 | constant-weight-code-n60-d4-w5-q2 | max | 2611.24958 Table 1, row (60,4,5) (Section 1) | 94105 | 94105 (https://aeb.win.tue.nl/codes/Andw.html …) | 95748 | 94106 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 5 | covering-code-q8-n4-r2 | min | 2608.19872 Section 5.4 (open problem; would give K… | 23 | 23 (Keri 6-21 table, accessed 2026-12-10) | 22 | 22 | not in hand: not given in paper (upper-bound co… |
| 5 | constant-weight-code-n29-d6-w5-q2 | max | 2611.24958 Table 1, row (29,6,5) (Section 1) | 333 | 336 (https://aeb.win.tue.nl/codes/Andw.html …) | 364 | 337 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 5 | sum-distinct-set-n12 | min |  OEIS A276661 comments section | 1157 | 1157 (Ven Popov, OEIS comment 2025-11-27 (edi…) | 924 | 1156 | in hand: witnesses/sum-distinct-n12/oeis_a276661… |
| 5 | sum-distinct-set-n14 | min |  OEIS A276661 comment by Zachary Sharp (… | 4403 | 4403 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 3432 | 4402 | in hand: witnesses/sum-distinct-n14/sharp_2026_n… |
| 5 | sum-distinct-set-n13 | min |  OEIS A276661 comments section | 2249 | 2249 (Ven Popov, OEIS comment 2025-11-27 (edi…) | 1716 | 2248 | in hand: witnesses/sum-distinct-n13/oeis_a276661… |
| 5 | kendall-permutation-code-n7-d11 | max | 2406.06029 Theorem IV.6 (8 <= P(7,11) <= 10); lowe… | 8 | 8 (no larger code found in searches (2026-…) | 10 | 9 | in hand: witnesses/kendall-permutation-code-n7-d… |
| 5 | primes-in-arithmetic-progression-measuremin-… | min |  https://www.pzktupel.de/PAP/aprecords.p… | 696112717486210091 | 696112717486210091 ((1006686614 + 81292139*n)*23# + 3169573…) | 12783396861134173 | 69611271748… | in hand: witnesses/prime-ap-min-end-k27/gahan_20… |
| 5 | hypergraph-ramsey-s4-t5-uniformity3 | max | 2611.25143 Theorem 1, Table 1; colouring C_37 (Pro… | 38 | 38 (this paper; no later value found 2026-1…) |  | 39 | in hand: witnesses/hypergraph-ramsey-s4-t5-unifo… |
| 5 | labs-energy-n92 | min | 2504.00987 Table II, N=92 (two sequences EE01C0E77… | 490 | 490 (this paper; none better found 2026-12-10) | none nontrivial (… | 489 | in hand: witnesses/labs-energy-n92/table2_n92.txt |
| 5 | labs-energy-n98 | min | 2504.00987 Table II, N=98 (E=529, MF 9.08); hex 99… | 529 | 529 (this paper; no later improvement found …) | none nontrivial: … | 528 | in hand: witnesses/labs-energy-n98/table2_n98.txt |
| 5 | periodic-golay-pair-existence-v106 | min | 2408.15611 abstract; Section on open lengths | smallest undecided … | 106 still undecided… (Kumar repo NOVELTY.md (searched Lumsden…) | none (existence) |  | not in hand: n/a (target) |
| 5 | skew-hadamard-matrix-existence-order356 | min | 2610.27175 Table 3 (smallest open orders for relat… | 356 smallest open s… | still open on 2026-… (github.com/vatskishan03/Hadamard skew/ …) | none (skew-Hadama… |  | not in hand: n/a (target) |
| 5 | snake-in-the-box-n9 | max | 2607.15270 Table 1 | 191 | 191 (2607.15270v3 Table 1) |  | 192 | in hand: witnesses/snake-in-the-box-n9/snake_n9_… |
| 4 | rectilinear-crossing-number-n28 | min | 1102.5065 Table 1 (lower bounds cre(n)) | lower bound 7233 (T… | 7234 (Aichholzer table value; matched (not be…) | 7233 | 7233 | in hand: witnesses/rectilinear-crossing-number-n… |
| 4 | rectilinear-crossing-number-n29 | min | 1102.5065 Table 1 (lower bounds cre(n)) | lower bound 8421 (T… | 8423 (Aichholzer table value; matched (not be…) | 8421 | 8422 | in hand: witnesses/rectilinear-crossing-number-n… |
| 4 | superpermutation-n10 | min |  Superpermutation Almanac W-0287; github… | 4034854 | 4034854 (Almanac front page read 2026-12-10: n=1…) | 4033380 | 4034853 | in hand: witnesses/superpermutation-n10/superper… |
| 4 | jobshop-makespan-instancetai100100010 | min | 2611.17682 Table 5 (agent solver best, 16 cores) a… | 526000 | 524358 (https://github.com/ScheduleOpt/benchmar…) | 521766 | 524357 | in hand: witnesses/jobshop-makespan-instancetai_… |
| 4 | jobshop-makespan-instancetai10010007 | min | 2611.17682 Table 5 (agent solver best, 16 cores) a… | 527000 | 525283 (https://github.com/ScheduleOpt/benchmar…) | 522537 | 525282 | in hand: witnesses/jobshop-makespan-instancetai_… |
| 4 | jobshop-makespan-instancetai10010001 | min | 2611.17682 Table 5 (agent solver best, 16 cores) a… | 525515 | 525389 (https://github.com/ScheduleOpt/benchmar…) | 522298 | 525388 | in hand: witnesses/jobshop-makespan-instancetai_… |
| 4 | jobshop-makespan-instancetai10010005 | min | 2611.17682 Table 5 (agent solver best, 16 cores) a… | 525865 | 523876 (https://github.com/ScheduleOpt/benchmar…) | 517728 | 523875 | in hand: witnesses/jobshop-makespan-instancetai_… |
| 4 | fjsp-makespan-instancebehnke36 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 386 | 386 (this paper (schedule re-checked here). …) | 381 | 385 | in hand: witnesses/fjsp-makespan-instancebehnke3… |
| 4 | unit-distances-n22 | max | 2412.11914 Theorem 1(b) table (Section 1) | 60 <= u(22) <= 61 | 60 (Engel et al. arXiv 2406.15317v3 Table 2…) | 61 | 61 | in hand: witnesses/unit-distances-n22/udg22_60_m… |
| 4 | fjsp-makespan-instancebehnke13 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 227 | 227 (this paper (schedule re-checked here). …) | 223 | 226 | in hand: witnesses/fjsp-makespan-instancebehnke1… |
| 4 | constant-weight-code-n55-d4-w5-q2 | max | 2611.24958 Table 1, row (55,4,5) (Section 1) | 66144 | 66596 (https://aeb.win.tue.nl/codes/Andw.html …) | 68013 | 66597 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 4 | constant-weight-code-n62-d4-w5-q2 | max | 2611.24958 Table 1, row (62,4,5) (Section 1) | 107360 | 107360 (https://aeb.win.tue.nl/codes/Andw.html …) | 109678 | 107361 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 4 | constant-weight-code-n54-d4-w5-q2 | max | 2611.24958 Table 1, row (54,4,5) (Section 1) | 60632 | 60632 (https://aeb.win.tue.nl/codes/Andw.html …) | 61959 | 60633 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 4 | fjsp-makespan-instancebehnke16 | min | 2611.17682 Table 1, Table 3, Sec. 6.1.2 (behnke16 … | 404 | 404 (this paper (schedule re-checked here). …) | 392 | 403 | in hand: witnesses/fjsp-makespan-instancebehnke1… |
| 4 | fjsp-makespan-instancebehnke14 | min | 2611.17682 mode C campaign (Sec. 4.3/6.2, Table 10… | 228 | 228 (this paper (schedule re-checked here). …) | 221 | 227 | in hand: witnesses/fjsp-makespan-instancebehnke1… |
| 4 | constant-weight-code-n44-d4-w5-q2 | max | 2611.24958 Table 1, row (44,4,5) (Section 1) | 25585 | 25585 (https://aeb.win.tue.nl/codes/Andw.html …) | 26488 | 25586 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 4 | constant-weight-code-n20-d4-w5-q2 | max | 2611.24958 Table 1, row (20,4,5) (Section 1) | 876 | 876 (https://aeb.win.tue.nl/codes/Andw.html …) | 912 | 877 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 4 | constant-weight-code-n29-d4-w5-q2 | max | 2611.24958 Table 1, row (29,4,5) (Section 1) | 4491 | 4539 (https://aeb.win.tue.nl/codes/Andw.html …) | 4750 | 4540 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 4 | poly-mult-rank-n6-fieldf2 | min | 2603.07280 Table 4: P6 over F2, LB 15 -> 16 (new),… | 16 | 17 (Montgomery 2005 (via Cenk-Ozbudak 2011 …) | 16 | 16 | not in hand: Montgomery 2005 formulas (IEEE TC,… |
| 4 | linear-code-min-distance-q8-n85-k6 | max | 2611.14433 Theorem 1 / Table 1, Section 3.7 | 67 | 67 (this paper; codetables.de still shows 6…) | 71 | 68 | in hand: witnesses/linear-code-min-distance-q8-n… |
| 4 | difference-triangle-set-n7-k5 | min | 2502.19517 Table I row (7,5); Appendix A | 112 | 112 (this paper; no later improvement found) | 105 | 111 | in hand: witnesses/difference-triangle-set-n7-k5… |
| 4 | binary-code-n20-d4 | max | 2610.23626 Table 1; coset structure Table 2 | 24576 | 24576 (https://aeb.win.tue.nl/codes/binary-1.h…) | 26168 | 24577 | not in hand: Zenodo doi:10.5281/zenodo.21633500… |
| 4 | binary-code-n17-d4 | max | 2610.23626 Table 1; coset structure Table 2 | 3072 | 3072 (https://aeb.win.tue.nl/codes/binary-1.h…) | 3276 | 3073 | not in hand: Zenodo doi:10.5281/zenodo.21633500… |
| 4 | linear-code-min-distance-q2-n78-k24 | max | 2412.15551 Table 3 (group-code construction; see T… | 24 | 24 (this paper (claimed); codetables.de sti…) | 26 | 25 | in hand: witnesses/linear-code-min-distance-q2-n… |
| 4 | linear-code-min-distance-q9-n44-k7 | max | 2611.14433 Theorem 1 / Table 1, Section 3.5 | 31 | 31 (this paper; codetables.de still shows 3…) | 34 | 32 | in hand: witnesses/linear-code-min-distance-q9-n… |
| 4 | linear-covering-code-length-q2-codim10-r2 | min | 2608.27494 main result / abstract; columns in Tabl… | 50 | 50 (2608.27494 (search 2026-12-10 found not…) | 45 | 49 | in hand: witnesses/linear-covering-code-length-q… |
| 4 | difference-triangle-set-n5-k6 | min | 2502.19517 Table I row (k=6, n=5); DTS in Appendix… | 118 | 118 (2502.19517v2 (no later improvement foun…) | 105 | 117 | in hand: witnesses/difference-triangle-set-n5-k6… |
| 4 | constant-weight-code-n28-d8-w6-q2 | max | 2608.13906 Table 1, n=28 (d,w)=(8,6): 131 -> 132 | 132 | 132 (https://aeb.win.tue.nl/codes/Andw.html …) | 149 | 133 | in hand: witnesses/constant-weight-code-n28-d8-w… |
| 4 | difference-triangle-set-n4-k7 | min | 2502.19517 Table I row (k=7, n=4); DTS in Appendix… | 134 | 134 (2502.19517v2 (no later improvement foun…) | 112 | 133 | in hand: witnesses/difference-triangle-set-n4-k7… |
| 4 | covering-code-q8-n6-r4 | min | 2608.19872 Table 1 (Section 3), row K_8(6,4) | 19 | 19 (this paper (Keri tables not updated sin…) | 15 | 18 | in hand: witnesses/covering-code-q8-n6-r4/K8_6_4… |
| 4 | sum-distinct-set-n11 | min |  OEIS A276661 comments section | 594 | 594 (Michael S. Branicky, OEIS comment 2026-…) | 462 | 593 | in hand: witnesses/sum-distinct-n11/oeis_a276661… |
| 4 | sum-distinct-set-n16 | min |  OEIS A276661 comment by Zachary Sharp (… | 16946 | 16946 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 12870 | 16945 | in hand: witnesses/sum-distinct-n16/sharp_2026_n… |
| 4 | cage-k4-g10 | min | 2511.07247 Table 2 (Sec. 4), row k=4 g=10 (v3, 202… | 320 | 320 (this paper (v3 30 Nov 2026); no later i…) | 243 | 319 | in hand: witnesses/cage-k4-g10/n320_k4_g10.g6 |
| 4 | sum-distinct-set-n15 | min |  OEIS A276661 comment by Zachary Sharp (… | 8635 | 8635 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 6435 | 8634 | in hand: witnesses/sum-distinct-n15/sharp_2026_n… |
| 4 | sum-distinct-set-n18 | min |  OEIS A276661 comment by Zachary Sharp (… | 65412 | 65412 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 48620 | 65411 | in hand: witnesses/sum-distinct-n18/sharp_2026_n… |
| 4 | sum-distinct-set-n17 | min |  OEIS A276661 comment by Zachary Sharp (… | 33280 | 33280 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 24310 | 33279 | in hand: witnesses/sum-distinct-n17/sharp_2026_n… |
| 4 | sum-distinct-set-n20 | min |  OEIS A276661 comment by Zachary Sharp (… | 256715 | 256715 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 184756 | 256714 | in hand: witnesses/sum-distinct-n20/sharp_2026_n… |
| 4 | sorting-network-depth-n29to32 | min | 2511.04107 Table 1, rows n=29..32 (upper bound 14,… | 14 | 14 (Dobbelaere extended list accessed 2026-…) | 10 | 13 | in hand: witnesses/sorting-network-depth-n29to32… |
| 4 | sum-distinct-set-n19 | min |  OEIS A276661 comment by Zachary Sharp (… | 129517 | 129517 (Zachary Sharp, OEIS A276661, Oct 20 202…) | 92378 | 129516 | in hand: witnesses/sum-distinct-n19/sharp_2026_n… |
| 4 | sidon-set-f2-t15 | max | 2411.12911 Theorem 4.1 (quadratic APN F_2^8 -> F_2… | 192 | 192 (codetables.de read 2026-12-10: [192,176…) | 254 | 193 | not in hand: constructive given one of the four… |
| 4 | covering-sequence-q2-n10-r1 | min | 2502.08424 Table I, row n=10, R=1 (upper bound fro… | 175 | 175 (2502.08424 v2 Table I; no later improve…) | 107 | 174 | in hand: witnesses/covering-sequence-q2-n10-r1/c… |
| 4 | cage-k4-g9 | min | 2511.07247 Table 2, row k=4 g=9 (2 graphs) | 270 | 270 (this paper; none better found 2026-12-10) | 162 | 269 | not in hand: GitHub repo / House of Graphs (not… |
| 4 | binary-code-n26-d12 | max | 2610.11609 Proposition 3.1 and Table 1 (Section 3)… | 65 | 65 (https://aeb.win.tue.nl/codes/binary-1.h…) | 96 | 66 | not in hand: 65 codewords printed as decimal in… |
| 4 | min-chromatic-girth-chromatic4-girth6 | min | 2608.23652 Theorem 1 (upper bound 64, graph G64 of… | 64 | 64 (arXiv:2608.23652v1 (PDF read via WebFet…) | 29 | 63 | in hand: witnesses/min-chromatic-girth-k4-g6/ram… |
| 4 | covering-code-q6-n8-r4 | min | 2608.19872 Table 1 (Section 3), row K_6(8,4) | 166 | 166 (this paper (Keri tables not updated sin…) | 46 | 165 | in hand: witnesses/covering-code-q6-n8-r4/K6_8_4… |
| 4 | covering-code-q8-n10-r6 | min | 2608.19872 Table 1 (Section 3), row K_8(10,6) | 324 | 324 (this paper (Keri tables not updated sin…) | 58 | 323 | in hand: covering-code-q8-n10-r6/K8_10_6_M324.txt |
| 4 | ramsey-s6-t8 | max | 2610.12122 Theorem 1 (Section 1); witness = colour… | 135 | 135 (This paper (no later improvement found …) | 423 | 136 | in hand: witnesses/ramsey-s6-t8/n134-gpt-6.1-sol… |
| 4 | mols-n22 | max | 2611.16299 Table 1 / Theorem 2.1, row n=22; constr… | 4 | 4 (2611.16299 (no later improvement found …) | 21 | 5 | in hand: witnesses/mols-n22/mols_022_04.txt.gz |
| 4 | weak-schur-k5 | max | 2611.22032 arXiv 2611.22032v1 Section 6 'The 207 c… | 207 | 207 (F. Rowley, comment in OEIS A072842, 202…) | 1630 | 208 | in hand: witnesses/weak-schur-k5/weak-schur-5-lo… |
| 4 | cap-set-n9 | max | 2611.19543 Theorem 1; Table 1 row d=9; eq. (2) ref… | 1104 | 1104 (this paper (Nov 2026); no later value f…) |  | 1105 | in hand: witnesses/cap-set-n9/cap1104.csv |
| 4 | difference-basis-constant | min | 2511.02864 Problem 6.7 (Sec. 6.3 'Difference bases… | 129600/49109 = 2.63… | 129600/49109 = 2.63… (EinsteinArena difference-bases leaderbo…) | 2.4344 (Leech-Red… |  | in hand: witnesses/difference-basis-constant/alp… |
| 4 | hadamard-matrix-existence-order2676 | min | 2610.27175 Section 4, Table 5 (orders up to 10,000… | open orders <4000 p… | smallest open order… (teorth.github.io/optimizationproblems/c…) | none (Hadamard co… |  | not in hand: n/a (target is a new matrix). Clai… |
| 4 | hypergraph-ramsey-s4-t6-uniformity3 | max | 2611.25143 Theorem 1, Table 1; colouring C_70 (Pro… | 71 | 71 (this paper) |  | 72 | in hand: witnesses/hypergraph-ramsey-s4-t6-unifo… |
| 4 | hypergraph-ramsey-s5-t5-uniformity3 | max | 2611.25143 Theorem 1, Table 1; colouring C_98 (Pro… | 99 | 99 (this paper) |  | 100 | not in hand: arXiv ancillary files (anc/): colo… |
| 4 | hypergraph-ramsey-s5-t6-uniformity4 | max | 2611.25143 Theorem 2, Table 1; colouring F_200 on … | 201 | 201 (this paper) |  | 202 | in hand: witnesses/hypergraph-ramsey-s5-t6-unifo… |
| 4 | matmul-additive-complexity-n3-m3-p3-rank23-b… | min | 2610.27451 Appendix A (13 A-side + 14 B-side + 28 … | 55 | 55 (2607.28676 and 2610.27451 (both 55); We…) |  | 54 | in hand: witnesses/matmul-additive-complexity-n3… |
| 4 | matmul-rank-n2-m4-p5-ringz | min | 2506.13131 AlphaEvolve Table 2 (Sec 3.1): <2,4,5> … | 32 | 32 (Perminov FastMatrixMultiplication docs/…) |  | 31 | not in hand: Perminov repo (MIT) has Q rank-32 … |
| 4 | matmul-rank-n4-m4-p5-ringz | min | 2506.13131 AlphaEvolve Table 2 (Sec 3.1): <4,4,5> … | 61 | 61 (fmm.univ-lille.fr catalogue (accessed 2…) |  | 60 | in hand: witnesses/matmul-rank-n4-m4-p5-ringz/al… |
| 4 | matmul-rank-n4-m4-p8-ringq | min | 2606.02480 not in arXiv 2606.02480 tables (paper p… | 95 | 95 (repo results.md: 96 (Q) -> 95 (Q), CHAN…) |  | 94 | in hand: matmul-rank-n4-m4-p8-ringq/4x4x8_m95_Q.… |
| 4 | primes-in-arithmetic-progression-measureleng… | max |  https://www.pzktupel.de/PAP/aprecords.p… | 27 | 27 (first AP-27: (1006686614 + 81292139*n)*…) |  | 28 | in hand: witnesses/prime-ap-length/presler_2026_… |
| 4 | snake-in-the-box-n10 | max | 2607.15270 Table 1 | 379 | 379 (2607.15270v3 Table 1) |  | 380 | in hand: witnesses/snake-in-the-box-n10/snake_n1… |
| 4 | snake-in-the-box-n11 | max | 2607.15270 Table 1 | 746 | 750 (minortriad.com/snake live table (Ace), …) |  | 751 | in hand: witnesses/snake-in-the-box-n11/snake_n1… |
| 4 | snake-in-the-box-n12 | max | 2607.15270 Table 1 | 1476 | 1480 (minortriad.com/snake live table (Ace), …) |  | 1481 | in hand: witnesses/snake-in-the-box-n12/snake_n1… |
| 4 | snake-in-the-box-n13 | max | 2607.15270 Table 1 | 2924 | 2946 (minortriad.com/snake live table (Ace), …) |  | 2947 | in hand: witnesses/snake-in-the-box-n13/snake_n1… |
| 4 | structured-matmul-rank-structurekk-n5 | min | 2511.10786 Table 3 row kk n=5: nnz 80, F2 45 (bold… | 48 | 45 (machina-mundi v1.8.0 (GitHub, not arXiv…) |  | 44 | in hand: witnesses/structured-matmul-rank-struct… |
| 4 | structured-matmul-rank-structuresw-n5 | min | 2511.10786 Table 3 row sw n=5: nnz 125, F2 59 (bol… | 64 | 60 (machina-mundi (GitHub): sw5 <= 60 over …) |  | 59 | in hand: witnesses/structured-matmul-rank-struct… |
| 4 | structured-matmul-rank-structurewt-n5 | min | 2511.10786 Table 3 row wt n=5: nnz 75, F2 39, F3 4… | 44 | 41 (machina-mundi (GitHub): wt5 <= 41 with …) |  | 40 | in hand: witnesses/structured-matmul-rank-struct… |
| 4 | structured-matmul-rank-structureww-n5 | min | 2511.10786 Table 3 row ww n=5: nnz 125, F2 59, F3 … | 68 | 66 (machina-mundi (GitHub): ww5 <= 66 over …) |  | 65 | in hand: witnesses/structured-matmul-rank-struct… |
| 4 | symmetric-conference-matrix-existence-order1… | min | 2610.27175 Table 3 and its footnote | smallest open order… | 118 now public: git… (Kumar repo commit d885022 (Apache-2.0),…) | none known (exist… |  | not in hand: for the closed case 118: matrix fi… |
| 3 | rectilinear-crossing-number-n32 | min | 1102.5065 Table 1 (lower bounds cre(n)) | lower bound 12830 (… | 12835 (github rhyschappell/rcn-records (2026-0…) | 12830 | 12834 | in hand: witnesses/rectilinear-crossing-number-n… |
| 3 | rectilinear-crossing-number-n34 | min | 1102.5065 Table 1 (lower bounds cre(n)) | lower bound 16613 (… | 16619 (github rhyschappell/rcn-records (2026-0…) | 16613 | 16618 | in hand: witnesses/rectilinear-crossing-number-n… |
| 3 | rectilinear-crossing-number-n31 | min | 1102.5065 Table 1 (lower bounds cre(n)) | lower bound 11207 (… | 11213 (Aichholzer table value; matched (not be…) | 11207 | 11212 | in hand: witnesses/rectilinear-crossing-number-n… |
| 3 | rectilinear-crossing-number-n33 | min | 2601.09689 Section 1 + Figure 3 (11-point seed, 3-… | 14626 <= cr(K_33) <… | 14634 (Aichholzer table value; matched (not be…) | 14626 | 14633 | in hand: witnesses/rectilinear-crossing-number-n… |
| 3 | unit-distances-n23 | max | 2412.11914 Theorem 1(b) table (Section 1) | 64 <= u(23) <= 66 | 64 (Engel et al. arXiv 2406.15317v3 Table 2…) | 66 | 65 | in hand: witnesses/unit-distances-n23/udg23_64_m… |
| 3 | constant-weight-code-n27-d8-w5-q2 | max |   |  | 31 (Brouwer Andw.html cell '31 ACL-32' (ACL…) | 32 | 32 | not in hand: Brouwer code file(s) a27.8.5.31 (2… |
| 3 | matmul-rank-n2-m3-p6..8rowsm678-ringany | min | 2609.22054 Theorem 1 (Sec 1, proof Sec 3); Corolla… | 29 | 30 (<2,3,6> 30, <2,3,7> 35, <2,3,8> 40 in P…) | 29 | 29 | in hand: ['other-mm-32m-gap1/2x3x6_tensor.mpl', … |
| 3 | constant-weight-code-n55-d6-w5-q2 | max |   |  | 2431 (Brouwer Andw.html cell '2431 Can-2519' …) | 2519 | 2432 | not in hand: Brouwer code file(s) a55.6.5.2431H… |
| 3 | constant-weight-code-n38-d4-w5-q2 | max | 2611.24958 Table 1, row (38,4,5) (Section 1) | 13737 | 13737 (https://aeb.win.tue.nl/codes/Andw.html …) | 14341 | 13738 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 3 | constant-weight-code-n39-d4-w5-q2 | max | 2611.24958 Table 1, row (39,4,5) (Section 1) | 15618 | 15618 (https://aeb.win.tue.nl/codes/Andw.html …) | 16450 | 15619 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 3 | constant-weight-code-n34-d6-w5-q2 | max |   |  | 528 (Brouwer Andw.html cell '528 Can-557' (C…) | 557 | 529 | not in hand: Brouwer code file(s) a34.6.5.528H … |
| 3 | unit-distances-n24 | max | 2412.11914 Theorem 1(b) table (Section 1) | 68 <= u(24) <= 72 | 68 (Engel et al. arXiv 2406.15317v3 Table 2…) | 72 | 69 | in hand: witnesses/unit-distances-n24/udg24_68_m… |
| 3 | constant-weight-code-n27-d6-w5-q2 | max |   |  | 262 (Brouwer Andw.html cell '262 Bo-280' (Bo…) | 280 | 263 | not in hand: Brouwer code file(s) a27.6.5.262H … |
| 3 | constant-weight-code-n28-d6-w5-q2 | max |   |  | 282 (Brouwer Andw.html cell '282 Di-302' (Di…) | 302 | 283 | not in hand: Brouwer code file(s) a28.6.5.282H … |
| 3 | constant-weight-code-n25-d4-w6-q2 | max | 2611.24958 Table 1, row (25,4,6) (Section 1) | 7800 | 7800 (https://aeb.win.tue.nl/codes/Andw.html …) | 8379 | 7801 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 3 | linear-code-min-distance-q7-n88-k8 | max | 2611.14433 Theorem 1 / Table 1, Section 3.1 | 64 | 64 (this paper; codetables.de still shows 6…) | 69 | 65 | in hand: witnesses/linear-code-min-distance-q7-n… |
| 3 | ramsey-s3-t13 | max | 2603.09172 Abstract + results table (R(3,13): 60 -… | 61 | 61 (DS1 rev #18 lists 61..68 citing [NaRT]) | 68 | 62 | in hand: witnesses/ramsey-s3-t13/google-research… |
| 3 | linear-code-min-distance-q2-n172-k21 | max | 2609.37056 Table 2; Appendix A (m=85, index 2, Con… | 66 | 66 (this paper; codetables.de still lists 6…) | 74 | 67 | in hand: witnesses/linear-code-min-distance-q2-n… |
| 3 | linear-code-min-distance-q2-n189-k22 | max | 2609.37056 Table 2; Appendix A (m=63, index 3, no … | 72 | 72 (this paper; codetables.de still lists 7…) | 81 | 73 | in hand: witnesses/linear-code-min-distance-q2-n… |
| 3 | linear-code-min-distance-q2-n110-k21 | max | 2412.15551 Table 3 (group-code construction; see T… | 38 | 38 (this paper (claimed); codetables.de sti…) | 44 | 39 | in hand: witnesses/linear-code-min-distance-q2-n… |
| 3 | ramsey-s3-t18 | max | 2603.09172 results table (99 -> 100); witness on 9… | 100 | 101 (Rustem Galyavin, Zenodo doi:10.5281/zen…) | 120 | 102 | in hand: witnesses/ramsey-s3-t18/galyavin_R3_18_… |
| 3 | covering-code-q15-n6-r4 | min | 2608.19872 Table 1 (Section 3), row K_15(6,4) | 57 | 57 (this paper (Keri tables not updated sin…) | 46 | 56 | in hand: witnesses/covering-code-q15-n6-r4/K15_6… |
| 3 | kochen-specker-min-dim3 | min | 2611.35799 Theorem 2; Introduction (interval [24,3… | every KS set in R^3… | 31 (Conway-Kochen 31-vector set (via Peres …) | 25 | 30 | in hand: witnesses/kochen-specker-min-dim3/ks31_… |
| 3 | covering-code-q14-n6-r4 | min | 2608.19872 Table 1 (Section 3), row K_14(6,4) | 50 | 50 (this paper (Keri tables not updated sin…) | 40 | 49 | in hand: witnesses/covering-code-q14-n6-r4/K14_6… |
| 3 | covering-code-q13-n6-r4 | min | 2608.19872 Table 1 (Section 3), row K_13(6,4) | 45 | 45 (this paper (Keri tables not updated sin…) | 35 | 44 | in hand: witnesses/covering-code-q13-n6-r4/K13_6… |
| 3 | covering-code-q12-n6-r4 | min | 2608.19872 Table 1 (Section 3), row K_12(6,4) | 39 | 39 (this paper (Keri tables not updated sin…) | 30 | 38 | in hand: witnesses/covering-code-q12-n6-r4/K12_6… |
| 3 | sorting-network-depth-n28 | min | 2511.04107 Theorem 1 (n=28, reflection-symmetric),… | 13 | 13 (Bert Dobbelaere, Smallest and fastest s…) | 10 | 12 | in hand: witnesses/sorting-network-depth-n28/n28… |
| 3 | constant-weight-code-n16-d4-w7-q2 | max | 2611.24958 Table 1, row (16,4,7) (Section 1) | 841 | 841 (https://aeb.win.tue.nl/codes/Andw.html …) | 1040 | 842 | not in hand: Paper: ancillary ORBIT_MANIFEST.cs… |
| 3 | sorting-network-size-n32 | min |  Dobbelaere, 'Smallest and fastest sorti… | 185 | 185 (Kautz-Pease-Green 1970 / Van Voorhis 19…) | 135 | 184 | in hand: witnesses/sorting-network-size-n32/Sort… |
| 3 | sorting-network-size-n30 | min |  Dobbelaere, 'Smallest and fastest sorti… | 172 | 172 (Kautz-Pease-Green 1970 / Van Voorhis 19…) | 125 | 171 | in hand: witnesses/sorting-network-size-n30/Sort… |
| 3 | sorting-network-size-n31 | min |  Dobbelaere, 'Smallest and fastest sorti… | 180 | 180 (Kautz-Pease-Green 1970 / Van Voorhis 19…) | 130 | 179 | in hand: witnesses/sorting-network-size-n31/Sort… |
| 3 | constant-weight-code-n25-d8-w7-q2 | max | 2603.00174 Table 1, row (25,8,7) | 255 | 255 (https://aeb.win.tue.nl/codes/Andw.html …) | 328 | 256 | in hand: witnesses/constant-weight-code-n25-d8-w… |
| 3 | cage-k4-g11 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 713 | 712 (L. Stubbe, House of Graphs cages meta-d…) | 487 | 711 | in hand: witnesses/cage-k4-g11/cage-4-11-upper-7… |
| 3 | covering-sequence-q2-n11-r1 | min | 2502.08424 Table I, row n=11, R=1 (upper bound fro… | 283 | 283 (2502.08424 v2 Table I; no later improve…) | 180 | 282 | not in hand: explicit sequence in Appendix B of… |
| 3 | constant-weight-code-n18-d6-w6-q2 | max | 2603.00174 Table 1, row (18,6,6) | 133 | 133 (https://aeb.win.tue.nl/codes/Andw.html …) | 183 | 134 | in hand: witnesses/constant-weight-code-n18-d6-w… |
| 3 | cage-k8-g7 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 774 | 755 (L. Stubbe, House of Graphs (stubbe-hog-…) | 459 | 754 | in hand: witnesses/cage-k8-g7/cage-8-7-upper-755… |
| 3 | constant-weight-code-n26-d8-w8-q2 | max | 2603.00174 Table 1, row (26,8,8) | 763 | 763 (https://aeb.win.tue.nl/codes/Andw.html …) | 1066 | 764 | in hand: witnesses/constant-weight-code-n26-d8-w… |
| 3 | cage-k6-g11 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 7783 | 7780 (S. Taghiyev, Zenodo doi:10.5281/zenodo.…) | 4689 | 7779 | in hand: witnesses/cage-k6-g11/cage-6-11-upper-7… |
| 3 | cage-k10-g7 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 1608 | 1560 (M. Millions, Zenodo record 24695543 (mi…) | 913 | 1559 | in hand: witnesses/cage-k10-g7/cage-10-7-upper-1… |
| 3 | matmul-rank-n4-m4-p4-ringq | min | 2506.13242 Section 3 eqs (25)-(72); LRP matrices A… | 48 | 48 (fmm.univ-lille.fr/4x4x4.html (copy 2026…) | 28 | 47 | in hand: witnesses/matmul-rank-n4-m4-p4-ringq/4x… |
| 3 | cage-k12-g7 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 2890 | 2823 (M. Millions, Zenodo record 24695543, re…) | 1599 | 2822 | in hand: witnesses/cage-k12-g7/cage-12-7-upper-2… |
| 3 | kissing-number-dim11 | max | 2606.10402 Table 1 (Sec. 2.2) and Sec. 3 Case Stud… | 604 | 604 (Henry Cohn kissing table https://cohn.m…) | 867 | 605 | not in hand: 604 configuration on EinsteinArena… |
| 3 | cage-k14-g7 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 4716 | 4612 (M. Millions, Zenodo record 24695543, re…) | 2565 | 4611 | in hand: witnesses/cage-k14-g7/cage-14-7-upper-4… |
| 3 | cage-k3-g16 | min | 2511.07247 Table 2, row k=3 g=16 (v3) | 936 | 936 (this paper; no later value found 2026-1…) | 512 | 935 | in hand: witnesses/cage-k3-g16/n936_k3_g16.g6 |
| 3 | matmul-rank-n5-m5-p5-ringany | min | 2502.04514 Section 5 (Results); also Intro and Sec… | 93 | 93 (fmm.univ-lille.fr catalogue (Sedoglavic…) | 48 | 92 | in hand: witnesses/matmul-rank-n5-m5-p5-ringany/… |
| 3 | cage-k5-g9 | min | 2511.07247 arXiv 2511.07247v3 Table 2 | 1056 | 1056 (this paper v3 (Exoo, Goedgebeur, Jooken…) | 430 | 1055 | in hand: witnesses/cage-k5-g9/cage-5-9-upper-105… |
| 3 | covering-sequence-q2-n12-r2 | min | 2502.08424 Table I, row n=12, R=2 (upper bound fro… | 161 | 159 (this scout run (2026-12-10): witnesses/…) | 62 | 158 | in hand: witnesses/covering-sequence-q2-n12-r2/c… |
| 3 | cage-k3-g17 | min | 2511.07247 Table 2, row k=3 g=17 | 2048 | 2048 (this paper; none better found 2026-12-10) | 768 | 2047 | in hand: witnesses/cage-k3-g17/n2048_k3_g17.g6 |
| 3 | covering-code-q8-n8-r5 | min | 2608.19872 Table 1 (Section 3), row K_8(8,5) | 79 | 79 (this paper (Keri tables not updated sin…) | 29 | 78 | in hand: witnesses/covering-code-q8-n8-r5/K8_8_5… |
| 3 | covering-sequence-q2-n11-r2 | min | 2502.08424 Table I, row n=11, R=2 (upper bound fro… | 111 | 111 (2502.08424 v2 Table I; no later improve…) | 38 | 110 | in hand: witnesses/covering-sequence-q2-n11-r2/c… |
| 3 | covering-code-q6-n7-r3 | min | 2608.19872 Table 1 (Section 3), row K_6(7,3) | 227 | 227 (this paper (Keri tables not updated sin…) | 70 | 226 | in hand: witnesses/covering-code-q6-n7-r3/K6_7_3… |
| 3 | sidon-set-f2-t17 | max | 2501.11184 Theorem 5.6 (n=9): size 2^{n-1} + 2 flo… | 279 | 279 (no larger value found: 2411.12911 v3 Ta…) | 510 | 280 | in hand: witnesses/sidon-set-f2-t17/sidon_F2_17_… |
| 3 | ramsey-s4-t13 | max | 2603.09172 results table (138 -> 139); witness on … | 139 | 139 (DS1 rev #18 lists it citing [NaRT]) | 256 | 140 | in hand: witnesses/ramsey-s4-t13/google-research… |
| 3 | covering-code-q10-n10-r6 | min | 2608.19872 Table 1 (Section 3), row K_10(10,6) | 802 | 802 (this paper (Keri tables not updated sin…) | 122 | 801 | in hand: covering-code-q10-n10-r6/K10_10_6_M802.… |
| 3 | kissing-number-dim19 | max | 2603.10425 abstract/main theorem; witness file in … | 11948 | 12460 (K. Li, Hexagon preprint hexagonmath.org…) | 24372 | 12461 | not in hand: 12460: hexagonmath.org source pack… |
| 3 | constant-weight-code-n32-d8-w8-q2 | max | 2611.03682 Table 3 (A(n,8,8) sizes); Table 2 (kiss… | 1713 | 1713 (https://aeb.win.tue.nl/codes/Andw.html …) | 3540 | 1714 | in hand: witnesses/constant-weight-code-n32-d8-w… |
| 3 | ramsey-s4-t14 | max | 2603.09172 results table (147 -> 148); witness on … | 148 | 148 (DS1 rev #18 lists it citing [NaRT]) | 307 | 149 | in hand: witnesses/ramsey-s4-t14/google-research… |
| 3 | ramsey-s4-t15 | max | 2603.09172 results table (158 -> 159); witness on … | 159 | 163 (google-research/google-research ramsey_…) | 364 | 164 | in hand: witnesses/ramsey-s4-t15/google-research… |
| 3 | binary-code-n25-d10 | max | 2610.11609 Proposition 3.1 and Table 1 | 196 | 196 (https://aeb.win.tue.nl/codes/binary-1.h…) | 466 | 197 | not in hand: inline in paper Section 4 (decimal… |
| 3 | constant-weight-code-n37-d8-w8-q2 | max | 2611.03682 Table 3 (A(n,8,8) sizes); Table 2 (kiss… | 2860 | 2860 (https://aeb.win.tue.nl/codes/Andw.html …) | 7492 | 2861 | in hand: witnesses/constant-weight-code-n37-d8-w… |
| 3 | mols-n45 | max | 2611.16299 Table 1 / Theorem 2.1, row n=45; constr… | 7 | 7 (2611.16299 (no later improvement found …) | 44 | 8 | in hand: witnesses/mols-n45/mols_045_07.txt.gz |
| 3 | mols-n60 | max | 2611.16299 Table 1 / Theorem 2.1, row n=60; constr… | 6 | 6 (2611.16299 (no later improvement found …) | 59 | 7 | in hand: witnesses/mols-n60/mols_060_06.txt.gz |
| 3 | mols-n90 | max | 2611.16299 Table 1 / Theorem 2.1, row n=90; constr… | 8 | 8 (2611.16299 (no later improvement found …) | 89 | 9 | in hand: witnesses/mols-n90/mols_090_08.txt.gz |
| 3 | mols-n74 | max | 2611.16299 Table 1 / Theorem 2.1, row n=74; constr… | 6 | 6 (2611.16299 (no later improvement found …) | 73 | 7 | in hand: witnesses/mols-n74/mols_074_06.txt.gz |
| 3 | ramsey-s8-t10 | max | 2610.12122 Theorem 1; two witness colourings of K_… | 345 | 345 (This paper; no later improvement found …) | 4402 | 346 | in hand: witnesses/ramsey-s8-t10/n344-gpt-6.1-so… |
| 3 | apn-permutation-existence-n8 | min | 2508.04644 ePrint 2026/2800 abstract ('long-standi… | open: no APN permut… | none in dimension 8… (ePrint 2026/2799, 2026/2800, 2026/3106 …) | none (non-existen… |  | not in hand: n/a (target) |
| 3 | barnard-steinerberger-C1c | max | 2511.02864 Problem 6.6 | no AlphaEvolve impr… | 0.410378195 (Sag202… (Tao repo constant 1c (accessed 2026-12-…) | 1/(2(1+theta0)) =… |  | in hand: witnesses/barnard-steinerberger-C1c/pwc… |
| 3 | cap-set-n11 | max | 2611.19543 Theorem 1; Table 1 row d=11; eq. (7) co… | 5744 | 5744 (this paper) |  | 5745 | in hand: witnesses/cap-set-n11/cap5744.csv |
| 3 | coil-in-the-box-n9 | max | 2607.15270 Table 2 | 192 | 192 (2607.15270v3 Table 2; matches minortria…) |  | 193 | not in hand: True |
| 3 | hypergraph-ramsey-s6-t6-uniformity4 | max | 2611.25143 Theorem 2, Table 1; colouring E_600 on … | 601 | 601 (this paper) |  | 602 | in hand: witnesses/hypergraph-ramsey-s6-t6-unifo… |
| 3 | hypergraph-ramsey-s6-t6-uniformity5 | max | 2611.25143 Theorem 3, Table 1; colouring H_83, aff… | 84 | 84 (this paper) |  | 85 | not in hand: arXiv ancillary files (anc/): colo… |
| 3 | labs-energy-n451 | min | 2607.09688 Table 3, L=451, F=8.0555 (recomputed E=… | 12625 | 12625 (this paper; no later paper found 2026-1…) | none nontrivial | 12624 | in hand: witnesses/labs-energy-n451/table3_L451.… |
| 3 | matmul-rank-n4-m7-p8-ringzt | min | 2606.02480 paper Table 2 | 161 | 161 (arXiv 2606.02480 v2 Table 2: 164 -> 161…) |  | 160 | in hand: matmul-rank-n4-m7-p8-ringzt/4x7x8_m161_… |
| 3 | matmul-rank-n6-m7-p7-ringzt | min |  repo results.md; not in 2606.02480 Tabl… | 212 | 212 (repo results.md: 215 (ZT) -> 212 (ZT), …) |  | 211 | in hand: matmul-rank-n6-m7-p7-ringzt/6x7x7_m212_… |
| 3 | matmul-rank-n6-m9-p9-ringq | min | 2606.02480 paper Table 2 | 332 | 332 (arXiv 2606.02480 v2 Table 2: 342 -> 332…) |  | 331 | in hand: matmul-rank-n6-m9-p9-ringq/6x9x9_m332_Q… |
| 3 | no-three-in-line-n75 | max | 2602.07751 abstract + Table 1 (orbit representativ… | 2n achieved for all… | 2n known for all n<… (https://wwwhomes.uni-bielefeld.de/achim…) | 2n (pigeonhole on… |  | not in hand: Prellberg repo github.com/ThomasPr… |
| 3 | other-mm-Zgap-336-366 | min | 2606.02480 repo docs/ranks.md (not in paper text; … | 42 | 40 (Q: 40 (<3,3,6>, Smirnov 2013, coefficie…) |  | 39 | in hand: ['other-mm-Zgap-336-366/3x3x6_m42_ZT.js… |
| 3 | ramsey-s3-t24 | max | 2608.18769 Table 7, row (3,24): blue distances {5,… | 151 | 151 (this paper) |  | 152 | in hand: witnesses/ramsey-s3-t24/circulant_Z150_… |
| 3 | ramsey-s4-t21 | max | 2608.18169 arXiv 2608.18169 abstract/intro: the R(… | 252 | 252 (Yu arXiv 2608.18169 (via R(4,21) >= R(4…) |  | 253 | in hand: witnesses/ramsey-s4-t21/yu_2608.18169_C… |
| 3 | rectilinear-crossing-number-n35..100 | min | 1403.1288 Table 1 | Table 1 n=46..99 (e… | {'35': 18808, '36':… (min over rhyschappell/rcn-records (2026…) | Aichholzer table … |  | in hand: witnesses/rectilinear-crossing-number-n… |
| 3 | second-autocorrelation-C2 | max | 2606.10402 Table 1 (Sec. 2.2): prior 0.9610 -> Ein… | 0.9626 | 0.96366 (EinsteinArena leaderboard einsteinarena…) | 1 |  | not in hand: EinsteinArena public API (best sol… |
| 3 | structured-matmul-rank-structuress-n5 | min | 2511.10786 Table 3 row ss n=5: nnz 125, F2 59, F3 … | 59 | 58 (machina-mundi structured-matrix-product…) |  | 57 | in hand: structured-matmul-rank-structuress-n5/s… |
| 3 | structured-matmul-rank-structureuw-n5 | min | 2511.10786 Table 3 row uw n=5: nnz 75, F2 52 (bold… | 54 | 53 (machina-mundi (release v1.8.0): R(uw5) …) |  | 52 | in hand: structured-matmul-rank-structureuw-n5/u… |
| 3 | unit-distances-n31..100 | max | 2406.15317 Table 2 (E column) | {'31': 97, '32': 10… | {'31': 97, '32': 10… (Engel Table 2; independently re-derived…) | no tabulated fini… |  | in hand: witnesses/unit-distances-n31-100/udg_n3… |
| 2 | constant-weight-code-n18-d6-w5-q2 | max |   |  | 69 (Brouwer Andw.html cell '69 ACL-72' (ACL…) | 72 | 70 | not in hand: Brouwer code file(s) a18.6.5.69 (2… |
| 2 | ramsey-s5-t5 | max | 2409.15709 abstract / main theorem | upper 46 | 43 (Exoo 1989 (42-vertex colouring), as lis…) | 46 | 44 | not in hand: True |
| 2 | unit-distances-n25 | max | 2412.11914 Theorem 1(b) table (Section 1) | 72 <= u(25) <= 78 | 72 (Engel et al. arXiv 2406.15317v3 Table 2…) | 78 | 73 | in hand: witnesses/unit-distances-n25/udg25_72_m… |
| 2 | constant-weight-code-n17-d6-w6-q2 | max |   |  | 113 (Brouwer Andw.html cell '113 Ch-124' (Ch…) | 124 | 114 | not in hand: Brouwer code file(s) a17.6.6.113 (… |
| 2 | unit-distances-n26 | max | 2412.11914 Theorem 1(b) table (Section 1) | 76 <= u(26) <= 84 | 76 (Engel et al. arXiv 2406.15317v3 Table 2…) | 84 | 77 | in hand: witnesses/unit-distances-n26/udg26_76_m… |
| 2 | unit-distances-n27 | max | 2412.11914 Theorem 1(b) table (Section 1) | 81 <= u(27) <= 90 | 81 (Engel et al. arXiv 2406.15317v3 Table 2…) | 90 | 82 | in hand: witnesses/unit-distances-n27/udg27_81_m… |
| 2 | unit-distances-n28 | max | 2412.11914 Theorem 1(b) table (Section 1) | 85 <= u(28) <= 96 | 85 (Engel et al. arXiv 2406.15317v3 Table 2…) | 96 | 86 | in hand: witnesses/unit-distances-n28/udg28_85_m… |
| 2 | sorting-network-size-n17 | min |  Dobbelaere, 'Smallest and fastest sorti… | 71 | 71 (Valsalam and Miikkulainen 2013 (registr…) | 60 | 70 | in hand: witnesses/sorting-network-size-n17/Sort… |
| 2 | sorting-network-size-n18 | min |  Dobbelaere, 'Smallest and fastest sorti… | 77 | 77 (SorterHunter, Dobbelaere 2020-07-04; Do…) | 65 | 76 | in hand: witnesses/sorting-network-size-n18/Sort… |
| 2 | unit-distances-n29 | max | 2412.11914 Theorem 1(b) table (Section 1) | 89 <= u(29) <= 103 | 89 (Engel et al. arXiv 2406.15317v3 Table 2…) | 103 | 90 | in hand: witnesses/unit-distances-n29/udg29_89_m… |
| 2 | sorting-network-size-n20 | min |  Dobbelaere, 'Smallest and fastest sorti… | 91 | 91 (SorterHunter, Dobbelaere 2017-12-29; Do…) | 75 | 90 | in hand: witnesses/sorting-network-size-n20/Sort… |
| 2 | sorting-network-size-n19 | min |  Dobbelaere, 'Smallest and fastest sorti… | 85 | 85 (SorterHunter, Dobbelaere 2017-12-29; Do…) | 70 | 84 | in hand: witnesses/sorting-network-size-n19/Sort… |
| 2 | unit-distances-n30 | max | 2412.11914 Theorem 1(b) table (Section 1) | 93 <= u(30) <= 110 | 93 (Engel et al. arXiv 2406.15317v3 Table 2…) | 110 | 94 | in hand: witnesses/unit-distances-n30/udg30_93_m… |
| 2 | sorting-network-size-n21 | min |  Dobbelaere, 'Smallest and fastest sorti… | 99 | 99 (SorterHunter, Dobbelaere 2022-01-02; Do…) | 80 | 98 | in hand: witnesses/sorting-network-size-n21/Sort… |
| 2 | sorting-network-size-n22 | min |  Dobbelaere, 'Smallest and fastest sorti… | 106 | 106 (SorterHunter, Dobbelaere 2022-01-15; Do…) | 85 | 105 | in hand: witnesses/sorting-network-size-n22/Sort… |
| 2 | sidon-set-f2-t11 | max | 2411.12911 Table 2, best known size (not improved … | 48 | 48 (codetables.de cell [49,37] read 2026-12…) | 58 | 49 | not in hand: classical (APN-graph / BCH-type) c… |
| 2 | sorting-network-size-n24 | min |  Dobbelaere, 'Smallest and fastest sorti… | 120 | 120 (SorterHunter, Dobbelaere 2018-07-18; Do…) | 95 | 119 | in hand: witnesses/sorting-network-size-n24/Sort… |
| 2 | sorting-network-size-n23 | min |  Dobbelaere, 'Smallest and fastest sorti… | 114 | 114 (SorterHunter, Dobbelaere 2022-01-02; Do…) | 90 | 113 | in hand: witnesses/sorting-network-size-n23/Sort… |
| 2 | sorting-network-size-n25 | min |  Dobbelaere, 'Smallest and fastest sorti… | 130 | 130 (SorterHunter, Dobbelaere 2022-07-04; Do…) | 100 | 129 | in hand: witnesses/sorting-network-size-n25/Sort… |
| 2 | sorting-network-size-n26 | min |  Dobbelaere, 'Smallest and fastest sorti… | 138 | 138 (SorterHunter, Dobbelaere 2024-10-27; Do…) | 105 | 137 | in hand: witnesses/sorting-network-size-n26/Sort… |
| 2 | sorting-network-size-n27 | min |  Dobbelaere, 'Smallest and fastest sorti… | 147 | 147 (SorterHunter, Dobbelaere 2022-11-27; Do…) | 110 | 146 | in hand: witnesses/sorting-network-size-n27/Sort… |
| 2 | sorting-network-size-n28 | min |  Dobbelaere, 'Smallest and fastest sorti… | 155 | 155 (SorterHunter, Dobbelaere 2017-12-29; Do…) | 115 | 154 | in hand: witnesses/sorting-network-size-n28/Sort… |
| 2 | sorting-network-size-n29 | min |  Dobbelaere, 'Smallest and fastest sorti… | 164 | 164 (SorterHunter, Dobbelaere 2022-01-23; Do…) | 120 | 163 | in hand: witnesses/sorting-network-size-n29/Sort… |
| 2 | sidon-set-f2-t12 | max | 2411.12911 Table 2, best known size (not improved … | 66 | 66 (codetables.de cell [67,54] read 2026-12…) | 89 | 67 | in hand: witnesses/sidon-set-f2-t12/sidon_F2_12_… |
| 2 | sidon-set-f2-t14 | max | 2411.12911 Table 2, best known size (not improved … | 129 | 129 (codetables.de cell [130,115] read 2026-…) | 179 | 130 | in hand: witnesses/sidon-set-f2-t14/sidon_F2_14_… |
| 2 | constant-weight-code-n22-d8-w9-q2 | max | 2603.00174 Table 1, row (22,8,9) | 292 | 292 (https://aeb.win.tue.nl/codes/Andw.html …) | 440 | 293 | in hand: witnesses/constant-weight-code-n22-d8-w… |
| 2 | constant-weight-code-n24-d8-w11-q2 | max | 2603.00174 Table 1, row (24,8,11) | 1378 | 1378 (https://aeb.win.tue.nl/codes/Andw.html …) | 2142 | 1379 | in hand: witnesses/constant-weight-code-n24-d8-w… |
| 2 | constant-weight-code-n25-d8-w12-q2 | max | 2603.00174 Table 1, row (25,8,12) | 2610 | 2610 (https://aeb.win.tue.nl/codes/Andw.html …) | 4087 | 2611 | in hand: witnesses/constant-weight-code-n25-d8-w… |
| 2 | kissing-number-dim21 | max | 2411.04916 main theorem/table of improvements | 29768 | 31560 (K. Li, Hexagon 2610.00248v1 (2026-10-14…) | 53423 | 31561 | not in hand: 31560: Hexagon source package (not… |
| 2 | sidon-set-f2-t21 | max | 2501.11184 Theorem 5.6 with n=11 (1024 + 44 + 1) | 1069 | 1069 (no larger value found (same checks as s…) | 2046 | 1070 | in hand: witnesses/sidon-set-f2-t21/sidon_F2_21_… |
| 2 | constant-weight-code-n23-d6-w10-q2 | max | 2607.19550 Section 5 'The improved bounds: Johnson… | 2979 | 3008 (https://aeb.win.tue.nl/codes/Andw.html …) | 7521 | 3009 | not in hand: arXiv ancillary files (one word pe… |
| 2 | constant-weight-code-n29-d6-w9-q2 | max | 2610.24025 Table 3 (round-2 values); orbit reps in… | 14781 | 14781 (https://aeb.win.tue.nl/codes/Andw.html …) | 39585 | 14782 | in hand: witnesses/constant-weight-code-n29-d6-w… |
| 2 | constant-weight-code-n28-d6-w9-q2 | max | 2610.24025 Table 3 (round-2 values); orbit reps in… | 11388 | 11388 (https://aeb.win.tue.nl/codes/Andw.html …) | 31195 | 11389 | in hand: witnesses/constant-weight-code-n28-d6-w… |
| 2 | constant-weight-code-n24-d6-w10-q2 | max | 2607.19550 Section 5 'The improved bounds: Johnson… | 4214 | 4301 (https://aeb.win.tue.nl/codes/Andw.html …) | 12186 | 4302 | not in hand: arXiv ancillary files (one word pe… |
| 2 | constant-weight-code-n27-d6-w13-q2 | max | 2610.24025 Table 3 | 27783 | 28134 (Brouwer Andw.html cell '28134 Hor-91079…) | 91079 | 28135 | not in hand: Brouwer code file(s) a27.6.13.2813… |
| 2 | constant-weight-code-n28-d6-w10-q2 | max | 2610.24025 Table 3 | 19110 | 19227 (Brouwer Andw.html cell '19227 Hor-63756…) | 63756 | 19228 | not in hand: Brouwer code file(s) a28.6.10.1922… |
| 2 | constant-weight-code-n27-d6-w12-q2 | max | 2610.24025 Table 3 | 24804 | 24921 (Brouwer Andw.html cell '24921 Hor-84573…) | 84573 | 24922 | not in hand: Brouwer code file(s) a27.6.12.2492… |
| 2 | constant-weight-code-n27-d6-w11-q2 | max | 2610.24025 Table 3 | 19305 | 19344 (Brouwer Andw.html cell '19344 Ol-66078K…) | 66078 | 19345 | not in hand: Brouwer code file(s) a27.6.11.1934… |
| 2 | erdos-minimum-overlap | min | 2511.02864 Problem 6.5 (Erdős minimum overlap); no… | 0.380924 | 0.38085562833289853… (Tao repo constant 1b (accessed 2026-12-…) | 0.38063623 |  | not in hand: integer-height certificates in Git… |
| 2 | ramsey-s3-t26 | max | 2608.18769 arXiv 2608.18769 Table 7 row (3,26); ci… | 163 | 163 (arXiv 2608.18769 (Coniglio, Furini, Lju…) |  | 164 | in hand: witnesses/ramsey-s3-t26/coniglio_R3_26_… |
| 2 | ramsey-s4-t18 | max | 2603.09172 results table (205 -> 209), added in la… | 209 | 212 (Rustem Galyavin, Zenodo doi:10.5281/zen…) |  | 213 | in hand: witnesses/ramsey-s4-t18/galyavin_R4_18_… |
| 2 | ramsey-s4-t19 | max | 2603.09172 results table (213 -> 219), added in la… | 219 | 219 (arXiv 2603.09172 v5 [NaRT]; DS1 rev 18 …) |  | 220 | in hand: witnesses/ramsey-s4-t19/google-research… |
| 2 | ramsey-s4-t20 | max | 2603.09172 results table (234 -> 237), added in la… | 237 | 252 (Charlie Yu, arXiv 2608.18169 v2 (2026-0…) |  | 253 | in hand: witnesses/ramsey-s4-t20/yu_2608.18169_C… |
| 2 | sidon-autocorrelation-C1a | min | 2511.02864 Problem 6.2 (C_{6.2} <= 1.5032); May-20… | 1.5032 | 1.502664613439360 (… (Tao optimization-constants repo constan…) | 1.36028952297 |  | in hand: witnesses/sidon-autocorrelation-C1a/wit… |
| 2 | signed-autoconvolution-C1d | min | 2511.02864 Problem 6.4 (C_{6.4} <= 1.4688; also C'… | 1.4688 | 1.4513064006879361 … (Tao repo constant 1d (accessed 2026-12-…) | 1 (1.333333333441… |  | in hand: witnesses/signed-autoconvolution-C1d/c1… |
| 2 | van-der-waerden-r11-k3 | max | 2611.22205 arXiv 2611.22205v1 Table 2 row W(11,3) | 1193 | 1193 (arXiv 2611.22205 (Mouhib); no better va…) |  | 1194 | in hand: witnesses/van-der-waerden-r11-k3/mouhib… |
| 2 | van-der-waerden-r17-k3 | max | 2611.22205 arXiv 2611.22205v1 Table 2 row W(17,3) | 3620 | 3620 (arXiv 2611.22205 (Mouhib); no better va…) |  | 3621 | in hand: witnesses/van-der-waerden-r17-k3/mouhib… |
| 2 | van-der-waerden-r3-k9 | max | 2610.32000 Abstract; Table 1 row k=9 (r=3) | 4002705 | 4002705 (arXiv 2610.32000v1 (Kim); leaps-in-boun…) |  | 4002706 | in hand: witnesses/van-der-waerden-r3-k9/van-der… |
| 2 | van-der-waerden-r8-k3 | max | 2611.22205 arXiv 2611.22205v1 Table 2 row W(8,3) | 522 | 534 (Luca Amaru (Synopsys), 8-colouring of […) |  | 535 | in hand: witnesses/van-der-waerden-r8-k3/van-der… |
| 1 | constant-weight-code-n29-d6-w10-q2 | max | 2610.24025 Table 3 (round-2 values); orbit reps in… | 27183 | 27183 (https://aeb.win.tue.nl/codes/Andw.html …) | 90465 | 27184 | in hand: witnesses/constant-weight-code-n29-d6-w… |
| 1 | constant-weight-code-n29-d6-w11-q2 | max | 2610.24025 Table 3 (round-2 values); orbit reps in… | 42042 | 42042 (https://aeb.win.tue.nl/codes/Andw.html …) | 178845 | 42043 | in hand: witnesses/constant-weight-code-n29-d6-w… |

## Checks on board problems (4)

| A | Problem | Dir | arXiv (where) | Paper | Best (source) | Other side | Target | Witness |
|---|---|---|---|---|---|---|---|---|
| 3 | constant-weight-code-n28-d10-w12-q2 | max |  board claim; no arXiv source found | 390 | 365 (Agrell's table codes.se/bounds/cw.html …) | 1977 | 366 | not in hand: Brouwer file a28.10.12.365 (2010) |
| 3 | structured-matmul-rank-structureul-n5 | min | 2511.10786 Table 3 row ul n=5: nnz 55, F2 47, F3 5… | 47 | 47 (No better value found: machina-mundi (2…) |  | 46 | in hand: witnesses/structured-matmul-rank-struct… |
| None | hales-jewett-rowsmouhibtable1 | max | 2611.22205  |  |  () |  |  | not in hand:  |
| None | schur-k6 | max | 2610.31362 arXiv 2610.31362 Theorem 1 | 537 | 538 (A. McKenna, github.com/mysticflounder/s…) |  | 539 | in hand: witnesses/schur-k6/mckenna_s6_538.json |

## Leads (what is left is in todo) (190)

| A | Problem | arXiv | Paper | Best | Other side | Left to do |
|---|---|---|---|---|---|---|
| 5 | tsp-tour-instancemona-lisa100k |  | 5757191 | 5757191 | 5757084 | (1) from a session whose network allows www.math.uwaterloo.ca, download mona-lisa100K.tsp… |
| 5 | max-independent-set-instance-instance1dc.2048 |  | 172 | 172 | 174 | download the graph file and a best-known independent set from a session whose network all… |
| 5 | kobon-triangles-lines16 |  | 72 | 72 | 74 | (1) Write a multiple-point-aware exact face counter and replay the saved 16-line file to … |
| 5 | truncated-poly-mult-rank-n6-fieldf2 | 2603.07280 | 13 | 14 | 13 | Upper bound 14 is cited to Cenk-Ozbudak 2011, which no one opened; open it (or Covanov 17… |
| 5 | qary-code-q4-n6-d3 |  | 164 | 164 | 176 | Table-only: the cell was read on Brouwer's page through a fetch summary (not raw HTML), n… |
| 5 | cyclic-convolution-rank-n6-fieldf2 | 2603.07280 | 11 | 12 | 11 | Upper bound 12 from Covanov 1705.07728 (opened) but no explicit rank-12 formula pinned; e… |
| 5 | qary-code-q3-n7-d3 |  | 99 | 99 | 111 | Table-only: the cell was read on Brouwer's page through a fetch summary (not raw HTML), n… |
| 5 | qary-code-q3-n8-d3 |  | 252 | 252 | 333 | Table-only: the cell was read on Brouwer's page through a fetch summary (not raw HTML), n… |
| 5 | sbox-circuit-size-sboxaes-basisand-xor-xnor-… |  |  | 28 |  | Open a primary write-up of the 28-AND result (paper or post by the finder) and the origin… |
| 5 | slp-xor-count-matrixaes-mixcolumns-n32-gatex… |  | 88 | 88 |  | The 88-XOR circuit is in hand and replays exactly against the FIPS-197 matrix, and the NI… |
| 4 | superpermutation-n9 |  | 408689 | 408689 | 408470 | obtain the 408,689 word (Almanac record page download in a normal browser, or the poster'… |
| 4 | jobshop-makespan-instancedmu72 | 2504.16106 |  | 6448 | 6434 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 4 | jobshop-makespan-instancedmu16 |  |  | 3744 | 3734 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 4 | jobshop-makespan-instanceta32 |  |  | 1783 | 1774 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 4 | qap-instance-instancetai256c |  | 44759294 | 44759294 | 44095032 | (1) the QAPLIB page is from 2018: search 2018-2026 papers for a lower cost or a higher bo… |
| 4 | qap-instance-instancewil100 |  | 273038 | 273038 | 268955 | (1) the QAPLIB page is from 2018: search 2018-2026 papers for a lower cost or a higher bo… |
| 4 | zarankiewicz-m16-n18-s3-t3 | 2608.26603 | 136 | 136 | 140 | Open Davies-Gill-Horsley (Discrete Math 349(5) 114924, 2026) Table 4 for the Z(16,18;3,3)… |
| 4 | max-independent-set-instance-instance1zc.1024 |  | 112 | 112 | 117 | download the graph file and a best-known independent set from a session whose network all… |
| 4 | max-independent-set-instance-instance1zc.2048 |  | 198 | 198 | 210 | download the graph file and a best-known independent set from a session whose network all… |
| 4 | poly-mult-rank-n6-fieldf3 | 2603.07280 | 14 | 15 | 14 | UB 15 rests only on BDEZ WAIFI 2012 (eprint 2012/110, PDF refused by robots) as cited by … |
| 4 | max-independent-set-instance-instance1zc.4096 |  | 379 | 379 | 410 | download the graph file and a best-known independent set from a session whose network all… |
| 4 | covering-code-q7-n4-r2 | 2608.19872 | 19 | 19 | 17 | No arXiv paper states it (2608.19872 v3 does not mention K_7(4,2); coldcase cov/bounds.js… |
| 4 | subspace-code-q2-n7-d4-k3 | 1708.06224 | 333 | 333 | 381 | Open the live table cell (2,7,4,3) and its file field; open arXiv 1708.06224 full text fo… |
| 4 | min-chromatic-girth-chromatic6-girth4 | 1707.07581 | 40 | 40 | 32 | Read the paper body for theorem numbers; fetch a 40-vertex witness (House of Graphs 30633… |
| 4 | qary-code-q4-n7-d4 |  | 128 | 128 | 155 | Table-only: the cell was read on Brouwer's page through a fetch summary (not raw HTML), n… |
| 4 | qary-code-q4-n9-d6 |  | 76 | 76 | 120 | Table-only: the cell was read on Brouwer's page through a fetch summary (not raw HTML), n… |
| 4 | graph-colouring-instance-instancedsjc1000.5 |  | 83 | 82 |  | (1) open the original Titiloye and Crispin QA-col papers (2011-2012) to confirm who first… |
| 4 | graph-colouring-instance-instanceflat1000760 |  | 81 | 81 |  | (1) open the original Titiloye and Crispin QA-col papers (2011-2012) to confirm who first… |
| 4 | max-clique-instance-instancec2000.9 |  | 80 | 80 |  | find who first reached 80 and when; search 2015-2026 exact-solver and heuristic papers fo… |
| 4 | other-labs-N99-118-group | 2504.00987 | see statement |  |  | Split per N the way run2-witness-other did for labs-N92/N98 (Table II hex -> witness file… |
| 4 | other-zarankiewicz-Z33-open | 2605.01120 | exact Z(11,21;3,3)=… | unknown - NeurIPS 2… |  | Family record. Per-cell record started: zarankiewicz-Z33-m16-n18-ge136. Next: from 2608.2… |
| 4 | sbox-circuit-size-sboxaes-basisand-xor-xnor-… |  |  | 103 |  | Attribute the 103-gate circuit; search the literature for smaller circuits in the same or… |
| 4 | uncrossed-knight-path-n15 |  |  |  |  | Find the best known 15x15 length and path with its finder (Chernov's database; Meyrignac'… |
| 3 | jobshop-makespan-instancedmu73 |  |  | 6132 | 6107 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 3 | jobshop-makespan-instancedmu65 |  |  | 5158 | 5122 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 3 | jobshop-makespan-instanceta44 |  |  | 1978 | 1961 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 3 | jobshop-makespan-instanceta49 |  |  | 1960 | 1938 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 3 | jobshop-makespan-instanceta46 | 2504.16106 |  | 2002 | 1976 | Best UB comes from an unpublished paper or personal communication, not an arXiv preprint;… |
| 3 | jobshop-makespan-instanceta41 | 2504.16106 |  | 2005 | 1926 | Get the 2005 schedule (CPO2015/NO2013) or target 2005 with witness 2006 in hand; UB sourc… |
| 3 | qap-instance-instancesko100a |  | 152002 | 152002 | 143846 | (1) the QAPLIB page is from 2018: search 2018-2026 papers for a lower cost or a higher bo… |
| 3 | qap-instance-instancetho150 |  | 8133398 | 8133398 | 7620628 | (1) the QAPLIB page is from 2018: search 2018-2026 papers for a lower cost or a higher bo… |
| 3 | degree-diameter-d11-d2 |  | 108 | 108 | 119 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 3 | linear-code-min-distance-q2-n183-k21 | 2609.37056 | 71 | 71 | 79 | Table 3 entries give no explicit witness; need generator matrix from authors' files (not … |
| 3 | qap-instance-instancetai100a |  | 21044752 | 21044752 | 17853840 | (1) the QAPLIB page is from 2018: search 2018-2026 papers for a lower cost or a higher bo… |
| 3 | degree-diameter-d15-d2 |  | 190 | 190 | 222 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 3 | degree-diameter-d16-d2 |  | 216 | 216 | 254 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 3 | multicolour-ramsey-lower-cliques3to3 | 2610.36648 | 50 | 50 | 59 | (1) read survey rev #18 Section 6.1.1 directly for the lower-bound reference and any newe… |
| 3 | qary-code-q3-n9-d4 |  | 243 | 243 | 297 | confirm who is credited for the lower bound 243 (likely a linear code) and open the Oster… |
| 3 | udg-4chromatic-girth-min-order-girth5 | 2612.10125 | 27 | 27 | 21 | Read through a WebFetch summary only (stored copy 2026-12-15); get v-number and date from… |
| 3 | degree-diameter-d5-d3 |  | 76 | 76 | 104 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 3 | other-del2-binary-n12-18 | 2504.00613 | 37 | 37 | 53 | find an independent table of best-known 2-/3-deletion code sizes (e.g. Landjev-Haralambie… |
| 3 | degree-diameter-d6-d3 |  | 126 | 126 | 185 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 3 | binary-code-n23-d10 | 2610.11609 | 84 | 96 | 150 | 96 is an email-only record with no hosted file (no link on the cell); keep as lead until … |
| 3 | kissing-number-dim12 | 2606.18984 | 841 | 841 | 1354 | locate the repository with the 841 Gram matrix; rationalize and check; licence arXiv non-… |
| 3 | min-chromatic-girth-chromatic5-girth5 |  | 80 | 80 | 29 | 2019 value; search for anything newer, fetch witness, time the checker. |
| 3 | qary-code-q4-n8-d5 |  | 76 | 76 | 128 | find the named source for the upper bound 128; open Laaksonen-Ostergard 2017 to see wheth… |
| 3 | degree-diameter-d7-d3 |  | 176 | 176 | 300 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 3 | min-chromatic-girth-chromatic4-girth7 |  | 171 | 171 | 30 | 2019 value; search for anything newer (Rampone 2026 treats girth 6 only), fetch witness, … |
| 3 | kissing-number-dim17 | 2411.04916 | 5730 | 5730 | 10954 | find the Cohn-Li d17 coordinate file |
| 3 | taxicab-number-n7 |  | 2488518931788589897… | 2488518931788589897… | 2415331958125431206… | open Boyer's JIS 2008 paper and Su's JIS 2016 paper (URLs in the OEIS entry) for the pair… |
| 3 | asymmetric-code-n11-asymd3 |  |  |  |  | read the lower and upper bounds for n=11..23 from Weber, de Vroedt & Boekee (IEEE Trans. … |
| 3 | boolean-function-max-nonlinearity-n11to13 | 2504.17666 | best known 996 (n=1… | 996 (n=11), 4040 (n… | 1000 (n=11), 4050 (… | pin the paper that first gave 996 (n=11) and 4040 (n=13) with an explicit function; check… |
| 3 | covering-array-seepaper | 2612.15106 |  |  |  | read paper: which (t,k,v) cells, new N, ancillary CPHF data; compare with Colbourn's tabl… |
| 3 | cunningham-chain-kind1-measurelength |  | 17 | 17 |  | read the primary records page for the current record (Wikipedia table is dated Feb 2025);… |
| 3 | cunningham-chain-kind2-measurelength |  | 19 | 19 |  | read the primary records page (pzktupel.de Cunningham chain records; the URL I had return… |
| 3 | deletion-code-q2-deletions1-n12..14 | 2504.00613 | {'12': 316, '13': 5… | {'12': 316, '13': 5… | {'12': 320, '13': 5… | Re-read Table 1 digit by digit (HTML version), read Sloane's survey arXiv math/0207197 an… |
| 3 | girth5-extremal-number-n100 | 2508.05562 | 451 | 451 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | girth5-extremal-number-n110 | 2508.05562 | 519 | 519 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | girth5-extremal-number-n126 | 2508.05562 | 647 | 647 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | girth5-extremal-number-n175 | 2508.05562 | 1012 | 1012 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | girth5-extremal-number-n176 | 2508.05562 | 1020 | 1020 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | girth5-extremal-number-n198 | 2508.05562 | 1166 | 1166 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | girth5-extremal-number-n74 | 2508.05562 | 285 | 285 |  | Only bar item 2 left: open the previous-value source (Marshall 2011 thesis / Mehrabian et… |
| 3 | graph-colouring-instance-instancec2000.5 |  | 145 | 145 |  | (1) re-read Table 1 of arXiv:1401.2184 directly to fix which column holds 145 and who fir… |
| 3 | graph-colouring-instance-instancec4000.5 |  | 259 | 259 |  | (1) re-read Table 1 of arXiv:1401.2184 directly to fix which column holds 259 and who fir… |
| 3 | graph-colouring-instance-instancedsjc1000.9 |  | 222 | 222 |  | (1) open the original Titiloye and Crispin QA-col papers (2011-2012) to confirm who first… |
| 3 | graph-colouring-instance-instancedsjc500.5 |  | 48 | 47 |  | (1) open the original Titiloye and Crispin QA-col papers (2011-2012) to confirm who first… |
| 3 | graph-colouring-instance-instancelatinsquare… |  | 97 | 97 |  | (1) find the current best k and who/when from 2012-2026 sources (the page is from 2011; l… |
| 3 | hadamard-maxdet-n51to119 | 2608.22518 | det/D_ref = 1.00000… | paper's values (no … | Ehlich (1964) bound… | get Table 2 sequences verbatim from the PDF in a normal viewer; get Orrick's archived tab… |
| 3 | heilbronn-triangle-variantsquaretoconvex-n37… | 2611.38364 | pipeline holds 218 … | live table math.tej… | none useful for n>=… | (1) open the per-entry pages (exact coordinates) for the 86 cells not in hand; (2) open F… |
| 3 | isosceles-free-grid-n100 | 2511.02864 | 164 | 164 |  | Only bar item left: read Section 6.39 of 2511.02864 itself (arXiv HTML/PDF fetch truncate… |
| 3 | isosceles-free-grid-n64 | 2511.02864 | 112 | 112 |  | Only bar item left: read Section 6.39 of 2511.02864 itself (arXiv HTML/PDF fetch truncate… |
| 3 | max-clique-instance-instancec1000.9 |  | 68 | 68 |  | find who first reached 68 and when; search 2015-2026 exact-solver and heuristic papers fo… |
| 3 | max-cut-gset-graphg63 | 2510.21105 | 27047 | 27047 |  | Read arXiv 2606.25203 (claims a new G63 best per qvsc SOURCES.md); if higher and its part… |
| 3 | max-cut-gset-graphg64 | 2605.30355 | 8753 | 8753 |  | Get a clean copy of the S5 hex string (arXiv source tarball or another rendering), re-che… |
| 3 | mrs-perkins-quilt-nnone |  |  |  |  | Open Wynn 2014 for the proved range and Pegg's table for the first n where best known exc… |
| 3 | multicolour-ramsey-lower-cliquesseveral33534… |  |  |  |  | Read Section 6.1.1 of revision #18 (PDF text beyond the fetch cap; direct download of the… |
| 3 | no5-cospherical-grid-n8 | 2511.02864 | 23 | 23 |  | Read Section 6.40 of 2511.02864 (fetch truncates); find the source of the n=8 value 22 (l… |
| 3 | other-book-ramsey-wesley | 2410.03625 | 33 |  |  | Most of Wesley's small cells are now exact: R(B8,B8)=33 (lower 33 = Rousseau-Sheehan uppe… |
| 3 | other-cvrp-xl-2601.11467 | 2601.11467 |  |  |  | Read the paper and the challenge report (galgos.inf.puc-rio.br/cvrplib/uploads/files/repo… |
| 3 | other-dts-family-k5-k7 | 2502.19517 | 461 | 461 |  | Split per (n,k) the way run2-witness-other did for dts-7-5-scope112; read Appendix A rows… |
| 3 | other-hyp-ramsey-R5-5-4-ozdemir |  | 49 |  |  | Witness is a Zenodo zip (CC BY 4.0); Zenodo is not one of the allowed witness routes (git… |
| 3 | other-labs-L450-573-group | 2607.09688 | Table 3 (e.g. 450: … |  |  | Split per L the way run2-witness-other did for labs-L451 (Table 3 hex -> exact energy che… |
| 3 | other-maxkcut-gset-2607.17158 | 2607.17158 |  |  |  | Read Tables 18-21 for instance values; check against yaochengchen/gset-maxkcut_by_PdSB an… |
| 3 | other-multicolor-wesley-K4-K4e-K4e | 2509.03784 | 35 |  | 47 | Fetch arXiv HTML 2509.03784 and transcribe the inline digit strings (3-colouring of K34, … |
| 3 | other-poly-F2-larger | 2603.07280 |  |  |  | split into per-cell records. Cell data now pinned: Wang prev_results.csv UBs: P7 22 (Mont… |
| 3 | other-shannon-capacity-C7 |  | 367^{1/5} = 3.2579 … | 3.25883262 (Tan2026… | 3.3177 | Not started this run. Find the certificate repository for the current best independent se… |
| 3 | peaceable-queens-n24 |  | 84 | 84 |  | (1) Open the OEIS page raw (not a model summary) and confirm the Dec 2026 Davies comment:… |
| 3 | slp-xor-count-matrixaes-invmixcolumns-n32-ga… |  |  | 88 |  | No primary source or finder named for the 88-XOR InvMixColumns circuit (NIST page fetch s… |
| 3 | smallest-5-chromatic-unit-distance-graph | 2611.28518 | 449 | 449 |  | Checking a smaller graph needs (a) exact coordinates and unit distances, easy, and (b) a … |
| 3 | tsp-tour-instancecourbet180k |  | 7888731 | 7888731 |  | find the best proved lower bound for this instance (not on the art page); open the .tsp h… |
| 3 | tsp-tour-instanceearring200k |  | 8171677 | 8171677 |  | find the best proved lower bound for this instance (not on the art page); open the .tsp h… |
| 3 | tsp-tour-instancepareja160k |  | 7619953 | 7619953 |  | find the best proved lower bound for this instance (not on the art page); open the .tsp h… |
| 3 | tsp-tour-instancevangogh120k |  | 6543609 | 6543609 |  | find the best proved lower bound for this instance (not on the art page); open the .tsp h… |
| 3 | tsp-tour-instancevenus140k |  | 6810665 | 6810665 |  | find the best proved lower bound for this instance (not on the art page); open the .tsp h… |
| 2 | tsp-tour-instanceworld |  |  | 7515755912 | 7512218268 | Not from an arXiv paper (record found by Nagata, not on arXiv). Download tour and data fr… |
| 2 | degree-diameter-d13-d2 |  | 162 | 162 | 166 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 2 | constant-weight-code-n22-d6-w5-q2 |  |  | 132 | 136 | provenance gap: label g = code with a prescribed automorphism group (old); no a22.6.5.* f… |
| 2 | constant-weight-code-n27-d8-w6-q2 |  |  | 130 | 135 | provenance gap: no label and no a27.8.6.* file in the d8 directory listing. Needs the con… |
| 2 | constant-weight-code-n23-d8-w6-q2 |  |  | 77 | 80 | provenance gap: no label and no a23.8.6.* file in the d8 directory listing. Needs the con… |
| 2 | equiangular-lines-max-d42 | 2611.34855 | OEIS A002853 commen… | 276 | 288 | read 2611.34855 PDF to confirm the d=42 interval and the cosine forced at d=42; find the … |
| 2 | max-independent-set-instance-instance1et.256 |  | 50 | 50 | 53 | download the graph file and a best-known independent set from a session whose network all… |
| 2 | other-subspace-A2-8-4-3 |  | 1326 | 1326 | 1493 | Bayreuth detail page (2,8,4,3): lower 1326 "Ostergard, ALCOMA15" (also Etzion2013 1312), … |
| 2 | degree-diameter-d4-d3 |  | 41 | 41 | 50 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 2 | other-qecc-lu-56-9 | 2610.36700 | 12 | 12 | 17 | exact distance check not cheap in pure stdlib for n>=50; would need a stdlib Brouwer-Zimm… |
| 2 | other-ca-t4-v11-k61 | 2510.13122 | 43921 | 43921 | 14641 | Covering arrays: Colbourn table still blocked by robots this run (not retried). Remaining… |
| 2 | degree-diameter-d8-d3 |  | 253 | 253 | 455 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 2 | kissing-number-dim18 | 2411.04916 | 7654 | 8358 | 16375 | write the Q(sqrt3) checker and rebuild 8358 vectors from the package data (do not run its… |
| 2 | cap-set-n15 | 2601.16917 | 124928 | 124928 |  | find Edel's 2004 'Extensions of generalized product caps' table for AG(15,3) lower bound;… |
| 2 | graph-colouring-instance-instancec2000.9 |  | 408 | 408 |  | (1) find the current best k from 2013-2026 sources and who/when; (2) find the best proved… |
| 2 | hadamard-matrix-existence-typeskewtosymmetric | 2612.12658 |  |  |  | read abstract: new orders? smallest open orders after this paper; witness = +-1 matrix, e… |
| 2 | hypercube-c4free-n8 | 2603.29127 | 682 | 682 | general 0.6032*n*2^… | Not a new arXiv result: the value 682 is from 1995 physics literature and the arXiv versi… |
| 2 | market-split-feasibility-libraryqoblib-openi… | 2611.25087 | first CPU-only solu… | 15 instances still … | infeasibility unkno… | open QOBLIB leaderboard for the instance list and current status; this is a benchmark, no… |
| 2 | matmul-rank | 2612.14593 |  |  |  | read abstract for any new rank records (format, field) and compare with Kauers/Moosbauer/… |
| 2 | max-clique-instance-instancec500.9 |  | 57 | 57 |  | find who first reached 57 and when; search 2015-2026 exact-solver and heuristic papers fo… |
| 2 | no-three-in-line | 2612.12629 |  |  |  | read abstract: does it give 2n points for new n (smallest open n=75 per ledger no3inline-… |
| 2 | no5-cospherical-grid-n10 | 2511.02864 | 28 | 28 |  | Read Section 6.40 of 2511.02864 (fetch truncates); find the source of the n=8 value 22 (l… |
| 2 | no5-cospherical-grid-n11 | 2511.02864 | 31 | 31 |  | Read Section 6.40 of 2511.02864 (fetch truncates); find the source of the n=8 value 22 (l… |
| 2 | no5-cospherical-grid-n12 | 2511.02864 | 33 | 33 |  | Read Section 6.40 of 2511.02864 (fetch truncates); find the source of the n=8 value 22 (l… |
| 2 | no5-cospherical-grid-n7 | 2511.02864 | 21 | 21 |  | Read Section 6.40 of 2511.02864 (fetch truncates); find the source of the n=8 value 22 (l… |
| 2 | no5-cospherical-grid-n9 | 2511.02864 | 26 | 26 |  | Read Section 6.40 of 2511.02864 (fetch truncates); find the source of the n=8 value 22 (l… |
| 2 | other-birreg-cages-2411.17351 | 2411.17351 | 122 improved upper … |  |  | Not started this run: read tables in v2 (2026-11-29), pick cells with gap <= 2 to the low… |
| 2 | other-capset-capacity-4a |  | 2.2202 | 2.2292 (Lu 2026, ex… | 2.756 | Not started this run; another worker has cap-set records (capset-F3-9/11/15). Identify th… |
| 2 | other-capset-growth-constant-lu | 2611.30110 | 2.22920646813 | 2.22920646813 |  | Not started this run; same as capset-capacity-4a (2611.30110 certificate format unknown). |
| 2 | other-cd-landscape-coveringrepository-2026 | none (records… | many; e.g. keyolk c… | unverified by scout | Schönheim bound per… | coveringrepository.com home page is readable by WebFetch (2026-12-10; robots.txt not sepa… |
| 2 | other-costas-order-32-33 |  |  |  |  | Not started this run: confirm open status of Costas arrays of order 32 and 33 from a 2024… |
| 2 | other-kendall-P8-high-d | 2406.06029 |  |  |  | Table II of 2406.06029 only readable as a flattened sequence; parsed n=8 groups (UB, LB r… |
| 2 | other-lincov-l2-r18-R2 | 2511.02542 | 831 |  |  | read the paper's tables for r=18,20 R=2 and r=26 R=3 previous values and any lower bounds… |
| 2 | other-mm-333-altbasis51 | 2611.12907 | 51 | 51 |  | read PDF body for the exact cost model (whether basis-change costs are excluded) and get … |
| 2 | other-qecc-girard-1873 | 2611.08744 |  |  |  | read HTML tables; pick small-n entries with small gap; check how certificates prove the l… |
| 2 | other-ramsey-multiplicity-K4-K5 |  | K4: 4551721*2^-24*3… | K4: 0.0301388757 (v… | K4 0.0296 (flag alg… | Not started this run: find the arXiv id of PPSS2024 and the step-graphon certificate file… |
| 2 | other-sumdiff-theta-zheng | 2506.01896 | 1.173077 |  |  | Not started this run: value 1.173077 is a limit; check whether the paper gives a finite c… |
| 2 | other-udg-5chromatic-449 | 2611.28518 | 449 | 449 | no nontrivial lower… | Not started this run: graph available at github.com/bprzybocki/G449; checking unit distan… |
| 2 | other-udg-5chromatic-disk | 2611.06269 | 773 / 5713 / 8168 |  |  | Not started this run: same SAT-verification caveat as udg-5chromatic-449. |
| 2 | permutation-array-metrichamming | 2109.13585 |  |  |  | Find the maintained M(n,d) table (Bereg, Morales, Sudborough et al.) and 2024-2026 improv… |
| 2 | ramsey-s3-t17 | 2603.09172 |  | 93 |  | New lead: value is in the google-research repository file only (not in arXiv 2603.09172 v… |
| 2 | ramsey-s3-t25 | 2608.18769 | 160 | 160 |  | Only bar item left: exact check alpha(C_159(D)) <= 24. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t28 | 2608.18769 | 181 | 181 |  | Only bar item left: exact check alpha(C_180(D)) <= 27. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t29 | 2608.18769 | 194 | 194 |  | Only bar item left: exact check alpha(C_193(D)) <= 28. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t30 | 2608.18769 | 199 | 199 |  | Only bar item left: exact check alpha(C_198(D)) <= 29. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t31 | 2608.18769 | 210 | 210 |  | Only bar item left: exact check alpha(C_209(D)) <= 30. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t32 | 2608.18769 | 219 | 219 |  | Only bar item left: exact check alpha(C_218(D)) <= 31. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t33 | 2608.18769 | 230 | 230 |  | Only bar item left: exact check alpha(C_229(D)) <= 32. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t34 | 2608.18769 | 239 | 239 |  | Only bar item left: exact check alpha(C_238(D)) <= 33. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t35 | 2608.18769 | 253 | 253 |  | Only bar item left: exact check alpha(C_252(D)) <= 34. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t36 | 2608.18769 | 261 | 261 |  | Only bar item left: exact check alpha(C_260(D)) <= 35. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t37 | 2608.18769 | 272 | 272 |  | Only bar item left: exact check alpha(C_271(D)) <= 36. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t38 | 2608.18769 | 281 | 281 |  | Only bar item left: exact check alpha(C_280(D)) <= 37. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t39 | 2608.18769 | 294 | 294 |  | Only bar item left: exact check alpha(C_293(D)) <= 38. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t40 | 2608.18769 | 305 | 305 |  | Only bar item left: exact check alpha(C_304(D)) <= 39. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t41 | 2608.18769 | 317 | 317 |  | Only bar item left: exact check alpha(C_316(D)) <= 40. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t42 | 2608.18769 | 327 | 327 |  | Only bar item left: exact check alpha(C_326(D)) <= 41. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t43 | 2608.18769 | 340 | 340 |  | Only bar item left: exact check alpha(C_339(D)) <= 42. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t44 | 2608.18769 | 348 | 348 |  | Only bar item left: exact check alpha(C_347(D)) <= 43. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t45 | 2608.18769 | 364 | 364 |  | Only bar item left: exact check alpha(C_363(D)) <= 44. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t46 | 2608.18769 | 371 | 371 |  | Only bar item left: exact check alpha(C_370(D)) <= 45. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t47 | 2608.18769 | 385 | 385 |  | Only bar item left: exact check alpha(C_384(D)) <= 46. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t48 | 2608.18769 | 391 | 391 |  | Only bar item left: exact check alpha(C_390(D)) <= 47. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s3-t49 | 2608.18769 | 411 | 411 |  | Only bar item left: exact check alpha(C_410(D)) <= 48. Pure-Python B&B with circulant spe… |
| 2 | ramsey-s4-t16 | 2603.09172 | 174 | 178 |  | R(4,16) >= 178 rests on a personal communication (Kuznetsov) with no paper and witness li… |
| 2 | strongly-regular-graph-existence-v99-k14-lam… | 2608.11211 |  |  |  | Open arXiv:2608.11211 full text for its 'verifiable bounds' (68.0% constraint satisfactio… |
| 2 | sum-of-three-cubes-k114 | 2007.01209 |  |  |  | open the paper (or Sutherland's page) to confirm the list of open k below 1000 and the se… |
| 2 | unit-distance-exponent-criterionsawin2026 | 2606.03419 | delta = 0.015262868… | 1.0316 (Tseng, Zeno… | u(n)=O(n^{4/3}) | read Sawin's criterion statement (2605.20579 body) and the Zenodo certificates; write an … |
| 1 | degree-diameter-d14-d2 |  | 183 | 183 | 194 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 1 | degree-diameter-d9-d2 |  | 74 | 74 | 79 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 1 | degree-diameter-d12-d2 |  | 133 | 133 | 142 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 1 | degree-diameter-d10-d2 |  | 91 | 91 | 98 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 1 | degree-diameter-d8-d2 |  | 57 | 57 | 62 | No arXiv anchor: open the cited primary source (Zenodo/GitHub/Comellas table) and the upp… |
| 1 | max-independent-set-instance-instance1zc.512 |  | 62 | 62 | 68 | download the graph file and a best-known independent set from a session whose network all… |
| 1 | erdos-szekeres-k7 |  |  | 32 | no exact upper boun… | find a 2024-2026 arXiv anchor (none found in this run); probably leave as background |
| 1 | max-clique-instance-instancekeller6 |  | 59 | 59 |  | find who first reached 59 and when; search 2015-2026 exact-solver and heuristic papers fo… |
| 1 | moore-graph-existence-degree57-diameter2 | 2606.29183 |  |  |  | Open the full text of arXiv:2606.29183 for how it treats Makhnev's non-existence claim; d… |
| 1 | other-golomb-dense-2612.00687 | 2612.00687 |  |  |  | likely statistical/asymptotic; check for any new optimal-ruler or near-optimal records / … |
| 1 | other-perm-decoding-2612.06826 | 2612.06826 |  |  |  | abstract still unread: arXiv fetch hit the fetch service rate limit twice again on 2026-1… |
| 1 | other-unit-disk-cover-2612.13642 | 2612.13642 |  |  |  | read paper: if finite records (e.g. min disks to cover a square/region) with explicit cen… |
| 1 | projective-plane-existence-order12 |  |  |  |  | Find and open a dated primary source stating order 12 is open (search hits not opened: ht… |
| 1 | ramsey-regular-induced-order6 | 2612.14762 |  |  |  | upper bounds from exhaustive computation are not witness-checkable; lower-bound side (exp… |
| 1 | steiner-system-existence-t6 |  |  |  |  | Open 'Steiner t-designs for large t' (https://arxiv.org/abs/0809.3117, search hit not ope… |
|  | cvrp-instance-instancex-n1001-k43 |  |  | 72332 |  | (1) re-read the raw table: confirm 72,332 (from memory an older value for this instance w… |
|  | graph-partition-instance-instanceauto |  |  | 10101 |  | (1) re-read the raw table to confirm 10101 and the exact balance rule (largest part weigh… |

## Rejected (do not re-check) (101)

| Problem | arXiv | Reason |
|---|---|---|
| other-girth5-exn-C3C4 | 2508.05562 | split into per-n records girth5-exn-n<N>-ge<edges> for n=74,100,110,126,175,176,198 (run2-leads-b). Other n i… |
| other-grid-geometry-mcts-2606.26399 | 2606.26399 | Paper gives only empirical fits (~0.95n, ~1.8n, ~1.4n) and a few figures (69 on 39x39 no-4-concyclic; 92 comp… |
| other-no5-cospherical-grid-n3 | 2511.02864 | split into no5-cospherical-grid-n<n>-ge<v> for n=7..12 (run2-leads-b) |
| other-cage-misc-2511.07247 | 2511.07247 | split into per-cell records cage-n4-11, cage-n8-7, cage-n5-9, cage-n10-7, cage-n12-7, cage-n14-7, cage-n6-11 … |
| other-dd-table-D2 |  | split into per-cell records dd-D2-d<d>-ge<n> for d=8..16 (run2-leads-b); 2026 improvements at d=11 (108), 15 … |
| other-dd-table-D3-small-degree |  | split into per-cell records dd-D3-d<d>-ge<n> for d=4..8 (run2-leads-b); 2026 improvements at d=5 (76), 6 (126… |
| other-einsteinarena-finite-problems | 2606.10402 | Bundle of unrelated problems from a leaderboard site, not a bound. Parts are covered elsewhere: sorting-netwo… |
| other-isosceles-free-grid-64-100 | 2511.02864 | split into isosceles-free-grid-n64-ge112 and isosceles-free-grid-n100-ge164 (run2-leads-b) |
| other-sortnet-size-n17-32 | none for curr… | split into per-n records sortnet-size-n<N>-s<size> (N=17..32) in run2-leads-b; witnesses in hand for all 16 |
| other-steiner-S2-6-v-open | 2511.05191 | Existence question (construct an S(2,6,v) for an undecided v), not a numeric bound; no partial-progress measu… |
| other-dd-N12-5-N16-5 | 2606.15860 | paper value superseded in the standard table (several times since Sept 2026); the live target is the table va… |
| other-e8-chromatic-2612.13430 | 2612.13430 | title says the spectral bound is sharp, i.e. exact value determined; no open gap (not read beyond listing) |
| other-matroids-10-2612.14521 | 2612.14521 | enumeration result (counts), not an improvable bound with exact witness; title/listing only |
| other-mm-perminov-680 | 2606.02480 | umbrella record split into per-cell records in run 2: mm-448-Q-rank95, mm-478-ZT-rank161, mm-699-Q-rank332, m… |
| other-pyraminx-god-2612.14405 | 2612.14405 | exact value settled (24); no open bound to beat |
| other-ramsey-R3-n-24to49-family | 2608.18769 | split into per-n records ramsey-R3-<n>-ge<value> for n=25..49 (n!=27); n=24 is ramsey-R3-24-ge151 (run2-leads… |
| jobshop-makespan-instanceta26 | 2504.16106 | Not a new bound (1643 already found by BFW2011 per ScheduleOpt) and claimed closed by OptalCP in 2025; the tw… |
| kobon-triangles-lines15 |  | No gap: best known equals the upper bound per OEIS table. Kept because the witness is saved and replayed (sim… |
| kobon-triangles-lines17 |  | No gap: best known equals the upper bound per OEIS table. Kept because the witness is saved and replayed (sim… |
| multicolour-ramsey-lower-cliques3to4 |  | Exact value R(3,3,4)=30 is reported as known (secondary source citing the survey); nothing to beat. |
| bibd-existence-v22-k8-lambda4 |  | Closed: Bilous, Lam, Thiel, Li, van Rees, Radziszowski, Holzmann, Kharaghani, 'There is no 2-(22, 8, 4) Block… |
| other-ca-binary-t3-t4-exact-2510.17596 | 2510.17596 | exact values determined (lower bound meets upper bound); nothing to beat |
| other-ca-failover-2602.23860 | 2602.23860 | asymptotic only; no explicit numeric object |
| other-cd-C12-6-4-exact-2607.23766 | 2607.23766 | exact determination (SAT proof with DRAT/cake_lpr certificates); nothing to beat |
| other-cd-C49-6-5-schonheim-2603.24170 | 2603.24170 | paper says the covering meets the Schönheim bound, so optimal; the lottery-design value is a repository recor… |
| other-cdc-multilevel-2025 | 2508.01258 | algebraic constructions with very large code sizes (typical n>=10); exact pairwise check of explicit subspace… |
| other-cedf-2509.02731 | 2509.02731 | infinite-family existence results, no numeric record |
| other-circle-packing-sum-radii |  | rejected: float-only (tangency-tight optimum; exact rational witness must be strictly feasible and loses the … |
| other-dts-14-4-and-15-4 | 2502.19517 | Paper states these meet the known lower bound (10n for n even, 10n+1 for n odd): optimal, cannot be beaten. |
| other-erdos-discrepancy-C2 |  | rejected: already solved exactly (1160 is proved optimal); AlphaEvolve far below |
| other-flat-polynomials-deg69 |  | rejected: objective is max/min of /p/ on the unit circle; exact certification needs rigorous polynomial bound… |
| other-funsearch-bin-packing |  | rejected: heuristic performance on benchmark distributions, not a mathematical bound |
| other-girth-diameter-cages-2511.21144 | 2511.21144 | results are exact values from exhaustive generation plus asymptotics; no open upper-bound records to beat ide… |
| other-heilbronn-triangle-convex |  | rejected: float-only (optimal configurations are algebraic; min-area over hull of a convex region) |
| other-hexagon-packing |  | rejected: float-only |
| other-infinity-machine-2610.35579 | 2610.35579 | reports only ties/near misses (e.g. 31-input sorting network size 180 tie, 179 failed); no new record. Useful… |
| other-labs-qmts-2511.04553 | 2511.04553 | no new best-known values; only runtime scaling at N where optima are known |
| other-latin-imbalance-2603.08322 | 2603.08322 | bound is tight (matching construction) and Lean-verified; nothing to beat |
| other-matmul-tensor-ranks-alphaevolve |  | rejected here: exact and checkable but belongs to the matrix-multiplication area (board already has 5x5 upper… |
| other-max-min-distance-ratio |  | rejected: float-only (sqrt ratios; tight configurations) |
| other-mols-transitive-2601.22205 | 2601.22205 | sharp theoretical bound; nothing to beat |
| other-mols10-sat-2509.09633 | 2509.09633 | re-verification/enumeration, no bound to beat (3 MOLS(10) remains open but is a decades-old hard problem, not… |
| other-no-k+1-in-line-2607.05255 | 2607.05255 | asymptotic (sufficiently large n), no finite explicit witness |
| other-no4circle-extensible-2609.20447 | 2609.20447 | asymptotic/probabilistic only, no explicit witness or numeric bound |
| other-ooc-v-5-3-1-2610.30003 | 2610.30003 | for 29<=v<=100 values come from Baicheva-Topalova's construction-and-classification table (appears exact); re… |
| other-packing-large-block-2410.22607 | 2410.22607 | exact values (upper bound matched by constructions); nothing to beat |
| other-shf-large-universe-2610.41353 | 2610.41353 | asymptotic only |
| other-sum-difference-C6-GHR | 2511.02864 | Verification infeasible at record scale: current records (N=10^13-digit masked constructions) are certified b… |
| other-tammes-thomson |  | rejected: float-only |
| other-trifferent-2611.33212 | 2611.33212 | asymptotic bounds only (T(n)=Omega(1.162579^n)); no explicit finite-n values in abstract. Small-n T(n) tables… |
| other-turan-r1r-2608.23967 | 2608.23967 | asymptotic/density result; no small-n table or explicit small witnesses |
| other-uncertainty-inequality-C4 |  | rejected: verification needs certified real-root isolation of high-degree polynomials (sympy in reference cod… |
| other-wagner-2021-counterexamples |  | rejected: conjecture refutations (yes/no), not numeric records |
| other-zL-augmented-zarankiewicz | 2605.29658 | niche newly defined quantity (Qi-Cui-Xu 2026) with no independent table or community; data-availability state… |
| other-cwc-dzoba-qubit | 2610.24025 | paper value meets codetables.de upper bound 4: closed, nothing to beat |
| max-clique-instance-instancec2000.5c4000.5manna81… |  | proved optimal already: marked with a star (lower bound confirmed equal to the optimum by exact algorithms) o… |
| other-boolean-nl-balanced-n10-exact |  | settled exactly (492) |
| other-boolean-nl-balanced-n8-exact | 2610.17897 | settled exactly (116); nothing to beat |
| other-boolean-pw-375-tang-maitra |  | no explicit witness (subset B obtained by existence proof) and 2^375-size truth tables are not checkable |
| other-coloring-hycolor-2506.07373 | 2506.07373 | Compares only against three heuristics with a 60 s cutoff, claims no literature records, and publishes no col… |
| other-complete-3ap-free-2606.30186 | 2606.30186 | asymptotic bounds only, no table of specific records |
| other-costas-order-32-33-run3 |  | already in ledger as costas-order-32-33 (lead); not redone this run |
| other-cwc-2603.27639 | 2603.27639 | asymptotic only; no explicit finite witness |
| other-cwc-echols-2608.13906 | 2608.13906 | Headline cells already beaten in Brouwer's table (A(n,8,8) by Lin 2611.03682; A(30,6,6) by Car). Remaining 10… |
| other-empty-hexagon-h6 | 2403.00737 | closed: h(6)=30 (SAT proof, 29-point construction of Overmars); nothing to beat |
| other-equiangular-lines-d14-d41-closed | 2611.34855 | all exact per OEIS A002853 (a(14)=28 ... a(18)=57, a(19)=72, a(20)=90, a(23..41)=276); only d=42 open (see eq… |
| other-fjsp-behnke38-53-closed | 2611.17682 | Paper's schedules meet the current ScheduleOpt lower bounds, so both are optimal (closed by combining the two… |
| other-golomb-ogr29-2609.05421 | 2609.05421 | methods note, no new ruler; it cites an 'upper bound 757' to a malformed arXiv id (2510.0122), well above the… |
| other-golomb-ogr29-run3 |  | already in ledger as golomb-ogr29-2609.05421 (rejected); not redone |
| other-jssp-tai_100_1000-closed | 2611.17682 | Closed at the longest-job bound (530375, 530560, 527101, 526428, 528097) per the paper/repo and ScheduleOpt b… |
| other-local-arcs-2602.23692 | 2602.23692 | asymptotic Omega(q^d) constructions, no specific records |
| other-maxcut-gset-G81-G72-G77 | 2505.18508 | Values are reported as certified optimal for the toroidal graphs (2605.30355 abstract and 2505.18508 text), s… |
| other-qaplib-no-recent-arxiv |  | QAPLIB news page (qaplib.mgi.polymtl.ca) last updated May 2018 (last record: tai100a 21044752 by Shylo, Nov 2… |
| other-rej-2401.16106 | 2401.16106 | asymptotic and non-constructive (random choice); no specific-N sets |
| other-rej-2412.16637 | 2412.16637 | tower-type asymptotic |
| other-rej-2506.13131-444C | 2506.13131 | <4,4,4> 48 over C superseded as target by rational 48 (see mm-444-char0-rank47) |
| other-rej-2512.17718 | 2512.17718 | asymptotic only |
| other-rej-2601.05221 | 2601.05221 | survey, no new numeric bound |
| other-rej-2601.15183 | 2601.15183 | asymptotic |
| other-rej-2602.02155 | 2602.02155 | asymptotic, probabilistic |
| other-rej-2602.05254 | 2602.05254 | small complete caps (minimization of complete caps), no specific numeric record in abstract |
| other-rej-2602.11041 | 2602.11041 | improves the asymptotic exponent of the 6x6 algorithm (2.8075 -> 2.8019) via structural features, not a plain… |
| other-rej-2602.23282 | 2602.23282 | asymptotic/ratio results |
| other-rej-2603.07280-matLB | 2603.07280 | matrix lower bounds <3,3,3> F2 >= 20 etc.: beating needs a new lower-bound certificate, not a witness; gaps (… |
| other-rej-2603.18699 | 2603.18699 | numerical accuracy/growth factor result, rank unchanged (48); no new combinatorial bound |
| other-rej-2604.11030 | 2604.11030 | closed-form/conjecture results; small exact SAT values, no open explicit record |
| other-rej-2605.03181 | 2605.03181 | asymptotic |
| other-rej-2605.04105 | 2605.04105 | asymptotic |
| other-rej-2605.25843 | 2605.25843 | asymptotic only |
| other-rej-2606.02541 | 2606.02541 | asymptotic, no finite witness |
| other-rej-2606.04016 | 2606.04016 | r_3(212)>=43 is trivial from r_3(211)=43 (monotonicity); no new exact value |
| other-rej-2607.07931 | 2607.07931 | abstract gives no specific records; not followed further |
| other-rej-2608.20824 | 2608.20824 | asymptotic w(k) >= (1-o(1)) k 2^(k-1); explicit product-of-Berlekamp colourings exist but no specific-k value… |
| other-rej-2609.31798 | 2609.31798 | asymptotic |
| other-rej-2610.13905 | 2610.13905 | approximate / floating-point algorithm, not an exact bound |
| other-rej-2610.36648 | 2610.36648 | upper-bound proof (SAT+Lean), not a construction; note: R(3,3,3,3) now 51..60 - lower bound 51 (Chung 1973) u… |
| other-rej-2611.31155 | 2611.31155 | dataset of rank-23 schemes; no new numeric bound (useful as seed pool for mm-333-additions55) |
| other-rm19-covering-radius-exact | 2610.17871 | settled exactly (242; also arXiv 2611.00890); balanced 242 known since 2009, so balanced n=9 is settled too |
| other-sidon-dobbertin-2611.18907 | 2611.18907 | asymptotic family; at m=2 (F_2^19) gives 552, equal to Czerwinski-Pott; no new value at any t <= 21 |
| other-superperm-construction-2505.09628 | 2505.09628 | algorithmic (memory) result, no length record; records live on the Superpermutation Almanac (see superperm-n7… |
| qap-instance-instancetho40wil50tai50btai60b | 2612.09816 | proved optimal already: the abstract of arXiv:2612.09816 says it proves optimality for tho40 (240,516), wil50… |

