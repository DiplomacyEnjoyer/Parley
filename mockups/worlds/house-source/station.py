# First rough shape of the space station, for choosing the layout: hall over the Earth, bathhouse, escape pod.
# Run: python station.py view 0,1,2 . Units metres, +Y is the open side that looks at the Earth.
exec(compile(open('/tmp/bld/kit.py').read(),'kit.py','exec'))
from skimage.measure import marching_cubes
from mathutils import noise
def mat(n,c,rough=.6,em=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c+(1,);b.inputs['Roughness'].default_value=rough
    if em:b.inputs['Emission Color'].default_value=c+(1,);b.inputs['Emission Strength'].default_value=em
    MATS[n]=m
for n,c,r in(('tile',(.42,.62,.58),.25),('tile2',(.74,.72,.63),.3),('skin',(.76,.43,.30),.55),('skin2',(.42,.22,.13),.55),('skin3',(.80,.52,.38),.55),('white',(.86,.84,.80),.6),('ink',(.03,.045,.075),.5),('steel',(.55,.56,.57),.3),('water',(.62,.82,.84),.2),('puff',(.90,.92,.92),.9)):mat(n,c,r)
mv=lambda o,x,y,z=0,rz=0:setattr(o,'matrix_world',Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@o.matrix_world) or o
def box(x0,x1,y0,y1,z0,z1,m,bev=.02,seg=2):
    V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];return reg(new('box',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),m,bev,seg,smooth=bev>0)
# ---- figures: soft shapes blended together ----
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def figure(parts,m,k=.05,h=.014,place=Matrix()):
    P0=np.array([np.minimum(np.array(p[1])-p[-1],np.array(p[2] if p[0]=='c' else p[1])-p[-1]) if p[0]=='c' else np.array(p[1])-np.array(p[2]) for p in parts]).min(0)-.06;P1=np.array([np.maximum(np.array(p[1])+p[-1],np.array(p[2])+p[-1]) if p[0]=='c' else np.array(p[1])+np.array(p[2]) for p in parts]).max(0)+.06
    ax=[np.arange(a,b+h,h) for a,b in zip(P0,P1)];X=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32);d=None
    for p in parts:
        if p[0]=='c':a,b=np.array(p[1]),np.array(p[2]);u=b-a;t=np.clip(((X-a)@u)/(u@u),0,1);r=p[3] if len(p)==4 else p[3]+(p[4]-p[3])*t;q=np.linalg.norm(X-a-t[...,None]*u,axis=-1)-r
        else:c,r=np.array(p[1]),np.array(p[2]);q=(np.linalg.norm((X-c)/r,axis=-1)-1)*r.min()
        d=q if d is None else smin(d,q,k)
    V,F,_,_=marching_cubes(d.astype(np.float32),0,spacing=(h,)*3);V=V+P0;o=new('fig',V,[tuple(map(int,f)) for f in F]);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();o.matrix_world=place;return reg(o,m)
def face(T,z,y,m,brow='white',tache=True,hair=True,r=1.,lids=True):
    figure([('e',(0,y,z),(.118*r,.125*r,.150*r)),('e',(0,y+.05,z-.07),(.095*r,.085*r,.075)),('e',(0,y+.135*r,z-.005),(.032,.045,.036)),('e',(.125*r,y-.01,z),(.022,.040,.055)),('e',(-.125*r,y-.01,z),(.022,.040,.055))],m,.025,.010,T)
    for s in(1,-1):
        figure([('e',(s*.046,y+.108*r,z+.035),(.017,.014,.020))],'ink',.01,.006,T)
        figure([('c',(s*.022,y+.125*r,z+.078),(s*.082,y+.100*r,z+.068),.013)],brow,.01,.007,T)
        if tache:figure([('c',(s*.010,y+.150*r,z-.050),(s*.070,y+.125*r,z-.068),.022,.010)],brow,.01,.007,T)
        if hair:figure([('e',(s*.098,y-.055,z+.01),(.040,.065,.065)),('e',(s*.05,y-.105,z-.02),(.065,.035,.065))],brow,.03,.010,T)
def oldman(T):
    figure([('e',(0,.0,.60),(.19,.16,.13)),('e',(0,.075,.79),(.205,.200,.185)),('e',(0,.0,1.03),(.185,.125,.16)),('c',(-.17,-.01,1.12),(.17,-.01,1.12),.062),('c',(0,.0,1.13),(0,.055,1.28),.055)]
        +[q for s in(1,-1) for q in(('e',(s*.085,.10,1.01),(.075,.040,.045)),('c',(s*.205,-.01,1.10),(s*.285,.03,.86),.046,.038),('c',(s*.285,.03,.86),(s*.175,.36,.665),.036,.030),('e',(s*.170,.40,.650),(.042,.062,.026)),('c',(s*.10,.05,.56),(s*.165,.44,.545),.080,.060),('c',(s*.165,.44,.545),(s*.165,.42,.10),.052,.036),('c',(s*.165,.42,.045),(s*.180,.57,.035),.038,.032))],'skin',.045,.013,T)
    face(T,1.43,.09,'skin')
    figure([('e',(0,.0,.585),(.232,.200,.120))]+[('c',(s*.09,.06,.565),(s*.150,.41,.550),.115,.098) for s in(1,-1)]+[('c',(0,.10,.55),(0,.42,.545),.105,.092),('c',(-.15,.44,.52),(.15,.44,.52),.075),('c',(-.14,.46,.36),(.14,.46,.36),.050)],'white',.06,.013,T)
    figure([('c',(-.17,.515,.385),(.17,.515,.385),.014)],'coral',.01,.01,T)
def showerer(T,m,brow,r=1.,cap=None,belly=.17,tache=False,h=1.0,scrub=1):
    figure([('e',(0,.03,.98*h),(.20*r,.17*r+belly-.14,.24)),('e',(0,0,1.24*h),(.20*r,.13*r,.16)),('c',(-.17*r,0,1.34*h),(.17*r,0,1.34*h),.065),('c',(0,0,1.34*h),(0,.03,1.48*h),.055)]
        +[q for s in(1,-1) for q in((('c',(s*.21*r,0,1.32*h),(s*.36*r,.08,1.52*h),.05,.042),('c',(s*.36*r,.08,1.52*h),(s*.12,.05,1.76*h),.040,.034)) if scrub else (('c',(s*.21*r,0,1.32*h),(s*.29*r,.02,1.05*h),.05,.04),('c',(s*.29*r,.02,1.05*h),(s*.10,.22,1.20*h),.038,.032)))]
        +[q for s in(1,-1) for q in(('c',(s*.10*r,0,.80*h),(s*.12*r,0,.08),.085,.045),('c',(s*.12*r,0,.045),(s*.13*r,.15,.035),.04,.034))],m,.05,.016,T)
    face(T,1.62*h,.05,m,brow,tache,cap is None and tache,1.)
    if cap:figure([('e',(0,.03,1.70*h),(.150,.155,.110))],cap,.01,.012,T)
    else:figure([('e',(.03,.02,1.78*h),(.10,.10,.05)),('e',(-.06,.04,1.78*h),(.07,.07,.05)),('e',(0,-.05,1.76*h),(.09,.07,.06))],'puff',.03,.012,T)
T_=lambda x,y,z=0,a=0:Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')

# ================= the hall =================
HR=6.9
def deckr(a):a=(a+pi)%(2*pi)-pi;return HR-1.75*max(0,cos(a))**.8
n=84;A=[2*pi*i/n for i in range(n)];WR=2.55
slab([P(deckr(a),a) for a in A][::-1],-.32,0,'tile2',.05,2,hole=[P(WR,a) for a in A][::-1]);arc(WR,WR+.62,0,2*pi-.001,-.02,.004,'oak',0,n=84,cap=False)
arc(WR-.04,WR+.05,0,2*pi-.001,-.30,.025,'brass',.0,n=72,cap=False);arc(WR-.03,WR-.005,0,2*pi-.001,-.12,-.09,'glow',0,n=72,cap=False)
# a rail to lean on round the well
arc(WR+.02,WR+.13,0,2*pi-.001,.93,.985,'oak',.02,n=72,cap=False)
for i in range(18):x,y=P(WR+.075,2*pi*i/18);lathe([(0,0),(.013,0),(.013,.93),(0,.93)],'brass',(x,y,0),n=8)
# the war table hangs over the opening on three arms; Europe on the table, Europe below it
BW,BD=3.40,3.12
slab(sq(BW/2+.13,BD/2+.13,7,72),.78,.90,'oak',.045,3,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.02,BD/2+.02,30,40),.80,.86,'walnut',0);lathe(fillet([(0,.42),(.25,.45),(.9,.62),(1.45,.79)],.1,3),'oak',(0,0,0),n=40)
for a in(30,150,270):
    a=rad(a);tube([Vector((*P(.5,a),.56)),Vector((*P(1.5,a),.30)),Vector((*P(2.2,a),-.05)),Vector((*P(WR+.05,a),-.18))],.075,'oak',10)
# front bench along the drop
arc(4.78,5.12,rad(-52),rad(52),0,.34,'plaster',.05);arc(4.72,5.16,rad(-53),rad(53),.34,.40,'oak',.02);arc(4.80,5.08,rad(-30),rad(6),.40,.49,'fabric',.04)
for a,m in((-26,'coral'),(2,'linen')):
    o=pillow(.23,.10,m,7);x,y=P(5.02,rad(a));o.matrix_world=Matrix.Translation((x,y,.70))@Euler((rad(-18),0,-rad(a))).to_matrix().to_4x4()
# canopy with a round opening, and the ribs that hold it: no glass anywhere
slab([P(7.15,a) for a in A][::-1],3.42,3.72,'plaster',.12,3,hole=[P(2.3,a) for a in A][::-1]);slab([P(6.95,a) for a in A][::-1],3.34,3.42,'oak',.02,1,hole=[P(2.5,a) for a in A][::-1]);arc(2.40,2.43,0,2*pi-.001,3.375,3.395,'glow',0,n=72,cap=False)
for a in np.linspace(-72,72,11):
    a=rad(a);tube([Vector((*P(q,a),z)) for q,z in((deckr(a)-.05,-.25),(deckr(a)+.75,-.35),(7.15,.35),(7.45,1.3),(7.40,2.4),(7.02,3.55))],.055,'oak',8)
for q,z in((7.42,1.0),):arc(q-.05,q+.05,rad(-74),rad(74),z,z+.05,'oak',.012,n=48)
# back wall with two doorways and a lit shelf
for a0,a1 in((-180,-112),(-84,-76),(76,84),(112,180)):arc(6.35,6.85,rad(a0),rad(a1),0,3.34,'plaster',.05)
for s in(-1,1):arc(6.35,6.85,rad(s*112) if s<0 else rad(84),rad(-84) if s<0 else rad(112),2.35,3.34,'plaster',.0,cap=False)
arc(6.22,6.36,rad(150),rad(210),.92,.97,'oak',.015);arc(6.30,6.34,rad(151),rad(209),.905,.915,'glow',0,cap=False);arc(6.22,6.36,rad(150),rad(210),1.52,1.57,'oak',.015);arc(6.30,6.34,rad(151),rad(209),1.505,1.515,'glow',0,cap=False)
for a,z,m,s in((158,.97,'coral',1),(166,.97,'linen',.8),(181,.97,'walnut',1.1),(196,.97,'fabric',.9),(172,1.57,'stone',.9),(188,1.57,'linen',.8),(203,1.57,'coral',.7)):x,y=P(6.28,rad(a));lathe([(0,0)]+spl([(.05*s,0),(.10*s,.045*s),(.105*s,.10*s),(.05*s,.19*s),(.04*s,.25*s)]),m,(x,y,z))
for x,y in((3.3,-.6),(-3.3,-.3),(2.2,-2.9),(-1.9,-3.1)):lathe(fillet([(0,.0),(.17,.0),(.21,.06),(.21,.31),(.20,.33)],.05),'oak',(x,y,0));lathe(fillet([(.205,.33),(.215,.36),(.205,.42),(.13,.445),(0,.45)],.03),'fabric',(x,y,0))
def bush(x,y,r,h,seed,mt='leaf'):
    lathe(fillet([(0,0),(r*.62,0),(r*.86,h*.25),(r,h*.78),(r*.97,h),(r*.88,h),(r*.84,h*.86)],.04,2),'plaster',(x,y,0),n=26);q=np.random.default_rng(seed)
    for i in range(16):
        a=i*2.4;V=[];F=[];L=q.uniform(.5,.8);t0=1.35-.9*i/16
        for j in range(7):
            t=j/6;ang=t0-1.1*t*t;c=Vector((0,0,h*.85)) if j==0 else c+Vector((cos(ang),0,sin(ang)))*L/6;w=.075*sin(pi*min(1,t*.93+.05))**.7
            V+=[c+Vector((0,-w,.02)),c,c+Vector((0,w,.02))]
        for j in range(6):F+=[(j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4)]
        o=reg(new('leaf',V,F),mt);o.matrix_world=T_(x,y,0,a)
bush(*P(5.7,rad(-68)),.36,.42,1);bush(*P(5.7,rad(68)),.36,.42,2);bush(*P(5.9,rad(140)),.30,.36,3);bush(*P(5.9,rad(-140)),.30,.36,4,'leaf2')

# ================= the bathhouse =================
X0,X1,Y0,Y1,BH=-15.4,-9.0,-3.1,2.3,2.75
box(-9.2,-6.4,-1.95,-.0,-.2,0,'oak');box(-9.2,-6.4,-2.05,-1.95,0,2.4,'plaster');box(-9.2,-6.4,-.0,.10,0,2.4,'plaster');box(-9.2,-6.4,-2.05,.10,2.35,2.5,'oak')
box(X0-.2,X1+.2,Y0-.2,Y1+.2,-.2,0,'tile2',.05);box(X0-.2,X1+.2,Y0-.2,Y1+.2,BH,BH+.25,'oak',.05)
def tiled(x0,x1,y0,y1):box(x0,x1,y0,y1,0,1.62,'tile',0);box(x0,x1,y0,y1,1.62,1.68,'coral',0);box(x0,x1,y0,y1,1.68,BH,'plaster',0)
tiled(X0-.2,X0,Y0,Y1);tiled(X0,X1,Y0-.2,Y0);tiled(X0,X1,Y1,Y1+.2);tiled(X1,X1+.2,Y0,-1.95);tiled(X1,X1+.2,0,Y1);box(X1,X1+.2,-1.95,0,2.3,BH,'plaster',0)
# tile joints
for z in np.arange(.18,1.6,.18):box(X0+.0,X0+.004,Y0,Y1,z,z+.008,'tile2',0);box(X0,X1,Y0,Y0+.004,z,z+.008,'tile2',0);box(X0,X1,Y1-.004,Y1,z,z+.008,'tile2',0)
for y in np.arange(Y0+.18,Y1,.18):box(X0,X0+.004,y,y+.008,0,1.62,'tile2',0);box(X0,X1,y,y+.008,.0,.003,'tile',0)
for x in np.arange(X0+.18,X1,.18):box(x,x+.008,Y0,Y0+.004,0,1.62,'tile2',0);box(x,x+.008,Y0,Y1,0,.003,'tile',0)
# his bench and the sign
box(X0+.04,X0+.52,-2.75,.55,.40,.46,'oak',.015)
for y in(-2.5,-1.1,.3):box(X0+.10,X0+.44,y-.04,y+.04,0,.40,'walnut',.01)
oldman(T_(X0+.27,-.75,0,-pi/2))
SGN=(X0+.03,-.75,2.14);box(X0,X0+.035,-1.85,.35,1.82,2.46,'ink',.03,3);box(X0+.02,X0+.045,-1.81,.31,1.86,2.42,'white',.02,2)
fnt=bpy.data.fonts.load('/tmp/bld/sign.ttf')
def text(s,y,z,size,m):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=fnt;c.size=size;c.extrude=.004;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('t',c);C.objects.link(o);o.matrix_world=Matrix.Translation((X0+.049,y,z))@Euler((pi/2,0,pi/2)).to_matrix().to_4x4();bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));M=o.matrix_world.copy();bpy.data.objects.remove(o);q=bpy.data.objects.new('t',me);C.objects.link(q);q.matrix_world=M;reg(q,m,smooth=False)
text('EVERYONE IN THIS',-.75,2.27,.175,'ink');text('BATHHOUSE IS DEAF',-.75,2.02,.175,'ink')
# towels, bucket, slippers
for i,m in enumerate(('linen','fabric','coral')):mv(slab(sq(.15,.20,6,16),0,.07,m,.025,1),X0+.27,-2.2,.46+.075*i,.05*i)
lathe(fillet([(0,0),(.13,0),(.17,.26),(.155,.26),(.12,.03)],.02),'oak',(X0+.30,.95,0),n=20)
# a bench in the middle where you do the plotting
box(-12.75,-12.30,-2.2,.1,.40,.46,'oak',.015);box(-12.62,-12.43,-1.9,-1.8,0,.4,'walnut',.01);box(-12.62,-12.43,-.3,-.2,0,.4,'walnut',.01)
# lockers
for i in range(9):
    x=X0+1.0+i*.52
    if x>X1-.6:break
    box(x,x+.50,Y0,Y0+.42,.10,1.95,['fabric','linen','coral','linen','fabric','linen','coral','linen'][i%8],.015);box(x+.10,x+.40,Y0+.415,Y0+.425,1.66,1.69,'ink',0);box(x+.10,x+.40,Y0+.415,Y0+.425,1.60,1.63,'ink',0);lathe([(0,-.02),(.018,-.02),(.018,.02),(0,.02)],'brass',(x+.43,Y0+.43,1.05),n=8)
box(X0+.96,X0+1.0+8*.52+.5,Y0,Y0+.44,0,.10,'walnut',.01);box(X0+.96,X0+1.0+8*.52+.5,Y0,Y0+.46,1.95,2.0,'oak',.01)
# showers: doors from the knee to the chest, so you see feet, shoulders and foam
r=np.random.default_rng(3)
for i in range(4):x=-14.55+i*1.12;box(x-.03,x+.03,Y1-1.05,Y1,.15,1.95,'tile2',.01)
for i in range(3):
    x=-13.99+i*1.12;box(x-.50,x+.50,Y1-1.07,Y1-1.03,.42,1.30,'oak',.01);lathe([(0,0),(.014,0),(.014,.0),(.014,.18)],'brass',(x,Y1-.14,2.28),n=8);tube([(x,Y1-.02,1.4),(x,Y1-.05,2.3),(x,Y1-.25,2.42),(x,Y1-.42,2.36)],.014,'brass',8);lathe([(0,.05),(.02,.05),(.11,.0),(.11,-.015),(0,-.015)],'brass',(x,Y1-.44,2.31),n=16)
    for k in range(9):a=k*2.4;q=.02+.03*(k/9)**.5*3;xx,yy=x+cos(a)*q,Y1-.44+sin(a)*q;tube([(xx,yy,2.28),(xx+cos(a)*.05,yy+sin(a)*.05,1.80)],.005,'water',4)
    for k in range(7):o=lathe([(0,-1)]+[(sin(t),-cos(t)) for t in np.linspace(.3,2.84,9)]+[(0,1)],'puff',(0,0,0),n=20);s=r.uniform(.10,.20);o.matrix_world=Matrix.Translation((x+r.uniform(-.42,.42),Y1-r.uniform(.6,1.0),[r.uniform(.10,.25),r.uniform(.95,1.18),r.uniform(2.3,2.6)][k%3]))@Matrix.Scale(s,4)
showerer(T_(-13.99,Y1-.52,0,pi),'skin3','walnut',1.12,None,.24,True,1.0);showerer(T_(-12.87,Y1-.52,0,pi+.5),'skin2','ink',.92,'coral',.13,False,1.04,0);showerer(T_(-11.75,Y1-.52,0,pi-.3),'skin','white',1.0,None,.17,True,.92)
# the swing door: a round window, and a lamp that calls instead of a knock
o=box(0,.90,-.03,.03,.02,2.28,'fabric',.01);mv(o,X1+.1,-1.93,0,rad(62));o=lathe([(.24,-.045),(.29,-.045),(.29,.045),(.24,.045),(.24,-.045)],'brass',n=28);o.matrix_world=T_(X1+.1,-1.93,0,rad(62))@Matrix.Translation((.45,0,1.55))@Matrix.Rotation(pi/2,4,'X')
lathe([(0,0),(.09,0),(.09,.10),(.05,.16),(0,.17)],'coral',(-9.35,-.98,2.05));

# ================= the escape pod =================
PX,PY=P(11.2,rad(98));dock=rad(98)
for q0,q1,m,rr in((6.7,8.9,'plaster',1.12),):
    V=[];F=[];k=20
    for q in(q0,q1):
        for i in range(k):t=2*pi*i/k;c=Vector((*P(q,dock),1.12));s=Vector((cos(dock),-sin(dock),0));V.append(c+s*cos(t)*rr+Vector((0,0,sin(t)*rr*1.05)))
    F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)];o=reg(new('dock',V,F),m)
arc(6.6,8.95,dock-.10,dock+.10,-.06,0,'oak',.0,cap=False)
SPH=1.75
for i in range(12):t=2*pi*i/12;tube([Vector((PX,PY,1.15))+Vector((cos(t)*SPH*sin(u),sin(t)*SPH*sin(u),SPH*cos(u))) for u in np.linspace(.35,pi-.55,12)],.035,'oak',6)
for z,m in((1.15+.62,'coral'),(1.15-.75,'plaster')):q=math.sqrt(SPH**2-(z-1.15)**2);lathe([(q-.05,-.07),(q+.05,-.07),(q+.05,.07),(q-.05,.07),(q-.05,-.07)],m,(PX,PY,z),n=40)
lathe(fillet([(0,-.62),(.9,-.5),(1.52,.0),(1.50,.06),(0,.06)],.05),'plaster',(PX,PY,.02),n=40);lathe(fillet([(0,2.95),(.75,2.75),(.8,2.70),(0,2.68)],.03),'plaster',(PX,PY,0),n=30);mv(arc(.80,1.30,rad(-70),rad(250),.08,.46,'fabric',.05),PX,PY);lathe(fillet([(0,0),(.12,0),(.05,.08),(.05,.40),(.30,.44),(.30,.48),(0,.48)],.02),'oak',(PX,PY,.08),n=20)

# ================= outside: shells, wings, and the Earth =================
OUTER=[]
o=box(X0-.55,X1+.45,Y0-.55,Y1+.55,-.65,BH+.70,'plaster',.5,5);OUTER.append(o);OUTER.append(box(X0-.60,X1+.50,-1.6,.9,-.70,BH+.75,'coral',.5,5))
for s in(-1,1):
    tube([(s*5.2,-3.5,3.6),(s*8.6,-7.2,4.4)],.09,'steel',8)
    for k in(0,1):o=box(-1.5,1.5,-.03,.03,-3.4,3.4,'ink',.01);o.matrix_world=Matrix.Translation((s*(8.2+3.3*k),-8.2,4.6))@Matrix.Rotation(rad(52),4,'X')@Matrix.Rotation(0,4,'Y');OUTER.append(o)
lathe(fillet([(0,-3.1),(1.6,-2.9),(4.0,-1.5),(4.4,-.6),(4.1,-.35)],.3,3),'plaster',(0,-3.2,0),n=40) if False else None
R_=60.;eye=Vector((0,-2,1.6));el=rad(-43);Cn=eye+Vector((0,cos(el),sin(el)))*80
nu=(eye-Cn).normalized();nt=(Vector((0,.35,1))-nu*nu.dot(Vector((0,.35,1)))).normalized();ne=nt.cross(nu);la,lo=rad(41),rad(14)
n0=Vector((cos(la)*cos(lo),cos(la)*sin(lo),sin(la)));e0=Vector((-sin(lo),cos(lo),0));t0=n0.cross(e0);Mx=Matrix((ne,nt,nu)).transposed()@Matrix((e0,t0,n0));V=[];F=[];UV=[];a,b=192,96
for j in range(b+1):
    for i in range(a+1):f=pi*(j/b-.5);l=2*pi*(i/a-.5);V.append(Cn+Mx@Vector((cos(f)*cos(l),cos(f)*sin(l),sin(f)))*R_);UV.append((i/a,j/b))
for j in range(b):
    for i in range(a):q=j*(a+1)+i;F.append((q,q+1,q+a+2,q+a+1))
o=new('earth',V,F);u=o.data.uv_layers.new(name='u')
for lp in o.data.loops:u.data[lp.index].uv=UV[lp.vertex_index]
o.data.polygons.foreach_set('use_smooth',[True]*len(F));m=bpy.data.materials.new('earth');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b_=N['Principled BSDF'];b_.inputs['Roughness'].default_value=.55;im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load('/tmp/w/site/earth.jpg');hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.95;hs.inputs['Value'].default_value=.85;L.new(im.outputs[0],hs.inputs['Color'])
tc=N.new('ShaderNodeNewGeometry');n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=.075;n1.inputs['Detail'].default_value=9;n1.inputs['Distortion'].default_value=1.4;L.new(tc.outputs['Position'],n1.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.52;mr.inputs[2].default_value=.72;mr.inputs[4].default_value=.85;L.new(n1.outputs[0],mr.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(mr.outputs[0],mx.inputs[0]);L.new(hs.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.9,.93,.97,1)
lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.30;m2=N.new('ShaderNodeMix');m2.data_type='RGBA';L.new(lw.outputs[1],m2.inputs[0]);L.new(mx.outputs[2],m2.inputs[6]);m2.inputs[7].default_value=(.20,.48,.95,1);L.new(m2.outputs[2],b_.inputs['Base Color']);o.data.materials.append(m);EARTH=o
# the board, drawn from the villa's map
try:
    q=new('board',[(-BW/2,-BD/2,.872),(BW/2,-BD/2,.872),(BW/2,BD/2,.872),(-BW/2,BD/2,.872)],[(0,1,2,3)]);u=q.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',w) for i,w in enumerate(((0,0),(1,0),(1,1),(0,1)))];m=bpy.data.materials.new('board');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/tmp/bld/board.png');m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);q.data.materials.append(m)
except Exception as e:print('board',e)
# ---- light and cameras ----
sd=Vector((-.62,.30,.52)).normalized();su=bpy.data.lights.new('sun','SUN');su.energy=5.;su.color=(1,.93,.82);su.angle=.02;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
for p,e,c,q in(((0,-2.8,3.1),130,(1,.83,.64),1.2),((-12.2,-.4,2.6),95,(1,.88,.72),.9),((-13,1.0,2.6),30,(.9,.97,1),.4),((PX,PY,2.4),18,(1,.8,.6),.3),((0,4.5,-1.5),110,(.45,.68,1),2.)):l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=95;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],v.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.055;mr.inputs[2].default_value=.02;mr.inputs[3].default_value=.0;mr.inputs[4].default_value=1.6;L.new(v.outputs['Distance'],mr.inputs[0]);ad=N.new('ShaderNodeMix');ad.data_type='RGBA';L.new(mr.outputs[0],ad.inputs[0]);ad.inputs[6].default_value=(.006,.010,.022,1);ad.inputs[7].default_value=(1,.96,.9,1);L.new(ad.outputs[2],N['Background'].inputs[0])
S.render.engine='CYCLES';S.cycles.max_bounces=5;S.cycles.sample_clamp_indirect=2.;S.cycles.use_denoising=True;S.cycles.samples=20;S.render.resolution_x,S.render.resolution_y=1120,630;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.55
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=600
CAM=(((2.7,-5.2,1.75),(-.5,2.6,.55),88),((.2,-3.35,1.66),(0,1.4,.25),80),((-9.6,-2.0,1.66),(-14.2,.35,1.15),86),((-12.0,-1.0,1.42),(-15.4,-.72,1.36),56),((9,-19,13.5),(-2.2,1.5,-1.5),58),((PX+.1,PY-1.35,1.62),(PX-.3,PY+3,.75),92),((X1+1.0,-1.2,1.6),(-14.5,-.5,1.3),50))
tr=sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons);print('ROUGH TRIS',tr)
for i in map(int,sys.argv[2].split(',')):
    e,a,f=CAM[i];co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler()
    for o in OUTER:o.hide_render=i!=4
    S.render.filepath='/tmp/bld/out/s%d.png'%i;bpy.ops.render.render(write_still=True)
