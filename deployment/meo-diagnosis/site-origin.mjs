import application from './published-worker.mjs';

const previousHost = 'aiclimb.aiclimb.workers.dev';
const canonicalHost = 'aisoudan.net';
const privatePath = /^\/(?:admin|api|ops|watch|health)(?:\/|$)/;
const articleExtension = /^(\/blog\/[^/]+)\.html$/;

export function withPublicSiteOrigin(worker) {
  return {
    async fetch(request, env, ctx) {
      const url = new URL(request.url);
      if (privatePath.test(url.pathname) || !['GET', 'HEAD'].includes(request.method)) {
        return worker.fetch(request, env, ctx);
      }
      if (url.hostname === previousHost) {
        url.protocol = 'https:';
        url.host = canonicalHost;
        url.pathname = url.pathname.replace(/\/index\.html$/, '/').replace(articleExtension, '$1');
        return Response.redirect(url.href, 301);
      }
      return worker.fetch(request, env, ctx);
    },
  };
}

export default withPublicSiteOrigin(application);
