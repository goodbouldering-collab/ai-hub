const fs=require('fs'),pw=require('playwright'),sharp=require('sharp'),assert=require('node:assert/strict');
(async()=>{
let b=await pw.chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});try{
const dir='site/scroll-film/',out='tmp/delivery/film/';
const p=await b.newPage({offline:true});let err=[];p.on('pageerror',e=>err.push(e.message));
const html=fs.readFileSync(dir+'index.html','utf8').replace('<head>','<head><base href="https://fixture.test/">');
await p.route('**/*',route=>{let u=new URL(route.request().url()),f=dir+u.pathname.slice(1);if(u.hostname==='fixture.test'&&fs.existsSync(f)&&fs.statSync(f).isFile())return route.fulfill({path:f,headers:{'access-control-allow-origin':'*'}});return route.abort()});
await p.setViewportSize({width:1360,height:820});
await p.setContent(html);const el=p.locator('scroll-film');
const state=()=>el.evaluate(e=>{let s=e.shadowRoot,v=s.querySelector('video');return [v.readyState,v.currentTime,s.querySelector('h1').textContent,s.querySelector('input[type=range]').value,document.documentElement.scrollWidth,v.error?.message,s.querySelector('.status').textContent]});
const shot=async(name,width)=>sharp(await p.screenshot()).resize(width).png().toFile(out+name+'.png');
await p.waitForTimeout(650);console.log(await state(),err);await shot('wide',850);
const go=async x=>{await el.evaluate((e,x)=>scrollTo(0,(e.offsetHeight-e.shadowRoot.querySelector('.stage').offsetHeight)*x),x);await p.waitForTimeout(250);let a=await state();console.log(a);assert(Math.abs(a[1]-5*x)<.08)};
await go(.72);await shot('mid',800);await go(1);await shot('final',800);await go(.25);await go(0);
await p.setViewportSize({width:390,height:844});await p.waitForTimeout(100);await shot('small',390);
await p.locator('input[type=file]').setInputFiles(dir+'poster.webp');await p.waitForTimeout(420);await shot('swap',390);console.log(await state(),err);
const first=(await state())[1];assert(first>0&&first<2,'upload must begin the animation');
await p.waitForFunction(()=>document.querySelector('scroll-film').shadowRoot.querySelector('video').currentTime>=5,null,{timeout:7200});
assert((await state())[1]>4.95);
await p.locator('.play').click();await p.waitForTimeout(1000);let cur=(await state())[1];console.log('playing',cur);assert(cur>0&&cur<2);await p.locator('.play').click();await p.locator('.reset').click();await p.waitForTimeout(330);await p.locator('.play').click();
await go(0);for(let [width,height] of [[320,568],[844,390],[768,1024],[1440,900]]){await p.setViewportSize({width,height});await p.waitForTimeout(150);let x=await state();assert(x[4]<=width);await shot('size'+width,Math.min(width,550))}
await p.emulateMedia({reducedMotion:'reduce'});await p.waitForTimeout(200);await p.evaluate(()=>scrollTo(0,300));await p.waitForTimeout(180);assert((await state())[1]<.01);assert.deepEqual(err,[]);console.log('PASS');
}finally{await b.close()}})()
