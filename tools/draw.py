import json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from multiprocessing import Pool
S=900;SS=2;N_=S*SS
M={'steel':(186,192,196),'silver':(176,181,184),'black':(38,40,42),'gold':(208,168,88),'navy':(34,58,104),'blue':(40,62,104),'sand':(150,154,155),'titan':(140,141,142),'white':(236,236,234)}
def grid(E):
    g=(np.arange(N_)+.5)/N_*2*E-E;X,Y=np.meshgrid(g,g);return X,Y,np.hypot(X,Y),np.arctan2(X,-Y)
def shade(th,fin):
    if fin=='matte':return 1+.10*np.cos(th+.7)
    if fin=='brushed':return 1+.16*np.cos(2*(th-.5))+.05*np.cos(th+.7)
    return 1+.26*np.cos(2*(th-.5))+.14*np.cos(6*th+1)+.05*np.cos(th+.7)  # polished
def cov(d,E):return np.clip(d*N_/(2*E)+.5,0,1)
def out(rgb,a,name):
    im=Image.fromarray(np.dstack([rgb,a*255]).clip(0,255).astype('uint8')).resize((S,S),Image.LANCZOS);im.save(f'lay/{name}.webp',quality=90)
def col(c,sh):
    c=np.array(M[c],float);return np.clip(c*sh[...,None]+(np.maximum(sh-1,0)*60)[...,None],0,255)
def bezel(a):
    name,c,fin,edge=a;E=20.5;X,Y,q,th=grid(E);ro=np.full_like(q,20.3);sh=shade(th,fin);inner=15.9 if edge!='pilot' else 15.7
    if edge=='sub':w=np.cos(th*40);ro-=np.where(w>0,w*.75,0);grip=18.9
    elif edge=='coin':w=np.cos(th*120);ro-=.18*(w>0);grip=19.1
    elif edge=='mm':w=np.cos(th*72);ro-=.35*np.clip(w*2,0,1);grip=18.9
    elif edge=='knurl':w=np.cos(th*100+q*9)+np.cos(th*100-q*9);ro-=.1*(np.cos(th*100)>0);grip=18.9
    elif edge=='sea':ro-=.9*np.clip(np.cos(th*12),0,1)**2;w=0*q;grip=19
    else:w=0*q;grip=17.9
    if edge in('pilot',):sh=sh*np.where(q>grip,.86,1.08)
    else:sh=sh*np.where(q>grip,.90+.16*np.tanh(w*1.5) if edge!='sea' else .88,1.05)
    sh=sh*(1-.35*np.exp(-((q-grip)/.12)**2));sh=sh*(1+.25*np.exp(-((q-inner-.15)/.12)**2))
    out(col(c,sh),np.minimum(cov(ro-q,E),cov(q-inner,E)),name)
def chapter(a):
    name,c,fin,mk,red=a;E=15.75;X,Y,q,th=grid(E);sh=shade(th,fin)*(1-.22*(15.75-q)/2.05);rgb=col(c,sh)
    if mk:
        s=th/(2*np.pi)*60;i=np.round(s)%60;d=np.abs(s-np.round(s))*2*np.pi/60*q;big=i%5==0
        A=cov(np.where(big,.19,.085)-d,E)*cov(15.25-q,E)*cov(q-np.where(big,14.0,14.3),E)
        C=np.where((big)[...,None],np.array(red or mk,float),np.array(mk,float));rgb=rgb*(1-A[...,None])+C*A[...,None]
    out(rgb,np.minimum(cov(15.7-q,E),cov(q-13.72,E)),name)
def shroud(a):
    name,c,fin,kind=a;E=23.5;X,Y,q,th=grid(E);sh=shade(th,fin)
    sh=sh*np.where(q>22.9,.8,1)*(1+.18*np.exp(-((q-22.9)/.14)**2));A=np.minimum(cov(23.4-q,E),cov(q-20.45,E))
    angs=[45,135,225,315] if kind!='three' else [0,120,240]
    rgb=col(c,sh)
    if kind=='scallop':
        for g in(90,270):
            d=np.abs(np.angle(np.exp(1j*(th-np.radians(g)))));cut=21.5+1.9*np.clip((d-.30)/.06,0,1);A=np.minimum(A,np.where(d<.36,cov(cut-q,E),1))
    if kind=='arnie':
        for g in(0,180):
            d=np.abs(np.angle(np.exp(1j*(th-np.radians(g)))));A=np.minimum(A,np.where(d<.42,cov(q-(20.45+1.1*np.clip((.42-d)/.05,0,1)),E),1))
    if kind in('sbbn','tuna'):
        for g in(0,180):
            d=np.abs(np.angle(np.exp(1j*(th-np.radians(g)))));A=np.minimum(A,np.where(d<.5,cov(q-(20.45+.7*np.clip((.5-d)/.05,0,1)),E),1))
    for g in angs:
        r=np.radians(g);D=np.hypot(X-21.75*np.sin(r),Y+21.75*np.cos(r));H=cov(.78-D,E)[...,None];rgb=rgb*(1-H)+np.array([24,26,27])*H;H=cov(.62-D,E)[...,None];h=np.abs((X-21.75*np.sin(r))*np.cos(r)+(Y+21.75*np.cos(r))*np.sin(r));scr=np.where((h<.1)[...,None],40,np.array(M[c])*.85+25);rgb=rgb*(1-H)+scr*H
    if kind=='print':rgb*= (1-.05*(np.cos(q*40)>0))[...,None]
    out(rgb,A,name)
def case(a):
    name,c,fin,crown,guard,lug,R=a;E=30.;k=N_/(2*E);P=lambda pts:[((x+E)*k,(y+E)*k) for x,y in pts]
    im=Image.new('L',(N_,N_),0);d=ImageDraw.Draw(im);d.ellipse(P([(-R,-R),(R,R)]),fill=255)
    L={'skx':(23,11.2,15.4,-9),'sub':(23.8,11.1,15.2,-8),'mas':(24.5,10.2,14.4,-10),'sam':(24,11.2,17.5,-9),'sea':(24.2,11.2,15.6,-8)}[lug];t,i,o,s=L
    for sx in(1,-1):
        for sy in(1,-1):
            pts=[(sx*i,sy*12),(sx*i,sy*t),(sx*(o-1.2),sy*t),(sx*o,sy*(t-1.5)),(sx*(R-.3),sy*-s)]
            if lug=='sam':pts=[(sx*i,sy*12),(sx*i,sy*t),(sx*(o-3),sy*t),(sx*(R-1.5),sy*13.5),(sx*(R+.6),sy*6)]
            d.polygon(P(pts),fill=255)
    cr=np.radians(crown)
    def rot(pts):return [(x*np.cos(cr)-y*np.sin(cr),x*np.sin(cr)+y*np.cos(cr)) for x,y in pts]
    if guard:
        for sy in(1,-1):d.polygon(P(rot([(R-2.5,sy*9),(R+.5,sy*7),(R+2.9,sy*4.4),(R+2.4,sy*3.5),(R-1,sy*3.5)])),fill=255)
    X,Y,q,th=grid(E);base=np.asarray(im)/255.;sh=shade(th,fin)
    soft=np.asarray(im.filter(ImageFilter.GaussianBlur(k*.35)))/255.;sh=sh*(.62+.43*np.clip(soft*1.35-.3,0,1));sh=sh*np.where(q<R-1,.93,1)
    rgb=col(c,sh);cm=Image.new('L',(N_,N_),0);ImageDraw.Draw(cm).polygon(P(rot([(R-.3,-3.2),(R+3.6,-3.2),(R+4,-2.6),(R+4,2.6),(R+3.6,3.2),(R-.3,3.2)])),fill=255);C=np.asarray(cm)/255.
    v=-X*np.sin(cr)+Y*np.cos(cr);u=X*np.cos(cr)+Y*np.sin(cr);cs=(1+.25*np.cos(v*np.pi/3.4))*(1-.22*(np.cos(v*9)>0)*(u>R+1))*.9
    rgb=rgb*(1-C[...,None])+col(c,cs)*C[...,None];out(rgb,np.maximum(base,C),name)
def nato(a):
    name,bands=a;E=34.;X,Y,q,th=grid(E);rgb=np.zeros(X.shape+(3,));x=X+11
    for x0,x1,c in bands:rgb[(x>=x0*22)&(x<x1*22+.01)]=c
    w=1+.06*np.cos(X*22)*np.cos(Y*11);w*=1-.18*np.exp(-((np.abs(X)-10.7)/.35)**2);rgb=rgb*w[...,None]
    A=cov(11-np.abs(X),E)
    for y0,h in((24,2.2),(29.5,2.2)):
        K=np.minimum(cov(h/2-np.abs(Y-y0),E),cov(11.7-np.abs(X),E));st=195+35*np.cos((Y-y0)*2.2);rgb=rgb*(1-K[...,None])+st[...,None]*K[...,None];A=np.maximum(A,K)
    out(rgb,A,name)
W=(238,240,238)
J=[(bezel,(f'bezel-{n:02d}',*v)) for n,v in enumerate([('steel','pol','sub'),('steel','pol','coin'),('steel','pol','mm'),('steel','pol','knurl'),('black','matte','sub'),('gold','pol','sub'),('steel','pol','sub'),('black','matte','coin'),('steel','pol','coin'),('steel','pol','pilot'),('gold','pol','coin'),('sand','matte','coin'),('silver','brushed','sea'),('silver','brushed','pilot'),('black','matte','pilot')],1)]
J+=[(chapter,(f'chapter-{n:02d}',*v)) for n,v in enumerate([('silver','brushed',0,0),('black','matte',W,(206,44,38)),('steel','pol',0,0),('silver','brushed',(90,94,96),0),('black','brushed',W,0),('steel','pol',(96,100,102),0),('black','matte',0,0),('navy','brushed',W,0),('silver','matte',(40,42,44),0),('black','brushed',0,0),('black','matte',(206,168,92),0),('black','matte',W,(236,106,30)),('gold','pol',(120,88,30),0),('silver','matte',0,0),('black','matte',W,0)],1)]
J+=[(shroud,(f'shroud-{n:02d}',*v)) for n,v in enumerate([('blue','brushed','tuna'),('gold','brushed','tuna'),('silver','brushed','arnie'),('black','brushed','arnie'),('black','matte','tuna'),('black','brushed','sbbn'),('silver','brushed','sbbn'),('steel','pol','sbbn'),('white','matte','print'),('black','matte','sbbn'),('black','matte','scallop'),('silver','brushed','scallop'),('black','matte','tuna'),('silver','matte','sbbn'),('steel','pol','sbbn')],1)]
J+=[(case,(f'case-{n:02d}',*v)) for n,v in enumerate([('steel','pol',0,1,'sub',20.6),('steel','pol',28,1,'skx',21),('steel','pol',0,0,'mas',19.5),('black','matte',28,1,'skx',21),('steel','pol',0,0,'mas',20.5),('steel','pol',0,1,'skx',21),('steel','pol',0,1,'sea',21.4),('silver','brushed',0,1,'sam',21.5),('steel','pol',0,0,'skx',21),('black','matte',0,1,'skx',21),('black','matte',0,1,'sam',21.5),('sand','matte',28,1,'skx',21),('titan','brushed',28,0,'mas',21),('steel','pol',28,0,'skx',21),('black','matte',0,1,'sub',20.6)],1)]
K=(34,35,37);G=(122,126,128)
J+=[(nato,(f'strap-{n:02d}',b)) for n,b in((4,[(0,1,K)]),(9,[(0,1,(98,104,66))]),(10,[(0,.2,K),(.2,.4,G),(.4,.6,K),(.6,.8,G),(.8,1,K)]),(11,[(0,.14,K),(.14,.22,(150,34,36)),(.22,.36,(70,84,66)),(.36,.64,K),(.64,.78,(70,84,66)),(.78,.86,(150,34,36)),(.86,1,K)]),(14,[(0,1,(36,48,84))]),(15,[(0,1,(134,137,138))]))]
def run(j):j[0](j[1])
if __name__=='__main__':
    with Pool(5) as p:p.map(run,J,chunksize=3)
    print(len(J))
