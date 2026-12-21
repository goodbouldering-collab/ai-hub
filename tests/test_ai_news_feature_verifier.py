import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('ai_news_verifier', ROOT / 'scripts/verify_ai_news_feature.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
BASE = 'https://aisoudan.net/'
NEWS = BASE + 'ai-news/'

def soup(text):
    return BeautifulSoup(text, 'html.parser')

class DomainVerificationTests(unittest.TestCase):
    def test_origin_comes_from_release_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'release.json'
            for origin in ('https://aisoudan.net', 'https://example.org/'):
                path.write_text(json.dumps({'url': origin}), encoding='utf-8')
                self.assertEqual(v.canonical_base(path), origin.rstrip('/') + '/')
            for origin in ('http://aisoudan.net', 'https://user@aisoudan.net', 'https://aisoudan.net/path', 'https://aisoudan.net/?x=1'):
                path.write_text(json.dumps({'url': origin}), encoding='utf-8')
                with self.subTest(origin=origin), self.assertRaises(AssertionError):
                    v.canonical_base(path)

    def test_canonical_and_sitemap_must_all_use_contract_origin(self):
        docs = [soup(f'<link rel="canonical" href="{BASE}{path}">') for path in ('', 'ai-news/', 'blog/')]
        xml = f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{NEWS}</loc></url></urlset>'
        v.verify_canonical(*docs, xml, BASE)
        for index in range(3):
            changed = list(docs)
            changed[index] = soup(str(changed[index]).replace(BASE, v.LEGACY_BASE))
            with self.subTest(index=index), self.assertRaises(AssertionError):
                v.verify_canonical(*changed, xml, BASE)
        for invalid in (xml.replace(BASE, v.LEGACY_BASE), xml.replace('</urlset>', f'<url><loc>{NEWS}</loc></url></urlset>'), xml.replace('</urlset>', '<url><loc>https://elsewhere.example/</loc></url></urlset>')):
            with self.subTest(xml=invalid), self.assertRaises(AssertionError):
                v.verify_canonical(*docs, invalid, BASE)

    def redirect(self, responses, start, allowed):
        calls = []
        def get(url, **kwargs):
            self.assertEqual(kwargs, {'allow_redirects': False, 'timeout': 30})
            calls.append(url)
            status, target = responses[url]
            return SimpleNamespace(status_code=status, headers={'location': target})
        chain = v.verify_redirect(get, start, NEWS, allowed)
        self.assertEqual(len(chain), len(calls))
        return chain

    def test_old_host_extension_normalization_then_codex_redirect(self):
        old = v.LEGACY_BASE + 'blog/codex-update-log.html'
        intermediate = BASE + 'blog/codex-update-log'
        chain = self.redirect({old: (301, intermediate), intermediate: (301, '/ai-news/')}, old, {intermediate, NEWS})
        self.assertEqual([hop['location'] for hop in chain], [intermediate, NEWS])

    def test_each_canonical_old_url_permanently_redirects(self):
        for path in v.OLD_CODEX_PATHS:
            start = BASE + path
            with self.subTest(path=path):
                self.redirect({start: (301, '/ai-news/')}, start, {NEWS})

    def test_temporary_foreign_and_loop_redirects_fail(self):
        start = BASE + 'blog/codex-update-log'
        for status, target in ((302, NEWS), (200, NEWS), (301, 'https://elsewhere.example/ai-news/'), (301, start)):
            with self.subTest(status=status, target=target), self.assertRaises(AssertionError):
                self.redirect({start: (status, target)}, start, {start, NEWS})

    def test_approved_hero_without_orbit_preserves_content_order(self):
        v.verify_hero_order(soup('<p class="focus-lead">紹介</p><ul class="focus-trust"><li>仕事を持ち込めます</li></ul><div class="focus-actions">診断</div>'))

    def test_visual_photos_are_scoped_to_their_course(self):
        html = '<div id="visual-film"></div>' + ''.join(
            f'<article id="{course}"><img class="compact-course-visual" src="/design-system/studio/images/soft-{name}.webp"></article>'
            for course, name in [('reel-course', 'salon'), ('ai-app-site', 'hero'), ('seven-day-courses', 'support')])
        v.verify_course_photos(soup(html))
        for bad in (html.replace('soft-hero', 'soft-salon'), html.replace('reel-course', 'other'),
                    html + '<img src="/soft-site.webp">', html + '<img src="/lesson-test.webp">'):
            with self.subTest(html=bad), self.assertRaises(AssertionError):
                v.verify_course_photos(soup(bad))

    def test_grouped_intro_preserves_order_and_action_position(self):
        lead = '<p class="focus-lead"></p>'
        trust = '<ul class="focus-trust"></ul>'
        actions = '<div class="focus-actions"></div>'
        html = f'<div class="focus-hero-copy"><div class="visual-intro">{lead}{trust}</div>{actions}</div>'
        v.verify_hero_order(soup(html))
        for bad in (html.replace(lead, ''), html.replace(trust, ''),
                    html.replace(lead + trust, trust + lead),
                    html.replace(actions, '<hr>' + actions), html.replace(trust, trust + '<hr>')):
            with self.subTest(html=bad), self.assertRaises(AssertionError):
                v.verify_hero_order(soup(bad))

    def test_hero_missing_or_reordered_content_fails(self):
        lead = '<p class="focus-lead"></p>'
        trust = '<ul class="focus-trust"></ul>'
        actions = '<div class="focus-actions"></div>'
        for html in (trust + actions, lead + actions, lead + trust, trust + lead + actions,
                     lead + trust + '<div>unexpected</div>' + actions):
            with self.subTest(html=html), self.assertRaises(AssertionError):
                v.verify_hero_order(soup(html))

    def test_removed_motion_control_or_orbit_cannot_return_elsewhere_in_hero(self):
        html = '<p class="focus-lead"></p><ul class="focus-trust"></ul><div class="focus-actions"></div>'
        for obsolete in ('<button id="motion-control" hidden></button>',
                         '<div class="home-orbit" aria-hidden="true"></div>'):
            with self.subTest(obsolete=obsolete), self.assertRaises(AssertionError):
                v.verify_hero_order(soup(html + obsolete))

if __name__ == '__main__':
    unittest.main()
