"""Export public articles only. Never scan the draft tree or serialize a paid body."""
from datetime import date
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup

from core.search_presence import HEAD, JSON_LD, LINK_TAG, _insert_metadata, _meta, _replace_tag, _set_meta

FEED = "/feed.xml"
TITLE = "AI相談のブログとAIニュース"
NEWS = "ai-news/index.html"
BLOG = re.compile(r"blog/\d{4}-\d\d-\d\d-[a-z0-9-]+\.html")
ARCHIVE = re.compile(r'<!-- public-editions -->.*?<!-- /public-editions -->', re.S)
COVERS = json.loads((Path(__file__).resolve().parents[1] / "config/article-covers.json").read_bytes())


def public(head):
    return not any(re.search(r"\b(?:noindex|none)\b", tag.get("content", ""), re.I)
                   for tag in head.find_all("meta", attrs={"name": re.compile("^(robots|googlebot.*)$", re.I)}))


def alternate(head, origin):
    href = origin + FEED
    if re.search(r'<link\b[^>]*\btype=["\']application/(rss|atom)\+xml["\']', head, re.I):
        if href not in head:
            raise ValueError("Another feed is already advertised")
        return head
    return _insert_metadata(head, f'<link rel="alternate" type="application/rss+xml" title="{TITLE}" href="{href}">', "\n")


def metadata(html, origin, url):
    """Patch the existing Article in place, preserving identifiers, author, dates and other nodes."""
    match = HEAD.search(html)
    head = match[2]
    soup = BeautifulSoup(head, "html.parser")
    if not public(soup):
        return html, None
    head = alternate(head, origin)
    if not url:
        return html[:match.start(2)] + head + html[match.end(2):], None
    canonical, = soup.select('link[rel="canonical"]')
    title = _meta(soup, "og:title", "property")
    image = _meta(soup, "og:image", "property")
    description = _meta(soup, "description")
    if (canonical["href"] != url or _meta(soup, "og:url", "property") != url
            or not title or not description or not image.startswith(origin + "/")):
        raise ValueError(f"Check article metadata for {url}")
    articles = []

    def update(tag):
        start, end = tag[0].index(">") + 1, tag[0].rindex("</")
        graph = json.loads(tag[0][start:end])
        nodes = graph if isinstance(graph, list) else graph.get("@graph", [graph])
        changed = False
        for node in nodes:
            if node.get("@type") not in ("Article", "NewsArticle", "BlogPosting"):
                continue
            if node["headline"] != title or node.get("url", url) != url:
                raise ValueError(f"Conflicting article for {url}")
            articles.append(node)
            if "url" not in node or node.get("description") != description:
                node.update(url=url, description=description)
                changed = True
        if not changed:
            return tag[0]
        return tag[0][:start] + payload(graph) + tag[0][end:]

    head = JSON_LD.sub(update, head)
    article, = articles
    # Some older JSON-LD images are arrays. Use the page's public OGP for RSS.
    return html[:match.start(2)] + head + html[match.end(2):], dict(article, image=image)


def payload(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def large_preview(root, html, image):
    # Only exact editorial originals approved for large previews, never external artwork.
    path = urlsplit(image).path
    if path not in COVERS or sha256((root / path[1:]).read_bytes()).hexdigest() != COVERS[path]:
        return html
    match = HEAD.search(html)
    if BeautifulSoup(match[2], "html.parser").select_one('meta[name="robots" i],meta[name^="googlebot" i]'):
        return html
    head = _set_meta(match[2], "robots", "max-image-preview:large", "\n")
    return html[:match.start(2)] + head + html[match.end(2):]


def published_editions(baseline, latest):
    """The verified public calendar includes research-only days. Never promote those or pending editions."""
    page = BeautifulSoup((baseline / NEWS).read_bytes().decode(), "html.parser")
    if not public(page.head):
        return
    months = {}
    for entry in json.loads(page.select_one("#news-calendar").string)["issues"]:
        day = date.fromisoformat(entry["date"]).isoformat()
        if day >= latest or entry["review"] is not False:
            continue
        if day[:7] not in months:
            file = baseline / "ai-news/history" / (day[:7] + ".json")
            months[day[:7]] = json.loads(file.read_bytes())["news"]
        issue = months[day[:7]][day]
        if issue.get("review") is False and issue["items"] and all(i.get("summary") for i in issue["items"]):
            yield day, issue


def issue_page(template, source, url, day, issue):
    """Render the same visible fields as history.js, with the existing navigation and typography."""
    title = f'AIニュース {day}｜{issue["items"][0]["title"]}'
    summary = issue["items"][0]["summary"]
    cards = []
    if issue.get("question"):
        cards.append(f'<details><summary>{escape(issue["question"])}</summary>{escape(issue["answer"])}</details>')
    for item in issue["items"]:
        link = urlsplit(item["url"])
        if link.scheme != "https" or not link.hostname or link.username or link.password:
            raise ValueError("Invalid news source")
        stamp = date.fromisoformat(item["published"])
        cards.append(f'<div class="issue-story"><strong>{escape(item["title"])}</strong>'
                     f'<div>{escape(item["summary"])}</div><div>{escape(item["example"])}</div>'
                     f'<a href="{escape(item["url"])}" target="_blank" rel="noopener">'
                     f'{escape(item["source"])} · {stamp.month}/{stamp.day} 発表 ↗</a></div>')
    article = {"@context": "https://schema.org", "@type": "Article", "headline": title,
               "description": summary, "url": url, "mainEntityOfPage": url, "datePublished": day,
               "image": source["image"], "inLanguage": "ja-JP"}
    # The calendar has no byline per issue. Do not infer one from the current editor.
    match = HEAD.search(template)
    head = re.sub(r"<title>.*?</title>", lambda _: f"<title>{escape(title)} | AI相談</title>", match[2], flags=re.S)
    head = _replace_tag(head, LINK_TAG, "rel", "canonical", f'<link rel="canonical" href="{url}">', "\n")
    for key, value in (("og:title", title), ("og:url", url), ("og:description", summary),
                       ("twitter:title", title), ("twitter:description", summary), ("description", summary)):
        head = _set_meta(head, key, value, "\n", "property" if key.startswith("og:") else "name")
    schema = f'<script type="application/ld+json">{payload(article)}</script>'
    head, count = JSON_LD.subn(lambda _: schema, head)
    if count != 1:
        raise ValueError("Unexpected news graph")
    doc = template[:match.start(2)] + head + template[match.end(2):]
    start = doc.index("<header>", doc.index("<main "))
    end = doc.index("<!-- consultation:next -->", start)
    body = (f'<header><h1>{escape(title)}</h1><time datetime="{day}">{day}</time></header>'
            '<div class="content-wrap content-wrap--codex-update"><div class="issue-panel">'
            + "".join(cards) + '</div><p><a href="/ai-news/">最新のAIニュースとCodex新情報へ</a></p></div>')
    doc = (doc[:start] + body + doc[end:]).replace("href='../index.html'", "href='/'").replace('href="../index.html"', 'href="/"')
    doc = re.sub(r'<script id="news-(?:calendar|history-js)"[^>]*>.*?</script>', '', doc, flags=re.S)
    return doc, article


def rss(origin, articles):
    feed = ET.Element("rss", {"version": "2.0", "xmlns:dc": "http://purl.org/dc/elements/1.1/",
                              "xmlns:media": "http://search.yahoo.com/mrss/", "xmlns:atom": "http://www.w3.org/2005/Atom"})
    channel = ET.SubElement(feed, "channel")
    ET.SubElement(channel, "title").text = TITLE
    ET.SubElement(channel, "link").text = origin + "/blog/"
    ET.SubElement(channel, "description").text = "仕事でAIを試した記録と、日々のAIニュースをお届けします。"
    ET.SubElement(channel, "language").text = "ja"
    ET.SubElement(channel, "atom:link", href=origin + FEED, rel="self", type="application/rss+xml")
    seen = set()
    for stamp, guid, article in sorted(articles, key=lambda row: row[:2], reverse=True):
        if guid in seen:
            raise ValueError("Duplicate public article")
        seen.add(guid)
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = article["headline"]
        ET.SubElement(item, "link").text = article["url"]
        ET.SubElement(item, "guid", isPermaLink="false").text = guid
        ET.SubElement(item, "description").text = article["description"]
        # Source dates are calendar days, not instants. Do not invent an RFC 822 clock time.
        ET.SubElement(item, "dc:date").text = date.fromisoformat(stamp).isoformat()
        author = article.get("author", {}).get("name")
        if author:
            ET.SubElement(item, "dc:creator").text = author
        ET.SubElement(item, "media:content", url=article["image"], medium="image")
    ET.indent(feed)
    return ET.tostring(feed, encoding="utf-8", xml_declaration=True)


def discover(root, published, origin, catalog, *, daily_only=False):
    """Only sitemap-approved page paths enter the feed. Keep the latest issue ID when it moves to history."""
    entries = []
    news_url = origin + "/ai-news/"
    sitemap = (root / "sitemap.xml").read_bytes().decode()
    for key, (url, _, _) in list(catalog.items()):
        index = key in ("index.html", "blog/index.html")
        if not index and key != NEWS and not BLOG.fullmatch(key):
            continue
        target = root / key
        html = target.read_bytes().decode()
        output, article = metadata(html, origin, None if index else url)
        if article:
            output = large_preview(root, output, article["image"])
            if key == NEWS:
                daily = BeautifulSoup(output, "html.parser").select_one(".daily-ai-news")
                latest = date.fromisoformat(daily.select_one("time")["datetime"]).isoformat()
                headline = daily.select_one("h3").get_text(" ", strip=True)
                summary = daily.select_one(".daily-ai-news__summary").get_text(" ", strip=True)
                entries.append((latest, news_url + "?date=" + latest, dict(
                    article, headline=f"AIニュース {latest}｜{headline}", description=summary)))
                output = ARCHIVE.sub("", output)
                links = []
                for day, issue in published_editions(published, latest):
                    path = f"ai-news/{day}/index.html"
                    permalink = news_url + day + "/"
                    page = root / path
                    # Daily editions update the calendar. Link only the permanent pages already published.
                    if daily_only and (path not in catalog or not (published / path).is_file()):
                        continue
                    if page.exists() and not public(BeautifulSoup(page.read_bytes().decode(), "html.parser").head):
                        continue
                    doc, data = issue_page(output, article, permalink, day, issue)
                    if not daily_only:
                        page.parent.mkdir(parents=True, exist_ok=True)
                        page.write_bytes(doc.encode())
                    catalog[path] = (permalink, data["headline"], data["description"])
                    if f"<loc>{permalink}</loc>" not in sitemap:
                        sitemap = sitemap.replace("</urlset>", f"  <url><loc>{permalink}</loc></url>\n</urlset>")
                    entries.append((day, news_url + "?date=" + day, data))
                    links.append(f'<li><a href="{urlsplit(permalink).path}">{escape(data["headline"])}</a></li>')
                if links:
                    section = ('<!-- public-editions --><details class="consult-more"><summary>過去のAIニュースを読む</summary>'
                               '<ul>' + "".join(links) + '</ul></details><!-- /public-editions -->')
                    output = output.replace("<!-- consultation:next -->", section + "<!-- consultation:next -->", 1)
            else:
                entries.append((article["datePublished"], url, article))
        if output != html:
            target.write_bytes(output.encode())
    ET.fromstring(sitemap)
    (root / "sitemap.xml").write_bytes(sitemap.encode())
    if not daily_only:
        (root / FEED[1:]).write_bytes(rss(origin, entries))
