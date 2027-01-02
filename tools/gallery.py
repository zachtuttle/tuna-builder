"""Example builds shown on the page, kept in site/gallery.json.
  python3 gallery.py            check every build
  python3 gallery.py 'LINK'     add the build in a share link or code, after checking it
Only catalogue parts are kept. Someone's own parts and links are dropped, so a stranger's link cannot put anything on the page."""
import base64,json,re,sys
G='../site/gallery.json';C={r['id']:r['slot'] for r in json.load(open('../site/parts/catalog.json'))}
STYLES={'tuna','skx','sub','fifty','mas','sam','sea','mm300','chrono'};MOVES={'nh35','nh36','nh34','nh70','vk63','vk64'}
def check(b):
    bad=[]
    if b.get('v')!=1 or b.get('s') not in STYLES or b.get('m') not in MOVES or not str(b.get('n','')).strip():bad.append('no name, or an unknown style or movement')
    bad+=[f'{s}: {v}' for s,v in b.get('p',{}).items() if C.get(v)!=s]
    return bad
L=json.load(open(G));fail=0
if len(sys.argv)>1:
    t=re.sub(r'^.*#b=','',sys.argv[1].strip());b=json.loads(base64.urlsafe_b64decode(t+'='*(-len(t)%4)))
    b=dict(n=str(b.get('n',''))[:60],v=b.get('v'),s=b.get('s'),m=b.get('m'),p={s:v for s,v in b.get('p',{}).items() if isinstance(v,str) and C.get(v)==s})
    if check(b) or len(b['p'])<4:sys.exit(f"Not added: {check(b) or 'fewer than four catalogue parts'}")
    if any(x['n']==b['n'] or x['p']==b['p'] for x in L):sys.exit('Not added: that name or build is already there')
    L.append(b);open(G,'w').write('[\n'+',\n'.join(json.dumps(x,separators=(',',':'),ensure_ascii=False) for x in L)+'\n]\n');print('Added',b['n'])
for b in L:
    if check(b):fail=1;print('BAD',b.get('n'),check(b))
print(len(L),'builds checked');sys.exit(fail)
