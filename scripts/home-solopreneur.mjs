const name = 'AIソロプレナーのための家庭教師';
const title = 'あなたの仕事が、そのまま教材です。';
const definition = '<p id="ai-solopreneur-definition"><strong>AIソロプレナーとは？</strong> AIを相棒に、一人で事業を育てる起業家。</p>';
const description = '始めたい事業や、いま止まっている仕事を一つ持ち込み、講師と今日進めることを決めます。自分でAIを動かして試作品をつくり、次も一人で進められるやり方を持ち帰ります。';
const courseAnchor = '#ai-solopreneur';
const contactAnchor = '#contact';
const oldName = 'AIエージェント講習';
const squareServices = 'https://book.squareup.com/appointments/zymaszkc9pdwq2/location/LWJNMP7EAN4GS/services/';
const privateBooking = `${squareServices}NMXWR7EIKYCQLD3VF4QJPHV5`;
const followUpBooking = `${squareServices}UOFN7LW43END4VIF7QLDLFET`;

const plans = [
  { name: 'マンツーマンレッスン', price: 8800, details: '講師と1対1で、事業や仕事の相談から試作まで進めます。' },
  { name: '少人数レッスン', price: 5500, details: '定員4名。各自の課題に取り組み、講師が順に助言します。' },
];

function replaceOnce(html, pattern, replacement) {
  let count = 0;
  const result = html.replace(pattern, (...args) => {
    count += 1;
    return typeof replacement === 'function' ? replacement(...args) : replacement;
  });
  if (count !== 1) throw new Error(`Expected one home course marker, found ${count}: ${pattern}`);
  return result;
}

function renderMenu() {
  const options = [...plans, {
    name: '受講後のオンライン個別フォロー（追加）',
    details: '受講者向けの30分。画面を共有しながら、つまずいたところを一緒に確認します。',
    price: 3300,
  }];
  const rows = options.map(({ name, details, price }) =>
    `<li><strong>${name}</strong><span>${details} <b style="white-space:nowrap">${price.toLocaleString('ja-JP')}</b></span></li>`
  ).join('');
  return `<details class="compact-course-details" open><summary>受け方と料金（1人分・税込・円）</summary><ul>${rows}</ul><p>1回ごとのお支払い。対面・オンラインは同じ料金です。</p></details>`;
}

function renderCard(original) {
  const art = original.match(/<img\b[^>]*>/)?.[0];
  const voices = original.match(/<details\b[^>]*id=["']voice-ai-agent["'][^>]*>[\s\S]*?<\/details>/)?.[0];
  if (!art || !voices) throw new Error('Course image or legacy testimonials missing');
  const previousVoices = voices.replace('受講された方の感想を見る', '改訂前のAIエージェント講習の感想を見る');
  return `<article class="compact-course-card offer-card" data-editorial-course="20261011" id="ai-solopreneur">${art}
<div class="editorial-course-lead">
  <div class="offer-role-row offer-role-row--course"><div class="offer-role-copy"><span class="offer-role-badge">学ぶ</span><span class="offer-role-note">持ち込み実習</span></div></div>
  <div class="compact-course-heading"><h3>${name}</h3></div>
  <div class="compact-course-meta"><strong>個別・少人数</strong><span>120分</span></div>
</div>
<div class="studio-course-body">
  <p class="course-booking-format">${title}</p>
  <p>${description}</p>
  <div class="compact-course-tail">
    ${renderMenu()}
    <details class="compact-course-details"><summary>120分の内容・参加方法・受講後フォロー</summary>
      <ul>
        <li><strong>一つ決める｜35分</strong><span>誰のどんな困りごとを扱うか、今日つくるものを決めます。</span></li>
        <li><strong>AIとつくる｜50分</strong><span>講師に相談しながら、自分でAIを動かして試作品を一つつくります。</span></li>
        <li><strong>次もできるようにする｜35分</strong><span>自分で直し、次に誰に見せるかと、反応を確かめる方法を決めます。</span></li>
        <li><strong>対面・オンライン</strong><span>対面は彦根のグッぼるカフェ。オンラインは画面共有で進めます。WindowsまたはMacのパソコンと相談したい仕事を一つご用意ください。AI初心者も参加できます。</span></li>
        <li><strong>受講後7日以内のLINE相談1件付き</strong><span>当日の課題について相談できます。</span></li>
      </ul>
    </details>
    ${previousVoices}
    <a class="offer-action compact-course-action" href="${contactAnchor}">受け方と日程を相談する →</a>
    <p class="compact-course-material-row"><a class="compact-course-material" href="/lectures/2026-04-ai-kihon.html">Codexの基礎資料を見る →</a></p>
  </div>
</div></article>`;
}

function completeCourseCard(html) {
  return replaceOnce(html, /<article\b[^>]*id="ai-solopreneur"[^>]*>[\s\S]*?<\/article>/g, (card) => {
    card = replaceOnce(card, /<details\b[^>]*><summary>受け方と料金[^<]*<\/summary>[\s\S]*?<\/details>/g, renderMenu);
    card = card.replace('5,500円〜</strong>', '個別・少人数</strong>')
      .replace('オンライン個別フォローは30分・3,300円（税込）で追加できます。', '');
    if (!card.includes(definition)) {
      const intro = `<p class="course-booking-format">${title}</p>`;
      card = replaceOnce(card, intro, intro + definition);
    }
    if (card.includes(privateBooking) && card.includes(followUpBooking)) return card;
    const group = '<a class="offer-action compact-course-action" href="#contact">少人数レッスンの日程を相談する →</a>';
    const privateLink = `<p class="compact-course-material-row"><a class="compact-course-material" href="${privateBooking}">マンツーマンをSquareで予約する →</a></p>`;
    const followUpLink = `<p class="compact-course-material-row"><a class="compact-course-material" href="${followUpBooking}">受講者向けオンライン個別フォローを予約する →</a></p>`;
    return replaceOnce(card, /<a class="offer-action compact-course-action" href="#contact">受け方と日程を相談する →<\/a>/g,
      group + privateLink + followUpLink);
  });
}

export function applyHomeSolopreneur(html) {
  return completeCourseCard(updateCourseCard(html))
    .replace('AIソロプレナー講習</span><small>120分・5,500円〜', 'AIソロプレナー講習</span><small>120分・個別と少人数')
    .replace("bookingMeta: '120分・5,500円〜'", "bookingMeta: '120分・個別と少人数'");
}

function updateCourseCard(html) {
  if (html.includes('id="ai-solopreneur"')) return html;
  html = replaceOnce(html, /<article\b[^>]*>(?:(?!<\/article>)[\s\S])*?id=["']voice-ai-agent["'][\s\S]*?<\/article>/g, renderCard);
  html = replaceOnce(html, /<a\b[^>]*sticky-cta-btn--agent[^>]*>[\s\S]*?<\/a>/g,
    `<a class="sticky-cta-btn sticky-cta-btn--agent" href="${courseAnchor}"><span>AIソロプレナー講習</span><small>120分・個別と少人数</small></a>`);
  html = html.replace('AI個別相談とAIエージェント講習の固定CTA', 'AI個別相談とAIソロプレナー講習の固定CTA');
  html = replaceOnce(html, /badge: 'AIエージェント講習',[\s\S]*?bookingUrl: '[^']+'/g,
    `badge: 'AIソロプレナー講習', title: '${title}',
        desc: '${description}',
        bookingMeta: '120分・個別と少人数',
        bookingLabel: 'AIソロプレナー講習の内容を見る',
        bookingUrl: '${courseAnchor}'`);
  html = replaceOnce(html, /<summary>AIエージェント講習では何を作りますか？<\/summary><p>[^<]*<\/p>/g,
    '<summary>AIソロプレナー講習では何を作りますか？</summary><p>実際の仕事を一つ持ち込み、AIへの依頼と確認を練習します。サービス案内や返信テンプレートなどの試作品と、次も自分で進める手順を持ち帰ります。</p>');
  return html.replace(/(<script\b[^>]*type=["']application\/ld\+json["'][^>]*>)([\s\S]*?)(<\/script>)/g, (full, open, raw, close) => {
    if (!raw.includes('#course-ai-agent')) return full;
    const data = JSON.parse(raw);
    const course = data['@graph']?.find(node => node['@id'] === 'https://aisoudan.net/#course-ai-agent' && node['@type'] === 'Course');
    if (!course || course.name !== `${oldName} 120分`) return full;
    const url = `https://aisoudan.net/${courseAnchor}`;
    Object.assign(course, { name, description, url, teaches: ['顧客の課題を一つ選ぶ', 'AIと試作品をつくる', '仕上がりを確認して自分で修正する'],
      offers: plans.map(plan => ({ '@type': 'Offer', name: plan.name, priceCurrency: 'JPY', price: String(plan.price), url })) });
    return open + JSON.stringify(data).replaceAll('<', '\\u003c') + close;
  });
}
