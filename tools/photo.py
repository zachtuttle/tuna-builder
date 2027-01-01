import glob,json,numpy as np
from PIL import Image
from scipy import ndimage as N
def load(f):return np.asarray(Image.open(f).convert('RGBA')).astype(float)
def comp(a):
    al=a[...,3:]/255;return a[...,:3]*al+255*(1-al)
def save(rgb,al,name):
    Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype('uint8')).save(f'lay/{name}.webp',quality=90,method=5)
def fg(c,t):  # not reachable background from the border
    bg=(255-c.min(2))<t;l,n=N.label(bg);ids=np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]);return ~np.isin(l,ids[ids>0])
def sample(c,x,y):return np.dstack([N.map_coordinates(c[...,k],[y,x],order=1,mode='nearest') for k in range(3)])
# round parts shot front on
def disc(f,name,ring,size=900):
    c=comp(load(f));m=fg(c,14);l,n=N.label(m);s=N.sum(m,l,range(1,n+1));m=l==1+np.argmax(s)
    ys,xs=np.where(m);x0,x1,y0,y1=np.percentile(xs,0),xs.max()+1,ys.min(),ys.max()+1
    cx,cy,r=(x0+x1)/2,(y0+y1)/2,((x1-x0)+(y1-y0))/4-1
    g=(np.arange(size)+.5)/size*2-1;X,Y=np.meshgrid(g,g);q=np.hypot(X,Y)
    hole=0
    if ring:
        inner=[]
        for a in np.linspace(0,2*np.pi,90,endpoint=False):
            t=np.arange(0,r);yy=(cy+np.sin(a)*t).astype(int);xx=(cx+np.cos(a)*t).astype(int);d=(255-c.min(2))[yy,xx]
            inner.append(np.argmax(d>18))
        hole=np.median(inner)/r+.004
    to=.83;sq=q.copy();k=np.ones_like(q)
    if ring:k=(hole+np.clip(q-to,0,None)*(1-hole)/(1-to))/np.maximum(q,1e-6)
    rgb=sample(c,cx+X*k*r-.5,cy+Y*k*r-.5);al=np.clip((1-q)*size/2+.5,0,1)
    if ring:al=np.minimum(al,np.clip((q-to)*size/2+.5,0,1))
    save(rgb,al,name);return [name,round((y1-y0)/(x1-x0),3),round(r),round(float(hole),3)]
import os
for n in range(1,16):
    alt=[f'alt/insert-{n:02d}_3',f'alt/insert-{n:02d}_2'];f=next(a for a in alt if os.path.exists(a));print(disc(f,f'insert-{n:02d}',1))
for n in range(1,16):print(disc(f'img/dial-{n:02d}',f'dial-{n:02d}',0))
# two-piece straps: buckle piece goes above the head, long piece below
MM=34 # half extent in mm
for n in(1,2,3,5,6,7,8,12,13):
    c=comp(load(f'img/strap-{n:02d}'));m=fg(c,16);l,k=N.label(N.binary_dilation(m,iterations=2));s=N.sum(m,l,range(1,k+1));ids=np.argsort(s)[-2:]+1
    P=[]
    for i in ids:
        ys,xs=np.where((l==i)&m);P.append((xs.min(),xs.max()+1,ys.min(),ys.max()+1,i))
    P.sort();S=1400;out=np.zeros((S,S,4));px=S/(2*MM)
    for j,(x0,x1,y0,y1,i) in enumerate(P):
        h=y1-y0;w=np.median(((l==i)&m)[y0+int(h*.1):y0+int(h*.35)].sum(1))
        sc=22*px/w;im=np.dstack([c,((l==i)&m)*255.])[y0:y1,x0:x1]
        im=Image.fromarray(im.clip(0,255).astype('uint8')).resize((int((x1-x0)*sc),int(h*sc)),Image.LANCZOS)
        if j==0:im=im.rotate(180)
        a=np.asarray(im).astype(float);H,W=a.shape[:2];X=S//2-W//2;off=int(17*px)
        if j==0: # lug end is at the bottom after turning
            b=S//2-off;t=max(0,b-H);out[t:b,X:X+W]=a[H-(b-t):]
        else:
            t=S//2+off;e=min(S,t+H);out[t:e,X:X+W]=a[:e-t]
    save(out[...,:3],out[...,3]/255,f'strap-{n:02d}')
# hands: cut out, undo the camera tilt, set to 10:09
rep=[]
for n in range(1,16):
    a=load(f'img/hands-{n:02d}');c=comp(a);T=.76
    im=Image.fromarray(np.dstack([c,np.zeros(c.shape[:2])]).clip(0,255).astype('uint8')[...,:3]);W,H=im.size;im=im.resize((W*2,int(H*2/T)),Image.LANCZOS);c=np.asarray(im).astype(float)
    d=255-c.min(2);m=d>9;m=N.binary_closing(m,iterations=3);m=N.binary_fill_holes(m);l,k=N.label(m);s=N.sum(m,l,range(1,k+1));ids=[i+1 for i in np.argsort(s)[::-1][:6] if s[i]>1200]
    hs=[]
    for i in ids:
        ys,xs=np.where(l==i);p=np.c_[xs,ys].astype(float);mu=p.mean(0);u=np.linalg.svd(np.cov((p-mu).T))[0][:,0]
        if u[1]>0:u=-u   # tips point up-left
        t=(p-mu)@u;hs.append((i,t.min(),t.max(),mu,u,len(p)))
    rep.append((n,[(round(h[2]-h[1]),h[5]) for h in hs]))
print(*rep,sep='\n')
