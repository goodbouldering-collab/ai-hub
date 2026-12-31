/* Local navigation only: no generation, network requests, or input storage. */
(() => {
 'use strict';
 if (!document.body.classList.contains('studio-editorial') || document.body.classList.contains('studio-login') || document.body.dataset.focusedUx) return;
 document.body.dataset.focusedUx='true';
 const normalize=value=>String(value).normalize('NFKC').toLocaleLowerCase().trim();
 const matches=(text,query)=>normalize(query).split(/\s+/).every(word=>normalize(text).includes(word));
 const make=(tag,cls,text)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(text)el.textContent=text;return el;};

 const adminHub=document.querySelector('[data-ux-admin-hub]');
 if(adminHub && /^\/admin\/?$/.test(location.pathname)){adminHub.hidden=false;const original=document.querySelector('body > .container');if(original){original.hidden=true;original.classList.add('ux-original-admin');}}
 const taskBrowser=document.querySelector('.ux-task-browser');
 if(taskBrowser){
  const controls=taskBrowser.querySelector('.ux-task-controls'),search=taskBrowser.querySelector('input'),cards=[...taskBrowser.querySelectorAll('.ux-task-card')],buttons=[...taskBrowser.querySelectorAll('[data-ux-filter]')];
  let category='all';
  const render=()=>{cards.forEach(card=>{card.hidden=!(category==='all'||card.dataset.uxCategory===category)||!matches(card.textContent+' '+card.dataset.uxKeywords,search.value);});const count=cards.filter(c=>!c.hidden).length;taskBrowser.querySelector('.ux-empty').hidden=count!==0;taskBrowser.querySelector('.ux-result-status').textContent=`${count}件の作業`;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.uxFilter===category)));};
  buttons.forEach(button=>button.addEventListener('click',()=>{category=button.dataset.uxFilter;if(category==='all')search.value='';render();}));
  search.addEventListener('input',()=>{category='all';render();});controls.hidden=false;render();
 }

 const header=document.querySelector('.site-header-inner');
 if(!header || typeof HTMLDialogElement==='undefined')return;
 const admin=document.body.classList.contains('studio-admin')||document.body.classList.contains('admin-page');
 let commands;
 if(admin){
  const unique=new Map();
  document.querySelectorAll('.admin-shared-header a[href],.ux-task-card').forEach(a=>{const href=a.getAttribute('href');if(!href?.startsWith('/')||href.startsWith('//')||href.includes('logout'))return;if(!unique.has(href))unique.set(href,{href,label:(a.querySelector('strong,h3')?.textContent||a.textContent).trim().replace(/\s+/g,' ')});});
  commands=[...unique.values()];
 }else commands=/* public-index */ null || [{label:'講習・相談コース',href:'/#packages'},{label:'AI実力診断',href:'/ai-agent-readiness/'},{label:'サイト診断',href:'/seo-llmo-diagnosis/'},{label:'AIニュース・Codex',href:'/ai-news/'},{label:'AIアプリサイト制作',href:'/ai-app-site/'},{label:'受講資料',href:'/lectures/index.html'},{label:'ブログ',href:'/blog/'},{label:'講師紹介',href:'/speaker.html'},{label:'実績サイト',href:'/#all-works'},{label:'困っている仕事を相談する',href:'/#contact'}];
 if(!commands.length)return;
 const launch=make('button','ux-launcher','探す');launch.type='button';launch.setAttribute('aria-haspopup','dialog');launch.setAttribute('aria-label',admin?'管理作業を探す':'目的のページを探す');
 const dialog=make('dialog','ux-command-dialog');dialog.setAttribute('aria-labelledby','ux-command-title');
 const top=make('div','ux-command-top');const title=make('h2','',admin?'どの作業へ進みますか？':'どこから始めますか？');title.id='ux-command-title';const close=make('button','ux-command-close','閉じる');close.type='button';top.append(title,close);
 const label=make('label','ux-search-label','キーワードで探す');const input=make('input');input.type='search';input.placeholder=admin?'記事、SNS、予定…':'講習、診断、資料…';input.autocomplete='off';label.append(input);
 const list=make('div','ux-command-results');const empty=make('p','ux-empty','見つかりませんでした。別の言葉で探してください。');empty.hidden=true;
 const count=make('p','ux-result-status');count.setAttribute('role','status');
 const indexed=!admin && commands.every(item=>item.group);
 const groups=make('div','ux-filters');
 const goal=make('select','ux-article-goal');
 goal.setAttribute('aria-label','記事を目的で絞る');
 const reset=make('button','ux-command-close','条件をクリア');
 reset.type='button';
 let selected='';
 if(indexed){
  dialog.classList.add('ux-public-search');
  title.textContent='AI相談のサイト内を検索';
  input.placeholder='例：録音、料金、ChatGPT';
  input.maxLength=120;
  groups.setAttribute('role','group');
  groups.setAttribute('aria-label','種類で絞り込む');
  for(const group of ['',...new Set(commands.map(item=>item.group))]){
   const button=make('button','',group||'すべて');
   button.type='button';
   button.dataset.group=group;
   button.addEventListener('click',()=>{selected=group;filter();});
   groups.append(button);
  }
  for(const value of ['',...new Set(commands.map(item=>item.goal).filter(Boolean))]){
   const option=make('option','',value||'記事の目的を選ぶ');
   option.value=value;
   goal.append(option);
  }
  goal.addEventListener('change',()=>filter());
  reset.addEventListener('click',()=>{selected='';input.value='';filter();input.focus();});
  list.id='ux-public-results';
  input.setAttribute('aria-controls',list.id);
  count.setAttribute('aria-live','polite');
 }
 const links=commands.map(item=>{const a=make('a','',item.label);a.href=item.href;if(indexed)a.prepend(make('small','',item.group));a.addEventListener('click',()=>dialog.close());list.append(a);return a;});
 if(indexed)dialog.append(top,label,groups,goal,count,empty,reset,list);
 else dialog.append(top,label,list,empty,count);
 document.body.append(dialog);header.append(launch);
 let previous;
 const fold=value=>normalize(value).replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96)).replace(/(\d),(?=\d{3})/g,'$1');
 const texts=commands.map(item=>fold([item.label,...(item.aliases||[]),item.group,item.goal,item.keywords].join(' ')));
 const filter=()=>{
  const query=fold(input.value);
  const terms=query.split(/\s+/);
  goal.hidden=selected!=='記事';
  if(goal.hidden)goal.value='';
  const found=[];
  links.forEach((link,i)=>{
   const item=commands[i];
   link.hidden=indexed
    ? (selected!=='' && selected!==item.group)||(goal.value && item.goal!==goal.value)||!terms.every(word=>texts[i].includes(word))
    : !matches(link.textContent,input.value);
   if(!link.hidden)found.push({link,rank:query && [item.label,...(item.aliases||[])].some(name=>fold(name).includes(query))?0:1});
  });
  empty.hidden=found.length!==0;
  if(indexed){
   for(const b of groups.children)b.setAttribute('aria-pressed',String(selected===b.dataset.group));
   for(const hit of found.sort((a,b)=>a.rank-b.rank))list.append(hit.link);
   list.scrollTop=0;
   reset.hidden=!(selected||query);
  }
  count.textContent=(indexed && !query && !selected?'検索候補 · ':'')+found.length+'件';
 };
 const open=()=>{if(dialog.open||document.querySelector('dialog[open]'))return;previous=document.activeElement;input.value='';selected='';filter();dialog.showModal();input.focus();};
 launch.addEventListener('click',open);close.addEventListener('click',()=>dialog.close());input.addEventListener('input',filter);
 dialog.addEventListener('keydown',event=>{
  if(event.isComposing||event.keyCode===229)return;
  const fromInput=event.target===input;
  if(!fromInput && (!indexed||!list.contains(event.target)))return;
  const visible=[...list.querySelectorAll('a:not([hidden])')];
  if(!visible.length)return;
  if(indexed && fromInput && event.key==='Enter'){
   event.preventDefault();visible[0].click();
  }else if(event.key==='ArrowDown'||(indexed && event.key==='ArrowUp')){
   event.preventDefault();
   const position=visible.indexOf(event.target);
   const next=event.key==='ArrowDown'?visible[position+1]:position<0?visible.at(-1):visible[position-1];
   (next||input).focus();
  }
 });
 dialog.addEventListener('keydown',event=>{if(!event.isComposing&&event.keyCode!==229&&event.key==='Escape'){event.preventDefault();event.stopPropagation();dialog.close();}});
 dialog.addEventListener('close',()=>{if(previous?.isConnected)previous.focus();});
 document.addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&!event.altKey&&event.key.toLowerCase()==='k'&&!document.querySelector('dialog[open]')){event.preventDefault();open();}});
})();
