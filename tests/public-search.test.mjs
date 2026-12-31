// Uses the same local jsdom fixture as focused-ux.test.mjs. Run after release preparation.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {resolve} from 'node:path';
const require=createRequire(resolve(process.env.UX_TEST_DEPS||'tmp/dom-test','package.json'));
const {JSDOM}=require('jsdom');
const read=file=>readFileSync(resolve('.current-release/public',file),'utf8');
const js=read('design-system/studio/focused-ux.js');
function page(file='index.html'){
 const {window:w}=new JSDOM(read(file),{url:'https://aisoudan.net/'+file,runScripts:'outside-only'});
 const d=w.document;
 w.HTMLDialogElement.prototype.showModal=function(){this.open=true;};
 w.HTMLDialogElement.prototype.close=function(){this.open=false;this.dispatchEvent(new w.Event('close'));};
 w.eval(js);
 w.eval(js);
 assert.equal(d.querySelectorAll('.ux-launcher').length,1);
 const launch=d.querySelector('.ux-launcher');
 launch.focus();
 launch.click();
 const dialog=d.querySelector('.ux-public-search');
 assert.ok(dialog.open);
 const input=dialog.querySelector('input');
 assert.equal(d.activeElement,input);
 const type=value=>{input.value=value;input.dispatchEvent(new w.Event('input'));};
 const links=()=>[...dialog.querySelectorAll('a:not([hidden])')];
 const key=(target,key,isComposing=false)=>target.dispatchEvent(new w.KeyboardEvent('keydown',{key,isComposing,bubbles:true,cancelable:true}));
 return {d,dialog,input,type,launch,links,key};
}
test('the public index covers the sitemap once, plus actual home anchors',()=>{
 const {d,links}=page();
 const hrefs=links().map(a=>a.href);
 const expected=[...read('sitemap.xml').matchAll(/<loc>(.*?)<\/loc>/g)].map(x=>x[1]);
 assert.deepEqual(hrefs.filter(u=>!u.includes('#')).sort(),expected.sort());
 assert.equal(hrefs.length,new Set(hrefs).size);
 for(const href of hrefs){
  const url=new URL(href);
  assert.equal(url.origin,'https://aisoudan.net');
  assert.doesNotMatch(url.pathname,/^\/(admin|api|watch|ops)\b/);
  if(url.hash)assert.ok(d.getElementById(url.hash.slice(1)),href);
 }
 for(const card of d.querySelectorAll('.compact-course-card[id]')){
  assert.ok(hrefs.includes('https://aisoudan.net/#'+card.id));
 }
});
test('suggestions, narrowing, zero results and clearing work from the article list',()=>{
 const {dialog,type,links}=page('blog/index.html');
 type('録音　８８００');
 assert.ok(links().some(a=>a.hash==='#voice-memo-course'));
 type('Ｃｏｄｅｘ');
 dialog.querySelector('[data-group="記事"]').click();
 assert.ok(links().length>1);
 assert.ok(links().every(a=>a.pathname.startsWith('/blog/')||a.pathname.startsWith('/ai-news/')));
 type('このキーワードはありません');
 assert.equal(links().length,0);
 assert.equal(dialog.querySelector('.ux-empty').hidden,false);
 dialog.querySelector(':scope > .ux-command-close').click();
 assert.ok(links().length>=60);
 type('そろぷれなー');
 assert.equal(links()[0].hash,'#individual-consultation');
 assert.ok(!links().some(a=>a.hash==='#ai-solopreneur'));
});
test('keyboard supports IME, Enter, arrows, Escape and restores focus',()=>{
 const {d,dialog,launch,key,input,links,type}=page();
 type('録音');
 key(input,'Enter',true);
 assert.ok(dialog.open);
 key(input,'ArrowDown');
 assert.equal(d.activeElement,links()[0]);
 key(d.activeElement,'ArrowUp');
 assert.equal(d.activeElement,input);
 key(input,'Escape');
 assert.equal(d.activeElement,launch);
 launch.click();
 type('料金');
 let clicked;
 dialog.addEventListener('click',e=>{e.preventDefault();clicked=e.target;});
 key(input,'Enter');
 assert.equal(clicked,links()[0]);
 assert.equal(dialog.open,false);
});

test('the existing article taxonomy includes archived articles and intersects keywords',()=>{
 const {d,dialog,links,type}=page();
 dialog.querySelector('[data-group="記事"]').click();
 const goal=dialog.querySelector('select');
 assert.equal(goal.hidden,false);
 goal.value='毎日の仕事を楽にしたい';
 goal.dispatchEvent(new d.defaultView.Event('change'));
 assert.equal(links().length,12);
 type('返信');
 assert.ok(links().some(a=>a.pathname.endsWith('ai-booking-inquiry-reply')));
 dialog.querySelector('[data-group="すべて"],[data-group=""]').click();
 assert.ok(goal.hidden);
 assert.equal(goal.value,'');
});
