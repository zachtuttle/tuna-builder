import json,warnings,numpy as np
warnings.filterwarnings('ignore')
from PIL import Image,ImageDraw
from scipy import ndimage as N
from multiprocessing import Pool
import draw,hands as H0
from draw import grid,cov,col,shade
draw.M['bronze']=(168,122,70)
def save(a,name):Image.fromarray(a.clip(0,255).astype('uint8')).save(f'lay/{name}.webp',quality=90,method=5)
# kits: case body, lugs and crown with the shroud on top, 60 mm across
def kit(a):
    name,body,shr,fin=a
    draw.case((name+'-c',body,fin,30,0,'skx',22.2));draw.shroud((name+'-s',shr,fin,'tuna'))
    c=Image.open(f'lay/{name}-c.webp').convert('RGBA');s=Image.open(f'lay/{name}-s.webp').convert('RGBA');w=round(900*47/60);s=s.resize((w,w),Image.LANCZOS)
    c.alpha_composite(s,((900-w)//2,)*2);c.save(f'lay/{name}.webp',quality=90)
KITS=[('blue','blue'),('gold','gold'),('silver','silver'),('black','black'),('silver','blue'),('gold','black'),('silver','gold'),('black','silver'),('black','blue'),('gold','gold'),('black','black'),('silver','silver'),('silver','black'),('bronze','bronze')]
DI=[(29,251,237.5,179,179,[(364,225),(402,225),(402,254),(364,254)]),(30,260,251.5,181,181,[(320,234),(415,234),(415,263),(320,263)]),(31,247,236.5,167,166.5,[(354,219),(389,219),(389,247),(354,247)]),(9,248.5,251,191.5,191,[(349,329),(374,351),(355,369),(331,350)]),(10,257.5,238,178.5,180,[(319,221),(407,221),(407,250),(319,250)]),(0,247.5,248.5,161.5,161.5,[(304,238),(383,238),(383,259),(304,259)])]
def dial(a):
    i,(k,cx,cy,rx,ry,win)=a;im=Image.open(f'tn/{k:02d}-dial-0').convert('RGB')
    big=im.copy();d=ImageDraw.Draw(big);d.polygon([(x*1.8,y*1.8) for x,y in win],fill=(238,239,236));c=np.asarray(big).astype(float)
    g=(np.arange(900)+.5)/450-1;X,Y=np.meshgrid(g,g);f=.988*1.8
    rgb=np.dstack([N.map_coordinates(c[...,j],[cy*1.8+Y*ry*f,cx*1.8+X*rx*f],order=1) for j in range(3)])
    save(np.dstack([rgb,255*np.clip((1-np.hypot(X,Y))*450+.5,0,1)]),f'dial-{15+i}')
HA=[('20-hands-0',16),('19-hands-0',17),('21-hands-0',18),('22-hands-0',19),('28-hands-1',20),('27-hands-1',21),('23-hands-0',22),('02-hands-0',23),('01-hands-0',24),('26-hands-0',25),('24-hands-0',26)]
TH={'21-hands-0':26,'22-hands-0':26,'19-hands-0':24,'20-hands-0':24,'24-hands-0':60,'26-hands-0':60,'25-hands-0':38,'23-hands-0':48}
PV={'20-hands-0':((281,545),(438,546),(597,545)),'19-hands-0':((281,545),(440,545),(597,545)),'21-hands-0':((233,560),(449,557),(643,560)),'22-hands-0':((233,560),(450,558),(643,560)),'23-hands-0':(None,(364,468),(609,500)),'26-hands-0':(None,(413,511),(256,457)),'24-hands-0':((528,547),None,(258,509))}
def hand(a):
    f,n=a;S=900;E=14.25;im=Image.open('tn/'+f).convert('RGB');k=3;im=im.resize((im.width*k,im.height*k),Image.LANCZOS);c=np.asarray(im).astype(float)
    bd=np.median(np.r_[c[:60].reshape(-1,3),c[-60:].reshape(-1,3)],0);dd=np.abs(c-bd).max(2);t=TH.get(f,14)
    m=N.binary_fill_holes(N.binary_closing(dd>t,iterations=4));m=N.binary_opening(m,iterations=1);l,nn=N.label(m);s=N.sum(m,l,range(1,nn+1));hs=[]
    for i in np.argsort(s)[::-1][:3]+1:
        M=l==i;ys,xs=np.where(M);p=np.c_[xs,ys].astype(float);mu=p.mean(0);q=p-mu;w,v=np.linalg.eigh(q.T@q);u=v[:,1];u=-u if u[1]>0 else u;t_=q@u
        hs.append(dict(M=M,mu=mu,u=u,lo=t_.min(),hi=t_.max(),area=len(p),L=np.ptp(t_),ac=np.ptp(q@np.array([-u[1],u[0]]))))
    sec=min(hs,key=lambda h:h['area']/h['L']);hr,mi=sorted([h for h in hs if h is not sec],key=lambda h:h['L'])
    for h in(hr,mi):
        best=None;hl,z=N.label(N.binary_erosion(h['M'],iterations=3)&(dd<=max(t,18)))
        for j in range(1,z+1):
            ys,xs=np.where(hl==j)
            if len(xs)<150:continue
            f_=((xs.mean()-h['mu'][0])*h['u'][0]+(ys.mean()-h['mu'][1])*h['u'][1]-h['lo'])/h['L'];e=max(np.ptp(xs),np.ptp(ys))+1
            if f_<.4 and len(xs)/(e*e)>.62 and(best is None or f_<best[3]):best=(len(xs),xs.mean(),ys.mean(),f_)
        h['pv']=np.array(best[1:3]) if best else h['mu']+h['u']*(h['lo']+(.11 if h is hr else .13)*h['L']);h['ok']=bool(best)
    mp=PV.get(f,(None,)*3)
    for h,v in((hr,mp[0]),(mi,mp[1])):
        if v:h['pv']=np.array(v,float)*k;h['ok']='set'
    pm=abs((mi['mu']+mi['u']*mi['hi']-mi['pv'])@mi['u'])/12.6;sec['pv']=sec['mu']+sec['u']*(sec['hi']-12.9*pm)
    if mp[2]:sec['pv']=np.array(mp[2],float)*k
    g=(np.arange(S)+.5)/S*2*E-E;X,Y=np.meshgrid(g,g)
    for tail,HS in(('',((hr,304),(mi,54),(sec,200))),('-hm',((hr,304),(mi,54)))): # -hm: the set without its seconds hand
      out=np.zeros((S,S,3));oa=np.zeros((S,S))
      for h,an in HS:
          a=np.radians(an);ux,uy=np.sin(a),-np.cos(a);al=X*ux+Y*uy;ac=-X*uy+Y*ux
          px=h['pv'][0]+pm*(al*h['u'][0]-ac*h['u'][1]);py=h['pv'][1]+pm*(al*h['u'][1]+ac*h['u'][0])
          A=N.map_coordinates(N.gaussian_filter(N.binary_erosion(h['M'],iterations=2).astype(float),1),[py,px],order=1)
          sh=N.shift(N.gaussian_filter(A,3),(5,4),order=1)*.35*(1-A);na=sh+oa*(1-sh);out=out*(oa*(1-sh)/np.maximum(na,1e-6))[...,None];oa=na
          rgb=np.dstack([N.map_coordinates(c[...,j],[py,px],order=1) for j in range(3)]);na=A+oa*(1-A);out=(rgb*A[...,None]+out*(oa*(1-A))[...,None])/np.maximum(na,1e-6)[...,None];oa=na
      q=np.hypot(X,Y);cap=np.clip((.95-q)*S/(2*E)+.5,0,1);bl={16,17,21,22,25,26};cc=np.array([40,42,44.]) if n in bl else np.array([205,178,120.]) if n in(19,24,28,29) else np.array([188,192,194.])
      cc=cc*(1+.12*np.cos(2*np.arctan2(X,-Y))[...,None]);out=out*(1-cap[...,None])+cc*cap[...,None];oa=np.maximum(oa,cap);save(np.dstack([out,oa*255]),f'hands-{n}{tail}')
    return n,f,hr['ok'],mi['ok'],round(pm),round(hr['L']/pm,1),round(mi['L']/pm,1),round(sec['L']/pm,1)
def strap(a):
    k,n=a;MM=34;S=1400;px=S/(2*MM);c=np.asarray(Image.open(f'tn/{k}-strap-0').convert('RGB')).astype(float);d=255-c.min(2);m=N.binary_closing(d>16,iterations=1);l,z=N.label(N.binary_dilation(m,iterations=2));s=N.sum(m,l,range(1,z+1));P=[];out=np.zeros((S,S,4))
    for i in np.argsort(s)[-2:]+1:
        ys,xs=np.where((l==i)&m);P.append((xs.min(),xs.max()+1,ys.min(),ys.max()+1,i))
    P.sort()
    for j,(x0,x1,y0,y1,i) in enumerate(P):
        M=(l==i)&m;h=y1-y0;w=np.median([np.ptp(np.where(r)[0])+1 for r in M[y0+int(h*.03):y0+int(h*.12)]]);sc=22*px/w
        im=np.dstack([c,N.gaussian_filter(N.binary_erosion(M,iterations=1).astype(float),.6)*255])[y0:y1,x0:x1]
        im=Image.fromarray(im.clip(0,255).astype('uint8')).resize((int((x1-x0)*sc),int(h*sc)),Image.LANCZOS)
        if j==0:im=im.rotate(180)
        a=np.asarray(im).astype(float);H,W=a.shape[:2];x=S//2-W//2;off=int(17*px)
        if j==0:b=S//2-off;t=max(0,b-H);out[t:b,x:x+W]=a[H-(b-t):]
        else:t=S//2+off;e=min(S,t+H);out[t:e,x:x+W]=a[:e-t]
    save(out,f'strap-{n}')
def run(j):
    try:return j[0](j[1])
    except Exception as e:return repr(e),j[1]
if __name__=='__main__':
    import sys
    J=[(kit,(f'kit-{i:02d}',b,s,'matte' if i in(8,9) else 'brushed')) for i,(b,s) in enumerate(KITS,1)]+[(dial,x) for x in enumerate(DI,1)]+[(hand,x) for x in HA]+[(strap,x) for x in((32,16),(33,17),(34,18),(35,19))]
    if len(sys.argv)>1:J=[j for j in J if j[0].__name__==sys.argv[1]]
    with Pool(6) as p:
        for r in p.imap(run,J):
            if r:print(r)
