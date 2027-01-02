import {ROOT,CHROME,PROF,WebSocket} from './env.mjs';
import {spawn} from 'child_process';import fs from 'fs';import http from 'http';import path from 'path';
const T={'.html':'text/html','.json':'application/json','.webp':'image/webp','.js':'text/javascript'};
const old='2027-01-01',now='2027-02-10',row=(price,stock,...h)=>({price,stock,seen:now,h});
const FX={at:now,rates:{date:now,USD:1,GBP:.8,EUR:.9},parts:{'seconds-44':row('9.00 USD',true,[old,12],[now,9]),'seconds-45':row('12.00 USD',false,[old,12]),'seconds-46':{...row('12.00 USD',false,[old,12]),gone:true}},
 offers:{'seconds-44':[{shop:'Crystaltimes UK',price:'8.00 GBP',stock:true,link:'https://example.com/uk',seen:now},{shop:'Bad',price:'1.00 USD',stock:true,link:'javascript:alert(1)',seen:now}],'mv-nh35':[{shop:'Ajuicet',price:'69.99 USD',stock:true,link:'https://example.com/mv',seen:now}]}};let mode='ok';
const sv=http.createServer((q,r)=>{if(q.url.startsWith('/parts/prices.json')){if(mode=='gone'){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':'application/json'});return r.end(JSON.stringify(FX))}const f=path.join(ROOT,'site',decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'text/plain'});r.end(b)})}).listen(8799);
const ch=spawn(CHROME,['--headless=new','--no-sandbox','--remote-debugging-port=9385','--user-data-dir='+PROF,'--no-first-run','about:blank'],{stdio:'ignore'});
const Z=ms=>new Promise(r=>setTimeout(r,ms));const end=()=>{ch.kill();try{fs.rmSync(PROF,{recursive:true,force:true,maxRetries:5})}catch{}sv.close();process.exit()};setTimeout(()=>{console.log('TIMEOUT');end()},90000);
let tg;for(let i=0;i<120&&!tg;i++){await Z(250);try{tg=(await(await fetch('http://127.0.0.1:9385/json')).json()).find(t=>t.type=='page')}catch{}}
const ws=new WebSocket(tg.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const P={};
ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id)P[d.id]?.(d);else if(d.method=='Runtime.exceptionThrown')console.log('EXC',d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text)};
const C=(method,params={})=>new Promise(r=>{P[++id]=r;ws.send(JSON.stringify({id,method,params}))});
const E=async x=>{const r=await C('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});return r.result.exceptionDetails?'ERR '+r.result.exceptionDetails.exception.description:r.result.result.value};
const shot=async n=>{const r=await C('Page.captureScreenshot',{format:'png'});fs.writeFileSync(ROOT+'/test/shots/'+n,Buffer.from(r.result.data,'base64'))};
await C('Runtime.enable');await C('Page.enable');
await C('Emulation.setDeviceMetricsOverride',{width:1280,height:1700,deviceScaleFactor:1,mobile:false});
await C('Page.navigate',{url:'http://127.0.0.1:8799/'});await Z(1500);
// Prices: refreshed prices, other shops, totals in one currency, sorting and alerts.
const $='document.getElementById',ck=i=>E(`${$}('${i}').click()`),ok=(n,v)=>console.log(v===true?'ok  ':'ERR ',n,v===true?'':JSON.stringify(v)),txt=i=>E(`${$}('${i}').innerText`),until=async(n,x)=>{for(let i=0;i<80;i++){await Z(50);if(await E(x)===true)return ok(n,true)}ok(n,'never happened: '+x)};
const set=(i,v)=>E(`(()=>{const e=${$}('${i}');if(e.type=='checkbox')e.checked=${v===true};else e.value=${JSON.stringify(v)};e.dispatchEvent(new Event('change',{bubbles:true}))})()`);
await until('the start screen opens',`${$}('start').open`);ok('browsing says to try, not to buy',await E(`/dials? to try/.test(${$}('start').textContent)&&!/to buy/.test(${$}('start').textContent)`));await ck('st-empty');await Z(200);
ok('so does the parts list',await E(`/to try$/.test(${$}('sugh').textContent)`));ok('the finished list is the one to buy',await E(`[...document.querySelectorAll('h2')].filter(h=>/to buy/.test(h.textContent)).map(h=>h.textContent).join()=='Parts to buy for this build'`));
ok('a movement shows another shop',/Also 69\.99 USD at Ajuicet/.test(await txt('list')));
await E(`document.querySelector('[data-s=hands]').click()`);await ck('h-sec');await Z(150);
const card=n=>E(`[...document.querySelectorAll('#sug article')].find(a=>a.querySelector('[data-add="${n}"]'))?.innerText`);const c=await card('seconds-44');
ok('the new price shows, with the other shop',/9\.00 USD/.test(c)&&/8\.00 GBP \(about 10\.00 USD\)/.test(c)||c);ok('unsafe links are left out',!/Bad/.test(c));ok('stock shows',/Out of stock on/.test(await card('seconds-45'))&&/no longer lists/.test(await card('seconds-46')));
await set('sg-shop','Crystaltimes USA');await set('sg-stock',true);ok('filter by shop and stock',await E(`document.querySelectorAll('#sug article').length`)===17);
await set('sg-sort','up');ok('sort by price',await E(`document.querySelector('#sug [data-add]').dataset.add`)==='seconds-44');await shot('p1.png');
await E(`document.querySelector('[data-add="seconds-44"]').click()`);await until('the part is added',`!${$}('fit').hidden`);console.log(await txt('fitp'));ok('history shows',/Price history: 12\.00 USD on .*9\.00 USD on/.test(await txt('fitp')));
ok('no alert yet',await E(`${$}('alerts').hidden`));await set('want','9.5');await until('the alert shows',`/At or below your 9.50 USD alert/.test(${$}('alertl').textContent)`);
await C('Page.reload');await until('and is kept',`/9.50 USD alert/.test(${$}('alertl').textContent)`);
console.log(await txt('total'));ok('total is exact in one currency',await txt('total')==='Total 108.00 USD');await set('curr','GBP');ok('and converted',await txt('total')==='Total about 86.40 GBP');await set('curr','');ok('or each shop’s own',await txt('total')==='Total 108.00 USD');await set('curr','USD');
// a saved part from before the price drop, and one whose price was typed in
await E(`new Promise(r=>{const o=indexedDB.open('seiko-mod-builder');o.onsuccess=()=>{const s=o.result.transaction('parts','readwrite').objectStore('parts'),g=s.getAllKeys();g.onsuccess=()=>{const k=g.result[0],v=s.get(k);v.onsuccess=()=>{s.put({...v.result,price:'12.00 USD',want:0},k).onsuccess=r}}}})`);await C('Page.reload');await until('a price drop is reported',`/Was 12.00 USD when you added it/.test(${$}('alertl').textContent)`);await shot('p2.png');
await E(`new Promise(r=>{const o=indexedDB.open('seiko-mod-builder');o.onsuccess=()=>{const s=o.result.transaction('parts','readwrite').objectStore('parts'),g=s.getAllKeys();g.onsuccess=()=>{const k=g.result[0],v=s.get(k);v.onsuccess=()=>{s.put({...v.result,price:'5.00 USD'},k).onsuccess=r}}}})`);await C('Page.reload');await until('a typed price is left alone',`${$}('total').textContent=='Total 104.00 USD'`);
await until('example builds show',`document.querySelectorAll('#galb [data-g]').length==6`);await E(`document.querySelector('#gal').scrollIntoView()`);await Z(500);await shot('p3.png');
for(let i=0;i<6;i++){await E(`document.querySelector('[data-g="${i}"]').click()`);const v=await E(`${$}('sh-n').textContent`),n=await E(`document.querySelectorAll('#sh-l>div').length`);ok('example '+i,!/no longer/.test(v)&&n>=7||v+n);await ck('sh-x')}
await E(`document.querySelector('[data-g="1"]').click()`);await ck('sh-u');await until('an example can be used',`!${$}('shd').open&&[...document.querySelectorAll('#hold img')].some(i=>/case-01/.test(i.src))`);await E(`document.querySelector('#toast button').click()`);await Z(200);
for(let i=0;i<6;i++){await E(`document.querySelector('[data-g="${i}"]').click()`);await ck('sh-u');await until('example '+i+' loads',`!${$}('shd').open&&/^Now showing/.test(${$}('toast').textContent)`);const w=await E(`[...document.querySelectorAll('#list .warn')].map(e=>e.textContent).filter(t=>!/stock/.test(t)).join(' | ')`),h=await E(`[...document.querySelectorAll('#list small')].map(e=>e.textContent).filter(t=>/fit|check|room|need/i.test(t)).join(' | ')`);ok('the parts in example '+i+' fit',w===''||w);if(h)console.log('   ',h);await E(`document.querySelector('#toast button').click()`);await Z(100);ok('undo brings the build back',await txt('total')==='Total 104.00 USD'||await txt('total'))}
mode='gone';await C('Page.reload');await until('the page works without the price file',`document.querySelectorAll('#sug article').length>0&&${$}('total').textContent=='Total 104.00 USD'`);
await C('Emulation.setDeviceMetricsOverride',{width:375,height:1500,deviceScaleFactor:1,mobile:true});mode='ok';await C('Page.reload');await Z(600);ok('fits a phone',await E(`document.documentElement.scrollWidth<=375`));
end();
