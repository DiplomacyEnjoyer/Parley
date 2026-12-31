# The larger sidecar of the third liner airship, for four to six people, in three versions; its berth in the keel with a door that locks; and the ride down. Concept pictures only.
#   CAR=table|seats|ends ROOM=saloon MOOD=day PRE=car_table HOOK="exec(open('liner_mood.py').read())" VIEW=cin,cabove,cout,berth,d1,d2,d3,d4 python liner3.py view
# Runs at the end of liner_mood.py. The car is built round its own origin (middle of its floor) and shifted for every view.
VISIT=os.environ.get('VISIT')=='1';LIFT=os.environ.get('VISIT')=='lift'   # a visitor comes down: in a little car of his own (1) or by a lift into this one
recolor('ash',(.20,.085,.032),.4);HALF=4.55;BR,DP,ZC=1.66,1.02,.45;ZG=1.10
if 'livemap' not in MATS:picture('livemap','/tmp/bld/livemap.png',.6,.34)
_c0=len(OBJ);pr=lambda t:max(0,1-abs(t)**(2.7 if t>0 else 2.2))**(.60 if t>0 else .80)      # fuller at the bow, finer at the tail
OY=2.75
from math import acos,asin
xg=lambda y:BR*pr(y/HALF)*sqrt_(max(0,1-((ZG-ZC)/(DP*max(pr(y/HALF),.1)))**2)) if pr(y/HALF)*DP>ZG-ZC else 0
def shell(ys,open_):  # a run of the hull; where it is open it ends exactly on the rail
    V=[];F=[];n=49
    for y in ys:
        R_=max(pr(y/HALF),.012);am=pi-acos(min(1,(ZG-ZC)/(DP*R_))) if open_ else pi
        for a in np.linspace(-am,am,n):V.append((BR*R_*sin(a),y,ZC-DP*R_*cos(a)))
    for i in range(len(ys)-1):
        for j in range(n-1):F.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
    reg(new('ccar',V,F),'hullc')

shell(-HALF*np.sin(np.linspace(pi/2,asin(OY/HALF),14)),0);shell(np.linspace(-OY,OY,30),1);shell(HALF*np.sin(np.linspace(asin(OY/HALF),pi/2,14)),0)
def sect(y,z0,g=.0):  # the hull's own cross-section at y, from height z0 on one side over the crown to the other
    R_=pr(y/HALF);a0=acos(max(-1,min(1,(ZC-z0)/(DP*R_))));return [Vector(((BR*R_-g)*sin(a),y,ZC-(DP*R_-g)*cos(a))) for a in np.linspace(a0,2*pi-a0,31)]
for a in(.62,1.05,1.5,1.95):
    for s in(-1,1):tube([(s*BR*max(pr(y/HALF),.012)*sin(a)*1.003,y,ZC-DP*max(pr(y/HALF),.012)*cos(a)*1.003) for y in HALF*np.sin(np.linspace(-pi/2,pi/2,60)) if ZC-DP*pr(y/HALF)*cos(a)<ZG-.05],.012,'cream3',4)
Y9=np.linspace(-OY,OY,25);rim=[Vector((xg(y)-.02,y,ZG)) for y in Y9];G9=rim+sect(OY,ZG)+[Vector((-p.x,p.y,ZG)) for p in rim[::-1]]+sect(-OY,ZG)[::-1];tube(G9+G9[:1],.075,'leath',10);tube([p-Vector((0,0,.10)) for p in G9]+[G9[0]-Vector((0,0,.10))],.018,'brass2',6)
xi=lambda y,z:BR*pr(y/HALF)*sqrt_(max(0,1-((z-ZC)/(DP*max(pr(y/HALF),.05)))**2))-.045
fl=[(xi(y,0.),y) for y in np.linspace(-OY,OY,23)];slab(fl+[(-x,y) for x,y in fl[::-1]],-.05,0,'teak' if 'teak' in MATS else 'ash',0)
# inside: boards to the rail, and bulkheads fore and aft
for s in(-1,1):
    Z9=np.linspace(0,ZG-.04,8);YY=np.linspace(-OY,OY,30);V=[(s*(xi(y,z)-.01),y,z) for y in YY for z in Z9];m9=len(Z9);reg(new('inner',V,[(i*m9+j,i*m9+j+1,(i+1)*m9+j+1,(i+1)*m9+j) for i in range(len(YY)-1) for j in range(m9-1)]),'mahog2')
for y in(-OY,OY):q9=sect(y,.0,.02);reg(new('blk',[tuple(p) for p in q9],[tuple(range(len(q9)))]),'mahog2',smooth=False)
# tail fins, a lamp, four wires to the ring
for a in(0,90,180,270):put(reg(new('ccf',[(0,.95,.20),(0,-.75,.10),(0,-.95,1.15),(0,-.25,1.15)],[(0,1,2,3)]),'hullr',smooth=False),Tr(0,-3.7,ZC)@Ry(a))
RZ=4.15;_r0=len(OBJ)
for x in(-1,1):
    for y in(-1,1):yw=y*(1.75 if CAR=='ends' else OY-.1);tube([(x*(xg(yw)-.01),yw,ZG),(0,0,RZ)],.014,'steel',5)
L_(Tr(0,0,RZ),[(0,-.12),(.09,0),(0,.12)],'brass2',14);L_(Tr(0,0,RZ-.55),[(0,-.12),(.10,-.08),(.11,.04),(.03,.12),(0,.12)],'dimglow',14);tube([(0,0,RZ-.45),(0,0,RZ)],.008,'steel',4)
RIG=set(OBJ[_r0:])
def flatmap(M,w,z=0):  # the live map lying in M's plane, its lower edge towards -y
    h_=w*.9131;o=new('bigmap',[tuple(M@Vector((x,y,z))) for x,y in((-w/2,-h_/2),(w/2,-h_/2),(w/2,h_/2),(-w/2,h_/2))],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',c_) for i,c_ in enumerate(((0,0),(1,0),(1,1),(0,1)))];o.data.materials.append(MATS['livemap']);OBJ.append(o);return h_
def pad(y0,y1):  # a leather roll along the side at hip height, to lean back on
    for s in(-1,1):Yp=np.linspace(y0,y1,12);tube([(s*(xi(y,.84)-.10),y,.84) for y in Yp],.095,'leath',10);[tube([(s*(xi(y,.84)-.02),y,.70),(s*(xi(y,.84)-.12),y,.80)],.016,'brass2',5) for y in(y0+.1,(y0+y1)/2,y1-.1)]
CW=[]
def crew(*a,**k_):CW.append(who(*a,**k_))
def handle(y=-2.2,x=.42):  # the winch telegraph: down, stop, up
    L_(Tr(x,y,0),[(.10,0),(.045,.05),(.04,.84)],'brass2',14);L_(Tr(x,y+.05,.95)@Rx(90),[(.15,0),(.15,.10),(0,.10)],'brass2',22);tube([(x,y+.02,.95),(x+.10,y+.02,1.17)],.014,'smoked',5)
if CAR=='table':  # everyone stands round a map at elbow height, and can lean back on the padded side
    w=1.36;h_=w*.9131;M=Tr(0,.1,0);zt=1.0
    slab([(w/2+.13,-h_/2-.13+.1),(w/2+.13,h_/2+.13+.1),(-w/2-.13,h_/2+.13+.1),(-w/2-.13,-h_/2-.13+.1)],zt-.06,zt,'mahog',.03);tube([(sx*(w/2+.02),.1+sy*(h_/2+.02),zt+.004) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))],.012,'brass2',5);flatmap(M,w,zt+.006);L_(Tr(0,.1,0),[(.34,0),(.32,.05),(.09,.12),(.08,.75),(.26,.93)],'mahog2',20);pad(-2.4 if not LIFT else -1.3,2.4);handle(*((-2.58,.36) if LIFT else ()))
    crew('england:lean',-1.12,.25,0,(0,.2));crew('turkey:lapel',1.16,.05,0,(0,.1));LIFT and 'side2' not in VIEWS or crew('france:welcome',-.42,1.42,0,(0,-1));crew('austria:table' if 0 else 'russia:lapel',.62,1.45,0,(0,-1))
    CIN=((.38,-2.0,1.70),(-.12,1.0,1.52),96)
if CAR=='ends':  # nothing in the middle: an upright map fore and aft, so everybody has one in view past the others
    pad(-1.9,1.9);h_=1
    for s in(1,-1):
        w=1.62 if s>0 else 1.36;M=Tr(0,2.62 if s>0 else -2.42,1.02)@Rz(0 if s>0 else 180)@Rx(-9);bigmap(M,w)
        for x in(-.6,.6):put(tube([(x,.05,-1.0),(x,.05,h_)],.022,'brass2',6),M)
    crew('england:stand',-1.0,.75,0,(1.2,.9));crew('turkey:lapel',1.05,.55,0,(-1,.3));crew('france:welcome',.98,-.45,0,(-1,.2));crew('germany:lapel',-1.0,-.35,0,(1,.0));handle(-1.75,.0)
    CIN=((.10,-1.55,1.70),(0,1.6,1.62),96)
if CAR=='seats':  # two rows of armchairs facing the bow, a map set into the back of the seat in front, and into the bow for the front row
    def seat(x,y,a=0):
        M=Tr(x,y,0)@Rz(a);B_(M,-.40,.40,-.36,.34,.10,.40,'mahog2',bev=.02);B_(M,-.36,.36,-.30,.36,.38,.52,'leath',bev=.05);B_(M,-.38,.38,-.46,-.30,.38,1.16,'leath',bev=.05);B_(M,-.41,.41,-.50,-.44,.10,1.18,'mahog',bev=.015);[B_(M,s*.44-.06,s*.44+.06,-.42,.30,.40,.68,'leath',bev=.04) for s in(-1,1)]
    for x in(-.62,.62):
        for y in(1.05,-.85):seat(x,y)
        M=Tr(x,.533,.80)@Rx(90);flatmap(M,.66,.012);put(tube([(sx*.34,sy*.312,.014) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))],.010,'brass2',5),M)
        M=Tr(x,2.40,.86)@Rx(62);B_(M,-.42,.42,-.36,.36,-.05,0,'mahog',bev=.01);flatmap(M,.74,.006);put(tube([(sx*.38,sy*.348,.008) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))],.010,'brass2',5),M)
    B_(I4,-1.1,1.1,2.42,2.9,0,.98,'mahog2',bev=.01)
    crew('italy:sitBack',-.62,1.08,0,(-.62,9),seat=.50);crew('austria:sit',.62,1.08,0,(.62,9),seat=.50);crew('turkey:sitBack',-.62,-.82,0,(-.3,9),seat=.50);handle(-2.2,0)
    CIN=((.62,-1.02,1.42),(.40,1.6,1.10),98)
CARO=OBJ[_c0:];LY=-1.93
if LIFT:  # a cane cage on two guide wires, through the same hatch, down into the after end of the car
    if 'wicker' not in MATS:mat('wicker',(.50,.31,.13),.7)
    recolor('wicker',(.46,.28,.12),.75)
    if 'alu' in MATS:recolor('alu',(.62,.61,.58),.34,.85)
    _v0=len(OBJ);q=.40;B_(I4,-q,q,-q,q,0,.035,'ash',bev=.005)
    for x in(-q,q):
        for y in(-q,q):tube([(x,y,0),(x,y,2.12)],.018,'alu',6)
    for z in(.04,1.02,2.12):tube([(-q,-q,z),(q,-q,z),(q,q,z),(-q,q,z),(-q,-q,z)],.017,'alu',6)
    for a in(0,90,180,270):
        for k in range(9):x=-q+2*q*(k+.5)/9;put(tube([(x,q,.04),(x,q,1.02)],.007,'wicker',4),Rz(a))
        for z in np.linspace(.14,.94,6):put(tube([(-q,q+.006,z),(q,q+.006,z)],.009,'wicker',4),Rz(a))
        put(tube([(-q,q,2.12),(-q*.5,q*.5,2.36),(0,0,2.46)],.014,'alu',5),Rz(a))
    L_(Tr(0,0,2.46),[(0,-.07),(.05,0),(0,.07)],'brass2',12);L_(Tr(.27,.27,1.86),[(.09,0),(.075,.02),(.05,.08),(.025,.11),(0,.11)],'brass2',18);tube([(.27,.27,1.97),(.27,.27,2.14)],.008,'brass2',5)
    tube([(-q-.02,q+.02,1.04),(q+.02,q+.02,1.04)],.03,'leath',8);who('italy:welcome',0,-.05,.04,(0,4));VISO=OBJ[_v0:];VB=[(o,o.matrix_world.copy()) for o in VISO]
if VISIT:  # the visitor's car: a wicker tub for one on a wire of its own, with a bell to ring; it stops beside the big car, and one steps across
    if 'wicker' not in MATS:mat('wicker',(.50,.31,.13),.7)
    recolor('wicker',(.46,.28,.12),.75);_v0=len(OBJ);L_(I4,[(0,0),(.40,0),(.44,.05),(.50,.55),(.54,1.02),(.50,1.02),(.46,.55),(.41,.07),(0,.07)],'wicker',28)
    for z,q in((.05,.45),(.28,.475),(.52,.505),(.76,.525)):tube([(q*cos(t),q*sin(t),z) for t in np.linspace(0,2*pi,33)],.014,'wicker',5)
    for k in range(20):a=2*pi*k/20;tube([(.445*cos(a),.445*sin(a),.05),(.508*cos(a),.508*sin(a),.55),(.545*cos(a),.545*sin(a),1.0)],.010,'wicker',4)
    tube([(.52*cos(t),.52*sin(t),1.03) for t in np.linspace(0,2*pi,33)],.05,'leath',8)
    for a in(45,135,225,315):tube([(.52*cos(rad(a)),.52*sin(rad(a)),1.03),(0,0,2.75)],.010,'steel',5)
    L_(Tr(0,0,2.75),[(0,-.08),(.06,0),(0,.08)],'brass2',12);L_(Tr(-.20,-.02,2.10),[(.10,0),(.085,.02),(.055,.09),(.03,.12),(0,.12)],'brass2',18);tube([(-.20,-.02,2.0),(-.20,-.02,2.22)],.012,'brass2',5);tube([(-.20,-.02,2.0),(-.26,-.10,1.62)],.006,'rope',4)
    who('italy:welcome',.02,-.02,.07,(-4,.5));VISO=OBJ[_v0:];VB=[(o,o.matrix_world.copy()) for o in VISO]
BASE=[(o,o.matrix_world.copy()) for o in CARO]
VX,VY=(VX,VY) if VISIT else (0,CY+LY);_vw=tube([(VX,VY,0),(VX,VY,1)],.016,'steel',6) if VISIT or LIFT else None;_gw=[tube([(x,CY+LY,0),(x,CY+LY,1)],.010,'steel',5) for x in(-.45,.45)] if LIFT else []
_wire=tube([(0,CY,0),(0,CY,1)],.024,'steel',6);_wl=[glow((0,CY,0),22,(1,.76,.48),.1)];_fl=[glow((0,CY,0),16,(.92,.95,1),.5) for _ in(0,1)]
ZS=kz(CY)+.42;ZTOP=kz(CY)+3.75;ZD=-13.5   # its floor when stowed, the ceiling of the berth, and let down
def setcar(z,v=None):
    if VISIT or LIFT:
        zv=(z-.03+(.10 if z<ZS-1 else 0) if VISIT else z+.78) if v is None else v
        for o,m in VB:o.matrix_world=Tr(VX,VY,zv)@m
        _vw.matrix_world=Tr(VX,VY,zv+(2.75 if VISIT else 2.5))@Matrix.Diagonal((1,1,max(.01,HB(CY)-zv-2.75),1))@Tr(-VX,-VY,0)
        for g in _gw:g.matrix_world=Tr(0,CY,z+.05)@Matrix.Diagonal((1,1,HB(CY)-z,1))@Tr(0,-CY,0)
    k9=(ZTOP-.75-ZS-ZG)/(RZ-ZG) if z>ZS-.1 else 1   # stowed, the wires are wound in
    for o,m in BASE:o.matrix_world=Tr(0,CY,z)@(Tr(0,0,ZG)@Matrix.Diagonal((1,1,k9,1))@Tr(0,0,-ZG)@m if o in RIG else m)
    _wire.matrix_world=Tr(0,CY,z+RZ)@Matrix.Diagonal((1,1,max(.01,HB(CY)-z-RZ),1))@Tr(0,-CY,0);_wire.hide_render=z>ZS-1.6;_fl[0].location=(0,CY-1.7,z+2.3);_fl[1].location=(0,CY+1.0,z+2.3);_wl[0].location=(0,CY,z+RZ-.9)
# ---- the berth: a boarded room in the keel, seen only from inside
mat('porth',(.50,.68,.92),.4,1.6)
_b0=len(OBJ);X0,Ya,Yb,ZF=(2.62 if not VISIT else 3.92),CY-5.9,CY+6.4,kz(CY)+.42
hole=[Vector((x,y,ZF)) for x,y in stad(1.27)]
def ringfloor():
    V=[];o_=[]
    for p in hole:
        d=Vector((p.x,p.y-CY,0));k9=min(X0/max(abs(d.x),1e-6),(Yb-CY if d.y>0 else CY-Ya)/max(abs(d.y),1e-6));V+=[p,Vector((d.x*k9,CY+d.y*k9,ZF))]
    for i in range(32):  # corners
        a,b=V[2*i+1],V[2*((i+1)%32)+1]
        if abs(abs(a.x)-X0)<1e-4 and abs(abs(b.x)-X0)>1e-4 or abs(abs(b.x)-X0)<1e-4 and abs(abs(a.x)-X0)>1e-4:
            cx_=a.x if abs(abs(a.x)-X0)<1e-4 else b.x;cy_=b.y if abs(abs(a.x)-X0)<1e-4 else a.y;reg(new('bcorner',[a,(cx_,cy_,ZF),b],[(0,1,2)]),'teak',smooth=False)
    reg(new('bfloor',V,[(2*i,2*i+1,2*((i+1)%32)+1,2*((i+1)%32)) for i in range(32)]),'teak',smooth=False)
_f0=len(OBJ);ringfloor();[B_(I4,*q,ZF-.02,ZF+(.003 if abs(q[0]-q[1])<2.5 else .007),'teak',bev=0) for q in((-X0,-1.86,Ya,Yb),(1.86,X0,Ya,Yb),(-X0,X0,Yb-1.5,Yb),(-X0,X0,Ya,Ya+.35))];FLO=OBJ[_f0:];tube(hole+hole[:1],.05,'brass2',6)
for s in(-1,1):
    B_(I4,min(s*X0,s*(X0+.05)),max(s*X0,s*(X0+.05)),Ya,Yb,ZF-.3,ZTOP,'mahog',bev=0)
    for y in np.arange(Ya+.75,Yb-.3,1.35):
        B_(I4,min(s*(X0-.03),s*X0),max(s*(X0-.03),s*X0),y-.55,y+.55,ZF+.18,ZF+1.0,'mahog2',bev=.015)
        M=Tr(s*(X0-.01),y,ZF+1.62)@Ry(-90*s);L_(M,[(.32,0),(.32,.05),(.25,.06)],'brass2',24);L_(M,[(.25,.03),(0,.03)],'porth',20)
    tube([(s*(X0-.05),Ya,ZF+1.12),(s*(X0-.05),Yb,ZF+1.12)],.022,'brass2',6)
for y,s in((Ya,-1),(Yb,1)):B_(I4,-X0,X0,min(y,y+s*.05),max(y,y+s*.05),ZF-.3,ZTOP,'mahog',bev=0)
B_(I4,-X0,X0,Ya,Yb,ZTOP,ZTOP+.04,'cream3',bev=0);[B_(I4,-X0,X0,y-.05,y+.05,ZTOP-.10,ZTOP,'mahog2',bev=.01) for y in np.arange(Ya+.7,Yb,1.35)]
# the door at the bow end: closed, a brass bolt across it and a round pane to see who knocks
yd=Yb-.02;B_(I4,-.62,.62,yd-.05,yd,ZF,ZF+2.12,'mahog2',bev=.02);[B_(I4,x0,x1,yd-.08,yd-.05,ZF+a,ZF+b,'mahog',bev=.015) for x0,x1,a,b in((-.46,.46,.16,.86),)]
tube([(-.68,yd-.04,ZF),(-.68,yd-.04,ZF+2.18),(.68,yd-.04,ZF+2.18),(.68,yd-.04,ZF)],.045,'brass2',6);M=Tr(0,yd-.05,ZF+1.58)@Rx(90);L_(M,[(.27,0),(.27,.05),(.20,.06)],'brass2',28);L_(M,[(.20,.02),(0,.02)],'dial',24)
tube([(-.60,yd-.13,ZF+1.08),(.74,yd-.13,ZF+1.08)],.034,'brass2',8);[B_(I4,x-.05,x+.05,yd-.16,yd-.04,ZF+1.0,ZF+1.16,'brass2',bev=.01) for x in(-.45,.35,.80)];L_(Tr(-.60,yd-.13,ZF+1.08)@Ry(-90),[(.03,0),(.06,.03),(.06,.07),(0,.09)],'brass2',14)
put(L_(I4,[(.20,-.8),(.20,.8)],'ash',18),Tr(0,CY,ZTOP-.32)@Ry(90));[B_(I4,x-.05,x+.05,CY-.28,CY+.28,ZTOP-.6,ZTOP,'steel',bev=0) for x in(-.85,.85)]
for y in(CY-3.2,CY,CY+3.2):
    for s in(-1,1):L_(Tr(s*(X0-.16),y+.67,ZF+2.0),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',14)
if VISIT:
    for o in FLO:m2_=o.modifiers.new('b','BOOLEAN');m2_.object=cv;m2_.operation='DIFFERENCE';m2_.solver='EXACT'
    tube([(VX+.73*cos(t),VY+.73*sin(t),ZF+.02) for t in np.linspace(0,2*pi,33)],.045,'brass2',6)
BER=OBJ[_b0:];BL=[glow((-.9,Yb-1.2,ZF+2.6),30,(1,.78,.50),.2)]+[glow((s*(X0-.35),y+.67,ZF+2.0),26,(1,.74,.44),.12) for y in(CY-3.2,CY,CY+3.2) for s in(-1,1)]
def inside(o):
    q=[o.matrix_world@Vector(c) for c in o.bound_box];a=[min(p[i] for p in q) for i in range(3)];b=[max(p[i] for p in q) for i in range(3)]
    return a[2]>-60 and a[0]<X0 and b[0]>-X0 and a[1]<Yb and b[1]>Ya and a[2]<ZTOP and b[2]>ZF-.4
INB=[o for o in OBJ[:_c0] if o.type=='MESH' and o.data.vertices and inside(o)];print('ROOM',HB(CY)-kz(CY),'IN BERTH',sorted({o.name.split('.')[0] for o in INB}))
KEELX=[o for o in OBJ if o.name.split('.')[0]=='well']
for m in bpy.data.materials:
    if m.name.split('.')[0]!='dimglow':m.cycles.emission_sampling='NONE'
def cam(v,z,e,t,f,x):CAMS[v]=(tuple(Vector(e)+Vector((0,CY,z))),tuple(Vector(t)+Vector((0,CY,z))),f,x)
DROP=dict(door=ZS,cin=ZD,cabove=ZD,cout=ZD,berth=ZS,d1=ZS,d2=ZS-2.7,d3=ZS-7.0,d4=ZD)
cam('cin',ZD,*CIN,.05);cam('cabove',ZD,(2.6,-4.3,4.3),(0,.35,.45),62,.0);cam('cout',ZD,(15.5,-9.5,-.6),(0,2.5,5.6),64,.0)
CAMS['berth']=((-2.25,CY-2.9,ZF+1.85),(.75,CY+4.2,ZF+1.0),98,.85)
CAMS['door']=((-1.35,Yb-3.1,ZF+1.72),(.12,Yb,ZF+1.12),72,.85)
for v in('d1','d2','d3','d4'):cam(v,DROP[v],(.95,-2.35,1.72),(-.35,1.6,1.95 if v!='d4' else 1.8),96,.75 if v=='d1' else .25 if v=='d2' else .05)
def showextra(v):
    setcar(DROP[v],dict(peek=ZF-.02,half=ZD+3.6).get(v));inb=v in('berth','d1','door','peek')
    for o in BER:o.hide_render=not inb and not(v=='d2' and o.name.startswith('zz'))
    for l in BL:l.hide_render=v not in('berth','d1','d2','door','peek')
    KEEL.hide_render=inb
    for o in KEELX+INB:o.hide_render=inb
    for o in HULLO:
        if o.name.split('.')[0] in('env','envn'):o.hide_render=inb

if VISIT or LIFT:
    DROP.update(cvis=ZD,half=ZD,peek=ZD,side2=ZD)
    if VISIT:cam('cvis',ZD,(-1.05,-1.35,1.70),(1.9,-.95,1.42),94,.05);cam('half',ZD,(-1.05,-1.35,1.70),(1.9,-.8,2.7),98,.05)
    else:cam('cvis',ZD,(-.30,1.62,1.70),(.02,-1.9,1.62),92,.10);cam('half',ZD,(-.30,1.62,1.70),(.02,-1.9,2.9),98,.05)
    cam('side2',ZD,(9.5,-6.0,2.9),(.6,.2,1.2) if VISIT else (0,-.2,1.5),62,.0)
    CAMS['peek']=((.3,CY-6.3+.75,ZF+2.3),(1.3,CY-.6,ZF-2.2) if VISIT else (.2,CY-.6,ZF-2.2),96,.55)
