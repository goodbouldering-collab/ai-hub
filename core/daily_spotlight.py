"""The daily clue and its answer share a date and a source with the printed edition."""
from datetime import date
from html import escape
from pathlib import Path
import re

TEMPLATES = Path(__file__).resolve().parents[1] / "site/templates/ai-news"
SPOT = '<aside id="ai-news" class="daily-spotlight"'
OLD = r'<li\b[^>]*><a class="editorial-feed__row editorial-feed__news" href="/ai-news/">.*?</a></li>'


def daily_question(news):
    quiz = news.get("quiz") or {}
    items = news["items"]
    urls = [item["url"] for item in items]
    if quiz.get("date") != news["date"] or quiz.get("source") not in urls:
        # Never carry yesterday's question into today's issue.
        return items[0]["title"], items[0]["kid_summary"], 1
    question, answer = (quiz[k].strip() for k in ("question", "answer"))
    if not question or not answer:
        raise ValueError("Expected a complete daily question")
    return question, answer, urls.index(quiz["source"]) + 1


def decorate(document, name, news):
    question, answer, rank = daily_question(news)
    day = date.fromisoformat(news["date"])
    label = f'{day.month}/{day.day}（{"月火水木金土日"[day.weekday()]}）'
    topic = escape(question)
    css = (TEMPLATES / "spotlight.css").read_text(encoding="utf-8")
    style = f'<style id="daily-spotlight-style">{css}</style>'
    document = re.sub(r'<style id="daily-spotlight-style">.*?</style>', '', document, flags=re.S)
    if document.count('</head>') != 1:
        raise ValueError("Missing page head")
    document = document.replace('</head>', style + '</head>')
    if name == "ai-news/index.html":
        edition = news.get("note") or {}
        extra = ""
        if edition.get("date") == news["date"]:
            url = edition["url"]
            if not re.fullmatch(r'https://note\.com/climbingconsul/n/n[0-9a-f]{12}', url) or edition.get("price") != 100:
                raise ValueError("Unexpected daily note link or price")
            extra = f'<a class="morning-note" href="{url}">noteで実践編を読む（100円） ↗</a>'
        box = (
            f'<div class="morning-quiz" data-issue="{day}"><details>'
            '<summary><span>朝の1問</span>'
            f'<strong>{topic}</strong><b></b></summary>'
            f'<div class="morning-answer">{escape(answer)} '
            f'<a href="#news-{rank}">ニュース{rank}を読む ↓</a></div></details>{extra}</div>'
        )
        result, n = re.subn(r"<p class='daily-ai-news__lead'>.*?</p>", lambda _: box, document, flags=re.S)
        if n != 1:
            raise ValueError("Expected one daily introduction")
        return result

    previous = re.escape(SPOT) + r'.*?</aside>'
    rows = re.findall(OLD + "|" + previous, document, flags=re.S)
    if len(rows) != 1:
        raise ValueError("Expected a single news entry")
    image = re.search(r'<img\b[^>]+>', rows[0])[0]
    entry = (
        f'{SPOT} data-news-date="{day}" aria-label="毎朝のAIニュース"><a href="/ai-news/">'
        f'{image}<span class="morning-brand">AIニュース</span><time datetime="{day}">{label}</time>'
        f'<span class="morning-question"><em>朝の1問</em><strong>{topic}</strong></span>'
        f'<span class="morning-open">今日の{len(news["items"])}本 <b aria-hidden="true">→</b></span>'
        '</a></aside>'
    )
    marker = '<section id="blog"' if name == "index.html" else '<ol class="tr-grid '
    if document.count(marker) != 1:
        raise ValueError("Expected one blog list")
    return document.replace(rows[0], '').replace(marker, entry + marker)
