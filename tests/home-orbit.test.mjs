import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { applyHomeOrbit } from '../scripts/home-orbit.mjs';

test('removes a previously published orbit and preserves the hero image, copy and section arrival', () => {
  const css = readFileSync(new URL('../deployment/home-refresh/orbit.css', import.meta.url), 'utf8');
  const input = '<head><style id="home-orbit-style">old</style></head><body><div class="hero-glass-surface">'
    + '<div class="home-orbit" aria-hidden="true"><i></i><i></i></div><img src="/original.jpg"></div>'
    + '<button id="motion-control" aria-label="動き" aria-pressed="false" type="button" hidden></button>'
    + "<ul class='focus-trust'><li>仕事を持ち込める</li></ul><script id=\"home-motion-script\">old</script></body>";
  const output = applyHomeOrbit(input, css);
  assert.equal(applyHomeOrbit(output, css), output);
  assert.doesNotMatch(output, /home-orbit|motion-control|--angle|rotate\(/);
  assert.match(output, /var\(--arrival/);
  assert.match(output, /prefers-reduced-motion/);
  assert.match(output, /<img src="\/original.jpg">/);
  assert.match(output, /<li>仕事を持ち込めます<\/li>/);
});
