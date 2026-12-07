# hna-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/hna-mcp

Unofficial **read-only** MCP server for **[hna.de](https://www.hna.de)** (HNA, the Hessische/Niedersächsische Allgemeine) — the Kassel regional daily (Ippen group), founded 1945, ~160k daily print circulation, the largest news portal in its region — via its official RSS feeds (no key, no login) and article pages, whose full text comes from the server-rendered `<article>` paragraphs. Latest news, news by section, keyword search, news by author, the sections directory, and full article text. No key, no login.

> Built by Mohammad Abbasi as part of the "Germany MCP factory". Not affiliated with hna.de.

## For AI agents

Add to your MCP client config (stdio):

```json
{
  "mcpServers": {
    "hna": {
      "command": "uvx",
      "args": ["hna-mcp==0.1.0"]
    }
  }
}
```

Or run locally: `python -m hna_mcp.server` (needs `mcp<2`, `httpx`).

## Tools

| Tool | Description |
|------|-------------|
| `hna_latest` | Latest hna.de news (the official main RSS feed, 40 items), newest first — `limit` 1..40. Every item carries a title, a per-article link, a teaser, the section (from the link path), the author (dc:creator — empty on about half of the items), an image URL (media:thumbnail, 1200x675) and publish time |
| `hna_by_section` | Latest hna.de news from one section (the official section RSS feed, 40 items) — `section`: `politik`, `sport`, `kassel`, `lokales`, `welt`, `wirtschaft`, `kultur`, `verbraucher` or `wissen`; `limit` 1..40. bayern, deutschland and panorama are NOT sections (their feeds return HTTP 200 but carry the main feed verbatim) |
| `hna_search_news` | Search hna.de news by keyword (title + teaser + section + author) across the official main RSS feed and the nine section feeds — `query` (e.g. "Kassel" or "Weihnachten"), `limit` 1..40. Newest first, de-duplicated by link |
| `hna_by_author` | Latest hna.de news by one author (the feeds' dc:creator field) across the main + section feeds — `author` (e.g. "Dieter Sell", substring match, case-insensitive), `limit` 1..40. About half of the feed items carry no author, so those never match |
| `hna_sections` | The hna.de sections with their official RSS feed URLs — politik, sport, kassel, lokales, welt, wirtschaft, kultur, verbraucher, wissen |
| `hna_get_article` | Full text of one hna.de article page (the server-rendered `<article>` paragraphs) — `url`: a hna.de article URL (/welt/<slug>-zr-<id>.html). Returns title, publish time, author ("" on agency pieces without a byline), section, body text and word count. A paywalled page, if one appears, returns `paywalled: true` with the teaser only (or the free sample, when the page carries one). Feed URLs, the home page and off-site links are refused |
| `hna_health` | Reachability probe (ok / blocked / error) — one polite request |

Example output (`hna_latest`, `limit` 1):

```json
{"feed_title": "HNA - Startseite", "total_results": 40, "count": 1,
 "items": [
  {"title": "Wie elektrische Christbaumkerzen die Welt eroberten",
   "link": "https://www.hna.de/welt/wie-elektrische-christbaumkerzen-die-welt-eroberten-zr-94626265.html",
   "description": "Kein Rauch, kein Geruch, keine Brandgefahr: Vor 125 Jahren begann in einer kleinen US-Stadt eine weihnachtliche Revolution: Elektrische Christbaumkerzen kamen auf den Markt. Und waren anfangs ein teurer Luxus.",
   "published": "2026-12-07T10:19:16+00:00",
   "section": "welt", "author": "Dieter Sell",
   "image_url": "https://www.hna.de/assets/images/45/149/45149579-geschmueckter-weihnachtsbaum-mit-elektrischen-lichtern-vorn-in-der-mitte-des-bildes-ist-eine-rote-christbaumkugel-zu-sehen-im-hintergrund-unscharf-2shA1qMwlIef.jpg"},
  ...]}
```

Notes:
- The server reads the official **RSS feeds** — main feed `https://www.hna.de/rssfeed.rdf` (40 items, channel title "HNA - Startseite", verified live 2026-12-07) and the nine section feeds `https://www.hna.de/<section>/rssfeed.rdf` (40 items each: politik, sport, kassel, lokales, welt, wirtschaft, kultur, verbraucher, wissen — all verified live 2026-12-07; section feeds carry distinct items, the main feed overlaps politik by only 6 of 40 items, sport by 5, lokales by 5, kassel by 0).
- **Three feeds are the main feed verbatim and are NOT sections:** /bayern/rssfeed.rdf, /deutschland/rssfeed.rdf and /panorama/rssfeed.rdf each overlap the main feed 40/40 (the panorama feed's channel title is even "HNA - Startseite"). They are rejected by `hna_by_section`, like tz.de's empty wetter feed.
- **Feed items carry an author and an image, but no category** — the section is derived from the link path (/politik/, /kassel/, …). 20 of 40 main-feed items carry a `dc:creator` author; all 40 carry a `media:thumbnail` image (1200x675). All 40 sampled feed links are on hna.de — no off-site links were seen, but the guard stays. The main feed's link-path sections also include `leute` and `leben`, which have no section feed of their own.
- **Article text, honestly:** hna.de pages carry **one JSON-LD block of type WebPage whose mainEntity is a NewsArticle** (headline, description, datePublished, author, isAccessibleForFree — NO articleBody) — the body is read from the `<article>` paragraphs. The chrome paragraphs are filtered out: the "Von: …" / "Von …" byline (kept as the author — "Von: Dieter Sell" at the top on one sampled page; the Kultur sample has no byline at all, and its JSON-LD carries no author either), the "KommentareDruckenTeilen…" share-widget blob — which on hna is **merged into the first `<p>` together with the image caption and the lede, so the whole paragraph is dropped** — and promo paragraphs ("Ihr Qualitäts-Ticket der …", "Unser Newsletter versorgt Sie jeden Abend …"). The teaser comes from the JSON-LD description instead of the lede paragraph. The cooperation credit ("Dieser Artikel entstand in einer Content-Partnerschaft mit …") is real article text and is kept. Sampled: a Welt article 13 paragraphs / 645 words, a Kultur article 6 paragraphs / 509 words.
- **The date comes from the JSON-LD datePublished**, falling back to the `<time datetime="…Z">` tag (ISO, UTC) — hna pages carry no "Stand:" date line.
- **Paywall (defensive, unverified):** no "HNA+" marker and no dataLayer `isPaywallContent` flag appeared on either sampled article; both are `isAccessibleForFree=true` — no paywalled article could be sampled. The paywall branch (marker or `isAccessibleForFree=false` + empty body → `paywalled: true` + teaser; a flagged page that still carries body text returns that text as the free sample) is implemented and unit-tested with synthetic fixtures; a page with no usable body and no paywall signal raises an error, never a fabricated paywall claim.
- **No video pages:** no video links were found in any feed (all 40 main-feed links end in `.html`) — there is no video branch.
- **Name note:** `hna-mcp` is free on PyPI and npm (both 404) and the official MCP registry lists no hna.de server — a totally free lane.
- Data: hna.de's public RSS feeds and article pages — no key, no login, read-only.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — offline, parses the real captured feeds (main 40 items, Politik 40) plus two real article pages (Welt, Kultur) and synthetic paywall fixtures
- `tests/test_live.py` — cautious live requests against hna.de

Tests: 37/37 green (28 offline + 9 live, 2026-12-07).

## License

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — free for personal and non-commercial use; commercial use needs a separate license (see LICENSE).

---

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
