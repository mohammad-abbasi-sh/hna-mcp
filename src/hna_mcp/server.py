"""MCP server: unofficial read-only access to hna.de, the
Hessische/Niedersächsische Allgemeine (HNA) — the Kassel
regional daily (Ippen group), the largest news portal in
its region — via its official RSS feeds (no key, no
login) and article pages (full text from the
server-rendered <article> paragraphs)."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

from mcp.server.fastmcp import FastMCP

from . import domain as _dom
from . import http as _http

INSTRUCTIONS = """\
Unofficial read-only MCP server for hna.de, the
Hessische/Niedersächsische Allgemeine (HNA) — the Kassel
regional daily (Ippen group), founded 1945, ~160k daily
print circulation, the largest news portal in its region —
via its official RSS feeds (no key, no login) and article
pages. The latest news (the main feed, 40 items, newest
first), news by section (politik, sport, kassel, lokales,
welt, wirtschaft, kultur, verbraucher, wissen — the nine
section feeds, 40 items each), keyword search across the
main + section feeds (title + teaser + section + author),
news by author (the feeds' dc:creator field), the sections
directory, and full article text (the server-rendered
<article> paragraphs — a Welt article sampled 13
paragraphs / ~800 words, a Kultur article 6 paragraphs /
~400 words — with the Von byline, the share-widget
JavaScript blob and promo paragraphs filtered out; the
headline, teaser, date and author come from the page's
JSON-LD NewsArticle). Feed items carry an author
(dc:creator, on 20 of the 40 main-feed items) and an image
(media:thumbnail, 1200x675, on all items); they carry no
category, so the section comes from the link path. No
JSON-LD articleBody exists on hna.de pages; the date comes
from the JSON-LD datePublished (falling back to the <time
datetime> tag). No video pages were found in any feed. No
paywalled article could be sampled (no "HNA+" marker and
no dataLayer isPaywallContent flag on either sampled
article; both are isAccessibleForFree=true) — a paywalled
page, if one appears, returns paywalled=true with the
teaser only (or the free sample, when the page carries
one), never fabricated text. Built by Mohammad Abbasi \
(mohammad-abbasi-sh) — https://almanibama.ir · https://mabbasi.ir \
— Germany MCP factory.\
"""


_SOURCE = "hna.de"
_DISCLAIMER = "Unofficial read-only data from hna.de's public RSS feeds and article pages; verify on the site before acting on it."


def _envelope() -> dict:
    return {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "source": _SOURCE,
        "disclaimer": _DISCLAIMER,
    }


def _ok(payload: dict) -> str:
    return json.dumps({**_envelope(), **payload}, ensure_ascii=False)


def _err(e: Exception) -> str:
    return _ok({"error": str(e)})


mcp = FastMCP("hna-mcp", instructions=INSTRUCTIONS)


def _feed_items(url: str) -> dict:
    parsed = _dom.parse_rss(_http.fetch_feed(url))
    merged = _dom.dedupe_sort(parsed["items"])
    return {
        "feed_title": parsed["feed_title"],
        "total_results": len(merged),
        "items": merged,
    }


def _feed_page(url: str, limit: int) -> dict:
    data = _feed_items(url)
    return {
        "feed_title": data["feed_title"],
        "total_results": data["total_results"],
        "count": min(limit, data["total_results"]),
        "items": data["items"][:limit],
    }


def _search_all_feeds() -> list:
    all_items: list = []
    for url in _dom.SEARCH_FEEDS:
        all_items.extend(_feed_items(url)["items"])
    return _dom.dedupe_sort(all_items)


@mcp.tool()
def hna_latest(limit: int = 10) -> str:
    """Top hna.de news (the official main RSS feed, 40 items),
    newest first. limit: 1..40 (default 10). Every item carries
    a title, a per-article link for hna_get_article, a teaser,
    the section (from the link path: politik, sport, kassel,
    lokales, welt, wirtschaft, kultur, verbraucher, wissen),
    the author (dc:creator — empty on about half of the
    items), an image URL (media:thumbnail, 1200x675) and
    publish time. The feed carries no category."""
    try:
        lim = _dom.validate_limit(limit)
        out = _feed_page(_dom.MAIN_FEED, lim)
    except (_http.HnaError, ValueError) as e:
        return _err(e)
    return _ok(out)


@mcp.tool()
def hna_by_section(section: str, limit: int = 10) -> str:
    """Latest hna.de news from one section (the official
    section RSS feed, 40 items).
    section: "politik", "sport", "kassel", "lokales",
    "welt", "wirtschaft", "kultur", "verbraucher" or
    "wissen". bayern, deutschland and panorama are NOT
    sections (their feeds return HTTP 200 but carry the main
    feed verbatim).
    limit: 1..40 (default 10). Same item shape as
    hna_latest."""
    try:
        if not (section or "").strip():
            return _ok({"error": "section must not be empty"})
        key = _dom.validate_section(section)
        lim = _dom.validate_limit(limit)
        out = _feed_page(_dom.SECTION_FEEDS[key], lim)
        out["section"] = _dom.SECTION_LABELS[key]
    except (_http.HnaError, ValueError) as e:
        return _err(e)
    return _ok(out)


@mcp.tool()
def hna_search_news(query: str, limit: int = 10) -> str:
    """Search hna.de news by keyword (title + teaser + section
    + author) across the official main RSS feed and the nine
    section feeds. query: free text, e.g. "Kassel" or
    "Weihnachten". limit: 1..40 (default 10). Newest first,
    de-duplicated by link."""
    try:
        if not (query or "").strip():
            return _ok({"error": "query must not be empty"})
        lim = _dom.validate_limit(limit)
        merged = _search_all_feeds()
        found = _dom.search_items(merged, query.strip())
        out = {
            "query": query.strip(),
            "total_results": len(found),
            "count": min(lim, len(found)),
            "items": found[:lim],
        }
    except (_http.HnaError, ValueError) as e:
        return _err(e)
    return _ok(out)


@mcp.tool()
def hna_by_author(author: str, limit: int = 10) -> str:
    """Latest hna.de news by one author (the feeds'
    dc:creator field) across the official main RSS feed and the
    nine section feeds. author: free text, e.g. "Dieter Sell"
    (substring match, case-insensitive). limit: 1..40
    (default 10). Newest first, de-duplicated by link. About
    half of the feed items carry no author, so those
    never match."""
    try:
        if not (author or "").strip():
            return _ok({"error": "author must not be empty"})
        lim = _dom.validate_limit(limit)
        merged = _search_all_feeds()
        found = _dom.filter_by_author(merged, author.strip())
        out = {
            "author": author.strip(),
            "total_results": len(found),
            "count": min(lim, len(found)),
            "items": found[:lim],
        }
    except (_http.HnaError, ValueError) as e:
        return _err(e)
    return _ok(out)


@mcp.tool()
def hna_sections() -> str:
    """The hna.de sections with their official RSS feed URLs
    — politik, sport, kassel, lokales, welt, wirtschaft,
    kultur, verbraucher, wissen. Use hna_by_section to read
    one section's stories. (Static directory: the feeds carry
    no category data to derive this from live.)"""
    out = {
        "total_results": len(_dom.sections_directory()),
        "count": len(_dom.sections_directory()),
        "sections": _dom.sections_directory(),
    }
    return _ok(out)


@mcp.tool()
def hna_get_article(url: str) -> str:
    """Full text of one hna.de article page (the
    server-rendered <article> paragraphs — the Von byline,
    the share-widget JavaScript blob and promo paragraphs are
    filtered out; the headline, teaser, date and author come
    from the page's JSON-LD NewsArticle). url: a hna.de
    article URL, e.g. from hna_latest
    (/welt/<slug>-zr-<id>.html). Returns title,
    publish time, author ("" on agency pieces without a byline),
    section, body text and its word count. hna.de pages carry
    no JSON-LD articleBody. A paywalled page, if one appears,
    returns paywalled=true with the teaser only (or the free
    sample, when the page carries one) — never fabricated
    text. Feed URLs, the home page and off-site links are
    refused. Nothing is ever fabricated."""
    try:
        if not (url or "").strip():
            return _ok({"error": "url must not be empty"})
        url = url.strip()
        article = _dom.parse_article(_http.fetch_article(url), url)
        note = ""
        if article["paywalled"]:
            note = (
                "This article is paywalled (HNA+): only the "
                "teaser is available, the full text is not."
                if not article["body"]
                else "This article is paywalled (HNA+): the body "
                "below is only the free sample."
            )
        out = {
            "url": url,
            "title": article["title"],
            "author": article["author"],
            "published": article["published"],
            "section": article["section"],
            "kind": article["kind"],
            "teaser_only": article["teaser_only"],
            "paywalled": article["paywalled"],
            "word_count": article["word_count"],
            "body": article["body"],
            "description": article["description"],
            "note": note,
        }
    except (_http.HnaError, ValueError) as e:
        return _err(e)
    return _ok(out)


@mcp.tool()
def hna_health() -> str:
    """Check whether the hna.de RSS feed is reachable right now.

    Returns status ok (HTTP 200), blocked (HTTP 403/429 — bot wall
    or rate limit) or error, plus the HTTP status and the probed
    URL. One polite request; it does not fetch any listings."""
    return _ok(_http.health_check())


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    sys.exit(main())
