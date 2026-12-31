import test from 'node:test';
import assert from 'node:assert/strict';
import { recommend } from '../deployment/home-refresh/course-guide.mjs';

const goals = ['start', 'promotion', 'office', 'site'];
const outcomes = ['plan', 'sample', 'repeat', 'team'];
const methods = ['free', 'practice', 'private', 'support'];

test('64 course choices retain the goal and desired outcome without sending an unrelated checkout', () => {
  const targets = new Set();
  for (const method of methods) {
    const examples = new Set();
    for (const goal of goals) for (const outcome of outcomes) {
      const result = recommend(goal, outcome, method);
      examples.add(result.request);
      targets.add(result.id);
      assert.match(result.label, /へ|見る/);
      assert.doesNotMatch(JSON.stringify(result), /11,000|squareup|コーディング講習を予約/);
      if (method === 'free') {
        assert.equal(result.id, 'contact');
        assert.equal(result.terms, '20分・無料');
      }
      if (method === 'private' || method === 'practice') {
        assert.equal(result.id, 'individual-consultation');
        assert.match(result.terms, /120分・8,800円/);
        assert.doesNotMatch(result.terms, /少人数/);
      }
    }
    assert.equal(examples.size, 16);
  }
  assert.deepEqual([...targets].sort(), ['ai-app-site', 'business-consultation', 'contact', 'individual-consultation']);
});

test('the first two answers change the route even with the same last answer', () => {
  assert.equal(recommend('start', 'plan', 'support').id, 'contact');
  assert.equal(recommend('site', 'plan', 'support').id, 'ai-app-site');
  const team = recommend('site', 'team', 'support');
  assert.equal(team.id, 'business-consultation');
  assert.equal(team.terms, '初回30分・無料');
  assert.equal(recommend('promotion', 'sample', 'private').id, 'individual-consultation');
});
