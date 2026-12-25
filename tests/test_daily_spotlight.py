import unittest
from bs4 import BeautifulSoup

from core.daily_spotlight import decorate, daily_question
from core.editorial_feed import apply_reading_levels

SHELL = ('<head></head><section id="blog"><ol class="editorial-feed__list">'
         '<li class="editorial-feed__item"><a href="/blog/story"><div class="editorial-feed__meta"></div></a></li>'
         '<li class="editorial-feed__item"><a class="editorial-feed__row editorial-feed__news" href="/ai-news/">'
         '<img src="/news.webp" alt=""></a></li></ol></section>')
ARTICLE = "<head></head><p class='daily-ai-news__lead'>intro</p>"


class DailySpotlight(unittest.TestCase):
    def setUp(self):
        self.data = dict(date="2026-12-25",
                         quiz=dict(date="2026-12-25", question="What <if>?", answer="A & B", source="y"),
                         items=[dict(url="x", title="New", kid_summary="Fact"), dict(url="y")])

    def test_moves_and_refreshes_without_leaving_copy(self):
        home = decorate(SHELL, "index.html", self.data)
        self.assertEqual(home, decorate(home, "index.html", self.data))
        self.data["date"] = "2026-12-26"
        next_home = decorate(apply_reading_levels(home), "index.html", self.data)
        doc = BeautifulSoup(next_home, 'html.parser')
        self.assertEqual(len(doc.select('#ai-news + #blog li')), 1)
        self.assertEqual(doc.select_one('time')['datetime'], "2026-12-26")
        self.assertEqual(doc.select_one('.morning-question strong').text, 'New')
        self.assertNotIn('2026-12-25', next_home)

    def test_rank_and_text(self):
        body = decorate(ARTICLE, 'ai-news/index.html', self.data)
        self.assertIn('What &lt;if&gt;?', body)
        self.assertIn('A &amp; B', body)
        self.assertIn('#news-2', body)
        self.data['items'].reverse()
        self.assertEqual(daily_question(self.data)[2], 1)

    def test_link_must_match_this_edition_price_and_account(self):
        note = self.data['note'] = dict(date=self.data['date'], url='https://note.com/climbingconsul/n/n123456789abc', price=100)
        self.assertIn('100円', decorate(ARTICLE, 'ai-news/index.html', self.data))
        note["price"] = 1500
        with self.assertRaises(ValueError):
            decorate(ARTICLE, 'ai-news/index.html', self.data)
        note.update(price=100, url='https://note.com/other/n/n123456789abc')
        with self.assertRaises(ValueError):
            decorate(ARTICLE, 'ai-news/index.html', self.data)
        note["date"] = "2026-12-22"
        self.assertNotIn('100円', decorate(ARTICLE, 'ai-news/index.html', self.data))
