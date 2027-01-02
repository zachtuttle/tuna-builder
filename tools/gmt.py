# Cuts Tokeilab's GMT hands out of its photos (tk/gmt-*.jpg) into lay/gmt-NN.webp, one measured outline per style.
import json,numpy as np
from PIL import Image
from multiprocessing import Pool
from scipy import ndimage as N,optimize as O
from single import sample,blob,load,gx,gy,R,S,E
AT=152 # where the 24-hour hand points at 10:08
EYE={'gmt-sbge253-gold-color-bgw9':(563,488,187,138),'gmt-t-pro-white-c3':(533,434,189,145),'gmt-snr025-white-c3':(463,455,112,124),'gmt-snr025-orange-c3':(490,448,128,128)} # pivot x, y and tip x, y read off a photo by eye, where the search misses
STY=('sbge253','br','t-pro','snr025')
def outline(st):
    X,Y=np.abs(gx),gy;e=lambda d:np.clip(.5-d*R,0,1);disc=lambda r:e(np.hypot(gx,Y)-r)
    bar=lambda a,b,w0,w1:e(np.maximum(X-(w0+(w1-w0)*np.clip((Y-a)/(b-a),0,1)),np.maximum(a-Y,Y-b)))
    if st=='sbge253':q=[disc(1.29),bar(.8,8.4,.25,.16),bar(8.2,12,.9,.1)]
    if st=='br':q=[disc(1.4),bar(.8,7.2,.28,.28),bar(7.2,10,1.02,.25),bar(9.9,11.8,.27,.14)]
    if st=='t-pro':q=[disc(1.3),bar(.8,5.6,.3,.2),e((np.abs(Y-6.56)+X-1.3)*.707),bar(7.5,11.55,.3,.08)]
    if st=='snr025':q=[disc(1.21),bar(0,4.1,1.18,1.17),bar(4.1,11,1.17,.07),bar(-2.2,-1,.28,.28),bar(-4,-2.15,.06,.7)]
    m=np.max(q,0)*(1-disc(.94))
    if st=='snr025':m*=1-bar(.3,3.95,.88,.88)*e(Y-3.85+.65*X)*(1-disc(1.14))*(Y>0);m*=1-bar(-3.3,-2.5,.03,.28)
    return m
LUME={'sbge253':(8.6,11.2),'br':(7.5,9.4),'t-pro':(5.4,7.7),'snr025':(4.3,9)} # the pale part, which must sit inside the metal edge
LEN={'sbge253':(-1.33,12),'br':(-1.4,11.8),'t-pro':(-1.3,11.55),'snr025':(-4,11)}
T={s:outline(s) for s in STY}
def cut(j):
    n,h=j;st=next(s for s in STY if '-'+s in h);f=h.replace('gmt-hand','gmt');c=load(f);m=T[st];bl=np.dstack([N.gaussian_filter(c[...,i],.8) for i in range(3)]);a,b=LEN[st]
    inn=(m>.6)&(N.distance_transform_edt(m>.5)<9);far=N.binary_dilation(m>.1,iterations=11)&~N.binary_dilation(m>.1,iterations=3);rng=np.random.default_rng(1);P=[]
    l0,l1=LUME[st];deep=(N.distance_transform_edt(m>.5)>13)&(gy>l0)&(gy<l1)
    Z=[gy<1.6,(gy>=1.6)&(gy<6),(gy>=6)&(gy<9.8),gy>=9.8]
    for w in[inn&z for z in Z]+[far&z for z in Z]:
        y,x=np.where(w);q=rng.choice(len(y),min(600,len(y)),replace=False);P.append((gx[y[q],x[q]],gy[y[q],x[q]]))
    def pick(w):y,x=np.where(w);q=rng.choice(len(y),min(400,len(y)),replace=False);return gx[y[q],x[q]],gy[y[q],x[q]]
    EP,DP=pick(inn&(gy>l0-.2)&(gy<l1)),pick(deep)
    if f in EYE:x,y,tx,ty=EYE[f];p=[x,y,np.arctan2(ty-y,tx-x),np.hypot(tx-x,ty-y)/b];fun=0
    else:
        ln,mid,a0=blob(c);res=[]
        def cost(d,k0):
            p=[mid[0]+d[0],mid[1]+d[1],a0+d[2]/200,k0*(1+d[3]/200)];v=[sample(bl,p,*q) for q in P];edge=sample(bl,p,*EP);dp=sample(bl,p,*DP)
            return -sum(np.log(.15+np.sqrt(sum((v[i][j].mean()-v[i+4][j].mean())**2 for j in range(3)))/(np.sqrt(sum(v[i][j].var() for j in range(3)))+12)) for i in range(4))-1.5*np.log(.15+np.sqrt(sum((np.median(edge[j])-np.median(dp[j]))**2 for j in range(3)))/(np.sqrt(sum(edge[j].var()+dp[j].var() for j in range(3)))+12))+max(0,abs(d[3])-16)
        u=np.array([np.cos(a0),np.sin(a0)]);grid=[(cost([*(u*s),0,0],k),s,k) for k in((36,40,44) if st=='snr025' else (34,38,42)) for s in np.arange(-330,-90,5)]
        for _,s,k in sorted(grid)[:5]:
            x=np.array([*(u*s),0,0]);r=O.minimize(cost,x,args=(k,),method='Nelder-Mead',options=dict(initial_simplex=np.vstack([x,x+np.diag([5,5,5,6])]),maxiter=170,xatol=.05,fatol=1e-4));res.append((r.fun,tuple(r.x),k))
        fun,d,k=min(res);p=[mid[0]+d[0],mid[1]+d[1],a0+d[2]/200,k*(1+d[3]/200)]
    g=(np.arange(S)+.5)/S*2*E-E;X,Y=np.meshgrid(g,g);t=np.radians(AT);ux,uy=np.sin(t),-np.cos(t);al=X*ux+Y*uy;ac=X*uy-Y*ux
    A=N.map_coordinates(N.gaussian_filter(m,.8),[(al+9)*R-.5,(ac+3)*R-.5],order=1,mode='constant');rgb=np.dstack(sample(c,p,ac*(.88 if st=='snr025' else .96),al))
    sh=N.shift(N.gaussian_filter(A,3),(5,4),order=1)*.35*(1-A);oa=A+sh
    Image.fromarray(np.dstack([rgb*(A/np.maximum(oa,1e-6))[...,None],oa*255]).clip(0,255).astype('uint8')).save(f'lay/gmt-{n:02d}.webp',quality=92,method=4)
    return f'{n} {h[9:]}: {-fun:.2f} {p[3]:.1f}'
JOBS=[(i+1,r[0]) for i,r in enumerate(json.load(open('tk/gmt.json')))]
if __name__=='__main__':
    with Pool(5) as p:print(*p.imap(cut,JOBS),sep=' | ')
