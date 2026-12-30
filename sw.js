// KP26 World Ledger service worker: offline shell for the checked
// monthly snapshot. Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab.
// SPDX-License-Identifier: AGPL-3.0-only
// Cache-first for the local shell only. This never makes data "live":
// the snapshot inside is labelled with its checked date in the app.
"use strict";
const CACHE = "kp26-world-ledger-2026-12-v19";
const SHELL = [
  "./", "./index.html", "./app/styles.css", "./app/data.js", "./app/app.js",
  "./app/i18n-dict.js", "./app/i18n.js", "./app/ui-fonts.css", "./app/pdf-fonts.js", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png"
];
self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))
    .then(() => self.skipWaiting()));
});
self.addEventListener("activate", event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return; // sources stay live links
  event.respondWith(caches.match(event.request, {ignoreSearch: true})
    .then(hit => hit || fetch(event.request).then(res => {
      // Country shards: cache after first lazy load (offline country data).
      if (res.ok && url.pathname.includes("/app/shards/")) {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put(event.request, copy));
      }
      return res;
    })));
});
