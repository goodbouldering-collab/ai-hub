import assert from 'node:assert/strict';
import test from 'node:test';
import vm from 'node:vm';
import { applyHomeOrbit, startHomeMotion } from '../scripts/home-orbit.mjs';

test('regeneration retains one control and overlay and preserves existing content', () => {
  const input = '<head></head><body><div class="hero-glass-surface"><img src="/original.jpg"></div>'
    + "<ul class='focus-trust'><li>仕事を持ち込める</li></ul></body>";
  const once = applyHomeOrbit(input, '.orbit {}');
  assert.equal(applyHomeOrbit(once, '.orbit {}'), once);
  assert.equal(once.replace(/<style[^>]*>.*?<\/style>/s, '').replace(/<script[^>]*>.*?<\/script>/s, '')
    .replace(/<button[^>]*><\/button>/, '').replace('<div class="home-orbit" aria-hidden="true"><i></i><i></i></div>', ''),
    input.replace('仕事を持ち込める','仕事を持ち込めます'));
});

for (const height of [844, 900]) test('scroll, idle, OS preference and saved overrides at height ' + height, () => {
  const handlers = {}, values = new Map(), stored = new Map();
  const mount = (reduce) => {
    const orbit = {parentElement:{getBoundingClientRect:()=>({height:300})},style:{setProperty:(k,v)=>values.set(k,v)}};
    const btn = {setAttribute(){},addEventListener:(k,f)=>handlers[k]=f};
    const hero = {querySelector:q=>q==='.home-orbit'?orbit:btn};
    const body = {dataset:{}};
    const env = {document:{body,querySelector:()=>hero,querySelectorAll:()=>[hero]},
      matchMedia:()=>({matches:reduce,addEventListener(){}}),scrollY:0,innerHeight:height,
      localStorage:{getItem:k=>stored.get(k),setItem:(k,v)=>stored.set(k,v)},
      addEventListener:(k,f)=>handlers[k]=f,requestAnimationFrame:f=>{handlers.frame=f;return 1;}};
    vm.runInNewContext('('+startHomeMotion.toString()+')()',env);
    return {env, body};
  };
  const {env,body}=mount(false);
  assert.equal(body.dataset.homeMotion,'on');
  const initial=values.get('--angle');
  env.scrollY=280; handlers.scroll(); const frame=handlers.frame; delete handlers.frame; frame();
  assert.notEqual(values.get('--angle'),initial); assert.equal(handlers.frame,undefined);
  assert.equal(mount(true).body.dataset.homeMotion,'off');
  handlers.click(); assert.equal(mount(true).body.dataset.homeMotion,'on');
  handlers.click(); assert.equal(mount(false).body.dataset.homeMotion,'off');
});
