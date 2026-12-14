---
title: CodexとCloudflareで学ぶAI駆動開発｜設計・並列作業・公開の実践マニュアル
date: '2026-12-14'
status: published
authorship_note: ※内容は運営者が考え、AIで整えています。
role: ブログ / プロ向け講習
gen_by: 由井辰美 / AI相談
summary: 受講者専用のAIチャットを題材に、仕様の書き方、Codexへの分担、Cloudflareでの検証と段階公開を図解。反復作業が200倍速くなる条件も計算します。
image: /img/editorial-pro-hero.webp
hero_image: true
image_alt: パソコン上のコードとクラウドの検証をつなぐイラスト
---

<p>講習でAIチャットを作ります。質問を入れると答えが返る。画面を閉じて、もう一度開いても会話が残っている。さて、これで完成でしょうか。</p>
<p>私なら、ここで隣の席の人にログインしてもらいます。<strong>さっき私が書いた質問が、その人にも見えていませんか？</strong></p>
<p>AIが数分で画面を作れるようになるほど、プロの腕が出るのは、こういう一問を先に用意できるかどうかです。今日はこの一問から、設計図、テスト、公開可否を判断する記録まで作ります。</p>
<p><small>セイト先生の<a href="https://youtu.be/2LPAM2V2zBY">AI駆動開発の3原則</a>の公開目次と画面資料をもとに、私の講習用にCodexとCloudflareで組み直した設計例です。以下の演習と試算は私の提案です。</small></p>

<h2>1　Codexに書き始めてもらう前に、合格条件を書く</h2>
<figure><img src="/img/editorial-pro-1.webp" width="1200" height="675" alt="仕様をテストに変え、実装を検査するまでの流れ" loading="lazy" decoding="async"></figure>
<p><a href="https://youtu.be/2LPAM2V2zBY?t=81">動画の第1章</a>で押さえたいのは、AIに渡すものを三つに分けることです。講習用の空の作業フォルダを開き、次の順に決めます。</p>
<ul><li><strong>今回の仕様（Spec）</strong>　spec.md に「受講者は自分の質問と回答だけを再表示できる」と書く。未ログイン、他人の履歴、回答待ちの失敗も書く。</li><li><strong>毎回の作業ルール（Steering）</strong>　AGENTS.md にテスト方法、変更可能な範囲、完了報告に付ける証拠を書く。</li><li><strong>権限の境界（Boundary）</strong>　演習環境には架空のデータだけを置き、本番の認証情報を渡さない。公開権限は承認担当に限定する。</li></ul>
<p>「本番に触らないで」と書いても、鍵を渡したままです。文章で意図を伝え、権限設定で操作できる範囲を決めます。</p>
<blockquote><p>Codexへの最初の指示例</p><p>受講者AとBの架空データを用意してください。Aが自分の会話を読むと200、Bが同じ会話IDを指定すると404で本文なし、未認証でAPIに来た場合は401。まずこの3件をテストにし、実装前に失敗を確認。変更予定のファイルと未決事項を示して止まってください。</p></blockquote>
<p>ここでのステータスはアプリ内部の仕様です。実際の入口でログイン画面に案内する動きは別に確認します。</p>

<h2>2　誰を通すか、何を読ませるか、どこに残すか</h2>
<figure><img src="/img/editorial-pro-2.webp" width="1200" height="675" alt="Cloudflare AccessからWorkersへ進み、D1とAI Gatewayに分岐する設計図" loading="lazy" decoding="async"></figure>
<p>Codexは開発を手伝う役です。公開後、受講者が質問するたびに動くのはCloudflare上のアプリです。開発用PCを閉じても受け付けられます。</p>
<ol><li><a href="https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/one-time-pin/">Access</a>で、許可した受講者のメールに一時コードを送る。演習では画面とAPIの両方を保護する。</li><li><a href="https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/">Workersで認証情報を検証</a>する。署名・発行元・対象アプリ・有効期限を確認し、本人の識別子を取り出す。</li><li><a href="https://developers.cloudflare.com/d1/">D1</a>に質問と回答を保存する。会話IDと本人の識別子の両方で読み書きの対象を絞る。</li><li><a href="https://developers.cloudflare.com/ai-gateway/">AI Gateway</a>経由で回答用モデルを呼ぶ。必要な発言だけを渡し、認証情報と個人情報は送らない。本文の記録設定も事前に確認する。</li></ol>
<p>たとえば、履歴を読む処理の要点はこの一行です。</p>
<pre style="white-space:pre-wrap;overflow-wrap:anywhere"><code>SELECT question, answer FROM messages
WHERE conversation_id = ? AND owner_id = ?
ORDER BY created_at, id</code></pre>
<p>一つ目の「？」に画面で選んだ会話ID、二つ目にサーバーが確認した本人のIDをバインドします。画面から送られた所有者名は信用しません。AIに渡す過去の会話にも同じ条件を使います。</p>

<h2>3　作る係と疑う係を分け、終わり方を決める</h2>
<figure><img src="/img/editorial-pro-3.webp" width="1200" height="675" alt="画面、API、テストの3担当に仕事を分ける表" loading="lazy" decoding="async"></figure>
<p><a href="https://youtu.be/2LPAM2V2zBY?t=405">動画の第2章</a>は「書く、調べる、直す」を繰り返す仕組みです。並列で動かす前に、全員が同じ見本を見るようにします。</p>
<ol><li><strong>共通の見本を固定。</strong> 質問の送信は POST /messages。成功時はメッセージIDと回答を返す。二重送信を見分けるリクエストIDも決める。</li><li><strong>分担。</strong> Gitの<a href="https://learn.chatgpt.com/docs/environments/modes">作業用コピー（Worktree）</a>を分け、Codexに画面、API、第三者目線のテストを別々に依頼。テスト用DBも担当別にする。</li><li><strong>統合。</strong> 一つにまとめ、<a href="https://developers.cloudflare.com/workers/testing/vitest-integration/">Workers用Vitest</a>で再検査。回答用モデルは模擬応答に置き換え、タイムアウトも再現する。</li></ol>
<blockquote><p>レビュー係への指示例</p><p>仕様と変更差分を照合してください。Bの画面とモデルへの入力にAの質問が混ざらないか、同じIDで再送しても保存が1件かを検査。失敗した入力と期待値、実際の結果を報告してください。合格条件の変更は禁止です。</p></blockquote>
<p>この演習では、全件合格なら停止。同じ失敗が2回続くか、仕様の変更が必要になったら人に戻します。たった一つの文言修正なら、分担の相談をしている間に終わります。<a href="https://youtu.be/2LPAM2V2zBY?t=630">仕事の長さと独立性</a>で決めましょう。</p>

<h2>4　公開ボタンの先まで設計する</h2>
<figure><img src="/img/editorial-pro-4.webp" width="1200" height="675" alt="検証環境から段階公開、ログ確認を経て判断する図" loading="lazy" decoding="async"></figure>
<p><a href="https://youtu.be/2LPAM2V2zBY?t=747">動画の第3章</a>を講習で試すなら、まず<a href="https://developers.cloudflare.com/agent-setup/codex/">Cloudflare公式のCodex設定ガイド</a>を開きます。公式のスキルで操作方法を参照し、必要なときだけ接続権限を与えます。</p>
<ul><li><strong>手元で試す。</strong> WranglerとVitestを設定済みの教材で <code>npx wrangler dev</code> を起動。別の端末で <code>npx vitest run</code> を実行し、失敗例を保存する。</li><li><strong>検証版を見る。</strong> 検証専用Workerと専用D1の接続を照合。<a href="https://developers.cloudflare.com/workers/versions-and-deployments/version-urls/">バージョン別URL</a>にもアクセス制限をかける。URLが別でも保存先が同じ場合があるので要注意です。</li><li><strong>人が承認する。</strong> AとBの画面、検査結果、公開先、戻す版を並べる。講習ではここで止めます。</li><li><strong>実運用なら小さく公開。</strong> <a href="https://developers.cloudflare.com/workers/versions-and-deployments/gradual-deployments/">段階公開</a>で、たとえば新しい版に通信の10％を振り分ける。<a href="https://developers.cloudflare.com/workers/observability/logs/workers-logs/">ログ</a>には本文を残さず、版別に失敗率と応答時間を比較する。</li></ul>
<p>他人の履歴が一度でも出たら、ただちに提供を止めて影響を調べます。<a href="https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/">コードを前の版に戻す</a>操作でDBの中身は戻りません。新旧の版が同じデータを読めるかも、公開前の検査項目です。</p>

<h2>5　どこまで速くなる？　200倍になる条件を計算する</h2>
<figure><img src="/img/editorial-pro-5.webp" width="1200" height="675" alt="100件を手作業で6000分、自動で20分と確認10分と仮定した試算" loading="lazy" decoding="async"></figure>
<p><strong>公表された数字を二つ、単位に注意して見てください。</strong></p>
<ul><li><a href="https://openai.com/index/harness-engineering/">OpenAIの社内開発例</a>は、約5か月の開発にかかった時間を、手書きの場合の約10分の1と推定しています。特定チームの見積もりです。</li><li><a href="https://github.com/cloudflare/mcp">CloudflareのMCPサーバーの比較表</a>では、2,594の操作を最小限の定義で並べると244,047トークン。必要な操作を探して使うCode Modeでは約1,100トークン。AIに読ませる道具の説明量が約222分の1になります。これは入力の量です。開発時間の倍率には換算できません。</li></ul>
<p>私が今後、数百倍もあり得ると考えているのは、<strong>同じ仕様を何度も確かめる仕事</strong>です。架空の100教室で、権限別の動作を毎回確認すると仮定します。</p>
<ul><li>一人が順番に確認すると、1教室60分 × 100教室 ＝ 6,000分。</li><li>自動検査が1教室2分で、10教室を同時に処理できれば、10回で20分。</li><li>全件合格で人の確認が10分なら、6,000 ÷ 30 ＝ <strong>200倍</strong>。同じ検査を直列で動かすと210分で約29倍です。</li></ul>
<p>初回の仕組み作りに仮に600分かければ、初回は約9.5倍。失敗の調査が毎回90分あれば、次回も50倍です。並列数には利用枠と費用の制約もあります。この予測には自動化と並列処理の効果が両方入っています。</p>
<p><strong>講習の宿題</strong>は、同じ合格条件で手作業と自動処理を各3回ずつ試すこと。開始から人の確認が終わるまでの時間、見逃し、再作業、利用料を記録し、時間の中央値を比べてください。</p>
<p>私がCloudflareに期待するのは、認証、処理、保存、モデルへの接続、段階公開、ログまでを一つの設計図で追えるところです。長い処理には、途中の状態を保存して再試行する<a href="https://developers.cloudflare.com/workflows/">Workflows</a>も使えます。</p>
<p>Codexに仕様から検査までを任せ、Cloudflareでその結果を確かめる。この往復を小さなチームでも回せる開発が、これから増えていくと私は思います。まず、ご自身の仕事で「隣の席の人に見えたら困るもの」を一つ、<a href="https://aisoudan.net/#individual-consultation">彦根のAI個別相談</a>に架空の例でお持ちください。</p>
