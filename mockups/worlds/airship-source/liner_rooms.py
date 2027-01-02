# Rough interiors of the places on the liner airship that had only an outside so far: stair hall, writing cabin, lobby, passage in the keel, engine room, engineers' cabin. Concept pictures only.
#   LIGHT=1 ROOM=saloon MOOD=day PRE=rooms HOOK="exec(open('liner_mood.py').read())" VIEW=stair,write,lobby,pass,engine,cabin python liner3.py view
# Every room stands on its own, 400 m up and 40 m apart, with a picture of the sky in its portholes.
from PIL import Image as _I
recolor('mahog',(.17,.066,.026),.30);recolor('mahog2',(.26,.105,.040),.26);recolor('ash',(.46,.30,.15),.5);mat('canv',(.84,.78,.64),.9);mat('brown_',(.10,.045,.02),.6);mat('trunk',(.20,.09,.035),.6);mat('teal',(.03,.13,.13),.5)
_I.open('/tmp/bld/out/vis1_cvis.png').convert('RGB').crop((10,180,270,440)).resize((520,520)).save('/tmp/bld/win.png');picture('winp','/tmp/bld/win.png',.5,1.0);picture('silk_','/tmp/bld/ceil_silk.png',.55) if 'silk_' not in MATS else None
RL_=[]
class setting:  # what is built inside is moved to its own place
    def __init__(s,n,k):s.n,s.T=n,Vector((40.*k,0,400.))
    def __enter__(s):s.a=len(OBJ);s.l=set(bpy.data.objects);return s
    def __exit__(s,*e):
        bpy.context.view_layer.update()  # otherwise the lamps forget where they hang
        for o in set(bpy.data.objects)-s.l:
            if o.type=='LIGHT':o.data.energy*=.55 if s.n=='stair' else .95
            o.matrix_world=Matrix.Translation(s.T)@o.matrix_world
    def cam(s,e,t,f,x=.35):x+=.45;CAMS[s.n]=(tuple(Vector(e)+s.T),tuple(Vector(t)+s.T),f,x)
def uvface(P,m,uv):o=new('pic',P,[tuple(range(len(P)))]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',uv[o.data.loops[i].vertex_index]) for i in range(len(u.data))];o.data.materials.append(MATS[m]);OBJ.append(o);return o
def portw(M,R=.30):  # a porthole in a wall; M: middle, its z axis into the room
    L_(M,[(R*1.25,0),(R*1.25,.05),(R*1.02,.07),(R,.02)],'gilt',26);uvface([tuple(M@Vector((R*cos(t),R*sin(t),.012))) for t in np.linspace(0,2*pi,29)[:-1]],'winp',[(.5+.5*cos(t),.5+.5*sin(t)) for t in np.linspace(0,2*pi,29)[:-1]])
def shed(x0,x1,y0,y1,h,low='mahog',panel='mahog2',up='upper2',fl='teak',dado=1.05,beams='mahog2',skip=()):
    B_(I4,x0,x1,y0,y1,-.05,0,fl if fl in MATS else 'ash',bev=0);'top' in skip or B_(I4,x0,x1,y0,y1,h,h+.05,up,bev=0)
    W_=[('w',Tr(x0,(y0+y1)/2,0)@Rz(-90),y1-y0),('e',Tr(x1,(y0+y1)/2,0)@Rz(90),y1-y0),('s',Tr((x0+x1)/2,y0,0),x1-x0),('n',Tr((x0+x1)/2,y1,0)@Rz(180),x1-x0)]   # y points into the room
    for k,M,L in W_:
        if k in skip:continue
        B_(M,-L/2,L/2,-.05,0,0,h,up,bev=0);B_(M,-L/2,L/2,0,.02,0,dado,low,bev=0);B_(M,-L/2,L/2,0,.05,dado,dado+.05,panel,bev=.01);n=max(1,round(L/1.1))
        for i in range(n):c_=-L/2+L*(i+.5)/n;w=L/n/2-.07;B_(M,c_-w,c_+w,.02,.035,.12,dado-.12,panel,bev=.01)
        B_(M,-L/2,L/2,0,.06,h-.12,h,panel,bev=.01)
    if beams:[B_(I4,x0,x1,y-.04,y+.04,h-.10,h,beams,bev=.01) for y in np.arange(y0+.7,y1-.2,1.4)]
    return {k:M for k,M,L in W_}
def door_2(M,w=.95,h=2.15,glass='silkp',ajar=0):  # a light door in a wall; M: foot of the door, y into the room
    put(tube([(-w/2-.05,.03,0),(-w/2-.05,.03,h+.05),(w/2+.05,.03,h+.05),(w/2+.05,.03,0)],.04,'mahog2',6),M);D=M@Tr(-w/2,.03,0)@Rz(ajar)@Tr(w/2,0,0);B_(D,-w/2,w/2,-.02,.02,.01,h,'mahog2',bev=.01);B_(D,-w/2+.12,w/2-.12,.02,.035,.15,.85,'mahog',bev=.01)
    B_(D,-w/2+.12,w/2-.12,.02,.03,1.02,h-.14,glass,bev=0);put(tube([(-w/2+.12,.032,1.02),(w/2-.12,.032,1.02),(w/2-.12,.032,h-.14),(-w/2+.12,.032,h-.14),(-w/2+.12,.032,1.02)],.014,'gilt',5),D);L_(D@Tr(w/2-.06,.03,1.0)@Rx(-90),[(.03,0),(.03,.02),(0,.05)],'brass2',12)
def lampw(M):p=M@Vector((0,.22,0));tube([M@Vector((0,0,-.12)),M@Vector((0,.2,-.16)),p-Vector((0,0,.08))],.014,'brass2',6);L_(Matrix.Translation(p),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',16);glow(M@Vector((0,.42,.05)),10,(1,.78,.52),.15)
def basket(x,y,z,w,d,h_,a=0,m='wicker'):M=Tr(x,y,z)@Rz(a);B_(M,-w/2,w/2,-d/2,d/2,0,h_,m,bev=.03);[B_(M,s*w*.28-.025,s*w*.28+.025,-d/2-.01,d/2+.01,-.0,h_+.012,'brown_',bev=0) for s in(-1,1)]
def railing(P,h_=.95,m='gilt'):
    P=[Vector(p) for p in P];tube([p+Vector((0,0,h_)) for p in P],.035,'mahog2',8);tube([p+Vector((0,0,.08)) for p in P],.014,m,5)
    for a,b in zip(P,P[1:]):
        n=max(1,round((b-a).length/.16));[tube([a.lerp(b,i/n)+Vector((0,0,.0)),a.lerp(b,i/n)+Vector((0,0,h_))],.010,m,4) for i in range(n+1)]
# ------------------------------------------------ the stair hall behind the map wall
with setting('stair',0) as S_:
    W=shed(-7.4,7.4,-3.7,0,6.2,beams=None,dado=1.05);zf=3.72
    for s in(-1,1):
        door_2(Tr(s*3.95,0,0)@Rz(180));s<0 and lampw(Tr(s*2.9,0,2.0)@Rz(180))
        P0,P1=Vector((s*1.75,0,0)),Vector((s*5.75,0,zf));n=17
        for y in(-3.45,-2.45):girder(P0+Vector((0,y,.0)),P1+Vector((0,y,-.05)),(0,0,-.16),.12,14,.015)
        for i in range(1,n):q=P0.lerp(P1,i/n);B_(Tr(q.x,-2.95,q.z),-.15,.15,-.50,.50,-.03,0,'ash',bev=.008)
        railing([P0+Vector((0,-2.42,.12)),P1+Vector((0,-2.42,0))])
        B_(I4,min(s*5.75,s*7.4),max(s*5.75,s*7.4),-3.7,0,zf-.08,zf,'ash',bev=0);railing([(s*5.75,-2.40,zf),(s*5.75,-1.15,zf)])
        tubw(s*6.9,-.5,.24,.42);leafy(s*6.9,-.5,.40,10,.6,.09,.25,int(60+s),'leaf')
        basket(s*5.2,-.42,0,.8,.5,.45);basket(s*5.25,-.42,.45,.62,.42,.30,6,'trunk')
    B_(I4,-5.75,5.75,-1.15,0,zf-.08,zf,'ash',bev=0);railing([(-5.75,-1.15,zf),(5.75,-1.15,zf)]);[girder((x,-1.1,zf-.10),(x,0,zf-.10),(0,0,-.18),.14,4,.014) for x in(-4,-1.35,1.35,4)]
    door_2(Tr(0,-3.7,0),1.15,2.3);[lampw(Tr(x,-3.7,2.0)) for x in(-1.1,1.1)]
    # a silk panel over the way aft; and the painting that is a door
    for x0,x1 in((-1.5,1.5),):uvface([(x0,-3.68,3.0),(x1,-3.68,3.0),(x1,-3.68,5.6),(x0,-3.68,5.6)],'silk_',[(0,0),(1.15,0),(1.15,1),(0,1)]);tube([(x0,-3.66,3.0),(x1,-3.66,3.0),(x1,-3.66,5.6),(x0,-3.66,5.6),(x0,-3.66,3.0)],.03,'gilt',6)
    if 'oval_' not in MATS:picture('oval_','/tmp/bld/ceil_oval.png',.75)
    xp=-6.55;_I.open('/tmp/bld/out/light_loft.png').convert('RGB').crop((40,20,500,940)).save('/tmp/bld/bags.png');picture('bags','/tmp/bld/bags.png',.8,.9);uvface([(xp-.5,-3.68,zf+.05),(xp+.5,-3.68,zf+.05),(xp+.5,-3.68,zf+2.05),(xp-.5,-3.68,zf+2.05)],'bags',[(0,0),(1,0),(1,1),(0,1)])
    D=Tr(xp+.16,-3.655,zf);B_(D,0,1.05,-.03,.0,.05,2.10,'mahog',bev=0);q=uvface([tuple(D@Vector(p)) for p in((.09,.012,.14),(.96,.012,.14),(.96,.012,2.01),(.09,.012,2.01))],'oval_',[(.2,.1),(.62,.1),(.62,.9),(.2,.9)]);put(tube([(.05,.02,.10),(1.0,.02,.10),(1.0,.02,2.05),(.05,.02,2.05),(.05,.02,.10)],.05,'gilt',8),D)
    who('england:lean',-6.95,-2.55,zf,(xp-.1,-3.7));who('turkey:lapel',-1.6,-1.15,0,(1,-1.5));who('france:welcome',-.35,-1.55,0,(-3,-1.0));who('russia:stand',4.0,-.55,zf,(-3,-3))
    for p,e in(((0,-1.6,5.5),70),((-4.5,-1.8,5.5),50),((4.5,-1.8,5.5),50),((1.6,-1.9,3.0),50),((xp,-3.3,zf+1.2),4),((-4.2,-.9,zf+1.9),40)):glow(p,e,(1,.86,.66),.3)
    S_.cam((4.2,-.45,1.85),(-2.7,-2.75,2.55),98,.45);CAMS['secret']=((-3.55,-.75,400+zf+1.68),(-6.5,-3.5,400+zf+1.02),80,.8)
# ------------------------------------------------ the writing cabin, where the vault was
with setting('write',1) as S_:
    W=shed(-2.6,2.6,-2.2,2.2,2.85)
    M=W['s']                                        # pigeonholes of thin ash and cane, one row for each player
    for i in range(12):B_(M,-1.95+.325*i,-1.94+.325*i+.005,.02,.30,1.12,2.45,'ash',bev=0)
    for j in range(5):B_(M,-1.95,1.64,.02,.30,1.12+.3325*j,1.13+.3325*j,'ash',bev=0)
    r=np.random.default_rng(2)
    for i in range(11):
        for j in range(4):
            if r.random()<.6:B_(M,-1.90+.325*i,-1.90+.325*i+.20,.05,.27,1.135+.3325*j,1.15+.3325*j+r.uniform(.02,.12),['card','silkp','paperw'][r.integers(3)],bev=0)
    for s in(-1,1):portw(W['w']@Tr(s*.95,.0,1.72)@Rx(-90),.34)
    bigmap(W['n']@Tr(-.95,.05,1.12)@Rz(180),1.55);door_2(W['e']@Tr(.7,0,0),1.0,2.15,'winp' if 0 else 'silkp')
    slab([(1.0*cos(t),1.0*sin(t)) for t in np.linspace(0,2*pi,49)[:-1]],.73,.77,'mahog2',.01);slab([(.86*cos(t),.86*sin(t)) for t in np.linspace(0,2*pi,49)[:-1]],.77,.774,'teal',0);[girder((.38*cos(a),.38*sin(a),0),(.38*cos(a),.38*sin(a),.73),(-.12*cos(a),-.12*sin(a),0),.14,4,.013) for a in(.8,2.37,3.94,5.5)]
    for k,(x,y,a) in enumerate(((.3,-.45,20),(-.4,.3,130),(.35,.35,200),(-.45,-.3,60))):B_(Tr(x,y,.774)@Rz(a),-.13,.13,-.18,.18,0,.004,'card',bev=0)
    L_(Tr(0,0,.774),[(.09,0),(.09,.015),(.02,.03),(.018,.28),(0,.28)],'brass2',16);L_(Tr(0,0,1.0),[(.17,0),(.09,.16),(.085,.16)],'shade_',22);glow((0,0,1.06),5,(1,.75,.45),.05)
    for a in(35,145,215,325):armch(Tr(1.42*cos(rad(a)),1.42*sin(rad(a)),0)@Rz(a+90+180),'wicker')
    for n,a in(('austria:sit',215),('france:sitTalk',145)):who(n,1.40*cos(rad(a)),1.40*sin(rad(a)),0,(0,0),seat=.47)
    who('germany:lapel',1.75,-.1,0,(0,0))
    [lampw(m) for m in(W['s']@Tr(2.15,0,1.9),W['n']@Tr(.25,0,1.95))];glow((0,0,2.5),34,(1,.86,.66),.4);glow((-2.0,0,1.8),14,(.8,.9,1),.4);S_.cam((2.2,1.85,1.80),(-.9,-.75,1.15),96,.35)
# ------------------------------------------------ the lobby: here one comes aboard
with setting('lobby',2) as S_:
    W=shed(-6.4,6.4,-1.6,1.6,3.2)
    # the gangway door, open to the sky at the one end
    M=W['w'];uvface([tuple(M@Vector(p)) for p in((-.62,.012,.03),(.62,.012,.03),(.62,.012,2.3),(-.62,.012,2.3))],'winp',[(0,0),(1,0),(1,1),(0,1)]);put(tube([(-.66,.03,0),(-.66,.03,2.34),(.66,.03,2.34),(.66,.03,0)],.045,'gilt',7),M);[B_(M,s*.98-.30,s*.98+.30,.05,.09,.02,2.25,'mahog2',bev=.01) for s in(-1,1)];railing([M@Vector((-.6,.10,0)),M@Vector((.6,.10,0))],.95,'alu')
    door_2(W['n']@Tr(0,0,0),1.7,2.3);door_2(W['s']@Tr(-1.6,0,0),1.0,2.15);door_2(W['s']@Tr(3.6,0,0),1.0,2.15)
    for x in(-4.6,-3.2,.9,2.2):portw(W['s']@Tr(x,0,1.75)@Rx(-90),.30) if x<0 else None
    for x in(1.0,2.2):armch(Tr(x-.6,-1.05,0)@Rz(0),'wicker')
    for x,z,w,k in((-4.5,0,.85,'wicker'),(-4.45,.46,.7,'trunk'),(-3.5,0,.7,'trunk')):basket(x,-1.2,z,w,.5,.45 if z==0 else .3,0,k)
    for x,y in((-2.3,1.2),):palm(x,y,1.7,12,1.0,int(x*3+20),.3);tubw(x,y,.28,.42)
    M=W['n']@Tr(-3.7,0,0);uvface([tuple(M@Vector(p)) for p in((-1.3,.03,1.25),(1.3,.03,1.25),(1.3,.03,2.85),(-1.3,.03,2.85))],'silk_',[(0,0),(1.1,0),(1.1,.7),(0,.7)]);put(tube([(-1.3,.04,1.25),(1.3,.04,1.25),(1.3,.04,2.85),(-1.3,.04,2.85),(-1.3,.04,1.25)],.025,'gilt',5),M)
    M=W['n']@Tr(3.7,0,0);uvface([tuple(M@Vector(p)) for p in((-1.3,.03,1.25),(1.3,.03,1.25),(1.3,.03,2.85),(-1.3,.03,2.85))],'silk_',[(0,0),(1.1,0),(1.1,.7),(0,.7)]);put(tube([(-1.3,.04,1.25),(1.3,.04,1.25),(1.3,.04,2.85),(-1.3,.04,2.85),(-1.3,.04,1.25)],.025,'gilt',5),M)
    who('italy:welcome',-5.0,.35,0,(-1,.0));who('russia:lapel',-2.9,.55,0,(-5,.3));who('turkey:stand',.7,.6,0,(-3,0));clock_(Tr(.0,1.42,2.72),k=.34)
    [lampw(W['n']@Tr(x,0,1.95)) for x in(-1.25,1.25)];lampw(W['s']@Tr(.4,0,1.95));[glow((x,0,2.8),22,(1,.86,.66),.4) for x in(-4,0,4)];glow((-5.9,0,1.5),24,(.85,.93,1),.5);S_.cam((3.9,-.95,1.80),(-3.6,.35,1.45),88,.35)
# ------------------------------------------------ the passage in the keel
with setting('pass',3) as S_:
    B_(I4,-.55,.55,-9,9,-.04,0,'ash',bev=0);[B_(I4,-.55,.55,y,y+.01,-.001,.002,'mahog',bev=0) for y in np.arange(-9,9,.24)]
    sec=[(-.95,-.75),(-1.75,.35),(-1.95,1.6),(-1.55,2.55),(1.55,2.55),(1.95,1.6),(1.75,.35),(.95,-.75)];n=len(sec);V=[(x,y,z) for y in(-9,9) for x,z in sec];o=reg(new('skinp',V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]),'canv',smooth=False)
    for y in np.arange(-8,9,2.0):
        for a,b in zip(sec,sec[1:]+sec[:1]):
            m_=((a[0]+b[0])/2,(a[1]+b[1])/2);d=Vector((-m_[0],0,.9-m_[1])).normalized()*.15;k_=.965;girder((a[0]*k_,y,.9+(a[1]-.9)*k_),(b[0]*k_,y,.9+(b[1]-.9)*k_),d,.18,max(3,round(math.dist(a,b)/.24)),.013)
    for x,z in sec:tube([(x*.97,-9,.9+(z-.9)*.97),(x*.97,9,.9+(z-.9)*.97)],.020,'alu',5)
    for s in(-1,1):
        tube([(s*.58,-9,.98),(s*.58,9,.98)],.016,'rope',5);[tube([(s*.58,y,-.02),(s*.58,y,.99)],.012,'alu',4) for y in np.arange(-8,9,2.)]
        for y in np.arange(-7,8,2.):
            if int(y+7)%4==0:portw(Matrix.Translation((s*1.845,y,1.02))@Rz(0)@Ry(-90*s)@Rx(0),.27)
            else:   # water ballast in canvas sacks
                L_(Tr(s*1.32,y,.52),[(0,0),(.20,.04),(.27,.22),(.25,.55),(.13,.80),(.05,.90),(.07,.98),(0,.98)],'silkp',18);tube([(s*1.32,y,1.5),(s*1.45,y,2.45)],.012,'rope',4)
    B_(I4,-2,2,7.02,7.06,-1,2.7,'mahog',bev=0);door_2(Tr(0,7.0,0)@Rz(180),.95,2.0);[lamp((0,y,2.15),12,2.5,.09) for y in(-3,1,5)] if 0 else None
    for y in(-2.6,1.4,5.4):L_(Tr(0,y,2.2),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',14);glow((0,y,1.98),16,(1,.80,.54),.15)
    glow((0,-5.5,1.9),14,(1,.86,.66),.3);who('germany:folded',.12,3.2,0,(0,-6));S_.cam((.14,-4.9,1.72),(-.05,4,1.12),84,.45)
# ------------------------------------------------ an engine room
with setting('engine',4) as S_:
    W=shed(-2.4,2.4,-2.9,2.9,2.7,low='canv',panel='ash',up='canv',fl='ash',beams=None);[girder((-2.35,y,2.45),(2.35,y,2.45),(0,0,.2),.2,12,.015) for y in(-1.9,0,1.9)]
    M=Tr(-.55,.3,0);[girder((x,-1.5,.38),(x,1.5,.38),(0,0,-.26),.18,9,.016) for x in(-.95,-.15)];[tube([(x,y,.35),(x,y,0)],.03,'alu',6) for x in(-.95,-.15) for y in(-1.3,1.3)]
    B_(M,-.34,.34,-1.05,1.05,.42,.86,'smoked',bev=.05)
    for i in range(4):
        y=-.78+.52*i;L_(M@Tr(0,y,.86),[(.19,0),(.19,.34),(.205,.36),(.205,.40),(.17,.52),(.06,.58),(0,.58)],'brass2',22);put(tube([(.05,y,1.42),(.05,y,1.56),(.32,y,1.56),(.42,y,1.40),(.42,1.2,1.40)],.032,'copper',7),M);put(tube([(-.18,y,1.20),(-.40,y,1.20),(-.44,y,1.05)],.028,'steel',6),M)
    put(tube([(-.44,-1.0,1.05),(-.44,1.0,1.05)],.04,'steel',7),M);put(tube([(.42,1.2,1.40),(.42,1.55,1.40),(.42,1.55,2.65)],.05,'copper',8),M)
    F_=M@Tr(0,-1.22,.66)@Rx(90);L_(F_,[(.52,0),(.52,.09),(.45,.09),(.45,0)],'steel',36);[put(tube([(0,0,.05),(.46*cos(a),.46*sin(a),.05)],.022,'steel',6),F_) for a in np.linspace(0,2*pi,7)[:-1]];L_(F_,[(.08,-.05),(.08,.14),(0,.14)],'brass2',16)
    tube([M@Vector((0,1.05,.66)),M@Vector((0,3.0,.66))],.05,'steel',10);tube([(-.55,2.2,.66),(-2.4,2.2,1.55)],.045,'steel',9);L_(Tr(-.55,2.2,.42),[(.0,0),(.22,0),(.24,.2),(.2,.42),(0,.46)],'smoked',18)
    for s in(-1,1):[B_(W['e' if s>0 else 'w']@Tr(-1.0+.18*k,0,1.7),-.02,.10,.0,.06,-.45,.45,'ash',bev=0) for k in range(8)]
    portw(W['w']@Tr(-1.6,0,1.65)@Rx(-90),.32);portw(W['e']@Tr(1.5,0,1.65)@Rx(-90),.32)
    for i,(x,z) in enumerate(((1.2,1.75),(1.45,1.72),(1.7,1.75))):L_(W['s']@Tr(x-.4,0,z)@Rx(-90),[(.11,0),(.11,.04),(.095,.05)],'brass2',20);L_(W['s']@Tr(x-.4,0,z)@Rx(-90),[(.095,.035),(0,.035)],'dial',18)
    door_2(W['n']@Tr(-1.3,0,0),.9,2.0);basket(1.9,2.4,0,.6,.45,.4);L_(Tr(1.95,-2.2,0),[(.26,0),(.28,.1),(.28,.6),(.24,.66),(0,.66)],'copper',20)
    who('austria:point',.75,1.0,0,(-.5,.1));who('england:stand',.55,2.1,0,(-.4,.6));[lampw(m) for m in(W['e']@Tr(-.2,0,2.0),W['s']@Tr(-1.5,0,2.0))];glow((.3,0,2.3),36,(1,.86,.66),.4);glow((-1.9,0,2.1),12,(.85,.93,1),.4);S_.cam((1.55,-2.5,1.78),(-.75,.7,.98),92,.40)
# ------------------------------------------------ the engineers' cabin
with setting('cabin',5) as S_:
    W=shed(-2.1,2.1,-2.4,2.4,2.55,up='canv',beams=None);[girder((-2.05,y,2.32),(2.05,y,2.32),(0,0,.2),.18,11,.014) for y in(-1.4,.2,1.8)]
    for y0,y1 in((-2.2,-.35),(.05,1.95)):           # canvas bunks on light frames, two high
        for z in(.50,1.42):
            V=[(-2.05+.78*i/6,y0+(y1-y0)*j/10,z-.10*sin(pi*i/6)*(1 if 0 else .8)) for i in range(7) for j in range(11)];reg(new('bunk',V,[(i*11+j,(i+1)*11+j,(i+1)*11+j+1,i*11+j+1) for i in range(6) for j in range(10)]),'canv');tube([(-1.27,y0,z),(-1.27,y1,z)],.022,'ash',6);B_(I4,-1.95,-1.37,y0+.05,y0+.42,z-.03,z+.09,'silkp',bev=.04);B_(I4,-1.98,-1.33,y0+.9,y1-.03,z-.05,z+.05,'navy' if z<1 else 'drape',bev=.03)
        for y in(y0,y1):tube([(-1.27,y,0),(-1.27,y,2.3)],.02,'ash',6)
    for y in(-1.3,1.05):portw(W['w']@Tr(-y,0,1.80 if 0 else 1.92)@Rx(-90),.20)
    zt=.92;B_(I4,.0,1.32,-.62,.62,zt-.04,zt,'mahog2',bev=.01);[tube([(x,y,zt),(x,y,0)],.022,'ash',6) for x in(.08,1.24) for y in(-.54,.54)];flatw=1.16
    o=uvface([(.66+x,y,zt+.006) for x,y in((.53,-.58),(.53,.58),(-.53,.58),(-.53,-.58))],'livemap',[(0,0),(1,0),(1,1),(0,1)]) if 'livemap' in MATS else None
    M=W['e'];portw(M@Tr(1.35,0,1.70)@Rx(-90),.27);door_2(M@Tr(-1.55,0,0),.9,2.0,'canv');portw(M@Tr(-1.55,.045,1.52)@Rx(-90),.20)
    [B_(W['n']@Tr(x,0,0),-.32,.32,.02,.42,.02,1.05,'mahog',bev=.02) for x in(-1.3,-.6)];L_(Tr(1.0,2.05,1.05),[(.10,0),(.12,.06),(.10,.16),(.05,.19),(.012,.23),(0,.23)],'copper',18);[L_(Tr(x,2.0,1.05),[(.035,0),(.04,.08),(.034,.08),(.03,.01),(0,.01)],'cream_',12) for x in(1.28,1.42,.72)]
    who('russia:lapel',-.45,-.15,0,(.6,0));who('italy:welcome',.55,1.15,0,(.6,-1));who('austria:table',1.55,-.35,0,(.5,.1));[lampw(m) for m in(W['n']@Tr(-.1,0,1.9),)]
    L_(Tr(.62,0,2.05),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',14);glow((.62,0,1.88),12,(1,.80,.54),.15);glow((0,-1.4,2.1),14,(1,.86,.66),.4);glow((.3,1.4,2.1),12,(1,.86,.66),.4);S_.cam((.35,-2.15,1.80),(.18,1.2,1.02),94,.40)
# ------------------------------------------------ the pantry, over the counter from the corridor
with setting('pantry',6) as S_:
    W=shed(-2.8,2.8,-2.6,2.6,2.85);B_(I4,-1.9,2.75,-.35,.25,.0,.98,'mahog',bev=.02);B_(I4,-2.0,2.8,-.45,.35,.98,1.03,'mahog2',bev=.015)
    for i in range(5):B_(I4,-1.85+.92*i,-1.03+.92*i,-.385,-.35,.12,.86,'mahog2',bev=.01)
    M=W['n'];r=np.random.default_rng(6)
    for z in(1.25,1.65,2.05):
        B_(M,-2.6,2.6,.02,.30,z-.02,z,'ash',bev=0);tube([M@Vector((-2.6,.31,z+.06)),M@Vector((2.6,.31,z+.06))],.008,'brass2',4)
        for x in np.arange(-2.45,2.5,.19):
            q=r.integers(4);P={0:[(.04,0),(.05,.10),(.044,.10),(.036,.01),(0,.01)],1:[(.045,0),(.05,.12),(.045,.17),(.016,.22),(.014,.29),(0,.29)],2:[(.07,0),(.09,.03),(.02,.012),(0,.01)],3:[(.035,0),(.004,.01),(.004,.08),(.036,.12),(.036,.18),(.030,.13),(0,.10)]}[int(q)];L_(M@Tr(x,.16,z),P,['cream_','drape','cream_','silkp'][int(q)],12)
    B_(M,-2.6,2.6,.02,.55,0,.92,'mahog',bev=.02);B_(M,-2.65,2.65,.0,.6,.92,.96,'mahog2',bev=.01)
    L_(Tr(1.9,-.05,1.03),[(.10,0),(.17,.05),(.19,.2),(.17,.38),(.08,.46),(.03,.52),(0,.53)],'copper',24);tube([(1.72,-.15,1.10),(1.60,-.22,1.10),(1.60,-.22,1.05)],.012,'brass2',6)
    [L_(Tr(x,-.12,1.03),[(.09,0),(.10,.012),(0,.012)],'cream_',16) for x in(-1.4,-.7,.1)];[L_(Tr(x,-.12,1.042),[(.03,0),(.045,.07),(.038,.07),(.026,.01),(0,.01)],'cream_',14) for x in(-1.4,-.7,.1)]
    portw(W['e']@Tr(1.3,0,1.75)@Rx(-90),.32);door_2(W['w']@Tr(1.4,0,0),1.0,2.15);basket(2.3,-2.1,0,.7,.5,.45);basket(1.5,-2.2,0,.6,.5,.4)
    who('france:table',-.4,.72,0,(-.4,-3));who('england:lean',-1.05,-.95,0,(-.4,.9));who('russia:lapel',.25,-1.1,0,(-.3,.4));[lampw(m) for m in(W['w']@Tr(-.6,0,1.95),W['e']@Tr(-.8,0,1.95))];[glow((x,-.9,2.25),24,(1,.86,.66),.3) for x in(-1.4,1.4)];glow((0,1.5,2.2),18,(1,.86,.66),.3);S_.cam((-2.45,-1.35,1.80),(.9,.75,1.05),96,.35)
for m in bpy.data.materials:
    if m.name.split('.')[0]!='dimglow':m.cycles.emission_sampling='NONE'
