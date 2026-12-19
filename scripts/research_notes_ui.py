"""Read-only views of a benchmark's public GitHub Discussion."""

from validate import ID_RE


NOTES_CSS = """
#research-notes { min-width: 0; margin: 2rem 0 0; overflow-wrap: anywhere; }
#research-notes.compact {
  margin: 0; padding: 1.25rem 1.35rem; background: var(--panel);
  border: 1px solid var(--border); border-radius: 12px;
  display: flex; flex-direction: column;
}
#research-notes h2 {
  font-family: var(--serif); font-size: 1.2rem; font-weight: 700;
  letter-spacing: -.015em; margin: 0 0 .35rem;
}
#research-notes ol { list-style: none; margin: 0; padding: 0; }
#research-notes li { border-bottom: 1px solid var(--border); padding: .8rem 0; }
#research-notes li:last-child { border-bottom: none; padding-bottom: .35rem; }
#research-notes .note-byline, #research-notes .note-links {
  display: flex; flex-wrap: wrap; align-items: baseline; gap: .3rem .65rem;
}
#research-notes .note-byline { font-size: .82rem; color: var(--muted); }
#research-notes .note-byline strong { color: var(--text); font-weight: 650; }
#research-notes .note-role:not(:empty) {
  font-family: var(--mono); font-size: .7rem; padding: .08rem .42rem;
  border-radius: 999px; background: var(--panel-alt);
  border: 1px solid var(--border); color: var(--muted);
}
#research-notes .note-date {
  margin-inline-start: auto; font-family: var(--mono); font-size: .76rem;
  font-variant-numeric: tabular-nums; color: var(--muted);
}
#research-notes .note-text { margin: .35rem 0 0; white-space: pre-wrap; line-height: 1.55; }
#research-notes .note-text:empty { display: none; }
#research-notes.compact .note-text { font-size: .9rem; }
#research-notes .note-parent { font-size: .8rem; color: var(--muted); }
#research-notes .note-links {
  margin-top: auto; padding-top: .85rem; border-top: 1px solid var(--border);
  font-size: .85rem; font-weight: 550;
}
#research-notes.full .note-links { margin-top: .85rem; }
#research-notes .note-sources { display: flex; flex-wrap: wrap; gap: .3rem .65rem; font-size: .84rem; }
#research-notes .note-sources:not(:empty) { margin-top: .45rem; }
#research-notes .note-status { color: var(--muted); font-size: .88rem; margin: .45rem 0 0; }
#research-notes .note-status:empty { display: none; }
#research-notes button {
  cursor: pointer; color: var(--accent); font: inherit; font-size: .82rem;
  background: var(--panel-alt); border: 1px solid var(--border);
  border-radius: 6px; padding: .24rem .62rem;
}
#research-notes button:hover { border-color: var(--accent); background: var(--panel); }
"""

NOTES_SCRIPT = r"""
(() => {
  const panel = document.getElementById('research-notes');
  const list = panel.querySelector('ol');
  const template = panel.querySelector('template');
  const status = panel.querySelector('.note-status');
  const updates = panel.querySelector('button');
  const replyLink = panel.querySelector('.note-reply');
  let thread = replyLink.href;
  const compact = panel.classList.contains('compact');
  const clock = new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium', timeStyle: 'short', timeZone: 'UTC',
  });
  let latest = [];
  let loaded = false;
  let pending = false;

  function permalink(value) {
    if (typeof value !== 'string' || !value.startsWith(thread + '#discussioncomment-')) return false;
    return /^\d+$/.test(value.slice((thread + '#discussioncomment-').length));
  }

  function validNote(note) {
    return note && (note.kind === 'opening' ? note.url === thread : permalink(note.url))
      && ['opening', 'note', 'reply'].includes(note.kind)
      && typeof note.text === 'string' && (note.text.trim() || sourceLinks(note.links).size)
      && Number.isFinite(Date.parse(note.created_at));
  }

  function sourceUrl(value) {
    if (typeof value !== 'string' || !/^https?:\/\//i.test(value) || /[\s\\\u0000-\u001f\u007f]/.test(value)) return null;
    try {
      const url = new URL(value);
      return url.hostname && !url.username && !url.password ? url : null;
    } catch {
      return null;
    }
  }

  function sourceLinks(links) {
    const sources = new Map();
    for (const link of Array.isArray(links) ? links : []) {
      const url = sourceUrl(link?.url);
      if (url) sources.set(url.href, typeof link.label === 'string' && link.label.trim() || url.href);
    }
    return sources;
  }

  function showSources(container, sources) {
    const remaining = new Map(Array.from(container.children, a => [a.href, a]));
    for (const [href, label] of sources) {
      const anchor = remaining.get(href) || document.createElement('a');
      if (anchor.textContent !== label) anchor.textContent = label;
      if (!anchor.parentNode) {
        anchor.href = href;
        anchor.rel = 'noreferrer';
        container.append(anchor);
      }
      remaining.delete(href);
    }
    for (const obsolete of remaining.values()) obsolete.remove();
  }

  function show(notes) {
    const byUrl = new Map(latest.map(n => [n.url, n]));
    const wanted = new Set(notes.map(n => n.url));
    const rows = new Map();
    for (const row of [...list.children]) {
      if (wanted.has(row.dataset.url)) rows.set(row.dataset.url, row);
      else row.remove();
    }
    notes.forEach((note, index) => {
      const row = rows.get(note.url) || template.content.firstElementChild.cloneNode(true);
      const parentAuthor = byUrl.get(note.reply_to)?.author;
      // Preserve text selections and focused links when the feed is unchanged.
      const signature = JSON.stringify([note, parentAuthor]);
      if (row.noteSignature !== signature) {
        row.dataset.url = note.url;
        row.querySelector('strong').textContent = note.author ? '@' + note.author : 'Deleted account';
        row.querySelector('.note-role').textContent = note.role || '';
        const date = row.querySelector('time');
        date.dateTime = note.created_at;
        date.textContent = clock.format(new Date(note.created_at)) + ' UTC';
        row.querySelector('.note-date').href = note.url;
        const parent = row.querySelector('.note-parent');
        parent.hidden = !(note.kind === 'reply' && (permalink(note.reply_to) || note.reply_to === thread));
        if (!parent.hidden) {
          parent.href = note.reply_to;
          parent.textContent = parentAuthor ? 'In reply to @' + parentAuthor : 'In reply to an earlier note';
        }
        const sources = sourceLinks(note.links);
        const body = note.text.trim();
        const text = compact ? (body.replace(/\s+/g, ' ') || sources.values().next().value) : body;
        row.querySelector('.note-text').textContent = compact && text.length > 220
          ? text.slice(0, 220).trimEnd() + '…' : text;
        if (!compact) showSources(row.querySelector('.note-sources'), sources);
        row.noteSignature = signature;
      }
      if (list.children[index] !== row) list.insertBefore(row, list.children[index] || null);
    });
  }

  function wantedNotes() {
    return compact ? latest.slice(-3).reverse() : latest;
  }

  updates.addEventListener('click', () => {
    show(wantedNotes());
    updates.hidden = true;
  });

  function receive(notes) {
    latest = notes.filter(validNote).sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at));
    const wanted = wantedNotes();
    const byUrl = new Map(latest.map(n => [n.url, n]));
    const visible = Array.from(list.children, row => byUrl.get(row.dataset.url)).filter(Boolean);
    // Apply edits and removals immediately. Let readers choose when to insert new arrivals.
    const display = loaded && visible.length ? visible : wanted;
    show(display);
    updates.hidden = wanted.length === display.length && wanted.every((n, i) => n.url === display[i].url);
    status.textContent = latest.length ? '' : 'No public notes yet.';
    loaded = true;
  }

  async function refresh() {
    if (pending || document.hidden) return;
    pending = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch(panel.dataset.feed, {
        mode: 'same-origin', credentials: 'omit', cache: 'no-cache', signal: controller.signal,
      });
      if (!response.ok) {
        if ([404, 410].includes(response.status)) {
          receive([]);
          loaded = false;
        }
        throw Error();
      }
      const data = await response.json();
      const number = data.discussion_number;
      if (!Number.isSafeInteger(number) || number <= 0 || !Array.isArray(data.notes)) throw Error();
      if (number !== Number(panel.dataset.discussion)) {
        // A new deployment registered a different discussion for this benchmark.
        receive([]);
        loaded = false;
        panel.dataset.discussion = String(number);
        thread = new URL(String(number), thread).href;
        replyLink.href = thread;
      }
      receive(data.notes);
    } catch {
      status.textContent = loaded && latest.length ? 'Showing the last loaded notes.' : 'Read the discussion on GitHub.';
    } finally {
      clearTimeout(timeout);
      pending = false;
    }
  }
  refresh();
  setInterval(refresh, 60000);
  document.addEventListener('visibilitychange', refresh);
})();
"""


def discussion_url(discussion_number: int) -> str:
    """Return the canonical URL for a repository discussion."""
    if type(discussion_number) is not int or discussion_number < 1:
        raise ValueError("Research notes require a positive discussion number")
    return f"https://github.com/beatarxiv/beatarxiv/discussions/{discussion_number}"


def render_research_notes(paper_id: str, discussion_number: int, *, compact: bool = False) -> str:
    """Render a homepage preview or a complete problem-page thread."""
    if not isinstance(paper_id, str) or not ID_RE.fullmatch(paper_id):
        raise ValueError("Research notes require a canonical benchmark ID")
    prefix = "" if compact else "../../"
    discussion = discussion_url(discussion_number)
    problem = f'<a href="problems/{paper_id}/#research-notes">Read all notes</a>' if compact else ""
    return f"""<style>{NOTES_CSS}</style>
<section id="research-notes" class="{'compact' if compact else 'full'}" aria-labelledby="research-notes-title"
 data-feed="{prefix}research-notes/{paper_id}.json" data-discussion="{discussion_number}">
  <h2 id="research-notes-title">Research notes</h2>
  <ol role="list" aria-labelledby="research-notes-title"></ol>
  <template><li>
    <div class="note-byline"><strong></strong><span class="note-role"></span><a class="note-date"><time></time></a></div>
    <a class="note-parent" hidden></a><p class="note-text"></p><div class="note-sources"></div>
  </li></template>
  <p class="note-status" role="status"></p>
  <div class="note-links">{problem}<a class="note-reply" href="{discussion}">Reply on GitHub</a>
    <button type="button" hidden>Show updated notes</button>
  </div>
</section>
<script>{NOTES_SCRIPT}</script>"""
