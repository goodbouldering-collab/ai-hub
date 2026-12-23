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

const film = `<section class="focus-block" id="visual-film" aria-label="写真を選んでスクロールフィルムを体験">
  <scroll-film inline camera-print src="/scroll-film/camera.mp4" poster="/scroll-film/poster.webp"
    end-image="/scroll-film/final.webp" frames="/scroll-film/frames.webp"
    photo="${images}hero-workshop-800.webp"
    samples="${images}hero-workshop-800.webp|${images}human-hero.webp|${images}soft-site.webp"
    labels="講習|個別相談|サイト制作" controls-link="/scroll-film/"
    alt="カメラが回り、選んだ写真をプリントする様子">
    <img src="/scroll-film/poster.webp" width="480" height="480" alt="深緑のインスタントカメラ" loading="lazy">
    <h2>写真が、動き出す。</h2>
    <a href="/scroll-film/">スクロールフィルムの作り方</a>
  </scroll-film>
</section>`;
const filmScript = '<script id="visual-film-player" defer src="/scroll-film/scroll-film.js?v=20261223"></script>';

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
  // A daily baseline may already contain the earlier read-only preview.
  const section = /<section\b[^>]*\bid="visual-film"[^>]*>[\s\S]*?<\/section>/g;
  if (html.match(section)?.length !== 1) throw Error('Expected one scroll film');
  html = html.replace(section, () => film)
    .replace(/<script id="visual-film-player"[^>]*><\/script>/, '');
  html = html.replace(/<style id="visual-home-css">[\s\S]*?<\/style>/, '')
    .replace(/<script id="visual-home-js">[\s\S]*?<\/script>/, '');
  html = insert(html, '</head>', filmScript + '<style id="visual-home-css">' + css.trim() + '</style>');
  return insert(html, '</body>', '<script id="visual-home-js">' + js.trim() + '</script>');
}
