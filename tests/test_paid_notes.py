import unittest

from scripts.build_contact_paths import archive, note_preview, note_labels, paid_notes


class NotePreviewTest(unittest.TestCase):
    def setUp(self):
        self.item = dict(note="n000000000001", yen=1500, title="Read on", description="Full article",
                         stopBefore="First paid heading")
        self.page = ("<main><div class='content-wrap'><div class='content-toc'>private heading</div>"
                     "<p>sample</p><h3>" + self.item['stopBefore'] +
                     "</h3><p>paid passage</p></div></main>")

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
