import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup

from core.article_discovery import discover, published_editions, metadata, rss, large_preview
from scripts.build_contact_paths import BLOCK, ORIGIN, block


class ArticleDiscovery(unittest.TestCase):
    def test_rebuilding_a_published_archive_does_not_leave_orphan_links(self):
        icon = block("note-icon", "<a>note</a>")
        more = block("more", '<details class="consult-more">' + icon + "<li>entry</li></details>")
        self.assertEqual(BLOCK.sub("", "before" + more + "after"), "beforeafter")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.url = ORIGIN + "/blog/2026-10-01-sample"
        self.item = dict(headline="AI & 仕事", url=self.url, datePublished="2026-10-01",
                         author={"name": "テスト"}, image=ORIGIN + "/img/sample.png",
                         description="公開の要約 <例>")
        graph = {"@graph": [{"@type": "WebPage"}, {**self.item, "@type": "BlogPosting", "@id": "original"}]}
        self.doc = (f'<html><head><meta charset="utf-8"><link rel="canonical" href="{self.url}">'
                    f'<meta property="og:url" content="{self.url}"><meta property="og:title" content="AI &amp; 仕事">'
                    f'<meta property="og:image" content="{self.item["image"]}">'
                    '<meta name="description" content="短い公開文">'
                    f'<script type="application/ld+json">{json.dumps(graph)}</script></head>'
                    '<body>本文は配信しない</body></html>')

    def test_patch_existing_graph_once_without_changing_body_or_attribution(self):
        result, article = metadata(self.doc, ORIGIN, self.url)
        self.assertEqual(metadata(result, ORIGIN, self.url)[0], result)
        self.assertEqual(self.doc.split("</head>")[1], result.split("</head>")[1])
        self.assertEqual(result.count('rel="alternate"'), 1)
        self.assertEqual(result.count("BlogPosting"), 1)
        self.assertEqual(article["@id"], "original")
        self.assertEqual(article["description"], "短い公開文")
        self.assertEqual(article["author"], self.item["author"])
        self.assertEqual(article["datePublished"], self.item["datePublished"])
        self.assertEqual(result, large_preview(self.root, result, article["image"]))
        with self.assertRaises(ValueError):
            metadata(result, ORIGIN, self.url + "-different")

    def test_never_feed_unlisted_redirect_service_private_or_noindex_pages(self):
        catalog = {}
        for key in ("blog/2026-10-01-sample.html", "blog/2026-10-02-hidden.html",
                    "blog/codex-update-log.html", "admin/index.html", "ai-app-site/index.html",
                    "blog/2026-10-03-unlisted.html"):
            path = self.root / key
            path.parent.mkdir(exist_ok=True)
            if "unlisted" not in key:
                catalog[key] = (self.url, "", "")
            path.write_text(self.doc.replace("</head>", '<meta name="googlebot" content="noindex"></head>')
                            if "hidden" in key else self.doc, encoding="utf8")
        (self.root / "sitemap.xml").write_text("<urlset/>", encoding="utf8")
        discover(self.root, self.root, ORIGIN, catalog)
        feed = (self.root / "feed.xml").read_text(encoding="utf8")
        self.assertNotIn("本文は配信しない", feed)
        self.assertEqual([n.text for n in ET.fromstring(feed).findall("./channel/item/link")], [self.url])
        self.assertEqual(len([p for p in self.root.rglob("*.html") if "alternate" in p.read_text(encoding="utf8")]), 1)

    def test_daily_only_preserves_the_published_feed_and_does_not_create_a_dated_page(self):
        from unittest.mock import patch
        path = self.root / "ai-news/index.html"
        path.parent.mkdir()
        path.write_text('<head></head><section class="daily-ai-news"><time datetime="2026-12-31"></time>'
                        '<h3>Today</h3><p class="daily-ai-news__summary">Summary</p></section><!-- consultation:next -->')
        sitemap = self.root / "sitemap.xml"
        sitemap.write_bytes(b"<urlset></urlset>")
        feed = self.root / "feed.xml"
        feed.write_bytes(b"<rss/>")
        catalog = {"ai-news/index.html": (ORIGIN + "/ai-news/", "", "")}
        with (patch("core.article_discovery.published_editions", return_value=[("2026-12-30", {})]),
              patch("core.article_discovery.metadata", side_effect=lambda html, *_: (html, self.item)),
              patch("core.article_discovery.large_preview", side_effect=lambda _, html, __: html)):
            discover(self.root, self.root, ORIGIN, catalog, daily_only=True)
        self.assertEqual(feed.read_bytes(), b"<rss/>")
        self.assertNotIn("2026-12-30", path.read_text())
        self.assertNotIn("2026-12-30", sitemap.read_text())
        self.assertFalse((path.parent / "2026-12-30").exists())

    def test_only_verified_public_editions_before_latest_with_summaries(self):
        history = self.root / "ai-news/history"
        history.mkdir(parents=True)
        days = ["2026-12-0" + str(i) for i in range(1, 6)]
        calendar = {"issues": [{"date": d, "review": i == 0} for i, d in enumerate(days[:4])]}
        (history.parent / "index.html").write_text(
            '<head></head><script id="news-calendar">' + json.dumps(calendar) + "</script>")
        data = {"news": {d: {"review": i == 1, "items": [{"summary": "sample"}]} for i, d in enumerate(days)}}
        (history / "2026-12.json").write_text(json.dumps(data))
        self.assertEqual([d for d, _ in published_editions(self.root, days[3])], [days[2]])

    def test_rss_preserves_day_without_a_fake_clock_or_missing_byline(self):
        self.item.pop("author")
        row = ("2026-10-01", self.url, self.item)
        item = ET.fromstring(rss(ORIGIN, [row])).find("./channel/item")
        self.assertEqual(item.findtext("title"), "AI & 仕事")
        self.assertEqual(item.findtext("description"), "公開の要約 <例>")
        self.assertEqual(item.findtext("{*}date"), "2026-10-01")
        self.assertIsNone(item.find("{*}creator"))
        self.assertIsNone(item.find("pubDate"))
        with self.assertRaises(ValueError):
            rss(ORIGIN, [row, row])
