---
title: "今日のAIニュース4とCodex"
date: "2026-08-21"
date_modified: "2026-12-05"
content_series: codex-update-log
source_period: "November 17, 2026"
source_fingerprint: "89dcfc9ae686f22f2c714cae692c9a4b824cb8c3723cf868a087ad0087c773e6"
source_release_tag: "rust-v0.174.0"
image: "/img/blog-codex-update-log-hero-20260830.png"
image_alt: "巨大な水晶のAI脳を、10個の光るニュースホールドで登り、紙のヤギが見守る和紙の風景"
hero_image: false
show_toc: false
authorship_note: "※内容は運営者が考え、AIで整えています。"
summary: "AIニュース4件とCodexの新機能を、仕事で使う場面からわかりやすく読む常時更新ページです。"
audience: "AIを仕事、学び、制作に役立てたい人"
problem: "更新内容を読んでも、何が便利になり、どう使うのか分かりにくい"
action: "使えそうな機能を1つ試す"
---

<!-- CODEX_UPDATE_CURRENT:BEGIN -->
<!-- source-fingerprint: 89dcfc9ae686f22f2c714cae692c9a4b824cb8c3723cf868a087ad0087c773e6 -->
<section class="codex-update-guide" aria-labelledby="codex-update-guide-title">
<h2 id="codex-update-guide-title">Codex新機能と活用例</h2>
<p class="codex-update-guide__date">更新日：<time datetime="2026-12-05">2026年12月5日</time></p>
</section>


<section class="codex-feature-card update-card" data-update-kind="codex" data-update-index="1" aria-labelledby="codex-feature-1-title">
<header class="update-card__header">
<span class="update-card__rank" aria-hidden="true">1</span>
<div class="update-card__heading">
<p class="update-card__eyebrow">CODEX</p>
<h2 id="codex-feature-1-title" class="codex-feature-title"><span class="visually-hidden">1. </span>クラウドの会話をターミナルから開始・再開<span class="codex-feature-command"><code>codex --cloud</code></span><span class="codex-feature-command"><code>codex resume --cloud</code></span></h2>
</div></header>
<div class="update-card__body">
<p class="update-card__summary">クラウドの会話をターミナルから始めたり、再び開いたりできるようになりました。プロジェクトごとに選んだ環境も記憶します。たとえば、地域企業の案内ページをクラウドで直すなら、作業する環境を確認して会話を始め、続きは同じ会話を開いて依頼します。「codex --cloud」、「codex resume --cloud」がOpenAI公式情報に掲載されていることを確認できます。</p>
<p class="update-card__context">Codex CLI 0.174.0の更新です。利用するアカウントでのCloud接続や環境の利用可否は別に確認します。</p>
<p class="update-card__source"><a href="https://github.com/openai/codex/releases/tag/rust-v0.174.0" target="_blank" rel="noopener">公式情報</a></p>
</div></section>

<section class="codex-feature-card update-card" data-update-kind="codex" data-update-index="2" aria-labelledby="codex-feature-2-title">
<header class="update-card__header">
<span class="update-card__rank" aria-hidden="true">2</span>
<div class="update-card__heading">
<p class="update-card__eyebrow">CODEX</p>
<h2 id="codex-feature-2-title" class="codex-feature-title"><span class="visually-hidden">2. </span>変更した箇所を会話の横で確認<span class="codex-feature-command"><code>/diff</code></span></h2>
</div></header>
<div class="update-card__body">
<p class="update-card__summary">変更差分を会話の横で確認でき、ファイルへの参照を開くと引用された行の範囲全体が強調されるようになりました。たとえば、学校の教材ページを直すなら、依頼した文章と変更箇所を見比べ、意図していない修正がないか確かめます。「/diff」がOpenAI公式情報に掲載されていることを確認できます。</p>
<p class="update-card__context">Codex CLI 0.174.0のターミナル表示の更新です。差分を読めることと、変更内容が正しいことは別に確認します。</p>
<p class="update-card__source"><a href="https://github.com/openai/codex/releases/tag/rust-v0.174.0" target="_blank" rel="noopener">公式情報</a></p>
</div></section>

<section class="codex-feature-card update-card" data-update-kind="codex" data-update-index="3" aria-labelledby="codex-feature-3-title">
<header class="update-card__header">
<span class="update-card__rank" aria-hidden="true">3</span>
<div class="update-card__heading">
<p class="update-card__eyebrow">CODEX</p>
<h2 id="codex-feature-3-title" class="codex-feature-title"><span class="visually-hidden">3. </span>切断後の返信と下書きを復帰</h2>
</div></header>
<div class="update-card__body">
<p class="update-card__summary">クラウド接続が切れた後、長い会話でも未取得の返信を復帰させ、下書きを保つ処理が改善されました。待機中のメッセージは履歴の取得が追い付いてから送信します。たとえば、外出先で地域活動の案内を作っていて接続が切れたなら、戻った会話と下書きを確認し、同じ依頼を重ねて送る前に履歴を読み直します。この機能の提供内容がOpenAI公式情報に掲載されていることを確認できます。</p>
<p class="update-card__context">Codex CLI 0.174.0のCloud接続の修正です。通信障害が必ず解消することや、すべてのデータの復旧を保証するものではありません。</p>
<p class="update-card__source"><a href="https://github.com/openai/codex/releases/tag/rust-v0.174.0" target="_blank" rel="noopener">公式情報</a></p>
</div></section>

<section class="codex-feature-card update-card" data-update-kind="codex" data-update-index="4" aria-labelledby="codex-feature-4-title">
<header class="update-card__header">
<span class="update-card__rank" aria-hidden="true">4</span>
<div class="update-card__heading">
<p class="update-card__eyebrow">CODEX</p>
<h2 id="codex-feature-4-title" class="codex-feature-title"><span class="visually-hidden">4. </span>再開しても読み取り専用の制限を保持</h2>
</div></header>
<div class="update-card__body">
<p class="update-card__summary">読み取り専用の会話を繰り返し再開した際も制限を保つよう修正されました。同じフォルダーへ別の参照経路からアクセスする場合のファイル制限も改善されました。たとえば、福祉事業所の案内文を変更せず点検するなら、読み取り専用で内容を確認し、会話を再開した後も編集せずに指摘をまとめます。この機能の提供内容がOpenAI公式情報に掲載されていることを確認できます。</p>
<p class="update-card__context">Codex CLI 0.174.0の修正です。別経路のファイル制限はLinux・Windowsのsandboxについての発表です。すべての処理の安全性を保証するものではありません。</p>
<p class="update-card__source"><a href="https://github.com/openai/codex/releases/tag/rust-v0.174.0" target="_blank" rel="noopener">公式情報</a></p>
</div></section>

## 公式情報

- [ChatGPT & Codex公式変更履歴](https://learn.chatgpt.com/docs/changelog)
- [仕事を変える主な新機能](https://learn.chatgpt.com/docs/whats-new)
<!-- CODEX_UPDATE_CURRENT:END -->

## 過去のアップデート要約

<!-- CODEX_UPDATE_ARCHIVE:BEGIN -->
<!-- source-fingerprint: 305b16cb7b4a673617f207fcd0e7245c5ca0245a6f668c411d6fe87bdae9698b -->
### CLI 0.173.0：プレビュー・画像添付と実行前チェック

保存後のプレビュー更新、画像パス貼り付け時の添付保持、MCP接続の共有、対応する同期フックでチェック失敗時に実行を止める設定を紹介しました。

<!-- source-fingerprint: 7ef2dd223b3c63d3b3e60ad019719504ad9fc2f841c1bb22b2a68d9d8bcaa87b -->
### CLI 0.172.0：会話リンクと入力・選択の改善

保存した会話や子エージェントの会話をリンクから開く機能、対応コマンドの入力補完、長い回答選択肢のページ送りを紹介しました。

<!-- source-fingerprint: 864ce1f685f6e7f5f3c6ff8baf849659a881d69c7b04afecd3f3873b29ebd48b -->
### CLI 0.171.0：資料プレビューと入力の編集

会話の横で資料・画像・子エージェントの記録を確認する機能、入力の取り消し・やり直し、会話切り替え時の下書き保持を紹介しました。

<!-- source-fingerprint: be8383b60244cfabda2282cc1a7fc42e1f9e0d365d3a5e78ea3da757359ae163 -->
### CLI 0.170.0：保存・再接続・検索の修正

Windowsのファイル保存と権限保持、Cloud会話の再接続、ファイル検索の重複と抜粋表示の修正を紹介しました。

<!-- source-fingerprint: 94741f96baa7f50d30e2755c23f7dc1c8b47c8166b96c80a0cbdf23fac18d78d -->
### GPT-6.2 AstraとSol：仕事に合わせた使い分け

複雑な実装とテストに向くAstra、日々のコード作成や文章整理に向くSolの公式案内を紹介しました。

<!-- source-fingerprint: f0cf1664c99f58c4b6ea713557a3b4ec9963f7e4bb2d7e00e5ad509eb0e4f14b -->
### CLI 0.169.0：過去作業の検索と履歴整理

過去の作業を探す検索、履歴の折りたたみ、複数のサイドチャットの保存と再開を紹介しました。

<!-- source-fingerprint: 2b189ddababdb7e3b21e59bea1754a4fb1bb5def736b6d4fbf2c9ad1ec457fd8 -->
### CLI 0.167.2：Vertex AIへツール情報を差分送信

Google Cloud Vertex AIでのツール情報の差分送信が標準になった変更を紹介しました。

<!-- source-fingerprint: 1904472686fa0686c638cebc1e787a68aa5d4554fcccc4b1cf0d6b4d21024159 -->
### CLI 0.167.1：公開と変更一覧の案内

安定版0.167.1の公開を確認し、公式の変更一覧を確認する方法を紹介しました。

<!-- source-fingerprint: a4cfd11d721d0dd271c306a4466d28c1e8a1fc32a6eaa3a2a10ab521bc1d7447 -->
### CLI 0.167.0：未読結果と承認前の変更確認

未読結果の表示、承認待ちの差分確認、モデル提供元を切り替えた後の会話履歴の維持を紹介しました。

<!-- source-fingerprint: c4fee407d0502fde59804adf4db7e904b63344db69c3f39c83c930439efdfa6d -->
### CLI 0.166.0：会話履歴の選択と通信診断

会話履歴の検索・選択と通信診断が追加され、必要な説明の見直しや接続不良の原因確認がしやすくなりました。

<!-- source-fingerprint: 5246c138017be0a85d6f2bbab9f9a40cb891fa6f432808c2508deec658d858ea -->
### CLI 0.165.0：履歴の絞り込みと推論設定

作業履歴をリポジトリで絞り込めるようになり、対応モデルでは会話途中の推論設定変更も標準で有効になりました。

<!-- source-fingerprint: fbc60aff22b56f58423ea8387dd33b9018a4ece6afa577050c7b364238c8915f -->
### 2026年10月27日確認：写真の確認から画面操作へ

GPT-6.1 Terraの画像理解とコンピューター操作、商品写真とカタログを照合する利用例、提供対象プランを紹介しました。

<!-- source-fingerprint: e30d2cd8f8bcf8dcbf1bed2583037218a33b49d674cbe8d1ba461f72a13701b9 -->
### 2026年10月25日確認：依頼文の保存と設定の引き継ぎ

Codex CLI 0.164.0の依頼文保存、モデル・権限の直接指定、対応ターミナルでの画像表示、再開時の設定復元を紹介しました。

<!-- source-fingerprint: cebcf4fe9afd7f972630da69871a7989b47de4e2cb6dbe2b23b709518c7883e8 -->
### 2026年10月16日確認：設定検索と作業中の追加指示

CLI 0.163.0の設定検索、返答中の追加指示、キー操作の設定、Windowsの貼り付け修正を紹介しました。

<!-- source-fingerprint: 1b7838fead7502d54cdae13e02c5f89ae7065b1f33a1d86ccddd6b1af05e61ed -->
### 2026年10月10日確認：質問表示と起動の修正

CLI 0.162.1で、複数行の確認質問による画面クラッシュと、バックグラウンドサーバーとの設定差による起動失敗の修正を紹介しました。

<!-- source-fingerprint: c93ec4a5c3cb0f029e33c5e849767099d76fdb3bfc80e08041e1157f1299df45 -->
### 2026年10月9日確認：作業の分離とWindowsの改善

GPT-6.1 SolのUltrafast対応条件とCLI 0.162.0を確認。作業用フォルダの分離、会話のコピー、Windowsでのファイル操作と改行保持を紹介しました。

<!-- source-fingerprint: 2390a1cde67a342a0b38a2a520a9c0eaf148366a7c35f225a0e4f36881fab7e3 -->
### 2026年10月8日確認：音声機器と作業再開の改善

CLI 0.161.0を確認。音声機器の選択、再開時の最新履歴の引継ぎ、Windowsの起動と相対パス処理の修正を紹介しました。

<!-- source-fingerprint: 0b7454d97b53912cefa1fea64cfd08b04579911a7e88cf742f2b5c0614aa1ac5 -->
### 2026年10月6日確認：クラウド環境と端末をまたぐ作業

9月28日〜10月2日週次とCLI 0.160.1を確認。クラウド開発環境の再利用、端末間での作業継続、GPT-6.1 Sol、Windowsと遠隔MCP連携の修正を紹介しました。

<!-- source-fingerprint: 9c482524304f328fab53b0d8635ab029b9385dff0bafe6a989108073891ba61c -->
### 2026年10月2日確認：CLI 0.160.0の操作とWindows改善

Windowsの実行処理、古いタスクの追加表示、再接続後の未送信メッセージ再開について紹介しました。

<!-- source-fingerprint: 31431739c399f849bdc5599a31c4951a4a362a6e248f16cc2fe397a6e142bca6 -->
### 2026年10月1日確認：CLI 0.159.3の安全設定案内

ChatGPTでサインインした対象ローカルセッションで、アカウントの安全設定を促す任意の案内が加わったことを紹介しました。

<!-- source-fingerprint: 82f032f6297f12fb050e27859c5e5e4f5bdea3e98f475fe31194a43e515a85d7 -->
### 2026年9月30日確認：CLI 0.159.1の既定モデルカタログ更新

同梱カタログとAmazon BedrockのMantle・Runtimeカタログへ、GPT-6.1 Solを既定モデルとして追加した変更を紹介しました。

<!-- source-fingerprint: d70daea592c6106b3c58aa6556940316d73ac832f9703d4de28ce16b7612e55d -->
### 2026年9月29日確認：CLI 0.158.0の操作・画像・Windows改善

会話のコピーでMarkdown書式を保持する変更、透明な背景の画像生成・編集、Windowsのサンドボックス不具合修正を紹介しました。

<!-- source-fingerprint: d813b07d3ba890e13aff92fb5cede4a1c8b8d918f4e4b87799e48ea3b45272c3 -->
### 2026年9月27日確認：モデル選択とCLI 0.157.1

GPT-6 SolとLunaの選択を紹介しました。CLI 0.157.1は公式本文で変更の要点が未特定だったため、追加機能を推測せず案内しました。

<!-- source-fingerprint: 24702815cac32ad06270a5d41df1c9deb0538ceacaadd68632abdb9b13432b7e -->
### 2026年9月23日確認：SolとLunaのモデル選択

週次案内のGPT-6 SolとLuna、およびCLI 0.156.1のモデル選択と利用上限時の切替案内を紹介しました。

<!-- source-fingerprint: 9af1427bd9891c47f1a24793480e2beb4579e25eaf84b6f5da587710bc40bf7d -->
### 2026年9月19日確認：CLIの依頼拒否修正とモデル終了予告

CLI 0.155.1の推論要約表示に関する修正と、10月14日のGPT-5.5提供終了に備えた設定確認を紹介しました。OpenAI APIは終了予告の対象外です。

<!-- source-fingerprint: 1423ac06585e7ab3c3b0a404bd8d6f56cf172c2d282f02e5b2e00dac9ef10842 -->
### 2026年9月18日確認：CLIの音声対話・進捗表示・常駐サーバー更新

CLI 0.155.0の対応ビルド限定の実験的音声対話、進捗と完了時刻の表示、常駐サーバーの更新を紹介しました。推論の要約表示の初期設定は0.155.1で変更されています。

<!-- source-fingerprint: f9ebce706bf64ec346fd745c6aad39fb04ddf7332c28950f8f7e6c47838a6aa1 -->
### 2026年9月16日確認：GPT-5.5提供終了の予告

10月14日のChatGPT・ChatGPT Work・Codexでの提供終了に備え、保存設定と定期処理のモデル指定を確認する案内を紹介しました。OpenAI APIは対象外で、この時点のCLI安定版は0.154.0でした。

<!-- source-fingerprint: 8469d2c77ed3c8114e6196a2b58087d285f9acec38d850e1ec4c4be003f977c1 -->
### 2026年9月7〜11日：小さな相談窓とWindowsの画面共有

PetsやMiniの操作窓からの相談と、WindowsのAppshotsによる最前面アプリ画面の共有が案内されました。アプリ更新が必要で、利用可否は提供状況と組織設定によります。

<!-- source-fingerprint: feac9c19be20f1dab5e8a6109c437bdbf97f3eb5b000706324603ef6b717bd9e -->
### 2026年9月6日確認：Astraの活用とCLI 0.153.4

Astraによる調査・文書・表計算などの成果物づくりと、アカウントや組織での利用条件を整理しました。CLI 0.153.4のモデル一覧表示修正も紹介しました。

<!-- source-fingerprint: 560b6e910da6a867d526e0e1477012087225232d3120df1246de90bdbd56a748 -->
### 2026年8月24〜28日：作業をつなぎ、回答を持ち帰る

CLI 0.150.0では別の作業の参照・作成・メッセージ送信、コピー対象の選択、作業名やリンク表示が改善されました。

<!-- source-fingerprint: 2af26099642a03264bdf4e2653631421305573d4e92be0ff43d492c0b381d6b6 -->
### 2026年8月26日｜ブラウザ連携とイベント起動

複数ブラウザ、WebMCP、クラウドブラウザのログイン、Gmail・Slack・GitHubのイベントを合図にした作業開始が紹介されました。

<!-- source-fingerprint: b3cc9f4347cd95104d81f462b4aacfaf044a35d70d523e8df6b6814f0a993774 -->
### 2026年8月25日｜共有と作業管理

読み取り専用共有、複数作業の一覧、作業中の追加依頼、接続診断が加わり、共同確認とトラブル相談がしやすくなりました。

<!-- source-fingerprint: seed-cli-0.148.0 -->
### 2026年8月18日｜CLI 0.148.0

会話のMarkdown出力、作業の分岐、保管と復元に対応。長い作業を再利用しやすくなりました。

<!-- source-fingerprint: seed-cli-0.147.0 -->
### 2026年8月7日｜CLI 0.147.0

Agent Pluginsの導入、会話の整理、CursorやClaudeからの取り込みが使いやすくなりました。
<!-- CODEX_UPDATE_ARCHIVE:END -->
