import json,re,shutil,statistics
from PIL import Image
F=json.load(open('shops/final.json'));U={}
for i in range(1,7):
    for p in json.load(open(f'shops/usd.{i}.json'))['products']:U[p['handle']]=p['variants'][0]['price']
R=[];rat=[]
D=dict(shroud=(23.5,23.5,.87),case=(30,21,0),bezel=(20.5,20.5,.776),insert=(1,1,.83),chapter=(1,1,.871),dial=(1,1,0),hands=(1,1,0),strap=(34,21,0))
FIT={3:'Arnie SNJ025, SNJ027',4:'Arnie SNJ025, SNJ027',5:'Emperor Tuna SBDX011, 013, 014, 016',6:'Marinemaster SBBN007, 015, 017, 031, 033, 035, 045',8:'Arnie H558'}
B={}
for f in [f'shops/namoki.{i}.json' for i in range(1,7)]+['shops/wrshroud.json']:
    for p in json.load(open(f))['products']:B[p['handle']]=p
CM=[('Silver',r'polished finish|brushed finish|steel finish|sandblasted finish|silver|polished finish|brushed steel|titanium case'),('Black','black|stealth|flieger|fifty-eight black|great wave$'),('Gold','gold|root beer'),('Blue','blue|navy|batman|pepsi'),('Red','red|pepsi|bond'),('White','white'),('Orange','orange'),('Green','olive|green|bond'),('Brown','brown|root beer'),('Gray','grey')]
def attrs(k,n,t):
    p=B[cur['link'].split('/')[-1]];b=re.sub('<[^>]+>',' ',p['body_html'] or '');a={};tl=t.lower()
    ti='itanium' in t
    if k=='shroud':m=['Nylon'] if '3D' in t else ['Titanium'] if ti else ['Stainless steel']
    elif k=='case':m=['Titanium'] if ti else ['Stainless steel'] if re.search('tainless',b) else ['Not stated']
    elif k=='insert':m=['Aluminum' if 'Alumin' in t else 'Ceramic']
    elif k=='strap':m=['Nylon'] if 'NATO' in t else ['Leather'] if 'Leather' in t else ['FKM rubber'] if 'FKM' in t else ['Rubber']
    elif k in('bezel','chapter'):m=['Stainless steel'] if re.search('tainless',b) else ['Not stated']
    else:m=[]
    if m:a['material']=m
    fin=[f for f,r in(('Polished','polished'),('Brushed','brushed'),('Matte','matte'),('Sandblasted','sandblasted'),('PVD coated','pvd'),('DLC coated','dlc'),('Enamel','enamel'),('Sunburst','sunburst'),('Textured','great wave|sakura'),('Laser-etched markers','laser')) if re.search(r,tl)]
    if k not in('insert','strap') and fin:a['finish']=fin
    col=[c for c,r in CM if re.search(r,tl)]
    if k=='shroud' and not col:col=['Silver']
    if k in('case','bezel','hands') and ('Black' in col or 'Gold' in col):col=[c for c in col if c!='Silver']
    if k=='chapter':col=[c for c in col if c!='Silver' or re.search('silver',tl) or not re.search('black|navy|gold',tl)]
    if k=='hands':col={5:['White','Black'],6:['Black'],11:['Silver'],15:['Silver']}.get(n,col or ['Silver'])
    if k=='dial':col={2:['Black'],4:['Black'],7:['Black'],10:['Black'],11:['Black'],12:['White'],13:['Blue'],15:['Black']}.get(n,col)
    if k=='insert':col={4:['Silver'],10:['Black','White'],14:['Black','White'],8:['Black','Brown','Gold'],9:['Black','Blue'],1:['Black']}.get(n,col)
    if k=='shroud' and n==1:col=['Blue']
    if k=='strap' and n==11:col=['Black','Green','Red']
    a['color']=col
    if k in('dial','hands'):
        if 'No Lume' in p['tags']:a['lume']=['No lume']
        elif k=='dial' and n==15:a.update(lume=['Lumed'],lumeColor=['Green'],lumeType=['Black lume (unbranded)'])
        else:
            o=' '.join(v['title'] for v in p['variants'] if v['available'])
            ty=[x for x in('C3','BGW9') if x in (o if 'C3' in o or 'BGW9' in o else b)]
            assert ty,t
            a.update(lume=['Lumed'],lumeColor=[dict(C3='Green',BGW9='Blue')[x] for x in ty],lumeType=['Super-LumiNova '+x for x in ty])
    if k=='insert':
        if 'Lumed' in t:a.update(lume=['Lumed'],lumeColor=['Green'] if n in(6,7) else ['Not stated'],lumeType=['Not stated'])
        else:a['lume']=['None listed']
    if k=='strap':
        w=[v['title'].replace('mm',' mm') for v in p['variants'] if v['available'] and re.fullmatch(r'\d+mm',v['title'])];a['width']=w or ['Not stated']
    return a
for k,L in F.items():
    for q in L:
        cur=q;n=q['n'];id=f'{k}-{n:02d}';t=q['t'];pr=q['price'];fit=''
        if q['cur']=='SGD':
            u=U[q['link'].split('/')[-1]];rat.append(float(u)/float(pr));pr=u
        if k=='shroud':
            if 'NMK920' in t:name='NMK920 tuna kit, '+t.split(': ')[1].replace(' Finish','').lower();fit='Takes SKX007/SRPD parts. Includes case, bezel and crown'
            else:
                codes=re.findall(r'(?:SNJ|SBBN|SBDX|SRPA)\d+|H558',t);line='Arnie' if 'SNJ' in t or 'H558' in t else 'Emperor Tuna' if 'SBDX' in t else 'Baby Tuna' if 'SRPA' in t else 'Marinemaster Tuna'
                fin=re.split(r': | - ',t)[-1].lower();kind='3D-printed ' if '3D' in t else 'Titanium ' if 'itanium' in t else ''
                name=f'{line} shroud, {kind.lower()}{fin}';fit='Only fits '+', '.join(codes)
        else:
            name=re.sub(r'\s+',' ',re.sub(r'SKX007/S[RP]+D |SKX/S[RP]+D |Watch (Dial|Hands|Case)( :)?:? ?|Chapter Ring: |Ceramic Bezel Insert: |Bezel Insert: | Finish| w Black| style| Style','',t)).strip(' :').replace(' :',':')
            name=name[0].upper()+name[1:]
            if k=='case' and re.match('NMK(939|911|934)',t):fit='20 mm lugs, so it needs a 20 mm strap'
            if k=='bezel' and 'Slim' in t:fit='Needs a slim-type crystal'
            if k=='strap' and 'Curved' in t:fit='Curved ends are shaped for SKX/SRPD cases'
            if k=='dial' and 'Date Only' in t:fit='Date window only'
        at=attrs(k,n,t)
        if id=='strap-09':fit='Only the 20 mm size was in stock'
        E,r,h=D[k];sp=round(E/r,4)
        R.append(dict(id=id,slot=k,n=n,name=name,price=f'{float(pr):.2f} USD',shop=q['shop'],link=q['link'],fit=fit,attr=at,span=sp,hole=h,cut=k in('insert','dial','chapter'),drawn=k in('shroud','case','bezel','chapter') or id in('strap-04','strap-09','strap-10','strap-11','strap-14','strap-15')))
        shutil.copy(f'lay/{id}.webp',f'out/parts/{id}.webp')
        im=Image.open(f'img/{id}').convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);bg=bg.convert('RGB');bg.thumbnail((320,320));bg.save(f'out/parts/{id}-photo.webp',quality=82)
open('out/parts/catalog.json','w').write('[\n'+',\n'.join(json.dumps(r) for r in R)+'\n]')
print(len(R),'ratio',min(rat),statistics.median(rat),max(rat))
for r in R:print(r['id'],r['name'][:34],' ; '.join(f"{a}={'/'.join(v)}" for a,v in r['attr'].items()),sep=' | ')
