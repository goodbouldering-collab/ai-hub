import fs from 'node:fs/promises';
import path from 'node:path';
import { applyArchiveHeader } from './archive-menu.mjs';
import { applyVisualHome, featureWork } from './home-visual.mjs';
import { applyHomeOrbit } from './home-orbit.mjs';
import { applyHomeSolopreneur } from './home-solopreneur.mjs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);

export const hash = value => createHash('sha256').update(value).digest('hex');
export async function hashes(directory) {
  const entries = await fs.readdir(directory, { recursive: true, withFileTypes: true });
  if (entries.some(x => !x.isFile() && !x.isDirectory())) throw Error('Invalid release entry');
  const files = entries.filter(x => x.isFile());
  const result = {};
  for (const file of files) {
    const full = path.join(file.parentPath, file.name);
    result[path.relative(directory, full).replaceAll('\\', '/')] = hash(await fs.readFile(full));
  }
  return result;
}
export function assertManifest(actual, expected) {
  const names = [...new Set([...Object.keys(actual), ...Object.keys(expected)])];
  const changed = names.filter(name => actual[name] !== expected[name]);
  if (changed.length) throw Error(`Unverified release assets: ${changed.join(', ')}`);
}
export async function updateCanonicalAssets(directory) {
  const formerOrigin = /https?:\/\/aiclimb\.aiclimb\.workers\.dev(?=[\s/"'<>?#]|$)/gi;
  const articleExtension = /(https:\/\/aisoudan\.net\/blog\/[^/\s"'<>?#]+)\.html(?=[\s"'<>?#]|$)/g;
  const files = await fs.readdir(directory, { recursive: true, withFileTypes: true });
  for (const file of files) {
    if (!file.isFile() || !(/\.(?:html|xml)$/.test(file.name) || file.name === 'robots.txt')) continue;
    const filename = path.join(file.parentPath, file.name);
    const original = await fs.readFile(filename, 'utf8');
    const updated = original.replace(formerOrigin, 'https://aisoudan.net').replace(articleExtension, '$1');
    if (updated !== original) await fs.writeFile(filename, updated, 'utf8');
  }
}
export function patchPortfolio(html) {
  const pattern = /<a class='pf-card'[^>]*href='https:\/\/minnanowa.net'[^>]*>.*?<\/a>/gs;
  const cards = html.match(pattern);
  if (cards?.length !== 1) throw Error('Expected exactly one minanowa card');
  const card = cards[0];
  const updated = card.replace(/\/img\/portfolio\/minanowa\.jpg(?:\?v=[^']*)?'/, "/img/portfolio/minanowa.jpg?v=20261117-v4'")
    .replace("<span class='pf-chip'>Vercel</span><span class='pf-chip'>Supabase</span>", "<span class='pf-chip'>Cloudflare Workers</span><span class='pf-chip'>D1</span><span class='pf-chip'>R2</span>");
  if (!updated.includes('minanowa.jpg?v=20261117-v4') || !updated.includes("<span class='pf-chip'>R2</span>")) throw Error('Unexpected portfolio markup');
  return html.replace(card, updated);
}
export async function assertLive(contract, request = fetch) {
  // Accept the verified predecessor or this exact release. A subsequent daily
  // publication requires rebasing the contract instead of silently rolling back.
  // A content revision can pin its immediate published version separately from
  // the older full snapshot used to reproduce the rest of the site.
  for (const name of contract.livePaths) {
    const url = new URL(name === 'index.html' ? '/' : `/${name}`, contract.url);
    const response = await request(url, { cache: 'no-store', signal: AbortSignal.timeout(30000) });
    if (!response.ok) throw Error(`Production unavailable: ${url} (${response.status})`);
    const digest = hash(Buffer.from(await response.arrayBuffer()));
    if (![contract.baselineAssets[name], contract.previousLiveAssets?.[name], contract.assets[name]].includes(digest)) {
      throw Error(`Production advanced: ${name}. Rebase the release before deploying.`);
    }
  }
}
export function refreshPortfolioImage(html, name, before, after) {
  const prefix = '/' + name + '?v=';
  const oldURL = prefix + before.slice(0, 12);
  const updatedURL = prefix + after.slice(0, 12);
  if (html.split(oldURL).length !== 2 || html.includes(updatedURL)) {
    throw Error('Expected exactly one published card for ' + name);
  }
  return html.replace(oldURL, updatedURL);
}
export const newsInputs = [
  'site/static/.well-known/poppy.json',
  'scripts/build_contact_paths.py', 'deployment/home-refresh/course-guide.mjs', 'deployment/home-refresh/consultation.css',
  'deployment/home-refresh/welcome.css',
  'site/static/design-system/studio/studio.js', 'site/static/design-system/studio/focused-ux.css',
  'site/static/design-system/studio/editorial.css', 'site/static/ai-kids/index.html',
  'deployment/home-refresh/visual.css', 'deployment/home-refresh/visual.js', 'scripts/home-visual.mjs',
  'site/scroll-film', 'deployment/home-refresh/orbit.css', 'scripts/home-orbit.mjs', 'scripts/archive-menu.mjs', 'core', 'config', 'site/templates/ai-news', 'scripts/build_ai_news_feature.py',
  'scripts/build_search_presence_release.py', 'scripts/verify_ai_news_feature.py',
  'content/daily-ai-news.json', 'content/ai-news', 'site/static/brand/brand.css',
  'content/blog/2026-12-01-artcraft-software-justice.md',
  'site/build_site.py', 'site/build_portal.py', 'site/public_navigation.py', 'site/blog_freshness.py',
  'site/static/img/blog-artcraft-20261201-scene-hero.webp',
  'site/static/img/blog-artcraft-20261201-scene-examples.webp',
  'site/static/img/blog-artcraft-20261201-scene-files.webp',
  'site/static/img/blog-artcraft-20261201-scene-cost.webp',
  'site/static/img/blog-artcraft-20261201-scene-freedom.webp',
  'content/blog/2026-12-01-artcraft-service-exit.md',
  'site/static/img/blog-artcraft-exit-hero.png',
  'site/static/img/blog-artcraft-exit-files.png',
  'site/static/img/blog-artcraft-exit-apps.png',
  'site/static/img/blog-artcraft-exit-check.png',
  'content/blog/2026-12-06-ai-booking-inquiry-reply.md',
  'site/static/img/blog-ai-reply-scene-hero.webp',
  'site/static/img/blog-ai-reply-scene-sort.webp',
  'site/static/img/blog-ai-reply-scene-memo.webp',
  'site/static/img/blog-ai-reply-scene-check.webp',
  'content/blog/2026-12-08-ai-agent-project-session.md',
  'site/static/img/editorial-cards',
  'site/static/img/blog-ai-agent-project-hero.webp',
  'site/static/img/blog-ai-agent-project-plan.webp',
  'site/static/img/blog-ai-agent-project-session.webp',
  'site/static/img/blog-ai-agent-project-repeat.webp',
  'content/blog/2026-12-14-ai-solopreneur-hongo.md',
  'content/blog/2026-12-14-chatgpt-basic-to-pro.md',
  'content/blog/2026-12-14-ai-or-agency.md',
  'content/blog/2026-12-14-codex-cloudflare.md',
  'content/blog/2026-12-24-meta-muse.md',
  ...['hero', 1, 2, 3, 4, 5].map(id => 'site/static/img/editorial-muse-' + id + '.webp'),
  'content/blog/2026-12-26-ai-coffee-green-tea.md',
  ...['hero', 1, 2, 3, 4, 5].map(id => 'site/static/img/editorial-coffeetea-' + id + '.webp'),
  'content/blog/2026-12-26-google-line-login-oidc.md',
  ...['hero', 1, 2].map(id => 'site/static/img/editorial-oidc-' + id + '.webp'),
  ...['hongo', 'guide', 'agency', 'pro'].flatMap(key =>
    ['hero', ...Array.from({length: {guide: 10, hongo: 3, agency: 6, pro: 5}[key]}, (_, i) => i + 1),
      ...(key === 'hongo' ? [] : ['thumb'])].map(name => 'site/static/img/editorial-' + key + '-' + name + '.webp')),
  'scripts/build_artcraft_blog_release.py',
  'site/static/img/portfolio',
  'site/static/design-system/studio/focused-ux.js',
  'deployment/meo-diagnosis/published-worker.mjs', 'deployment/current-release.json',
];
const pythonExecutable = () => process.env.PYTHON_EXECUTABLE || process.env.PYTHON || 'python';
export async function snapshotCommittedSource(root, directory, sha, run = execFileAsync) {
  const archive = path.join(directory, 'source.zip');
  const source = path.join(directory, 'source');
  await run('git', ['archive', '--format=zip', '--output', archive, sha, '--', ...newsInputs], { cwd: root });
  // Do not extract links or paths outside the new source directory, even if an
  // unexpected entry is introduced into a future committed archive.
  await run(pythonExecutable(), ['-c', `
import pathlib, stat, sys, zipfile
root = pathlib.Path(sys.argv[2]).resolve()
root.mkdir(exist_ok=False)
with zipfile.ZipFile(sys.argv[1]) as archive:
    for item in archive.infolist():
        name = pathlib.PurePosixPath(item.filename)
        if name.is_absolute() or '..' in name.parts or chr(92) in item.filename or ':' in item.filename:
            raise ValueError('Unsafe archive path: ' + item.filename)
        mode = item.external_attr >> 16
        if stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR):
            raise ValueError('Unsupported archive entry: ' + item.filename)
        target = (root / item.filename).resolve()
        if not target.is_relative_to(root):
            raise ValueError('Archive path escaped source')
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(archive.read(item))
`, archive, source], { cwd: root });
  return source;
}
export async function baselinePath(root, { baselineDirectory, baselineSourceSha }) {
  if (baselineSourceSha !== undefined &&
      (!/^[0-9a-f]{40}$/.test(baselineSourceSha) ||
       baselineDirectory !== '.current-release/baselines/' + baselineSourceSha + '/public')) {
    throw Error('Baseline revision and location disagree');
  }
  const directory = path.join(root, baselineDirectory);
  if (path.relative(await fs.realpath(root), await fs.realpath(directory)) !== path.normalize(baselineDirectory)) {
    throw Error('Invalid baseline directory');
  }
  return directory;
}
export async function prepare(root, { checkLive = true, request = fetch, run = execFileAsync, workingTree = false } = {}) {
  if (workingTree && checkLive) throw Error('Working-tree candidates require checkLive=false; never use them for deployment');
  let contract = JSON.parse(await fs.readFile(path.join(root, 'deployment/current-release.json'), 'utf8'));
  let sourceSha;
  if (contract.aiNews === true && !workingTree) {
    sourceSha = (await run('git', ['rev-parse', 'HEAD'], { cwd: root })).stdout.trim();
    contract = JSON.parse((await run('git', ['show', `${sourceSha}:deployment/current-release.json`], { cwd: root, maxBuffer: 10 * 1024 * 1024 })).stdout);
    if (contract.aiNews !== true) throw Error('Commit the daily release contract before preparing deployment');
  }
  // Reuse a published build only at its pinned revision and with every byte verified.
  const baseline = await baselinePath(root, contract);
  const output = path.join(root, '.current-release/public');
  assertManifest(await hashes(baseline), contract.baselineAssets);
  let temporary;
  try {
    let home, photo, candidate;
    let generated = baseline;
    let source = root;
    if (contract.aiNews === true) {
      temporary = await fs.mkdtemp(path.join(root, '.current-release-build-'));
      if (!workingTree) source = await snapshotCommittedSource(root, temporary, sourceSha, run);
      generated = path.join(temporary, 'public');
    }
    const worker = await fs.readFile(path.join(source, 'deployment/meo-diagnosis/published-worker.mjs'));
    // Git uses LF while an existing Windows checkout can use CRLF.
    if (hash(worker.toString('utf8').replaceAll('\r\n', '\n')) !== contract.workerSha256) throw Error('Worker changed; rebase release contract');
    if (contract.aiNews === true) {
      await run(pythonExecutable(), [
        path.join(source, 'scripts/build_ai_news_feature.py'),
        '--base-assets', baseline, '--output', generated,
        contract.publishedNewsShell === true ? '--published-shell' : '--preserve-baseline-presentation',
      ], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
      if (contract.publishedNewsShell !== true) {
        // The approved article is rebuilt from the same immutable source snapshot.
        // On later daily releases it is overlaid idempotently, never discovered
        // from unrelated draft files in the working tree.
        let hasArtCraftArticle = false;
        try {
          await fs.access(path.join(source, 'content/blog/2026-12-01-artcraft-software-justice.md'));
          hasArtCraftArticle = true;
        } catch (error) {
          if (error.code !== 'ENOENT') throw error;
        }
        if (hasArtCraftArticle) await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        if (contract.url === 'https://aisoudan.net') await updateCanonicalAssets(generated);
        if (contract.homeOrbit === true) {
          const homeFile = path.join(generated, 'index.html');
          const orbitCss = await fs.readFile(path.join(source, 'deployment/home-refresh/orbit.css'), 'utf8');
          await fs.writeFile(homeFile, applyHomeOrbit(await fs.readFile(homeFile, 'utf8'), orbitCss));
        }
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['img/editorial-pro-hero.webp']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--codex-cloudflare'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['img/editorial-hongo-hero.webp']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--hongo'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['img/editorial-guide-hero.webp']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--chatgpt-guide'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['img/editorial-agency-hero.webp']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--ai-or-agency'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['blog/2026-12-24-meta-muse.html']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--meta-muse'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['blog/2026-12-26-ai-coffee-green-tea.html']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--solo-coffee'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.publishedNewsShell === true && !contract.baselineAssets['blog/2026-12-26-google-line-login-oidc.html']) {
        await run(pythonExecutable(), [path.join(source, 'scripts/build_artcraft_blog_release.py'),
          '--public', generated, '--login-oidc'], { cwd: source, maxBuffer: 10 * 1024 * 1024 });
        await updateCanonicalAssets(generated);
      }
      if (contract.homeSolopreneur === true) {
        const homeFile = path.join(generated, 'index.html');
        await fs.writeFile(homeFile, applyHomeSolopreneur(await fs.readFile(homeFile, 'utf8')));
      }
      if (contract.publishedNewsShell === true) {
        const home = await fs.readFile(path.join(generated, 'index.html'), 'utf8');
        // The early SwitchBot article still used the legacy generated drawer.
        for (const key of ['blog/index.html', 'blog/2026-08-30-switchbot-ai-mind-clip.html']) {
          if (!contract.baselineAssets[key]) continue;
          const archive = path.join(generated, key);
          await fs.writeFile(archive, applyArchiveHeader(home, await fs.readFile(archive, 'utf8')));
        }
      }
      if (contract.scrollFilm) {
        const dest = path.join(generated, 'scroll-film');
        await fs.mkdir(dest, {recursive: true});
        for (const file of ['index.html', 'scroll-film.js', 'prompt.txt', 'camera.mp4',
                            'lake.webp', 'poster.webp', 'final.webp', 'frames.webp', 'scroll-film.zip']) {
          const src = path.join(source, 'site/scroll-film', file);
          const target = path.join(dest, file);
          if (/\.(html|js|txt)$/.test(file)) {
            await fs.writeFile(target, (await fs.readFile(src, 'utf8')).replaceAll('\r\n', '\n'));
          } else {
            await fs.copyFile(src, target);
          }
        }
      }
      if (contract.visualHome === true) {
        const file = path.join(generated, 'index.html');
        const read = async name => (await fs.readFile(path.join(source, 'deployment/home-refresh', name), 'utf8'))
          .replaceAll('\r\n', '\n');
        let html = await fs.readFile(file, 'utf8');
        let featured;
        if (contract.featuredPortfolio) {
          const slug = contract.featuredPortfolio;
          const { stdout } = await run(pythonExecutable(), ['-c', `
import json, sys, yaml
with open(sys.argv[1], encoding='utf-8') as source:
    [item] = [i for i in yaml.safe_load(source)['portfolio'] if i.get('slug') == sys.argv[2]]
print(json.dumps(item))
`, path.join(source, 'config/portfolio.yaml'), slug], { cwd: source });
          const item = JSON.parse(stdout);
          html = featureWork(html, item);
          const digest = contract.assets[item.thumbnail.slice(1)];
          featured = item.thumbnail + '?slide=' + digest.slice(0, 12);
        }
        await fs.writeFile(file, applyVisualHome(html,
          await read('visual.css'), await read('visual.js'), featured));
      }
      // The picture player is shared by the public pages. Preserve article bytes
      // and include the separate kids landing page in the same release snapshot.
      if (contract.scrollPictures === true) {
        for (const name of ['design-system/studio/studio.js', 'design-system/studio/focused-ux.css', 'design-system/studio/editorial.css', 'ai-kids/index.html']) {
          const content = await fs.readFile(path.join(source, 'site/static', name), 'utf8');
          await fs.writeFile(path.join(generated, name), content.replaceAll('\r\n', '\n'));
        }
      }
      // Only replace portfolio files whose content changed in this release.
      // Other images stay byte-identical to the verified production baseline.
      for (const [name, digest] of Object.entries(contract.assets)) {
        if (/^img\/portfolio\/(?:[a-z0-9-]+\.jpg|manifest\.json)$/.test(name)
          && digest !== contract.baselineAssets[name]) {
          const input = path.join(source, 'site/static', name);
          const target = path.join(generated, name);
          if (name.endsWith('.json')) {
            await fs.writeFile(target, (await fs.readFile(input, 'utf8')).replaceAll('\r\n', '\n'));
          } else {
            await fs.copyFile(input, target);
            if (contract.publishedNewsShell === true) {
              const homepage = path.join(generated, 'index.html');
              const html = await fs.readFile(homepage, 'utf8');
              await fs.writeFile(homepage, refreshPortfolioImage(html, name, contract.baselineAssets[name], digest));
            }
          }
        }
      }
      if (contract.visualHome === true && contract.url === 'https://aisoudan.net') {
        const dailyOnly = contract.dailyOnlyBaseline && contract.dailyOnlyBaseline === contract.baselineSourceSha;
        await run(pythonExecutable(), [path.join(source, 'scripts/build_contact_paths.py'), generated, baseline,
          ...(dailyOnly ? ['--daily-only'] : [])],
          {cwd: source, maxBuffer: 10 * 1024 * 1024});
      }
      const poppy = '.well-known/poppy.json';
      await fs.mkdir(path.join(generated, '.well-known'), { recursive: true });
      await fs.copyFile(path.join(source, 'site/static', poppy), path.join(generated, poppy));
      candidate = await hashes(generated);
    } else {
      home = Buffer.from(patchPortfolio(await fs.readFile(path.join(baseline, 'index.html'), 'utf8')));
      photo = await fs.readFile(path.join(root, 'site/static/img/portfolio/minanowa.jpg'));
      candidate = { ...contract.baselineAssets, 'index.html': hash(home), 'img/portfolio/minanowa.jpg': hash(photo) };
    }
    // Validate every generated byte before accepting production or touching output.
    assertManifest(candidate, contract.assets);
    if (checkLive) await assertLive(contract, request);
    if (sourceSha && (await run('git', ['rev-parse', 'HEAD'], { cwd: root })).stdout.trim() !== sourceSha) {
      throw Error('HEAD advanced during release preparation');
    }
    try { assertManifest(await hashes(output), contract.assets); }
    catch (error) {
      if (error.code !== 'ENOENT') throw error;
      await fs.mkdir(output, { recursive: true });
      await fs.cp(generated, output, { recursive: true });
      if (contract.aiNews !== true) {
        await fs.writeFile(path.join(output, 'index.html'), home);
        await fs.writeFile(path.join(output, 'img/portfolio/minanowa.jpg'), photo);
      }
    }
    assertManifest(await hashes(output), contract.assets);
    const changed = Object.keys(candidate).filter(name => candidate[name] !== contract.baselineAssets[name]);
    console.log(JSON.stringify({ assets: Object.keys(candidate).length, changed, liveChecked: checkLive, workerSha256: contract.workerSha256, sourceSha, workingTree }));
  } finally {
    if (temporary) {
      if (path.dirname(path.resolve(temporary)) !== path.resolve(root)) throw Error('Temporary release directory escaped root');
      await fs.rm(temporary, { recursive: true, force: true });
    }
  }
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const workingTree = process.argv.includes('--candidate-working-tree');
  await prepare(path.resolve(import.meta.dirname, '..'), { workingTree, checkLive: !workingTree });
}
