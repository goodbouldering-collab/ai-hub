function startSectionMotion() {
  const sections = document.querySelectorAll('main > section:not(.focus-hero)');
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  let frame = 0;

  function draw() {
    frame = 0;
    for (const section of sections) {
      const offset = parseFloat(section.style.getPropertyValue('--arrival')) || 0;
      const top = section.getBoundingClientRect().top - offset;
      const remaining = Math.max(0, Math.min(1, (top - innerHeight * .68) / (innerHeight * .32)));
      section.style.setProperty('--arrival', (remaining * 38).toFixed(2) + 'px');
    }
  }
  function schedule() {
    if (!preference.matches && !frame) frame = requestAnimationFrame(draw);
  }
  function sync() {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    for (const section of sections) section.style.removeProperty('--arrival');
    schedule();
  }
  preference.addEventListener('change', sync);
  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', schedule);
  sync();
}

export function applyHomeOrbit(html, css) {
  const clean = html.replace(/<style id="(?:home-orbit-style|home-arrival-style)">[^]*?<\/style>/g, '')
    .replace(/<script id="(?:home-motion-script|home-arrival-script)">[^]*?<\/script>/g, '')
    .replace('<div class="home-orbit" aria-hidden="true"><i></i><i></i></div>', '')
    .replace(/<button id="motion-control"[^>]*>[^<]*<\/button>/, '');
  const style = '<style id="home-arrival-style">' + css.trim() + '</style>';
  const script = '<script id="home-arrival-script">(' + startSectionMotion.toString() + ')();</script>';
  return clean.replace('</head>', style.replaceAll('\r\n', '\n') + '</head>')
    .replace('<li>仕事を持ち込める</li>', '<li>仕事を持ち込めます</li>')
    .replace('</body>', script.replaceAll('\r\n', '\n') + '</body>');
}
