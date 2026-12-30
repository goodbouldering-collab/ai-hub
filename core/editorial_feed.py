"""Compose public blog and daily Codex links without changing article content."""
from __future__ import annotations

from datetime import date
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from typing import Iterable, Mapping
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / 'config/editorial-feed.json'
STYLE_ID = 'editorial-feed-style'


class _PublicCards(HTMLParser):
    """Read only cards explicitly included in the public blog index."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.posts = []
        self.card = None
        self.field = None
        self.field_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get('class', '').split()
        if tag == 'a' and 'tr-card' in classes:
            self.card = {'href': attrs.get('href', ''), 'title': '', 'date': '', 'summary': ''}
        if self.card is None:
            return
        for attribute in ('data-date', 'data-published', 'datetime'):
            if attrs.get(attribute):
                self.card['date_iso'] = attrs[attribute]
                break
        if tag == 'img' and not self.card.get('image'):
            self.card['image'] = attrs.get('src', '')
            self.card['image_alt'] = attrs.get('alt', '')
        if tag == 'div':
            if self.field:
                self.field_depth += 1
            for class_name, field in (('tr-title', 'title'), ('tr-date', 'date'), ('tr-sum', 'summary')):
                if class_name in classes:
                    self.field = field
                    self.field_depth = 1
                    break

    def handle_data(self, data):
        if self.card is not None and self.field:
            self.card[self.field] += data

    def handle_endtag(self, tag):
        if tag == 'div' and self.field:
            self.field_depth -= 1
            if not self.field_depth:
                self.field = None
        if tag == 'a' and self.card is not None:
            self.posts.append(self.card)
            self.card = None
            self.field = None
            self.field_depth = 0


def _parse_public_date(value: str) -> str:
    match = re.search(r'(\d{4})[-./年](\d{1,2})[-./月](\d{1,2})(?:日)?', value)
    if not match:
        raise ValueError('Published blog card has no recognizable date')
    return date(*(int(part) for part in match.groups())).isoformat()


def _normalise_posts(posts: Iterable[Mapping[str, str]]) -> list[dict[str, str]]:
    unique = {}
    for source in posts:
        href = str(source.get('href', ''))
        match = re.fullmatch(r'(?:\./|/blog/)([a-z0-9-]+)\.html', href)
        if not match or match[1] == 'codex-update-log':
            continue
        title = str(source.get('title', '')).strip()
        date_label = str(source.get('date_label') or source.get('date', '')).strip()
        published = _parse_public_date(str(source.get('date_iso') or source.get('date', '')))
        if not title:
            raise ValueError('Published blog card has no title')
        date.fromisoformat(published)
        canonical = f'/blog/{match[1]}.html'
        post = {key: str(value) for key, value in source.items()}
        post.update(href=canonical, title=title, date=published, date_label=date_label or published, date_iso=published,
                    summary=str(source.get('summary', '')).strip(),
                    source_href=str(source.get('source_href') or href))
        unique[canonical] = post
    return sorted(unique.values(), key=lambda post: (post['date'], post['href']), reverse=True)


def public_posts(blog_document: str) -> list[dict[str, str]]:
    """Keep public .tr-card articles; exclude the legacy Codex news duplicate."""
    parser = _PublicCards()
    parser.feed(blog_document)
    return _normalise_posts(parser.posts)


def _config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding='utf-8'))


def _safe_image(value: str) -> str:
    """Accept an existing local asset or HTTPS image, never an active URL."""
    value = str(value).strip()
    parsed = urlsplit(value)
    if '..' in parsed.path.split('/') or not value:
        return ''
    if value.startswith('/') and not value.startswith('//') and not parsed.netloc:
        return value
    if parsed.scheme == 'https' and parsed.netloc:
        return value
    return ''


def _post_image(post: Mapping[str, str], config: dict) -> tuple[str, str]:
    slug = Path(post['href']).stem
    entry = config['articles'].get(slug)
    if entry:
        return entry['image'], entry['alt']
    # A new, publicly listed post may supply its own image. Reading its
    # frontmatter never adds unpublished Markdown files to the feed.
    image, alt = '', ''
    source = ROOT / 'content/blog' / (slug + '.md')
    if source.is_file():
        raw = source.read_text(encoding='utf-8')
        parts = raw.split('---', 2)
        if raw.startswith('---') and len(parts) == 3:
            meta = yaml.safe_load(parts[1]) or {}
            if isinstance(meta, dict):
                image = _safe_image(meta.get('image') or '')
                alt = str(meta.get('image_alt') or '')
    if not image:
        image = _safe_image(post.get('image', ''))
        alt = str(post.get('image_alt') or '')
    if not image:
        catalog_path = ROOT / 'config/home-blog-images.json'
        if catalog_path.is_file():
            catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
            image = _safe_image(catalog.get(slug, ''))
    if not image:
        return config['fallback']['image'], config['fallback']['alt']
    return image, alt or f'{post["title"]}のイメージ'


def _news_date(feature: str) -> str:
    # data-news-date survives a second pass; daily regeneration supplies a new
    # original feature with its own <time datetime> before this transform runs.
    for pattern in (r'\bdata-news-date=[\x27"](\d{4}-\d{2}-\d{2})[\x27"]',
                    r'<time\b[^>]*\bdatetime=[\x27"](\d{4}-\d{2}-\d{2})(?:T[^\x27"]*)?[\x27"]'):
        match = re.search(pattern, feature)
        if match:
            date.fromisoformat(match[1])
            return match[1]
    raise ValueError('The home AI news feature must include its published date')


def _row(post: Mapping[str, str], config: dict, *, news: bool = False,
         preserve_href: bool = False, heading_level: int = 3, include_summary: bool = True) -> str:
    image, alt = (config['news']['image'], config['news']['alt']) if news else _post_image(post, config)
    href = post['href']
    if preserve_href and not news:
        candidate = post.get('source_href', href)
        if re.fullmatch(r'(?:\./|/blog/)[a-z0-9-]+\.html', candidate):
            href = candidate
    classes = 'editorial-feed__row editorial-feed__news' if news else 'editorial-feed__row tr-card'
    media = (f'<span class="editorial-feed__media"><img src="{escape(image, quote=True)}" alt="{escape(alt, quote=True)}" width="480" height="320" loading="lazy" decoding="async"></span>') if image else ''
    title = escape(post['title'])
    category = config['news']['label'] if news else config['article_label']
    date_label = escape(str(post.get('date_label') or post['date']))
    summary = f'<div class="tr-sum editorial-feed__summary">{escape(post["summary"])}</div>' if include_summary else ""
    return (
        '<li class="editorial-feed__item">'
        f'<a class="{classes}" href="{escape(href, quote=True)}">'
        f'{media}'
        '<div class="editorial-feed__body">'
        '<div class="editorial-feed__meta">'
        f'<span class="editorial-feed__category">{escape(category)}</span>'
        f'<div class="tr-date editorial-feed__date"><time datetime="{post["date"]}">{date_label}</time></div></div>'
        f'<div class="tr-title editorial-feed__title" role="heading" aria-level="{heading_level}">{title}</div>'
        f'{summary}'
        '</div></a></li>'
    )


def _news_post(news_date: str, config: dict) -> dict[str, str]:
    date.fromisoformat(news_date)
    return {'href': config['news']['href'], 'title': config['news']['title'],
            'summary': config['news']['summary'], 'date': news_date}


def _style(document: str, css: str) -> str:
    style = f'<style id="{STYLE_ID}">{css}</style>'
    pattern = rf'<style\b[^>]*id=[\x27"]{STYLE_ID}[\x27"][^>]*>.*?</style>'
    if re.search(pattern, document, re.S):
        return re.sub(pattern, lambda _: style, document, flags=re.S)
    if document.count('</head>') != 1:
        raise ValueError('Expected one document head')
    return document.replace('</head>', style + '</head>')


def apply_home_feed(document: str, posts: Iterable[Mapping[str, str]], css: str) -> str:
    """List recent articles and pin the daily resource at the end."""
    posts = _normalise_posts(posts)
    if len(posts) < 2:
        raise ValueError('Expected at least two publicly listed blog posts')
    config = _config()
    spans = _ElementSpans(document, element_id='ai-news').spans
    if len(spans) != 1:
        raise ValueError('Expected one home AI news entry')
    feature_html = document[spans[0][0]:spans[0][1]]
    published = _news_date(feature_html)
    rows = ''.join(_row(post, config, include_summary=False) for post in posts[:3])
    combined = (
        '<section id="blog" class="editorial-feed editorial-feed--home" aria-labelledby="editorial-feed-title">'
        '<div class="editorial-feed__heading">'
        '<h2 id="editorial-feed-title">ブログ</h2>'
        '</div><ol class="editorial-feed__list">' + rows + '</ol>'
        '<div class="editorial-feed__actions">'
        f'<a class="editorial-feed__more" href="{escape(config["more_href"], quote=True)}">'
        f'{escape(config["more_label"])}<span aria-hidden="true">→</span></a></div></section>'
    )
    # Remove complete outer sections; news may already be nested in blog.
    news_html = feature_html
    spans = []
    for element_id in ('blog', 'latest-blog', 'ai-news'):
        spans.extend(_ElementSpans(document, element_id=element_id).spans)
    outer = [(a, b) for a, b in spans if not any(c <= a and b <= d and (c, d) != (a, b) for c, d in spans)]
    insertion = min(a for a, _ in outer)
    for a, b in sorted(outer, reverse=True):
        document = document[:a] + document[b:]
    document = document[:insertion] + combined + news_html + document[insertion:]
    return integrate_home_news(_style(document, css))



class _ElementSpans(HTMLParser):
    """Find complete classed elements without reserializing the page shell."""
    def __init__(self, document: str, class_name: str = "", *, element_id: str = ""):
        super().__init__(convert_charrefs=True)
        self.class_name = class_name
        self.element_id = element_id
        self.lines = [0]
        self.lines.extend(match.end() for match in re.finditer('\n', document))
        self.active_tag = None
        self.depth = 0
        self.start = 0
        self.spans = []
        self.feed(document)

    def _offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if self.active_tag:
            if tag == self.active_tag:
                self.depth += 1
        elif (self.element_id and dict(attrs).get('id') == self.element_id) or (self.class_name and self.class_name in dict(attrs).get('class', '').split()):
            self.active_tag = tag
            self.depth = 1
            self.start = self._offset()

    def handle_endtag(self, tag):
        if tag == self.active_tag:
            self.depth -= 1
            if not self.depth:
                self.spans.append((self.start, self._offset() + len(tag) + 3))
                self.active_tag = None


def apply_blog_feed(blog_document: str, news_date: str, css: str) -> str:
    """Pin the combined daily resource after the published blog articles."""
    posts = public_posts(blog_document)
    if not posts:
        raise ValueError('Expected publicly listed blog posts')
    config = _config()
    spans = _ElementSpans(blog_document, 'tr-grid').spans
    if len(spans) != 1:
        raise ValueError('Expected one public blog grid')
    rows = ''.join(_row(post, config, preserve_href=True, heading_level=2) for post in posts)
    if 'class="daily-spotlight"' not in blog_document:
        rows += _row(_news_post(news_date, config), config, news=True, heading_level=2)
    replacement = '<ol class="tr-grid editorial-feed editorial-feed--archive editorial-feed__list">' + rows + '</ol>'
    start, end = spans[0]
    result = blog_document[:start] + replacement + blog_document[end:]
    result = re.sub(r'<title>.*?</title>', '<title>AI相談</title>', result, count=1, flags=re.S)
    result = re.sub(r'<h1>ブログ(?:・Codex情報)?</h1>',
                    lambda _: '<h1>ブログ</h1>', result, count=1)
    return apply_reading_levels(_style(result, css))


def integrate_home_news(document: str) -> str:
    """Render news with the same image-and-title layout as the blog entries."""
    spans = _ElementSpans(document, element_id='ai-news').spans
    if len(spans) != 1:
        raise ValueError('Expected one home AI news entry')
    start, end = spans[0]
    if 'class="daily-spotlight"' in document[start:end]:
        feature = document[start:end]
        shell = document[:start] + document[end:]
        return apply_reading_levels(shell.replace('<section id="blog"', feature + '<section id="blog"', 1))
    published = _news_date(document[start:end])
    document = document[:start] + document[end:]
    blogs = _ElementSpans(document, element_id='blog').spans
    if len(blogs) != 1:
        raise ValueError('Expected one blog section')
    start, end = blogs[0]
    lists = _ElementSpans(document[start:end], 'editorial-feed__list').spans
    if len(lists) != 1:
        raise ValueError('Expected one blog list')
    insertion = start + lists[0][1] - len("</ol>")
    config = _config()
    row = _row(_news_post(published, config), config, news=True, include_summary=True)
    row = row.replace('<li ', f'<li id="ai-news" data-news-date="{published}" ', 1)
    from core.home_blog_layout import compact_home_blog
    return compact_home_blog(apply_reading_levels(document[:insertion] + row + document[insertion:]))


CARD_DIRECTORY = 'img/editorial-cards'


def copy_feed_images(output: Path, pages: Iterable[str]) -> None:
    """Copy only the diagram assets actually referenced by a public listing."""
    paths = {name for page in pages for name in re.findall(
        fr'<img src="/({CARD_DIRECTORY}/[a-z0-9-]+\.webp)"', page)}
    for name in paths:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / 'site/static' / name).read_bytes())


def _refresh_thumbnail(row: str, entry: dict) -> str:
    """Preserve the shell's dimensions, lazy loading and all non-feed images."""
    image = entry.get('image', '')
    if not re.fullmatch(fr'/{CARD_DIRECTORY}/[a-z0-9-]+\.webp', image):
        return row
    def replace(match: re.Match) -> str:
        return (match[1] + escape(image, quote=True) + '" alt="'
                + escape(entry['alt'], quote=True) + '"')

    row, count = re.subn(r'(<span class="editorial-feed__media"><img src=")[^"]*" alt="[^"]*"', replace, row)
    if count != 1:
        raise ValueError('Expected exactly one blog thumbnail')
    return row


def apply_reading_levels(document: str) -> str:
    """Update the existing blog rows without rebuilding the surrounding page."""
    config = _config()
    homes = _ElementSpans(document, element_id='blog').spans
    offset, end = homes[0] if homes else (0, len(document))
    lists = _ElementSpans(document[offset:end], 'editorial-feed__list').spans
    if len(lists) != 1:
        raise ValueError('Expected one editorial blog list')
    start, finish = (offset + position for position in lists[0])
    listing = document[start:finish]
    items = _ElementSpans(listing, 'editorial-feed__item').spans
    updated = []
    news_item = '' if 'class="daily-spotlight"' in document else None
    for first, last in items:
        row = listing[first:last]
        href = re.search(r'<a\b[^>]*\bhref="([^"]+)"', row)
        if not href:
            raise ValueError('Expected a blog row link')
        if href[1] == config['news']['href']:
            if news_item is not None:
                raise ValueError('Expected one daily resource')
            news_item = re.sub(r'(<div class="tr-title editorial-feed__title"[^>]*>)[^<]*(</div>)',
                               lambda match: match[1] + escape(config['news']['title']) + match[2], row)
            continue
        slug = Path(urlsplit(href[1]).path).stem
        row = _refresh_thumbnail(row, config['articles'].get(slug, {}))
        level = config['reading_levels'].get(slug, '実践')
        row = re.sub(r'<span class="editorial-feed__level">[^<]*</span>', '', row)
        marker = '<div class="editorial-feed__meta">'
        updated.append(row.replace(marker, marker + f'<span class="editorial-feed__level">{escape(level)}</span>', 1))
    if not items or news_item is None:
        raise ValueError('Expected blog rows and a daily resource')
    listing = listing[:items[0][0]] + ''.join(updated) + news_item + listing[items[-1][1]:]
    document = document[:start] + listing + document[finish:]
    style = ('<style id="editorial-reading-levels">'
             '.editorial-feed__level{display:inline-block;padding:2px 8px;border-radius:5px;'
             'background:#e6f4f1;color:#144943;font-size:13px;font-weight:700;line-height:1.5;white-space:nowrap}'
             '</style>')
    if 'id="editorial-reading-levels"' in document:
        return document
    return document.replace('</head>', style + '</head>', 1)
