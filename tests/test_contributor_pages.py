"""Contributor page rendering from the scoreboard's structured credits."""

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))


def render(papers, profiles=None, families=None):
    import contributor_pages

    return contributor_pages.render_contributor_site(papers, profiles or {}, families or {})


def test_credit_history_keeps_reporters_and_original_authors_distinct():
    reporter = {"handle": "Analyst", "contributor": "A. Scientist", "date": "2026-04-04"}
    scout = {"handle": "other", "contributor": "A. Scientist", "date": "2026-04-02"}
    paper = {
        "id": "example-n5",
        "title": "An example benchmark",
        "authors": ["Uncredited Baseline Author"],
        "bound": {"metric_name": "Size"},
        "scouted_by": scout,
        "formalized_by": reporter,
        "audited_by": reporter,
        "verified_improvements": [
            {
                **reporter,
                "date": "2026-04-05",
                "metric_value": 18,
                "model": "Exact search",
                "summary": "A larger witness",
                "artifact": "submissions/analyst_18.json",
                "pr_url": "https://github.com/beatarxiv/beatarxiv/pull/10",
            }
        ],
        "literature_records": [
            {
                "author": "Original Author",
                "date": "2019-01-01",
                "metric_value": 17,
                "summary": "The earlier witness",
                "artifact": "submissions/author_17.json",
                "source_url": "https://example.org/earlier",
                "reported_by": {**reporter, "handle": "analyst", "date": "2026-04-06"},
            },
            {
                "author": "Uncredited Baseline Author",
                "date": "2020-01-01",
                "metric_value": 16,
                "summary": "An uncredited record",
                "artifact": "data/baseline.json",
            },
        ],
        "first_stated_in": {
            "citation": "Early problem statement",
            "year": 1965,
            "note": "The earliest known source.",
            "reported_by": reporter,
        },
        "relations": [
            {
                "type": "equivalent_to",
                "target": "old-alternate-n5",
                "doi": "10.1234/example",
                "reported_by": reporter,
            }
        ],
    }
    pages = render([paper, {"id": "alternate-n5", "title": "Related benchmark", "aliases": ["old-alternate-n5"]}])
    assert pages.keys() == {"index.html", "analyst/index.html", "other/index.html"}
    page = pages["analyst/index.html"]
    assert "<h1>A. Scientist</h1>" in page
    assert "@analyst" in page
    assert "Verified improvement" in page
    assert "Literature report" in page
    assert "Original Author" in page
    assert "Uncredited Baseline Author" not in page
    assert "2019-01-01" in page
    assert page.index('datetime="2026-04-06"') < page.index('datetime="2026-04-05"')
    assert "Benchmark formalized" in page
    assert "Benchmark audited" in page
    assert "Earliest source reported" in page
    assert "The earliest known source." in page
    assert "Benchmark relation reported" in page
    assert "../../problems/example-n5/" in page
    assert "../../problems/alternate-n5/" in page
    assert "https://doi.org/10.1234/example" in page
    assert "/papers/example-n5/submissions/analyst_18.json" in page
    assert "https://github.com/beatarxiv/beatarxiv/pull/10" in page
    assert "Benchmark scouted" in pages["other/index.html"]


def test_profile_identity_takes_precedence_and_is_safe_to_share():
    profiles = {
        "Analyst": {
            "handle": "Analyst",
            "display_name": "A. Scientist & Co.",
            "affiliation": "Research <Lab>",
            "bio": 'I compare <script>alert("example")</script> & records.',
            "links": {
                "github": "https://github.com/Analyst",
                "orcid": "0000-0002-3456-789X",
                "scholar": "javascript:alert(1)",
            },
        },
    }
    paper = {
        "id": "example-n5",
        "title": "An example benchmark",
        "scouted_by": {"handle": "analyst", "contributor": "Old name", "date": "2026-04-02"},
    }
    page = render([paper], profiles)["analyst/index.html"]
    assert "<h1>A. Scientist &amp; Co.</h1>" in page
    assert "Research &lt;Lab&gt;" in page
    assert "&lt;script&gt;alert" in page
    assert '<link rel="canonical" href="https://beatarxiv.org/contributors/analyst/">' in page
    assert 'property="og:title"' in page
    assert "https://github.com/Analyst" in page
    assert "https://orcid.org/0000-0002-3456-789X" in page
    assert "javascript:alert(1)" not in page
    assert "No contributions recorded yet." in render([], profiles)["analyst/index.html"]


def test_duplicate_credits_count_once_but_distinct_records_stay():
    credit = {
        "handle": "Analyst",
        "contributor": "A. Scientist",
        "date": "2026-04-01",
        "metric_value": 18,
        "summary": "A larger witness",
        "artifact": "submissions/analyst_18.json",
    }
    paper = {
        "id": "example-n5",
        "title": "An example benchmark",
        "verified_improvements": [
            credit,
            {**credit, "handle": "analyst"},
            {**credit, "metric_value": 19, "artifact": "../outside.json"},
        ],
    }
    pages = render([paper])
    assert pages.keys() == {"index.html", "analyst/index.html"}
    page = pages["analyst/index.html"]
    assert page.count("A larger witness") == 2
    assert "<dt>Contributions</dt><dd>2</dd>" in page
    assert "<dt>Benchmarks</dt><dd>1</dd>" in page
    assert "outside.json" not in page


def test_untrusted_benchmark_paths_and_evidence_urls_do_not_produce_links():
    paper = {
        "id": "../outside",
        "title": "A malformed benchmark",
        "verified_improvements": [
            {
                "handle": "Analyst",
                "contributor": "A. Scientist",
                "date": "2026-04-01",
                "metric_value": 18,
                "summary": "A larger witness",
                "artifact": "submissions/witness.json",
                "pr_url": "javascript:alert(1)",
                "code_url": "https://[not-an-ip",
            },
        ],
    }
    page = render([paper])["analyst/index.html"]
    assert "<h3>A malformed benchmark</h3>" in page
    assert "submissions/witness.json" not in page
    assert "javascript:alert(1)" not in page
    assert "https://[not-an-ip" not in page


def test_family_provenance_appears_in_the_directory_and_contributor_history():
    families = {
        "example": {
            "family": "example",
            "title": "Example problem family",
            "first_stated_in": {
                "citation": "Original family paper",
                "year": 1968,
                "url": "https://example.org/family-paper",
                "reported_by": {"handle": "Historian", "contributor": "A Historian", "date": "2026-04-02"},
            },
        },
    }
    pages = render([], families=families)
    directory = pages["index.html"]
    assert '<a href="historian/">A Historian</a>' in directory
    assert "@historian" in directory
    assert "<dt>Contributions</dt><dd>1</dd>" in directory
    assert "<dt>Benchmarks</dt><dd>0</dd>" in directory
    page = pages["historian/index.html"]
    assert '<a href="../">Contributor directory</a>' in page
    assert "Family source reported" in page
    assert "Example problem family" in page
    assert 'href="https://example.org/family-paper"' in page
    assert "<dt>Contributions</dt><dd>1</dd>" in page
    assert "<dt>Benchmarks</dt><dd>0</dd>" in page


def test_legacy_handles_keep_credits_without_creating_unsafe_paths():
    papers = [
        {
            "id": "example-n5",
            "title": "An example benchmark",
            "scouted_by": {"handle": "../../Legacy", "contributor": "A Curator", "date": "2026-04-01"},
            "audited_by": {"handle": "../../legacy", "contributor": "A Curator", "date": "2026-04-02"},
        },
    ]
    pages = render(papers)
    [path] = pages.keys() - {"index.html"}
    slug, filename = path.split("/")
    assert slug.startswith("~") and filename == "index.html"
    assert f'href="{slug}/"' in pages["index.html"]
    assert "@../../legacy" in pages[path]
    assert "<dt>Contributions</dt><dd>2</dd>" in pages[path]


def test_contributor_profile_displays_record_first_breaker_stats():
    papers = [
        {
            "id": "bench-won",
            "title": "Won benchmark",
            "bound": {"metric_name": "Size", "direction": "maximize", "paper_baseline": 10, "best_verified": 20},
            "verified_improvements": [
                {
                    "handle": "Alice",
                    "contributor": "Alice",
                    "date": "2026-12-01",
                    "metric_value": 15,
                    "summary": "First beat",
                },
                {
                    "handle": "Alice",
                    "contributor": "Alice",
                    "date": "2026-12-02",
                    "metric_value": 20,
                    "summary": "Active record",
                },
            ],
        },
        {
            "id": "bench-lit-held",
            "title": "Literature-held benchmark",
            "bound": {"metric_name": "Length", "direction": "minimize", "paper_baseline": 93, "best_verified": 71},
            "literature_records": [
                {
                    "author": "Earlier Author",
                    "date": "2020-01-01",
                    "metric_value": 71,
                    "summary": "Published optimal",
                },
            ],
            "verified_improvements": [
                {
                    "handle": "alice",
                    "contributor": "Alice",
                    "date": "2026-12-03",
                    "metric_value": 77,
                    "summary": "Beats baseline but not literature",
                },
            ],
        },
    ]
    pages = render(papers)
    profile = pages["alice/index.html"]
    assert "<dt>Records Held</dt><dd>1</dd>" in profile
    assert "<dt>Benchmarks Beaten</dt><dd>2</dd>" in profile
    assert "<dt>First Bloods</dt><dd>2</dd>" in profile
    assert "<dt>Total Beats</dt><dd>3</dd>" in profile
    assert "<dt>Records Held</dt><dd>1</dd>" in pages["index.html"]
