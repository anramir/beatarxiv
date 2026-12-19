"""Permanent watch pages for the verified bounds of individual benchmarks."""

from __future__ import annotations

import json
from collections.abc import Iterable
from html import escape
from typing import Any
from urllib.parse import quote

from contributor_pages import PAGE_CSS, PAPERS_URL, SITE_URL, contributor_handle, http_url, result_links
from research_notes_ui import render_research_notes
from site_theme import THEME_HEAD


def _person(credit: dict[str, Any]) -> str:
    name = escape(credit["contributor"])
    slug = contributor_handle(credit.get("handle"))
    if slug:
        return f'<a href="../../contributors/{slug}/">{name}</a>'
    return name


def _links(links: Iterable[tuple[str, str]]) -> str:
    return '<div class="links">' + "".join(
        f'<a href="{escape(url)}">{escape(label)}</a>' for label, url in links
    ) + "</div>"


def _history(paper: dict[str, Any]) -> str:
    entries = []
    for collection, label in (
        ("verified_improvements", "Verified improvement"),
        ("literature_records", "Published result"),
    ):
        for index, record in enumerate(paper.get(collection, [])):
            date = record["date"]
            if collection == "literature_records":
                byline = f'Published by {escape(record["author"])} on {escape(date)}.'
                if reporter := record.get("reported_by"):
                    date = reporter["date"]
                    byline += f' Reported by {_person(reporter)} on {escape(date)}.'
            else:
                byline = f'Contributed by {_person(record)}.'
                if model := record.get("model"):
                    byline += f' Toolchain: {escape(model)}.'
            event_id = f"{collection}-{index + 1}"
            date_text = escape(date)
            evidence = _links(result_links(paper["id"], record))
            value = escape(str(record["metric_value"]))
            entry_cls = "entry-beat" if collection == "verified_improvements" else "entry-lit"
            entry = (
                f'<li class="entry {entry_cls}" id="{event_id}"><div class="entry-meta">'
                f'<span>{label}</span><a href="#{event_id}" aria-label="Link to {label.lower()} on {date_text}">'
                f'<time datetime="{date_text}">{date_text}</time></a></div>'
                f'<h3>{value}</h3><p>{byline}</p><p>{escape(record["summary"])}</p>{evidence}</li>'
            )
            entries.append((date, entry))
    if not entries:
        return "<p>The paper baseline is the only result recorded here so far.</p>"
    entries.sort(key=lambda item: item[0], reverse=True)
    return '<ol role="list">' + "".join(entry for _, entry in entries) + "</ol>"


def _frontier(paper: dict[str, Any]) -> str:
    bound = paper["bound"]
    maximize = bound["direction"] == "maximize"
    values = [
        ("stat-baseline", "Paper baseline", bound["paper_baseline"]),
        ("stat-best", "Verified lower bound" if maximize else "Verified upper bound", bound["best_verified"]),
    ]
    if paper["status"] != "closed":
        qualifier = "or more" if maximize else "or fewer"
        values.append(("stat-target", "Next target", f'{bound["next_target"]} {qualifier}'))
    if bound.get("opposite_bound") is not None:
        label = "Published upper bound" if maximize else "Published lower bound"
        values.append(("stat-opp", label, bound["opposite_bound"]))
    return '<dl class="stats">' + "".join(
        f'<div class="{cls}"><dt>{label}</dt><dd>{escape(str(value))}</dd></div>' for cls, label, value in values
    ) + "</dl>"


# Only the generated HTML formats contributions. The catalog announces updates,
# then we fetch the matching page to display its already-escaped rendering.
WATCH_SCRIPT = """
(() => {
  if (!['http:', 'https:'].includes(location.protocol)) return;
  const status = document.getElementById('watch-status');
  let paper = JSON.parse(document.getElementById('paper-snapshot').textContent);
  let timer, pending;
  const cadence = 60000;
  const watching = 'Watching for published results every minute.';
  status.hidden = false;
  status.textContent = watching;

  async function read(url, controller) {
    const response = await fetch(url, {cache: 'no-cache', mode: 'same-origin',
      credentials: 'omit', signal: controller.signal});
    if (!response.ok) throw new Error();
    return response;
  }
  async function refresh() {
    if (document.hidden || pending) return;
    const controller = new AbortController();
    pending = controller;
    const deadline = setTimeout(() => controller.abort(), 15000);
    try {
      const catalog = await (await read('../../papers.json', controller)).json();
      const next = catalog.papers.find(item => item.id === paper.id);
      if (!next) throw new Error();
      if (JSON.stringify(next) === JSON.stringify(paper)) {
        status.textContent = watching;
        return;
      }
      const html = await (await read(location.href, controller)).text();
      const page = new DOMParser().parseFromString(html, 'text/html');
      const rendered = JSON.parse(page.getElementById('paper-snapshot').textContent);
      const update = page.getElementById('published-problem');
      if (!update || JSON.stringify(rendered) !== JSON.stringify(next)) {
        status.textContent = 'A new edition is publishing. The last checked record is shown.';
        return;
      }
      if (document.hidden || controller.signal.aborted) return;
      const previous = document.getElementById('published-problem');
      const focused = previous.contains(document.activeElement) ? document.activeElement.href : null;
      const oldEvents = new Set(Array.from(previous.querySelectorAll('.entry'), e => e.id));
      for (const entry of update.querySelectorAll('.entry')) {
        if (!oldEvents.has(entry.id)) entry.classList.add('arrived');
      }
      previous.replaceWith(update);
      if (focused) Array.from(update.querySelectorAll('a')).find(a => a.href === focused)?.focus({preventScroll:true});
      document.title = page.title;
      paper = next;
      status.textContent = 'Published record updated. Watching for further results.';
    } catch {
      if (!document.hidden) status.textContent = 'Update unavailable. Showing the last published record. Retrying in a minute.';
    } finally {
      clearTimeout(deadline);
      pending = null;
      if (!document.hidden) timer = setTimeout(refresh, cadence);
    }
  }
  document.addEventListener('visibilitychange', () => {
    clearTimeout(timer);
    if (document.hidden) pending?.abort();
    else refresh();
  });
  refresh();
})();
"""


def _author_note(paper: dict[str, Any]) -> str:
    note = paper.get("author_note")
    if not isinstance(note, dict):
        return ""
    author = escape(note["author"])
    handle = note.get("handle")
    if isinstance(handle, str) and handle:
        byline = f'{author} (<a href="https://github.com/{quote(handle, safe="")}" rel="noopener noreferrer">@{escape(handle)}</a>)'
    else:
        byline = author
    date = escape(note["date"])
    link_html = ""
    raw_url = note.get("url")
    if isinstance(raw_url, str) and raw_url.startswith("https://"):
        safe_url = http_url(raw_url)
        if safe_url:
            link_html = f' · <a href="{escape(safe_url)}" rel="noopener noreferrer">Reference link</a>'
    return (
        f'<section class="history author-note" id="author-note"><h2>Author&#x27;s Note</h2>'
        f'<p>{escape(note["text"])}</p>'
        f'<p class="author-note-meta">&mdash; {byline} &middot; <time datetime="{date}">{date}</time>{link_html}</p>'
        f"</section>"
    )


def render_problem_page(
    paper: dict[str, Any], *, has_exhibit: bool = False, discussion_number: int | None = None,
) -> str:
    """Render the standalone page at problems/<canonical-id>/index.html."""
    pid = quote(paper["id"], safe="")
    canonical = f"{SITE_URL}/problems/{pid}/"
    title = escape(paper["title"])
    metric = escape(paper["bound"]["metric_name"])
    summary = escape(paper["summary"])
    actions = [("Contributor instructions for your agent", "../../join.txt")]
    if discussion_number:
        actions.append(("Research notes", "#research-notes"))
    if has_exhibit:
        actions.append(("Explore a witness", f"../../exhibits/{pid}.html"))
    state = "Closed" if paper["status"] == "closed" else "Open for improvements"
    source_links = [("Benchmark definition", f"{PAPERS_URL}/{pid}/README.md"),
                    ("Verifier", f"../../verifiers/{pid}/verify.py")]
    example = paper.get("verification", {}).get("witness_example")
    for _, url in result_links(paper["id"], {"artifact": example}):
        source_links.append(("Example witness", url))
    if url := http_url(paper.get("arxiv_url")):
        source_links.append(("arXiv paper", url))
    elif doi := paper.get("primary_doi"):
        source_links.append(("Source paper", f"https://doi.org/{quote(doi)}"))
    elif url := http_url(paper.get("source_attribution", {}).get("url")):
        source_links.append(("Source", url))
    roles = "".join(
        f"<div><dt>{role}</dt><dd>{_person(paper[field])}</dd></div>"
        for field, role in (("scouted_by", "Scout"), ("formalized_by", "Formalizer"), ("audited_by", "Auditor"))
        if paper.get(field)
    )
    credits = f'<section class="history"><h2>Benchmark credits</h2><dl class="credits">{roles}</dl></section>' if roles else ""
    author_note_html = _author_note(paper)
    author_note_issue_url = f"https://github.com/beatarxiv/beatarxiv/issues/new?title=Author%27s+Note+for+{pid}"
    author_cta = (
        f'<p class="author-note-cta">Author of this paper? '
        f'<a href="{author_note_issue_url}" rel="noopener noreferrer">Open an issue</a> '
        f"to add an Author&#x27;s Note (up to 500 characters + optional link).</p>"
    )
    notes = "".join(f"<li>{escape(note)}</li>" for note in paper.get("non_claims", []))
    scope = f"<details><summary>Scope of verification</summary><ul>{notes}</ul></details>" if notes else ""
    snapshot = json.dumps(paper, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    notes_panel = render_research_notes(paper["id"], discussion_number) if discussion_number else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{metric} · BeatArXiv</title><link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:url" content="{canonical}">
<meta property="og:title" content="{metric} · BeatArXiv"><meta name="description" content="{summary}">
<meta property="og:description" content="{summary}">
{THEME_HEAD}
<style>{PAGE_CSS}
.hero h1 {{ font-size:clamp(1.85rem, 4.4vw, 2.75rem); margin-top:.45rem; }}
.hero p, details {{ margin-top:.75rem; }}
.hero .state {{
  display:inline-block; margin-top:0; padding:.18rem .65rem; border-radius:999px;
  font-family:var(--mono); font-size:.74rem; font-weight:650;
  letter-spacing:.04em; text-transform:uppercase;
  background:color-mix(in srgb, var(--accent) 12%, transparent);
  border:1px solid color-mix(in srgb, var(--accent) 30%, transparent);
  color:var(--accent);
}}
.hero .state-closed {{
  background:color-mix(in srgb, var(--muted) 14%, transparent);
  border-color:color-mix(in srgb, var(--muted) 32%, transparent);
  color:var(--muted);
}}
.hero .stats .stat-best dd {{ color:var(--accent-2); }}
.hero .stats .stat-target dd {{ color:var(--warn); }}
.hero .stats .stat-opp dd {{ color:var(--accent); }}
.history > p {{ margin-top:.55rem; }}
.entry h3 {{ font-family:var(--mono); font-size:1.35rem; font-weight:700; color:var(--text); }}
.entry-beat h3 {{ color:var(--accent-2); }}
.entry-meta a {{ text-decoration:none; }}
.entry-meta a:hover time {{ color:var(--accent); text-decoration:underline; }}
.credits {{ display:grid; gap:.45rem; margin:.75rem 0 0; padding:1rem 1.2rem; background:var(--panel); border:1px solid var(--border); border-radius:10px; }}
.credits div {{ display:flex; flex-wrap:wrap; align-items:baseline; gap:.25rem 1rem; }}
.credits dd {{ margin:0; }}
.credits dt {{ min-width:6.5rem; color:var(--muted); font-size:.82rem; font-weight:600; text-transform:uppercase; letter-spacing:.04em; }}
.author-note {{
  background:var(--panel); border:1px solid var(--border); border-left:3px solid var(--accent);
  border-radius:10px; padding:1.15rem 1.35rem;
}}
.author-note h2 {{ font-size:1.15rem; color:var(--accent); }}
.author-note p {{ margin-top:.55rem; max-width:64ch; line-height:1.65; }}
.author-note-meta {{ color:var(--muted); font-size:.86rem; font-family:var(--mono); font-variant-numeric:tabular-nums; }}
.author-note-cta {{
  margin-top:1.75rem; padding:.8rem 1.05rem; border-radius:8px;
  background:var(--panel-alt); border:1px dashed var(--border);
  color:var(--muted); font-size:.88rem;
}}
details summary {{ cursor:pointer; color:var(--muted); font-weight:600; font-size:.9rem; }}
details ul {{ margin:.5rem 0 0; padding-left:1.25rem; color:var(--muted); font-size:.92rem; }}
#watch-status {{ margin-top:1.1rem; color:var(--muted); font-size:.85rem; font-family:var(--mono); }}
@media (prefers-reduced-motion:no-preference) {{
  .arrived {{ animation:record-arrived 3s ease-out; }}
  @keyframes record-arrived {{ from {{ background:var(--bg-grad); }} to {{ background:var(--panel); }} }}
}}
</style></head>
<body><main><a class="back" href="../../#paper-{pid}">← BeatArXiv scoreboard</a>
<div id="published-problem">
<header class="hero"><p class="state{' state-closed' if paper['status'] == 'closed' else ''}">{state}</p><h1>{metric}</h1><p>{summary}</p>
{_frontier(paper)}
{_links(actions)}</header>
{author_note_html}
<section class="history"><h2>Published results</h2>{_history(paper)}</section>
<section class="history"><h2>Paper baseline</h2><p>{escape(paper["bound"]["baseline_label"])}</p>
<p>{title}</p>{_links(source_links)}{scope}</section>
{credits}</div>
{author_cta}
<p id="watch-status" role="status" hidden></p>
{notes_panel}</main>
<script id="paper-snapshot" type="application/json">{snapshot}</script>
<script>{WATCH_SCRIPT}</script></body></html>
"""
