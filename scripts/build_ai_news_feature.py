"""Build the combined news resource and its standalone morning teaser.

The templates preserve the verified public layout during the Cloudflare migration.
Use --base-assets only with the immutable release manifest; never use dirty public/.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import markdown
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.art_direction import restore_home_speaker
from core.artcraft_news import load_releases, render_releases, add_styles as artcraft_styles
from core.course_menu import apply_course_menu
from core.square_menu import apply_square_menu
from core.soft_studio import remove_soft_playground
from core.instagram_feed import apply_instagram_feed
from core.hero_copy import apply_hero_copy
from core.diagnosis_copy import apply_diagnosis_copy
from core.edition_art import illustrate
from core.news_archive import attach_history
from core.daily_spotlight import SPOT, decorate
from core.daily_news import normalize_daily_ai_news, render_daily_ai_news
from core.news_images import strip_news_images
from core.friendly_home import apply_public_logo
from core.studio_design import decorate_public_tree
from core.page_art import apply_page_art_tree
from core.home_updates import apply_home_updates
from core.editorial_feed import apply_blog_feed, apply_reading_levels, copy_feed_images
from core.editorial_feed import _ElementSpans, _style
from core.editorial_home import apply_editorial_home
from core.compact_cards import apply_compact_cards
from core.search_presence import apply_search_presence, enhance_search_html
from scripts.build_search_presence_release import assert_search_changes, DISCOVERY_FILES

TEMPLATES = ROOT / "site/templates/ai-news"
URL = "https://aiclimb.aiclimb.workers.dev/ai-news/"
SEARCH_CONFIG = ROOT / "config/search-presence.json"


def place_news_in_blog(document: str) -> str:
    """Keep the combined daily feature pinned after the three blog articles."""
    from core.editorial_feed import integrate_home_news
    return integrate_home_news(document)


def remove_old_cards(text: str) -> str:
    return re.sub(r"<a\b[^>]*href=['\"][^'\"]*\bcodex-update-log(?:\.html)?['\"][^>]*>.*?</a>", "", text, flags=re.S)


def apply_compact_style(document: str, css: str) -> str:
    """Replace our own style when tomorrow's shell includes today's release."""
    pattern = r"<style\b[^>]*id=['\"]ai-news-compact-style['\"][^>]*>.*?</style>"
    if re.search(pattern, document, flags=re.S):
        # Preserve the cascade order of the already-published shell.
        return re.sub(pattern, lambda _: f"<style id='ai-news-compact-style'>{css}</style>", document, flags=re.S)
    if document.count("</head>") != 1:
        raise ValueError("Expected one document head for the news style")
    return document.replace("</head>", f"<style id='ai-news-compact-style'>{css}</style></head>")


def render_feature(news: dict, label: str, modified: str | None = None) -> str:
    published = modified or news["date"]
    date.fromisoformat(published)
    headlines = "".join(
        f'<li><a href="/ai-news/#news-{rank}"><span aria-hidden="true">0{rank}</span>'
        f'<span>{html.escape(item["title"])}</span><b aria-hidden="true">↗</b></a></li>'
        for rank, item in enumerate(news["items"][:3], 1)
    )
    return (
        '<section id="ai-news" class="ai-news-feature" aria-labelledby="ai-news-feature-title">'
        '<div class="ai-news-feature__intro">'
        '<div class="ai-news-feature__heading"><h2 id="ai-news-feature-title">AIニュースとCodex新情報</h2>'
        f'<time datetime="{published}">{label}</time></div></div>'
        f'<div class="ai-news-feature__reading"><ol>{headlines}</ol>'
        '<a class="ai-news-feature__more" href="/ai-news/">もっと見る'
        '<b aria-hidden="true">→</b></a></div></section>'
    )


def build_on_published_shell(base_assets: Path, output: Path, body: str, modified: str, label: str, edition: dict) -> dict:
    """Refresh dates and article content without reapplying unrelated presentation."""
    manifest = json.loads((ROOT / "content/ai-news/release-baseline.json").read_text(encoding="utf-8"))
    actual = {p.relative_to(base_assets).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in base_assets.rglob("*") if p.is_file()}
    if actual != manifest["assets"]:
        raise ValueError("Published asset baseline differs")
    page_url = manifest["url"] + "/ai-news/"
    date_pattern = r"\d{4}-\d{2}-\d{2}"

    def replace_once(pattern: str, replacement, document: str) -> str:
        updated, count = re.subn(pattern, replacement, document, flags=re.S)
        if count != 1:
            raise ValueError("Expected one published news marker: " + pattern)
        return updated

    article = (TEMPLATES / "published-page.html").read_text(encoding="utf-8")
    for marker, value in (("{{NEWS_AND_CODEX}}", body), ("{{UPDATE_LABEL}}", label), ("{{UPDATE_DATE}}", modified)):
        if article.count(marker) != 1:
            raise ValueError("Expected one article shell marker: " + marker)
        article = article.replace(marker, value)
    if 'id="artcraft-news"' in body:
        article = artcraft_styles(article)
    results = {"ai-news/index.html": decorate(article, "ai-news/index.html", edition)}
    for name in ("index.html", "blog/index.html"):
        document = (base_assets / name).read_text(encoding="utf-8")
        entry = r'(<a class="editorial-feed__row editorial-feed__news" href="/ai-news/">.*?</a>)'
        stamp = fr'<time datetime="({date_pattern})">\1</time>'
        if SPOT not in document:
            document = replace_once(entry, lambda row: replace_once(
                stamp, lambda _: f'<time datetime="{modified}">{modified}</time>', row[0]), document)
        if name == "index.html":
            popup_template = (TEMPLATES / "diagnosis-popups.html").read_text(encoding="utf-8").rstrip("\n")
            document = replace_once(r"<!-- diagnosis-popups:start -->.*?<!-- diagnosis-popups:end -->",
                                    lambda _: popup_template, document)
        results[name] = decorate(apply_reading_levels(document), name, edition)
    sitemap = (base_assets / "sitemap.xml").read_text(encoding="utf-8")
    results["sitemap.xml"] = replace_once(
        fr"(<loc>{re.escape(page_url)}</loc>\s*<lastmod>){date_pattern}(</lastmod>)",
        lambda row: row[1] + modified + row[2], sitemap)
    shutil.copytree(base_assets, output)
    copy_feed_images(output, (results["index.html"], results["blog/index.html"]))
    results["ai-news/index.html"] = illustrate(ROOT, output, results["ai-news/index.html"], edition)
    attach_history(ROOT, output, results, edition)
    for name, value in results.items():
        ending = "\r\n" if b"\r\n" in (base_assets / name).read_bytes() else "\n"
        (output / name).write_text(value, encoding="utf-8", newline=ending)
    return {"url": page_url, "files": {name: hashlib.sha256((output / name).read_bytes()).hexdigest()
                                       for name in results}}


def build(output: Path, base_assets: Path | None = None, *, preserve_baseline_presentation: bool = False, published_shell: bool = False) -> dict:
    if preserve_baseline_presentation and base_assets is None:
        raise ValueError("Preserving published presentation requires a verified asset baseline")
    news = normalize_daily_ai_news(json.loads((ROOT / "content/daily-ai-news.json").read_text(encoding="utf-8")))
    raw = (ROOT / "content/ai-news/codex-update-log.md").read_text(encoding="utf-8")
    _, header, body = raw.split("---", 2)
    meta = yaml.safe_load(header)
    artcraft = load_releases(ROOT)
    modified = max(news["date"], str(meta["date_modified"]), artcraft[0]["date"] if artcraft else "")
    updated = date.fromisoformat(modified)
    label = f"{updated.month}月{updated.day}日更新"
    news_html = render_daily_ai_news(news)
    for rank in range(1, len(news["items"]) + 1):
        news_html = news_html.replace("<li class='daily-ai-news__item", f"<li id='news-{rank}' class='daily-ai-news__item", 1)
    # The research window belongs to the dated JSON, not the page template.
    original_news = json.loads((ROOT / "content/daily-ai-news.json").read_text(encoding="utf-8"))
    note = original_news.get("research_note", "")
    if note:
        marker = "</div><ol class='daily-ai-news__list'>"
        news_html = news_html.replace(marker, "<details class='ai-news-research'><summary>調査範囲・出典について</summary>"
                                      f"<p>{html.escape(note)}</p></details>" + marker)
    codex_html = markdown.markdown(body, extensions=["extra", "sane_lists", "attr_list"])
    codex_html = codex_html.replace("<h2>過去のアップデート要約</h2>", "<h2 id='過去のアップデート要約'>過去のアップデート要約</h2>")
    artcraft_html = render_releases(artcraft)
    if artcraft_html:
        news_html = '<p><a href="#artcraft-news">ArtCraftの新着を見る ↓</a></p>' + news_html
    combined_html = news_html + artcraft_html + codex_html
    if published_shell:
        if base_assets is None:
            raise ValueError("The published shell requires a verified asset baseline")
        return build_on_published_shell(base_assets, output, combined_html, modified, label, original_news)
    article = (TEMPLATES / "page.html").read_text(encoding="utf-8")
    article = article.replace("{{NEWS_AND_CODEX}}", combined_html).replace("{{UPDATE_LABEL}}", label).replace("{{UPDATE_DATE}}", modified)
    if artcraft_html:
        article = artcraft_styles(article)
    compact_css = (TEMPLATES / "compact.css").read_text(encoding="utf-8")
    article = strip_news_images(apply_public_logo(apply_compact_style(article, compact_css)))
    assert "{{" not in article, "Unfilled article template"
    home = (TEMPLATES / "home.html").read_text(encoding="utf-8")
    if "{{AI_NEWS_FEATURE}}" in home:
        assert home.count("{{AI_NEWS_FEATURE}}") == 1
        home = home.replace("{{AI_NEWS_FEATURE}}", render_feature(news, label, modified))
    else:
        home, count = re.subn(r"<section\b[^>]*class=['\"][^'\"]*codex-update-guide[^'\"]*['\"][^>]*>.*?</section>", "", home, flags=re.S)
        assert count == 1, "Expected one old news banner"
        home = remove_old_cards(home)
        hero = re.search(r"<section\b[^>]*id=['\"]top['\"][^>]*>.*?</section>", home, re.S)
        assert hero, "Hero not found"
        home = home[:hero.end()] + render_feature(news, label, modified) + home[hero.end():]
        css = (TEMPLATES / "feature.css").read_text(encoding="utf-8")
        home = home.replace("</head>", f"<style id='ai-news-feature-style'>{css}</style></head>")
    home = apply_compact_style(home, compact_css)
    if not preserve_baseline_presentation:
        # A daily shell is rebased from live HTML. Reapplying unrelated design
        # migrations can move styles and undo newer home-page changes.
        home = apply_diagnosis_copy(apply_hero_copy(apply_course_menu(home)))
        home = restore_home_speaker(apply_instagram_feed(remove_soft_playground(home)))
    blog = remove_old_cards((TEMPLATES / "blog.html").read_text(encoding="utf-8"))
    if not preserve_baseline_presentation:
        home = apply_home_updates(home, blog, (TEMPLATES / "home-updates.css").read_text(encoding="utf-8"))
        home = apply_diagnosis_copy(home)
    blog = apply_blog_feed(blog, modified, (TEMPLATES / "editorial-feed.css").read_text(encoding="utf-8"))
    home = _style(home, (TEMPLATES / "editorial-feed.css").read_text(encoding="utf-8"))
    home = apply_square_menu(place_news_in_blog(strip_news_images(home)))
    sitemap = (TEMPLATES / "sitemap.xml").read_text(encoding="utf-8")
    sitemap, count = re.subn(r"<url><loc>[^<]*/blog/codex-update-log\.html</loc>.*?</url>", f"<url><loc>{URL}</loc><lastmod>{modified}</lastmod><priority>0.9</priority></url>", sitemap, flags=re.S)
    assert count == 1
    if preserve_baseline_presentation:
        sitemap = (base_assets / "sitemap.xml").read_text(encoding="utf-8")
        sitemap, count = re.subn(
            r'(<url>\s*<loc>' + re.escape(URL) + r'</loc>\s*<lastmod>)[^<]+(</lastmod>)',
            lambda match: match[1] + modified + match[2], sitemap)
        assert count == 1, "Expected one existing news sitemap date"
    results = {"index.html": home, "ai-news/index.html": article, "blog/index.html": blog, "sitemap.xml": sitemap,
               "_redirects": "/blog/codex-update-log /ai-news/ 301\n/blog/codex-update-log.html /ai-news/ 301\n/blog/codex-update-log/ /ai-news/ 301\n"}
    navigation = 'design-system/studio/focused-ux.js'
    results[navigation] = (ROOT / 'site/static' / navigation).read_text(encoding='utf-8')
    if base_assets:
        manifest = json.loads((ROOT / "content/ai-news/release-baseline.json").read_text(encoding="utf-8"))["assets"]
        actual = {p.relative_to(base_assets).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in base_assets.rglob("*") if p.is_file()}
        assert actual == manifest, "Published asset baseline differs; stop instead of mixing changes"
        assert not output.exists(), "Release output must be a fresh directory"
        shutil.copytree(base_assets, output)
    copy_feed_images(output, (results["index.html"], results["blog/index.html"]))
    if not preserve_baseline_presentation:
        art_path = Path('design-system/studio/images/paper-20261014')
        shutil.copytree(ROOT / 'site/static' / art_path, output / art_path, dirs_exist_ok=True)
    for name, value in results.items():
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        line_ending = "\r\n" if preserve_baseline_presentation and b"\r\n" in (base_assets / name).read_bytes() else "\n"
        target.write_text(value, encoding="utf-8", newline=line_ending)
    # Keep the old file in the immutable baseline; _redirects takes priority.
    # Daily content updates can retain the exact already-published theme.
    # A separate design release still uses the current decorator by default.
    themed = [] if preserve_baseline_presentation else decorate_public_tree(output)
    if not preserve_baseline_presentation:
        home_path = output / "index.html"
        home_path.write_text(place_news_in_blog(strip_news_images(apply_editorial_home(home_path.read_text(encoding="utf-8")))), encoding="utf-8", newline="\n")
    home_path = output / "index.html"
    home_path.write_bytes(apply_compact_cards(home_path.read_bytes().decode("utf-8")).encode("utf-8"))
    # Apply search metadata after all presentation decorators, which may carry
    # old structured data in their frozen shells. A partial build must not
    # replace the full site's discovery files with a three-page sitemap.
    before_search = {p.relative_to(output).as_posix(): p.read_bytes()
                     for p in output.rglob("*.html")}
    if preserve_baseline_presentation:
        # The verified shells already contain current search metadata. A daily
        # release must not rewrite every published page or discovery resource.
        search = {"changed_files": [], "preserved_verified_metadata": True}
    elif base_assets:
        search = apply_search_presence(output, SEARCH_CONFIG)
    else:
        config = json.loads(SEARCH_CONFIG.read_text(encoding="utf-8"))
        changed_files = []
        for name, original in before_search.items():
            updated = enhance_search_html(original.decode("utf-8"), name, config).encode("utf-8")
            if updated != original:
                (output / name).write_bytes(updated)
                changed_files.append(name)
        search = {"changed_files": sorted(changed_files), "partial_html_only": True}
    for name in search["changed_files"]:
        if name in before_search:
            assert_search_changes(before_search[name], (output / name).read_bytes(), name)
        elif name not in DISCOVERY_FILES:
            raise ValueError(f"Unexpected search output: {name}")
    if preserve_baseline_presentation:
        changed = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()
                   and hashlib.sha256(p.read_bytes()).hexdigest() != manifest.get(p.relative_to(output).as_posix())}
        allowed = {"index.html", "ai-news/index.html", "blog/index.html", "sitemap.xml", "_redirects"}
        assert changed <= allowed, f"Unexpected public changes: {sorted(changed - allowed)}"
    if not preserve_baseline_presentation:
        apply_page_art_tree(output)
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    return {"source_sha": sha, "url": URL, "news_date": news["date"], "codex_fingerprint": meta["source_fingerprint"],
            "themed_documents": len(themed),
            "search_presence": search,
            "files": {name: hashlib.sha256((output / name).read_bytes()).hexdigest()
                      for name in sorted(set(results) | set(search["changed_files"]))}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--base-assets", type=Path)
    parser.add_argument("--preserve-baseline-presentation", action="store_true", help="Keep the verified live theme for a content-only release")
    parser.add_argument("--published-shell", action="store_true", help="Refresh only the news page and dates from the current release")
    args = parser.parse_args()
    print(json.dumps(build(args.output.resolve(), args.base_assets.resolve() if args.base_assets else None, preserve_baseline_presentation=args.preserve_baseline_presentation, published_shell=args.published_shell), ensure_ascii=False, indent=2))
