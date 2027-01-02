# A creepier place for the old men, for the verdict of 2 Jan 2027, 07:15 UTC: an equivalent of the villa's grotto and the Iron Wheel's night pool. Four different rooms, rough pictures, low light. Run by new_rooms.py after new_baths2.py.
# Views: sho,sho2 (round shower room) . cab,cab2 (two rows of steam cabinets) . tri,tri2 (hot room, tiers) . war,war2 (ballast pool with a glass floor)
tilep('t_bott',(44,92,82),(12,26,24),8,8,.16,True);tilep('t_night',(16,24,36),(6,9,14),10,7,.14);tilep('t_bone',(150,138,112),(70,62,48),8,12,.22,True);tilep('t_floor',(40,46,46),(14,16,16),10,8,.16)
mat('blackw',(.030,.018,.012),.35);mat('soot',(.02,.02,.022),.6);watery('poolc',(.03,.16,.17),.20)
def emis(n,c,s):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=s;MATS[n]=m
emis('ember',(1,.20,.03),5);emis('flame',(1,.55,.20),22);emis('runw',(.75,.88,.9),.22)
AMB=(1,.58,.26)
def davy(x,y,z,w=1.6,k=1.):  # a miner's safety lamp: a flame behind gauze, the only flame one would carry near gas
    M=Tr(x,y,z)@Matrix.Scale(k,4);L_(M,[(.055,0),(.055,.06),(.045,.07),(0,.07)],'brass2',14);L_(M@Tr(0,0,.20),[(.045,0),(.05,.01),(.03,.06),(0,.07)],'brass2',14);L_(M@Tr(0,0,.085),[(0,0),(.014,.02),(.010,.05),(0,.085)],'flame',8)
    for i in range(4):a=pi/2*i+.4;put(tube([(.042*cos(a),.042*sin(a),.07),(.042*cos(a),.042*sin(a),.20)],.004,'brass2',4),M)
    put(tube([(.03*cos(t),0,.27+.03*sin(t)) for t in np.linspace(0,pi,9)],.005,'brass2',4),M)
    if w:glow((x,y,z+.34*k),w,AMB,.04)
def cylw(R,cy,z0,z1,m,a0=0,a1=2*pi,n=72,inward=True):  # a round tiled wall
    A=np.linspace(a0,a1,n+1);o=new('cyl',[(R*cos(a),cy+R*sin(a),z) for a in A for z in(z0,z1)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(round(R*(a1-a0))*(l.vertex_index//2)/n,(z0,z1)[l.vertex_index%2])) for l in o.data.loops];o.data.materials.append(MATS[m]);OBJ.append(o);[setattr(p,'use_smooth',True) for p in o.data.polygons];return o
def disc(R,cy,z,m,r0=0.,n=72):
    V=[(q*cos(t),cy+q*sin(t),z) for q in(r0,R) for t in np.linspace(0,2*pi,n+1)[:-1]];o=new('dsc',V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(V[l.vertex_index][0],V[l.vertex_index][1])) for l in o.data.loops];o.data.materials.append(MATS[m]);OBJ.append(o);return o
def domec(R,cy,z,h,m,n=72):
    Q=[1,.9,.75,.55,.32,.1];V=[(R*q*cos(t),cy+R*q*sin(t),z+h*(1-q*q)) for q in Q for t in np.linspace(0,2*pi,n+1)[:-1]];o=new('dom',V,[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(5) for i in range(n)]+[tuple(range(5*n,6*n))]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(V[l.vertex_index][0],V[l.vertex_index][1])) for l in o.data.loops];o.data.materials.append(MATS[m]);OBJ.append(o);[setattr(p,'use_smooth',True) for p in o.data.polygons]
def lid(a,y0,y1,z):B_(I4,-a,a,y0,y1,z,z+.05,'soot',bev=0);B_(I4,-a,a,y0,y1,-.25,-.2,'soot',bev=0) if z<90 else None
def steam(x0,x1,y0,y1,z0,z1,d=.5,sc=.9,lo=.42,zf=1.):  # drifting banks of steam, thicker towards the floor (picture only)
    m=bpy.data.materials.new('stm');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.remove(N['Principled BSDF']);v=N.new('ShaderNodeVolumeScatter');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=3;g_=N.new('ShaderNodeNewGeometry');L.new(g_.outputs['Position'],t.inputs['Vector']);r=N.new('ShaderNodeMapRange');[setattr(r.inputs[i],'default_value',q) for i,q in((1,lo),(2,.72),(3,d*.12),(4,d))];L.new(t.outputs[0],r.inputs[0]);L.new(r.outputs[0],v.inputs['Density']);L.new(v.outputs[0],N['Material Output'].inputs['Volume']);MATS['stm']=m;B_(I4,x0,x1,y0,y1,z0,z1,'stm',bev=0)
def fall(M,n=46,R=.20,z1=2.22,seed=1):  # water from one head, as falling threads
    g=np.random.default_rng(seed)
    for i in range(n):
        q=R*(.25+.75*g.random()**.5);t=g.uniform(0,2*pi);z=g.uniform(.5,z1);l=g.uniform(.25,.8);k=1+.35*(z1-z)/z1;put(tube([(q*k*cos(t),q*k*sin(t),z),(q*k*1.06*cos(t),q*k*1.06*sin(t),max(.05,z-l))],.0028,'runw',3),M)
def doorwall(a,z1,m,s=1.):  # the flat wall with the door, y = 0
    for p,q in((-a,-.56),(.56,a)):sheet(I4,p,q,0,z1,0,m,s)
    sheet(I4,-.56,.56,2.2,z1,0,m,s);B_(I4,-a,a,-.12,-.08,-.1,z1,'soot',bev=0)
# ---------------------------------------------------------------- 1. the shower room: a round tiled room, a ring of old men under running water, one lamp over the middle, where you stand
def r_sho():
    R=3.75;cy=3.45;H=2.85;cylw(R,cy,0,H,'t_bott',-pi/2+.17,1.5*pi-.17);disc(R,cy,0,'t_floor',.34);domec(R,cy,H,.55,'t_bott');lid(R,cy-R,cy+R,H+.7)
    sheet(I4,-.65,-.5,0,H,-.25,'t_bott');sheet(I4,.5,.65,0,H,-.25,'t_bott');sheet(I4,-.65,.65,2.2,H,-.25,'t_bott')
    tube([(R*.995*cos(t),cy+R*.995*sin(t),H) for t in np.linspace(0,2*pi,73)],.05,'brass2',8);rp=2.72
    tube([(rp*cos(t),cy+rp*sin(t),2.46) for t in np.linspace(0,2*pi,73)],.035,'copper',8)   # one ring of pipe feeds every shower
    L_(Tr(0,cy,0),[(.34,.0),(.34,.012),(.0,.012)],'soot',40);[tube([(r*cos(t),cy+r*sin(t),.014) for t in np.linspace(0,2*pi,33)],.010,'brass2',5) for r in(.34,.25,.16,.07)]
    N_=9;eye=(.1,cy-.5,1.66)
    for i in range(N_):
        a=-pi/2+2*pi*(i+1)/(N_+1);x,y=rp*cos(a),cy+rp*sin(a);M=Tr(x,y,0)@Rz(math.degrees(a)+90);L_(M@Tr(0,0,2.24),[(0,.12),(.03,.11),(.15,.02),(.15,0),(0,0)],'brass2',20);put(tube([(0,0,2.46),(0,0,2.34)],.02,'brass2',6),M);fall(M,64,seed=i+1);oldman('shower',M,eye)
        L_(M,[(.50,0),(.52,.015),(.44,.015),(.40,.004)],'brass2',28)
        b=a+pi/(N_+1)
    tube([(0,cy,H+.5),(0,cy,2.62)],.012,'brass2',6);L_(Tr(0,cy,2.40),[(.30,0),(.10,.17),(.03,.22),(0,.22)],'soot',28);L_(Tr(0,cy,2.38),[(0,-.02),(.06,0),(.06,.06),(0,.1)],'flame',14);glow((0,cy,2.30),62,(1,.74,.42),.07)
    knockdoor(Tr(0,-.25,0),'italy:stand');bigmap(Tr(-R*sin(.55),cy-R*cos(.55)+.10,1.22)@Rz(180-31.5),1.15);clock_(Tr(R*sin(.5),cy-R*cos(.5)+.10,1.95)@Rz(28),k=.40)
    b=-pi/2+2*pi*1.5/10;plate(Tr((R-.06)*cos(b),cy+(R-.06)*sin(b),1.98)@Rz(math.degrees(b)-90)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125);glow((3.2*cos(b),cy+3.2*sin(b),2.45),1.6,AMB,.05)
    steam(-R*.98,R*.98,cy-R*.95,cy+R*.98,.02,H-.03,.30)
# ---------------------------------------------------------------- 2. the steam cabinets: a long dark room, two rows of boxes, only the heads look out, and they all turn to you
def r_cab():
    a,l,H=2.55,9.2,2.75;keep=MATS['tcanv'];MATS['tcanv']=MATS['blackw']
    doorwall(a,H+.9,'t_night');[sheet(Tr(s*a,0 if s>0 else l,0)@Rz(90*s),0,l,0,H,0,'t_night') for s in(-1,1)];sheet(Tr(0,l,0)@Rz(180),-a,a,0,H+.9,0,'t_night');tq([(-a,0,0),(a,0,0),(a,l,0),(-a,l,0)],'t_floor')
    A=np.linspace(0,pi,25);reg(new('brl',[(a*cos(t),y,H+.75*sin(t)) for y in(0,l) for t in A],[(i,i+1,26+i,25+i) for i in range(24)]),'blackw');lid(a+.1,-.1,l+.1,H+.85)
    for y in np.linspace(.1,l-.1,8):tube([((a-.02)*cos(t),y,H+.74*sin(t)) for t in A],.035,'brass2',6)
    eye=(.0,1.6,1.66);Y=[1.35+1.12*i for i in range(7)]
    for s in(-1,1):
        tube([(s*(a-.10),.2,.14),(s*(a-.10),l-.2,.14)],.055,'copper',8);tube([(s*(a-.12),.2,2.05),(s*(a-.12),l-.2,2.05)],.020,'brass2',6)
        for i,y in enumerate(Y):
            M=Tr(s*1.88,y,0)@Rz(90*s);steamcab(M);oldman('bench',M@Tr(0,-.17,.03),eye);B_(M,-.30,.30,-.30,.44,.035,.055,'ember',bev=0);glow(M@Vector((0,.62,.10)),.55,(1,.28,.06),.10)
            q=M@Vector((0,.12,2.02));tube([M@Vector((0,-.55,2.05)),q],.010,'brass2',5);L_(Tr(q.x,q.y,1.98),[(.12,0),(.04,.08),(0,.09)],'brass2',16);L_(Tr(q.x,q.y,1.97),[(0,-.02),(.028,0),(.02,.04),(0,.05)],'flame',8);glow((q.x,q.y,1.93),2.6,AMB,.03)
    M=Tr(0,l-.75,0)@Rz(180);B_(M,-.75,.75,-.7,.8,0,.20,'blackw',bev=.01);M=M@Tr(0,0,.20);steamcab(M);oldman('bench',M@Tr(0,-.17,.03),eye);glow(M@Vector((0,.35,2.0)),4,AMB,.04);glow(M@Vector((0,.9,.15)),1.5,(1,.28,.06),.1)
    bigmap(Tr(0,l-.06,1.75),1.6) if 0 else None
    bigmap(Tr(-1.45,.08,1.15)@Rz(180),1.25);clock_(Tr(1.35,.12,2.15),k=.42);glow((0,.9,2.5),3,AMB,.05);knockdoor(I4,'italy:stand');plate(Tr(a-.03,.62,1.72)@Rz(-90)@Rx(90),'THESE MEN\nARE DEAF',.80,.34,.105)
    steam(-a+.02,a-.02,.05,l-.05,.02,H+.05,.16);MATS['tcanv']=keep
# ---------------------------------------------------------------- 3. the hot room: a steep half round of tiers over a glowing grate, men in towels looking down at you like a court
def r_tri():
    R,cy,H=4.3,.9,5.0;wf=cylw(R,cy,0,H,'t_bone',-.21,pi+.21);doorwall(R,H,'t_bone');domec(R,cy,H,.5,'blackw');lid(R+.1,-.1,cy+R+.1,H+.6);tq([(-R-.1,-.05,-.12),(R+.1,-.05,-.12),(R+.1,cy+R,-.12),(-R-.1,cy+R,-.12)],'soot');disc(1.75,cy,0,'t_floor',1.15);[tq([(s*1.14,-.05,.0),(s*R,-.05,.0),(s*R,cy+.02,.0),(s*1.14,cy+.02,.0)],'t_floor') for s in(-1,1)];disc(1.15,cy,-.10,'ember')
    L_(Tr(0,cy,0),[(1.20,-.1),(1.20,.02),(1.10,.02),(1.10,-.1)],'soot',48)
    for x in np.linspace(-1.05,1.05,15):w=(1.12**2-x*x)**.5;B_(I4,x-.045,x+.045,cy-w,cy+w,-.03,.01,'soot',bev=0)
    eye=(0,cy,1.66);T=[(1.75+.64*i,.52*(i+1)) for i in range(4)];A=np.linspace(-.02,pi+.02,49)
    for r,z in T:
        arc=lambda q,h:[(q*cos(t),cy+q*sin(t),h) for t in A];V=arc(r,z-.52)+arc(r,z)+arc(r+.66,z);n=49
        reg(new('rise',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)]),'blackw',smooth=False);reg(new('trd',V,[(n+i,n+i+1,2*n+i+1,2*n+i) for i in range(n-1)]),'mahog',smooth=False);tube(arc(r,z),.03,'mahog2',6)
        for s in(0,1):x=(1,-1)[s];quad_([(x*r,cy-.02,0),(x*(R),cy-.02,0),(x*(R),cy-.02,z),(x*r,cy-.02,z)],'blackw')
    for i,(r,z) in enumerate(T):
        for j,t in enumerate({0:(32,148),1:(14,58,92,128),2:(36,74,108,146,168),3:(18,54,90,124,156)}[i]):
            t=rad(t);oldman(('bench','suit')[(i+j)%2],Tr((r+.27)*cos(t),cy+(r+.27)*sin(t),z-.46)@Rz(math.degrees(t)+90),eye)
    for i in range(7):t=rad(12+26*i);davy(3.95*cos(t),cy+3.95*sin(t),2.10,0);davy(4.1*cos(t),cy+4.1*sin(t),3.2,2.2,1.5)
    glow((0,cy,.12),42,(1,.30,.07),.9);tube([(0,cy,H+.4),(0,cy,4.0)],.014,'brass2',6);L_(Tr(0,cy,3.78),[(.34,0),(.10,.2),(0,.24)],'soot',28);glow((0,cy,3.7),26,(1,.7,.4),.06)
    bigmap(Tr(-1.75,.08,1.25)@Rz(180),1.5);clock_(Tr(0,.12,2.75),k=.5);knockdoor(I4,'italy:stand');plate(Tr(1.45,.03,1.95)@Rx(90)@Rz(0) if 0 else Tr(1.55,.04,1.9)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125)
    steam(-R,R,.05,cy+R,.05,H,.13)
# ---------------------------------------------------------------- 4. the ballast: the ship's water in a dark tank under the floor, glass beneath it, and the war below is the only light
def r_war():
    a,l,H=4.6,7.4,3.0;doorwall(a,H,'t_night');[sheet(Tr(s*a,0 if s>0 else l,0)@Rz(90*s),0,l,0,H,0,'t_night') for s in(-1,1)];sheet(Tr(0,l,0)@Rz(180),-a,a,0,H,0,'t_night')
    B_(I4,-a,a,-.1,l,H,H+.05,'blackw',bev=0)
    for y in np.linspace(.3,l-.2,6):B_(I4,-a,a,y-.07,y+.07,H-.12,H,'blackw',bev=0)
    x0,x1,y0,y1=-3.5,3.5,1.75,6.55;sh=rectp(x0,x1,y0,y1);k=len(OBJ);v=[(-a,0),(a,0),(a,l),(-a,l)]
    for p in(((-a,0),(a,0),(a,y0),(-a,y0)),((-a,y1),(a,y1),(a,l),(-a,l)),((-a,y0),(x0,y0),(x0,y1),(-a,y1)),((x1,y0),(a,y0),(a,y1),(x1,y1))):tq([(*q,0) for q in p],'t_floor')
    def st():
        for k in range(4):z=-.34-.235*k;yb=y0+.30*(k+1);quad_([(-1.3,y0,z),(1.3,y0,z),(1.3,yb,z),(-1.3,yb,z)],'mblack2');quad_([(-1.3,yb,z),(1.3,yb,z),(1.3,yb,z-.235),(-1.3,yb,z-.235)],'mblack2');tube([(-1.3,yb,z),(1.3,yb,z)],.014,'brass2',5)
        [quad_([(s*1.3,y0,-.2),(s*1.3,y0+1.2,-1.28),(s*1.3,y0,-1.28)]+[(s*1.3,y0,-1.0)],'mblack2') for s in()]
    pool(sh,'t_night','poolc','mblack2',st,cw=.26,bm='pane')
    for x in np.linspace(x0,x1,8):B_(I4,x-.05,x+.05,y0,y1,-1.44,-1.28,'soot',bev=0)
    for y in np.linspace(y0,y1,5):B_(I4,x0,x1,y-.05,y+.05,-1.44,-1.28,'soot',bev=0)
    for s in(-1,1):grab([(s*1.15,1.42,.03),(s*1.15,1.42,.82),(s*1.15,1.7,.98),(s*1.15,2.6,.25),(s*1.15,2.7,-.85)])
    for x in(-2.5,-.8,.8,2.5):[glow((x,y,-.95),5,(.45,.85,.95),.25) for y in(2.9,5.3)]
    g=np.random.default_rng(5)
    for i in range(46):  # towns and lines on fire, far below
        c=((-3,1),(4,7),(1.5,3.2),(-6,8),(7,2))[i%5];x,y=c[0]+g.normal(0,1.1),c[1]+g.normal(0,.5);L_(Tr(x*2.2,y*2.2,-9),[(0,0),(g.uniform(.06,.34),.0),(0,.05)],'flame' if i%3==0 else 'ember',7)
    eye=(.0,1.0,1.66)
    for x,y in((-2.9,3.1),(-2.6,4.9),(-1.1,6.0),(.9,6.1),(2.7,5.2),(2.95,3.3)):oldman('bath',Tr(x,y,-.26)@Rz(math.degrees(math.atan2(y-1,x))+90),eye)
    oldman('bench',Tr(-4.15,2.5,0)@Rz(-90),eye);oldman('suit',Tr(-4.15,3.5,0)@Rz(-90),eye);mench(-4.55,-3.98,1.9,4.2,'blackw','mblack2')
    for i,(x,y) in enumerate([(-3.95,.5),(3.95,.5),(4.1,2.2),(4.1,3.9),(4.1,5.6),(4.0,7.0),(1.6,7.0),(-1.6,7.0),(-4.0,7.0),(-4.1,5.4)]):davy(x,y,.0,1.5,1.5);davy(x+.18,y-.10,0,0,1.1)
    bigmap(Tr(-2.3,.08,1.15)@Rz(180),1.7);clock_(Tr(2.0,.12,1.9),k=.5);knockdoor(I4,'italy:stand');plate(Tr(a-.04,2.6,1.85)@Rz(-90)@Rx(90),'THESE MEN\nARE DEAF',1.1,.45,.14);glow((3.9,2.6,2.4),2.2,AMB,.05);glow((-2.3,.8,2.3),1.6,AMB,.05);[glow((x,y,2.7),3.5,AMB,.05) for x,y in((-3.9,6.6),(3.9,6.6),(0,7.0))]
CAM3=dict(sho=(r_sho,((.25,.55,1.72),(-.05,4.6,1.22),100,1.5),((-1.15,4.9,1.72),(.75,.6,1.35),100,1.5),[('england_swim:lapel',-.55,3.75,0,(.6,3.6)),('austria_swim:welcome',.62,4.0,0,(-.5,3.5))]),
 cab=(r_cab,((-.15,.45,1.72),(.05,5.5,1.30),92,1.3),((.35,5.2,1.7),(-.3,.5,1.35),92,1.3),[('england_swim:lapel',-.25,4.0,0,(.5,3.6)),('austria_swim:welcome',.52,3.6,0,(-.3,4.1))]),
 tri=(r_tri,((.3,.35,1.66),(-.05,3.6,2.05),104,1.2),((-1.9,3.35,2.75),(.35,.2,1.35),100,1.2),[('england_swim:lapel',-1.25,1.55,.02,(.2,2.2)),('austria_swim:welcome',-.35,2.35,.02,(-1.3,1.5))]),
 war=(r_war,((.5,.4,1.74),(-.1,4.9,-.25),100,1.35),((-2.9,6.9,1.75),(.9,2.0,.1),100,1.35),[('england_swim:lapel',-.75,3.7,-1.28,(.6,3.6)),('austria_swim:welcome',.55,4.1,-1.28,(-.6,3.6))]))
for nm,(fn,c0_,c1_,pl) in CAM3.items():
    if WANT(nm,nm+'2'):
        with place('%s %s2'%(nm,nm),Tr(0,-4.2,2.2)@Rz(90)) as P_:
            k_=set(bpy.data.objects);fn();[who(*q) for q in pl];P_.cam(nm,*c0_);P_.cam(nm+'2',*c1_)
