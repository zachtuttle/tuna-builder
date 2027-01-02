import {ROOT,CHROME,PROF,WebSocket} from './env.mjs';
import {spawn} from 'child_process';import fs from 'fs';import http from 'http';import path from 'path';
const T={'.html':'text/html','.json':'application/json','.webp':'image/webp'};
const sv=http.createServer((q,r)=>{if(/prices\.json|sources\.json/.test(q.url)){r.writeHead(404);return r.end()}const f=path.join(ROOT,'site',decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'text/plain'});r.end(b)})}).listen(8811);
const ch=spawn(CHROME,['--headless=new','--no-sandbox','--remote-debugging-port=9391','--user-data-dir='+PROF,'--no-first-run','about:blank'],{stdio:'ignore'});
const Z=ms=>new Promise(r=>setTimeout(r,ms));const end=()=>{ch.kill();try{fs.rmSync(PROF,{recursive:true,force:true,maxRetries:5})}catch{}sv.close();process.exit()};setTimeout(()=>{console.log('TIMEOUT');end()},90000);
let tg;for(let i=0;i<120&&!tg;i++){await Z(250);try{tg=(await(await fetch('http://127.0.0.1:9391/json')).json()).find(t=>t.type=='page')}catch{}}
const ws=new WebSocket(tg.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const P={};
ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id)P[d.id]?.(d);else if(d.method=='Runtime.exceptionThrown')console.log('EXC',d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text)};
const C=(method,params={})=>new Promise(r=>{P[++id]=r;ws.send(JSON.stringify({id,method,params}))});
const E=async x=>{const r=await C('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});return r.result.exceptionDetails?'ERR '+r.result.exceptionDetails.exception.description:r.result.result.value};
const shot=async n=>{const r=await C('Page.captureScreenshot',{format:'png'});fs.writeFileSync(ROOT+'/test/shots/'+n,Buffer.from(r.result.data,'base64'))};
await C('Runtime.enable');await C('Page.enable');
await C('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const D=JSON.parse(sessionStorage.db||'{"parts":{},"builds":{}}'),subs={};window.__D=D;window.__del=[];const fire=c=>{sessionStorage.db=JSON.stringify(D);subs[c]?.({docs:Object.entries(D[c]).map(([id,d])=>({id,data:()=>structuredClone(d)}))})};
const db={doc:p=>{const[c,i]=p.split('/');return{set:async d=>{await new Promise(r=>setTimeout(r,5));D[c][i]=JSON.parse(JSON.stringify(d));fire(c)},delete:async()=>{delete D[c][i];fire(c)}}},collection:c=>({onSnapshot:f=>{subs[c]=f;setTimeout(()=>fire(c),30)}})};
let n=0;const assets={upload:async b=>({id:'up'+(++n)}),delete:async i=>{__del.push(i)}};
const sample=async()=>({text:''});sample.limits=async()=>({images:true,webSearch:true});sample.json=async(p,o)=>{window.__ask=[p,o];return{items:[{name:'<b>Coin</b> bezel',price:'45.00 USD',shop:'Shop A',link:'https://example.com/a',why:'Fits SKX007.',attr:{material:['Titanium'],lume:['No lume'],x:['y']}},{name:'bad',link:'javascript:alert(1)'}]}};
window.claude={use:async k=>({db,assets,sample})[k]??null}})()`});
await C('Emulation.setDeviceMetricsOverride',{width:1280,height:1700,deviceScaleFactor:1,mobile:false});
await C('Page.navigate',{url:'http://127.0.0.1:8811/'});await Z(1500);
const $='document.getElementById',tx=i=>E(`${$}('${i}').textContent`),ck=i=>E(`${$}('${i}').click()`),cards=()=>E(`[...document.querySelectorAll('#st-body button')].map(b=>(b.ariaPressed=='true'?'*':'')+b.querySelector('span').innerText.replace(/\\n/g,' ~ ')).join('\\n')`);
const ok=(n,v)=>console.log(v===true?'ok  ':'ERR ',n,v===true?'':JSON.stringify(v));const idle=async()=>{for(let i=0;i<60;i++){await Z(30);if(await E(`!${$}('fill').disabled`)===true)return}ok('finished starting',false)};const pics=()=>E(`[...document.querySelectorAll('#hold img')].map(i=>i.dataset.slot+':'+i.getAttribute('src')+':'+i.naturalWidth).join(' ')`);

const q=x=>E(x),pick=(s,m)=>E(`document.querySelector('#st-body [data-mv=${m}]').click();document.querySelector('#st-body [data-style=${s}]').click()`),base=()=>E(`${$}('b-style').value+' '+${$}('b-mv').value`),slots=()=>E(`[...document.querySelectorAll('#slots [data-s]')].map(b=>b.dataset.s).join()`),slot=s=>E(`document.querySelector('#slots [data-s=${s}]').click()`);
await Z(700);await E(`document.querySelector('#st-body [data-style=chrono]').click()`);ok('a chronograph case brings a chronograph movement',await E(`document.querySelector('#st-body [data-mv=vk63]').ariaPressed=='true'`));
await E(`document.querySelector('#st-body [data-mv=nh35]').click()`);ok('an NH movement leaves the chronograph case',await E(`document.querySelector('#st-body [data-style=chrono]').ariaPressed=='false'`));
await E(`document.querySelector('#st-body [data-mv=vk63]').click()`);ok('a chronograph movement brings its case',await E(`document.querySelector('#st-body [data-style=chrono]').ariaPressed=='true'`));await Z(300);await shot('c0.png');
await ck('st-go');await idle();await Z(300);ok('started',await base()=='chrono vk63'||await base());console.log(await pics());
ok('only chronograph slots',await slots()=='case,dial,hands,strap'||await slots());
ok('the list leaves out a loose bezel',await E(`!/Bezel|Chapter|Shroud/.test([...document.querySelectorAll('#list>div>span>.soft:first-child')].map(x=>x.textContent).join())`));
ok('nothing in it is a bad fit',await E(`document.querySelectorAll('#list small.warn').length==1`));console.log(await tx('list'));await shot('c1.png');
await slot('dial');console.log('dials',await E(`[...document.querySelectorAll('#sug strong:first-child')].map(x=>x.textContent).join(' | ')`));ok('two VK63 dials, no others',await E(`document.querySelectorAll('#sug article').length==2`));await shot('c2.png');
await slot('hands');ok('only chronograph hands',await E(`document.querySelectorAll('#sug article').length==3`));
await ck('h-sec');ok('called a stopwatch hand',await E(`${$}('h-sec').textContent=='Stopwatch hand only'&&${$}('now').textContent.startsWith('Stopwatch hand')`));
await E(`document.querySelector('[data-add="seconds-65"]').click()`);await idle();await Z(200);ok('replaces the one in the set',/hands-30-hm\.webp:900.*seconds-65\.webp:900/.test(await pics())||await pics());await shot('c3.png');
// VK64: two small dials, its own dials, and hands without the one at 6
await E(`(e=>{e.value='vk64';e.onchange()})(${$}('b-mv'))`);await Z(300);ok('VK64 hands picture',/hands-30-vk64-hm\.webp:900/.test(await pics())||await pics());ok('the three-dial face is put away',!/dial-41/.test(await pics()));
await slot('dial');ok('three VK64 dials',await E(`document.querySelectorAll('#sug article').length==3`));await E(`document.querySelector('[data-add="dial-43"]').click()`);await idle();await Z(300);await shot('c4.png');
await slot('case');await E(`document.querySelector('[data-add="case-17"]').click()`);await idle();await slot('strap');ok('unknown strap width is said',await E(`document.querySelector('#sug').textContent.includes('does not give its strap width')`));
// share link there and back, and a link that mixes the two kinds
await ck('share');const link=await E(`${$}('sh-t').value`);const code=JSON.parse(Buffer.from(link.replace(/^.*#b=/,''),'base64url'));ok('link holds the build',code.s=='chrono'&&code.m=='vk64'&&code.p.dial=='dial-43'||JSON.stringify(code));await E(`document.querySelectorAll('dialog[open]').forEach(d=>d.close())`);
const open=async o=>{await E(`location.hash='';location.hash='#b=${Buffer.from(JSON.stringify(o)).toString('base64url')}'`);await Z(400);const r=await E(`${$}('shd').open&&!${$}('sh-v').hidden`);await shot('c5.png');await E(`document.querySelectorAll('dialog[open]').forEach(d=>d.close())`);return r};
ok('link opens',await open(code));ok('a mixed-up link is refused',await open({...code,m:'nh35'})===false);
// back to an ordinary watch
await E(`(e=>{e.value='nh36';e.onchange()})(${$}('b-mv'))`);await Z(300);ok('NH movement goes back to an NH case',await base()=='skx nh36'||await base());ok('all slots are back',(await slots()).includes('bezel,insert,chapter,dial'));
await slot('dial');ok('no chronograph dials there',await E(`!/chronograph/i.test([...document.querySelectorAll('#sug strong:first-child')].map(x=>x.textContent).join())`));
await C('Page.reload');await Z(1200);ok('kept after a reload',await base()=='skx nh36');
await C('Emulation.setDeviceMetricsOverride',{width:375,height:800,deviceScaleFactor:1,mobile:true});await E(`(e=>{e.value='chrono';e.onchange()})(${$}('b-style'))`);await Z(400);ok('fits a phone',await E(`document.documentElement.scrollWidth<=375`));await shot('c6.png');
end();
