# Four wallpapers for the ocean liner airship, each in the manner of about 1900 and each clearly different from the next. Every picture repeats without a seam.
#   python3 wallpapers.py   ->  /tmp/bld/paper_<name>.png      (the fifth, the leaves, is silk() in liner_ceilings.py)
import math,random
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFilter
N=1400;S=2;random.seed(4)
class Sheet:
    def __init__(s,bg):s.im=Image.new('RGB',(N*S,N*S),bg);s.d=ImageDraw.Draw(s.im)
    def each(s,P):
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                q=[((x+ox)*S,(y+oy)*S) for x,y in P]
                if max(x for x,y in q)>0 and min(x for x,y in q)<N*S and max(y for x,y in q)>0 and min(y for x,y in q)<N*S:yield q
    def poly(s,P,c,o=None,w=2):
        for q in s.each(P):s.d.polygon(q,fill=c);o and s.d.line(q+q[:1],fill=o,width=w*S,joint='curve')
    def line(s,P,c,w):
        for q in s.each(P):s.d.line(q,fill=c,width=int(w*S),joint='curve')
    def disc(s,x,y,r,c,ry=None,o=None,w=2):s.poly([(x+r*cos(t),y+(ry or r)*sin(t)) for t in [2*pi*i/36 for i in range(36)]],c,o,w)
    def save(s,n):s.im.resize((N,N),Image.LANCZOS).save('/tmp/bld/paper_%s.png'%n)
def leaf(x,y,a,l,w):  # a pointed leaf from x,y in the direction a (0 is up)
    dx,dy=sin(a),-cos(a);return [(x+dx*l*t+k*-dy*w*sin(pi*t)**.9,y+dy*l*t+k*dx*w*sin(pi*t)**.9) for k,T in((1,[i/12 for i in range(13)]),(-1,[1-i/12 for i in range(13)])) for t in T]
def peacock():   # feathers like scales, teal and gold
    s=Sheet((18,62,70));s.each=lambda P:iter([[(x*S,y*S) for x,y in P]]);w=N/5;h=N/8
    for j in range(10,-4,-1):   # from the foot up: each row hangs over the one below it
        for i in range(-1,7):
            x=(i+.5*(j%2))*w;y=j*h
            R=w*.56;s.poly([(x+R*sin(a),y+R*1.05*-cos(a)*-1) for a in [-pi/2+pi*k/24 for k in range(25)]]+[(x+R,y-h*.9),(x-R,y-h*.9)],(24,82,86),(196,156,78),3)
            for k in range(-7,8):a=k*.2;s.line([(x+R*.34*sin(a),y+R*.34*cos(a)),(x+R*.93*sin(a),y+R*.97*cos(a))],(58,126,112),3)
            s.disc(x,y+R*.38,R*.36,(196,156,78),R*.42);s.disc(x,y+R*.40,R*.29,(34,110,104),R*.34);s.disc(x,y+R*.44,R*.19,(22,44,92),R*.22);s.disc(x,y+R*.32,R*.07,(226,196,124),R*.06)
    s.save('peacock')
def damask():   # large mirrored ornament, crimson on deep crimson
    a,b,g=(112,20,28),(150,38,42),(176,62,56);s=Sheet(a)
    def orn(cx,cy,k):
        for m in(-1,1):
            s.line([(cx+m*k*(250*sin(t*pi)**.8),cy-k*420+k*840*t) for t in [i/40 for i in range(41)]],b,16*k)
            for t,l in((.12,150),(.26,190),(.42,170),(.60,190),(.76,160)):
                x=cx+m*k*250*sin(t*pi)**.8;y=cy-k*420+k*840*t;s.poly(leaf(x,y,m*.7,l*k,46*k),b);s.poly(leaf(x,y,-m*.9,l*.7*k,34*k),g)
            for i in range(5):s.poly(leaf(cx,cy+k*170,m*i*.34,(330-i*38)*k,44*k),b if i%2 else g)
            s.line([(cx+m*k*(60+70*(1-u)*cos(6*u)),cy+k*(250+80*(1-u)*sin(6*u))) for u in [i/30 for i in range(31)]],g,12*k)
        s.disc(cx,cy+k*190,34*k,g);s.poly(leaf(cx,cy-k*240,0,230*k,60*k),g);s.poly(leaf(cx,cy+k*300,pi,170*k,44*k),b)
    for i in range(2):
        for j in range(2):orn((i*.5+.25)*N,(j*.5+.25*(1+(i%2)*1))*N,.78)
    s.save('damask')
def willow():   # branches with narrow leaves on cream
    s=Sheet((232,222,194));random.seed(8);f=lambda x0,u:x0+46*sin(2*pi*u)+22*sin(4*pi*u+1)
    for r,(c1,c2,c3) in enumerate((((186,196,158),(198,206,170),(176,168,128)),((70,104,70),(104,134,82),(110,84,52)))):
        for i in range(5):
            x0=(i+.5*(1-r))*N/5;s.line([(f(x0,u),u*N) for u in [k/60 for k in range(61)]],c3,7)
            for k in range(26):
                u=k/26;x=f(x0,u);m=1 if k%2 else -1;s.poly(leaf(x,u*N,pi-m*random.uniform(.5,1.0),random.uniform(120,165),random.uniform(13,18)),c1 if k%3 else c2)
    s.save('willow')
def stars():   # small gold stars and compass points on night blue
    s=Sheet((20,34,66));n=6
    def star(x,y,r,k,c):s.poly([(x+(r if i%2==0 else r*.34)*sin(pi*i/k),y-(r if i%2==0 else r*.34)*cos(pi*i/k)) for i in range(2*k)],c)
    for i in range(n):
        for j in range(n):
            x,y=(i+.5*(j%2)+.25)*N/n,(j+.5)*N/n;star(x,y,62 if (i+j)%2 else 46,8 if (i+j)%2 else 5,(206,168,90));(i+j)%2 and s.disc(x,y,84,None) if 0 else None
            for k in range(12):a=2*pi*k/12;s.disc(x+86*cos(a),y+86*sin(a),4,(150,126,78)) if (i+j)%2 else None
            s.disc(x+N/n/2,y,7,(150,126,78))
    s.save('stars')
if __name__=='__main__':
    for f in(peacock,damask,willow,stars):f()
