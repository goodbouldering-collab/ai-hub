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
<p>まず声で伝える。次に、<strong>何を頼むか・どこで動かすか・誰と共有するか</strong>を選ぶ。この順番で考えると、ChromeとPCアプリを行き来しても迷いにくくなります。</p>


<section id="voice">
<h2>音声入力は、考えがまとまる前から渡せる</h2>
<figure><img src="/img/editorial-guide-1.webp" width="1200" height="675" alt="音声を文字にして日時・金額・人名を確認する" loading="lazy" decoding="async"></figure>
<div class="grid" aria-label="入力方法の違い">
<div><h3>キーボード</h3>考える → 言葉を選ぶ → 指で入力・変換 → 直す</div>
<div><h3>音声入力</h3>話しながら考える → 文字起こし → 大事な箇所を確認 → 送信</div>
<div><h3>ChatGPTに整理を依頼</h3>文字起こしを読ませる → 意図・条件・不明点に分けてもらう</div>
</div>
<ul>
<li><strong>速くなる理由。</strong> 頭に浮かんだ順に話せるので、入力の手の動きや日本語変換で考えが途切れにくくなります。背景や例外も一緒に伝えると、短すぎる指示を後から説明し直す往復を減らせます。</li>
<li><strong>文字起こしと文脈の整理は2段階。</strong> 入力欄のマイクで話すと、送信前に直せるテキストになります。送った後、ChatGPTに前後の文脈から言い直しや明らかな誤変換を整理させます。名前・数字・日付・否定の意味は自分で確認します。</li>
<li><strong>音声会話は別の入口。</strong> Voiceは、話しながら答えを聞き、その場で質問を返すときに使います。指示文を読んでから送りたいときは文字起こしのマイクです。</li>
</ul>
<div class="box"><strong>約3倍と「10倍」の測り方</strong><p>スマホで短文を入力した研究では音声が英語で約3.0倍、中国語で約2.8倍でした。日本語のPC入力やAIの理解力に同じ倍率は当てはまりません。「10倍以上」は、入力・修正・聞き返しを含めて<strong>使える結果にたどり着くまで</strong>が、自分の作業で何倍になるかの仮説として試せます。</p></div>
<blockquote>今の話を「目的・背景・条件・欲しい成果物」に整理して。前後から明らかな誤変換は直し、名前・数字・日付で判断に迷う箇所は「要確認」に。まだ実行せず、依頼文だけ見せて。</blockquote>
<p class="sources"><a href="https://help.openai.com/en/articles/12168547-voice-dictation-faq">OpenAIの音声入力</a> ／ <a href="https://help.openai.com/en/articles/20001274-chatgpt-voice">音声会話</a> ／ <a href="https://hci.stanford.edu/research/speech/index.html">スタンフォード大学の入力比較</a></p>
</section>

<section id="matrix">
<h2>仕事を選んでから、ChromeかPCアプリかを選ぶ</h2>
<figure><img src="/img/editorial-guide-2.webp" width="1200" height="675" alt="Chatで相談、Workで資料作り、Codexでコード修正" loading="lazy" decoding="async"></figure>
<div class="grid" aria-label="3つの役割を身近な場所に例える">
<div><h3>Chatは相談席</h3>考えを整理する、聞く、短い案をつくる。</div>
<div><h3>Workは制作机</h3>調べて、整理して、資料や表など使える形まで仕上げる。</div>
<div><h3>Codexは工具のある作業台</h3>ファイルを編集し、コマンドを動かし、何が変わったかを確認する。</div>
</div>
<table class="matrix" aria-label="ChromeとPCアプリでの6通りの使い分け">
<thead><tr><th scope="col">入口</th><th scope="col">ChatGPTのChat</th><th scope="col">Work</th><th scope="col">Codex</th></tr></thead>
<tbody>
<tr><th scope="row">Chrome</th><td>質問や下書き。チャットや添付資料をクラウドで扱う。</td><td>資料や表を作る。Cloudで動き、添付や接続先を使う。</td><td>Codex Cloud。用意したクラウド環境で作業する。必要に応じてリポジトリを接続する。</td></tr>
<tr><th scope="row">PCアプリ</th><td>メニューでChatGPT → Chat。同じアカウントとワークスペースの対応する履歴を使う。</td><td>ChatGPT → Work。Cloudを選べるほか、利用可能な環境ではPCのファイルやアプリも扱える。</td><td>メニューでCodex。Local、Worktree、Cloudを選ぶ。実行場所と編集先を先に確認する。</td></tr>
</tbody>
</table>
<ul>
<li><strong>Local</strong>はPCにある作業フォルダを直接使う。</li>
<li><strong>Worktree</strong>は同じGitリポジトリに別の作業コピーを用意する。元の作業を続けながら並行して試せる。</li>
<li><strong>Cloud</strong>は遠隔の作業環境。PCを閉じても処理を続けられ、手元の未保存・未共有のファイルは自動で入らない。</li>
</ul>
<p class="sources"><a href="https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex">WorkとCodexの公式比較</a> ／ <a href="https://learn.chatgpt.com/docs/environments/modes">Codexの実行場所</a> ／ <a href="https://learn.chatgpt.com/docs/environments/cloud-environments">Codex Cloudの操作</a></p>
</section>

<section id="projects">
<h2>テーマが続くならプロジェクト。人と共有するなら共有先を選ぶ</h2>
<figure><img src="/img/editorial-guide-3.webp" width="1200" height="675" alt="広報のプロジェクト全体と完成したページの共有範囲の違い" loading="lazy" decoding="async"></figure>
<div class="grid" aria-label="資料と作業の置き場所">
<div><h3>ChatGPTプロジェクト</h3>案件ごとの資料棚。同じプロジェクトのChatとWorkで、共通のファイル・指示を使う。</div>
<div><h3>Codexのローカルプロジェクト</h3>PCの作業フォルダ。コード、設定、原稿の実ファイルを扱い、Codex側に履歴が並ぶ。</div>
<div><h3>Space・Pages</h3>共同で編集する机。見せたい資料を置いて、相手を招待する。</div>
</div>
<ul>
<li><strong>プロジェクトを作る目安。</strong> 同じ資料・言葉遣い・判断基準を次回も使うなら作る。「店の広報」というプロジェクトに方針を置き、「1月のお知らせ」「2月のお知らせ」は別々のチャットにする。単発の言い換えなら新規チャットで始める。</li>
<li><strong>自分の別端末で続ける。</strong> Workのクラウドチャットは同じアカウントとワークスペースの対応する端末で続けられる。会話を同期してもPCのフォルダは丸ごと移らない。Work Cloudから許可したPCに接続できる設定では、そのPCをオンラインにしておく。ローカル実行でも、メッセージや作業文脈はクラウドに保存される場合がある。</li>
<li><strong>人と共同で作る。</strong> 会話と資料を一緒に使いたいなら共有プロジェクトとメンバー権限を確認。完成した手順書だけを渡したいならSpaceのPageを共有する。元のDriveファイルは元サービスの権限を確認する。</li>
<li><strong>WorkからCodexへ渡す。</strong> 例として、Workで作ったサイト改修の要件を、Codexが読めるファイルやリンクで渡す。変更したコードを別端末やチームと共有するなら、GitHubなど合意した保存先に反映する。同じ名前のプロジェクトを作るだけでは、会話やファイルは移らない。</li>
</ul>
<details><summary>PCのフォルダをプロジェクトに登録する</summary><p>PCアプリでローカルプロジェクトを作成または選択 → プロジェクトのメニュー → Edit project → Add folder。複数追加したら、作業の起点になるフォルダを Make primary で指定する。取り込みたいファイルだけを含むフォルダを選ぶ。</p></details>
<details><summary>何がどこに残るかを確認する</summary><p><strong>会話と添付</strong>は対象チャット・プロジェクト、<strong>成果物</strong>は保存したPage・Drive・PC、<strong>コード</strong>は作業フォルダやコミット先、<strong>外部サービスの原本</strong>は接続先に残る。アクセスできる人を確かめる場所も、それぞれの保存先です。</p></details>
<p class="sources"><a href="https://learn.chatgpt.com/docs/projects?surface=app">プロジェクトとチャット</a> ／ <a href="https://help.openai.com/en/articles/10169521-projects-in-chatgpt">共有プロジェクト</a> ／ <a href="https://learn.chatgpt.com/docs/space">SpaceとPages</a></p>
</section>

<section id="plugins">
<h2>プラグインは仕事に持ち込む道具</h2>
<figure><img src="/img/editorial-guide-4.webp" width="1200" height="675" alt="プラグインの接続先と読み取り・変更・送信権限を確認" loading="lazy" decoding="async"></figure>
<div class="box"><strong>つなぐ先 → 読める範囲 → 実行できること</strong><p>例としてGoogle Driveをつなぎ、対象フォルダの資料を探し、Workで一覧表を作る。共有する前に、資料の範囲と転記した情報を確認する。</p></div>
<ul>
<li><strong>プラグイン</strong>は道具セット。中には作業手順を教える「スキル」と、外部サービスを読み書きする接続機能が入ることがある。</li>
<li><strong>プロジェクト</strong>には、この案件で繰り返し使う資料や指示を置く。プラグインの利用可否は、選んだ画面、プラン、ワークスペース設定、接続先アカウントと権限で決まる。</li>
<li><strong>使う順番。</strong> Pluginsで対応するものを探す → 必要なら接続 → 新しいチャットで対象を指定（対応時は <code>@</code> で呼び出す）→ 読み取りで試す → 送信や更新の前に内容と宛先を確認。</li>
<li>Chat・WorkのWeb／アプリと、PCアプリのCodexでは対応が異なることがある。Desktop onlyの表示や、今開いたチャットで実際に使えるツールを確認する。</li>
</ul>
<p class="sources"><a href="https://learn.chatgpt.com/docs/plugins">OpenAIのプラグインガイド</a></p>
</section>

<section id="menu">
<h2>左メニューは「始める・探す・戻る」で覚える</h2>
<figure><img src="/img/editorial-guide-5.webp" width="1200" height="675" alt="左メニューの新規チャット・検索・プロジェクトの使い分けを示す模式図" loading="lazy" decoding="async"></figure>
<table aria-label="よく使う左メニューと目的">
<thead><tr><th scope="col">探しているもの</th><th scope="col">開く場所と操作</th></tr></thead>
<tbody>
<tr><th scope="row">何を使うか切り替える</th><td>PCアプリの上部メニューでChatGPT／Codex。ChatGPT側でChat／Workを選ぶ。Chromeは新規チャットでWorkを選ぶかCodexを開く。</td></tr>
<tr><th scope="row">新しい用件を始める</th><td>新規チャット。共通資料が必要なら先にプロジェクトを開き、その中から始める。</td></tr>
<tr><th scope="row">前の相談に戻る</th><td>最近使った項目（Recents）または検索。WorkとChatはChatGPT側で、Codexで始めた作業はCodex側で探す。</td></tr>
<tr><th scope="row">案件の資料や指示を見る</th><td>Projects → 案件名。Chatsで会話、Sourcesで元資料、プロジェクト設定で共通指示を確認。</td></tr>
<tr><th scope="row">完成資料を開く</th><td>Space／Pages、Library、元のDriveやPCのフォルダなど、保存した先を開く。見失ったらまず作った会話を検索。</td></tr>
<tr><th scope="row">接続・権限を見直す</th><td>Pluginsで道具を探し、設定でアカウントやワークスペース、データ管理を確認。表示項目は環境により異なる。</td></tr>
</tbody>
</table>
<p class="sources"><a href="https://help.openai.com/en/articles/10056348-finding-your-chats-projects-and-files-in-chatgpt">チャット・プロジェクト・ファイルを探す</a> ／ <a href="https://learn.chatgpt.com/docs/use-chatgpt">画面別の操作</a></p>
</section>

<section id="ai-website">
<h2>現在のAIの立ち位置｜HP・LPはAIで作る？ 業者に頼む？</h2>
<figure><img src="/img/editorial-guide-6.webp" width="1200" height="675" alt="サイト公開後に数字を見る担当と修正範囲、費用を確認" loading="lazy" decoding="async"></figure>
<p>UI/UXやマーケティングの視点で見ると、AIが完成品として出したページにも、見せる順番や申し込みまでの流れなど、人の手で直したいところがまだ多くあります。</p>
<div class="grid" aria-label="HP・LPの作り方を選ぶ目安">
<div><h3>AIを使って自分で作る</h3>自分で課題を見つけて直せるなら、AIで試作しながら制作・運用するのは合理的です。</div>
<div><h3>業者に頼む</h3>提案を聞き、誰に何を伝えるか、公開後に何を測り、誰が改善するかまで納得できたら発注します。</div>
</div>
<p>どちらを選んでも、公開は改善の出発点です。たとえば、アクセスはあるのに予約が少なければ、スマートフォンで予約ボタンが見つかるか、押した先で迷わず申し込めるかを確かめます。直したら、予約への進み方がどう変わったかを見ます。</p>
<div class="box"><strong>選ぶ基準は、公開後に課題を見つけ、何を直すか判断できる体制があるか。</strong> 作る人を決めるときに、改善する人も決めておきます。</div>
</section>

<section id="practice">
<h2>同じ用件を、基礎から実務へ進める</h2>
<figure><img src="/img/editorial-guide-7.webp" width="1200" height="675" alt="教室のお知らせを声で伝え、告知文と準備表を作り、サイトを確認する練習" loading="lazy" decoding="async"></figure>
<ol>
<li><strong>基礎。</strong> Chatで「来週の店のお知らせを作りたい」と30秒話す。AIが整理した目的・日付・条件を読み返す。</li>
<li><strong>応用。</strong> 過去のお知らせと店の方針をプロジェクトに置き、Workで「告知文と当日の準備表」を作る。完成した資料の置き場所を決める。</li>
<li><strong>実務。</strong> サイトの元ファイルを変える必要があれば、要件をCodexに渡す。フォルダやクラウド環境を選び、変更箇所と確認結果を見る。共有や公開は相手・場所・内容を確認してから行う。</li>
</ol>
<details><summary>自分の作業で音声入力の効果を測る</summary><p>同程度の依頼を2件用意し、片方をタイピング、片方を音声で試す。開始から「内容を確認し、使える結果が出る」までの時間と、修正回数を記録する。次は順番を逆にして比べる。</p></details>
<details><summary>同じアカウントなのに、別の画面で見つからない</summary><p>アカウントとワークスペース → ChatGPT側かCodex側か → 会話か成果物か → ローカル・クラウド・共有先のどこに置いたか、の順に点検する。</p></details>
</section>
</div>
