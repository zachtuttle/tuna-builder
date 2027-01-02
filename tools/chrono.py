"""Draws the chronograph cases, dials and hands into lay/, at the sizes in Seiko's VK63A drawing and the shops' listings.
These are drawings from each listing's description, not photos. Replace one by cutting a photo with more.py when there is one.
VK63: minutes at 9, 24 hour at 3, running seconds at 6. VK64: no dial at 6. Small dials sit 7.5 mm from the centre; pushers 30 degrees either side of the crown."""
import math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
import draw,box
from draw import grid,cov,col,shade,out
N=1800;FT=box.F
draw.M.update(carbon=(52,54,57))
W=(238,240,238);K=(26,28,30);SI=(198,202,204);LU=(214,232,206)
def pen(E,bg=(0,0,0,0)):
    im=Image.new('RGBA',(N,N),bg);d=ImageDraw.Draw(im);k=N/(2*E)
    P=lambda r,a,x=0,y=0:(N/2+(x+r*math.sin(math.radians(a)))*k,N/2+(y-r*math.cos(math.radians(a)))*k)
    return im,d,k,P
def text(im,t,xy,mm,k,c,turn=0):
    f=ImageFont.truetype(FT,max(8,int(mm*k*1.39)));b=f.getbbox(t);g=Image.new('RGBA',(b[2]-b[0]+8,b[3]-b[1]+8),c+(0,));ImageDraw.Draw(g).text((4-b[0],4-b[1]),t,font=f,fill=c+(255,));g=g.rotate(-turn,expand=True,resample=Image.BICUBIC)
    im.alpha_composite(g,(int(xy[0]-g.width/2),int(xy[1]-g.height/2)))
def over(rgb,im):a=np.asarray(im).astype(float);A=a[...,3:]/255;return rgb*(1-A)+a[...,:3]*A
def case(a):
    name,c,fin,bez,ink,lug=a;E=30.;R=19.5;X,Y,q,th=grid(E);k=N/(2*E);P=lambda p:[((x+E)*k,(y+E)*k) for x,y in p]
    im=Image.new('L',(N,N),0);d=ImageDraw.Draw(im);d.ellipse(P([(-R,-R),(R,R)]),fill=255);i=lug/2+.15;o=i+4.3
    for sx in(1,-1):
        for sy in(1,-1):d.polygon(P([(sx*i,sy*12),(sx*i,sy*22.6),(sx*(i+.5),sy*23),(sx*(o-1),sy*23),(sx*o,sy*21.6),(sx*(R-.3),sy*6)]),fill=255)
    soft=np.asarray(im.filter(ImageFilter.GaussianBlur(k*.35)))/255.;A=np.asarray(im)/255.;rgb=col(c,shade(th,fin)*(.62+.43*np.clip(soft*1.35-.3,0,1)))
    for ang,r0,r1,w,rib in((90,R-.3,R+3.6,3.1,1),(60,R-.3,R+1.5,1.1,0),(60,R+1.3,R+3.1,1.9,0),(120,R-.3,R+1.5,1.1,0),(120,R+1.3,R+3.1,1.9,0)): # crown, then the two pushers
        t=np.radians(ang);u=X*np.sin(t)-Y*np.cos(t);v=X*np.cos(t)+Y*np.sin(t);C=np.minimum(np.minimum(cov(u-r0,E),cov(r1-u,E)),cov(w-np.abs(v),E));s=(1+.3*np.cos(v*np.pi/(w*1.1)))*(1-.22*(np.cos(v*9)>0)*rib)*.9
        rgb=rgb*(1-C[...,None])+col(c,s)*C[...,None];A=np.maximum(A,C)
    if bez=='carbon': # woven pattern
        w=.9+.28*np.sign(np.sin((X+Y)*4)*np.sin((X-Y)*4))*(.5+.5*np.abs(np.sin((X+Y)*4)));B=col('carbon',w)
    else:B=col(c,shade(th,'brushed' if bez=='scale' else 'polished')*1.04)
    b=cov(19-q,E)[...,None];rgb=rgb*(1-b)+B*b*(1-.3*np.exp(-((19-q)/.18)**2))[...,None]
    if bez!='plain': # a tachymeter: 60 at 12 o'clock, units an hour for a mile or kilometre timed
        m,d,k,P2=pen(E)
        for u in(400,300,240,200,180,160,140,130,120,110,100,90,80,75,70,65,60):
            g=3600/u*6;text(m,str(u),P2(17.35,g),1.05,k,ink,g);d.line([P2(16.0,g),P2(16.35,g)],fill=ink+(255,),width=int(.14*k))
        rgb=over(rgb,m)
    z=cov(15.75-q,E)[...,None];rgb=rgb*(1-z)+col('silver' if bez!='carbon' else 'black',shade(th,'brushed')*(1-.25*np.clip(15.75-q,0,1.6)))*z # inner ring round the dial
    m,d,k,P2=pen(E)
    for i_ in range(60):d.line([P2(14.95,i_*6),P2(15.5,i_*6)],fill=(K if bez!='carbon' else W)+(255,),width=int((.2 if i_%5==0 else .1)*k))
    out(over(rgb,m),A,name)
def dial(a):
    name,c,fin,subs,six,ink=a;E=14.75;X,Y,q,th=grid(E);rgb=col(c,shade(th,fin)*(1.05 if sum(draw.M[c])>380 else 1));r=3.55 if six else 4.1;im,d,k,P=pen(E)
    for ang,sc in zip((270,90)+((180,) if six else ()),subs):
        t=np.radians(ang);x,y=7.5*np.sin(t),-7.5*np.cos(t);e=np.hypot(X-x,Y-y);A=cov(r-e,E)[...,None];hue=np.degrees(np.arctan2(X-x,-(Y-y)))%360
        if isinstance(sc,list):S=np.zeros(X.shape+(3,))+draw.M[sc[0]];[S.__setitem__((hue>=360*i/len(sc))&(hue<360*(i+1)/len(sc)),draw.M[s]) for i,s in enumerate(sc)]
        else:S=col(sc,1+.05*np.cos(e*22))
        rgb=rgb*(1-A)+S*A;rgb*=(1-.45*np.exp(-((e-r)/.1)**2))[...,None];lt=np.mean([sum(draw.M[s]) for s in(sc if isinstance(sc,list) else [sc])])>380;n=K if lt else W
        for i in range(60 if ang!=90 else 24):d.line([P(r-.15,i*(6 if ang!=90 else 15),x,y),P(r-(.75 if i%(5 if ang!=90 else 2)==0 else .4),i*(6 if ang!=90 else 15),x,y)],fill=n+(255,),width=int(.09*k))
        for i,s in enumerate(('60','20','40') if ang!=90 else ('24','8','16')):text(im,s,P(r-1.5,i*120,x,y),.78,k,n)
    for i in range(300): # fifth-of-a-second track
        d.line([P(14.5,i*1.2),P(14.5-(.75 if i%5==0 else .4),i*1.2)],fill=ink+(255,),width=int((.12 if i%5==0 else .06)*k))
    for h in range(12):
        L=10.6 if h%3 or h==0 else 11.9 # short beside a small dial
        if h==6 and not six:L=10.6
        for w,cc,g in((.42,SI,0),(.2,LU,.25)):
            for off in((-.62,.62) if h==0 else (0,)):
                s=math.radians(h*30);p=[(off-w,g),(off+w,g),(off+w,13.3-L-g),(off-w,13.3-L-g)];d.polygon([(N/2+((13.3-v)*math.sin(s)+u*math.cos(s))*k,N/2+(-(13.3-v)*math.cos(s)+u*math.sin(s))*k) for u,v in p],fill=cc+(255,))
    out(over(rgb,im),cov(14.72-q,E),name)
def hands(a):
    name,c,lume,edge=a;E=14.25;C={'steel':(196,201,204),'black':(30,32,34),'gold':(212,174,96)}[c]
    def build(six,centre,only=False):
        im=Image.new('RGBA',(N,N),(0,0,0,0));k=N/(2*E)
        def put(ang,shape,x=0,y=0,fill=C,cap=None):
            nonlocal im
            l=Image.new('RGBA',(N,N),(0,0,0,0));d=ImageDraw.Draw(l);t=math.radians(ang);T=lambda u,v:(N/2+(x+v*math.sin(t)+u*math.cos(t))*k,N/2+(y-v*math.cos(t)+u*math.sin(t))*k)
            for cc,pts in shape:d.polygon([T(u,v) for u,v in pts],fill=cc+(255,))
            if cap:d.ellipse([N/2+(x-cap)*k,N/2+(y-cap)*k,N/2+(x+cap)*k,N/2+(y+cap)*k],fill=fill+(255,));d.ellipse([N/2+(x-.22)*k,N/2+(y-.22)*k,N/2+(x+.22)*k,N/2+(y+.22)*k],fill=(70,72,74,255))
            sh=Image.new('RGBA',(N,N),(0,0,0,0));sh.putalpha(l.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.4)));sh=sh.transform(sh.size,Image.AFFINE,(1,0,-8,0,1,-10));im=Image.alpha_composite(Image.alpha_composite(im,sh),l)
        bar=lambda w,a0,b,cc:(cc,[(-w,a0),(w,a0),(w,b),(0,b+w*.6),(-w,b)]);hi=tuple(min(255,v+38) for v in C)
        baton=lambda w,L:[bar(w,-1.6,L,C),(hi,[(0,-1.6),(w,-1.6),(w,L),(0,L)])]+([(edge,[(-w*.95,1.8),(w*.95,1.8),(w*.95,L-.2),(-w*.95,L-.2)])] if edge else [])+([bar(w*.52,2,L-.6,lume)] if lume else [])
        if not only:
            for ang,at in((270,0),(90,152))+(((180,200),) if six else ()):
                t=math.radians(ang);put(at,[bar(.16,-.8,3,C)],7.5*math.sin(t),-7.5*math.cos(t),cap=.45)
            put(304,baton(.62,8.6),cap=1.15);put(54,baton(.5,12.7),cap=1.0)
        if centre:put(0,[bar(.11,-3.6,13.4,C),(C,[(-.5,-3.6),(.5,-3.6),(.3,-1.8),(-.3,-1.8)])],cap=.8)
        return im
    L=[('',0,1,1)] if name.startswith('seconds') else [('',1,1,0),('-hm',1,0,0),('-vk64',0,1,0),('-vk64-hm',0,0,0)]
    for tail,six,ce,only in L:build(six,ce,only).resize((900,900),Image.LANCZOS).save(f'lay/{name}{tail}.webp',quality=92,method=5)
draw.M.update(skip=(36,62,104),sky=(132,184,214),red=(196,58,50),teal=(38,124,128),foam=(140,200,172))
J=[(case,('case-16','steel','pol','plain',K,18)),(case,('case-17','steel','pol','scale',K,20)),(case,('case-18','carbon','matte','carbon',W,20)),
(dial,('dial-41','silver','brushed',('black',)*3,1,K)),(dial,('dial-42','black','matte',('silver',)*3,1,W)),(dial,('dial-43','skip','matte',('sky',['red','teal','foam']),0,W)),(dial,('dial-44','black','matte',('black',)*2,0,W)),(dial,('dial-45','white','matte',('white',)*2,0,K)),
(hands,('hands-30','steel',LU,None)),(hands,('hands-31','black',LU,None)),(hands,('hands-32','steel',LU,(30,32,34))),
(hands,('seconds-63','steel',None,None)),(hands,('seconds-64','black',None,None)),(hands,('seconds-65','gold',None,None))]
def run(j):j[0](j[1])
if __name__=='__main__':
    with Pool(5) as p:p.map(run,J,chunksize=1)
