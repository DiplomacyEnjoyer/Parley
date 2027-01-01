# The roof terrace, second version: no box on top of the ship, but an oval cut out of the balloon's crown, where the cloth runs up to a laced rim. Run by new_rooms.py (views top, topout, dock, aloft).
# Balloon as HULL=zep in old_hull.py (branch claude/project-thread-s7yyhk): cotton over 24 flat sides, radius 8.8 m. The deck is z=0, the bow is +y.
from mathutils import geometry as _geo
R8,OX,OY=8.8,2.75,4.5;_a=rad(15);PX=[R8*sin(k*_a) for k in range(-2,3)];PZ=[R8*cos(k*_a) for k in range(-2,3)];DK=float(np.interp(OX,PX,PZ));hz=lambda x:float(np.interp(x,PX,PZ))-DK
ov=lambda t,k=1.,n=2.3:(OX*k*np.sign(cos(t))*abs(cos(t))**(2/n),OY*k*np.sign(sin(t))*abs(sin(t))**(2/n))
def inov(x,y,k=1.,n=2.3):return (abs(x)/(OX*k))**n+(abs(y)/(OY*k))**n<1
mat('zc1',(.56,.43,.262),.92);mat('zc2',(.49,.37,.218),.92);mat('zc3',(.60,.47,.298),.92);mat('zseam',(.36,.26,.14),.9);mat('zin',(.50,.38,.22),.9)
def crown():
    YB_,YE=-9.,9.;prof=[(-112,.0),(-110.5,.24),(-107,.52),(-102,.78),(-96,.94),(-89,1),(-9,1),(9,1),(3+9,1),(16,.985),(22,.90),(28,.73),(33,.50),(36,.22),(37,0)]
    ys=[y for y,_ in prof];rr=lambda y:R8*float(np.interp(y,ys,[r for _,r in prof]));Y=sorted(set(list(np.arange(-112,37.1,1.0))+[-9.,9.]));V=[];F=[]
    for y in Y:
        for i in range(24):t=i*_a;V.append((rr(y)*sin(t),y,rr(y)*cos(t)-DK))
    for j in range(len(Y)-1):
        for i in range(24):
            if -9.001<Y[j] and Y[j+1]<9.001 and i in(22,23,0,1):continue
            F.append((j*24+i,j*24+(i+1)%24,(j+1)*24+(i+1)%24,(j+1)*24+i))
    o=reg(new('zh',V,F),'zc1',smooth=False);o.data.materials.append(MATS['zc2']);o.data.materials.append(MATS['zc3']);g=np.random.default_rng(5);pick={}
    for f in o.data.polygons:
        cx=f.center;k=(int((cx.y+200)//8),int((math.atan2(cx.x,cx.z+DK)%(2*pi))/_a));pick.setdefault(k,g.choice([0,0,0,0,1,2]));f.material_index=int(pick[k])
    # the crown itself, with the oval cut out
    from mathutils import Vector as V2
    P=[V2((x,y)) for y in(-9.,9.) for x in PX];E_=[(i,i+1) for i in range(4)]+[(5+i,6+i) for i in range(4)];n0=len(P);N=96;P+=[V2(ov(2*pi*i/N+.003)) for i in range(N)];E_+=[(n0+i,n0+(i+1)%N) for i in range(N)]
    # creases run along x = const: add their points outside the oval
    for k,x in enumerate(PX):
        yy=[y for y in np.arange(-9,9.01,.5) if not inov(x,y,1.02)];prev=None
        for y in yy:
            if y in(-9.,9.):i=(0 if y<0 else 5)+k
            else:i=len(P);P.append(V2((x,y)))
            if prev is not None and abs(y-prev[1])<.51:E_.append((prev[0],i))
            prev=(i,y)
    v,_,f,*_r9=_geo.delaunay_2d_cdt(P,E_,[],0,1e-5);keep=[q for q in f if not inov(sum(v[i].x for i in q)/3,sum(v[i].y for i in q)/3)]
    reg(new('zcrown',[(p.x,p.y,hz(p.x)) for p in v],keep),'zc1',smooth=False)
    for i in range(24):
        t=i*_a;L=[]
        for y in np.arange(-111.5,36.6,.5):
            x=rr(y)*sin(t);z=rr(y)*cos(t)-DK
            if z>-.5 and inov(x,y,1.06):
                if len(L)>1:tube(L,.022,'zseam',4)
                L=[]
            else:L.append((x*1.001,y,z+.008))
        tube(L,.022,'zseam',4)
    for y in np.arange(-105,34,8.):
        if abs(y)<4.9:continue
        tube([(rr(y)*sin(t*_a)*1.001,y,rr(y)*cos(t*_a)-DK+.008) for t in list(range(24))+[0]],.03,'zseam',4)
def rimz(x):return max(.0,hz(x))+.05
def terrace(gate=(-1.9,-.9),hood=True):
    crown();T=np.linspace(0,2*pi,121);R_=[(*ov(t),rimz(ov(t)[0])) for t in T]
    # the well: cloth-covered coaming from the deck up to the rim; the rim is one bent ash rail, wrapped in leather where hands go
    reg(new('coam',[q for (x,y,z) in R_ for q in((x*.985,y*.985,-.03),(x*.985,y*.985,z))],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(120)]),'mahog');tube(R_,.075,'mahog2',10)
    # lacing: the cloth is tied to the rim through brass eyelets, as a sail is to its boom
    E9=[ov(t,1.085) for t in np.linspace(0,2*pi,105)[:-1]];[L_(Tr(x,y,hz(x)+.004),[(.026,0),(.026,.008),(.012,.010)],'brass2',8) for x,y in E9];Q9=[ov(t,1.0) for t in np.linspace(0,2*pi,105)[:-1]+pi/104]
    for i,(x,y) in enumerate(E9):a=Q9[i];b=Q9[i-1];[tube([(x,y,hz(x)+.014),(q[0],q[1],rimz(q[0])+.055)],.0075,'rope',4) for q in(a,b)]
    tube([(*ov(t,1.12),hz(ov(t,1.12)[0])+.01) for t in T],.020,'zseam',5)
    # the deck: thin laid planks that follow the oval, with a margin plank round them
    r=np.random.default_rng(12);B9=.155;half=lambda x,k:OY*k*max(0,1-(min(abs(x)/(OX*k),1))**2.3)**(1/2.3)
    for m_,c9 in(('pl0',(.50,.35,.20)),('pl1',(.56,.40,.235)),('pl2',(.44,.305,.17))):mat(m_,c9,.6)
    for x in np.arange(-OX,OX,B9):
        h=min(half(x,.95),half(x+B9,.95));y=-h-r.uniform(0,2)
        while y<h:
            L=r.uniform(2.2,3.6);a0,a1=max(y,-h),min(y+L,h);y+=L
            if a1-a0<.05:continue
            for p,q in(((a0,a1),)):
                if q-p>.04:B_(I4,x+.003,x+B9-.003,p,q-.005,-.022,0,'pl%d'%r.integers(3),bev=0)
    V=[(*ov(t,k),-.004+.008*(k<1)) for t in T for k in(.915,.99)];reg(new('margin',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(120)]),'mahog2',smooth=False);V=[(*ov(t,.99),-.03) for t in T[:-1]]
    for s in(-1,1):reg(new('under',[(s*.60,y,-.03) for y in(-4.6,4.6)]+[(s*OX,y,-.03) for y in(4.6,-4.6)],[(0,1,2,3)]),'brown_',smooth=False) if 0 else None
    # the wind harp: it grows out of the rim round the forward end, and the rim is its sounding box
    H0,H1=rad(38),rad(142);HT=pi/2-(pi/2-H0)*np.sin(np.linspace(pi/2,-pi/2,61));u_=lambda t:min(1,abs(t-pi/2)/(pi/2-H0));top=lambda t:rimz(ov(H0)[0])+.25+.45*(1-u_(t)**2)+2.15*max(0,1-u_(t)**2.3)**.52
    sb=[(k,z) for k,z in((.965,.0),(.965,.24),(1.03,.24),(1.03,.0))];reg(new('sbox',[(*ov(t,k),rimz(ov(t)[0])+z) for t in HT for k,z in sb],[(4*i+j,4*i+4+j,4*i+4+(j+1)%4,4*i+(j+1)%4) for i in range(60) for j in range(4)]+[(0,1,2,3),(243,242,241,240)]),'mahog2',smooth=False)
    G=[(*ov(t),top(t)) for t in HT];G[0]=(*G[0][:2],rimz(G[0][0]));G[-1]=(*G[-1][:2],rimz(G[-1][0]));tube(G,.050,'mahog2',9)
    for k,t in enumerate(np.linspace(H0+.05,H1-.05,46)):
        x,y=ov(t);z0=rimz(x)+.24;tube([(x,y,z0),(x,y,top(t)-.03)],.003+.002*abs(sin(k*.37)),'gilt',4);L_(Tr(x,y,z0),[(.011,0),(.011,.05),(0,.055)],'brass2',8)
    for t in np.linspace(H0+.16,H1-.16,7):x,y=ov(t,.963);x2,y2=ov(t+.01,.963);M=Tr(x,y,rimz(x)+.12)@Rz(math.degrees(math.atan2(y2-y,x2-x)))@Rx(-90)@Ry(180)@Rx(180);L_(M,[(.062,0),(.064,.008),(.048,.010),(.044,.002),(0,.002)],'gilt',20)
    # thin stanchions and two ropes all the way round; one gap where the kite basket is moored
    def rail(t0,t1):
        N=max(2,int(abs(t1-t0)*9));A=[(*ov(t),rimz(ov(t)[0])) for t in np.linspace(t0,t1,N)];o9=lambda p,h:(p[0]*(1+.035*h),p[1]*(1+.02*h),p[2]+h)
        for p in A:tube([p,o9(p,.98)],.014,'alu',6);ball(I4,o9(p,1.0),.028,'brass2',8)
        for h,r9,m9 in((.95,.021,'leathb'),(.62,.011,'rope'),(.32,.011,'rope')):
            L=[]
            for a,b in zip(A,A[1:]):
                for s in(0,.25,.5,.75):q=Vector(o9(a,h)).lerp(Vector(o9(b,h)),s);q.z-=.05*sin(pi*s);L.append(q)
            tube(L+[Vector(o9(A[-1],h))],r9,m9,6)
    tg=lambda y:math.asin(max(-1,min(1,np.sign(y)*(abs(y)/OY)**(2.3/2))));ga,gb=tg(gate[0]),tg(gate[1])   # starboard: angles round 0
    rail(gb,H0);rail(H1,pi+rad(62));rail(-rad(62),ga)
    # today's little open lift, 1.3 x 1.5 m, arrives here under a canvas hood, as over a yacht's companionway (the climb through the balloon is about 17 m)
    LY=-3.35;M=Tr(0,LY,0)
    B_(M,-.65,.65,-.75,.75,.0,.03,'ash',bev=.005);B_(M,-.69,.69,-.79,.79,-.03,.012,'mahog2',bev=.005)
    for x in(-.63,.63):[tube([M@Vector((x,y,0)),M@Vector((x,y,2.02))],.022,'brass2',7) for y in(-.73,.73)];[tube([M@Vector((x,y,.05)),M@Vector((x,y,1.98))],.008,'brass2',4) for y in np.arange(-.58,.6,.145)]
    for z in(.06,1.0,2.02):tube([M@Vector(p) for p in((.63,.73,z),(.63,-.73,z),(-.63,-.73,z),(-.63,.73,z))],.013,'brass2',5)
    tube([M@Vector((x,.73,2.02)) for x in(-.63,.63)],.016,'brass2',6);[put(lathe([(.045,.10),(.038,1.0),(.045,1.98)],'leathb',n=7),M@Tr(-.58+.055*k,.74+.02*(-1)**k,0)) for k in range(5)]   # its curtain, drawn aside
    HP=[(LY+1.02,2.34),(LY+.62,2.36),(LY+.15,2.36),(LY-.45,2.32),(LY-.86,2.20),(LY-1.04,1.35)];cs=[]
    for k,(y,h) in enumerate(HP):
        P=[(.84*np.sign(cos(t))*abs(cos(t))**.5,y+.14*(1-sin(t)),.02+h*abs(sin(t))**.55) for t in np.linspace(0,pi,33)];cs.append(P);tube(P,.018 if k else .030,'ash',7)
    V=[(p[0]*1.012,p[1],p[2]+.012) for P in cs for p in P];reg(new('hood',V,[(33*a+i,33*a+i+1,33*a+34+i,33*a+33+i) for a in range(5) for i in range(32)]),'tcanv');glow((0,LY+.1,1.85),5,(1,.82,.55),.1)
    # the map at elbow height on a light folding stand, two cane chairs out of the way
    B_(Tr(-.15,1.15,0),-.66,.66,-.60,.60,.965,1.0,'mahog2',bev=.02);uvface([(x-.15,1.15+y,1.004) for x,y in((-.58,-.53),(.58,-.53),(.58,.53),(-.58,.53))],'livemap',[(0,0),(1,0),(1,1),(0,1)])
    for s in(-1,1):tube([(-.15+s*.5,.68,.96),(-.15+s*.5,1.62,0)],.018,'ash',7);tube([(-.15+s*.5,1.62,.96),(-.15+s*.5,.68,0)],.018,'ash',7)
    armch(Tr(-1.75,-1.75,0)@Rz(60),'wicker')
    # the winch for the kite line, beside the gap
    M=Tr(1.62,-2.45,0);[B_(M,min(s*.30,s*.34),max(s*.30,s*.34),-.22,.22,0,.62,'mahog2',bev=.01) for s in(-1,1)];L_(M@Tr(-.28,0,.48)@Ry(90),[(.20,0),(.20,.03),(.11,.04),(.11,.52),(.20,.53),(.20,.56),(0,.56)],'mahog',20);[hp_(M@Tr(-.22+k*.045,0,.48)@Ry(90),(0,0,0),.125,.018,'rope',n=18) for k in range(11)];tube([M@Vector(p) for p in((.34,0,.48),(.44,0,.48),(.44,.20,.62),(.56,.20,.62))],.016,'bar_',6)
def kites(a,top_,near=Vector((0,-7,13.5))):  # the line from the winch, and four kites above the basket
    K1=top_+near
    tube([top_,K1+Vector((0,1.6,-1.0))],.018,'rope',5)
    for p,s,a_ in((K1,1.35,14),(top_+Vector((1.0,-19,25)),1.15,16),(top_+Vector((-.5,-31,36.5)),1.15,16),(top_+Vector((1.0,-44,48)),1.15,18)):kite(Matrix.Translation(p)@Rx(a_),s)
    tube([K1+Vector((0,-2,1)),top_+Vector((1,-19,24)),top_+Vector((-.5,-31,35.5)),top_+Vector((1,-44,47))],.016,'rope',5)
def basket(M):
    at=basketcar(M);RG=M@Vector((0,0,3.3));[tube([at(rad(t),.985,1.06),RG],.016,'rope',6) for t in(40,140,220,320)];L_(Matrix.Translation(RG),[(0,-.10),(.07,0),(0,.10)],'bar_',14)
    L_(M,[(.26,.06),(.24,.10),(.07,.20),(.06,.85),(.22,.98)],'wicker',20);B_(M,-.62,.62,-.56,.56,.98,1.015,'mahog2',bev=.02);uvface([M@Vector((x,y,1.021)) for x,y in((-.56,-.51),(.56,-.51),(.56,.51),(-.56,.51))],'livemap',[(0,0),(1,0),(1,1),(0,1)]);return RG
DM=Tr(4.22,-1.4,-.42)@Rz(90)   # moored against the starboard rim, resting on two padded chocks on the cloth
def docked():
    RG=basket(DM);[tube([(3.1,y,hz(3.1)+.02),(4.0,y,-.44),(4.9,y,-.43)],.06,'leathb',8) for y in(-2.1,-.7)];tube([(1.55,-2.4,.6),(2.3,-2.1,1.3),RG],.020,'rope',6);kites(0,RG)
    B_(Tr(2.82,-1.4,.62),-.28,.20,-.42,.42,-.03,0,'ash',bev=.01);B_(I4,2.28,2.56,-1.80,-1.0,.0,.30,'ash',bev=.01)
if WANT('top','topout','dock'):
    with place('top topout dock') as P_:
        terrace();docked()
        for n_9,x,y,to in(('turkey:welcome',-1.25,1.55,(.6,2.0)),('russia:lapel',.95,1.75,(-1,1.2)),('germany:folded',-.1,2.95,(0,1))):who(n_9,x,y,0,to)
        who('italy:welcome',1.55,-1.25,0,(4,-1.4));p=DM@Vector((.55,-.72,.06));who('austria:lapel',p.x,p.y,p.z,(1.5,-1.2))
        P_.cam('top',(.55,-2.25,1.74),(-.10,2.7,1.50),92,.05);P_.cam('topout',(-9.5,8.5,5.4),(.6,-1.2,.1),58,-.05);P_.cam('dock',(-1.35,.35,1.74),(3.6,-1.75,1.15),92,.05)
if WANT('aloft'):
    with place('aloft') as P_:
        terrace();TP=Vector((4.2,-21,8.6));RG=basket(Matrix.Translation(TP))
        A0=Vector((1.55,-2.55,.62));tube([A0.lerp(RG,i/24)-Vector((0,0,1.5*sin(pi*i/24))) for i in range(25)],.022,'rope',6);kites(0,RG,Vector((0,-7,7.5)))
        for n_9,x,y,to in(('england:lean',-1.05,.25,(.5,.0)),('austria:lapel',.35,.80,(-.5,-.2)),('italy:welcome',1.05,-.35,(-.4,.4))):who(n_9,TP.x+x,TP.y+y,TP.z+.06,(TP.x+to[0],TP.y+to[1]))
        who('russia:welcome',1.75,-1.35,0,(3.2,-20));who('turkey:lapel',-1.35,-.9,0,(2,-20))
        P_.cam('aloft',(-.75,2.6,1.80),(1.9,-16,6.6),84,.0)
