import unittest

from scripts.build_contact_paths import note_preview, note_labels, paid_notes


class NotePreviewTest(unittest.TestCase):
    def setUp(self):
        self.key, self.item = next(iter(paid_notes().items()))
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
