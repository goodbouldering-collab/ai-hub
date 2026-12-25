"""Save editorial snapshots before committing. Public builds only read SQLite."""
import json
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlsplit

import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DB = Path("content/ai-news/history.sqlite3")


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def day(value):
    return date.fromisoformat(str(value)).isoformat()


def link(value):
    u = urlsplit(value)
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise ValueError("Expected public HTTPS source")
    return value


def migrate(db):
    if db.execute("PRAGMA user_version").fetchone()[0] == 0:
        db.executescript("""
            BEGIN;
            CREATE TABLE editions(day TEXT PRIMARY KEY, body TEXT NOT NULL);
            CREATE TABLE codex(day TEXT PRIMARY KEY, body TEXT NOT NULL);
            PRAGMA user_version=1;
            COMMIT;
        """)
    if db.execute("PRAGMA user_version").fetchone()[0] != 1:
        raise ValueError("Unsupported news archive version")


def news(edition, review=False):
    items = []
    for row in edition["items"]:
        item = dict(title=row["title"], url=link(row["url"]), source=row["source"],
                    published=day(row["published"]))
        if not review:
            item.update(summary=row["kid_summary"], example=row["japan_angle"])
        items.append(item)
    if not items or len({x["url"] for x in items}) != len(items):
        raise ValueError("Missing or duplicate AI news")
    result = dict(review=review, items=items)
    quiz = edition.get("quiz")
    if quiz and not review:
        result["question"] = quiz["question"]
        result["answer"] = quiz["answer"]
    return day(edition["date"]), result


def codex(raw):
    _, header, body = raw.split("---", 2)
    meta = yaml.safe_load(header)
    items = []
    for card in BeautifulSoup(body, "html.parser").select(".codex-feature-card"):
        title = re.sub(r"^\d+\.\s*", "", card.h2.get_text(" ", strip=True))
        items.append(dict(title=title, url=link(card.select_one(".update-card__source a")["href"]),
                          summary=card.select_one(".update-card__summary").get_text(" ", strip=True)))
    if not items:
        raise ValueError("No Codex entries")
    return day(meta["date_modified"]), items


def save(db, table, record):
    if table not in ("editions", "codex"):
        raise ValueError(table)
    stamp, data = record
    db.execute(f"""INSERT INTO {table}(day,body) VALUES(?,?)
        ON CONFLICT(day) DO UPDATE SET body=excluded.body WHERE body<>excluded.body""",
               (day(stamp), compact(data)))


def current(root):
    return codex((root / "content/ai-news/codex-update-log.md").read_text(encoding="utf8"))


def sync(root):
    latest = json.loads((root / "content/daily-ai-news.json").read_text(encoding="utf8"))
    with closing(sqlite3.connect(root / DB)) as db:
        migrate(db)
        with db:
            save(db, "editions", news(latest))
            save(db, "codex", current(root))
        print("Saved through", latest["date"], "editions:", db.execute("SELECT count(*) FROM editions").fetchone()[0])


def attach_history(root, output, results, edition):
    with closing(sqlite3.connect((root / DB).as_uri() + "?mode=ro", uri=True)) as db:
        issues = {k: json.loads(v) for k, v in db.execute("SELECT day,body FROM editions ORDER BY day DESC")}
        updates = {k: json.loads(v) for k, v in db.execute("SELECT day,body FROM codex ORDER BY day DESC")}
    stamp, latest = news(edition)
    changed, cards = current(root)
    if (next(iter(issues)) != stamp or issues[stamp] != latest or
            next(iter(updates)) != changed or updates[changed] != cards):
        raise ValueError("Archive out of date. Run python -m core.news_archive before commit")
    months, index = {}, []
    for when, row in issues.items():
        index.append(dict(date=when, count=len(row["items"]), review=row["review"],
                          headline=row.get("question", row["items"][0]["title"])))
        month = months.setdefault(when[:7], {"news": {}, "codex": {}})
        month["news"][when] = row
        # A Codex change can fall on a day without a news issue.
        last = next((d for d in updates if d <= when), None)
        if last:
            month["codex"][last] = updates[last]
    folder = output / "ai-news" / "history"
    folder.mkdir(parents=True, exist_ok=True)
    for key, data in months.items():
        (folder / (key + ".json")).write_text(compact(data), encoding="utf8", newline="\n")
    start = date.fromisoformat(stamp) - timedelta(days=29)
    weeks = []
    for offset in range(0, 30, 7):
        end = date.fromisoformat(stamp) - timedelta(days=offset)
        first = max(start, end - timedelta(days=6))
        def pick(records):
            return next((dict(date=k, title=v[0]["title"]) for k, v in records
                         if first.isoformat() <= k <= end.isoformat()), None)
        weeks.append(dict(start=first.isoformat(), end=end.isoformat(),
                          ai=pick((d, r["items"]) for d, r in issues.items()), codex=pick(updates.items())))
    templates = root / "site/templates/ai-news"
    css = (templates / "history.css").read_text(encoding="utf8")
    js = (templates / "history.js").read_text(encoding="utf8")
    for name in ("index.html", "blog/index.html", "ai-news/index.html"):
        # The published shell may include the previous calendar and its initializer.
        results[name] = re.sub(r'<style id="news-history-css">.*?</style>', '', results[name], flags=re.S)
        results[name] = re.sub(
            r'<script id="news-calendar" type="application/json">.*?</script>\s*'
            r'<script(?: id="news-history-js")?>(?:(?!</script>).)*?news-calendar(?:(?!</script>).)*?</script>',
            '', results[name], flags=re.S)
        data = compact(dict(issues=index, weeks=weeks if name == "ai-news/index.html" else []))
        script = '<script id="news-calendar" type="application/json">' + data.replace("<", "\\u003c") + '</script>'
        results[name] = results[name].replace("</head>", f"<style id=\"news-history-css\">{css}</style></head>").replace(
            "</body>", script + '<script id="news-history-js">' + js + "</script></body>")


if __name__ == "__main__":
    sync(ROOT)
