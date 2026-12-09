# kreiszeitung-mcp 📰

mcp-name: io.github.mohammad-abbasi-sh/kreiszeitung-mcp

Unofficial **read-only** MCP server for **[kreiszeitung.de](https://www.kreiszeitung.de)** (Kreiszeitung, Syke) — the Ippen-group regional daily for the Diepholz district and the Bremen area — via its official RSS feeds (no key, no login) and article pages, whose full text comes from the server-rendered `<article>` paragraphs. Latest news, news by section, keyword search, news by author, the sections directory, and full article text. No key, no login.

> Built by Mohammad Abbasi as part of the "Germany MCP factory". Not affiliated with kreiszeitung.de.

## For AI agents

Add to your MCP client config (stdio):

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

Or run locally: `python -m kreiszeitung_mcp.server` (needs `mcp<2`, `httpx`).

## Tools

| Tool | Description |
|------|-------------|
| `kreiszeitung_latest` | Latest kreiszeitung.de news (the official main RSS feed, 40 items), newest first — `limit` 1..40. Every item carries a title, a per-article link, a teaser, the section (from the link path), the author (dc:creator — empty on about two thirds of the items), an image URL (media:thumbnail, 1200x675) and publish time |
| `kreiszeitung_by_section` | Latest kreiszeitung.de news from one section (the official section RSS feed, 40 items — kultur carries only 18) — `section`: `politik`, `sport`, `lokales`, `deutschland`, `welt`, `wirtschaft`, `kultur`, `verbraucher`, `wissen`, `boulevard` or `leben`; `limit` 1..40. bayern, panorama and meinung are NOT sections (their feeds return HTTP 200 but carry the main feed verbatim) |
| `kreiszeitung_search_news` | Search kreiszeitung.de news by keyword (title + teaser + section + author) across the official main RSS feed and the eleven section feeds — `query` (e.g. "Diepholz" or "Bremen"), `limit` 1..40. Newest first, de-duplicated by link |
| `kreiszeitung_by_author` | Latest kreiszeitung.de news by one author (the feeds' dc:creator field) across the main + section feeds — `author` (e.g. "Malin Friedrich", substring match, case-insensitive), `limit` 1..40. About two thirds of the feed items carry no author, so those never match |
| `kreiszeitung_sections` | The kreiszeitung.de sections with their official RSS feed URLs — politik, sport, lokales, deutschland, welt, wirtschaft, kultur, verbraucher, wissen, boulevard, leben |
| `kreiszeitung_get_article` | Full text of one kreiszeitung.de article page (the server-rendered `<article>` paragraphs) — `url`: a kreiszeitung.de article URL (/boulevard/<slug>-zr-<id>.html). Returns title, publish time, author ("" on agency pieces without a byline), section, body text and word count. A paywalled page, if one appears, returns `paywalled: true` with the teaser only (or the free sample, when the page carries one). Feed URLs, the home page and off-site links are refused |
| `kreiszeitung_health` | Reachability probe (ok / blocked / error) — one polite request |

Example output (`kreiszeitung_latest`, `limit` 1):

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

Notes:
- The server reads the official **RSS feeds** — main feed `https://www.kreiszeitung.de/rssfeed.rdf` (40 items, channel title "kreiszeitung.de - Startseite", verified live 2026-12-09) and the eleven section feeds `https://www.kreiszeitung.de/<section>/rssfeed.rdf` (40 items each, kultur 18: politik, sport, lokales, deutschland, welt, wirtschaft, kultur, verbraucher, wissen, boulevard, leben — all verified live 2026-12-09; section feeds carry distinct items, the main feed overlaps politik by only 9 of 40 items, sport by 2, lokales by 4, deutschland by 1, welt by 0, wirtschaft by 3, kultur by 0, verbraucher by 5, wissen by 3, boulevard by 5, leben by 4).
- **Three feeds are the main feed verbatim and are NOT sections:** /bayern/rssfeed.rdf, /panorama/rssfeed.rdf and /meinung/rssfeed.rdf each overlap the main feed 40/40 (their channel title is even "kreiszeitung.de - Startseite"). They are rejected by `kreiszeitung_by_section`, like tz.de's empty wetter feed.
- **Feed items carry an author and an image, but no category** — the section is derived from the link path (/politik/, /sport/, …). 12 of 40 main-feed items carry a `dc:creator` author; all 40 carry a `media:thumbnail` image (1200x675). All 40 sampled feed links are on kreiszeitung.de — no off-site links were seen, but the guard stays. The main feed's link-path sections also include sections with no section feed of their own.
- **Article text, honestly:** kreiszeitung.de pages carry **one JSON-LD block — a WebPage whose mainEntity is a NewsArticle** (headline, description, datePublished, author — NO articleBody, NO isAccessibleForFree key) — the body is read from the `<article>` paragraphs. The script tag uses a **quoted** type attribute (`<script type="application/ld+json">`); the JSON-LD regex also tolerates the unquoted form used by the sibling op-online.de. The chrome paragraphs are filtered out: the "Stand: …" date line (parsed as the date), the "Von: …" byline (kept as the author — "Von: Malin Friedrich" on the Boulevard sample), the "KommentareDruckenTeilen" share-widget blob, the standalone teaser paragraph (identical to the JSON-LD description — dropped so the body does not repeat the teaser) and promo paragraphs ("Ihr Qualitäts-Ticket der …", "Unser Newsletter versorgt Sie jeden Abend …"). The teaser comes from the JSON-LD description. The cooperation credit ("Dieser Artikel entstand in Kooperation mit …") is real article text and is kept. Sampled: a Boulevard article 7 paragraphs / 374 words, a Leben/Auto article 5 paragraphs / 247 words. The JSON-LD author is a Person on bylined pieces but the Organization "kreiszeitung.de" on agency pieces — the Organization name is ignored, so agency pieces report author "".
- **The date comes from the JSON-LD datePublished** ("2026-12-09T11:18:53+0100"), falling back to the Stand line and the `<time datetime="…">` tag. The Stand line carries minute precision only, so article dates end in :00 seconds when they come from it.
- **Paywall (defensive, unverified):** the pages carry a dataLayer `isPaywallContent` flag (false on both sampled articles) and NO isAccessibleForFree key in the JSON-LD — no paywalled article could be sampled. The paywall branch (`isPaywallContent":true` or `isAccessibleForFree=false` + empty body → `paywalled: true` + teaser; a flagged page that still carries body text returns that text as the free sample) is implemented and unit-tested with synthetic fixtures; a page with no usable body and no paywall signal raises an error, never a fabricated paywall claim.
- **No video pages:** no video links were found in any feed (all 40 main-feed links end in `.html`) — there is no video branch.
- **Name note:** `kreiszeitung-mcp` is free on PyPI and npm (both 404) and the official MCP registry lists no kreiszeitung.de server — a totally free lane.
- Data: kreiszeitung.de's public RSS feeds and article pages — no key, no login, read-only.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install "mcp<2" httpx pytest
.venv/bin/pip install -e .
.venv/bin/python -m pytest tests/ -q
```

- `tests/test_domain.py` — offline, parses the real captured feeds (main 40 items, Politik 40) plus two real article pages (Boulevard, Leben/Auto) and synthetic paywall fixtures
- `tests/test_live.py` — cautious live requests against kreiszeitung.de

Tests: 38/38 green (29 offline + 9 live, 2026-12-09).

## License

[PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0/) — free for personal and non-commercial use; commercial use needs a separate license (see LICENSE).

---

Built by [Mohammad Abbasi](https://github.com/mohammad-abbasi-sh) — [Almanibama](https://almanibama.ir) · [mabbasi.ir](https://mabbasi.ir)
