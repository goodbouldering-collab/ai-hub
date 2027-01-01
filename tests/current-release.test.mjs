import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
const execute = promisify(execFile);
import { baselinePath, refreshPortfolioImage, assertLive, assertManifest, hash, hashes, patchPortfolio, prepare, newsInputs, snapshotCommittedSource } from '../scripts/prepare_current_release.mjs';

test('refuse missing, additional or changed baseline assets', () => {
  for (const actual of [{}, { a: 'x', b: 'y' }, { a: 'y' }]) assert.throws(() => assertManifest(actual, { a: 'x' }));
  assertManifest({ a: 'x' }, { a: 'x' });
});
test('block a newer live news article, accept previous and current release', async () => {
  const contract = { url: 'https://example.com', livePaths: ['ai-news/index.html'], baselineAssets: { 'ai-news/index.html': hash('before') }, assets: { 'ai-news/index.html': hash('after') } };
  contract.previousLiveAssets = { 'ai-news/index.html': hash('immediate predecessor') };
  for (const body of ['before', 'immediate predecessor', 'after']) await assertLive(contract, async () => new Response(body));
  await assert.rejects(assertLive(contract, async () => new Response('newer article')), /Production advanced/);
  await assert.rejects(assertLive(contract, async () => new Response('', { status: 503 })), /unavailable/);
});
test('change only the existing card, preserve unrelated news and avoid duplicates', () => {
  const card = "<a class='pf-card' href='https://minnanowa.net'><img src='/img/portfolio/minanowa.jpg'><span class='pf-chip'>Vercel</span><span class='pf-chip'>Supabase</span></a>";
  const result = patchPortfolio(`LATEST NEWS${card}OTHER CARDS`);
  assert.ok(result.startsWith('LATEST NEWS'));
  assert.ok(result.endsWith('OTHER CARDS'));
  assert.ok(result.includes('Cloudflare Workers'));
  assert.equal(patchPortfolio(result), result);
  assert.throws(() => patchPortfolio(card + card), /exactly one/);
  assert.throws(() => patchPortfolio('missing'), /exactly one/);
});

async function releaseFixture(t, aiNews = true, artCraft = false) {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'ai-news-release-test-'));
  t.after(async () => {
    assert.equal(path.dirname(path.resolve(root)), path.resolve(os.tmpdir()));
    await fs.rm(root, { recursive: true, force: true });
  });
  const baseline = path.join(root, 'baseline');
  await fs.mkdir(path.join(baseline, 'img/portfolio'), { recursive: true });
  await fs.writeFile(path.join(baseline, 'index.html'), aiNews ? 'previous home' : "<a class='pf-card' href='https://minnanowa.net'><img src='/img/portfolio/minanowa.jpg'><span class='pf-chip'>Vercel</span><span class='pf-chip'>Supabase</span></a>");
  await fs.writeFile(path.join(baseline, 'img/portfolio/minanowa.jpg'), 'old photo');
  await fs.mkdir(path.join(root, 'deployment/meo-diagnosis'), { recursive: true });
  await fs.writeFile(path.join(root, 'deployment/meo-diagnosis/published-worker.mjs'), 'worker\r\n');
  const baselineAssets = await hashes(baseline);
  const home = aiNews ? 'new daily home' : patchPortfolio(await fs.readFile(path.join(baseline, 'index.html'), 'utf8'));
  const assets = { ...baselineAssets, 'index.html': hash(home) };
  await fs.mkdir(path.join(root, 'site/static/img/portfolio'), { recursive: true });
  await fs.writeFile(path.join(root, 'site/static/img/portfolio/minanowa.jpg'), 'new photo');
  assets['img/portfolio/minanowa.jpg'] = hash('new photo');
  const poppy = JSON.stringify({ protocol_version: '1.0', organization: { name: 'Test', domain: 'example.com' }, web: {} });
  if (aiNews) assets['.well-known/poppy.json'] = hash(poppy);
  const contract = { ...(aiNews ? { aiNews: true } : {}), baselineDirectory: 'baseline', baselineAssets, assets, workerSha256: hash('worker\n'), url: 'https://example.com', livePaths: ['index.html'] };
  await fs.writeFile(path.join(root, 'deployment/current-release.json'), JSON.stringify(contract));
  if (aiNews) {
    for (const name of newsInputs) {
      const target = path.join(root, name);
      try { await fs.access(target); continue; } catch {}
      if (path.extname(name)) {
        await fs.mkdir(path.dirname(target), { recursive: true });
        await fs.writeFile(target, 'committed input');
      } else {
        await fs.mkdir(target, { recursive: true });
        await fs.writeFile(path.join(target, 'fixture.txt'), 'committed input');
      }
    }
    await fs.writeFile(path.join(root, 'site/templates/ai-news/home.html'), 'committed template');
    const poppyInput = path.join(root, 'site/static/.well-known/poppy.json');
    await fs.writeFile(poppyInput, poppy);
    await execute('git', ['init', '-q'], { cwd: root });
    await execute('git', ['add', '--', ...newsInputs], { cwd: root });
    await execute('git', ['-c', 'user.name=Release Test', '-c', 'user.email=release-test@example.invalid', 'commit', '-qm', 'test committed source'], { cwd: root });
    await fs.writeFile(path.join(root, 'site/templates/ai-news/home.html'), 'unrelated dirty template');
    await fs.writeFile(path.join(root, 'site/static/img/portfolio/minanowa.jpg'), 'unrelated dirty photo');
    await fs.writeFile(poppyInput, 'unrelated dirty metadata');
    await fs.writeFile(path.join(root, 'core/untracked.py'), 'must not be included');
  }
  const run = async (executable, args, options) => {
    if (executable === 'git' || args[0] === '-c') return execute(executable, args, options);
    assert.equal(executable, process.env.PYTHON_EXECUTABLE || process.env.PYTHON || 'python');
    assert.equal(path.basename(options.cwd), 'source');
    if (args[0] === path.join(options.cwd, 'scripts/build_artcraft_blog_release.py')) {
      assert.equal(args[1], '--public');
      assert.equal(await fs.readFile(path.join(options.cwd, 'content/blog/2026-12-01-artcraft-software-justice.md'), 'utf8'), 'committed input');
      return { stdout: '{}' };
    }
    assert.equal(args[0], path.join(options.cwd, 'scripts/build_ai_news_feature.py'));
    assert.equal(await fs.readFile(path.join(options.cwd, 'site/templates/ai-news/home.html'), 'utf8'), 'committed template');
    await assert.rejects(fs.access(path.join(options.cwd, 'core/untracked.py')), { code: 'ENOENT' });
    assert.equal(args[1], '--base-assets');
    assert.equal(args[2], baseline);
    assert.equal(args[3], '--output');
    assert.equal(args[5], '--preserve-baseline-presentation');
    const generated = args[4];
    await assert.rejects(fs.access(generated), { code: 'ENOENT' });
    await fs.cp(baseline, generated, { recursive: true });
    await fs.writeFile(path.join(generated, 'index.html'), home);
    return { stdout: '{}' };
  };
  return { root, run, contract, output: path.join(root, '.current-release/public') };
}

test('daily mode builds from verified baseline, validates all files and is repeatable', async t => {
  const fixture = await releaseFixture(t);
  let requests = 0;
  const request = async () => { requests++; return new Response('previous home'); };
  await prepare(fixture.root, { run: fixture.run, request });
  await prepare(fixture.root, { run: fixture.run, request });
  assert.equal(requests, 2);
  assertManifest(await hashes(fixture.output), fixture.contract.assets);
  assert.ok(!(await fs.readdir(fixture.root)).some(name => name.startsWith('.current-release-build-')));
});

test('daily mode overlays only the approved article from the committed snapshot', async t => {
  const fixture = await releaseFixture(t, true, true);
  await fs.writeFile(path.join(fixture.root, 'content/blog/2026-12-01-artcraft-software-justice.md'), 'unrelated dirty article');
  let overlays = 0;
  const run = async (...args) => {
    if (args[1][0].endsWith('build_artcraft_blog_release.py')) overlays++;
    return fixture.run(...args);
  };
  await prepare(fixture.root, { run, checkLive: false });
  assert.equal(overlays, 1);
  assertManifest(await hashes(fixture.output), fixture.contract.assets);
});

test('daily mode rejects unexpected generated assets before output or production checks', async t => {
  const fixture = await releaseFixture(t);
  const run = async (...args) => {
    const result = await fixture.run(...args);
    if (args[1].includes('--base-assets')) await fs.writeFile(path.join(args[1][4], 'unrelated.txt'), 'unverified');
    return result;
  };
  await assert.rejects(prepare(fixture.root, { run, request: () => assert.fail('must validate first') }), /Unverified release assets/);
  await assert.rejects(fs.access(fixture.output), { code: 'ENOENT' });
  assert.ok(!(await fs.readdir(fixture.root)).some(name => name.startsWith('.current-release-build-')));
});

test('daily mode blocks advanced production and preserves mismatching existing output', async t => {
  const fixture = await releaseFixture(t);
  await assert.rejects(prepare(fixture.root, { run: fixture.run, request: async () => new Response('newer release') }), /Production advanced/);
  await assert.rejects(fs.access(fixture.output), { code: 'ENOENT' });
  await fs.mkdir(fixture.output, { recursive: true });
  await fs.writeFile(path.join(fixture.output, 'index.html'), 'do not overwrite');
  const before = await hashes(fixture.output);
  await assert.rejects(prepare(fixture.root, { run: fixture.run, checkLive: false }), /Unverified release assets/);
  assert.deepEqual(await hashes(fixture.output), before);
});

test('contracts without aiNews keep the existing portfolio build and do not invoke Python', async t => {
  const fixture = await releaseFixture(t, false);
  await prepare(fixture.root, { checkLive: false, run: () => assert.fail('portfolio must not run Python') });
  assertManifest(await hashes(fixture.output), fixture.contract.assets);
});

test('working-tree candidate mode cannot enable the deployment live guard', async () => {
  await assert.rejects(prepare('unused', { workingTree: true }), /require checkLive=false/);
});

test('daily mode reads the committed contract instead of dirty release settings', async t => {
  const fixture = await releaseFixture(t);
  await fs.writeFile(path.join(fixture.root, 'deployment/current-release.json'), JSON.stringify({ ...fixture.contract, assets: {} }));
  await prepare(fixture.root, { run: fixture.run, checkLive: false });
  assertManifest(await hashes(fixture.output), fixture.contract.assets);
});

test('committed source extraction rejects traversal and symbolic links', async t => {
  const fixture = await releaseFixture(t);
  for (const kind of ['traversal', 'symlink']) {
    const directory = await fs.mkdtemp(path.join(fixture.root, 'unsafe-archive-'));
    const run = async (executable, args, options) => {
      if (executable !== 'git') return execute(executable, args, options);
      await execute(process.env.PYTHON_EXECUTABLE || process.env.PYTHON || 'python', ['-c', `
import sys, zipfile, stat
with zipfile.ZipFile(sys.argv[1], 'w') as z:
    i=zipfile.ZipInfo('../escaped' if sys.argv[2]=='traversal' else 'link')
    i.create_system=3
    i.external_attr=((stat.S_IFLNK if sys.argv[2]=='symlink' else stat.S_IFREG) | 0o644) << 16
    z.writestr(i, 'outside')
`, args[3], kind], options);
      return { stdout: '' };
    };
    await assert.rejects(snapshotCommittedSource(fixture.root, directory, 'HEAD', run), /Unsafe archive path|Unsupported archive entry/);
    await assert.rejects(fs.access(path.join(directory, 'escaped')), { code: 'ENOENT' });
  }
});

test('published shell updates only the existing portfolio picture and rejects stale references', () => {
  const name = 'img/portfolio/minanowa.jpg';
  const from = hash('old'), to = hash('new');
  const before = 'latest news /' + name + '?v=' + from.slice(0, 12) + ' /another.jpg';
  assert.equal(refreshPortfolioImage(before, name, from, to), before.replace(from.slice(0, 12), to.slice(0, 12)));
  for (const html of [before + before, 'other', before.replace(from.slice(0, 12), 'different')]) {
    assert.throws(() => refreshPortfolioImage(html, name, from, to), /exactly one/);
  }
});

test('the cached public build must match its exact source revision and manifest', async t => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'ai-baseline-test-'));
  t.after(async () => {
    assert.equal(path.dirname(path.resolve(root)), path.resolve(os.tmpdir()));
    await fs.rm(root, { recursive: true, force: true });
  });
  const sha = 'a'.repeat(40);
  const contract = { baselineSourceSha: sha, baselineDirectory: '.current-release/baselines/' + sha + '/public' };
  const directory = path.join(root, contract.baselineDirectory);
  await fs.mkdir(directory, { recursive: true });
  assert.equal(await baselinePath(root, contract), directory);
  for (const wrong of ['b'.repeat(40), 'not-a-revision', '../public']) {
    await assert.rejects(baselinePath(root, { ...contract, baselineSourceSha: wrong }), /revision and location/);
  }
  const expected = { 'index.html': hash('approved') };
  await fs.writeFile(path.join(directory, 'index.html'), 'changed');
  const actual = await hashes(directory);
  assert.throws(() => assertManifest(actual, expected), /Unverified release assets/);
});
