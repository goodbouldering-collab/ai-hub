const fs=require('fs'),pw=require('playwright'),sharp=require('sharp'),assert=require('node:assert/strict');
(async()=>{
let b=await pw.chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});try{
const dir='site/scroll-film/',out='tmp/delivery/film/';
const p=await b.newPage({offline:true});let err=[];p.on('pageerror',e=>err.push(e.message));
const html=fs.readFileSync(dir+'index.html','utf8').replace('<head>','<head><base href="https://fixture.test/">');
await p.route('**/*',route=>{let u=new URL(route.request().url()),f=dir+u.pathname.slice(1);if(u.hostname==='fixture.test'&&fs.existsSync(f)&&fs.statSync(f).isFile())return route.fulfill({path:f,headers:{'access-control-allow-origin':'*'}});return route.abort()});
await p.setContent(html.replace('camera-print','').replace('一枚の写真が、|動きだす。;シャッターを|切る。;写真が|出てくる。;あなたの一枚、|できあがり。','A;B;C'));
const el=p.locator('scroll-film');
const state=()=>el.evaluate(e=>{let s=e.shadowRoot,v=s.querySelector('video');return [v.readyState,v.currentTime,s.querySelector('h1').textContent]});
await p.waitForTimeout(500);assert(!await p.locator('.upload').isVisible());
for(let [x,label] of [[.4,'B'],[.9,'C'],[.1,'A']]){
 await el.evaluate((e,x)=>scrollTo(0,(e.offsetHeight-e.shadowRoot.querySelector('.stage').offsetHeight)*x),x);
 await p.waitForTimeout(350);let a=await state();console.log(a);assert(Math.abs(a[1]-5*x)<.08);assert(a[2]===label)
}
await p.locator('input[type=range]').press('End');await p.waitForTimeout(250);assert((await state())[1]>4.9);
assert.deepEqual(err,[]);console.log('generic PASS');
}finally{await b.close()}})()
