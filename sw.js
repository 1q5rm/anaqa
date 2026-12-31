// تشغيل التطبيق دون إنترنت
const APP='anaqa-app-v1',IMG='anaqa-img-v1';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(APP).then(c=>c.addAll(['./','index.html','worker.html','icon.png'])))});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.pathname.includes('/storage/v1/object/public/product-images/')){
    e.respondWith(caches.open(IMG).then(async c=>await c.match(r.url)||fetch(r).then(res=>{if(res.ok||res.type==='opaque')c.put(r.url,res.clone());return res})));
  }else if(u.origin===location.origin){
    e.respondWith(caches.open(APP).then(async c=>{
      try{const res=await fetch(r,{cache:'no-cache',signal:AbortSignal.timeout?.(6000)});if(res.ok)c.put(r,res.clone());return res}
      catch(err){const hit=await c.match(r,{ignoreSearch:true});if(hit)return hit;throw err}
    }));
  }
});
