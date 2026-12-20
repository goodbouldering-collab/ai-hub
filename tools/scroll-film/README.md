# FRAME　スクロール動画部品

index.html はデモ。フォルダをそのまま静的なWebサーバーに置けます。部品の本体は scroll-film.js で、配信時にnpmやThree.jsは不要です。直接ファイルを開くより、サイトと同じHTTP環境で検証してください。ZIPは配布用でデモに表示した再ダウンロードリンク用のZIPは中に含みません。

## カメラから手持ちの写真を出す

下記のパスはページを基準に調整してください。マークアップを直に挿入し、script は1ページに1回だけ読み込みます。photo は省略すると山と湖の絵になります。写真を選ぶボタンは来訪者自身の端末内での確認用です。選択は保存されず、動画ファイル自体も更新されません。

~~~html
<script defer src="/scroll-film/scroll-film.js"></script>
<scroll-film camera-print photo="/img/my-photo.jpg"
  src="/scroll-film/camera.mp4" poster="/scroll-film/poster.webp"
  end-image="/scroll-film/final.webp" brand="お店の名前" home="/"
  chapters="一枚の写真が、|動きだす。;シャッターを|切る。;写真が|出てくる。;あなたの一枚、|できあがり。"
  alt="カメラが正面を向き写真をプリントする様子"></scroll-film>
~~~

## 別の動画に差し替える

~~~html
<scroll-film src="./product.mp4" poster="./start.webp" end-image="./end.webp"
  brand="商品名" home="/" alt="商品の組み立て方"
  chapters="素材を選ぶ。;組み立てる。;できあがり。"
  captions="スクロールしてご覧ください。;部品が重なる順番に注目。;下に進むと詳しい説明が読めます。">
</scroll-film>
~~~

見出しは半角の ; で区切り、| で改行。1行は全角7文字程度まで。汎用モードは動画を章数で等分します。camera-print は付属動画専用で121コマの印画面の座標に合わせています。動画の種類や動きを変えるときは外します。表示中の構成は要素の生成時に読み込みます。変更後はページを再読み込みしてください。

外側の親に overflow:hidden や auto を設定すると sticky の基準が変わります。通常のページ本文直下に設置。固定ヘッダーがある場合は部品側の .stage の top と height を調整し、必要に応じて部品内の header を省略してください。配信するページのルールに合わせて見出し階層も調整します。追加計測や送信処理はありません。動画は数MB程度の短い素材を想定し、表示領域に近づくとダウンロードします。外部配信の場合はCORSの許可を確認。自動再生の強制はせず、動きの軽減設定ではスクロール連動を止めてボタンから動かせます。

## 動画を作り直す場合だけ使う制作ファイル

source/ 以下はオリジナルの3Dシーンと印画面の合成コードです。Node.js 24、Three.js 0.180.0、esbuild 0.25.12、Playwright Chromium、sharp、FFmpegを使用。展開先で site/scroll-film と tmp/delivery/film を作成し、source/ のある階層から実行。CHROMIUM_PATH でChromiumの実行ファイルを指定できます。

~~~sh
npm install --no-save three@0.180.0 esbuild@0.25.12 playwright sharp
npx playwright install chromium
node source/render.cjs --full
node source/print.cjs
ffmpeg -framerate 24 -i tmp/delivery/film/film%03d.png -an -c:v libx264 -crf 17 -g 4 -bf 0 -pix_fmt yuv420p -movflags +faststart site/scroll-film/camera.mp4
~~~

写真を動画に焼き込む場合は node source/print.cjs my-photo.jpg のように画像を指定します。生成した4ファイルを配信先の素材と入れ替えます。差し替え元の権利と公開範囲を確認してください。既定のイラストはこの作例専用に描画した架空の風景です。

考え方の参考　https://note.com/osumikotaro/n/ne3bbba9b6678 の無料公開部分。画像・動画・コード・指示文は独自制作。
