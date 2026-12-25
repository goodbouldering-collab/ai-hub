"""Prepare original typeset covers, copy and a note manuscript. No network or posting."""
from datetime import date
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.daily_spotlight import daily_question

URL = "https://aisoudan.net/ai-news/"


def cover(path, day, question, font, square):
    from PIL import Image, ImageDraw, ImageFont
    w, h = (1080, 1350) if square else (1280, 670)
    paper, ink, yellow = "#fff9ea", "#103f3c", "#ffcb56"
    pic = Image.new("RGB", (w, h), paper)
    pen = ImageDraw.Draw(pic)
    def draw(x, y, value, pts, color=ink, anchor="lt"):
        pen.text((x, y), value, font=ImageFont.truetype(font, pts), fill=color, anchor=anchor)
    margin = 74 if square else 80
    pen.rounded_rectangle((margin, 64, margin+220, 126), radius=31, fill=ink)
    draw(margin+110, 93, "朝の１問", 32, paper, "mm")
    draw(margin+250, 78, "AIニュース", 38)
    draw(w-margin, 82, day.strftime("%Y.%m.%d"), 35, anchor="rt")
    pen.line((margin, 154, w-margin, 154), fill=ink, width=3)
    if not square:
        pen.ellipse((w-288,208,w-70,426),fill=yellow)
        draw(w-180,304,"?",162,anchor="mm")
    max_width = w-2*margin if square else w-2*margin-245
    start, end = (222, 848) if square else (191, 471)
    for size in range(90 if square else 68, 32, -2):
        face = ImageFont.truetype(font, size)
        lines = []
        for part in question.split("|"):
            line = ""
            for char in part:
                if pen.textlength(line+char, font=face) > max_width:
                    lines.append(line)
                    line = ""
                line += char
            lines.append(line)
        spacing = int(size*1.32)
        if len(lines)*spacing <= end-start and all(s and s[0] not in '。）、？！」' for s in lines):
            break
    else:
        raise ValueError("Shorten the cover or specify line breaks with |")
    y = (start + end - len(lines)*spacing)//2
    for line in lines:
        draw(margin,y,line,size)
        y += spacing
    horizon = h - 123
    radius = 260 if square else 80
    x = w-322 if square else w-180
    pen.pieslice((x-radius,horizon-radius,x+radius,horizon+radius),180,360,fill=yellow)
    pen.rectangle((0,horizon,w,h),fill=ink)
    draw(margin,h-78,"AI相談   /   彦根",33,paper)
    draw(w-margin,h-75,"aisoudan.net/ai-news/",30,paper,"rt")
    pic.save(path)


def prepare(news, out, font, headline=None):
    question, answer, rank = daily_question(news)
    if news.get('quiz', {}).get('source') != news['items'][rank-1]['url'] or news['quiz']['date'] != news['date']:
        raise ValueError("Write a new, sourced question before preparing this edition")
    day = date.fromisoformat(news["date"])
    head = f"{day.month}月{day.day}日｜朝のAIニュース"
    out = out / str(day)
    out.mkdir(parents=True, exist_ok=True)
    source = news["items"][rank-1]
    for square, file in ((True,"instagram.png"), (False,"note.png")):
        cover(out/file, day, headline or question, font, square)
    files = {
        "instagram.txt": f"{question}\n\n{answer}\n\n{head}\n今日の5本は「AI相談」のAIニュースで。\n{URL}\n\n#AIニュース #AI活用 #彦根",
        "x.txt": f"{question}\n朝の1問と、仕事に役立つAIニュース5本。\n{URL}",
        "threads.txt": f"{question}\n\n{answer}\nあなたの仕事なら、何を変えて試しますか？\n{URL}",
        "note-lead.md": f"# {question}｜{head}\n\n{answer}\n\n[発表元の資料（{source['source']}）]({source['url']})\n\n[今日のニュース5本はこちら]({URL})\n",
        "issue.json": json.dumps(dict(date=str(day), price=100, account="climbingconsul",
                                     source=source['url'], status="prepared"), ensure_ascii=False, indent=2)
    }
    for name, body in files.items():
        (out/name).write_text(body+"\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--font", default="C:/Windows/Fonts/meiryob.ttc")
    parser.add_argument("--headline", help="Optional shorter headline, | separates lines")
    args = parser.parse_args()
    prepare(json.loads((ROOT/"content/daily-ai-news.json").read_text(encoding="utf-8")),
            args.out, args.font, args.headline)
