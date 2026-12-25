"""Match daily illustrations by source and Codex illustrations by heading, never by rank."""
from html import escape, unescape
import json
from pathlib import Path
import re
import shutil


def illustrate(root: Path, output: Path, article: str, news: dict) -> str:
    assets = root / "content/ai-news"
    art = json.loads((assets / "art.json").read_text(encoding="utf-8"))
    used = set()

    def image(group, key):
        record = art[group].get(key)
        if not record:
            raise ValueError(f"Missing illustration for {group}: {key}")
        name = record["file"]
        alt = record["alt"].strip()
        if not re.fullmatch(r"[a-z0-9-]+\.webp", name) or name in used or not alt:
            raise ValueError(f"Invalid or repeated illustration: {name}")
        used.add(name)
        file = assets / "art" / name
        with file.open("rb") as stream:
            header = stream.read(12)
        if header[:4] != b"RIFF" or header[8:] != b"WEBP":
            raise ValueError(f"Expected WebP: {name}")
        dest = output / "img/ai-news" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(file, dest)
        loading = 'fetchpriority="high"' if len(used) == 1 else 'loading="lazy"'
        return (f'<img class="edition-art" src="/img/ai-news/{name}" alt="{escape(alt)}" '
                f'width="832" height="468" decoding="async" {loading}>')

    def news_image(match):
        item = news["items"][int(match[1])-1]
        return match[0] + image("news", item["url"])

    def codex_image(match):
        heading = unescape(re.sub(r"<[^>]*>", "", match[2])).strip()
        key = re.split(r"\d+\.\s*", heading, maxsplit=1)[-1]
        return match[1] + image("codex", key) + match[2]

    article, count = re.subn(r"<li id='news-(\d+)' class='daily-ai-news__item update-card'[^>]*>",
                             news_image, article)
    if count != len(news["items"]):
        raise ValueError("Missing news card")
    article, count = re.subn(r'(<section class="codex-feature-card update-card"[^>]*>)(\s*<header[^>]*>.*?<h2\b.*?</h2>)',
                             codex_image, article, flags=re.S)
    if not count or count != article.count('data-update-kind="codex"'):
        raise ValueError("Unexpected Codex card markup")
    css = (root / "site/templates/ai-news/edition-art.css").read_text(encoding="utf-8")
    return article.replace("</head>", f'<style id="edition-art-css">{css}</style></head>')
