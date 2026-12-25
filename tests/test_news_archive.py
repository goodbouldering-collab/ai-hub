import json
from pathlib import Path
import sqlite3
import unittest
from core.news_archive import DB, ROOT, migrate, news, save, current


class NewsArchiveTests(unittest.TestCase):
    def setUp(self):
        self.edition = json.loads((ROOT / 'content/daily-ai-news.json').read_text(encoding='utf8'))

    def test_current_snapshot(self):
        db = sqlite3.connect((ROOT / DB).as_uri() + "?mode=ro", uri=True)
        self.addCleanup(db.close)
        self.assertEqual(db.execute('pragma integrity_check').fetchone(), ('ok',))
        for table, data in [('editions', news(self.edition)), ('codex', current(ROOT))]:
            stamp, raw = db.execute(f"SELECT day,body FROM {table} ORDER BY day DESC LIMIT 1").fetchone()
            self.assertEqual((stamp, json.loads(raw)), data)
        self.assertEqual(db.execute("SELECT count(*) FROM editions WHERE day BETWEEN '2026-11-26' AND '2026-12-25'").fetchone(), (29,))

    def test_repeat_and_rollover(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        migrate(db)
        migrate(db)
        with db:
            for date in ('2026-12-31', '2027-01-01', '2027-01-01'):
                save(db, 'editions', news(dict(self.edition, date=date)))
        self.assertEqual(db.total_changes, 2)
        self.assertEqual(len(db.execute('select * from editions').fetchall()), 2)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            news(dict(self.edition, items=[]))
        with self.assertRaises(ValueError):
            news(dict(self.edition, date='2026-13-01'))
        self.edition['items'][0]['url'] = 'javascript:alert(0)'
        with self.assertRaises(ValueError):
            news(self.edition)

    def test_review_excludes_draft_text(self):
        _, row = news(self.edition, True)
        self.assertNotIn('question', row)
        self.assertEqual(set(row['items'][0]), {'title','url','published','source'})

    def test_rebuild_replaces_published_calendar(self):
        from tempfile import TemporaryDirectory
        from core.news_archive import attach_history
        shell = ('<head><style id="news-history-css">old</style></head><body>'
                 '<script id="news-calendar" type="application/json">{}</script>'
                 '<script>document.getElementById("news-calendar")</script><script>keep()</script></body>')
        pages = dict.fromkeys(("index.html", "blog/index.html", "ai-news/index.html"), shell)
        with TemporaryDirectory() as tmp:
            for _ in range(2):
                attach_history(ROOT, Path(tmp), pages, self.edition)
                for html in pages.values():
                    self.assertEqual(html.count('id="news-calendar"'), 1)
                    self.assertEqual(html.count('id="news-history-css"'), 1)
                    self.assertEqual(html.count('id="news-history-js"'), 1)
                    self.assertIn('<script>keep()</script>', html)
                    self.assertIn(self.edition['date'], html)
