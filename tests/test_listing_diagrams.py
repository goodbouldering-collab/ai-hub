import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from core.editorial_feed import _config, _post_image, apply_reading_levels, copy_feed_images


class ListingDiagramTests(unittest.TestCase):
    def test_regenerated_and_published_rows_use_the_same_diagram(self):
        config = _config()
        cards = {k: v for k, v in config['articles'].items()
                 if v['image'].startswith('/img/editorial-cards/')}
        self.assertEqual(len(cards), 7)
        self.assertEqual(len({v['image'] for v in cards.values()}), 7)
        for slug, card in cards.items():
            for prefix in ('./', '/blog/'):
                href = f'{prefix}{slug}.html'
                self.assertEqual(_post_image({'href': href}, config), (card['image'], card['alt']))
                old = '<img src="/img/hero.webp" alt="本文" width="480" height="320" loading="lazy">'
                row = (f'<li class="editorial-feed__item"><a href="{href}">'
                       f'<span class="editorial-feed__media">{old}</span>'
                       '<div class="editorial-feed__meta"></div></a></li>')
                page = (f'<div class="daily-spotlight">{old}</div><ul class="editorial-feed__list">'
                        + row + row.replace(slug, '2026-12-08-ai-agent-project-session') + '</ul>')
                result = apply_reading_levels(page)
                self.assertEqual(result.count(old), 2)
                self.assertIn(f'src="{card["image"]}" alt="{card["alt"]}" width="480"', result)
                self.assertEqual(apply_reading_levels(result), result)
                with TemporaryDirectory() as tmp:
                    copy_feed_images(Path(tmp), [result])
                    files = [p.relative_to(tmp).as_posix() for p in Path(tmp).rglob('*') if p.is_file()]
                    self.assertEqual(files, [card['image'].lstrip('/')])
