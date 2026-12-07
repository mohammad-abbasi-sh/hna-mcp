# hna-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/hna-mcp

Inoffizieller **schreibgeschützter** MCP-Server für **[hna.de](https://www.hna.de)** (HNA, die Hessische/Niedersächsische Allgemeine) — die Kasseler Regionalzeitung (Ippen-Gruppe), gegründet 1945, ~160.000 verkaufte Exemplare täglich, das größte Nachrichtenportal ihrer Region — über die offiziellen RSS-Feeds (kein Schlüssel, kein Login) und Artikelseiten, deren Volltext aus den serverseitig gerenderten `<article>`-Absätzen stammt. Neueste Meldungen, Nachrichten nach Rubrik, Stichwortsuche, Nachrichten nach Autor, das Rubrikenverzeichnis und Artikeltexte. Kein Schlüssel, kein Login.

> Gebaut von Mohammad Abbasi im Rahmen der „Germany MCP factory". Nicht mit hna.de verbunden.

## Für KI-Agenten

In die MCP-Client-Konfiguration eintragen (stdio):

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

Oder lokal starten: `python -m hna_mcp.server` (benötigt `mcp<2`, `httpx`).

## Tools

| Tool | Beschreibung |
|------|-------------|
| `hna_latest` | Neueste hna.de-Meldungen (der offizielle Haupt-RSS-Feed, 40 Einträge), neueste zuerst — `limit` 1..40. Jeder Eintrag hat Titel, Link zum Artikel, Teaser, Rubrik (aus dem Linkpfad), Autor (dc:creator — bei etwa der Hälfte der Einträge leer), Bild-URL (media:thumbnail, 1200x675) und Veröffentlichungszeit |
| `hna_by_section` | Neueste hna.de-Meldungen aus einer Rubrik (der offizielle Rubriken-RSS-Feed, 40 Einträge) — `section`: `politik`, `sport`, `kassel`, `lokales`, `welt`, `wirtschaft`, `kultur`, `verbraucher` oder `wissen`; `limit` 1..40. Bayern, Deutschland und Panorama sind KEINE Rubriken (ihre Feeds liefern HTTP 200, enthalten aber den Haupt-Feed wortwörtlich) |
| `hna_search_news` | hna.de-Meldungen nach Stichwort suchen (Titel + Teaser + Rubrik + Autor) im Haupt-Feed und den neun Rubriken-Feeds — `query` (z. B. „Kassel" oder „Weihnachten"), `limit` 1..40. Neueste zuerst, nach Link dedupliziert |
| `hna_by_author` | Neueste hna.de-Meldungen eines Autors (das dc:creator-Feld der Feeds) im Haupt- und Rubriken-Feed — `author` (z. B. „Dieter Sell", Teilstring, Groß-/Kleinschreibung egal), `limit` 1..40. Etwa die Hälfte der Feed-Einträge hat keinen Autor und trifft nie |
| `hna_sections` | Die hna.de-Rubriken mit ihren offiziellen RSS-Feed-URLs — politik, sport, kassel, lokales, welt, wirtschaft, kultur, verbraucher, wissen |
| `hna_get_article` | Volltext einer hna.de-Artikelseite (die serverseitig gerenderten `<article>`-Absätze) — `url`: eine hna.de-Artikel-URL (/welt/<slug>-zr-<id>.html). Liefert Titel, Veröffentlichungszeit, Autor ("" bei Agenturmeldungen ohne Byline), Rubrik, Text und Wortzahl. Eine Paywall-Seite liefert, falls sie auftritt, `paywalled: true` mit nur dem Teaser (oder der kostenlosen Leseprobe, wenn die Seite eine trägt). Feed-URLs, Startseite und externe Links werden abgelehnt |
| `hna_health` | Erreichbarkeitsprüfung (ok / blocked / error) — eine höfliche Anfrage |

Beispielausgabe (`hna_latest`, `limit` 1):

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

Hinweise:
- Der Server liest die offiziellen **RSS-Feeds** — Haupt-Feed `https://www.hna.de/rssfeed.rdf` (40 Einträge, Kanal-Titel „HNA - Startseite", live geprüft am 2026-12-07) und die neun Rubriken-Feeds `https://www.hna.de/<section>/rssfeed.rdf` (je 40 Einträge: politik, sport, kassel, lokales, welt, wirtschaft, kultur, verbraucher, wissen — alle live geprüft am 2026-12-07; die Rubriken-Feeds enthalten eigene Einträge, der Haupt-Feed überschneidet sich mit Politik nur bei 6 von 40 Einträgen, mit Sport bei 5, mit Lokales bei 5, mit Kassel bei 0).
- **Drei Feeds sind der Haupt-Feed wortwörtlich und KEINE Rubriken:** /bayern/rssfeed.rdf, /deutschland/rssfeed.rdf und /panorama/rssfeed.rdf überschneiden sich jeweils 40/40 mit dem Haupt-Feed (der Panorama-Feed trägt sogar den Kanal-Titel „HNA - Startseite"). Sie werden von `hna_by_section` abgelehnt — wie der leere Wetter-Feed bei tz.de.
- **Feed-Einträge haben Autor und Bild, aber keine Kategorie** — die Rubrik wird aus dem Linkpfad abgeleitet (/politik/, /kassel/, …). 20 von 40 Haupt-Feed-Einträgen haben einen `dc:creator`-Autor; alle 40 haben ein `media:thumbnail`-Bild (1200x675). Alle 40 geprüften Feed-Links liegen auf hna.de — keine externen Links gesehen, die Prüfung bleibt trotzdem. Die Linkpfad-Rubriken des Haupt-Feeds enthalten außerdem `leute` und `leben`, die keinen eigenen Rubriken-Feed haben.
- **Artikeltext, ehrlich:** hna.de-Seiten haben **einen JSON-LD-Block vom Typ WebPage, dessen mainEntity ein NewsArticle ist** (headline, description, datePublished, author, isAccessibleForFree — KEIN articleBody) — der Text stammt aus den `<article>`-Absätzen. Herausgefiltert werden: die „Von: …" / „Von …"-Byline (als Autor behalten — „Von: Dieter Sell" oben auf einer Seite; das Kultur-Beispiel hat gar keine Byline, und sein JSON-LD trägt auch keinen Autor), der „KommentareDruckenTeilen…"-JavaScript-Blob des Teilen-Widgets — der bei hna **mit dem ersten `<p>` zusammen mit Bildunterschrift und Lead verschmolzen ist, weshalb der ganze Absatz entfällt** — sowie Werbeabsätze („Ihr Qualitäts-Ticket der …", „Unser Newsletter versorgt Sie jeden Abend …"). Der Teaser stammt stattdessen aus der JSON-LD-Description. Der Kooperationshinweis („Dieser Artikel entstand in einer Content-Partnerschaft mit …") ist echter Artikeltext und bleibt. Geprüft: ein Welt-Artikel 13 Absätze / 645 Wörter, ein Kultur-Artikel 6 Absätze / 509 Wörter.
- **Das Datum kommt aus dem JSON-LD-datePublished**, ersatzweise aus dem `<time datetime="…Z">`-Tag (ISO, UTC) — hna-Seiten haben keine „Stand:"-Datumszeile.
- **Paywall (defensiv, ungeprüft):** Weder ein „HNA+"-Marker noch ein dataLayer-Flag `isPaywallContent` erschien auf einer der beiden geprüften Seiten; beide sind `isAccessibleForFree=true` — kein Paywall-Artikel konnte geprüft werden. Der Paywall-Zweig (Marker oder `isAccessibleForFree=false` + leerer Text → `paywalled: true` + Teaser; eine markierte Seite mit Text liefert den Text als kostenlose Leseprobe) ist implementiert und mit synthetischen Fixtures getestet; eine Seite ohne verwertbaren Text und ohne Paywall-Signal wirft einen Fehler, nie eine erfundene Paywall-Behauptung.
- **Keine Videoseiten:** In keinem Feed wurden Videolinks gefunden (alle 40 Haupt-Feed-Links enden auf `.html`) — es gibt keinen Video-Zweig.
- **Namenshinweis:** `hna-mcp` ist auf PyPI und npm frei (beide 404), und die offizielle MCP-Registry listet keinen hna.de-Server — eine völlig freie Spur.
- Daten: die öffentlichen RSS-Feeds und Artikelseiten von hna.de — kein Schlüssel, kein Login, nur lesend.

## Entwicklung

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — offline, parst die echten aufgezeichneten Feeds (Haupt-Feed 40 Einträge, Politik 40) plus zwei echte Artikelseiten (Welt, Kultur) und synthetische Paywall-Fixtures
- `tests/test_live.py` — vorsichtige Live-Anfragen an hna.de

Tests: 37/37 grün (28 offline + 9 live, 2026-12-07).

## Lizenz

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — kostenlos für persönliche und nicht-kommerzielle Nutzung; kommerzielle Nutzung braucht eine separate Lizenz (siehe LICENSE).

---

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
