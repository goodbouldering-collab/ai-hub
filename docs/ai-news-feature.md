## ArtCraftの新着（2026-12-27）

毎朝の更新で [ArtCraftの新着](https://aisoudan.net/ai-news/#artcraft-news) を維持し、新情報を掲載する。候補追加と配信は既存の日次担当の範囲で行う。詳細は [ArtCraftの新着の運用](artcraft-news.md)。

毎回、公式一覧 https://getartcraft.com/apps 、公式News、Launcherおよび公式一覧と関連アプリのGitHub Releasesを content/ai-news/artcraft-releases.json の公式URL・版と照合する。ArtCraftのクリップ担当が保存した保留JSONがあれば併用し、未保存であっても公式情報から確認できた変更を追加する。新しいアプリや互換性、Windows対応、料金、ライセンス、主な機能や重要な修正を優先。発表、提供開始、開発版を区別し、追加した日ではなく発表・公開の日本時間の日付を使う。参照失敗時は既存データを維持し、古い版の再掲はしない。通常の日次配信の前に tests.test_artcraft_news を実行し、生成された欄と全公式リンクを確認する。

## 日付ごとの保存と横めくり（2026-12-26）

- その日の原稿とCodexを確定したら、候補ビルドの前に正本の作業ツリーで python -m core.news_archive を実行。content/ai-news/history.sqlite3 を原稿と同じPRに含める。日付ごとに保存し、当日の再実行は同じ行を更新。別の日や古い記録を削除しない。検証は tests.test_news_archive を含める。
- DB本体は非公開。ビルド時に読み取り専用で照合し、月別の ai-news/history/YYYY-MM.json と日付の一覧を生成する。最新号とDBに差があれば公開を停止。前月と今月の変更範囲、過去の日付のクリック、スワイプ、戻る操作、30日の動き、左右の余白をPCとスマホで確認する。
- 12/17以降の公開号はGitの当日の確定版。11/26〜12/16は調査記録から日ごとに重複を除いた1件の見出しと発表元を抜粋し、振り返りと表示。記録のない12/12は補完しない。Codexは各日時点で直近の掲載内容。30日の表は最新号を起点に7日ずつ、各列でその期間の最後の更新から1件を表示。
## 2026-12-26 毎朝のAIニュース

公開タイトルは「AIニュースとCodex新情報」。トップではSNSの直下、ブログ一覧では通常記事の直前に同じ小さな入口を置く。ブログの列には含めない。通常記事の入門・実践・応用は config/editorial-feed.json の reading_levels で管理する。公開中のニュース5件と公式差分に基づくCodex更新を継続する。

- ニュース5件とCodexの各機能に別々の挿絵を付ける。content/ai-news/art.json で news は発表元のURL、codex は番号を除く見出しに対応する。更新した話題には新しい横長の和紙風イラストを用意し、art/ に日付と主題を含む一意のファイル名で置く。832×468 WebP。alt と対応を確認し、同じ話題だけ画像を継続する。順位による使い回しはしない。
- 公開差分は画像とタイトル・件数を載せるテキストも照合する。画像は通常の静的アセット。毎朝の検証は tests.test_edition_art も実行する。
- content/daily-ai-news.json の quiz は毎回 date（本紙と同日）、source（当日の記事URL）、question（短い問い）、answer（一次情報で確認した答え）を更新する。欠落・日付や出典の不一致時は当日の先頭記事に戻し、古いクイズを出さない。Codex更新のみの日は前号を再投稿しない。
- scripts/daily_news_edition.py --out <事業内の非公開出力先> で日付別に表紙と発信用原稿を作り、見切れがあれば --headline で文節ごとに | を挟む。画像は自作の組版。原稿の事実とリンクを確かめる。プログラムから直接送信しない。
- 通常の有料ブログと分け、当日号の解説はnoteの単品100円のみ。月額なし。無料のニュースと答えを先に渡し、有料部分にはその日の事例を仕事に置き換えた手順・記入例・失敗時の確認・再利用できる書式を日替わりで新たに書く。原稿と境界の記録は公開ディレクトリやGitに入れない。note-lead.md は導入案だけ。全文として投稿しない。
- 公開した号だけ note に date・確認済みの当日URL（climbingconsul）・price 100 を指定する。公開上限や未確認の場合はリンクを置かず本紙を更新し、古い下書きを翌日に重複投稿しない。SNSは本人の指定と当該アカウントを確認し、原稿・公開を別々に記録する。

# AIニュースとCodexの独立ページ

## 2026-09-27 日次の基準更新

直前正常公開版は登録元 `.restored-contextual-release-20260926/public`（SHA689ffabf、version8b85400f）。515資産と本番を照合し、最新の写真・料金・診断文をシェルへ継承。compact CSSの位置を保つ修正後、更新前再生成は全資産バイト一致。詳細は `daily-news-20260927-run.md`。次回は `.daily-news-release-20260927/production-summary.json` の公開結果と現行本番を照合してから基準を更新する。

## 2026-09-23 省スペースUIの日次更新

最新基準は登録元 `.editorial-release-cyber-20260923/public`（main87a036f、version be631579）。513資産manifestと本番13資産SHA、変更前の全資産再現一致を確認してシェルを更新した。旧9月22日以前のシェルで今朝のトップを巻き戻さない。

`site/templates/ai-news/compact.css` はビルド時にトップ・独立ページ内へ一度だけ埋め込む。次回公開版のシェルに埋込み済みでも同じidのstyleを置換し、重複しない。広い画面でニュース2列、800px以下で1列。ニュース/Codexの大見出し書式を共有し、調査範囲はdetailsに保持する。

日次生成は引き続き `--preserve-baseline-presentation` を指定。公開成功後の次回基準は `.daily-news-compact-release-20260923/public`。production-summary.jsonと現行本番を照合してから使う。詳細は `docs/daily-news-20260923-run.md`。

- 公開ページ: https://aiclimb.aiclimb.workers.dev/ai-news/
- トップ入口: ヒーロー直下の `#ai-news`。最新3件の見出しと「もっと見る」。
- ブログ一覧には掲載しない。旧 `/blog/codex-update-log`、`.html`、末尾スラッシュは301転送する。
- 初回公開日の表示は除去。ニュースとCodexの大見出しは同じ書式。

## 編集・日次更新

ニュースの正本は `content/daily-ai-news.json`、Codexの正本は
`content/ai-news/codex-update-log.md`。ブログディレクトリへ戻さない。
Codexは `scripts/update_codex_update_log.py` の公式取得・fingerprint・差分更新を使う。
ニュースの調査期間説明は JSON の `research_note` に保存する。
ニュース日付とCodex更新日は独立し、初回公開日・OGP・過去要約を保つ。

```powershell
python scripts/build_ai_news_feature.py --output outputs/ai-news-preview
python scripts/verify_ai_news_feature.py --assets outputs/ai-news-preview
```

公開中のレイアウトを保持するシェルは `site/templates/ai-news/`。
他のトップ改修を公開したときは、このシェルにも同じ変更を統合してから日次更新する。
古いシェルで最新のトップ・ブログ一覧を上書きしない。
ホーム・ブログ一覧・サイトマップのシェルは2026-09-13取得の公開版から採用。
今回の本文は2026-09-12のニュース。日付だけを進めない。

## コミットと公開

`C:/Project/docs/deployment-source-integrity.md` の順序を守る。
依頼対象をコミットし、正本のローカル main に統合してから、そのSHAで再ビルドする。
Vercel自動デプロイの停止を証明できないためGitHubへpushしない。

移管中の混在した `cloudflare-runtime/public` は配信入力に使わない。
前回公開版 `.daily-release-20260912/public` を
`content/ai-news/release-baseline.json` の全455ファイルのSHA256で照合し、
次のコマンドで新しい配信ディレクトリを作る。

```powershell
python scripts/build_ai_news_feature.py --base-assets cloudflare-runtime/.daily-release-20260912/public --output cloudflare-runtime/.ai-news-release-20260913/public
python scripts/prepare_ai_news_runtime.py --output cloudflare-runtime/.ai-news-release-20260913/runtime
```

この基準スナップショットは今回専用。次の日次更新では、直前の正常公開版を
新しい基準として取り込み、シェル・manifestを更新してコミットする。
配信差分はトップ、独立ページ、ブログ一覧、サイトマップ、転送設定の5ファイルだけ。

Workerは今回変更しない。`prepare_ai_news_runtime.py` は固定したGit基点と、
すでに公開済みのSEO静的配信・ログイン画面タイトルの差分だけから再現する。
元の未コミットWorkerファイルを配信入力に使わず、すべての再現コードを今回コミットする。
中央Wrangler設定は、コミットした `content/ai-news/runtime-config.jsonc` と完全一致を確認する。
再現Workerのバンドルと現在公開中のWorkerを照合し、不一致なら停止する。
認証情報は読み出し・複製せず、既存bindingを `--keep-vars` で保持する。

公開直前に台帳の `cloudflare-runtime` から中央ガードを通し、
同じディレクトリで再現Workerをscript引数、確定成果物をassets引数としてデプロイする。
公開後に `python scripts/verify_ai_news_feature.py --live` と配信SHAの照合を行う。
PC・iPhone幅の画面確認は、AI相談のChromeプロフィールを接続・照合できる場合に実施する。

## 今回の検証

生成HTMLでヒーロー直後の配置、見出しリンク3件、本文ニュース5件、
ブログ除外、日付行除去、H2共通書式、canonical、過去要約、目次なしを確認。
2026-09-13のツール一覧にはAI相談のプロフィールを確認できる接続がなく、
画面の目視確認は未実施。構造の検証と画面確認を区別する。

## 2026-09-14 日次更新の基準

最新正常公開版 `.news-compact-release-20260914/public`（source 6ee68a9、Version c5f1e8b4-73f6-4a28-b0db-3973b95a17cf）の463資産を現行manifestへ取り込んだ。
更新前の全資産再ビルド差分0、主要7資産の本番HTTPハッシュ一致を確認。現在のシェルは最新のコンパクトなニュース入口、共通テーマ、自己紹介改修を維持するため変更不要。
上記9月12日baselineのコマンドは初回移行の履歴。今回のbase-assetsは `.news-compact-release-20260914/public`、公開候補は `.daily-news-release-20260914/public` を使う。次回はその時点の直前正常版と本番を改めて照合する。
詳細: `docs/daily-news-20260914-run.md`。

## 2026-09-15 日次更新・公開元変更を検出

中央台帳のworkingDirectoryは `work/genspark-profile-edit/cloudflare-runtime`、configPathは同ディレクトリの `wrangler-profile-release.jsonc` へ変更された。旧 `cloudflare-runtime` でのForDeployガードは場所不一致で失敗する。旧公開手順を使わず、このタスクではデプロイを停止した。

最新正常版は `work/genspark-profile-edit/.profile-release/public`、Version `f61bacfd-ef9e-4a3a-b635-366afcafa5f9`、source `f61ff022171e9d8feb22a012ce0f40f6610a7f35`。全463資産と主要7資産の本番HTTPハッシュを照合した。manifestとhome/page/blogシェルをこの版へ更新し、別作業で公開されたプロフィールリンクを保持した。

ローカルmainには未公開のglassデザイン変更も含まれるため、日次だけの候補では以下を使う。この指定は検証済みbaselineが必須で、デザイン一括適用を省き、公開5ファイル以外の差分を拒否する。既定のデザインビルド動作は維持。

```powershell
python scripts/build_ai_news_feature.py --base-assets C:/Project/AI相談/work/genspark-profile-edit/.profile-release/public --output outputs/daily-20260915/candidate --preserve-baseline-presentation
python scripts/verify_ai_news_feature.py --assets outputs/daily-20260915/candidate
```

新しいシェルは公開済みの装飾・CSSを含む。homeは `{{AI_NEWS_FEATURE}}` を置換する形式。更新前再ビルドは463資産すべてバイト一致（トップのCRLFも保持）。9月15日候補はトップ・ニュース・サイトマップの3資産だけ変更。

再開には、登録公開元側へ日次ビルドの必要ソースを限定統合し、その正本ブランチ・HEAD・公開Workerとの一致を確認する必要がある。分岐したローカルmain全体や未公開glass変更を一括投入しない。最新台帳と本番を再確認し、ガード成功後のみ公開する。詳細は `docs/daily-news-20260915-run.md`。


## 2026-09-16 現行正本への日次機能の限定統合

GitHub main 5305e73と登録公開元が一致し、glassとAI教室画像が公開済みであることを確認。ローカル旧main全体は混ぜず、独立ニュースのコード・原稿・シェル・テストのみ限定統合した。

基準は登録公開元 `work/genspark-profile-edit/.glass-release/public`、Version 955d1282-9f75-4a02-856b-ccf92034bbe5、source 9731b48。463資産manifest一致、本番主要11資産ハッシュ一致、更新前再生成差分0。今回の候補はトップ・ニュース・サイトマップの3件だけ更新。

Workerの再ビルドでパスやバンドラ差を混ぜないため、既存公開バンドルを `deployment/ai-news/published-worker.mjs` としてコミットした。848125 bytes・SHA256 f8fe944c03900ade5ad50f89339c4a435ae79d67e0a0ae3be583a1151fa72782、Cloudflare APIと一致。中央設定のno_bundle=trueを使い、明示entry引数でこの同一Workerを配備する。認証値は読み出し・複製せずkeep-varsで既存bindingを保持。

手順：対象をGitHub mainへ統合し、登録公開元をff-onlyで同じSHAへ更新する。cleanな登録元から `scripts/build_ai_news_feature.py --base-assets .glass-release/public --output .daily-news-release-20260916/public --preserve-baseline-presentation` を実行する。登録cwd `work/genspark-profile-edit/cloudflare-runtime` で中央ForDeployガード成功後、登録 `wrangler-profile-release.jsonc` と明示entry `../deployment/ai-news/published-worker.mjs`、assets `../.daily-news-release-20260916/public` を使う。確定SHA再生成と候補全ハッシュ一致、Worker同一性、本番検証を記録する。

次回のbaselineは今回の正常公開版を再照合して採用する。旧9月12〜15日の基準を再利用しない。Vercel既存チームprojects空・旧project404・有効deploy経路なしを確認できたため今回はmainへのpushが可能。GitHubの別定期処理は設定を変更しない（Codex旧workflowは確認時点で既存active、daily digestはdisabled_manually）。詳細はdocs/daily-news-20260916-run.md。

9月16日の実行結果：Vercel経路・中央ガードは通過したが、自動承認レビューがGitHub mainへのpushを拒否したため未公開。上記手順は承認後の再開用。現行本番のニュースは9月14日版のまま。


## 2026-09-17 最新公開デザインを保持した日次候補

最新正常公開版は登録元の `.editorial-release-fluid-20260916/public`。
source `1a28cf5e4f67f9257f655a8790ba987a3f0dbb3a`、Cloudflare version
`16685c01-2f38-41a3-9d2c-7da45fc495a9`を現行APIで確認した。
全472資産manifestと本番主要11資産のSHA256一致、更新前の全資産再生成差分0を確認。
home/page/blog/sitemapシェルとmanifestはこの版へ更新済み。
9月12日・14日・15日の古いbaselineは今回使わない。

```powershell
python scripts/build_ai_news_feature.py --base-assets C:/Project/AI相談/work/genspark-profile-edit/.editorial-release-fluid-20260916/public --output outputs/daily-20260917/committed-candidate --preserve-baseline-presentation
python scripts/verify_ai_news_feature.py --assets outputs/daily-20260917/committed-candidate
```

公開候補はトップ・独立ページ・サイトマップの3資産のみ変更。他469資産はバイト一致。
Cloudflareから取得した現行Workerと `deployment/ai-news/published-worker.mjs` は
SHA256 `fb64c0aac7095ea29bc1e0a4b775e27ecb8b3c8a49eb0399ddd2dbfe0531617b`、848795 bytesで一致。
古いprofile/glassバンドルを使わない。登録cwdと設定は中央台帳に従い、公開の直前に再確認する。

9月16日の自動承認レビューは共有main統合と旧ブログ原稿の移動について追加の具体的承認を要求した。
今回も共有main・登録公開元・本番は変更せず、ローカル専用ブランチにレビュー可能な候補を保持する。
承認後は最新main・本番・Workerを再照合し、統合済みSHAと登録元HEADを一致させ、
そのSHAから再生成・中央ForDeployガード・公開・本番ハッシュ照合へ進む。
詳しくは `docs/daily-news-20260917-run.md`。


## 2026-09-18 最新正常公開版を基準にする

今回のbaselineは登録元 `.editorial-release-human-glass-20260918/public`、source 4d627efe、
version d45f0d92-4a8f-4264-bf57-7bbf3c316264。全477資産と本番12資産を照合し、更新前再生成差分0。
home/page/blog/sitemapシェルとmanifestを更新。Codexの簡素な冒頭も最新mainから維持する。
更新候補はトップ・ニュース・サイトマップの3資産のみで他474資産不変。
このbaselineも次回は再確認する。過去の固定baselineをそのまま使わない。

```powershell
python scripts/build_ai_news_feature.py --base-assets C:/Project/AI相談/work/genspark-profile-edit/.editorial-release-human-glass-20260918/public --output outputs/daily-20260918/committed-candidate --preserve-baseline-presentation
python scripts/verify_ai_news_feature.py --assets outputs/daily-20260918/committed-candidate
```

最新公開と同一のWorkerはdeployment/ai-news/published-worker.mjs。
現在は9月16日の自動承認レビュー拒否に伴う具体的承認待ちで、共有mainと本番は変更していない。
承認後は中央台帳の登録元で統合済みSHAへ一致させ、再生成・ガード・Worker照合を経て公開する。
詳細はdocs/daily-news-20260918-run.md、証跡はoutputs/daily-20260918/。


## 2026-09-19 最新正常公開版

基準は登録元 `.editorial-release-cloudflare-blog-20260919/public`、source 9d2ae3f、version a44d7d29-13ed-43d2-bf87-429fb088567b。
485資産manifest、本番12資産SHA、更新前差分0を確認。最新main37989bcの未公開soft studioを混ぜない。
home/page/blog/sitemapシェルとmanifest更新、ニュース候補は3資産のみ変更。
`--preserve-baseline-presentation`で生成し、公開前に最新本番との照合をやり直す。
Workerはdeployment/ai-news/published-worker.mjs、現行API取得本文と同一SHA。
共有main統合・公開は9/16自動承認レビュー拒否に対する具体的承認待ち。
記録docs/daily-news-20260919-run.md、証跡outputs/daily-20260919/。

## 2026-09-20 日次候補

最新本番version a44d7d29-13ed-43d2-bf87-429fb088567b（source 9d2ae3f）の正常公開版を再検証した。
基準は work/genspark-profile-edit/.editorial-release-cloudflare-blog-20260919/public、485資産manifest一致、主要12資産本番SHA一致、更新前再生成差分0。
シェルとmanifestはこの現行基準に追随する。2026-09-12の固定baselineは使用しない。
9月20日候補はトップ・独立ページ・サイトマップのみ変更。Instagram欄を保持してニュース入口をヒーロー直下へ配置。
台帳登録cwdの中央ガードは成功。共有main統合・公開は過去の自動承認レビュー拒否が未解消のため未実施。
記録: docs/daily-news-20260920-run.md。確定SHA再生成の証跡: outputs/daily-20260920/committed-build.json。

## 2026-09-21 日次更新

最新正常公開は9月20日の人物イラスト版（source bb8b554、version 4f1e68b3）。513資産を本番と照合してシェルとmanifestを更新。詳細はdaily-news-20260921-run.md。
前述の古いpush停止記録ではなく、今回の明示指示に従いPR・検証・統合・Cloudflare公開まで行う。Vercelチームprojects空とgitIntegration disconnectedを確認済み。
台帳登録cwdはwork/genspark-profile-edit/cloudflare-runtime。中央設定を変更せず、同一本番bundle deployment/ai-news/published-worker.mjs をscript引数、確定SHAから生成したassetsをassets引数に指定する。Worker/API/認証は変更しない。

## 2026-09-22 日次更新

最新正常公開版 `.daily-news-release-20260921/public`（source6950737、version6060cf6d）を全513資産manifest・本番13資産SHA・更新前再生成差分0で照合。manifestを更新し、再現一致するシェルは維持した。9月22日候補はトップ・独立ページ・サイトマップの3資産のみ変更、他510不変。Codex公式差分なし。登録元で統合済みSHAから `.daily-news-release-20260922/public` を生成し、ガード・同一Worker・本番ハッシュを確認する。詳細はdaily-news-20260922-run.md。次回は今回の公開成功をproduction-summary.jsonと本番で再確認してbaselineにする。


## 2026-10-11 日次の独立導線と最新デザインの維持

直前正常版は登録元 `.editorial-release-20261011-final/public`（577資産）。全manifest、本番14SHA、更新前再生成差分0で照合。シェルとmanifestをこの版へ更新。今回の契約はヒーロー直下のニュース3見出しと `/ai-news/` へのもっと見る、ブログ一覧から独立ニュースを除外。画像付きブログ・講習カードは保持する。`core/editorial_feed.py` と検証・テストもこの契約へ合わせた。公開差分は許可5ファイル内の4資産。詳細は [当日記録](daily-news-20261011-run.md)。次回baselineは当日の公開成功記録を本番と照合して確定する。

公開結果: PR #129/main0057d83a、version171fa478。次回は `.daily-news-release-20261011-final/public` とverification.json/production-summary.jsonを最新本番と再照合する。登録元の未公開差分を混ぜず、確定Git blobを抽出したsource snapshotから再生成。33本番SHA・Chrome Profile1のPC/iPhone確認・DELIVERY_VERIFIED成功。


## 2026-10-12 最新正常版と日次の限定生成

基準は登録元 `.glass-hero-release-20261012-final/public`、614資産、公開SHA `6feea567`、version `c875fce2-1fbb-466d-9774-aa020f4ff2d8`。全manifestと本番主要7資産を照合した。シェルとmanifestをこの版へ更新する。

`--preserve-baseline-presentation` では既存の講座・ヒーロー・ブログ・検索メタデータを再装飾しない。ニュース入口をヒーロー直下へ配置し、ニュース本文とサイトマップの当該lastmodだけ更新する。公開差分は指定5ファイル以内を強制する。最新7講座・診断1件・ガラス画像を検証する。候補は3資産変更・611保持、ブログはバイト同一。次回は今回の公開成功記録と最新本番を照合してbaselineを選ぶ。


公開結果: PR #164、統合・公開SHA `aabd608d0bddc2f7579b06c975b9c9df12521736`、version `7b1ae6b0-90d6-4ada-a16c-122fe0acf5d8`。53テスト・8本番SHA・PC/iPhone表示・DELIVERY_VERIFIED成功。次回は `.daily-news-release-20261012-verified/public` とverification.json/production-summary.jsonを本番と再照合する。3資産変更・611資産保持。採用しなかった `-final` ディレクトリと混同しない。記録更新だけでは再デプロイしない。


## 2026-10-13 日次更新の基準

最新正常版は `.hero-three-actions-release-final/public`（616資産、source e803e0e8）。全manifest・本番6SHA・更新前再生成差分0を確認し、最新シェルとmanifestへ更新した。日次候補は3資産変更・613保持。3入口を維持するよう検証を現行公開へ合わせた。次回は公開成功記録と本番を照合し、候補を正常公開版と混同しない。詳細: [当日記録](daily-news-20261013-run.md)。

公開結果: PR #170/main34cc1e74、version 0eef9738-a0b3-45c4-a10b-1210d2b9382b。57 tests、9本番SHA、Chrome PC/iPhone表示、DELIVERY_VERIFIED成功。次回は `.daily-news-release-20261013-verified/public` とverification.json/production-summary.jsonを最新本番に再照合する。今回の残件なし。
