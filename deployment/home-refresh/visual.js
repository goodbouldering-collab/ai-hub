(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const lite = navigator.connection?.saveData;
  const tour = document.querySelector('#top .hero-tour');
  if (!tour) return;
  const stage = tour.querySelector('.tour-stage');
  const pages = [...tour.querySelectorAll('.tour-slide')];
  const frames = [...stage.querySelectorAll('.hero-glass-surface img, .visual-frames img')];
  const choices = tour.querySelector('.tour-choices');
  const buttons = [...choices.querySelectorAll('button')];
  const nav = tour.querySelector('.visual-nav');
  const [back, toggle, next] = nav.querySelectorAll('button');
  const status = tour.querySelector('.tour-status');
  const interval = 6500;
  let active = 0, playing = !motion.matches && !lite;
  let visible = true, reading = false, timer, startTouch;
  tour.style.setProperty('--tour-duration', interval + 'ms');
  function load(index) {
    const frame = frames[index];
    if (frame.dataset.src && !frame.hasAttribute('src')) frame.src = frame.dataset.src;
  }
  // The scroll effect moves the outer surface. Animate only the photograph
  // inside it, and leave the outgoing frame at its last pose as it fades.
  const shots = [
    [[1.01, 0, 0], [1.18, -6.5, 2]],
    [[1.17, 2, 5], [1.02, 0, 0]],
    [[1.16, -6, 1], [1.16, 6, -1]],
    [[.87, 0, 0], [1, 0, 0]],
    [[1.03, 0, 0], [1.20, 5, 7]],
    [[1.19, -5, -2], [1.01, 0, 0]],
    [[1.15, 5, 1], [1.15, -5, -1]],
    [[1.01, 0, 0], [1.18, -4, 3]],
  ];
  const cameras = new Map();
  function syncCamera(running) {
    const frame = frames[active];
    const camera = cameras.get(frame);
    if (!running) {
      camera?.pause();
      return;
    }
    if (motion.matches || lite || !frame.animate) return;
    if (camera) {
      camera.play();
      return;
    }
    const poses = shots[active] || shots[0];
    const keyframes = poses.map(([zoom, x, y]) => ({
      scale: String(zoom), translate: x + '% ' + y + '%',
    }));
    cameras.set(frame, frame.animate(keyframes, {
      duration: interval, easing: 'cubic-bezier(.28,.1,.65,.96)', fill: 'both',
    }));
  }
  let remaining = interval, started;
  function schedule() {
    if (timer !== undefined) {
      clearTimeout(timer);
      remaining = Math.max(0, remaining - (performance.now() - started));
      timer = undefined;
    }
    toggle.setAttribute('aria-label', playing ? '自動再生を一時停止' : '自動再生を開始');
    toggle.querySelector('path').setAttribute('d', playing ? 'M9 5v14m6-14v14' : 'M8 5l10 7-10 7Z');
    const running = playing && visible && !document.hidden && !reading;
    tour.classList.toggle('tour-running', running);
    syncCamera(running);
    if (running) {
      load((active + 1) % pages.length);
      started = performance.now();
      timer = setTimeout(() => show(active + 1, false), remaining);
    }
  }
  function pause() {
    playing = false;
    schedule();
  }
  function show(to, manual = true) {
    if (manual) playing = false;
    const index = (to + pages.length) % pages.length;
    if (index !== active) {
      clearTimeout(timer);
      timer = undefined;
      remaining = interval;
      cameras.get(frames[active])?.pause();
      cameras.get(frames[index])?.cancel();
      cameras.delete(frames[index]);
      load(index);
      const old = pages[active];
      old.setAttribute('inert', '');
      old.setAttribute('aria-hidden', 'true');
      frames[active].classList.remove('visual-current');
      buttons[active].setAttribute('aria-pressed', 'false');
      active = index;
      const page = pages[index], button = buttons[index];
      page.removeAttribute('inert');
      page.removeAttribute('aria-hidden');
      frames[index].classList.add('visual-current');
      buttons[index].setAttribute('aria-pressed', 'true');
      nav.querySelector('.visual-count').textContent =
        String(index + 1).padStart(2,'0') + ' / ' + String(pages.length).padStart(2,'0');
      if (manual) status.textContent = page.getAttribute('aria-label');
      if (choices.scrollWidth > choices.clientWidth + 1) {
        choices.scrollTo({left: button.offsetLeft + (button.offsetWidth - choices.clientWidth) / 2,
          behavior: motion.matches ? 'instant' : 'smooth'});
      }
    }
    schedule();
  }

  // The base picture stays under the others if a later image is unavailable.
  for (const frame of frames.slice(1)) {
    frame.addEventListener('error', () => { frame.hidden = true; });
  }
  frames[0].setAttribute('aria-hidden', 'true');
  back.addEventListener('click', () => show(active - 1));
  next.addEventListener('click', () => show(active + 1));
  toggle.addEventListener('click', () => { playing = !playing; schedule(); });
  buttons.forEach((button, index) => button.addEventListener('click', () => show(index)));
  tour.addEventListener('keydown', event => {
    if (event.metaKey || event.ctrlKey || event.altKey) return;
    if (!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
    event.preventDefault();
    const shift = event.key === 'ArrowLeft' ? -1 : 1;
    const index = event.key === 'Home' ? 0 : event.key === 'End' ? pages.length - 1 : active + shift;
    const moveFocus = choices.contains(event.target) || event.target.closest('.tour-link');
    show(index);
    if (moveFocus) buttons[active].focus({preventScroll:true});
  });
  tour.addEventListener('focusin', event => {
    if (event.target !== toggle || event.target.matches(':focus-visible')) pause();
  });
  // Let a visitor read a destination before following it, without changing
  // the link under their pointer. Explicit pause and manual choices persist.
  stage.addEventListener('pointerover', event => {
    if (!reading && event.pointerType === 'mouse' && event.target.closest('.tour-link')) {
      reading = true;
      schedule();
    }
  });
  stage.addEventListener('pointerout', event => {
    if (reading && !event.relatedTarget?.closest?.('.tour-link')) {
      reading = false;
      schedule();
    }
  });
  stage.addEventListener('touchstart', event => {
    startTouch = event.touches.length === 1 && !event.target.closest('a,button') ? event.touches[0] : null;
  }, {passive:true});
  stage.addEventListener('touchend', event => {
    if (!startTouch) return;
    const dx = event.changedTouches[0].clientX - startTouch.clientX;
    const dy = event.changedTouches[0].clientY - startTouch.clientY;
    startTouch = null;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.6) show(active + (dx < 0 ? 1 : -1));
  }, {passive:true});
  stage.addEventListener('touchcancel', () => { startTouch = null; });
  motion.addEventListener('change', () => {
    if (!motion.matches) return;
    pause();
    for (const camera of cameras.values()) camera.cancel();
    cameras.clear();
  });
  document.addEventListener('visibilitychange', schedule);
  nav.hidden = choices.hidden = false;
  schedule();
  if (!('IntersectionObserver' in window)) return;
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    schedule();
  }).observe(stage);
  const appear = new IntersectionObserver(entries => {
    for (const item of entries) {
      if (!item.isIntersecting) continue;
      item.target.classList.add('visual-arrive');
      appear.unobserve(item.target);
    }
  }, {threshold: 0.04});
  document.querySelectorAll('#blog .editorial-feed__item, #packages .compact-course-card, .course-venue-common, ' +
    '#speaker .focus-split, #all-works .pf-carousel-wrap, #lectures .lecture-carousel-wrap, #flow .focus-step, ' +
    '#faq .visual-faq, #contact .focus-contact-inner, #instagram .instagram-track')
    .forEach(el => appear.observe(el));
})();
