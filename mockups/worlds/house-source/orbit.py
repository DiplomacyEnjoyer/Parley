# Three different stations above the same war. SCENE=raft|night|hold python orbit.py 0
import os,json
_s=open('/tmp/bld/station.py').read();exec(compile(_s[:_s.index('# ================= the hall')],'station.py','exec'))
_b=_s.index('def beam(');exec(_s[_b:_s.index('sp=lambda',_b)]);sp=lambda p,k=6:spl(p,k)
_h=open('/tmp/bld/hall.py').read();exec(_h[_h.index('for k,c in((\'p1\''):_h.index('def cushion')]);exec(_h[_h.index('def ND(a'):_h.index('BZ=3.05')]);exec(_h[_h.index('def board('):_h.index('z=TZ+.872')])
SC=os.environ.get('SCENE','raft');BW,BD=3.40,3.12;LIGHTS=[];rng=np.random.default_rng(5)
Rx=lambda a:Matrix.Rotation(rad(a),4,'X');Rz=lambda a:Matrix.Rotation(rad(a),4,'Z');At=lambda x,y,z=0,a=0:Matrix.Translation((x,y,z))@Rz(a)
B_=lambda M,*q,**k:put(box(*q,**k),M);L_=lambda M,p,m,n=24:put(lathe(p,m,n=n),M)
def light(p,e,c=(1,.74,.46),q=.2):LIGHTS.append((p,e,c,q))
def table(M,m1='walnut',m2='oak',legs=True):
    put(slab(sq(BW/2+.18,BD/2+.18,7,72),.74,.88,m1,.05,3,hole=sq(BW/2-.008,BD/2-.008,30,72)),M);put(slab(sq(BW/2+.04,BD/2+.04,30,40),.76,.82,m1,0),M);board([M@Vector((x,y,.872)) for x,y in((-BW/2,-BD/2),(BW/2,-BD/2),(BW/2,BD/2),(-BW/2,BD/2))])
    if legs:
        for x in(-1.4,1.4):
            for y in(-1.25,1.25):put(tube([(x,y,.76),(x*1.06,y*1.06,0)],lambda t:.06-.02*t,m2,10),M)
def tubman(M,cap='coral'):  # the same old man, up to his chest in a bath
    oldman(M@Matrix.Translation((0,0,-.55)));figure([('e',(0,.03,.98),(.128,.138,.105))],cap,.01,.014,M)
# ======================================================================== 1: a living room that has come loose
if SC=='raft':
    mat('rug1',(.36,.055,.045),.95);mat('rug2',(.62,.42,.18),.95);mat('rug3',(.04,.09,.16),.95);mat('sofa',(.10,.20,.17),.9);mat('sofa2',(.50,.24,.09),.9);mat('booth',(.55,.035,.025),.4);mat('teal',(.05,.22,.24),.5)
    # a piece of floor, sawn out of a house: boards on top, joists and torn edge below
    y=-5.2
    while y<4.6:
        w=.17;half=5.0*math.sqrt(max(.05,1-((y+.2)/5.6)**4))+rng.uniform(-.22,.22);B_(Matrix(),-half,half+rng.uniform(-.2,.2),y,y+w-.006,-.05,0,'oak' if rng.random()<.8 else 'walnut',bev=.006,seg=1);y+=w
    for x in np.arange(-4.4,4.5,.62):h=4.9*math.sqrt(max(.05,1-(x/5.2)**4));B_(Matrix(),x-.04,x+.04,-h-.3,h-.55,-.28,-.05,'walnut',bev=0)
    put(slab(sq(2.9,2.55,9,48),0,.014,'rug1',0),At(0,-1.1));put(slab(sq(2.68,2.33,9,48),.012,.018,'rug2',0),At(0,-1.1));put(slab(sq(2.6,2.25,9,48),.014,.022,'rug3',0),At(0,-1.1));put(slab(sq(2.25,1.9,9,48),.016,.026,'rug1',0),At(0,-1.1))
    table(At(0,-1.1,.02))
    def sofa(M,w,m):
        for a in((-w/2,w/2,-.45,.45,.10,.30),):B_(M,*a,m,bev=.05,seg=3)
        n=round(w/.75)
        for i in range(n):x0=-w/2+.16+i*(w-.32)/n;B_(M,x0,x0+(w-.32)/n-.01,-.30,.46,.29,.47,m,bev=.07,seg=3);B_(M,x0,x0+(w-.32)/n-.01,-.46,-.20,.44,.90,m,bev=.09,seg=3)
        for s in(-1,1):B_(M,min(s*(w/2-.18),s*w/2),max(s*(w/2-.18),s*w/2),-.48,.46,.10,.62,m,bev=.08,seg=3)
        for x in(-w/2+.1,w/2-.1):
            for y in(-.36,.36):L_(M@Matrix.Translation((x,y,0)),[(0,0),(.022,0),(.03,.11),(0,.11)],'walnut',8)
    sofa(At(-1.55,3.05,0,12),2.3,'sofa');sofa(At(1.75,2.95,0,-14),1.7,'sofa2')
    for x,y,z,a,m in((-2.35,2.80,.66,20,'coral'),(-.95,3.10,.66,2,'linen'),(2.2,2.75,.66,-22,'teal')):o=pillow(.24,.12,m,8);o.matrix_world=At(x,y,z,a)@Rx(-14)
    def lamp(x,y,h=1.65,m='linen'):L_(At(x,y),fillet([(0,0),(.15,0),(.15,.02),(.015,.04),(.012,h),(0,h)],.01),'brass',16);L_(At(x,y),[(.23,h-.05),(.14,h+.24),(.135,h+.24),(.225,h-.05)],m,28);L_(At(x,y,h+.06),[(sin(t)*.05,-cos(t)*.05) for t in np.linspace(0,pi,7)],'globe',10);light((x,y,h+.0),26,q=.12)
    lamp(-3.15,2.55);lamp(3.35,-2.3);lamp(-3.6,-2.9,1.55)
    # shelves with nothing behind them, a telly, plants, a door that leads nowhere
    M=At(-4.0,-2.6,0,-78)
    B_(M,-1.0,1.0,-.16,.16,0,.08,'walnut');[B_(M,-1.0,1.0,-.16,.16,z,z+.03,'walnut',bev=.004,seg=1) for z in(.50,.92,1.34,1.76,2.10)];[B_(M,x-.02,x+.02,-.16,.16,0,2.13,'walnut',bev=.004,seg=1) for x in(-.98,0,.98)]
    for z in(.08,.53,.95,1.37,1.79):
        x=-.92
        while x<.90:
            w=rng.uniform(.025,.055)
            if rng.random()<.8 and abs(x)>.03:B_(M,x,x+w-.003,-.12,.10,z,z+rng.uniform(.20,.29),['coral','linen','fabric','walnut','zell','plaster'][rng.integers(6)],bev=0)
            x+=w
    M=At(3.55,.55,0,68);B_(M,-.45,.45,-.22,.22,.0,.5,'walnut');B_(M,-.36,.36,-.24,.22,.52,1.10,'plaster',bev=.06,seg=3);B_(M,-.30,.20,-.255,-.235,.58,1.04,'cyanscreen' if 'cyanscreen' in MATS else 'dots',bev=.04,seg=2);tube([M@Vector((0,0,1.1)),M@Vector((-.25,0,1.6))],.006,'brass',5);tube([M@Vector((0,0,1.1)),M@Vector((.22,0,1.55))],.006,'brass',5)
    pot(-3.55,1.45,.30,.36);leafy(-3.55,1.45,.30,20,.70,.09,.50,81);pot(3.95,-1.1,.24,.28,'zell');leafy(3.95,-1.1,.22,16,.45,.07,.25,83,'leaf3')
    M=At(2.9,-4.15,0,-14)
    for a in((-.55,-.46,-.07,.07,0,2.16),(.46,.55,-.07,.07,0,2.16),(-.55,.55,-.07,.07,2.07,2.16)):B_(M,*a,'plaster',bev=.01,seg=1)
    D=M@Matrix.Translation((-.46,0,0))@Rz(38);B_(D,0,.90,-.02,.02,.01,2.06,'booth',bev=.01,seg=1);L_(D@Matrix.Translation((.83,-.05,1.02)),[(sin(t)*.03,-cos(t)*.03) for t in np.linspace(0,pi,7)],'brass',10)
    for (x,y),m,a in(((2.6,-1.9),'p2',0),((-2.35,-.6),'p5',0),((3.0,1.2),'p7',0),((-1.0,3.0),'p1',0)):person(x,y,a,m,.0 if m!='p1' else .02,m=='p1')
    # little islands that have drifted off: a bath, a bus stop, a telephone box. Lock one and it floats further away
    def island(M,rx,ry,top,seed):
        q=np.random.default_rng(seed);n=26;pts=[(rx*cos(2*pi*i/n)*q.uniform(.9,1.06),ry*sin(2*pi*i/n)*q.uniform(.9,1.06)) for i in range(n)];put(slab(pts,-.14,0,top,.02,1),M);V=[M@Vector((x*.95,y*.95,-.13)) for x,y in pts]+[M@Vector((x*.55,y*.55,-.55+q.uniform(-.2,.1))) for x,y in pts]+[M@Vector((0,0,-1.0))];F=[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]+[(n+i,2*n,n+(i+1)%n) for i in range(n)];o=new('und',V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free();reg(o,'stone',smooth=False)
    M=At(-4.3,7.6,1.25,152);island(M,1.7,1.35,'tile2',1);T=M@Matrix.Translation((0,0,.12));TT=T@Matrix.Diagonal((1.35,.78,1,1));L_(TT,fillet([(0,0),(.42,.0),(.58,.25),(.62,.60),(.66,.62),(.60,.63),(.54,.30),(0,.10)],.03),'white',40);L_(TT,[(.575,.50),(0,.50)],'aqua',36)
    for i in range(26):a,b=rng.uniform(0,6.28),.5*rng.random()**.5;o=lathe([(sin(t),-cos(t)) for t in np.linspace(0,pi,7)],'puff',n=9);o.matrix_world=TT@Matrix.Translation((b*cos(a),b*sin(a),.51))@Matrix.Diagonal((.06*rng.uniform(.6,1.3)/1.35,.06/.78,.04,1))
    tubman(T@Matrix.Translation((-.34,0,-.04))@Rz(-90));light(tuple(M@Vector((.6,-.9,1.6))),16)
    M=At(5.4,8.2,.75,20);island(M,1.7,1.0,'stone',2)
    for x in(-1.0,1.0):tube([M@Vector((x,.45,0)),M@Vector((x,.45,2.15))],.035,'steel',8)
    B_(M,-1.25,1.25,-.35,.62,2.14,2.21,'booth');B_(M,-.95,.95,.42,.46,.55,2.0,'aqua');B_(M,-.75,.75,-.02,.36,.42,.48,'walnut');[B_(M,x-.03,x+.03,0,.34,0,.42,'steel') for x in(-.6,.6)];oldman(M@Matrix.Translation((.28,.20,0))@Rz(180));light(tuple(M@Vector((0,-.1,2.0))),14)
    M=At(.9,10.6,2.0,188);island(M,.95,.95,'walnut',3)
    for x in(-.42,.42):
        for y in(-.42,.42):B_(M,x-.05,x+.05,y-.05,y+.05,0,2.3,'booth')
    B_(M,-.5,.5,-.5,.5,0,.16,'booth');B_(M,-.52,.52,-.52,.52,2.25,2.52,'booth',bev=.08,seg=3)
    for z in(.75,1.15,1.55,1.95):
        for s in(-1,1):B_(M,-.4,.4,s*.42-.012,s*.42+.012,z-.012,z+.012,'booth',bev=0);B_(M,s*.42-.012,s*.42+.012,-.4,.4,z-.012,z+.012,'booth',bev=0)
    L_(M@Matrix.Translation((0,0,2.18)),[(.25,0),(0,0)],'glow',16);light(tuple(M@Vector((0,0,1.9))),22);p_=M@Vector((0,0,.16));person(p_.x,p_.y,0,'p6',p_.z)
    light((0,-1.0,3.2),70,(1,.80,.58),.8);EYE=(-.45,-6.0,2.75);AT=(.15,3.4,1.0);FV=90;DIR=(0,1,-.12);HH=.62;NUD=0
# ======================================================================== 2: the night shift
if SC=='night':
    mat('beige',(.50,.43,.31),.6);mat('beige2',(.33,.27,.19),.7);mat('carpet',(.16,.085,.045),.95);mat('crt',(.10,.75,.30),.4,2.2);mat('tileg',(.40,.40,.36),.8);mat('formica',(.55,.47,.35),.35);mat('orange',(.62,.20,.035),.8);mat('panelw',(.23,.13,.075),.45);mat('strip',(.85,.95,1),.5,5);mat('paper',(.75,.73,.66),.8);mat('red',(.7,.03,.02),.4,1.2)
    B_(Matrix(),-7.2,7.2,-6.5,6.0,-.2,0,'carpet',bev=0);B_(Matrix(),-7.2,7.2,-6.5,6.0,3.35,3.5,'tileg',bev=0)
    for x in(-7.2,7.05):B_(Matrix(),x,x+.15,-6.5,6.0,0,3.4,'panelw',bev=0)
    B_(Matrix(),-7.2,7.2,-6.65,-6.5,0,3.4,'beige',bev=0)
    for y in np.arange(-6.3,6,.42):
        for x in(-7.04,7.04):B_(Matrix(),x-.012,x+.012,y,y+.02,0,3.35,'ink',bev=0)
    for i in np.arange(-7.2,7.2,.6):B_(Matrix(),i-.012,i+.012,-6.5,6,3.335,3.352,'beige2',bev=0)
    for i in np.arange(-6.5,6,.6):B_(Matrix(),-7.2,7.2,i-.012,i+.012,3.335,3.352,'beige2',bev=0)
    for x in(-4.2,0,4.2):
        for y in(-3.6,.0,3.4):B_(Matrix(),x-.28,x+.28,y-.6,y+.6,3.315,3.34,'strip',bev=0)
    # the big window, framed in cream, with seven clocks over it
    B_(Matrix(),-7.2,7.2,5.85,6.05,0,.62,'beige');B_(Matrix(),-7.2,7.2,5.85,6.05,2.78,3.4,'beige');[B_(Matrix(),x-.09,x+.09,5.83,6.07,.6,2.8,'beige',bev=.03) for x in(-7.1,-2.4,2.4,7.1)]
    for i,x in enumerate(np.linspace(-4.8,4.8,7)):
        M=Matrix.Translation((x,5.84,3.07))@Rx(90);L_(M,[(0,.0),(.17,.0),(.17,.03),(0,.03)],'white',28);L_(M,[(.165,.0),(.19,.0),(.19,.045),(.165,.045)],'p%d'%(i+1),28);h=1+i*.7;tube([M@Vector((0,0,.04)),M@Vector((.09*sin(h),.09*cos(h),.04))],.010,'ink',5);tube([M@Vector((0,0,.04)),M@Vector((0,.14,.04))],.007,'ink',5)
    def chair(M,m='orange'):
        for a in range(5):t=2*pi*a/5;tube([M@Vector((0,0,.12)),M@Vector((.27*cos(t),.27*sin(t),.04))],.018,'steel',6)
        L_(M,[(0,.1),(.03,.1),(.03,.44),(0,.44)],'steel',10);B_(M,-.24,.24,-.24,.24,.43,.52,m,bev=.04,seg=3);put(box(-.22,.22,-.03,.04,.0,.42,m,bev=.035,seg=3),M@Matrix.Translation((0,-.25,.62))@Rx(8))
    def desk(M,k):
        B_(M,-.85,.85,-.36,.36,.70,.74,'formica');[B_(M,x-.22,x+.22,-.33,.33,.0,.70,'beige2') for x in(-.6,.6)]
        T=M@At(-.22,.08,.74,6);B_(T,-.23,.23,-.10,.24,.03,.40,'beige',bev=.04,seg=3);B_(T,-.18,.13,-.112,-.095,.09,.35,'ink',bev=.03,seg=2)
        for j in range(5):B_(T,-.155,-.155+rng.uniform(.10,.25),-.116,-.111,.30-.042*j,.318-.042*j,'crt',bev=0)
        B_(T,-.22,.20,-.34,-.16,.0,.035,'beige2',bev=.01,seg=1)
        for j in range(rng.integers(2,5)):B_(M@At(rng.uniform(.15,.65),rng.uniform(-.2,.2),.74+.004*j,rng.uniform(-30,30)),-.105,.105,-.15,.15,0,.004,'paper',bev=0)
        L_(M@Matrix.Translation((.42,-.22,.74)),[(0,0),(.035,0),(.04,.09),(.034,.09),(.03,.01),(0,.01)],['coral','zell','linen'][k%3],12)
        q=M@At(.62,.18,.74);B_(q,-.10,.10,-.09,.09,0,.06,'red' if k==2 else 'ink',bev=.02);tube([q@Vector((-.13,0,.085)),q@Vector((.13,0,.085))],.022,'red' if k==2 else 'ink',7)
    k=0
    for y,xs in((3.9,(-4.9,-2.7,2.7,4.9)),(1.3,(-5.4,5.4)),(-1.3,(-5.4,5.4))):
        for x in xs:desk(At(x,y,0,0 if y>3 else (90 if x<0 else -90) ),k);M=At(x,y-.75) if y>3 else At(x+(.75 if x<0 else -.75),y,0,(90 if x<0 else -90));chair(M,['orange','zell'][k%2]);k+=1
    B_(Matrix(),-1.95,1.95,-2.2,1.35,.0,.70,'beige2',bev=.03);table(At(0,-.42),'formica','steel',False);B_(Matrix(),-1.96,1.96,-2.21,1.36,.56,.60,'orange',bev=0)
    # an ashtray-coloured corner: water cooler, filing cabinets, a plant that has given up, and the broom cupboard
    M=At(6.4,-3.2,0,-90);B_(M,-.17,.17,-.17,.17,0,.95,'beige');L_(M@Matrix.Translation((0,0,.95)),spl([(.05,0),(.13,.06),(.135,.32),(.10,.40)],3)+[(0,.41)],'aqua',18)
    for i in range(3):M=At(6.55,3.3-i*.52-.9,0,-90);
    for i in range(4):
        M=At(-6.65,-2.9-i*.50,0,90);B_(M,-.235,.235,-.32,.32,0,1.32,'zell');[(B_(M,-.21,.21,-.335,-.32,.06+.42*j,.42+.42*j,'zell',bev=.008,seg=1),B_(M,-.05,.05,-.35,-.335,.30+.42*j,.325+.42*j,'steel',bev=0)) for j in range(3)]
    pot(-6.3,4.9,.24,.30,'orange');leafy(-6.3,4.9,.25,12,.60,.06,.55,91,'soil')
    # an old man in a towel, on a swivel chair, still on duty
    M=At(2.55,2.95,0,128);chair(M);oldman(M@Matrix.Translation((0,-.02,.06)))
    for x,y,m,z in((-2.3,-.9,'p1',0),(2.35,.55,'p5',0),(-.9,1.95,'p3',0)):person(x,y,0,m,z)
    for y in(-3.6,.0,3.4):light((-2.8,y,3.05),75,(1,.95,.84),.9);light((2.8,y,3.05),75,(1,.95,.84),.9)
    EYE=(-1.0,-4.1,2.1);AT=(.25,3,1.42);FV=94;DIR=(0,1,-.05);HH=.95;NUD=0
# ======================================================================== 3: the freighter's open hold
if SC=='hold':
    mat('hull',(.11,.15,.16),.6);mat('hull2',(.20,.24,.24),.6);mat('rust',(.33,.12,.045),.8);mat('yellow',(.72,.42,.03),.6);mat('black',(.02,.02,.022),.7);mat('crate',(.42,.27,.14),.85);mat('net',(.45,.36,.20),.9);mat('work',(1,.72,.40),.5,9);mat('greenc',(.06,.22,.13),.6);mat('bluec',(.05,.14,.30),.6);mat('redc',(.42,.055,.03),.6)
    prof=[(-4.6,0),(-5.3,1.2),(-5.3,3.0),(-4.1,4.5),(4.1,4.5),(5.3,3.0),(5.3,1.2),(4.6,0)]
    for y in np.arange(-7,6.6,1.5):
        for a,b in zip(prof,prof[1:]):tube([Vector((a[0],y,a[1])),Vector((b[0],y,b[1]))],.13,'hull2',6)
    V=[(x*1.02,y,z*1.02) for y in(-7.2,6.2) for x,z in prof];F=[(i,i+1,i+9,i+8) for i in range(7)];o=reg(new('skin',V,F),'hull',smooth=False);reg(new('floor',[(-4.7,-7.2,0),(4.7,-7.2,0),(4.7,6.2,0),(-4.7,6.2,0)],[(0,1,2,3)]),'hull2',smooth=False);reg(new('back',[(x*1.02,-7.2,z*1.02) for x,z in prof],[tuple(range(8))]),'hull',smooth=False)
    for x in np.arange(-4.5,4.6,.5):B_(Matrix(),x-.02,x+.02,-7,6.2,0,.012,'hull',bev=0)
    for i in range(23):x=-4.6+i*.4;put(slab([(0,0),(.2,0),(.4,.35),(.2,.35)],0,.016,'yellow' if i%2 else 'black',0),At(x,5.75));
    for y in(-4,-1,2,5):B_(At(0,y),-4.0,-3.6,-.35,.35,3.70,3.78,'work',bev=0) if 0 else None;light((-3.6,y,3.5),44,(1,.72,.42),.25);light((3.6,y,3.5),44,(1,.72,.42),.25);[L_(Matrix.Translation((s*3.75,y,3.72)),[(.16,-.05),(0,-.07)],'work',14) for s in(-1,1)]
    # freight containers: the lockable rooms
    def cont(M,m,L=3.0,open_=False):
        B_(M,-1.2,1.2,-L/2,L/2,.05,.15,m,bev=0);B_(M,-1.2,1.2,-L/2,L/2,2.35,2.45,m,bev=0);B_(M,-1.2,1.2,L/2-.05,L/2,.1,2.4,m,bev=0)
        for s in(-1,1):
            for i in range(int(L/.16)):y=-L/2+.08+i*.16;B_(M,min(s*1.14,s*(1.20 if i%2 else 1.16)),max(s*1.17,s*1.20),y-.08,y+.08,.1,2.4,m,bev=0)
        for x in(-1.17,1.17):
            for y in(-L/2+.04,L/2-.04):B_(M,x-.05,x+.05,y-.05,y+.05,0,2.5,m,bev=.01,seg=1)
        for s in(-1,1):
            D=M@Matrix.Translation((s*1.12,-L/2,0))@Rz((-s*100) if open_ else 0);B_(D,min(0,-s*1.1),max(0,-s*1.1),-.04,.0,.15,2.36,m,bev=.01,seg=1);[tube([D@Vector((-s*q,-.07,.2)),D@Vector((-s*q,-.07,2.3))],.018,'steel',6) for q in(.45,.8)]
            if not open_ and s==1:B_(D,-.68,-.42,-.055,-.035,1.45,1.62,'work',bev=0)
        if open_:light(tuple(M@Vector((0,.3,2.0))),20,(1,.72,.42),.2);B_(M,-1.1,-.6,-.9,1.2,.15,.60,'orangeq' if 'orangeq' in MATS else 'coral',bev=.06,seg=3);B_(M,-1.1,1.1,1.20,1.24,.2,2.3,'crate',bev=0)
    cont(At(-3.55,-.2,0,90),'redc',2.6,True) if 0 else cont(At(-3.35,1.7,0,58),'redc',2.8,True);cont(At(3.55,2.4,0,-60),'greenc',2.8);cont(At(3.75,-1.6,0,-78),'bluec',2.6) if 0 else None
    def crate(M,s=.7):
        B_(M,-s/2+.02,s/2-.02,-s/2+.02,s/2-.02,.02,s-.02,'crate',bev=0)
        for z in(.0,s-.09):[B_(M,-s/2,s/2,min(q*s/2,q*(s/2-.03)),max(q*s/2,q*(s/2-.03)),z,z+.09,'crate',bev=.004,seg=1) for q in(-1,1)];[B_(M,min(q*s/2,q*(s/2-.03)),max(q*s/2,q*(s/2-.03)),-s/2,s/2,z,z+.09,'crate',bev=.004,seg=1) for q in(-1,1)]
    for x,y,z,s,a in((-3.6,-2.6,0,.85,12),(-3.5,-2.55,.85,.6,30),(-3.3,-3.6,0,.7,-9),(3.5,-3.2,0,.9,8),(2.65,-3.7,0,.6,24),(3.45,-3.15,.9,.55,40),(-2.55,-1.9,0,.48,16),(2.6,-1.6,0,.48,-20),(-2.5,.55,0,.48,5),(1.7,4.6,0,.55,15),(-.9,4.75,0,.5,-10)):crate(At(x,y,z,a),s)
    # the war table hangs from the crane on four chains
    M=At(0,-.7,.12);table(M,'rust','rust',False);B_(M,-1.95,1.95,-1.8,1.8,.62,.76,'yellow',bev=.02);HK=Vector((0,-.7,3.75))
    for x in(-1.8,1.8):
        for y in(-1.65,1.65):
            a=M@Vector((x,y,.86))
            for i in range(26):c=a.lerp(HK,(i+.5)/26);o=lathe([(.026,-.02),(.040,-.02),(.040,.02),(.026,.02),(.026,-.02)],'steel',n=8);o.matrix_world=Matrix.Translation(c)@(HK-a).to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation(pi/2*(i%2),4,'X')@Matrix.Diagonal((1.8,1,1,1))
    B_(Matrix(),-.22,.22,-.95,-.45,3.75,4.25,'yellow',bev=.04);B_(Matrix(),-4.3,4.3,-.90,-.50,4.22,4.45,'yellow',bev=.02)
    for i in range(3):o=lathe([(0,0),(.29,0),(.29,.28),(.30,.30),(.29,.32),(.29,.60),(.30,.62),(.29,.64),(.29,.90),(0,.90)],['bluec','rust','greenc'][i],n=24);put(o,At(*((-4.0,4.55),(-3.35,4.95),(4.1,4.75))[i]))
    # hammock of cargo net, with an old man in it... sitting bolt upright on a crate instead
    oldman(At(-.9,4.72,.02,180+12));tubcap=None
    for x,y,m in((-2.35,-1.15,'p2'),(2.3,.2,'p7'),(-2.2,.4,'p4')):person(x,y,0,m)
    light((0,-.6,3.3),150,(1,.74,.44),.4);EYE=(-1.0,-4.9,2.55);AT=(.15,3,1.45);FV=92;DIR=(0,1,.03);HH=1.0;NUD=0
# ======================================================================== the Earth, with giant pieces standing on it
ROOM=list(C.objects);E0=Vector(EYE);dr=Vector(DIR).normalized();Rr=60.;DD=Rr*(1+HH*1.05);LA,LO=float(os.environ.get('LA',41)),16
Cn=E0+dr*DD;nu=-dr;up=Vector((0,0,1));nt=(up-nu*nu.dot(up)).normalized();ne=nt.cross(nu);la,lo=rad(LA),rad(LO);n0=Vector((cos(la)*cos(lo),cos(la)*sin(lo),sin(la)));e0=Vector((-sin(lo),cos(lo),0));t0=n0.cross(e0);Mx=Matrix((ne,nt,nu)).transposed()@Matrix((e0,t0,n0));V=[];F=[];UV=[];a,b=360,180
sph=lambda lo,la:Vector((cos(la)*cos(lo),cos(la)*sin(lo),sin(la)));onE=lambda lon,lat,h=0:Cn+Mx@sph(rad(lon),rad(lat))*(Rr+h)
for j in range(b+1):
    for i in range(a+1):f=pi*(j/b-.5);l=2*pi*(i/a-.5);V.append(Cn+Mx@sph(l,f)*Rr);UV.append((i/a,j/b))
for j in range(b):
    for i in range(a):q=j*(a+1)+i;F.append((q,q+1,q+a+2,q+a+1))
o=new('earth',V,F);u=o.data.uv_layers.new(name='u')
for lp in o.data.loops:u.data[lp.index].uv=UV[lp.vertex_index]
o.data.polygons.foreach_set('use_smooth',[True]*len(F));m=bpy.data.materials.new('earth');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b_=N['Principled BSDF'];b_.inputs['Roughness'].default_value=.65;im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load('/tmp/w/site/earth.jpg');hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.9;hs.inputs['Value'].default_value=.72;L.new(im.outputs[0],hs.inputs['Color'])
tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');sx,sy=360/115,180/60;mp.inputs['Scale'].default_value=(sx,sy,1);mp.inputs['Location'].default_value=(-(-40+180)/360*sx,-(20+90)/180*sy,0);L.new(tc.outputs['UV'],mp.inputs[0])
def tex_(f):t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);t.extension='CLIP';L.new(mp.outputs[0],t.inputs[0]);return t
w1,w2=tex_('/tmp/bld/war2.png'),tex_('/tmp/bld/war2g.png');mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(w1.outputs[1],mx.inputs[0]);L.new(hs.outputs[0],mx.inputs[6]);L.new(w1.outputs[0],mx.inputs[7])
lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.18;m2=N.new('ShaderNodeMix');m2.data_type='RGBA';L.new(lw.outputs[1],m2.inputs[0]);L.new(mx.outputs[2],m2.inputs[6]);m2.inputs[7].default_value=(.20,.45,.90,1);L.new(m2.outputs[2],b_.inputs['Base Color']);pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=3.;L.new(lw.outputs[1],pw.inputs[0]);rm=N.new('ShaderNodeMix');rm.data_type='RGBA';rm.inputs[6].default_value=(0,0,0,1);rm.inputs[7].default_value=(.10,.28,.70,1);L.new(pw.outputs[0],rm.inputs[0]);ad=N.new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs[0].default_value=1;L.new(w2.outputs[0],ad.inputs[6]);L.new(rm.outputs[2],ad.inputs[7]);L.new(ad.outputs[2],b_.inputs['Emission Color']);b_.inputs['Emission Strength'].default_value=2.2;o.data.materials.append(m)
W2=json.load(open('/tmp/bld/war2.json'));km=Rr/6371;SZ=100*km*1.65 # the pieces of the game, about two hundred kilometres long
PWN={k:'p%d'%(i+1) for i,k in enumerate(('austria','england','france','germany','italy','russia','turkey'))}
for k,c in(('p1',(.62,.05,.03)),('p2',(.07,.09,.50)),('p3',(.08,.38,.80)),('p4',(.05,.055,.065)),('p5',(.07,.36,.09)),('p6',(.42,.24,.62)),('p7',(.80,.40,.03))):mat(k+'e',c,.5)
mat('smoke',(.40,.37,.34),1.);mat('smoke2',(.10,.09,.085),1.);mat('blast',(1,.45,.10),.5,14);mat('foam',(.85,.9,.92),.8);EARTHY=[]
for p,k,c,x0,y0,x1,y1 in W2['u']:
    A_,B2=onE(x0,y0),onE(x1,y1);n_=(A_-Cn).normalized();fw=(B2-A_);fw=(fw-n_*fw.dot(n_)).normalized();sd_=n_.cross(fw);M=Matrix.Translation(A_)@Matrix((fw,sd_,n_)).transposed().to_4x4()@Matrix.Scale(SZ,4);m=PWN[p]+'e';j=len(OBJ)
    if k=='A':
        for s in(-1,1):B_(M,-.48,.48,min(s*.16,s*.31),max(s*.16,s*.31),0,.24,m,bev=.05,seg=2)
        B_(M,-.42,.44,-.18,.18,.10,.33,m,bev=.04,seg=2);L_(M@Matrix.Translation((-.06,0,.33)),[(.22,0),(.21,.12),(.15,.17),(0,.175)],m,16);tube([M@Vector((.05,0,.42)),M@Vector((.66,0,.50))],.042*SZ,m,8)
    else:
        n=9;pt=[(.72*(1-2*i/n),.20*max(0,1-abs(1-2*i/n)**2.6)**.8) for i in range(n+1)];put(slab(([(x,y) for x,y in pt]+[(x,-y) for x,y in pt[::-1][1:-1]])[::-1],0,.19,m,.02,1),M);B_(M,-.28,.20,-.10,.10,.19,.31,m,bev=.02);B_(M,-.02,.16,-.075,.075,.31,.44,m,bev=.02);L_(M@Matrix.Translation((-.14,0,.3)),[(.065,0),(.055,.24),(0,.24)],m,12)
        for s in(-1,1):tube([M@Vector((s*.38,0,.23)),M@Vector((s*.62,0,.28))],.022*SZ,m,6)
        for i in range(7):L_(M@Matrix.Translation((-.80-.17*i,rng.uniform(-.04,.04),.0)),[(.10+.03*i,-.02),(.08+.03*i,.02),(0,.02)],'foam',10) if c in('nth','nwg','ion','bla') else None
for q,(x0,y0) in enumerate(W2['b']):
    A_=onE(x0+.9,y0+.5);n_=(A_-Cn).normalized();tq=n_.to_track_quat('Z','Y').to_matrix().to_4x4();M=Matrix.Translation(A_)@tq@Matrix.Scale(SZ,4)
    for i in range(15):h=i/15;w=(.10+.22*h)*rng.uniform(.8,1.2);o=lathe([(sin(t),-cos(t)) for t in np.linspace(0,pi,9)],'smoke2' if i<4 else 'smoke',n=12);o.matrix_world=M@Matrix.Translation((h*.55+rng.uniform(-.10,.10),rng.uniform(-.12,.12),.10+1.15*h))@Matrix.Scale(w,4)
    for i in range(7):o=lathe([(sin(t),-cos(t)) for t in np.linspace(0,pi,7)],'blast',n=9);o.matrix_world=M@Matrix.Translation((rng.uniform(-.45,.45),rng.uniform(-.35,.35),.06))@Matrix.Scale(rng.uniform(.03,.09),4)
sd=Vector((-.75,-.45,.62)).normalized();su=bpy.data.lights.new('sun','SUN');su.energy=3.4 if SC!='raft' else 2.6;su.color=(1,.93,.82);su.angle=.02;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;exec(_s[_s.index("N=w.node_tree.nodes;L=w.node_tree.links;v=N.new"):_s.index("\nS.render.engine='CYCLES'")])
for p,e,c,q in LIGHTS:l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p
S.render.engine='CYCLES';S.cycles.max_bounces=4;S.cycles.sample_clamp_indirect=2.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));S.render.resolution_x,S.render.resolution_y=1120,630;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=900
co.location=EYE;c.angle=rad(FV);co.rotation_euler=(Vector(AT)-Vector(EYE)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/o_%s.png'%SC
if len(sys.argv)>1 and sys.argv[1]=='war':t=onE(14,47.5);co.location=t+(E0-t).normalized()*Rr*.50;c.angle=rad(66);co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();[setattr(o,'hide_render',True) for o in ROOM];S.render.filepath='/tmp/bld/out/o_war.png'
bpy.ops.render.render(write_still=True)
