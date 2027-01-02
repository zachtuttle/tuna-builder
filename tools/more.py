"""Dials, rings and hands from shops added later, cut from the shops' own front-on photos into lay/.
Run from tools/:  ../.venv/bin/python more.py [nm]
Each round part is found by its edge: the circle whose rim changes colour most sharply all the way round."""
import sys,numpy as np
from PIL import Image
from multiprocessing import Pool
from scipy import ndimage as N,optimize as O
S=900
load=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(float)
def at(c,x,y):return np.dstack([N.map_coordinates(c[...,k],[y,x],order=1,mode='nearest') for k in range(3)])
def circle(c,x,y,r,free=.06):
    """Centre and two radii of the round edge near a first guess."""
    b=np.dstack([N.gaussian_filter(c[...,k],1.2) for k in range(3)]);t=np.linspace(0,2*np.pi,360,endpoint=False);s,k=np.sin(t),np.cos(t)
    def cost(p):
        X,Y,A,B=x+p[0],y+p[1],r+p[2],r+p[3];i=at(b,X+(A-3)*s,Y-(B-3)*k)[0];o=at(b,X+(A+3)*s,Y-(B+3)*k)[0];d=np.abs(i-o).sum(1)
        return -np.minimum(d,np.percentile(d,80)).mean()-np.percentile(d,15)+abs(p[2]-p[3])*.3
    best=(9,None);m=r*free
    G=sorted((cost((dx,dy,dr,dr)),dx,dy,dr) for dr in np.linspace(-m,m,25) for dx in np.linspace(-m/2,m/2,5) for dy in np.linspace(-m/2,m/2,5))[:4]
    for _,dx,dy,dr in G:
        q=O.minimize(cost,(dx,dy,dr,dr),method='Nelder-Mead',options=dict(initial_simplex=np.array([[dx,dy,dr,dr]]*5)+np.vstack([np.zeros(4),np.diag([3]*4)])))
        if best[1] is None or q.fun<best[0]:best=(q.fun,q.x)
    p=best[1];return x+p[0],y+p[1],r+p[2],r+p[3],-best[0]
g=(np.arange(S)+.5)/S*2-1;GX,GY=np.meshgrid(g,g);Q=np.hypot(GX,GY)
def save(rgb,a,n):Image.fromarray(np.dstack([rgb,a*255]).clip(0,255).astype('uint8')).save(f'lay/{n}.webp',quality=90,method=5)
def guess(c): # the biggest thing that is not background
    bg=np.median(np.r_[c[:20].reshape(-1,3),c[-20:].reshape(-1,3)],0);l,n=N.label(N.binary_fill_holes(np.abs(N.gaussian_filter(c,[2,2,0])-bg).max(2)>26));z=N.find_objects(l)[np.argmax(N.sum(l>0,l,range(1,n+1)))]
    return (z[1].start+z[1].stop)/2,(z[0].start+z[0].stop)/2,(z[1].stop-z[1].start)/2
def dial(a):
    n,f,under,*o=a;c=load(f);x,y,rx,ry,m=circle(c,*o[0],.008) if o else circle(c,*guess(c));e=.994;rgb=at(c,x+GX*rx*e-.5,y+GY*ry*e-.5);A=np.clip((1-Q)*S/2+.5,0,1)
    if under: # an open ring: show the movement it is sold for through the middle
        u=load(under);ux,uy,ur,_,_=circle(u,*guess_disc(u));v=at(u,ux+GX*ur-.5,uy+GY*ur-.5)
        d=rgb.min(2);r=np.arange(.5,.95,.002);ring=np.array([np.percentile(d[np.abs(Q-t)<.004],40) for t in r]);h=r[np.argmax(ring<170)]+.006
        w=np.clip((Q-h)*S/2+.5,0,1)[...,None];sh=1-.35*np.exp(-np.clip(h-Q,0,None)/.03)[...,None];rgb=rgb*w+v*sh*(1-w)
    save(rgb,A,n);return f'{n} {f}: centre {x:.0f},{y:.0f} radius {rx:.1f} x {ry:.1f}, edge {m:.0f}'
def guess_disc(c): # the movement with its setting stem: measure across the height, which the stem does not change
    d=N.binary_opening((255-c.min(2))>30,iterations=12);ys,xs=np.where(d);r=(ys.max()-ys.min())/2;return xs.min()+r,(ys.max()+ys.min())/2,r
NM=[(f'dial-{22+i}',f'nm/waffle-{i}.jpg',None,(508,502,401)) for i in range(12)]+[(f'dial-{34+i}',f'nm/sector-{k}.jpg',None) for i,k in enumerate((0,2,3))]+[(f'dial-{37+i}',f'nm/skel-{i}.jpg','nm/nh70-0.jpg') for i in range(3)]+[('dial-40','nm/skel-green-0.jpg','nm/nh70-0.jpg')]
def hand(a): # a three-hand set laid side by side: extra.py already knows how to set those
    import extra
    f='../'+a[1];extra.TH[f]=30;return extra.hand((f,a[0]))
HN=[(27+i,f'nm/hands-{i}.jpg') for i in range(3)]
if __name__=='__main__':
    J=dict(nm=NM);w=sys.argv[1:] or J
    with Pool(6) as p:print(*p.imap(dial,[j for k in w for j in J[k]]),sep='\n');print(*p.imap(hand,HN if 'nm' in w else []),sep='\n')
