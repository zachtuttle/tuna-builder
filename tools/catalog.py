import re
import json,shutil
from PIL import Image
R=json.load(open('../site/parts/catalog.json'));R=[r for r in R if r['n']<=15 and r['slot'] not in('seconds','gmt')]
for r in R:
    if r['id'] in('shroud-01','shroud-02'):r['slot']='shroud'
T=json.load(open('shops/tn.json'))
ST={1:('sub',3),2:('skx',4),3:('fifty',3),4:('skx',4),5:('mas',3),6:('skx',3),7:('sea',3),8:('sam',3),9:('skx',3),10:('skx',3),11:('sam',3),12:('skx',4),13:('mm300',4),14:('skx',4),15:('sub',3)}
WIN={1:'date',3:'daydate',5:'date430',7:'date',8:'date',9:'date',10:'date',14:'date',15:'date'}
STAT={'SRPA':'Baby Tuna','SBBN':'Marinemaster Tuna','SBDX':'Emperor Tuna','SNJ':'Arnie','H558':'Arnie'}
for r in R:
    k,n=r['slot'],r['n'];f={}
    if k=='shroud':
        if n<3:f=dict(kit=1,inc=['shroud','bezel'],st='tuna',crown=4,top=['tuna']);r.update(slot='case',hole=0,f='kit-05' if n==1 else 'kit-02',span=1.4286,fit='Add a crystal and caseback');r['attr']['includes']=['Case','Bezel','Crown']
        else:f=dict(own=r['fit'].replace('Only fits ',''))
    if k=='case':f=dict(st=ST[n][0],crown=ST[n][1],**({'inc':['bezel','chapter']} if n==3 else {'inc':['bezel']} if n==13 else {}))
    if k=='insert':f=dict(slope=n not in(10,14));r['fit']='Sloped, so it needs a domed crystal' if f['slope'] else 'Flat'
    if k=='dial':
        f=dict(win=WIN.get(n,'none'),mv=['nh35','nh36']+(['nh70'] if n not in(4,5,7) else [])+(['nh34'] if n==11 else []))
        r['fit']={'date':'Date window','daydate':'Day and date window','date430':'Date window near 4:30','none':'No date window'}[f['win']]
    if k=='hands':f=dict(mv=['nh35','nh36'])
    if k=='strap' and 'Curved' in r['name']:f=dict(curved=1);r['attr']['width']=['22 mm']
    if k=='bezel' and n==13:f=dict(st='sea')
    if (k,n)==('insert',14):f['top']=['tuna','mm300']
    if (k,n)==('insert',10) or (k,n)==('hands',4):f['top']=['mas']
    if k=='bezel' and n==3:f['top']=['mm300']
    if k=='hands' and n in(2,10):f['top']=['mm300']
    r['fx']=f
def add(slot,n,i,name,fit,attr,fx,price=None,f=None,span=1.,hole=0,cut=False,drawn=False):
    o=T[i];pr=price or o['price'];cur=o.get('cur') or ('SGD' if o['shop']=='DLW' else 'USD')
    sl='shroud' if fx.get('kit') else slot
    R.append(dict(id=f'{sl}-{n:02d}',slot=slot,n=n,name=name,price=f'{float(pr):.2f} {cur}',shop=o['shop'],link=o['link'],fit=fit,attr=attr,span=span,hole=hole,cut=cut,drawn=drawn,fx=fx,**({'f':f} if f else {})));ph[R[-1]['id']]=(f or R[-1]['id'],o.get('photo') or f'tn/{i:02d}-{sl}-0')
ph={}
WZ='Add a bezel and crystal';DY=''
ss=['Stainless steel'];ns=['Not stated']
for n,i,kit,nm,cl,fin in((16,7,3,'silver, silver shroud',['Silver'],'Brushed'),(17,5,4,'black, black shroud',['Black'],'Brushed'),(18,6,5,'silver, blue shroud',['Silver','Blue'],'Brushed'),(19,4,6,'gold, black shroud',['Gold','Black'],'Brushed'),(20,11,7,'silver, gold shroud',['Silver','Gold'],'Brushed'),(21,13,8,'black, silver shroud',['Black','Silver'],'Matte'),(22,8,9,'black, blue shroud',['Black','Blue'],'Matte'),(23,3,10,'gold, gold shroud',['Gold'],'Brushed')):
    add('case',n,i,'SKX007 tuna kit, '+nm,WZ,dict(material=ss if 'tainless' in T[i]['body'] else ns,finish=[fin],color=cl,includes=['Case','Crown','Caseback']),dict(kit=1,st='tuna',inc=['shroud'],mv=['nh35','nh36','nh34','nh70']),f=f'kit-{kit:02d}',span=1.4286,drawn=True)
for n,i,kit,nm,cl in((24,16,12,'silver, silver insert',['Silver']),(25,17,12,'silver, green and black inserts',['Silver','Green']),(26,18,12,'silver, black and orange insert',['Silver','Orange']),(27,14,11,'black, black and white insert',['Black']),(28,15,11,'black, black and gold insert',['Black','Gold'])):
    add('case',n,i,'Tuna case set, '+nm,DY,dict(material=ss,finish=['Brushed','Polished'],color=cl,includes=['Case','Bezel','Crown','Bezel insert','Chapter ring','Crystal','Caseback']),dict(kit=1,st='tuna',inc=['shroud','bezel','insert','chapter'],mv=['nh35','nh36']),f=f'kit-{kit:02d}',span=1.4286,drawn=True)
X=json.load(open('shops/tuna.json'));RC="Takes an SKX007 bezel. Add a bezel, crystal and caseback"
def more(n,o,kit,nm,cl,fit,inc,fx,at):
    T.append(o);add('case',n,len(T)-1,nm,fit,dict(material=ss,color=cl,includes=inc,**at) if 'material' not in at else dict(color=cl,includes=inc,**at),dict(kit=1,st='tuna',inc=fx,mv=['nh35','nh36']),f=f'kit-{kit:02d}',span=1.4286,drawn=True)
ALL=['Case','Bezel','Crown','Bezel insert','Chapter ring','Crystal','Caseback'];I4=['shroud','bezel','insert','chapter']
for n,h,kit,nm,cl in((29,'tuna-black-series-watch-case-set',12,'silver, black insert',['Silver','Black']),(30,'silver-tuna-watch-case-with-blue-bezel-insert',12,'silver, light blue insert',['Silver','Blue']),(31,'silver-blue-tuna-canned-watch-case-set',12,'silver, black and blue insert',['Silver','Black','Blue']),(32,'silver-black-blue-tuna-canned-watch-case-set',12,'silver, black insert with blue markers',['Silver','Black','Blue']),(33,'silver-green-tuna-canned-watch-case-set',12,'silver, green 12-hour insert',['Silver','Green']),(34,'tuna-green-series-watch-case',12,'silver, bright green insert',['Silver','Green']),(35,'silver-white-tuna-canned-watch-case-set',12,'silver, checkered insert',['Silver','Black','White']),(36,'tuna-black-watch-case-set-with-curved',11,'black, checkered insert',['Black','White'])):
    p=X['diywatchmod/'+h];more(n,dict(shop='DIYWatchMod',link='https://diywatchmod.com/products/'+h,price=p['variants'][0]['price'],photo='tc/'+h),kit,'Tuna case set, '+nm,cl,'',ALL,I4,dict(finish=['Brushed','Polished']))
for n,h,kit,nm,cl in((37,'rc1007-skx007-tuna-conversion-case-brushed-silver',3,'RC1007 tuna case, brushed steel',['Silver']),(38,'rc1008-skx007-tuna-conversion-case-brushed-black',4,'RC1008 tuna case, brushed black',['Black']),(39,'rc1009-skx007-tuna-conversion-case-gold',2,'RC1009 tuna case, gold',['Gold']),(40,'rc1010-skx007-tuna-conversion-case-silver-blue',5,'RC1010 tuna case, silver and blue',['Silver','Blue']),(41,'rc1011-skx007-tuna-conversion-case-gold-black',6,'RC1011 tuna case, gold and black',['Gold','Black']),(42,'rc1012-skx007-tuna-conversion-case-silver-black',13,'RC1012 tuna case, silver and black',['Silver','Black'])):
    more(n,dict(shop='Watch&Style',link='https://watchandstyle.net/products/'+h,price='5690',cur='PHP',photo='tc/'+h),kit,nm,cl,RC,['Case','Crown'],['shroud'],dict(finish=['Brushed']))
more(43,dict(shop='Tandorio',link='https://tandoriowatch.com/products/tuna-can-watch-case-46-5mm',price='60.90',photo='tt/ta0'),12,'Tandorio 46.5 mm tuna case, steel',['Silver'],'Its listing does not spell out the chapter ring or caseback',['Case','Bezel','Crown','Crystal'],['shroud','bezel','insert'],{})
R[-1]['fx']['mv']=['nh35','nh36','nh34']
more(44,dict(shop='Tandorio',link='https://tandoriowatch.com/products/47mm-aluminum-bronze-tuna-can-watch-case',price='119.58',photo='tt/tb0'),14,'Tandorio 47 mm tuna case, aluminium bronze',['Bronze'],'',['Case','Bezel','Crown','Crystal'],['shroud','bezel','insert'],dict(material=['Aluminium bronze']))
R[-1]['fx']['dial']=29
L=lambda c,t:dict(lume=['Lumed'],lumeColor=c,lumeType=t)
TK=['nh35','nh36']
for n,i,nm,w,cl,lu,fe,mv,shop in((16,29,'MM homage, black, date','date',['Black'],L(['Blue'],['BGW9']),[3,4],TK,0),(17,30,'MM homage, black, day and date','daydate',['Black'],L(['Blue'],['BGW9']),[3,4],TK,0),(18,31,'MM homage, blue, date','date',['Blue'],L(['Blue'],['BGW9']),[3,4],TK,0),(19,9,'Seiko SRPF83 original','date430',['Green'],L(ns,ns),[4],TK,1),(20,10,'Seiko SRPA83 Baby Tuna original, PADI','daydate',['Blue'],L(['Green'],ns),[4],['nh36'],1),(21,0,'Seiko SRP641 Baby Tuna original','daydate',['Black'],L(['Green'],ns),[4],['nh36'],1)):
    add('dial',n,i,nm,{'date':'Date window','daydate':'Day and date window','date430':'Date window near 4:30'}[w],dict(color=cl,**lu),dict(win=w,mv=mv,feet=fe,top=['tuna','mm300'] if not shop else ['tuna']),cut=True)
NK=['nh35','nh36','nh70'];WA=NK+['nh34'];G=L(['Green'],['Super-LumiNova'])
for n,i,nm,cl,fin,lu,mv,pr in((16,20,'SBBN015 Tuna, silver',['Silver','Black'],None,G,NK,25),(17,19,'SBBN015 Tuna, gold',['Gold','Black'],None,G,NK,25),(18,21,'Grandfather Tuna, silver',['Silver'],None,G,NK,25),(19,22,'Grandfather Tuna, gold',['Gold'],None,G,NK,25),(20,28,'Tuna arrow, silver',['Silver'],None,L(['Green'],['Super-LumiNova C3']),TK,None),(21,27,'Tuna arrow, black',['Black','Silver'],None,L(['Green'],['Super-LumiNova C3']),TK,None),(22,23,'Emperor Tuna, black and red',['Black','Red'],None,G,NK,None),(23,2,'Tuna, brushed silver',['Silver'],['Brushed'],L(['Green','Blue'],['C3','BGW9']),WA,None),(24,1,'Tuna, brushed gold',['Gold'],['Brushed'],L(['Green','Blue'],['C3','BGW9']),WA,None),(25,26,'Emperor Tuna, black and red, novelty seconds hand',['Black','Red'],None,dict(lume=['No lume']),NK,None),(26,24,'Grandfather Tuna, gold and black, trident seconds',['Gold','Black'],None,dict(lume=['No lume']),NK,None)):
    add('hands',n,i,nm,'Price is for the full set of three' if pr else '',dict(color=cl,**({'finish':fin} if fin else {}),**lu),dict(mv=mv,top=['tuna']),price=pr)
for n,i,c in((16,32,'Black'),(17,33,'Blue'),(18,34,'Green'),(19,35,'Orange')):
    add('strap',n,i,'Vented FKM rubber, '+c.lower(),'Straight ends',dict(material=['FKM rubber'],color=[c],width=['20 mm','22 mm']),dict(top=['tuna']),span=1.619)
ph['shroud-01']=('kit-05','img/shroud-01');ph['shroud-02']=('kit-02','img/shroud-02')
for r in R:
    if r['id'] not in ph:continue
    f,src=ph[r['id']];r['ph']=r['id']
    shutil.copy(f'lay/{f}.webp',f'../site/parts/{f}.webp')
    im=Image.open(src).convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);bg=bg.convert('RGB');bg.thumbnail((320,320));bg.save(f"thumb/{r['id']}-photo.webp",quality=82)
    r.pop('ph')
# seconds hands sold on their own. Names, colours, prices and fit come from search listings of these pages on 1 January 2027, since the shops refused direct reading.
NA='https://www.namokimods.com/products/watch-hands-';WS='https://watchandstyle.net/products/'
OLD=['nh35','nh36'];n=0;SP='Check the price and stock in the shop'
for shop,h,nm,pr,cl,lu,mv in(('namokiMODS',NA+'lightning-second-hands','Lightning',10,['Red','Orange','Blue'],None,OLD),('namokiMODS',NA+'arrow-second-hands','Arrow',8,['Red','Orange','Blue'],None,OLD),('namokiMODS',NA+'merc-second-hands','Mercedes',10,['Red','Orange','Blue','Silver/Red'],None,OLD),('namokiMODS',NA+'trident-sec-hands','Trident',10,['Red','Orange','Blue','Yellow','Silver/Red','Black/Red'],None,OLD+['nh34']),('Watch&Style',WS+'lightning-second-hands','Lightning',None,['Yellow','Black','Silver'],None,OLD),('Watch&Style',WS+'mm-style-seconds-hand','MM',None,['Orange','Blue','Black','Silver','Gold'],'C3',OLD)):
    for c in cl:
        n+=1;cc=c.split('/');cur='SGD' if nm in('Lightning','Trident') else 'USD'
        R.append(dict(id=f'seconds-{n:02d}',slot='seconds',n=n,name=f'{nm} seconds hand, '+(cc[0].lower()+(' with red tip' if len(cc)>1 else '')),price=f'{pr:.2f} {cur}' if pr else '',shop=shop,link=h,fit='' if pr else SP,attr=dict(color=cc,**(dict(lume=['Lumed'],lumeColor=['Green'],lumeType=['Super-LumiNova C3']) if lu else {})),span=1.,hole=0,cut=False,drawn=True,fx=dict(mv=mv)))
        im=Image.open(f'lay/seconds-{n:02d}.webp').convert('RGBA');shutil.copy(f'lay/seconds-{n:02d}.webp','../site/parts/');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);bg.convert('RGB').crop((190,290,590,890)).resize((213,320)).save(f'thumb/seconds-{n:02d}-photo.webp',quality=85)
# Tokeilab's single seconds hands, cut from its own photos by single.py. Names, colours and prices come from its product feed on 1 January 2027. Its pages name no movement.
from single import JOBS
for n,st,c in JOBS:
    nm={'skx007':'SKX007','sm120':'SM120'}[st];h=f'second-hand-{st}-{c}' if (st,c) not in(('sm120','sky-blue'),('sm120','grey')) else {'sky-blue':'second-hand-sm120-skx-blue','grey':'new-item-a-second-hand-sm120-style-grey'}[c]
    R.append(dict(id=f'seconds-{n:02d}',slot='seconds',n=n,name=f"{nm} style seconds hand, {c.replace('-',' ')}",price='9.95 USD',shop='Tokeilab',link='https://tokeilab.com/products/'+h,fit='',attr=dict(color=[{'sky-blue':'Blue','gunmetal':'Gray','grey':'Gray'}.get(c,c.title())],**(dict(lume=['Lumed'],lumeColor=['Green'],lumeType=['C3']) if st=='skx007' else {})),span=1.,hole=0,cut=False,fx=dict(mv=[])))
    shutil.copy(f'lay/seconds-{n:02d}.webp','../site/parts/');im=Image.open(f'tk/{st}-{c}.jpg');im.thumbnail((320,320));im.save(f'thumb/seconds-{n:02d}-photo.webp',quality=82)
# Crystaltimes' single seconds hands, cut from its own photos by ct.py. Details come from its product feed on 1 January 2027, which lists the movements they fit.
import ct
CU={('MM300','Black'):'hands/mm300-colored-seconds-hand-black-ct8113',('MM300','Blue'):'hands/mm300-colored-seconds-hand-blue-ct8112',('MM300','Silver'):'hands/mm300-colored-seconds-hand-silver-ct8111',('MM300','Orange'):'hands/mm300-colored-seconds-hand-orange-ct8110'}
LB='skx007-mod-parts/skx007-hands/'
CU|={('Lightning',c):LB+f'lightning-bolt-colored-second-hand-{c.lower()}-ct{n}' for c,n in(('Black',8109),('Blue',8108),('Yellow',8107),('Red',8106),('Orange',8105))}|{('Lightning','Silver'):LB+'lightening-bolt-colored-second-hand-silver-ct6104'}
CU|={(s,c):(LB if s!='Mercedes' else 'products/')+f'ct{n}-{s.lower()}-colored-second-hand-{c.lower()}' for s,a in(('Trident',871),('Arrow',868),('Mercedes',858)) for c,n in zip(('Orange','Blue','Red') if s=='Trident' else ('Red','Blue','Orange'),range(a,a+3))}
for n,(f,nm,c,*_) in ct.JOBS:
    R.append(dict(id=f'seconds-{n:02d}',slot='seconds',n=n,name=f'{nm} seconds hand, {c.lower()}'+(', 9 mm' if nm=='MM300' else ''),price='12.00 USD',shop='Crystaltimes USA',link='https://usa.crystaltimes.net/shop/'+CU[nm,c]+'/',fit='',attr=dict(color=[c],**(dict(lume=['Lumed'],lumeColor=['Green'],lumeType=['C3']) if nm in('Arrow','Mercedes') else {})),span=1.,hole=0,cut=False,fx=dict(mv=['nh35','nh36','nh70'])))
    shutil.copy(f'lay/seconds-{n:02d}.webp','../site/parts/');im=Image.open(f'lay/seconds-{n:02d}.webp');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);bg.convert('RGB').crop((190,290,590,890)).resize((213,320)).save(f'thumb/seconds-{n:02d}-photo.webp',quality=85)
# Tokeilab's GMT hands, for the NH34, cut from its photos by gmt.py. Its pages name no movement.
CN={'':'Silver','gold-color':'Gold','blue-metal':'Blue','tiffany-blue':'Blue','grey':'Gray','gunmetal':'Gray','rose-gold':'Gold','rold-gold':'Gold'}
for n,(h,t,pr,ok) in enumerate(json.load(open('tk/gmt.json')),1):
    st,c,lu=re.fullmatch(r'gmt-hand-(sbge253|br|t-pro|snr025)-?(.*?)-?(c3|bgw9)',h).groups();nm={'t-pro':'T Pro'}.get(st,st.upper());say={'':'silver','rold-gold':'rose gold','gold-color':'gold'}.get(c,c.replace('-',' '))
    R.append(dict(id=f'gmt-{n:02d}',slot='gmt',n=n,name=f'{nm} style GMT hand, {say}, {lu.upper()}',price=pr+' USD',shop='Tokeilab',link='https://tokeilab.com/products/'+h,fit='',attr=dict(color=[CN.get(c,c.title())],lume=['Lumed'],lumeColor=['Green' if lu=='c3' else 'Blue'],lumeType=[lu.upper()]),span=1.,hole=0,cut=False,fx={}))
    shutil.copy(f'lay/gmt-{n:02d}.webp','../site/parts/');im=Image.open('tk/'+h.replace('gmt-hand','gmt')+'.jpg');im.thumbnail((320,320));im.save(f'thumb/gmt-{n:02d}-photo.webp',quality=80)
# nomods.co, cut from its photos by more.py. Details come from its product feed on 1 January 2027. Links name the variant that the photo shows.
def put(slot,n,name,price,shop,link,fit,attr,fx,thumb,span=1.,hole=0,cut=False):
    i=f'{slot}-{n:02d}';R.append(dict(id=i,slot=slot,n=n,name=name,price=price,shop=shop,link=link,fit=fit,attr=attr,span=span,hole=hole,cut=cut,fx=fx))
    for t in('','-hm') if slot=='hands' else('',):shutil.copy(f'lay/{i}{t}.webp','../site/parts/')
    im=Image.open(thumb).convert('RGB');im.thumbnail((320,320));im.save(f'thumb/{i}-photo.webp',quality=82)
NO='https://nomods.co/products/';C3=dict(lume=['Lumed'],lumeColor=['Green'],lumeType=['Super-LumiNova C3'])
for i,(nm,c,v) in enumerate((('black',['Black'],43323090370650),('ice blue',['Blue'],43323090272346),('gray',['Gray'],43323090468954),('sage green',['Green'],67728243523674),('dark green',['Green'],43323090665562),('silver',['Silver'],67728243884122),('blue',['Blue'],43323090567258),('salmon',['Pink'],67728244932698),('blue fade',['Blue','Black'],67728245522522),('gray fade',['Gray','Black'],67728245882970),('red fade',['Red','Black'],67728247685210),('champagne fade',['Gold','Black'],67728249815130))):
    put('dial',22+i,'Waffle, '+nm,'29.00 USD','Nomods',f'{NO}waffle-dial-28-5mm?variant={v}','Date window. Also sold without the logo, and with gold or rose gold markers',dict(color=c,**C3),dict(win='date',mv=['nh35','nh36'],feet=[3]),f'nm/waffle-{i}.jpg',cut=True)
for i,(k,c,v) in enumerate(((0,'Blue',42834151145562),(2,'Black',42834151178330),(3,'Green',42834151211098))):
    put('dial',34+i,'Sunburst sector, '+c.lower(),'39.00 USD','Nomods',f'{NO}sunburst-sector-dial-28-5mm?variant={v}','Date window',dict(color=[c],**C3),dict(win='date',mv=['nh35','nh36','nh70'],feet=[3]),f'nm/sector-{k}.jpg',cut=True)
SK='Open dial, shown over the NH70 movement'
for i,(nm,c,v) in enumerate((('silver',['Black','Silver'],43323077001306),('rose gold',['Black','Gold'],43323076968538),('gold',['Black','Gold'],43323077034074))):
    put('dial',37+i,f'Skeleton V2, black with {nm} markers','40.00 USD','Nomods',f'{NO}oak-skeleton-dial-v2-28-5mm?variant={v}',SK,dict(color=c,**C3),dict(win='none',mv=['nh70'],open=1),f'nm/skel-{i}.jpg',cut=True)
put('dial',40,'Skeleton, green with silver markers','39.00 USD','Nomods',f'{NO}skeleton-dial-28-5mm-green?variant=42856127201370',SK,dict(color=['Green','Silver'],**C3),dict(win='none',mv=['nh70'],open=1,feet=[3]),'nm/skel-green-0.jpg',cut=True)
for i,(c,v) in enumerate((('Silver',43323076214874),('Gold',43323076247642),('Rose gold',43323076280410))):
    put('hands',27+i,'Baton V1, '+c.lower(),'28.00 USD','Nomods',f'{NO}oak-hands-v1?variant={v}','',dict(finish=['Polished'],color=[c.replace('Rose g','G')],**C3),dict(mv=['nh35','nh36','nh70']),f'nm/hands-{i}.jpg')
# chronograph parts for the Seiko VK63 and VK64, drawn by chrono.py. Details come from search listings of these pages on 1 January 2027, since the shops were limiting requests. dmm: dial sizes a case takes, mm: a dial's own size.
def vk(slot,n,name,price,shop,link,fit,attr,fx,span=1.):
    i=f'{slot}-{n:02d}';src=Image.open(f'lay/{i}.webp').convert('RGBA');bg=Image.new('RGBA',src.size,'white');bg.alpha_composite(src);bg=bg.convert('RGB');(bg.crop((190,100,590,700)) if slot=='seconds' else bg).save(f'thumb/{i}-photo.webp',quality=85)
    R.append(dict(id=i,slot=slot,n=n,name=name,price=price,shop=shop,link=link,fit=fit,attr=attr,span=span,hole=0,cut=slot=='dial',drawn=True,fx=dict(vk=1,**fx)))
    for t in('','-hm','-vk64','-vk64-hm') if slot=='hands' else('',):shutil.copy(f'lay/{i}{t}.webp','../site/parts/')
NM='https://www.namokimods.com/products/';WR='https://wraccessories.com/products/';TD='https://tandoriowatch.com/products/';V2=['vk63','vk64'];SP='Check the strap width with the shop'
vk('case',16,'NMK955 chronograph case, steel','106.00 USD','namokiMODS',NM+'nmk955-vk-chronograph-case-steel-finish','Chapter ring, crystal, crown and pushers included. 18 mm strap',dict(color=['Silver'],includes=['Case','Crown','Pushers','Crystal','Chapter ring','Caseback']),dict(st='chrono',mv=V2,lug=18,dmm=[29.5,31.5]),span=1.4286)
vk('case',17,'Daytona-style case set, steel bezel','69.90 USD','WR Accessories',WR+'stainless-steel-seikona-case-set-for-daytona-seiko-vk63-mod-oyster-style-stainless-steel-bezel',SP,dict(material=['Stainless steel'],color=['Silver']),dict(st='chrono',mv=V2,dmm=[29.5,29.5]),span=1.4286)
vk('case',18,'Daytona-style case set, carbon fiber, white scale','275.00 USD','WR Accessories',WR+'carbon-fiber-seikona-case-set-for-daytona-seiko-mod-white-scale',SP,dict(material=['Carbon fiber'],color=['Black','White']),dict(st='chrono',mv=['vk63'],dmm=[29,29.5]),span=1.4286)
DS=29.5/28.5
vk('dial',41,'Panda chronograph, silver with black small dials','45.00 USD','namokiMODS',NM+'watch-dial-panda-chronograph','Three small dials',dict(color=['Silver','Black']),dict(mv=['vk63'],mm=29.5),span=DS)
vk('dial',42,'Reverse Panda chronograph, black with silver small dials','59.00 SGD','namokiMODS',NM+'watch-dial-reverse-panda-chronograph','Three small dials',dict(color=['Black','Silver']),dict(mv=['vk63'],mm=29.5),span=DS)
vk('dial',43,'Skipper chronograph','46.00 USD','namokiMODS',NM+'watch-dial-skipper-chronograph','Two small dials. The shop gives both 29.5 and 30.5 mm, so ask before buying',dict(color=['Blue','Red','Green']),dict(mv=['vk64'],mm=29.5),span=DS)
for n,c in((44,'black'),(45,'white')):vk('dial',n,'Two-eye chronograph, '+c,'13.23 USD','Tandorio',TD+'29-5mm-dial-for-vk64-movement','Two small dials',dict(color=[c.title()],lume=['Lumed']),dict(mv=['vk64'],mm=29.5),span=DS)
SL=dict(lume=['Lumed'],lumeColor=['Green'],lumeType=['Super-LumiNova C3'])
for n,c in((30,'Steel'),(31,'Black')):vk('hands',n,'VK Baton bundle, '+c.lower(),'40.00 SGD','namokiMODS',NM+'watch-hands-bundle-vk-baton-'+c.lower(),'Hour, minute, stopwatch and small-dial hands',dict(color=[c.replace('Steel','Silver')],**SL),dict(mv=V2))
vk('hands',32,'Six-hand VK set, black edge','6.62 USD','Tandorio',TD+'vk63-watch-hands-black-edge','Hour, minute, stopwatch and small-dial hands',dict(color=['Silver','Black'],lume=['Lumed'],lumeColor=['Green']),dict(mv=['vk63']))
for n,c in((63,'Steel'),(64,'Black'),(65,'Gold')):vk('seconds',n,'VK stopwatch hand, '+c.lower(),'12.00 SGD','namokiMODS',NM+'watch-hands-vk-chrono-hand','',dict(color=[c.replace('Steel','Silver')]),dict(mv=V2))
for r in R:
    if r['id'] in('shroud-16','shroud-23'):r['price']='92.00 USD'  # first recorded as 112.50 USD, but that was the shop's Singapore dollar price
BZ={'kit-05':'blue','kit-02':'gold','kit-11':'black','kit-12':'silver','kit-14':'bronze'}
for r in R:
    f=r.get('fx',{});i=r['id']
    if i in('shroud-43','shroud-44') and 'chapter' not in f['inc']:f['inc'].append('chapter')
    if i=='shroud-43':r['fit']='Its photos show a chapter ring, but the listing does not mention one or a caseback'
    if r['slot']!='case' or 'bezel' not in f.get('inc',[]):continue
    if not f.get('kit'):f['box']={'bezel':'coin',**({'chapter':'silver'} if 'chapter' in f['inc'] else {})};continue
    f['box']={'bezel':BZ[r['f']]}
    if 'insert' in f['inc']:f['box']['insert']='35' if i=='shroud-36' else i[-2:]
    if 'chapter' in f['inc']:f['box']['chapter']='green' if i in('shroud-25','shroud-33','shroud-34') else 'black'
import glob,shutil as _s
for q in glob.glob('lay/box-*.webp')+glob.glob('lay/hands-*-hm.webp'):_s.copy(q,'../site/parts/')
# shop thumbnails go into one sheet per part type, because the live page may hold only 512 files. th is sheet, place, rows.
for sl in dict.fromkeys(r['slot'] for r in R):
    L=[r for r in R if r['slot']==sl];rows=-(-len(L)//10);sh=Image.new('RGB',(3200,320*rows),'white')
    for i,r in enumerate(L):
        im=Image.open(f"thumb/{r['id']}-photo.webp").convert('RGB');im.thumbnail((320,320));sh.paste(im,(i%10*320+(320-im.width)//2,i//10*320+(320-im.height)//2));r['th']=[sl,i,rows]
    sh.save(f'../site/parts/thumbs-{sl}.webp',quality=68 if sl=='gmt' else 82,method=5)
open('../site/parts/catalog.json','w').write('[\n'+',\n'.join(json.dumps(r) for r in R)+'\n]')
import collections;print(len(R),collections.Counter(r['slot'] for r in R));print([ (r['id'],r['attr'].get('material')) for r in R if r['id'] in('shroud-16','shroud-24')])
