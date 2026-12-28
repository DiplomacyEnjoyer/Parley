# Three airships for the rulers of the world, asked for by the owner: one in the sky above the war, a steampunk one in the sky, and one in space, as grand as the Titanic.
# TAKE=zep|zepit|steam|space, or x_zep|x_steam|x_space for the outside (zepit: the same room above Italy, for Machiavelli) [SPP=24] [SIZE=1280] python airships.py view
# Rough test pictures; nothing here is a finished model. Setup as in the README, plus sky.py.
import os
TA=os.environ.get('TAKE','zep');SPACE=TA.endswith('space');os.environ['TAKE']='x_shell' if SPACE else 'garden'
_p=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'periods.py')).read();_i=_p.index('{k:v for k,v in globals().items() if callable(v)}[TK]()');exec(compile(_p[:_i],'periods.py','exec'));TK=TA
def metal(n,c,r,m=.85):mat(n,c,r);MATS[n].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m
metal('copper',(.62,.25,.11),.33);metal('silverc',(.52,.52,.50),.42,.45);mat('creamc',(.74,.70,.60),.75);mat('oxc',(.17,.022,.020),.6);mat('coal',(1,.24,.03),.5,3);mat('dial',(.90,.86,.72),.5,.5);mat('oak2',(.21,.095,.042),.38);mat('sky_',(.75,.85,1),.4,.35);mat('liner',(.018,.020,.026),.35)
SKY=dict(day=1,lat=39.6,lon=13,tilt=0,ratio=.06,tex='sky_eu.jpg',box=(-12,38,34,60),pos='sky_eu.json')
# ---------------------------------------------------------------- parts
def rayhit(c,d,poly):  # from a point inside a convex outline to its edge
    best=1e9
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ex,ey=b[0]-a[0],b[1]-a[1];k=d[0]*ey-d[1]*ex
        if abs(k)<1e-9:continue
        t=((a[0]-c[0])*ey-(a[1]-c[1])*ex)/k;u=((a[0]-c[0])*d[1]-(a[1]-c[1])*d[0])/k
        if t>0 and -1e-6<=u<=1+1e-6:best=min(best,t)
    return c[0]+d[0]*best,c[1]+d[1]*best
def wall_(y,out,hole,c,m,th=.4,n=144):  # an upright wall in the xz plane with one opening
    A=[2*pi*i/n for i in range(n)];o=[rayhit(c,(cos(a),sin(a)),out) for a in A];h=[rayhit(c,(cos(a),sin(a)),hole) for a in A];V=[(x,y,z) for x,z in o]+[(x,y,z) for x,z in h]+[(x,y+th,z) for x,z in h];F=[]
    for i in range(n):j=(i+1)%n;F+=[(i,j,n+j,n+i),(n+i,n+j,2*n+j,2*n+i)]
    return reg(new('wall',V,F),m,smooth=False)
def gear(M,r,m,n=24,w=.12,t=.10,spokes=6):
    pts=[]
    for i in range(n):
        for da,rr in((-.5,r),(-.28,r),(-.18,r+t),(.18,r+t),(.28,r)):a=2*pi*(i+da)/n;pts.append((rr*cos(a),rr*sin(a)))
    k=len(pts);put(slab(pts,0,w,m,0,hole=[(r*.80*cos(2*pi*(i-2)/k),r*.80*sin(2*pi*(i-2)/k)) for i in range(k)]),M);L_(M,[(0,0),(r*.16,0),(r*.16,w*1.3),(0,w*1.3)],m,16)
    for i in range(spokes):put(tube([(0,0,w/2),(r*.84*cos(2*pi*i/spokes),r*.84*sin(2*pi*i/spokes),w/2)],r*.045,m,6),M)
def lattice(a,b,d,m='alu',k=10,r=.022):  # a light lattice girder between two points; d: which way it is deep
    a,b,d=Vector(a),Vector(b),Vector(d);tube([a,b],r,m,6);tube([a+d,b+d],r,m,6)
    for i in range(k):p,q=a.lerp(b,i/k),a.lerp(b,(i+1)/k);tube([p+(d if i%2 else d*0),q+(d*0 if i%2 else d)],r*.6,m,4)
def gauge(M,r=.16):L_(M,[(0,0),(r,0),(r,.07),(r*.86,.08),(r*.86,.055)],'brass',20);L_(M,[(r*.87,.056),(0,.056)],'dial',20);put(tube([(0,0,.062),(r*.6*cos(r*40),r*.6*sin(r*40),.062)],.007,'ink',4),M)
def armch(x,y,a,m='wicker',z=0):
    M=At(x,y,z,a);put(arc(.33,.40,rad(65),rad(295),.05,.72,m,.03,n=18),M);L_(M,[(0,.05),(.33,.05),(.33,.36),(0,.40)],m,20);L_(M,[(0,.38),(.29,.38),(.31,.44),(.26,.49),(0,.50)],'canvas' if m=='wicker' else m,20)
def ps_it(z):  # Machiavelli's pieces: a banner for an army, a sail for a fleet
    if not os.path.exists('/tmp/bld/units_it.json'):return
    K=dict(florence='p1',venice='p7',milan='p5',papacy='white2',naples='p3',austria='p4',france='p2',turks='greent')
    for i,(o,(u,v),c) in enumerate(json.load(open('/tmp/bld/units_it.json'))):
        if i%3==2:continue
        M=Tr((u-.5)*BW,(.5-v)*BD,z-.004)@Rz(20)
        if c in('psa','pal','ven','mar','bar','dal'):L_(M@Matrix.Diagonal((2.2,1,1,1)),[(0,0),(.022,0),(.026,.022),(0,.022)],K[o],14);put(tube([(0,0,.02),(0,0,.12)],.0035,'ebony',5),M);reg(new('sail',[M@Vector(p) for p in((-.035,0,.035),(.05,.004,.045),(.0,.0,.118))],[(0,1,2)]),K[o],smooth=False)
        else:L_(M,[(0,0),(.030,0),(.030,.012),(.012,.020),(.008,.05),(0,.05)],K[o],16);put(tube([(0,0,.02),(0,0,.14)],.0035,'brass',5),M);B_(M,.002,.062,-.0025,.0025,.09,.135,K[o],bev=0)
# ---------------------------------------------------------------- 1: the airship in the sky
def zep():
    global EYE,AT,FV,XP,SUNV,SUNE,SUNC
    n=30;path=[(-5.2,-8.5),(-5.2,-6),(-5.2,-3.5),(-5.2,-1.2)]+[(-5.2*cos(t),1.0+4.1*sin(t)) for t in np.linspace(0,pi,15)]+[(5.2,-1.2),(5.2,-3.5),(5.2,-6),(5.2,-8.5)]
    def off(p,d):x,y=p;q=Vector((x/5.2,max(0,y-1.0)/4.1));q=q.normalized() if q.length>1e-6 else q;return x+q.x*d,y+q.y*d
    slab(path[::-1],-1.07,-.95,'smoked',0);slab([(x*.985,y-.06) for x,y in path][::-1],-.95,-.942,'teak',0);slab(sq(3.6,3.35,6,72),-.95,0,'smoked',.02,2);B_(I4,-3.6,3.6,-8.5,0,-.95,-.004,'smoked',bev=0);[B_(I4,min(s*3.5,s*(4.45-.28*i)),max(s*3.5,s*(4.45-.28*i)),-6.4,-5.0,-.95,-.95+.24*(i+1),'smoked',bev=0) for s in(-1,1) for i in range(3)]
    slab(sq(3.3,3.1,6,72),.008,.02,'navy',0);slab(sq(3.1,2.9,6,72),.02,.026,'creamc',0)
    tube([Vector((*p,.07)) for p in path],.035,'smoked',8);tube([Vector((*p,-.85)) for p in path],.02,'brass',6)
    for a,b in zip(path,path[1:]):
        for k in range(3):p=Vector((*a,-.95)).lerp(Vector((*b,-.95)),k/3);tube([p,p+Vector((0,0,1.02))],.012,'brass',5)
    lv=[(.35,-1.9),(.85,-.7),(1.15,1.0),(1.1,2.3),(.8,3.3)]  # the glass bows out, so you can look straight down past your feet
    for p in path:tube([Vector((*off(p,d),z)) for d,z in spl([(a,b+5) for a,b in lv],3) for z in(z-5,)],.032,'alu',6)
    for d,z in lv:tube([Vector((*off(p,d),z)) for p in path],.03 if z<3 else .07,'alu',6)
    slab([off(p,.85) for p in path][::-1],3.32,3.40,'creamc',0)
    for y in np.arange(-7.5,4.6,1.7):w=5.4*sqrt_(1-max(0,(y-1)/4.6)**2);lattice((-w,y,3.28),(w,y,3.28),(0,0,-.24),k=int(w*4))
    for x in(-2.6,0,2.6):lattice((x,-8.5,3.28),(x,4.5,3.28),(0,0,-.16),k=30,r=.018)
    B_(I4,-6,6,-8.7,-8.5,-.1,3.4,'creamc',bev=0)
    for x,y in((-2.0,-.6),(2.0,-.6),(0,2.2)):globe(x,y,2.62,.11,top=3.1);light((x,y,2.45),16,(1,.82,.58),.2)
    dinner('smoked','ebony')
    for x,y,a in((-4.0,1.8,-40),(-4.3,.4,-75),(4.1,1.7,42),(4.35,.3,78)):armch(x,y,a,z=-.95)
    for x,y in((-4.4,-2.2),(4.4,-2.0)):palm(x,y,1.5,11,1.2,2,-.7);put(lathe([(0,0),(.27,0),(.32,.42),(.28,.36),(0,.36)],'brass'),Tr(x,y,-.95))
    ppl((-2.7,1.2,'p5'),(3.0,-.3,'p1'));person(1.5,4.4,-.95,'p2');person(2.15,4.15,-.95,'p4');light((0,-5,2.8),60,(1,.92,.80),.8)
    EYE,AT,FV=(-.75,-4.3,2.3),(.12,3,1.45),88;XP=.25;SUNV=(-.62,.30,.60);SUNE=4.2;SUNC=(1,.93,.82);SKY.update(lat=36.8,lon=12.4,tilt=16.5)
def zepit():
    global ps_
    ps_=ps_it;zep();SKY.update(lat=39.0,lon=12.2,ratio=.018,tex='sky_it.jpg',box=(4,22,35,49),pos='sky_it.json',tilt=8.0,under=1);MATS and [setattr(nd_,'image',bpy.data.images.load('/tmp/bld/board_it.png')) for nd_ in bpy.data.materials['board'].node_tree.nodes if nd_.name=='BI']
def envelope(L,R,m,m2,k=20,c=(0,0,0),bands=10,rr=.05,sq=1.):  # a long gas envelope, nose towards -x
    prof=[(0,-.5*L),(.16*R,-.495*L),(.42*R,-.46*L),(.72*R,-.38*L),(.93*R,-.26*L),(R,-.10*L),(R,.08*L),(.93*R,.22*L),(.72*R,.35*L),(.40*R,.45*L),(.12*R,.495*L),(0,.5*L)];pr=spl(prof,6);M=Tr(*c)@Matrix.Diagonal((1,1,sq,1))@Ry(90);put(lathe(pr,m,n=k*3),M);f=lambda z:float(np.interp(z,[q[1] for q in pr],[q[0] for q in pr]))
    for i in range(k):a=2*pi*i/k;put(tube([(r*1.002*cos(a),r*1.002*sin(a),z) for r,z in pr[3:-3]],rr,m2,4),M)
    for z in np.linspace(-.44*L,.44*L,bands):put(tube([(f(z)*1.004*cos(a),f(z)*1.004*sin(a),z) for a in np.linspace(0,2*pi,49)],rr*1.5,m2,5),M)
    return f
def fins(x,r,s,m,edge,rot=0,c=(0,0)):
    for i in range(4):
        M=Tr(x,*c)@Rx(90*i+rot)@Tr(0,0,r);o=slab([(-s*.9,0),(s*.7,0),(s*1.0,s*.55),(s*.85,s*1.15),(s*.25,s*1.2)],-.12,.12,m,0);put(o,M@Rx(90));put(tube([(-s*.9,0,0),(s*.25,0,s*1.2),(s*.85,0,s*1.15),(s*1.0,0,s*.55),(s*.7,0,0)],.14,edge,6),M)
def prop(M,r,m='smoked'):
    L_(M,[(0,-.3),(r*.13,-.2),(r*.10,.3),(0,.5)],'brass',12)
    for s in(0,180):put(slab([(0,-.10*r),(r*.5,-.13*r),(r,-.04*r),(r,.06*r),(r*.5,.08*r),(0,.10*r)],-.05,.05,m,0),M@Rz(s+25)@Rx(18))
def deck(x0,x1,w,z0,z1,m='white2',win='win',rail='goldl',step=1.4,frame='smoked'):  # one storey of cabins with a promenade round it
    B_(I4,x0,x1,-w+1.0,w-1.0,z0,z1,m,bev=0);B_(I4,x0-1.0,x1+1.0,-w,w,z0-.18,z0,frame,bev=0)
    for s in(-1,1):
        for x in np.arange(x0+.7,x1-.3,step):B_(I4,x-.36*step,x+.36*step,min(s*(w-1.03),s*(w-.95)),max(s*(w-1.03),s*(w-.95)),z0+.55,z1-.45,win,bev=0)
        for z in(z0+.55,z0+1.05):tube([(x0-1,s*w,z),(x1+1,s*w,z)],.045,rail,5)
        for x in np.arange(x0-1,x1+1.01,step):tube([(x,s*w,z0),(x,s*w,z1)],.05,rail,4)
    for x in(x0-1,x1+1):[tube([(x,-w,z),(x,w,z)],.045,rail,5) for z in(z0+.55,z0+1.05)]
def x_zep():
    f=envelope(128,9.2,'creamc','silverc',22,(0,0,0),15,.045);fins(50,3.4,8.5,'creamc','silverc')
    tube([(-40,0,-9.4),(38,0,-9.0)],.5,'silverc',10);[tube([(x,s*3,-8.2),(x,s*2.6,-11.3)],.12,'silverc',5) for x in np.arange(-30,13,6) for s in(-1,1)]
    deck(-30,10,4.2,-14.0,-11.3);deck(-26,4,3.6,-17.0,-14.2);B_(I4,-31.4,11.4,-4.4,4.4,-11.4,-11.15,'smoked',bev=0)
    L_(Tr(-31.5,0,-14.1),[(0,-2.6),(1.6,-2.3),(2.9,-1.2),(3.4,.3),(3.3,1.6),(2.6,2.8)],'win',20);[tube([(-31.5+r*cos(a)*1.02,r*sin(a)*1.02,-14.1+z) for r,z in((.1,-2.65),(1.6,-2.35),(2.9,-1.2),(3.4,.3),(3.3,1.6),(2.6,2.8))],.09,'alu',5) for a in np.linspace(0,2*pi,17)[:-1]]
    for x,y,m in((-29.6,-3.8,'p1'),(-10,-3.9,'p2'),(-8.9,-3.8,'p6'),(3,-3.8,'p5')):stick(Vector((x,y,-14)),m,1.)
    for x in(-34,28):
        for s in(-1,1):
            M=Tr(x,s*10.5,-5.5);put(lathe(spl([(0,-2.6),(.8,-2.0),(1.05,0),(.8,1.8),(0,2.5)],4),'silverc',n=18),M@Ry(90));[tube([(x+d,s*10.2,-5.2),(x+d,s*7.6,-3.4)],.10,'silverc',5) for d in(-1,1)];prop(M@Tr(2.9,0,0)@Ry(90),2.9)
    cam((-66,-108,20),(-10,0,-12),52,0,.20,sun=(-.60,-.45,.62),se=4.4);SKY.update(lat=36.6,lon=4.5,tilt=4)
# ---------------------------------------------------------------- 2: the steampunk airship
def steam():
    global EYE,AT,FV,XP,SUNV,SUNE,SUNC
    W,Y0,Y1=6.2,-8.5,6.4;sec=[(W,0),(W,2.8)]+[(W*cos(t),2.8+4.6*sin(t)) for t in np.linspace(0,pi,33)[1:-1]]+[(-W,2.8),(-W,0)];c=(0,3.55);R=3.35;hole=[(R*cos(t),c[1]+R*sin(t)) for t in np.linspace(0,2*pi,97)[:-1]]
    V=[(x,y,z) for y in(Y0,Y1) for x,z in sec];n=len(sec);reg(new('hullin',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]),'oak2');B_(I4,-W,W,Y0,Y1+.4,-.3,0,'smoked',bev=0);B_(I4,-W,W,Y0-.2,Y0,0,7.6,'oak2',bev=0);slab(ring_o(3.6),0,.014,'ox',0);slab(ring_o(3.3),0,.018,'navy',0)
    wall_(Y1,sec,hole,c,'copper');M=Tr(0,Y1-.04,c[1])@Rx(90)
    for r,t in((R+.12,.10),(R+1.05,.05)):put(tube([(r*cos(a),r*sin(a),.02) for a in np.linspace(0,2*pi,73)],t,'brass',8),M) if r<4 else None
    rivets([M@Vector((q*cos(a),q*sin(a),.03)) for q in(R+.34,) for a in np.linspace(0,2*pi,61)[:-1]],r=.045);rivets([Vector((s*x,Y1-.03,z)) for s in(-1,1) for x in(4.7,5.9) for z in np.arange(.2,3.6,.3)],r=.04)
    for i in range(12):a=2*pi*i/12;put(tube([(.95*cos(a),.95*sin(a),-.2),(R*cos(a),R*sin(a),-.2)],.035,'iron',6),M)  # the window is a great gear
    put(tube([(2.3*cos(a),2.3*sin(a),-.2) for a in np.linspace(0,2*pi,61)],.03,'iron',6),M);gear(M@Tr(0,0,-.28),.95,'brass',28,.14,.10,6)
    for y in(-7,-4.6,-2.2,.2,2.6,5.0):
        tube([Vector((x*.985,y,z)) for x,z in sec],.10,'iron',8);rivets([Vector((x*.965,y,z)) for x,z in sec[1:-1]],r=.035)
    for s in(-1,1):  # a boiler on each side, with its fire door
        L_(Tr(s*4.75,4.3,0),[(0,0),(.95,0),(.95,.12),(.86,.16),(.86,2.5),(.70,2.95),(.35,3.2),(.22,3.3),(.22,6.0)],'copper',32);[L_(Tr(s*4.75,4.3,z),[(.86,-.06),(.92,-.05),(.92,.05),(.86,.06)],'brass',32) for z in(.5,1.5,2.45)]
        M2=Matrix.Translation((s*4.2,3.63,.95))@Rz(s*38 if s<0 else 38)@Rx(90);L_(M2,[(.34,0),(.34,.10),(.26,.12),(.24,.06)],'iron',22);L_(M2,[(.25,.07),(0,.07)],'coal',22);light((s*3.6,2.9,.9),26,(1,.38,.10),.2);gauge(M2@Tr(0,.85,.05),.19);gauge(M2@Tr(s*.42,.62,.0),.12)
        for z,q,m in((3.0,.10,'copper'),(3.35,.07,'brass'),(2.72,.05,'copper')):tube([(s*(W-.24),Y0,z),(s*(W-.24),3.0,z),(s*(W-.5),3.6,z),(s*5.0,4.0,z)],q,m,10);[L_(Tr(s*(W-.24),y,z)@Rx(90),[(q,-.06),(q+.05,-.05),(q+.05,.05),(q,.06)],'brass',12) for y in(-6,-3.4,-1,1.4)]
        for y,r,z in((-1.0,.62,1.75),(-.02,.40,1.45),(-3.3,.75,1.7)):gear(Matrix.Translation((s*(W-.06),y,z))@Rz(-s*90)@Rx(90)@Tr(0,0,-.0),r,'brass' if r<.7 else 'iron',int(r*36),.10,.07)
        [gauge(Matrix.Translation((s*(W-.05),y,2.25))@Rz(-s*90)@Rx(90),r) for y,r in((1.3,.20),(1.8,.15),(2.2,.12))]
        armch(s*3.9,.9,s*40+0,'leather');armch(s*4.2,-.5,s*80,'leather')
    dinner('ebony','iron',seat='leather')
    for x,y in((-1.9,-.8),(1.9,-.8),(0,2.1)):globe(x,y,3.3,.13,top=7);light((x,y,3.1),70,(1,.68,.36),.25)
    light((0,-5,3.6),130,(1,.72,.42),.8);ppl((-2.7,1.4,'p7'),(2.75,1.6,'p6'),(.5,4.6,'p4'));EYE,AT,FV=(-.8,-5.5,2.2),(.10,3,2.75),88;XP=.85;SUNV=(.42,.80,.30);SUNE=5.;SUNC=(1,.55,.26);SKY.update(day=0,lat=38.5,lon=12.4,tilt=25)
def x_steam():
    for s in(-1,1):envelope(84,7.2,'oxc','brass',14,(0,s*6.6,9),11,.10)
    prof=spl([(0,-31),(.9,-28.5),(2.9,-22),(4.6,-12),(5.0,0),(4.8,12),(3.6,21),(2.2,24.5),(0,25)],5);M=Tr(0,0,-8)@Matrix.Diagonal((1,1,.85,1))@Ry(90);L_(M,prof,'oak2',40);[L_(M,[(r*1.02,z),(r*1.02,z+.5)],'brass',40) for r,z in prof[4:-4:3]]
    rr=lambda x:float(np.interp(x,[z for _,z in prof],[r for r,_ in prof]))
    for z in(-1.4,.3):
        for x in np.arange(-21,20,1.7):q=sqrt_(rr(x)**2-(z/.85)**2);M2=Tr(x,-q,-8+z)@Rx(90);L_(M2,[(.38,0),(.38,.12),(.52,.12),(.52,-.1)],'brass',14);L_(M2,[(.38,.06),(0,.06)],'win',14)
    deck(-15,14,4.6,-4.6,-2.2,'oak2',rail='brass');deck(-11,8,3.6,-2.0,.2,'oak2',rail='brass')
    for x in np.arange(-18,19,6):
        for s in(-1,1):tube([(x,s*4.6,-4.6),(x*1.15,s*9.5,3.4)],.09,'brass',5);tube([(x,s*4.6,-4.6),(x*1.15+3,s*3.4,3.2)],.06,'iron',4)
    for x in(13.5,17.0):tube([(x,-1.5,-4),(x+1,-1.5,-1.0),(x+1.6,-10,-1.0),(x+2.2,-14.2,.5),(x+2.2,-14.6,3.6)],.75,'copper',14);SMK.append((Vector((x+2.2,-14.6,3.4)),15))
    for s in(-1,1):  # paddle fans, driven by gears
        M3=Matrix.Translation((21,s*5.4,-8.2))@Rz(180 if s>0 else 0)@Rx(90);gear(M3,2.6,'brass',30,.4,.35,8);gear(M3@Tr(3.9,1.6,.1),1.5,'copper',18,.35,.3,5);gear(M3@Tr(-3.6,1.9,.1),1.1,'iron',14,.35,.28,5)
        prop(Matrix.Translation((44,s*6.6,9))@Ry(90),5.2,'copper')
    tube([(-29,0,-8),(-36,0,-6.6),(-40,0,-5.4)],lambda t:.7-.6*t,'brass',10);[fins(33,3.0,5.2,'oxc','brass',45,(s*6.6,9)) for s in(-1,1)]
    for x,m in((-14,'p7'),(-6,'p1'),(5,'p5')):stick(Vector((x,-4.1,-4.6)),m,1.)
    cam((-46,-82,15),(-3,0,-5),54,0,.55,sun=(-.75,-.45,.30),se=4.6,sc=(1,.60,.32));SKY.update(day=0,lat=36.6,lon=5,tilt=5)
# ---------------------------------------------------------------- 3: the airship in space
def space():
    global EYE,AT,FV,EL,XP,SUNV,SUNE,SUNC
    W,Y0,Y1,H,w,zs=8.2,-9,8.2,8.8,4.1,3.0;out=[(W,0),(W,H),(-W,H),(-W,0)];hole=[(w,.35)]+[(w*cos(t),zs+w*sin(t)) for t in np.linspace(0,pi,49)]+[(-w,.35)]
    wall_(Y1,out,hole,(0,3.0),'oak2',.5,240);B_(I4,-W,W,Y0,Y1+.5,-.3,0,'white2',bev=0);B_(I4,-W,W,Y0-.2,Y0,0,H,'oak2',bev=0);[B_(I4,min(s*W,s*(W+.2)),max(s*W,s*(W+.2)),Y0,Y1,0,H,'oak2',bev=0) for s in(-1,1)]
    for i in range(-7,8):  # white floor with black lozenges
        for j in range(-8,8):L_(Tr(i*1.1,j*1.1,0),[(.55,0),(.55,.004),(0,.004)],'blackl',4)
    slab(ring_o(3.7),.004,.016,'oxc',0);slab(ring_o(3.45),.004,.020,'ox',0);tube([(x,Y1-.03,z) for x,z in hole+hole[:1]],.13,'goldl',10)
    for x in(-2.05,0,2.05):tube([(x,Y1+.2,.35),(x,Y1+.2,zs+sqrt_(w*w-x*x))],.05,'goldl',6)
    tube([(-w,Y1+.2,zs),(w,Y1+.2,zs)],.05,'goldl',6);tube([(2.05*cos(t),Y1+.2,zs+2.05*sin(t)) for t in np.linspace(0,pi,25)],.045,'goldl',6)
    R=3.9;k=72;V=[(x,y,H-.6) for x,y in ring_o(R,k)]+[(*rayhit((0,0),(cos(2*pi*i/k),sin(2*pi*i/k)),[(W,Y0),(W,Y1),(-W,Y1),(-W,Y0)]),H-.6) for i in range(k)];reg(new('ceil',V,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]),'white2',smooth=False)
    lathe([(R,H-.62),(R+.12,H-.75),(R+.35,H-.70),(R+.40,H-.60)],'goldl',n=64);DR=lambda a,e:Vector((R*cos(e)*cos(a),R*cos(e)*sin(a),H-.6+2.4*sin(e)))  # the glass dome
    [tube([DR(a,e) for e in np.linspace(0,1.45,12)],.05,'goldl',5) for a in np.linspace(0,2*pi,25)[:-1]];[tube([DR(a,e) for a in np.linspace(0,2*pi,49)],.045,'goldl',5) for e in(.35,.75,1.1,1.45)];lathe([(R*cos(e)*1.01,H-.58+2.43*sin(e)) for e in np.linspace(0,pi/2,14)],'sky_',n=48)
    for s in(-1,1):
        B_(I4,min(s*5.7,s*W),max(s*5.7,s*W),Y0,Y1,3.55,3.80,'oak2',bev=0);B_(I4,min(s*5.62,s*5.70),max(s*5.62,s*5.70),Y0,Y1,3.52,3.84,'goldl',bev=0)
        def bal(a,b):  # a balustrade between two points
            a,b=Vector(a),Vector(b);L=(b-a).length;tube([a+Vector((0,0,.98)),b+Vector((0,0,.98))],.06,'oak2',8);tube([a+Vector((0,0,.10)),b+Vector((0,0,.10))],.03,'goldl',6)
            for i in range(int(L/.42)+1):
                p=a.lerp(b,min(1,i*.42/L));tube([p+Vector((0,0,.0)),p+Vector((0,0,.96))],.02,'blackl',5)
                if i%2==0:p=p+Vector((0,0,.52));tube([p+(b-a).normalized()*.13*cos(t)+Vector((0,0,.24*sin(t))) for t in np.linspace(0,2*pi,13)],.016,'goldl',4)
        bal((s*5.72,Y0,3.8),(s*5.72,7.0,3.8))
        N=20;x0,x1=sorted((s*4.3,s*5.65))  # the stairs come down along both sides
        for i in range(N):z=3.8*(N-i)/N;y=6.9-6.3*i/N;B_(I4,x0,x1,y-.33,y,0 if i>N-4 else z-.42,z,'oak2',bev=0);B_(I4,x0+.2,x1-.2,y-.335,y+.0,z,z+.012,'ox',bev=0)
        B_(I4,x0,x1,6.9,Y1,3.55,3.8,'oak2',bev=0);bal((s*4.3,6.9,3.8),(s*4.3,.6,.0));tube([(s*4.3,.55,0),(s*4.3,.55,1.25)],.10,'oak2',12);globe(s*4.3,.55,1.48,.16);light((s*4.0,.3,1.5),26,(1,.76,.46),.2)
        for y in(-7.5,-4.2,-.9,2.4,5.7):L_(Tr(s*6.0,y,0),[(.26,0),(.26,.12),(.19,.18),(.17,3.2),(.25,3.4),(.25,3.55)],'white2',20);globe(s*7.9,y+1.6,2.5,.11);light((s*7.4,y+1.6,2.4),22,(1,.74,.42),.2);globe(s*7.9,y+1.6,5.8,.11);light((s*7.3,y+1.6,5.7),26,(1,.74,.42),.2)
        for y in np.arange(-8,8,1.65):
            for z0,z1 in((.35,2.0),(4.2,7.6)):B_(I4,min(s*(W-.03),s*W),max(s*(W-.03),s*W),y-.62,y+.62,z0,z1,'smoked',bev=0);tube([(s*(W-.04),y+a,b) for a,b in((-.62,z0),(.62,z0),(.62,z1),(-.62,z1),(-.62,z0))],.022,'goldl',4)
        palm(s*3.55,6.6,1.9,13,1.5,3);tub_(s*3.55,6.6,.42,.5)
    for r,z,n in((1.25,5.5,14),(.75,5.95,8)):
        tube([(r*cos(t),r*sin(t),z) for t in np.linspace(0,2*pi,41)],.035,'goldl',6)
        for i in range(n):a=2*pi*i/n;globe(r*cos(a),r*sin(a),z+.13,.075);tube([(r*cos(a),r*sin(a),z),(0,0,z+1.0)],.010,'goldl',4)
    tube([(0,0,6),(0,0,H+1.6)],.035,'goldl',6);light((0,0,5.0),420,(1,.78,.50),1.);light((0,-5,5),260,(1,.78,.52),1.)
    dinner('smoked','ebony',seat='leather',wood='smoked');ppl((-2.7,1.3,'p2'),(2.8,1.6,'p4'),(.5,6.9,'p6'));person(-6.3,1.8,3.8,'p1');person(6.3,3.4,3.8,'p7');EYE,AT,FV=(-.9,-7.4,2.35),(.12,3,3.2),88;EL=-11;XP=.35
def x_space():
    f=envelope(132,12.5,'silverc','goldl',18,(0,0,9),13,.10)
    for i in range(2):  # lit gallery along the side of the envelope
        for x in np.arange(-46,44,2.0):
            for s in(-1,1):a=rad(-14-9*i);r=f(x)*1.005;p=Vector((x,s*r*cos(a),9+r*sin(a)));q=p-Vector((x,0,9));M=Matrix.Translation(p)@q.to_track_quat('Z','Y').to_matrix().to_4x4();L_(M,[(.42,.0),(.42,.12),(.58,.12),(.58,-.1)],'brass',12);L_(M,[(.42,.05),(0,.05)],'win',12)
    prof=spl([(0,-40),(.5,-37),(2.2,-30),(4.4,-19),(5.4,-4),(5.4,14),(4.6,26),(3.0,31),(0,32)],5);M=Tr(0,0,-13.5)@Matrix.Diagonal((1,1,.9,1))@Ry(90);L_(M,prof,'liner',44);rr=lambda x:float(np.interp(x,[z for _,z in prof],[r for r,_ in prof]))  # the liner hung beneath
    tube([(x,-rr(x)*1.0,-13.3) for x in np.linspace(-36,29,40)],.16,'goldl',6)
    for z in(-3.0,-1.6,1.4):
        for x in np.arange(-31,27,1.3):
            q=rr(x)**2-(z/.9)**2
            if q>.4:L_(Tr(x,-sqrt_(q),-13.5+z)@Rx(90),[(.27,.06),(0,.06)],'win',10);L_(Tr(x,-sqrt_(q),-13.5+z)@Rx(90),[(.27,-.05),(.27,.09),(.36,.09),(.36,-.05)],'brass',10)
    for x0,x1,w_,z in((-24,24,5.3,-10.6),(-20,20,4.7,-8.2),(-15,15,4.0,-5.8)):deck(x0,x1,w_,z,z+2.2,step=1.3)
    for x in(-27,):L_(Tr(x+1.5,0,-10.4),[(2.6,0),(2.6,.9),(2.2,2.0),(1.2,2.9),(0,3.2)],'win',24);[tube([(x+1.5+r*1.02*cos(a),r*1.02*sin(a),-10.4+z) for r,z in((2.6,0),(2.6,.9),(2.2,2.0),(1.2,2.9),(0,3.2))],.08,'goldl',4) for a in np.linspace(0,2*pi,17)[:-1]]
    for i,x in enumerate((-9,-2,5,12)):[tube([(x,s*3.0,-4),(x+3.4,s*9.6,-1.0),(x+7.5,s*12.0,2.6)],.95,'goldl',16) for s in(-1,1)];[tube([(x+7.0,s*11.75,2.2),(x+7.9,s*12.2,2.95)],1.0,'liner',16) for s in(-1,1)]  # its four funnels, swept back to either side
    fins(50,4.2,11,'silverc','goldl',45,(0,9))
    for i in range(6):a=2*pi*i/6;t=Tr(64,3.0*cos(a),9+3.0*sin(a))@Ry(90);L_(t,[(.5,-3),(.9,0),(1.5,2.6),(1.35,2.6)],'brass',16);L_(t,[(1.3,2.3),(0,2.3)],'gas',16)
    for x,m in((-22,'p1'),(-20.5,'p4'),(3,'p2')):stick(Vector((x,-4.9,-10.6)),m,1.)
    cam((-80,-118,24),(-6,0,-1.0),54,-25,1.05,se=2.4,sc=(.80,.86,1));light((-50,-75,26),62000,(1,.82,.62),8)
SMK=[]
{k:v for k,v in globals().items() if callable(v)}[TA]()
if SPACE:exec(compile(_p[_i:].split('\n',1)[1],'periods.py','exec'));raise SystemExit
# ---------------------------------------------------------------- the land, the sky and the smoke
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print(TA,'TRIANGLES',sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(dg).data.polygons))
DAY=SKY['day'];HZ=(.55,.69,.86) if DAY else (.95,.42,.17);TOP=(.055,.19,.52) if DAY else (.075,.085,.24);h=400.;R=h/SKY['ratio'];E0=Vector(EYE);la0,lo0=rad(SKY['lat']),rad(SKY['lon'])
up_=Vector((cos(la0)*cos(lo0),cos(la0)*sin(lo0),sin(la0)));ea=Vector((-sin(lo0),cos(lo0),0));no=up_.cross(ea);TI=Matrix.Rotation(rad(SKY['tilt']),3,'X');dip=math.degrees(math.acos(1/(1+SKY['ratio'])))-SKY['tilt'];far=math.sqrt(2*h*R)
def geo(lo,la,z=0.):v=Vector((cos(la)*cos(lo),cos(la)*sin(lo),sin(la)));return E0+TI@(Vector((v.dot(ea),v.dot(no),v.dot(up_)))*(R+z)-Vector((0,0,R+h)))
def shade(name,img,alpha,tint=(1,1,1),k=1.):  # a picture that shines by itself and fades into the haze with distance
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();ou=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');cd=N.new('ShaderNodeCameraData');mr=N.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=.30*far;mr.inputs[2].default_value=1.06*far;mr.inputs[4].default_value=.98 if not alpha else .7;L.new(cd.outputs['View Distance'],mr.inputs[0]);q=N.new('ShaderNodeMix');q.data_type='RGBA';L.new(mr.outputs[0],q.inputs[0]);q.inputs[7].default_value=(*HZ,1);q.inputs[6].default_value=(*HZ,1)
    if img:
        t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);t.extension='EXTEND' if not alpha else 'CLIP';u=N.new('ShaderNodeMix');u.data_type='RGBA';u.blend_type='MULTIPLY';u.inputs[0].default_value=1;L.new(t.outputs[0],u.inputs[6]);u.inputs[7].default_value=(*tint,1);L.new(u.outputs[2],q.inputs[6])
    L.new(q.outputs[2],em.inputs[0]);em.inputs[1].default_value=k
    if alpha:tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(t.outputs[1],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(em.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],ou.inputs[0])
    else:L.new(em.outputs[0],ou.inputs[0])
    return m
def sheet(name,V,F,UV,m):o=new(name,V,F);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([UV[l.vertex_index] for l in o.data.loops],np.float32).ravel());o.data.materials.append(m);o.visible_shadow=False;return o
a0,a1,b0,b1=SKY['box'];nx,ny=150,100;G=(1.,1.,1.) if DAY else (.66,.44,.40)
sheet('land',[geo(rad(a0+(a1-a0)*i/nx),rad(b0+(b1-b0)*j/ny)) for j in range(ny+1) for i in range(nx+1)],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],[(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)],shade('land','/tmp/bld/'+SKY['tex'],False,G))
if SKY.get('under'):  # the rest of Europe around the sharper picture of Italy
    a0,a1,b0,b1=(-12,38,34,60);sheet('land2',[geo(rad(a0+(a1-a0)*i/nx),rad(b0+(b1-b0)*j/ny),-3) for j in range(ny+1) for i in range(nx+1)],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],[(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)],shade('land2','/tmp/bld/sky_eu.jpg',False,G))
K=[];F=[];n=120  # what lies beyond the picture is lost in the haze
for j in range(31):
    for i in range(n):t=.02+.40*j/30;a=2*pi*i/n;K.append(E0+TI@(Vector((sin(t)*cos(a),sin(t)*sin(a),cos(t)))*(R-9)-Vector((0,0,R+h))))
sheet('beyond',K,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(30) for i in range(n)],[(0,0)]*len(K),shade('beyond',None,False))
sm=[shade('smoke%d'%k,'/tmp/bld/smoke_%d.png'%k,True,(1,1,1) if DAY else (1.25,.72,.55)) for k in range(4)];r_=np.random.default_rng(6)
def column(p,u,s,k):r=(p-E0).cross(u).normalized();sheet('col',[p-r*s*.12,p+r*s*.38,p+r*s*.38+u*s,p-r*s*.12+u*s],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],sm[k%4])
for i,(lo,la) in enumerate(json.load(open('/tmp/bld/'+SKY['pos']))):p=geo(rad(lo),rad(la));column(p,(geo(rad(lo),rad(la),10)-p).normalized(),h*r_.uniform(.16,.42)*(1.3 if SKY['ratio']<.03 else 1),i)
for i,(p,s) in enumerate(SMK):column(p,Vector((.35,0,1)).normalized(),s,i)
su=bpy.data.lights.new('sun','SUN');su.energy=SUNE or 4.4;su.color=SUNC or (1,.95,.86);su.angle=.02;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=Vector(SUNV).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sx.inputs[0]);cr=N.new('ShaderNodeValToRGB');mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=-sin(rad(dip));mr.inputs[2].default_value=1.;L.new(sx.outputs[2],mr.inputs[0]);L.new(mr.outputs[0],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=0;e[0].color=(*HZ,1);e[1].position=.50;e[1].color=(*TOP,1);q=e.new(.12);q.color=(.27,.47,.78,1) if DAY else (.62,.27,.24,1);L.new(cr.outputs[0],N['Background'].inputs[0]);N['Background'].inputs[1].default_value=.95
for p,en,c,q in LIGHTS:l=bpy.data.lights.new('l','POINT');l.energy=en;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p;o.visible_camera=False
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=24;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));X=int(os.environ.get('SIZE',1280));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=XP
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=40000;co.location=EYE;c.angle=rad(FV);co.rotation_euler=(Vector(AT)-Vector(EYE)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/p_%s.png'%TA;bpy.ops.render.render(write_still=True)
