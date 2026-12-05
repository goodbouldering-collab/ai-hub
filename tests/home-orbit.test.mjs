import assert from 'node:assert/strict';
import test from 'node:test';
import { applyHomeOrbit } from '../scripts/home-orbit.mjs';

test('regeneration retains a single orbit and changes only the requested trust note', () => {
  const shell = "<div class='focus-hero-shell'>";
  const input = '<head></head>' + shell + "<img src='/original.jpg'><li>仕事を持ち込める</li></div>";
  const once = applyHomeOrbit(input, '.orbit {}');
  assert.equal(applyHomeOrbit(once, '.orbit {}'), once);
  assert.equal(once.replace(/<style[^>]*>.*?<\/style>/, '')
    .replace('<div class="home-orbit" aria-hidden="true"><i></i><i></i></div>', ''),
    input.replace('仕事を持ち込める', '仕事を持ち込めます'));
});
