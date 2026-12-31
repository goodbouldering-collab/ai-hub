const title = 'AI個別相談120分｜AI時代のなんでも相談';
const summary = '「ここだけ教えて」と、家庭教師のように気軽に頼ってください。ChatGPTの開き方から、一人で始める事業の相談まで。返信文やサービスの案内を一緒に作り、次は自分でできるように手順を持ち帰れます。';
const solo = '<li id="ai-solopreneur-definition"><strong>一人で事業を育てる方へ</strong><span>AIを仕事の相棒にする「AIソロプレナー」の実習もできます。伝えたい相手を決め、サービスの紹介文やSNS投稿を作り、反応を見て次に何を試すかまで一緒に考えます。</span></li>';
const follow = 'https://book.squareup.com/appointments/zymaszkc9pdwq2/location/LWJNMP7EAN4GS/services/UOFN7LW43END4VIF7QLDLFET';

function once(html, pattern, replacement) {
  const matches = [...html.matchAll(pattern)];
  if (matches.length !== 1) throw Error('Expected one consultation marker: ' + pattern);
  return html.replace(pattern, replacement);
}

// The immutable release baseline has two cards. Keep the old deep link and
// the original course feedback without creating a second booking choice.
export function applyHomeSolopreneur(html) {
  html = html
    .replace('講習・相談・制作の全7メニュー', '講習・相談・制作の全6メニュー')
    .replace('講習・個別相談を選ぶ', '1対1で相談する')
    .replace('内容により2〜3時間が目安。延長は当日の空き状況に応じて相談可。表示料金は基本時間分です。', '個別相談はお一人120分・8,800円です。延長をご希望の場合は、当日の空き状況を講師にお尋ねください。');
  if (html.includes('data-merged-consultation') && !/<article\b[^>]*id="ai-solopreneur"/.test(html)) return html;
  let feedback;
  html = once(html, /<article\b[^>]*\bid="ai-solopreneur"[^>]*>[\s\S]*?<\/article>/g, card => {
    feedback = card.match(/<details\b[^>]*\bid="voice-ai-agent"[^>]*>[\s\S]*?<\/details>/)?.[0];
    if (!feedback || !card.includes(follow)) throw Error('Check the existing feedback and follow-up service');
    return '';
  });
  html = once(html, /<article\b[^>]*\bid="individual-consultation"[^>]*>[\s\S]*?<\/article>/g, card => {
    if (!card.includes('/TO3XHZT6XP3OM4QBDYMW7TZP')) throw Error('Unexpected consultation service');
    card = once(card, /(<article\b[^>]*>)<img /g, '$1<img id="ai-solopreneur" data-merged-consultation ');
    card = once(card, /(<p class="course-booking-format">[^<]*<\/p>)<p>[^<]*<\/p>/g, '$1<p>' + summary + '</p>');
    card = once(card, /<li><strong>参加方法<\/strong>/g, solo + '$&');
    const extra = '<p><a class="compact-course-material" href="' + follow + '">受講後のオンラインフォローを予約する（別料金・30分 3,300円） →</a></p>';
    return once(card, /<\/ul><\/details><details\b[^>]*id="voice-ai-consultation"/g,
      match => match.replace('</ul>', '</ul>' + extra + feedback));
  });
  html = html.replace('AIソロプレナー講習では何を作りますか？', '自分の事業で使うものも一緒に作れますか？');
  return html.replace(/(<script\b[^>]*type=["']application\/ld\+json["'][^>]*>)([\s\S]*?)(<\/script>)/g, (full, open, raw, close) => {
    if (!raw.includes('#course-ai-agent')) return full;
    const data = JSON.parse(raw);
    const byId = id => item => item['@id'] === 'https://aisoudan.net/#course-ai-' + id;
    const current = data['@graph'].find(byId('individual'));
    const former = data['@graph'].find(byId('agent'));
    if (!current || !former || current.offers.price !== '8800') throw Error('Check the consultation offer');
    Object.assign(current, { name: title, description: summary, url: 'https://aisoudan.net/#individual-consultation',
      teaches: [...new Set([...current.teaches, ...former.teaches])] });
    data['@graph'] = data['@graph'].filter(item => item !== former);
    return open + JSON.stringify(data).replaceAll('<', '\\u003c') + close;
  });
}
