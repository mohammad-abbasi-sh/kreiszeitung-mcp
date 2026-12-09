"""Offline tests — parse the recorded kreiszeitung.de fixtures only,
no network.

Run:  pytest tests/test_domain.py -v
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from kreiszeitung_mcp import domain as dom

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
        self.assertEqual(self.feed["feed_title"], "kreiszeitung.de - Startseite")

    def test_first_item_fields(self):
        first = self.items[0]
        self.assertEqual(
            first["title"],
            "Arzt sah nur Stress: Monia (44) erfährt per App von Krebs "
            "– und kämpft um neues 40.000-Euro-Medikament",
        )
        self.assertEqual(
            first["link"],
            "https://www.kreiszeitung.de/welt/"
            "bauchspeicheldruesenkrebs-monia-44-kaempft-um-"
            "us-wirkstoff-zr-94630401.html",
        )
        self.assertEqual(
            first["description"],
            "Erst wurden ihre Schmerzen als Stress abgetan, dann kam "
            "die Krebsdiagnose per App. Nun kämpft eine 44-jährige "
            "Mutter um ein neues Medikament gegen ihren Tumor.",
        )
        self.assertEqual(first["published"], "2026-12-09T10:23:02+00:00")
        self.assertEqual(first["section"], "welt")
        self.assertEqual(first["author"], "")
        self.assertEqual(
            first["image_url"],
            "https://www.kreiszeitung.de/assets/images/45/184/"
            "45184337-bauchspeicheldruesenkrebs-wird-haeufig-erst-"
            "in-einem-fortgeschrittenen-stadium-entdeckt-"
            "symbolbild-1Qef.jpg",
        )

    def test_authors_and_images(self):
        # 12 of 40 items carry a dc:creator; all 40 carry a
        # media:thumbnail image.
        self.assertEqual(
            sum(1 for i in self.items if i["author"]), 12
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
        self.assertEqual(counts.get("politik"), 10)
        self.assertEqual(counts.get("boulevard"), 6)
        self.assertEqual(counts.get("verbraucher"), 5)
        self.assertEqual(counts.get("leben"), 4)
        self.assertEqual(counts.get("lokales"), 4)
        self.assertEqual(counts.get("wirtschaft"), 3)
        self.assertEqual(counts.get("wissen"), 3)
        self.assertEqual(counts.get("deutschland"), 2)
        self.assertEqual(counts.get("sport"), 2)
        self.assertEqual(counts.get("welt"), 1)

    def test_no_offsite_links(self):
        self.assertTrue(all(
            i["link"].startswith("https://www.kreiszeitung.de/")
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
        self.assertEqual(feed["feed_title"], "kreiszeitung.de - Politik")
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
        self.assertEqual(dom.validate_section("BOULEVARD"), "boulevard")
        self.assertEqual(dom.validate_section("leben"), "leben")
        with self.assertRaises(ValueError):
            dom.validate_section("hamburg")
        # bayern, panorama and meinung are NOT sections:
        # their feeds return HTTP 200 but carry the main feed
        # verbatim (40/40 overlap, verified live 2026-12-09).
        with self.assertRaises(ValueError):
            dom.validate_section("bayern")
        with self.assertRaises(ValueError):
            dom.validate_section("panorama")
        with self.assertRaises(ValueError):
            dom.validate_section("meinung")


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.items = dom.parse_rss(_read("feed.xml"))["items"]

    def test_search_title(self):
        found = dom.search_items(self.items, "Kaulitz")
        self.assertEqual(len(found), 2)
        self.assertTrue(all(
            "kaulitz" in (i["title"] + i["description"]).casefold()
            for i in found
        ))

    def test_search_section(self):
        # 10 items are IN the politik section; none mention
        # "Politik" elsewhere (search matches title +
        # description + section + author).
        found = dom.search_items(self.items, "politik")
        self.assertEqual(len(found), 10)

    def test_search_keyword(self):
        found = dom.search_items(self.items, "Krebs")
        self.assertEqual(len(found), 1)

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
        self.assertEqual(len(entries), 11)
        slugs = [e["slug"] for e in entries]
        self.assertEqual(
            slugs,
            ["politik", "sport", "lokales", "deutschland", "welt",
             "wirtschaft", "kultur", "verbraucher", "wissen",
             "boulevard", "leben"],
        )
        self.assertTrue(all(
            e["feed"].startswith("https://www.kreiszeitung.de/")
            and e["feed"].endswith("/rssfeed.rdf")
            for e in entries
        ))


class TestJsonLd(unittest.TestCase):
    def test_webpage_main_entity(self):
        # Both sampled pages carry a WebPage block whose
        # mainEntity is the NewsArticle (the script tag uses a
        # QUOTED type attribute here, unlike op-online.de).
        ld = dom._json_ld_news(_read("article-leben.html"))
        self.assertEqual(
            ld["headline"],
            "Konsequent klassisch – Royal Enfield Continental GT 750",
        )
        # The author is the Organization "kreiszeitung.de" —
        # not a person author, so it is ignored.
        self.assertEqual(ld["author"], "")
        self.assertEqual(ld["datePublished"], "2026-12-09T11:18:45+0100")
        # kreiszeitung.de carries NO isAccessibleForFree key.
        self.assertIsNone(ld["isAccessibleForFree"])
        self.assertTrue(ld["description"].startswith("Wie viel Moderne"))

    def test_bylined_person_author(self):
        # The Boulevard sample carries a Person author.
        ld = dom._json_ld_news(_read("article-boulevard.html"))
        self.assertEqual(ld["author"], "Malin Friedrich")
        self.assertEqual(ld["datePublished"], "2026-12-09T11:18:53+0100")
        self.assertIsNone(ld["isAccessibleForFree"])

    def test_unquoted_ld_json(self):
        # The op-online.de form: unquoted type attribute —
        # tolerated by the same regex.
        html = (
            "<html><head></head><body>"
            "<script type=application/ld+json>"
            '{"@context":"https://schema.org","@type":"NewsArticle",'
            '"headline":"Test","description":"Teaser.",'
            '"datePublished":"2026-12-09T10:00:00+0100",'
            '"author":{"@type":"Person","name":"Anna Test"}}'
            "</script></body></html>"
        )
        ld = dom._json_ld_news(html)
        self.assertEqual(ld["headline"], "Test")
        self.assertEqual(ld["author"], "Anna Test")


class TestParseArticle(unittest.TestCase):
    def test_leben_agency_piece(self):
        # A short agency piece: 5 body paragraphs / 247 words.
        # The Stand date line, the share-widget blob and the
        # standalone teaser paragraph are filtered out; the
        # headline, teaser and date come from the JSON-LD
        # NewsArticle; there is no byline and the JSON-LD
        # author is the Organization "kreiszeitung.de", so the
        # author is "".
        art = dom.parse_article(
            _read("article-leben.html"),
            "https://www.kreiszeitung.de/leben/auto/konsequent-"
            "klassisch-royal-enfield-continental-gt-750-zr-94630395.html",
        )
        self.assertEqual(
            art["title"],
            "Konsequent klassisch – Royal Enfield Continental GT 750",
        )
        self.assertEqual(art["word_count"], 247)
        self.assertEqual(art["body"].count("\n\n") + 1, 5)
        self.assertTrue(art["body"].startswith(
            "SP-X/Mailand. Der indische Motorradhersteller Royal "
            "Enfield bringt seinen neuen 750er-Motor neben der "
            "Reiseenduro Himalayan 750 au"
        ))
        self.assertNotIn("KommentareDruckenTeilen", art["body"])
        self.assertNotIn("function(a,b)", art["body"])
        self.assertNotIn("Stand:", art["body"])
        # The teaser paragraph is dropped from the body.
        self.assertNotIn(art["description"], art["body"])
        self.assertEqual(
            art["description"],
            "Wie viel Moderne verträgt ein Klassiker? Royal "
            "Enfield gibt mit der neuen Continental GT 750 eine "
            "gewohnt stilbewusste Antwort auf diese Frage.",
        )
        self.assertEqual(art["author"], "")
        self.assertEqual(art["kind"], "article")
        self.assertFalse(art["teaser_only"])
        self.assertFalse(art["paywalled"])
        self.assertEqual(art["published"], "2026-12-09T10:18:00+00:00")
        self.assertEqual(art["section"], "leben")

    def test_boulevard_bylined_piece(self):
        # A bylined piece: 7 body paragraphs / 374 words.
        # "Von: Malin Friedrich" is kept as the author. The
        # cooperation credit ("Dieser Artikel entstand in
        # Kooperation mit promiflash.de") is real text and
        # is kept.
        art = dom.parse_article(
            _read("article-boulevard.html"),
            "https://www.kreiszeitung.de/boulevard/verwirrung-"
            "bill-kaulitz-hat-nach-wetten-dass-wieder-"
            "augenbrauen-zr-94630392.html",
        )
        self.assertEqual(
            art["title"],
            "Verwirrung: Bill Kaulitz hat nach „Wetten, dass..?“ "
            "wieder Augenbrauen",
        )
        self.assertEqual(art["word_count"], 374)
        self.assertEqual(art["body"].count("\n\n") + 1, 7)
        self.assertTrue(art["body"].startswith(
            "Halle (Saale) – Nur knapp zwei Tage nach seinem Debüt "
            "als Moderator von „Wetten, dass..?“ überrascht Bill "
            "Kaulitz seine Fans mit e"
        ))
        self.assertNotIn("KommentareDruckenTeilen", art["body"])
        self.assertNotIn("Von: Malin", art["body"])
        self.assertIn("Kooperation mit promiflash.de", art["body"])
        self.assertEqual(art["author"], "Malin Friedrich")
        self.assertEqual(art["kind"], "article")
        self.assertFalse(art["teaser_only"])
        self.assertFalse(art["paywalled"])
        self.assertEqual(art["published"], "2026-12-09T10:18:00+00:00")
        self.assertEqual(art["section"], "boulevard")

    def test_paywalled_synthetic(self):
        # Defensive branch: dataLayer isPaywallContent=true +
        # empty body -> paywalled, teaser from the JSON-LD
        # description, never fabricated text.
        html = (
            "<html><head><title>Test | kreiszeitung.de</title>"
            '<meta name="description" content="Teaser text here.">'
            "</head><body>"
            "<script>var x = {\"isPaywallContent\":true};</script>"
            "<script type=application/ld+json>"
            '{"@context":"https://schema.org","@type":"NewsArticle",'
            '"headline":"Test","description":"Teaser text here.",'
            '"datePublished":"2026-12-09T10:00:00+0100"}'
            "</script>"
            "<article>"
            '<time datetime="2026-12-09 10:00"></time>'
            "</article></body></html>"
        )
        art = dom.parse_article(html, "https://www.kreiszeitung.de/welt/x.html")
        self.assertTrue(art["paywalled"])
        self.assertTrue(art["teaser_only"])
        self.assertEqual(art["body"], "")
        self.assertEqual(art["description"], "Teaser text here.")
        self.assertEqual(art["word_count"], 0)

    def test_paywalled_with_sample(self):
        # A flagged page that still carries body text returns
        # that text as the free sample (teaser_only=true).
        html = (
            "<html><head><title>Test | kreiszeitung.de</title></head><body>"
            "<script>var x = {\"isPaywallContent\":true};</script>"
            "<script type=application/ld+json>"
            '{"@context":"https://schema.org","@type":"NewsArticle",'
            '"headline":"Test","description":"Teaser.",'
            '"datePublished":"2026-12-09T10:00:00+0100"}'
            "</script>"
            "<article><p>Free sample paragraph one.</p>"
            "<p>Free sample paragraph two.</p></article>"
            "</body></html>"
        )
        art = dom.parse_article(html, "https://www.kreiszeitung.de/welt/x.html")
        self.assertTrue(art["paywalled"])
        self.assertTrue(art["teaser_only"])
        self.assertEqual(art["word_count"], 8)
        self.assertIn("Free sample paragraph one", art["body"])

    def test_no_body_no_marker_raises(self):
        with self.assertRaises(ValueError):
            dom.parse_article("<html><body>nothing here</body></html>")


if __name__ == "__main__":
    unittest.main()
