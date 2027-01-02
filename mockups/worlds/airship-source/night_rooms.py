# The court and the shower room as finished, closed rooms for the ocean liner airship: few triangles, one light picture each, worked out here and not with the ship.
#   python3 night_rooms.py court|shower|upper [SPP]   -> ../night_<room>.json (shape), ../night_<room>.jpg (light), ../night_tiles.png; night_men.py makes ../night_men.json; ../night_rooms.js draws them
# Local frame: the door's middle at the origin, x along the wall, y into the room, z up from the saloon floor. upper: the shower room again, narrower, for the old loft upstairs.
import bpy,sys,os,json,math,base64,numpy as np
from math import sin,cos,pi,radians as rad
from mathutils import Vector,geometry
ROOM=sys.argv[1];UP=ROOM=='upper';SPP=int(sys.argv[2]) if len(sys.argv)>2 else 96;HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/../';SZ=int(os.environ.get('SZ',1024))
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context.scene
V,F,COL,UV2,K,SM,GL,PART=[],[],[],[],[],[],[],[]   # corners; faces; per face: colour, tile corners, tile kind, smooth, glow, part
def lin(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in(1,3,5))
BRICK,SQUARE,WOOD,PLAIN=0,1,2,3
def add(vs,fs,col,uv=None,kind=PLAIN,smooth=False,glow=0.,gloss=.1,part='room',toward=None,away=None):
    b=len(V);V.extend(tuple(map(float,v)) for v in vs)
    for f in fs:
        f=list(f);f=[q for i,q in enumerate(f) if math.dist(vs[q],vs[f[i-1]])>1e-6]
        if len(f)<3:continue
        n=geometry.normal([Vector(vs[q]) for q in f]);c=sum((Vector(vs[q]) for q in f),Vector())/len(f)
        if toward is not None and n.dot(Vector(toward)-c)<0 or away is not None and n.dot(c-Vector(away))<0:f=f[::-1]
        F.append([b+q for q in f]);COL.append((*lin(col),gloss));UV2.append([uv[q] if uv else (0,0) for q in f]);K.append(kind);SM.append(smooth);GL.append(glow);PART.append(part)
def grid(P,col,uv=None,**k):  # rows of points
    n,m=len(P),len(P[0]);add([p for r in P for p in r],[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)],col,[q for r in uv for q in r] if uv else None,**k)
def run(P):  # length along a line of points
    s=[0.]
    for a,b in zip(P,P[1:]):s.append(s[-1]+math.dist(a,b))
    return s
def wall(P,z0,z1,col,kind=BRICK,rows=2,**k):  # a wall over a ground line
    s=run(P);Z=np.linspace(z0,z1,rows);grid([[(x,y,z) for x,y in P] for z in Z],col,[[(u,z) for u in s] for z in Z],kind=kind,**k)
def poly(outer,z,col,holes=(),kind=SQUARE,turn=0.,**k):  # a flat floor with holes
    pts=[Vector(p) for p in outer];ed=[(i,(i+1)%len(outer)) for i in range(len(outer))];hs=[]
    for h in holes:b=len(pts);pts+=[Vector(p) for p in h];ed+=[(b+i,b+(i+1)%len(h)) for i in range(len(h))]
    v,_,f,*_r=geometry.delaunay_2d_cdt(pts,ed,[],1,1e-5)
    def ins(p,Q):
        c=False
        for i in range(len(Q)):
            a,b=Q[i],Q[i-1]
            if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:c=not c
        return c
    f=[q for q in f if (lambda c:ins(c,outer) and not any(ins(c,h) for h in holes))(sum((v[i] for i in q),Vector((0,0)))/len(q))]
    ct,st=cos(turn),sin(turn);add([(p.x,p.y,z) for p in v],f,col,[(p.x*ct-p.y*st,p.x*st+p.y*ct) for p in v],kind=kind,toward=(0,0,1e5),**k)
def tube(P,r,col,n=5,closed=False,gloss=.9,**k):
    P=[Vector(p) for p in P];R=[];m=len(P);u=None
    for i,p in enumerate(P):
        t=((P[(i+1)%m]-P[i-1]) if closed else (P[min(i+1,m-1)]-P[max(i-1,0)])).normalized()
        if u is None:u=t.orthogonal().normalized()
        u=(u-t*u.dot(t)).normalized();w=t.cross(u);R.append([p+u*r*cos(2*pi*j/n)+w*r*sin(2*pi*j/n) for j in range(n)])
    vs=[v for q in R for v in q];add(vs,[(i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j) for i in range(m if closed else m-1) for j in range(n)],col,smooth=True,gloss=gloss,**k)
def box(x0,x1,y0,y1,z0,z1,col,skip='',gloss=.15,kind=PLAIN,**k):
    c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    for s,q in dict(l=((x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)),r=((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)),f=((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)),b=((x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)),d=((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)),u=((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1))).items():
        if s in skip:continue
        u_=[(p[0]+p[1],p[2]) if s in'lrfb' else (p[1],p[0]) for p in q] if kind==WOOD else [(p[0]+p[1],p[2]) if s in'lrfb' else (p[0],p[1]) for p in q];add(q,[(0,1,2,3)],col,u_,kind=kind,away=c,gloss=gloss,**k)
def lathe(o,prof,col,n=12,gloss=.6,**k):  # prof: (radius, height), bottom to top
    grid([[(o[0]+r*cos(2*pi*j/n),o[1]+r*sin(2*pi*j/n),o[2]+h) for j in range(n+1)] for r,h in prof],col,smooth=True,gloss=gloss,**k)
LAMPS=[]
def lamp(p,e,c=(1,.62,.30),r=.05):l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('l',l);o.location=p;C.collection.objects.link(o);LAMPS.append(o)
def hanging(x,y,z,top,e,R=.34):  # an iron shade with one bulb
    tube([(x,y,top),(x,y,z+.2)],.012,'#7d6234',4,toward=None);grid([[(x+r*cos(t),y+r*sin(t),z+h) for t in np.linspace(0,2*pi,17)] for r,h in((R,0),(.10,.17),(.03,.22))],'#2a2a28',smooth=True,gloss=.5)
    grid([[(x+r*cos(t),y+r*sin(t),z+h) for t in np.linspace(0,2*pi,17)] for r,h in((R,0),(.10,.17),(.0,.17))],'#d8d2c0',smooth=True,glow=.5);lathe((x,y,z),[(0,-.07),(.045,-.05),(.055,0),(.03,.08)],'#ffd79a',8,glow=9.);lamp((x,y,z-.10),e,(1,.74,.44),.06)
def lantern(x,y,z,d,e):  # a miner's safety lamp on a hook; d: direction into the room
    tube([(x-d[0]*.12,y-d[1]*.12,z+.34),(x,y,z+.36),(x,y,z+.27)],.010,'#8a6a34',3);lathe((x,y,z),[(0,0),(.06,0),(.06,.06),(.045,.07)],'#8a6a34',8);lathe((x,y,z+.07),[(.022,0),(.026,.05),(.006,.13)],'#ffb45a',6,glow=12.);lathe((x,y,z+.19),[(.05,0),(.055,.015),(.02,.09)],'#8a6a34',8)
    for i in range(4):a=pi/2*i+.5;tube([(x+.045*cos(a),y+.045*sin(a),z+.06),(x+.045*cos(a),y+.045*sin(a),z+.20)],.005,'#8a6a34',3)
    lamp((x+d[0]*.10,y+d[1]*.10,z+.14),e,(1,.58,.26),.05)
DW,DH=.55,2.10;MAH,BR='#5b2f18','#a07a3c'
def door():  # the leaf, a part of its own: hinge at x=.55, it swings in and lies flat on the wall
    Z,R,n=1.56,.20,16;T=[2*pi*i/n for i in range(n)];ri=[(R*cos(t),Z+R*sin(t)) for t in T];ou=[(max(-DW,min(DW,2.2*cos(t))),max(0,min(DH,Z+2.2*sin(t)))) for t in T]
    for y,s in((.0,-1),(.05,1)):
        v=[(x,y,z) for x,z in ri+ou+[(-DW,0),(DW,0),(DW,DH),(-DW,DH)]];f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        for c in range(4):q=v[2*n+c];near=sorted(range(n),key=lambda i:math.dist(v[n+i],q))[:2];f.append((n+near[0],n+near[1],2*n+c))
        add(v,f,MAH,[(p[2],p[0]) for p in v],kind=WOOD,part='door',toward=(0,s*50,1),gloss=.35);box(-.40,.40,*((-.012,0) if s<0 else (.05,.062)),.18,1.10,'#6e3c20',skip='fd' if s>0 else 'bd',kind=WOOD,part='door',gloss=.35)
        grid([[(r*cos(t),y+s*d,Z+r*sin(t)) for t in T+[2*pi]] for r,d in((R+.045,0),(R+.03,.02),(R-.005,.0))],BR,smooth=True,part='door',gloss=.9,toward=(0,s*50,Z))
    grid([[(R*cos(t),y,Z+R*sin(t)) for t in T+[2*pi]] for y in(0,.05)],BR,smooth=True,part='door',gloss=.9,toward=(0,.025,Z));tube([(-.47,.055,1.0),(-.47,.10,1.0),(-.40,.10,1.0)],.012,BR,4,part='door')
    box(-.60,.50,.085,.115,1.20,1.25,BR,part='bolt',gloss=.9)   # shoots into the jamb when somebody locks
def jambs(y0,y1,h=DH):  # the opening's frame
    for s in(-1,1):box(min(s*DW,s*(DW+.09)),max(s*DW,s*(DW+.09)),y0,y1,0,h+.09,MAH,skip='d',kind=WOOD,gloss=.35)
    box(-DW,DW,y0,y1,h,h+.09,MAH,kind=WOOD,gloss=.35)
SPOT={}
if ROOM=='court':
    S=1.08;R=3.98;cy=1.82;r0=1.84;dr=(R-r0)/4;dh=.46;YC=.98;BONE,DARK,TREAD='#a8986f','#2e1c12','#5a3420';gy,gr=2.45,.95;H=3.02;TOP=3.48
    xw=lambda y:(R*R-(cy-y)**2)**.5
    A=[-math.asin(cy/R)+ (pi+2*math.asin(cy/R))*i/40 for i in range(41)];W=[(R*cos(a),cy+R*sin(a)) for a in A];W[0]=(W[0][0],0);W[-1]=(W[-1][0],0);eye=(0,cy,1)
    wall(W,-S,H,BONE,smooth=True,toward=eye);Q=[1,.8,.55,.28,0]
    wall(W,H,H+.06,'#3a2a1c',smooth=True,toward=eye);grid([[(R*1.01*q*cos(a),max(-.02,cy+R*1.01*q*sin(a)),H+(TOP-H)*(1-q*q)) for a in np.linspace(0,2*pi,41)] for q in Q],'#3a2a1c',smooth=True,toward=(0,cy,-3))
    x0=xw(0)
    for a,b,z0,z1 in((-x0,-DW-.05,-S,TOP),(DW+.05,x0,-S,TOP),(-DW-.05,DW+.05,DH+.05,TOP)):add([(a,0,z0),(b,0,z0),(b,0,z1),(a,0,z1)],[(0,1,2,3)],BONE,[(a,z0),(b,z0),(b,z1),(a,z1)],kind=BRICK,toward=eye)
    # the floor: a strip along the door wall and the half round; the stair stands on it
    t0=lambda r:-math.asin((cy-YC)/r);arc=lambda r,z,n=24:[(r*cos(t0(r)+(pi-2*t0(r))*i/n),cy+r*sin(t0(r)+(pi-2*t0(r))*i/n),z) for i in range(n+1)]
    fl=[(-x0,0),(x0,0)]+[(xw(y),y) for y in(.33,.66,YC)]+[p[:2] for p in arc(r0,0)]+[(-xw(y),y) for y in(YC,.66,.33)];gc=[(gr*cos(2*pi*i/24),gy+gr*sin(2*pi*i/24)) for i in range(24)]
    st=[(-.62,0),(.62,0),(.62,1.43),(-.62,1.43)];poly(fl,-S,'#4a4238',[gc,[(x,max(y,.001)) for x,y in st]],gloss=.5)
    for i,(ya,yb) in enumerate(((0,.62),(.62,.89),(.89,1.16),(1.16,1.43))):box(-.62,.62,ya,yb,-S,-.27*i,DARK,skip='df'+('' if 1 else ''),kind=WOOD,gloss=.3);tube([(-.62,yb,-.27*i),(.62,yb,-.27*i)],.014,BR,4)
    for s in(-1,1):tube([(s*.58,.60,.0),(s*.58,.60,.92),(s*.58,1.45,.92-.82),(s*.58,1.45,-S)],.020,BR,5)
    # the tiers
    for i in range(4):
        r,z=r0+dr*i,-S+dh*(i+1);a,b,c=arc(r,z-dh),arc(r,z),arc(r+dr,z);s=run([p[:2] for p in a]);grid([a,b],DARK,[[(u,z-dh) for u in s],[(u,z) for u in s]],kind=WOOD,smooth=True,toward=(0,cy,z-.2),gloss=.3);grid([b,c],TREAD,[[(u,0) for u in s],[(u,dr) for u in s]],kind=WOOD,toward=(0,0,99),gloss=.35);tube(b,.022,'#7a4a2a',4,gloss=.4)
        for e in(0,-1):p,q=b[e],c[e];add([(p[0],YC,-S),(q[0],YC,-S),(q[0],YC,z),(p[0],YC,z)],[(0,1,2,3)],DARK,[(p[0],-S),(q[0],-S),(q[0],z),(p[0],z)],kind=WOOD,toward=(0,-5,0))
    # the glowing pit
    pit=[(x,y) for x,y in gc+gc[:1]];grid([[(x,y,z) for x,y in pit] for z in(-S,-S-.47)],'#1c130e',smooth=True,toward=(0,gy,-S-.2));add([(x,y,-S-.47) for x,y in gc],[tuple(range(24))],'#ff4a0c',toward=(0,gy,9),glow=1.5)
    for x in np.linspace(-gr+.07,gr-.07,13):w=(gr*gr-x*x)**.5;box(x-.032,x+.032,gy-w,gy+w,-S-.05,-S+.004,'#1a1614',skip='dfb',gloss=.6)
    tube([(x,y,-S+.008) for x,y in gc],.028,'#2a2420',4,closed=True,gloss=.7)
    def rod(P,r,col='#3a2c22',n=8):tube([(x,y,z) for x,y,z in P],r,col,n,part='crank',gloss=.9)
    rod([(-.93,0,0),(.93,0,0)],.040)   # the shaft runs across, its four cranks at right angles to each other; origin: the shaft's middle
    for i,x in enumerate((-.63,-.21,.21,.63)):
        a=pi/2*i;c,s=cos(a),sin(a)
        for q in(-.075,.075):add([(x+q,-.05*s-.05*c,.05*c-.05*s),(x+q,.05*s-.05*c,-.05*c-.05*s),(x+q,.05*s+.19*c,-.05*c+.19*s),(x+q,-.05*s+.19*c,.05*c+.19*s)],[(0,1,2,3)],'#4a3a2c',part='crank',toward=(x+q*9,0,0),gloss=.8);add([(x+q,-.05*s-.05*c,.05*c-.05*s),(x+q,.05*s-.05*c,-.05*c-.05*s),(x+q,.05*s+.19*c,-.05*c+.19*s),(x+q,-.05*s+.19*c,.05*c+.19*s)],[(0,1,2,3)],'#4a3a2c',part='crank',toward=(x-q*9,0,0),gloss=.8)
        rod([(x-.075,.155*c,.155*s),(x+.075,.155*c,.155*s)],.05,'#6a5238')
    for s in(-1,1):  # two exhaust pipes rise from beside the grate, turn at the wall and run into the ceiling
        for d in(0,.24):tube([(s*(2.95+d),.16,-S),(s*(2.95+d),.16,2.3),(s*(2.90+d),.20,2.62),(s*(2.80+d),.42,2.95),(s*(2.72+d*.9),.75,3.3)],.085,'#7c4526',8,gloss=.9)
        for z in(-.55,.75,1.95):box(min(s*2.82,s*3.32),max(s*2.82,s*3.32),.0,.20,z,z+.05,'#2a2420',skip='f',gloss=.5)
    for x,z,r in((-.02,2.50,.15),(-.36,2.46,.10),(.32,2.46,.10)):  # gauges over the door
        T9=np.linspace(0,2*pi,15)[:-1];grid([[(x+q*cos(t),y,z+q*sin(t)) for t in np.r_[T9,0]] for q,y in((r*1.12,0),(r*1.12,.06),(r*.95,.065))],BR,smooth=True,gloss=.9,toward=(x,3,z));add([(x+r*.97*cos(t),.055,z+r*.97*sin(t)) for t in T9],[tuple(range(14))],'#e6dcc0',toward=(x,9,z));a=1.1+x*3;add([(x-.012,.060,z),(x+.012,.060,z),(x+r*.8*cos(a),.060,z+r*.8*sin(a))],[(0,1,2)],'#1c1410',toward=(x,9,z))
    tube([((R-.06)*cos(a),cy+(R-.06)*sin(a),1.34) for a in A[2:-2]],.032,'#8a4f2a',4)
    for i in range(6):a=rad(3+34.8*i);lantern((R-.17)*cos(a),cy+(R-.17)*sin(a),1.86,(-cos(a),-sin(a)),9)
    hanging(0,gy-.1,2.35,TOP,42);lamp((0,gy,-S-.05),75,(1,.28,.06),.8);lamp((-2.1,.75,1.9),7,(1,.66,.36),.1);jambs(-.10,.03)
    MEN=[]
    for i,T in enumerate(((52,128),(14,76,110,166),(36,62,98,146),(6,48,86,122,172))):
        for j,t in enumerate(T):a=rad(t);r=r0+dr*i+.24;MEN.append(dict(k=('bench','suit')[(i+j)%2]+('' if i<2 else '_far'),at=[r*cos(a),cy+r*sin(a),-S+dh*(i+1)-.46],turn=a+pi/2))
    SPOT=dict(cy=cy,map=dict(at=[-2.05,.03,.12],w=1.55),clock=dict(at=[-2.05,.05,1.22],w=.50),sign=dict(at=[2.22,.04,1.0],w=.95),lamp=[-.78,.06,2.0],spots=[[-.62,2.05],[.62,2.05],[-.1,1.75],[-1.25,2.5],[1.25,2.5],[-.55,3.2],[.55,3.2],[-1.5,1.0],[1.5,1.0],[-2.4,.55],[2.4,.55]],low=-S)
else:
    rx,ry=(3.8,2.09) if UP else (4.0,2.9);cy=ry+.02;H,TOP=2.86,3.46;GREEN='#3f8474';n=48;el=lambda q,t,z=0:(rx*q*cos(t),cy+ry*q*sin(t),z);ho=lambda d,t,z=0:((rx-d)*cos(t),cy+(ry-d)*sin(t),z)
    g=math.acos(.64/rx);A=[-g+(pi+2*g)*i/n for i in range(n+1)];W=[el(1,a)[:2] for a in A];eye=(0,cy,1.5)
    wall(W,0,H,GREEN,smooth=True,toward=eye,gloss=.55);D=[W[-1],(0,cy-ry),W[0]];wall(D,DH+.05,H,GREEN,smooth=True,toward=eye,gloss=.55)
    T=np.linspace(0,2*pi,45);grid([[el(q*1.01,t,H-.01+(TOP-H)*(1-q*q)) for t in T] for q in(1,.86,.66,.4,.15,0)],GREEN,[[(el(q,t)[0],el(q,t)[1]) for t in T] for q in(1,.86,.66,.4,.15,0)],kind=SQUARE,smooth=True,toward=(0,cy,-3),gloss=.45)
    poly([el(1,t)[:2] for t in T[:-1]],0,'#31403f',[[(.34*cos(t),cy+.34*sin(t)) for t in np.linspace(0,2*pi,17)[:-1]]],gloss=.8);add([(.34*cos(t),cy+.34*sin(t),-.012) for t in np.linspace(0,2*pi,17)[:-1]],[tuple(range(16))],'#0a0b0b',toward=(0,cy,9))
    for r in(.34,.24,.14):tube([(r*cos(t),cy+r*sin(t),.004) for t in np.linspace(0,2*pi,17)[:-1]],.012,BR,3,closed=True)
    tube([ho(.05,t,H) for t in T[:-1]],.045,BR,4,closed=True);RP=.86;tube([ho(RP,t,2.46) for t in np.linspace(0,2*pi,37)[:-1]],.034,'#8f4a28',5,closed=True)
    for t in(rad(0),rad(60),rad(120),rad(180),rad(-90)):tube([ho(RP,t,2.46),ho(RP,t,H+.28)],.012,BR,3)
    MEN=[]
    # eight men, evenly along the ring, none before the door, the map and the sign
    TT=np.linspace(-.62,pi+.62,400);s=run([ho(RP,t)[:2] for t in TT])
    for i in range(8):
        t=TT[int(np.searchsorted(s,s[-1]*(i/7)*.9999))];x,y,_=ho(RP,t);lathe((x,y,2.20),[(.15,0),(.13,.03),(.025,.10),(.02,.26)],BR,8);add([(x+.15*cos(a),y+.15*sin(a),2.20) for a in np.linspace(0,2*pi,9)[:-1]],[tuple(range(8))],'#4a3a1c',toward=(x,y,0));tube([(x+.44*cos(a),y+.44*sin(a),.008) for a in np.linspace(0,2*pi,15)[:-1]],.018,BR,3,closed=True)
        MEN.append(dict(k='shower',at=[x,y,0],turn=math.atan2(-(0-x)*1.,(cy-y))))
    hanging(0,cy,2.42,TOP,85,.36);lamp((-1.75,cy-ry+1.0,2.3),7,(1,.70,.42),.12);lamp((1.75,cy-ry+1.0,2.3),6,(1,.70,.42),.12)
    for t in(rad(45),rad(135),rad(0),rad(180)):lamp(ho(.35,t,2.6),3.5,(.45,.85,.80),.2)
    jambs(-.10,.10);tx=lambda x:(x,cy-ry*(1-(x/rx)**2)**.5);nr=lambda x:math.atan2(-x/rx**2,(1-(x/rx)**2)**.5/ry);mx,sx=(-1.66,2.20) if UP else (-1.72,2.30)
    SPOT=dict(map=dict(at=[mx+.03,tx(mx)[1]+.09,1.42],w=1.25,turn=-nr(mx)),sign=dict(at=[sx-.03,tx(sx)[1]+.08,2.12],w=.95,turn=-nr(sx)),clock=dict(at=[mx+.03,tx(mx)[1]+.10,2.34],w=.50,turn=-nr(mx)),lamp=[-.80,.12,2.0],cy=cy,ring=[rx-RP,ry-RP],spots=[[x*.62,cy+y] for x,y in((-1,.1),(1,-.1),(0,-.8),(0,.8),(-2.2,-.3),(2.2,-.3),(-2.2,.6),(2.2,.6),(-1,-1.2),(1,-1.2))],low=0,heads=[m['at'][:2] for m in MEN])
door()
# ---------------------------------------------------------------- one object, one light picture
me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);me.update();me.polygons.foreach_set('use_smooth',SM)
ca=me.color_attributes.new('col','FLOAT_COLOR','CORNER');ga=me.attributes.new('glow','FLOAT','CORNER');li=0
for p in me.polygons:
    for l in p.loop_indices:k=.85 if K[p.index]!=PLAIN else 1;ca.data[l].color=(*[c*k for c in COL[p.index][:3]],1);ga.data[l].value=GL[p.index]
O=bpy.data.objects.new('m',me);C.collection.objects.link(O);bpy.context.view_layer.objects.active=O;O.select_set(True)
me.uv_layers.new(name='L');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(60),island_margin=.0,area_weight=.2);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0025,margin_method='FRACTION',rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
m=bpy.data.materials.new('m');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=0
a=N.new('ShaderNodeVertexColor');a.layer_name='col';L.new(a.outputs[0],b.inputs['Base Color']);L.new(a.outputs[0],b.inputs['Emission Color']);g_=N.new('ShaderNodeAttribute');g_.attribute_name='glow';L.new(g_.outputs['Fac'],b.inputs['Emission Strength']);im=bpy.data.images.new('L',SZ,SZ,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';t=N.new('ShaderNodeTexImage');t.image=im;N.active=t;me.materials.append(m)
# the men throw their shadow and take light away, so rough ones sit in the room while the light is worked out
for q in MEN:
    x,y,z=q['at'];bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=(x,y,z+(.95 if q['k']!='shower' else 1.0)),scale=(.22,.20,.42 if q['k']!='shower' else .8));o=bpy.context.object;o.data.materials.append(bpy.data.materials.get('man') or bpy.data.materials.new('man'))
C.render.engine='CYCLES';C.cycles.samples=SPP;C.cycles.max_bounces=6;C.cycles.diffuse_bounces=5;C.cycles.sample_clamp_indirect=3;C.render.bake.use_pass_color=False;C.cycles.device='CPU';C.cycles.use_denoising=False
bpy.ops.object.select_all(action='DESELECT');O.select_set(True);bpy.context.view_layer.objects.active=O;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4)
a=np.empty(SZ*SZ*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(SZ,SZ,4)[::-1,:,:3]
from PIL import Image,ImageFilter
e=np.sqrt(np.clip(a/8,0,1));J=Image.fromarray((e*255+.5).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.7));J.save(OUT+'night_%s.jpg'%ROOM,quality=90)
# ---------------------------------------------------------------- pack: page axes (x, height, -y)
me=O.data;me.calc_loop_triangles();cn=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3);uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers['L'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);parts={}
for t in me.loop_triangles:
    p=me.polygons[t.polygon_index];D_=parts.setdefault(PART[p.index],dict(v={},r=[],i=[]))
    for l in t.loops:
        v=me.vertices[me.loops[l].vertex_index].co;k=UV2[p.index][l-p.loop_start];c=COL[p.index]
        row=(round(v.x,4),round(v.z,4),round(-v.y,4),*[round(float(q)*127) for q in(cn[l][0],cn[l][2],-cn[l][1])],round(float(uv[l][0])*65535),round((1-float(uv[l][1]))*65535),round(k[0],3),round(k[1],3),*[round(min(1,q)**.5*255) for q in c[:3]],round(c[3]*255),K[p.index],round(GL[p.index]*20))
        j=D_['v'].get(row)
        if j is None:j=D_['v'][row]=len(D_['r']);D_['r'].append(row)
        D_['i'].append(j)
b64=lambda a:base64.b64encode(a.tobytes()).decode();out=dict(spot=SPOT,men=MEN,parts={})
for n_,D_ in parts.items():
    r=np.array(D_['r'],np.float64);out['parts'][n_]=dict(n=len(r),t=len(D_['i'])//3,p=b64(r[:,:3].astype(np.float32)),nr=b64(np.c_[r[:,3:6],np.zeros(len(r))].astype(np.int8)),uv=b64(r[:,6:8].astype(np.uint16)),q=b64(r[:,8:10].astype(np.float32)),c=b64(r[:,10:14].astype(np.uint8)),k=b64(np.c_[r[:,14:16],np.zeros((len(r),2))].astype(np.uint8)),i=b64(np.array(D_['i'],np.uint16)));print(n_,len(r),'corners',len(D_['i'])//3,'triangles')
json.dump(out,open(OUT+'night_%s.json'%ROOM,'w'),separators=(',',':'));print('LIGHT mean',a.mean(),'p99',np.percentile(a,99),'size',os.path.getsize(OUT+'night_%s.json'%ROOM),os.path.getsize(OUT+'night_%s.jpg'%ROOM))
# the tiles: red: long bricks in bond, green: small squares, blue: wood grain; one picture for both rooms, 1 m wide
if not os.path.exists(OUT+'night_tiles.png') or os.environ.get('TILES'):
    N_=512;g=np.random.default_rng(3);R_=np.full((N_,N_,3),225.,np.float32)
    for j in range(8):
        for i in range(-1,5):x=i*128+(64 if j%2 else 0);v=g.uniform(-16,14);R_[j*64:j*64+64,max(0,x):max(0,x+128),0]=228+v;R_[j*64:j*64+64,max(0,min(N_,x)):max(0,min(N_,x+4)),0]=95
        R_[j*64:j*64+4,:,0]=95
    for j in range(8):
        for i in range(8):R_[j*64:j*64+64,i*64:i*64+64,1]=222+g.uniform(-26,26);R_[j*64:j*64+4,i*64:i*64+64,1]=100;R_[j*64:j*64+64,i*64:i*64+4,1]=100
    w=np.cumsum(g.normal(0,1,(N_,)));w-=np.linspace(w[0],w[-1],N_);y=np.arange(N_)[:,None];x=np.arange(N_)[None];R_[...,2]=205+14*np.sin(2*pi*(y*9/N_)+1.6*np.sin(2*pi*x/N_)+w[:,None]*.25)+8*np.sin(2*pi*y*31/N_+np.sin(2*pi*x*2/N_));R_[::128,:,2]=110;R_[1::128,:,2]=130
    Image.fromarray(np.clip(R_,0,255).astype(np.uint8)).save(OUT+'night_tiles.png',optimize=True)
