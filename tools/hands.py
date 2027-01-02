import sys,numpy as np
from PIL import Image
from scipy import ndimage as N
from multiprocessing import Pool
T=.76;S=900;E=14.25
def go(n):
    im=Image.open(f'img/hands-{n:02d}').convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);W,H=im.size;im=bg.convert('RGB').resize((W*2,int(H*2/T)),Image.LANCZOS)
    c=np.asarray(im).astype(float);d=255-c.min(2);raw=N.binary_closing(d>9,iterations=3);m=N.binary_fill_holes(raw);l,k=N.label(m);s=N.sum(m,l,range(1,k+1));ids=np.argsort(s)[::-1][:3]+1;hs=[]
    for i in ids:
        M=l==i;ys,xs=np.where(M);p=np.c_[xs,ys].astype(float);mu=p.mean(0);q=p-mu;w,v=np.linalg.eigh(np.einsum('ij,ik->jk',q,q));u=v[:,1]
        if u[1]>0:u=-u
        t=q[:,0]*u[0]+q[:,1]*u[1];hs.append(dict(M=M,mu=mu,u=u,lo=t.min(),hi=t.max(),area=len(p)))
    hs.sort(key=lambda h:h['area']);sec=hs[0];hr,mi=sorted(hs[1:],key=lambda h:h['hi']-h['lo'])
    for h in(hr,mi):
        L=h['hi']-h['lo'];best=None
        hl,nn=N.label(N.binary_erosion(h['M'],iterations=2)&(d<=14))
        for j in range(1,nn+1):
            ys,xs=np.where(hl==j)
            if len(xs)<60:continue
            t=(xs.mean()-h['mu'][0])*h['u'][0]+(ys.mean()-h['mu'][1])*h['u'][1];f=(t-h['lo'])/L
            e=max(np.ptp(xs),np.ptp(ys))+1;round_=len(xs)/(e*e)
            if f<.38 and round_>.35 and(best is None or len(xs)>best[0]):best=(len(xs),xs.mean(),ys.mean())
        h['pv']=np.array(best[1:]) if best else h['mu']+h['u']*(h['lo']+.09*L);h['ok']=bool(best)
    pm=abs((mi['mu']+mi['u']*mi['hi']-mi['pv'])@mi['u'])/12.5
    sec['pv']=sec['mu']+sec['u']*(sec['hi']-13*pm)
    g=(np.arange(S)+.5)/S*2*E-E;X,Y=np.meshgrid(g,g)
    for tail,HS in(('',((hr,304),(mi,54),(sec,200))),('-hm',((hr,304),(mi,54)))): # -hm: the set without its seconds hand
      out=np.zeros((S,S,3));oa=np.zeros((S,S))
      for h,ang in HS:
          a=np.radians(ang);ux,uy=np.sin(a),-np.cos(a);al=X*ux+Y*uy;ac=-X*uy+Y*ux
          px=h['pv'][0]+pm*(al*h['u'][0]-ac*h['u'][1]);py=h['pv'][1]+pm*(al*h['u'][1]+ac*h['u'][0])
          A=N.map_coordinates(N.gaussian_filter(N.binary_erosion(h['M'],iterations=1).astype(float),.8),[py,px],order=1)
          sh=N.shift(N.gaussian_filter(A,3),(5,4),order=1)*.35*(1-A);na=sh+oa*(1-sh);out=out*(oa*(1-sh)/np.maximum(na,1e-6))[...,None];oa=na
          rgb=np.dstack([N.map_coordinates(c[...,k],[py,px],order=1) for k in range(3)])
          na=A+oa*(1-A);out=(rgb*A[...,None]+out*(oa*(1-A))[...,None])/np.maximum(na,1e-6)[...,None];oa=na
      cap=np.clip((.75-np.hypot(X,Y))*S/(2*E)+.5,0,1);col=np.median(out[(oa>.9)&(np.hypot(X,Y)<2)],0) if 1 else 0
      out=out*(1-cap[...,None])+col*cap[...,None];oa=np.maximum(oa,cap)
      Image.fromarray(np.dstack([out,oa*255]).clip(0,255).astype('uint8')).save(f'lay/hands-{n:02d}{tail}.webp',quality=90)
    return n,hr['ok'],mi['ok'],round(pm,1),round(abs((hr['mu']+hr['u']*hr['hi']-hr['pv'])@hr['u'])/pm,1)
if __name__=='__main__':
    with Pool(5) as p:print(*p.imap(go,range(1,16)),sep='\n')
