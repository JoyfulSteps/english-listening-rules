const BUILD = "1ce9ef8a";
const APP_CACHE = "soundlab-app-" + BUILD;
const AUDIO_CACHE = "soundlab-audio-v1";
const APP_FILES = ["./", "./index.html", "./practice.json", "./extras.json", "./manifest.webmanifest", "./icon.svg", "./icon-192.png", "./icon-512.png"];
const PACK_FILES = ["./packs/c-s10a.mp3", "./packs/c-s1a.mp3", "./packs/c-s1b.mp3", "./packs/c-s1c.mp3", "./packs/c-s2a.mp3?v=a7843169", "./packs/c-s2b.mp3", "./packs/c-s2c.mp3", "./packs/c-s2d.mp3", "./packs/c-s2e.mp3", "./packs/c-s2f.mp3", "./packs/c-s2g.mp3", "./packs/c-s2h.mp3", "./packs/c-s3a.mp3", "./packs/c-s3b.mp3", "./packs/c-s3c.mp3", "./packs/c-s3d.mp3", "./packs/c-s3e.mp3", "./packs/c-s4a.mp3", "./packs/c-s4b.mp3", "./packs/c-s4c.mp3", "./packs/c-s4d.mp3", "./packs/c-s5a.mp3", "./packs/c-s5b.mp3", "./packs/c-s5c.mp3", "./packs/c-s5d.mp3", "./packs/c-s5e.mp3", "./packs/c-s5f.mp3", "./packs/c-s6a.mp3", "./packs/c-s6b.mp3", "./packs/c-s6c.mp3", "./packs/c-s6d.mp3", "./packs/c-s7a.mp3", "./packs/c-s7b.mp3", "./packs/c-s7c.mp3", "./packs/c-s8a.mp3", "./packs/c-s8b.mp3", "./packs/c-s8c.mp3", "./packs/c-s8d.mp3", "./packs/c-s8e.mp3", "./packs/c-s8f.mp3", "./packs/c-s8g.mp3", "./packs/c-s8h.mp3", "./packs/c-s9a.mp3", "./packs/c-s9b.mp3", "./packs/c-s9c.mp3", "./packs/col-do.mp3", "./packs/col-get.mp3", "./packs/col-give.mp3", "./packs/col-have.mp3", "./packs/col-ielts-correct.mp3", "./packs/col-ielts-signpost.mp3", "./packs/col-keep.mp3", "./packs/col-look.mp3", "./packs/col-make.mp3", "./packs/col-put.mp3", "./packs/col-run.mp3", "./packs/col-take.mp3", "./packs/col-turn.mp3", "./packs/dlg-d01.mp3", "./packs/dlg-d02.mp3", "./packs/dlg-d03.mp3", "./packs/dlg-d04.mp3", "./packs/dlg-d05.mp3", "./packs/dlg-d06.mp3", "./packs/dlg-d07.mp3", "./packs/dlg-d08.mp3", "./packs/dlg-d09.mp3", "./packs/dlg-d10.mp3", "./packs/dlg-d11.mp3", "./packs/dlg-d12.mp3", "./packs/dlg-d13.mp3", "./packs/dlg-d14.mp3", "./packs/dlg-d15.mp3", "./packs/e-1.mp3", "./packs/e-2.mp3", "./packs/e-3.mp3", "./packs/ip-all.mp3", "./packs/p-s10a.mp3", "./packs/p-s10b.mp3", "./packs/p-s1a.mp3", "./packs/p-s1b.mp3", "./packs/p-s1c.mp3", "./packs/p-s2a.mp3", "./packs/p-s2b.mp3", "./packs/p-s2c.mp3", "./packs/p-s2d.mp3", "./packs/p-s2e.mp3", "./packs/p-s2f.mp3", "./packs/p-s2g.mp3", "./packs/p-s3a.mp3", "./packs/p-s3b.mp3", "./packs/p-s3c.mp3", "./packs/p-s3d.mp3", "./packs/p-s3e.mp3", "./packs/p-s4a.mp3", "./packs/p-s4b.mp3", "./packs/p-s4c.mp3", "./packs/p-s4d.mp3", "./packs/p-s5a.mp3", "./packs/p-s5b.mp3", "./packs/p-s5c.mp3", "./packs/p-s5d.mp3", "./packs/p-s5e.mp3", "./packs/p-s5f.mp3", "./packs/p-s6a.mp3", "./packs/p-s6b.mp3", "./packs/p-s6c.mp3", "./packs/p-s6d.mp3", "./packs/p-s7a.mp3", "./packs/p-s7b.mp3", "./packs/p-s7c.mp3", "./packs/p-s8a.mp3", "./packs/p-s8b.mp3", "./packs/p-s8c.mp3", "./packs/p-s8d.mp3", "./packs/p-s8e.mp3", "./packs/p-s8f.mp3", "./packs/p-s8g.mp3", "./packs/p-s8h.mp3", "./packs/p-s9a.mp3", "./packs/p-s9b.mp3", "./packs/p-s9c.mp3", "./packs/pf01.mp3", "./packs/pf02.mp3", "./packs/pf03.mp3", "./packs/pf04.mp3", "./packs/pf05.mp3", "./packs/pf06.mp3", "./packs/pf07.mp3", "./packs/pf08.mp3", "./packs/pf09.mp3", "./packs/pf10.mp3", "./packs/pf11.mp3", "./packs/pf12.mp3", "./packs/pf13.mp3", "./packs/pf14.mp3", "./packs/pf15.mp3", "./packs/wp01.mp3", "./packs/wp02.mp3", "./packs/wp03.mp3", "./packs/wp04.mp3", "./packs/wp05.mp3", "./packs/wp06.mp3"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(APP_CACHE).then(c => c.addAll(APP_FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  const keep = new Set(PACK_FILES.map(f => new URL(f, self.registration.scope).href));
  e.waitUntil(
    caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("soundlab-app-") && k !== APP_CACHE).map(k => caches.delete(k))))
      .then(() => caches.open(AUDIO_CACHE))
      .then(c => c.keys().then(rs => Promise.all(rs.filter(r => !keep.has(r.url)).map(r => c.delete(r)))))  // old copies of changed packs
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url);
  if (u.origin !== location.origin) return;
  if (u.pathname.includes("/packs/")) {
    e.respondWith(
      caches.open(AUDIO_CACHE).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {
        if (res.ok) c.put(req, res.clone());
        return res;
      })))
    );
    return;
  }
  e.respondWith(
    fetch(req).then(res => {
      if (res.ok) {
        const cp = res.clone();
        caches.open(APP_CACHE).then(c => c.put(req, cp));
      }
      return res;
    }).catch(() => caches.match(req))
  );
});

self.addEventListener("message", e => {
  if (e.data && e.data.type === "SAVE_ALL_AUDIO") {
    e.waitUntil((async () => {
      const cache = await caches.open(AUDIO_CACHE);
      let done = 0;
      const total = PACK_FILES.length;
      for (const f of PACK_FILES) {
        try {
          if (!(await cache.match(f))) {
            const res = await fetch(f);
            if (res.ok) await cache.put(f, res);
          }
        } catch (_err) {}
        done++;
        const cs = await self.clients.matchAll();
        cs.forEach(cl => cl.postMessage({ type: "SAVE_PROGRESS", done, total }));
      }
    })());
  }
});
