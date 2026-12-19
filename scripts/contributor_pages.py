"""Build shareable contributor pages from paper credits and identity profiles."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from html import escape
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import quote, urlsplit

from site_theme import THEME_HEAD
from validate import DOI_RE, ID_RE, JSON_PATH_RE, PROFILE_LINK_PATTERNS

SITE_URL = "https://beatarxiv.org"
PAPERS_URL = "https://github.com/beatarxiv/beatarxiv/blob/main/papers"


class Kind(Enum):
    BEAT = ("Verified improvement", "Verified improvements")
    LITERATURE = ("Literature report", "Literature reports")
    SCOUT = ("Benchmark scouted", "Benchmarks scouted")
    FORMALIZER = ("Benchmark formalized", "Benchmarks formalized")
    AUDIT = ("Benchmark audited", "Benchmarks audited")
    PROVENANCE = ("Earliest source reported", "Early sources reported")
    RELATION = ("Benchmark relation reported", "Relations reported")
    FAMILY_SOURCE = ("Family source reported", "Family sources reported")


@dataclass(frozen=True)
class Contribution:
    kind: Kind
    target: str
    date: str
    details: tuple[str, ...] = ()
    links: tuple[tuple[str, str], ...] = ()
    relation: tuple[str, str] | None = None


@dataclass(frozen=True)
class BreakerStats:
    records_held: int = 0
    benchmarks_beaten: int = 0
    first_bloods: int = 0
    beats: int = 0


def _is_better_bound(direction: str, candidate: float, current: float) -> bool:
    return candidate > current if direction == "maximize" else candidate < current


def first_blood_index(improvements: list[dict[str, Any]]) -> int | None:
    """Return index of the earliest verified improvement by (date, index)."""
    if not improvements:
        return None
    return min(range(len(improvements)), key=lambda i: (str(improvements[i].get("date") or "9999-99-99"), i))


def active_record_index(paper: dict[str, Any]) -> int | None:
    """Return index of the verified improvement holding bound.best_verified, or None.

    Returns None when a literature record holds or beats best_verified, or when no
    verified improvement strictly improves on paper_baseline and equals best_verified.
    """
    imps = paper.get("verified_improvements") or []
    if not imps:
        return None
    bound = paper.get("bound") or {}
    direction = bound.get("direction", "maximize")
    base = bound.get("paper_baseline")
    lits = paper.get("literature_records") or []

    best = bound.get("best_verified")
    if best is None:
        if base is None:
            return None
        best = base
        for rec in (*lits, *imps):
            val = rec.get("metric_value")
            if val is not None and _is_better_bound(direction, val, best):
                best = val

    if base is not None and not _is_better_bound(direction, best, base):
        return None

    for rec in lits:
        val = rec.get("metric_value")
        if val is not None and (val == best or _is_better_bound(direction, val, best)):
            return None

    matching = [i for i, imp in enumerate(imps) if imp.get("metric_value") == best]
    if not matching:
        return None
    return min(matching, key=lambda i: (str(imps[i].get("date") or "9999-99-99"), i))


@dataclass
class Contributor:
    slug: str
    handle: str
    name: str
    profile: dict[str, Any]
    history: list[Contribution]
    breaker: BreakerStats = BreakerStats()

    @property
    def counts(self) -> list[tuple[str, int]]:
        benchmarks = {credit.target for credit in self.history if credit.kind != Kind.FAMILY_SOURCE}
        base = [("Contributions", len(self.history)), ("Benchmarks", len(benchmarks))]
        if self.breaker.records_held:
            base.append(("Records Held", self.breaker.records_held))
        return base


def contributor_handle(raw: Any) -> str | None:
    """Return the URL slug for a recorded handle, including legacy free-form handles."""
    if not isinstance(raw, str) or not 1 <= len(raw) <= 64:
        return None
    folded = raw.casefold()
    if folded.isascii() and folded[0].isalnum() and all(ch.isalnum() or ch in "-_" for ch in folded):
        return folded
    # A prefix outside the regular handle alphabet keeps the two slug spaces disjoint.
    return "~" + sha256(folded.encode("utf-8", errors="surrogatepass")).hexdigest()


def profile_identity_links(profile: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """Yield the labels and URLs of links allowed by the profile schema."""
    links = profile.get("links", {})
    for key, pattern in PROFILE_LINK_PATTERNS.items():
        value = links.get(key)
        if isinstance(value, str) and pattern.fullmatch(value):
            if key == "orcid":
                yield "ORCID", f"https://orcid.org/{value}"
            else:
                yield "GitHub" if key == "github" else key.title(), value


def http_url(raw: Any) -> str | None:
    """Return a usable HTTP(S) link from untrusted record data."""
    if not isinstance(raw, str) or any(ord(ch) < 33 or ch == "\\" for ch in raw):
        return None
    try:
        parts = urlsplit(raw)
        if parts.scheme in {"http", "https"} and parts.hostname and parts.username is None:
            return raw
    except ValueError:
        return None
    return None


def _source_links(record: dict[str, Any], url_field: str = "source_url") -> Iterator[tuple[str, str]]:
    if url := http_url(record.get(url_field)):
        yield "Source", url
    doi = record.get("doi")
    if isinstance(doi, str) and DOI_RE.fullmatch(doi):
        yield "DOI", f"https://doi.org/{quote(doi)}"


def result_links(paper: str, record: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """Yield safe links to the evidence and sources for a result."""
    yield from _source_links(record)
    artifact = record.get("artifact")
    if isinstance(artifact, str) and JSON_PATH_RE.fullmatch(artifact):
        path = PurePosixPath(artifact)
        if ID_RE.fullmatch(paper) and not path.is_absolute() and ".." not in path.parts:
            yield "Witness", f"{PAPERS_URL}/{paper}/{path}"
    for label, field in (("Pull request", "pr_url"), ("Code", "code_url")):
        if url := http_url(record.get(field)):
            yield label, url


def _provenance_credit(
    source: dict[str, Any], target: str, kind: Kind,
) -> tuple[dict[str, Any], Contribution]:
    reporter = source["reported_by"]
    details = (f"{source['citation']} ({source['year']})",)
    if note := source.get("note"):
        details += (note,)
    return reporter, Contribution(
        kind, target, reporter["date"], details, tuple(_source_links(source, "url"))
    )


def _credits(paper: dict[str, Any]) -> Iterator[tuple[dict[str, Any], Contribution]]:
    paper_id = paper["id"]
    metric = paper.get("bound", {}).get("metric_name", "Value")
    for field, kind in (
        ("scouted_by", Kind.SCOUT),
        ("formalized_by", Kind.FORMALIZER),
        ("audited_by", Kind.AUDIT),
    ):
        if credit := paper.get(field):
            yield credit, Contribution(kind, paper_id, credit["date"])

    for beat in paper.get("verified_improvements", []):
        details = (f"{metric} {beat['metric_value']}", beat["summary"])
        if model := beat.get("model"):
            details += (f"Toolchain: {model}",)
        yield beat, Contribution(
            Kind.BEAT, paper_id, beat["date"], details, tuple(result_links(paper_id, beat))
        )

    for record in paper.get("literature_records", []):
        if reporter := record.get("reported_by"):
            details = (
                f"{metric} {record['metric_value']}",
                f"Published by {record['author']} on {record['date']}",
                record["summary"],
            )
            yield reporter, Contribution(
                Kind.LITERATURE, paper_id, reporter["date"], details,
                tuple(result_links(paper_id, record)),
            )

    if source := paper.get("first_stated_in"):
        yield _provenance_credit(source, paper_id, Kind.PROVENANCE)

    for relation in paper.get("relations", []):
        reporter = relation["reported_by"]
        details = (relation["note"],) if relation.get("note") else ()
        yield reporter, Contribution(
            Kind.RELATION, paper_id, reporter["date"], details, tuple(_source_links(relation)),
            relation=(relation["type"].replace("_", " "), relation["target"]),
        )


def _benchmark_link(paper_id: str, title: str) -> str:
    if not ID_RE.fullmatch(paper_id):
        return escape(title)
    return f'<a href="../../problems/{paper_id}/">{escape(title)}</a>'


def _render_contribution(
    credit: Contribution,
    titles: dict[str, str],
    aliases: dict[str, str],
    family_titles: dict[str, str],
) -> str:
    if credit.kind == Kind.FAMILY_SOURCE:
        heading = escape(family_titles[credit.target])
        identifier = f"Problem family · {credit.target}"
    else:
        heading = _benchmark_link(credit.target, titles[credit.target])
        identifier = credit.target
    relation = ""
    if credit.relation:
        label, target = credit.relation
        target = aliases.get(target, target)
        target_title = titles.get(target, target)
        relation = f'<p>{escape(label.capitalize())} {_benchmark_link(target, target_title)}</p>'
    details = "".join(f"<p>{escape(detail)}</p>" for detail in credit.details)
    links = "".join(f'<a href="{escape(url)}">{label}</a>' for label, url in credit.links)
    evidence = f'<div class="links">{links}</div>' if links else ""
    kind_cls = " entry-beat" if credit.kind == Kind.BEAT else ""
    return (
        f'<li class="entry{kind_cls}">'
        f'<div class="entry-meta"><span>{credit.kind.value[0]}</span>'
        f'<time datetime="{escape(credit.date)}">{escape(credit.date)}</time></div>'
        f'<h3>{heading}</h3><p class="record-id">{escape(identifier)}</p>'
        f"{relation}{details}{evidence}</li>"
    )


PAGE_CSS = """
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--bg); color: var(--text);
  border-top: 3px solid var(--accent);
  font: 1rem/1.62 var(--sans);
  -webkit-font-smoothing: antialiased;
}
main { margin: 0 auto; max-width: 56rem; padding: 2rem 1.25rem 4.5rem; overflow-wrap: anywhere; }
a { color: var(--accent); text-underline-offset: .2em; text-decoration-thickness: 1px; }
a:hover { text-decoration-thickness: 1.5px; }
.back {
  display: flex; flex-wrap: wrap; align-items: center; gap: .35rem 1.1rem;
  margin-bottom: 1.25rem; font-size: .9rem; font-weight: 600;
}
a.back { display: inline-flex; }
a.back, .back a { text-decoration: none; color: var(--muted); }
a.back:hover, .back a:hover { color: var(--accent); text-decoration: underline; }
.hero {
  padding: clamp(1.4rem, 4vw, 2.5rem); border: 1px solid var(--border);
  border-top: 3px solid var(--accent); border-radius: 12px;
  background: var(--panel);
}
h1, h2, h3, p { margin: 0; }
h1, h2 { font-family: var(--serif); letter-spacing: -.018em; }
h1 { font-size: clamp(2rem, 5vw, 3.1rem); line-height: 1.12; font-weight: 700; }
h2 { font-size: 1.35rem; line-height: 1.25; font-weight: 700; }
.handle, .record-id, time {
  color: var(--muted); font-family: var(--mono); font-variant-numeric: tabular-nums;
}
.handle { margin-top: .35rem; font-size: .92rem; }
.affiliation, .bio { margin-top: .65rem; }
.affiliation { color: var(--muted); font-size: .95rem; }
.bio { max-width: 60ch; }
.links { display: flex; flex-wrap: wrap; gap: .45rem .6rem; margin-top: .95rem; }
.links a {
  display: inline-flex; align-items: center; padding: .3rem .72rem;
  border: 1px solid var(--border); border-radius: 6px;
  background: var(--panel-alt); color: var(--text);
  font-size: .84rem; font-weight: 550; text-decoration: none;
  transition: border-color .15s, color .15s, background .15s;
}
.links a:hover { border-color: var(--accent); color: var(--accent); background: var(--panel); }
.stats {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 7.1rem), 1fr));
  gap: .8rem .9rem; margin: 1.45rem 0 0; padding-top: 1.15rem; border-top: 1px solid var(--border);
}
.stats div { display: flex; flex-direction: column-reverse; justify-content: start; gap: .18rem; }
.stats dt {
  color: var(--muted); font-size: .74rem; font-weight: 600;
  text-transform: uppercase; letter-spacing: .045em;
}
.stats dd {
  margin: 0; font-size: 1.45rem; line-height: 1.2; font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.history { margin-top: 2.25rem; }
.history ol, .record-list {
  display: grid; gap: .8rem; list-style: none; padding: 0; margin: .85rem 0 0;
}
.entry {
  background: var(--panel); border: 1px solid var(--border);
  border-left: 3px solid var(--border); border-radius: 10px;
  padding: 1.05rem 1.25rem;
}
.entry-beat { border-left-color: var(--accent-2); }
.entry-lit { border-left-color: var(--accent); }
.entry-meta {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: .35rem 1rem; color: var(--muted); font-size: .8rem;
}
.entry-meta span {
  color: var(--accent); font-family: var(--mono); font-size: .74rem;
  font-weight: 650; text-transform: uppercase; letter-spacing: .04em;
}
.entry-beat .entry-meta span { color: var(--accent-2); }
.entry h3 {
  font-size: 1.12rem; line-height: 1.3; margin-top: .32rem;
  font-variant-numeric: tabular-nums;
}
.entry h3 a { color: var(--text); text-decoration: none; }
.entry h3 a:hover { color: var(--accent); text-decoration: underline; }
.entry p { margin-top: .35rem; font-size: .95rem; }
.record-id { font-size: .8rem; margin-top: .2rem; }
.directory h1 { margin-bottom: 1rem; }
.directory .entry h2 { font-size: 1.25rem; }
.directory .entry h2 a { color: var(--text); text-decoration: none; }
.directory .entry h2 a:hover { color: var(--accent); text-decoration: underline; }
.directory .stats { border: 0; padding-top: .25rem; margin-top: .65rem; }
"""


def _render_stats(counts: list[tuple[str, int]]) -> str:
    items = "".join(f"<div><dt>{label}</dt><dd>{count}</dd></div>" for label, count in counts)
    return f'<dl class="stats">{items}</dl>'


def _document(title: str, description: str, canonical: str, body: str, og_type: str) -> str:
    title = escape(title)
    description = escape(description)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="canonical" href="{canonical}">
  <meta name="description" content="{description}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  {THEME_HEAD}
  <style>{PAGE_CSS}</style>
</head>
<body>
  <main>
    {body}
  </main>
</body>
</html>
"""


def _render_page(
    contributor: Contributor,
    titles: dict[str, str],
    aliases: dict[str, str],
    family_titles: dict[str, str],
) -> str:
    profile = contributor.profile
    display_name = escape(contributor.name)
    handle = escape(contributor.handle)
    bio = profile.get("bio")
    bio_html = f'<p class="bio">{escape(bio)}</p>' if bio else ""
    affiliation = profile.get("affiliation")
    affiliation_html = f'<p class="affiliation">{escape(affiliation)}</p>' if affiliation else ""
    identity = "".join(
        f'<a href="{escape(url)}" rel="me">{label}</a>' for label, url in profile_identity_links(profile)
    )
    links_html = f'<div class="links">{identity}</div>' if identity else ""
    by_kind = Counter(credit.kind for credit in contributor.history)
    benchmarks = {credit.target for credit in contributor.history if credit.kind != Kind.FAMILY_SOURCE}
    stats: list[tuple[str, int]] = [
        ("Contributions", len(contributor.history)),
        ("Benchmarks", len(benchmarks)),
    ]
    if by_kind[Kind.BEAT]:
        stats.extend([
            ("Records Held", contributor.breaker.records_held),
            ("Benchmarks Beaten", contributor.breaker.benchmarks_beaten),
            ("First Bloods", contributor.breaker.first_bloods),
            ("Total Beats", by_kind[Kind.BEAT]),
        ])
    stats.extend((kind.value[1], by_kind[kind]) for kind in Kind if kind != Kind.BEAT and by_kind[kind])
    records = "".join(
        _render_contribution(credit, titles, aliases, family_titles) for credit in contributor.history
    )
    history_html = (
        f'<ol class="record-list" role="list">{records}</ol>'
        if records else "<p>No contributions recorded yet.</p>"
    )
    body = f"""
    <nav class="back" aria-label="Site navigation">
      <a href="../../">BeatArXiv</a>
      <a href="../">Contributor directory</a>
    </nav>
    <header class="hero">
      <h1>{display_name}</h1>
      <p class="handle">@{handle}</p>
      {affiliation_html}{bio_html}{links_html}
      {_render_stats(stats)}
    </header>
    <section class="history" aria-labelledby="history">
      <h2 id="history">Contribution history</h2>
      {history_html}
    </section>
"""
    return _document(
        f"{contributor.name} (@{contributor.handle}) · BeatArXiv",
        bio or f"BeatArXiv contribution history for @{contributor.handle}.",
        f"{SITE_URL}/contributors/{contributor.slug}/",
        body,
        "profile",
    )


def _render_directory(contributors: list[Contributor]) -> str:
    records = "".join(
        f'<li class="entry"><h2><a href="{contributor.slug}/">{escape(contributor.name)}</a></h2>'
        f'<p class="handle">@{escape(contributor.handle)}</p>{_render_stats(contributor.counts)}</li>'
        for contributor in contributors
    )
    listing = (
        f'<ul class="record-list" role="list">{records}</ul>'
        if records else "<p>No contributors recorded yet.</p>"
    )
    body = f"""
    <nav class="back" aria-label="Site navigation"><a href="../">BeatArXiv</a></nav>
    <section class="directory" aria-labelledby="directory-title">
      <h1 id="directory-title">Contributors</h1>
      {listing}
    </section>
"""
    return _document(
        "Contributors · BeatArXiv",
        "Browse BeatArXiv contributors and their verified results and benchmark credits.",
        f"{SITE_URL}/contributors/",
        body,
        "website",
    )


def render_contributor_site(
    papers: list[dict[str, Any]],
    profiles: dict[str, dict[str, Any]],
    families: dict[str, dict[str, Any]],
) -> dict[str, str]:
    """Return contributor directory and profile HTML keyed by path under contributors/."""
    identities = {
        slug: (raw.casefold(), profile)
        for raw, profile in sorted(profiles.items())
        if (slug := contributor_handle(raw)) is not None
    }
    histories: dict[str, dict[Contribution, tuple[str, str]]] = defaultdict(dict)
    titles = {paper["id"]: paper["title"] for paper in papers}
    aliases = {alias: paper["id"] for paper in papers for alias in paper.get("aliases", [])}
    family_titles = {family: record["title"] for family, record in families.items()}
    paper_credits = (pair for paper in papers for pair in _credits(paper))
    family_credits = (
        _provenance_credit(source, family, Kind.FAMILY_SOURCE)
        for family, record in families.items()
        if (source := record.get("first_stated_in")) is not None
    )
    for credits in (paper_credits, family_credits):
        for credit, event in credits:
            raw = credit["handle"]
            if slug := contributor_handle(raw):
                histories[slug].setdefault(event, (raw.casefold(), credit["contributor"]))

    records_held: Counter[str] = Counter()
    first_bloods: Counter[str] = Counter()
    beaten_papers: dict[str, set[str]] = defaultdict(set)
    beat_counts: Counter[str] = Counter()
    for paper in papers:
        pid = paper["id"]
        imps = paper.get("verified_improvements") or []
        fb_idx = first_blood_index(imps)
        rec_idx = active_record_index(paper)
        for idx, imp in enumerate(imps):
            if slug := contributor_handle(imp.get("handle")):
                beat_counts[slug] += 1
                beaten_papers[slug].add(pid)
                if idx == fb_idx:
                    first_bloods[slug] += 1
                if idx == rec_idx:
                    records_held[slug] += 1

    contributors = []
    for slug in sorted(identities.keys() | histories.keys()):
        entries = histories.get(slug, {})
        history = sorted(entries, key=lambda credit: (credit.target, credit.kind.name, credit.details))
        history.sort(key=lambda credit: credit.date, reverse=True)
        handle, fallback = entries[history[0]] if history else (slug, slug)
        handle, profile = identities.get(slug, (handle, {}))
        breaker = BreakerStats(
            records_held=records_held[slug],
            benchmarks_beaten=len(beaten_papers.get(slug, set())),
            first_bloods=first_bloods[slug],
            beats=beat_counts[slug],
        )
        contributors.append(
            Contributor(slug, handle, profile.get("display_name") or fallback, profile, history, breaker)
        )
    contributors.sort(key=lambda contributor: (contributor.name.casefold(), contributor.handle))

    pages = {"index.html": _render_directory(contributors)}
    for contributor in contributors:
        pages[f"{contributor.slug}/index.html"] = _render_page(contributor, titles, aliases, family_titles)
    return pages
