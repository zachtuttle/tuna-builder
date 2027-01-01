import numpy as np,math
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
import draw
from draw import grid,cov,col,shade,out
draw.M.update(bronze=(190,142,78),dgreen=(18,84,66))
N=1800;E=19.;k=N/(2*E)
import os
font=lambda *c:next((f for f in c if os.path.exists(f)),c[-1])
F=font('/System/Library/Fonts/Supplemental/Arial Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
FN=font('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf',F)
W=(240,241,238);K=(22,24,25);CY=(70,178,214);GO=(214,178,104);YE=(240,214,100);RE=(214,52,44);GR=(28,96,72)
def bezel(a):
    name,c,fin=a;e=20.5;X,Y,q,th=grid(e);w=np.cos(th*30);ro=20.3-.95*np.clip((w-.45)/.55,0,1);sh=shade(th,fin);sh=sh*np.where(q>19.1,.9,1.06)
    sh=sh*(1-.35*np.exp(-((q-19.1)/.12)**2))*(1+.25*np.exp(-((q-16.05)/.12)**2));sh=sh*(1-.3*np.exp(-((ro-q)/.14)**2)*(w>.45));A=cov(ro-q,e)[...,None];out(col(c,sh)*A+np.array([16,18,19.])*(1-A),np.minimum(cov(20.42-q,e),cov(q-15.9,e)),name)
def coin(a):
    name,c,fin=a;e=20.5;X,Y,q,th=grid(e);w=np.cos(th*90);ro=20.3-.3*(w>.1);sh=shade(th,fin)*np.where(q>19.1,.8+.22*(w<=.1),1.05)
    sh=sh*(1-.35*np.exp(-((q-19.1)/.12)**2))*(1+.25*np.exp(-((q-16.05)/.12)**2));out(col(c,sh),np.minimum(cov(ro-q,e),cov(q-15.9,e)),name)
def P(r,a):return(N/2+r*k*math.sin(math.radians(a)),N/2-r*k*math.cos(math.radians(a)))
def insert(a):
    name,kind,bg,ink,o=a;im=Image.new('RGB',(N,N),bg);d=ImageDraw.Draw(im);R=(N/2-E*k-4,)*2+(N/2+E*k+4,)*2
    def sector(a0,a1,c,r0=None,r1=None):
        if r0 is None:d.pieslice(R,a0-90,a1-90,fill=c);return
        n=max(2,int((a1-a0)*2));d.polygon([P(r1,a0+(a1-a0)*i/n) for i in range(n+1)]+[P(r0,a1-(a1-a0)*i/n) for i in range(n+1)],fill=c)
    def bar(a,c,w,r0,r1):d.line([P(r0,a),P(r1,a)],fill=c,width=int(w*k))
    def dot(a,c,r=.2,at=17.4):x,y=P(at,a);r*=k;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def text(t,a,c,mm,box=None,font=F,sx=1):
        f=ImageFont.truetype(font,int(mm*k*1.39));b=f.getbbox(t);w,h=b[2]-b[0],b[3]-b[1];p=int(.35*k) if box else 4;g=Image.new('RGBA',(w+2*p,h+2*p),(box+(255,)) if box else c+(0,));ImageDraw.Draw(g).text((p-b[0],p-b[1]),t,font=f,fill=c+(255,))
        if sx!=1:g=g.resize((int(g.width*sx),g.height),Image.LANCZOS)
        g=g.rotate(-a,expand=True,resample=Image.BICUBIC);x,y=P(17.4,a);im.paste(g,(int(x-g.width/2),int(y-g.height/2)),g)
    def tri(c,pip=None):
        d.polygon([P(18.75,-5.2),P(18.75,5.2),P(16.1,0)],fill=c)
        if pip:dot(0,pip,.5,17.9)
    for s in o.get('sect',[]):sector(*s)
    ic=lambda m:next((c for a0,a1,c in o.get('ink',[]) if a0<=m<=a1),ink)
    if kind=='std':
        for m in range(1,60):
            a=m*6;c=ic(m)
            if m%10==0:text(str(m),a,c,1.75)
            elif m%5==0:bar(a,c,.5,16.5,18.3)
            elif min(m%10,10-m%10)>1 or m%10 in(1,9) and m in(1,59)[:0]:dot(a,c,.19)
        tri(ic(0),o.get('pip'))
    if kind=='sq':
        for m in range(1,60):
            a=m*6
            if m%10==0:text(str(m),a,ink,1.7,font=FN,sx=1.5)
            elif m%5==0:bar(a,ink,.42,16.6,18.3)
            elif m<20 and m not in(9,11,19):bar(a,ink,.24,17.3,18.3)
        tri(ink)
    if kind=='hour':
        for h in range(1,12):text(str(h),h*30,ic(h),1.95)
        for h in range(12):d.polygon([P(17.8,h*30+13),P(17.8,h*30+17),P(17,h*30+15)],fill=ic(h+.5))
        tri(ic(0))
    if kind=='check':
        c1,c2=o['cells'];n=o['n'];rows=o['rows'];rr=np.linspace(15.5,19.2,rows+1)
        for i in range(n):
            for j in range(rows):sector(i*360/n,(i+1)*360/n+.05,(c1,c2)[(i+j)%2],rr[j],rr[j+1])
        if o.get('ticks'):
            for m in range(60):bar(m*6,W,.1,16.9,17.6)
        for m in range(10,60,10):text(str(m),m*6,o['num'],1.7,box=o['box'],font=FN)
        sector(-5,5,o['box'],15.5,19.2);dot(0,(200,206,208),.62)
    if kind=='fifteen':
        for m in range(1,60):
            a=m*6;c=ic(m)
            if m in(15,30,45):text(str(m),a,c,2.2)
            elif m<20:
                if m not in(14,16):bar(a,c,.48 if m%5==0 else .34,16.5 if m%5==0 else 17,18.5)
            elif m%5==0:bar(a,c,.55,16.4,18.5)
            elif m not in(28,29,31,32,43,44,46,47):dot(a,c,.19)
        tri(ic(0),W)
    X,Y,q,th=grid(E);sh=1+.07*np.cos(2*(th-.5));sh=sh*(1-.25*np.exp(-((18.95-q)/.12)**2))*(1-.25*np.exp(-((q-15.8)/.12)**2))
    if o.get('metal'):sh=sh*(1+.1*np.cos(2*(th-.5)))
    out(np.asarray(im).astype(float)*sh[...,None],np.minimum(cov(18.95-q,E),cov(q-15.77,E)),name)
SI=(206,210,211)
J=[(bezel,('box-bezel-'+n,c,f)) for n,c,f in(('silver','silver','brushed'),('black','black','matte'),('blue','blue','brushed'),('gold','gold','brushed'),('bronze','bronze','brushed'))]
J+=[(coin,('box-bezel-coin','silver','polished')),(draw.chapter,('box-chapter-silver','silver','polished',None,0)),(draw.chapter,('box-chapter-black','black','matte',W,0)),(draw.chapter,('box-chapter-green','dgreen','matte',(190,222,210),0))]
J+=[(insert,(f'box-insert-{n}',kd,bg,ink,o)) for n,kd,bg,ink,o in(
 (24,'std',SI,K,dict(metal=1)),(25,'hour',K,W,dict(sect=[(97,277,GR)])),(26,'std',K,W,dict(sect=[(0,122,(232,122,40))],ink=[(1,20,K)])),(27,'std',K,W,dict(pip=(205,212,206))),
 (28,'sq',K,GO,{}),(29,'sq',K,W,{}),(30,'check',K,W,dict(cells=(K,CY),n=36,rows=2,num=W,box=K,ticks=1)),(31,'std',K,W,dict(sect=[(90,270,(24,74,190))],pip=(150,170,172))),
 (32,'std',K,W,dict(ink=[(0,20,CY)],pip=W)),(33,'hour',(26,92,74),YE,dict(ink=[(0,2.6,RE),(9.4,11.9,RE)])),(34,'sq',(104,160,44),W,{}),
 (35,'check',K,W,dict(cells=(W,K),n=72,rows=3,num=K,box=W)),(43,'fifteen',K,W,dict(ink=[(0,19,YE)])),(44,'std',(190,142,78),K,dict(metal=1,pip=W)))]
def run(j):j[0](j[1])
if __name__=='__main__':
    with Pool(5) as p:p.map(run,J,chunksize=2)
