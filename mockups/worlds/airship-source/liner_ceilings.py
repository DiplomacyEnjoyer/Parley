# Paints the pictures for the ceilings of liner_mood.py: a star chart in a dawn sky, a stained-glass skylight, a silk with ginkgo leaves, a painted oval. python liner_ceilings.py -> /tmp/bld/ceil_*.png
import numpy as np
from math import *
from PIL import Image,ImageDraw,ImageFilter
rng=np.random.default_rng(4)
def noise(w,h,o=6,seed=0,f0=3):
    r=np.random.default_rng(seed);a=np.zeros((h,w));k=1.
    for i in range(o):n=f0*2**i;a+=k*np.asarray(Image.fromarray(r.random((n*h//w+2,n+2)).astype(np.float32)).resize((w,h),Image.BICUBIC));k*=.55
    return (a-a.min())/(a.max()-a.min())
mix=lambda a,b,t:np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def clouds(w,h,seed):  # a painted dawn: blue overhead, cream and rose clouds
    y=np.linspace(0,1,h)[:,None]*np.ones((1,w));x=np.linspace(-1,1,w)[None]*np.ones((h,1));n=noise(w,h,7,seed);m=noise(w,h,6,seed+1,2);t=np.clip((n-.42)/.25,0,1);t=t*t*(3-2*t);c=mix((58,104,140),(112,158,176),m);cl=mix((214,150,122),(250,232,200),np.clip((m*.6+n*.7-.35)/.5,0,1));return mix(np.zeros(3),1,t*0)*0+c*(1-t[...,None])+cl*t[...,None]
G=(226,178,84);S=3300;W_,H_=S,int(S*19.4/16.4);u=S/16.4      # one ceiling, 16.4 m across and 19.4 m along the ship
def frame(d,x0,y0,x1,y1,c=G,w=(26,8,8),g=(0,46,70)):
    for a,b in zip(w,g):d.rectangle((x0+b,y0+b,x1-b,y1-b),outline=c,width=a)
# stars by right ascension (hours) and declination, rounded; enough to know the figures again
CON=dict(uma=[(11.06,61.8),(11.03,56.4),(11.9,53.7),(12.26,57),(12.9,56),(13.4,54.9),(13.8,49.3)],cas=[(.15,59.1),(.67,56.5),(.95,60.7),(1.43,60.2),(1.9,63.7)],umi=[(2.5,89.2),(17.5,86.6),(16.8,82),(15.7,77.8),(14.85,74.2),(15.3,71.8),(16.3,75.8),(15.7,77.8)],cyg=[(20.69,45.3),(20.37,40.3),(19.9,35),(19.5,28)],cyg2=[(19.75,45.1),(20.37,40.3),(20.77,34),(21.2,30.2)],leo=[(10.14,12),(10.12,16.8),(10.33,19.8),(11.2,20.5),(11.8,14.6),(11.2,15.4),(10.14,12)],lyr=[(18.6,38.8),(18.75,37.6),(18.98,32.7),(18.83,33.4),(18.75,37.6)],aql=[(19.77,10.6),(19.85,8.9),(19.92,6.4),(19.4,3.1),(19.09,13.9)],boo=[(14.26,19.2),(14.75,27),(15.25,33.3),(15,40.4),(14.5,38.3),(14.5,30.4),(14.26,19.2)],
 peg=[(23.08,15.2),(23.06,28),(.14,29),(.22,15.2),(23.08,15.2)],andr=[(.14,29),(.65,30.9),(1.16,35.6),(2.06,42.3)],per=[(3.4,49.9),(3.08,53.5),(3.1,40.9),(3.4,49.9),(3.96,40),(3.9,31.9)],aur=[(5.28,46),(5.99,44.9),(6,37.2),(5.44,28.6),(4.95,33.2),(5.28,46)],tau=[(4.6,16.5),(5.63,21.1)],tau2=[(4.6,16.5),(4.33,15.6),(4.48,19.2),(5.44,28.6)],gem=[(7.58,31.9),(6.73,25.1),(6.38,22.5)],gem2=[(7.76,28),(7.3,22),(6.63,16.4)],gem3=[(7.58,31.9),(7.76,28)],ori=[(5.92,7.4),(5.42,6.3),(5.53,-.3),(5.24,-8.2),(5.8,-9.7),(5.68,-1.9),(5.92,7.4)],ori2=[(5.53,-.3),(5.6,-1.2),(5.68,-1.9)],vir=[(13.42,-11.2),(12.7,-1.4),(12.93,3.4),(13.04,11)],oph=[(17.58,12.6),(16.96,9.4),(16.3,-3.7),(16.62,-10.6),(17.17,-15.7),(17.72,4.6),(17.58,12.6)],her=[(16.5,21.5),(16.69,31.6),(16.71,38.9),(17.25,36.8),(17.0,30.9),(16.69,31.6)],dra=[(17.94,51.5),(17.5,52.3),(17.53,55.2),(17.9,56.9),(19.2,67.7),(17.15,65.7),(16.4,61.5),(15.4,59),(14.07,64.4),(12.56,69.8),(11.5,69.3)],cmi=[(7.65,5.2),(7.45,8.3)],cma=[(6.75,-16.7),(6.38,-18)],ari=[(2.12,23.5),(1.9,20.8)],del_=[(20.62,14.6),(20.66,15.9),(20.77,16.1),(20.73,15.1),(20.62,14.6)])
def stars():
    a=clouds(W_,H_,21);im=Image.fromarray(a.clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im);cx,cy,R=W_/2,H_/2,6.6*u
    yy,xx=np.mgrid[0:H_,0:W_];q=np.hypot(xx-cx,yy-cy)/R;nb=noise(W_,H_,6,33);disc=mix((10,26,66),(22,58,104),np.clip(nb*1.2-.1,0,1));b=np.asarray(im).astype(float);k=np.clip((1-q)*200,0,1);im=Image.fromarray(mix(b,disc,k).clip(0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    P=lambda ra,de:(cx+R*.93*(90-de)/110*sin(ra*pi/12),cy-R*.93*(90-de)/110*cos(ra*pi/12));circ=lambda x,y,r,w,c=G:d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=w)
    for r,w in((R,34),(R*.965,8),(R*.93,8)):circ(cx,cy,r,w)
    for i in range(72):t=2*pi*i/72;r0=R*(.93 if i%6 else .905);d.line((cx+r0*sin(t),cy-r0*cos(t),cx+R*.965*sin(t),cy-R*.965*cos(t)),fill=G,width=8 if i%6 else 16)
    for de in(60,30,0):circ(cx,cy,R*.93*(90-de)/110,4,(150,128,84))
    for i in range(12):t=2*pi*i/12;d.line((cx+R*.10*sin(t),cy-R*.10*cos(t),cx+R*.93*sin(t),cy-R*.93*cos(t)),fill=(120,108,84),width=3)
    e=R*.93*23.4/110;r=R*.93*90/110;circ(cx,cy+e,r*.985,7,(214,150,90))
    def star(x,y,r,c=(255,238,190),n=8):d.polygon([(x+(r if i%2==0 else r*.36)*sin(pi*i/n),y-(r if i%2==0 else r*.36)*cos(pi*i/n)) for i in range(2*n)],fill=c)
    for i in range(1500):
        t,p=rng.uniform(0,2*pi),sqrt(rng.random())*R*.92;x,y=cx+p*cos(t),cy+p*sin(t);z=2+3.5*rng.random()**3;d.ellipse((x-z,y-z,x+z,y+z),fill=(226,214,180))
    for k_,L in CON.items():
        Q=[P(*p) for p in L];d.line(Q,fill=G,width=9,joint='curve');[star(x,y,26+8*(i%3==0)) for i,(x,y) in enumerate(Q)]
    star(cx,cy,R*.075,G,16)
    for sx in(-1,1):   # a sun and a moon with rays in the corners fore and aft
        for sy in(-1,1):
            x,y=cx+sx*5.9*u,cy+sy*7.55*u
            for i in range(32):t=2*pi*i/32;l_=(1.25 if i%2 else .95)*u;d.polygon([(x+.55*u*sin(t-.07),y+.55*u*cos(t-.07)),(x+l_*sin(t),y+l_*cos(t)),(x+.55*u*sin(t+.07),y+.55*u*cos(t+.07))],fill=G)
            d.ellipse((x-.52*u,y-.52*u,x+.52*u,y+.52*u),fill=(240,200,110) if sx*sy>0 else (222,226,224),outline=(150,104,40),width=9)
            if sx*sy<0:d.ellipse((x-.20*u,y-.50*u,x+.66*u,y+.42*u),fill=(38,74,112))
    frame(d,0,0,W_,H_,w=(60,12,12),g=(0,90,130));im.save('/tmp/bld/ceil_stars.png')
def glass():
    w,h=2000,4000;im=Image.new('RGB',(w,h),(236,214,150));d=ImageDraw.Draw(im);LD=(26,20,14);v=lambda c,k=.12:tuple(int(min(255,q*(1+rng.uniform(-k,k)))) for q in c)
    amber,opal,green,dk,rose,blue=(238,176,70),(246,232,190),(104,158,96),(38,104,78),(206,92,78),(84,148,164)
    B=190
    for i in range(20):  # opal ground in tall panes
        for j in range(40):x,y=i*w/20,j*h/40;d.rectangle((x,y,x+w/20,y+h/40),fill=v(opal,.07),outline=LD,width=4)
    c=(w/2,h/2)
    for ring,(r0,r1,n,cols) in enumerate(((0,190,1,(amber,)),(190,420,16,(amber,opal)),(420,640,16,(rose,amber)),(640,860,32,(green,dk)))):  # a rose in the middle
        for i in range(n):
            a0,a1=2*pi*i/n,2*pi*(i+1)/n;A=np.linspace(a0,a1,9)
            if ring==0:d.ellipse((c[0]-r1,c[1]-r1,c[0]+r1,c[1]+r1),fill=v(amber),outline=LD,width=10);continue
            bump=lambda a:r1+(70*sin(pi*(a-a0)/(a1-a0)) if ring<3 else 40*sin(pi*(a-a0)/(a1-a0)))
            pass
    for r0,r1,n,cols,bp in((640,860,32,(green,dk),45),(420,640,16,(rose,amber),75),(190,420,16,(amber,opal),60)):
        for i in range(n):
            a0,a1=2*pi*i/n,2*pi*(i+1)/n;A=np.linspace(a0,a1,11);Q=[(c[0]+(r1+bp*sin(pi*(a-a0)/(a1-a0)))*sin(a),c[1]-(r1+bp*sin(pi*(a-a0)/(a1-a0)))*cos(a)) for a in A]+[c];d.polygon(Q,fill=v(cols[i%2]),outline=LD);d.line(Q+Q[:1],fill=LD,width=9)
    d.ellipse((c[0]-190,c[1]-190,c[0]+190,c[1]+190),fill=v(amber),outline=LD,width=12)
    for sy in(-1,1):   # long stems with leaves and flowers toward both ends
        for sx in(-1,0,1):
            pts=[(c[0]+sx*(180+330*sin(t*pi*.5)+60*sin(t*7)),c[1]+sy*(880+t*(h/2-880-B-140))) for t in np.linspace(0,1,40)];d.line(pts,fill=LD,width=30);d.line(pts,fill=dk,width=16)
            for k in range(3,38,4):
                x,y=pts[k]
                for g in(-1,1):
                    a=sy*pi/2-pi/2*0+g*.95;l_=170;dx,dy=cos(a),sin(a);nx,ny=-dy,dx;Q=[(x+dx*l_*t+nx*46*sin(pi*t)*s_,y+dy*l_*t+ny*46*sin(pi*t)*s_) for s_,T in((1,np.linspace(0,1,9)),(-1,np.linspace(1,0,9))) for t in T];d.polygon(Q,fill=v(green if k%8 else dk,.2));d.line(Q+Q[:1],fill=LD,width=7)
            x,y=pts[-1]
            for i in range(9):a=2*pi*i/9;d.ellipse((x+95*cos(a)-70,y+95*sin(a)-70,x+95*cos(a)+70,y+95*sin(a)+70),fill=v(rose if sx else amber,.15),outline=LD,width=8)
            d.ellipse((x-55,y-55,x+55,y+55),fill=v(amber),outline=LD,width=8)
    n=26;m=52      # a border of blue and green
    for i in range(n):
        for y in(0,h-B):x=i*w/n;d.rectangle((x,y,x+w/n,y+B),fill=v(blue if i%2 else dk,.15),outline=LD,width=9)
    for j in range(m):
        for x in(0,w-B):y=j*h/m;d.rectangle((x,y,x+B,y+h/m),fill=v(blue if j%2 else dk,.15),outline=LD,width=9)
    d.rectangle((B,B,w-B,h-B),outline=LD,width=20);d.rectangle((0,0,w-1,h-1),outline=LD,width=26);im.save('/tmp/bld/ceil_glass.png')
def silk():
    w=h=1400;im=Image.fromarray(mix((86,112,82),(116,140,100),noise(w,h,5,8)).astype(np.uint8));d=ImageDraw.Draw(im)
    def leaf(x,y,a,s,c):
        Q=[(x,y)]+[(x+s*(1+.06*cos(9*t))*sin(a+t),y-s*(1+.06*cos(9*t))*cos(a+t)) for t in np.linspace(-.85,.85,25)]
        for ox in(-w,0,w):
            for oy in(-h,0,h):
                q=[(p+ox,r+oy) for p,r in Q];d.polygon(q,fill=c);[d.line((x+ox,y+oy,x+ox+s*.94*sin(a+t),y+oy-s*.94*cos(a+t)),fill=(120,92,40),width=2) for t in np.linspace(-.7,.7,9)];d.line((x+ox,y+oy,x+ox-s*.75*sin(a+.2),y+oy+s*.75*cos(a+.2)),fill=c,width=8)
    for i in range(5):
        for j in range(5):leaf((i+.5*(j%2)+.3)*w/5,(j+.5)*h/5,rng.uniform(-.7,.7)+(pi if (i+j)%2 else 0),rng.uniform(95,125),[(214,174,92),(196,156,78),(226,196,124)][(i+2*j)%3])
    im.save('/tmp/bld/ceil_silk.png')
def oval():
    w,h=1500,2600;a=clouds(w,h,55);Image.fromarray(a.clip(0,255).astype(np.uint8)).save('/tmp/bld/ceil_oval.png')
stars();glass();silk();oval()
