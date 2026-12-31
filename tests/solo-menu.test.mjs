import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {applyHomeSolopreneur} from '../scripts/home-solopreneur.mjs';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
const release = JSON.parse(read('deployment/current-release.json'));
const original = read(release.baselineDirectory + '/index.html');

test('one personal consultation keeps the bookmarks, feedback and optional follow-up', () => {
  const html = applyHomeSolopreneur(original);
  assert.equal(applyHomeSolopreneur(html), html);
  const card = html.match(/<article\b[^>]*id="individual-consultation"[\s\S]*?<\/article>/)[0];
  assert.equal(html.match(/id="ai-solopreneur"/g).length, 1);
  assert.match(card, /id="ai-solopreneur"/);
  assert.match(card, /受講人数.*お一人.*8,800円.*120分/s);
  assert.match(card, /AIソロプレナー.*紹介文.*SNS投稿/s);
  assert.match(card, /voice-ai-agent.*voice-ai-consultation/s);
  assert.match(card, /UOFN7LW43END4VIF7QLDLFET.*別料金・30分 3,300円/s);
  assert.equal(card.match(/\/TO3XHZT6XP3OM4QBDYMW7TZP/g).length, 1);
  assert.match(card, /家庭教師のように気軽に頼ってください/);
  assert.doesNotMatch(html, /家庭教師(?!のように)|個別・少人数|NMXWR7EIKYCQLD3VF4QJPHV5|少人数レッスン/);
});

test('published course data and diagnostic links have one price and booking destination', () => {
  const home = read('.current-release/public/index.html');
  assert.doesNotMatch(home, /AIソロプレナー講習|#course-ai-agent|5,500円|NMXWR7EIKYCQLD3VF4QJPHV5/);
  assert.match(home, /講習・相談・制作の全6メニュー/);
  assert.match(home, /個別相談はお一人120分・8,800円/);
  assert.doesNotMatch(home, /内容により2〜3時間|全7メニュー/);
  const data = [...home.matchAll(/<script\b[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/g)]
    .flatMap(m => JSON.parse(m[1])['@graph'] || []);
  const courses = data.filter(i => i['@id']?.endsWith('#course-ai-individual'));
  assert.equal(courses.length, 1);
  const [course] = courses;
  assert.equal(course.name, 'AI個別相談120分｜AI時代のなんでも相談');
  assert.match(course.description, /家庭教師のように/);
  assert.equal(course.timeRequired, 'PT2H');
  assert.equal(course.offers.price, '8800');
  assert.match(course.offers.url, /\/TO3XHZT6XP3OM4QBDYMW7TZP$/);
  assert.ok(course.teaches.some(s => s.includes('試作')));
});
