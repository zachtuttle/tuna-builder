# Cuts the single seconds hands out of Tokeilab's photos (tk/), into lay/seconds-NN.webp.
# Every colour of a style has the same outline and nearly the same scale, so one outline per style is lined up with each photo.
import numpy as np
from PIL import Image
from multiprocessing import Pool
from scipy import ndimage as N,optimize as O
S,E,L=900,14.25,12.9 # picture size, half its width in mm, pivot to tip in mm
COL=['yellow','white','sky-blue','silver','red','orange','gunmetal','grey','green','blue']
JOBS=[(25+i,'skx007',c) for i,c in enumerate(COL[:9])]+[(34+i,'sm120',c) for i,c in enumerate(COL)]
SCALE={'skx007':54.8,'sm120':65} # photo pixels per mm
EYE={'sm120-grey':(844,842,233,262),'sm120-white':(652,805,85,170),'sm120-silver':(900,835,315,212)} # pivot and tip read off the photo by eye, where the hand is too close to the leather's colour or has glare
R=40 # outline pixels per mm
gx,gy=np.meshgrid((np.arange(6*R)+.5)/R-3,(np.arange(24*R)+.5)/R-9) # across, along (tip at +L, tail negative)
load=lambda f:np.asarray(Image.open(f'tk/{f}.jpg').convert('RGB')).astype(float)
def sample(c,p,X=gx,Y=gy):
    x0,y0,a,k=p;ux,uy=np.cos(a),np.sin(a);return [N.map_coordinates(ch,[y0+k*(Y*uy+X*ux),x0+k*(Y*ux-X*uy)],order=1,mode='nearest') for ch in np.moveaxis(c,2,0)]
def outline(style):
    X,Y=np.abs(gx),gy;e=lambda d:np.clip(.5-d*R,0,1) # d is mm outside the edge
    disc=lambda y,r:e(np.hypot(gx,Y-y)-r)
    bar=lambda a,b,w0,w1:e(np.maximum(X-(w0+(w1-w0)*np.clip((Y-a)/(b-a),0,1)),np.maximum(a-Y,Y-b)))
    if style=='skx007':q=[disc(0,.84),disc(-6.15,.97),bar(-6,0,.21,.21),bar(0,L,.17,.1)]
    else:q=[disc(0,.74),bar(-2.85,0,.33,.33),bar(0,L-.75,.36,.31),bar(L-.75,L,.33,.03)]
    return np.max(q,0)
T={s:outline(s) for s in SCALE}
def blob(c): # the hand is the biggest thing that differs from the leather around it
    s=c[::4,::4];bg=np.dstack([N.zoom(N.median_filter(s[::3,::3,j],25),[s.shape[0]/len(s[::3]),s.shape[1]/s[:,::3].shape[1]],order=1) for j in range(3)])
    d=np.abs(N.gaussian_filter(s-bg,[1,1,0])).max(2);best=None
    for t in(45,32,24):
        k=d>t;l,n=N.label(N.binary_dilation(k,iterations=3))
        for i in range(1,n+1):
            ys,xs=np.where((l==i)&k)
            if len(xs)<60:continue
            p=np.c_[xs,ys]*4.+2;mu=p.mean(0);w,v=np.linalg.eigh(np.cov((p-mu).T));u=v[:,1];u=-u if u.sum()>0 else u;q=(p-mu)@u;ln=np.ptp(q)
            if w[1]>25*w[0] and(best is None or ln>best[0]*1.15):best=(ln,mu+u*(q.max()+q.min())/2,np.arctan2(u[1],u[0]))
    return best
def cut(j):
    n,style,colour=j;c=load(f'{style}-{colour}');m=T[style];bl=np.dstack([N.gaussian_filter(c[...,i],1) for i in range(3)])
    # points just inside and just outside the outline are enough to line it up
    inn=m>.6;far=N.binary_dilation(m>.1,iterations=12)&~N.binary_dilation(m>.1,iterations=4);rng=np.random.default_rng(1);P=[]
    ax=np.abs(gx);hub=(np.abs(gy)<.85)&(ax>(.42 if style=='sm120' else .25)) # score each piece on its own, so the long thin part can't outvote the hub
    Z=[gy>11.6,(gy<=11.6)&(gy>1.2),hub,gy<=-1];lum=np.hypot(gx,gy+6.15)<.72 # leave out the pale lume inside the ring
    for w in[inn&z&~lum for z in Z]+[far&z&~lum for z in Z]:
        y,x=np.where(w);q=rng.choice(len(y),min(700,len(y)),replace=False);P.append((gx[y[q],x[q]],gy[y[q],x[q]]))
    k0=SCALE[style];_,mid,a0=blob(c)
    def cost(d):
        p=[mid[0]+d[0],mid[1]+d[1],a0+d[2]/300,k0*(1+d[3]/300)];v=[sample(bl,p,*q) for q in P]
        return -sum(np.log(.15+np.sqrt(sum((v[i][j].mean()-v[i+4][j].mean())**2 for j in range(3)))/(np.sqrt(sum(v[i][j].var() for j in range(3)))+12)) for i in range(4))+(d[3]/9)**2*.3
    u=np.array([np.cos(a0),np.sin(a0)]);grid=[(cost([*(u*s*k0),0,0]),s) for s in np.arange(-8,8,.2)];res=[]
    for _,s in sorted(grid)[:5]:
        x=np.array([*(u*s*k0),0,0]);r=O.minimize(cost,x,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([x,x+np.diag([7,7,5,6])]),maxiter=240,xatol=.05,fatol=1e-4));res.append((r.fun,tuple(r.x)))
    f,d=min(res);p=[mid[0]+d[0],mid[1]+d[1],a0+d[2]/300,k0*(1+d[3]/300)]
    if f'{style}-{colour}' in EYE:x,y,tx,ty=EYE[f'{style}-{colour}'];p=[x,y,np.arctan2(ty-y,tx-x),np.hypot(tx-x,ty-y)/L]
    bend=np.zeros(3)
    if style=='skx007': # the thin end is often slightly bent; follow it
        xs=np.linspace(-.4,.4,33);ys=np.linspace(1.3,12.5,70);X,Y=np.meshgrid(xs,ys);v=np.dstack(sample(bl,p,X,Y));near=ys<5
        far=np.median(v[:,[0,1,2,-3,-2,-1]],1);e=np.abs(v-far[:,None]).sum(2)-60*np.abs(xs);own=np.median(v[near,e[near].argmax(1)],0) # the hand's own colour, so its shadow isn't followed
        e=N.gaussian_filter(np.abs(v-own).sum(2)+40*np.abs(xs),[3,1]);o=xs[e.argmin(1)];bend=np.polyfit(ys,o,2)
        for _ in range(4):g=np.abs(o-np.polyval(bend,ys))<.1;bend=np.polyfit(ys[g],o[g],2) if g.sum()>25 else bend
    g=(np.arange(S)+.5)/S*2*E-E;X,Y=np.meshgrid(g,g);a=np.radians(200);ux,uy=np.sin(a),-np.cos(a);al=X*ux+Y*uy;ac=X*uy-Y*ux # same handedness as sample()
    A=N.map_coordinates(N.gaussian_filter(m,.8),[(al+9)*R-.5,(ac+3)*R-.5],order=1,mode='constant')
    thin=(al>1) if style=='skx007' else np.zeros_like(al,bool);rgb=np.dstack(sample(c,p,np.where(thin,ac*.45+np.polyval(bend,al),ac*(.8 if (style,colour)==('sm120','silver') else .93)),al))
    sh=N.shift(N.gaussian_filter(A,3),(5,4),order=1)*.35*(1-A);oa=A+sh
    Image.fromarray(np.dstack([rgb*(A/np.maximum(oa,1e-6))[...,None],oa*255]).clip(0,255).astype('uint8')).save(f'lay/seconds-{n:02d}.webp',quality=92,method=5)
    return f'{n} {style} {colour}: match {-f:.2f}, scale {p[3]:.1f}'
if __name__=='__main__':
    with Pool(4) as p:print(*p.imap(cut,JOBS),sep='\n')
