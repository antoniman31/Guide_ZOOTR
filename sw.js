/* Service worker : garde la page en cache pour l'ouvrir sans réseau.
   Réseau d'abord : connecté, on sert toujours la version déployée ; le cache ne sert que hors ligne (choix d'Antoni, 01/12/2026).
   Le nom du cache porte le commit, injecté au déploiement ; à l'activation les caches des anciens commits sont supprimés.
   La progression est dans localStorage, que ce fichier ne touche jamais. */
const CACHE = "oot-__COMMIT__";
const FICHIERS = ["./", "./index.html", "./manifest.webmanifest", "./icones/icone-192.png", "./icones/icone-512.png", "./icones/icone-maskable-512.png"];

self.addEventListener("install", (e) => {
  // addAll échoue en bloc si un fichier manque : l'installation est alors refusée plutôt que de laisser un cache à moitié rempli.
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FICHIERS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((noms) => Promise.all(noms.filter((n) => n.startsWith("oot-") && n !== CACHE).map((n) => caches.delete(n))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const r = e.request;
  const url = new URL(r.url);
  // Les anciennes versions (versions/, 7,4 Mo) ne sont pas gardées : elles restent au réseau.
  if (r.method !== "GET" || url.origin !== location.origin || url.pathname.includes("/versions/")) return;
  e.respondWith(
    fetch(r)
      .then((rep) => {
        if (rep.ok) {
          const copie = rep.clone();
          caches.open(CACHE).then((c) => c.put(r, copie));
        }
        return rep;
      })
      .catch(() => caches.match(r, { ignoreSearch: true }).then((m) => m || (r.mode === "navigate" ? caches.match("./index.html") : Response.error())))
  );
});
