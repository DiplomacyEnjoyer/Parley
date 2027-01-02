# One creepy room instead of two, made for this airship, and a bartender who is one of the staring men. For the verdict of 2 Jan 2027, 18:36 UTC (a sauna, fewer men than the court, it must belong in the ship). Rough pictures. Run by new_rooms.py after new_baths3.py.
# Views: pod,pod2 (under the balloon, upstairs) . sun,sun2 (sun bath at the stern, beside the back deck) . stare (the bar)
emis('porth',(.22,.48,.95),1.3);emis('seamw',(1,.50,.18),1.6);mat('enamw',(.84,.82,.76),.28);mat('slatw',(.80,.77,.69),.45);tilep('t_white',(226,222,208),(150,146,132),8,8,.10)
def ring4(E,k0,k1,z0,z1,m,T,seat=True):  # one curved bench of slats with a closed front
    n=len(T);reg(new('fr4',[E(k0,t,z) for t in T for z in(z0,z1-.03)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]),m[1],smooth=False)
    for i in range(6):
        a,b=[k0+(k1-k0)*(i+q)/6 for q in(.04,.90)];V=[E(k,t,z) for t in T for k,z in((a,z1-.03),(a,z1),(b,z1),(b,z1-.03))];reg(new('sl4',V,[(4*j+q,4*j+(q+1)%4,4*j+4+(q+1)%4,4*j+4+q) for j in range(n-1) for q in range(4)]),m[0],smooth=False)
    tube([E(k0-.004,t,z1-.02) for t in T],.022,m[2],6)
def wallin(E,T,Z,m):  # a wall of revolution-like panels between two heights, k may change with the height
    n,q=len(T),len(Z);return reg(new('wl4',[E(k,t,z) for t in T for k,z in Z],[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(n-1) for j in range(q-1)]),m)
# ---------------------------------------------------------------- under the balloon: a low warm oval of cloth on thin gilt ribs; the pipe that keeps the balloon warm goes up through the middle, and the men sit round it
def r_pod():
    a,b=3.8,4.25;E=sq_(a,b,2.6);T=np.linspace(-.02,pi+.02,73);Z=[(.985,0),(1.0,.9),(.99,1.6),(.95,2.15),(.85,2.60),(.68,2.92),(.45,3.13),(.20,3.24),(.03,3.26)]
    wallin(E,T,Z[:3],'mahog');wallin(E,T,Z[2:],'tcanv2')
    for t in np.linspace(.0,pi,8):tube([E(k-.012,t,z) for k,z in spl([(k,z) for k,z in Z],4)],.020,'gilt',6)
    for k,z in((.985,1.6),(.845,2.60)):tube([E(k,t,z) for t in T],.020,'gilt',6)
    lid(a+.1,-.1,b+.2,3.5);planks(-a,a,0,b,.14);knockwall4(a,3.4)
    ring4(E,.60,.79,0,.43,('mahog2','mahog','gilt'),T);ring4(E,.79,.985,.43,.86,('mahog2','mahog','gilt'),T)
    for i in range(7):
        t=pi/14*(2*i+1);p=E(.983,t,1.98);q=E(.983,t+.02,1.98)-E(.983,t-.02,1.98);M=Matrix.Translation(p)@Rz(math.degrees(math.atan2(q.y,q.x)))@Rx(-82) if 0 else Matrix.Translation(p+(Vector((0,1.6,1.98))-p).normalized()*.17)@(Vector((0,1.6,1.98))-p).to_track_quat('Z','Y').to_matrix().to_4x4()
        L_(M,[(0,0),(.185,0)],'porth',28);L_(M,[(.185,-.02),(.185,.03),(.215,.045),(.245,.02),(.245,-.05)],'gilt',28);glow(p+(Vector((0,1.6,1.6))-p).normalized()*.25,2.2,(.55,.75,1.),.12)
    c_=(0,2.0);M=Tr(*c_,0)   # the pipe
    L_(M,[(.62,0),(.62,.10),(.50,.12),(.50,.16)],'soot',40);[tube([(.46*cos(t),c_[1]+.46*sin(t),.14),(.46*cos(t),c_[1]+.46*sin(t),.62)],.018,'soot',5) for t in np.linspace(0,2*pi,25)];L_(M,[(.40,.12),(.40,.60)],'ember',36);L_(M,[(.52,.62),(.52,.68),(.34,.80),(.18,1.0),(.18,2.75),(.24,2.95),(.50,3.18),(.72,3.24)],'copper',40)
    for z in(1.0,1.75,2.5):L_(M@Tr(0,0,z),[(.18,-.03),(.205,-.02),(.205,.02),(.18,.03)],'brass2',36)
    glow((0,c_[1]-.75,.35),14,(1,.34,.09),.35);glow((0,c_[1]+.75,.35),14,(1,.34,.09),.35);glow((0,1.0,2.7),7,(1,.66,.36),.3);glow((0,3.2,2.75),7,(1,.66,.36),.3)
    eye=(.3,.9,1.66)
    for k,z,t,kd in((.865,.86,26,0),(.865,.86,62,1),(.865,.86,118,0),(.865,.86,154,1),(.67,.43,44,1),(.67,.43,90,0),(.67,.43,136,1)):
        t=rad(t);p=E(k,t,0);oldman(('bench','suit')[kd],Tr(p.x,p.y,z-.46)@Rz(math.degrees(math.atan2(p.y-1.3,p.x))+90),eye)
    bigmap(Tr(-1.75,.08,1.12)@Rz(180),1.5);clock_(Tr(-1.75,.12,2.62),k=.36);plate(Tr(1.45,.03,1.75)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125);steam(-a,a,.05,b,.05,3.2,.07)
def knockwall4(a,H):
    for p,q in((-a,-.56),(.56,a)):B_(I4,p,q,-.06,0,0,1.05,'mahog',bev=0);B_(I4,p,q,-.06,0,1.05,H,'tcanv2',bev=0);B_(I4,p,q,-.02,.03,1.03,1.08,'gilt',bev=0)
    B_(I4,-.56,.56,-.06,0,2.2,H,'tcanv2',bev=0);knockdoor(I4,'italy:stand')
# ---------------------------------------------------------------- the sun bath: everything white, clean and bright, the war behind them in the glass; seven men, all alike, all at the same distance, and they never look round
def r_sun():
    a,b=3.7,4.7;at=cage(a,b,n=14,hoops=(.95,3.15),low=False,skin='enamw');E=lambda k,t,z:Vector((a*k*cos(t),b*k*sin(t),z));T=np.linspace(.0,pi,73)
    for o in OBJ[-60:]:pass
    tq([(-a,-.05,.002),(a,-.05,.002),(a,b*.93,.002),(-a,b*.93,.002)],'t_white') if 0 else disc(1,0,-9,'t_white')
    V=[E(.91,t,.002) for t in T]+[Vector((-a*.91,-.05,.002)),Vector((a*.91,-.05,.002))];o=new('fl4',V,[tuple(range(len(V)))]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(V[l.vertex_index].x,V[l.vertex_index].y)) for l in o.data.loops];o.data.materials.append(MATS['t_white']);OBJ.append(o)
    wallin(E,T,[(.90,-.1),(.965,.5),(.985,.93)],'enamw');ring4(E,.60,.72,0,.24,('slatw','enamw','gilt'),T);ring4(E,.72,.90,.24,.62,('slatw','enamw','gilt'),T)
    for p,q in((-a,-.56),(.56,a)):B_(I4,p,q,-.06,0,0,3.9,'enamw',bev=0);B_(I4,p,q,-.02,.025,1.05,1.09,'gilt',bev=0)
    B_(I4,-.56,.56,-.06,0,2.2,3.9,'enamw',bev=0);knockdoor(I4,'italy:stand')
    M=Tr(0,1.75,0);L_(M,[(.44,0),(.44,.06),(.36,.10),(.36,.72),(.42,.76),(.42,.82),(.0,.90)],'enamw',40);[L_(M@Tr(0,0,z),[(.365,-.02),(.385,0),(.365,.02)],'gilt',40) for z in(.16,.42,.68)];L_(M@Tr(0,0,.88),[(.10,0),(.10,.05),(.16,.10),(.13,.12),(0,.12)],'gilt',24)
    eye=(.0,.5,1.66)
    for i in range(7):t=rad(18+24*i);p=E(.79,t,0);oldman('suit',Tr(p.x,p.y,.16)@Rz(math.degrees(math.atan2(p.y-.6,p.x))+90),eye)
    bigmap(Tr(-1.95,.08,1.15)@Rz(180),1.5);clock_(Tr(0,.12,2.85),k=.42);plate(Tr(1.55,.03,1.75)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125);[glow((x,1.6,3.3),12,(1,.95,.86),.6) for x in(-1.6,1.6)]
if WANT('pod','pod2'):
    with place('pod pod2',Tr(0,-4.2,2.2)@Rz(90)) as P_:
        mat('tcanv2',(.78,.62,.40),.85);r_pod();who('england_swim:lapel',-1.75,1.5,0,(.8,1.9));who('austria_swim:welcome',1.75,1.35,0,(-1,1.5));P_.cam('pod',(.55,.28,1.68),(-.10,3.3,1.42),104,.75);P_.cam('pod2',(-2.0,3.05,2.1),(.55,.5,1.25),102,.75)
if WANT('sun','sun2'):
    with place('sun sun2',ASTERN) as P_:
        r_sun();who('england_swim:lapel',-1.60,1.5,0,(.8,1.6));who('austria_swim:welcome',1.65,1.45,0,(-.9,1.6));P_.cam('sun',(.25,.22,1.70),(-.05,3.6,1.30),104,.05);P_.cam('sun2',(2.05,2.9,1.72),(-.9,.5,1.25),100,.1)
if WANT('stare'):
    def bartender(x,y,to):  # one of the staring men: bare chest, bow tie, arms folded
        M=Tr(x,y-.02,.22)@Rz(math.degrees(math.atan2(to[1]-y,to[0]-x))-90);oldman('bench',M,(1.55,.85,1.74))
        k=set(OBJ)
        for s in(-1,1):put(reg(new('bow',[(0,.0,.0),(s*.085,.01,.045),(s*.085,.01,-.045)],[(0,1,2)]),'bk',smooth=False),M@Tr(0,.135,1.245))
    plate=lambda *a:None
    with place('stare',BESIDE) as P_:
        E=bar()
        for n_9,t,k,to in(('england:table',133,.455,(-.5,4)),('russia:welcome',102,.43,(.6,4.))):p=E(k,rad(t),0);who(n_9,p.x,p.y,0,to)
        [glow((x,1.2,3.1),16,(1,.86,.66),.4) for x in(-1.6,1.6)];glow((0,2.9,3.0),12,(1,.9,.75),.5);P_.cam('stare',(1.25,1.15,1.70),(-.25,3.3,1.42),84,.15)
