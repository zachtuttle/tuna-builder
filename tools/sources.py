"""Look for more shops that sell Seiko mod parts and can be read by prices.py. Results go to site/sources.json.
  python3 sources.py                 one Claude web search on today's topic, then check what it found
  python3 sources.py --check HOST..  check these shops only, without Claude
Claude only suggests names. Everything recorded comes from this script asking the shop: robots.txt, the terms page, then one page of the product feed.
It never adds a shop to shops.json. Someone reads the result and decides."""
import datetime,html,ipaddress,json,os,re,socket,subprocess,sys,time,urllib.error,urllib.request,urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
UA='parts-price-check/1.0 (automated)';OUT='../site/sources.json';TODAY=datetime.date.today().isoformat();HOST=re.compile(r'(?=.{4,80}$)([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,24}$')
TOPICS=['Seiko mod cases for NH35 (SKX007, Sub, 62MAS, Samurai)','Seiko mod dials 28.5 mm for NH35 and NH36','Seiko mod watch hands for NH35, including single seconds hands','ceramic and steel bezel inserts for SKX007 and SRPD','tuna cases and shrouds for Seiko mods','NH35, NH36, NH34, NH38 and NH70 movements sold singly','VK63 and VK64 chronograph cases, dials and hands for watch modding','chapter rings and sapphire crystals for SKX007','20 mm and 22 mm straps and bracelets for SKX007 and Seiko mods','Seiko mod parts shops in Europe and the UK','Seiko mod parts shops in Asia and Australia','GMT hands, dials and cases for NH34','new Seiko mod parts shops recommended by modders in the last year','watchmaking tools and crowns for Seiko mods']
NOT={'amazon.com','ebay.com','etsy.com','aliexpress.com','reddit.com','youtube.com','facebook.com','instagram.com','alibaba.com','temu.com','walmart.com','seikowatches.com'}
PART=re.compile(r'\b(seiko|skx\d*|srpd?|nh3[4-9]a?|nh70a?|62mas|vk6[1-8]a?|samurai|tuna|turtle)\b',re.I);KIND=re.compile(r'\b(dials?|hands?|bezels?|inserts?|cases?|chapter rings?|crystals?|movements?|crowns?|shrouds?|casebacks?)\b',re.I)
def public(h):
    try:return all(ipaddress.ip_address(a[4][0]).is_global for a in socket.getaddrinfo(h,443))
    except OSError:return False
class Redir(urllib.request.HTTPRedirectHandler):  # a suggested name must never lead this script into the home network
    def redirect_request(self,q,f,c,m,hd,u):
        if not u.startswith('https://') or not public(urllib.request.urlparse(u).hostname or ''):raise OSError('redirect refused')
        return super().redirect_request(q,f,c,m,hd,u)
web=urllib.request.build_opener(Redir)
def get(u,n=8_000_000):
    try:
        with web.open(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=25) as r:return r.status,r.read(n).decode('utf8','replace')
    except urllib.error.HTTPError as e:return e.code,''
def check(h):
    o=dict(host=h,checked=TODAY)
    try:
        if not public(h):return o|dict(state='none',note='No such site')
        b='https://'+h;s,t=get(b+'/robots.txt',300_000);rp=urllib.robotparser.RobotFileParser()
        if s in(401,403,430):return o|dict(state='refused',note=f'robots.txt answered {s}')
        if s in(429,503):return o|dict(state='busy',note=f'Answered {s}, will try again')
        rp.parse(t.splitlines() if s==200 and '<html' not in t[:500].lower() else []);gap=max(5,rp.crawl_delay(UA) or 0)
        if gap>60:return o|dict(state='refused',note=f'Asks for {gap} seconds between requests')
        for kind,path in(('shopify','/products.json?limit=250'),('woo','/wp-json/wc/store/v1/products?per_page=100&search=seiko')):
            if not rp.can_fetch(UA,b+path):return o|dict(state='refused',note='robots.txt does not allow the product list')
            time.sleep(gap);s,t=get(b+path,40_000_000)
            if s in(429,503):return o|dict(state='busy',note=f'Answered {s}, will try again')
            if s in(401,403,430) or 'Just a moment...' in t[:3000]:return o|dict(state='refused',note=f'Product list answered {s}')
            try:j=json.loads(t);L=j['products'] if kind=='shopify' else j;assert isinstance(L,list)
            except Exception:continue
            N=[html.unescape(str(p.get('title') or p.get('name') or ''))+' '+' '.join(p.get('tags',[]) if kind=='shopify' and isinstance(p.get('tags'),list) else []) for p in L]
            T=[n for n in N if PART.search(n) and KIND.search(n)];o|=dict(feed=kind,parts=len(T),seen=len(L))
            if len(T)<5:return o|dict(state='none',note=f'Only {len(T)} mod parts in the first {len(L)} listings')
            o['kinds']=sorted({k.lower().rstrip('s') for n in T for k in KIND.findall(n)})
            # the terms page: a clause against crawling is recorded, and the shop is not offered for scanning
            for p in('/policies/terms-of-service','/terms-and-conditions/','/terms/') if kind=='shopify' else('/terms-and-conditions/','/terms/','/terms-of-service/'):
                if not rp.can_fetch(UA,b+p):continue
                time.sleep(gap);s,t=get(b+p,2_000_000)
                if s==200:
                    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<(script|style).*?</\1>|<[^>]+>',' ',t,flags=re.S)));m=re.search(r'\b(scrap(e|ing)|crawl(ing)?|spider|data mining|automated (means|system|access))\b',t,re.I)
                    return o|(dict(state='terms',note='Terms mention '+m[0].lower()) if m else dict(state='open',note='Terms read, nothing against automated reading found'))
            return o|dict(state='open',note='No terms page found')
        return o|dict(state='none',note='No product list this script can read')
    except Exception as e:return o|dict(state='busy',note=f'Could not be read: {type(e).__name__}')
def ask(known,topic):
    q=f"Find online shops that sell this to people who build their own watches: {topic}. Search the web at least four times with different words, including part names, brands and countries, and read the shop names in every result. Return every shop that looks right, up to 10, by bare hostname. You need not confirm them, because a script checks each one. No marketplaces, blogs, forums or shops that only sell finished watches. Leave out these, which are already known: {', '.join(sorted(known))}"
    sch=json.dumps({'type':'object','properties':{'shops':{'type':'array','items':{'type':'object','properties':{'host':{'type':'string'}},'required':['host']}}},'required':['shops']})
    r=subprocess.run(['claude','-p',q,'--model','sonnet','--tools','WebSearch','--allowedTools','WebSearch','--strict-mcp-config','--safe-mode','--no-session-persistence','--output-format','json','--json-schema',sch],stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300,cwd='/')
    j=json.loads(r.stdout)
    if j.get('is_error') or 'structured_output' not in j:raise RuntimeError(str(j.get('result'))[:200])
    print('Searched for:',topic);return [str(s['host']) for s in j['structured_output']['shops']]
def main(a):
    L=json.load(open(OUT)) if os.path.exists(OUT) else []
    used={s['host'] for s in json.load(open('shops.json'))['shops']};bare=lambda h:re.sub(r'^www\.','',h);known={bare(h) for h in used}|{bare(x['host']) for x in L};bad=0
    if a[:1]==['--check']:hosts=a[1:]
    else:
        hosts=[x['host'] for x in L if x['state']=='busy' and x.get('tries',1)<4]
        d=(datetime.date.today().toordinal()+int(os.environ.get('SKIP_DAYS',0)))
        def one(t):
            try:return ask(known,t)
            except Exception as e:return e
        with ThreadPoolExecutor(2) as ex:
            for x in ex.map(one,[TOPICS[(d+i)%len(TOPICS)] for i in(0,)]):
                if isinstance(x,Exception):bad=1;print('A Claude search did not work today:',type(x).__name__,str(x)[:200])
                else:hosts+=x
    H=[]
    for h in hosts:
        h=re.sub(r'^https?://|/.*$','',h.strip().lower())
        if HOST.match(h) and bare(h) not in NOT and h not in H and (bare(h) not in known or a or any(x['host']==h and x['state']=='busy' for x in L)):H.append(h)
    with ThreadPoolExecutor(8) as ex:new=list(ex.map(check,H[:20] if not a else H))
    for n in new:
        o=next((x for x in L if x['host']==n['host']),None);n['found']=o['found'] if o else TODAY
        if n['state']=='busy':n['tries']=(o or {}).get('tries',0)+1
        L=[x for x in L if x['host']!=n['host']]+[n];print(f"{n['host']}: {n['state']}. {n['note']}"+(f" ({n['parts']} parts in the first {n['seen']})" if 'parts' in n else ''))
    L=[x for x in L if bare(x['host']) not in {bare(h) for h in used}]  # a shop already in use is not a suggestion any more
    L.sort(key=lambda x:(x['state']!='open',-x.get('parts',0),x['host']))
    with open(OUT+'.new','w') as f:f.write('[\n'+',\n'.join(json.dumps(x) for x in L)+'\n]\n')
    os.replace(OUT+'.new',OUT);return bad
if __name__=='__main__':sys.exit(main(sys.argv[1:]))
