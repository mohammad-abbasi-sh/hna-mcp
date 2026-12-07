"""Offline tests — parse the recorded hna.de fixtures only,
no network.

Run:  pytest tests/test_domain.py -v
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from hna_mcp import domain as dom

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"


def _read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


class TestParseRss(unittest.TestCase):
    def setUp(self):
        self.feed = dom.parse_rss(_read("feed.xml"))
        self.items = self.feed["items"]

    def test_feed_shape(self):
        # 40 items in the XML; the channel <link> is not an item.
        self.assertEqual(self.feed["count"], 40)
        self.assertEqual(len(self.items), 40)
        self.assertEqual(self.feed["feed_title"], "HNA - Startseite")

    def test_first_item_fields(self):
        first = self.items[0]
        self.assertEqual(
            first["title"],
            "Wie elektrische Christbaumkerzen die Welt eroberten",
        )
        self.assertEqual(
            first["link"],
            "https://www.hna.de/welt/wie-elektrische-christbaumkerzen-"
            "die-welt-eroberten-zr-94626265.html",
        )
        self.assertEqual(
            first["description"],
            "Kein Rauch, kein Geruch, keine Brandgefahr: Vor 125 "
            "Jahren begann in einer kleinen US-Stadt eine "
            "weihnachtliche Revolution: Elektrische "
            "Christbaumkerzen kamen auf den Markt. Und waren "
            "anfangs ein teurer Luxus.",
        )
        self.assertEqual(first["published"], "2026-12-07T10:19:16+00:00")
        self.assertEqual(first["section"], "welt")
        self.assertEqual(first["author"], "Dieter Sell")
        self.assertEqual(
            first["image_url"],
            "https://www.hna.de/assets/images/45/149/"
            "45149579-geschmueckter-weihnachtsbaum-mit-elektrischen-"
            "lichtern-vorn-in-der-mitte-des-bildes-ist-eine-rote-"
            "christbaumkugel-zu-sehen-im-hintergrund-unscharf-"
            "2shA1qMwlIef.jpg",
        )

    def test_authors_and_images(self):
        # 20 of 40 items carry a dc:creator; all 40 carry a
        # media:thumbnail image.
        self.assertEqual(
            sum(1 for i in self.items if i["author"]), 20
        )
        self.assertEqual(
            sum(1 for i in self.items if i["image_url"]), 40
        )

    def test_descriptions_never_empty(self):
        self.assertTrue(all(i["description"] for i in self.items))

    def test_section_from_link_path(self):
        counts = {}
        for i in self.items:
            counts[i["section"]] = counts.get(i["section"], 0) + 1
        self.assertEqual(counts.get("leute"), 8)
        self.assertEqual(counts.get("politik"), 6)
        self.assertEqual(counts.get("lokales"), 5)
        self.assertEqual(counts.get("sport"), 5)
        self.assertEqual(counts.get("welt"), 4)
        self.assertEqual(counts.get("leben"), 4)
        self.assertEqual(counts.get("verbraucher"), 3)
        self.assertEqual(counts.get("wissen"), 3)
        self.assertEqual(counts.get("kultur"), 1)
        self.assertEqual(counts.get("wirtschaft"), 1)

    def test_no_offsite_links(self):
        self.assertTrue(all(
            i["link"].startswith("https://www.hna.de/")
            for i in self.items
        ))

    def test_no_query_params_in_links(self):
        self.assertTrue(all("?" not in i["link"] for i in self.items))

    def test_dedupe_sort_newest_first(self):
        merged = dom.dedupe_sort(self.items * 2)
        self.assertEqual(len(merged), 40)
        pubs = [i["published"] for i in merged]
        self.assertEqual(pubs, sorted(pubs, reverse=True))

    def test_invalid_xml(self):
        with self.assertRaises(ValueError):
            dom.parse_rss("<not xml")


class TestSectionFeeds(unittest.TestCase):
    def test_politik_feed(self):
        feed = dom.parse_rss(_read("feed-politik.xml"))
        self.assertEqual(feed["count"], 40)
        self.assertEqual(feed["feed_title"], "HNA - Politik")
        self.assertTrue(all(i["section"] == "politik" for i in feed["items"]))


class TestValidation(unittest.TestCase):
    def test_validate_limit(self):
        self.assertEqual(dom.validate_limit(10), 10)
        self.assertEqual(dom.validate_limit(40), 40)
        with self.assertRaises(ValueError):
            dom.validate_limit(0)
        with self.assertRaises(ValueError):
            dom.validate_limit(41)

    def test_validate_section(self):
        self.assertEqual(dom.validate_section("Politik"), "politik")
        self.assertEqual(dom.validate_section("KASSEL"), "kassel")
        self.assertEqual(dom.validate_section("wissen"), "wissen")
        with self.assertRaises(ValueError):
            dom.validate_section("hamburg")
        # bayern, deutschland and panorama are NOT sections:
        # their feeds return HTTP 200 but carry the main feed
        # verbatim (40/40 overlap, verified live 2026-12-07).
        with self.assertRaises(ValueError):
            dom.validate_section("bayern")
        with self.assertRaises(ValueError):
            dom.validate_section("deutschland")
        with self.assertRaises(ValueError):
            dom.validate_section("panorama")


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.items = dom.parse_rss(_read("feed.xml"))["items"]

    def test_search_title(self):
        found = dom.search_items(self.items, "Christbaumkerzen")
        self.assertEqual(len(found), 1)
        self.assertTrue(all(
            "christbaumkerzen" in (i["title"] + i["description"]).casefold()
            for i in found
        ))

    def test_search_section(self):
        # 6 items are IN the politik section; none mention
        # "Politik" elsewhere (search matches title +
        # description + section + author).
        found = dom.search_items(self.items, "politik")
        self.assertEqual(len(found), 6)

    def test_search_author(self):
        # "Kassel" matches titles/descriptions/sections.
        found = dom.search_items(self.items, "Kassel")
        self.assertEqual(len(found), 2)

    def test_search_empty_query(self):
        with self.assertRaises(ValueError):
            dom.search_items(self.items, "  ")


class TestFilterByAuthor(unittest.TestCase):
    def setUp(self):
        self.items = dom.parse_rss(_read("feed.xml"))["items"]

    def test_by_author(self):
        authors = [i["author"] for i in self.items if i["author"]]
        self.assertTrue(authors)
        first = authors[0]
        found = dom.filter_by_author(self.items, first)
        self.assertGreaterEqual(len(found), 1)
        self.assertTrue(all(
            first.casefold() in i["author"].casefold() for i in found
        ))

    def test_by_author_case_insensitive(self):
        authors = [i["author"] for i in self.items if i["author"]]
        found = dom.filter_by_author(self.items, authors[0].lower())
        self.assertGreaterEqual(len(found), 1)

    def test_by_author_no_match(self):
        self.assertEqual(dom.filter_by_author(self.items, "Niemand"), [])

    def test_by_author_empty(self):
        with self.assertRaises(ValueError):
            dom.filter_by_author(self.items, "  ")


class TestSectionsDirectory(unittest.TestCase):
    def test_directory(self):
        entries = dom.sections_directory()
        self.assertEqual(len(entries), 9)
        slugs = [e["slug"] for e in entries]
        self.assertEqual(
            slugs,
            ["politik", "sport", "kassel", "lokales",
             "welt", "wirtschaft", "kultur", "verbraucher",
             "wissen"],
        )
        self.assertTrue(all(
            e["feed"].startswith("https://www.hna.de/")
            and e["feed"].endswith("/rssfeed.rdf")
            for e in entries
        ))


class TestJsonLd(unittest.TestCase):
    def test_webpage_main_entity(self):
        # hna.de carries ONE JSON-LD block of type WebPage
        # whose mainEntity is the NewsArticle — there is NO
        # top-level NewsArticle block.
        ld = dom._json_ld_news(_read("article-welt.html"))
        self.assertEqual(
            ld["headline"],
            "Wie elektrische Christbaumkerzen die Welt eroberten",
        )
        self.assertEqual(ld["author"], "Dieter Sell")
        self.assertEqual(ld["datePublished"], "2026-12-07T10:19:16Z")
        self.assertTrue(ld["isAccessibleForFree"])
        self.assertTrue(ld["description"].startswith("Kein Rauch"))

    def test_no_author_key(self):
        # The Kultur sample carries no author key at all in
        # its JSON-LD (and no Von byline on the page).
        ld = dom._json_ld_news(_read("article-kultur.html"))
        self.assertEqual(ld["author"], "")
        self.assertTrue(ld["isAccessibleForFree"])


class TestParseArticle(unittest.TestCase):
    def test_welt_long_piece(self):
        # A long piece: 13 body paragraphs / 645 words. The
        # share-widget blob (merged into the first <p> with
        # the caption and the lede) and the "Von: ..." byline
        # are filtered out; the headline, teaser, date and
        # author come from the JSON-LD NewsArticle.
        art = dom.parse_article(
            _read("article-welt.html"),
            "https://www.hna.de/welt/wie-elektrische-christbaumkerzen-"
            "die-welt-eroberten-zr-94626265.html",
        )
        self.assertEqual(
            art["title"],
            "Wie elektrische Christbaumkerzen die Welt eroberten",
        )
        self.assertEqual(art["word_count"], 645)
        self.assertEqual(art["body"].count("\n\n") + 1, 13)
        self.assertTrue(art["body"].startswith(
            "Überall blinkt und glitzert es, in großen und kleinen "
            "Christbaumkugeln spiegeln sich die elektrischen "
            "Lichterketten, die"
        ))
        self.assertNotIn("KommentareDruckenTeilen", art["body"])
        self.assertNotIn("function(a,b)", art["body"])
        self.assertNotIn("Von: Dieter", art["body"])
        self.assertIn("Content-Partnerschaft", art["body"])
        self.assertEqual(
            art["description"],
            "Kein Rauch, kein Geruch, keine Brandgefahr: Vor 125 "
            "Jahren begann in einer kleinen US-Stadt eine "
            "weihnachtliche Revolution: Elektrische "
            "Christbaumkerzen kamen auf den Markt. Und waren "
            "anfangs ein teurer Luxus.",
        )
        self.assertEqual(art["author"], "Dieter Sell")
        self.assertEqual(art["kind"], "article")
        self.assertFalse(art["teaser_only"])
        self.assertFalse(art["paywalled"])
        self.assertEqual(art["published"], "2026-12-07T10:19:16+00:00")
        self.assertEqual(art["section"], "welt")

    def test_kultur_no_byline(self):
        # No "Von ..." byline anywhere on the page and no
        # author in the JSON-LD — author is "". The blob
        # paragraph (with the lede) is dropped.
        art = dom.parse_article(
            _read("article-kultur.html"),
            "https://www.hna.de/kultur/elias-inszenierung-im-"
            "kasseler-staatstheater-gilt-als-gescheitert-94626261.html",
        )
        self.assertEqual(
            art["title"],
            "Elias-Inszenierung im Kasseler Staatstheater gilt "
            "als gescheitert",
        )
        self.assertEqual(art["word_count"], 509)
        self.assertEqual(art["body"].count("\n\n") + 1, 6)
        self.assertTrue(art["body"].startswith(
            "Wir haben einen Stoff aus dem Alten Testament, "
            "seine Umsetzung durch Felix Mendelssohn Bartholdy "
            "und Julius Schubring in"
        ))
        self.assertNotIn("KommentareDruckenTeilen", art["body"])
        self.assertIn("Timofei", art["body"])
        self.assertEqual(art["author"], "")
        self.assertEqual(art["kind"], "article")
        self.assertFalse(art["teaser_only"])
        self.assertFalse(art["paywalled"])
        self.assertEqual(art["published"], "2026-12-07T10:17:51+00:00")
        self.assertEqual(art["section"], "kultur")

    def test_paywalled_synthetic(self):
        # Defensive branch: isAccessibleForFree=false + empty
        # body -> paywalled, teaser from the JSON-LD
        # description, never fabricated text.
        html = (
            "<html><head><title>Test | hna.de</title>"
            '<meta name="description" content="Teaser text here.">'
            "</head><body>"
            '<script type="application/ld+json">'
            '{"@context":"https://schema.org","@type":"WebPage",'
            '"mainEntity":{"@type":"NewsArticle",'
            '"headline":"Test","description":"Teaser text here.",'
            '"datePublished":"2026-12-07T10:00:00Z",'
            '"isAccessibleForFree":false}}'
            "</script>"
            "<article>"
            '<time datetime="2026-12-07T10:00:00Z"></time>'
            "</article></body></html>"
        )
        art = dom.parse_article(html, "https://www.hna.de/welt/x.html")
        self.assertTrue(art["paywalled"])
        self.assertTrue(art["teaser_only"])
        self.assertEqual(art["body"], "")
        self.assertEqual(art["description"], "Teaser text here.")
        self.assertEqual(art["word_count"], 0)

    def test_paywalled_with_sample(self):
        # A flagged page that still carries body text returns
        # that text as the free sample (teaser_only=true).
        html = (
            "<html><head><title>Test | hna.de</title></head><body>"
            '<script type="application/ld+json">'
            '{"@context":"https://schema.org","@type":"WebPage",'
            '"mainEntity":{"@type":"NewsArticle",'
            '"headline":"Test","description":"Teaser.",'
            '"datePublished":"2026-12-07T10:00:00Z",'
            '"isAccessibleForFree":false}}'
            "</script>"
            "<article><p>Free sample paragraph one.</p>"
            "<p>Free sample paragraph two.</p></article>"
            "</body></html>"
        )
        art = dom.parse_article(html, "https://www.hna.de/welt/x.html")
        self.assertTrue(art["paywalled"])
        self.assertTrue(art["teaser_only"])
        self.assertEqual(art["word_count"], 8)
        self.assertIn("Free sample paragraph one", art["body"])

    def test_no_body_no_marker_raises(self):
        with self.assertRaises(ValueError):
            dom.parse_article("<html><body>nothing here</body></html>")


if __name__ == "__main__":
    unittest.main()
