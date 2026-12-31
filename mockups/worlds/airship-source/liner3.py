# The liner airship, third version: the airship first, then the rooms that fit in it. Concept pictures only.
# Every part has a job a real airship had for it: control car in front, one closed cabin tucked into the belly, keel walkway inside the hull, engine cars on struts, landing bags, mooring cone, cloud car on a winch.
#   VIEW=side,low SPP=8 SIZE=960 python3 liner3.py view -> /tmp/bld/out/v3_<view>.png      It borrows its helpers and rooms from liner.py.
import os,sys
os.environ.setdefault('PRE','v3');HERE=os.path.dirname(os.path.abspath(__file__));_L=open(os.path.join(HERE,'liner.py')).read()
_X=open(os.path.join(HERE,'liner_extra.py')).read()
def cut3(a,b):t=_L if a in _L else _X;i=t.index(a);return t[i:t.index(b,i)]
def go(t,n):exec(compile(t,n,'exec'),globals())
__file__=os.path.join(HERE,'liner.py')
A=_L[:_L.index("hall();gallery();vault();moved(prow,LOOK)")];A=A.replace("DIN,GAR,LOB=-16.2,-30.2,-29.0","DIN,GAR,LOB=-16.2,-18.4,-29.0")
go(A,'liner-a')
G=3.3
# ---------------------------------------------------------------- the hull: plain doped cloth, no stripe, a small mooring cone
_up=len(OBJ)
H=cut3("prof=[(0,-.5)","# ---- the cloth that joins");HZC,HR,HL,HY=17.2,15.4,206.,-44.
i=H.index("for s in(-1,1):  # the liner's line");j=H.index("NOSECAP=len(OBJ)");k=H.index("for i in range(4):  # fins")
H=H.replace("BANDS=len(OBJ)\n","");i=H.index("for s in(-1,1):  # the liner's line");k=H.index("for i in range(4):  # fins");H=H[:i]+H[k:]
H=H.replace("JOINI=len(OBJ)\n","")
# the owner likes the form of the game's own airship: its profile and its fins, enlarged; plain cotton cloth like LZ 1 of 1900, no metal cap, nothing green
_S=open(os.path.join(HERE,'ship.py')).read();_hp=[l for l in _S.splitlines() if l.startswith('hp=')][0].split(';')[0].split('#')[0]
i=H.index("hs=spl(");H=_hp.replace('hp=','prof=',1)+"\n"+H[i:]
i=H.index("for i in range(4):  # fins");H=H[:i]
cloth('hullc',(.80,.735,.60),(1,.8,.5),.2);cloth('hullr',(.70,.63,.49),(1,.8,.5),.2)
go(H,'hull')
for i in range(4):
    M=Tr(0,HY-80,HZC)@Ry(90*i)@Tr(0,0,HR*.34);q=13.0
    for nm,Pf,mt in(('fin',[(.9,0),(-.42,0),(-.42,1.13),(-.2,1.15)],'hullc'),('rud',[(-.46,0),(-.7,0),(-1.0,.55),(-.85,1.1),(-.46,1.125)],'hullr')):
        k=len(Pf);V=[(x,a*q,b*q) for x in(-.22,.22) for a,b in Pf];put(reg(new(nm,V,[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]),mt,smooth=False),M)
L_(Tr(0,HY+HL/2,HZC)@Rx(-90),[(.62,-.25),(.60,.05),(.45,.10),(.30,.10),(.28,.35),(0,.35)],'smoked',24)   # a wooden bow piece with the ring for the mooring rope
tube([(.28*cos(t),HY+HL/2+.55,HZC+.28*sin(t)) for t in np.linspace(0,2*pi,17)],.05,'smoked',5)
HULLO=OBJ[_up:]
# ---------------------------------------------------------------- the cabin: one closed outline, bow to stern
SB,FB=-39.3,19.6
def hw(y):  # half its breadth
    if y>7:return 7.45*max(0,1-((y-7)/(FB-7))**2.3)**.62
    if y<-26:return 7.45*max(0,1-((-26-y)/(-26-SB))**2.5)**.55
    return 7.45
def head(y):return 3.60-.95*max(0,min(1,(y-6)/(FB-6)))**1.3-.45*max(0,min(1,(-28-y)/11.))   # top of the windows
LN=.62
YC=sorted({round(v,3) for v in [*np.linspace(-26,7,25),*[7+(FB-7)*sin(t) for t in np.linspace(0,pi/2,13)],*[-26+(SB+26)*sin(t) for t in np.linspace(0,pi/2,12)]]})
R3=[(hw(y),y) for y in YC];OUT3=R3+[(-x,y) for x,y in R3[::-1][1:-1]]      # all the way round, outside on the right hand
n3=len(OUT3);N3=[]
for i in range(n3):a,b=Vector(OUT3[i-1]),Vector(OUT3[(i+1)%n3]);d=(b-a).normalized();N3.append(Vector((d.y,-d.x)))
def ring3(rows,m,close=True,smooth=True):  # rows: function(point, normal) -> list of points
    V=[];k=0
    for p,n in zip(OUT3,N3):q=rows(Vector(p),n);k=len(q);V+=q
    return reg(new('cabin',V,[(i*k+j,((i+1)%n3)*k+j,((i+1)%n3)*k+j+1,i*k+j+1) for i in range(n3) for j in range(k-1)]),m,smooth=smooth)
deep=lambda y:1-.45*max(0,(y-8)/(FB-8))**2-.55*max(0,(-28-y)/(-28-SB))**2
def belly(p,n):d=deep(p.y);return [Vector((*(p+n*.06),.45)),Vector((*(p+n*.06),0.)),Vector((*(p+n*.0),-.35*d)),Vector((p.x*.90,p.y*.985-.1,-.80*d)),Vector((p.x*.68,p.y*.95-.3,-1.13*d)),Vector((p.x*.36,p.y*.90-.6,-1.30*d)),Vector((0,p.y*.86-.9,-1.36*d))]
def cove(p,n):
    z=head(p.y);a=p+n*(LN+.10);q=[]
    e=p+n*(LN+1.55);ze=HZC-sqrt_(max(1,hr(e.y)**2-e.x**2))+.12
    for t in np.linspace(0,1,6):q.append(Vector((*(a.lerp(e,t**1.35)),z+.02+(ze-z)*t**.8)))
    return q
ring3(belly,'hullc');COVE=ring3(cove,'hullc')
for f,r,m in((lambda p,n:Vector((*(p+n*.09),.45)),.05,'smoked'),(lambda p,n:Vector((*(p+n*.09),-.02)),.035,'smoked'),(lambda p,n:Vector((*(p+n*(LN+.10)),head(p.y))),.05,'alu')):q=[f(Vector(p),n) for p,n in zip(OUT3,N3)];tube(q+q[:1],r,m,6)
BLIND=lambda p:-16.1<p[1]<-9.9 or -30.6<p[1]<-27.6 or p[1]<-36.6   # vault, pantry and lobby: cloth with small round windows instead of big glass
at3=lambda i,t:Vector((*(Vector(OUT3[i%n3])+N3[i%n3]*(.06+LN*t)),.45+(head(OUT3[i%n3][1])-.45)*t))
for i in range(n3):
    a,b=OUT3[i],OUT3[(i+1)%n3];mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
    if BLIND(mid):
        reg(new('blind',[at3(i,0),at3(i+1,0),at3(i+1,1),at3(i,1)],[(0,1,2,3)]),'hullc',smooth=False);c_=(at3(i,.55)+at3(i+1,.55))/2;n=N3[i];q=n.to_3d().normalized()
        M_=Matrix.Translation(c_)@q.to_track_quat('Z','Y').to_matrix().to_4x4();L_(M_,[(.27,.0),(.27,.05),(.20,.06),(.20,.01),(0,.01)],'brass',20);L_(M_,[(.20,.02),(0,.02)],'win2',16)
    else:
        for t in(.42,.76):tube([at3(i,t),at3(i+1,t)],.02,'alu',5)
        if i%3==1:q=at3(i,1)-at3(i,0);girder(at3(i,0),at3(i,1),-N3[i].to_3d()*.16,.12,r=.015)
    tube([at3(i,0),at3(i,1)],.022,'alu',5)
for i in range(0,n3,2):  # frames under the cloth
    p,n=Vector(OUT3[i]),N3[i];tube([q+Vector((0,0,-.008)) for q in belly(p,n)[1:]],.016,'alu',4);tube([q+n.to_3d()*.015 for q in cove(p,n)],.018,'alu',4)
# the hull is open where the cabin goes up into it
cu=new('cutter',[(x,y,z) for z in(-3.,6.9) for x,y in [tuple(Vector(p)+n*(LN+.9)) for p,n in zip(OUT3,N3)]],[tuple(range(n3))[::-1],tuple(range(n3,2*n3))]+[(i,(i+1)%n3,n3+(i+1)%n3,n3+i) for i in range(n3)]);C.objects.link(cu) if cu.name not in C.objects else None
for o in [o for o in HULLO if o.name.split('.')[0] in('env','envn')]:
    md=o.modifiers.new('b','BOOLEAN');md.object=cu;md.operation='DIFFERENCE';md.solver='EXACT'
for o in [o for o in HULLO if o.name.split('.')[0] not in('env','envn','fin','rud')]:  # nor do its rods run through the rooms
    bm=bmesh.new();bm.from_mesh(o.data);Mw=o.matrix_world;dead=[]
    for v in bm.verts:
        p=Mw@v.co
        if p.z<6.9 and SB-1<p.y<FB+1 and abs(p.x)<hw(p.y)+LN+.95:dead.append(v)
    if dead:bmesh.ops.delete(bm,geom=dead,context='VERTS');bm.to_mesh(o.data)
    bm.free()
cu.hide_render=True;cu.hide_viewport=False;cu.display_type='WIRE'
# ---- landing bags under the cabin, as on a real ship; ballast pipes; the mooring line
for y in(13.2,-31.5):L_(Tr(0,y,-1.36*deep(y)-.30)@Matrix.Diagonal((1,1.55,.62,1)),[(sin(t)*1.0,-cos(t)*1.0) for t in np.linspace(0,pi,11)],'leather',22)
for x in(-1.2,1.2):tube([(x,-24,-1.1),(x,-24,-1.75)],.10,'alu',8)
# ---------------------------------------------------------------- the rooms
def floor3(y0,y1,m,z=0,ins=.0):q=[(x-ins,y) for x,y in [(hw(y0),y0)]+[p for p in R3 if y0<p[1]<y1]+[(hw(y1),y1)]];slab(q+[(-x,y) for x,y in q[::-1]],z-.12,z,m,0)
def lining(y0,y1,m='ash',top=5.35,sail=True):  # boards under the windows, canvas above them
    for s in(-1,1):
        q=[(hw(y),y) for y in [y0]+[v for v in YC if y0<v<y1]+[y1]];q=q if s>0 else [(-x,y) for x,y in q[::-1]];band(q,normals(q),[(-.02,.45),(-.02,0)],m)
        if sail:V=[];[V.extend(((p[0]+n.x*(LN+.05),p[1]+n.y*(LN+.05),head(p[1])),(p[0]+n.x*(LN+.05),p[1]+n.y*(LN+.05),max(head(p[1])+.05,top)))) for p,n in zip(q,normals(q))];reg(new('band',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(q)-1)]),'sail',smooth=False)
def wall3(y,z1,hole=True,m='sail',glass=False):  # a cross wall: canvas on thin posts, boards below
    b=hw(y);out=[(-b,0),(b,0),(b+LN,z1),(-b-LN,z1)]
    if glass:
        for s in(-1,1):
            B_(I4,min(s*.8,s*b),max(s*.8,s*b),y-.03,y+.03,0,1.0,'ash',bev=0)
            for x in np.linspace(.8,b,6):tube([(s*x,y,1.0 if x>.9 else 0),(s*x,y,z1)],.025,'alu',5)
            for z in(1.0,2.2,z1-.02):tube([(s*.8,y,z),(s*(b+.0),y,z)],.028,'smoked' if z==1. else 'alu',5)
        tube([(-.8,y,2.2),(.8,y,2.2)],.03,'alu',5);return
    board_wall(y,out,side=1)
def ceil3(y0,y1,zc,ze,n):
    ys=list(np.linspace(y0,y1,n));h=lambda y:hw(y)+LN+.05;ceiling(ys,h,zc,ze,.09);crossgirders(ys[1:-1] if n>2 else [],h,zc,ze,.32)
def hall():
    floor3(-10.1,9.5,'enc');lining(-10,9.5)
    slab(ring_o(3.5),0,.012,'velvet',0);slab(ring_o(3.3),0,.016,'creamc' if 'creamc' in MATS else 'canvas',0);slab(ring_o(3.2),0,.02,'velvet',0)
    ceil3(-9.95,9.5,6.25,5.35,8);wall3(9.5,2.95,glass=True);B_(I4,-hw(9.5)-.48,hw(9.5)+.48,9.47,9.53,2.95,6.2,'sail',bev=0);B_(I4,-hw(9.5)-LN-.06,hw(9.5)+LN+.06,9.46,9.54,head(9.5)-.04,6.2,'sail',bev=0)
    k=len(OBJ);dinner('smoked','iron',seat='',wood='ebony')
    for o in OBJ[k:]:
        if o.data.materials and o.data.materials[0].name in('china','wine','steel'):o.hide_render=True;NOSET.append(o)
    for x,y in((-2.0,-.8),(2.0,-.8),(0,2.2)):globe(x,y,3.3,.15,top=6.0);light((x,y,3.1),30,(1,.80,.52),.3)
    for x,y,h in((-6.3,6.4,1.9),(6.3,6.4,2.1),(6.6,-1.6,1.7),(-6.6,-3.4,1.6)):palm(x,y,h,13,1.1,int(x+9),.3);tub_(x,y,.34,.48);leafy(x,y,.45,7,.5,.09,.2,int(h*10),'leaf2')
def wing(sg,n=7):
    floor3(-27.7,-16.2,'teak');lining(-27.7,-16.2,top=4.2);ceil3(-16.2,-27.7,4.75,4.2,7);wall3(-27.7,4.2);return I4
def bridge3():
    floor3(9.5,19.2,'deckp');lining(9.6,19.3,sail=False);ys=list(np.linspace(9.6,19.4,6))
    q=[Vector(p)+n*(LN+.06) for p,n in zip(R3,N3) if p[1]>8.5];V=[];[V.extend(((-e.x,e.y,head(e.y)+.03),(0,e.y,head(e.y)+.12),(e.x,e.y,head(e.y)+.03))) for e in q]   # canvas, right out to the window heads
    reg(new('sail',V,[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(len(q)-1) for j in(0,1)]),'sail',smooth=False)
    [girder((-hw(y)-.45,y,head(y)-.2),(hw(y)+.45,y,head(y)-.2),(0,0,.2),.2) for y in ys[1:-1]]
    wheel(Tr(0,17.6,1.12),.52);tube([(0,17.67,1.12),(0,17.95,.95),(0,17.95,0)],.05,'brass',8);L_(Tr(0,18.35,0),[(.16,0),(.11,.1),(.10,.8),(.17,.92),(.17,1.0),(.14,1.10),(0,1.18)],'brass',22)
    wheel(Tr(-3.3,14.6,1.10)@Rz(90),.46);tube([(-3.38,14.6,1.1),(-3.7,14.6,1.0),(-3.7,14.6,0)],.045,'brass',8)
    for x in(1.3,-1.3):L_(Tr(x,17.2,0),[(.20,0),(.09,.06),(.07,.82)],'brass',18);L_(Tr(x-.08,17.2,1.05)@Ry(90),[(.21,0),(.21,.16),(0,.16)],'brass',24)
    B_(I4,2.3,4.3,11.4,13.6,.86,.92,'smoked',bev=.01);[B_(I4,x-.03,x+.03,y-.03,y+.03,0,.86,'smoked',bev=0) for x in(2.4,4.2) for y in(11.5,13.5)];board([(2.4,11.5,.925),(4.2,11.5,.925),(4.2,13.5,.925),(2.4,13.5,.925)])
    light((0,14,2.5),18,(1,.88,.7),.3)
go(cut3('def wheel(M,r','# ---------------- the bridge: a glazed'),'bits')
def bath():
    y0=-30.4;floor3(SB+.6,y0,'deckp');lining(SB+.3,y0,'zellp',4.0,False);ceil3(y0,SB+.4,3.75,3.2,6);wall3(y0,3.4)
    M=WM(-24,0);T=M@Tr(-.2,.1,0);L_(T,fillet([(1.72,.0),(1.78,.35),(1.80,.72),(1.62,.76),(1.58,.70),(1.56,.02)],.05),'copper',48);L_(T,[(1.60,.56),(0,.56)],'pooll',44)
    put(arc(3.18,3.80,rad(105),rad(285),.42,.465,'ash',.01,n=30,seg=1),M@Rz(-60));e=WP(-20,0,1.7)
    for k,x,y,z,a in(('bench',-.6,-3.25,0,5),('bench',-3.3,-.75,0,-70),('bench',-2.9,1.7,0,-115),('bath',-.9,.55,.40,-110),('bath',.35,.95,.40,-190)):man(k,M@Tr(x,y,z)@Rz(a),e)
    light(tuple(M@Vector((0,0,2.7))),90,(1,.82,.58),.6);sign(Tr(2.6,y0-.08,2.0)@Rx(90)@Matrix.Scale(1.25,4))
hall();gallery();vault();FR[0]='din';dining();FR[0]='gar';bath();bridge3()
for o in OBJ:  # no open fire under hydrogen
    if o.data and getattr(o.data,'materials',None) and o.data.materials and o.data.materials[0].name in('coal',):o.hide_render=True
tub_(0,0,.01,.01) if 0 else None;c=WM(0,0)
FR[0]='din';p=WP(13.6,-1.0);palm(p.x,p.y,1.5,13,1.0,3,.55)
# corridor past the vault, pantry on the other side, gallery floor above
floor3(-16.2,-10.0,'deckp',-.005);B_(I4,-7.3,-6.78,-15.9,-10.4,-.02,G-.12,'cream3',bev=0);B_(I4,-7.3,-.78,-15.9,-15.4,-.02,G-.12,'cream3',bev=0);B_(I4,1.55,7.3,-15.9,-10.4,-.02,G-.12,'cream3',bev=0);B_(I4,-7.6,7.6,-16.15,-10.15,G-.14,G,'deckp',bev=0);floor3(-30.5,-27.6,'deckp',-.004)
B_(I4,-.78,1.55,-16.0,-10.2,.0,.012,'velvet',bev=0);lamp((.4,-13,2.55),36,G-.2);lamp((0,-29,2.5),40,3.6);light((0,2,5.4),40,(1,.86,.66),1.)
# ---------------------------------------------------------------- the keel: the cabin runs on into it, back to the fins, and everything that used to hang off the ship is inside
_a0=open(os.path.join(HERE,'../hotel-source/airships.py')).read();exec(_a0[_a0.index('def prop('):_a0.index('def deck(')])
HB=lambda y:HZC-hr(y)
ip=lambda y,*k:float(np.interp(-y,[-a for a,b in k],[b for a,b in k]))
kd=lambda y:ip(y,(-34,2.5),(-40,2.45),(-50,2.35),(-62,2.2),(-85,2.0),(-105,1.7),(-122,.8),(-131,.05))   # how far it stands out below the hull
kw=lambda y:ip(y,(-34,4.7),(-40,3.9),(-47,3.1),(-56,2.6),(-70,2.3),(-100,1.8),(-122,.9),(-131,.15))
if os.environ.get('VISIT')=='1':kw=lambda y:ip(y,(-34,4.7),(-40,4.45),(-56,4.0),(-64,2.8),(-70,2.3),(-100,1.8),(-122,.9),(-131,.15))   # the cabin stays broad past the berth: room for a second hatch
kz=lambda y:HB(y)-kd(y)
def ks(y,f,s=1):  # a point on its skin: f 0 at the hull, 1 at the bottom
    w=kw(y);x=float(np.interp(f,[0,.35,.72,.92,1],[w+1.5,w+.62,w+.05,w*.66,0]));xt=w+1.5;zt=HZC-sqrt_(hr(y)**2-xt*xt)+.1;return Vector((s*x,y,zt+(kz(y)-zt)*float(np.interp(f,[0,.35,.72,.92,1],[0,.40,.80,.96,1]))))
KF=[0,.12,.24,.35,.48,.60,.72,.82,.92,.97,1];KY=list(np.linspace(-34,-130.5,60));V=[];m_=2*len(KF)-1+2
for y in KY:q=[ks(y,f,1) for f in KF]+[ks(y,f,-1) for f in KF[-2::-1]];V+=q+[Vector((q[-1].x*.9,y,q[-1].z+.8)),Vector((q[0].x*.9,y,q[0].z+.8))]
KEEL=reg(new('keelc',V,[(i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j) for i in range(len(KY)-1) for j in range(m_)]+[tuple(range(m_)),tuple(range((len(KY)-1)*m_,len(KY)*m_))[::-1]]),'hullc')
bm=bmesh.new();bm.from_mesh(KEEL.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(KEEL.data);bm.free()
for y in np.arange(-41,-128,-4.6):
    if not (-56.5<y<-44.5 if os.environ.get('CAR') else -53.6<y<-46.6):tube([ks(y,f)*1 for f in KF]+[ks(y,f,-1) for f in KF[-2::-1]],.03,'cream3',4)
for sg in(-1,1):
    for f in(.35,.72):tube([ks(y,f,sg) for y in KY[2:]],.035,'cream3',4)
def onkeel(y,f,sg):
    p=ks(y,f,sg);n=(ks(y-.3,f,sg)-ks(y+.3,f,sg)).cross(ks(y,f+.05,sg)-ks(y,f-.05,sg)).normalized();n=n if n.x*sg>0 else -n;return Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4()
def port(y,sg,f=.52,R=.30):M=onkeel(y,f,sg);L_(M,[(R*1.28,-.03),(R*1.28,.05),(R,.06),(R,.01),(0,.01)],'brass',20);L_(M,[(R*.98,.02),(0,.02)],'win2',16)
for sg in(-1,1):
    for y in(-42.6,-44.6,-56.0,-58.0,-72.6,-74.4,-76.2,-82,-100,-106):port(y,sg)
    for y0 in(-65.0,-92.0):                      # an engine room: slats for the cooling air, an exhaust, a shaft out to the propeller
        for k in range(9):M=onkeel(y0+1.8-.45*k,.52,sg);B_(M,-.42,.42,-.10,.10,.0,.07,'smoked',bev=0) if 0 else B_(M,-.10,.10,-.50,.50,.0,.08,'smoked',bev=0)
        e=onkeel(y0-2.9,.60,sg);tube([e@Vector((0,0,-.1)),e@Vector((0,0,.5)),e@Vector((0,0,.75))+Vector((0,-.9,0))],.10,'smoked',8)
        a=.98;h=hp_(sg*a,y0,3.9);o=ks(y0,.40,sg);tube([o,h],.10,'steel' if 'steel' in MATS else 'alu',8);L_(Tr(*o)@(h-o).to_track_quat('Z','Y').to_matrix().to_4x4(),[(.34,-.1),(.30,.12),(.12,.2)],'smoked',14)
        for da,dy in((-.23,1.7),(.23,1.7),(-.23,-1.4),(.23,-1.4)):tube([hp_(sg*(a+da),y0+dy,-.1),h],.07,'cream3',6)
        L_(Tr(*h)@Rx(90),spl([(0,-1.25),(.24,-1.1),(.40,-.5),(.42,.3),(.30,1.0),(.16,1.25)],4),'cream_',20);prop(Tr(h.x,h.y-1.35,h.z)@Rx(90),3.3,'smoked')
L_(Tr(0,-80,kz(-80)-.12)@Matrix.Diagonal((1,1.55,.62,1)),[(sin(t)*.8,-cos(t)*.8) for t in np.linspace(0,pi,11)],'leather',22)
# ---------------------------------------------------------------- the cloud car: its berth in the keel, and the car let down on its winch, or stowed with STOW=1
CY=-50.;STOW=bool(os.environ.get('STOW'));CC=Vector((0,CY,kz(CY)+.5 if STOW else -11.5))
CAR=os.environ.get('CAR')   # the larger sidecar of liner_sidecar.py: a wider berth
def stad(g):return [((g+(.50 if CAR else 0))*cos(t),CY+((3.0 if CAR else 1.9) if sin(t)>=0 else (-3.7 if CAR else -2.6))+(g+(.50 if CAR else 0))*sin(t)) for t in np.linspace(0,2*pi,33)[:-1]]
q=stad(1.28);cb=new('cutter',[(x,y,z) for z in(-4.,HB(CY)+.2) for x,y in q],[tuple(range(32))[::-1],tuple(range(32,64))]+[(i,(i+1)%32,32+(i+1)%32,32+i) for i in range(32)]);C.objects.link(cb) if cb.name not in C.objects else None
bm=bmesh.new();bm.from_mesh(cb.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cb.data);bm.free()
md=KEEL.modifiers.new('b','BOOLEAN');md.object=cb;md.operation='DIFFERENCE';md.solver='EXACT';cb.hide_render=True;cb.display_type='WIRE'
VX,VY=2.62,CY-1.2   # the visitor's hatch
if os.environ.get('VISIT')=='1':
    cv=new('cutter2',[(VX+.72*cos(t),VY+.72*sin(t),z) for z in(-9.,HB(CY)+.2) for t in np.linspace(0,2*pi,25)[:-1]],[tuple(range(24))[::-1],tuple(range(24,48))]+[(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)]);bm=bmesh.new();bm.from_mesh(cv.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cv.data);bm.free()
    m2_=KEEL.modifiers.new('b2','BOOLEAN');m2_.object=cv;m2_.operation='DIFFERENCE';m2_.solver='EXACT';cv.hide_render=True
def low_(x,y):  # the skin of the keel straight below (x,y)
    F=[(abs(ks(y,f).x),ks(y,f).z) for f in np.linspace(1,.6,21)];return float(np.interp(abs(x),[a for a,b in F],[b for a,b in F]))
qq=[Vector((x,y,low_(x,y))) for x,y in stad(1.27)];tube(qq+qq[:1],.07,'smoked',6);V=[];[V.extend((p,Vector((p.x,p.y,HB(CY)+.15)))) for p in qq];reg(new('well',V,[(2*i,2*((i+1)%32),2*((i+1)%32)+1,2*i+1) for i in range(32)]),'ash',smooth=False)
go(cut3("def cloudcar():","mat('steel2'").replace("boardw('cloud',","(lambda *a:None)(").replace("'hullg'","'hullr'"),'cloud');CAR or moved(cloudcar,CC)
for x in(-.5,.5):tube([(x,CY-.15,HB(CY)-.12),(x,CY+.5,HB(CY)-.12)],.05,'steel',6)
L_(Tr(-.5,CY+.15,HB(CY)-.12)@Ry(90),[(.24,0),(.24,.06),(.14,.06),(.14,.94),(.24,.94),(.24,1.)],'ash',18)   # the winch drum
STOW or CAR or tube([CC+Vector((0,-.15,2.9)),(0,CY+.02,HB(CY)-.2)],.03,'steel',5)
if os.environ.get('VISIT')=='1':
    q2=[Vector((VX+.71*cos(t),VY+.71*sin(t),0)) for t in np.linspace(0,2*pi,25)[:-1]];q2=[Vector((p.x,p.y,low_(p.x,p.y))) for p in q2];tube(q2+q2[:1],.05,'smoked',6);V=[];[V.extend((p,Vector((p.x,p.y,HB(CY)+.15)))) for p in q2];reg(new('well',V,[(2*i,2*((i+1)%24),2*((i+1)%24)+1,2*i+1) for i in range(24)]),'ash',smooth=False)
UPPER=[];XV={};BANDO=[];BULL=[];ENVN=None
# ---------------------------------------------------------------- the seven
W3=cut3("# ---------------------------------------------------------------- the seven, in person","# ---------------------------------------------------------------- land, sky and sun")
W3=W3[:W3.index("who('england:point'")]+'''
who('england:point',-2.45,.9,0,(0,.2));who('germany:folded',2.55,1.2,0,(0,-.3));who('turkey:lapel',2.5,-1.2,0,(-.6,.4));who('russia:lapel',.55,2.35,0,(0,-1));who('italy:welcome',-1.1,2.4,0,(.6,-1))
who('russia:lean',-.05,16.95,0,(0,30));who('england:stand',-2.7,14.6,0,(-6,14.6));who('austria:relax',1.7,12.4,0,(3.2,12.5))
FR[0]='din'
for i,n,dy in((1,'france:sitTalk',-3),(2,'austria:sit',4),(4,'turkey:sitBack',1)):q=WP(10.0+1.2*i,4.78);who(n,q.x,q.y,0,(30,q.y+dy),seat=.47)
STOW or CAR or who('france:sitTalk',CC.x,CC.y+1.0,CC.z-.46,tuple(CC)[:2],seat=.47);STOW or CAR or 'ride' in VIEWS or who('italy:sitBack',CC.x,CC.y-.98,CC.z-.46,tuple(CC)[:2],seat=.47)
print('ROOMS BUILT',len(OBJ),flush=True)
'''
go(W3,'cast')
def showextra(v):pass
D3=_L[_L.index("# ---------------------------------------------------------------- land, sky and sun"):]
i=D3.index("CAMS=dict(");j=D3.index("if os.environ.get('BUILD')")
D3=D3[:i]+"CAMS=dict(side=((-190,-44,13),(0,-44,13),66,0),keel=((-46,-112,-9),(0,-60,4),62,0),dock=((-17,-35.5,-8.5),(0,-50.5,-5.9),60,0),tail=((-60,-190,2),(0,-60,10),60,0),low=((-98,112,-26),(0,-26,13),62,0),front=((0,190,6),(0,0,13),26,0),three=((-92,100,10),(0,-22,12),70,0),close=((-34,34,-2),(0,-9,3.4),62,0),under=((-26,-58,-8),(0,-14,3),72,0),hall=((-1.75,-4.7,1.95),(.55,4,2.0),92,.05),over=((3.0,-22.6,1.95),(8.6,-19.3,.62),92,.15),bridge=((.4,10.6,1.9),(-.2,17,1.3),94,.3))\n"+D3[j:]
if 'oside' in VIEWS:  # the whole ship from the port side on a plain ground, for the labels
    D3=D3[:D3.index("for v in VIEWS:")]+'''
for o in bpy.data.objects:
    if o.name.split('.')[0] in('land','land2','beyond','col','Sphere'):o.hide_render=True
S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';c.type='ORTHO';c.ortho_scale=226;S.render.resolution_x,S.render.resolution_y=X,round(X*620/1900);co.location=(-150,-44,12.2);co.rotation_euler=(rad(90),0,rad(-90));S.render.filepath='/tmp/bld/out/v3_oside.png';bpy.ops.render.render(write_still=True)
c.ortho_scale=128;co.location=(-150,-44,4.2);S.render.filepath='/tmp/bld/out/v3_ocab.png';bpy.ops.render.render(write_still=True)'''
go(D3,'land')
