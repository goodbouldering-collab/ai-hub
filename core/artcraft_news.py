"""Render the reviewed ArtCraft release archive on the daily news page."""
from datetime import date
from html import escape
import json
import re
from urllib.parse import urlsplit


def load_releases(root):
    path = root / "content/ai-news/artcraft-releases.json"
    if not path.is_file():
        return []
    rows = json.loads(path.read_text(encoding="utf-8"))
    seen = set()
    for row in rows:
        for key in ("app", "version", "status", "summary", "impact", "url"):
            if not isinstance(row[key], str) or not row[key].strip():
                raise ValueError(f"Missing ArtCraft release field: {key}")
        date.fromisoformat(row["date"])
        url = urlsplit(row["url"])
        if (url.scheme != "https" or url.netloc not in {"github.com", "getartcraft.com"}
                or url.fragment or url.query or row["url"] in seen):
            raise ValueError("Invalid or duplicate ArtCraft release source")
        if row["status"] not in {"公開版", "開発版", "発表", "重要なお知らせ"}:
            raise ValueError("Unknown ArtCraft release status")
        seen.add(row["url"])
    return sorted(rows, key=lambda row: row["date"], reverse=True)


def render_releases(rows):
    if not rows:
        return ""
    cards = []
    for row in rows:
        app, version, status, summary, impact, url, day = (
            escape(row[key], quote=True) for key in
            ("app", "version", "status", "summary", "impact", "url", "date"))
        cards.append(
            f'<li><article><time datetime="{day}">{day}</time> · {status}'
            f'<h3>{app} {version}</h3><p>{summary}</p>'
            f'<p><strong>仕事への影響</strong>　{impact}</p>'
            f'<a href="{url}">公式リリース ↗</a></article></li>'
        )
    earlier = ""
    if len(cards) > 6:
        earlier = ('<details><summary>以前の更新を見る（' + str(len(cards)-6) + '件）</summary>'
                   '<ul class="artcraft-releases">' + "".join(cards[6:]) + '</ul></details>')
    return (
        '<section id="artcraft-news" aria-labelledby="artcraft-news-title">'
        '<h2 id="artcraft-news-title">ArtCraftの新着</h2>'
        '<p>写真、動画、PDF、CADなど、無料で使える編集アプリの更新と関連する開発版を追います。'
        '仕事で役立つ変更を公式の発表から紹介します。</p>'
        '<p><a href="https://getartcraft.com/apps">公式アプリ一覧 ↗</a>　'
        '<a href="/blog/2026-12-01-artcraft-service-exit">アプリの比較と使い方</a></p>'
        '<ul class="artcraft-releases">' + "".join(cards[:6]) + '</ul>' + earlier + '</section>'
    )


def add_styles(document):
    css = """
#artcraft-news{scroll-margin-top:100px;margin:32px 0;padding:20px 0;border-top:1px solid #d4dce6}
#artcraft-news .artcraft-releases{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 22px;list-style:none;padding:0;margin:12px 0}
#artcraft-news .artcraft-releases li{margin:0;padding:13px 0;border-bottom:1px solid #d4dce6;overflow-wrap:anywhere}
#artcraft-news .artcraft-releases h3{font-size:1.1rem;margin:6px 0}
#artcraft-news .artcraft-releases p{font-size:.94rem;margin:7px 0;line-height:1.65}
#artcraft-news time{font-size:.85rem}
#artcraft-news a{text-decoration:underline}
#artcraft-news summary{cursor:pointer}
@media(max-width:680px){#artcraft-news .artcraft-releases{grid-template-columns:minmax(0,1fr)}}
"""
    document = re.sub(r'<style id="artcraft-news-css">.*?</style>', "", document, flags=re.S)
    return document.replace("</head>", '<style id="artcraft-news-css">' + css + '</style></head>', 1)
