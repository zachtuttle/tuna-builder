// Saves parts, builds and photos in this browser, for when the page is not on claude.ai.
// It answers the same calls as claude.ai's database and file store, so the page does not care which one it has.
window.openStore=async()=>{
 const wait=r=>new Promise((y,n)=>{r.onsuccess=()=>y(r.result);r.onerror=()=>n(r.error)});
 const o=indexedDB.open('seiko-mod-builder',1);o.onupgradeneeded=()=>{for(const s of['parts','builds','files'])o.result.createObjectStore(s)};
 const d=await wait(o),st=(s,m)=>d.transaction(s,m).objectStore(s),all=async s=>{const t=st(s),[k,v]=await Promise.all([wait(t.getAllKeys()),wait(t.getAll())]);return k.map((k,i)=>[k,v[i]])};
 const urls={},subs={};for(const[k,b]of await all('files'))urls[k]=URL.createObjectURL(b);
 const fire=async c=>{const L=await all(c);subs[c]?.({docs:L.map(([id,v])=>({id,data:()=>v}))})};
 const tell='BroadcastChannel'in window?new BroadcastChannel('seiko-mod-builder'):null;
 if(tell)tell.onmessage=async e=>{for(const[k,b]of await all('files'))urls[k]??=URL.createObjectURL(b);fire(e.data)}; // another tab saved something
 const write=async(c,f)=>{await wait(f(st(c,'readwrite')));navigator.storage?.persist?.().catch(()=>{});await fire(c);tell?.postMessage(c)};
 return{
  url:i=>urls[i]||'',
  db:{doc:p=>{const[c,i]=p.split('/');return{set:v=>write(c,s=>s.put(JSON.parse(JSON.stringify(v)),i)),delete:()=>write(c,s=>s.delete(i))}},
   collection:c=>({onSnapshot:(f,bad)=>{subs[c]=f;fire(c).catch(bad)}})},
  assets:{upload:async b=>{const id=crypto.randomUUID?.()||Date.now().toString(36)+Math.random().toString(36).slice(2);await wait(st('files','readwrite').put(b,id));urls[id]=URL.createObjectURL(b);return{id}},
   delete:async i=>{await wait(st('files','readwrite').delete(i));URL.revokeObjectURL(urls[i]);delete urls[i]}}}};
