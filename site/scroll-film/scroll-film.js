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
@media screen and (prefers-reduced-motion:no-preference){
  .picture{overflow:clip}
  .picture :is(canvas,video,.fallback){scale:var(--print-zoom,1)}
}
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
@media(prefers-reduced-motion:reduce){:host{height:100vh;height:100svh}}
/* The preview belongs to the page. Selected images never leave the browser. */
video{opacity:0}
.selection{display:flex;align-items:center;gap:12px;margin-top:18px;font-weight:bold;font-size:14px;color:#1a514d}
.selection img{width:58px;height:46px;border-radius:7px;object-fit:contain;background:#e7e5df}
.selection .reset{margin-left:5px;text-decoration:underline;text-underline-offset:4px;min-height:40px}
.copy{pointer-events:auto}
.status{pointer-events:none;line-height:1.55}
:host([inline]){height:auto;--pad:clamp(26px,5vw,80px);--accent:#087d71;color:#123f3a;
 background:linear-gradient(112deg,#f8f4e9,#e5f3eb);border-radius:inherit}
:host([inline]) .stage{height:auto;position:relative;grid-template-columns:minmax(0,1fr) minmax(0,1fr);
 grid-template-rows:auto;align-items:center;gap:clamp(20px,6vw,98px);padding:clamp(22px,3.2vw,52px) var(--pad);overflow:visible}
.viewer,.panel{min-width:0}
:host([inline]) .picture{width:min(100%,55svh);height:auto;aspect-ratio:1;margin:auto;mix-blend-mode:multiply}
:host([inline]) .frame{inset:2% 1%}
:host([inline]) .frame label{bottom:6px}
:host([inline]) .meta{letter-spacing:.15em;color:#765132}
:host([inline]) .meta:before{background:#edab51;border-radius:3px;transform:rotate(-12deg)}
h2{margin:.36em 0 .25em;font-size:clamp(28px,3.4vw,52px);line-height:1.45;letter-spacing:-.045em;font-weight:900}
:host([inline]) .caption{font-size:clamp(14px,1.2vw,18px);color:#35554e;line-height:1.8}
:host([inline]) footer{padding:8px 0 0;width:100%;margin:6px auto 0;border:0;gap:12px}
:host([inline]) .play{width:44px;height:44px}
:host([inline]) .tools{gap:14px}
:host([inline]) .actions{font-weight:700;gap:14px;flex-wrap:wrap;margin:20px 0 0}
:host([inline]) .upload{background:#00766e;min-height:46px}
:host([inline]) .upload:hover{background:#045752}
:host([inline]) .status{position:static;background:none;padding:0;border-radius:0;transform:none;max-width:100%;width:auto;
 font-size:13px;min-height:23px;color:#365952;margin:8px 0 12px}
:host([inline]) .status[data-error]{color:#9c351d}
:host([inline]) .help{display:inline-flex;align-items:center;gap:12px;font-size:14px;font-weight:bold;color:#00665f;
 min-height:36px;border-bottom:1px solid}
:host([inline]) .reset{min-height:42px;text-decoration:underline;text-underline-offset:4px}
.samples{display:flex;align-items:flex-start;gap:clamp(8px,1.2vw,16px);margin:18px 0 0}
.sample{display:grid;gap:6px;justify-items:center;font-size:12px;line-height:1.4;font-weight:650;color:#395850;min-width:0;width:min(26%,98px)}
.sample img{width:100%;aspect-ratio:1.54;display:block;object-fit:cover;border-radius:10px}
.sample[aria-pressed=true] img{outline:3px solid #00766e;outline-offset:2px}
.sample[aria-pressed=true]{color:#00665f}
.sample:hover img{filter:brightness(1.08)}
:host([inline]) .selection{margin:0}
:host([inline]) .selection img{width:60px;height:46px;background:#fff}
:host([inline]) .selection span{display:none}
@media(max-width:800px){
 :host([inline]) .stage{display:flex;flex-direction:column;align-items:stretch;gap:12px;padding:24px clamp(16px,5vw,34px)}
 .panel{display:contents}
 :host([inline]) .copy{order:-1}
 :host([inline]) h2{font-size:clamp(24px,6.7vw,34px);margin:4px 0;line-height:1.36}
 :host([inline]) .caption{font-size:13px;line-height:1.55}
 :host([inline]) .picture{width:min(100%,34svh,334px)}
 :host([inline]) footer{padding:0;max-width:430px}
 :host([inline]) .meta{font-size:10px}
 .panel-tools{margin:auto;width:100%;max-width:430px}
 .samples{margin-top:4px;gap:14px}
 .sample{width:min(30%,92px);font-size:11px;gap:5px}
 .sample img{aspect-ratio:1.85}
 :host([inline]) .actions{margin-top:12px;gap:10px;font-size:13px}
 :host([inline]) .upload{padding:11px 15px;gap:7px;min-height:44px}
 :host([inline]) .status{margin:5px 0 0;font-size:12px;min-height:20px}
 :host([inline]) .help{font-size:13px;min-height:32px}
 :host([inline]) .selection img{width:45px;height:40px}
 .selection{margin-top:8px;font-size:12px;gap:8px}
 .selection img{height:36px;width:42px}
}
@media(max-height:680px){
 :host([inline]) .stage{gap:8px;padding-top:14px;padding-bottom:14px}
 :host([inline]) .meta,:host([inline]) .caption{display:none}
 :host([inline]) .picture{width:min(100%,34svh)}
 .selection{margin-top:4px;font-size:12px}
 :host([inline]) .picture{width:min(100%,clamp(158px,28svh,200px))}
 :host([inline]) .sample img{aspect-ratio:2.25}
 :host([inline]) .actions{margin-top:8px}
 :host([inline]) footer{margin-top:1px}
 :host([inline]) h2{margin:0}
 :host([inline]) .stage{padding-top:10px;gap:6px}
}
@media(min-width:801px) and (max-height:680px){
 :host([inline]) .picture{width:min(100%,50svh)}
}
@media(max-width:360px){
 :host([inline]) .actions{gap:7px;font-size:12px}
 :host([inline]) .upload{padding:10px 12px}
 :host([inline]) .selection img{width:36px}
 .selection{gap:6px}
}
</style>
    <div class="stage">
      <header><a class="brand"><i class="mark" aria-hidden="true"></i><span></span></a>
        <div class="actions"><a class="help">使い方 ↘</a>
        <button type="button" class="reset" hidden>元に戻す</button>
        <button type="button" class="upload"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2" y="2" width="16" height="16" rx="3"/><path d="M2 14l5-5 4 4 2-2 5 5"/><circle cx="13" cy="6" r="1"/></svg>写真を選ぶ</button>
        <input type="file" accept="image/jpeg,image/png,image/webp,image/avif,image/heic,image/heif" hidden></div></header>
      <div class="story"><div class="copy"><div class="meta"></div><h1></h1><p class="caption"></p></div>
      <div class="picture"><video playsinline muted preload="metadata"></video><img alt="" class="fallback"><canvas width="960" height="960" hidden></canvas>
      <div class="frame" aria-hidden="true"><i></i><i></i><i></i><i></i><label></label></div></div></div>
      <footer><div class="tools"><button type="button" class="play" aria-label="再生"></button><input type="range" min="0" max="1000" value="0" aria-label="映像の位置"><span class="number"></span></div>
      <button type="button" class="cue">SCROLL <i>↓</i></button></footer><div role="status" class="status" aria-live="polite"></div>
      <div class="selection" hidden><img alt="選んだ写真"><span>選んだ写真</span></div>
    </div>`;
    const $=s=>root.querySelector(s),attr=k=>this.getAttribute(k)||'';
    const video=$('video'),canvas=$('canvas'),range=$('[type=range]'),play=$('.play'),file=$('[type=file]'),ctx=canvas.getContext('2d');

    const camera=this.hasAttribute('camera-print'),inline=this.hasAttribute('inline');
    const stage=$('.stage'),picture=$('.picture'),still=$('.fallback'),selection=$('.selection');
    const captions=(attr('captions')||(camera?'スクロールでカメラを回してみよう。;そのまま、もう少し下へ。;上へ戻すと、写真も巻き戻ります。;「写真を選ぶ」で、好きな一枚に。':'下にスクロールすると映像が進みます。')).split(';');
    const chapters=(attr('chapters')||'スクロールで|動かす。').split(';');
    const reduce=matchMedia('(prefers-reduced-motion: reduce)');
    const signal=(this.events=new AbortController()).signal;
    const on=(el,type,fn)=>el.addEventListener(type,fn,{signal,passive:true});
    const clamp=x=>Math.max(0,Math.min(1,x));
    const group=className=>Object.assign(document.createElement('div'),{className});
    const samples=attr('samples')?attr('samples').split('|'):[];
    const names=attr('labels').split('|');
    const choices=group('samples'),msg=$('.status'),reset=$('.reset'),help=$('.help');
    const hint='写真はこの端末内だけで表示します。';
    const savedData=navigator.connection?.saveData;
    let progress=0,active=-1,raf=0,auto=0,offset=0,notice,waiting=false;
    let photo=null,selected='',request=0,photoUrl,started=false,movie,watchdog,atlas;
    let mode='waiting',target=0,lastFrame=-1,lastScroll=scrollY,manual=false;
    const ready=()=>mode==='movie'||mode==='atlas';
    function status(text='',error=false){
      clearTimeout(notice);
      msg.toggleAttribute('data-error',error);
      msg.textContent=text||(inline?hint:'');
      if(text&&!error)notice=setTimeout(()=>{msg.textContent=inline?hint:''},3500);
    }
    $('.brand span').textContent=attr('brand')||'FRAME';
    if(attr('home'))$('.brand').href=attr('home');
    help.hidden=!attr('controls-link');if(!help.hidden)help.href=attr('controls-link');
    $('.upload').hidden=!camera;
    if(inline){
      const viewer=group('viewer'),panel=group('panel'),tools=group('panel-tools');
      const title=document.createElement('h2');
      title.textContent=attr('title-text')||'写真が、動き出す。';
      $('h1').replaceWith(title);
      $('.meta').textContent='SCROLL FILM';
      $('.caption').textContent='下へスクロールして、写真をプリント。';
      help.textContent='スクロールフィルムの作り方 ↗';
      $('.cue').hidden=true;
      $('.actions').prepend($('.upload'),selection);
      viewer.append(picture,$('footer'));
      tools.append(choices,$('.actions'),msg,help);
      panel.append($('.copy'),tools);
      stage.replaceChildren(viewer,panel);
      choices.hidden=!samples.length;
      choices.setAttribute('role','group');
      choices.setAttribute('aria-label','掲載写真から選んで再生');
      samples.forEach((src,i)=>{
        const button=document.createElement('button'),img=new Image();
        button.type='button';button.className='sample';
        const name=names[i]||'作例 '+(i+1);
        button.setAttribute('aria-pressed',String(src===attr('photo')));
        button.setAttribute('aria-label',name+'の写真で再生');
        img.alt='';img.loading='lazy';img.src=src;
        button.append(img,name);choices.append(button);
        on(button,'click',()=>choose(src,true));
      });
    }else{
      $('.copy').append(selection);
      selection.append(reset);
    }
    status();
    video.muted=true;
    still.alt=attr('alt')||'スクロールで動くカメラ';
    if(attr('poster'))still.src=attr('poster');else still.hidden=true;
    canvas.setAttribute('role','img');canvas.setAttribute('aria-label',still.alt);
    video.setAttribute('aria-hidden','true');

    // Draw the print in the same coordinates as the 3D master, including its slot and final tilt.
    function drawPhoto(frame){
      if(!photo||frame<58)return;
      const {w,h,slot,top,angle}=printLayout(frame);
      ctx.save();ctx.beginPath();ctx.rect(0,0,960,slot);ctx.clip();
      ctx.translate(480,top+h/2);ctx.rotate(angle);ctx.translate(-w/2,-h/2);
      ctx.fillStyle='#fffefa';ctx.fillRect(.047*w,.047*w,.906*w,.906*w);
      const factor=w*.9/Math.max(photo.width,photo.height);
      const width=photo.width*factor,height=photo.height*factor;
      ctx.drawImage(photo,(w-width)/2,(w-height)/2,width,height);
      ctx.restore();
    }
    function paint(frame,force=false){
      if(!ctx||!ready()||signal.aborted)return;
      if(mode==='atlas')frame=3*Math.round(frame/3);
      if(!force&&camera&&lastFrame===frame)return;
      if(mode==='movie'&&(video.seeking||video.readyState<2))return;
      if(!camera&&video.videoWidth&&(canvas.width!==video.videoWidth||canvas.height!==video.videoHeight)){
        canvas.width=video.videoWidth;canvas.height=video.videoHeight;
      }
      if(camera&&frame===0&&attr('poster')){
        canvas.hidden=true;still.hidden=false;lastFrame=0;return;
      }
      if(mode==='atlas'){
        const index=frame/3,size=atlas.naturalWidth/7;
        ctx.drawImage(atlas,(index%7)*size,Math.floor(index/7)*size,size,size,0,0,960,960);
      }else ctx.drawImage(video,0,0,canvas.width,canvas.height);
      drawPhoto(frame);
      lastFrame=frame;canvas.hidden=false;still.hidden=true;
    }
    function seek(){
      if(mode==='atlas'){paint(Math.round(progress*120));return}
      if(mode!=='movie'||video.seeking||video.readyState<2)return;
      // Seek inside the selected frame, not on the rounded MP4 timestamp boundary.
      const frame=Math.round(progress*120);
      target=camera?(frame+(frame>0 ? .25 : 0))/24:Math.max(0,video.duration-.02)*progress;
      if(Math.abs(video.currentTime-target)>.001){
        video.currentTime=target;
        clearTimeout(watchdog);watchdog=setTimeout(fallback,2200);
      }else paint(Math.round(video.currentTime*24));
    }
    function icon(){
      const label=auto?'一時停止':progress>=.999?'もう一度再生':'再生';
      if(play.title===label)return;
      play.title=label;play.setAttribute('aria-label',label);
      play.innerHTML='<svg width="21" height="21" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">'+(auto?'<path d="M4 3h4v14H4zm8 0h4v14h-4z"/>':progress>=.999?'<path fill="none" stroke="currentColor" stroke-width="2" d="M3 9a7 7 0 1 1 2 6M3 3v6h6"/>':'<path d="M5 2L18 10 5 18Z"/>')+'</svg>';
    }
    function render(value){
      progress=clamp(value);
      // A close-up as the print clears the camera. Scale the drawn frame,
      // keeping the element used for scroll measurements and input stationary.
      if(camera){
        const finish=clamp((progress-.73)/.27);
        picture.style.setProperty('--print-zoom', (1+.19*finish*finish*(3-2*finish)).toFixed(4));
      }
      if(!inline){
        const i=camera&&chapters.length===4?(progress<.33?0:progress<.49?1:progress<.86?2:3):Math.min(chapters.length-1,Math.floor(progress*chapters.length));
        if(i!==active){
          active=i;
          $('.meta').textContent='FRAME  /  '+String(i+1).padStart(2,'0')+'   —   '+String(chapters.length).padStart(2,'0');
          $('h1').replaceChildren(...chapters[i].split('|').map(t=>{
            const line=document.createElement('span');line.textContent=t.replace(/。$/,'');
            if(t.endsWith('。')){const dot=document.createElement('b');dot.textContent='。';line.append(dot)}
            return line;
          }));
          const tip=photo&&camera&&!attr('captions')&&chapters.length===4&&i===3;
          $('.caption').textContent=tip?'左下のボタンでもう一度再生できます。':captions[i]||captions.at(-1);
        }
      }
      range.value=Math.round(progress*1000);
      range.style.setProperty('--fill',progress*100+'%');
      range.setAttribute('aria-valuetext',Math.round(progress*100)+'%');
      $('.number').textContent=Math.round(progress*100)+' / 100';
      $('.frame label').textContent=camera?'F / '+String(Math.round(progress*120)+1).padStart(3,'0'):'';
      icon();seek();
    }
    // The compact player follows its own passage through the viewport. Its buttons
    // never drive the page scroll. The full-size demo keeps the sticky timeline.
    const extent=()=>Math.max(0,this.offsetHeight-stage.offsetHeight);
    function stop(){waiting=false;cancelAnimationFrame(auto);auto=0;icon()}
    const apply=value=>{
      manual=true;
      if(!inline&&!reduce.matches&&extent()){
        offset=scrollY+this.getBoundingClientRect().top+extent()*value;
        scrollTo({top:offset,behavior:'instant'});
      }
      render(value);
    };
    const follow=()=>{
      if(raf||reduce.matches)return;
      raf=requestAnimationFrame(()=>{
        raf=0;
        if(signal.aborted||reduce.matches)return;
        const moved=Math.abs(scrollY-lastScroll)>1;
        lastScroll=scrollY;
        if(inline){
          if(manual&&!moved)return;
          if(moved){manual=false;if(auto||waiting)stop()}
          const box=picture.getBoundingClientRect();
          render((innerHeight*.84-box.top)/(innerHeight*.70));
        }else if(extent()){
          if(auto&&Math.abs(scrollY-offset)>2)stop();
          if(!auto)render(-this.getBoundingClientRect().top/extent());
        }
      });
    };
    function run(){
      if(auto||waiting){stop();return}
      if(!ready()){
        if(mode==='still')return;
        waiting=true;status('映像を準備しています…');load();return;
      }
      status();
      const start=progress>=.998?0:progress;
      const duration=mode==='atlas'||camera?5000:video.duration*1000;
      const epoch=performance.now();
      const tick=time=>{
        const next=clamp(start+(time-epoch)/duration);
        apply(next);
        if(next>=1)stop();else auto=requestAnimationFrame(tick);
      };
      apply(start);auto=requestAnimationFrame(tick);icon();
    }
    function showStill(){
      stop();mode='still';canvas.hidden=true;still.hidden=false;
      play.disabled=range.disabled=true;
      still.src=photo?selection.querySelector('img').src:attr('end-image')||attr('poster');
      status('映像を開けないため、写真を表示しています。',true);
    }
    function acceptMedia(type){
      clearTimeout(watchdog);
      mode=type;lastFrame=-1;
      render(progress);
      if(waiting){waiting=false;run()}
    }
    function fallback(){
      if(signal.aborted||['fallback','atlas','still'].includes(mode))return;
      clearTimeout(watchdog);
      if(!attr('frames')||!camera||!ctx){showStill();return}
      mode='fallback';
      atlas=new Image();
      if(location.protocol!=='file:')atlas.crossOrigin='anonymous';
      atlas.onload=()=>{if(!signal.aborted)acceptMedia('atlas')};
      atlas.onerror=()=>{if(!signal.aborted)showStill()};
      atlas.src=attr('frames');
    }
    async function load(){
      if(started)return;
      started=true;
      if(!ctx||!video.canPlayType('video/mp4')||(savedData&&attr('frames'))){fallback();return}
      video.preload='auto';
      watchdog=setTimeout(fallback,6500);
      const src=new URL(attr('src'),document.baseURI);
      try{
        const response=await fetch(src,{signal});
        if(!response.ok)throw Error(response.status);
        const blob=await response.blob();
        if(!signal.aborted&&mode==='waiting'){video.src=movie=URL.createObjectURL(blob);video.load()}
      }catch{
        if(!signal.aborted&&mode==='waiting'){video.src=src.href;video.load()}
      }
    }
    on(video,'loadeddata',()=>{if(mode==='waiting')acceptMedia('movie')});
    on(video,'canplay',()=>{if(mode==='waiting')acceptMedia('movie')});
    on(video,'seeked',()=>{
      if(signal.aborted||mode!=='movie')return;
      clearTimeout(watchdog);
      paint(Math.round(video.currentTime*24));
      seek();
    });
    on(video,'error',fallback);

    function showSelection(src,local){
      const sample=samples.indexOf(src);
      selection.hidden=!local;
      reset.hidden=!local&&src===attr('photo');
      Array.from(choices.children).forEach((button,i)=>button.setAttribute('aria-pressed',String(i===sample)));
      if(!inline&&local)selection.querySelector('span').textContent='選んだ写真';
      lastFrame=-1;active=-1;
    }
    // Decode, correct browser-supported orientation and cap the render copy.
    // Keep the last valid picture if the file cannot be decoded or is superseded.
    async function choose(src,preview=false,local=false){
      const ticket=++request;
      if(preview)stop();
      if(!src){
        photo=null;selected='';selection.querySelector('img').removeAttribute('src');
      }else{
        const img=new Image();
        if(!local&&location.protocol!=='file:')img.crossOrigin='anonymous';
        img.src=src;
        try{
          await img.decode();
          if(signal.aborted||ticket!==request)return;
          const scaled=document.createElement('canvas');
          const ratio=Math.min(1,1200/Math.max(img.naturalWidth,img.naturalHeight));
          scaled.width=Math.max(1,Math.round(img.naturalWidth*ratio));
          scaled.height=Math.max(1,Math.round(img.naturalHeight*ratio));
          scaled.getContext('2d').drawImage(img,0,0,scaled.width,scaled.height);
          selection.querySelector('img').src=local?scaled.toDataURL('image/jpeg',.88):src;
          photo=scaled;selected=src;
        }catch{
          if(!signal.aborted&&ticket===request)status('この写真を開けません。JPEG・PNG・WebPでお試しください。',true);
          return;
        }finally{
          if(local){URL.revokeObjectURL(src);if(src===photoUrl)photoUrl=null}
        }
      }
      showSelection(selected,local);
      if(preview&&inline){
        const rect=stage.getBoundingClientRect();
        const room=innerHeight-(innerWidth>800?82:152);
        if(rect.top<70||rect.bottom>innerHeight-(innerWidth>800?6:68)){
          const top=scrollY+rect.top-76+Math.max(0,(rect.height-room)/2);
          scrollTo({top,behavior:'instant'});
        }
      }
      if(mode==='still'){showStill();return}
      if(!preview){seek();return}
      lastScroll=scrollY;
      if(reduce.matches){
        apply(1);load();status('写真を変更しました。再生ボタンで動かせます。');
      }else{
        apply(0);run();
      }
    }
    on($('.upload'),'click',()=>file.click());
    on(file,'change',()=>{
      const f=file.files[0];file.value='';
      if(!f)return;
      if(f.size>20*1024*1024)return status('20MB以下の写真を選んでください。',true);
      if(!/^(image\/(jpeg|png|webp|avif|heic|heif))$/i.test(f.type)&&
        (f.type||!/[.](jpe?g|png|webp|avif|heic|heif)$/i.test(f.name)))
        return status('JPEG・PNG・WebPなどの写真を選んでください。',true);
      if(photoUrl)URL.revokeObjectURL(photoUrl);
      photoUrl=URL.createObjectURL(f);
      choose(photoUrl,true,true);
    });
    on(reset,'click',()=>{status();choose(attr('photo'),true)});
    on(play,'click',run);
    on(range,'input',()=>{stop();status();load();apply(Number(range.value)/1000)});
    on($('.cue'),'click',()=>{
      stop();if(progress>=.999)scrollBy({top:innerHeight,behavior:'instant'});
      else{load();apply(Math.min(1,progress+.25))}
    });
    on(window,'scroll',follow);on(window,'resize',follow);
    on(reduce,'change',()=>{stop();manual=false;follow()});
    for(const input of ['wheel','touchstart','keydown'])on(window,input,event=>{
      if(auto&&!event.composedPath().includes(play))stop();
    });
    render(0);follow();
    let observer;
    const init=()=>{
      if(camera&&attr('photo')&&!request)choose(attr('photo'));
      if(!inline||(!reduce.matches&&!savedData))load();
    };
    if('IntersectionObserver' in window){
      observer=new IntersectionObserver(entries=>{
        if(!entries.some(entry=>entry.isIntersecting))return;
        observer.disconnect();init();
      },{rootMargin:'550px'});
      observer.observe(this);
    }else init();
    on(reduce,'change',()=>{if(!reduce.matches&&!savedData&&this.getBoundingClientRect().top<innerHeight+550)load()});
    this.cleanup=()=>{
      observer?.disconnect();stop();cancelAnimationFrame(raf);
      clearTimeout(watchdog);clearTimeout(notice);
      if(movie)URL.revokeObjectURL(movie);
      if(photoUrl)URL.revokeObjectURL(photoUrl);
    };
  }
  disconnectedCallback(){this.events.abort();this.cleanup()}
}
customElements.define('scroll-film',ScrollFilm);
})();
