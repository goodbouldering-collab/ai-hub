---
title: ChatGPT活用法｜基礎からプロレベルへ
date: '2026-12-14'
status: published
authorship_note: ※内容は運営者が考え、AIで整えています。
role: ブログ / 受講資料
gen_by: 由井辰美 / AI相談
summary: 音声入力から、Chat・Work・CodexとChrome・PCアプリの使い分けまで。プロジェクトの共有、プラグイン、左メニューを図と表で学べる受講資料です。
image: /img/editorial-guide-hero.webp
hero_image: true
image_alt: マイクで話した内容をパソコンで整理し、準備表を作るイラスト
---

<style>#chatgpt-guide{--line:#cadbd5;--green:#006056;--tint:#e8f4ef;overflow-wrap:anywhere}#chatgpt-guide section{border-top:1px solid var(--line);padding:26px 0;scroll-margin-top:10px}#chatgpt-guide .grid{display:grid;gap:9px;grid-template-columns:repeat(auto-fit,minmax(min(100%,195px),1fr))}#chatgpt-guide .grid>div,#chatgpt-guide blockquote,#chatgpt-guide .box,#chatgpt-guide details{margin:0;padding:12px 15px;background:white;border:1px solid var(--line);border-radius:10px}#chatgpt-guide blockquote{border-left:5px solid var(--green);margin-top:10px}#chatgpt-guide .box{background:var(--tint);margin:10px 0}#chatgpt-guide ul,#chatgpt-guide ol{padding-left:1.45em;margin:.55em 0}#chatgpt-guide li+li{margin-top:.25em}#chatgpt-guide table{border-collapse:collapse;width:100%;background:white}#chatgpt-guide th,#chatgpt-guide td{text-align:left;vertical-align:top;border:1px solid var(--line);padding:8px 10px}#chatgpt-guide thead th{background:var(--tint)}#chatgpt-guide details{margin-top:8px}#chatgpt-guide summary{cursor:pointer;font-weight:700}
#chatgpt-guide section{scroll-margin-top:90px}#chatgpt-guide h2{scroll-margin-top:90px}#chatgpt-guide table{table-layout:fixed;white-space:normal}#chatgpt-guide .sources{font-size:14px}#chatgpt-guide summary:focus-visible{outline:2px solid #006056}@media(max-width:500px){#chatgpt-guide :is(th,td){font-size:14px;padding:5px;white-space:normal}#chatgpt-guide .matrix th:first-child{width:20%}}</style>

<div id="chatgpt-guide">
<p>「パソコンのアプリで作った案内文、Chromeで続きを書けますか？」</p>
<p>クラウドに残した会話なら、同じアカウントと仕事場で開けます。PCのデスクトップに保存した原稿は、手元の引き出しに入ったままです。</p>
<div class="box"><strong>体験教室のお知らせを一つ作ってみましょう。</strong><br>初めてなら①から。迷ったら <a href="#menu">⑤ 左メニュー</a> ／ <a href="#six">⑧ 入口の早見表</a> ／ <a href="#sync">⑩ 共有範囲</a> へ。図は操作のイメージです。</div>
<section id="voice">
<h2>① マイクで話して、送る前に読む</h2>
<figure><img src="/img/editorial-guide-1.webp" width="1200" height="675" alt="音声を文字にして日時・金額・人名を確認する" loading="lazy" decoding="async"></figure>
<ol><li>入力欄の<strong>マイク</strong>を押し、こう話してみます。</li></ol>
<blockquote>土曜の教室、10時から。あ、受付が10時。開始は10時半。初めての人に送る短い案内にして。足りない情報は聞いて。</blockquote>
<ol start="2"><li>録音を終え、文字になった時刻と人名を確認して送信。</li><li>返事が「受付10時・開始10時半」なら成功。日付や会場を聞かれたら答えます。</li></ol>
<p>考えながら話すと、変換キーを押す間に忘れそうな事情まで伝えられます。言い直しや誤変換は送信後に前後の文から整理してもらえます。声で答えを聞きたいときは<strong>Voice（音声会話）</strong>を選びます。</p>
<details><summary>声なら何倍速い？</summary><p><a href="https://hci.stanford.edu/research/speech/index.html">スマホでの短文入力の研究</a>では英語で約3倍、中国語で約2.8倍。日本語のPC入力で10倍になるとは限りません。手入力と音声で、修正を含めて案内文が完成するまでの時間を比べてみましょう。</p></details>
<p class="sources"><a href="https://help.openai.com/en/articles/12168547-voice-dictation-faq">音声入力</a> ／ <a href="https://help.openai.com/en/articles/20001274-chatgpt-voice">音声会話</a></p>
</section>
<section id="matrix">
<h2>② Chat・Work・Codexのどれに頼む？</h2>
<figure><img src="/img/editorial-guide-2.webp" width="1200" height="675" alt="Chatで相談、Workで資料作り、Codexでコード修正" loading="lazy" decoding="async"></figure>
<div class="grid"><div><strong>Chat（相談席）</strong><br>初めての人が不安に思うことを三つ挙げて。</div><div><strong>Work（制作机）</strong><br>案内文と当日の準備表を作って。</div><div><strong>Codex（作業台）</strong><br>教室サイトのファイルを直して表示を確認して。</div></div>
<p>案内文だけならChatで完了です。ChatとWorkが一緒の画面なら、そのまま作りたいものを伝えます。</p>
<p class="sources"><a href="https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex">OpenAIの使い分けガイド</a></p>
</section>
<section id="projects">
<h2>③ 毎月使う資料はプロジェクトにまとめる</h2>
<figure><img src="/img/editorial-guide-3.webp" width="1200" height="675" alt="広報のプロジェクト全体と完成したページの共有範囲の違い" loading="lazy" decoding="async"></figure>
<p>プロジェクトは教室の<strong>資料棚</strong>。チャットは棚から資料を出して書く<strong>ノート</strong>です。</p>
<ol><li>左の<strong>Projects（プロジェクト）→ ＋</strong>から「体験教室」を作成。</li><li><strong>Sources（資料）</strong>に料金表を追加。</li><li><strong>… → プロジェクト設定</strong>で「日時と料金を冒頭に」と指示を登録。</li><li>棚の中からChatで「今月の案内」、Workで「準備表」を開始。</li></ol>
<p>2冊のノートで同じ料金表と指示を使えます。来月は同じ棚に新しいノートを作りましょう。</p>
<p class="sources"><a href="https://learn.chatgpt.com/docs/projects?surface=app">プロジェクトの操作</a></p>
</section>
<section id="plugins">
<h2>④ 外の資料が必要ならプラグインをつなぐ</h2>
<figure><img src="/img/editorial-guide-4.webp" width="1200" height="675" alt="プラグインの接続先と読み取り・変更・送信権限を確認" loading="lazy" decoding="async"></figure>
<p>プラグインは道具箱。作業手順を教える「スキル」や、外部サービスに接続する道具が入っています。</p>
<ol><li><strong>Plugins</strong>で使いたい道具を探し、対応画面と接続先を確認。</li><li>必要な権限だけ許可。新しいチャットで、対応していれば<strong>@</strong>から選択。</li><li>まずは「Driveで体験教室の料金表を探して。ファイル名だけ教えて」。</li></ol>
<div class="box">読む・変更する・送信する権限は別々です。接続先のアカウントも確認しましょう。Desktop onlyはPCアプリ専用です。</div>
<p class="sources"><a href="https://learn.chatgpt.com/docs/plugins">プラグインの利用条件</a></p>
</section>
<section id="menu">
<h2>⑤ 左メニューから昨日の作業に戻る</h2>
<figure><img src="/img/editorial-guide-5.webp" width="1200" height="675" alt="左メニューの新規チャット・検索・プロジェクトの使い分けを示す模式図" loading="lazy" decoding="async"></figure>
<ul><li><strong>新規チャット</strong>　別の相談を始める。</li><li><strong>Recents（最近）</strong>　昨日のChatやWorkを開く。</li><li><strong>検索</strong>　過去の会話を「受付」などの言葉で探す。</li><li><strong>Projects → 体験教室</strong>　Chatsで会話、Sourcesで料金表を開く。</li><li><strong>Codex</strong>　サイトを直した作業履歴はこちらで探す。</li></ul>
<p class="sources"><a href="https://help.openai.com/en/articles/10056348-finding-your-chats-projects-and-files-in-chatgpt">履歴やファイルの探し方</a></p>
</section>
<section id="ai-website">
<h2>⑥ サイトに載せる前にスマホで試す</h2>
<figure><img src="/img/editorial-guide-6.webp" width="1200" height="675" alt="サイト公開後に数字を見る担当と修正範囲、費用を確認" loading="lazy" decoding="async"></figure>
<ul><li>初めて来た人が受付時刻と料金を見つけられる？</li><li>予約ボタンの先で何が起きるか想像できる？</li><li>公開後、予約が少なかったら誰が調べて直す？</li></ul>
<p>私が制作会社に相談するときは、<a href="/blog/2026-12-14-ai-or-agency">公開後の改善と費用</a>まで聞いて決めます。</p>
</section>
<section id="practice">
<h2>⑦ 実習｜WorkからCodexへ原稿を渡す</h2>
<figure><img src="/img/editorial-guide-7.webp" width="1200" height="675" alt="教室のお知らせを声で伝え、告知文と準備表を作り、サイトを確認する練習" loading="lazy" decoding="async"></figure>
<ol><li>Workで「受付と開始を分けて、案内文と準備表を作って」。</li><li>内容を確かめ、案内文だけをコピー。</li><li>Codexで練習用のサイトフォルダを開き、次の依頼に案内文を貼り付けます。</li></ol>
<blockquote>体験教室の案内だけを更新して。変更前後の違いとスマホでの表示を見せて。公開はまだしないで。</blockquote>
<p>ChatGPTとCodexで同じ名前のプロジェクトを作っても、会話や原稿が自動で全部渡るわけではありません。</p>
</section>
<section id="six">
<h2>⑧ ChromeとPCアプリの6通りを見分ける</h2>
<figure><img src="/img/editorial-guide-8.webp" width="1200" height="675" alt="ChromeとPCアプリからChat、Work、Codexを使う6通りの早見表" loading="lazy" decoding="async"></figure>
<p>ChromeとPCアプリは同じ建物への入口です。使いたい机を選びましょう。</p>
<table class="matrix"><thead><tr><th scope="col">役割</th><th scope="col">Chrome</th><th scope="col">新しいPCアプリ</th></tr></thead><tbody>
<tr><th scope="row">Chat</th><td><a href="https://chatgpt.com/">ChatGPT</a>で新規相談</td><td>ChatGPT → Chatで相談</td></tr>
<tr><th scope="row">Work</th><td>ChatGPTでWorkを選び、資料作りを依頼</td><td>ChatGPT → Work。PCの資料を使うなら接続先も確認</td></tr>
<tr><th scope="row">Codex</th><td><a href="https://chatgpt.com/codex">Codex Cloud</a>で作業環境を選択</td><td>メニューのCodex → Work inで作業場所を選択</td></tr>
</tbody></table>
<p class="sources">プランや配布状況、旧版によって表示は変わります。<a href="https://help.openai.com/en/articles/20001276-moving-to-the-new-chatgpt-desktop-app">新しいPCアプリの操作</a></p>
</section>
<section id="place">
<h2>⑨ クラウドとこのPC｜どのファイルを直す？</h2>
<figure><img src="/img/editorial-guide-9.webp" width="1200" height="675" alt="このPCのフォルダとクラウドにある作業環境の違い" loading="lazy" decoding="async"></figure>
<p><strong>Work</strong>は機能名。Codexの<strong>Work in</strong>は「どこで作業する？」という質問です。</p>
<ul><li><strong>This computer</strong>　このPCの引き出し。ローカルプロジェクトに指定したフォルダの実物を扱います。</li><li><strong>Worktree</strong>　このPCでもう一つ作業用コピーを作って試す機能。Gitで管理する案件向け。</li><li><strong>Cloud</strong>　遠くにある作業部屋。利用できる環境を選び、必要ならGitHubの保管庫を接続します。手元の未送信の修正は届きません。</li></ul>
<details><summary>PCを閉じていい？</summary><p>クラウドだけで完結する作業は続けられます。Workから許可したPCの資料を使うなら、そのPCをオンラインに。ローカル実行でもAIへの指示などは通信されます。</p></details>
<p class="sources"><a href="https://learn.chatgpt.com/docs/environments/modes">作業場所</a> ／ <a href="https://learn.chatgpt.com/docs/environments/cloud-environments">クラウド環境</a></p>
</section>
<section id="sync">
<h2>⑩ 同期と共有｜誰に何が見える？</h2>
<figure><img src="/img/editorial-guide-10.webp" width="1200" height="675" alt="自分の端末での同期と他の人への資料共有を分けて考える" loading="lazy" decoding="async"></figure>
<p>アカウントは自分の名札。ワークスペースは個人用・会社用などの仕事場です。</p>
<ul><li><strong>自分のスマホで続ける</strong>　同じ名札と仕事場で、クラウドのWorkの会話を開く。これが同期です。</li><li><strong>仲間と準備する</strong>　プロジェクトの共有で、招待先と権限を確認。会話やファイルも仲間に見えます。</li><li><strong>受講者に案内だけ渡す</strong>　完成した1ページだけを共有。料金表や内部メモの入った棚ごと渡さずに済みます。</li></ul>
<div class="box"><strong>最後の練習</strong>　Chromeで昨日の案内文を見つけ、PCアプリで続きを開いてください。見つからなければ、名札 → 仕事場 → ChatGPTかCodexか → 保存場所の順に確かめましょう。</div>
<p class="sources"><a href="https://help.openai.com/en/articles/10169521-projects-in-chatgpt">プロジェクトの共有</a> ／ <a href="https://learn.chatgpt.com/docs/space">SpaceとPages</a></p>
</section>
</div>
