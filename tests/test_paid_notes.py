import unittest
from pathlib import Path

from bs4 import BeautifulSoup

from scripts.build_contact_paths import BLOCK, archive, article_revisions, refresh_article, note_titles, note_preview, note_labels, paid_notes


class NotePreviewTest(unittest.TestCase):
    def setUp(self):
        self.item = dict(note="n000000000001", yen=1500, title="Read on", description="Full article",
                         stopBefore="First paid heading")
        self.page = ("<main><div class='content-wrap'><div class='content-toc'>private heading</div>"
                     "<p>sample</p><h3>" + self.item['stopBefore'] +
                     "</h3><p>paid passage</p></div></main>")

    def test_title_links_keep_local_cards_and_skip_unpaired_articles(self):
        notes = {"blog/paired.html": self.item}
        for key, heading, prefix in [("blog/index.html", "<h1>ブログ</h1>", "./"),
                                     ("index.html", '<h2 id="editorial-feed-title">ブログ</h2>', "/blog/")]:
            html = heading + "".join(
                f'<li><a class="editorial-feed__row tr-card" href="{prefix}{name}.html">'
                f'<div class="tr-title editorial-feed__title">{name}</div></a></li>'
                for name in ("paired", "free"))
            result = note_titles(html, key, notes)
            self.assertEqual(note_titles(BLOCK.sub("", result), key, notes), result)
            doc = BeautifulSoup(result, "html.parser")
            self.assertEqual(doc.select_one("h1 a, h2 a")["href"], "https://note.com/climbingconsul")
            self.assertEqual(len(doc.select("a[data-note-icon]")), 2)
            self.assertFalse(doc.select("a a"))
            self.assertEqual(doc.select_one("a.tr-card")["href"], prefix + "paired.html")
            self.assertEqual(doc.select_one(".tr-title").get_text(), "paired")
            icon = doc.select_one(".tr-card + a[data-note-icon]")
            self.assertTrue(icon["href"].endswith("/n/" + self.item["note"]))
            self.assertIn("pairedをnoteで読む", icon["aria-label"])
            self.assertIn("1,500円", icon["aria-label"])
            self.assertEqual(icon["target"], "_blank")

    def test_article_title_and_preview_share_one_destination(self):
        key = "blog/paired.html"
        html = note_preview("<h1>Title</h1>" + self.page, self.item)
        doc = BeautifulSoup(note_titles(html, key, {key: self.item}), "html.parser")
        self.assertEqual(doc.select_one("h1 a")["href"], doc.select_one("[data-note-preview] a")["href"])
        self.assertIn("Titleをnoteで読む", doc.h1.a["aria-label"])
        self.assertEqual(doc.h1.a["aria-label"], doc.h1.a["title"])
        self.assertEqual(doc.h1.get_text(), "Title")

    def test_continuation_preserves_last_free_paragraph_and_price(self):
        for yen in (550, 1500):
            with self.subTest(yen=yen):
                item = dict(self.item, yen=yen, title="次はどこを確認する？", description="二つの例で試せます。")
                html = note_preview("<h1>Title</h1>" + self.page, item)
                doc = BeautifulSoup(html, "html.parser")
                panel = doc.select_one("aside[data-note-preview]")
                self.assertEqual(panel.find_previous_sibling().text, "sample")
                self.assertEqual(panel.strong.text, item["title"])
                self.assertEqual(panel.p.text, item["description"])
                self.assertEqual(len(panel.select("a")), 1)
                self.assertEqual(panel.a.get_text(), f"続きはnoteで読む（{yen:,}円）")
                self.assertFalse(panel.select("[hidden], [aria-hidden=true]"))
                self.assertNotIn("paid passage", html)

    def test_repeated_headline_is_not_a_second_teaser(self):
        item = dict(self.item, title="仕事 & 休憩")
        html = note_preview("<h1>仕事 &amp; <em>休憩</em></h1>" + self.page, item)
        doc = BeautifulSoup(html, "html.parser")
        self.assertEqual(doc.h1.text, item["title"])
        panel = doc.select_one("[data-note-preview]")
        self.assertNotIn(item["title"], panel.text)
        self.assertEqual(panel.p.text, item["description"])
        self.assertIn("1,500円", panel.a.text)
        self.assertEqual(note_preview(html, item), html)

    def test_preview_removes_content_and_is_repeatable(self):
        result = note_preview(self.page, self.item)
        self.assertNotIn('private heading', result)
        self.assertNotIn('paid passage', result)
        self.assertNotIn(self.item['stopBefore'], result)
        self.assertIn('sample', result)
        self.assertIn('https://note.com/climbingconsul/n/' + self.item['note'], result)
        self.assertEqual(note_preview(result, self.item), result)

    def test_missing_or_ambiguous_boundary_fails(self):
        for html in (self.page.replace(self.item['stopBefore'], 'other'),
                     self.page.replace('paid passage', '<h2>' + self.item['stopBefore'] + '</h2>')):
            with self.assertRaises(ValueError):
                note_preview(html, self.item)

    def test_approved_preview_replaces_old_content_and_metadata(self):
        author = '※内容は運営者が考え、AIで整えています。'
        html = (f'<script type="application/ld+json">{{"articleBody":"private text"}}</script>'
                f'<header><h1>Heading</h1><p>{author}</p></header>' +
                self.page.replace('sample', '<figure><img src="/cover.webp"><figcaption>private</figcaption>'
                                  '</figure><img src="/private.webp">'))
        preview = (f'<p>{author}</p><figure><img src="https://aisoudan.net/cover.webp"></figure>'
                   '<h2 id="free">Section</h2><ul><li>Free text</li></ul>'
                   '<a href="#free">back</a><a href="#private">more</a>')
        item = dict(self.item, preview=preview)
        result = note_preview(html, item)
        self.assertEqual(result.count(author), 1)
        self.assertEqual(result.count("cover.webp"), 1)
        self.assertEqual(result.count('data-note-preview'), 1)
        self.assertIn('<ul><li>Free text</li></ul>', result)
        self.assertIn('href="#free"', result)
        self.assertNotIn('private', result)
        self.assertNotIn('paid passage', result)
        self.assertEqual(note_preview(result, item), result)
        updated = note_preview(result, dict(item, preview="<p>New text</p>"))
        self.assertIn("New text", updated)
        self.assertNotIn("Free text", updated)
        self.assertEqual(updated.count("cover.webp"), 1)

    def test_old_layout_without_main_and_without_original_cover(self):
        html = self.page.replace('<main>', '').replace('</main>', '<footer>Footer</footer>')
        item = dict(self.item, preview='<p>Intro</p><figure><img src="/other.webp"></figure>')
        result = note_preview(html, item)
        self.assertIn('<footer>Footer</footer>', result)
        self.assertNotIn("paid passage", result)
        self.assertEqual(note_preview(result, item), result)

    def test_invalid_or_empty_excerpt_stops_build(self):
        for preview in ("", "<img src='/only.webp'>", "<p>Intro</p><script>x()</script>",
                        "<h1>Second title</h1>", "<aside data-note-preview>Old panel</aside>"):
            with self.subTest(preview=preview), self.assertRaises(ValueError):
                note_preview(self.page, dict(self.item, preview=preview))

    def test_free_calculator_comes_only_from_approved_article(self):
        path = Path(__file__).resolve().parents[1] / "content/blog/2026-12-26-ai-coffee-green-tea.md"
        widget = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").select_one("aside#drinkcalc")
        slot = '<div data-free-calculator></div>'
        preview = '<p><a href="#drinkcalc">Try</a></p>' + slot + '<p>End</p>'
        item = dict(self.item, preview=preview)
        page = self.page.replace("sample", str(widget))
        result = note_preview(page, item)
        doc = BeautifulSoup(result, "html.parser")
        self.assertEqual(doc.select("#drinkcalc"), [widget])
        self.assertEqual(len(doc.select("#drinkcalc input")), 4)
        self.assertEqual(len(doc.select("#drinkcalc script")), 1)
        self.assertEqual(len(doc.select('a[href="#drinkcalc"]')), 1)
        self.assertNotIn("paid passage", result)
        self.assertEqual(note_preview(result, item), result)
        for bad in (self.page, page.replace("coffeemg", "changed"), page.replace(str(widget), str(widget) * 2)):
            with self.assertRaises(ValueError):
                note_preview(bad, item)
        for invalid in (slot, '<script>run()</script>', '<style>body{}</style>', '<p id="drinkcalc"></p>'):
            with self.assertRaises(ValueError):
                note_preview(page, dict(item, preview=preview + invalid))

    def test_partial_registration_with_older_archive_links(self):
        catalog = {
            "blog/2026-08-01-a.html": ("https://aisoudan.net/blog/2026-08-01-a", "A", ""),
            "blog/2026-07-01-b.html": ("https://aisoudan.net/blog/2026-07-01-b", "B", ""),
        }
        html = archive("<div><div></div></div><footer></footer>", catalog)
        notes = {"blog/2026-07-01-b.html": self.item}
        result = note_labels(html, notes)
        self.assertEqual(note_labels(result, notes), result)
        self.assertEqual(result.count("data-note-label"), 1)
        self.assertIn('1,500円）</strong> B</a>', result)
        self.assertIn('>A</a>', result)

    def test_old_price_copied_into_archive_text_is_removed(self):
        notes = {"blog/2026-10-23-wordpress-ai-cms.html": {"yen": 1500}}
        html = ('<a href="./2026-10-23-wordpress-ai-cms.html">'
                '<div class="tr-sum editorial-feed__summary">'
                '<strong data-note-label="">続きはnoteで（550円）</strong> '
                '続きはnoteで（550円） 参加費は550円でした。</div></a>')
        result = note_labels(html, notes)
        self.assertEqual(result.count('続きはnoteで'), 1)
        self.assertIn('（1,500円）</strong> 参加費は550円でした。', result)
        self.assertEqual(result, note_labels(result, notes))

    def test_article_specific_prices(self):
        notes = paid_notes()
        html = ''.join(f'<a href="/{k}"><div class="tr-sum editorial-feed__summary">Intro</div></a>'
                       for k in notes)
        result = note_labels(html, notes)
        self.assertEqual(result.count('data-note-label'), len(notes))
        self.assertEqual(note_labels(result, notes), result)
        for item in notes.values():
            self.assertIn(f'{item["yen"]:,}円', result)
        with self.assertRaises(ValueError):
            note_labels('', notes)

    def test_published_metadata_is_updated_once_and_only_on_matching_pages(self):
        notes = paid_notes()
        key = "blog/2026-12-26-google-line-login-oidc.html"
        revisions = article_revisions(notes)
        old = notes[key]["previousTitle"]
        for page in (key, "index.html", "blog/index.html"):
            result = refresh_article(old, page, revisions)
            self.assertIn("GoogleやLINEでログインすると", result)
            self.assertIn("OAuth 2.0", result)
            self.assertEqual(result, refresh_article(result, page, revisions))
        self.assertEqual(refresh_article(old, "blog/other.html", revisions), old)
        with self.assertRaises(ValueError):
            refresh_article("Another article", key, revisions)

    def test_free_video_stays_before_hero_and_cannot_change_source(self):
        video = '<video controls><source src="/intro.mp4"></video>'
        html = self.page.replace("<p>sample</p>", video + '<img src="/photo.jpg"><p>sample</p>')
        item = dict(self.item, preview='<div data-free-video>' + video + '</div><p>sample</p>')
        result = note_preview(html, item)
        self.assertLess(result.index("<video"), result.index("article-hero"))
        self.assertNotIn("paid passage", result)
        self.assertEqual(note_preview(result, item), result)
        item["preview"] = item["preview"].replace("/intro.mp4", "/different.mp4")
        with self.assertRaises(ValueError):
            note_preview(html, item)
