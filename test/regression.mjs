import {ROOT,CHROME,PROF,WebSocket} from './env.mjs';
import {spawn} from 'child_process';import fs from 'fs';import http from 'http';import path from 'path';
const T={'.html':'text/html','.json':'application/json','.webp':'image/webp'};
const sv=http.createServer((q,r)=>{if(/prices\.json|sources\.json/.test(q.url)){r.writeHead(404);return r.end()}const f=path.join(ROOT,'site',decodeURIComponent(q.url.split('?')[0]).replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'text/plain'});r.end(b)})}).listen(8791);
const ch=spawn(CHROME,['--headless=new','--no-sandbox','--remote-debugging-port=9377','--user-data-dir='+PROF,'--no-first-run','about:blank'],{stdio:'ignore'});
const Z=ms=>new Promise(r=>setTimeout(r,ms));const end=()=>{ch.kill();try{fs.rmSync(PROF,{recursive:true,force:true,maxRetries:5})}catch{}sv.close();process.exit()};setTimeout(()=>{console.log('TIMEOUT');end()},90000);
let tg;for(let i=0;i<120&&!tg;i++){await Z(250);try{tg=(await(await fetch('http://127.0.0.1:9377/json')).json()).find(t=>t.type=='page')}catch{}}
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
window.claude={use:async k=>({db,assets,sample})[k]??null};localStorage.setItem('tuna-asked','1')})()`});
await C('Emulation.setDeviceMetricsOverride',{width:1280,height:1700,deviceScaleFactor:1,mobile:false});
await C('Page.navigate',{url:'http://127.0.0.1:8791/'});await Z(1500);
await E(`document.getElementById('b-all').click()`);const $='document.getElementById',sl=s=>E(`document.querySelector('[data-s="${s}"]').click()`);
console.log('cards/slot',await E(`(async()=>{const o=[];for(const b of [...document.querySelectorAll('[data-s]')].map(b=>b.dataset.s)){document.querySelector('[data-s="'+b+'"]').click();o.push(b+':'+document.querySelectorAll('#sug article').length)}return o.join(' ')})()`));
console.log('missing files',await E(`(async()=>{const c=await(await fetch('parts/catalog.json')).json();let bad=[];for(const x of c)for(const u of[(x.f||x.id)+'.webp','thumbs-'+x.th[0]+'.webp']){const r=await fetch('parts/'+u);if(!r.ok)bad.push(x.id+' '+u)}return bad.length+' of '+c.length*2})()`));
await sl('bezel');await E(`document.querySelector('[data-try="bezel-06"]').click()`);console.log('try:',await E(`${$}('now').textContent+' | saved '+Object.keys(__D.parts).length`));
for(const[s,i]of[['shroud','05'],['case','04'],['bezel','05'],['insert','02'],['chapter','11'],['dial','06'],['hands','13'],['strap','01']]){await sl(s);await E(`document.querySelector('[data-add="${s}-${i}"]').click()`);await Z(120)}
console.log('saved',await E(`Object.keys(__D.parts).length+' | '+${$}('total').textContent`));await Z(300);await shot('t1.png');
await sl('dial');await E(`${$}('addall').click()`);await Z(700);console.log('addall',await E(`${$}('addall').textContent+' | '+Object.values(__D.parts).filter(p=>p.slot=='dial').length+' dials, now '+${$}('now').textContent`));
console.log('link',await E(`document.querySelector('#list a').href`));
// edit a catalogue part, save, delete, undo
await sl('hands');await E(`${$}('edit').click()`);await Z(900);await shot('t2.png');await E(`${$}('edf').requestSubmit()`);await Z(900);
console.log('edit',await E(`JSON.stringify((p=>({img:p.img,file:p.file,span:p.span}))(Object.values(__D.parts).find(p=>p.slot=='hands')))+' open='+${$}('dlg').open+' err='+${$}('err').textContent`));
await sl('strap');await E(`${$}('del').click()`);await Z(100);const a=await E(`Object.keys(__D.parts).length`);await E(`document.querySelector('#toast button').click()`);await Z(150);console.log('delete/undo',a,await E(`Object.keys(__D.parts).length`));
// filters
await sl('hands');const setF=(k,v)=>E(`(()=>{const e=${$}('f-${k}');e.value='${v}';e.dispatchEvent(new Event('change',{bubbles:true}))})()`);
console.log('facets',await E(`(async()=>{const o=[];for(const s of ['shroud','case','bezel','insert','chapter','dial','hands','strap']){document.querySelector('[data-s="'+s+'"]').click();o.push(s+': '+[...document.querySelectorAll('#filt select')].map(x=>x.dataset.f+'('+(x.options.length-1)+')').join(' '))}return o.join('\\n')})()`));
await sl('hands');await setF('lumeColor','Blue');console.log('hands blue',await E(`${$}('filtn').textContent+' cards='+document.querySelectorAll('#sug article').length+' '+${$}('sugh').textContent+' | '+${$}('addall').textContent`));await setF('color','White');console.log('+white',await E(`${$}('filtn').textContent+' '+document.querySelector('#sug strong').textContent`));await shot('t4.png');
await E(`${$}('f-clear').click()`);console.log('cleared',await E(`document.querySelectorAll('#sug article').length`));
await sl('insert');await setF('lume','Lumed');console.log('insert lumed',await E(`[...document.querySelectorAll('#sug .t small')].slice(0,2).map(e=>e.textContent).join(' | ')+' | '+${$}('filtn').textContent`));
await sl('dial');await setF('lumeType','Super-LumiNova BGW9');await E(`${$}('next').click()`);console.log('step in filter',await E(`${$}('now').textContent+' / '+${$}('fita').textContent`));
await E(`${$}('edit').click()`);await Z(700);await E(`${$}('at-lumeType').value='super-LumiNova C3, custom glow'`);await E(`${$}('edf').requestSubmit()`);await Z(700);console.log('edited attr',await E(`JSON.stringify(Object.values(__D.parts).filter(p=>p.slot=='dial').map(p=>p.attr.lumeType).find(a=>a.includes('Custom glow')))`));
// search
await sl('bezel');await E(`${$}('findq').value='black';${$}('findf').requestSubmit()`);await Z(200);
console.log('search',await E(`${$}('findmsg').textContent+' | n='+${$}('found').children.length+' html='+${$}('found').querySelectorAll('strong b').length+' web='+__ask[1].webSearch`));
await E(`document.querySelector('#found [data-f]').click()`);
await E(`(async()=>{const b=await(await fetch('data:image/webp;base64,${(await import('fs')).readFileSync(new URL('../tools/thumb/bezel-02-photo.webp',import.meta.url)).toString('base64')}')).blob();const d=new DataTransfer();d.items.add(new File([b],'a.webp',{type:'image/webp'}));document.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true}))})()`);await Z(700);
console.log('prefill',await E(`[${$}('p-name').value,${$}('p-price').value,${$}('p-link').value,${$}('at-material').value,${$}('at-lume').value].join(' | ')`));await E(`${$}('edf').requestSubmit()`);await Z(600);
await C('Page.reload');await Z(1300);await E(`document.getElementById('b-all').click()`);console.log('after reload',await E(`Object.keys(__D.parts).length+' parts | '+${$}('total').textContent+' | found '+${$}('found').children.length`));
await sl('hands');await C('Emulation.setDeviceMetricsOverride',{width:375,height:1900,deviceScaleFactor:1,mobile:true});await Z(400);console.log('wide:',await E(`[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+0.5||e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX=='visible'&&e.clientWidth).map(e=>e.tagName+'#'+e.id+'.'+e.className+' '+Math.round(e.getBoundingClientRect().right)+' sw'+e.scrollWidth+'/'+e.clientWidth).slice(0,12).join(' ; ')+' inner='+innerWidth`));console.log('phone width',await E(`document.documentElement.scrollWidth`));await shot('t3.png');
end();
