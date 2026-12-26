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

// Each public destination has one picture, one benefit and one obvious next step.
const topics = [
  { name: 'AI個別相談', label: 'AI個別相談　／　1対1・120分',
    action: '個別相談の内容・料金を見る', href: '#individual-consultation' },
  { name: '講習コース', label: '目的で選ぶ講習・相談コース', image: 'human-learn',
    head: 'あなたの仕事が、', accent: 'そのまま教材に。',
    text: 'ひとりで始める事業、SNSの動画投稿、録音からの顧客メモ作成。仕事の目的に合う講習を選べます。',
    action: '講習・相談コースを選ぶ', href: '#packages' },
  { name: 'AIアプリサイト', short: 'AIサイト', label: 'AIアプリサイト制作', image: 'soft-code',
    head: '見積もりも、予約も。', accent: 'サイトから受け付ける。',
    text: 'お客様からよくある問い合わせや、毎回の見積もり。ホームページに、あなたの仕事に合うAI機能を組み込みます。',
    action: 'AIアプリの活用例を見る', href: '/ai-app-site/' },
  { name: '制作実績', label: '制作実績　／　トラストゴルフラボ彦根', image: 'soft-site', portfolio: true,
    head: '行く前にわかる、', accent: '自分に合う練習室。',
    text: '飛距離を測りたい？　パットを磨きたい？　南彦根のゴルフ練習場のサイトでは、3室の設備と料金を見比べられます。',
    action: '制作実績を見る', href: '#all-works' },
  { name: 'ブログ', label: '仕事に生かせるAIの実例', image: 'human-build',
    head: 'AIで何ができる？', accent: '実例からヒントを。',
    text: 'ChatGPTの音声入力から、スポーツ選手の情報発信まで。身近な使い方と、仕事での工夫を紹介します。',
    action: 'ブログを読む', href: '/blog/' },
  { name: '受講資料', label: '予習と復習に使える受講資料', image: 'lesson-site',
    head: '習ったことを、', accent: 'もう一度、自分で。',
    text: 'AIへの頼み方、答えの確かめ方、次に使う手順の残し方。図解を見ながら、自分のペースで試せます。',
    action: '受講資料を開く', href: '/lectures/' },
  { name: 'オンラインサロン', short: 'サロン', label: 'AIオンラインサロン　／　仮運用中', image: 'soft-salon',
    head: '新しいAIの中から、', accent: '今、使うものを選ぶ。',
    text: '毎週火曜の夜、画面を見ながら仕事に役立つ機能を試します。現在は仮運用中です。参加方法はご相談ください。',
    action: 'サロンの参加方法を見る', href: '#seven-day-courses' },
  { name: 'よくある質問', short: 'FAQ', label: '受講前によくある質問', image: 'human-hero',
    head: '初めてでも大丈夫？', accent: '受講前の疑問を解決。',
    text: '必要なパソコンは？　オンラインでも学べる？　申し込む前に知りたい準備や受講方法をまとめました。',
    action: 'よくある質問を読む', href: '#faq' },
];

// Retain the published carousel, including every other card and its order.
// The shot URL identifies the work even after a domain or display name change.
export function featureWork(html, item) {
  const escape = s => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;').replaceAll("'", '&#39;').replaceAll('"', '&quot;');
  const url = new URL(item.url);
  if (url.protocol !== 'https:' || item.status !== 'live' ||
      !/^[a-z0-9-]+$/.test(item.slug) || item.thumbnail !== '/img/portfolio/' + item.slug + '.jpg') {
    throw Error('Invalid featured work');
  }
  const cards = html.match(/<a class=['"]pf-card['"][^>]*>[\s\S]*?<\/a>/g) || [];
  const matches = cards.filter(card => card.includes(item.thumbnail));
  const gallery = /<div\b[^>]*\bid=['"]works-carousel['"][^>]*>/;
  if (matches.length !== 1 || !gallery.test(html) ||
      cards.some(c => c !== matches[0] && c.includes(item.url))) {
    throw Error('Expected one featured work in the portfolio');
  }
  const shot = matches[0].match(/<img\b[^>]*>/)?.[0];
  if (!shot || !shot.includes(item.thumbnail)) throw Error('Missing portfolio picture');
  const name = escape(item.name);
  const img = shot.replace(/alt=(['"])[^'"]*\1/, "alt='" + name + "のサイト画面'");
  const tags = item.tech.map(t => "<span class='pf-chip'>" + escape(t) + '</span>').join('');
  const card = "<a class='pf-card' href='" + escape(item.url) + "' target='_blank' rel='noopener'>" +
    "<span class='pf-thumb is-site-shot'>" + img + "</span><div class='pf-title'>" + name +
    "</div><div class='pf-host'>" + escape(url.hostname) + "</div><div class='pf-meta'>" +
    "<span class='pf-chip cat'>" + escape(item.category) + '</span>' + tags + '</div></a>';
  return html.replace(matches[0], '').replace(gallery, opening => opening + card);
}

function tour(heading, advantage, photo, featured) {
  const slides = topics.map(({name, label, head, accent, text, action, href}, index) => {
    const title = index === 0 ? heading + advantage :
      `<h2 class="tour-title">${head}<span>${accent}</span></h2>`;
    return `<div class="tour-slide" role="group" aria-roledescription="スライド" aria-label="${index+1} / ${topics.length}　${name}"${index ? ' inert aria-hidden="true"' : ''}>
      <p class="tour-label">${label}</p>
      ${title}
      ${text ? `<p class="tour-summary">${text}</p>` : ''}
      <a class="tour-link" href="${href}">${action}<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 12h17m-7-7 7 7-7 7"/></svg></a>
    </div>`;
  }).join('');
  const frames = topics.slice(1).map(t => t.portfolio && featured
    ? `<img class="tour-site" width="1280" height="720" decoding="async" data-src="${featured}" alt="">`
    :
    `<img width="960" height="640" decoding="async" data-src="${images}${t.image}.webp" alt="">`).join('');
  const choices = topics.map((t,i) =>
    `<button type="button" aria-label="${t.name}" aria-pressed="${!i}">${t.short ? `<span>${t.name}</span><span>${t.short}</span>` : t.name}</button>`).join('');
  return `<!-- tour:start --><div class="hero-tour" role="region" aria-roledescription="カルーセル" aria-label="AI相談のご案内">
    <div class="tour-stage">
      ${photo.replace('<figcaption>', '<div class="visual-frames" aria-hidden="true">'+frames+'</div><figcaption>')}
      <div class="tour-pages">${slides}</div>
    </div>
    <div class="visual-nav" hidden role="group" aria-label="スライドの操作">
      <span class="visual-count" aria-hidden="true">01 / ${String(topics.length).padStart(2,'0')}</span>
      <button type="button" aria-label="前のスライド"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
      <button type="button" aria-label="自動再生を一時停止"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M9 5v14m6-14v14"/></svg></button>
      <button type="button" aria-label="次のスライド"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
    </div>
    <div class="tour-choices" hidden role="group" aria-label="見たいスライドを選ぶ">${choices}</div>
    <span class="tour-status" role="status" aria-atomic="true"></span>
  </div><!-- tour:end -->`;
}

function applyTour(html, featured) {
  // Rebuild from the approved heading and responsive hero picture on every
  // release, even when the daily snapshot already contains a previous player.
  const intro = /<div class="visual-intro">([\s\S]*?)(?=<p class=['"]focus-lead['"]>|<\/div><div class=['"]focus-actions['"]>)/;
  const old = html.match(/<!-- tour:start -->[\s\S]*?<!-- tour:end -->/)?.[0];
  const part = old || html.match(intro)?.[1];
  // A published beginner homepage has its permanent h1 outside the player.
  const heading = part?.match(/<h1\b[^>]*>[\s\S]*?<\/h1>|<h2 class="tour-example">[\s\S]*?<\/h2>/)?.[0];
  const advantage = part?.match(/<p id="hero-advantage-title">[\s\S]*?<\/p>/)?.[0] || '';
  const picture = /<figure\b[^>]*>(?:(?!<\/figure>)[\s\S])*?<figcaption>AIエージェント講習のイメージ<\/figcaption><\/figure>/;
  const figure = (old || html).match(picture)?.[0];
  if (!heading || !figure) throw Error('Missing hero heading or artwork');
  const photo = figure.replace(/\s*<div class="visual-frames"[\s\S]*?(?=<figcaption>)/, '');
  const player = tour(heading, advantage, photo, featured);
  if (old) return html.replace(old, () => player);
  html = html.replace(figure, '').replace(/<!-- glass-hero:20261012 -->\s*<!-- \/glass-hero:20261012 -->/, '');
  html = html.replace(intro, () => '<div class="visual-intro">' + player);
  // The service introduction comes before outbound social links.
  const social = /<nav\b[^>]*id=['"]official-social['"][^>]*>[\s\S]*?<\/nav>/;
  const links = html.match(social)?.[0];
  if (links) {
    const home = /<section\b[^>]*id=['"]top['"][^>]*>[\s\S]*?<\/section>/;
    if (!home.test(html)) throw Error('Missing top section');
    html = html.replace(links, '').replace(home, section => section + links);
  }
  return html;
}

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

export function applyVisualHome(html, css, js, featured) {
  if (!html.includes('id="visual-film"')) {
    html = html.replace(/(<div class=['"]focus-hero-copy['"]>)([\s\S]*?)(<div class=['"]focus-actions['"]>)/,
      '$1<div class="visual-intro">$2</div>$3');
    if (!html.includes('class="visual-intro"')) throw Error('Cannot group the existing intro');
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
  html = applyTour(html, featured);
  // Mirror the verified navigation, preserving the existing links above the fold.
  html = html.replace(/<nav id="footer-social"[\s\S]*?<\/nav>/, '');
  const channels = html.match(/<nav\b[^>]*id=['"]official-social['"][^>]*>([\s\S]*?)<\/nav>/);
  if (channels && html.includes("<footer")) {
    const footer = '<nav id="footer-social" aria-label="AI相談の公式SNS（フッター）">' + channels[1] + '</nav>';
    html = insert(html, "<div class='footer-copy'>", footer);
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
