"""Offline, no analytics: verify the canonical public pages, link targets and booking guide."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup

from build_contact_paths import COURSES, has_route, pages, path_key


def audit(root):
    targets = dict(pages(root))
    docs = {key: BeautifulSoup((root / key).read_text(encoding="utf-8"), "html.parser") for key in targets}
    ids = {key: Counter(node["id"] for node in doc.select("[id]")) for key, doc in docs.items()}
    home = docs["index.html"]
    missing, unfound, referenced = [], [], set()
    total = 0
    for key, doc in docs.items():
        assert doc.select_one('link[rel="canonical"]')["href"] == targets[key], key
        assert doc.select_one("h1") and doc.select_one('meta[name="description"][content]'), key
        if not doc.select_one('header a[href="/#packages"]'):
            missing.append(key)
        for tag in doc.select("a[href],img[src]"):
            href = tag.get("href") or tag.get("src") or ""
            url = urlsplit(urljoin(targets[key], href))
            if url.netloc != "aisoudan.net" or url.path.startswith(("/admin", "/api/")):
                continue
            total += 1
            dest = unquote(path_key(url.geturl()))
            if key != dest and tag.name == "a":
                referenced.add(dest)
            if not (root / dest).is_file() or (dest in ids and url.fragment and not ids[dest][unquote(url.fragment)]):
                unfound.append([key, href])

    blog = {key for key in docs if key.startswith("blog/20")}
    archive = docs["blog/index.html"]
    listed = {path_key(urljoin(targets["blog/index.html"], a["href"])) for a in archive.select("a[href]")} & blog
    without = sorted(key for key in blog if not has_route(docs[key], targets[key]))
    index = (root / "llms-full.txt").read_text(encoding="utf-8")
    all_urls = re.findall(r"^https?://\S+", index, flags=re.M)
    old = sum((root / name).read_text(encoding="utf-8").count("aiclimb.aiclimb.workers.dev")
              for name in ["llms.txt", "llms-full.txt"])
    return {
        "sitemap": len(targets), "headerWithPlans": len(docs) - len(missing),
        "internalLinksAndImages": total, "broken": unfound,
        "publishedBlogs": len(blog), "archiveBlogs": len(listed), "noInlinks": sorted(set(docs) - referenced),
        "missingArticleRoute": without, "articleRoutes": len(blog) - len(without),
        "outdatedDiscoveryLinks": old, "discoveryPages": len(all_urls),
        "discoveryMatches": set(all_urls) == set(targets.values()) and len(all_urls) == len(targets),
        "courseIds": {key: ids["index.html"][key] for key in sorted(COURSES)},
        "courseNavigation": len(home.select('#site-header a[href="/#packages"]')),
        "checkoutServices": len({a["href"] for a in home.select('a[href^="https://book.squareup.com/"]')}),
    }


def verify(root, report):
    assert not report["broken"] and not report["missingArticleRoute"], report
    assert report["publishedBlogs"] == report["archiveBlogs"] and report["publishedBlogs"] > 0
    assert report["headerWithPlans"] == report["sitemap"]
    assert report["discoveryMatches"] and not report["outdatedDiscoveryLinks"]
    assert all(count == 1 for count in report["courseIds"].values())
    assert report["courseNavigation"] == 2
    html = (root / "index.html").read_text(encoding="utf-8")
    assert "forcedResult" not in html and "AIコーディング講習を予約する" not in html
    assert html.count("<!-- consultation:guide -->") == 1
    home = BeautifulSoup(html, "html.parser")
    assert home.select_one("#packages article")["id"] == "individual-consultation"
    assert len(home.select(".consult-choices a")) == 2 and len(home.select(".tour-slide")) == 8
    intro = home.select_one("#top .consult-start:has(+ .visual-intro)")
    assert intro and not intro.find_parent(class_="hero-tour")
    assert intro.select_one(".consult-proof").get_text() == "彦根から経営者のべ129人の実績"
    assert len(home.select(".consult-start")) == 1
    first, second = intro.select(".consult-choices a")
    assert first["href"] == home.select_one('#contact a[href^="https://book.squareup.com/"]')["href"]
    assert "無料相談" in first.text and "20分" in first.text
    assert "Notエステ彦根" in intro.find(id=first["aria-describedby"]).text
    assert second["href"] == "#individual-consultation" and "120分・8,800円" in second.text
    assert "次も使える返信文" in home.select_one(".tour-slide").text
    assert len(home.select("h1")) == 1 and intro.select_one("h1.learn-title")
    assert "はじめてのAIを" in intro.h1.get_text()
    assert home.select_one("#faq summary").get_text().startswith("AIがまったく初めて")
    assert [a["href"] for a in home.select(".focus-trust a")] == [
        "/lectures/2026-04-ai-kangaekata.html", "#flow", "#faq"]
    assert [a["href"] for a in home.select("#sticky-cta a")] == ["#contact", "#individual-consultation"]
    assert not home.select_one(".tour-slide #hero-advantage-title a")
    assert len(home.select("#try-ai")) == 1
    assert home.select_one("#try-ai a")["href"] == home.select_one(".focus-trust a")["href"]
    assert len(home.select("#try-ai input[type=radio]")) == 2
    assert home.select_one(".learn-tools > summary + #diagnosis-start")
    for key, _ in pages(root):
        doc = BeautifulSoup((root / key).read_text(encoding="utf-8"), "html.parser")
        for menu in ("#site-header .site-nav", "#site-header .mobile-public-links"):
            links = [a["href"] for a in doc.select(menu + " a[href]")]
            assert links and links[0] == "/#flow", key
            assert all(links.count("/#" + anchor) == 1 for anchor in
                       ("contact", "packages", "faq", "lectures", "blog", "all-works")), key
        assert len(doc.select("#mobile-toggle")) == len(doc.select(".learn-menu")) == 1, key
    # The shared Square store also offers other services. Verify the exact known pairs.
    services = {
        "#individual-consultation": "TO3XHZT6XP3OM4QBDYMW7TZP",
        "#business-consultation": "V57YTNICA2KV2TN7ENARAVQE",
        "#voice-memo-course": "S7GERYVDIPRV76DKXCC3WJWH",
        "#contact": "AW5O5XSBHLEHYUBHLZUGFKYE",
    }
    assert not home.select_one("article#ai-solopreneur")
    assert home.select_one("#individual-consultation #ai-solopreneur")
    assert home.select_one('#individual-consultation a[href$="/UOFN7LW43END4VIF7QLDLFET"]')
    assert "NMXWR7EIKYCQLD3VF4QJPHV5" not in html
    assert "家庭教師のように" in home.select_one("#individual-consultation .course-booking-format + p").get_text()
    assert "家庭教師" not in html.replace("家庭教師のように", "") and "少人数レッスン" not in html
    video = home.select_one("#reel-course .studio-course-body")
    intro = video.select_one("p + p").get_text()
    assert all(term in intro for term in ("無料", "ArtCraft", "AIから操作", "Adobe Photoshop", "PSD", "準備中"))
    assert json.loads(home.select_one("#reel-course-schema").string)["description"] == intro
    assert all(term in video.select_one("details").get_text() for term in ("FilmCraft", "PhotoCraft"))
    for selector, service in services.items():
        assert home.select_one(f'{selector} a[href$="/{service}"]'), selector
    assert not home.select_one('#reel-course a[href*="squareup.com"]')
    assert 'id="sticky-cta"' in str(home) and "courseList.top < window.innerHeight" in html
    assert "S7GERYVDIPRV76DKXCC3WJWH" not in (root / "programming-map.html").read_text(encoding="utf-8")
    for key, _ in pages(root):
        text = (root / key).read_text(encoding="utf-8")
        if "app-site-actions" in text and "book.squareup.com/" in text:
            assert "20分無料" in text and "Notエステ彦根" in text, key
        assert "pid=188553378" not in text and text.count("<!-- consultation:next -->") <= 1, key
        assert "AIコーディング講習を予約する" not in text, key
        assert 'href="/#ai-solopreneur"' not in text and "AIソロプレナー講習の内容" not in text, key
    assert 'href="/#contact"' in (root / "scroll-film/index.html").read_text(encoding="utf-8")
    for number in (1, 2):
        assert (root / f"slides/climbing-history-{number}.pdf").read_bytes().startswith(b"%PDF-")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    result = audit(folder)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if "--report-only" not in sys.argv:
        verify(folder, result)
