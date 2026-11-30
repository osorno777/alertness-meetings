// Minimal PWA Service Worker enabling native Install App on Android, Windows, Mac, and ChromeOS
const CACHE = "meetings-shell-v5";
self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(["/static/icon-bh-192.png?v=2", "/static/icon-alertness-192.png", "/static/icon-aai-192.png?v=1"])).catch(() => {})
  );
});
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET" || e.request.url.includes("/api/") || e.request.url.includes("/ws")) return;
  if (new URL(e.request.url).origin !== self.location.origin) return;  // CDN files keep their own (immutable) caching
  e.respondWith(fetch(e.request, { cache: "no-store" }).catch(() => caches.match(e.request)));
});
