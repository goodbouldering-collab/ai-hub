const pw=require('playwright'),fs=require('fs'),path=require('path'),sharp=require('sharp');
(async()=>{let browser=await pw.chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined,args:['--enable-unsafe-swiftshader']});
try{
const p=await browser.newPage({offline:true});
p.on('pageerror',e=>console.error(e.message));const bundle=require('esbuild').buildSync({entryPoints:[__dirname+'/scene.js'],bundle:true,write:false});
await p.addScriptTag({content:bundle.outputFiles[0].text});let all=process.argv.includes('--full');
let dir='tmp/delivery/film';for(let i of (all?Array.from({length:121},(_,i)=>i):[0,27,51,80])){
const f=dir+'/f'+('00'+i).slice(-3)+'.png';

const b=Buffer.from((await p.evaluate(t=>window.draw(t),i/120)).split(',')[1],'base64');
fs.writeFileSync(f,b);if(!all)await sharp(b).resize(430).toFile(dir+'/thumb'+i+'.png');
if(i%15===0)console.log(i)}
}finally{await browser.close()}})()
