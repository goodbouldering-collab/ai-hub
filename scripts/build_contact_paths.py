"""Maintain consultation paths on the verified public snapshot without reserializing articles."""
from html import escape
from pathlib import Path
import json
import re
import sys
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

import yaml
from bs4 import BeautifulSoup

ORIGIN = "https://aisoudan.net"
SOURCE = Path(__file__).resolve().parents[1] / "deployment/home-refresh"
PREVIOUS_DESCRIPTION = ("滋賀県彦根市とオンラインで、AIの使い方を個別に学べます。"
                    "ChatGPTの基本から集客、業務の効率化、AIを使うサイトの制作まで。"
                    "準備相談は20分無料、個別相談は120分8,800円です。")
HOME_DESCRIPTION = ("AIが初めての方へ。彦根とオンラインで、ChatGPTの開き方から、"
                    "自分の言葉で質問して答えを直すところまで、1対1で学べます。"
                    "無料相談は20分、個別相談は120分8,800円です。")
BLOG_DESCRIPTION = ("彦根のAI相談で扱う、仕事に役立つAIの実例と手順。"
                    "ChatGPTの使い方、Codexでの開発、集客や予約の工夫を紹介します。")
OLD_BLOG = "AIハブのブログ一覧。Codex、Claude Code、生成AI活用、AIコーディングの実践記録。"
OLD_HOME = ("AI相談は、彦根・滋賀の事業者のためのAI相談・業務改善・伴走支援です。"
            "AI個別相談とAIコーディング講習で、相談から実装・公開・運用まで一段ずつ進めます。")

# Only these generated blocks are replaced on subsequent daily builds.
# The older articles block contains nested note icons with their own closing markers.
BLOCK = re.compile(r'<!-- consultation:(?:more --><details class="consult-more">.*?</details>|[\w-]+ -->.*?)<!-- /consultation -->', re.S)
COURSES = {"packages", "individual-consultation", "voice-memo-course",
           "business-consultation", "contact", "ai-app-site", "seven-day-courses", "salon-status"}


def block(key, markup):
    return f"<!-- consultation:{key} -->{markup}<!-- /consultation -->"


def insert_before(html, marker, part):
    if html.count(marker) != 1:
        raise ValueError(f"Expected one {marker} for consultation guide")
    return html.replace(marker, part + marker)


def path_key(url):
    path = urlsplit(url).path.lstrip("/")
    if not path or path.endswith("/"):
        return path + "index.html"
    return path if Path(path).suffix else path + ".html"


def pages(root):
    for entry in ElementTree.parse(root / "sitemap.xml").iter():
        if entry.tag.rsplit("}", 1)[-1] != "loc":
            continue
        url = entry.text
        if not url.startswith(ORIGIN + "/") or ".." in url:
            raise ValueError("Unexpected sitemap entry")
        yield path_key(url), url


def menu(html):
    # The logo already links to the homepage. Reuse its duplicate navigation slot.
    html = re.sub(r"""(class=['"]word-ai['"]>)AIclimb</span>""", r"\1AI相談</span>", html)
    html = html.replace("AIclimb（AI相談）トップへ", "AI相談トップへ")
    html = html.replace("href='/#packages'>講習</a>", "href='/#packages'>講習・料金</a>")
    return re.sub(r"""href=(['"])/#top\1>(<span>)?ホーム(?=</)""",
                  r"href=\1/#packages\1>\2講習・料金", html)


def welcome_menu(html):
    # The existing mobile panel, logo, search and administrator sign-in keep
    # their handlers. Only group the public links, in the same order on each page.
    main = [("/#flow", "はじめての方へ"), ("/#packages", "講習・料金"),
            ("/#blog", "ブログ"), ("/#lectures", "受講資料"), ("/#faq", "よくある質問")]
    extra = [("/#speaker", "講師紹介"), ("/ai-app-site/", "AIアプリサイト"),
             ("/#all-works", "制作実績"), ("/#seven-day-courses", "AIオンラインサロン")]
    consult = ("/#contact", "無料相談")
    def link(item, mobile=False):
        path, title = item
        if mobile:
            return (f'<a href="{path}"><span>{title}</span>'
                    '<span class="mobile-link-arrow" aria-hidden="true">›</span></a>')
        return f'<a class="nav-link nav-essential" href="{path}">{title}</a>'
    desktop = (''.join(map(link, main)) +
               '<details class="learn-menu"><summary>その他</summary><div>' +
               ''.join(map(link, extra + [("/admin", "管理ページ")])) +
               '</div></details>' + link(consult))
    mobile = ''.join(link(item, True) for item in [main[0], consult, *main[1:], *extra])
    for kind, content in (("site-nav", desktop), ("mobile-public-links", mobile)):
        pattern = rf"""(<nav\b[^>]*class=['"]{kind}['"][^>]*>).*?(</nav>)"""
        html = re.sub(pattern, lambda m: m[1] + content + m[2], html, count=1, flags=re.S)
    if 'class="learn-menu"' in html:
        script = """<script>
(() => {
  const menu = document.querySelector('.learn-menu');
  if (!menu) return;
  document.addEventListener('click', e => {
    if (!menu.contains(e.target) || e.target.closest('a')) menu.open = false;
  });
  menu.addEventListener('keydown', e => {
    if (e.key === 'Escape') { menu.open = false; menu.querySelector('summary').focus(); }
  });
  menu.addEventListener('focusout', e => {
    if (e.relatedTarget && !menu.contains(e.relatedTarget)) menu.open = false;
  });
})();
</script>"""
        html = insert_before(html, "</body>", block("menu", script))
    return html


def first_steps():
    items = [
        ("/lectures/2026-04-ai-kangaekata.html", "自分で試したい", "1分でわかる質問のコツ",
         "M3 5q4-2 9 1 5-3 9-1v14q-4-2-9 1-5-3-9-1ZM12 6v14M6 9l3 .5M6 12l3 .5"),
        ("#flow", "受講を考えている", "当日の流れと持ち物",
         "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM7 3v4M17 3v4M3 10h18M9 15l2 2 4-4"),
        ("#faq", "予約の前に確認したい", "よくある質問",
         "M21 11a9 9 0 0 1-13 8l-5 2 1.5-5A9 9 0 1 1 21 11ZM9.6 8.5a2.5 2.5 0 1 1 4 2c-1 .6-1.6.9-1.6 2M12 15.6v.2"),
    ]
    return ''.join(f'<li><a href="{href}"><svg viewBox="0 0 24 24" aria-hidden="true">'
                   f'<path d="{icon}"/></svg><span><small>{hint}</small>{label}</span></a></li>'
                   for href, hint, label, icon in items)


def practice():
    # A self-contained example, never a simulated live model or a data entry form.
    return block("practice", """<dialog id="try-ai" aria-labelledby="try-title">
      <form method="dialog"><button type="submit" aria-label="練習を閉じる" autofocus>×</button></form>
      <p class="try-tag">1分でわかる質問のコツ</p>
      <h2 id="try-title">AIに、どう頼む？</h2>
      <p>伝えたいことは「明日は朝10時に駅前に集合」。誰に送るかを選んで、文の違いを見てみましょう。</p>
      <fieldset><legend>送る相手を選んでください</legend>
        <label><input type="radio" name="reader" value="friend" checked>友だち</label>
        <label><input type="radio" name="reader" value="client">お客様</label>
      </fieldset>
      <div class="try-result" aria-live="polite" aria-atomic="true">
        <p><b>AIへの頼み方</b><span>友だちに送る、短くて気軽な文にして。</span></p>
        <p><b>返事の例</b><span>明日の朝10時に駅前で会おうね！</span></p>
      </div>
      <p>最後に、時間と場所が変わっていないか確認します。</p>
      <small>練習用の例文です。AIへの送信はありません。</small>
      <a href="/lectures/2026-04-ai-kangaekata.html">次は15分の入門ワークへ　→</a>
    </dialog>
    <script>
    (() => {
      const dialog = document.getElementById('try-ai');
      const link = document.querySelector('.focus-trust li:first-child a');
      if (!link || !dialog.showModal) return;
      link.setAttribute('aria-haspopup', 'dialog');
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        dialog.showModal();
      });
      const [ask, answer] = dialog.querySelectorAll('.try-result span');
      const informal = [ask.textContent, answer.textContent];
      dialog.addEventListener('change', e => {
        [ask.textContent, answer.textContent] = e.target.value === 'client'
          ? ['お客様に送る、丁寧なご案内にして。', '明日は午前10時に駅前へお集まりください。どうぞよろしくお願いいたします。']
          : informal;
      });
    })();
    </script>""")


def update_reel_copy(html):
    """Keep the published photo and booking state while refreshing the course text."""
    course = json.loads((SOURCE.parents[1] / "config/reel-course.json").read_text(encoding="utf-8"))
    before, start, rest = html.partition("<!-- BEGIN:REEL_COURSE -->")
    card, end, after = rest.partition("<!-- END:REEL_COURSE -->")
    schema = re.search(r'<script id="reel-course-schema"[^>]*>(.*?)</script>', html)
    if not start or not end or not schema:
        raise ValueError("Missing video course or schema")
    data = json.loads(schema[1])
    old = f'<p>{escape(data["description"])}</p>'
    if card.count(old) != 1 or data["name"] != course["name"]:
        raise ValueError("Video course and schema differ")
    data["description"] = course["description"]
    card = card.replace(old, f'<p>{escape(data["description"])}</p>')
    for row in course["curriculum"]:
        heading = f'<strong>{escape(row["title"])}（{row["minutes"]}分）</strong><span>'
        pattern = re.escape(heading) + r"[^<]*</span>"
        card, count = re.subn(pattern, lambda _: heading + escape(row["detail"]) + "</span>", card)
        if count != 1:
            raise ValueError("Check video course schedule: " + row["title"])
    html = before + start + card + end + after
    return html.replace(schema[1], json.dumps(data, ensure_ascii=False).replace("<", r"\u003c"), 1)


def homepage(html):
    html = update_reel_copy(html)
    html = html.replace(OLD_HOME, HOME_DESCRIPTION).replace(PREVIOUS_DESCRIPTION, HOME_DESCRIPTION)
    html = re.sub(r"  // ---- 迷ったら60秒診断.*?(?=  /\* スクロールで要素を)", "", html, flags=re.S)
    guide = (SOURCE / "course-guide.mjs").read_text(encoding="utf-8")
    html = insert_before(html, "</body>", practice())
    html = insert_before(html, "</body>", block("guide", f'<script type="module">{guide}</script>'))
    html = html.replace("id='diagnose-title'>メニュー選択フロー", "id='diagnose-title'>あなたに合う講習・相談")
    html = html.replace("いまの仕事に合う入口を、3つの質問で整理します。", "3つの質問で、相談先と伝え方がわかります。")
    html = html.replace("「AI学習」の始め方がわかる", "3問で、相談先がわかる")
    html = html.replace("「URL入力だけ」3秒でわかる", "サイトのURLで調べる")
    html = html.replace("「AI使えてるレベル」がわかる", "10問で、次の課題がわかる")
    # Keep the business track record and primary action visible on every slide.
    free = re.search(r"<a class='focus-btn' href='(https://book[.]squareup[.]com/[^']+/services/AW5O5XSBHLEHYUBHLZUGFKYE)'", html)
    if not free:
        raise ValueError("Missing the existing 20 minute Square booking link")
    choices = f"""<div class="consult-start">
      <div class="consult-message">
        <p class="learn-place"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>滋賀・彦根とオンラインで、1対1のAI相談</p>
        <h1 class="learn-title">はじめての<span>AI</span>を、<br>あなたのペースで。</h1>
        <p class="consult-example">「何を聞けばいい？」からで大丈夫。<br>ChatGPTを開いて、最初のひと言を入力するところから、講師と一緒に練習できます。</p>
        <p class="consult-proof">彦根から経営者<strong>のべ<b>129</b>人</strong>の実績</p>
      </div>
      <div class="consult-booking">
        <div class="consult-choices">
          <a href="{escape(free[1])}" aria-describedby="consult-store">無料相談を予約する<span>20分・0円</span></a>
          <a href="#individual-consultation">個別相談の内容を見る<span>120分・8,800円</span></a>
        </div>
        <p id="consult-store">彦根のグッぼる、またはLINE通話で。<br>予約画面には「Notエステ彦根」と表示されます。</p>
      </div>
    </div>"""
    html = insert_before(html, '<div class="visual-intro">', block("choices", choices))
    html = html.replace('<span class="hero-opportunity-badge">普及率6%｜今が好機</span>', '')
    html = re.sub(r"""<h1 class=['"]focus-title['"]>.*?</h1>""",
                  '<h2 class="tour-example">予約の返信を、一緒に書いてみる。</h2>', html, count=1, flags=re.S)
    html = html.replace("あなたの経験をAIに落とし込む", "たとえば、予約を変更したいお客様へ。")
    html = html.replace("で、今日の疑問をその場で解決。", "で、次も使える返信文を作ります。")
    html = html.replace('<a href="#individual-consultation">AI個別相談</a>で、次も使える返信文', 'AI個別相談で、次も使える返信文')
    intro = ("<p class='focus-lead'>初めての方へ。気になるところからどうぞ。</p>"
             f"<ul class='focus-trust'>{first_steps()}</ul>")
    html = re.sub(r"<p class='focus-lead'>.*?</ul>", intro, html, count=1, flags=re.S)
    # Keep the guide handy without requiring a diagnostic before a first lesson.
    html = re.sub(r"""(<div class='focus-actions'>)(<div id="diagnosis-start".*?</div>)(?=<!-- diagnosis-popups:start -->)""",
                  r'\1<details class="learn-tools"><summary>講習やAIの使い方を診断する</summary>\2</details>',
                  html, count=1, flags=re.S)
    html = html.replace("講習から、仕事で使うまで", "はじめての個別相談の流れ")
    html = html.replace("持ち込む</h3><p>止まっている仕事や、繰り返している作業を題材にします。",
                        "やりたいことを話す</h3><p>「お店の予約に返信したい」など、普段の言葉で大丈夫です。")
    html = html.replace("一緒に動かす</h3><p>実際の仕事でAIエージェントを動かし、依頼、確認、修正までその場で実践します。",
                        "一緒に入力する</h3><p>「予約の日時を確認するメールを書いて」と頼んでみます。練習には架空の名前や日時を使います。")
    html = html.replace("手順に残す</h3><p>成果物と次回の進め方を保存し、自分の仕事へ戻します。受講後もLINEで質問できます。",
                        "自分の言葉に直す</h3><p>「もう少し短く」と頼み、日時や言葉づかいを確認。次も使えるひな形を保存します。受講後もLINEで質問できます。")
    html = html.replace("<h3>AI個別相談120分｜AI時代のなんでも相談</h3>",
                        "<h3>AI個別相談120分<wbr>｜AI時代のなんでも相談</h3>")
    html = html.replace("はじめての一歩から、仕事での応用まで。企業支援と事業運営の経験を持つ講師が、今知りたいAIの使い方と、その先の活用法を個別にお伝えします。",
                        "初めての方は、パソコンでChatGPTを開くところから。仕事で使う方は、返信やお知らせの下書きから。講師と1対1で試して、次も自分で使える手順を持ち帰ります。")
    html = re.sub(r"(<div class='focus-faq'>)(<details><summary>AIソロプレナー.*?</details>)(.*?)(?=<details><summary>AIオンラインサロン)",
                  r"\1\3\2", html, count=1, flags=re.S)
    html = html.replace("大丈夫です。専門用語ではなく、普段の仕事と困りごとから始めます。",
                        "はい。まだAIを使ったことがなくても大丈夫です。無料相談の20分では、やってみたいことを一緒に整理します。実際にパソコンで練習したい方には、120分の個別相談があります。")
    html = re.sub(r"""(<nav class='sticky-cta' id='sticky-cta').*?</nav>""",
                  r"""\1 aria-label="相談を選ぶ" aria-hidden="true" inert><a class="sticky-cta-btn sticky-cta-btn--consult" href="#contact"><span>無料相談</span><small>20分・0円</small></a><a class="sticky-cta-btn sticky-cta-btn--agent" href="#individual-consultation"><span>個別相談の内容</span><small>120分・8,800円</small></a></nav>""", html, count=1, flags=re.S)
    # Keep the Square links in the course cards as the only checkout destinations for this guide.
    notice = ('<p class="booking-note">予約はSquareで受け付けます。'
              '共通の予約画面には「Notエステ彦根」と表示されます。講座名と料金をご確認ください。</p>')
    html = insert_before(html, "<div class='course-menu-unified'", block("notice", notice))
    html = re.sub(r'(<article class="compact-course-card offer-card" data-editorial-course="20261011")>'
                  r'(?=[^<]*<img [^>]*チームでの打ち合わせ)', r'\1 id="business-consultation">', html)
    html = html.replace("AI録音講座を予約 →", "録音講座を予約（AI音声メモ講座） →")

    html = html.replace("Squareで制作相談を申し込む →", "制作の相談を予約する（20分無料） →")
    html = html.replace("似た課題を相談する</a>", "似た課題を相談する（20分無料）</a>")
    html = html.replace("AIコーディング講習 120分</span>", "AIコーディングの実践資料</span>")
    html = html.replace("順番に学ぶAIコーディング講習。", "順番に学べる資料です。")
    html = html.replace("<div class='pf-host'>aiclimb.aiclimb.workers.dev</div>", "<div class='pf-host'>aisoudan.net</div>")
    html = re.sub(r"(<div class='pf-host'>aisoudan.net</div>[^<]*<div class='pf-meta'><span[^>]*>[^<]+</span>"
                  r"<span class='pf-chip'>)Vercel</span>", r"\1Cloudflare</span>", html)
    html = html.replace("困っている仕事を聞かせてください。</h2>", "まずは20分、無料で相談</h2>")
    html = html.replace("AI相談で、今の仕事に合う題材と進め方を一緒に整理します。</p>",
                        "困っている仕事を一つお聞かせください。何から試すか、どの講習が合うかを一緒に整理します。</p>")
    details = ('<p class="consult-options">彦根のグッぼる、またはオンライン（LINE通話）を選べます。'
               '予約画面の店舗名は「Notエステ彦根」です。'
               '<br>日程が合わない方は<a href="mailto:goodbouldering@gmail.com">メールで問い合わせる</a></p>')
    html = insert_before(html, "</div><a class='focus-btn' href='https://book.squareup.com", block("contact", details))
    html = html.replace("AI無料準備相談20分を予約する</a>", "無料相談の空き日時を見る →</a>")
    # Avoid covering a course's own buttons with a different paid offer on small screens.
    html = html.replace("var show = y > 520;", """var courseList = document.getElementById('packages').getBoundingClientRect();
      var show = y > 520 && !(courseList.top < window.innerHeight && courseList.bottom > 0);""")
    html = html.replace("var show = y > 520 &&", "var show = document.getElementById('top').getBoundingClientRect().bottom < 0 &&")
    return html


def service_page(html):
    for old, new in {
        "AIアプリサイト制作を無料相談する": "制作を相談する（20分無料）",
        "この作業を無料相談する": "この作業を相談する（20分無料）",
        "無料相談の日程を見る": "無料相談の空き日時を見る（20分）",
        "無料相談で話してみる": "無料相談を予約する（20分）",
        "AIアプリサイトを無料相談する": "制作を相談する（20分無料）",
    }.items():
        html = html.replace(old + " <span", new + " <span")
    note = block("square", '<p><small>予約にはSquareを使います。店舗名は「Notエステ彦根」と表示されます。</small></p>')
    return re.sub(r"(<div class='app-site-actions'>.*?</div>)", lambda m: m.group(0) + note,
                  html, count=1, flags=re.S)


def fix_links(html):
    html = html.replace('href="/#ai-solopreneur"', 'href="/#individual-consultation"').replace(
        "AIソロプレナー講習の内容・料金を見る", "AI個別相談の内容・料金を見る")
    html = html.replace("href='/#courses'", "href='/#packages'").replace(
        "href='/portfolio.html'", "href='/#all-works'")
    html = re.sub(r'<a href="https://goodbouldering\.com/\?pid=188553378"[^>]*>AIエージェント講習を予約する</a>',
                  '<a href="/#individual-consultation">AI個別相談の内容・料金を見る</a>', html)
    html = re.sub(r'<a class="btn primary" href="https://book\.squareup\.com/[^"]+/S7GERYVDIPRV76DKXCC3WJWH"'
                  r'[^>]*>AIコーディング講習を予約する</a>',
                  '<a class="btn primary" href="/#contact">学び方を相談する（20分無料）</a>', html)
    html = re.sub(r'<li><a href="/slides/climbing-history-\d.html">[^<]+・ブラウザ版</a></li>\n?', '', html)
    html = re.sub(r'(/slides/climbing-history-[12])\.html', r'\1.pdf', html)
    html = html.replace("投影用HTML", "PDF").replace("AIコーディング講習 120分</div>", "AIコーディングの実践資料</div>")
    html = html.replace("AIコーディング講習を見る", "AIコーディングの資料を見る")
    html = html.replace("順番に学ぶAIコーディング講習。", "順番に学べる資料です。")
    html = html.replace("AI相談へ相談する</a>", "20分の無料相談へ</a>")
    return html.replace("最初はブラウザ版を画面で見て、配布や書き込みが必要なときだけPDFを使います。",
                        "スライドはPDFで開けます。画面での投影や、配布、書き込みにお使いください。")


def has_route(doc, url):
    main = doc.find("main") or doc.find(class_="content-wrap")
    if main is None:
        raise ValueError(f"No reading area in {url}")
    for link in main.select("a[href]"):
        target = urlsplit(urljoin(url, link["href"]))
        if target.netloc == "aisoudan.net" and path_key(target.geturl()) == "index.html" and target.fragment in COURSES:
            return True
        if target.netloc == "book.squareup.com":
            return True
    return False


def invitation(key):
    if "solopreneur-hongo" in key:
        prompt = "選手や個人で活動する方へ。応援してくれる人に、どんな発信を届けたいですか？"
        target, action = "individual-consultation", "AI個別相談の内容・料金を見る"
    elif "chatgpt-basic" in key:
        prompt = "自分のパソコンで、音声入力やプロジェクトの使い分けを試しませんか？"
        target, action = "individual-consultation", "AI個別相談の内容・料金を見る"
    elif any(word in key for word in ("rag-design", "business-system")):
        prompt = "社内の資料検索や、毎日の事務をAIで楽にしたい方へ。"
        target, action = "business-consultation", "事業向けの相談を見る（初回30分無料）"
    elif any(word in key for word in ("wordpress", "emdash", "site-publishing")):
        prompt = "今のサイトで、問い合わせや予約をもっと簡単にしたい方へ。"
        target, action = "ai-app-site", "サイト制作の内容・料金を見る"
    elif "lectures/index" in key or "ai-news/index" in key:
        prompt = "どこから学ぶか迷ったら、今の仕事で試したいことから選べます。"
        target, action = "packages", "講習・相談の内容と料金を見る"
    elif any(word in key for word in ("codex", "ai-agent", "ai-manager")):
        prompt = "自分の仕事を一つ持ち込んで、AIと一緒に試作品を作りませんか？"
        target, action = "individual-consultation", "AI個別相談の内容・料金を見る"
    else:
        prompt = "ご自身の仕事で試したいことを、講師と一緒に進められます。"
        target, action = "individual-consultation", "AI個別相談の内容・料金を見る"
    return block("next", '<aside class="consult-next" aria-label="相談と講習の案内">'
                 f'<p>{prompt}</p><a href="/#{target}">{action} →</a>'
                 '<a href="/#contact">まずは20分、無料で相談する →</a></aside>')


def archive(html, catalog):
    html = html.replace(OLD_BLOG, BLOG_DESCRIPTION).replace(
        "AIハブのブログです。講習・制作・AI活用の現場から、実際に使える視点を残していきます。",
        '実際の仕事でAIを試した記録と、手順をまとめました。'
        '<a class="consult-index" href="/#packages">講習と料金を見る →</a>')
    html = html.replace("AIハブ初のブログ。", "AI相談の最初の記事。")
    html = html.replace('content="ブログ"', 'content="AI相談のブログ｜仕事で試せるAIの使い方"')
    visible = {path_key(urljoin(ORIGIN + "/blog/", href)) for href in
               re.findall(r'<a [^>]*href=["\x27]([^"\x27]+)["\x27]', html)}
    older = [f'<li><a href="{escape(url)}">{escape(title)}</a></li>'
             for page, (url, title, _) in sorted(catalog.items(), reverse=True)
             if page.startswith("blog/20") and page not in visible]
    if older:
        more = ('<details class="consult-more"><summary>過去の記事も読む（' + str(len(older)) + '本）</summary>'
                '<p>掲載当時の内容です。講習の料金や日程は、<a href="/#packages">今の案内</a>をご覧ください。</p>'
                '<ul>' + "".join(older) + '</ul></details>')
        html = insert_before(html, "</div></div><footer>", block("more", more))
    return html



def paid_notes():
    data = json.loads((SOURCE.parents[1] / "config/paid_notes.json").read_text(encoding="utf-8"))
    notes = {}
    for slug, item in data.items():
        if not (re.fullmatch(r"\d{4}-\d\d-\d\d-[a-z0-9-]+", slug)
                and re.fullmatch(r"n[a-z0-9]{12}", item["note"])
                and type(item["yen"]) is int and item["yen"] > 0):
            raise ValueError(f"Check paid note details: {slug}")
        notes[f"blog/{slug}.html"] = item
    return notes


def heading_excerpt(content, item):
    # Older registrations use a heading in the original article as their cut point.
    blocks = content.find_all(recursive=False)
    stops = [i for i, el in enumerate(blocks)
             if (el.name in ("h2", "h3") and el.get_text(strip=True) == item["stopBefore"])
             or el.get("data-note-preview") == item["note"]]
    matches = [el for el in content.select("h2, h3") if el.get_text(strip=True) == item["stopBefore"]]
    if len(matches) > 1:
        raise ValueError("Ambiguous article boundary")
    if len(stops) != 1 or not any(el.name == "p" for el in blocks[:stops[0]]):
        raise ValueError(f"Check free excerpt for {item['note']}")
    return "\n".join(str(el) for el in blocks[:stops[0]])


def free_excerpt(content, item, header):
    # Rebuild from the approved free fragment, even if the baseline is itself a preview.
    preview = BeautifulSoup(item["preview"], "html.parser")
    if preview.select_one("h1, script, style, iframe, form, [hidden], [data-note-preview], .content-toc"):
        raise ValueError(f"Unexpected markup in free excerpt for {item['note']}")
    # The preview may position the free calculator, but cannot supply its code.
    slots = preview.select("[data-free-calculator]")
    if slots:
        source = SOURCE.parents[1] / "content/blog/2026-12-26-ai-coffee-green-tea.md"
        approved = BeautifulSoup(source.read_text(encoding="utf-8"), "html.parser").select("aside#drinkcalc")
        if (len(slots) != 1 or slots[0].contents or preview.select_one("#drinkcalc")
                or len(approved) != 1 or content.select("#drinkcalc") != approved):
            raise ValueError(f"Check the free calculator for {item['note']}")
        slots[0].replace_with(approved[0])
    # Old templates use different figure classes. The first image is the original cover.
    # Never import a surrounding caption, link or other text from the full article.
    hero = content.select_one("figure.article-hero img[src]" if content.select_one("[data-note-preview]")
                              else "img[src]")
    cover = ""
    if hero:
        for image in preview.select("img[src]"):
            if urljoin(ORIGIN, image["src"]) == urljoin(ORIGIN, hero["src"]):
                figure = image.find_parent("figure")
                image.decompose()
                if figure and not figure.find("img"):
                    figure.decompose()
        cover = f'<figure class="article-hero">{hero}</figure>\n'
    authorship = "※内容は運営者が考え、AIで整えています。"
    first = preview.find(string=lambda text: text and text.strip())
    if first and authorship in header and first.strip().startswith(authorship):
        parent = first.parent
        first.replace_with(first.strip().removeprefix(authorship).lstrip())
        if parent.name == "p" and not parent.get_text(strip=True) and not parent.find("img"):
            parent.decompose()
    if not preview.get_text(strip=True):
        raise ValueError(f"Empty free excerpt for {item['note']}")
    for link in preview.select('a[href^="#"]'):
        if not preview.find(id=link["href"][1:]):
            link.unwrap()
    # Keep a verified free video before its matching cover, after the author note.
    video = preview.select_one("[data-free-video]")
    if video:
        sources = [v.get("src") for v in video.select("video source")]
        if (len(preview.select("[data-free-video]")) != 1 or len(sources) != 1
                or sources != [v.get("src") for v in content.select("video source")]):
            raise ValueError(f"Check the free video for {item['note']}")
        cover = str(video.extract()) + "\n" + cover
        # Retain only the existing mobile playback handler, never code in note data.
        if video.select_one("video[data-fullscreen-on-play]"):
            from hashlib import sha256
            player = "8b5e47c719bce7946f39e61e05b05c0e9b5e93f120e2af8000994df23cc990fe"
            for script in content.find_all("script", recursive=False):
                if sha256(str(script).encode("utf-8")).hexdigest() == player:
                    cover += str(script) + "\n"
                    break
    return cover + str(preview).strip()


def note_preview(html, item):
    # Cut at build time. Never send the rest of the article, including its TOC.
    opening = re.search(r"""<div class=['"]content-wrap['"]>""", html)
    # The 2026-08-30 article puts the reading area directly before the footer.
    marker = "</main>" if "</main>" in html else "<footer>"
    if not opening or html.count(marker) != 1:
        raise ValueError("Unexpected article layout")
    end = html.rindex("</div>", opening.end(), html.index(marker))
    if html[end+6:html.index(marker)].strip():
        raise ValueError("Unexpected content after article")
    content = BeautifulSoup(html[opening.end():end], "html.parser")
    for toc in content.select(".content-toc"):
        toc.decompose()
    if "preview" in item:
        prefix = free_excerpt(content, item, html[:opening.start()])
    else:
        prefix = heading_excerpt(content, item)
    note = item["note"]
    # A question can introduce the next section. Don't repeat the article headline.
    heading = BeautifulSoup(html[:opening.start()], "html.parser").h1
    teaser = "" if heading and heading.get_text().strip() == item["title"] else (
        f'<strong>{escape(item["title"])}</strong>')
    panel = (f'<aside data-note-preview="{note}" aria-label="有料の続き">'
             f'{teaser}<p>{escape(item["description"])}</p>'
             f'<a href="{NOTE_PROFILE}/n/{note}"><span>続きはnoteで読む</span><span>（{item["yen"]:,}円）</span></a>'
             '</aside>')
    result = html[:opening.end()] + prefix + "\n" + panel + html[end:]
    # Keep the existing title, author and business metadata only when it has no article text.
    return re.sub(r"""<script\b[^>]*type=['"]application/ld\+json['"][^>]*>.*?</script>""",
                  lambda m: "" if re.search(r'"(?:articleBody|text|hasPart)"\s*:', m[0]) else m[0],
                  result, flags=re.I | re.S)


def note_labels(html, notes):
    html = re.sub(r'<strong data-note-label(?:="")?>[^<]*</strong> *', '', html)
    for key, item in notes.items():
        # Archive links may be relative, or rooted at /blog/.
        slug = re.escape(Path(key).stem)
        pattern = (r"""(<a\b[^>]*href=['"](?:\./|/blog/)?""" + slug
                   + r"""(?:\.html)?['"][^>]*>(?:(?!</a>).)*?class=['"]tr-sum editorial-feed__summary['"]>)""")
        label = f'<strong data-note-label>続きはnoteで（{item["yen"]:,}円）</strong> '
        # The archive also copies the old price into the start of the summary.
        pattern += r"(?:続きはnoteで（[0-9,]+円） *)*"
        html, count = re.subn(pattern, lambda m: m[1] + label, html, flags=re.S)
        if not count:
            # archive() regenerates older entries as plain links to their canonical URLs.
            older = f'<li><a href="{ORIGIN}/blog/{Path(key).stem}">'
            count = html.count(older)
            html = html.replace(older, older + label)
        if count != 1:
            raise ValueError(f"Expected one archive row for {key}")
    return html


NOTE_PROFILE = next(entry["url"] for entry in json.loads(
    (SOURCE.parents[1] / "config/official-social.json").read_text(encoding="utf-8")) if entry["name"] == "note")
NOTE_MARK = ('<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="18" height="18">'
             '<path fill="currentColor" d="M0 .279c4.623 0 10.953-.235 15.498-.117 6.099.156 8.39 2.813 '
             '8.468 9.374.077 3.71 0 14.335 0 14.335h-6.598c0-9.296.04-10.83 0-13.759-.078-2.578-'
             '.814-3.807-2.795-4.041-2.097-.235-7.975-.04-7.975-.04v17.84H0Z"/></svg>')


def note_icon(item=None, title_html=None, row=False):
    href = NOTE_PROFILE
    label = "noteのプロフィールを開く"
    anchor = ""
    if item:
        href += "/n/" + item["note"]
        # The preview panel's title can be a teaser unrelated to the headline.
        title = BeautifulSoup(title_html, "html.parser").get_text(strip=True) if title_html else ""
        label = f'{title or "この記事"}をnoteで読む（{item["yen"]:,}円）'
        if row:
            anchor = f' style="position-anchor:--{item["note"]}"'
    label = escape(label + "（新しいタブ）")
    return block("note-icon", f'<a data-note-icon href="{escape(href)}" target="_blank" rel="noopener noreferrer"'
                 f' aria-label="{label}" title="{label}"{anchor}>{NOTE_MARK}</a>')


def note_titles(html, key, notes):
    heading = (r'(<h2 id="editorial-feed-title">ブログ)(</h2>)' if key == "index.html"
               else r'(<h1\b[^>]*>.*?)(</h1>)')
    html, count = re.subn(heading, lambda m: m[1] + note_icon(notes.get(key), m[1]) + m[2], html, flags=re.S)
    if count != 1:
        raise ValueError(f"Expected one blog title on {key}")
    if key in notes:
        return html

    # Keep the existing whole-card link intact. Its sibling uses the space
    # reserved at the end of the title, so the two links never nest.
    def card(match):
        path = urlsplit(urljoin(f"{ORIGIN}/{key}", match[1])).path.lstrip("/")
        item = notes.get(path.removesuffix(".html") + ".html")
        if not item:
            return match[0]
        slot = block("note-slot", f'<span class="note-slot" aria-hidden="true" '
                     f'style="anchor-name:--{item["note"]}"></span>')
        title = r'(<div class="tr-title editorial-feed__title"[^>]*>.*?)(</div>)'
        titles = list(re.finditer(title, match[0], re.S))
        if len(titles) != 1:
            raise ValueError(f"Expected one card title for {path}")
        end = titles[0].end(1)
        row = match[0][:end] + slot + match[0][end:]
        return row + note_icon(item, titles[0][1], row=True)

    html = re.sub(r'<a class="editorial-feed__row tr-card" href="([^"]+)"[^>]*>.*?</a>', card, html, flags=re.S)
    if key == "blog/index.html":
        for path, item in notes.items():
            older = f'<li><a href="{ORIGIN}/blog/{Path(path).stem}">'
            if older in html:
                end = html.index("</a>", html.index(older)) + len("</a>")
                html = html[:end] + note_icon(item) + html[end:]
    return html


NOTE_TITLE_STYLE = """
body a[data-note-icon][href]{
  display:inline-flex!important;align-items:center;justify-content:center;vertical-align:middle;
  width:44px;height:44px;box-sizing:border-box;margin:0 0 0 10px;padding:0;
  border:1px solid #b7c9c8;border-radius:9px;background:#fff;color:#151b1b!important;
  line-height:1;box-shadow:0 1px 3px #14332c0d;text-decoration:none!important}
body a[data-note-icon][href]:hover,body a[data-note-icon][href]:focus-visible{
  border-color:#096b61;background:#edf8f5;outline:2px solid #096b61;outline-offset:2px}
body a[data-note-icon]::after{display:none!important}
body a[data-note-icon] svg{width:50%;height:50%}
.editorial-feed .editorial-feed__item:has(>a[data-note-icon]){
  display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;position:relative}
body .editorial-feed__item>a[data-note-icon][href]{width:44px;height:44px;border-radius:11px}
@supports (top:anchor(top)) and (anchor-name:--note){
  .editorial-feed .editorial-feed__item:has(>a[data-note-icon]){display:block}
  .editorial-feed .note-slot{display:inline-block;vertical-align:middle;width:44px;height:44px;margin-left:7px}
  body .editorial-feed__item>a[data-note-icon][href]{
    position:absolute;left:anchor(left);top:anchor(top);margin:0;z-index:2}
}
"""


NOTE_STYLE = """
/* Extend the paper tint to the reading area's edges. All text stays fully opaque. */
.content-wrap>aside[data-note-preview]{
  --note-gutter:clamp(20px,4vw,44px);
  margin:0 calc(-1 * var(--note-gutter));padding:clamp(22px,3.5vw,40px) var(--note-gutter) 22px;
  background:linear-gradient(180deg,transparent,#f3faf7 42%,#e2f3ed);
  border-radius:0 0 28px 28px;color:var(--reading-text,#294744);overflow-wrap:anywhere}
.content-wrap>aside[data-note-preview]:last-child{margin-bottom:-32px}
.content-wrap [data-note-preview]>strong{
  display:block;font-size:clamp(18px,1.45vw,21px);line-height:1.6;color:var(--reading-ink,#133b38);
  margin-bottom:.5em;text-wrap:balance}
.content-wrap [data-note-preview]>p{font-size:clamp(16px,1.25vw,18px);line-height:1.95;color:inherit;margin:0 0 .5em}
body .content-wrap aside[data-note-preview]>a[href]{
  display:inline-flex;flex-wrap:wrap;align-items:center;max-width:100%;min-height:44px;
  border:0;color:var(--reading-accent,#006b63)!important;text-decoration:none;font-weight:700;line-height:1.6}
.content-wrap [data-note-preview]>a>span:first-child{text-decoration:underline;text-underline-offset:.25em}
.content-wrap [data-note-preview]>a>span:last-child{color:#264c45;font-size:.94em;font-weight:600}
.content-wrap [data-note-preview]>a:hover>span:first-child{text-decoration-thickness:2px}
.content-wrap [data-note-preview]>a:focus-visible{outline:3px solid #123735!important;outline-offset:4px}
"""


def search_index(catalog, home):
    """Compile only the public sitemap and the actual course cards, never drafts."""
    records = []
    goal_groups = json.loads((SOURCE.parents[1] / "config/public-search-goals.json").read_text(encoding="utf-8"))
    goals = {"/blog/" + slug: goal for goal, slugs in goal_groups.items() for slug in slugs}
    if len(goals) != sum(map(len, goal_groups.values())):
        raise ValueError("Each article needs one primary search goal")

    def add(href, label, group, keywords):
        if not re.fullmatch(r"/[a-z0-9_/-]*(?:#[a-z0-9-]+)?", href) or href.startswith("//"):
            raise ValueError("Unexpected public search link")
        item = dict(href=href, label=label, group=group, keywords=keywords)
        if href in goals:
            item["goal"] = goals[href]
        elif group == "記事":
            item["goal"] = "その他の記事"
        if href == "/#individual-consultation":
            item["aliases"] = ["AIソロプレナー"]
        records.append(item)

    for anchor, label, group, hints in (
        ("packages", "講習・相談コースと料金", "講習・料金", "価格 費用 いくら 値段 プラン"),
        ("contact", "無料相談", "講習・料金", "初めて 予約 問い合わせ 20分"),
        ("flow", "初めての個別相談の流れ", "ご案内", "予約 初心者"),
        ("faq", "よくある質問", "ご案内", "FAQ"),
        ("all-works", "制作実績", "制作", "サイト 事例 ポートフォリオ"),
    ):
        if not home.find(id=anchor):
            raise ValueError("Missing public section " + anchor)
        add("/#" + anchor, label, group, hints)
    for card in home.select(".compact-course-card[id]"):
        title = card.select_one("h2,h3,h4").get_text(strip=True)
        text = card.get_text(" ", strip=True)[:210]
        if card["id"] == "individual-consultation":
            text += " ひとり起業 試作 事業の相談"
        add("/#" + card["id"], title, "講習・料金", "料金 価格 講座 レッスン " + text)
    for path, (url, title, summary) in sorted(catalog.items(), reverse=True):
        if path.startswith(("blog/", "ai-news/")):
            group = "記事"
        elif path.startswith("lectures/") or path == "programming-map.html":
            group = "資料"
        elif path.startswith(("ai-agent-readiness/", "seo-llmo-diagnosis/")):
            group = "診断"
        elif path.startswith("ai-"):
            group = "制作"
        elif path in {"index.html", "speaker.html"}:
            group = "ご案内"
        else:
            raise ValueError("Classify the new public page: " + path)
        add(url.removeprefix(ORIGIN), title.removesuffix("｜AI相談"), group, summary)
    if len(records) != len({item["href"] for item in records}):
        raise ValueError("Duplicate public search link")
    return records


def article_revisions(notes):
    """Refresh an already published page and its cards from its committed article."""
    revisions = {}
    for key, note in notes.items():
        if "previousTitle" not in note:
            continue
        source = SOURCE.parents[1] / "content" / Path(key).with_suffix(".md")
        metadata = yaml.safe_load(source.read_text(encoding="utf-8").split("---", 2)[1])
        changes = []
        for old, new in ((note["previousTitle"], metadata["title"]),
                         (note["previousSummary"], metadata["summary"])):
            if not old or not new or any(c in old + new for c in '<>&"\'\\\n'):
                raise ValueError(f"Check the article metadata for {key}")
            changes.append((old, new))
        revisions[key] = changes
    return revisions


def refresh_article(html, key, revisions):
    for article, changes in revisions.items():
        if key != article and key not in {"blog/index.html", "index.html"}:
            continue
        if key == article and not any(title in html for title in changes[0]):
            raise ValueError(f"Unexpected title on {article}")
        for old, new in changes:
            html = html.replace(old, new)
    return html


def build(root, published, *, daily_only=False):
    sys.path.insert(0, str(SOURCE.parents[1]))
    from core.article_discovery import discover

    targets = dict(pages(root))
    catalog = {}
    notes = paid_notes()
    revisions = article_revisions(notes)
    if notes.keys() - targets.keys():
        raise ValueError('Missing paid article in published sitemap')
    style = (SOURCE / "consultation.css").read_text(encoding="utf-8")
    welcome = (SOURCE / "welcome.css").read_text(encoding="utf-8")
    shared, landing = welcome.split("/* Welcome home */")
    common, content = style.split("/* Course guide */")
    home_css, reading_css = content.split("/* Reading pages */")
    # Index the approved public URLs only. Never discover local drafts from the filesystem.
    for key in [k for k in targets if k != "blog/index.html"] + ["blog/index.html"]:
        page = root / key
        original = page.read_text(encoding="utf-8")
        html = refresh_article(BLOCK.sub("", original), key, revisions)
        if key == "index.html":
            html = homepage(html)
        elif key == "blog/index.html":
            html = note_labels(archive(html, catalog), notes)
        elif "app-site-actions" in html and "AW5O5XSBHLEHYUBHLZUGFKYE" in html:
            html = service_page(html)
        elif key.startswith(("lectures/", "blog/")) or key == "programming-map.html":
            html = fix_links(html)
            if key.startswith("blog/2026-06-17-"):
                html = html.replace("content='AIハブ初のブログ。", "content='AI相談の最初の記事。")
                html = html.replace('content="AIハブ初のブログ。', 'content="AI相談の最初の記事。')
            if key == "programming-map.html":
                html = html.replace("AIコーディング講習｜Codex・Claude Code実践", "AIコーディングの資料｜Codex・Claude Code実践")
                html = html.replace("順番に学べる、彦根のAIコーディング講習。", "順番に学べる実践資料です。")
                html = html.replace("次に増やすとよい内容", "実習で用意するもの").replace(
                    "実際の受講者ワーク、修正前後のスクリーンショット、失敗例の差分、講師のレビュー例、Codexで作った教材の更新履歴を追加すると、受講資料としてさらに強くなります。",
                    "直したい画面と、どう変えたいかを書いたメモがあると始めやすくなります。お客さまの名前や連絡先は、架空の例に置き換えてください。")
        if key in notes:
            html = note_preview(html, notes[key])
        html = welcome_menu(menu(html))
        doc = BeautifulSoup(html, "html.parser")
        title = doc.select_one('meta[property="og:title"]')["content"]
        description = doc.select_one('meta[name="description"]')["content"]
        if key == "index.html":
            home = doc
        catalog[key] = (targets[key], title, description)
        if daily_only and re.fullmatch(r"ai-news/\d{4}-\d{2}-\d{2}/index\.html", key):
            continue
        if key.startswith(("blog/20", "lectures/", "ai-news/")):
            # The home/admin pair keeps its common title. Match existing article tabs.
            if key.startswith(("blog/", "lectures/")):
                html = html.replace("<title>AI相談</title>", f"<title>{escape(title)} | AI相談</title>")
            if not has_route(doc, targets[key]):
                marker = "</main>" if doc.main else "</div><footer>"
                html = insert_before(html, marker, invitation(key))
        scoped = common + (NOTE_STYLE if key in notes else "")
        if key in notes or key in {"index.html", "blog/index.html"}:
            html = note_titles(html, key, notes)
            scoped += NOTE_TITLE_STYLE
        if key == "index.html":
            scoped += home_css
        elif "<!-- consultation:next -->" in html or key == "blog/index.html":
            scoped += reading_css
        scoped += shared + (landing if key == "index.html" else "")
        html = insert_before(html, "</head>", block("style", f"<style>{scoped}</style>"))
        if original != html:
            page.write_text(html, encoding="utf-8", newline="\n")

    discover(root, published, ORIGIN, catalog, daily_only=daily_only)
    targets.update({key: item[0] for key, item in catalog.items()})
    search = Path("design-system/studio/focused-ux.js")
    template = (SOURCE.parents[1] / "site/static" / search).read_text(encoding="utf-8")
    marker = "/* public-index */ null"
    if template.count(marker) != 1:
        raise ValueError("Expected one public index marker")
    data = json.dumps(search_index(catalog, home), ensure_ascii=False, separators=(",", ":"))
    if not daily_only or home.select_one("[data-merged-consultation]"):
        (root / search).write_text(template.replace(marker, data), encoding="utf-8", newline="\n")

    short = root / "llms.txt"
    summary = short.read_text(encoding="utf-8").replace("https://aiclimb.aiclimb.workers.dev", ORIGIN)
    summary = summary.replace("[AIコーディング講習]", "[AIコーディングの実践資料]")
    summary = summary.replace("[今日のAIニュース5とCodex]", "[AIニュースとCodex新情報]")
    short.write_text(summary, encoding="utf-8", newline="\n")
    full = root / "llms-full.txt"
    introduction = full.read_text(encoding="utf-8").split("\n## ", 1)[0].rstrip()
    entries = [f"## {title}\n\n{url}\n\n{description}" for url, title, description in
               (catalog[key] for key in targets)]
    full.write_text(introduction + "\n\n" + "\n\n".join(entries) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("published", nargs="?", type=Path)
    parser.add_argument("--daily-only", action="store_true")
    args = parser.parse_args()
    if args.daily_only and args.published is None:
        parser.error("--daily-only requires the previous public directory")
    build(args.root, args.published or args.root, daily_only=args.daily_only)
