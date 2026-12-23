const CACHE='djalka-v24-shell';
const shell=['index.html','admin.html','business.html','config.js','map-data.js',
 'app-market-v13.js?v=24','market.css?v=17','index.webmanifest','index-192.png','index-512.png','catalog.html','courier.html','courier.js','business.webmanifest','admin.webmanifest','admin-192.png','admin-512.png','business-192.png','business-512.png'];
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(CACHE);
 await cache.addAll(shell.map(path=>new Request(new URL(path,self.location.href),{cache:'reload'})));
 await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 for(const key of await caches.keys())if(/^djalka-v\d+-/.test(key)&&key!==CACHE)await caches.delete(key);
 await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url),root=new URL('./',self.location.href);
 if(req.method!=='GET'||url.origin!==root.origin||!url.pathname.startsWith(root.pathname))return;
 const path=url.pathname.slice(root.pathname.length);
 if(!path||['index.html','admin.html','business.html'].includes(path)){
  url.pathname=root.pathname+(path||'index.html');url.search='';
 }
 const key=url.href;
 if(!shell.some(name=>new URL(name,root).href===key))return;
 event.respondWith((async()=>{
  const cache=await caches.open(CACHE);
  const cached=await cache.match(key);
  if(cached&&/\?v=/.test(key))return cached;
  try{
   const response=await fetch(req,{cache:'no-cache'});
   if(response.ok)await cache.put(key,response.clone()).catch(()=>{});
   return response.status>=500&&cached?cached:response;
  }catch{return cached||new Response('Offline',{status:503})}
 })());
});
