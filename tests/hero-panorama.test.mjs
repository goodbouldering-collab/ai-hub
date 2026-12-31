import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const script = readFileSync(new URL('../deployment/home-refresh/visual.js', import.meta.url), 'utf8');

// Drive the page's real event handlers with a deterministic clock. No network,
// autoplay delays or external browser dependencies in the unit suite.
function gallery(reduce = false) {
  function element(children = {}) {
    const handlers = {}, classes = new Set(), attributes = {};
    return {
      attributes, classes, complete:true, naturalWidth:800, clientWidth:400,
      classList: {
        add: name => classes.add(name), remove: name => classes.delete(name),
        toggle: (name, on) => on ? classes.add(name) : classes.delete(name),
        contains: name => classes.has(name),
      },
      getBoundingClientRect: () => ({ left:16, top:200, height:340 }),
      querySelector: selector => children[selector], querySelectorAll: selector => children[selector],
      dataset:{}, style:{ setProperty: (name, value) => attributes[name] = value },
      getAttribute: name => attributes[name], setAttribute: (name, value) => attributes[name] = value,
      removeAttribute: name => delete attributes[name], setPointerCapture: () => {},
      addEventListener: (type, listener) => handlers[type] = listener,
      fire: (type, event) => handlers[type](event),
    };
  }
  const list = () => Array.from({length:8}, () => element());
  const frames = list(), choices = list(), art = element(), count = element();
  const links = list();
  const pages = links.map(link => element({'.tour-link':link}));
  const strip = Object.assign(element({button:choices}), {hidden:true, contains:()=>false});
  const stage = element({'#hero-glass-art':art, '.hero-glass-surface img, .visual-frames img':frames});
  const [back, toggle, next] = [element(),element({path:element()}),element()];
  const tour = element({
    '.tour-stage':stage, '.tour-slide':pages, '.tour-choices':strip,
    '.visual-nav':element({button:[back,toggle,next],'.visual-count':count}), '.tour-status':element(),
  });
  const document = element({'#top .hero-tour':tour, '#top .consult-start':element()});
  document.documentElement = {clientWidth:430};
  const motion = Object.assign(element(), {matches:reduce});
  let tick, timer;
  runInNewContext(script, {
    document, navigator:{}, window:element(), matchMedia:()=>motion, performance:{now:()=>0},
    setTimeout: fn => timer = fn, clearTimeout: () => timer = null,
    requestAnimationFrame: fn => tick = fn, cancelAnimationFrame: () => tick = null,
  });
  const point = (type,x,y=50,link=false) => stage.fire('pointer'+type, {
    type:'pointer'+type, isPrimary:true, pointerId:1, button:0, clientX:x, clientY:y, target:{closest:()=>link},
  });
  return {point,frames,pages,choices,tour,links,strip,art,count,next,back,toggle,advance:()=>timer?.(),finish:()=>tick?.(1100)};
}

test('drag reveals the next photo, then hands the link and selected state over on release', () => {
  const g = gallery();
  assert.equal(g.art.attributes['--scene-width'],'430px');
  g.point('down',310);
  g.point('move',210);
  assert.equal(g.art.attributes['--open'],'28.75%');
  assert.ok(g.frames[1].classes.has('unfolding'));
  assert.equal(g.pages[0].attributes.inert,undefined);
  g.point('up',210);
  g.finish();
  assert.equal(g.pages[0].attributes.inert,'');
  assert.equal(g.choices[1].attributes['aria-pressed'],'true');
  assert.equal(g.count.textContent,'02 / 08');
  assert.ok(!g.frames.some(f => f.classes.has('unfolding') || f.classes.has('underneath')));
  g.advance();
  assert.equal(g.count.textContent,'02 / 08');
});

test('short drags, scrolls, cancellations and link taps leave the current slide intact', () => {
  for (const [x,y,end,link] of [[204,50,'up'],[172,50,'up'],[115,240,'up'],[50,50,'cancel'],[70,50,'up',true]]) {
    const g = gallery();
    g.point('down',200,50,link);
    g.point('move',x,y);
    g.point(end,x,y);
    g.finish();
    assert.equal(g.count.textContent,undefined);
    assert.ok(!g.frames.some(f => f.classes.has('unfolding')));
    g.advance();
    assert.equal(g.count.textContent,'02 / 08');
  }
});

test('rapid choices, a change of direction and wrapping leave a single current frame', () => {
  const g = gallery();
  g.point('down',190);
  g.point('move',82);
  g.point('move',290);
  g.point('up',290);
  assert.equal(g.count.textContent,'08 / 08');
  g.next.fire('click');
  g.choices[3].fire('click');
  g.back.fire('click');
  g.finish();
  assert.deepEqual(g.frames.filter(f => f.classes.has('visual-current')), [g.frames[2]]);
  assert.ok(!g.frames.some(f => f.classes.has('underneath') || f.classes.has('unfolding')));
});

test('reduced motion starts paused but supports manual controls and explicit playback', () => {
  const g = gallery(true);
  g.advance();
  assert.equal(g.count.textContent,undefined);
  g.next.fire('click');
  assert.equal(g.count.textContent,'02 / 08');
  assert.equal(g.art.attributes['--open'],undefined);
  g.toggle.fire('click');
  g.advance();
  assert.equal(g.count.textContent,'03 / 08');
});

test('arrow keys keep focus on the visible destination with the page strip hidden', () => {
  const g = gallery();
  let focused;
  g.links.forEach((link,index) => {
    link.closest = selector => selector === '.tour-link' ? link : null;
    link.focus = () => { focused = index; };
  });
  const press = (key, index) => g.tour.fire('keydown', {
    key, target:g.links[index], preventDefault(){},
  });
  assert.equal(g.strip.hidden,true);
  press('ArrowRight',0);
  assert.equal(focused,1);
  press('End',1);
  assert.equal(focused,7);
  press('ArrowRight',7);
  assert.equal(focused,0);
  assert.equal(g.strip.hidden,true);
});
