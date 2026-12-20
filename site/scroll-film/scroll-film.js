// Reusable silent, scroll-controlled video. No global listeners that cancel page scrolling.
(() => {
if(customElements.get('scroll-film')) return;
// Shared layout in 960px master coordinates for the print and custom photos.
function printLayout(frame) {
  const p = frame / 120, ease = t => t*t*(3-2*t);
  const ramp = (a,b) => ease(Math.max(0,Math.min(1,(p-a)/(b-a))));
  const rise = ramp(.48,.80), finish = ramp(.74,1);
  const slot = 480 - 120*(.04-1.89*rise-4.1*finish+1.82*(1.08-.18*rise));
  const w = 420-57*rise+278*finish, h = w*1.144;
  return { w,h,slot,top:slot-rise*h-(slot-h/2-475)*finish,angle:-.105*finish,finish };
}
class ScrollFilm extends HTMLElement {
  constructor(){
    super();
    this.attachShadow({mode:'open'});
  }
  connectedCallback(){
    const root=this.shadowRoot;
    root.innerHTML=`<style>:host{display:block;position:relative;height:340vh;height:340svh;background:#f5f3ed;color:#123837;font-family:"Helvetica Neue",Arial,"Hiragino Kaku Gothic ProN","Yu Gothic",sans-serif;--accent:#df4927;--pad:clamp(24px,5.5vw,110px)}
*{box-sizing:border-box}
.stage{height:100vh;height:100svh;position:sticky;top:0;overflow:hidden;display:grid;grid-template-rows:auto minmax(0,1fr) auto;isolation:isolate}
header,footer,.story{margin:auto;width:calc(100% - var(--pad)*2);max-width:1660px}
header{display:flex;align-items:center;justify-content:space-between;padding:clamp(18px,3.6vh,42px) 0;gap:16px;border-bottom:1px solid #12383733;z-index:2}
a,button{color:inherit;text-decoration:none}
button{border:0;font:inherit;cursor:pointer;padding:0;background:none}
button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #dd581e;outline-offset:4px}
.brand,.actions,.upload,.cue,.tools,.meta{display:flex;align-items:center}
.brand{font-size:21px;font-weight:900;letter-spacing:-.04em;gap:10px}
.mark{display:grid;place-items:center;width:31px;height:31px;background:repeating-conic-gradient(#123837 0deg 35deg,transparent 35deg 45deg);border-radius:50%;transform:rotate(-15deg)}
.mark:after{content:"";width:12px;height:12px;background:#f5f3ed;border-radius:50%;border:3px solid #123837}
.actions{gap:30px;font-size:14px;font-weight:bold}
.upload{background:#133e3f;color:white;border-radius:38px;gap:10px;padding:13px 22px}
.upload:hover,.play:hover{background:#216262}
.help:hover,.reset:hover{text-decoration:underline}
.story{position:relative;height:100%;display:grid;grid-template-columns:42% 58%;align-items:center}
.copy{z-index:1;pointer-events:none}
.meta,.number,.cue,.index,.frame{font:600 12px/1.45 'Courier New',monospace;letter-spacing:.1em}
.meta{gap:14px}
.meta:before{content:"";width:10px;height:10px;border-radius:50%;background:var(--accent)}
h1{margin:.37em 0 .39em;font-size:clamp(35px,min(5.55vw,9.7vh),106px);font-weight:900;letter-spacing:-.065em;line-height:1.28;white-space:nowrap}
h1 span{display:block}
h1 b{color:var(--accent)}
.caption{font-size:clamp(14px,1.14vw,20px);font-weight:550;line-height:1.85;margin:0}
.picture{position:relative;justify-self:center;width:min(100%,70vh);width:min(100%,70svh);aspect-ratio:1;max-height:100%}
video,canvas,.fallback{width:100%;height:100%;position:absolute;inset:0;object-fit:contain;display:block;mask-image:linear-gradient(transparent,#000 5% 95%,transparent),linear-gradient(90deg,transparent,#000 5% 95%,transparent);mask-composite:intersect}
canvas{pointer-events:none}video:has(~canvas:not([hidden])){opacity:0}
.fallback{object-fit:contain}
.frame{position:absolute;inset:5% 2%;pointer-events:none}
.frame i{position:absolute;height:21px;width:21px;border:1.5px solid #12383770}
.frame i:nth-child(1){border-width:1.5px 0 0 1.5px}
.frame i:nth-child(2){right:0;border-width:1.5px 1.5px 0 0}
.frame i:nth-child(3){bottom:0;border-width:0 0 1.5px 1.5px}
.frame i:nth-child(4){right:0;bottom:0;border-width:0 1.5px 1.5px 0}
.frame label{position:absolute;right:14px;bottom:11px;font-size:11px;letter-spacing:.05em;color:#123837a8}
footer{display:flex;gap:clamp(20px,4vw,72px);align-items:center;padding:clamp(18px,4vh,52px) 0;border-top:1px solid #12383733}
.play{flex:none;background:#123837;border-radius:50%;width:54px;height:54px;color:white;display:grid;place-items:center}
.tools{flex:1;min-width:0;gap:22px}
input[type=range]{margin:0;min-width:0;flex:1;accent-color:var(--accent);appearance:none;height:36px;cursor:pointer;background:linear-gradient(90deg,var(--accent) var(--fill),#14393638 var(--fill)) center/100% 3px no-repeat}
input::-webkit-slider-thumb{appearance:none;width:15px;height:15px;border-radius:50%;background:var(--accent)}
input::-moz-range-thumb{width:15px;height:15px;background:var(--accent);border:0;border-radius:50%}
.cue{gap:12px;white-space:nowrap}
.cue i{font:normal 22px Arial;color:var(--accent)}
.number{min-width:67px;text-align:right}
.status{position:absolute;left:50%;bottom:12%;transform:translateX(-50%);border-radius:22px;background:#123837;color:#fff;font-size:13px;padding:12px 18px;width:max-content;max-width:90%;z-index:5}
[hidden],.status:empty{display:none!important}
@media(max-width:760px) and (orientation:portrait){
:host{--pad:6vw}header{padding:18px 0}.brand{font-size:18px;gap:7px}.mark{width:26px;height:26px}
.actions{font-size:12px;gap:14px}.upload{padding:11px 15px;gap:6px}
.story{grid-template-columns:1fr;grid-template-rows:auto minmax(0,1fr);padding:3.8svh 0 1.6svh}
h1{font-size:min(10.8vw,5.9svh);line-height:1.2;margin:.3em 0}
.caption{font-size:13px;line-height:1.55}
.picture{height:100%;width:auto;max-width:100%;max-height:88vw}
footer{padding:18px 0 max(env(safe-area-inset-bottom),18px);gap:14px}
.tools{gap:13px}.play{width:44px;height:44px}.meta,.number,.cue{font-size:10px}.cue{gap:4px}.number{min-width:50px}
.help{display:none}.frame label{font-size:9px}
}
@media(max-height:540px){header,footer{padding:8px 0}.upload{padding:10px 14px}.picture{width:min(100%,60svh)}.play{width:40px;height:40px}.caption{font-size:12px}.meta{font-size:10px}h1{font-size:min(5vw,9svh)}}
@media(prefers-reduced-motion:reduce){:host{height:100vh;height:100svh}}</style>
    <div class="stage">
      <header><a class="brand"><i class="mark" aria-hidden="true"></i><span></span></a>
        <div class="actions"><a class="help">使い方 ↘</a>
        <button class="reset" hidden>元に戻す</button>
        <button class="upload"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2" y="2" width="16" height="16" rx="3"/><path d="M2 14l5-5 4 4 2-2 5 5"/><circle cx="13" cy="6" r="1"/></svg>写真を選ぶ</button>
        <input type="file" accept="image/jpeg,image/png,image/webp" hidden></div></header>
      <div class="story"><div class="copy"><div class="meta"></div><h1></h1><p class="caption"></p></div>
      <div class="picture"><video playsinline muted preload="metadata"></video><img alt="" class="fallback" hidden><canvas width="960" height="960" hidden></canvas>
      <div class="frame" aria-hidden="true"><i></i><i></i><i></i><i></i><label></label></div></div></div>
      <footer><div class="tools"><button class="play" aria-label="再生"></button><input type="range" min="0" max="1000" value="0" aria-label="映像の位置"><span class="number"></span></div>
      <button class="cue">SCROLL <i>↓</i></button></footer><div role="status" class="status"></div>
    </div>`;
    const $=s=>root.querySelector(s),attr=k=>this.getAttribute(k)||'';
    const video=$('video'),canvas=$('canvas'),range=$('[type=range]'),play=$('.play'),file=$('[type=file]'),ctx=canvas.getContext('2d');
    const camera=this.hasAttribute('camera-print');
    $('.brand span').textContent=attr('brand')||'FRAME';
    if(attr('home')) $('.brand').href=attr('home');
    $('.help').hidden=!attr('controls-link');if(attr('controls-link'))$('.help').href=attr('controls-link');
    $('.upload').hidden=!camera;
    const chapters=(attr('chapters')||'スクロールで|動かす。').split(';');
    const captions=(attr('captions')||(camera?'スクロールでカメラを回してみよう。;そのまま、もう少し下へ。;上へ戻すと、写真も巻き戻ります。;「写真を選ぶ」で、好きな一枚に。':'下にスクロールすると映像が進みます。')).split(';');
    const reduce=matchMedia('(prefers-reduced-motion: reduce)');
    const signal=(this.events=new AbortController()).signal;
    const on=(el,type,fn)=>el.addEventListener(type,fn,{signal,passive:true});
    const clamp=x=>Math.max(0,Math.min(1,x));
    const extent=()=>Math.max(0,this.offsetHeight-$('.stage').offsetHeight);
    let progress=0, target=0, active=-1, raf=0, auto=0, photo, url, notice, offset, failed=false;
    function status(text){clearTimeout(notice);$('.status').textContent=text;notice=setTimeout(()=>$('.status').textContent='',3400)}
    function paint(frame){
      ctx.clearRect(0,0,canvas.width,canvas.height);
      if(!failed&&video.readyState>=2){
        if(!camera&&video.videoWidth&&(canvas.width!==video.videoWidth||canvas.height!==video.videoHeight)){canvas.width=video.videoWidth;canvas.height=video.videoHeight}
        ctx.drawImage(video,0,0,canvas.width,canvas.height);canvas.hidden=false;
      }
      if(!photo || frame<58) return;
      const {w,h,slot,top,angle}=printLayout(frame);
      ctx.save();ctx.beginPath();ctx.rect(0,0,960,slot);ctx.clip();
      ctx.translate(480,top+h/2);ctx.rotate(angle);ctx.translate(-w/2,-h/2);
      const side=Math.min(photo.naturalWidth,photo.naturalHeight);
      ctx.fillStyle='#fffefa';ctx.fillRect(w*.049,w*.049,w*.902,w*.902);
      ctx.drawImage(photo,(photo.naturalWidth-side)/2,(photo.naturalHeight-side)/2,side,side,w*.05,w*.05,w*.90,w*.90);ctx.restore();
    }
    function seek(){
      if(!failed&&Number.isFinite(video.duration)&&!video.seeking&&Math.abs(video.currentTime-target)>.001){video.removeAttribute('poster');video.currentTime=target;}
    }
    function render(value){
      progress=clamp(value);
      const i=camera&&chapters.length===4 ? (progress<.33?0:progress<.49?1:progress<.86?2:3) : Math.min(chapters.length-1,Math.floor(progress*chapters.length));
      if(i!==active){
        active=i;
        $('.meta').textContent='FRAME  /  '+String(i+1).padStart(2,'0')+'   —   '+String(chapters.length).padStart(2,'0');
        $('h1').replaceChildren(...chapters[i].split('|').map(t=>{
          const line=document.createElement('span');line.textContent=t.replace(/。$/,'');
          if(t.endsWith('。')){let dot=document.createElement('b');dot.textContent='。';line.append(dot)}return line;
        }));
        $('.caption').textContent=captions[i]||captions.at(-1);
      }
      range.value=Math.round(progress*1000);
      range.style.setProperty('--fill',progress*100+'%');
      range.setAttribute('aria-valuetext',Math.round(progress*100)+'%');
      $('.number').textContent=Math.round(progress*100)+' / 100';
      $('.frame label').textContent=camera?'F / '+String(Math.round(progress*120)+1).padStart(3,'0'):'';
      if(!auto)icon();
      if(!failed&&Number.isFinite(video.duration)){
        target=camera?Math.round(progress*120)/24:Math.max(0,video.duration-.02)*progress;
        seek();
      }
    }
    function icon(){
      const label=auto?'一時停止':progress>=.999?'もう一度再生':'再生';
      if(play.getAttribute('title')===label)return;
      play.title=label;play.setAttribute('aria-label',label);
      play.innerHTML='<svg width="21" height="21" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">'+(auto?'<path d="M4 3h4v14H4zm8 0h4v14h-4z"/>':progress>=.999?'<path fill="none" stroke="currentColor" stroke-width="2" d="M3 9a7 7 0 1 1 2 6M3 3v6h6"/>':'<path d="M5 2L18 10 5 18Z"/>')+'</svg>';
    }
    function stop(){cancelAnimationFrame(auto);auto=0;icon()}
    const apply=value=>{
      if(!reduce.matches&&extent()>0){
        offset=window.scrollY+this.getBoundingClientRect().top+extent()*value;
        window.scrollTo({top:offset,behavior:'instant'});
      }
      render(value);
    };
    const follow=()=>{
      if(raf||reduce.matches)return;
      raf=requestAnimationFrame(()=>{
        raf=0;
        if(!extent())return;
        if(auto&&Math.abs(window.scrollY-offset)>2)stop();
        if(!auto)render(-this.getBoundingClientRect().top/extent());
      });
    }
    function run(){
      status('');if(auto){stop();return}
      let start=progress>.998?0:progress,epoch=performance.now();
      const tick=t=>{
        let next=clamp(start+(t-epoch)/((video.duration||5)*1000));
        apply(next);
        if(next>=1)stop();else auto=requestAnimationFrame(tick);
      };
      auto=requestAnimationFrame(tick);icon();
    }
    const choose=src=>{
      const image=new Image();
      image.onload=()=>{
        if(signal.aborted||image!==this.pending)return;
        photo=image;canvas.hidden=false;$('.reset').hidden=false;
        if(src.startsWith('blob:')){stop();apply(1);status('写真を変更しました。再生で最初から確認できます。')}
        paint(failed?120:Math.round(video.currentTime*24));
      };
      image.onerror=()=>status('画像を開けません。JPEG・PNG・WebPをお試しください。');
      this.pending=image;image.src=src;
    }
    on($('.upload'),'click',()=>file.click());
    on(file,'change',()=>{
      const f=file.files[0];if(!f)return;
      file.value='';
      if(!['image/png','image/jpeg','image/webp'].includes(f.type)||f.size>20*1024*1024)return status('20MB以下のJPEG・PNG・WebPを選んでください。');
      if(url)URL.revokeObjectURL(url);
      url=URL.createObjectURL(f);choose(url);
    });
    on($('.reset'),'click',()=>{
      if(url)URL.revokeObjectURL(url);url=null;this.pending=photo=null;paint(Math.round(video.currentTime*24));status('');$('.reset').hidden=true;
    });
    on(play,'click',run);
    on(range,'input',()=>{stop();apply(Number(range.value)/1000)});
    on($('.cue'),'click',()=>{stop();if(progress>=.999||reduce.matches)window.scrollBy({top:innerHeight,behavior:'instant'});else apply(Math.min(1,progress+.25))});
    on(video,'loadedmetadata',()=>render(progress));
    on(video,'loadeddata',()=>{paint(Math.round(video.currentTime*24))});
    on(video,'seeked',()=>{video.removeAttribute('poster');paint(Math.round(video.currentTime*24));seek()});
    on(video,'error',()=>{
      failed=true;stop();play.disabled=range.disabled=true;
      $('.fallback').src=attr('end-image')||attr('poster');$('.fallback').alt=attr('alt');$('.fallback').hidden=false;
      video.hidden=true;paint(120);status('動画の代わりに静止画を表示しています。');
    });
    on(window,'scroll',follow);on(window,'resize',follow);on(reduce,'change',()=>{stop();follow()});
    for(const input of ['wheel','touchstart','keydown'])on(window,input,()=>{if(auto)stop()});
    video.setAttribute('aria-label',attr('alt')||'スクロールに連動する動画');
    video.muted=true;
    if(attr('poster'))video.poster=attr('poster');
    if(camera&&attr('photo'))choose(attr('photo'));
    render(0);follow();
    let movie;
    const observer=new IntersectionObserver(async entries=>{
      if(!entries[0].isIntersecting)return;
      observer.disconnect();
      video.preload='auto';
      // The short clip stays seekable even on hosts without byte ranges.
      const src=new URL(attr('src'),document.baseURI);
      try{
        const result=await fetch(src,{signal});
        if(!result.ok)throw Error(result.status);
        const blob=await result.blob();
        if(!signal.aborted)video.src=movie=URL.createObjectURL(blob);
      }catch{if(!signal.aborted)video.src=src.href}
    },{rootMargin:'600px'});
    observer.observe(this);
    this.cleanup=()=>{if(movie)URL.revokeObjectURL(movie);observer.disconnect();stop();cancelAnimationFrame(raf);clearTimeout(notice);if(url)URL.revokeObjectURL(url)};
  }
  disconnectedCallback(){this.events.abort();this.cleanup()}
}
customElements.define('scroll-film',ScrollFilm);
})();
