# Verification & Trust Model (`beatarxiv/beatarxiv`)

Every benchmark in `beatarxiv` pairs a cited arXiv preprint with a maintainer-owned, zero-dependency
Python 3.10+ verifier (`papers/<id>/verify.py`).

## Rules for Accepted Bound Improvements

1. **Exact arithmetic / deterministic checks only:** Solver timeouts, unverified heuristics, or
   floating-point approximations without rigorous enclosures never count as verified bounds.
2. **Active under `python -O`:** Neither `verify.py` nor its `--self-test` rejection controls may
   rely on `assert` statements for validation.
3. **SHA-256 pinned baselines (`data/pins.json`):** Reference tables and prior-record witnesses
   are checksum-pinned and verified by `scripts/validate.py`.
4. **Allow-listed PR scope:** `scripts/check_pr_guard.py` runs from the trusted base commit.
   Alex (queelius) and Pico (piiiico) can maintain protected files from a branch in this repository
   or their own fork. CI identifies them by GitHub account ID. Alias checks, verifier replay, the site
   build, and tests still run. Either maintainer can finish a passing PR without an owner sign-off.
   An outside PR may only add or modify `papers/<id>/paper.json`, `papers/<id>/README.md`,
   `CONTRIBUTORS.md`, and the author's own `profiles/<login>.json`; add (never modify)
   `papers/<id>/submissions/*.json`; in a new paper folder also add `verify.py` and `data/*.json`;
   and add (never modify) a `families/<family>.json`.
   Everything else is blocked, as are deletions, renames, and executable files. These fields of
   an existing `paper.json` are locked: `arxiv_id`, `arxiv_url`, `primary_doi`, `title`,
   `authors`, `published_date`, `verification`, `non_claims`, `bound.paper_baseline`,
   `bound.direction`, `bound.metric_name`, `problem`, `aliases`, `scouted_by`, `formalized_by`,
   `audited_by`, `bound.opposite_bound`, `bound.opposite_bound_label`, `bound.known_exact`, and
   `author_note`.
   `verified_improvements` and `literature_records` are append-only on existing papers (existing
   entries must remain verbatim as an unmodified prefix). `status` may move between `open` and
   `beaten` with the records, but only a maintainer may set or clear `closed`.
5. **Two trust tiers & safe auto-merge:** Because running untrusted PR code carries risk, `ci.yml`
   runs strictly on `pull_request`/`push` with `contents: read` and zero secrets.
   - **Tier 1 (data-only PRs on existing benchmarks — beats, literature records, provenance):**
     Once `CI` passes (verifying the witness against the locked `verify.py` and SHA-256 pinned data),
     `.github/workflows/auto-merge.yml` runs strictly from trusted `main` via `workflow_run` (zero
     PR checkout), verifies every changed file is Tier 1 data-only and non-stale against `main`,
     squash-merges pinned to the verified head SHA, and triggers `pages.yml`.
   - **Tier 2 (new benchmarks adding `verify.py`, `data/*.json`, or `families/*.json`):**
     PRs may be opened autonomously, but merge is gated on Audit/maintainer review in a
     credential-free sandbox.
   - **Defense-in-depth for verifier execution (static AST gate + offline container sandbox):**
     Before any verifier executes in CI, `python3 -I -B scripts/ast_audit.py` statically parses
     every `papers/*/verify.py` with `ast.parse` and enforces a strict pure-math/data/CLI stdlib
     import allow-list (blocking `os`, `subprocess`, `socket`, `urllib`, `ctypes`, `importlib`,
     `builtins`, etc.), while rejecting dangerous builtins (`eval`, `exec`, `compile`,
     `__import__`, `globals`, `locals`, `vars`, `breakpoint`, `input`), `assert` statements,
     and filesystem write calls (`Path.write_text`, `Path.write_bytes`, `Path.unlink`,
     `Path.mkdir`, and non-read-only `open(...)` modes). CI then runs
     `scripts/validate.py --verifiers` inside a locked-down `python:3.12-slim` Docker container
     (`--network=none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m --cap-drop=ALL
     --security-opt=no-new-privileges --pids-limit=64 --memory=1g` with the repo bind-mounted
     read-only at `/repo:ro`). Maintainers and auditors can run the same two-stage gate locally
     via `bash scripts/sandbox_verify.sh` (full repository) or
     `bash scripts/sandbox_verify.sh papers/<id>/verify.py [args...]` (single verifier).
6. **Epistemic honesty:** Improvements are scoped strictly against the pinned arXiv baseline and
   published table; verified finite certificates do not claim journal peer review.
7. **Derived frontier:** `bound.best_verified`, `bound.next_target`, and `status` must equal the
   values derived from the paper baseline, `literature_records`, `verified_improvements`, and
   the optional `bound.target_step` (`scripts/sync_frontier.py` writes them). Every record's
   witness is replayed, and a verified improvement must strictly beat everything recorded on or
   before its date.
8. **Record-aware checks:** a verifier's `--require-improvement` flag compares with the pinned
   paper baseline only. `scripts/check_witness.py <id> <witness.json>` runs the verifier as CI
   does and compares the result with the live record.
9. **Documented witness formats:** `verification.witness_format` describes the JSON a verifier
   expects, and CI replays `verification.witness_example` to prove the example is accepted.
10. **Derived problem ids & normalization:** each benchmark names a family and normalized
    integer or enum parameters (`problem`), and CI recomputes its id from them (RFC 0002).
    Family parameter parity and cross-parameter constraints (e.g., `w <= n // 2` and even `d`
    for constant-weight codes) are enforced by `scripts/validate.py`. Ids and aliases are unique,
    `scripts/check_pr_guard.py` enforces alias immutability against `base_sha` so no existing id
    or alias can ever stop resolving, each outside identifier in `xrefs` names at most one
    benchmark, and every `relations` edge is sourced and points at an existing benchmark.
11. **Pinned baseline witnesses for new benchmarks:** every new benchmark must include a pinned,
    replayed baseline witness in `data/` (checksummed in `data/pins.json` and referenced by
    `verification.witness_example`).
12. **Witness size cap (~1 MB soft cap):** keep committed witness JSON files under ~1 MB by using
    compact exact encodings (e.g., integer bitmasks, index lists, or algebraic generators).
13. **Simultaneous beat tie-break:** when two valid PRs independently beat the same frontier,
    the first valid PR opened wins First Blood credit; independent simultaneous beats are noted.
