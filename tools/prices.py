"""Refresh price and stock from the shops in shops.json, and write site/parts/prices.json.
Run from tools/:  ../.venv/bin/python prices.py [--dry] [--only 'Shop,Shop'] [--parts 'seconds-,strap-']
One slow request at a time per shop, under an honest name. Shops refuse bursts, not slow readers:
- 429 means wait. It waits as long as Retry-After says and tries once more. A second 429 ends that shop for today, and tomorrow starts with the parts read longest ago.
- 401, 403, 430 or a robot check means no. The shop goes into refused.json and is not asked again until someone removes the line. Do not work around it.
Old values stay when a shop cannot be read."""
import collections,json,os,re,sys,time,datetime,urllib.request,urllib.error,urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
UA='parts-price-check/1.0 (automated)';GAP=3;CODES=(401,403,430);OUT='../site/parts/prices.json';TODAY=datetime.date.today().isoformat()
class Refused(Exception):pass
class Later(Exception):pass
def load(f,d):
    try:return json.load(open(f))
    except FileNotFoundError:return d
slug=lambda u:u.split('?')[0].rstrip('/').split('/')[-1]
def get(url,again=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=30) as r:t=r.read(40_000_000).decode('utf8','replace')
    except urllib.error.HTTPError as e:
        if e.code in CODES:raise Refused(f'answered {e.code}')
        if e.code in(429,503):
            w=e.headers.get('Retry-After') or '60';w=int(w) if w.isdigit() else 60
            if again and w<=300:time.sleep(w+5);return get(url,False)
            raise Later(f'busy ({e.code}), will try again next time')
        raise
    if 'cf-chl' in t[:6000] or 'Just a moment...' in t[:3000]:raise Refused('asked for a robot check')
    return t
def products(s,want,P):
    """Products as handle -> dict(code, link, prices: [(variant, amount, stock)], currency)."""
    b='https://'+s['host'];rp=urllib.robotparser.RobotFileParser();rp.parse(get(b+'/robots.txt').splitlines());gap=max(s.get('gap',GAP),rp.crawl_delay(UA) or 0)
    q=f"?currency={s['ask']}" if s.get('ask') else ''
    if s['feed']=='shopify' and want:  # a shop's feed never names its currency, and some are not in US dollars, so its own page must agree with shops.json
        u=f'{b}/products/{want[-1]}{q}'
        if not rp.can_fetch(UA,u):raise Refused('robots.txt says no')
        time.sleep(gap)
        try:m=re.search(r'Shopify\.currency\s*=\s*\{"active":"([A-Z]{3})"',get(u))
        except urllib.error.HTTPError as e:raise Later(f'currency page answered {e.code}')
        if not m or m[1]!=s['currency']:raise Later(f"its page shows {m[1] if m else 'no currency'} where {s['currency']} was expected, so nothing was used")
    if s.get('each'):  # a big shop with few of our parts: read those listings only
        for h in want:
            u=f'{b}/products/{h}.js{q}'
            if not rp.can_fetch(UA,u):raise Refused('robots.txt says no')
            time.sleep(gap)
            try:p=json.loads(get(u))
            except urllib.error.HTTPError as e:
                if e.code in(404,410):P[h]=None;continue
                raise
            P[h]=dict(code='',link=f'{b}/products/{h}',cur=s['currency'],prices=[(v['title'],v['price']/100,bool(v.get('available')),str(v['id'])) for v in p['variants']])
        return
    for n in range(1,41):
        u=b+(f'/products.json?limit=250&page={n}' if s['feed']=='shopify' else f'/wp-json/wc/store/v1/products?per_page=100&page={n}')
        if not rp.can_fetch(UA,u):raise Refused('robots.txt says no')
        time.sleep(gap);print(s['name'],'page',n,f'(waiting {gap}s between pages)',file=sys.stderr,flush=True);j=json.loads(get(u));L=j['products'] if s['feed']=='shopify' else j
        for p in L:
            if s['feed']=='shopify':P[p['handle']]=dict(code='',link=f"{b}/products/{p['handle']}",cur=s['currency'],prices=[(v['title'],float(v['price']),bool(v.get('available')),str(v['id'])) for v in p['variants']])
            else:
                q=p['prices'];P[slug(p['permalink'])]=dict(code=p.get('sku') or '',link=p['permalink'],cur=q['currency_code'],prices=[('',int(q['price'] or 0)/10**q['currency_minor_unit'],bool(p['is_in_stock']),'')])
        if len(L)<(250 if s['feed']=='shopify' else 100):break
    for h in want:P.setdefault(h,None)
def pick(s,p,r=None,shared=False,was=None,last=None):
    """(price, in stock, variant names) for a listing, or None when it is not clear which variant is ours.
    r is our catalogue row. shared: several rows use this listing, one for each color, so the color must match by name."""
    L=[v for v in p['prices'] if v[1]>0];m=re.search(r'variant=(\d+)',r['link']) if r else None
    if m and any(v[3]==m[1] for v in L):L=[v for v in L if v[3]==m[1]]
    elif shared:
        want=r['name'].split(', ')[-1].lower();N=[v for v in L if v[0].lower()==want] or [v for v in L if ' ' in v[0] and want.endswith(v[0].lower())]
        if not N:return None
        L=N
    else:
        if r and r['slot']=='strap':L=[v for v in L if re.match(r'22\b|22mm',v[0])] or L  # most cases here take 22 mm
        if len({v[1] for v in L})>1:
            for f in(lambda v:was and v[0] in was,lambda v:s.get('set') and s['set'].lower() in v[0].lower(),lambda v:v[1]==last):
                M=[v for v in L if f(v)]
                if M and len({v[1] for v in M})==1:L=M;break
    return (L[0][1],any(v[2] for v in L),[v[0] for v in L][:6]) if L and len({v[1] for v in L})==1 else None
def amount(t):
    m=re.search(r'\d+(\.\d+)?',str(t or '').replace(',',''));return float(m[0]) if m else None
def main(dry,only=(),which=('',)):
    cfg=load('shops.json',{})['shops'];refused=load('refused.json',{});old=load(OUT,{'parts':{},'offers':{}});rows=[r for r in json.load(open('../site/parts/catalog.json')) if r['id'].startswith(tuple(which))];note=[]
    todo=[s for s in cfg if s['on'] and s['name'] not in refused and (not only or s['name'] in only)]
    parts=old['parts'];got={s['name']:{} for s in todo}
    def one(s):
        mine=sorted((r for r in rows if r['shop']==s['name']),key=lambda r:parts.get(r['id'],{}).get('seen',''));want=list(dict.fromkeys(list(s.get('also',{}).values())+[slug(r['link']) for r in mine]))
        try:products(s,want,got[s['name']])
        except (Refused,Later) as e:return e
        except Exception as e:return OSError(f'{type(e).__name__}: {e}')
    with ThreadPoolExecutor(16) as ex:err=dict(zip([s['name'] for s in todo],ex.map(one,todo)))  # one thread a shop, so each shop still sees one slow reader
    offers=old['offers'];bad=0
    links=collections.Counter(slug(r['link']) for r in rows)
    def merge(s):
        nonlocal bad
        P=got[s['name']];e=err[s['name']]
        if e:
            bad=1;note.append(f"{s['name']}: {e}")
            if isinstance(e,Refused):refused[s['name']]=f'{TODAY}: {e}'
        n=0
        def offer(key,p):
            v=pick(s,p)
            if v:offers[key]=[o for o in offers.get(key,[]) if o['shop']!=s['name']]+[dict(shop=s['name'],price=f"{v[0]:.2f} {p['cur']}",stock=v[1],link=p['link'],seen=TODAY)]
        for r in rows:
            if r['shop']!=s['name']:continue
            if slug(r['link']) not in P:continue  # not reached today, which is not the same as gone
            p=P[slug(r['link'])];was=parts.get(r['id'],{});cur=(p or {}).get('cur')
            if cur and was.get('price','').split()[-1:]!=[cur]:was={}  # never compare prices in two currencies
            h=was.get('h') or ([['2027-01-01',amount(r['price'])]] if amount(r['price']) and (not cur or r['price'].endswith(cur)) else []);last=h[-1][1] if h else None
            if not p:parts[r['id']]=dict(price=was.get('price',r['price']),stock=False,gone=True,seen=TODAY,h=h);note.append(f"{r['id']} is no longer listed: {r['link']}");continue
            v=pick(s,p,r,links[slug(r['link'])]>1,was.get('v'),last)
            if not v:note.append(f"{r['id']}: cannot tell which variant is ours, skipped");continue
            if last and not last/4<v[0]<last*4:note.append(f"{r['id']}: {last} to {v[0]} looks wrong, skipped. Check {r['link']}");continue
            if v[0]!=last:note.append(f"{r['id']}: {last} to {v[0]} {p['cur']}");h=(h+[[TODAY,v[0]]])[-60:]
            parts[r['id']]=dict(price=f"{v[0]:.2f} {p['cur']}",stock=v[1],seen=TODAY,h=h,**({'v':v[2]} if len(p['prices'])>1 else {}));n+=1
        for k,h in s.get('also',{}).items():
            if P.get(h):offer(k,P[h])
            elif h in P:note.append(f"{s['name']}: {h} is no longer listed");offers[k]=[o for o in offers.get(k,[]) if o['shop']!=s['name']]
        base=got.get(s.get('same_codes_as'))
        if base:
            C={p['code']:p for p in P.values() if p and p['code']}
            for r in rows:
                b=base.get(slug(r['link'])) if r['shop']==s['same_codes_as'] else None
                if b and b['code'] in C:offer(r['id'],C[b['code']]);n+=1
        print(f"{s['name']}: {len(P)} listings read, {n} catalogue parts matched")
    for s in todo:
        try:merge(s)
        except Exception as e:bad=1;note.append(f"{s['name']}: could not use what was read, {type(e).__name__}: {e}")
    rates=old.get('rates')
    try:
        j=json.loads(get('https://api.frankfurter.dev/v1/latest?base=USD&symbols=SGD,PHP,GBP,EUR,CAD,AUD'));rates={'date':j['date'],'USD':1,**j['rates']}
    except Exception as e:bad=1;note.append(f'currency rates: {e}')
    print(*note,sep='\n')
    if not dry:
        with open(OUT+'.new','w') as f:json.dump(dict(at=TODAY,rates=rates,parts=dict(sorted(parts.items())),offers=dict(sorted(offers.items()))),f,separators=(',',':'))
        os.replace(OUT+'.new',OUT)  # the site is served from this folder, so never leave half a file
        if refused:json.dump(refused,open('refused.json','w'),indent=1)
    return bad
def opt(k,d):return sys.argv[sys.argv.index(k)+1].split(',') if k in sys.argv else d
if __name__=='__main__':sys.exit(main('--dry' in sys.argv,opt('--only',()),opt('--parts',('',))))
