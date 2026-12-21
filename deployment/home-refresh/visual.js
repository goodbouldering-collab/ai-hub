(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const lite = navigator.connection?.saveData;
  const art = document.querySelector('#hero-glass-art');
  const nav = art.querySelector('.visual-nav');
  const [back, toggle, next] = nav.querySelectorAll('button');
  const frames = [art.querySelector('.hero-glass-surface img'), ...art.querySelectorAll('.visual-frames img')];
  const labels = ['AIエージェント講習のイメージ', '個別相談のイメージ', 'サイト制作のイメージ'];
  let active = 0, requested = 0, playing = !motion.matches && !lite, visible = true, timer;
  function schedule() {
    clearTimeout(timer);
    const action = playing ? '停止' : '再生';
    toggle.setAttribute('aria-label', '写真の自動切り替えを' + action);
    toggle.querySelector('path').setAttribute('d', playing ? 'M9 5v14m6-14v14' : 'M8 5l10 7-10 7Z');
    if (playing && visible && !document.hidden) timer = setTimeout(() => change(1), 6800);
  }
  async function change(step, manual = false) {
    if (manual) playing = false;
    requested = (requested + step + frames.length) % frames.length;
    const frame = frames[requested];
    schedule();
    if (!frame.src) frame.src = frame.dataset.src;
    try { await frame.decode(); } catch { if (!frame.naturalWidth) return; }
    if (frames[requested] !== frame) return;
    frames[active].classList.remove('visual-current');
    active = requested;
    frame.classList.add('visual-current');
    frames[0].setAttribute('aria-hidden', String(active !== 0));
    art.querySelector('figcaption').textContent = labels[active];
    nav.querySelector('.visual-count').textContent = '0' + (active + 1) + ' / 03';
  }
  back.addEventListener('click', () => change(-1, true));
  next.addEventListener('click', () => change(1, true));
  toggle.addEventListener('click', () => { playing = !playing; schedule(); });
  document.addEventListener('visibilitychange', schedule);
  nav.hidden = false;
  schedule();

  const film = document.querySelector('#visual-film');
  const canvas = film.querySelector('canvas');
  const ctx = canvas.getContext('2d');
  const video = document.createElement('video');
  video.playsInline = true;
  video.muted = true;
  let inView = false, queued = false, target = 0, fetching = false;
  function seek() {
    if (video.readyState >= 2 && !video.seeking && Math.abs(video.currentTime - target) > .001) {
      video.currentTime = target;
    }
  }
  function paint() {
    if (!inView || motion.matches || video.seeking || video.readyState < 2) return;
    // The decoder may not expose the first frame on loadeddata. Keep the poster underneath.
    if (target === 0) ctx.clearRect(0, 0, canvas.width, canvas.height);
    else ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    film.classList.add('film-ready');
    seek();
  }
  video.addEventListener('loadeddata', paint);
  video.addEventListener('seeked', paint);
  function track() {
    if (!inView || queued || motion.matches || lite) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      const box = canvas.getBoundingClientRect();
      const progress = (innerHeight * .84 - box.top) / (innerHeight * .70);
      target = Math.round(Math.min(1, Math.max(0, progress)) * 120) / 24;
      if (!film.classList.contains('film-ready')) paint();
      else seek();
    });
  }
  async function loadFilm() {
    if (!inView || lite || motion.matches || !ctx || !video.canPlayType('video/mp4')) return;
    track();
    if (fetching) return;
    fetching = true;
    try {
      const reply = await fetch('/scroll-film/camera.mp4');
      if (!reply.ok) return;
      video.src = URL.createObjectURL(await reply.blob());
      video.load();
    } catch { /* Keep the still image and the direct link to the interactive demo. */ }
  }
  motion.addEventListener('change', () => {
    if (motion.matches) { playing = false; schedule(); }
    else loadFilm();
  });
  if (!('IntersectionObserver' in window)) return;
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    schedule();
  }).observe(art);
  new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting;
    loadFilm();
  }, { rootMargin: '550px 0px' }).observe(film);
  addEventListener('scroll', track, { passive: true });
  addEventListener('resize', track);

  const appear = new IntersectionObserver(entries => {
    for (const item of entries) {
      if (!item.isIntersecting) continue;
      item.target.classList.add('visual-arrive');
      appear.unobserve(item.target);
    }
  }, {threshold: 0.04});
  document.querySelectorAll('#blog .editorial-feed__item, #packages .compact-course-card, .course-venue-common, ' +
    '#speaker .focus-split, #all-works .pf-carousel-wrap, #lectures .lecture-carousel-wrap, #flow .focus-step, ' +
    '#faq .visual-faq, #visual-film .focus-section-head, #contact .focus-contact-inner, #instagram .instagram-track')
    .forEach(el => appear.observe(el));
})();
