# Pictures for the owner (1 January 2027), nothing built: the Iron Wheel as one ship, its private rooms in every direction, a bathhouse of its own, and devices from early ideas of space travel.
#   VIEW=<names at the end> BATH=float|helmets|outside [LOOK=day|dusk] [SPP=32] [SIZE=1600] [OLD=1 for today's ship] python wheelone.py     -> /tmp/bld/out/o_<view>.png ; then wheelone_sheet.py
# Changes the model of wheelworld.py in memory, like wheeldrift.py, whose lookout it uses.  Setup: README.
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));OLD=os.environ.get('OLD')=='1';BATH=os.environ.get('BATH','plain');VIEWS=os.environ.get('VIEW','out').split(',');LOOK_=os.environ.get('LOOK','dusk')
OUT=any(v.startswith('out') for v in VIEWS);PLANV='plan' in VIEWS
os.environ.update(PLAN='look',AWAY='0');_d=open(os.path.join(HERE,'wheeldrift.py')).read();_d=_d[:_d.index("exec(compile(_b,'wheelbuild.py','exec'))")].replace("os.environ['LOOK']='dusk'","os.environ['LOOK']=%r"%LOOK_);exec(compile(_d,'wheeldrift.py','exec'))
_pd=patch
def cut(s,a,b,new=''):
    i=s.index(a);j=s.index(b,i);return s[:i]+new+s[j:]
def patch(w):
    w=_pd(w)
    if OLD:return w
    if os.environ.get('POOL'):w=sub(w,'(((s0,12.8,WS),(14.4,s1,WS)) if sg<0 else ((s0,s1,WS),))','((s0,s1,WS),)')
    w=cut(w,";M=WM(sg*s1,0)@Rz(90 if sg<0 else -90);wallh(" if False else "    M=WM(sg*s1,0)@Rz(90 if sg<0 else -90);wallh(","def west():","    M=WM(sg*s1,0)@Rz(90 if sg<0 else -90);gate(M)\n    return M\n")   # glass and iron at the ends of the wings: the garden goes on behind
    w=sub(w,";sign(WM(-18.94,1.55,1.62)@Rz(90)@Rx(90))","")
    w=sub(w,"            tube([(-W,y,SP),(W,y,SP)],.09,'white2',7)\n","            [tube([(a_,y,SP),(b_,y,SP)],.09,'white2',7) for a_,b_ in(((-W,W),) if y>0 else ((-W,-4.66),(-2.74,W)))]\n")
    w=sub(w,"for s,t in((8.5,2.9),(18.2,-3.0)):p=WP","for s,t in((8.5,2.9),):p=WP")
    w=sub(w,"        for y0,y1 in((5.2,9.3),):  # beds","        for y0,y1 in((5.2,9.3),)[:s>0]:  # beds")
    w=sub(w,"slab([(-W-.3,Y0-.2),(W+.3,Y0-.2),(W+.3,Y1+.2),(-W-.3,Y1+.2)],-.4,0,'enc',0);slab([(-W-.5,Y0-.4),(W+.5,Y0-.4),(W+.5,Y1+.4),(W*.6,Y1+2.2),(-W*.6,Y1+2.2),(-W-.5,Y1+.4)],-3.6,-.41,'hull',0)","floor_()")
    a=w.index("    M=Tr(-5.75,4.25,0)@Rz(62)");w=w[:a]+w[w.index('\n',a)+1:]    # the easel: the large live map hangs on the back wall now
    w=sub(w,"for x,a in((-5.6,150),(-3.9,195),(-1.0,172)):armch(","for x,a in((-.9,165),(.6,185),(-2.2,150))[:2]:armch(")
    w=sub(w,"strip(*sorted((sg*(s0-.1),sg*s1)),-WS-.25,WS+.25,-.4,-.001,'hull')","strip(*sorted((sg*(s0-.1),sg*s1)),-WS-.25,WS+.25,-.3,-.001,'hull')")
    if os.environ.get('ROUND')!='5':w=sub(w,"rail(E[:-2]+[Vector((4.4,-6.25,G))],'smoked');rail([Vector((6.4,-6.37,G)),E[-1]],'smoked')","rail([Vector((-4.4,-6.25,G))]+E[2:],'smoked');rail([E[0],Vector((-6.4,-6.37,G))],'smoked')");w=sub(w,"c=Vector((5.4,-5.05,0));n=17","c=Vector((-5.4,-5.05,0));n=17");w=sub(w,"a=rad(-100+i*(330/n));z=G*(i+1)/n;b=a+rad(24)","a=rad(280-i*(330/n));z=G*(i+1)/n;b=a-rad(24)")
    i=w.index("def shell():");j=w.index("def skins():");f=w[i:j]
    f=sub(f,"s=23.2;M=WM(s,0);inside=TA=='shell'","M=SHM;inside=not OUT");f=cut(f,"        for q in np.arange(19.2","        if not inside");f=sub(f,"        if not inside:bullet(M@Tr(0,0,2.6),1.32,'p4')\n","        if not inside:rocket(M)\n");f=sub(f,"    strip(19,21.15,-.8,.8,-.3,0,'trav',3);","    ")
    if os.environ.get('ROUND') in('3','4'):  # the shell as an airlock: a second round door on the outer side, a map to stand around, no seats
        a=f.index("    hx=-2.08;");b=f.index("    with roof():L_(M,spl(");h=f[a:b];f=f[:b]+h.replace('hx=-2.08','hx=2.08').replace('@Rz(-90);wallh','@Rz(90);wallh').replace("leaf('shell'","leaf('shello'").replace('),96)','),LOCKO)')+f[b:];f=f.replace("H@Vector((.80,.06,0)),96)","H@Vector((.80,.06,0)),LOCKI)",1)
        f=sub(f,"z=.85+1.75*j/k;u=","z=.02+2.58*j/k;u=");f=sub(f,"z=.85+1.75*(j+.5)/k","z=.02+2.58*(j+.5)/k");f=sub(f,"n,k=96,13","n,k=96,19");f=sub(f,"<29.5:continue","<29.5 or abs((a-90+180)%360-180)<29.5:continue")
        f=cut(f,"put(arc(R-.75,R-.02","\n");f=cut(f,"L_(M,spl([(.26,.015)","p=M@Vector((0,0,2.55))");f=sub(f,'lamp(tuple(p),95,4.3,.12)','lamp(tuple(p),95,7.6,.12)')
    return w[:i]+f+w[j:]
KIT=KIT.replace("PARTS=[(hall","PARTS_=[(hall") if False else KIT
KIT+=r'''
def folk(*a,**k):pass
SHM=Tr(-3.7,-13.25,3.3)@Rz(-90)
A_=Tr(0,-1,0)@Rx(-6)@Tr(0,R0,0);ROT=lambda a:A_@Rz(math.degrees(a))@A_.inverted()   # turns a thing round the hub
flat('creamb',(.72,.64,.47),.5);flat('copperd',(.40,.17,.085),.42,.8);flat('greenr',(.045,.16,.115),.45,.2);mat('inner',(1,.50,.18),.5,1.3);mat('port',(1,.68,.34),.5,5 if LOOK=='dusk' else 3.);flat('suit',(.44,.37,.26),.85);flat('rubber',(.10,.085,.07),.7);flat('marsr',(.33,.085,.030),.75);flat('marsd',(.10,.07,.06),.8);flat('moonf',(.72,.69,.60),.9)
HP=[(4.25,.8),(4.36,.78),(4.50,.10),(4.52,-.25),(4.52,-1.15),(4.45,-1.7),(4.05,-2.6),(2.9,-3.35),(1.3,-3.75),(0,-3.85)]   # half of the hull's section, the same all round the wheel
SEC=[(-t,z) for t,z in HP]+[(t,min(z,.45) if z>.3 else z) for t,z in HP[-2::-1]]
def loft(rows,m,close=False):
    V=[p for r in rows for p in r];k=len(rows[0]);n=len(rows);F=[]
    for i in range(n if close else n-1):
        for j in range(k-1):a=i*k+j;b=((i+1)%n)*k+j;F.append((a,a+1,b+1,b))
    return reg(new('loft',V,F),m)
def portrow(pts,r=.28):
    for p,d in pts:
        M=aimz(p,d);_r=_lathe([(r,0),(r,.05),(r*1.30,.05),(r*1.34,0)],'brass',n=14);put(_r,M);put(_lathe([(r,.03),(0,.03)],'port',n=14),M)
def aimz(p,d):return Matrix.Translation(Vector(p))@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()
def keel(pt,s0,s1,ds=.8,ports=1.9,riv=True):   # pt(s,t,z): a place on the ship; the same dark iron, cream belt and lit round windows everywhere
    n=max(2,round(abs(s1-s0)/ds));S_=np.linspace(s0,s1,n+1);loft([[pt(s,t,z) for t,z in SEC] for s in S_],'hull')
    for g in(-1,1):
        loft([[pt(s,g*4.55,-.05),pt(s,g*4.55,-1.25)] for s in S_],'creamb');[loft([[pt(s,g*(4.53+.06*c),z+.06*q) for c,q in((0,-1),(1,-1),(1,1),(0,1),(0,-1))] for s in S_],'brass') for z in(-.02,-1.28)]
        k=max(1,round(abs(s1-s0)/ports));q=[];rv=[]
        for i in range(k):s=s0+(s1-s0)*(i+.5)/k;p=pt(s,g*4.55,-.70);q.append((p,pt(s,g*5.55,-.70)-p))
        portrow(q)
        if riv:rivets([pt(s,g*4.56,z) for s in np.linspace(s0,s1,round(abs(s1-s0)/.28)) for z in(.14,-1.46)],'brass',.028)
    if riv:[tube([pt(s,t*1.006,z-.01) for t,z in SEC[2:-2]],.022,'hull',4) for s in np.linspace(s0,s1,round(abs(s1-s0)/1.9)+1)]
SECG=[(-WS,0)]+[(-WS*cos(t),WC+WS*sin(t)) for t in np.linspace(0,pi,13)]+[(WS,0)]
def gate(M):  # glass and iron, seen through: the way on along the wheel, locked
    for r_ in(.0,):
        put(tube([(x,0,z) for x,z in door_(.95,2.75)],.07,'brass',7),M);put(tube([(0,0,0),(0,0,2.72)],.035,'brass',6),M)
        [put(tube([(s*x,0,.05),(s*x,0,min(2.7,1.80+math.sqrt(max(0,.95**2-x*x))))],.016,'brass',5),M) for s in(-1,1) for x in(.16,.32,.48,.64,.80)];[put(tube([(-.95,0,z),(.95,0,z)],.022,'brass',5),M) for z in(.95,1.35)]
        L_(M@Tr(0,-.02,1.15)@Rx(90),[(0,.03),(.13,.03),(.13,0)],'brass',18)
    for t in np.linspace(pi*.10,pi*.90,9):put(tube([(1.02*cos(t),0,1.80+1.02*sin(t)),(3.95*cos(t),0,WC+3.95*sin(t))],.032,'white2',5),M)
    for r_ in(2.0,3.0):put(tube([(r_*cos(t),0,1.2+r_*sin(t)) for t in np.linspace(.0,pi,24)],.032,'white2',5),M)
    put(tube([(WS*cos(t),0,WC+WS*sin(t)) for t in np.linspace(0,pi,30)],.10,'white2',7),M)
    for s in(-1,1):B_(M,min(s*1.02,s*4),max(s*1.02,s*4),-.10,.10,0,.95,'oak2',bev=.01);put(tube([(s*1.0,0,.98),(s*4,0,.98)],.05,'brass',6),M);[put(tube([(s*x,0,.95),(s*x,0,1.25 if x>3.7 else 2.1)],.026,'white2',5),M) for x in(1.9,2.9)]
# ---- the hall's own hull: a barge that crosses the rim, one piece from the bow under the lookout to the stern under the vault
def plan_(d=0.,n=14):  # outline, moved in by d
    a=8.05-d;P_=[(a,-9.6),(a,-4.6),(a,3.6),(a,9.6)]+[(a*max(0,cos(t))**.55,9.6+(3.3-d*.9)*sin(t)) for t in np.linspace(0,pi/2,n)[1:]];P_=P_+[(-x,y) for x,y in P_[::-1][1:]];b=8.05-d;St=[(b*max(0,cos(t))**.28,-10.1-(6.1-d*.9)*max(0,sin(t))**.28) for t in np.linspace(0,pi/2,n)];return P_+[(-x,y) for x,y in St]+[(x,y) for x,y in St[::-1][1:]]
def barge():
    lv=[(0,.04),(.0,-.25),(.0,-1.15),(.06,-1.9),(.30,-3.0),(.9,-4.1),(2.1,-5.0),(4.2,-5.6),(6.6,-5.85),(7.4,-5.9),(8.0,-5.92)]
    lv=[(a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4) for a,b in zip(lv,lv[1:]) for k in range(4)]+[lv[-1]]
    R_=[[Vector((x,y,z)) for x,y in plan_(d,34)] for d,z in lv];n=len(R_[0]);V=[p for r in R_ for p in r];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(lv)-1) for j in range(n)]
    ax=Vector((sin(rad(-24))*cos(rad(7)),cos(rad(-24))*cos(rad(7)),sin(rad(7))));wr=sin(rad(33))*BR+.10;off=lambda p:(p-BC)-ax*(p-BC).dot(ax);front=lambda p:(p-BC).dot(ax)>.5 and p.z<-1.3
    F=[f for f in F if not(all(front(V[k]) for k in f) and off(sum((V[k] for k in f),Vector())/4).length<wr)]
    for k in {k for f in F for k in f}:
        q=off(V[k])
        if front(V[k]) and q.length<wr:V[k]=V[k]+q.normalized()*(wr-q.length)
        if (V[k]-BC).length<BR+.07:V[k]=BC+(V[k]-BC).normalized()*(BR+.07)
    reg(new('barge',V,F),'hull');Q=aimz(BC,ax);d0=cos(rad(33))*BR;L_(Q,[(wr-.10,d0-.1),(wr-.10,d0+.95),(wr+.02,d0+1.0),(wr+.06,d0+.95),(wr+.06,d0-.1)],'copperd',60)
    o=plan_(-.03);m=len(o);c_=lambda z,q:[Vector((x,y,z)) for x,y in plan_(-q)]
    for z0,z1,m_,q in((-1.25,-.05,'creamb',.04),(-.08,.03,'brass',.09),(-1.34,-1.22,'brass',.09)):
        a,b=c_(z0,q),c_(z1,q);e,g=c_(z0,0),c_(z1,0);V2=a+b+e+g;reg(new('belt',V2,[t for j in range(m) for k in((j+1)%m,) for t in((j,k,m+k,m+j),(j,2*m+j,2*m+k,k),(m+j,m+k,3*m+k,3*m+j))]),m_,smooth=False)
    P2=[Vector((x,y,-.70)) for x,y in plan_(-.04)];L=[0.]
    for a,b in zip(P2,P2[1:]+P2[:1]):L.append(L[-1]+(b-a).length)
    q=[];rv=[]
    def at(s):
        i=min(m-1,int(np.searchsorted(L,s)-1)) if s>0 else 0;a,b=P2[i],P2[(i+1)%m];t=(s-L[i])/max(1e-6,L[i+1]-L[i]);p=a.lerp(b,t);d=b-a;return p,Vector((d.y,-d.x,0))
    for i in range(round(L[-1]/1.9)):
        p,d=at((i+.5)*L[-1]/round(L[-1]/1.9))
        if abs(p.y+.9)<4.9 and abs(p.x)>7:continue
        q.append((p,d))
    portrow(q);rivets([at(s)[0]+Vector((0,0,z)) for s in np.arange(.1,L[-1],.28) for z in(-.78,-.90)],'brass',.03)
    # the stern house: round iron walls for the vault and what lies beside it, a flat roof at the height of the gallery
    st=[(x*.985,-10.30-( -10.1-y)*.96) for x,y in plan_(.25) if y<=-10.05]
    for z0,z1,m_,k in((0,3.24,'hull',1.),(2.62,2.90,'creamb',1.008),(2.90,2.97,'brass',1.014),(2.55,2.62,'brass',1.014)):
        a=[Vector((x*k,(y+13)*k-13,z0)) for x,y in st];b=[p+Vector((0,0,z1-z0)) for p in a];reg(new('stern',a+b,[(j,j+1,len(a)+j+1,len(a)+j) for j in range(len(a)-1)]),m_)
    if OUT or STERN:slab([(x,y) for x,y in st][::-1] if False else [(x,y) for x,y in st],3.16,3.28,'smoked',0);rail([(x*.985,(y+13)*.985-13,3.28) for x,y in st])
    with roof():  # the glass over it
        for t in np.linspace(0,pi,7)[1:-1]:tube([(7.0*.97*cos(t)*(cos(e)**.6),-10-5.7*max(0,sin(e))**.9 if 0 else -10-5.7*sin(e),3.3+0*e+(0)) for e in(0,)]+[(0,0,0)],.0001,'white2',3) if 0 else None
STERN=True
SX0,SX1,SY0,SY1,SZ=-7.25,-5.85,3.95,9.45,-3.9       # the stair down, in the front left corner of the hall
BC=Vector((-1.35,9.35,-3.75));BR=3.35
def floor_():  # the hall's floor with the opening for the stair
    for a,b,c_,d in((-W-.3,SX0,Y0-.2,Y1+.2),(SX1,W+.3,Y0-.2,Y1+.2),(SX0,SX1,Y0-.2,SY0),(SX0,SX1,SY1,Y1+.2)):B_(I4,a,b,c_,d,-.4,0,'enc',bev=0)
    o=[(x,y) for x,y in plan_(.02) if y>9.5];slab(o,-.12,-.02,'smoked',0);barge()
def stairs():
    n=21
    for i in range(n):y=SY0+(SY1-SY0)*i/n;z=-(i+1)*3.9/n;B_(I4,SX0,SX1,y,y+(SY1-SY0)/n+.03,z-.06,z,'smoked',bev=0);B_(I4,SX0+.12,SX1-.12,y-.002,y+(SY1-SY0)/n-.01,z,z+.012,'velvet',bev=0);tube([(SX0+.1,y+.02,z+.02),(SX1-.1,y+.02,z+.02)],.010,'brass',4)
    for x in(SX0,SX1):
        loft([[Vector((x,SY0,-.4)),Vector((x,SY0,-.42))],[Vector((x,SY1+(.1 if x<-7 else 1.0),-.4)),Vector((x,SY1+(.1 if x<-7 else 1.0),-3.95 if x<-7 else -1.55))]],'oak2');tube([(x+(.06 if x<-7 else -.06),SY0,.95),(x+(.06 if x<-7 else -.06),SY1,.95-3.9)],.03,'brass',7)
    rail([(SX1+.04,SY0,0),(SX1+.04,SY1+.05,0),(SX0,SY1+.05,0)])
    for x in(SX0,SX1+.04):tube([(x,SY0,0),(x,SY0,1.25)],.045,'smoked',8);globe(x,SY0,1.38,.11)
    light((-6.55,4.3,1.5),16,(1,.78,.48),.12)
    # the landing and the iron room beside the stair, where the great turning wheel runs
    LP=[(-7.05,SY1-.02),(-6.95,9.85),(-6.55,10.35),(-5.9,10.7),(-4.9,10.75)];slab(LP+[(-4.9,SY1-.02)],-4.0,-3.9,'hammf',0);loft([[Vector((x,y,-.4)),Vector((x,y,-3.95))] for x,y in LP],'oak2');B_(I4,-5.7,-3.95,8.6,10.1,-4.05,-3.9,'hammf',bev=0);B_(I4,-5.85,-3.6,5.98,8.6,-4.05,-3.9,'smoked',bev=0);light((-5.1,8.2,-1.2),14,(1,.78,.48),.12);globe(-5.1,8.2,-1.1,.09,top=-.4);B_(I4,-5.85,-2.0,3.75,5.98,-4.05,-3.9,'smoked',bev=0);[B_(I4,a_,b_,3.65,3.75,z_,-.4,'greenr',bev=0) for a_,b_,z_ in((-7.3,-4.85,-3.9),(-3.65,-1.9,-3.9),(-4.85,-3.65,-1.75))];secret();B_(I4,-2.0,-1.9,3.7,6.1,-3.9,-.4,'greenr',bev=0);B_(I4,-1.9,-.1,3.6,3.7,-3.9,-.4,'nightg',bev=0);light((-2.7,5.1,-.9),14,(1,.78,.48),.15);globe(-2.7,5.1,-1.0,.09,top=-.4)
    for x in(-5.55,-4.95,-3.55,-2.9,-2.2):tube([(x,3.80,-3.9),(x,3.80,-.4)],.06,'hull',5);rivets([(x+d,3.76,z) for z in np.arange(-3.7,-.5,.3) for d in(-.11,.11)],'brass',.025)
    rail([(SX1-.02,4.2,-3.9),(SX1-.02,6.6,-3.9)]) if 0 else None;light((-6.5,9.9,-1.3),46,(1,.78,.48),.15);globe(-6.5,10.4,-1.2,.10,top=-.4)
SR=(-5.6,-.2,-1.9,3.6)      # the hidden room: under the war table, behind the turning wheel
def secret():
    x0,x1,y0,y1=SR;zf=-3.9
    for a,b,c_,d in((x0-.1,x0,y0,y1),(x1,x1+.1,y0,y1),(x0-.1,x1+.1,y0-.1,y0)):B_(I4,a,b,c_,d,zf,-.45,'nightg',bev=0)
    wx,wy,wr=-1.25,-.85,.62;B_(I4,x0,wx-wr,y0,y1,zf-.1,zf,'smoked',bev=0);B_(I4,wx+wr,x1,y0,y1,zf-.1,zf,'smoked',bev=0);B_(I4,wx-wr,wx+wr,y0,wy-wr,zf-.1,zf,'smoked',bev=0);B_(I4,wx-wr,wx+wr,wy+wr,y1,zf-.1,zf,'smoked',bev=0)
    c_=[rayhit((0,0),(cos(a),sin(a)),[(-wr,-wr),(wr,-wr),(wr,wr),(-wr,wr)]) for a in np.linspace(0,2*pi,49)[:-1]];put(slab(c_,-.02,.0,'smoked',0,1,hole=[((wr-.03)*cos(a),(wr-.03)*sin(a)) for a in np.linspace(0,2*pi,49)[:-1]]),Tr(wx,wy,zf))
    W1=Tr(wx,wy,zf);L_(W1,[(wr-.06,-2.1),(wr-.02,-2.1),(wr-.02,.01),(wr-.06,.03),(wr-.06,-2.1)],'greenr',40);put(_lathe([(wr-.10,.0),(wr-.08,.035),(wr+.02,.035),(wr+.05,.0)],'brass',n=44),W1);[put(tube([(wr*.9*cos(a),wr*.9*sin(a),-.1),(-wr*.9*cos(a),-wr*.9*sin(a),-.1)],.018,'brass',5),W1) for a in(0,pi/2)]
    for x in(x0+.45,x1-.45):
        for y in(y0+.45,y1-.45):  # pillars made of cannon, as in the hall of Verne's Gun Club
            L_(Tr(x,y,zf),[(.0,0),(.30,0),(.30,.10),(.24,.14),(.24,.34),(.21,.40),(.20,1.0),(.215,1.03),(.215,1.10),(.175,1.14),(.14,2.9),(.15,2.96),(.19,3.02),(.19,3.14),(.14,3.20),(.14,3.45)],'copperd',28);[put(tube([(s_*.20,0,1.3),(s_*.33,0,1.3)],.06,'copperd',9),Tr(x,y,zf)) for s_ in(-1,1)]
    for y in np.linspace(y0+.9,y1-.9,4):B_(I4,x0,x1,y-.08,y+.08,-.72,-.45,'smoked',bev=0)
    slab([(x0+.5,y0+.5),(x1-1.75,y0+.5),(x1-1.75,y1-.5),(x0+.5,y1-.5)],zf,zf+.012,'ox',0)
    maptable(Tr(-3.1,.75,zf),1.5);pistols(Tr(-3.1,.75,-1.30));light((-3.1,.75,-1.55),75,(1,.74,.42),.25);light((-1.3,.8,-1.2),24,(1,.74,.42),.3)
    M=Tr(-4.85,3.66,zf)@Rz(-62) if DOORO else Tr(-4.85,3.66,zf);B_(M,0,1.18,0,.09,.02,2.13,'greenr',bev=.01);[B_(M,x-.012,x+.012,-.02,.11,.1,2.05,'hull',bev=0) for x in(.08,1.10)];rivets([M@Vector((x,y_,z)) for x in(.05,1.13) for z in np.arange(.15,2.1,.25) for y_ in(-.01,.10)],'brass',.02);B_(M,.40,.78,-.012,.102,1.50,1.62,'ink',bev=0)
    for n,x,y in(('russia:lapel',-4.15,.35),('austria:relax',-3.2,-.55),('turkey:lapel',-2.05,.9)):who(n,(x,y,zf),(-3.1,.75))
def pistols(M):  # the lamp of Verne's Gun Club, 1865: gas flames from a ring of revolvers
    put(tube([(0,0,-.15),(0,0,.58)],.022,'brass',7),M);hp=[(.34*cos(a),.34*sin(a),0) for a in np.linspace(0,2*pi,33)];put(tube(hp,.022,'brass',7),M);L_(M,[(0,-.22),(.05,-.17),(.06,-.10),(.03,-.04),(.03,.1),(0,.12)],'brass',14)
    for i in range(10):
        a=36*i;q=M@Rz(a)@Tr(.34,0,.0)@Ry(-28);put(tube([(0,0,0),(-.34,0,0)],.010,'brass',5),M@Rz(a)@Tr(.34,0,0)) if i%2==0 else None
        put(tube([(.05,0,.045),(.34,0,.045)],.014,'isteel_',8),q);L_(q@Tr(-.01,0,.035)@Ry(90),[(0,0),(.036,0),(.038,.01),(.038,.075),(.034,.085),(0,.085)],'isteel_',12);put(tube([(-.03,0,.03),(-.07,0,-.01),(-.095,0,-.09)],.020,'ebony',7),q);put(tube([(.02,0,.0),(.03,0,-.035),(-.02,0,-.04)],.005,'brass',4),q);L_(q@Tr(.345,0,.045)@Ry(28),[(0,-.005),(.017,.015),(.014,.05),(0,.10)],'flame_',8)
flat('isteel_',(.25,.26,.28),.3,.85);flat('nightg',(.030,.075,.058),.6);mat('flame_',(1,.60,.20),.5,9)
DOORO=os.environ.get('DOOR','1')=='1'
def fly(M):  # K. Tsiolkovsky, 1883: a heavy wheel spun inside a ship turns the ship the other way
    R=1.02;put(_lathe([(R-.17,-.10),(R,-.10),(R,.10),(R-.17,.10),(R-.17,-.10)],'copperd',n=64),M);[put(_lathe([(R+.004,z-.012),(R+.016,z),(R+.004,z+.012)],'brass',n=64),M) for z in(-.07,.07)];[put(tube([(.10*cos(a),.10*sin(a),0),(.86*cos(a+.18),.86*sin(a+.18),0)],.036,'brass',7),M) for a in np.linspace(0,2*pi,9)[:-1]];put(_lathe([(0,-.34),(.06,-.34),(.06,-.16),(.13,-.14),(.13,.14),(.06,.16),(.06,.34),(0,.34)],'brass',n=28),M)
    put(tube([((R+.16)*cos(a),0,(R+.16)*sin(a)) for a in np.linspace(0,2*pi,61)],.040,'greenr',8),M@Rx(0)) ;put(tube([(0,(R+.16)*cos(a),(R+.16)*sin(a)) for a in np.linspace(0,2*pi,61)],.030,'brass',7),M)
# ---------------------------------------------------------------- the bath: a round iron room under the hall's bow
flat('hull',(.095,.120,.125),.42,.25);flat('cedar',(.34,.155,.075),.6);flat('cedar2',(.16,.07,.035),.6);mat('waterl',(.75,.9,.95),.2,.5);flat('soap',(.80,.66,.42),.5);flat('towel',(.80,.77,.70),.95)
def wet():
    see('waterb',0,(.42,.80,.80));m=bpy.data.materials.new('wb');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;p=N['Principled BSDF'];p.inputs['Base Color'].default_value=(.62,.92,.93,1);p.inputs['Roughness'].default_value=.02;p.inputs['IOR'].default_value=1.22;p.inputs['Transmission Weight'].default_value=1.;p.inputs['Emission Color'].default_value=(.05,.42,.44,1);p.inputs['Emission Strength'].default_value=.11;MATS['waterb']=m
wet()
def blob(M,r,seed=1,k=.10,n=40):  # water without weight pulls itself into a wobbling ball
    q=np.random.default_rng(seed);W_=[(Vector(q.normal(0,1,3)).normalized(),q.uniform(1.2,2.6),q.uniform(0,6)) for _ in range(6)];V=[];F=[]
    for i in range(n+1):
        for j in range(2*n):t=pi*i/n;a=pi*j/n;d=Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)));V.append(M@(d*r*(1+k*sum(sin(w*pi*d.dot(u)+f) for u,w,f in W_)/3)))
    for i in range(n):
        for j in range(2*n):F.append((i*2*n+j,(i+1)*2*n+j,(i+1)*2*n+(j+1)%(2*n),i*2*n+(j+1)%(2*n)))
    return reg(new('blob',V,F),'waterb')
def helmet(M,glass=True):  # a diver's copper helmet; origin in the middle of the head, its window towards +y
    o=dome_(.205,Vector((0,0,0)),[(0,2,46),(78,4,17),(-78,4,17),(0,62,13)],'copperd',48,24);put(o,M);[put(hoop(.205,Vector((0,0,0)),a,e,s,.016,'brass',26),M) for a,e,s in((0,2,46),(78,4,17),(-78,4,17),(0,62,13))]
    put(_lathe([(.150,-.155),(.205,-.17),(.235,-.205),(.235,-.235),(.15,-.24)],'brass',n=36),M);rivets([M@Vector((.222*cos(t),.222*sin(t),-.185)) for t in np.linspace(0,2*pi,13)[:-1]],'copper',.012)
    for s in(-1,1):[put(tube([(s*.19,.085,z),(s*.215,.06,z)],.008,'brass',5),M) for z in(-.02,.04)]
    put(tube([(0,-.19,.07),(0,-.26,.09),(0,-.28,.02)],.022,'brass',7),M)
def suitman(k,M,look,hose=None):  # an old man in small trunks and a helmet
    man(k,M,look);nk=Vector(MEN[k]['neck']);H=M@Tr(*(nk+Vector((0,.015,.135))));l=H.inverted()@Vector(look);H=H@Rz(-math.degrees(max(-1.25,min(1.25,math.atan2(l.x,l.y)))));helmet(H)
    if hose:a=H@Vector((0,-.28,.02));b=Vector(hose);tube(curve([a,a.lerp(b,.3)+Vector((0,0,-.25)),a.lerp(b,.7)+Vector((.1,0,-.18)),b],8),.020,'rubber',7)
def curve(p,k=6):
    p=[Vector(q) for q in p];p=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]];o=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for i in range(k):t=i/k;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-2]]
def turned(x,y,z,rx,ry,rz):return Matrix.Translation(BC+Vector((x,y,z)))@Rz(rz)@Ry(ry)@Rx(rx)
ZF=-.15                                           # the floor of the room, against its middle
def bathroom():
    c,R=BC,BR;WA=-24;H=[(WA,7,33)];dome_(R,c,H,'hamm',88,44,lo=-90 if BATH=='float' else -12);hoop(R-.02,c,WA,7,33,.10,'brass',48);hoop(R+.04,c,WA,7,33,.17,'copperd',48)
    w=sin(rad(33))*R;q=c+Vector((0,cos(rad(33))*R*cos(rad(7)),cos(rad(33))*R*sin(rad(7))));[tube([q+Vector((w*sin(a)*.99,0,w*cos(a)*.99)),q-Vector((w*sin(a)*.99,0,w*cos(a)*.99))],.035,'brass',6) for a in(0,pi/2)] if 0 else None
    if OUT:
        L_(Matrix.Translation(c),[((R+.10)*sin(t),-(R+.10)*cos(t)) for t in np.linspace(0,pi*.80,24)],'hull',64) if 0 else put(dome_(R+.16,Vector((0,0,0)),[(WA,7,33)],'copperd',64,32,lo=-90),Matrix.Translation(c));[hoop(R+.18,c,a,e,s,.045,'brass',40) for a,e,s in((0,-90,42),(0,-90,68))]
    M=Matrix.Translation(c+Vector((0,0,ZF)));r1=math.sqrt(R*R-ZF*ZF)
    for i in range(8):a=2*pi*(i+.5)/8;e=1.02;d=Vector((cos(a)*cos(e),sin(a)*cos(e),sin(e)));L_(Matrix.Translation(c+d*(R-.03))@(-d).to_track_quat('Z','Y').to_matrix().to_4x4(),[(.15,0),(0,0)],'win',14)
    # the door: brass-bound, with a round pane; a small passage leads to it
    D=Tr(c.x-2.70,9.35,c.z+ZF)@Rz(90);put(slab(door_(.80,2.34),.0,.70,'oak2',.0),D@Rx(90)@Tr(0,0,-.72)) if 0 else put(slab(door_(.80,2.34),-.70,-.01,'oak2',0),D@Rx(90));put(tube([(x,0,z) for x,z in door_(.62,2.15)],.07,'brass',8),D)
    wallh(D@Tr(0,.0,0),[(x*.97,z) for x,z in door_(.60,2.12)],circ(.16,0,1.58,18),(0,1.58),'oak2',th=.06,n=30);[put(tube([(.175*cos(t),y,1.58+.175*sin(t)) for t in np.linspace(0,2*pi,21)],.022,'brass',6),D) for y in(-.01,.07)];L_(D@Tr(-.44,-.0,1.05)@Rx(90),[(.05,0),(.05,.03),(.02,.06),(.055,.09),(0,.10)],'brass',12)
    # on the wall: the live map, and on the other side the sign
    for az,f in((31,'map'),(83 if BATH=='plain' else 63,'sign')):
        d=Vector((sin(rad(az)),cos(rad(az)),0));p=c+d*(2.62 if f=='map' else 2.86)+Vector((0,0,ZF+1.52));X=Vector((0,0,1)).cross(-d);Q=Matrix(((X.x,0,-d.x,p.x),(X.y,0,-d.y,p.y),(0,1,0,p.z),(0,0,0,1)))
        if f=='map':flatmap(Q,1.15);frame(Q,1.15,1.05,.05,'brass',.03)
        elif os.environ.get('SIGN','1')=='1':Q=Q@Tr(0,-.05,0);sign(Q,1.0,.34)
    v=Vector(EYEB)
    if BATH=='plain':v=BC+Vector((-1.95,-1.15,1.62)) if 'bath2' in VIEWS else BC+Vector((-1.05,-2.25,1.50))
    if BATH=='float':
        L_(M,[(1.95,-.10),(r1,-.10),(r1,0),(1.95,0),(1.95,-.10)],'hammf',64);L_(M,[(1.94,-.12),(1.98,-.12),(1.98,.02),(1.94,.02)],'brass',64)
        A=np.linspace(0,2*pi,49);put(tube([(2.0*cos(a),2.0*sin(a),1.0) for a in A],.035,'brass',8),M);put(tube([(2.0*cos(a),2.0*sin(a),.14) for a in A],.016,'brass',5),M);[put(tube([(2.0*cos(a),2.0*sin(a),0),(2.0*cos(a),2.0*sin(a),1.0)],.012,'white2',5),M) for a in np.linspace(0,2*pi,41)[:-1]]
        blob(Matrix.Translation(c+Vector((.05,.05,-.42))),.90,3)
        man('bath',turned(.05,.0,-.02,4,-5,172),v);man('bench',turned(-1.45,.35,.45,-28,32,190),v);man('shower',turned(1.45,.45,1.95,168,12,10),v);man('bench',turned(.75,-1.15,-1.45,-50,-30,150),v);man('duck',turned(.1,-.75,.95,10,35,150),v)
        r=np.random.default_rng(6)
        for i in range(26):p=Vector(r.normal(0,1,3)).normalized()*r.uniform(1.15,2.1);blob(Matrix.Translation(c+p+Vector((0,0,-.1))),r.uniform(.025,.11),i,.08,10)
        put(slab([(-.045,-.03),(.045,-.03),(.045,.03),(-.045,.03)],0,.03,'soap',.01,2),turned(-.55,-.7,.55,30,20,10));n=12  # soap, and a towel on its way
        V=[turned(1.35,-.75,.55,20,10,35)@Vector((.5*(i/n-.5)*1.3,.5*(j/n-.5)*.75,.07*sin(7*i/n)+.04*cos(5*j/n+3*i/n))) for i in range(n+1) for j in range(n+1)];reg(new('tow',V,[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]),'towel')
    elif BATH=='plain':  # a locker room, a hot pool, some men who happen to be there
        L_(M,[(r1,-.1),(r1,0),(0,0)],'hammf',64);P_=M@Tr(-.15,.10,0);L_(P_,fillet([(1.50,0),(1.50,.44),(1.20,.48),(1.18,.0)],.04),'trav',56);L_(P_,[(1.20,.36),(0,.36)],'pooll',48);AZ=lambda a,r,z=0:M@Tr(r*sin(rad(a)),r*cos(rad(a)),z)
        for z0,z1,a0,a1,q0,q1 in((.40,.47,94,196,2.12,2.72),):  # a cedar bench and a cedar back to lean on
            for k in range(5):w=(q1-q0)/5;put(arc(q0+w*k+.008,q0+w*(k+1)-.008,rad(a0),rad(a1),z0,z1,'cedar',0,n=34,cap=False),M)
            for k in range(6):put(arc(q1+.03,q1+.07,rad(a0),rad(a1),.56+.125*k,.56+.125*k+.11,'cedar',0,n=34,cap=False),M)
            for a in np.linspace(a0+3,a1-3,8):put(arc(q0+.06,q1-.02,rad(a-.9),rad(a+.9),0,z0,'cedar2',0,n=2,cap=False),M);put(arc(q1,q1+.03,rad(a-.9),rad(a+.9),0,1.32,'cedar2',0,n=2,cap=False),M)
        put(arc(2.66,2.72,rad(94),rad(196),1.58,1.68,'cedar',0,n=34,cap=False),M)
        for i,a in enumerate(np.linspace(100,190,8)):  # what rulers hang up before a bath: gowns, sashes, hats
            q=AZ(a,2.64,1.63)@Rz(180-a);put(tube([(0,0,0),(0,.07,-.01),(0,.09,.05)],.010,'brass',5),q);ty=i%4
            if ty==0:L_(q@Tr(0,.13,.0)@Rx(-90-18)@Tr(0,0,-.05),[(0,.15),(.088,.15),(.092,.0),(.155,-.005),(.155,-.015),(0,-.012)],'ink',26);L_(q@Tr(0,.13,.0)@Rx(-108)@Tr(0,0,-.05),[(.095,.005),(.095,.035),(.09,.036)],'ox',26)
            elif ty==2:put(tube([(-.05,.07,.02),(-.10,.08,-.35),(-.07,.08,-.72)],.030,'p%d'%(i%7+1),5),q@Matrix.Diagonal((1,.4,1,1)));put(tube([(.05,.07,.02),(.10,.08,-.35),(.07,.08,-.66)],.030,'p%d'%(i%7+1),5),q@Matrix.Diagonal((1,.4,1,1)))
            else:L_(q@Tr(0,.08,-.98)@Matrix.Diagonal((1,.42,1,1)),spl([(.24,0),(.21,.35),(.17,.65),(.20,.86),(.05,1.0),(0,1.0)],3),['ox','velvet','navy','towel'][i%4 if i<4 else (i+1)%4],14)
        man('bath',P_@Tr(-.50,.20,.06)@Rz(165),v);man('bath',P_@Tr(.42,.40,.06)@Rz(188),v);man('bench',AZ(112,2.38,.02)@Rz(180-112),v,8);man('bench',AZ(146,2.38,.02)@Rz(180-146),v) 
        q=AZ(66,2.28);man('shower',q@Rz(180-66+20),v)           # one is always under the shower
        d=Vector((sin(rad(66)),cos(rad(66)),0));w0=M@(d*3.0);tube(curve([w0+Vector((0,0,.2)),w0+Vector((0,0,1.3)),M@(d*2.72)+Vector((0,0,2.18)),M@(d*2.34)+Vector((0,0,2.24))],6),.022,'brass',8);L_(AZ(66,2.30,2.20),[(.02,.06),(.13,.0),(.13,-.02),(0,-.02)],'brass',26);[put(tube([(0,0,0),(0,0,-1.9-.2*(i%3))],.0028,'waterl',3),AZ(66,2.30,2.18)@Tr(.11*cos(i*2.4)*((i+1)/22)**.5,.11*sin(i*2.4)*((i+1)/22)**.5,0)) for i in range(22)]
        L_(AZ(66,2.28,.005),[(.55,0),(.52,.03),(.50,.008),(0,.008)],'trav',34)
        cost('light bath',lightbath,AZ(-57,2.36)@Rz(180+57),v)
    else:
        L_(M,[(r1,-.1),(r1,0),(0,0)],'hammf',64);P_=M@Tr(0,-.1,0);L_(P_,fillet([(1.72,0),(1.72,.44),(1.40,.48),(1.38,.0)],.04),'trav',56);L_(P_,[(1.40,.36),(0,.36)],'pooll',48)
        put(arc(2.42,3.12,rad(112),rad(248),0,.45,'trav',.03,n=40),M)
        m=suitman if BATH=='helmets' else lambda k,X,l,h=None:man(k,X,l);W0=lambda x,y,z:c+Vector((x,y,z))
        m('bath',M@Tr(-.62,.30,.18)@Rz(160),v,W0(-2.4,2.0,1.5));m('bath',M@Tr(.55,.45,.18)@Rz(190),v,W0(2.3,2.1,1.5));m('bath',M@Tr(.0,-.05,.16)@Rz(176),v,W0(1.2,2.6,1.6)) if BATH=='helmets' else None
        for x,y,a,h in((-2.15,1.35,-120,(-2.6,1.6,1.7)),(2.25,1.15,115,(2.7,1.4,1.7))):B_(M@Tr(x,y,0)@Rz(a),-.45,.45,-.30,.25,0,.45,'trav',bev=.03);m('bench',M@Tr(x,y,.0)@Rz(a),v,W0(*h))
        if BATH=='outside':  # one of them is outside, and would like to come in
            X=Matrix.Translation(c+Vector((-1.45,3.75,-.72)))@Rz(200)@Rx(-8);suitman('shower',X,v,c+Vector((1.2,4.4,2.6)))
            light(c+Vector((-.9,2.7,.9)),45,(1,.86,.66),.2)
    light(c+Vector((0,-.6,2.3)),150,(1,.80,.56),.8);light(c+Vector((1.2,-2.3,1.3)),40,(1,.80,.56),.3)
    if BATH=='float':light(c+Vector((.1,.05,.1)),16,(.35,1,.95),.3)
EYEB=(-1.15,6.75,-2.25)
def rocket(M):  # the shell of Verne's gun club, standing on the stern
    R=2.62;pr=[(R,-.02),(R,3.0),(R-.12,3.9),(R-.55,5.0),(1.30,6.1),(.62,6.85),(.0,7.2)];L_(M,spl(pr,5),'copperd',56)
    for z in(.15,1.9,3.1):L_(M,[(R,z-.08),(R+.06,z-.06),(R+.06,z+.06),(R,z+.08)],'brass',56)
    for a in(45,135,225,315):q=M@Rz(a)@Tr(R,0,1.15)@Ry(90);L_(q,[(.30,-.02),(.30,.08),(.42,.08),(.42,-.02)],'brass',22);L_(q,[(.30,.04),(0,.04)],'port',18);put(tube([(R+.9,0,0),(R+.02,0,1.55)],.07,'hull',7),M@Rz(a+22))
    rivets([M@Vector((R*1.004*cos(t),R*1.004*sin(t),z)) for t in np.linspace(0,2*pi,57)[:-1] for z in(.34,1.68,2.88)],'brass',.03)
def hatch():  # between gallery and shell
    light((-3.4,-8.9,5.6),34,(1,.80,.54),.3);who('england:stand',(-2.75,-9.25,3.3),(-3.7,-12));a=rad(48);X=SHM@Tr(1.98*sin(a),1.98*cos(a),1.72)@Rz(180-48)@Rx(90);flatmap(X,.95);frame(X,.95,.87,.035,'brass',.02)
    put(tube([(x,0,z) for x,z in door_(.92,2.35)],.07,'brass',8),Tr(-3.7,Y0,3.3));B_(I4,-4.55,-2.85,-11.35,Y0+.1,3.16,3.29,'smoked',bev=0)
    for y in(-10.35,-10.75):put(tube([(x,0,z) for x,z in door_(.92,2.35)],.05,'white2',6),Tr(-3.7,y,3.3))
# ---- the rest of the wheel
def rimpiece(a,pal=None):  # one eighth, from the end of our wing (or of another hall) to the next hall
    pass
def rest():
    T0=19.0/R0;step=2*pi/8;hw=7.9/R0
    def pt(a):X=ROT(a);return lambda s,t,z:X@WP(s,t,z)
    spans=[]
    for k in range(8):
        a0=k*step+(T0 if k==0 else hw);a1=(k+1)*step-(T0 if k==7 else hw);spans.append((a0,a1))
    f=lambda s,t,z:ROT(s/R0)@WP(0,t,z)
    for k,(a0,a1) in enumerate(spans):
        s0,s1=a0*R0,a1*R0;near=k in(0,7);keel(f,s0,s1,2.2,3.2,near);n=round((s1-s0)/1.9);S_=np.linspace(s0,s1,n+1)
        for i,s in enumerate(S_):tube([f(s,t,z) for t,z in SECG],.08 if i%2==0 else .03,'white2',5)
        for t,z in SECG[1:-1:2]:tube([f(s,t,z) for s in S_[::2]],.035,'white2',4)
        loft([[f(s,t,-.01) for t in(-4.2,-1.0)] for s in S_],'lawn');loft([[f(s,t,-.01) for t in(1.0,4.2)] for s in S_],'lawn');loft([[f(s,t,.0) for t in(-1.0,1.0)] for s in S_],'trav')
        r=np.random.default_rng(40+k)
        for i in range(round((s1-s0)/(.9 if near else 1.3))):
            s=r.uniform(s0+.8,s1-.8);t=r.choice([-1,1])*r.uniform(1.7,3.4);p=f(s,t,0);d=s-s0 if k==0 else s1-s if k==7 else 99
            if d<34:(palm(p.x,p.y,r.uniform(2.0,3.4),11,1.5,i,p.z) if i%3==0 else leafy_(p,r.uniform(.6,1.1),i))
            else:h=r.uniform(1.6,3.3);o=lathe([(0,0),(.30,.10),(.42,.42),(.30,.80),(0,1)] if i%3 else [(0,0),(.06,0),(.05,.45),(.40,.55),(.34,.85),(0,1)],['leaf','leaf3','leaf'][i%3],n=7);o.matrix_world=Matrix.Translation(p)@Matrix.Scale(h,4)
        for s in np.arange(s0+3,s1-1,9.5):p=f(s,0,3.1);lathe([(sin(t)*.16,-cos(t)*.16) for t in np.linspace(0,pi,7)],'port',tuple(p),n=8);(s-s0<20 and k==0 or s1-s<20 and k==7) and light(p,45,(1,.78,.48),.2)
    sister()
    M=A_;R=R0;w=5.6
    for i in range(8):  # spokes, as today
        a=2*pi*(i+.5)/8+(-pi/2+pi/2);c,s_=cos(a),sin(a)
        for d,z in((-.35,-.6),(.35,-.6),(0,-.1)):put(tube([(R*.05*c-d*w*s_,R*.05*s_+d*w*c,z*w),((R-4.3)*c-d*w*s_,(R-4.3)*s_+d*w*c,z*w*.6)],w*.026,'iron',5),M)
        for k in range(16):t0,t1=(k/16*.88+.07)*R,((k+1)/16*.88+.07)*R;sg=(-1)**k*.35*w;put(tube([(t0*c-sg*s_,t0*s_+sg*c,-.6*w),(t1*c+sg*s_,t1*s_-sg*c,-.6*w)],w*.016,'iron',4),M)
    w=2.6;H=M@Tr(0,0,-4);put(lathe(spl([(0,-3.4*w),(.5*w,-2.6*w),(1.5*w,-1.2*w),(1.8*w,0),(1.6*w,1.0*w),(1.0*w,1.9*w),(.0,2.3*w)],4),'greent',n=36),H);put(lathe([(1.83*w,-.25*w),(1.86*w,0),(1.8*w,.3*w)],'win',n=36),H);put(tube([(0,0,2.2*w),(0,0,3.8*w)],.07*w,'brass',6),H)
def leafy_(p,L,i):
    k=len(OBJ);leafy(0,0,0,8,L,.11,.35,900+i,['leaf','leaf3','leaf2'][i%7%3]);bpy.context.view_layer.update()
    for o in OBJ[k:]:o.matrix_world=Matrix.Translation(p)@o.matrix_world
def sister():  # seven more halls, one for each power, like the one we are in
    k=len(OBJ);Y=np.linspace(Y0,Y1,9)
    for y in Y:tube([Vector((-W*cos(t),y,SP+W*sin(t))) for t in np.linspace(0,pi,18)],.11,'white2',5);[tube([(s*W,y,0),(s*W,y,SP)],.11,'white2',5) for s in(-1,1)]
    for t in np.linspace(0,pi,13):tube([(-W*cos(t),Y0,SP+W*sin(t)),(-W*cos(t),Y1,SP+W*sin(t))],.045,'white2',4)
    for y in(Y0,Y1):
        for t in np.linspace(pi/8,pi*7/8,7):tube([(-2.4*cos(t),y,SP+2.4*sin(t)),(-W*cos(t),y,SP+W*sin(t))],.05,'white2',4)
        tube([(-2.4*cos(t),y,SP+2.4*sin(t)) for t in np.linspace(0,pi,14)],.05,'white2',5);tube([(-W,y,SP),(W,y,SP)],.09,'white2',5)
    slab([(-7.9,-9.9),(7.9,-9.9),(7.9,9.9),(-7.9,9.9)],-.1,0,'enc',0)
    lv=[(0,.3),(.0,-1.15),(.06,-1.9),(.30,-3.0),(.9,-4.1),(2.1,-5.0),(4.2,-5.6),(6.6,-5.85)];R_=[[Vector((x,y,z)) for x,y in plan_(d,8)] for d,z in lv];n=len(R_[0]);reg(new('bargeb',[p for r in R_ for p in r],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(lv)-1) for j in range(n)]),'hull')
    a=[Vector((x,y,-1.25)) for x,y in plan_(-.05,8)];b=[p+Vector((0,0,1.2)) for p in a];reg(new('beltb',a+b,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]),'creamb',smooth=False)
    for g in(-1,1):portrow([((g*8.11,y,-.7),(g,0,0)) for y in(-8.5,-6.6,5.6,7.5)]+[((x,-16.2,-.7),(0,-1,0)) for x in((-3.,-1.) if g<0 else(1.,3.))])
    L_(Tr(0,-10.2,0),[(5.6,0),(5.6,2.6),(4.9,3.4),(0,4.6)],'greenr',24);L_(Tr(0,-10.2,0),[(5.65,1.9),(5.7,2.2),(5.65,2.5)],'brass',24)
    for x,y in((-3.4,-3.),(3.4,-3.),(0,4.)):lathe([(sin(t)*.5,-cos(t)*.5) for t in np.linspace(0,pi,8)],'port',(x,y,6.2),n=10)
    bpy.context.view_layer.update();src=OBJ[k:];step=2*pi/8
    for q in range(1,8):
        X=ROT(q*step)
        for o in src:e=bpy.data.objects.new('sis',o.data);C.objects.link(e);e.matrix_world=X@o.matrix_world
        e_=lathe([(0,-1.1),(.8,-.5),(1.05,.2),(.7,.9),(.12,1.2),(.12,2.4),(0,2.4)],'pw%d'%q,n=14);e_.matrix_world=X@Tr(0,0,SP+W+1.0)
    for o in src:o.hide_render=True
for i in range(1,8):
    c=tuple(MATS['p%d'%i].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3];mat('pw%d'%i,tuple(min(1,v*1.6+.02) for v in c),.4,1.2)
def under_wings():
    for sg in(-1,1):keel(lambda s,t,z:WP(s,t,z),*sorted((sg*7.9,sg*19.0)),.8,1.9)
# ---------------------------------------------------------------- devices from early ideas of space travel
def suits():  # air-tight suits for space (G. P. Serviss, 1898), one for each power, by the locked gate
    M=WM(19,0)@Rz(-90)
    for i,x in enumerate((-3.35,-2.55,-1.75,1.5,2.2,2.9,3.55)):suit(M@Tr(x,-.48,0)@Rz(180),'p%d'%(i+1))
def suit(M,col):
    for s in(-1,1):
        put(tube(curve([(s*.10,0,.95),(s*.135,.02,.55),(s*.13,0,.12)],5),.088,'suit',12),M);L_(M@Tr(s*.13,.045,0)@Matrix.Diagonal((1,1.5,1,1)),[(.095,0),(.10,.05),(.09,.12),(.06,.16),(0,.17)],'rubber',16);L_(M@Tr(s*.13,0,.52),[(.085,-.06),(.118,-.04),(.118,.04),(.085,.06)],'rubber',14)
        put(tube(curve([(s*.20,0,1.36),(s*.30,.02,1.12),(s*.30,.08,.86)],5),.062,'suit',10),M);L_(M@Tr(s*.30,.09,.80),[(0,-.09),(.05,-.06),(.055,.0),(.075,.04),(.06,.06)],'rubber',12)
    L_(M@Matrix.Diagonal((1.15,.82,1,1)),spl([(.15,.84),(.19,.95),(.185,1.12),(.215,1.32),(.18,1.44),(.14,1.47)],4),'suit',26);L_(M@Matrix.Diagonal((1.15,.82,1,1)),[(.19,.94),(.205,.96),(.205,1.01),(.19,1.03)],col,26);L_(M,[(.14,1.45),(.24,1.44),(.25,1.48),(.17,1.52)],'brass',28);helmet(M@Tr(0,0,1.70));L_(M@Tr(0,.19,1.44),[(0,0),(.0,0)],'brass',4) if 0 else None
    L_(M@Tr(0,0,1.90),[(.05,0),(.06,.02),(.02,.10),(0,.11)],col,14);B_(M,-.16,.16,-.34,-.17,.98,1.42,'copperd',bev=.03);put(tube(curve([(.10,-.3,1.42),(.16,-.33,1.62),(.02,-.28,1.72)],5),.018,'rubber',6),M);L_(M,[(.34,0),(.34,.02),(0,.02)],'smoked',24)
def sunengine(M,eye=None):  # A. G. Eneas, 1901: a great cone of mirrors boils water; the real one pumped an ostrich farm's well
    r0,r1,h=.75,3.3,2.5;n=26
    for i in range(n):
        for j in range(4):
            a0,a1=2*pi*(i+.06)/n,2*pi*(i+.94)/n;f=lambda q,a:Vector(((r0+(r1-r0)*q)*cos(a),(r0+(r1-r0)*q)*sin(a),h*q**1.15));q0,q1=(j+.04)/4,(j+.96)/4;put(reg(new('mir',[f(q0,a0),f(q0,a1),f(q1,a1),f(q1,a0)],[(0,1,2,3)]),'mirr',smooth=False),M)
    for q in(0,.25,.5,.75,1):put(tube([((r0+(r1-r0)*q+.05)*cos(a),(r0+(r1-r0)*q+.05)*sin(a),h*q**1.15-.04) for a in np.linspace(0,2*pi,61)],.05 if q==1 else .03,'copperd',6),M)
    for a in np.linspace(0,2*pi,14)[:-1]:put(tube([((r0+(r1-r0)*q+.07)*cos(a),(r0+(r1-r0)*q+.07)*sin(a),h*q**1.15-.08) for q in np.linspace(0,1,6)],.035,'hull',5),M)
    L_(M,[(0,-.3),(.20,-.3),(.22,-.2),(.22,3.0),(.14,3.15),(.06,3.2),(.06,3.5),(0,3.5)],'ink',26);[L_(M,[(.22,z),(.25,z+.02),(.25,z+.07),(.22,z+.09)],'brass',26) for z in(.1,1.4,2.8)];[put(tube([(.2*cos(a),.2*sin(a),2.95),((r1)*cos(a),(r1)*sin(a),h)],.018,'brass',5),M) for a in(.5,.5+2*pi/3,.5+4*pi/3)]
mat('mirr',(.86,.87,.85),.22);MATS['mirr'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55
def cavor(M,op=0):  # H. G. Wells, 1901: a many-sided ball; every side has a roller blind that shuts out gravity
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.62);bm.verts.ensure_lookup_table();V=[v.co.copy() for v in bm.verts];F=[[v.index for v in f.verts] for f in bm.faces];bm.free();bm=bmesh.new()
    # its dual: pentagons and hexagons
    ce=[sum((V[i] for i in f),Vector())/3 for f in F];ce=[c.normalized()*.62 for c in ce]
    for i,v in enumerate(V):
        fs=[k for k,f in enumerate(F) if i in f];u=v.orthogonal().normalized();w=v.normalized().cross(u);fs.sort(key=lambda k:math.atan2(ce[k].dot(w),ce[k].dot(u)));P_=[ce[k] for k in fs];c=sum(P_,Vector())/len(P_);isopen=i in OPENB
        for a,b in zip(P_,P_[1:]+P_[:1]):put(tube([a,b],.022,'brass',6),M)
        q=[c+(p-c)*.93 for p in P_]
        if not isopen:put(reg(new('bl',[p*.985 for p in q],[tuple(range(len(q)))]),'steelb',smooth=False),M);[put(tube([c*.99+(q[1]-q[0]).normalized()*k_*(.19-abs(t)*.10)+((q[0]+q[1])/2-c)*t for k_ in(-1,1)],.0045,'ink',3),M) for t in np.linspace(-.8,.8,9)]
        else:put(tube([q[0]*.98,q[1]*.98],.036,'blind',8),M);put(reg(new('gl',[p*.97 for p in q],[tuple(range(len(q)))]),'inner',smooth=False),M)
OPENB=(3,17)
def chain(a,b,n=14):
    a,b=Vector(a),Vector(b)
    for i in range(n):p=a.lerp(b,(i+.5)/n);M=Matrix.Translation(p)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()@Rz(90*(i%2));put(tube([(.018*cos(t),0,(b-a).length/n*.62*sin(t)) for t in np.linspace(0,2*pi,11)],.006,'brass',4),M)
def marsglobe(M):  # Mars with the canals people believed in (P. Lowell's maps; Ingeborg Brun painted such globes, 1905-09)
    L_(M,spl([(.34,0),(.30,.05),(.07,.12),(.05,.60),(.10,.72)],3),'ebony',26);G=M@Tr(0,0,1.22)@Ry(25);R=.43;L_(G,[(R*sin(t),-R*cos(t)) for t in np.linspace(0,pi,28)],'marsr',56);put(tube([(0,(R+.05)*sin(t),-(R+.05)*cos(t)) for t in np.linspace(0,pi,26)],.014,'brass',6),G@Rz(200));put(tube([(0,0,-R-.06),(0,0,-R+.02)],.012,'brass',6),G);put(tube([(0,0,.70),(0,0,.76)],.05,'brass',8),M)
    D=lambda la,lo,q=1.003:Vector((cos(rad(la))*cos(rad(lo)),cos(rad(la))*sin(rad(lo)),sin(rad(la))))*R*q;r=np.random.default_rng(12);N_=[(r.uniform(-48,48),r.uniform(0,360)) for _ in range(34)]
    for i,(la,lo) in enumerate(N_):
        L_(aimz(G@D(la,lo,1.0),(G.to_3x3()@D(la,lo))),[(.016+.014*(i%5==0),0),(0,.006)],'marsd',10)
        for la2,lo2 in sorted(N_,key=lambda q:(q[0]-la)**2+(((q[1]-lo+180)%360-180)*.8)**2)[1:5]:
            a,b=D(la,lo),D(la2,lo2);put(tube([a.lerp(b,t).normalized()*R*1.002 for t in np.linspace(0,1,7)],.0032,'marsd',3),G)
    for la,lo,s in((-30,40,.13),(-34,70,.17),(-28,110,.12),(-36,160,.16),(-32,200,.14),(-38,250,.15),(-30,300,.15),(14,290,.13),(50,20,.11),(46,140,.09)):
        d=D(la,lo).normalized();u=d.orthogonal().normalized();w=d.cross(u);V=[];k=26
        for q in range(1,5):V+=[(d+(u*cos(t)*(1+.25*sin(3*t+la))+w*sin(t)*(.75+.2*cos(2*t+lo)))*s/R*q/4*.55).normalized()*R*1.007 for t in np.linspace(0,2*pi,k+1)[:-1]]
        put(reg(new('sea',V+[d*R*1.007],[((i+1)%k,i,4*k) for i in range(k)]+[(q*k+i,q*k+(i+1)%k,(q+1)*k+(i+1)%k,(q+1)*k+i) for q in range(3) for i in range(k)]),'marsd'),G)
    for s in(-1,1):L_(aimz(G@Vector((0,0,s*R*.975)),G.to_3x3()@Vector((0,0,s))),[(.13,-.006),(.09,.010),(0,.014)],'canvas',22)
def marspost(M):  # a receiver for news from other worlds: a horn, a printing wheel, a long strip of blank paper (Guzman prize, 1900)
    B_(M,-.62,.62,-.34,.34,.70,.76,'smoked',bev=.01);[put(tube([(x,y,.70),(x*1.02,y*1.02,0)],.03,'ebony',7),M) for x in(-.54,.54) for y in(-.27,.27)];B_(M,-.56,-.02,-.22,.16,.76,1.10,'oak2',bev=.015);[L_(M@Tr(x,.165,.96)@Rx(-90),[(0,.025),(.07,.025),(.08,0)],'brass',20) for x in(-.42,-.18)];[L_(M@Tr(-.46+.11*i,-.03,1.10),[(.028,0),(.028,.06),(.04,.10),(.03,.17),(0,.19)],'port',10) for i in range(4)]
    L_(M@Tr(.26,0,.98)@Rx(90),[(0,-.03),(.17,-.03),(.17,.03),(0,.03)],'canvas',34);L_(M@Tr(.26,0,.98)@Rx(90),[(0,-.045),(.05,-.045),(.05,.045),(0,.045)],'brass',16);put(tube([(.26,-.07,.76),(.26,-.07,.98)],.014,'brass',6),M);p=curve([(.26,.0,1.15),(.05,0,1.17),(.0,.05,.98),(.12,.22,.83),(.42,.33,.80),(.60,.38,.70),(.62,.42,.40),(.52,.50,.08),(.2,.62,.03),(-.3,.55,.03),(-.1,.75,.05),(.4,.70,.03),(.7,.55,.05)],6)
    V=[M@(q+Vector((0,0,0))+Vector((0,s*.022,s*.004))) for q in p for s in(-1,1)];reg(new('tape2',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(p)-1)]),'canvas')
    g=[(.03+.50*(i/16)**2.3,.95*i/16) for i in range(17)];Q=M@Tr(-.30,-.10,1.10)@Rx(18)@Rz(0);put(tube([(0,0,0),(0,0,.25)],.03,'brass',8),Q);L_(Q@Tr(0,0,.22),g,'brass',40);L_(Q@Tr(0,0,.22),[(r*.97,z) for r,z in g],'greenr',40);put(tube([(.53*cos(t),.53*sin(t),1.17) for t in np.linspace(0,2*pi,41)],.014,'brass',6),Q)
    light(M@Vector((-.3,.5,1.5)),9,(1,.78,.48),.1)
def moon(p,R):  # the Moon as Georges Melies filmed it, 1902, with the shell in its eye
    M=aimz(p,Vector((-1,-7,5))-Vector(p));X=M
    V=[];F=[];n=90;q=np.random.default_rng(3);cr=[(Vector(q.normal(0,1,3)).normalized(),q.uniform(.06,.20)) for _ in range(40)]
    g=lambda x,y,cx,cy,sx,sy:math.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    for i in range(n+1):
        for j in range(2*n):
            t=pi*i/n;a=pi*j/n;d=Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)));x,y=d.x,d.y;h=0.
            if d.z>0:h=.15*g(x,y,0,-.02,.10,.20)+.05*g(x,y,0,-.14,.14,.08)-.10*(g(x,y,.30,.17,.13,.07)+g(x,y,-.30,.17,.13,.07))+.05*(g(x,y,.31,.34,.2,.05)+g(x,y,-.31,.34,.2,.05))+.07*(g(x,y,.42,-.16,.16,.15)+g(x,y,-.42,-.16,.16,.15))-.085*g(x,y+.10*(1-(x/.33)**2)*0,0,-.44,.25,.035)+.05*g(x,y,0,-.36,.20,.05)+.05*g(x,y,0,-.53,.17,.05)+.05*g(x,y,0,-.74,.2,.1)
            V.append(d*R*(1+h-sum(.012 for c,s in cr if d.angle(c)<s and d.z<.75)))
    for i in range(n):
        for j in range(2*n):F.append((i*2*n+j,(i+1)*2*n+j,(i+1)*2*n+(j+1)%(2*n),i*2*n+(j+1)%(2*n)))
    put(reg(new('moon',V,F),'moonf'),X);D=Vector((.30,.17,.93)).normalized();L_(X@aimz(D*R*.80,D+Vector((.25,.1,.0))),[(0,-.0),(R*.10,0),(R*.10,R*.42),(R*.115,R*.44),(R*.115,R*.48),(0,R*.48)],'copperd',26);rv=X@(Vector((-.30,.17,.90)).normalized()*R*.93);put(_lathe([(0,R*.03),(R*.05,R*.015),(R*.055,0)],'ink',n=16),Matrix.Translation(rv)@X.to_3x3().to_4x4())
def backmap():  # the large live map under the gallery and the clock of falling cards, as already built
    Q=Tr(-.62,Y0+.10,0)@Rz(180)@Rx(90);flatmap(Q@Tr(0,1.62,0),2.75);frame(Q@Tr(0,1.62,0),2.75,2.75*.9132,.07,'smoked',.05);frame(Q@Tr(0,1.62,.022),2.73,2.73*.9132,.014,'brass',.004)
    B_(Tr(0,0,0),-.62,.62,-.62,.62,4.05,4.75,'ink',bev=.02);tube([(0,0,4.75),(0,0,11.5)],.02,'brass',6)
    for a in range(4):
        q=Rz(90*a)@Tr(0,.625,4.40)@Rz(180)@Rx(90);[B_(q,x-.26,x+.26,-.27,.27,0,.012,'blackl',bev=0) for x in(-.28,.28)];[text(d,q@Tr(x,0,.016),.46,'canvas') for d,x in(('1',-.28),('2',.28))];[B_(q,x-.26,x+.26,-.004,.004,.012,.020,'ink',bev=0) for x in(-.28,.28)];frame(q,1.14,.60,.02,'brass',.01)
_k=open(os.path.join(HERE,'..','airship-source','inv_kit.py')).read();exec(compile(_k,'inv_kit','exec'));_i=open(os.path.join(HERE,'wheel_inventions.py')).read()
metal_('ibrass',(.72,.47,.17),.27,.9)
for _a in('def organ(M):','def lightbath(M,eye):','def telegraphone(M):','def scrubber(M):'):
    _j=_i.index(_a);_e=_i.index('\n',_j)
    while _i[_e+1]==' ':_e=_i.index('\n',_e+1)
    exec(_i[_j:_e])
TRI={}
def cost(n,f,*a):
    k=len(OBJ);f(*a);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();TRI[n]=sum(len(p.vertices)-2 for o in OBJ[k:] for p in o.evaluated_get(dg).data.polygons);print('TRI',n,TRI[n],flush=True)
def seer(M):  # the phonotelephote, 1889: a wired mirror that shows who is far away.  Here: who knocks
    put(_lathe([(.27,0),(.335,0),(.35,.02),(.335,.045),(.29,.05),(.27,.03)],'ibrass',n=44),M@Matrix.Diagonal((.86,1.12,1,1)));V=[(.28*.86*cos(t),.28*1.12*sin(t),.028) for t in np.linspace(0,2*pi,41)[:-1]];o=new('see',[M@Vector(v) for v in V],[tuple(range(40))]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',(.5+.5*cos(t)*.86/1.12,.5+.5*sin(t))) for i,t in enumerate(np.linspace(0,2*pi,41)[:-1])];reg(o,'facep',smooth=False)
    for s in(-1,1):horn(aim(M@Vector((s*.30,-.36,.05)),M.to_3x3()@Vector((s*.35,.15,1))),.20,.014,.085,'ibrass',2.2,20);tb(M,[(s*.30,-.36,.05),(s*.24,-.40,.02),(s*.10,-.37,.02)],.012,'ibrass',6,4)
    bx(M,-.13,.13,-.47,-.37,0,.06,'imahog',.01);[bulb(M,(x,-.42,.07),.014) for x in(-.06,0,.06)]
if os.path.exists('/tmp/bld/out/o_face.png'):picture('facep','/tmp/bld/out/o_face.png',.95,.35)
else:mat('facep',(.3,.4,.4),.3)
def hens():  # the fowls that got loose inside Verne's shell, 1870
    C_=('henw','henb','henr')
    for i,(x,y,a,peck) in enumerate(((-9.7,-1.35,150,0),(-10.6,-1.75,40,1),(-11.2,-1.1,200,0),(-10.2,-.35,100,1),(-11.9,-1.7,10,0),(-9.3,-2.0,80,0))):
        M=Tr(x,y,.02)@Rz(a)@Matrix.Scale(1.25 if i==0 else 1.05,4);c=C_[i%3]
        B=M@Tr(0,0,.21)@Ry(18 if peck else -8)
        loft([[B@Vector((X_,w*cos(t),h+w*1.05*sin(t))) for t in np.linspace(0,2*pi,13)] for X_,w,h in((-.20,.005,.12),(-.17,.045,.085),(-.10,.088,.03),(0,.105,0),(.08,.088,.01),(.13,.05,.04),(.15,.004,.05))],c)
        n=[(.10,0,.03),(.155,0,.02),(.20,0,-.06)] if peck else [(.09,0,.05),(.14,0,.13),(.15,0,.20)];put(tube(n,.034,c,8),B);h=B@Vector(n[-1]);H=Matrix.Translation(h)@M.to_quaternion().to_matrix().to_4x4()@(Ry(60) if peck else Matrix())
        L_(H,[(0,-.045),(.032,-.03),(.043,0),(.03,.032),(0,.045)],c,10);put(tube([(.035,0,0),(.085,0,-.012)],.011,'beak',5),H);[put(tube([(q,0,.035),(q-.008,0,.035+z_)],.014,'comb',5),H) for q,z_ in((.02,.03),(-.005,.045),(-.03,.03))];put(tube([(.035,0,-.03),(.033,0,-.065)],.013,'comb',5),H)
        for s in(-1,1):put(tube([(.034,.030*s,.008),(.034,.041*s,.008)],.009,'ink',6),H);put(tube([(0,.045*s,.14),(.01,.045*s,.01),(.06,.045*s,.006)],.009,'beak',5),M);put(tube([(.06,.090*s,.015),(-.04,.100*s,.01),(-.14,.066*s,.06)],.030,c,7),B)
        for k in range(5 if i==0 else 3):put(tube([(-.15,(k-1)*.014,.09),(-.24,(k-1)*.02,.19+.02*k),(-.30-.015*k,(k-1)*.028,.17-.02*k if i==0 else .22)],.020,'ink' if i==0 else c,5),B)
flat('henw',(.72,.66,.55),.7);flat('henb',(.20,.09,.035),.7);flat('henr',(.42,.16,.05),.7);flat('beak',(.75,.42,.08),.5);flat('comb',(.62,.03,.02),.5)
def devices():
    backmap()
    cost('Verne hens (6)',hens);cost('suits (7)',suits);cost('turning wheel',fly,Tr(-4.15,5.15,-2.55)@Rz(28)@Ry(64));cost('organ',organ,At(2.2,-9.18,3.3,0));light((2.0,-7.3,6.1),46,(1,.80,.52),.4);cost('scrubber',scrubber,At(-4.9,2.1,0,-60));cost('voice recorder',telegraphone,Tr(-3.8,-12.9,.796)@Tr(.46,.32,0)@Rz(-28));light((-2.6,-11.6,2.3),20,(1,.80,.52),.2);cost('mirror',seer,SHM@Tr(2.02*sin(rad(-52)),2.02*cos(rad(-52)),1.72)@Rz(180+52)@Rx(90));B_(Tr(-4.15,5.15,-3.9),-.35,.35,-.35,.35,0,.12,'smoked',bev=.02);put(tube([(0,0,.1),(0,0,.20)],.10,'brass',10),Tr(-4.15,5.15,-3.9));light((-4.9,6.2,-.9),60,(1,.78,.48),.15)
    cost('Mars globe',marsglobe,Tr(4.05,-9.0,3.3));cost('receiver',marspost,Tr(5.85,-9.15,3.3));light((2.2,-7.8,5.4),22,(1,.80,.54),.3);light((5.3,-7.9,5.5),26,(1,.80,.54),.3)
    C0=Tr(5.55,3.95,2.05);cost('gravity ball',cavor,C0@Rz(20)@Rx(12));L_(Tr(5.55,3.95,0),[(.42,0),(.42,.05),(.34,.10),(.06,.14),(.05,.30),(0,.30)],'ebony',28);chain((5.55,3.95,.30),(5.55,3.95,1.42));light((4.7,3.2,2.9),14,(1,.80,.54),.2)
    if 'sun' in VIEWS or OUT:
        M=Matrix.Translation((11.3,-11.3,2.0));d=Vector(SUNV_).normalized();B=M@d.to_track_quat('Z','Y').to_matrix().to_4x4();cost('sun engine',sunengine,B);tube([(8.0,-9.0,-.7),(11.3,-11.3,-.6),(11.3,-11.3,1.9)],.13,'hull',8);tube([(8.0,-9.6,-3.0),(11.3,-11.3,-.6)],.10,'hull',7);tube(curve([(11.3,-11.3,1.6),(10.6,-10.6,.6),(8.6,-9.2,-1.9)],8),.06,'copper',8)
    cost('moon',moon,(72,26,30),8.5)
SUNV_=(-.97,.12,.22) if LOOK=='dusk' else (-.55,-.10,.62)
def people():
    if 'face' in VIEWS:who('italy:welcome',(0,300,0),(0,310));light((.8,301.6,2.2),70,(1,.85,.65),.3)
    who('germany:lapel',(-3.9,-1.2,0),(0,0));who('france:table',(3.95,1.2,0),(0,0));who('turkey:stand',(-.9,-4.1,0),(0,0));who('austria:relax',(-4.5,8.3,0),(-6.5,16))
    if BATH and 'bath' in ','.join(VIEWS) and BATH!='float':pass
if OLD:PARTS=[p for p in PARTS if p[1]!='lk' and p[1]!='cr']+[(prow,'prow')]
else:
    if OUT:
        def crowd():pass
    PARTS=[(hall,'hall'),(gallery,'gallery'),(west,'garden'),(tub,'tub'),(dining,'dining'),(vault,'vault'),(lookB,'lk'),(crowd,'cr') if 0 else (people,'pp'),(shell,'shell'),(hatch,'ht'),(stairs,'st'),(bathroom,'bt'),(under_wings,'uw'),(devices,'dv')]
    def ring():rest()
'''
if os.environ.get('POOL'):  # the second round: wheelpool.py
    KIT=KIT.replace("reg(new('barge',V,F),'hull')","reg(new('barge',V,F),'hullo')").replace("3*m+k,3*m+j))]),m_,smooth=False)","3*m+k,3*m+j))]),m_+'o',smooth=False)").replace("if abs(p.y+.9)<4.9 and abs(p.x)>7:continue","if abs(p.y+.9)<4.9 and abs(p.x)>7 or inwin(p):continue").replace("rivets([at(s)[0]+Vector((0,0,z)) for s in np.arange(.1,L[-1],.28) for z in(-.78,-.90)]","rivets([at(s)[0]+Vector((0,0,z)) for s in np.arange(.1,L[-1],.28) if not inwin(at(s)[0]) for z in(-.78,-.90)]")
    KIT+='\n'+open(os.path.join(HERE,'wheelpool.py')).read()
    if os.environ.get('ROUND')=='5':KIT+='\n'+open(os.path.join(HERE,'wheeldark.py')).read()
    if os.environ.get('ROUND') in('3','4'):KIT+='\n'+open(os.path.join(HERE,'wheelnight.py')).read()+('\n'+open(os.path.join(HERE,'wheelfour.py')).read() if os.environ['ROUND']=='4' else '')
exec(compile(_b,'wheelbuild.py','exec'))
if OLD or OUT:S.view_settings.exposure=.3
exec(open(os.path.join(HERE,'wheelone_views.py')).read())
