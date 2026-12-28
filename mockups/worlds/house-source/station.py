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
        +[q for s in(1,-1) for q in(('e',(s*.085,.10,1.01),(.075,.040,.045)),('c',(s*.10,.05,.56),(s*.165,.44,.545),.080,.060),('c',(s*.165,.44,.545),(s*.165,.42,.10),.052,.036),('c',(s*.165,.42,.045),(s*.180,.57,.035),.038,.032))],'skin',.045,.013,T)
    for s in(1,-1):figure([('c',(s*.185,-.01,1.115),(s*.335,-.015,.885),.050,.038),('c',(s*.335,-.015,.885),(s*.215,.40,.700),.037,.029),('e',(s*.200,.455,.682),(.044,.064,.026))],'skin',.02,.012,T) # arms on their own, held clear of the belly, hands on the knees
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

# real grain and stone, so the rough pictures show the materials
TX='/tmp/w/site/'
def textured(n,hexc,f,scale,rough,bump=.0):
    m=MATS[n];N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];c=tuple(((int(hexc[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5));t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TX+f);t.projection='BOX';t.projection_blend=.2;g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/scale,)*3;L.new(g.outputs['Position'],mp.inputs[0]);L.new(mp.outputs[0],t.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[6].default_value=tuple(q*1.2 for q in c)+(1,);L.new(t.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
for a in(('oak','#c69a6c','t_oak.jpg',1.6,.45),('walnut','#7a583f','t_oak.jpg',1.2,.4),('plaster','#dfceb4','t_plaster.jpg',2.4,.8),('stone','#cfc6b8','t_stone.jpg',1.5,.35),('fabric','#2f6478','t_plaster.jpg',.35,.9),('linen','#d8c8ae','t_plaster.jpg',.3,.9)):textured(*a)
mat('velvet',(.030,.105,.090),.85);mat('blossom',(.62,.33,.29),.7);mat('leaf3',(.10,.19,.045),.6);mat('aqua',(.06,.42,.42),.12,.22);mat('sheet',(.55,.74,.76),.15);mat('globe',(1,.78,.50),.5,7);mat('dots',(.70,.86,1),.5,5)
for n in('brass',):b=MATS[n].node_tree.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=.9;b.inputs['Roughness'].default_value=.28
def glazed(n,c0,c1,joint,size):  # hand-made tiles: every one a slightly different green
    mat(n,c0,.22);m=MATS[n];N=m.node_tree.nodes;L=m.node_tree.links;g=N.new('ShaderNodeNewGeometry');sx=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sx.inputs[0]);ad=N.new('ShaderNodeMath');L.new(sx.outputs[0],ad.inputs[0]);L.new(sx.outputs[1],ad.inputs[1]);cb=N.new('ShaderNodeCombineXYZ');L.new(ad.outputs[0],cb.inputs[0]);L.new(sx.outputs[2],cb.inputs[1]);k=N.new('ShaderNodeTexBrick');k.inputs['Color1'].default_value=c0+(1,);k.inputs['Color2'].default_value=c1+(1,);k.inputs['Mortar'].default_value=joint+(1,);k.inputs['Scale'].default_value=1;k.inputs['Brick Width'].default_value=size[0];k.inputs['Row Height'].default_value=size[1];k.inputs['Mortar Size'].default_value=.0035;k.inputs['Bias'].default_value=0;L.new(cb.outputs[0],k.inputs['Vector']);L.new(k.outputs[0],N['Principled BSDF'].inputs['Base Color'])
glazed('zell',(.030,.145,.115),(.085,.260,.200),(.30,.30,.24),(.085,.17))
def leafy(x,y,z,n,L,W,h,seed,mt='leaf'):
    q=np.random.default_rng(seed)
    for i in range(n):
        a=i*2.4+q.uniform(-.3,.3);V=[];F=[];l=L*q.uniform(.75,1.15);t0=1.40-.95*i/n
        for j in range(8):
            t=j/7;ang=t0-1.25*t*t;c=Vector((0,0,z+h*(1-.7*i/n))) if j==0 else c+Vector((cos(ang),0,sin(ang)))*l/7;w=W*sin(pi*min(1,t*.93+.05))**.7;V+=[c+Vector((0,-w,.25*w)),c,c+Vector((0,w,.25*w))]
        for j in range(7):F+=[(j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4)]
        o=reg(new('leaf',V,F),mt);o.matrix_world=T_(x,y,0,a)
def pot(x,y,r,h,m='plaster'):lathe(fillet([(0,0),(r*.62,0),(r*.86,h*.25),(r,h*.78),(r*.97,h),(r*.88,h),(r*.84,h*.86)],.04,2),m,(x,y,0),n=30);lathe([(r*.86,h*.86),(0,h*.86)],'soil',(x,y,0))
def tree(TR,d,L,w,seed,leaves,size,mt):
    r=np.random.default_rng(seed);tips=[]
    def br(p,d,L,w,k):
        pts=[p];q=p.copy();v=d.copy()
        for i in range(6):v=(v+Vector((r.normal(0,.15),r.normal(0,.15),r.normal(.03,.10)))).normalized();q=q+v*L/6;pts.append(q.copy())
        tube(pts,lambda t:w*(1-.55*t),'bark',8 if k<1 else 5)
        if k>=2:tips.extend(((pts[-1],v),(pts[3],v)))
        else:
            for i in range(4 if k==0 else 3):a=i*2*pi/(4-k)+r.uniform(-.4,.4)+k;br(pts[-1] if i%2==0 or k==0 else pts[4],(v*.55+Vector((cos(a),sin(a),r.uniform(.0,.35)))*.85).normalized(),L*r.uniform(.56,.72),w*.52,k+1)
    br(TR,d.normalized(),L,w,0);V=[];F=[]
    for p,d in tips:
        for i in range(leaves):
            c=p+Vector(r.normal(0,1,3))*.27;a=r.uniform(0,2*pi);s=r.uniform(.05,.085)*size;e=Euler((r.normal(0,.45),r.normal(0,.45),a)).to_matrix();b=len(V);V+=[c+e@(Vector(q)*s) for q in((-1,0,0),(-.1,.58,.12),(1.15,0,-.12),(-.1,-.58,.12))];F+=[(b,b+2,b+1),(b,b+3,b+2)]
    reg(new('leaves',V,F),mt)

# ================= the hall: a tall timber dome over the well, open to the Earth in front =================
HR=8.6
def deckr(a):a=(a+pi)%(2*pi)-pi;return HR-1.7*max(0,cos(a))**.8
n=96;A=[2*pi*i/n for i in range(n)];WR=2.60;ring=lambda q:[P(q,a) for a in A][::-1]
slab([P(deckr(a),a) for a in A][::-1],-.40,0,'stone',.06,2,hole=ring(WR));arc(WR+.30,WR+1.15,0,2*pi-.001,-.02,.004,'oak',0,n=96,cap=False)
for q in(WR+.29,WR+1.15,6.15):arc(q-.012,q+.012,0,2*pi-.001,-.02,.006,'brass',0,n=96,cap=False)
arc(WR-.03,WR+.30,0,2*pi-.001,-.30,.10,'walnut',.03,n=96,cap=False);arc(WR-.045,WR-.03,0,2*pi-.001,-.06,-.03,'glow',0,n=96,cap=False)
arc(WR+.06,WR+.21,0,2*pi-.001,.94,1.00,'walnut',.025,n=96,cap=False);arc(WR+.11,WR+.16,0,2*pi-.001,.925,.94,'brass',0,n=96,cap=False)
for i in range(24):x,y=P(WR+.135,2*pi*i/24);lathe([(0,.1),(.030,.1),(.014,.16),(.011,.55),(.014,.88),(.030,.94)],'brass',(x,y,0),n=10)
BW,BD=3.40,3.12
slab(sq(BW/2+.17,BD/2+.17,7,72),.76,.905,'walnut',.05,3,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.178,BD/2+.178,7,72),.815,.835,'brass',0);slab(sq(BW/2+.02,BD/2+.02,30,40),.80,.86,'walnut',0);lathe(fillet([(0,.36),(.25,.40),(.9,.58),(1.50,.77)],.14,3),'oak',(0,0,0),n=48)
for a in(30,150,270):a=rad(a);tube([Vector((*P(.4,a),.52)),Vector((*P(1.3,a),.26)),Vector((*P(2.1,a),-.05)),Vector((*P(WR+.05,a),-.18))],lambda t:.10-.03*t,'walnut',12)
# deep curved sofas that face the planet, with rugs and low tables
for s in(-1,1):
    a0,a1=sorted((rad(s*9),rad(s*50)));g=rad(.4)
    arc(4.25,5.20,a0,a1,.06,.27,'walnut',.03,seg=2);arc(4.25,5.24,a0+g,a1-g,.27,.46,'velvet',.08,seg=4);arc(4.16,4.46,a0,a1,.27,.80,'velvet',.11,seg=4);arc(4.30,5.10,a0,a1,.02,.05,'glow',0,cap=False)
    for q,m,k in((13,'linen',1),(20,'coral',.85),(38,'fabric',1),(46,'linen',.9)):
        o=pillow(.25*k,.12,m,8);x,y=P(4.62,rad(s*q));o.matrix_world=Matrix.Translation((x,y,.72))@Euler((rad(16),rad(5*s),-rad(s*q))).to_matrix().to_4x4()
    arc(5.05,6.55,rad(s*12) if s>0 else rad(-47),rad(47) if s>0 else rad(-12),0,.018,'linen',.008,cap=False)
    x,y=P(5.85,rad(s*30));lathe(fillet([(0,0),(.26,0),(.20,.05),(.13,.26),(.50,.31),(.52,.345),(.50,.36),(0,.36)],.02),'walnut',(x,y,.018),n=36);lathe([(.505,.33),(.523,.335),(.523,.35),(.505,.355)],'brass',(x,y,.018),n=36);lathe([(0,0)]+spl([(.05,0),(.09,.03),(.10,.07),(.092,.09)]),'coral',(x+.12,y-.05,.378),n=16);lathe(fillet([(0,0),(.035,0),(.045,.09),(.04,.09)],.01),'linen',(x-.16,y+.10,.378),n=14)
# a planted edge along the drop, with a brass rail
arc(6.42,6.86,rad(-66),rad(66),0,.34,'stone',.05,cap=False) if False else None
def edge(q0,q1,a0,a1,z0,z1,m,bev=.03,k=48):
    B=[a0+(a1-a0)*i/k for i in range(k+1)];return slab(([P(deckr(a)+q1,a) for a in B]+[P(deckr(a)+q0,a) for a in B[::-1]])[::-1],z0,z1,m,bev,2)
edge(-.52,-.06,rad(-68),rad(68),0,.36,'plaster',.05);edge(-.46,-.12,rad(-67),rad(67),.33,.365,'soil',0)
q=np.random.default_rng(6)
for i in range(44):a=rad(-65+i*130/43);x,y=P(deckr(a)-.29,a);leafy(x,y,.33,6,.30*q.uniform(.8,1.3),.035,.10,100+i,['leaf','leaf3','leaf'][i%3])
for i in range(23):a=rad(-66+i*6);x,y=P(deckr(a)-.02,a);lathe([(0,.30),(.011,.30),(.011,.98),(0,.98)],'brass',(x,y,0),n=8)
edge(-.045,.005,rad(-68),rad(68),.98,1.02,'brass',.01)
# laminated timber ribs, tapered, with brass shoes
def beam(path,w,d,m,a):  # flat beam in the plane of angle a
    V=[];F=[];n=len(path);t=Vector((cos(a),-sin(a),0))
    for i,(r_,z) in enumerate(path):
        r0,z0=path[max(i-1,0)];r1,z1=path[min(i+1,n-1)];g=Vector((r1-r0,z1-z0)).normalized();D=(d(i/(n-1)) if callable(d) else d)/2
        for sr,sw in((-1,-1),(-1,1),(1,1),(1,-1)):rr,zz=r_-g.y*D*sr,z+g.x*D*sr;V.append(Vector((*P(rr,a),zz))+t*w/2*sw)
    for i in range(n-1):
        for k in range(4):F.append((i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k))
    F+=[(3,2,1,0),(4*n-4,4*n-3,4*n-2,4*n-1)];o=new('beam',V,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return reg(o,m,.012,1)
sp=lambda p,k=6:spl(p,k)
for i in range(9):
    a=rad(-72+18*i);D0=deckr(a);beam(sp([(D0-.02,-.28),(D0+.75,-.05),(9.25,1.0),(9.45,2.2),(9.10,3.45),(8.55,3.95)]),.085,lambda t:.30-.12*t,'oak',a)
arc(9.22,9.32,rad(-74),rad(74),1.55,1.585,'brass',.0,n=60,cap=False)
# the dome: timber lining between dark ribs, a round opening with a hidden ring of light
dome=[(9.05,3.50),(8.45,4.00),(7.2,4.55),(5.6,5.00),(4.0,5.25),(2.70,5.32)]
lathe(sp(dome,4),'oak',(0,0,0),n=96);lathe([(2.70,5.32),(2.70,5.60)],'plaster',(0,0,0),n=96);lathe([(9.05,3.50),(9.25,3.52),(9.35,3.70),(9.2,3.95),(7.6,4.85),(5.6,5.35),(2.70,5.62)],'plaster',(0,0,0),n=96)
for i in range(32):beam([(r_,z-.05) for r_,z in sp(dome[1:],4)],.055,.13,'walnut',2*pi*(i+.5)/32)
arc(2.62,2.86,0,2*pi-.001,5.12,5.24,'walnut',.03,n=96,cap=False);arc(2.74,2.80,0,2*pi-.001,5.255,5.27,'glow',0,n=96,cap=False);arc(2.60,2.625,0,2*pi-.001,5.14,5.17,'brass',0,n=96,cap=False)
# back wall: fluted timber, lit coves, two doors, and water running down stone in the middle
def wall(a0,a1,z0,z1,m,q0=7.9,q1=8.35,b=.03):return arc(q0,q1,rad(a0),rad(a1),z0,z1,m,b,cap=False)
for a0,a1 in((-164,-111),(-85,-75),(75,85),(111,164)):wall(a0,a1,0,3.62,'plaster')
for a0,a1 in((-163,-113),(113,163)):
    for k in range(int((a1-a0)/1.15)):a=rad(a0+.6+k*1.15);x,y=P(7.86,a);o=slab(sq(.050,.045,4,8),.10,3.05,'oak',0);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(-a,4,'Z')
    wall(a0,a1,0,.10,'walnut',7.78,7.95,.01);wall(a0,a1,3.05,3.10,'brass',7.79,7.95,0);wall(a0+.5,a1-.5,3.12,3.135,'glow',7.90,7.95,0)
for s in(-1,1):
    lo_,hi=(-111,-85) if s<0 else(85,111);wall(lo_,hi,2.55,3.62,'plaster');wall(lo_,hi,2.45,2.57,'walnut',7.80,8.45,.02);wall(lo_+1,hi-1,2.435,2.447,'glow',8.0,8.05,0)
    for a in(lo_+.6,hi-.6):wall(a-.9,a+.9,0,2.47,'walnut',7.80,8.45,.02)
wall(-196,-164,0,3.62,'stone',8.05,8.45);wall(-196,-164,3.10,3.62,'walnut',7.80,8.1,.03);wall(-194,-166,3.085,3.10,'glow',7.98,8.03,0)
for k in range(34):a=rad(-193+k*.79);w=.030+.012*sin(k*1.7);x,y=P(8.02,a);o=slab(sq(w,.012,3,8),.10,3.10,'sheet',0);o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(-a,4,'Z')
arc(6.95,7.10,rad(-197),rad(-163),0,.40,'stone',.04);arc(7.08,8.05,rad(-196),rad(-164),.24,.28,'aqua',0,cap=False)
for a in(-197.5,-162.5):arc(6.95,8.05,rad(a-.7),rad(a+.7),0,.40,'stone',.03,cap=False)
# a real tree and deep planting on either side
tx,ty=P(6.45,rad(-137));lathe(fillet([(1.12,-.02),(1.14,.42),(1.06,.47),(.84,.47),(.80,.42),(.80,.32)],.03),'stone',(tx,ty,0),n=44);lathe([(.82,.34),(.4,.41),(0,.43)],'moss',(tx,ty,0),n=28);tree(Vector((tx,ty,.4)),Vector((.10,.12,1)),1.75,.095,5,120,1.05,'leaf3')
for i in range(10):a=i*.7;leafy(tx+cos(a)*.55,ty+sin(a)*.55,.36,6,.34,.04,.08,200+i)
tx,ty=P(6.55,rad(137));pot(tx,ty,.62,.55,'stone');leafy(tx,ty,.45,24,1.25,.15,.75,31);x,y=P(5.75,rad(146));pot(x,y,.30,.32);leafy(x,y,.26,16,.50,.08,.25,33,'leaf2');x,y=P(6.9,rad(121));pot(x,y,.36,.44);leafy(x,y,.36,18,.70,.10,.4,35)
for x,y,z in((-4.7,-3.2,3.05),(-5.2,-3.9,3.55),(-4.1,-4.1,3.35),(4.6,-3.9,3.2),(5.2,-3.3,3.6)):lathe([(sin(t)*.15,-cos(t)*.15) for t in np.linspace(0,pi,13)],'globe',(x,y,z),n=20);tube([(x,y,z+.15),(x,y,5.0)],.006,'brass',5);lathe([(0,.13),(.045,.13),(.045,.19),(0,.19)],'brass',(x,y,z),n=12)
for x,y in((3.95,-.9),(-3.95,-.9),(2.6,-3.15),(-2.6,-3.15),(0,-4.05)):lathe(fillet([(0,.0),(.16,.0),(.17,.035),(.12,.07),(.12,.13),(.24,.17),(.25,.21)],.02),'brass',(x,y,0),n=24);lathe(fillet([(.0,.20),(.24,.20),(.285,.28),(.285,.42),(.22,.485),(0,.50)],.05,3),'velvet',(x,y,0),n=28)

# ================= the bathhouse: a vaulted hammam =================
X0,X1,Y0,Y1,BH=-17.6,-9.9,-3.6,2.5,2.35;YM=(Y0+Y1)/2;HWD=(Y1-Y0)/2;RISE=1.35
box(-10.1,-8.1,-2.0,-2.0+.1,0,2.5,'plaster');box(-10.1,-8.1,.0,.1,0,2.5,'plaster');box(-10.1,-8.1,-2.0,.1,-.2,0,'stone');box(-10.1,-8.1,-2.0,.1,2.45,2.6,'walnut')
box(X0-.2,X1+.2,Y0-.2,Y1+.2,-.9,-.75,'stone',0)
PXA,PXB,PYA,PYB=-15.3,-12.6,-1.75,.25  # the hot pool in the middle
for q in((X0-.2,PXA,Y0-.2,Y1+.2),(PXB,X1+.2,Y0-.2,Y1+.2),(PXA,PXB,Y0-.2,PYA),(PXA,PXB,PYB,Y1+.2)):box(*q,-.75,0,'stone',0)
slab(sq((PXB-PXA)/2+.30,(PYB-PYA)/2+.30,6,56),-.02,.16,'stone',.04,3,hole=sq((PXB-PXA)/2-.02,(PYB-PYA)/2-.02,8,56));mv(OBJ[-1],(PXA+PXB)/2,(PYA+PYB)/2);box(PXA-.02,PXB+.02,PYA-.02,PYB+.02,.03,.05,'aqua',0)
def rimstrip():slab(sq((PXB-PXA)/2+.315,(PYB-PYA)/2+.315,6,56),.045,.075,'brass',0,hole=sq((PXB-PXA)/2+.28,(PYB-PYA)/2+.28,6,56));mv(OBJ[-1],(PXA+PXB)/2,(PYA+PYB)/2)
rimstrip()
# vaulted ceiling with little round stars of light, as in an old bath
V=[];F=[];K=28;xs=np.linspace(X0-.2,X1+.2,2)
for x in xs:
    for i in range(K+1):t=pi*i/K;V.append((x,YM+(HWD+.0)*cos(t),BH+RISE*sin(t)))
F=[(i,i+1,K+1+i+1,K+1+i) for i in range(K)];reg(new('vault',V,F),'plaster')
for xe in(X0,X1):reg(new('lunette',[(xe,YM+HWD*cos(pi*i/K),BH+RISE*sin(pi*i/K)) for i in range(K+1)],[tuple(range(K+1))]),'plaster',smooth=False)
for i in range(6):
    for j,t in enumerate((rad(48),rad(72),rad(96),rad(120))):
        x=X0+1.0+i*1.15+(.55 if j%2 else 0);p=Vector((x,YM+HWD*cos(t)*.992,BH+RISE*sin(t)*.985));nrm=Vector((0,-cos(t)/HWD,-sin(t)/RISE)).normalized();o=lathe([(0,.0),(.085,.0)],'dots',n=16);o.matrix_world=Matrix.Translation(p)@nrm.to_track_quat('-Z','Y').to_matrix().to_4x4();o=lathe([(.085,-.01),(.115,.0),(.115,.02),(.085,.02)],'brass',n=16);o.matrix_world=Matrix.Translation(p)@nrm.to_track_quat('-Z','Y').to_matrix().to_4x4()
def tiled(x0,x1,y0,y1):box(x0,x1,y0,y1,0,1.95,'zell',0);box(x0-.015,x1+.015,y0-.015,y1+.015,1.95,2.0,'brass',0);box(x0,x1,y0,y1,2.0,BH,'plaster',0)
tiled(X0-.2,X0,Y0,Y1);tiled(X0,X1,Y0-.2,Y0);tiled(X0,X1,Y1,Y1+.2);tiled(X1,X1+.2,Y0,-1.95);tiled(X1,X1+.2,.05,Y1);box(X1,X1+.2,-1.95,.05,2.35,BH+.01,'plaster',0)
arcs=lambda yy:box(X0,X1,yy-.03,yy+.03,BH-.02,BH+.05,'walnut',.01)
arcs(Y0+.03);arcs(Y1-.03)
for yy in(Y0+.08,Y1-.08):box(X0+.2,X1-.2,yy-.015,yy+.015,BH+.055,BH+.07,'glow',0)
# his marble bench, and the sign above it
MB=-.75;box(X0,X0+.58,-2.6,1.05,.0,.40,'zell',.0);box(X0,X0+.64,-2.65,1.10,.40,.475,'stone',.03,3);box(X0+.585,X0+.60,-2.55,1.0,.375,.39,'glow',0)
_k=len(OBJ);MAN=T_(X0+.36,MB,.015,-pi/2);oldman(MAN);MANO=OBJ[_k:]
box(X0,X0+.04,MB-1.18,MB+1.18,2.08,2.56,'brass',.03,3);box(X0+.02,X0+.05,MB-1.14,MB+1.14,2.12,2.52,'ink',.02,2)
fnt=bpy.data.fonts.load('/tmp/bld/sign.ttf')
def text(s,y,z,size,m):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=fnt;c.size=size;c.extrude=.004;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('t',c);C.objects.link(o);o.matrix_world=Matrix.Translation((X0+.054,y,z))@Euler((pi/2,0,pi/2)).to_matrix().to_4x4();bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));M=o.matrix_world.copy();bpy.data.objects.remove(o);q=bpy.data.objects.new('t',me);C.objects.link(q);q.matrix_world=M;reg(q,m,smooth=False)
text('THESE MEN ARE DEAF',MB,2.32,.235,'white')
for i,m in enumerate(('linen','fabric','coral')):mv(slab(sq(.15,.20,6,16),0,.07,m,.025,1),X0+.30,-2.2,.475+.075*i,.05*i)
lathe(fillet([(0,0),(.13,0),(.17,.26),(.155,.26),(.12,.03)],.02),'brass',(X0+.32,.78,.475),n=20)
# round windows on the Earth side of the vault wall, brass rings
# lockers in walnut with brass
for i in range(9):
    x=X0+1.75+i*.62
    if x>X1-.9:break
    box(x,x+.60,Y0,Y0+.45,.12,1.98,'walnut',.012);box(x+.06,x+.54,Y0+.445,Y0+.462,.20,1.90,'oak',.01);lathe([(0,-.02),(.022,-.02),(.022,.02),(0,.02)],'brass',(x+.48,Y0+.47,1.06),n=10);box(x+.22,x+.38,Y0+.46,Y0+.468,1.66,1.72,'brass',0)
box(X0+1.72,X0+1.75+8*.62+.6,Y0,Y0+.47,0,.12,'ink',.0);box(X0+1.70,X0+1.77+8*.62+.6,Y0,Y0+.50,1.98,2.04,'brass',.01)
# showers: three arched, tiled bays with timber half doors
def archwall(xc,hw,a,spring,H_,y,th,m):
    pts=[(-hw,0),(-a,0)]+[(-a*cos(t),spring+a*sin(t)) for t in np.linspace(0,pi,17)]+[(a,0),(hw,0),(hw,H_),(-hw,H_)];o=slab(pts,0,th,m,0);o.matrix_world=Matrix.Translation((xc,y,0))@Matrix.Rotation(pi/2,4,'X')
    fr=[Vector((xc-a,y-th-.01,.0))]+[Vector((xc-a*cos(t),y-th-.01,spring+a*sin(t))) for t in np.linspace(0,pi,17)]+[Vector((xc+a,y-th-.01,0))];tube(fr,.022,'brass',8)
YS=Y1-1.15;SX=(-16.45,-14.85,-13.25)
for x in SX:archwall(x,.80,.60,1.62,BH,YS,.12,'zell')
box(-12.45,-12.33,YS-.12,Y1,0,BH,'zell',0)
for x in(-15.65,-14.05):box(x-.05,x+.05,YS,Y1,0,BH,'zell',0)
r=np.random.default_rng(3)
def puffs(x,y,z,s,k):
    for q in range(k):o=lathe([(0,-1)]+[(sin(t),-cos(t)) for t in np.linspace(.3,2.84,9)]+[(0,1)],'puff',(0,0,0),n=20);w=s*r.uniform(.55,1.);o.matrix_world=Matrix.Translation((x+r.uniform(-1.6,1.6)*s,y+r.uniform(-.7,.7)*s,z+r.uniform(-.25,.45)*s))@Matrix.Scale(w,4)
for x in SX:
    box(x-.58,x+.58,YS-.09,YS-.05,.42,1.30,'oak',.012);box(x-.58,x+.58,YS-.10,YS-.04,1.27,1.31,'brass',.005);tube([(x,Y1-.02,1.3),(x,Y1-.05,2.10),(x,Y1-.22,2.22),(x,Y1-.40,2.18)],.014,'brass',8);lathe([(0,.05),(.02,.05),(.13,.0),(.13,-.015),(0,-.015)],'brass',(x,Y1-.42,2.14),n=18)
    for k in range(9):a=k*2.4;q=.02+.03*(k/9)**.5*3;xx,yy=x+cos(a)*q,Y1-.42+sin(a)*q;tube([(xx,yy,2.12),(xx+cos(a)*.05,yy+sin(a)*.05,1.72)],.005,'water',4)
    puffs(x-.1,YS+.25,.20,.20,6);puffs(x+.36,YS+.35,1.95,.12,4)
showerer(T_(SX[0],Y1-.55,0,pi+.2),'skin3','walnut',1.12,None,.24,True,.98);showerer(T_(SX[1],Y1-.55,0,pi+.5),'skin2','ink',.92,'coral',.13,False,1.0,0);showerer(T_(SX[2],Y1-.55,0,pi-.3),'skin','white',1.0,None,.17,True,.92)
# lanterns, a palm, and rolled towels by the pool
for x,y,z in((PXA+.2,YM-.2,2.75),(PXA+1.35,YM+.15,2.55),(PXB-.2,YM-.2,2.75)):lathe([(sin(t)*.13,-cos(t)*.17) for t in np.linspace(0,pi,13)],'globe',(x,y,z),n=18);lathe([(0,.15),(.06,.15),(.04,.20),(0,.22)],'brass',(x,y,z),n=14);tube([(x,y,z+.2),(x,y,3.65)],.005,'brass',5)
pot(-10.55,1.75,.36,.44,'stone');leafy(-10.55,1.75,.36,20,.95,.10,.55,61);pot(X0+.55,-3.1,.26,.34,'stone');leafy(X0+.55,-3.1,.3,16,.62,.07,.35,63)
for i in range(3):o=lathe([(0,-.2),(.055,-.2),(.06,-.18),(.06,.18),(.055,.2),(0,.2)],['linen','coral','linen'][i],n=16);o.matrix_world=Matrix.Translation((PXB+.12,PYA+.25+.0,.22+.0))@Matrix.Translation((0,[0,.125,.062][i],[0,0,.105][i]))@Matrix.Rotation(pi/2,4,'Y')
# the door: timber with a round window, and the lamp that calls instead of a knock
o=box(0,.96,-.03,.03,.02,2.33,'walnut',.012);mv(o,X1+.12,-1.93,0,rad(-10));o=lathe([(.22,-.045),(.28,-.045),(.28,.045),(.22,.045),(.22,-.045)],'brass',n=28);o.matrix_world=T_(X1+.12,-1.93,0,rad(-10))@Matrix.Translation((.48,0,1.55))@Matrix.Rotation(pi/2,4,'X')
lathe([(0,0),(.09,0),(.09,.10),(.05,.16),(0,.17)],'coral',(-9.6,-.95,2.1))

# ================= the escape pod: a padded timber cabin =================
dock=rad(98);PX,PY=P(12.9,dock);V=[];F=[];k=24
for q in(8.3,10.95):
    for i in range(k):t=2*pi*i/k;c=Vector((*P(q,dock),1.14));V.append(c+Vector((cos(dock),-sin(dock),0))*cos(t)*1.15+Vector((0,0,sin(t)*1.2)))
F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)];reg(new('dock',V,F),'plaster');arc(8.3,10.95,dock-.08,dock+.08,-.06,0,'oak',.0,cap=False)
SPH=1.95;PC_=Vector((PX,PY,1.25))
for i in range(14):t=2*pi*(i+.5)/14;tube([PC_+Vector((cos(t)*SPH*sin(u),sin(t)*SPH*sin(u),SPH*cos(u))) for u in np.linspace(.42,pi-.6,14)],.042,'oak',8)
for z,m in((1.25+.95,'brass'),(1.25-.50,'walnut')):q=math.sqrt(SPH**2-(z-1.25)**2);h=.03 if m=='brass' else .10;lathe([(q-.05,-h),(q+.05,-h),(q+.05,h),(q-.05,h),(q-.05,-h)],m,(PX,PY,z),n=48)
lathe(fillet([(0,-.66),(.9,-.55),(1.66,.0),(1.64,.06),(0,.06)],.05),'plaster',(PX,PY,.02),n=44);lathe([(1.5,.0),(0,.0)],'oak',(PX,PY,.085),n=40);lathe(fillet([(0,2.90),(.80,2.84),(.86,2.96),(.6,3.15),(0,3.25)],.03),'walnut',(PX,PY,0),n=36);lathe([(.55,0),(.60,0)],'glow',(PX,PY,2.835),n=36)
for a0,a1 in((-75,75),(105,150),(210,255)):
    mv(arc(.92,1.56,rad(a0),rad(a1),.09,.30,'walnut',.03),PX,PY);mv(arc(.88,1.56,rad(a0),rad(a1),.30,.50,'velvet',.08,seg=4),PX,PY)
for a,m in((-55,'coral'),(-40,'linen'),(48,'linen')):o=pillow(.21,.10,m,8);x,y=P(1.38,rad(a));o.matrix_world=Matrix.Translation((PX+x,PY+y,.70))@Euler((rad(-16),0,-rad(a))).to_matrix().to_4x4()
lathe(fillet([(0,0),(.16,0),(.05,.05),(.05,.42),(.34,.46),(.35,.49),(.33,.50),(0,.50)],.02),'brass',(PX,PY,.09),n=28);lathe([(sin(t)*.09,-cos(t)*.09) for t in np.linspace(0,pi,11)],'globe',(PX,PY,.68),n=16)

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
    q=new('board',[(-BW/2,-BD/2,.872),(BW/2,-BD/2,.872),(BW/2,BD/2,.876),(-BW/2,BD/2,.872)],[(0,1,2,3)]);u=q.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',w) for i,w in enumerate(((0,0),(1,0),(1,1),(0,1)))];m=bpy.data.materials.new('board');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/tmp/bld/board.png');m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']);q.data.materials.append(m)
except Exception as e:print('board',e)
# ---- light and cameras ----
sd=Vector((-.62,.30,.52)).normalized();su=bpy.data.lights.new('sun','SUN');su.energy=5.;su.color=(1,.93,.82);su.angle=.02;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
for p,e,c,q in(((0,-.6,4.9),330,(1,.86,.70),1.3),((-4.6,-3.7,3.1),70,(1,.74,.46),.3),((4.9,-3.6,3.2),60,(1,.74,.46),.3),(tuple(P(7.0,pi))+(2.7,),30,(.80,.95,1),.9),((0,1.6,-1.2),60,(.45,.68,1),1.5),((0,5.4,3.7),110,(.80,.88,1),1.5),((PXA+1.3,YM,2.35),75,(1,.76,.50),.35),((-16.6,-.8,2.9),26,(1,.80,.58),.4),((SX[1],YS+.5,2.1),14,(1,.88,.75),.3),((PX,PY,2.6),20,(1,.75,.5),.3)):l=bpy.data.lights.new('l','POINT') if 0 else bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=95;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],v.inputs['Vector']);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.055;mr.inputs[2].default_value=.02;mr.inputs[3].default_value=.0;mr.inputs[4].default_value=1.6;L.new(v.outputs['Distance'],mr.inputs[0]);ad=N.new('ShaderNodeMix');ad.data_type='RGBA';L.new(mr.outputs[0],ad.inputs[0]);ad.inputs[6].default_value=(.006,.010,.022,1);ad.inputs[7].default_value=(1,.96,.9,1);L.new(ad.outputs[2],N['Background'].inputs[0])
S.render.engine='CYCLES';S.cycles.max_bounces=5;S.cycles.sample_clamp_indirect=2.;S.cycles.use_denoising=True;S.cycles.samples=20;S.render.resolution_x,S.render.resolution_y=1120,630;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=600
CAM=(((2.5,-5.3,1.85),(-.9,2.6,1.40),98),((.35,-3.65,1.68),(0,1.6,.55),84),((-10.2,-2.35,1.72),(-15.2,.1,1.32),88),((-13.9,-.95,1.30),(-17.6,-.75,1.50),58),((10,-21,15),(-2.6,1.5,-1.5),58),((PX+.55,PY-1.35,1.62),(PX-.5,PY+3,.95),92),((-1.2,2.9,1.7),(-1.0,-8,1.75),96))
tr=sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons);print('ROUGH TRIS',tr)
if len(sys.argv)>3: # python station.py view 3 man : the old man alone, thinned out, for the cheap movement test; the room is rendered without him but with his shadow
    import json;CAM=CAM[:3]+(((-14.4,-1.0,1.35),(-17.6,-.75,1.22),62),)+CAM[4:]
    dg=bpy.context.evaluated_depsgraph_get();out=[];inv=MAN.inverted();nt_=0
    for o in MANO:
        n0=len(o.data.polygons);mn=o.data.materials[0].name;q=o.modifiers.new('d','DECIMATE');q.ratio=min(1,{'ink':90,'coral':120}.get(mn,520 if mn=='white' and n0>9000 else 1500 if n0>30000 else 420 if n0>5000 else 110)/n0);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(inv@o.matrix_world);me.calc_loop_triangles();cl=MATS[mn].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        nm=[v.normal for v in me.vertices];out.append({'m':mn,'c':[round(x,4) for x in cl[:3]],'p':[round(x,4) for v in me.vertices for x in v.co],'n':[round(x,3) for v in nm for x in v],'i':[i for t in me.loop_triangles for i in t.vertices]});nt_+=len(me.loop_triangles);o.visible_camera=False
    json.dump({'parts':out,'cam':[list(inv@Vector(CAM[3][0])),list(inv@Vector(CAM[3][1])),CAM[3][2]]},open('/tmp/bld/out/man.json','w'));print('MAN TRIS',nt_,[ (p['m'],len(p['i'])//3) for p in out])
for i in map(int,sys.argv[2].split(',')):
    e,a,f=CAM[i];co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler()
    for o in OUTER:o.hide_render=i!=4
    S.render.filepath='/tmp/bld/out/s%d.png'%i;bpy.ops.render.render(write_still=True)
