"""Overlay the approved ArtCraft article on the verified public release."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import html
import importlib.util
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'site')]
from core.editorial_feed import _ElementSpans, _news_date, apply_blog_feed, apply_home_feed, public_posts

SLUG = '2026-12-01-artcraft-software-justice'
ORIGIN = 'https://aiclimb.aiclimb.workers.dev'
NOTE = '※内容は運営者が考え、AIで整えています。'
IMAGE_PREFIX = 'img/blog-artcraft-20261201-scene-'
IMAGE_NAMES = ('hero.webp', 'examples.webp', 'files.webp', 'cost.webp', 'freedom.webp')


def hashes(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file()}


def validate_image(path: Path) -> None:
    with Image.open(path) as image:
        if image.width <= image.height:
            raise ValueError(f'Article images must be landscape: {path.name}')
        image.verify()


def render_article(meta: dict, body: str, *, slug=SLUG, prefix=IMAGE_PREFIX, names=IMAGE_NAMES) -> str:
    spec = importlib.util.spec_from_file_location('artcraft_release_site', ROOT / 'site/build_site.py')
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    if builder.SITE_URL != ORIGIN:
        raise ValueError('Article canonical origin does not match the registered target')
    from core.studio_design import decorate_html
    rendered = builder._load_markdown().markdown(body, extensions=['extra', 'sane_lists', 'attr_list'])
    page = decorate_html(builder.render_content_page(
        str(meta['title']), meta, rendered,
        builder.render_top_nav(path_prefix='../', current_id='blog', include_run=False),
        page_path=f'blog/{slug}.html', kind='blog'))
    headings = re.findall(r'<h2\b[^>]*>.*?</h2>\s*(<figure\b)', page, flags=re.S)
    if len(headings) != len(names) - int(meta.get('hero_image', True)):
        raise ValueError('Each of the article H2s needs its following figure')
    if not re.search(r'</header>\s*<p>'+re.escape(NOTE)+r'</p>\s*<div class=[\x27"]content-wrap[\x27"]>', page):
        raise ValueError('The standard authorship paragraph must follow the title')
    if f'{ORIGIN}/blog/{slug}.html' not in page:
        raise ValueError('Missing article canonical URL')
    if any(f'/{prefix}{name}' not in page for name in names):
        raise ValueError('Missing article hero or explanatory image')
    return page


def build(public: Path, *, source_root: Path = ROOT, render=None, slug=SLUG, prefix=IMAGE_PREFIX, names=IMAGE_NAMES) -> dict:
    public = public.resolve()
    if not public.is_dir():
        raise ValueError('An existing verified public release is required')
    before = hashes(public)
    raw = (source_root / f'content/blog/{slug}.md').read_text(encoding='utf8')
    _, header, body = raw.split('---', 2)
    meta = yaml.safe_load(header)
    if meta.get('status') != 'published' or meta.get('authorship_note') != NOTE:
        raise ValueError('Only the approved published article with the standard note can be overlaid')
    published = date.fromisoformat(str(meta['date'])).isoformat()
    if meta.get('image') != f'/{prefix}{names[0]}':
        raise ValueError('Unexpected article hero path')
    # Validate every input before changing the generated directory.
    image_bytes = {}
    for name in names:
        path = source_root / 'site/static' / (prefix + name)
        validate_image(path)
        image_bytes[prefix + name] = path.read_bytes()
    page = render(meta, body) if render else render_article(meta, body, slug=slug, prefix=prefix, names=names)
    home = (public / 'index.html').read_bytes().decode('utf8')
    archive = (public / 'blog/index.html').read_bytes().decode('utf8')
    spans = _ElementSpans(home, element_id='ai-news').spans
    if len(spans) != 1:
        raise ValueError('Expected one published home news entry')
    news_date = _news_date(home[slice(*spans[0])])
    existing = [post for post in public_posts(archive) if post['href'] == f'/blog/{slug}.html']
    if len(existing) > 1:
        raise ValueError('Duplicate article cards')
    # Existing templates already containing the article remain valid on daily rebuilds.
    if not existing:
        spans = _ElementSpans(archive, 'tr-grid').spans
        if len(spans) != 1:
            raise ValueError('Expected one published archive list')
        start, _ = spans[0]
        position = archive.index('>', start) + 1
        card = (f'<a class="tr-card" href="./{slug}.html">'
                f'<img src="{meta["image"]}" alt="{html.escape(str(meta.get("image_alt") or meta["title"]), quote=True)}">'
                f'<div class="tr-title">{html.escape(str(meta["title"]))}</div>'
                f'<div class="tr-date"><time datetime="{published}">{published}</time></div>'
                f'<div class="tr-sum">{html.escape(str(meta["summary"]))}</div></a>')
        archive = archive[:position] + card + archive[position:]
    elif (existing[0]['title'] != str(meta['title']) or existing[0]['summary'] != str(meta['summary'])
          or existing[0]['date'] != published):
        raise ValueError('The approved archive metadata must match the article source')
    css = (source_root / 'site/templates/ai-news/editorial-feed.css').read_text(encoding='utf8') if (source_root / 'site/templates/ai-news/editorial-feed.css').is_file() else ''
    archive = apply_blog_feed(archive, news_date, css)
    home = apply_home_feed(home, public_posts(archive), css)
    sitemap = (public / 'sitemap.xml').read_bytes().decode('utf8')
    article_url = f'{ORIGIN}/blog/{slug}.html'
    tree = ET.fromstring(sitemap)
    locations = [element.text for element in tree.iter() if element.tag.rsplit('}', 1)[-1] == 'loc']
    if locations.count(article_url) > 1:
        raise ValueError('Duplicate article sitemap entries')
    if article_url not in locations:
        if sitemap.count('</urlset>') != 1:
            raise ValueError('Expected one public sitemap root')
        sitemap = sitemap.replace('</urlset>', f'  <url><loc>{article_url}</loc><lastmod>{published}</lastmod><priority>0.7</priority></url>\n</urlset>')
    ET.fromstring(sitemap)
    outputs = {'index.html': home.encode('utf8'), 'blog/index.html': archive.encode('utf8'),
               'sitemap.xml': sitemap.encode('utf8'), f'blog/{slug}.html': page.encode('utf8'), **image_bytes}
    for relative, value in outputs.items():
        target = public / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(value)
    after = hashes(public)
    allowed = set(outputs)
    changed = sorted(name for name in before if before[name] != after.get(name))
    added = sorted(after.keys() - before.keys())
    if any(name not in allowed for name in changed + added) or before.keys() - after.keys():
        raise ValueError('Article overlay changed unrelated published assets')
    return {'slug': slug, 'changed_assets': changed, 'added_assets': added,
            'preserved_assets': len(before) - len(changed), 'assets': after}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public', required=True, type=Path)
    parser.add_argument('--hongo', action='store_true')
    parser.add_argument('--chatgpt-guide', action='store_true')
    parser.add_argument('--ai-or-agency', action='store_true')
    parser.add_argument('--codex-cloudflare', action='store_true')
    parser.add_argument('--meta-muse', action='store_true')
    parser.add_argument('--solo-coffee', action='store_true')
    parser.add_argument('--login-oidc', action='store_true')
    args = parser.parse_args()
    if args.login_oidc:
        build(args.public, slug='2026-12-26-google-line-login-oidc', prefix='img/editorial-oidc-',
              names=('hero.webp', '1.webp', '2.webp'))
        sys.exit(0)
    if args.meta_muse:
        build(args.public, slug='2026-12-24-meta-muse', prefix='img/editorial-muse-',
              names=('hero.webp', '1.webp', '2.webp', '3.webp', '4.webp', '5.webp'))
        sys.exit(0)
    if args.solo_coffee:
        build(args.public, slug='2026-12-26-ai-coffee-green-tea', prefix='img/editorial-coffeetea-',
              names=('hero.webp', '1.webp', '2.webp', '3.webp', '4.webp', '5.webp'))
        sys.exit(0)
    posts = (
        (args.codex_cloudflare, 'codex-cloudflare', 'pro', 5, 'codex-cloudflare'),
        (args.ai_or_agency, 'ai-or-agency', 'agency', 6, 'ai-or-agency'),
        (args.chatgpt_guide, 'chatgpt-basic-to-pro', 'guide', 10, 'chatgpt-guide'),
        (args.hongo, 'ai-solopreneur-hongo', 'hongo', 3, 'ai-solopreneur'),
    )
    for selected, suffix, key, count, previous in posts:
        if not selected:
            continue
        slug = '2026-12-14-' + suffix
        prefix = f'img/editorial-{key}-'
        names = ('hero.webp', *(f'{i}.webp' for i in range(1, count + 1)))
        target = args.public / f'blog/{slug}.html'
        _, header, body = (ROOT / f'content/blog/{slug}.md').read_text(encoding='utf8').split('---', 2)
        meta = yaml.safe_load(header)
        if not target.exists():
            build(args.public, slug=slug, prefix=prefix, names=names)
        else:
            if meta['status'] != 'published' or meta['image'] != '/' + prefix + names[0]:
                raise ValueError(f'Invalid published article: {slug}')
            page = render_article(meta, body, slug=slug, prefix=prefix, names=names)
            target.write_bytes(page.encode('utf8'))
        thumb = 'hero.webp' if key == 'hongo' else 'thumb.webp'
        for name in set(names) | {thumb}:
            asset = prefix + name
            source = ROOT / 'site/static' / asset
            validate_image(source)
            (args.public / asset).write_bytes(source.read_bytes())
        for index in ('index.html', 'blog/index.html'):
            path = args.public / index
            markup = path.read_bytes().decode('utf8')
            old = f'/img/{previous}-1.png'
            alt = html.escape(meta['image_alt'], quote=True) if old in markup else ''
            if old in markup:
                markup = re.sub(re.escape(old) + '" alt="[^"]*"', f'/{prefix}{thumb}" alt="{alt}"', markup)
            markup = markup.replace(f'src="/{prefix}hero.webp"', f'src="/{prefix}{thumb}"')
            if key == 'hongo':
                markup = markup.replace(f'src="/{prefix}{thumb}" alt=', f'src="/{prefix}{thumb}" style="object-position:80% center" alt=')
            if index == 'blog/index.html' and markup.count(f'/{prefix}{thumb}') != 1:
                raise ValueError(f'Unexpected archive card count: {slug}')
            path.write_bytes(markup.encode('utf8'))
        sys.exit(0)
    report = build(args.public)
    print(json.dumps({key: value for key, value in report.items() if key != 'assets'}, ensure_ascii=False))

    if (ROOT / 'content/blog/2026-12-01-artcraft-service-exit.md').is_file():
        build(args.public, slug='2026-12-01-artcraft-service-exit', prefix='img/blog-artcraft-exit-', names=('hero.png', 'files.png', 'apps.png', 'check.png'))

    if (ROOT / 'content/blog/2026-12-06-ai-booking-inquiry-reply.md').is_file():
        build(args.public, slug='2026-12-06-ai-booking-inquiry-reply',
              prefix='img/blog-ai-reply-scene-', names=('hero.webp', 'sort.webp', 'memo.webp', 'check.webp'))

    if (ROOT / 'content/blog/2026-12-08-ai-agent-project-session.md').is_file():
        build(args.public, slug='2026-12-08-ai-agent-project-session',
              prefix='img/blog-ai-agent-project-', names=('hero.webp', 'plan.webp', 'session.webp', 'repeat.webp'))
