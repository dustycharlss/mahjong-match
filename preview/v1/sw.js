// Service worker: precache everything, cache-first, works offline. Scope = folder it is served from.
const VERSION = "202612121634";
const CACHE = "mahjong-match-" + VERSION;
const FILES = ["./","./art/faces/bam1.svg","./art/faces/bam2.svg","./art/faces/bam3.svg","./art/faces/bam4.svg","./art/faces/bam5.svg","./art/faces/bam6.svg","./art/faces/bam7.svg","./art/faces/bam8.svg","./art/faces/bam9.svg","./art/faces/char1.svg","./art/faces/char2.svg","./art/faces/char3.svg","./art/faces/char4.svg","./art/faces/char5.svg","./art/faces/char6.svg","./art/faces/char7.svg","./art/faces/char8.svg","./art/faces/char9.svg","./art/faces/dot1.svg","./art/faces/dot2.svg","./art/faces/dot3.svg","./art/faces/dot4.svg","./art/faces/dot5.svg","./art/faces/dot6.svg","./art/faces/dot7.svg","./art/faces/dot8.svg","./art/faces/dot9.svg","./art/faces/flower-lotus.svg","./art/faces/flower-mum.svg","./art/faces/flower-orchid.svg","./art/faces/flower-plum.svg","./art/faces/fruit-cherry.svg","./art/faces/fruit-grapes.svg","./art/faces/fruit-orange.svg","./art/faces/fruit-pear.svg","./art/faces/fruit-strawberry.svg","./art/faces/fruit-watermelon.svg","./art/faces.json","./icons/apple-touch-icon.png","./icons/icon-192.png","./icons/icon-512.png","./icons/icon-maskable-512.png","./index.html","./js/app.js","./js/engine.js","./js/sound.js","./manifest.webmanifest","./styles.css"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("mahjong-match-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(hit => hit || fetch(e.request).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return res;
  }).catch(() => caches.match("./index.html"))));
});
