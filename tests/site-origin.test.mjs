import assert from 'node:assert/strict';
import test from 'node:test';
import worker, { withPublicSiteOrigin } from '../deployment/meo-diagnosis/site-origin.mjs';

const oldSite = 'https://aiclimb.aiclimb.workers.dev';
const newSite = 'https://aisoudan.net';
const paths = ['/', '/sitemap.xml', '/robots.txt', '/ai-news/', '/blog/entry.html?source=a%2Fb'];

test('permanently redirects old public pages and preserves query encoding', async () => {
  for (const path of paths) {
    for (const method of ['GET', 'HEAD']) {
      const response = await worker.fetch(new Request(oldSite + path, { method }));
      assert.equal(response.status, 301);
      assert.equal(response.headers.get('location'), newSite + path.replace('entry.html', 'entry'));
    }
  }
  const response = await worker.fetch(new Request(oldSite + '//elsewhere.example/file'));
  assert.equal(new URL(response.headers.get('location')).hostname, 'aisoudan.net');
});

test('new host and existing operational endpoints reach the existing worker', async () => {
  const app = withPublicSiteOrigin({ fetch: (request) => new Response(request.url) });
  for (const url of [
    newSite + '/blog/entry',
    oldSite + '/admin/login',
    oldSite + '/api/stripe/webhook',
    oldSite + '/watch',
    oldSite + '/ops/status',
    oldSite + '/health',
  ]) {
    const response = await app.fetch(new Request(url));
    assert.equal(response.status, 200);
    assert.equal(await response.text(), url);
  }
});
