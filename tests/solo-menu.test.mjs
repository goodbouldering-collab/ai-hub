import assert from 'node:assert/strict';
import test from 'node:test';
import {applyHomeSolopreneur} from '../scripts/home-solopreneur.mjs';

test('Existing course cards show descriptions before prices and retain booking links', () => {
  const html = `<article id="ai-solopreneur"><p class="course-booking-format">あなたの仕事が、そのまま教材です。</p>
    <details open><summary>受け方と料金（税込）</summary></details>
    <a class="offer-action compact-course-action" href="#contact">受け方と日程を相談する →</a></article>`;
  const out = applyHomeSolopreneur(html);
  assert.equal(applyHomeSolopreneur(out), out);
  assert.match(out, /1人分・税込・円/);
  assert.match(out, /マンツーマンレッスン.*1対1.*8,800.*少人数レッスン.*定員4名.*5,500.*個別フォロー.*30分.*3,300/);
  assert.doesNotMatch(out, /[0-9]円/);
  for (const id of ['#contact', 'NMXWR7EIKYCQLD3VF4QJPHV5', 'UOFN7LW43END4VIF7QLDLFET']) assert.ok(out.includes(id));
});
