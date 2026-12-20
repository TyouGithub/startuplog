// ── AIVISTA Workbench Service Worker ──
// 每次发版同步更新 CACHE_VERSION（与 index.html 的 VER 一致）
const CACHE_VERSION = '20261220-054';
const CACHE_NAME = `aivista-${CACHE_VERSION}`;

// 核心资源：离线也能打开工作台
const CORE_ASSETS = ['./', './index.html', './manifest.json', './icon32.png', './icon180.png', './icon192.png', './icon512.png', './logo.svg'];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      // 逐个缓存：任何一个失败都不影响整体安装
      .then(cache => Promise.all(CORE_ASSETS.map(url =>
        cache.add(url).catch(() => console.warn('[SW] 跳过缓存:', url))
      )))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys
        .filter(k => (k.startsWith('aivista-') || k.startsWith('aivideo-') || k.startsWith('startuplog-')) && k !== CACHE_NAME)
        .map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// 网络优先（拿最新），失败回退缓存（离线可用）
self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;                 // 写请求直接走网络
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;  // 跨域 API 不拦截
  if (url.pathname.endsWith('/sw.js')) return;

  event.respondWith(
    fetch(req, { cache: 'no-cache' })
      .then(res => {
        if (res && res.status === 200 && res.type === 'basic') {
          const clone = res.clone();
          caches.open(CACHE_NAME).then(c => c.put(req, clone)).catch(() => {});
        }
        return res;
      })
      .catch(() => caches.match(req).then(hit => hit || caches.match('./index.html')))
  );
});

self.addEventListener('message', event => {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
});
