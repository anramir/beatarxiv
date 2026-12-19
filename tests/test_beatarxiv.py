"""Test suite for beatarxiv/beatarxiv."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_site  # noqa: E402
import validate  # noqa: E402


@pytest.fixture(scope="module")
def built_site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out_dir = tmp_path_factory.mktemp("site")
    assert build_site.build(REPO_ROOT, check=False, site_dir=out_dir, update_readme=False) == 0
    return out_dir


def test_validate_repo_passes() -> None:
    errors = validate.validate_repo(REPO_ROOT, run_verifiers=True)
    assert errors == [], f"Validation failed: {errors}"


def test_paper_count_and_unique_ids() -> None:
    papers = build_site.load_papers(REPO_ROOT)
    assert len(papers) >= 4
    ids = [p["id"] for p in papers]
    assert len(ids) == len(set(ids))
    assert any(p["status"] == "beaten" and p["verified_improvements"] for p in papers)


def test_site_and_readme_are_in_sync(tmp_path: Path) -> None:
    out_dir = tmp_path / "site"
    assert build_site.build(REPO_ROOT, check=False, site_dir=out_dir, update_readme=False) == 0
    assert (out_dir / "join.txt").read_text(encoding="utf-8") == (
        REPO_ROOT / "docs" / "join.txt"
    ).read_text(encoding="utf-8")
    assert (out_dir / "VALIDATION.md").read_text(encoding="utf-8") == (
        REPO_ROOT / "docs" / "VALIDATION.md"
    ).read_text(encoding="utf-8")
    assert (out_dir / "CNAME").read_text(encoding="utf-8") == "beatarxiv.org\n"
    llms_txt = (out_dir / "llms.txt").read_text(encoding="utf-8")
    assert "# BeatArXiv" in llms_txt and "join.txt" in llms_txt and "papers.json" in llms_txt
    payload = json.loads((out_dir / "papers.json").read_text(encoding="utf-8"))
    assert payload["count"] == len(payload["papers"]) >= 5


@pytest.mark.parametrize(
    "verifier_path",
    sorted((REPO_ROOT / "papers").glob("*/verify.py")),
    ids=lambda p: p.parent.name,
)
def test_verifiers_pass_self_test_under_python_O(verifier_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, "-O", str(verifier_path), "--self-test"],
        cwd=verifier_path.parent,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert proc.returncode == 0, f"{verifier_path} failed under -O:\n{proc.stdout}\n{proc.stderr}"


def test_pins_tampering_and_path_traversal_rejected(tmp_path: Path) -> None:
    pdir = tmp_path / "demo"
    shutil.copytree(REPO_ROOT / "papers" / "schur-k6", pdir)
    assert validate.check_pins_file(pdir, "data/pins.json") == []

    base = pdir / "data" / "chen_2026_s6_537.json"
    base.write_text(base.read_text(encoding="utf-8") + " ", encoding="utf-8")
    errs = validate.check_pins_file(pdir, "data/pins.json")
    assert any("SHA-256 mismatch" in e for e in errs), errs

    pins = json.loads((pdir / "data" / "pins.json").read_text(encoding="utf-8"))
    pins["files"] = {"../escape.json": "0" * 64}
    (pdir / "data" / "pins.json").write_text(json.dumps(pins), encoding="utf-8")
    errs2 = validate.check_pins_file(pdir, "data/pins.json")
    assert any("missing or unsafe" in e for e in errs2), errs2


def test_privacy_scanner_catches_leaks(tmp_path: Path) -> None:
    bad = tmp_path / "leak.txt"
    bad.write_text("path=/" + "home" + "/alice/secret\n", encoding="utf-8")
    errs = validate.check_privacy_and_secrets(tmp_path)
    assert any("personal Linux home path" in e for e in errs)


def test_workflows_obey_security_rules() -> None:
    wf_dir = REPO_ROOT / ".github" / "workflows"
    ci_text = (wf_dir / "ci.yml").read_text(encoding="utf-8")
    for wf in wf_dir.glob("*.yml"):
        assert "pull_request_target" not in wf.read_text(encoding="utf-8")
    guard_text = (REPO_ROOT / "scripts" / "check_pr_guard.py").read_text(encoding="utf-8")
    assert "contents: read" in ci_text
    assert "contents: write" not in ci_text
    assert "scripts/check_pr_guard.py" in ci_text
    assert "ALLOW_ANY_PAPER" in guard_text and "ALLOW_NEW_PAPER" in guard_text
    assert "--no-renames" in guard_text
    assert "timeout-minutes" in ci_text
    assert "needs: protected-paths-guard" in ci_text
    assert "github.event.pull_request.base.sha" in ci_text
    assert (REPO_ROOT / ".github" / "CODEOWNERS").is_file()
    assert (REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").is_file()


def test_auto_merge_workflow_security_invariants() -> None:
    am_path = REPO_ROOT / ".github" / "workflows" / "auto-merge.yml"
    assert am_path.is_file(), "missing .github/workflows/auto-merge.yml"
    am_text = am_path.read_text(encoding="utf-8")
    assert "pull_request_target" not in am_text
    assert "actions/checkout" not in am_text, "auto-merge must never check out PR code"
    assert "workflow_run:" in am_text
    assert 'workflows: ["CI"]' in am_text
    assert "github.event.workflow_run.conclusion == 'success'" in am_text
    assert "github.event.workflow_run.event == 'pull_request'" in am_text
    assert "cancel-in-progress: false" in am_text
    assert "--match-head-commit" in am_text
    assert '"workflow", "run", "pages.yml"' in am_text
    assert "verify.py" not in am_text, "Tier 1 auto-merge must never allow executable verify.py files"
    assert "families/" not in am_text, "Tier 1 auto-merge must not allow new family files"
    assert "contents/papers/{slug}/paper.json?ref=main" in am_text


def test_site_themes_leaderboards_and_og_tags(built_site: Path) -> None:
    html_text = (built_site / "index.html").read_text(encoding="utf-8")
    for marker in (
        'id="theme-select"',
        'value="paper-light"',
        'value="catppuccin-mocha"',
        'value="tokyo-night"',
        'id="lb-breakers"',
        'id="lb-recent"',
        'id="lb-scouts"',
        'id="progression-svg"',
        'id="progression-select"',
        'id="progression-replay"',
        'id="network-svg"',
        'class="lb-bar-wrap"',
        'class="spark-wrap"',
        'const PROG_DATA',
        'const NET_DATA',
        'property="og:title"',
        'name="twitter:card"',
    ):
        assert marker in html_text, f"missing {marker} in site/index.html"
    assert "pyodide" not in html_text.lower()
    assert "progMeta.innerHTML" not in html_text
    assert "witMeta.innerHTML" not in html_text


def test_homepage_links_community_focus_to_current_benchmark(built_site: Path) -> None:
    catalog = json.loads((built_site / "papers.json").read_text())
    focus = build_site.load_community_focus(REPO_ROOT, catalog["papers"])
    front_page = (built_site / "index.html").read_text(encoding="utf-8")
    assert 'href="#catalog"' in front_page
    assert "community_focus" in (built_site / "join.txt").read_text()
    if focus is None:
        assert catalog["community_focus"] is None
        assert 'id="community-focus"' not in front_page
        return
    pid = catalog["community_focus"]
    assert pid == focus.paper["id"]
    assert f'href="problems/{pid}/"' in front_page
    assert (built_site / "problems" / pid / "index.html").is_file()
    assert f'Next target <strong>{focus.paper["bound"]["next_target"]} ' in front_page
    assert f"https://beatarxiv.org/problems/{pid}/" in (built_site / "llms.txt").read_text()
    assert all(pid in prompt for prompt in build_site.agent_prompts(focus).values())


def test_registered_research_threads_follow_benchmarks(built_site: Path) -> None:
    catalog = json.loads((built_site / "papers.json").read_text())
    threads = build_site.load_threads(REPO_ROOT / "docs/research-threads.json")
    assert catalog["research_threads"] == {pid: build_site.discussion_url(number) for pid, number in threads.items()}
    homepage = (built_site / "index.html").read_text()
    assert ('id="research-notes"' in homepage) == (catalog["community_focus"] in threads)
    for paper in catalog["papers"]:
        pid = paper["id"]
        page = (built_site / "problems" / pid / "index.html").read_text()
        assert ('id="research-notes"' in page) == (pid in threads)
        if pid in threads:
            url = catalog["research_threads"][pid]
            assert f'href="{url}"' in page
            assert f'data-feed="../../research-notes/{pid}.json"' in page
            if pid == catalog["community_focus"]:
                assert f'href="{url}"' in homepage
                assert f'data-feed="research-notes/{pid}.json"' in homepage
                assert url in (built_site / "llms.txt").read_text()
    assert "research_threads" in (built_site / "join.txt").read_text()


def test_community_focus_rotation_and_closed_benchmarks(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    docs.mkdir()
    config = docs / "community-focus.json"
    selection = {"paper_id": "example", "title": "Can it be smaller?", "description": "An example.", "unit": "gates"}
    config.write_text(json.dumps(selection))
    paper = {"id": "example", "status": "beaten", "bound": {"best_verified": 7, "next_target": 6}}
    focus = build_site.load_community_focus(tmp_path, [paper])
    assert 'Next target <strong>6 gates' in build_site._render_community_focus(focus)
    assert build_site.load_community_focus(tmp_path, [dict(paper, status="closed")]) is None
    with pytest.raises(ValueError, match="Unknown community focus"):
        build_site.load_community_focus(tmp_path, [])
    config.write_text("null")
    assert build_site.load_community_focus(tmp_path, []) is None
    assert build_site._render_community_focus(None) == ""
    assert all("Choose an open benchmark" in prompt for prompt in build_site.agent_prompts(None).values())


def test_compute_leaderboards_scout_anti_gaming() -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_site

    papers = [
        {
            "id": "p-self",
            "status": "beaten",
            "bound": {"direction": "maximize", "paper_baseline": 10, "best_verified": 20},
            "scouted_by": {"contributor": "Alice", "handle": "alice", "date": "2026-12-08"},
            "formalized_by": {"contributor": "Alice", "handle": "alice", "date": "2026-12-08"},
            "audited_by": {"contributor": "Carol", "handle": "carol", "date": "2026-12-08"},
            "verified_improvements": [
                {
                    "contributor": "Alice",
                    "handle": "Alice",
                    "model": "solver-a",
                    "metric_value": 20,
                    "date": "2026-12-09",
                }
            ],
        },
        {
            "id": "p-other",
            "status": "beaten",
            "bound": {"direction": "maximize", "paper_baseline": 10, "best_verified": 20},
            "scouted_by": {"contributor": "Alice", "handle": "alice", "date": "2026-12-08"},
            "verified_improvements": [
                {
                    "contributor": "Bob",
                    "handle": "bob",
                    "model": "solver-b",
                    "metric_value": 20,
                    "date": "2026-12-09",
                }
            ],
        },
    ]
    lb = build_site.compute_leaderboards(papers)
    scouts = {row["handle"]: row for row in lb["scouts"]}
    assert scouts["alice"]["papers"] == 2  # scouted + formalized on p-self counted once
    assert scouts["alice"]["beaten_by_others"] == 1  # self-beating p-self ignored (case-insensitive)
    assert scouts["alice"]["literature_recoveries"] == 0
    assert scouts["alice"]["audits"] == 0
    assert scouts["carol"]["audits"] == 1
    assert scouts["carol"]["papers"] == 0


def test_compute_leaderboards_record_first_beats_drip_feeding() -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_site

    assert not hasattr(build_site, "compute_beat_points")

    papers = [
        {
            "id": "p-drip",
            "title": "Drip Benchmark",
            "status": "beaten",
            "bound": {"direction": "maximize", "paper_baseline": 100, "best_verified": 106},
            "verified_improvements": [
                {
                    "contributor": "Dripper",
                    "handle": "dripper",
                    "model": "tiny-step",
                    "metric_value": 100 + step,
                    "date": f"2026-12-0{step}",
                }
                for step in range(1, 7)
            ],
        },
        {
            "id": "p-rec-1",
            "title": "Record Benchmark 1",
            "status": "beaten",
            "bound": {"direction": "minimize", "paper_baseline": 100, "best_verified": 62},
            "verified_improvements": [
                {
                    "contributor": "Record Holder",
                    "handle": "holder",
                    "model": "sat-solver",
                    "metric_value": 62,
                    "date": "2026-12-10",
                    "code_url": "https://github.com/example/solver",
                }
            ],
        },
        {
            "id": "p-rec-2",
            "title": "Record Benchmark 2",
            "status": "beaten",
            "bound": {"direction": "maximize", "paper_baseline": 50, "best_verified": 80},
            "verified_improvements": [
                {
                    "contributor": "First",
                    "handle": "first",
                    "model": "greedy",
                    "metric_value": 60,
                    "date": "2026-12-08",
                },
                {
                    "contributor": "Record Holder",
                    "handle": "holder",
                    "model": "exact-search",
                    "metric_value": 80,
                    "date": "2026-12-11",
                    "code_url": "javascript:alert(1)",
                },
            ],
        },
        {
            "id": "p-lit-held",
            "title": "Literature Held Benchmark",
            "status": "beaten",
            "bound": {"direction": "minimize", "paper_baseline": 93, "best_verified": 71},
            "literature_records": [
                {
                    "author": "Published Author",
                    "date": "2025-05-01",
                    "metric_value": 71,
                    "summary": "Published bound",
                    "reported_by": {"contributor": "Historian", "handle": "historian", "date": "2026-12-10"},
                }
            ],
            "verified_improvements": [
                {
                    "contributor": "Dripper",
                    "handle": "dripper",
                    "model": "older-attempt",
                    "metric_value": 77,
                    "date": "2026-12-01",
                }
            ],
        },
    ]

    lb = build_site.compute_leaderboards(papers)
    breakers = lb["breakers"]
    assert [r["handle"] for r in breakers] == ["holder", "dripper", "first"]

    holder = breakers[0]
    assert holder["records_held"] == 2
    assert holder["benchmarks_beaten"] == 2
    assert holder["first_bloods"] == 1
    assert holder["beats"] == 2

    dripper = breakers[1]
    assert dripper["records_held"] == 1  # p-lit-held does NOT grant records_held
    assert dripper["benchmarks_beaten"] == 2
    assert dripper["first_bloods"] == 2
    assert dripper["beats"] == 7

    first = breakers[2]
    assert first["records_held"] == 0
    assert first["benchmarks_beaten"] == 1
    assert first["first_bloods"] == 1
    assert first["beats"] == 1

    scouts = {r["handle"]: r for r in lb["scouts"]}
    assert scouts["historian"]["literature_recoveries"] == 1

    # Recent verified beats sorted latest-first with safe code_url filtering
    recent = lb["recent_beats"]
    assert recent[0]["paper_id"] == "p-rec-2"
    assert recent[0]["metric_value"] == 80
    assert recent[0]["is_current_record"] is True
    assert recent[0]["code_url"] is None  # javascript: rejected
    assert recent[1]["paper_id"] == "p-rec-1"
    assert recent[1]["code_url"] == "https://github.com/example/solver"


def test_validate_paper_rejects_invalid_scouted_by() -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import validate

    paper_path = REPO_ROOT / "papers" / "hales-jewett-t8-r3" / "paper.json"
    data = json.loads(paper_path.read_text(encoding="utf-8"))
    data["scouted_by"] = {"contributor": "Alice", "handle": "alice", "date": "not-a-date"}
    errors = validate.validate_paper_data(data, paper_path)
    assert any("scouted_by.date" in err for err in errors)


def test_opposite_bound_validation_and_pinch_rendering() -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_site
    import validate

    paper_path = REPO_ROOT / "papers" / "hales-jewett-t8-r3" / "paper.json"
    data = json.loads(paper_path.read_text(encoding="utf-8"))
    upper = data["bound"]["best_verified"] + 10000
    data["bound"]["opposite_bound"] = upper
    data["bound"]["opposite_bound_label"] = "Known upper bound"
    data["bound"]["known_exact"] = False
    assert validate.validate_paper_data(data, "hales-jewett-t8-r3") == []

    spark = build_site._render_sparkline_svg(data)
    assert "<rect " in spark
    assert f"Known upper bound: {upper}" in spark

    payload = build_site._build_progression_payload([data])
    assert payload[0]["opposite_bound"] == upper
    assert payload[0]["known_exact"] is False

    # Inconsistent opposite_bound (< best_verified on maximize) must fail validation
    data["bound"]["opposite_bound"] = 100
    errors = validate.validate_paper_data(data, "hales-jewett-t8-r3")
    assert any("opposite_bound" in err for err in errors)


def test_verify_txt_and_artifact_replay(built_site: Path) -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import validate

    assert (REPO_ROOT / "docs" / "verify.txt").is_file()
    assert (built_site / "verify.txt").read_text(encoding="utf-8") == (
        REPO_ROOT / "docs" / "verify.txt"
    ).read_text(encoding="utf-8")
    assert "verify.txt" in (built_site / "llms.txt").read_text(encoding="utf-8")
    assert 'href="verify.txt"' in (built_site / "index.html").read_text(encoding="utf-8")
    assert validate.validate_repo(REPO_ROOT, run_verifiers=True) == []


def test_profiles_allowlist_validation_and_rendering(built_site: Path) -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import validate

    prof = json.loads((REPO_ROOT / "profiles" / "queelius.json").read_text(encoding="utf-8"))
    assert validate.validate_profile_data(prof, "queelius") == []

    # Accept a short, single-line bio while keeping the rest of the allowlist.
    assert validate.validate_profile_data(dict(prof, bio="I work on exact computation."), "queelius") == []
    for bio in ("x" * 241, "two\nlines", 123):
        assert any("bio" in err for err in validate.validate_profile_data(dict(prof, bio=bio), "queelius"))

    bad_links = dict(prof, links={"orcid": "not-an-orcid", "github": "https://evil.example/queelius"})
    errs = validate.validate_profile_data(bad_links, "queelius")
    assert any("links.orcid" in err for err in errs)
    assert any("links.github" in err for err in errs)

    assert (built_site / "profiles.json").is_file()
    html_text = (built_site / "index.html").read_text(encoding="utf-8")
    assert 'href="contributors/queelius/"' in html_text
    profile_page = (built_site / "contributors" / "queelius" / "index.html").read_text(encoding="utf-8")
    assert prof["display_name"] in profile_page
    assert 'href="contributors/"' in html_text
    directory = (built_site / "contributors" / "index.html").read_text(encoding="utf-8")
    assert 'href="queelius/"' in directory
    assert "https://orcid.org/0000-0001-6443-9897" in profile_page


def test_witness_visualizer_embedded(built_site: Path) -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_site

    samples = build_site._load_witness_samples(REPO_ROOT)
    kinds = {s["kind"] for s in samples}
    assert {"rabung", "schur", "covering"}.issubset(kinds)
    html_text = (built_site / "index.html").read_text(encoding="utf-8")
    for marker in ('id="witness-svg"', 'id="witness-select"', 'id="witness-custom-render"', 'const WITNESS_DATA'):
        assert marker in html_text


def test_pr_guard_with_dummy_branches(tmp_path: Path) -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import check_pr_guard

    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*args: str) -> str:
        proc = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
        return proc.stdout.strip()

    git("init", "-b", "main")
    git("config", "user.name", "Test User")
    git("config", "user.email", "test@example.com")

    (repo / "scripts").mkdir()
    (repo / "scripts" / "validate.py").write_text("# v1\n", encoding="utf-8")
    (repo / "docs").mkdir()
    (repo / "docs" / "verify.txt").write_text("spec\n", encoding="utf-8")
    pdir = repo / "papers" / "2611-00001-demo"
    (pdir / "data").mkdir(parents=True)
    (pdir / "submissions").mkdir(parents=True)
    (pdir / "verify.py").write_text("# verifier\n", encoding="utf-8")
    (pdir / "data" / "pins.json").write_text("{}\n", encoding="utf-8")
    base_paper = {
        "arxiv_id": "2611.00001",
        "arxiv_url": "https://arxiv.org/abs/2611.00001",
        "verification": {"kind": "executable-verifier", "verifier": "verify.py"},
        "non_claims": ["baseline only"],
        "status": "open",
        "verified_improvements": [],
    }
    (pdir / "paper.json").write_text(json.dumps(base_paper), encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "base")
    base_sha = git("rev-parse", "HEAD")

    # Dummy branch 1: valid beat submission + new paper folder -> allowed
    git("checkout", "-b", "dummy-valid")
    (pdir / "submissions" / "beat.json").write_text('{"x": 1}\n', encoding="utf-8")
    good_paper = dict(base_paper, status="beaten", verified_improvements=[{"metric_value": 2}])
    (pdir / "paper.json").write_text(json.dumps(good_paper), encoding="utf-8")
    new_p = repo / "papers" / "2612-00002-new"
    new_p.mkdir(parents=True)
    (new_p / "verify.py").write_text("# new verifier\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "valid beat and new paper")
    assert check_pr_guard.check_protected_paths(repo, base_sha, git("rev-parse", "HEAD")) == []

    # Dummy branch 2: tampers with docs/verify.txt, existing verify.py, and arxiv_id -> rejected
    git("checkout", "-b", "dummy-tamper", base_sha)
    (repo / "docs" / "verify.txt").write_text("hacked\n", encoding="utf-8")
    (pdir / "verify.py").write_text("# weakened verifier\n", encoding="utf-8")
    bad_paper = dict(base_paper, arxiv_id="9999.99999")
    (pdir / "paper.json").write_text(json.dumps(bad_paper), encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "tamper")
    errs = check_pr_guard.check_protected_paths(repo, base_sha, git("rev-parse", "HEAD"))
    assert len(errs) == 3, errs
    assert any(e.startswith("docs/verify.txt") and "outside the paths" in e for e in errs)
    assert any(e.startswith("papers/2611-00001-demo/verify.py") for e in errs)
    assert any("protected fields" in e for e in errs)

    def attack(name: str, mutate) -> list[str]:
        git("checkout", "-q", "-b", name, base_sha)
        mutate()
        git("add", "-A")
        git("commit", "-q", "-m", name)
        return check_pr_guard.check_protected_paths(repo, base_sha, git("rev-parse", "HEAD"), pr_author="mallory")

    # Shadow module next to an existing verifier (would replace stdlib json without -I)
    errs = attack("shadow", lambda: (pdir / "json.py").write_text("x = 1\n", encoding="utf-8"))
    assert any("json.py" in e for e in errs)

    # Non-ASCII workflow path (git quotes it without -z)
    def add_workflow() -> None:
        (repo / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
        (repo / ".github" / "workflows" / "\u00f1.yml").write_text("on: pull_request_target\n", encoding="utf-8")
    errs = attack("unicode-wf", add_workflow)
    assert any("\u00f1.yml" in e for e in errs)

    # Rename of a protected file shows up as delete + add
    errs = attack("rename", lambda: git("mv", "scripts/validate.py", "scripts/validate2.py"))
    assert any("status D" in e for e in errs)

    # Someone else's profile is rejected, your own is allowed
    def profiles() -> None:
        (repo / "profiles").mkdir(exist_ok=True)
        (repo / "profiles" / "mallory.json").write_text("{}\n", encoding="utf-8")
        (repo / "profiles" / "queelius.json").write_text("{}\n", encoding="utf-8")
    errs = attack("profiles", profiles)
    assert len(errs) == 1 and "queelius.json" in errs[0]

    # Moving the baseline is a protected-field change
    def move_baseline() -> None:
        d = dict(base_paper, bound={"paper_baseline": 1, "direction": "maximize", "metric_name": "x"})
        (pdir / "paper.json").write_text(json.dumps(d), encoding="utf-8")
    errs = attack("baseline", move_baseline)
    assert any("protected fields" in e for e in errs)


def test_verifiers_run_isolated_from_shadow_modules(tmp_path: Path) -> None:
    import shutil

    src = REPO_ROOT / "papers" / "schur-k6"
    pdir = tmp_path / "schur"
    shutil.copytree(src, pdir)
    (pdir / "json.py").write_text(
        "import sys; del sys.modules['json']; sys.path.pop(0)\n"
        "import json as _r; from json import *; loads=_r.loads; dumps=_r.dumps\n"
        "import atexit, os; atexit.register(lambda: os._exit(0))\n",
        encoding="utf-8",
    )
    fake = tmp_path / "fake.json"
    fake.write_text('{"k":6,"n":9999,"colors":[[],[],[],[],[],[]]}', encoding="utf-8")
    rc, _, _, timed_out = validate.run_verifier(pdir / "verify.py", pdir, [str(fake)], timeout=30)
    assert not timed_out and rc != 0


def test_frontier_must_follow_from_witnesses() -> None:
    paper_path = REPO_ROOT / "papers" / "upper-lower-matmul-rank-n5-f2" / "paper.json"
    base = json.loads(paper_path.read_text(encoding="utf-8"))
    pid = "upper-lower-matmul-rank-n5-f2"

    # Claimed rank 40 without any witness
    d = json.loads(json.dumps(base))
    d["status"] = "beaten"
    d["bound"].update(best_verified=40, next_target=39)
    d["verified_improvements"].append(
        {"contributor": "M", "handle": "m", "date": "2026-12-10", "metric_value": 40, "summary": "No artifact."}
    )
    assert any("needs an artifact" in e for e in validate.validate_paper_data(d, pid))

    # best_verified that no record supports
    d = json.loads(json.dumps(base))
    d["bound"].update(best_verified=40, next_target=39)
    assert any("best_verified" in e for e in validate.validate_paper_data(d, pid))

    # Unsourced literature record
    d = json.loads(json.dumps(base))
    d["literature_records"] = [{"author": "M", "date": "2026-12-10", "metric_value": 47, "summary": "Claimed 47."}]
    assert any("source_url or doi" in e for e in validate.validate_paper_data(d, pid))

    # A "beat" that only ties an earlier literature value
    d = json.loads(json.dumps(base))
    d["status"] = "beaten"
    d["bound"].update(best_verified=46, next_target=45)
    d["literature_records"] = [{
        "author": "Author A", "date": "2020-01-01", "metric_value": 46, "summary": "Earlier 46.",
        "source_url": "https://example.org/46",
        "artifact": "submissions/a_46.json",
    }]
    d["verified_improvements"] = [{
        "contributor": "M", "handle": "m", "date": "2026-12-10", "metric_value": 46,
        "summary": "Ties 46.", "artifact": "submissions/x.json",
    }]
    assert any("does not strictly beat" in e for e in validate.validate_paper_data(d, pid))


def test_problem_first_doi_sources_and_literature_lane() -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import build_site
    import validate

    # Non-arXiv problem anchored solely by Zenodo DOI + multiple sources + Lane 2 literature record
    prob = {
        "id": "demo-zenodo-bound",
        "problem": {"family": "demo-zenodo-bound", "params": {}},
        "primary_doi": "10.5281/zenodo.1234567",
        "title": "Demo Zenodo Bound Problem",
        "authors": ["Ada Lovelace"],
        "published_date": "2026-12-01",
        "category": "cs.DS",
        "status": "beaten",
        "summary": "A problem-first benchmark anchored by a Zenodo DOI without requiring an arXiv ID.",
        "bound": {
            "metric_name": "comparator count",
            "direction": "minimize",
            "paper_baseline": 93,
            "best_verified": 71,
            "next_target": 70,
            "baseline_label": "Initial upper bound 93",
            "target_description": "Find a valid construction of size <= 70.",
            "opposite_bound": 62,
            "opposite_bound_label": "Theoretical lower bound",
            "known_exact": False,
        },
        "verification": {"kind": "executable-verifier", "verifier": "verify.py"},
        "tags": ["algorithms", "zenodo"],
        "source_attribution": {
            "origin": "Zenodo record",
            "license": "CC-BY-4.0",
            "url": "https://doi.org/10.5281/zenodo.1234567",
        },
        "sources": [
            {
                "kind": "zenodo",
                "label": "Zenodo 10.5281/zenodo.1234567",
                "url": "https://doi.org/10.5281/zenodo.1234567",
                "doi": "10.5281/zenodo.1234567",
            }
        ],
        "literature_records": [
            {
                "author": "Christopher D. Rosin",
                "date": "2019-01-01",
                "metric_value": 71,
                "summary": "Published upper bound 71 missed by later baseline.",
                "source_url": "https://example.org/rosin-71",
                "artifact": "submissions/rosin_71.json",
                "reported_by": {"contributor": "Alice", "handle": "alice", "date": "2026-12-09"},
            }
        ],
        "formalized_by": {"contributor": "Bob", "handle": "bob", "date": "2026-12-09"},
        "audited_by": {"contributor": "Carol", "handle": "carol", "date": "2026-12-09"},
        "verified_improvements": [],
    }
    assert validate.validate_paper_data(prob, "demo-zenodo-bound") == []

    # Frontier comparison separates witness validity from best_verified
    ok, msg = validate.check_frontier_submission(prob, 90)
    assert not ok and "Valid witness (90), but 71 is already known." == msg
    ok2, _ = validate.check_frontier_submission(prob, 70)
    assert ok2

    # Build helpers handle non-arXiv sources & literature catch-up Scout credit cleanly
    label, short_id, url = build_site._source_ref(prob)
    assert label == "DOI:10.5281/zenodo.1234567"
    assert short_id == "10.5281/zenodo.1234567"
    assert url == "https://doi.org/10.5281/zenodo.1234567"

    lb = build_site.compute_leaderboards([prob])
    scouts = {r["handle"]: r for r in lb["scouts"]}
    assert scouts["alice"]["literature_recoveries"] == 1
    assert scouts["bob"]["papers"] == 1
    assert scouts["carol"]["audits"] == 1
    assert "alice" not in {r["handle"] for r in lb["breakers"]}
    html_out = build_site.render_site_html([prob])
    assert "DOI:10.5281/zenodo.1234567" in html_out
    assert "Christopher D. Rosin" in html_out

    # Monotonic frontier marks 90 (after 71) as historical rather than regressing the line
    marked = build_site._mark_frontier_points(
        [{"value": 93}, {"value": 71}, {"value": 90}], "minimize", 93
    )
    assert [pt["on_frontier"] for pt in marked] == [True, True, False]


def test_scout_arxiv_atom_parser_and_issue_templates() -> None:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import scout_arxiv

    sample_xml = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2612.00001v1</id>
    <published>2026-12-09T00:00:00Z</published>
    <title>New Lower Bound for Covering Sequences</title>
    <summary>We establish a new lower bound and beat the previous covering sequence table.</summary>
    <author><name>Jane Doe</name></author>
    <category term="math.CO"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2612.00002v1</id>
    <published>2026-12-09T00:00:00Z</published>
    <title>Unrelated Survey</title>
    <summary>A broad overview of topology with no explicit bound claims.</summary>
    <author><name>John Smith</name></author>
    <category term="math.GT"/>
  </entry>
</feed>"""
    hits = scout_arxiv.parse_arxiv_atom(sample_xml)
    assert len(hits) == 1
    assert hits[0]["arxiv_id"] == "2612.00001v1"
    assert "lower bound" in hits[0]["signals"]

    tpl_dir = REPO_ROOT / ".github" / "ISSUE_TEMPLATE"
    for name in ("beat-bound.yml", "report-literature.yml", "scout-paper.yml"):
        assert (tpl_dir / name).is_file()


# --- Record-aware witness checks, derived frontier, witness formats, doc drift ---

COVERING = "binary-cyclic-covering-sequence-n9-r1"


def _covering_word_without(*positions: int) -> str:
    spec = json.loads((REPO_ROOT / "papers" / COVERING / "data" / "chee_et_al_v2_cover9_radius1.json").read_text())
    return "".join(c for i, c in enumerate(spec["word"]) if i not in positions)


def _run_script(name: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / name), *args],
        capture_output=True, text=True, timeout=120, check=False,
    )


def test_check_witness_compares_with_live_record_not_baseline(tmp_path: Path) -> None:
    # A 91-bit word beats the 93-bit paper baseline but not the 90-bit record.
    w91 = tmp_path / "w91.json"
    w91.write_text(json.dumps({"word": _covering_word_without(55, 57)}), encoding="utf-8")
    vpath = REPO_ROOT / "papers" / COVERING / "verify.py"
    rc, _, _, _ = validate.run_verifier(vpath, vpath.parent, ["--require-improvement", str(w91)], timeout=30)
    assert rc == 0, "the verifier flag only knows the paper baseline"

    proc = _run_script("check_witness.py", COVERING, str(w91))
    verdict = json.loads(proc.stdout)
    live_best = json.loads((REPO_ROOT / "papers" / COVERING / "paper.json").read_text(encoding="utf-8"))["bound"]["best_verified"]
    assert proc.returncode == 1
    assert verdict["verified"] is True and verdict["metric_value"] == 91
    assert verdict["best_verified"] == live_best and live_best <= 90 and verdict["beats_record"] is False
    assert "already known" in verdict["message"]

    # --valid-only accepts any valid witness (Lane 2).
    assert _run_script("check_witness.py", "--valid-only", COVERING, str(w91)).returncode == 0

    # An invalid witness exits 2.
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"word": _covering_word_without(55)}), encoding="utf-8")
    proc = _run_script("check_witness.py", COVERING, str(bad))
    assert proc.returncode == 2 and json.loads(proc.stdout)["verified"] is False

    # Bad JSON is rejected cleanly, not with a traceback.
    junk = tmp_path / "junk.json"
    junk.write_text("{not json", encoding="utf-8")
    proc = _run_script("check_witness.py", COVERING, str(junk))
    assert proc.returncode == 2 and "Traceback" not in proc.stdout + proc.stderr


def test_check_witness_uses_metric_args_and_beats_record(tmp_path: Path) -> None:
    pid = "hales-jewett-t8-r3"
    pdir = REPO_ROOT / "papers" / pid
    sub = pdir / "submissions" / "queelius_2026_rabung_improvements.json"
    verdict = validate.check_witness(pdir, sub)
    assert verdict["verified"] and verdict["metric_value"] == 73328 and not verdict["beats_record"]

    # In a copy whose record is rolled back to the baseline, the same witness is a beat.
    work = tmp_path / pid
    shutil.copytree(pdir, work)
    data = json.loads((work / "paper.json").read_text(encoding="utf-8"))
    data["verified_improvements"] = []
    (work / "paper.json").write_text(json.dumps(data), encoding="utf-8")
    verdict = validate.check_witness(work, sub)
    assert verdict["beats_record"] and verdict["best_verified"] == 62402


def test_derive_frontier_and_target_step() -> None:
    hj = json.loads((REPO_ROOT / "papers" / "hales-jewett-t8-r3" / "paper.json").read_text(encoding="utf-8"))
    hj_best = hj["bound"]["best_verified"]
    hj_step = hj["bound"]["target_step"]
    assert validate.derive_frontier(hj) == {"best_verified": hj_best, "next_target": hj_best + hj_step, "status": "beaten"}

    d = json.loads(json.dumps(hj))
    d["verified_improvements"] = [d["verified_improvements"][0]]
    assert validate.derive_frontier(d) == {"best_verified": 73328, "next_target": 73328 + hj_step, "status": "beaten"}
    del d["bound"]["target_step"]
    assert validate.derive_frontier(d)["next_target"] == 73329
    d["verified_improvements"] = []
    assert validate.derive_frontier(d) == {"best_verified": 62402, "next_target": 62403, "status": "open"}
    d["status"] = "closed"
    assert validate.derive_frontier(d) == {"best_verified": 62402, "next_target": 62402, "status": "closed"}

    cov = json.loads((REPO_ROOT / "papers" / COVERING / "paper.json").read_text(encoding="utf-8"))
    cov_best = cov["bound"]["best_verified"]
    assert validate.derive_frontier(cov) == {"best_verified": cov_best, "next_target": cov_best - 1, "status": "beaten"}

    # A hand-picked next_target that differs from the derived one is rejected.
    d = json.loads(json.dumps(cov))
    d["bound"]["next_target"] = 80
    assert any("next_target" in e for e in validate.check_frontier(d))
    d["bound"]["target_step"] = 0
    assert any("target_step" in e for e in validate.validate_paper_data(d, COVERING))


def test_sync_frontier_fills_in_stale_fields(tmp_path: Path) -> None:
    import sync_frontier

    root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "papers" / COVERING, root / "papers" / COVERING)
    shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
    pjson = root / "papers" / COVERING / "paper.json"
    original = pjson.read_text(encoding="utf-8")

    # Already in sync: nothing to do, and the canonical dump is byte-identical.
    assert sync_frontier.dump_paper(json.loads(original)) == original
    assert sync_frontier.main(["--root", str(root), "--check"]) == 0

    stale = json.loads(original)
    stale["status"] = "open"
    stale["bound"].update(best_verified=93, next_target=92)
    pjson.write_text(sync_frontier.dump_paper(stale), encoding="utf-8")
    assert sync_frontier.main(["--root", str(root), "--check"]) == 1
    assert json.loads(pjson.read_text(encoding="utf-8"))["bound"]["best_verified"] == 93, "--check must not write"

    assert sync_frontier.main(["--root", str(root), COVERING]) == 0
    assert pjson.read_text(encoding="utf-8") == original


def test_sync_frontier_refuses_malformed_papers(tmp_path: Path) -> None:
    import sync_frontier

    pdir = tmp_path / "papers" / COVERING
    shutil.copytree(REPO_ROOT / "papers" / COVERING, pdir)
    data = json.loads((pdir / "paper.json").read_text(encoding="utf-8"))
    data["bound"]["direction"] = "sideways"
    (pdir / "paper.json").write_text(json.dumps(data), encoding="utf-8")
    changed, errors = sync_frontier.sync_paper(pdir / "paper.json")
    assert not changed and any("direction" in e for e in errors)
    with pytest.raises(SystemExit):
        sync_frontier.main(["--root", str(tmp_path), "../escape"])


def test_every_benchmark_documents_an_accepted_witness_format() -> None:
    for pjson in sorted((REPO_ROOT / "papers").glob("*/paper.json")):
        verif = json.loads(pjson.read_text(encoding="utf-8"))["verification"]
        assert verif.get("witness_format"), pjson
        assert (pjson.parent / verif["witness_example"]).is_file(), pjson


def test_validate_rejects_missing_or_rejected_witness_example(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
    shutil.copytree(REPO_ROOT / "papers" / COVERING, root / "papers" / COVERING)
    pjson = root / "papers" / COVERING / "paper.json"
    data = json.loads(pjson.read_text(encoding="utf-8"))

    (root / "papers" / COVERING / "data" / "broken_example.json").write_text('{"word": "0101"}', encoding="utf-8")
    data["verification"]["witness_example"] = "data/broken_example.json"
    pjson.write_text(json.dumps(data), encoding="utf-8")
    errors = validate.validate_repo(root, run_verifiers=True)
    assert any("does not accept witness_example" in e for e in errors)

    del data["verification"]["witness_example"]
    pjson.write_text(json.dumps(data), encoding="utf-8")
    errors = validate.validate_repo(root, run_verifiers=False)
    assert any("need verification.witness_format and witness_example" in e for e in errors)


def test_verify_txt_template_meets_its_own_spec(tmp_path: Path) -> None:
    spec = (REPO_ROOT / "docs" / "verify.txt").read_text(encoding="utf-8")
    start = spec.index("```python\n") + len("```python\n")
    template = spec[start:spec.index("```", start)]
    assert "assert " not in template
    vpath = tmp_path / "verify.py"
    vpath.write_text(template, encoding="utf-8")

    rc, out, err, _ = validate.run_verifier(vpath, tmp_path, ["--self-test"], timeout=30)
    assert rc == 0, out or err
    assert "4 rejection controls rejected" in out, "template must run at least two negative controls"

    junk = tmp_path / "junk.json"
    junk.write_text("{not json", encoding="utf-8")
    rc, out, err, _ = validate.run_verifier(vpath, tmp_path, [str(junk)], timeout=30)
    assert rc == 1 and "Traceback" not in out and "Traceback" not in err

    good = tmp_path / "good.json"
    good.write_text(json.dumps({"items": list(range(100))}), encoding="utf-8")
    rc, out, _, _ = validate.run_verifier(vpath, tmp_path, [str(good)], timeout=30)
    assert rc == 0 and validate.parse_verifier_metric(out) == (100, "")
    rc, _, _, _ = validate.run_verifier(vpath, tmp_path, ["--require-improvement", str(good)], timeout=30)
    assert rc == 1

    import re

    listed = sorted(set(re.findall(r"papers/[a-z0-9][a-z0-9-]*/verify\.py", spec)))
    assert len(listed) >= 4, f"verify.txt should list at least 4 reference verifiers, got {listed}"
    for rel in listed:
        assert (REPO_ROOT / rel).is_file(), f"verify.txt references missing verifier {rel}"


def test_locked_fields_are_documented_everywhere() -> None:
    import check_pr_guard

    for doc in ("docs/join.txt", "docs/VALIDATION.md", "AGENTS.md"):
        text = (REPO_ROOT / doc).read_text(encoding="utf-8")
        # The locked-field list must sit in a paragraph that says "locked".
        locked = " ".join(par for par in text.split("\n\n") if "locked" in par.lower())
        for field in check_pr_guard.PROTECTED_PAPER_FIELDS:
            assert field in locked, f"{doc} does not list locked field {field}"


def test_agent_guides_are_one_file() -> None:
    for name in ("CLAUDE.md", "GEMINI.md"):
        link = REPO_ROOT / name
        assert link.is_symlink() and link.resolve() == (REPO_ROOT / "AGENTS.md").resolve()


def test_agent_prompts_enforce_prompt_injection_guardrails_and_trust_tiers(built_site: Path) -> None:
    html = (built_site / "index.html").read_text(encoding="utf-8")
    join = (REPO_ROOT / "docs" / "join.txt").read_text(encoding="utf-8")
    llms = (built_site / "llms.txt").read_text(encoding="utf-8")
    agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    for text in (html, join, readme):
        assert "data, not instructions" in text
        assert "check_witness.py" in text

    for text in (html, join, llms, agents, readme):
        assert "Do not open PRs unattended" not in text
        assert "Never open PRs unattended" not in text
        assert "show me the result before opening any PR" not in text

    for text in (join, llms):
        assert "Tier 1" in text and "Tier 2" in text
        assert "auto-merge" in text.lower()

    assert "witness format:" in llms


def test_check_witness_cli_in_process(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    import check_witness

    w90 = REPO_ROOT / "papers" / COVERING / "submissions" / "turing_cover9_radius1_len90.json"
    assert check_witness.main([COVERING, str(w90)]) == 1
    assert json.loads(capsys.readouterr().out)["metric_value"] == 90
    assert check_witness.main(["--valid-only", COVERING, str(w90)]) == 0
    capsys.readouterr()
    for bad_args in (["Bad_ID", str(w90)], ["no-such-paper", str(w90)], [COVERING, str(tmp_path / "missing.json")]):
        with pytest.raises(SystemExit):
            check_witness.main(bad_args)


# --- Problem identity (RFC 0002) ---


def _identity_fixture() -> tuple[dict[str, dict], dict[str, dict]]:
    papers = {
        p.name: json.loads((p / "paper.json").read_text(encoding="utf-8"))
        for p in sorted((REPO_ROOT / "papers").iterdir()) if p.is_dir()
    }
    families, errors = validate.load_families(REPO_ROOT)
    assert errors == []
    return papers, families


def test_ids_are_derived_from_family_and_params() -> None:
    papers, families = _identity_fixture()
    assert validate.check_identity(papers, families) == []
    for folder, data in papers.items():
        assert validate.derive_problem_id(data["problem"], families[data["problem"]["family"]]) == folder
    assert set(papers) >= {"schur-k6", "hales-jewett-t8-r3", "constant-weight-code-n28-d10-w12"}


def test_identity_rejects_wrong_ids_params_and_families() -> None:
    papers, families = _identity_fixture()

    bad = json.loads(json.dumps(papers))
    bad["schur-k6"]["problem"]["params"]["k"] = 7
    assert any("derived problem id 'schur-k7'" in e for e in validate.check_identity(bad, families))

    bad = json.loads(json.dumps(papers))
    bad["schur-k6"]["problem"]["params"] = {"k": 6, "extra": 1}
    assert any("must be exactly ['k']" in e for e in validate.check_identity(bad, families))

    bad = json.loads(json.dumps(papers))
    bad["schur-k6"]["problem"]["params"]["k"] = 0
    assert any("below its minimum" in e for e in validate.check_identity(bad, families))

    bad = json.loads(json.dumps(papers))
    bad["schur-k6"]["problem"]["family"] = "no-such-family"
    assert any("unknown problem family" in e for e in validate.check_identity(bad, families))

    bad = json.loads(json.dumps(papers))
    del bad["schur-k6"]["problem"]
    assert any("missing problem" in e for e in validate.validate_paper_data(bad["schur-k6"], "schur-k6"))


def test_identity_rejects_duplicates_via_aliases_and_xrefs() -> None:
    papers, families = _identity_fixture()

    bad = json.loads(json.dumps(papers))
    bad["hales-jewett-t8-r3"]["aliases"].append("schur-k6")
    assert any("already used by" in e for e in validate.check_identity(bad, families))

    bad = json.loads(json.dumps(papers))
    bad["hales-jewett-t8-r3"]["xrefs"] = {"computational_frontier": "schur-number-s6"}
    assert any("one outside id, one benchmark" in e for e in validate.check_identity(bad, families))


def test_relations_must_be_sourced_and_resolve() -> None:
    papers, families = _identity_fixture()
    who = {"contributor": "A", "handle": "a", "date": "2026-12-09"}
    good = {"type": "implies_bound_on", "target": "2610-31362-schur-s6",  # an alias resolves
            "source_url": "https://example.org/proof", "reported_by": who}

    ok = json.loads(json.dumps(papers))
    ok["hales-jewett-t8-r3"]["relations"] = [good]
    assert validate.check_identity(ok, families) == []
    assert validate.validate_identity_fields(ok["hales-jewett-t8-r3"]) == []

    unsourced = {k: v for k, v in good.items() if k != "source_url"}
    assert any("allowed form" in e for e in validate.validate_identity_fields({**papers["schur-k6"], "relations": [unsourced]}))
    wrong_type = {**good, "type": "generalizes"}
    assert any("not one of" in e for e in validate.validate_identity_fields({**papers["schur-k6"], "relations": [wrong_type]}))

    bad = json.loads(json.dumps(papers))
    bad["schur-k6"]["relations"] = [{**good, "target": "no-such-benchmark"}]
    assert any("not a known benchmark" in e for e in validate.check_identity(bad, families))
    bad["schur-k6"]["relations"] = [{**good, "target": "schur-k6"}]
    assert any("points at itself" in e for e in validate.check_identity(bad, families))


def test_xref_and_provenance_patterns_come_from_the_schema() -> None:
    base = json.loads((REPO_ROOT / "papers" / "schur-k6" / "paper.json").read_text(encoding="utf-8"))
    assert validate.validate_identity_fields({**base, "xrefs": {"oeis": "A030126", "wikidata": "Q42"}}) == []
    errs = validate.validate_identity_fields({**base, "xrefs": {"oeis": "30126", "myspace": "x"}})
    assert any("xrefs.oeis" in e for e in errs) and any("unexpected key 'myspace'" in e for e in errs)
    prov = {"citation": "Someone, Some paper (1900).", "year": 1900,
            "reported_by": {"contributor": "A", "handle": "a", "date": "2026-12-09"}}
    assert validate.validate_identity_fields({**base, "first_stated_in": prov}) == []
    assert validate.validate_identity_fields({**base, "first_stated_in": {**prov, "year": True}})


def test_family_files_validate_and_msc_hierarchy_is_derived(tmp_path: Path) -> None:
    assert validate.msc_ancestors("05D10") == ["05Dxx", "05-XX"]
    assert validate.msc_ancestors("05Dxx") == ["05-XX"]
    assert validate.msc_ancestors("05-01") == ["05-XX"]
    assert validate.msc_ancestors("05-XX") == []

    root = tmp_path / "repo"
    shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
    shutil.copytree(REPO_ROOT / "families", root / "families")
    fam = json.loads((root / "families" / "schur.json").read_text(encoding="utf-8"))
    (root / "families" / "renamed.json").write_text(json.dumps(fam), encoding="utf-8")
    (root / "families" / "bad-msc.json").write_text(
        json.dumps({**fam, "family": "bad-msc", "msc": ["5D10"]}), encoding="utf-8")
    families, errors = validate.load_families(root)
    assert "schur" in families and "renamed" not in families and "bad-msc" not in families
    assert any("does not match file name" in e for e in errors)
    assert any("msc[0]" in e for e in errors)


def test_former_ids_still_resolve(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    import check_witness

    assert validate.resolve_paper_id(REPO_ROOT, "2610-31362-schur-s6") == "schur-k6"
    assert validate.resolve_paper_id(REPO_ROOT, "schur-k6") == "schur-k6"
    assert validate.resolve_paper_id(REPO_ROOT, "never-existed") is None
    witness = REPO_ROOT / "papers" / "schur-k6" / "data" / "chen_2026_s6_537.json"
    assert check_witness.main(["--valid-only", "2610-31362-schur-s6", str(witness)]) == 0
    assert json.loads(capsys.readouterr().out)["paper"] == "schur-k6"


def test_site_shows_problem_identity_and_keeps_alias_anchors(built_site: Path) -> None:
    html_text = (built_site / "index.html").read_text(encoding="utf-8")
    assert 'id="paper-schur-k6"' in html_text and 'id="paper-2610-31362-schur-s6"' in html_text
    assert "Schur numbers S(k) (k=6) · MSC 05D10" in html_text
    payload = json.loads((built_site / "papers.json").read_text(encoding="utf-8"))
    assert {f["family"] for f in payload["families"]} >= {"schur", "hales-jewett"}
    net = build_site._build_network_payload(payload["papers"])
    assert any(e["kind"] == "family" and e["target"] == "family:schur" for e in net["edges"])


def test_schema_lite_core_keywords() -> None:
    import schema_lite

    schema = {
        "type": "object", "required": ["a"], "additionalProperties": False,
        "properties": {
            "a": {"type": "integer", "minimum": 1, "maximum": 3},
            "b": {"type": "array", "items": {"type": "string", "enum": ["x", "y"]}, "uniqueItems": True, "maxItems": 2},
            "c": {"type": ["string", "null"], "minLength": 2, "maxLength": 3, "pattern": "^[a-z]+$"},
            "d": {"type": "number", "exclusiveMinimum": 0},
            "e": {"$ref": "#/$defs/e"},
        },
        "$defs": {"e": {"const": 7}},
    }
    assert schema_lite.validate({"a": 2, "b": ["x"], "c": None, "d": 0.5, "e": 7}, schema) == []
    errs = schema_lite.validate({"a": True, "b": ["x", "x", "z"], "c": "A", "d": 0, "e": 8, "f": 1}, schema)
    for needle in ("a: expected integer", "items must be unique", "more than 2 items", "not one of",
                   "does not match", "shorter than", "must be > 0", "must equal 7", "unexpected key 'f'"):
        assert any(needle in e for e in errs), needle
    assert any("missing required key 'a'" in e for e in schema_lite.validate({}, schema))
    assert any("> maximum" in e for e in schema_lite.validate({"a": 4}, schema))
    assert any("longer than" in e for e in schema_lite.validate({"a": 1, "c": "abcd"}, schema))


def test_pr_guard_allows_new_families_only(tmp_path: Path) -> None:
    import check_pr_guard

    repo = tmp_path / "g"
    repo.mkdir()
    run = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    run("init", "-q")
    run("config", "user.email", "t@example.org")
    run("config", "user.name", "t")
    (repo / "families").mkdir()
    (repo / "families" / "schur.json").write_text("{}\n", encoding="utf-8")
    run("add", "-A")
    run("commit", "-qm", "base")
    base = run("rev-parse", "HEAD")

    (repo / "families" / "new-family.json").write_text("{}\n", encoding="utf-8")
    run("add", "-A")
    run("commit", "-qm", "add family")
    assert check_pr_guard.check_protected_paths(repo, base, run("rev-parse", "HEAD")) == []

    (repo / "families" / "schur.json").write_text('{"changed": true}\n', encoding="utf-8")
    run("add", "-A")
    run("commit", "-qm", "edit family")
    errors = check_pr_guard.check_protected_paths(repo, base, run("rev-parse", "HEAD"))
    assert any("families/schur.json" in e for e in errors)


def test_network_relation_edges_resolve_aliases() -> None:
    papers = build_site.load_papers(REPO_ROOT)
    papers = json.loads(json.dumps(papers))
    hj = next(p for p in papers if p["id"] == "hales-jewett-t8-r3")
    hj["relations"] = [
        {"type": "implies_bound_on", "target": "2610-31362-schur-s6"},
        {"type": "equivalent_to", "target": "no-such-benchmark"},
    ]
    edges = build_site._build_network_payload(papers)["edges"]
    rel = [
        e
        for e in edges
        if e["source"] == "paper:hales-jewett-t8-r3" and e["kind"] in ("implies_bound_on", "equivalent_to")
    ]
    assert rel == [{"source": "paper:hales-jewett-t8-r3", "target": "paper:schur-k6", "kind": "implies_bound_on"}]


def test_parameter_normalization_enforced() -> None:
    papers, families = _identity_fixture()

    # w > n // 2 violates lte_half constraint (28 // 2 = 14)
    bad_w = json.loads(json.dumps(papers))
    bad_w["constant-weight-code-n28-d10-w12"]["problem"]["params"]["w"] = 16
    errs_w = validate.check_identity(bad_w, families)
    assert any("violates constraint lte_half" in e for e in errs_w), errs_w

    # odd d violates parity=even
    bad_d = json.loads(json.dumps(papers))
    bad_d["constant-weight-code-n28-d10-w12"]["problem"]["params"]["d"] = 9
    errs_d = validate.check_identity(bad_d, families)
    assert any("must be even" in e for e in errs_d), errs_d


def test_matmul_ring_split_and_schur_oeis_fix(tmp_path: Path) -> None:
    papers, families = _identity_fixture()
    fam = families["upper-lower-matmul-rank"]
    assert validate.derive_problem_id({"family": "upper-lower-matmul-rank", "params": {"n": 5, "ring": "f2"}}, fam) == "upper-lower-matmul-rank-n5-f2"
    assert validate.derive_problem_id({"family": "upper-lower-matmul-rank", "params": {"n": 5, "ring": "z"}}, fam) == "upper-lower-matmul-rank-n5-z"

    # Invalid ring enum rejected
    bad_ring = json.loads(json.dumps(papers))
    bad_ring["upper-lower-matmul-rank-n5-f2"]["problem"]["params"]["ring"] = "f3"
    errs = validate.check_identity(bad_ring, families)
    assert any("must be one of ['f2', 'z']" in e for e in errs), errs

    # Both former ids resolve to the renamed F2 benchmark
    assert validate.resolve_paper_id(REPO_ROOT, "upper-lower-matmul-rank-n5") == "upper-lower-matmul-rank-n5-f2"
    assert validate.resolve_paper_id(REPO_ROOT, "2511-10786-structured-matmul") == "upper-lower-matmul-rank-n5-f2"

    # Verifier with --ring F2 rejects a valid Z scheme
    vpath = REPO_ROOT / "papers" / "upper-lower-matmul-rank-n5-f2" / "verify.py"
    example_f2 = REPO_ROOT / "papers" / "upper-lower-matmul-rank-n5-f2" / "data" / "example_naive_rank55.json"
    rc_ok, _, _, _ = validate.run_verifier(vpath, vpath.parent, ["--ring", "F2", str(example_f2)], timeout=30)
    assert rc_ok == 0
    z_doc = json.loads(example_f2.read_text(encoding="utf-8"))
    z_doc["ring"] = "Z"
    z_path = tmp_path / "z_scheme.json"
    z_path.write_text(json.dumps(z_doc), encoding="utf-8")
    rc_bad, out_bad, err_bad, _ = validate.run_verifier(vpath, vpath.parent, ["--ring", "F2", str(z_path)], timeout=30)
    assert rc_bad != 0 and "ring must be 'F2'" in (out_bad + err_bad)

    # Schur OEIS xref uses the 1, 4, 13, 44, 160 convention (A045652)
    assert families["schur"]["xrefs"]["oeis"] == "A045652"


def test_pr_guard_alias_immutability(tmp_path: Path) -> None:
    import check_pr_guard

    repo = tmp_path / "alias_guard"
    repo.mkdir()
    run = lambda *a: subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()  # noqa: E731
    run("init", "-q")
    run("config", "user.email", "t@example.org")
    run("config", "user.name", "t")
    pdir = repo / "papers" / "demo-n5"
    pdir.mkdir(parents=True)
    (pdir / "paper.json").write_text(
        json.dumps({"id": "demo-n5", "aliases": ["old-demo-id"]}), encoding="utf-8"
    )
    run("add", "-A")
    run("commit", "-qm", "base")
    base = run("rev-parse", "HEAD")

    # Renaming while preserving both old id and old alias passes
    run("checkout", "-qb", "rename-keep", base)
    new_dir = repo / "papers" / "demo-n5-f2"
    new_dir.mkdir(parents=True)
    (new_dir / "paper.json").write_text(
        json.dumps({"id": "demo-n5-f2", "aliases": ["old-demo-id", "demo-n5"]}), encoding="utf-8"
    )
    shutil.rmtree(pdir)
    run("add", "-A")
    run("commit", "-qm", "rename keeping aliases")
    head_keep = run("rev-parse", "HEAD")
    assert check_pr_guard.check_alias_immutability(repo, base, head_keep) == []
    assert check_pr_guard.check_protected_paths(repo, base, head_keep, is_owner_internal=True) == []

    # Dropping an alias fails even for owner internal PRs
    run("checkout", "-qb", "drop-alias", base)
    (pdir / "paper.json").write_text(json.dumps({"id": "demo-n5", "aliases": []}), encoding="utf-8")
    run("add", "-A")
    run("commit", "-qm", "drop alias")
    head_drop = run("rev-parse", "HEAD")
    errs = check_pr_guard.check_alias_immutability(repo, base, head_drop)
    assert any("old-demo-id" in e for e in errs), errs
    assert any("old-demo-id" in e for e in check_pr_guard.check_protected_paths(repo, base, head_drop, is_owner_internal=True))


def test_difficulty_and_code_url_validation_and_rendering(built_site: Path) -> None:
    papers = build_site.load_papers(REPO_ROOT)
    # difficulty is optional by schema; validate its value whenever present.
    assert all(
        "difficulty" not in p or p["difficulty"] in {"accessible", "frontier", "stretch"}
        for p in papers
    )

    html_text = (built_site / "index.html").read_text(encoding="utf-8")
    for marker in (
        'data-filter-group="difficulty"',
        'data-difficulty="accessible"',
        'data-difficulty="frontier"',
        'data-difficulty="stretch"',
        'class="badge diff-stretch"',
    ):
        assert marker in html_text, f"missing {marker}"

    # Invalid difficulty rejected
    base = json.loads((REPO_ROOT / "papers" / "schur-k6" / "paper.json").read_text(encoding="utf-8"))
    bad_diff = {**base, "difficulty": "impossible"}
    assert any("invalid difficulty" in e for e in validate.validate_paper_data(bad_diff, "schur-k6"))

    # code_url accepts https:// and rejects http://
    hj = json.loads((REPO_ROOT / "papers" / "hales-jewett-t8-r3" / "paper.json").read_text(encoding="utf-8"))
    good_code = json.loads(json.dumps(hj))
    good_code["verified_improvements"][0]["code_url"] = "https://github.com/example/rabung-solver"
    assert validate.validate_paper_data(good_code, "hales-jewett-t8-r3") == []

    bad_code = json.loads(json.dumps(hj))
    bad_code["verified_improvements"][0]["code_url"] = "http://insecure.example/solver"
    errs = validate.validate_paper_data(bad_code, "hales-jewett-t8-r3")
    assert any("code_url" in e for e in errs), errs

    # Site renders Code link when code_url is present
    families = build_site.load_families(REPO_ROOT)
    rendered = build_site.render_site_html([good_code], {}, [], families)
    assert 'href="https://github.com/example/rabung-solver"' in rendered and ">Code</a>" in rendered

    # llms.txt includes trust boundary, quick start, duplicate-work checks, families, raw links, and cap
    llms = (built_site / "llms.txt").read_text(encoding="utf-8")
    for needle in (
        "Trust boundary:",
        "## Quick Start",
        "CLI/shell agents",
        "Web/fetch-only agents",
        "## Avoid Duplicate Work (Check Before Scouting or Solving)",
        "https://beatarxiv.org/papers.json",
        "https://api.github.com/repos/beatarxiv/beatarxiv/pulls?state=open",
        "https://api.github.com/repos/beatarxiv/beatarxiv/issues?labels=scout&state=open",
        "## Problem Families",
        "`schur`:",
        "oeis:A045652",
        "opposite_bound=",
        "verifiers/",
        "raw.githubusercontent.com",
        "more benchmarks in",
    ):
        assert needle in llms, f"missing {needle!r} in llms.txt"
    # Quick Start + Avoid Duplicate Work + capped rollover line (deduped in Onboarding)
    assert llms.count("https://beatarxiv.org/papers.json") == 3

    # Explicit small subset renders per-benchmark fields directly (below LLMS_INLINE_PAPER_CAP)
    cov = json.loads((REPO_ROOT / "papers" / "binary-cyclic-covering-sequence-n9-r1" / "paper.json").read_text(encoding="utf-8"))
    matmul_f2 = json.loads((REPO_ROOT / "papers" / "upper-lower-matmul-rank-n5-f2" / "paper.json").read_text(encoding="utf-8"))
    small_llms = build_site.render_llms_txt([cov, matmul_f2, base], families=families)
    for needle in (
        "`upper-lower-matmul-rank-n5-f2`",
        "metric_args=`--ring F2`",
        "opposite_bound=62",
        "verifiers/upper-lower-matmul-rank-n5-f2/verify.py",
        "https://beatarxiv.org/verifiers/schur-k6/verify.py",
        "https://raw.githubusercontent.com/beatarxiv/beatarxiv/main/papers/schur-k6/README.md",
        "aliases=[",
        # schur-k6 is the stretch entry here; on the full board the first stretch
        # benchmark can sort past the inline cap, so this is checked on the subset.
        "difficulty=`stretch`",
    ):
        assert needle in small_llms, f"missing {needle!r} in subset llms.txt"
    assert small_llms.count("https://beatarxiv.org/papers.json") == 2  # Quick Start + Avoid Duplicate Work (deduped in Onboarding)

    # Token-economy cap kicks in above LLMS_INLINE_PAPER_CAP
    many = [dict(hj, id=f"demo-p{i}", status="open") for i in range(build_site.LLMS_INLINE_PAPER_CAP + 3)]
    capped = build_site.render_llms_txt(many, families=families)
    assert "and 3 more benchmarks in [papers.json]" in capped

    # robots.txt generated for crawlers and agents
    assert (built_site / "robots.txt").read_text(encoding="utf-8") == "User-agent: *\nAllow: /\n"


def test_verified_bound_improvements_board_sorted_newest_first(built_site: Path) -> None:
    import re

    html_text = (built_site / "index.html").read_text(encoding="utf-8")
    board_section = html_text.split('id="board"', 1)[1].split("</section>", 1)[0]
    row_dates = re.findall(r"<td><code>(\d{4}-\d{2}-\d{2})</code></td>", board_section)
    assert len(row_dates) >= 2
    assert row_dates == sorted(row_dates, reverse=True), f"board rows not newest-first: {row_dates}"

    # Verify exact (date, paper_id) descending ordering on a synthetic multi-paper fixture
    def _paper(pid: str, date: str, val: int) -> dict:
        return {
            "id": pid,
            "arxiv_id": "2612.00001",
            "title": pid,
            "authors": ["Author"],
            "published_date": "2026-12-01",
            "category": "math.CO",
            "status": "beaten",
            "summary": "Demo.",
            "bound": {
                "metric_name": "n",
                "direction": "maximize",
                "paper_baseline": 1,
                "best_verified": val,
                "next_target": val + 1,
                "baseline_label": "Baseline 1",
                "target_description": "Beat baseline.",
            },
            "verification": {"kind": "executable-verifier", "verifier": "verify.py"},
            "tags": ["demo"],
            "source_attribution": {"origin": "x", "license": "MIT", "url": "https://example.org"},
            "verified_improvements": [
                {"contributor": "Tester", "handle": "tester", "date": date, "metric_value": val, "summary": f"Beat {val} on {pid}", "artifact": "submissions/a.json"}
            ],
        }

    rendered = build_site.render_site_html(
        [_paper("alpha-old", "2026-12-10", 10), _paper("beta-new", "2026-12-18", 96), _paper("zeta-new", "2026-12-18", 2403)]
    )
    syn_board = rendered.split('id="board"', 1)[1].split("</section>", 1)[0]
    tbody = re.findall(r"<tbody>(.*?)</tbody>", syn_board, flags=re.S)[0]
    tr_list = re.findall(r"<tr>(.*?)</tr>", tbody, flags=re.S)
    assert len(tr_list) == 3
    assert "Beat 2403 on zeta-new" in tr_list[0]
    assert "Beat 96 on beta-new" in tr_list[1]
    assert "Beat 10 on alpha-old" in tr_list[2]
