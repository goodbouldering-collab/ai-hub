const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),sharp=require('sharp'),pw=require('playwright');
const out='tmp/delivery/film/';
const base=path.resolve(process.argv[2]||'.current-release/public'),tag=process.argv[3]||'test';
// Test the built release entirely offline. 'dev' uses the local preview during edits.
const temp=tag==='dev';
async function setup(browser,{width=390,height=844,home=true,reduce=false,broken=false,delay=0}={}){
 const page=await browser.newPage({viewport:{width,height},offline:true,reducedMotion:reduce?'reduce':'no-preference'});
 const errors=[],traffic=[];
 page.on('pageerror',e=>errors.push(e.message));
 const d=home?'/':'/scroll-film/';
 const html=fs.readFileSync(temp?(home?out+'candidate.html':'site/scroll-film/index.html'):base+d+'index.html','utf8');
 await page.route('**/*',async route=>{
   const u=new URL(route.request().url());
   const name=decodeURIComponent(u.pathname);
   const root=temp&&name.startsWith('/scroll-film/')?path.resolve('site'):base;
   const f=path.join(root,name);
   if(route.request().method()!=='GET')errors.push('Unexpected request: '+route.request().method());
   if(name.endsWith('.mp4')&&delay)await new Promise(r=>setTimeout(r,delay));
   if(name.endsWith('.mp4')&&broken)return route.abort();
   if(u.hostname!=='fixture.test'||!f.startsWith(root+path.sep)||!fs.existsSync(f)||!fs.statSync(f).isFile())return route.abort();
   traffic.push([route.request().method(),name]);
   return route.fulfill({path:f,headers:{'access-control-allow-origin':'*'}});
 });
 page.setDefaultTimeout(5500);
 await page.setContent(html.replace('<head>','<head><base href="https://fixture.test'+d+'">'),{waitUntil:'load'});
 const el=page.locator('scroll-film');
 await el.locator('.stage').waitFor({state:'attached'});
 const jump=async value=>{
   await el.evaluate((e,[x,home])=>{
    const s=e.shadowRoot,t=s.querySelector('.stage');
    const top=home?s.querySelector('.picture').getBoundingClientRect().top+scrollY-innerHeight*(.84-.7*x):
      scrollY+e.getBoundingClientRect().top+(e.offsetHeight-t.offsetHeight)*x;
    scrollTo({top,behavior:'instant'});
   },[value,home]);
   await page.waitForTimeout(290);
 };
 const state=()=>el.evaluate(e=>{
   const s=e.shadowRoot,q=sel=>s.querySelector(sel),v=q('video');
   const rect=sel=>{const {x,y,width,height}=q(sel).getBoundingClientRect();return [x,y,width,height].map(Math.round)};
   return {t:v.currentTime,r:v.readyState,progress:+q('[type=range]').value,selected:q('.sample[aria-pressed=true]')?.textContent,status:q('.status').textContent, play:q('.play').title, picture:rect('.picture'),stage:rect('.stage'),upload:rect('.upload'),w:document.documentElement.scrollWidth,scroll:scrollY};
 });
 const upload=async(src)=>{await el.locator('input[type=file]').setInputFiles(src);await page.waitForTimeout(360)};
 const shot=async name=>sharp(await page.screenshot()).resize(Math.min(width,900)).jpeg({quality:92}).toFile(out+tag+width+name+'.jpg');
 const center=()=>el.evaluate(e=>{let c=e.shadowRoot.querySelector('canvas');return Array.from(c.getContext('2d').getImageData(480,460,1,1).data)});
 const bar=async amount=>{await el.locator('input[type=range]').evaluate((input,n)=>{input.value=n;input.dispatchEvent(new Event('input',{bubbles:true}))},amount);await page.waitForTimeout(230)};
 return {page,el,jump,state,upload,shot,center,bar,errors,traffic};
}

async function fixture(format,width,height,background){
 const buffer=await sharp({create:{width,height,channels:3,background}}).toFormat(format).toBuffer();
 return {name:'local.'+format,mimeType:'image/'+format,buffer};
}
const red=p=>p[0]>215&&p[1]<30&&p[2]<30&&p[3]===255;
const blue=p=>p[0]<30&&p[1]<30&&p[2]>215&&p[3]===255;
(async()=>{
 fs.mkdirSync(out,{recursive:true});
 const browser=await pw.chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
 const portrait=await fixture('png',320,710,'red'),landscape=await fixture('jpeg',720,280,'blue');
 try{
 for(const cases of [[{home:true,width:390,height:844},{home:false,width:1360,height:820}],
   [{home:true,width:1360,height:820,broken:true},{home:false,width:390,height:844,broken:true}]]){
  await Promise.all(cases.map(async opts=>{
   const {home,width,broken}=opts;
   const {page,el,jump,state,upload,shot,center,bar,errors,traffic}=await setup(browser,opts);
   const name=home?'home':'demo';
   const where=name+'-'+width+(broken?'-album':'-video');
   if(home)assert(!traffic.some(([,url])=>url.endsWith('.mp4')),'avoid early video request');
   await jump(.64);
   await el.locator('canvas').waitFor({state:'visible'});
   await jump(1);
   const initial=await center();
   assert(initial[3]===255,where+' first print');
   if(home){
     assert.equal((await state()).selected,'講習');
     assert.equal(await el.locator('.sample').count(),3);
     await el.locator('.sample').nth(1).click();
     await page.waitForTimeout(410);
     assert.equal((await state()).play,'一時停止');
     await bar(1000);assert.notDeepEqual(await center(),initial,'change the active photo');
   }
   await upload(portrait);
   const first=await state();console.log(where,'selected',first.progress,first.play);
   assert(first.progress>0&&first.progress<500&&first.play==='一時停止',where+' must start, not jump to the end');
   await page.waitForFunction(()=>document.querySelector('scroll-film').shadowRoot.querySelector('.play').title==='もう一度再生',null,{timeout:8000});
   await page.waitForTimeout(300);
   assert(red(await center()),where+' selected photo printed on final frame');
   await shot(name+'-portrait');
   await jump(.74);
   assert(Math.abs((await state()).progress-740)<6,where+' scroll backward');
   await shot(name+'-rewind');
   await jump(.05);assert((await state()).progress<60);
   await jump(1);assert(red(await center()),where+' same print on return');
   await el.locator('.play').click();await page.waitForTimeout(600);
   await el.locator('.play').click();const paused=await state();
   await page.waitForTimeout(250);assert.equal((await state()).progress,paused.progress,'pause');
   await upload(landscape);await bar(1000);
   assert(blue(await center()),where+' incoming photo replaces previous one');
   await upload({name:'invalid.jpg',mimeType:'image/jpeg',buffer:Buffer.from('not an image')});
   assert.match((await state()).status,/開けません/);assert(blue(await center()));
   await upload(landscape);assert((await state()).progress<500,'reselect same file');
   await el.locator('.reset').click();await page.waitForTimeout(340);await bar(1000);
   assert.deepEqual(await center(),initial,where+' reset');
   await el.locator('input[type=range]').press('Home');await page.waitForTimeout(260);
   assert((await state()).progress<5);
   assert.equal((await state()).w,width);
   assert.equal(traffic.some(([,n])=>n.endsWith('frames.webp')),!!broken);
   assert.deepEqual(errors,[]);
   await page.close();console.log(where,'PASS');
  }));
 }
 await Promise.all([true,false].map(async home=>{
   const {page,el,state,upload,jump,bar,errors,center}=await setup(browser,{home,reduce:true,width:320,height:568});
   await jump(.65);assert.equal((await state()).progress,0);
   await upload(portrait);await page.waitForTimeout(450);
   assert.equal((await state()).progress,1000);assert(red(await center()));
   await el.locator('.play').click();await page.waitForTimeout(540);assert.equal((await state()).play,'一時停止');
   await bar(520);assert.equal((await state()).progress,520);
   assert.equal((await state()).w,320);assert.deepEqual(errors,[]);
   console.log('reduced motion',home?'home':'demo','PASS');await page.close();
 }));
 const {page,el,state,upload,errors}=await setup(browser,{home:false,delay:1300});
 await upload(landscape);await page.waitForTimeout(1380);
 assert.equal((await state()).play,'一時停止');assert((await state()).progress<500);
 await el.locator('.play').click();assert.deepEqual(errors,[]);await page.close();
 console.log('early selection PASS');
 }finally{await browser.close()}
})()
