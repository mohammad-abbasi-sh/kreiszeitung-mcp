# kreiszeitung-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/kreiszeitung-mcp

Inoffizieller **schreibgeschützter** MCP-Server für **[kreiszeitung.de](https://www.kreiszeitung.de)** (Kreiszeitung, Syke) — die Regionalzeitung der Ippen-Gruppe für den Landkreis Diepholz und den Raum Bremen — über die offiziellen RSS-Feeds (kein Schlüssel, kein Login) und Artikelseiten, deren Volltext aus den serverseitig gerenderten `<article>`-Absätzen stammt. Neueste Meldungen, Nachrichten nach Rubrik, Stichwortsuche, Nachrichten nach Autor, das Rubrikenverzeichnis und Artikeltexte. Kein Schlüssel, kein Login.

> Gebaut von Mohammad Abbasi im Rahmen der „Germany MCP factory". Nicht mit kreiszeitung.de verbunden.

## Für KI-Agenten

In die MCP-Client-Konfiguration eintragen (stdio):

```json
{
  "mcpServers": {
    "kreiszeitung": {
      "command": "uvx",
      "args": ["kreiszeitung-mcp==0.1.0"]
    }
  }
}
```

Oder lokal starten: `python -m kreiszeitung_mcp.server` (benötigt `mcp<2`, `httpx`).

## Tools

| Tool | Beschreibung |
|------|-------------|
| `kreiszeitung_latest` | Neueste kreiszeitung.de-Meldungen (der offizielle Haupt-RSS-Feed, 40 Einträge), neueste zuerst — `limit` 1..40. Jeder Eintrag hat Titel, Link zum Artikel, Teaser, Rubrik (aus dem Linkpfad), Autor (dc:creator — bei etwa zwei Dritteln der Einträge leer), Bild-URL (media:thumbnail, 1200x675) und Veröffentlichungszeit |
| `kreiszeitung_by_section` | Neueste kreiszeitung.de-Meldungen aus einer Rubrik (der offizielle Rubriken-RSS-Feed, 40 Einträge — Kultur nur 18) — `section`: `politik`, `sport`, `lokales`, `deutschland`, `welt`, `wirtschaft`, `kultur`, `verbraucher`, `wissen`, `boulevard` oder `leben`; `limit` 1..40. Bayern, Panorama und Meinung sind KEINE Rubriken (ihre Feeds liefern HTTP 200, enthalten aber den Haupt-Feed wortwörtlich) |
| `kreiszeitung_search_news` | kreiszeitung.de-Meldungen nach Stichwort suchen (Titel + Teaser + Rubrik + Autor) im Haupt-Feed und den elf Rubriken-Feeds — `query` (z. B. „Diepholz" oder „Bremen"), `limit` 1..40. Neueste zuerst, nach Link dedupliziert |
| `kreiszeitung_by_author` | Neueste kreiszeitung.de-Meldungen eines Autors (das dc:creator-Feld der Feeds) im Haupt- und Rubriken-Feed — `author` (z. B. „Malin Friedrich", Teilstring, Groß-/Kleinschreibung egal), `limit` 1..40. Etwa zwei Drittel der Feed-Einträge haben keinen Autor und treffen nie |
| `kreiszeitung_sections` | Die kreiszeitung.de-Rubriken mit ihren offiziellen RSS-Feed-URLs — politik, sport, lokales, deutschland, welt, wirtschaft, kultur, verbraucher, wissen, boulevard, leben |
| `kreiszeitung_get_article` | Volltext einer kreiszeitung.de-Artikelseite (die serverseitig gerenderten `<article>`-Absätze) — `url`: eine kreiszeitung.de-Artikel-URL (/boulevard/<slug>-zr-<id>.html). Liefert Titel, Veröffentlichungszeit, Autor ("" bei Agenturmeldungen ohne Byline), Rubrik, Text und Wortzahl. Eine Paywall-Seite liefert, falls sie auftritt, `paywalled: true` mit nur dem Teaser (oder der kostenlosen Leseprobe, wenn die Seite eine trägt). Feed-URLs, Startseite und externe Links werden abgelehnt |
| `kreiszeitung_health` | Erreichbarkeitsprüfung (ok / blocked / error) — eine höfliche Anfrage |

Beispielausgabe (`kreiszeitung_latest`, `limit` 1):

```json
{"feed_title": "kreiszeitung.de - Startseite", "total_results": 40, "count": 1,
 "items": [
  {"title": "Arzt sah nur Stress: Monia (44) erfährt per App von Krebs – und kämpft um neues 40.000-Euro-Medikament",
   "link": "https://www.kreiszeitung.de/welt/bauchspeicheldruesenkrebs-monia-44-kaempft-um-us-wirkstoff-zr-94630401.html",
   "description": "Erst wurden ihre Schmerzen als Stress abgetan, dann kam die Krebsdiagnose per App. Nun kämpft eine 44-jährige Mutter um ein neues Medikament gegen ihren Tumor.",
   "published": "2026-12-09T10:23:02+00:00",
   "section": "welt", "author": "",
   "image_url": "https://www.kreiszeitung.de/assets/images/45/184/45184337-bauchspeicheldruesenkrebs-wird-haeufig-erst-in-einem-fortgeschrittenen-stadium-entdeckt-symbolbild-1Qef.jpg"},
  ...]}
```

Hinweise:
- Der Server liest die offiziellen **RSS-Feeds** — Haupt-Feed `https://www.kreiszeitung.de/rssfeed.rdf` (40 Einträge, Kanal-Titel „kreiszeitung.de - Startseite", live geprüft am 2026-12-09) und die elf Rubriken-Feeds `https://www.kreiszeitung.de/<section>/rssfeed.rdf` (je 40 Einträge, Kultur 18: politik, sport, lokales, deutschland, welt, wirtschaft, kultur, verbraucher, wissen, boulevard, leben — alle live geprüft am 2026-12-09; die Rubriken-Feeds enthalten eigene Einträge, der Haupt-Feed überschneidet sich mit Politik nur in 9 von 40 Einträgen, Sport 2, Lokales 4, Deutschland 1, Welt 0, Wirtschaft 3, Kultur 0, Verbraucher 5, Wissen 3, Boulevard 5, Leben 4).
- **Drei Feeds sind der Haupt-Feed wortwörtlich und KEINE Rubriken:** /bayern/rssfeed.rdf, /panorama/rssfeed.rdf und /meinung/rssfeed.rdf überschneiden sich jeweils 40/40 mit dem Haupt-Feed (ihr Kanal-Titel lautet sogar „kreiszeitung.de - Startseite"). Sie werden von `kreiszeitung_by_section` abgelehnt, wie der leere Wetter-Feed von tz.de.
- **Feed-Einträge haben Autor und Bild, aber keine Kategorie** — die Rubrik kommt aus dem Linkpfad (/politik/, /sport/, …). 12 von 40 Haupt-Feed-Einträgen haben einen `dc:creator`-Autor; alle 40 haben ein `media:thumbnail`-Bild (1200x675). Alle 40 geprüften Feed-Links liegen auf kreiszeitung.de — keine externen Links gesehen, der Schutz bleibt aber bestehen.
- **Artikeltext, ehrlich:** kreiszeitung.de-Seiten tragen **einen JSON-LD-Block — eine WebPage, deren mainEntity ein NewsArticle ist** (headline, description, datePublished, author — KEIN articleBody, KEIN isAccessibleForFree-Schlüssel) — der Text wird aus den `<article>`-Absätzen gelesen. Das Script-Tag nutzt ein **zitiertes** type-Attribut (`<script type="application/ld+json">`); der JSON-LD-Regex toleriert auch die unzitierte Form der Schwester-Seite op-online.de. Die Chrome-Absätze werden herausgefiltert: die „Stand: …"-Datumszeile (als Datum geparst), die „Von: …"-Byline (als Autor behalten — „Von: Malin Friedrich" im Boulevard-Beispiel), der „KommentareDruckenTeilen"-Share-Widget-Blob, der eigenständige Teaser-Absatz (identisch mit der JSON-LD-description — entfernt, damit der Text den Teaser nicht wiederholt) und Promo-Absätze („Ihr Qualitäts-Ticket der …", „Unser Newsletter versorgt Sie jeden Abend …"). Der Teaser stammt aus der JSON-LD-description. Der Kooperationshinweis („Dieser Artikel entstand in Kooperation mit …") ist echter Artikeltext und bleibt erhalten. Geprüft: ein Boulevard-Artikel mit 7 Absätzen / 374 Wörtern, ein Leben/Auto-Artikel mit 5 Absätzen / 247 Wörtern. Der JSON-LD-Autor ist bei namentlichen Stücken eine Person, bei Agenturmeldungen aber die Organisation „kreiszeitung.de" — der Organisationsname wird ignoriert, Agenturmeldungen melden also Autor „".
- **Das Datum kommt aus datePublished im JSON-LD** („2026-12-09T11:18:53+0100"), ersatzweise aus der Stand-Zeile und dem `<time datetime="…">`-Tag. Die Stand-Zeile hat nur Minutengenauigkeit, Artikel-Daten enden also auf :00 Sekunden, wenn sie von ihr stammen.
- **Paywall (defensiv, unbestätigt):** Die Seiten tragen ein dataLayer-Flag `isPaywallContent` (bei beiden geprüften Artikeln false) und KEINEN isAccessibleForFree-Schlüssel im JSON-LD — kein Paywall-Artikel konnte geprüft werden. Der Paywall-Zweig (`isPaywallContent":true` oder `isAccessibleForFree=false` + leerer Text → `paywalled: true` + Teaser; eine markierte Seite mit Text liefert den Text als kostenlose Leseprobe) ist implementiert und mit synthetischen Fixtures getestet; eine Seite ohne verwertbaren Text und ohne Paywall-Signal wirft einen Fehler, niemals eine erfundene Paywall-Behauptung.
- **Keine Videoseiten:** In keinem Feed wurden Video-Links gefunden (alle 40 Haupt-Feed-Links enden auf `.html`) — es gibt keinen Video-Zweig.
- **Namenshinweis:** `kreiszeitung-mcp` ist auf PyPI und npm frei (beide 404), und die offizielle MCP-Registry listet keinen kreiszeitung.de-Server — eine völlig freie Lane.
- Daten: die öffentlichen RSS-Feeds und Artikelseiten von kreiszeitung.de — kein Schlüssel, kein Login, nur lesend.

## Entwicklung

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — offline, parst die echten aufgezeichneten Feeds (Haupt-Feed 40 Einträge, Politik 40) plus zwei echte Artikelseiten (Boulevard, Leben/Auto) und synthetische Paywall-Fixtures
- `tests/test_live.py` — vorsichtige Live-Anfragen an kreiszeitung.de

Tests: 38/38 grün (29 offline + 9 live, 2026-12-09).

## Lizenz

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — kostenlos für den persönlichen und nicht-kommerziellen Gebrauch; kommerzielle Nutzung braucht eine separate Lizenz (siehe LICENSE).

---

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
