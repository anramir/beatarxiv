# BeatArXiv scout

A ledger of explicit, machine-checkable bounds for BeatArXiv: problems to throw compute at. Scouting only, no solving.

Files
- ledger.md: readable table. Vetted first, ranked by attractiveness (5 = small gap, cheap exact check, compute likely helps), then by gap ratio.
- ledger.jsonl: one record per problem, with the paper's value and location, best known value anywhere and its source, the other side of the bound, next target, witness location, a checker plan for a stdlib verify.py, licence, and every source checked with date and URL.
- raw/*.jsonl: what each scouting run wrote. Never edit an old raw file; add a new one.
- tools/merge.py: rebuilds ledger.jsonl and ledger.md from raw/ (`python3 -I tools/merge.py <this folder>`).
- runs.md: dated log of each run (searched, added, rejected, access limits).
- worker-brief.md: the vetting bar and record format every run follows.
- routine-prompt.md: the prompt for the hourly scouting routine.

Problem identity
Each record has `problem` = {family, params} and a `problem_id` built from it (e.g. constant-weight-code-n29-d6-w5-q2, ramsey-s6-t8), plus `xrefs` (arxiv, OEIS, Brouwer cell, codetables URL, survey) and `symmetry` notes (A(n,d,w)=A(n,d,n-w); R(s,t)=R(t,s); <n,m,p> permutations). Lower and upper bounds of one problem are one record with `sides.lower` / `sides.upper`. Duplicates found by two runs are merged and the other id kept in `aliases`. This follows the problem-identity direction under discussion for the BeatArXiv repo; the family names are a first draft.

Status meanings
- vetted: bound read in the paper itself, the cited baseline opened, a search for equal or better values done (tables, OEIS, later papers), and an exact stdlib check is possible. Witnesses were not all re-checked here (see runs.md).
- lead: something on that list is missing; `todo` says what.
- rejected: with `reason`, so later runs skip it.
- already-on-board: checks on the five board problems.
