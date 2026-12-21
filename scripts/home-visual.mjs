const images = '/design-system/studio/images/';
const coursePhotos = [
  ['human-learn', 'パソコンを囲んで相談する二人'],
  ['human-build', '一人でサイトを制作する様子'],
  ['soft-salon', 'スマートフォンとタブレットでの発信'],
  null, // Keep the commissioned voice memo illustration.
  ['human-connect', 'チームでの打ち合わせ'],
  ['soft-hero', '紙の構成案とパソコンで制作中のサイト'],
  ['soft-support', 'パソコンでのオンライン作業'],
];

function insert(html, anchor, fragment) {
  if (!html.includes(anchor)) throw new Error('Missing homepage insertion point: ' + anchor);
  return html.replace(anchor, () => fragment + anchor);
}

const gallery = `
<div class="visual-frames" aria-hidden="true">
  <img width="960" height="640" decoding="async" data-src="${images}human-hero.webp" alt="">
  <img width="960" height="640" decoding="async" data-src="${images}soft-site.webp" alt="">
</div>
<div class="visual-nav" hidden role="group" aria-label="メイン写真の切り替え">
  <span class="visual-count" aria-hidden="true">01 / 03</span>
  <button type="button" aria-label="前の写真"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
  <button type="button" aria-label="写真の自動切り替えを停止"><svg viewBox="0 0 24 24"><path d="M9 5v14m6-14v14"/></svg></button>
  <button type="button" aria-label="次の写真"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
</div>`;

const film = `<section class="focus-block" id="visual-film" aria-labelledby="film-heading">
  <div class="film-stage">
    <img src="/scroll-film/poster.webp" width="960" height="960" alt="インスタントカメラから写真が出てくるスクロール動画の見本" loading="lazy">
    <canvas width="960" height="960" aria-hidden="true"></canvas>
  </div>
  <div class="focus-section-head">
    <small>SCROLL FILM</small>
    <h2 id="film-heading">写真が、動き出す。</h2>
    <p class="film-info">スクロールに合わせて、カメラから写真が一枚。<br>自分の写真に差し替えて試せます。</p>
    <p class="film-copy">ページを下に送ると、カメラが回って写真が一枚。<br>上に戻すと、写真もカメラの中へ。</p>
    <a href="/scroll-film/">自分の写真で試す <span aria-hidden="true">↗</span></a>
  </div>
</section>`;

export function applyVisualHome(html, css, js) {
  if (!html.includes('id="visual-film"')) {
    html = html.replace(/(<div class=['"]focus-hero-copy['"]>)([\s\S]*?)(<div class=['"]focus-actions['"]>)/,
      '$1<div class="visual-intro">$2</div>$3');
    if (!html.includes('class="visual-intro"')) throw Error('Cannot group the existing intro');
    html = insert(html, '<figcaption>AIエージェント講習のイメージ</figcaption>', gallery);
    html = insert(html, "<section class='focus-block soft' id='lectures'>", film);
    html = insert(html, "<div class='focus-faq'>",
      `<img class="visual-faq" src="${images}human-practice.webp" alt="" width="960" height="640" decoding="async" loading="lazy">`);
    html = html.replace('AI相談のAI相談で、', 'AI相談で、');
    let index = 0;
    html = html.replace(/<img\b[^>]*class="compact-course-visual"[^>]*>/g, tag => {
      const photo = coursePhotos[index++];
      if (!photo) return tag;
      return tag.replace(/ src="[^"]*"/, ` src="${images}${photo[0]}.webp"`)
        .replace(/ alt="[^"]*"/, ` alt="${photo[1]}"`);
    });
    if (index !== coursePhotos.length) throw Error('Review course photographs after a course menu change');
  }
  html = html.replace(/<style id="visual-home-css">[\s\S]*?<\/style>/, '')
    .replace(/<script id="visual-home-js">[\s\S]*?<\/script>/, '');
  html = insert(html, '</head>', '<style id="visual-home-css">' + css.trim() + '</style>');
  return insert(html, '</body>', '<script id="visual-home-js">' + js.trim() + '</script>');
}
