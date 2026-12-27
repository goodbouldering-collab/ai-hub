import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from core.artcraft_news import load_releases, render_releases


class ArtCraftNewsTests(unittest.TestCase):
    def test_public_archive_uses_source_links_and_discloses_previews(self):
        rows = load_releases(Path(__file__).resolve().parents[1])
        rendered = render_releases(rows)
        self.assertEqual(rendered.count('id="artcraft-news"'), 1)
        self.assertIn("開発版", rendered)
        self.assertIn("以前の更新を見る", rendered)
        for row in rows:
            self.assertIn(row["url"], rendered)
        self.assertEqual(rows, sorted(rows, key=lambda row: row["date"], reverse=True))

    def test_duplicate_and_unsafe_sources_are_rejected(self):
        rows = load_releases(Path(__file__).resolve().parents[1])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "content/ai-news/artcraft-releases.json"
            path.parent.mkdir(parents=True)
            for invalid in ([rows[0], rows[0]], [dict(rows[0], url="javascript:alert(1)")]):
                path.write_text(json.dumps(invalid), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_releases(root)
