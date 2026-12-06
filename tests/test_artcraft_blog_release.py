"""The ArtCraft publication adds one article without republishing other work."""
from pathlib import Path
import json
import tempfile
import unittest
from PIL import Image
from scripts import build_artcraft_blog_release as release


class ArtCraftReleaseTests(unittest.TestCase):
    def test_preserves_other_assets_deduplicates_and_repeats(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            public = root / 'public'
            (public / 'blog').mkdir(parents=True)
            (root / 'content/blog').mkdir(parents=True)
            (root / 'config').mkdir()
            config = json.loads((release.ROOT / 'config/editorial-feed.json').read_text(encoding='utf8'))
            (root / 'config/editorial-feed.json').write_text(json.dumps(config), encoding='utf8')
            source = root / f'content/blog/{release.SLUG}.md'
            source.write_text('---\ntitle: ArtCraftで編集\ndate: 2026-12-01\nstatus: published\nauthorship_note: '+release.NOTE+'\nsummary: 自分の作品を編集する自由\nimage: /'+release.IMAGE_PREFIX+'hero.webp\n---\n本文', encoding='utf8')
            image_directory = root / 'site/static' / Path(release.IMAGE_PREFIX).parent
            image_directory.mkdir(parents=True)
            for name in release.IMAGE_NAMES:
                Image.new('RGB', (12, 8)).save(image_directory / (Path(release.IMAGE_PREFIX).name + name))
            cards = ''.join(f'<a class="tr-card" href="./2026-10-0{n}-old.html"><div class="tr-title">以前の記事{n}</div><div class="tr-date"><time datetime="2026-10-0{n}">2026-10-0{n}</time></div><div class="tr-sum">以前の説明</div></a>' for n in range(1,4))
            (public / 'blog/index.html').write_text('<html><head></head><body><div class="tr-grid">'+cards+'</div></body></html>', encoding='utf8')
            (public / 'index.html').write_text('<html><head></head><body><section id="top">他の紹介を保持</section><section id="ai-news"><time datetime="2026-11-25">11月25日更新</time></section><section id="blog">旧一覧</section><footer>連絡先を保持</footer></body></html>', encoding='utf8')
            (public / 'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>', encoding='utf8')
            (public / 'unrelated.bin').write_bytes(b'never change this\r\n')
            def render(meta, body):
                return '<html><h1>ArtCraftで編集</h1><p>'+release.NOTE+'</p></html>'
            report = release.build(public, source_root=root, render=render)
            self.assertEqual((public / 'unrelated.bin').read_bytes(), b'never change this\r\n')
            self.assertEqual(len(report['added_assets']), 6)
            self.assertEqual(report['changed_assets'], ['blog/index.html', 'index.html', 'sitemap.xml'])
            home = (public / 'index.html').read_text(encoding='utf8')
            self.assertIn('<section id="top">他の紹介を保持</section>', home)
            self.assertIn('<footer>連絡先を保持</footer>', home)
            self.assertIn(release.SLUG, home)
            self.assertEqual(home.count('class="editorial-feed__row tr-card"'), 3)
            hero = '/' + release.IMAGE_PREFIX + release.IMAGE_NAMES[0]
            first = release.hashes(public)
            for name in ('index.html', 'blog/index.html'):
                target = public / name
                current = target.read_bytes()
                self.assertIn(hero.encode(), current)
                target.write_bytes(current.replace(hero.encode(), b'/img/blog-artcraft-20261201-hero.png'))
            release.build(public, source_root=root, render=render)
            self.assertEqual(release.hashes(public), first)
            self.assertEqual((public / 'sitemap.xml').read_text(encoding='utf8').count(release.SLUG), 1)

    def test_article_images_and_open_graph_follow_the_scene_files(self):
        articles = [
            (release.SLUG, release.IMAGE_PREFIX, release.IMAGE_NAMES),
            ('2026-12-06-ai-booking-inquiry-reply', 'img/blog-ai-reply-scene-',
             ('hero.webp', 'sort.webp', 'memo.webp', 'check.webp')),
        ]
        for slug, prefix, names in articles:
            with self.subTest(slug=slug):
                source = release.ROOT / 'content/blog' / (slug + '.md')
                _, header, body = source.read_text(encoding='utf8').split('---', 2)
                page = release.render_article(release.yaml.safe_load(header), body,
                                              slug=slug, prefix=prefix, names=names)
                self.assertIn(f"property='og:image' content='{release.ORIGIN}/{prefix}hero.webp'", page)
                for name in names:
                    self.assertIn('/' + prefix + name, page)
                    self.assertNotIn('/' + prefix.removesuffix('scene-') + name.split('.')[0] + '.', page)

    def test_rejects_portrait_images_before_writing(self):
        with tempfile.TemporaryDirectory() as temporary:
            image = Path(temporary) / 'portrait.png'
            Image.new('RGB', (8, 12)).save(image)
            with self.assertRaisesRegex(ValueError, 'landscape'):
                release.validate_image(image)


if __name__ == '__main__':
    unittest.main()
