"""Refresh price and stock from the shops in shops.json, and write site/parts/prices.json.
Run from tools/:  ../.venv/bin/python prices.py [--dry]
One slow request at a time. The first refusal (401, 403, 429, 430, 503 or a robot check) switches that shop off in refused.json
until someone removes the line. Do not work around a refusal. Old values stay when a shop cannot be read."""
import json,re,sys,time,html,datetime,urllib.request,urllib.error,urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
UA='parts-price-check/1.0 (automated)';GAP=3;CODES=(401,403,429,430,503);OUT='../site/parts/prices.json';TODAY=datetime.date.today().isoformat()
class Refused(Exception):pass
def load(f,d):
    try:return json.load(open(f))
    except FileNotFoundError:return d
slug=lambda u:u.split('?')[0].rstrip('/').split('/')[-1]
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=30) as r:t=r.read(40_000_000).decode('utf8','replace')
    except urllib.error.HTTPError as e:
        if e.code in CODES:raise Refused(f'answered {e.code}')
        raise
    if 'cf-chl' in t[:6000] or 'Just a moment...' in t[:3000]:raise Refused('asked for a robot check')
    return t
def products(s,want=()):
    """Products as handle -> dict(code, link, prices: [(variant, amount, stock)], currency)."""
    b='https://'+s['host'];rp=urllib.robotparser.RobotFileParser();rp.parse(get(b+'/robots.txt').splitlines());gap=max(GAP,rp.crawl_delay(UA) or 0);P={}
    if s.get('each'):  # a big shop with few of our parts: read those listings only
        for h in want:
            u=f'{b}/products/{h}.js'
            if not rp.can_fetch(UA,u):raise Refused('robots.txt says no')
            time.sleep(gap)
            try:p=json.loads(get(u))
            except urllib.error.HTTPError as e:
                if e.code==404:continue
                raise
            P[h]=dict(code='',link=f'{b}/products/{h}',cur=s['currency'],prices=[(v['title'],v['price']/100,bool(v.get('available'))) for v in p['variants']])
        return P
    for n in range(1,41):
        u=b+(f'/products.json?limit=250&page={n}' if s['feed']=='shopify' else f'/wp-json/wc/store/v1/products?per_page=100&page={n}')
        if not rp.can_fetch(UA,u):raise Refused('robots.txt says no')
        time.sleep(gap);print(s['name'],'page',n,f'(waiting {gap}s between pages)',file=sys.stderr,flush=True);j=json.loads(get(u));L=j['products'] if s['feed']=='shopify' else j
        for p in L:
            if s['feed']=='shopify':P[p['handle']]=dict(code='',link=f"{b}/products/{p['handle']}",cur=s['currency'],prices=[(v['title'],float(v['price']),bool(v.get('available'))) for v in p['variants']])
            else:
                q=p['prices'];P[slug(p['permalink'])]=dict(code=p.get('sku') or '',link=p['permalink'],cur=q['currency_code'],prices=[('',int(q['price'] or 0)/10**q['currency_minor_unit'],bool(p['is_in_stock']))])
        if len(L)<(250 if s['feed']=='shopify' else 100):return P
    return P
def pick(s,p):
    """One price for a listing, or None when its variants differ and shops.json does not say which to read."""
    L=[v for v in p['prices'] if v[1]>0]
    if len({v[1] for v in L})>1:L=[v for v in L if s.get('set') and s['set'].lower() in v[0].lower()]
    return (L[0][1],any(v[2] for v in L)) if L and len({v[1] for v in L})==1 else None
def amount(t):return float(re.search(r'[\d.]+',t.replace(',',''))[0])
def main(dry):
    cfg=load('shops.json',{})['shops'];refused=load('refused.json',{});old=load(OUT,{'parts':{},'offers':{}});rows=json.load(open('../site/parts/catalog.json'));note=[]
    todo=[s for s in cfg if s['on'] and s['name'] not in refused]
    def one(s):
        try:return products(s,list(dict.fromkeys([slug(r['link']) for r in rows if r['shop']==s['name']]+list(s.get('also',{}).values()))))
        except Refused as e:return e
        except Exception as e:return OSError(f'{type(e).__name__}: {e}')
    with ThreadPoolExecutor(8) as ex:got=dict(zip([s['name'] for s in todo],ex.map(one,todo)))  # one thread a shop, so each shop still sees one slow reader
    parts=old['parts'];offers=old['offers'];bad=0
    for s in todo:
        P=got[s['name']]
        if isinstance(P,Exception):
            bad=1;note.append(f"{s['name']}: {P}");
            if isinstance(P,Refused):refused[s['name']]=f'{TODAY}: {P}'
            continue
        n=0
        def offer(key,p):
            v=pick(s,p)
            if v:offers[key]=[o for o in offers.get(key,[]) if o['shop']!=s['name']]+[dict(shop=s['name'],price=f"{v[0]:.2f} {p['cur']}",stock=v[1],link=p['link'],seen=TODAY)]
        for r in rows:
            if r['shop']!=s['name']:continue
            p=P.get(slug(r['link']));was=parts.get(r['id'],{});h=was.get('h') or [['2027-01-01',amount(r['price'])]]
            if not p:parts[r['id']]=dict(price=was.get('price',r['price']),stock=False,gone=True,seen=TODAY,h=h);note.append(f"{r['id']} is no longer listed: {r['link']}");continue
            v=pick(s,p)
            if not v:note.append(f"{r['id']}: several prices, skipped");continue
            if not h[-1][1]/4<v[0]<h[-1][1]*4:note.append(f"{r['id']}: {h[-1][1]} to {v[0]} looks wrong, skipped. Check {r['link']}");continue
            if v[0]!=h[-1][1]:note.append(f"{r['id']}: {h[-1][1]} to {v[0]} {p['cur']}");h=(h+[[TODAY,v[0]]])[-60:]
            parts[r['id']]=dict(price=f"{v[0]:.2f} {p['cur']}",stock=v[1],seen=TODAY,h=h);n+=1
        for k,h in s.get('also',{}).items():
            if h in P:offer(k,P[h])
            else:note.append(f"{s['name']}: {h} is no longer listed");offers[k]=[o for o in offers.get(k,[]) if o['shop']!=s['name']]
        base=got.get(s.get('same_codes_as'))
        if isinstance(base,dict):
            C={p['code']:p for p in P.values() if p['code']}
            for r in rows:
                b=base.get(slug(r['link'])) if r['shop']==s['same_codes_as'] else None
                if b and b['code'] in C:offer(r['id'],C[b['code']]);n+=1
        print(f"{s['name']}: {len(P)} listings read, {n} catalogue parts matched")
    rates=old.get('rates')
    try:
        j=json.loads(get('https://api.frankfurter.dev/v1/latest?base=USD&symbols=SGD,PHP,GBP,EUR,CAD,AUD'));rates={'date':j['date'],'USD':1,**j['rates']}
    except Exception as e:bad=1;note.append(f'currency rates: {e}')
    print(*note,sep='\n')
    if not dry:
        json.dump(dict(at=TODAY,rates=rates,parts=dict(sorted(parts.items())),offers=dict(sorted(offers.items()))),open(OUT,'w'),separators=(',',':'))
        if refused:json.dump(refused,open('refused.json','w'),indent=1)
    return bad
if __name__=='__main__':sys.exit(main('--dry' in sys.argv))
