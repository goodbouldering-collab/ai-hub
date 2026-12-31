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
  let visible = true, reading = false, timer, drag;
  tour.style.setProperty('--tour-duration', interval + 'ms');
  function load(index) {
    const frame = frames[index];
    if (frame.dataset.src && !frame.hasAttribute('src')) frame.src = frame.dataset.src;
  }
  // The scroll effect moves the outer surface. Animate only the photograph
  // inside it, and leave the outgoing frame at its last pose as it fades.
  const shots = [
    [[1.01, 0, 0], [1.095, -3.8, 1.5]],
    [[1.17, 2, 5], [1.02, 0, 0]],
    [[1.16, -6, 1], [1.16, 6, -1]],
    [[1.05, 0, 1], [1, 0, 0]],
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
    const running = playing && visible && !document.hidden && !reading && !drag;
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
  // The photograph reaches the window edges, while the controls stay in
  // their original grid cell. Measure only after layout or a size change.
  const art = stage.querySelector('#hero-glass-art');
  const introduction = document.querySelector('#top .consult-start');
  function fitScene() {
    const box = tour.getBoundingClientRect();
    const copy = introduction.getBoundingClientRect();
    art.style.setProperty('--scene-left', -box.left + 'px');
    art.style.setProperty('--scene-width', document.documentElement.clientWidth + 'px');
    art.style.setProperty('--lead-height', Math.max(0, box.top - copy.top) + 'px');
  }
  if (art && introduction) {
    tour.classList.add('panorama');
    fitScene();
    if ('ResizeObserver' in window) {
      const observer = new ResizeObserver(fitScene);
      [tour, introduction, document.documentElement].forEach(el => observer.observe(el));
    } else window.addEventListener('resize', fitScene);
  }

  // Use the real frames for the reveal, so a drag and its release form one
  // continuous movement. A second selection always cancels the previous wipe.
  let sweep, tick;
  function clearSweep() {
    if (!sweep) return;
    cancelAnimationFrame(tick);
    sweep.frame.classList.remove('unfolding');
    sweep.previous.classList.remove('underneath');
    sweep = null;
  }
  function reveal(index, direction, amount) {
    if (!tour.classList.contains('panorama') || lite || motion.matches) return;
    const frame = frames[index];
    if (!frame.complete || !frame.naturalWidth) return;
    if (sweep?.frame !== frame) {
      clearSweep();
      const previous = frames[active];
      sweep = { frame, previous, direction, amount };
      previous.classList.add('underneath');
      frame.classList.add('unfolding');
      art.style.setProperty('--edge', direction > 0 ? '100%' : '0%');
    }
    sweep.amount = amount;
    paintEdge(amount);
  }
  function paintEdge(amount) {
    art.style.setProperty('--open', (amount * 115).toFixed(2) + '%');
    // When pulling from the left, start at the visible edge of the glass.
    art.style.setProperty('--offset', sweep.direction < 0 ? (1 - amount).toFixed(3) : 0);
  }
  function settle(end) {
    if (!sweep) return;
    const from = sweep.amount;
    const start = performance.now(), duration = 220 + 740 * Math.abs(end - from);
    function paint(now) {
      const t = Math.max(0, Math.min(1, (now - start) / duration));
      const value = end - (end - from) * (1 - t) ** 3;
      paintEdge(value);
      if (t < 1) tick = requestAnimationFrame(paint);
      else clearSweep();
    }
    tick = requestAnimationFrame(paint);
  }
  function show(to, manual = true, continuation = false) {
    if (!continuation) clearSweep();
    drag = null;
    tour.classList.remove('grabbing');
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
      if (!continuation) reveal(index, to > active ? 1 : -1, 0);
      settle(1);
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
    if (moveFocus) pages[active].querySelector('.tour-link').focus({preventScroll:true});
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
  // Leave vertical scroll, pinch zoom, links and the playback bar to the browser.
  stage.addEventListener('pointerdown', event => {
    if (!event.isPrimary || event.button !== 0 || event.target.closest('a,button,.tour-pages')) return;
    clearSweep();
    drag = { id:event.pointerId, x:event.clientX, y:event.clientY, width:stage.clientWidth };
    stage.setPointerCapture(event.pointerId);
    if (!lite && !motion.matches) load((active + pages.length - 1) % pages.length);
    schedule();
  });
  stage.addEventListener('pointermove', event => {
    if (!drag && event.pointerType === 'mouse' && !motion.matches && !lite) {
      const bounds = stage.getBoundingClientRect();
      art.style.setProperty('--glint', (100 * (event.clientY - bounds.top) / bounds.height).toFixed(1) + '%');
    }
    if (event.pointerId !== drag?.id) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!drag.horizontal) {
      if (Math.abs(dx) < 7 || Math.abs(dx) < Math.abs(dy) * 1.3) return;
      drag.horizontal = true;
      tour.classList.add('grabbing');
    }
    const direction = dx < 0 ? 1 : -1;
    const index = (active + direction + frames.length) % frames.length;
    if (sweep && sweep.direction !== direction) clearSweep();
    load(index);
    drag.direction = direction;
    reveal(index, direction, Math.min(.96, Math.abs(dx) / drag.width));
  });
  function release(event) {
    if (event.pointerId !== drag?.id) return;
    const dx = event.clientX - drag.x;
    const commit = event.type === 'pointerup' && drag.horizontal &&
      -dx * drag.direction >= Math.min(64, drag.width * .15);
    if (commit) show(active + drag.direction, true, !!sweep);
    else {
      drag = null;
      tour.classList.remove('grabbing');
      settle(0);
      schedule();
    }
  }
  for (const type of ['pointerup','pointercancel','lostpointercapture']) stage.addEventListener(type, release);
  motion.addEventListener('change', () => {
    if (!motion.matches) return;
    clearSweep();
    pause();
    for (const camera of cameras.values()) camera.cancel();
    cameras.clear();
  });
  document.addEventListener('visibilitychange', schedule);
  // Keep the page strip hidden. Arrows, keys and swiping reach every scene.
  nav.hidden = false;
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
