# An airship as Leonardo da Vinci might have drawn it, for the Machiavelli game over Italy. Cheap test pictures; not a finished model.
# LIFT=linen|screws VIEW=outside,table,lounge,bath,cart [SPP=24] [SIZE=1280] python leonardo.py view      Setup as for ship.py. Same places and sizes as ship.py; metres, +Y the bow, +X starboard, z=0 the main deck.
#   linen   a sewn linen hull full of hot air carries the ship; the one fire also heats the bath; two aerial screws push, bat wings steer
#   screws  no hull: three great aerial screws on a timber frame lift the ship
import os,sys
FORM=os.environ.get('FORM','now');INV=os.environ.get('INV')  # INV=1 adds the inventions of inventions.py; FORM says how the screws sit on the hull
HERE=os.path.dirname(os.path.abspath(__file__));LIFT=os.environ.get('LIFT','linen');os.environ['TAKE']='leo_'+LIFT;os.environ.setdefault('VIEW','outside,table,lounge,bath,cart')
_g0=open(os.path.join(HERE,'grand.py')).read();__file__=os.path.join(HERE,'grand.py');exec(compile(_g0[:_g0.index('OUT=[]')],'grand.py','exec'));CAMS={};SUN=(-.62,.34,.46)
LIVE=VIEWS[0]=='bake';NAME='leonardo';INNER={'hall','lounge','bath','cart'};PROPS=[];MOVE={}  # VIEW=bake: finished light for the playable world (bake.py, then pack.py leonardo)
if LIVE:ps_=lambda z:None
if LIVE and 'FORM' not in os.environ:FORM,INV='row','1'  # what the game has
def moving(n,M,f):k=len(OBJ);f(M);MOVE[n]=(M,OBJ[k:])  # a door or bridge: built shut, moved by the page round the place M
[mat(n,(.5,.35,.2),.6) for n in('walnut','oakm','pale','cartw')];textured('walnut','#7d5231','t_oak.jpg',2.2,.55);textured('oakm','#bd8a55','t_oak.jpg',2.4,.6);textured('cartw','#bd8a55','t_oak.jpg',2.4,.6);textured('pale','#dcb988','t_oak.jpg',2.6,.6);mat('rope',(.62,.48,.29),.9);mat('blue15',(.05,.10,.26),.85);mat('red15',(.42,.07,.05),.85);mat('ember',(.9,.3,.05),.8)
MATS['ember'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.35,.06,1);MATS['ember'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=6
two_sided('linen',(.76,.66,.48),(1,.72,.40),.13);two_sided('linen2',(.66,.54,.37),(1,.66,.34),.10)
S1=lambda a,b,n:[a+(b-a)*i/(n-1) for i in range(n)]
smooth=lambda t:max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
wd=lambda y:6.5*sqrt_(1-(y/7.6)**2) if y>0 else 6.5-2.4*smooth(-y/26)   # half width of the deck
YS=[7.6*sin(t) for t in S1(pi/2,0,15)]+S1(-1.,-24.,24)
# ================================================================ parts out of his notebooks
def screw(M,R,H,turns=1.35,n=54):  # the aerial screw, Manuscript B, folio 83 verso: starched linen wound round a mast, its edge bound with cord
    V=[];F=[];m=5;E=[]
    for i in range(n+1):
        t=i/n;a=2*pi*turns*t;r=R*(1-.42*t)
        for j in range(m+1):q=j/m;V.append((q*r*cos(a),q*r*sin(a),.25*H+H*.72*t-.05*R*q*q))
        E.append(M@Vector(V[-1]))
    for i in range(n):
        for j in range(m):k=i*(m+1)+j;F.append((k,k+1,k+m+2,k+m+1))
    put(reg(new('screw',V,F),'linen'),M);tube(E,.05,'rope',5);tube([M@Vector((0,0,-.25*H)),M@Vector((0,0,1.12*H))],.13,'walnut',8)
    for i in range(0,n+1,4):tube([M@(Vector(V[i*(m+1)+q])+Vector((0,0,.03))) for q in(0,m)],.035,'oakm',4)
    for i in range(0,n+1,6):tube([M@Vector((0,0,.02*H if i<n/2 else 1.08*H)),M@Vector(V[i*(m+1)+m])],.014,'rope',3)
    put(ring3(.9,.05,'walnut'),M)
def ring3(r,w,m,z=0,n=33):return tube([(r*cos(a),r*sin(a),z) for a in np.linspace(0,2*pi,n)],w,m,5)
WEB=(8,6)
def batwing(M,s,k=1,post=True):  # the jointed wing, Codex Atlanticus folio 846 verso: cane fingers, linen between them, worked by cords; k=-1 mirrors it
    z=lambda x,y:s*(.16*sin(pi*min(1,x*.86))-.03*max(0,-y)*2);W_=(.40,.10);tips=[(1.02,.02),(.98,-.24),(.80,-.42),(.56,-.50),(.30,-.48)];pt=lambda x,y:M@Vector((k*x*s,y*s,z(x,y)));L=lambda a,b,u:(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
    def patch(f,nu,nv):
        V=[f(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];reg(new('web',V,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]),'linen')
    for a,b in zip(tips,tips[1:]):
        def f(u,v,a=a,b=b):e=L(a,b,u);c=.17*4*u*(1-u);e=L(e,W_,c);p=L(W_,e,v);return pt(*p)-Vector((0,0,.05*s*sin(pi*u)*v*.5))
        patch(f,*WEB)
    root=(0,-.40)
    def f(u,v):top=L((0,0),W_,u);e=L(root,tips[-1],u);e=L(e,top,.12*4*u*(1-u));return pt(*L(top,e,v))
    patch(f,8,6);tube([pt(*L((0,0),W_,u)) for u in S1(0,1,6)],.012*s,'walnut',6)
    for t in tips:tube([pt(*L(W_,t,u)) for u in S1(0,1,8)],.0065*s,'oakm',5)
    tube([pt(0,0),pt(*root)],.009*s,'walnut',5);L_(Matrix.Translation(pt(*W_)),[(0,-.02*s),(.022*s,-.012*s),(.022*s,.012*s),(0,.02*s)],'gilt',12)
    if post:
        q=M@Vector((0,-.1*s,.34*s));tube([M@Vector((0,-.1*s,0)),q],.009*s,'walnut',6)
        for t in tips:tube([q,pt(*L(W_,t,.62))],.0022*s,'rope',3)
        tube([q,pt(*W_)],.0026*s,'rope',3)
def cogs(M,r,h=.12,m='oakm',n=28):  # a wooden wheel with pegs for teeth, as in his gear studies
    put(ring3(r,.055,m),M);put(ring3(r*.42,.035,m),M);[tube([M@Vector((q*r*cos(a),q*r*sin(a),0)) for q in(-1,1)],.04,m,5) for a in(0,pi/3,2*pi/3)];[tube([M@Vector((r*cos(a),r*sin(a),0)),M@Vector((r*cos(a),r*sin(a),h))],.028,'walnut',5) for a in np.linspace(0,2*pi,n+1)[:-1]]
def cage(M,r,h,m='walnut'):  # a lantern pinion
    [L_(M@Tr(0,0,z),[(0,0),(r,0),(r,.04),(0,.04)],m,16) for z in(0,h)];[tube([M@Vector((r*.8*cos(a),r*.8*sin(a),0)),M@Vector((r*.8*cos(a),r*.8*sin(a),h))],.022,'oakm',5) for a in np.linspace(0,2*pi,11)[:-1]]
def gang(a,b,w=1.1):  # a plank bridge with rope rails
    a,b=Vector(a),Vector(b);d=(b-a).normalized();s=Vector((-d.y,d.x,0))*w/2;n=int((b-a).length/.24);[B_(Matrix.Translation(a.lerp(b,(i+.5)/n))@Rz(math.degrees(math.atan2(d.y,d.x))),-.105,.105,-w/2,w/2,-.05,0,'oakm',bev=0) for i in range(n)]
    for q in(-1,1):
        e=s*q;tube([a+e-Vector((0,0,.09)),b+e-Vector((0,0,.09))],.05,'walnut',5);k=max(2,round((b-a).length/1.1)+1);P_=[a.lerp(b,t)+e for t in S1(0,1,k)];[tube([p-Vector((0,0,.05)),p+Vector((0,0,1.05))],.03,'walnut',5) for p in P_]
        for h in(1.0,.55):tube([p+Vector((0,0,h-.0)) if j%2==0 else p+Vector((0,0,h-.07)) for p_,p1 in zip(P_,P_[1:]) for j,p in((0,p_),(1,(p_+p1)/2))]+[P_[-1]+Vector((0,0,h))],.022,'rope',4)
def lantern(x,y,z,top,e=18):
    tube([(x,y,z+.3),(x,y,top)],.012,'rope',4);globe(x,y,z,.10);[tube([(x+.15*cos(a),y+.15*sin(a),z-.16),(x+.15*cos(a),y+.15*sin(a),z+.16),(x,y,z+.32)],.010,'walnut',4) for a in np.linspace(0,2*pi,7)[:-1]];L_(Tr(x,y,z-.19),[(0,0),(.17,0),(.17,.03),(0,.03)],'walnut',12);light((x,y,z),e,(1,.70,.38),.12)
def xchair(M,m='red15'):  # the folding chair of the time
    for d in(-.24,-.08,.08,.24):[put(tube([(s*.29,d,0),(0,d,.27),(-s*.27,d,.50),(-s*.30,d,.78)],.02,'walnut',4),M) for s in(-1,1)]
    B_(M,-.27,.27,-.26,.26,.44,.48,m,bev=.0);B_(M,-.29,.29,-.30,-.265,.70,.92,m,bev=0);[tube([M@Vector((s*.30,-.29,.78)),M@Vector((s*.30,.27,.78))],.026,'walnut',5) for s in(-1,1)];[tube([M@Vector((s*.29,-.28,.76)),M@Vector((s*.29,-.28,.94))],.02,'walnut',4) for s in(-1,1)]
def rope_(a,b,r=.035,sag=0):a,b=Vector(a),Vector(b);tube([a.lerp(b,t)-Vector((0,0,sag*4*t*(1-t))) for t in S1(0,1,7 if sag else 2)],r,'rope',4)
def bal(pts,z=0):balus(pts,z,'oakm','walnut',.36,1.0)
# ================================================================ the boat
part('hall')
WL,WR=(0.,-11.8),1.2
out=[(-wd(y),y) for y in YS[1:][::-1]]+[(0,7.6)]+[(wd(y),y) for y in YS[1:]]
ya,yb=-9.9,-13.7;rd=out[::-1];slab([(wd(ya),ya)]+[p for p in rd if p[1]>ya]+[(-wd(ya),ya)],-.12,0,'pale',0);slab([(-wd(yb),yb)]+[p for p in rd if p[1]<yb and p[0]<0]+[p for p in rd if p[1]<yb and p[0]>0]+[(wd(yb),yb)],-.12,0,'pale',0)
rim=[]  # the piece with the hole: its outer edge follows the hole point by point
for i in range(60):
    c,s_=cos(2*pi*(i+.5)/60),sin(2*pi*(i+.5)/60);t=min([(ya-WL[1])/s_ if s_>0 else (yb-WL[1])/s_]+[5.45/abs(c)]);rim.append((t*c,WL[1]+t*s_))
slab(rim,-.12,0,'pale',0,hole=[(WR*cos(2*pi*(i+.5)/60),WL[1]+WR*sin(2*pi*(i+.5)/60)) for i in range(60)])
part('boat')
dp=lambda y:2.3*(1-abs((y+8.)/17.2)**3) if abs(y+8)<17.2 else 0
ns=13;V=[];sec=S1(-1,1,2*ns+1);bp=lambda y,s:Vector((wd(y)*math.copysign(abs(sin(s*pi/2))**.85,s),y,-.10-max(.05,dp(y))*cos(s*pi/2)**.9))
for y in YS:V+=[bp(y,s) for s in sec]
F=[];k=len(sec)
for i in range(len(YS)-1):
    for j in range(k-1):
        q=(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j);c=sum((V[t] for t in q),Vector())/4
        if math.hypot(c.x,c.y-WL[1])>WR+.25:F.append(q)
reg(new('boat',V,F),'oakm')
for s in S1(-1,1,11):tube([bp(y,s)*1.0+Vector((0,0,-.02)) for y in YS if math.hypot(bp(y,s).x,y-WL[1])>WR+.1],.022,'walnut',4)
for y in S1(5.5,-23.5,14):
    if abs(y-WL[1])>WR+.3:tube([bp(y,s)+Vector((0,0,-.03)) for s in sec],.055,'walnut',4)
tube([(x*1.01,y,-.03) for x,y in out],.10,'walnut',6);tube([(x*1.0,y,-.32) for x,y in out],.05,'gilt',5)
L_(Tr(*WL,0),[(WR+.12,.48),(WR-.02,.48),(WR-.02,-2.5),(WR+.10,-2.5),(WR+.12,.0)],'walnut',44)
part('hall')
# rails: open where the bridges leave
BK=Vector((10.4,8.6,0));CT=Vector((-11.2,-11.8,0));BY=-32.4;BR_=5.6
ed=[(x*.975,y*.985) for x,y in out];gap=lambda x,y:(x>0 and math.hypot(x-5.0,y-4.4)<.9) or(x<0 and abs(y-CT.y)<.85);run=[]
for i in range(len(ed)-1):
    for t in S1(0,1,6)[:-1]:
        p=(ed[i][0]+(ed[i+1][0]-ed[i][0])*t,ed[i][1]+(ed[i+1][1]-ed[i][1])*t)
        if gap(*p):
            if len(run)>2:bal(run[::3]+[run[-1]])
            run=[]
        else:run.append(p)
bal(run[::3]+[run[-1]]);w_=wd(-24)*.97;bal([(-w_,-23.6),(-.75,-23.6)]);bal([(.75,-23.6),(w_,-23.6)])
# ================================================================ the hall over the war table: bent boughs, leaves and gold cord, as he painted the Sala delle Asse
def vault(y0,cy,prof,m='linen',e0=0,apse=True):  # posts, crossing boughs and the linen over them; prof: (share of the way out, height)
    st=[(-wd(y),y) for y in S1(y0,cy,4)]+[(wd(cy)*-cos(t),cy+(7.6-cy)*sin(t)) for t in S1(0,pi,13)[1:-1]]+[(wd(y),y) for y in S1(cy,y0,4)] if apse else None
    return st
ST=[(-wd(y),y) for y in S1(-6.4,-.2,4)]+[(-6.5*cos(t),7.6*sin(t)) for t in S1(0,pi,12)[1:-1]]+[(wd(y),y) for y in S1(-.2,-6.4,4)]
PR=spl([(.985,0.),(1.0,1.6),(1.0,3.0),(.95,4.8),(.72,6.0),(.38,6.7),(.0,6.95)],4);SP=lambda p,q,h:Vector((p[0]*q,p[1]*q if p[1]>0 else p[1],h))
atz=lambda h:float(np.interp(h,[z for _,z in PR],[q for q,_ in PR]))
for i,p in enumerate(ST):
    tube([SP(p,q,h) for q,h in PR],lambda t:.085-.045*t,'walnut',7)
    for d in(-1,1):  # boughs that cross over to the neighbours
        if 0<=i+d<len(ST):
            a,b=ST[i],ST[i+d];c=ST[i+2*d] if 0<=i+2*d<len(ST) else b;mx=lambda p,q,t:(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t);tube([SP(a,atz(2.5),2.5),SP(mx(a,b,.35),atz(3.6),3.55),SP(b,atz(4.7),4.7),SP(mx(b,c,.5),atz(5.5),5.45),SP(c,atz(6.1),6.05)],.032,'oakm',5)
    for h,s_ in((3.5,.5),(4.75,.55),(5.6,.5)):
        if p[0]<0 and p[1]<1.6 and h<5:continue  # nothing in one's face on the stair
        q=SP(p,atz(h)*.97,h-.1);leafy(q.x,q.y,q.z,5,s_,.12,-.1,i*3+int(h),'leaf' if i%2 else 'leaf3')
    if i<len(ST)-1:  # one gold cord, knotted between the boughs
        b=ST[i+1];N=26;tube([SP((p[0]+(b[0]-p[0])*(t+.13*sin(4*pi*t)),p[1]+(b[1]-p[1])*(t+.13*sin(4*pi*t))),atz(4.05+.34*cos(4*pi*t))*.975,4.05+.34*cos(4*pi*t)) for t in S1(0,1,N)],.024,'gilt',4)
ST2=[];[ST2.extend([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in(0,.25,.5,.75)]) for a,b in zip(ST,ST[1:])];ST2.append(ST[-1]);pr=[(q*1.015,h+.10) for q,h in PR if h>3.1];V=[SP(p,q,h-(.0 if j else .22*sin(pi*(i%4)/4)*-1)) for j,(q,h) in enumerate(pr) for i,p in enumerate(ST2)];k=len(ST2);reg(new('tent',V,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(len(pr)-1) for i in range(k-1)]),'linen')
# floor inlay, table and seats
chequer(-6.3,6.3,-6.2,7.,.94,'pale','oakm',lambda x,y:abs(x)<wd(y)-.35 and y<6.9 and x*x+y*y>3.75**2,z=.004,turn=45);slab(ring_o(3.7),.002,.012,'walnut',0);slab(ring_o(3.55),.004,.018,'red15',0);slab(ring_o(3.2),.006,.022,'blue15',0);[tube([(r*cos(a),r*sin(a),.022) for a in np.linspace(0,2*pi,73)],.018,'gilt',4) for r in(3.3,3.55)]
def table15():
    slab(sq(BW/2+.42,BD/2+.42,12,72),.77,.885,'walnut',.025,2,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.03,BD/2+.03,30,40),.77,.85,'walnut',0);slab(sq(BW/2+.03,BD/2+.03,30,72),.88,.891,'gilt',0,hole=sq(BW/2-.004,BD/2-.004,30,72));ps_(.88);board([(-BW/2,-BD/2,.880),(BW/2,-BD/2,.880),(BW/2,BD/2,.880),(-BW/2,BD/2,.880)])
    for s in(-1,1):
        B_(Tr(s*1.25,0,0),-.10,.10,-1.35,1.35,0,.12,'walnut',bev=.02);B_(Tr(s*1.25,0,0),-.10,.10,-1.25,1.25,.66,.78,'walnut',bev=.02);[L_(Tr(s*1.25,t,.12),[(.10,0),(.13,.08),(.06,.16),(.12,.32),(.06,.48),(.11,.54)],'oakm',12) for t in(-1.05,0,1.05)]
    tube([(-1.25,0,.35),(1.25,0,.35)],.06,'walnut',6)
    for x,y,a in((-1.0,-2.40,0),(1.0,-2.40,0),(-2.55,.35,-90),(2.55,-.55,90),(2.55,.75,90),(-.85,2.40,180),(.85,2.40,180)):xchair(At(x,y,0,a),'red15' if (x>0)==(y>0) else 'blue15')
table15()
[lantern(x,y,3.0,6.6,22) for x,y in((-2.2,-.6),(2.2,-.6),(0,2.6))[:2 if INV else 3]];light((0,-1,4.8),60,(1,.78,.5),1.);light((0,0,3.3),95,(1,.84,.62),.5)
# the balcony, its stair and the great map
B_(I4,-6.15,6.15,-6.5,-4.1,2.96,3.1,'walnut',bev=0);bal([(-4.6,-4.12),(6.1,-4.12)],3.1);[column(x,-4.3,0,2.96,'oakm',.10) for x in(-4.5,-2.4,2.4,5.6)]
for i in range(17):y=1.3-5.4*i/17;z=3.1*(i+1)/17;B_(I4,-5.95,-4.65,y-.33,y,z-.05,z,'oakm',bev=0)  # 30 degrees, 1.3 m wide
tube([(-4.63,1.3,.9),(-4.63,-4.1,4.0)],.04,'walnut',5);tube([(-4.63,1.35,.0),(-4.63,-4.1,2.95)],.07,'walnut',5);tube([(-5.97,1.35,.0),(-5.97,-4.1,2.95)],.07,'walnut',5);[tube([(-4.63,1.3-5.4*t,3.1*t),(-4.63,1.3-5.4*t,3.1*t+.95)],.018,'oakm',4) for t in S1(0,1,14)]
bh=2.2;bw=bh*BW/BD;board([(-bw/2,-6.35,3.45),(bw/2,-6.35,3.45),(bw/2,-6.35,3.45+bh),(-bw/2,-6.35,3.45+bh)],'board');[tube([(-bw/2-.2,-6.33,z),(bw/2+.2,-6.33,z)],.05,'gilt',7) for z in(3.42,3.48+bh)]
part('lounge')
# ================================================================ the lounge: open arches, benches round the hole in the floor
_v=spl([(.985,0),(1.0,1.5),(.95,2.7),(.70,3.6),(.36,4.1),(0,4.25)],3);_v=[(-q,h) for q,h in _v]+[(q,h) for q,h in _v[::-1][1:]];VS=lambda y:[Vector((q*wd(y),y,h)) for q,h in _v]
LY=S1(-6.6,-17.2,6)
for y in LY:tube(VS(y),.065,'walnut',6)
for a,b in zip(LY,LY[1:]):
    for s in(-1,1):  # an arch between posts
        tube([(s*wd(a+(b-a)*t)*.99,a+(b-a)*t,2.1+.62*sin(pi*t)**.7) for t in S1(0,1,9)],.045,'oakm',5)
V=[];n0=len(VS(-7));ii=[i for i,p in enumerate(VS(-7)) if p.z>2.72]
for y in S1(-6.5,-17.4,21):V+=[VS(y)[i]+Vector((0,0,.07-.10*abs(sin(pi*(y+6.6)/2.12)))) for i in ii]
k=len(ii);reg(new('awning',V,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(20) for i in range(k-1)]),'linen')
for c in(-90,90):
    a0,a1=rad(c-50),rad(c+50);[put(o,Tr(*WL,0)) for o in(arc(2.55,3.25,a0,a1,0,.34,'walnut',.02,cap=True),arc(2.52,3.20,a0,a1,.34,.48,'red15',.05,cap=True,seg=3),arc(3.22,3.32,a0,a1,.34,1.02,'oakm',.02,cap=True))]
    for i,q in enumerate((-38,-14,14,38)):p=P(3.08,rad(c+q));put(pillow(.21,.08,('blue15','canvas','rust','canvas')[i]),Tr(p[0],WL[1]+p[1],.70)@Rz(-(c+q))@Rx(12))
tube([(1.27*cos(a),WL[1]+1.27*sin(a),.86) for a in np.linspace(0,2*pi,49)],.04,'walnut',6);[tube([(1.27*cos(a),WL[1]+1.27*sin(a),.46),(1.27*cos(a),WL[1]+1.27*sin(a),.86)],.018,'oakm',4) for a in np.linspace(0,2*pi,25)[:-1]]
for q in np.arange(-1.05,1.1,.30):e=sqrt_(1.4-q*q);tube([(q,WL[1]-e,-.3),(q,WL[1]+e,-.3)],.012,'rope',3);tube([(-e,WL[1]+q,-.3),(e,WL[1]+q,-.3)],.012,'rope',3)
if not INV:batwing(Tr(-.9,-9.0,2.9)@Rz(25),1.0,1,False);batwing(Tr(-.9,-9.0,2.9)@Rz(25),1.0,-1,False);rope_((-.9,-9.0,2.9),(-.9,-9.0,4.1),.008)  # a model hangs from the ceiling
[lantern(x,y,2.35,3.7,16) for x,y in((-2.9,-8.6),(2.9,-8.6),(-2.7,-15.4),(2.7,-15.4))]
M=At(3.9,-15.6,0,60);[tube([M@Vector((x,y,0)),M@Vector((0,0,1.0))],.03,'walnut',5) for x,y in((-.3,-.3),(.3,-.3),(0,.35))];B_(M@Tr(0,0,1.05)@Rx(28),-.42,.42,-.30,.30,-.02,.02,'walnut',bev=0);[B_(M@Tr(x,0,1.09)@Rx(28),-.19,.19,-.26,.26,-.02,.0,'paper',bev=0) for x in(-.2,.2)]
part('deck')
# ================================================================ the working deck: fire, capstan and wheels
FY=-21.2
L_(Tr(0,FY,0),spl([(1.05,0),(1.10,.35),(1.02,.9),(.80,1.5),(.52,2.0),(.36,2.5),(.34,3.3)],3),'copper',30);[put(ring3(r,.05,'gilt',z),Tr(0,FY,0)) for r,z in((1.10,.32),(1.0,1.0),(.5,2.05))];slab([(1.5*cos(a),FY+1.5*sin(a)) for a in np.linspace(0,2*pi,41)[:-1]],0,.06,'terra',0)
put(L_(I4,[(.30,.0),(.36,.0),(.36,.08),(.30,.08)],'iron',20),Tr(0,FY+1.03,.62)@Rx(-90));put(L_(I4,[(0,.03),(.30,.03)],'ember',20),Tr(0,FY+1.03,.62)@Rx(-90));light((0,FY+1.5,.7),30,(1,.4,.12),.15)
def capstan(x,y):
    L_(Tr(x,y,0),[(.5,0),(.5,.08),(.22,.14),(.18,.8),(.30,.86),(.30,1.1),(0,1.12)],'walnut',18);[tube([(x-.95*cos(a),y-.95*sin(a),.98),(x+.95*cos(a),y+.95*sin(a),.98)],.035,'oakm',5) for a in(.3,.3+pi/2)]
for s in(-1,1):
    capstan(s*3.1,-19.0);cogs(Tr(s*3.1,-22.6,1.5)@Ry(90)@Rz(5),.80,.14*1);cage(Tr(s*2.85,-22.6,.42),.24,.5);tube([(s*2.85,-22.6,0),(s*2.85,-22.6,1.0)],.05,'walnut',6);tube([(s*2.7,-22.6,1.5),(s*(9.6 if LIFT=='linen' else 4.2),-22.6,1.5)],.07,'walnut',6)
part('basket')
# ================================================================ the basket under his parachute, Codex Atlanticus folio 1058 verso: a pyramid of closed linen
D=(BK-Vector((5.0,4.5,0))).normalized();gang(Vector((5.0,4.5,0)),BK-D*3.25,1.3);openbasket(Tr(*BK)@Tr(0,0,-.06)@Rz(math.degrees(math.atan2(D.y,D.x))),1.72,1.06,1.34)
moving('dbasket',Matrix.Translation(BK-D*1.78)@Rz(math.degrees(math.atan2(-D.y,-D.x))),lambda M:([B_(M@Tr(.12+.225*i,0,0),-.10,.10,-.62,.62,-.05,.0,'oakm',bev=0) for i in range(6)],[tube([M@Vector((0,q,-.07)),M@Vector((1.42,q,-.07))],.035,'walnut',4) for q in(-.40,.40)],[tube([M@Vector((.05,q,0)),M@Vector((1.38,q,0))],.018,'gilt',4) for q in(-.63,.63)]))
B_(Matrix.Translation(BK)@Rz(math.degrees(math.atan2(-D.y,-D.x))),1.48,1.80,-.62,.62,-.05,.002,'oakm',bev=0);h0,h1,q=3.4,7.0,2.7;c=[BK+Vector((0,0,h0))+(-D*a+Vector((D.y,-D.x,0))*b)*q for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];top=BK+Vector((0,0,h1))
for i in range(4):a,b=c[i],c[(i+1)%4];reg(new('para',[a,b,top],[(0,1,2)]),'linen',smooth=False);tube([a,b],.05,'oakm',5);tube([a,top],.045,'oakm',5);an=2*pi*(i+.5)/4+pi/2+pi/4+pi/4;r=min(((BK+Vector((1.75*cos(t),1.75*sin(t),1.0))) for t in np.linspace(0,2*pi,17)),key=lambda u:(u-a).length);tube([a,r],.02,'rope',4)
arc_=put(arc(1.20,1.62,rad(34),rad(326),.32,.45,'blue15',.03,n=24),Tr(*BK)@Rz(-math.degrees(math.atan2(-D.x,-D.y))));light(BK+Vector((0,0,2.6)),12,(1,.8,.5),.2)
part('cart')
# ================================================================ the covered cart as a room to lock: a low wooden cone with a lookout on top, British Museum
def cart(C0):
    M=Tr(*C0);R=2.85;n=160;cone=lambda z:R-(R-.80)*(z-1.)/1.75;rr=lambda z:float(np.interp(z,[p[1] for p in prof],[p[0] for p in prof]));prof=[(R,0),(R,.52),(R,1.)]+[(cone(z),z) for z in(1.42,1.98,2.38,2.75)]+[(.80,z) for z in(2.85,3.30,3.45)]
    def hole(d,z):
        if abs(sin(rad((d+180)%360-180)))*rr(z)<.52 and cos(rad(d))>0 and z<1.98:return True          # the door, towards the ship, as wide at the top as below
        if abs((d+180)%360-180)<(16 if z<1 else 24):return False
        u=(d%36)-18
        if .52<z<1.0+.42:return abs(u)<10.5 and abs(d%360-180)>32  # whole behind the map, across from the door
        if 2.85<z<3.30:return abs((d%60)-30)<18
        return False
    V=[M@Vector((r*cos(2*pi*i/n),r*sin(2*pi*i/n),z)) for r,z in prof for i in range(n)];F={0:[],1:[]}
    for j in range(len(prof)-1):
        for i in range(n):
            if not hole((i+.5)*360/n,(prof[j][1]+prof[j+1][1])/2):F[(i//5)%2].append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    reg(new('cart',V,[f[::-1] for f in F[0]+F[1]]),'cartw')
    for a in np.linspace(0,2*pi,21)[:-1]:
        if abs((math.degrees(a)+180)%360-180)<9:continue
        tube([M@Vector((r*.985*cos(a),r*.985*sin(a),z)) for r,z in((R,0),(R,1.0),(.80,2.75),(.80,3.45))],.045,'walnut',5)
    [put(ring3(r,.05,m,z,49),M) for r,z,m in((R*1.01,.02,'walnut'),(.82,2.75,'walnut'),(.82,3.45,'walnut'))];L_(M,[(.95,3.45),(.5,3.8),(.05,4.0),(0,4.0)],'copper',24);tube([M@Vector((R*1.0*cos(rad(q)),R*1.0*sin(rad(q)),1.0)) for q in S1(11,349,60)],.05,'walnut',5)
    slab([(C0.x+R*cos(a),C0.y+R*sin(a)) for a in np.linspace(0,2*pi,61)[:-1]],-.14,0,'pale',0);[put(o,M) for a0,a1 in((112,242),(298,428)) for o in(arc(1.95,2.62,rad(a0),rad(a1),0,.36,'walnut',.02,cap=True,n=20),arc(1.93,2.60,rad(a0),rad(a1),.36,.48,'red15',.04,cap=True,n=20,seg=3))]  # open at the door and under the map
    L_(M,[(.35,0),(.35,.06),(.09,.12),(.08,.66),(.2,.70),(.78,.70),(.80,.76),(0,.76)],'walnut',32);[B_(M@Tr(x,y,.762)@Rz(a),-.17,.17,-.12,.12,0,.006,'paper',bev=0) for x,y,a in((-.25,.1,12),(.1,-.35,-30))]
    cogs(M@Tr(0,0,2.52)@Rx(180),.95,.13);cage(M@Tr(0,1.10,2.02),.17,.40);tube([M@Vector((0,1.10,1.45)),M@Vector((0,1.10,2.5))],.035,'walnut',5);tube([M@Vector((0,0,2.4)),M@Vector((0,0,3.6))],.06,'walnut',6);tube([M@Vector((0,1.10,1.5)),M@Vector((.1,.85,1.5)),M@Vector((.1,.85,1.36))],.025,'gilt',5)
    x,y,z=M@Vector((.42,.42,.76));L_(Tr(x,y,z),[(0,0),(.08,0),(.02,.03),(.02,.14),(.04,.15),(0,.16)],'gilt',12);tube([(x,y,z+.15),(x,y,z+.33)],.014,'paper',6);globe(x,y,z+.37,.028);light((x,y,z+.45),16,(1,.66,.32),.06);light(M@Vector((0,0,2.15)),16,(1,.75,.45),.3)
cart(CT);gang((-wd(CT.y),CT.y,0),(CT.x+2.95,CT.y,0),1.3)
def dcart(M):  # planks on two battens, a spy hole, an iron ring
    [B_(M,-.035,.035,-.985+.197*i,-.985+.197*i+.188,.03,1.96,'oakm' if i%2 else 'walnut',bev=0) for i in range(5) if i!=2];[B_(M,-.035,.035,-.591,-.403,a,b,'oakm',bev=0) for a,b in((.03,1.42),(1.62,1.96))];[B_(M,-.055,.055,-.97,-.02,z,z+.12,'walnut',bev=0) for z in(.35,1.18,1.74)];put(ring3(.10,.018,'iron',0,13),M@Tr(.075,-.85,1.0)@Ry(90))
moving('dcart',Tr(CT.x+2.90,CT.y+.50,0),dcart)
for y in(-.56,.56):B_(Tr(*CT),2.42,2.98,y-.05,y+.05,0,2.06,'walnut',bev=0)
B_(Tr(*CT),2.05,2.98,-.61,.61,2.0,2.08,'walnut',bev=0)
part('bath')
# ================================================================ the bathhouse: a round tent of its own astern, warmed by the ship's fire
MB=Tr(0,BY,0);gang((0,-23.7,0),(0,BY+BR_+1.42,0),1.3)
moving('dbath',Tr(0,BY+BR_+.02,0)@Rz(90),lambda M:([B_(M@Tr(.12+.235*i,0,0),-.105,.105,-.62,.62,-.05,0,'oakm',bev=0) for i in range(6)],[tube([M@Vector((0,q,-.08)),M@Vector((1.42,q,-.08))],.04,'walnut',4) for q in(-.5,.5)],[tube([M@Vector((1.36,q,.0)),M@Vector((1.36,q,.09))],.05,'gilt',5) for q in(-.5,.5)]))
[tube([(q*.72,BY+BR_-.12,0),(q*.72,BY+BR_-.12,2.5)],.06,'walnut',5) for q in(-1,1)]
cir=lambda r,n=60:[(r*cos(2*pi*(i+.5)/n),BY+r*sin(2*pi*(i+.5)/n)) for i in range(n)]
slab(cir(BR_),-.14,0,'pale',0);L_(MB,spl([(BR_,-.14),(BR_*.9,-.9),(BR_*.55,-1.6),(0,-1.9)],3),'oakm',40);[tube([MB@Vector((r*1.005*cos(a),r*1.005*sin(a),z)) for r,z in spl([(BR_,-.14),(BR_*.9,-.9),(BR_*.55,-1.6),(.05,-1.9)],3)],.05,'walnut',4) for a in np.linspace(0,2*pi,17)[:-1]];put(ring3(BR_,.10,'walnut',-.03,49),MB)
def tub(x,y,r,h,z=0,m='oakm'):  # a cooper's tub: staves and copper hoops
    M=Tr(x,y,z);n=max(16,int(r*22));[B_(M@Rz(360*i/n)@Tr(r,0,0),-.05,.05,-pi*r/n*.96,pi*r/n*.96,0,h+(.0 if i%2 else .015),m if i%2 else 'pale',bev=0) for i in range(n)];[put(ring3(r+.06,.035,'copper',q*h,49),M) for q in(.18,.80)];slab([(x+(r-.05)*cos(a),y+(r-.05)*sin(a)) for a in np.linspace(0,2*pi,41)[:-1]],z+h-.17,z+h-.13,'pool',0);return M
tub(0,BY-.3,2.35,.98);tub(-3.35,BY-2.75,1.0,1.75);tub(3.35,BY-2.75,1.0,1.75)
for s in(-1,1):  # water runs from the hot and the cold tub into the great one
    a,b=Vector((s*2.62,BY-2.15,1.68)),Vector((s*1.75,BY-1.45,1.42));tube([a,b],.11,'walnut',6);tube([b,b+Vector((-s*.22,.17,-.18)),b+Vector((-s*.32,.25,-.62))],.085,'fall',7);0
for i in range(3):B_(Tr(0,BY+2.42+.30*(2-i),0),-.7,.7,-.16,.16,0,.26*(i+1),'walnut',bev=0)
tube([(0.9,FY-.6,.5),(1.3,FY-1.3,.10),(1.0,-23.5,.08),(1.1,-23.9,.2),(1.1,BY+BR_+.2,.2)]+[(5.32*sin(rad(q)),BY+5.32*cos(rad(q)),.12) for q in(13,30,50,70,90,108)]+[(4.35,BY-2.75,.9)],.07,'copper',7)
NP=12;P12=[2*pi*(i+.5)/NP+pi/2 for i in range(NP)]
for i,a in enumerate(P12):
    b=P12[(i+1)%NP] if i<NP-1 else P12[0]+2*pi;r=BR_*.96;tube([MB@Vector((r*cos(a),r*sin(a),0)),MB@Vector((r*cos(a),r*sin(a),3.1))],.075,'walnut',6);tube([MB@Vector((r*cos(a+(b-a)*t),r*sin(a+(b-a)*t),2.55+.55*sin(pi*t)**.8)) for t in S1(0,1,9)],.045,'gilt',5)
    m_=(a+b)/2
    if abs(math.degrees(m_-pi/2)%360)>8 and abs(math.degrees(m_-pi/2)%360-360)>8:
        balus([tuple((MB@Vector((r*cos(a+(b-a)*t),r*sin(a+(b-a)*t),0)))[:2]) for t in(0,.5,1)],0,'oakm','walnut',.36)
    tube([MB@Vector((r*cos(a),r*sin(a),3.1)),MB@Vector((r*.55*cos(a),r*.55*sin(a),4.5)),MB@Vector((.35*cos(a),.35*sin(a),6.3))],.05,'walnut',5)
V=[];n=96
for r,h in((BR_*1.12,2.95),(BR_*.98,3.25),(BR_*.55,4.62),(.36,6.42)):V+=[MB@Vector((r*cos(2*pi*i/n+pi/2),r*sin(2*pi*i/n+pi/2),h-(.16*(i//4%2) if r>BR_ else 0))) for i in range(n)]
for c_,m in((0,'linen'),(1,'rust')):reg(new('tent',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n) if (i//4)%2==c_ or 0]) ,'linen' if c_==0 else 'linen2')
put(arc(BR_*.96-.75,BR_*.96-.12,rad(62),rad(152),0,.45,'walnut',.02,cap=True,n=24),MB);put(arc(BR_*.96-.75,BR_*.96-.12,rad(208),rad(298),0,.45,'walnut',.02,cap=True,n=24),MB)
e=Vector((-2.,BY+4.4,1.8));bn=lambda k,deg,l:man(k,Matrix.Translation(MB@Vector(((BR_*.96-.5)*cos(rad(deg)),(BR_*.96-.5)*sin(rad(deg)),0)))@Rz(deg+90),e,l)
if not LIVE:
  bn('bench',-14,3);bn('suit',-2,-4);bn('suit',190,4);INV or man('bath',At(.9,BY-1.0,.68,0),e);man('bath',At(-.7,BY-1.5,.68,15),e,5);man('bath',At(3.3,BY-2.8,1.45,30),e,3);man('duck',At(.1,BY+.2,.85,150))
# linen sheets between the posts on both sides of the entrance; the sign THESE MEN ARE DEAF is hung on the inner side of one in the browser (Core.deafSign), out of view from the door
for q in(-30,30):M=MB@Rz(q)@Tr(0,BR_*.96*cos(rad(15)),0);B_(M,-1.3,1.3,-.012,.012,.98,2.60,'linen',bev=0);tube([M@Vector((-1.36,0,2.60)),M@Vector((1.36,0,2.60))],.03,'walnut',6)
light((0,BY-3.9,2.5),16,(1,.8,.55),.1)
[lantern(x,BY+y,2.75,4.3,26) for x,y in((-3.2,1.2),(3.2,1.2),(0,.6))]
part('boat')
if not LIVE:crowd((-2.9,1.6,0,'p1'),(3.1,.2,0,'p7'),(.6,-3.0,0,'p5'),(-4.6,2.6,0,'p3'),(1.8,5.6,0,'p2'),(-1.7,-9.0,0,'p4'),(3.4,-13.4,0,'p1'),(-1.6,-19.8,0,'p5'),(BK.x+.3,BK.y+.4,-.1,'p2'),(CT.x-1.5,CT.y+.9,0,'p3'))
part('hull')
# ================================================================ what holds it up
if LIFT=='linen':
    HR_,HL_,HY_,HZ1=10.8,104.,-23.,20.6;hp=[(0,.5),(.20,.485),(.47,.44),(.76,.34),(.94,.20),(1,.04),(.96,-.12),(.80,-.28),(.54,-.40),(.26,-.475),(0,-.5)];hs=spl([(r*HR_,-z*HL_) for r,z in hp],3);HM=Tr(0,HY_,HZ1)@Rx(90);NG=24
    hr=lambda y:float(np.interp(HY_-y,[q[1] for q in hs],[q[0] for q in hs]));V=[];n=NG*4
    for r,z in hs:V+=[HM@Vector((r*(1+.022*abs(sin(pi*i/4)))*cos(2*pi*i/n),r*(1+.022*abs(sin(pi*i/4)))*sin(2*pi*i/n),z)) for i in range(n)]
    for c_ in(0,1):reg(new('hull',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(hs)-1) for i in range(n) if ((i//4)*7+(j//2)*5)%9<2 and c_ or (((i//4)*7+(j//2)*5)%9>=2 and not c_)]),('linen','linen2')[c_])
    for i in range(NG):a=2*pi*i/NG;tube([HM@Vector((r*1.004*cos(a),r*1.004*sin(a),z)) for r,z in hs[::2]],.045,'rope',4)
    for y in S1(HY_+.44*HL_,HY_-.44*HL_,15):r=hr(y)*1.03+.03;tube([(r*sin(t),y,HZ1-r*cos(t)) for t in np.linspace(0,2*pi,37)],.095,'walnut',4)
    for i,y in enumerate(S1(5.5,-23.,13)):  # the ship hangs in slings that go right over the hull's ribs
        for s in(-1,1):
            for d in(-1.6,1.6):x=hr(y+d)*.93;tube([(s*wd(y)*1.01,y,0),(s*x,y+d,HZ1-hr(y+d)*.40)],.035,'rope',4)
    for a in P12[::2]:x,y=BR_*cos(a),BY+BR_*sin(a);r=hr(y);tube([(x,y,3.1),(x*1.35,y,HZ1-sqrt_(r*r-(x*1.35)**2))],.035,'rope',4)
    for x0,y0,z0,k in((BK.x,BK.y,7.0,.86),(CT.x,CT.y,4.0,.9)):r=hr(y0);tube([(x0,y0,z0),(math.copysign(r*k,x0),y0,HZ1-r*sqrt_(1-k*k))],.05,'rope',5)
    r=hr(FY);z0=5.0 if INV else 3.1;L_(Tr(0,FY,0),[(.75 if INV else .42,z0),(.9 if INV else .7,max(4.4,z0+.6)),(1.5,HZ1-r+.4)],'linen2',24);[tube([(.43*cos(a),FY+.43*sin(a),z0),(1.5*cos(a),FY+1.5*sin(a),HZ1-r+.3)],.03,'rope',4) for a in np.linspace(0,2*pi,9)[:-1]]
    for s in(-1,1):  # the two pushing screws, his lifting screw laid on its side
      if FORM=='now':
        X=s*11.2;k0=len(OBJ);screw(Tr(X,-23.8,3.0)@Rx(90),3.3,4.2,n=36);PROPS.append((Tr(X,-23.8,3.0)@Rx(90),OBJ[k0:]));tube([(s*4.0,-22.6,1.5),(X,-23.2,3.0)],.10,'walnut',6);tube([(s*4.0,-20.0,0),(X,-22.9,3.0)],.08,'walnut',6);tube([(s*3.9,-22.0,4.4),(X,-23.0,3.0)],.06,'rope',5)
        batwing(Tr(s*4.4,-14.6,4.7)@Ry(s*-22),19.,s)
      if FORM!='cork':batwing(Tr(s*1.0,HY_-.43*HL_+(4 if FORM=='tail' else 0),HZ1),14.,s,False)  # tail
    if FORM!='cork':batwing(Tr(0,HY_-.43*HL_+(4 if FORM=='tail' else 0),HZ1+1.5)@Ry(-90),12.,1,False)
    if FORM=='tail':batwing(Tr(0,HY_-.43*HL_+4,HZ1-1.5)@Ry(90),12.,1,False)
    if FORM=='cork':[batwing(Tr(s*(hr(-34.)-.2),-34.,HZ1)@Ry(s*-6),9.,s,False) for s in(-1,1)]
else:
    BZ=8.8;XS=((0,1.2),(0,-13.0),(0,-27.2))
    for s in(-1,1):
        tube([(s*1.5,6.5,BZ),(s*1.5,-34.5,BZ)],.20,'walnut',7)
        for y in S1(4.5,-23,8):tube([(s*wd(y)*1.0,y,0),(s*wd(y)*1.02,y,5.2),(s*1.5,y,BZ)],.11,'walnut',6);tube([(s*wd(y),y-1.6,0),(s*1.5,y+1.4,BZ)],.03,'rope',4)
    for y in S1(6,-34,16):tube([(-1.5,y,BZ),(1.5,y,BZ)],.10,'walnut',6)
    for a in P12[::2]:tube([(BR_*cos(a),BY+BR_*sin(a),3.1),(math.copysign(1.5,cos(a)),max(-34.5,BY+BR_*sin(a)*.4),BZ)],.04,'rope',4)
    for x,y in XS:screw(Tr(x,y,BZ+1.7),7.6,7.6);cogs(Tr(x,y,BZ+.35),1.3,.16)
    tube([(BK.x,BK.y,7.0),(1.5,5.5,BZ)],.05,'rope',5);tube([(CT.x,CT.y,4.0),(-1.5,CT.y,BZ)],.05,'rope',5);tube([(0,FY,3.2),(0,FY,BZ-.3)],.10,'walnut',6)
    for s in(-1,1):batwing(Tr(s*4.6,-15.5,4.6)@Ry(s*-14),17.,s)
if INV:exec(compile(open(os.path.join(HERE,'inventions.py')).read(),'inventions.py','exec'))
part(None);folk=[]
tris=lambda L:sum(len(p.vertices)-2 for o in L for p in o.evaluated_get(dg_).data.polygons)
bpy.context.view_layer.update();dg_=bpy.context.evaluated_depsgraph_get();print('PARTS',{k:tris(v) for k,v in GRP.items()},sum(tris(v) for v in GRP.values()),'OBJECTS',len(OBJ))
CAMS.update(outside=((-84,20,17),(0,-22,11.5),62,.15,(-.62,.50,.46)) if LIFT=='linen' else ((-45,14,12),(0,-14,5.6),62,.15,(-.62,.50,.46)),table=((-2.2,-4.05,3.1+1.85),(.6,2.6,1.75),92,.6),eye=((-3.4,-4.2,1.65),(1.4,3.5,1.9),86,.45),lounge=((-3.9,-16.9,1.8),(.9,-8.5,1.75),88,.5),bath=((-1.9,BY+4.5,1.8),(.8,BY-3.4,1.75),90,.5),cart=((CT.x+1.45,CT.y-.75,1.62),(CT.x-1.5,CT.y+.7,1.42),104,.9),deck=((3.4,-17.6,1.8),(-1.2,-24.5,1.9),86,.35))
SU_=(-.62,.50,.46)
CAMS.update(out_now=((-84,20,17),(0,-22,11.5),62,.15,SU_),out_row=((-82,2,12),(0,-23,13),62,.15,SU_),out_row2=((-30,30,6),(0,-12,10),78,.15,SU_),out_tail=((-92,-96,24),(0,-56,15.5),72,.15,(-.72,-.30,.50)),out_cork=((-82,24,14),(0,-20,13.5),70,.15,SU_),out_cork2=((-58,-84,14),(0,-34,15),68,.15,(-.72,-.30,.50)),
  organ=((3.55,-2.75,1.62),(3.95,-5.4,1.08),66,.7),hall=((.2,5.6,1.72),(.1,-5.5,2.45),94,.55),above=((-3.4,-4.0,4.75),(.8,2.4,3.7),92,.5),lounge=((0,-7.0,1.66),(0,-13.8,1.85),96,.55),lion=((-1.2,-6.9,1.35),(-2.95,-8.6,.85),64,.7),deck=((3.0,-17.1,1.75),(-.3,-21.8,2.9),92,.35),bath=((.2,BY+2.55,1.95),(.75,BY-2.0,.95),70,.55),clock=((-2.0,-1.7,1.70),(-3.3,-5.4,1.55),66,.7),wheel_=((2.2,-14.6,1.6),(3.4,-16.8,1.05),66,.5),knight=((1.1,-4.5,1.62),(2.05,-6.8,1.15),56,.7),drum=((3.6,.6,1.6),(5.4,-1.6,.65),64,.45),bow=((.55,5.25,1.6),(-.05,6.75,1.12),62,.3),cart=((CT.x+1.55,CT.y-.55,1.66),(CT.x-.75,CT.y+.25,1.05),94,1.0),cart2=((CT.x+.95,CT.y-.95,1.72),(CT.x-.05,CT.y+.05,.80),72,.7))
i=_g0.index('# ---------------------------------------------------------------- land, sun and pictures');_g1=_g0[i:]
if LIVE:_g1=_g1[:_g1.index('fr=bpy.data.materials.new(')]+"so.rotation_euler=(-Vector((-.62,.42,.50))).to_track_quat('-Z','Y').to_euler()\nexec(compile(open(os.path.join(HERE,'bake.py')).read(),'bake.py','exec'))"
exec(compile(_g1,'grand.py','exec'))
