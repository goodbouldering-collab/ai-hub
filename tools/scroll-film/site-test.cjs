// Run against the built, offline release with the same Playwright as photo-test.cjs.
// node tools/scroll-film/site-test.cjs [.current-release/public]
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const root = path.resolve(process.argv[2] || '.current-release/public');

async function check(browser, file, width, selector) {
  const page = await browser.newPage({ viewport: { width, height: 844 }, offline: true, reducedMotion: 'no-preference' });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const local = path.resolve(root, '.' + decodeURIComponent(url.pathname));
      if (url.hostname !== 'fixture.test' || !local.startsWith(root + path.sep) ||
          !fs.existsSync(local) || !fs.statSync(local).isFile()) return route.abort();
      return route.fulfill({ path: local, headers: { 'access-control-allow-origin': '*' } });
    });
    const source = fs.readFileSync(path.join(root, file), 'utf8');
    const base = new URL(file, 'https://fixture.test/').href;
    await page.setContent(source.replace(/<head>/i, '<head><base href="' + base + '">'));
    const picture = page.locator(selector).first();
    const scaleAt = async top => {
      await page.evaluate(top => window.scrollTo({ top, behavior: 'instant' }), top);
      await picture.evaluate(el => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      await page.waitForFunction(sel => document.querySelector(sel)?.hasAttribute('data-scroll-picture'), selector, { timeout: 3000 });
      return picture.evaluate(el => Number(getComputedStyle(el).scale));
    };
    await picture.scrollIntoViewIfNeeded({ timeout: 3000 });
    await page.waitForTimeout(900); // Initial reveal and staggered course entrances
    const y = await picture.evaluate(el => Math.max(0, Math.round(el.getBoundingClientRect().top + window.scrollY - 600)));
    const first = await scaleAt(y);
    const middle = await scaleAt(y + 215);
    const delta = Math.abs(first - middle);
    if (selector === '.hero-glass-surface') {
      assert.ok(middle - first >= .25, 'the hero should visibly zoom within the first 215px');
    } else if (selector.includes('compact-course')) {
      assert.ok(first - middle >= .14, 'the course scene should pull back to reveal the photo');
      assert.match(await picture.evaluate(el => getComputedStyle(el).clipPath), /^inset/);
    } else {
      assert.ok(delta > .001, 'scroll must change ' + selector);
      assert.ok(Math.max(first, middle) <= 1, 'never crop a diagram');
    }
    assert.ok(Math.abs(first - await scaleAt(y)) < 0.002, 'reverse must restore ' + selector);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    assert.equal(await page.locator('header [data-scroll-picture], form [data-scroll-picture], scroll-film [data-scroll-picture]').count(), 0);
    for (const mode of [{ reducedMotion: 'reduce' }, { reducedMotion: 'no-preference', media: 'print' }]) {
      await page.emulateMedia(mode);
      await page.waitForFunction(() => !document.querySelector('[data-scroll-picture]'), null, { timeout: 2000 });
    }
    assert.deepEqual(errors, []);
    console.log(width, file, selector, first, middle, 'PASS');
  } finally {
    await page.close();
  }
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    for (const width of [390, 1360]) {
      await check(browser, 'index.html', width, '.hero-glass-surface');
      await check(browser, 'index.html', width, '#packages .compact-course-visual');
      await check(browser, 'blog/2026-08-30-switchbot-ai-mind-clip.html', width, '.content-wrap figure img');
      await check(browser, 'lectures/2026-04-ai-kihon.html', width, 'main figure img');
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
