"""Verify the standalone resource, category removal and persistent home entry."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
import requests


ROOT = Path(__file__).resolve().parents[1]
LEGACY_BASE = "https://aiclimb.aiclimb.workers.dev/"
OLD_CODEX_PATHS = ("blog/codex-update-log", "blog/codex-update-log.html", "blog/codex-update-log/")


def canonical_base(contract_path=None):
    contract = json.loads((contract_path or ROOT / "deployment/current-release.json").read_text(encoding="utf-8"))
    base = contract["url"].rstrip("/") + "/"
    parsed = urlsplit(base)
    assert parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password
    assert parsed.path == "/" and not parsed.query and not parsed.fragment, "Expected canonical origin in release contract"
    return base


def verify_canonical(home, page, blog, sitemap, base):
    for document, path in ((home, ""), (page, "ai-news/"), (blog, "blog/")):
        tags = document.select('link[rel="canonical"]')
        assert len(tags) == 1 and tags[0].get("href") == urljoin(base, path), ("Unexpected canonical", path)
    locations = [element.text for element in ET.fromstring(sitemap).iter()
                 if element.tag.rsplit("}", 1)[-1] == "loc"]
    assert locations.count(urljoin(base, "ai-news/")) == 1, "Expected exactly one canonical news sitemap entry"
    assert all(urlsplit(location).netloc == urlsplit(base).netloc and urlsplit(location).scheme == "https"
               for location in locations), "Sitemap must use the canonical origin"


def verify_redirect(request, start, expected, allowed_targets):
    """Require permanent, bounded redirects; reject loops and foreign destinations."""
    current = start
    visited = {start}
    chain = []
    for _ in range(4):
        response = request(current, allow_redirects=False, timeout=30)
        assert response.status_code == 301, (current, response.status_code)
        target = urljoin(current, response.headers["location"])
        assert target in allowed_targets, ("Unexpected redirect target", target)
        assert target not in visited, ("Redirect loop", target)
        chain.append({"url": current, "status": response.status_code, "location": target})
        if target == expected:
            return chain
        visited.add(target)
        current = target
    raise AssertionError("Redirect chain exceeded four hops")


def verify_course_photos(home):
    approved = {
        "reel-course": "soft-salon.webp",
        "ai-app-site": "soft-hero.webp",
        "seven-day-courses": "soft-support.webp",
    } if home.select_one("#visual-film") else {}
    for img in home.select("img[src]"):
        src = img["src"]
        assert "/lesson-" not in src
        if "/soft-" in src:
            assert "compact-course-visual" in img.get("class", [])
            assert img.parent.get("id") in approved
            assert src == "/design-system/studio/images/" + approved.pop(img.parent["id"])
    assert not approved, "Missing approved course photos"


def verify_hero_order(hero):
    # PR299 groups the lead and trust list, immediately before the actions.
    if hero.select_one('.visual-intro'):
        assert len(hero.select('.visual-intro')) == 1
        assert hero.select_one('.focus-hero-copy > .visual-intro + .focus-actions')
        assert hero.select_one('.visual-intro > .focus-lead + .focus-trust:last-child')
    else:
        assert hero.select_one('.focus-lead + .focus-trust + .focus-actions'), "Preserve lead, trust and actions order"
    assert not hero.select('#motion-control, .home-orbit'), "Do not restore the removed hero orbit or motion control"


def verify(read, *, base=None):
    base = base or canonical_base()
    home = BeautifulSoup(read("index.html"), "html.parser")
    page = BeautifulSoup(read("ai-news/index.html"), "html.parser")
    blog = BeautifulSoup(read("blog/index.html"), "html.parser")
    sitemap = read("sitemap.xml")
    hero = home.select_one("main #top")
    feature = home.select_one("main #ai-news")
    diagnoses = home.select_one('#diagnosis-start')
    assert diagnoses and hero.select_one("#diagnosis-start") == diagnoses, "Diagnoses must be inside the hero"
    assert home.select_one("main > #official-social + .daily-spotlight + #blog")
    assert blog.select_one(".daily-spotlight + ol.tr-grid")
    issue = page.select_one('.daily-ai-news__date time')['datetime']
    quiz = page.select_one('.morning-quiz')
    assert quiz['data-issue'] == issue
    assert page.select_one(quiz.select_one('.morning-answer a')['href'] + '.daily-ai-news__item')
    for doc in (home, blog):
        assert len(doc.select('.daily-spotlight')) == 1 and not doc.select('.editorial-feed__news')
        assert doc.select_one('.daily-spotlight > a')['href'] == '/ai-news/'
        assert doc.select_one('.daily-spotlight time')['datetime'] == issue
        assert doc.select_one('.morning-question strong').text == quiz.select_one('summary strong').text
    assert hero.select_one('#hero-glass-art img'), "Preserve the current glass hero"
    assert not home.select('.home-learning-links, #restored-hero-image')
    verify_hero_order(hero)
    assert [a['href'] for a in diagnoses.select(':scope > a')] == ['/seo-llmo-diagnosis/', '/ai-agent-readiness/']
    assert len(diagnoses.select(':scope > .diagnosis-action')) == 3
    assert diagnoses.select_one('button.diagnose-open[aria-controls="diagnoseModal"]')
    assert feature.select_one('.morning-brand').get_text() == 'AIニュース'
    assert feature.select_one('a')['href'] == '/ai-news/'
    news_image = feature.select_one('img[src][alt]')
    assert news_image, 'Preserve the published normal-article news image'
    rows = home.select('#blog .editorial-feed__row:not(.editorial-feed__news)')
    assert len(rows) == 3, 'Preserve the latest three blog articles'
    assert len(home.select('#blog .editorial-feed__row')) == 3
    assert all(row.select_one('img[src][alt]') for row in rows)
    assert len(home.select('#blog')) == 1
    assert home.select_one('#blog.editorial-feed--home')
    assert not home.select('#blog a[href="/ai-news/"]')
    assert not home.select('#blog-carousel, #latest-blog')
    assert not feature.select('section'), "Daily refresh must not truncate a nested section"
    expected = sorted(blog.select('a.tr-card'), key=lambda card: card.select_one('time')['datetime'], reverse=True)[:3]
    for link, card in zip(rows, expected):
        assert link['href'] == urljoin('/blog/', card['href'])
        assert link.select_one('.tr-title').get_text() == card.select_one('.tr-title').get_text()
        assert link.select_one('time')['datetime'] == card.select_one('time')['datetime']
    assert page.select_one('main h1').get_text(strip=True) == 'AIニュースとCodex新情報'
    assert blog.select_one('.morning-brand').text == 'AIニュース'
    for row in [*rows, *blog.select('a.tr-card')]:
        levels = row.select('.editorial-feed__level')
        assert len(levels) == 1 and levels[0].get_text(strip=True) in {'入門', '実践', '応用'}
    assert not blog.select('.tr-grid a[href="/ai-news/"]')
    assert all(row.select_one('img[src][alt]') for row in blog.select('.editorial-feed__row:not(.editorial-feed__news)'))
    assert len(blog.select('.editorial-feed__row')) == len(blog.select('a.tr-card'))
    courses = home.select('.compact-course-card[data-editorial-course]')
    assert [c.get('id') for c in courses] == [
        'individual-consultation', 'reel-course', 'voice-memo-course',
        'business-consultation', 'ai-app-site', 'seven-day-courses',
    ]
    assert courses[0].select_one('.offer-audience strong').get_text(strip=True) == 'お一人'
    assert courses[0].select_one('.compact-course-meta').get_text(strip=True) == '8,800円120分'
    assert courses[0].select_one('a.compact-course-action[href$="/TO3XHZT6XP3OM4QBDYMW7TZP"]')
    assert home.select_one('#reel-course'), "Preserve the published reel course"
    for card in home.select('.compact-course-card'):
        assert card.select_one('.editorial-course-lead .compact-course-meta strong')
        assert card.select_one(':scope > .studio-course-body .compact-course-tail')
    verify_course_photos(home)
    assert not home.select('a[href*="/blog/codex-update-log"]')
    assert not blog.select('a[href*="codex-update-log"]')
    assert "/blog/codex-update-log" not in sitemap
    verify_canonical(home, page, blog, sitemap, base)
    assert len(page.select(".daily-ai-news__item")) == 5
    cards = page.select('main .daily-ai-news__item, main .codex-feature-card')
    images = page.select('main .update-card > img.edition-art')
    assert len(cards) > 5 and len({im["src"] for im in images}) == len(images) == len(cards)
    assert all(len(c.select(':scope > img.edition-art[src^="/img/ai-news/"][alt]')) == 1 for c in cards)
    assert all(im['alt'].strip() and im['src'].endswith('.webp') for im in images)
    assert page.select_one('#daily-ai-news-title').text == '今日のAIニュース5選'
    assert all('今日の5本' in doc.select_one('.morning-open').text for doc in (home, blog))
    assert page.select_one('meta[property="og:title"]')['content'] == page.select_one('main h1').text
    archive_image = blog.select_one('.daily-spotlight img[src][alt]')
    assert archive_image and archive_image['src'] == news_image['src'], 'Home and archive news images must match'
    assert not page.select_one("main > header .speaker-meta")
    assert page.select_one("#codex-update-guide-title").get_text() == "Codex新機能と活用例"
    assert ".codex-update-guide #codex-update-guide-title," in str(page)
    assert not page.select_one("a[aria-current='page'][href='/#blog']")
    from datetime import date
    updated = date.fromisoformat(feature.select_one('time')['datetime'])
    assert page.select_one(".blog-update-label").get_text() == f"{updated.month}月{updated.day}日更新"
    assert len(page.select(".content-toc")) == 0
    assert page.select_one("#過去のアップデート要約")
    return {"diagnoses_in_hero": True, "separate_morning_quiz": True, "home_entries": 3, "news_items": 5,
            "latest_blogs": 3, "archive_entries": len(blog.select('.editorial-feed__row')),
            "ordinary_blog_images_preserved": True, "news_and_codex_images": len(images), "news_entry_images_preserved": True, "compact_courses": len(courses),
            "codex_blog_card_removed": True, "article_content_checks": True}



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--assets", type=Path)
    group.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.assets:
        print(json.dumps(verify(lambda name: (args.assets / name).read_text(encoding="utf-8")), indent=2))
    else:
        base = canonical_base()
        paths = {"index.html": "", "ai-news/index.html": "ai-news/", "blog/index.html": "blog/"}
        def read(name):
            response = requests.get(urljoin(base, paths.get(name, name)), timeout=45)
            response.raise_for_status()
            response.encoding = "utf-8"
            return response.text
        results = verify(read, base=base)
        results["canonical_base"] = base
        results["redirects"] = {}
        results["redirect_chains"] = {}
        expected = urljoin(base, "ai-news/")
        allowed = {expected, *(urljoin(base, path) for path in OLD_CODEX_PATHS)}
        for origin in dict.fromkeys((base, LEGACY_BASE)):
            for path in OLD_CODEX_PATHS:
                start = urljoin(origin, path)
                chain = verify_redirect(requests.get, start, expected, allowed)
                results["redirect_chains"][start] = chain
                results["redirects"][start] = 301
        if base != LEGACY_BASE:
            results["legacy_public_redirects"] = {}
            for path in ("", "ai-news/", "blog/", "sitemap.xml"):
                target = urljoin(base, path)
                results["legacy_public_redirects"][path or "/"] = verify_redirect(
                    requests.get, urljoin(LEGACY_BASE, path), target, {target})
        results["routes"] = {}
        for path, status in (("health", 200), ("blog/2026-08-30-switchbot-ai-mind-clip.html", 200), ("admin", 200), ("api/admin/ping", 401)):
            response = requests.get(urljoin(base, path), timeout=45)
            assert response.status_code == status, (path, response.status_code)
            results["routes"][path] = response.status_code
        print(json.dumps(results, ensure_ascii=False, indent=2))
