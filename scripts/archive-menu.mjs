// Keep the archive on the public shell even when the daily snapshot predates it.
function required(text, pattern) {
  const match = text.match(pattern);
  if (!match) throw new Error('Missing public navigation fragment: ' + pattern);
  return match[0];
}

export function applyArchiveHeader(home, archive) {
  const header = required(home, /<header class=['"]site-header['"] id=['"]site-header['"]>[\s\S]*?<\/header>/);
  const drawer = required(home, /\/\* ---- Conventional public mobile drawer[^]*?(?=\/\* ---- Clear Sky Rose)/);
  const controller = required(home, /var header = document\.getElementById\('site-header'\);[^]*?(?=\/\/ ---- Scroll fade-up)/);
  const old = /<header class=['"]site-header scrolled['"] aria-label=[^>]*>[^]*?<\/header><button class=['"]mobile-toggle generated-mobile-toggle[^]*?<\/script>/;
  const installed = /<!-- public-menu:start -->[^]*?<!-- public-menu:end -->/;
  let page = archive.replace(installed, '').replace(old, '');
  if (page === archive || /id=['"]mobile-toggle['"]/.test(page)) throw Error('Unknown archive navigation');
  const block = [
    '<!-- public-menu:start -->', header,
    '<script>(function(){', controller.trim(), '})();</script>', '<!-- public-menu:end -->',
  ].join('\n');
  const style = '<style id="archive-menu">' + drawer.trim() + '\n' + archiveCSS.replaceAll('\r\n', '\n') + '</style>';
  page = page.replace(/<style id="archive-menu">[^]*?<\/style>/, '')
    .replace('</head>', () => style + '</head>')
    .replace(/<body\b[^>]*>/, tag => tag + block);
  if (!page.includes(block) || !page.includes(style)) throw Error('Archive shell missing');
  return page;
}

const archiveCSS = `
#site-header {
  --focus-ink:#183f41; --focus-blue:#087e79;
  margin:0; position:fixed!important; inset:0 0 auto!important;
  color:#183f41!important; line-height:1.82;
  background:rgba(255,254,251,.91)!important;
  border:0!important; border-bottom:1px solid #dbeae4!important;
  box-shadow:0 8px 26px -22px #15554b45!important;
  backdrop-filter:blur(14px);
}
#site-header .site-header-inner {max-width:1400px!important;justify-content:space-between;gap:12px!important}
#site-header .site-logo {flex:none;gap:10px!important}
#site-header .wordmark {font-size:23px!important;font-weight:900;letter-spacing:-.04em}
#site-header .word-ai {color:#087e79!important}
#site-header .site-logo-context {letter-spacing:.025em!important;font-size:12px;font-weight:800;line-height:1.2;color:#526968}
#site-header .site-logo,#site-header .word-ai,#site-header .site-logo-context {color:#087e79!important;-webkit-text-fill-color:#087e79!important}
@media(min-width:901px) {
  #site-header .site-header-inner > button:last-child {margin-left:0!important}
}
#site-header .site-nav {gap:18px!important;padding:3px!important;margin:0!important;border:none!important;background:none!important;box-shadow:none!important}
#site-header .site-nav .nav-link {padding:10px 3px!important;font-size:14px!important;font-weight:650!important;color:#183f41!important;border:none!important;background:none!important;box-shadow:none!important;white-space:nowrap}
#site-header .site-nav .nav-link:hover {color:#087e79!important}
@media(min-width:901px) {
  #site-header .site-nav {display:flex!important}
  #site-header .mobile-toggle {display:none!important}
  body:has(#site-header)>.container {padding-top:100px!important}
}
@media(min-width:901px) and (max-width:1100px) {
  #site-header .site-nav {gap:2px!important}
  #site-header .site-nav .nav-link {padding-inline:3px!important}
}
@media(max-width:900px) {
  #site-header .site-nav,#site-header .site-logo-context {display:none!important}
  #site-header .site-header-inner {gap:8px!important}
  #site-header .wordmark {font-size:19px!important}
  #site-header .mobile-toggle {order:3;white-space:nowrap!important;width:max-content!important;max-width:none!important;flex:none!important;color:white!important;background:#087e79!important;border:1px solid #087e79!important;box-shadow:0 5px 14px -8px #087e7960!important;border-radius:30px!important;padding:9px 12px!important;height:46px!important}
  #site-header .mobile-toggle:is(:hover,[aria-expanded=true]) {background:#086762!important}
  #site-header:has(.mobile-nav.open) {backdrop-filter:none!important;-webkit-backdrop-filter:none!important;background:#fffefa!important}
  #site-header :is(.mobile-nav,.mobile-nav-panel) {background:#fffefa!important;border-color:#d5e8e1!important;box-shadow:0 18px 36px -28px #15554b38!important}
  #site-header .mobile-nav {inset:64px 0 0!important}
  #site-header .mobile-nav a {color:#183f41!important;border-color:#d5e8e1!important}
  #site-header .mobile-public-links a {min-height:48px!important}
  #site-header .mobile-link-arrow {color:#087e79!important}
  body:has(#site-header)>.container {padding-top:83px!important}
}
`;
