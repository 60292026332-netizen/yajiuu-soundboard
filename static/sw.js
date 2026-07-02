// Service Worker - 野獣先輩サウンドボード PWA
const CACHE_NAME = "yajiuu-soundboard-v1";

// アプリのシェル（UI部分）をキャッシュ
const SHELL_ASSETS = [
  "/",
  "/static/manifest.json",
];

// インストール時: シェルをキャッシュ
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_ASSETS))
  );
  self.skipWaiting();
});

// アクティベート時: 古いキャッシュを削除
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((k) => k !== CACHE_NAME)
          .map((k) => caches.delete(k))
      )
    )
  );
  self.clients.claim();
});

// fetch: キャッシュ優先、なければネットワーク取得してキャッシュ
self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);

  // 音声ファイルは Cache First（一度取得したらオフラインでも再生可能）
  if (url.pathname.startsWith("/sounds/")) {
    event.respondWith(
      caches.open(CACHE_NAME).then(async (cache) => {
        const cached = await cache.match(event.request);
        if (cached) return cached;
        const response = await fetch(event.request);
        if (response.ok) cache.put(event.request, response.clone());
        return response;
      })
    );
    return;
  }

  // API は常にネットワーク（オフライン時はキャッシュにフォールバック）
  if (url.pathname.startsWith("/api/")) {
    event.respondWith(
      fetch(event.request).catch(() => caches.match(event.request))
    );
    return;
  }

  // その他（HTML/CSS/JS）: ネットワーク優先、失敗したらキャッシュ
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response.ok) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, clone));
        }
        return response;
      })
      .catch(() => caches.match(event.request))
  );
});

// メッセージ: キャッシュされた音声一覧を返す
self.addEventListener("message", async (event) => {
  if (event.data?.type === "GET_CACHED_SOUNDS") {
    const cache  = await caches.open(CACHE_NAME);
    const keys   = await cache.keys();
    const sounds = keys
      .map((r) => new URL(r.url).pathname)
      .filter((p) => p.startsWith("/sounds/"))
      .map((p) => decodeURIComponent(p.replace("/sounds/", "")));
    event.source.postMessage({ type: "CACHED_SOUNDS", sounds });
  }
});
