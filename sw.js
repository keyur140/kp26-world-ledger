// KP26 World Ledger service worker: offline shell for the checked
// monthly snapshot. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab.
// SPDX-License-Identifier: AGPL-3.0-only
// Cache-first for the local shell only. This never makes data "live":
// the snapshot inside is labelled with its checked date in the app.
"use strict";
const CACHE = "kp26-world-ledger-2027-01-v25";
// Other KP26 apps live on the same origin (keyur140.github.io) and keep
// their own offline copies there: only this app's caches may be touched.
const MINE = "kp26-world-ledger-";
const SHELL = [
  "./", "./index.html", "./app/styles.css", "./app/data.js", "./app/app.js",
  "./app/i18n-dict.js", "./app/i18n.js", "./app/ui-fonts.css", "./app/pdf-fonts.js", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png",
  "./app/shards/index.json", "./app/monthly/additions.json"
];
const isShard = url => /\/app\/(shards|monthly)\//.test(new URL(url).pathname);
self.addEventListener("install", event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    // "reload" asks the server, not the browser's own store: a new app
    // must never be put together from new and old files.
    await cache.addAll(SHELL.map(u => new Request(u, {cache: "reload"})));
    // Countries opened before stay available offline after an update.
    const kept = new Set();
    for (const key of await caches.keys()) if (key !== CACHE && key.startsWith(MINE))
      for (const r of await (await caches.open(key)).keys())
        if (isShard(r.url)) kept.add(r.url);
    await Promise.all([...kept].map(u =>
      cache.add(new Request(u, {cache: "reload"})).catch(() => {})));
    await self.skipWaiting();
  })());
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(k => k !== CACHE && k.startsWith(MINE)).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
// The page names a country file it loaded before this worker was in charge.
self.addEventListener("message", event => {
  const url = event.data && event.data.kp26Keep;
  if (!url || new URL(url).origin !== self.location.origin || !isShard(url)) return;
  event.waitUntil(caches.open(CACHE).then(async c =>
    (await c.match(url)) || c.add(url)).catch(() => {}));
});
self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return; // sources stay live links
  event.respondWith(caches.open(CACHE)
    .then(c => c.match(event.request, {ignoreSearch: true}))
    .then(hit => hit || fetch(event.request).then(res => {
      // Country shards: cache after first lazy load (offline country data).
      if (res.ok && isShard(event.request.url)) {
        const copy = res.clone();
        event.waitUntil(caches.open(CACHE).then(c => c.put(event.request, copy)));
      }
      return res;
    })));
});
