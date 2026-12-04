
const CACHE = 'djalka-v6-market-search';

const FILES = [
  './market.css',
  './catalog.html',
  './admin.webmanifest',
  './config.js',
  './app.js',
  './icon.svg',
  './index.webmanifest',
  './admin-512.png',
  './business-192.png',
  './map-data.js',
  './index-192.png',
  './business-512.png',
  './index.html',
  './admin.html',
  './business.html',
  './index-512.png',
  './business.webmanifest',
  './admin-192.png'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(
        FILES.map(f => new Request(f, {
          cache: 'reload'
        }))
      ))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k =>
          k.startsWith('djalka-v') &&
          k !== CACHE
        ).map(k => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;

  const url = new URL(e.request.url);
  const base = new URL('./', self.location.href);

  if (url.origin !== self.location.origin) return;
  if (!url.pathname.startsWith(base.pathname)) return;

  let name = url.pathname.slice(base.pathname.length);

  if (!name) name = 'index.html';
  if (!FILES.includes('./' + name)) return;

  const target = new URL('./' + name, base);

  e.respondWith((async () => {
    const cache = await caches.open(CACHE);

    try {
      const response = await fetch(e.request, {
        cache: 'no-store'
      });

      if (response.ok) {
        try {
          await cache.put(target, response.clone());
        } catch (error) {
          console.warn(error);
        }
        return response;
      }

      return await cache.match(target) || response;

    } catch (error) {
      return await cache.match(target) ||
        new Response('Нет подключения к интернету', {
          status: 503
        });
    }
  })());
});
