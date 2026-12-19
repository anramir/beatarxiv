"""Unit tests for P0 and P1 security, schema, validator, PR-guard, and workflow fixes."""

from __future__ import annotations

import copy
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import check_pr_guard  # noqa: E402
import schema_lite  # noqa: E402
import validate  # noqa: E402


def _base_paper() -> dict:
    """Return a clean, schema-valid paper record fixture."""
    return {
        "id": "demo-bound-n5",
        "problem": {"family": "demo-bound", "params": {"n": 5}},
        "primary_doi": "10.5281/zenodo.1234567",
        "title": "Demo Bound Benchmark for Unit Tests",
        "authors": ["Ada Lovelace"],
        "published_date": "2026-12-01",
        "category": "math.CO",
        "status": "open",
        "summary": "A minimal schema-valid benchmark record used for validator unit testing.",
        "bound": {
            "metric_name": "size",
            "direction": "maximize",
            "paper_baseline": 10,
            "best_verified": 10,
            "next_target": 11,
            "baseline_label": "Paper baseline 10",
            "target_description": "Find a construction of size >= 11.",
        },
        "verification": {
            "kind": "executable-verifier",
            "verifier": "verify.py",
            "pins": "data/pins.json",
            "witness_format": "JSON object with integer array 'items'.",
            "witness_example": "data/baseline.json",
        },
        "non_claims": [
            "Verified finite witness only; not formal journal peer review."
        ],
        "tags": ["combinatorics", "demo"],
        "source_attribution": {
            "origin": "Zenodo record",
            "license": "CC-BY-4.0",
            "url": "https://doi.org/10.5281/zenodo.1234567",
        },
        "verified_improvements": [],
    }


# --- P0-1: Unwitnessed literature_records and source_url validation ----------


def test_p0_1_unwitnessed_literature_record_rejected() -> None:
    doc = _base_paper()
    doc["status"] = "beaten"
    doc["bound"].update(best_verified=15, next_target=16)
    doc["literature_records"] = [
        {
            "author": "Jane Doe",
            "date": "2025-05-01",
            "metric_value": 15,
            "summary": "Claimed published bound without any witness file.",
            "source_url": "https://example.org/paper",
        }
    ]
    errs = validate.validate_paper_data(doc, doc["id"])
    assert any("artifact" in e for e in errs), errs

    # Explicit null artifact is also rejected.
    doc["literature_records"][0]["artifact"] = None
    errs_null = validate.validate_paper_data(doc, doc["id"])
    assert any("artifact" in e for e in errs_null), errs_null

    # Path traversal in artifact is rejected.
    doc["literature_records"][0]["artifact"] = "../escape.json"
    errs_esc = validate.validate_paper_data(doc, doc["id"])
    assert any("artifact" in e for e in errs_esc), errs_esc

    # Invalid source_url scheme is rejected.
    doc["literature_records"][0]["artifact"] = "submissions/doe_15.json"
    doc["literature_records"][0]["source_url"] = "javascript:alert(1)"
    errs_url = validate.validate_paper_data(doc, doc["id"])
    assert any("source_url" in e for e in errs_url), errs_url

    # Valid witness + valid https source_url passes.
    doc["literature_records"][0]["source_url"] = "https://example.org/paper"
    assert validate.validate_paper_data(doc, doc["id"]) == []


# --- P0-2 & P1-16: PR guard credit protection, append-only history, merge-base


class _GitFixture:
    def __init__(self, root: Path) -> None:
        self.root = root
        root.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True
        ).stdout.strip()

    def write(self, rel: str, content: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def commit(self, msg: str) -> str:
        self.git("add", "-A")
        self.git("commit", "-qm", msg)
        return self.git("rev-parse", "HEAD")


def test_p0_2_pr_guard_locks_roles_history_and_existing_submissions(tmp_path: Path) -> None:
    repo = _GitFixture(tmp_path / "repo")
    base_doc = {
        "id": "demo-n5",
        "status": "beaten",
        "scouted_by": {"contributor": "Alice", "handle": "alice", "date": "2026-12-01"},
        "formalized_by": {"contributor": "Bob", "handle": "bob", "date": "2026-12-02"},
        "audited_by": {"contributor": "Carol", "handle": "carol", "date": "2026-12-03"},
        "bound": {"paper_baseline": 10, "direction": "maximize", "metric_name": "n", "best_verified": 12, "next_target": 13},
        "verified_improvements": [
            {"contributor": "Alice", "handle": "alice", "date": "2026-12-05", "metric_value": 12, "summary": "Beat 12.", "artifact": "submissions/alice_12.json"}
        ],
        "literature_records": [
            {"author": "Orig", "date": "2024-01-01", "metric_value": 11, "summary": "Pub 11.", "source_url": "https://example.org/11", "artifact": "submissions/orig_11.json"}
        ],
    }
    repo.write("papers/demo-n5/paper.json", json.dumps(base_doc, indent=2) + "\n")
    repo.write("papers/demo-n5/submissions/alice_12.json", '{"v": 12}\n')
    repo.write("papers/demo-n5/submissions/orig_11.json", '{"v": 11}\n')
    base = repo.commit("base")

    # 1. Valid append-only beat + new submission passes.
    repo.git("checkout", "-qb", "valid-append", base)
    good = copy.deepcopy(base_doc)
    good["bound"].update(best_verified=13, next_target=14)
    good["verified_improvements"].append(
        {"contributor": "Mallory", "handle": "mallory", "date": "2026-12-06", "metric_value": 13, "summary": "Beat 13.", "artifact": "submissions/mallory_13.json"}
    )
    repo.write("papers/demo-n5/paper.json", json.dumps(good, indent=2) + "\n")
    repo.write("papers/demo-n5/submissions/mallory_13.json", '{"v": 13}\n')
    assert check_pr_guard.check_protected_paths(repo.root, base, repo.commit("append")) == []

    # 2. Tampering with scouted_by / formalized_by / audited_by is rejected.
    for role in ("scouted_by", "formalized_by", "audited_by"):
        repo.git("checkout", "-qb", f"steal-{role}", base)
        tampered = copy.deepcopy(base_doc)
        tampered[role] = {"contributor": "Mallory", "handle": "mallory", "date": "2026-12-09"}
        repo.write("papers/demo-n5/paper.json", json.dumps(tampered, indent=2) + "\n")
        errs = check_pr_guard.check_protected_paths(repo.root, base, repo.commit(f"steal {role}"))
        assert any("protected fields" in e for e in errs), (role, errs)

    # 3. Rewriting contributor handle in existing verified_improvements is rejected.
    repo.git("checkout", "-qb", "rewrite-vi", base)
    tampered = copy.deepcopy(base_doc)
    tampered["verified_improvements"][0]["handle"] = "mallory"
    repo.write("papers/demo-n5/paper.json", json.dumps(tampered, indent=2) + "\n")
    errs = check_pr_guard.check_protected_paths(repo.root, base, repo.commit("rewrite vi"))
    assert any("verified_improvements" in e and "append-only" in e for e in errs), errs

    # 4. Deleting an existing literature_records entry is rejected.
    repo.git("checkout", "-qb", "delete-lit", base)
    tampered = copy.deepcopy(base_doc)
    tampered["literature_records"] = []
    repo.write("papers/demo-n5/paper.json", json.dumps(tampered, indent=2) + "\n")
    errs = check_pr_guard.check_protected_paths(repo.root, base, repo.commit("delete lit"))
    assert any("literature_records" in e and "append-only" in e for e in errs), errs

    # 5. Modifying an existing submission JSON is rejected.
    repo.git("checkout", "-qb", "modify-sub", base)
    repo.write("papers/demo-n5/submissions/alice_12.json", '{"v": 999}\n')
    errs = check_pr_guard.check_protected_paths(repo.root, base, repo.commit("modify sub"))
    assert any("submissions/alice_12.json" in e for e in errs), errs


def test_p1_16_pr_guard_handles_divergent_main_via_merge_base(tmp_path: Path) -> None:
    repo = _GitFixture(tmp_path / "divergent")
    doc_a = {"id": "demo-a", "aliases": ["old-a"], "status": "open", "bound": {"paper_baseline": 1, "direction": "maximize", "metric_name": "n"}, "verified_improvements": []}
    doc_b = {"id": "demo-b", "status": "open", "bound": {"paper_baseline": 5, "direction": "maximize", "metric_name": "n"}, "verified_improvements": []}
    repo.write("papers/demo-a/paper.json", json.dumps(doc_a) + "\n")
    repo.write("papers/demo-b/paper.json", json.dumps(doc_b) + "\n")
    m0 = repo.commit("M0: initial main")

    # PR branches from M0 and appends a beat to demo-a.
    repo.git("checkout", "-qb", "pr-branch", m0)
    doc_a2 = copy.deepcopy(doc_a)
    doc_a2["status"] = "beaten"
    doc_a2["verified_improvements"] = [{"metric_value": 2, "artifact": "submissions/x_2.json"}]
    repo.write("papers/demo-a/paper.json", json.dumps(doc_a2) + "\n")
    repo.write("papers/demo-a/submissions/x_2.json", "{}\n")
    pr_head = repo.commit("PR: beat demo-a")

    # Meanwhile main advances to M1: adds demo-c and edits demo-b's protected field.
    repo.git("checkout", "main")
    doc_b2 = copy.deepcopy(doc_b)
    doc_b2["bound"]["opposite_bound"] = 10
    repo.write("papers/demo-b/paper.json", json.dumps(doc_b2) + "\n")
    repo.write("papers/demo-c/paper.json", json.dumps({"id": "demo-c", "status": "open"}) + "\n")
    m1 = repo.commit("M1: main adds demo-c and updates demo-b")

    # Guard must compare against merge-base M0 so the unrelated PR is NOT falsely rejected.
    assert check_pr_guard.check_alias_immutability(repo.root, m1, pr_head) == []
    assert check_pr_guard.check_protected_paths(repo.root, m1, pr_head) == []

    # Adversarial stale PR from M0 trying to inject verify.py into demo-c (now on M1) IS rejected.
    repo.git("checkout", "-qb", "adversarial-stale", m0)
    repo.write("papers/demo-c/verify.py", "# rogue\n")
    stale_head = repo.commit("stale overwrite demo-c")
    errs = check_pr_guard.check_protected_paths(repo.root, m1, stale_head)
    assert any("papers/demo-c/verify.py" in e for e in errs), errs


# --- P0-3, P1-15, P1-17: Workflow security invariants ------------------------


def test_p0_3_p1_15_p1_17_workflow_hardening() -> None:
    wf_dir = REPO_ROOT / ".github" / "workflows"
    ci_text = (wf_dir / "ci.yml").read_text(encoding="utf-8")
    am_text = (wf_dir / "auto-merge.yml").read_text(encoding="utf-8")
    pages_text = (wf_dir / "pages.yml").read_text(encoding="utf-8")

    # ci.yml: persist-credentials: false and ci-verified-meta upload.
    assert ci_text.count("persist-credentials: false") >= 2
    assert "ci-verified-meta" in ci_text
    assert "merge_base" in ci_text
    assert "actions/upload-artifact@v4" in ci_text

    # auto-merge.yml: downloads ci-verified-meta, checks live main SHA == tested_base_sha,
    # rejects modified submissions, per-head concurrency group, fails on pages dispatch error.
    assert "ci-verified-meta" in am_text
    assert "git/ref/heads/main" in am_text
    assert "current_main_sha != tested_base_sha" in am_text
    assert 'status != "added"' in am_text
    assert "group: auto-merge-${{ github.event.workflow_run.head_sha }}" in am_text
    assert "::warning::Failed to dispatch pages.yml" not in am_text
    assert "sys.exit(deploy.returncode)" in am_text

    # pages.yml: split into read-only build job and deploy-only job with pages:write/id-token:write.
    assert "build:" in pages_text and "deploy:" in pages_text
    build_section, deploy_section = pages_text.split("  deploy:", 1)
    assert "persist-credentials: false" in build_section
    assert "pages: write" not in build_section
    assert "id-token: write" not in build_section
    assert "needs: build" in deploy_section
    assert "pages: write" in deploy_section
    assert "id-token: write" in deploy_section
    assert "actions/deploy-pages@v4" in deploy_section
    assert "validate.py" not in deploy_section


# --- P1-8 & P2-7: schema_lite equality/uniqueItems + full schema validation --


def test_p1_8_schema_lite_bool_int_and_unique_items() -> None:
    assert schema_lite.validate(True, {"enum": [1]}) != []
    assert schema_lite.validate(False, {"enum": [0]}) != []
    assert schema_lite.validate(True, {"const": 1}) != []
    assert schema_lite.validate(1, {"enum": [1]}) == []
    assert schema_lite.validate(1.0, {"enum": [1]}) == []
    assert schema_lite.validate([1, 1.0], {"type": "array", "uniqueItems": True}) != []
    assert schema_lite.validate([True, 1], {"type": "array", "uniqueItems": True}) == []
    assert schema_lite.validate([True, True], {"type": "array", "uniqueItems": True}) != []
    assert schema_lite.validate(float("nan"), {"type": "number"}) != []
    assert schema_lite.validate(float("inf"), {"type": "number"}) != []


def test_p1_8_full_schema_enforced_in_validate_paper_data() -> None:
    doc = _base_paper()
    doc["non_claims"] = ["x" * 241]
    errs = validate.validate_paper_data(doc, doc["id"])
    assert any("longer than 240 characters" in e for e in errs), errs


# --- P1-9: executable-verifier requires verification.pins --------------------


def test_p1_9_executable_verifier_requires_pins(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
    shutil.copytree(REPO_ROOT / "families", root / "families")
    pdir = root / "papers" / "schur-k6"
    shutil.copytree(REPO_ROOT / "papers" / "schur-k6", pdir)
    pjson = pdir / "paper.json"
    data = json.loads(pjson.read_text(encoding="utf-8"))
    del data["verification"]["pins"]
    pjson.write_text(json.dumps(data), encoding="utf-8")

    errs = validate.validate_repo(root, run_verifiers=False)
    assert any("need verification.pins" in e for e in errs), errs


# --- P1-10: finite numbers & strict JSON parsing (duplicate keys / NaN / Inf)


def test_p1_10_finite_numbers_and_strict_json(tmp_path: Path) -> None:
    assert validate._is_num(42) is True
    assert validate._is_num(10**500) is True
    assert validate._is_num(3.5) is True
    assert validate._is_num(True) is False
    assert validate._is_num(float("nan")) is False
    assert validate._is_num(float("inf")) is False
    assert validate._is_num(float("-inf")) is False

    for bad in ('{"a": 1, "a": 2}', '{"x": NaN}', '{"x": Infinity}', '{"x": -Infinity}', '{"x": 1e400}'):
        with pytest.raises(validate.StrictJSONError):
            validate.load_json_strict(bad)

    # Duplicate keys in paper.json rejected by validate_repo.
    root = tmp_path / "dup"
    shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
    shutil.copytree(REPO_ROOT / "families", root / "families")
    pdir = root / "papers" / "demo-n5"
    pdir.mkdir(parents=True)
    (pdir / "README.md").write_text("# demo\n", encoding="utf-8")
    (pdir / "paper.json").write_text('{"id": "demo-n5", "id": "demo-n5"}\n', encoding="utf-8")
    errs = validate.validate_repo(root, run_verifiers=False)
    assert any("duplicate JSON key" in e for e in errs), errs

    # Non-finite float in paper dict rejected by validate_paper_data.
    doc = _base_paper()
    doc["bound"]["target_step"] = math.inf
    errs_inf = validate.validate_paper_data(doc, doc["id"])
    assert any("target_step" in e for e in errs_inf), errs_inf


# --- P1-11: Unhashable values and non-dict roots never crash -----------------


def test_p1_11_malformed_unhashable_and_nondict_do_not_crash(tmp_path: Path) -> None:
    for root_val in ([], "hello", 123, None):
        errs = validate.validate_paper_data(root_val, "demo-bound-n5")
        assert errs == ["root must be a JSON object"]

    doc = _base_paper()
    doc["status"] = []
    doc["bound"]["direction"] = {}
    doc["verification"]["kind"] = []
    doc["tags"] = [{"bad": 1}]
    doc["sources"] = [{"kind": [], "label": "x", "url": "https://example.org"}]
    errs = validate.validate_paper_data(doc, doc["id"])
    assert errs, "expected validation errors for unhashable fields"

    # Non-dict root in validate_repo reports an error instead of AttributeError.
    root = tmp_path / "nondict"
    shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
    (root / "families").mkdir()
    pdir = root / "papers" / "demo-n5"
    pdir.mkdir(parents=True)
    (pdir / "README.md").write_text("# demo\n", encoding="utf-8")
    (pdir / "paper.json").write_text("[]\n", encoding="utf-8")
    repo_errs = validate.validate_repo(root, run_verifiers=False)
    assert any("root must be a JSON object" in e for e in repo_errs), repo_errs


# --- P1-12: Closed frontier, same-day beats, real calendar dates -------------


def test_p1_12_closed_frontier_and_known_exact() -> None:
    doc = _base_paper()
    doc["status"] = "closed"
    doc["bound"].update(
        paper_baseline=23,
        best_verified=23,
        next_target=23,
        opposite_bound=23,
        opposite_bound_label="Exact lower bound 23",
        known_exact=True,
    )
    assert validate.derive_frontier(doc) == {"best_verified": 23, "next_target": 23, "status": "closed"}
    assert validate.validate_paper_data(doc, doc["id"]) == []

    # A closed paper whose next_target moves past best_verified is rejected.
    doc["bound"]["next_target"] = 24
    errs = validate.check_frontier(doc)
    assert any("next_target" in e and "closed" in e for e in errs), errs


def test_p1_12_same_day_beats_and_calendar_dates() -> None:
    doc = _base_paper()
    doc["status"] = "beaten"
    doc["bound"].update(best_verified=12, next_target=13)
    doc["verified_improvements"] = [
        {"contributor": "A", "handle": "a", "date": "2026-12-10", "metric_value": 11, "summary": "First beat 11.", "artifact": "submissions/a_11.json"},
        {"contributor": "B", "handle": "b", "date": "2026-12-10", "metric_value": 12, "summary": "Second beat 12.", "artifact": "submissions/b_12.json"},
    ]
    assert validate.validate_paper_data(doc, doc["id"]) == []

    # Reversed same-day order (12 then 11) must be rejected.
    doc_rev = copy.deepcopy(doc)
    doc_rev["verified_improvements"].reverse()
    assert any("does not strictly beat" in e for e in validate.check_frontier(doc_rev))

    # Same-day tie (11 then 11) must be rejected.
    doc_tie = copy.deepcopy(doc)
    doc_tie["bound"].update(best_verified=11, next_target=12)
    doc_tie["verified_improvements"][1]["metric_value"] = 11
    assert any("does not strictly beat" in e for e in validate.check_frontier(doc_tie))

    # Impossible calendar dates rejected.
    doc_bad_date = _base_paper()
    doc_bad_date["published_date"] = "2026-02-30"
    assert any("calendar date" in e for e in validate.validate_paper_data(doc_bad_date, doc_bad_date["id"]))


# --- P1-14: Duplicate literature_records rejected ----------------------------


def test_p1_14_duplicate_literature_records_rejected() -> None:
    rec1 = {
        "author": "Jane Doe",
        "date": "2024-05-01",
        "metric_value": 12,
        "summary": "Published bound 12.",
        "source_url": "https://example.org/doe",
        "artifact": "submissions/doe_12.json",
    }
    doc = _base_paper()
    doc["status"] = "beaten"
    doc["bound"].update(best_verified=12, next_target=13)
    doc["literature_records"] = [rec1, copy.deepcopy(rec1)]
    errs = validate.validate_paper_data(doc, doc["id"])
    assert any("duplicates" in e for e in errs), errs

    # Different artifact filename but same source_url + metric_value is still a duplicate.
    rec2 = copy.deepcopy(rec1)
    rec2["artifact"] = "submissions/doe_12_copy.json"
    rec2["author"] = "J. Doe"
    doc["literature_records"] = [rec1, rec2]
    errs2 = validate.validate_paper_data(doc, doc["id"])
    assert any("duplicates" in e for e in errs2), errs2


# --- P1-18: Optional difficulty allowed --------------------------------------


def test_p1_18_optional_difficulty_omitted_is_valid() -> None:
    doc = _base_paper()
    assert "difficulty" not in doc
    assert validate.validate_paper_data(doc, doc["id"]) == []


# --- P1-19: Privacy scanner redacts matched secrets --------------------------


def test_p1_19_privacy_scanner_redacts_secrets(tmp_path: Path) -> None:
    fake_token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2"
    leak = tmp_path / "notes.txt"
    leak.write_text(f"line1\ntoken={fake_token}\n", encoding="utf-8")
    errs = validate.check_privacy_and_secrets(tmp_path)
    assert len(errs) == 1
    assert "notes.txt:2: potential GitHub personal token leak (redacted, 28 chars)" == errs[0]
    assert fake_token not in errs[0]


# --- P1-20: Verifier stdout/stderr separation & strict JSON ------------------


def test_p1_20_verifier_stream_separation_and_strict_json(tmp_path: Path) -> None:
    # 1. JSON only on stderr must fail parse_verifier_metric(stdout).
    v_stderr = tmp_path / "v_stderr.py"
    v_stderr.write_text(
        'import sys; print(\'{"verified": true, "metric_value": 42}\', file=sys.stderr)\n',
        encoding="utf-8",
    )
    rc, stdout, stderr, timed_out = validate.run_verifier(v_stderr, tmp_path, [], timeout=10)
    assert rc == 0 and not timed_out and stdout == "" and "42" in stderr
    val, reason = validate.parse_verifier_metric(stdout)
    assert val is None and reason

    # 2. Trailing non-JSON garbage or two JSON objects on stdout must fail.
    val2, reason2 = validate.parse_verifier_metric('{"verified": true, "metric_value": 42} extra')
    assert val2 is None and reason2
    val3, reason3 = validate.parse_verifier_metric('{"verified": true, "metric_value": 1}{"verified": true, "metric_value": 2}')
    assert val3 is None and reason3

    # 3. Clean JSON on stdout with diagnostic text on stderr succeeds.
    v_good = tmp_path / "v_good.py"
    v_good.write_text(
        'import sys; print("debug note", file=sys.stderr); print(\'{"verified": true, "metric_value": 42}\')\n',
        encoding="utf-8",
    )
    rc, stdout, stderr, timed_out = validate.run_verifier(v_good, tmp_path, [], timeout=10)
    assert rc == 0 and not timed_out and stderr == "debug note"
    assert validate.parse_verifier_metric(stdout) == (42, "")


# --- Issue #68: Backfilled earlier-dated literature record chronology --------


def test_issue_68_backfilled_literature_record_preserves_historical_beats() -> None:
    doc = _base_paper()
    doc["status"] = "beaten"
    doc["bound"].update(paper_baseline=3621, best_verified=3920, next_target=3921)
    doc["literature_records"] = [
        {
            "author": "Scott Schubr",
            "date": "2026-12-05",
            "metric_value": 3920,
            "summary": "Earlier published coloring backfilled after historical beats.",
            "source_url": "https://example.org/schubr-3920",
            "artifact": "submissions/schubr_3920.json",
            "reported_by": {"contributor": "Alice", "handle": "alice", "date": "2026-12-19"},
        }
    ]
    doc["verified_improvements"] = [
        {
            "contributor": "Bob",
            "handle": "bob",
            "date": "2026-12-10",
            "metric_value": 3683,
            "summary": "Historical beat submitted before the literature backfill.",
            "artifact": "submissions/bob_3683.json",
        },
        {
            "contributor": "Bob",
            "handle": "bob",
            "date": "2026-12-11",
            "metric_value": 3732,
            "summary": "Second historical beat submitted before the literature backfill.",
            "artifact": "submissions/bob_3732.json",
        },
    ]
    # Backfilled literature record updates best_verified cleanly without rejecting historical beats.
    assert validate.derive_frontier(doc) == {"best_verified": 3920, "next_target": 3921, "status": "beaten"}
    assert validate.validate_paper_data(doc, doc["id"]) == []

    # A new beat submitted on or after reported_by.date that fails to beat 3920 is rejected.
    for sub_date in ("2026-12-19", "2026-12-20"):
        doc_stale = copy.deepcopy(doc)
        doc_stale["verified_improvements"].append(
            {
                "contributor": "Carol",
                "handle": "carol",
                "date": sub_date,
                "metric_value": 3800,
                "summary": "Beat submitted after backfill that fails to beat 3920.",
                "artifact": "submissions/carol_3800.json",
            }
        )
        errs = validate.check_frontier(doc_stale)
        assert any("does not strictly beat" in e and "3920" in e for e in errs), (sub_date, errs)

    # A new beat submitted after reported_by.date that strictly beats 3920 is accepted.
    doc_new = copy.deepcopy(doc)
    doc_new["bound"].update(best_verified=3921, next_target=3922)
    doc_new["verified_improvements"].append(
        {
            "contributor": "Carol",
            "handle": "carol",
            "date": "2026-12-20",
            "metric_value": 3921,
            "summary": "Strictly beats the backfilled literature record.",
            "artifact": "submissions/carol_3921.json",
        }
    )
    assert validate.validate_paper_data(doc_new, doc_new["id"]) == []


# --- Optional maintainer-vetted author_note ----------------------------------


def test_author_note_validation_guard_and_safe_rendering(tmp_path: Path) -> None:
    import build_site
    import problem_pages

    # 1. Valid minimal and full author_note pass validation.
    doc = _base_paper()
    doc["author_note"] = {
        "author": "Oleg Fedorenko",
        "date": "2026-12-19",
        "text": "See our repository for the full certified upper-bound proof and <exact> verification logs.",
    }
    assert validate.validate_paper_data(doc, doc["id"]) == []

    doc["author_note"]["handle"] = "Oleg-Fedorenko"
    doc["author_note"]["url"] = "https://github.com/Oleg-Fedorenko/zarankiewicz-13x19"
    assert validate.validate_paper_data(doc, doc["id"]) == []

    # 2. Invalid author_note fields are rejected.
    bad_long = copy.deepcopy(doc)
    bad_long["author_note"]["text"] = "x" * 501
    assert any("500" in e for e in validate.validate_paper_data(bad_long, bad_long["id"]))

    bad_blank = copy.deepcopy(doc)
    bad_blank["author_note"]["text"] = "     "
    assert any("author_note.text" in e for e in validate.validate_paper_data(bad_blank, bad_blank["id"]))

    bad_date = copy.deepcopy(doc)
    bad_date["author_note"]["date"] = "2026-02-30"
    assert any("author_note.date" in e for e in validate.validate_paper_data(bad_date, bad_date["id"]))

    for bad_url in ("http://example.org/note", "javascript:alert(1)"):
        bad = copy.deepcopy(doc)
        bad["author_note"]["url"] = bad_url
        assert any("url" in e for e in validate.validate_paper_data(bad, bad["id"])), bad_url

    bad_handle = copy.deepcopy(doc)
    bad_handle["author_note"]["handle"] = "../evil"
    assert any("handle" in e for e in validate.validate_paper_data(bad_handle, bad_handle["id"]))

    bad_extra = copy.deepcopy(doc)
    bad_extra["author_note"]["extra"] = "nope"
    assert any("unexpected key" in e for e in validate.validate_paper_data(bad_extra, bad_extra["id"]))

    # 3. PR guard locks author_note against outside PR additions/modifications.
    assert "author_note" in check_pr_guard.PROTECTED_PAPER_FIELDS
    repo = _GitFixture(tmp_path / "author-note-guard")
    base_doc = _base_paper()
    repo.write("papers/demo-bound-n5/paper.json", json.dumps(base_doc, indent=2) + "\n")
    base_sha = repo.commit("base")

    repo.git("checkout", "-qb", "inject-author-note", base_sha)
    repo.write("papers/demo-bound-n5/paper.json", json.dumps(doc, indent=2) + "\n")
    errs = check_pr_guard.check_protected_paths(repo.root, base_sha, repo.commit("add author_note"))
    assert any("protected fields" in e for e in errs), errs

    # 4. Rendering escapes HTML on problem pages & scoreboard, includes footer CTA, and omits from llms.txt.
    xss_doc = copy.deepcopy(doc)
    xss_doc["author_note"]["text"] = 'Note <script>alert("xss")</script> & details.'
    page_html = problem_pages.render_problem_page(xss_doc)
    assert "Author&#x27;s Note" in page_html
    assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;" in page_html
    assert "<script>alert(" not in page_html
    assert "Author of this paper?" in page_html
    assert "https://github.com/Oleg-Fedorenko" in page_html
    assert "https://github.com/Oleg-Fedorenko/zarankiewicz-13x19" in page_html

    index_html = build_site.render_site_html([xss_doc])
    assert "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;" in index_html
    assert "<script>alert(" not in index_html

    llms_txt = build_site.render_llms_txt([xss_doc])
    assert "alert(" not in llms_txt
    assert "Oleg-Fedorenko/zarankiewicz-13x19" not in llms_txt
