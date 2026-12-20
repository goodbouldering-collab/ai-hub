const fs=require('fs'),path=require('path'),pw=require('playwright'),sharp=require('sharp');
(async()=>{const dir='tmp/delivery/film/',dst='site/scroll-film/';
const browser=await pw.chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined});try{
let page=await browser.newPage({offline:true});await page.addScriptTag({path:__dirname+'/layout.js'});
const png=await page.evaluate(()=>{
let c=document.createElement('canvas');c.width=c.height=1000;let a=c.getContext('2d'),seed=182;
const rand=()=>((seed=seed*16807%2147483647)/2147483647);
function line(x,y,j,k,w,col){a.strokeStyle=col;a.lineWidth=w;a.beginPath();a.moveTo(x,y);a.lineTo(j,k);a.stroke()}
function path(d,color){a.fillStyle=color;a.fill(new Path2D(d))}
const fill=(x,y,w,h,col)=>{a.fillStyle=col;a.fillRect(x,y,w,h)};
let sky=a.createLinearGradient(0,0,0,610);sky.addColorStop(0,'#71b6bd');sky.addColorStop(.55,'#f2dcab');sky.addColorStop(1,'#ffa25f');fill(0,0,1000,650,sky);
a.fillStyle='#fd4b23';a.beginPath();a.arc(662,284,159,0,7);a.fill();
for(let i=0;i<90;i++){let x=rand()*1200-200,y=140+rand()*225;fill(x,y,8+rand()*220,rand()*6,'#fff4cb74')}
path('M0 456 L130 396 220 433 437 219 534 328 625 409 783 489 916 442 1000 375 V620 H0Z','#236a72');
path('M437 219L534 328 564 355 518 335 500 345 477 321 488 351 445 314 425 341 406 326 369 349 362 338 311 351Z','#fff7da');
path('M437 219L532 330 500 311 497 336 443 287 418 294Z','#b8d8ca');
path('M441 316L628 412 852 528 530 496Z','#154956');
path('M0 372Q170 384 305 482L570 546H0Z','#0a414a');
path('M1000 410Q876 412 755 494L607 559H1000Z','#143e44');
let lake=a.createLinearGradient(0,555,0,1000);lake.addColorStop(0,'#f8c876');lake.addColorStop(.31,'#329e9c');lake.addColorStop(1,'#083841');fill(0,548,1000,452,lake);
for(let i=0;i<820;i++){
let y=550+rand()*462,x=rand()*1000;fill(x,y,rand()*77+3,1+rand()*5,rand()>.5?'#fff4bd44':'#00394140')}
for(let i=0;i<145;i++){let y=550+rand()*450,x=650+(rand()-.5)*(900-y*.76);fill(x,y,rand()*72,1+rand()*5,'#ffe3a3ad')}
path('M0 472Q138 489 338 574L0 601Z','#07313b');
path('M1000 460Q870 474 725 568L1000 586Z','#0b3941');
for(let i=0;i<9;i++){let x=122+rand()*198,y=80+rand()*126;a.beginPath();a.moveTo(x-18,y-5);a.quadraticCurveTo(x-6,y-5,x,y+5);a.quadraticCurveTo(x+7,y-4,x+17,y-5);a.strokeStyle='#103e43';a.lineWidth=2+rand()*2;a.stroke()}
line(622,531,622,766,5,'#0c3544');path('M614 546L614 730 452 730Z','#fff9de');path('M632 584L632 730 738 730Z','#ff572f');path('M449 749H759L718 780H491Z','#082633');path('M492 780H718L736 766H477Z','#e85730');
for(let i=0;i<66;i++){fill(496+rand()*205,791+rand()*80,rand()*38+5,rand()*4,rand()>.5?'#102a3775':'#ff602386')}
for(let i=0;i<150;i++){let x=rand()*1150-50,h=rand()*148+20+195*Math.pow(Math.abs(x-550)/550,5);
let y=1100-h;for(let k=0;k<6;k++){let w=(k+1)*.032*h;path('M'+x+' '+(y+k*h/8)+'l'+w+' '+(h*.33)+'h'+(-2*w)+'Z',i%2?'#062e37':'#0a3f43')}}
let data=a.getImageData(0,0,1000,1000);for(let i=0;i<data.data.length;i+=4){let n=(rand()-.5)*25;for(let j=0;j<3;j++)data.data[i+j]+=n}a.putImageData(data,0,0);window.picture=c;
return c.toDataURL()});
let bytes=url=>Buffer.from(url.split(',')[1],'base64');await sharp(bytes(png)).webp({quality:91}).toFile(dst+'lake.webp');
if(process.argv[2]){
const replacement=await sharp(process.argv[2]).rotate().resize(1000,1000,{fit:'cover'}).flatten({background:'#fffefa'}).png().toBuffer();
await sharp(replacement).webp({quality:91}).toFile(dst+'lake.webp');
await page.evaluate(async src=>{const img=new Image();img.src=src;await img.decode();window.picture=img},'data:image/png;base64,'+replacement.toString('base64'));
}
for(let i=0;i<=120;i++){
let f=('00'+i).slice(-3),input=fs.readFileSync(dir+'f'+f+'.png');
if(i===0)await sharp(input).webp({quality:95}).toFile(dst+'poster.webp');
if(i>=58){
let url=await page.evaluate(async([frame,src])=>{
let img=new Image();img.src=src;await img.decode();
let c=document.createElement('canvas');c.width=c.height=960;
let a=c.getContext('2d');a.drawImage(img,0,0);
let {w,h,slot,top,angle,finish}=window.printLayout(frame);
a.beginPath();a.rect(0,0,960,slot);a.clip();a.translate(480,top+h/2);a.rotate(angle);a.translate(-w/2,-h/2);
a.shadowColor='#35241a35';a.shadowBlur=26;a.shadowOffsetY=13;a.fillStyle='#fffefa';a.fillRect(0,0,w,h);a.shadowColor='transparent';
a.drawImage(window.picture,.052*w,.052*w,.896*w,.896*w);
a.font='bold '+w*.029+'px Arial';a.fillStyle='#193e3e';a.fillText('F R A M E   /   0 1',w*.054,w*1.064);a.fillStyle='#ed542a';a.beginPath();a.arc(.925*w,w*1.054,w*.015,0,7);a.fill();
return c.toDataURL()},[i,'data:image/png;base64,'+input.toString('base64')]);
input=bytes(url)}
if(i===120)await sharp(input).webp({quality:96}).toFile(dst+'final.webp');
if([0,51,71,89,100,120].includes(i))await sharp(input).resize(360).toFile(dir+'review'+i+'.png');
fs.writeFileSync(dir+'film'+f+'.png',input)
}
}finally{await browser.close()}})()
