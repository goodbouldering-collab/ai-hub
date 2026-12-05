export function applyHomeOrbit(html, css) {
  const orbit = '<div class="home-orbit" aria-hidden="true"><i></i><i></i></div>';
  const shell = "<div class='focus-hero-shell'>";
  const oldNote = '<li>仕事を持ち込める</li>';
  const newNote = '<li>仕事を持ち込めます</li>';
  if (!html.includes(shell) || !(html.includes(oldNote) || html.includes(newNote))) {
    throw Error('Expected homepage hero and trust note');
  }
  const style = '<style id="home-orbit-style">' + css.replaceAll('\r\n', '\n').trim() + '</style>';
  const clean = html.replace(/<style id="home-orbit-style">[^]*?<\/style>/, '').replace(orbit, '');
  return clean.replace('</head>', style + '</head>').replace(shell, orbit + shell).replace(oldNote, newNote);
}
