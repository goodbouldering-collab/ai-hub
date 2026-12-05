export function startHomeMotion() {
  const hero = document.querySelector('.focus-hero');
  const orbit = hero.querySelector('.home-orbit');
  const button = hero.querySelector('#motion-control');
  const sections = [...document.querySelectorAll('main > section')].filter(section => section !== hero);
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const key = 'aisoudan.home.motion';
  let choice;
  try { choice = localStorage.getItem(key); } catch {}
  let enabled;
  let frame = 0;
  const clamp = value => Math.max(0, Math.min(1, value));
  function draw() {
    frame = 0;
    if (!enabled) return;
    const rect = orbit.parentElement.getBoundingClientRect();
    const travel = Math.max(100, Math.min(innerHeight, rect.height) * .72);
    orbit.style.setProperty('--angle', (360 * (Math.max(0, scrollY) / travel)).toFixed(2) + 'deg');
    for (const section of sections) {
      const remaining = clamp((section.getBoundingClientRect().top - (parseFloat(section.style.getPropertyValue('--arrival')) || 0) - innerHeight * .68) / (innerHeight * .32));
      section.style.setProperty('--arrival', (remaining * 38).toFixed(2) + 'px');
    }
  }
  function schedule() { if (enabled && !frame) frame = requestAnimationFrame(draw); }
  function sync() {
    enabled = choice === 'on' || (choice !== 'off' && !preference.matches);
    document.body.dataset.homeMotion = enabled ? 'on' : 'off';
    button.setAttribute('aria-pressed', String(enabled));
    button.textContent = enabled ? '動きをオフにする' : '動きをオンにする';
    button.hidden = false;
    draw();
  }
  button.addEventListener('click', () => {
    choice = enabled ? 'off' : 'on';
    try { localStorage.setItem(key, choice); } catch {}
    sync();
  });
  preference.addEventListener('change', sync);
  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', schedule);
  sync();
}

export function applyHomeOrbit(html, css) {
  const orbit = '<div class="home-orbit" aria-hidden="true"><i></i><i></i></div>';
  const control = '<button id="motion-control" aria-label="動き" aria-pressed="false" type="button" hidden></button>';
  const surface = '<div class="hero-glass-surface">';
  const trust = "<ul class='focus-trust'>";
  if (!html.includes(surface) || !html.includes(trust)) throw Error('Expected homepage hero image and trust list');
  const clean = html.replace(/<style id="home-orbit-style">[^]*?<\/style>/, '')
    .replace(/<script id="home-motion-script">[^]*?<\/script>/, '').replace(orbit, '').replace(control, '');
  const style = '<style id="home-orbit-style">' + css.trim() + '</style>';
  const script = '<script id="home-motion-script">(' + startHomeMotion.toString() + ')();</script>';
  return clean.replace('</head>', style.replaceAll('\r\n', '\n') + '</head>')
    .replace(surface, surface + orbit).replace(trust, control + trust)
    .replace('<li>仕事を持ち込める</li>', '<li>仕事を持ち込めます</li>')
    .replace('</body>', script.replaceAll('\r\n', '\n') + '</body>');
}
