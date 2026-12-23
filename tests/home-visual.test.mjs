import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { applyVisualHome, featureWork } from '../scripts/home-visual.mjs';

const read = file => readFileSync(new URL('../deployment/home-refresh/' + file, import.meta.url), 'utf8');
const render = html => applyVisualHome(html, read('visual.css'), read('visual.js'));
const fixture = `<head></head><body>
  <div class="focus-hero-copy"><h1>彦根で個別でAIを学べる</h1><div class="focus-actions"><button>診断</button></div></div>
  <figure><figcaption>AIエージェント講習のイメージ</figcaption></figure>
  ${Array.from({length:7}, (_, n) => `<img class="compact-course-visual" src="/${n}.webp" alt="講座${n}">`).join('')}
  <section class='focus-block soft' id='lectures'></section>
  <div class='focus-faq'></div><a href="#booking">予約</a></body>`;

test('daily rebuild keeps one gallery, one film and the original controls', () => {
  const html = render(fixture);
  assert.equal(render(html), html);
  assert.equal(html.match(/id="visual-film"/g).length, 1);
  assert.equal(html.match(/class="visual-nav"/g).length, 1);
  assert.ok(html.includes('<h1>彦根で個別でAIを学べる</h1>'));
  assert.ok(html.includes('<button>診断</button>'));
  assert.ok(html.includes('<a href="#booking">予約</a>'));
  assert.ok(html.includes('src="/3.webp" alt="講座3"'));
  assert.ok(html.includes('href="/scroll-film/"'));
  assert.ok(html.includes('prefers-reduced-motion: reduce'));
  assert.ok(html.includes('loading="lazy"'));
});

test('a change to the course count requires checking image associations', () => {
  assert.throws(() => render(fixture.replace('compact-course-visual', 'other')), /course photographs/);
});

test('replace the previous fixed preview on a published baseline without duplicating the player', () => {
  const old = render(fixture)
    .replace(/<section class="focus-block" id="visual-film"[\s\S]*?<\/section>/,
      '<section id="visual-film"><canvas id="old-player"></canvas></section>')
    .replace(/<script id="visual-film-player"[^>]*><\/script>/, '');
  const html = render(old);
  assert.equal(render(html), html);
  assert.equal(html.match(/<scroll-film inline camera-print/g).length, 1);
  assert.equal(html.match(/src="\/scroll-film\/scroll-film.js/g).length, 1);
  assert.ok(html.includes('labels="講習|個別相談|サイト制作"'));
  assert.ok(html.includes('frames="/scroll-film/frames.webp"'));
  assert.ok(html.includes('photo="/design-system/studio/images/hero-workshop-800.webp"'));
  assert.ok(!html.includes('old-player'));
});

test('topic slides keep the primary service first and each action attached to its destination', () => {
  const start = fixture.replace('<figure>', '<figure id="hero-glass-art"><div class="hero-glass-surface"><img src="/hero.webp"></div>');
  const first = render(start);
  assert.equal(render(first), first);
  assert.equal(first.match(/class="hero-tour"/g).length, 1);
  assert.equal(first.match(/class="tour-slide"/g).length, 8);
  assert.equal(first.match(/inert aria-hidden="true"/g).length, 7);
  assert.equal(first.match(/data-src="[^"]+\.webp"/g).length, 7);
  assert.deepEqual([...first.matchAll(/class="tour-link" href="([^"]+)"/g)].map(m => m[1]),
    ['#individual-consultation', '#packages', '/ai-app-site/', '#all-works',
      '/blog/', '/lectures/', '#seven-day-courses', '#faq']);
  assert.ok(first.includes('仮運用中'));
  assert.ok(first.includes('src="/hero.webp"'));
});

test('upgrade an older published gallery without losing the lead, diagnoses or social navigation', () => {
  const input = fixture.replace('<div class="focus-hero-copy">', '<nav id="official-social"><a href="/social">SNS</a></nav><section id="top"><div class="focus-hero-copy">')
    .replace('<div class="focus-actions">', '<p class="focus-lead">紹介</p><ul class="focus-trust"></ul><div class="focus-actions">')
    .replace('<figure>', '<figure><div class="visual-frames"><img data-src="old.webp"></div><div class="visual-nav">old</div>')
    .replace('</figure>', '</figure></section>');
  const html = render(input);
  assert.equal(render(html), html);
  assert.ok(!html.includes('old.webp'));
  assert.equal(html.match(/id="official-social"/g).length, 1);
  assert.ok(html.indexOf('id="official-social"') > html.indexOf('class="tour-link"'));
  assert.ok(html.includes('<p class="focus-lead">紹介</p><ul class="focus-trust"></ul></div><div class="focus-actions">'));
});

test('featured portfolio follows its slug after a domain move and preserves the other sites', () => {
  const old = "<a class='pf-card' href='https://old.example'><img src='/img/portfolio/lab.jpg?v=abcdef' alt='Old site'></a>";
  const other = "<a class='pf-card' href='https://other.example'>Other</a>";
  const section = "<div id='works-carousel'>" + other + old + '</div>';
  const item = {name: 'Golf & Lab', url: 'https://golf.example', status: 'live', slug: 'lab',
    category: 'スポーツ施設', tech: ['Next.js', 'D1'], thumbnail: '/img/portfolio/lab.jpg'};
  const updated = featureWork(section, item);
  assert.equal(featureWork(updated, item), updated);
  assert.ok(updated.startsWith("<div id='works-carousel'><a class='pf-card' href='https://golf.example'"));
  assert.ok(updated.endsWith(other + '</div>'));
  assert.ok(updated.includes('Golf &amp; Labのサイト画面'));
  assert.ok(updated.includes('/img/portfolio/lab.jpg?v=abcdef'));
  assert.ok(!updated.includes('old.example'));
  for (const broken of [section.replace(old, ''), section + old, section.replace('other.example', 'golf.example')]) {
    assert.throws(() => featureWork(broken, item), /Expected one/);
  }
  assert.throws(() => featureWork(section, {...item, status: 'hidden'}), /Invalid/);
  assert.throws(() => featureWork(section, {...item, url: 'http://golf.example'}), /Invalid/);
});

test('the fourth slide displays the selected screenshot and leads to the full portfolio', () => {
  const shot = '/img/portfolio/trust-golf-lab-hikone.jpg?slide=abcdef';
  const build = source => applyVisualHome(source, read('visual.css'), read('visual.js'), shot);
  const html = build(fixture);
  assert.equal(build(html), html);
  assert.equal(html.split(shot).length, 2);
  assert.match(html, /トラストゴルフラボ彦根[\s\S]*?href="#all-works"/);
  assert.equal(html.match(/class="tour-slide"/g).length, 8);
});
test('home footer mirrors only official links once across daily builds', () => {
  const links = "<div class='social-links'><a href='https://x.com/example'>X</a></div>";
  const homepage = fixture.replace("<body>", "<body><section id='top'></section><nav id='official-social'>" + links + "</nav>")
    .replace("</body>", "<footer><div class='footer-copy'>©</div></footer></body>");
  const output = render(homepage);
  assert.equal(render(output), output);
  assert.equal(output.split(links).length, 3);
  assert.equal(output.match(/<footer><nav id="footer-social"[^>]+>(.*?)<\/nav>/)?.[1], links);
});
