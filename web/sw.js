const CACHE_NAME = 'salatify-v11';
const ASSETS = [
  '/web/index.html',
  '/web/login.html',
  '/web/register.html',
  '/web/dashboard.html',
  '/web/prayer.html',
  '/web/qibla.html',
  '/web/dzikir.html',
  '/web/doa.html',
  '/web/doa-detail.html',
  '/web/quran.html',
  '/web/settings.html',
  '/static/css/style.css',
  '/static/js/api.js',
  '/static/js/app.js',
  '/static/js/qibla-calc.js',
  '/static/images/logo.png',
  '/static/images/logo-192.png',
  '/static/images/logo-512.png'
];

self.addEventListener('install', (e)=>{
  e.waitUntil(
    caches.open(CACHE_NAME).then((c)=>c.addAll(ASSETS)).catch(()=>{}).then(()=>self.skipWaiting())
  );
});

self.addEventListener('fetch', (e)=>{
  const { request } = e;
  if(request.method !== 'GET') return;
  const url = new URL(request.url);
  if(url.origin !== location.origin) return;
  const path = url.pathname;
  if(!path.startsWith('/web/') && !path.startsWith('/static/')) return;
  e.respondWith(
    fetch(request).then((res)=>{
      if(res.ok){
        const clone = res.clone();
        caches.open(CACHE_NAME).then((c)=>c.put(request, clone));
      }
      return res;
    }).catch(()=> caches.match(request, {ignoreSearch:true}))
  );
});

self.addEventListener('activate', (e)=>{
  e.waitUntil(
    caches.keys()
      .then((keys)=>Promise.all(keys.filter((k)=>k!==CACHE_NAME).map((k)=>caches.delete(k))))
      .then(()=>self.clients.claim())
  );
});
