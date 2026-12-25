import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const article = readFileSync(new URL('../content/blog/2026-12-26-ai-coffee-green-tea.md', import.meta.url), 'utf8');

function calculator() {
  assert.match(article, /href="#drinkcalc"/);
  const fragment = article.match(/<aside id="drinkcalc"[\s\S]*?<\/aside>/)[0];
  const inputs = [...fragment.matchAll(/<input [^>]*value="([^"]+)"/g)].map(([, value]) => ({
    value, defaultValue: value,
    addEventListener(type, handler) { this[type] = handler; },
  }));
  assert.equal(inputs.length, 4);
  const fields = Object.fromEntries([...fragment.matchAll(/ id="(\w+)"/g)].map(([, id]) => [id, {}]));
  const root = {
    querySelectorAll: selector => selector === 'input' ? inputs : [],
    querySelector: selector => fields[selector.slice(1)],
  };
  runInNewContext(fragment.match(/<script>([\s\S]+?)<\/script>/)[1], {
    document: { getElementById: id => id === 'drinkcalc' ? root : null },
  });
  return { ...fields, inputs };
}

test('Coffee and sencha examples update in place and reset both drinks', () => {
  const { sumdrink, coffeemg, teamg, bigtea, restorecup, inputs } = calculator();
  assert.match(coffeemg.textContent, /約 90 mg$/);
  assert.match(teamg.textContent, /約 30 mg$/);
  assert.match(sumdrink.textContent, /約 120 mg$/);
  bigtea.onclick();
  assert.match(sumdrink.textContent, /約 150 mg$/);
  inputs[1].value = '０．５';
  inputs[1].input();
  assert.match(sumdrink.textContent, /約 105 mg$/);
  restorecup.onclick();
  assert.match(sumdrink.textContent, /約 120 mg$/);
});

test('Invalid input clears stale amounts, and zero is an explicit valid input', () => {
  const { sumdrink, coffeemg, teamg, inputs } = calculator();
  for (const value of ['', ' ', '-2', '1e3', '不明']) {
    inputs[0].value = value;
    inputs[0].input();
    assert.match(sumdrink.textContent, /0以上の数字/);
    assert.equal(coffeemg.textContent + teamg.textContent, '');
  }
  for (const field of inputs) {
    field.value = '0';
    field.input();
  }
  assert.match(sumdrink.textContent, /約 0 mg$/);
});
