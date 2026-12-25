(() => {
  const teaser = document.querySelector('.daily-spotlight');
  const news = document.querySelector('.daily-ai-news');
  if (!teaser && !news) return;
  const {issues, weeks} = JSON.parse(document.getElementById('news-calendar').textContent);
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  };
  const button = (label, action, cls) => {
    const node = el('button', label, cls);
    node.type = 'button';
    node.addEventListener('click', action);
    return node;
  };
  const short = d => d.slice(5).split('-').map(Number).join('/');
  const stamp = d => short(d) + '（' + '日月火水木金土'[new Date(d+'T00:00:00Z').getUTCDay()] + '）';
  const indexFor = d => Math.max(0, issues.findIndex(x => x.date === d));
  const route = () => new URL(location.href).searchParams;
  const direct = i => i ? '/ai-news/?date=' + issues[i].date : '/ai-news/';
  const motion = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  let current = 0;
  const bar = el('div', '', 'issue-bar');
  bar.setAttribute('role','group');
  bar.setAttribute('aria-label','日付を選んでAIニュースを読む');
  const dates = el('div', '', 'issue-days');
  const newer = button('‹', () => go(current-1), 'issue-step');
  const older = button('›', () => go(current+1), 'issue-step');
  newer.setAttribute('aria-label','新しい日へ');
  older.setAttribute('aria-label','過去の日へ');
  const tabs = issues.map((item, i) => {
    const tab = button(short(item.date), () => go(i));
    tab.setAttribute('aria-label', item.date.slice(0,4)+'年'+stamp(item.date)+(i ? '' : ' 最新'));
    dates.append(tab);
    return tab;
  });
  dates.addEventListener('keydown', e => {
    if (!['ArrowRight','ArrowLeft','Home','End'].includes(e.key)) return;
    e.preventDefault();
    const i = e.key === 'Home' ? 0 : e.key === 'End' ? tabs.length-1 : current+(e.key==='ArrowRight'?1:-1);
    if (tabs[i]) { go(i); tabs[i].focus({preventScroll:true}); }
  });
  bar.append(newer, dates, older);
  function align(behavior) {
    const visible = Number(dates.style.getPropertyValue('--visible')) || 1;
    const start = tabs[Math.max(0, current - Math.floor(visible/2))];
    dates.scrollTo({left:start.offsetLeft,behavior});
  }
  new ResizeObserver(() => {
    const width = dates.clientWidth;
    if (!width) return;
    const count = Math.max(1,Math.floor(width/(width<360 ? 56 : 68)));
    const gap = parseFloat(getComputedStyle(dates).columnGap);
    dates.style.setProperty('--visible',String(count));
    dates.style.setProperty('--day',((width+gap)/count-gap)+'px');
    align('instant');
  }).observe(dates);
  const panel = el('div', '', 'issue-panel');
  const status = el('span', '', 'issue-status');
  status.setAttribute('role','status');
  const months = new Map();
  const card = row => {
    const item = el('div','', 'issue-story');
    const source = el('a', (row.source ? row.source+' · '+short(row.published)+' 発表' : '公式情報')+' ↗');
    source.href = row.url;
    source.rel = 'noopener';
    source.target = '_blank';
    item.append(el('strong',row.title));
    if (row.summary) item.append(el('div',row.summary));
    if (row.example) item.append(el('div',row.example));
    item.append(source);
    return item;
  };
  const original = teaser ? teaser.querySelector('a').cloneNode(true) : null;
  const live = news ? [...news.parentNode.children].filter(n =>
    n.matches('.daily-ai-news,.codex-update-guide,.codex-feature-card')) : [];
  let month;
  if (teaser) {
    const link = el('a','30日の動き','issue-month');
    link.href = '/ai-news/?view=month';
    bar.append(link);
    teaser.append(bar, status);
  } else {
    month = el('details','','issue-summary');
    const summary = el('summary','30日の動き');
    const grid = el('div','','issue-weeks');
    grid.append(el('b','期間'),el('b','AIニュース'),el('b','Codex'));
    for (const week of weeks) {
      grid.append(el('small',short(week.start)+'〜'+short(week.end)));
      for (const topic of [week.ai,week.codex]) {
        if (!topic) {grid.append(el('span','更新なし')); continue;}
        const i = issues.findIndex(item => item.date === topic.date);
        grid.append(i === -1 ? el('span',topic.title) : button(topic.title, () => {
          month.open = false;
          go(i);
          bar.scrollIntoView({block:'start'});
        }));
      }
    }
    month.append(summary, grid);
    news.before(bar, month, status, panel);
    panel.hidden = true;
  }
  const animate = (node, delta) => {
    if (delta && motion && node.animate) node.animate([
      {transform:'translateX('+Math.sign(delta)*12+'%)',opacity:.35},
      {transform:'translateX(0)',opacity:1}
    ],{duration:290,easing:'ease-out'});
  };
  async function go(i, navigate=true) {
    if (!issues[i]) return;
    const delta = i-current;
    current = i;
    const item = issues[i];
    newer.disabled = !i;
    older.disabled = i === issues.length-1;
    tabs.forEach((tab,j) => {
      tab.tabIndex = i === j ? 0 : -1;
      tab.setAttribute('aria-current', i===j ? 'date' : 'false');
    });
    align(delta && motion && navigate ? 'smooth' : 'instant');
    status.textContent = stamp(item.date)+' '+item.headline;
    if (teaser) {
      const link = original.cloneNode(true);
      if (i) {
        link.href = direct(i);
        link.querySelector('time').dateTime = item.date;
        link.querySelector('time').textContent = stamp(item.date);
        link.querySelector('em').textContent = item.review ? '振り返り' : '注目';
        link.querySelector('strong').textContent = item.headline;
        link.querySelector('.morning-open').textContent = item.count+'本を読む →';
      }
      teaser.dataset.newsDate = item.date;
      teaser.querySelector('a').replaceWith(link);
      animate(link,delta);
      return;
    }
    if (navigate && (delta || route().has('view'))) history.pushState(null,'',direct(i));
    live.forEach(node => node.classList.toggle('issue-off', i !== 0));
    panel.hidden = !i;
    panel.replaceChildren();
    if (!i) {animate(news,delta);return;}
    const key = item.date.slice(0,7);
    panel.append(el('div','読み込み中…'));
    try {
      if (!months.has(key)) months.set(key,fetch('/ai-news/history/'+key+'.json?v='+issues[0].date)
        .then(r => {if (!r.ok) throw Error(); return r.json();}));
      const data = await months.get(key);
      if (current !== i) return;
      const issue = data.news[item.date];
      const heading = item.date.replaceAll('-', '/')+'（'+stamp(item.date).split('（')[1];
      panel.replaceChildren(el('h2',heading+(item.review ? ' 振り返り' : ' AIニュース')));
      if (item.review) panel.append(el('small','当日の調査から選んだ話題です。'));
      if (issue.question) {
        const quiz = el('details');
        quiz.append(el('summary',issue.question),el('div',issue.answer));
        panel.append(quiz);
      }
      panel.append(...issue.items.map(card));
      const updated = Object.keys(data.codex).sort().reverse().find(d=>d<=item.date);
      if (updated) {
        panel.append(el('h2','Codex　'+short(updated)+' 更新'),...data.codex[updated].map(card));
      }
      animate(panel,delta);
    } catch {
      months.delete(key);
      if (current === i) panel.replaceChildren(el('div','記事を読み込めませんでした。'), button('もう一度読む',()=>go(i)));
    }
  }
  const swipe = area => {
    let start;
    area.addEventListener('touchstart', e => {
      start = e.touches.length===1 && !e.target.closest('.issue-bar') ? e.touches[0] : null;
    },{passive:true});
    area.addEventListener('touchcancel',()=>{start=null;});
    area.addEventListener('touchend',e=>{
      if (!start) return;
      const dx=e.changedTouches[0].clientX-start.clientX;
      const dy=e.changedTouches[0].clientY-start.clientY;
      start=null;
      if (Math.abs(dx)<45 || Math.abs(dx)<1.5*Math.abs(dy)) return;
      if (e.cancelable) e.preventDefault();
      go(current-Math.sign(dx));
      if (!teaser && bar.getBoundingClientRect().top<0) bar.scrollIntoView({block:'start'});
    },{passive:false});
  };
  (teaser ? [teaser] : [panel,...live]).forEach(swipe);
  function restore() {
    if (month) month.open = route().get('view') === 'month';
    go(month ? indexFor(route().get('date')) : 0,false);
  }
  restore();
  if (month) {
    addEventListener('popstate',restore);
    if (month.open || current) requestAnimationFrame(()=>bar.scrollIntoView({block:'start'}));
  }
})();
