# Cuts Crystaltimes' single seconds hands out of its photos (ct/) into lay/seconds-44..62.webp.
# Backgrounds are plain, so each hand is found by color, starting from a pivot and tip read off the photo.
import numpy as np
from PIL import Image
from scipy import ndimage as N
from single import S,E
from multiprocessing import Pool
# file, style, color, pivot, tip (on a 495-pixel-wide copy), pivot to tip in mm
q=lambda f,nm,L,*h:[(f,nm,c,p,t,L) for c,p,t in h]
H=q('mm300','MM300',9,('Black',(127,257),(257,51)),('Blue',(180,280),(312,75)),('Silver',(239,310),(374,104)),('Orange',(292,333),(427,130)))+\
 q('lightning','Lightning',13,('Black',(401,206),(267,106)),('Blue',(361,243),(230,135)),('Yellow',(310,262),(187,147)),('Red',(266,285),(138,179)),('Orange',(219,313),(92,205)),('Silver',(167,348),(43,238)))+\
 q('trident','Trident',12.9,('Red',(364,265),(161,103)),('Blue',(296,292),(104,125)),('Orange',(225,320),(39,146)))+\
 q('arrow','Arrow',12.9,('Orange',(270,397),(30,238)),('Blue',(328,324),(92,162)),('Red',(380,244),(143,89)))+\
 q('merc-orange','Mercedes',12.9,('Orange',(160,286),(387,180)))+q('merc-blue','Mercedes',12.9,('Blue',(185,282),(376,188)))+q('merc-red','Mercedes',12.9,('Red',(187,290),(379,179)))
R=40
gx,gy=np.meshgrid((np.arange(7*R)+.5)/R-3.5,(np.arange(24*R)+.5)/R-9)
def cut(j):
    n,(f,nm,col,p,t,L)=j;c=np.asarray(Image.open(f'ct/{f}.jpg').convert('RGB')).astype(float);k=max(c.shape[:2])/495;p,t=np.array(p)*k,np.array(t)*k
    for it in range(3): # straighten, mask, then move the pivot to the middle of the hub and the tip to the last pixel
        v=t-p;u=v/np.hypot(*v);s=np.hypot(*v)/L;X=p[0]+s*(gy*u[0]-gx*u[1]);Y=p[1]+s*(gy*u[1]+gx*u[0]);im=np.dstack([N.map_coordinates(c[...,i],[Y,X],order=1,mode='nearest') for i in range(3)])
        hi,lo=im.max(2),im.min(2)
        if f=='lightning':d={'Silver':(hi-125)/35,'Black':(95-hi)/50}.get(col,(hi-lo-70)/50)
        else:d={'Silver':(222-hi)/25,'Black':(150-hi)/60}.get(col,(hi-lo-(45 if nm=='Mercedes' else 22))/(45 if nm=='Mercedes' else 25))
        m=np.clip(d,0,1)*(np.abs(gx)<(1.9 if nm=='Trident' else 1.25))*(gy>-6.5)*(gy<L+.6)
        l,_=N.label(N.binary_dilation(m>.4,iterations=3));z=N.sum(m>.4,l,range(1,l.max()+1));m=m*(l==1+np.argmax(z))
        sol=N.binary_closing(np.pad(m>.5,12),iterations=5)[12:-12,12:-12];fill=N.binary_fill_holes(sol);holes=fill&~(m>.5)
        m=np.maximum(m,N.gaussian_filter(holes.astype(float),.5)*(holes|(m>.5)))
        dt=N.distance_transform_edt(fill)*(np.abs(gx)<.6)*(np.abs(gy)<1);y,x=np.unravel_index(dt.argmax(),dt.shape);w=(dt>dt.max()-1.5);hy,hx=gy[w].mean(),gx[w].mean()
        ys,xs=np.where(m>.5);e=ys>=ys.max()-4;ty,tx=gy[ys.max(),0],gx[0,xs[e]].mean()
        to=lambda a,b:p+s*np.array([a*u[0]-b*u[1],a*u[1]+b*u[0]])
        if it<2:p,t=to(hy,hx),to(ty,tx)
    i=N.distance_transform_edt(~((m>.95)&N.binary_erosion(m>.6,iterations=2)|holes),return_distances=False,return_indices=True);im=im[i[0],i[1]] # edge pixels take the color just inside them
    g=(np.arange(S)+.5)/S*2*E-E;X,Y=np.meshgrid(g,g);a=np.radians(200);ux,uy=np.sin(a),-np.cos(a);al=X*ux+Y*uy;ac=-(X*uy-Y*ux);at=[(al+9)*R-.5,(ac+3.5)*R-.5]
    A=N.map_coordinates(N.gaussian_filter(m,.7),at,order=1,mode='constant');rgb=np.dstack([N.map_coordinates(im[...,i],at,order=1,mode='nearest') for i in range(3)])
    sh=N.shift(N.gaussian_filter(A,3),(5,4),order=1)*.35*(1-A);oa=A+sh
    Image.fromarray(np.dstack([rgb*(A/np.maximum(oa,1e-6))[...,None],oa*255]).clip(0,255).astype('uint8')).save(f'lay/seconds-{n:02d}.webp',quality=92,method=4);return f'{n} {nm} {col} {s:.1f}'
JOBS=[(44+i,h) for i,h in enumerate(H)]
if __name__=='__main__':
    with Pool(4) as p:print(*p.imap(cut,JOBS),sep=' | ')
