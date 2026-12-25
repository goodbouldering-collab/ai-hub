import json
from pathlib import Path
import tempfile
import unittest
from bs4 import BeautifulSoup
from core.edition_art import illustrate
from core.daily_news import normalize_daily_ai_news

ROOT = Path(__file__).resolve().parents[1]


class EditionArtTests(unittest.TestCase):
    def setUp(self):
        self.news = json.loads((ROOT/'content/daily-ai-news.json').read_text(encoding='utf-8'))
        self.art = json.loads((ROOT/'content/ai-news/art.json').read_text(encoding='utf-8'))
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.article = '<head></head>' + ''.join(
            f"<li id='news-{i}' class='daily-ai-news__item update-card'></li>" for i in range(1, 6))
        self.article += (ROOT/'content/ai-news/codex-update-log.md').read_text(encoding='utf-8')

    def test_reordering_preserves_illustrations(self):
        self.news["items"].reverse()
        doc = BeautifulSoup(illustrate(ROOT, self.path, self.article, self.news), 'html.parser')
        for i, item in enumerate(self.news["items"], 1):
            im = doc.select_one(f'#news-{i} > img')
            self.assertEqual(im['src'], '/img/ai-news/' + self.art["news"][item["url"]]["file"])
        images = doc.select('img.edition-art')
        self.assertEqual(len(images), 5 + len(doc.select('.codex-feature-card')))
        self.assertEqual(len(images), len({im['src'] for im in images}))
        for im in images:
            self.assertTrue((self.path/im['src'].lstrip('/')).is_file())
            self.assertTrue(im['alt'])

    def test_missing_source_cannot_reuse_yesterdays_image(self):
        self.news["items"][0]["url"] = 'https://example.org/unmapped'
        with self.assertRaisesRegex(ValueError, 'Missing illustration'):
            illustrate(ROOT, self.path, self.article, self.news)

    def test_four_is_no_longer_a_complete_edition(self):
        self.news["items"].pop()
        with self.assertRaisesRegex(ValueError, '5件'):
            normalize_daily_ai_news(self.news)
