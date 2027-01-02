# Draws the single seconds hands sold on their own, into lay/seconds-NN.webp, at the same angle and scale as the hand sets.
# Shapes follow the listings' names and descriptions (no shop photo was available), so they are approximate.
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
S,E,K=900,14.25,3
RED,ORANGE,BLUE,YELLOW,SILVER,BLACK,GOLD,LUME=(205,32,38),(240,98,20),(28,92,190),(246,200,28),(196,200,203),(28,30,32),(206,166,88),(236,240,222)
# number: shape, body colour, tip colour (None: same as the body)
HANDS={1:('Lightning',RED,None),2:('Lightning',ORANGE,None),3:('Lightning',BLUE,None),4:('Arrow',RED,None),5:('Arrow',ORANGE,None),6:('Arrow',BLUE,None),
 7:('Mercedes',RED,None),8:('Mercedes',ORANGE,None),9:('Mercedes',BLUE,None),10:('Mercedes',SILVER,RED),
 11:('Trident',RED,None),12:('Trident',ORANGE,None),13:('Trident',BLUE,None),14:('Trident',YELLOW,None),15:('Trident',SILVER,RED),16:('Trident',BLACK,RED),
 17:('Lightning',YELLOW,None),18:('Lightning',BLACK,None),19:('Lightning',SILVER,None),
 20:('MM',ORANGE,None),21:('MM',BLUE,None),22:('MM',BLACK,None),23:('MM',SILVER,None),24:('MM',GOLD,None)}
def draw(n):
    shape,body,tip=HANDS[n];tip=tip or body;im=Image.new('RGBA',(S*K,S*K),(0,0,0,0));d=ImageDraw.Draw(im);a=np.radians(200);u=np.array([np.sin(a),-np.cos(a)]);v=np.array([-u[1],u[0]])
    P=lambda L:[tuple((u*y+v*x+E)*S*K/(2*E)) for x,y in L]
    poly=lambda L,c:d.polygon(P(L),fill=(*c,255))
    def dot(y,r,c):
        x0,y0=(u*y+E)*S*K/(2*E);r=r*S*K/(2*E);d.ellipse([x0-r,y0-r,x0+r,y0+r],fill=(*c,255))
    bar=lambda y0,y1,c,w0=.17,w1=.13:poly([(-w0,y0),(w0,y0),(w1,y1),(-w1,y1)],c)
    bar(-3.6,0,body,.3,.2)
    if shape=='Lightning':poly([(-.2,0),(.2,0),(.2,3.4),(.75,3.4),(.1,6.6),(.62,6.6),(0,12.6),(-.28,7.4),(-.8,7.4),(-.2,4.2),(-.72,4.2)],body)
    if shape=='Arrow':bar(0,10.2,body);poly([(-.95,9.4),(0,12.6),(.95,9.4)],tip);poly([(-.45,9.8),(0,11.5),(.45,9.8)],LUME)
    if shape=='Mercedes':bar(0,7.2,body);bar(7.2,12.6,tip,.14,.07);dot(7.2,.85,tip);dot(7.2,.55,LUME)
    if shape=='Trident':bar(0,9.2,body);poly([(-.85,9.2),(.85,9.2),(.85,10.1),(0,12.6),(-.85,10.1)],tip);poly([(-.45,9.6),(.45,9.6),(.45,10.2),(0,11.5),(-.45,10.2)],LUME)
    if shape=='MM':bar(0,8,body);bar(8,12.6,body,.14,.07);poly([(-.6,7),(.6,7),(.6,9),(0,10),(-.6,9)],body);poly([(-.32,7.4),(.32,7.4),(.32,8.9),(0,9.4),(-.32,8.9)],LUME)
    dot(0,.95,body);dot(0,.28,tuple(int(c*.45) for c in body))
    c=np.asarray(im.resize((S,S),Image.LANCZOS)).astype(float);al=c[...,3]/255;sh=N.shift(N.gaussian_filter(al,3),(5,4),order=1)*.35*(1-al);oa=al+sh
    Image.fromarray(np.dstack([c[...,:3]*(al/np.maximum(oa,1e-6))[...,None],oa*255]).clip(0,255).astype('uint8')).save(f'lay/seconds-{n:02d}.webp',quality=90,method=5)
if __name__=='__main__':
    for n in HANDS:draw(n)
