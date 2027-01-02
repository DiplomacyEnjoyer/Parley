# The night pool as a room one can walk into: a light model and its light, for ../wheel_pool.js.  Run by wheelone_views.py:
#   BAKEPOOL=2048 SPP=192 POOL=night ROUND=4 GATE=0 VIEW=pool python wheelone.py     -> ../wheel_pool.json, ../wheel_pool.jpg   (BAKEPOOL=512 SPP=8 for a quick look)
# Shapes come from the same numbers as the pictures (wheelpool.py, wheelfour.py); the tiles, stars, water and highlights are drawn by the page.
import base64
bpy.context.view_layer.update();PX=int(os.environ['BAKEPOOL']);before=set(OBJ)
SRC=[]
def suited():
    k=len(OBJ);suit(I4,'p4');bpy.context.view_layer.update()
    for o in OBJ[k:]:
        if o.type=='MESH' and len(o.data.polygons)>30:
            import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);b.to_mesh(o.data);b.free();m=o.modifiers.new('d','DECIMATE');m.ratio=max(.08,12/len(o.data.polygons))
    F=Tr(2.6,17.2,-3.4)@Rz(150)@Ry(16)@Rx(-12);[setattr(o,'matrix_world',F@o.matrix_world) for o in OBJ[k:]];tube(curve([tuple(F@Vector((0,-.3,1.1))),(4.6,19.5,-1.5),(8.5,17,2.0),(10,9,5)],4),.018,'towelw',3)
A0,A1,AH,YA,YB,LX,LY,DX=-5.85,-.55,-2.35,-5.10,-6.28,2.15,-7.0,1.0;NICHE=(.1,2.6,-5.2,-1.45);SHOWER=(-4.35,1.75);WAX=[(-3.72,2.35,.20),(-3.95,2.42,.11),(-5.0,2.38,.26),(-3.75,.36,.17)]
ring_=lambda M,r,z,t,m,n=28,k=4:put(tube([(r*cos(a),r*sin(a),z) for a in np.linspace(0,2*pi,n+1)],t,m,k),M)
def globe(x,y,z,r=.12,m='gas',top=None):  # leaner than in the pictures
    lathe([(sin(t)*r,-cos(t)*r) for t in np.linspace(0,pi,6)],m,(x,y,z),n=8);lathe([(r*.45,r*.85),(0,r*1.4)],'brass',(x,y,z),n=6)
    if top:tube([(x,y,z+r),(x,y,top)],.012,'brass',3)
def room_():
    f=[p for p in plan_(.80,11) if p[1]>=3.5];a=f[0][0];x0,x1,y0,y1=SEC_;R=[(a,-5.0),(a,-1.0)]+f+[(-a,y1)]
    wall_(R,ZP,-.44,'Pw');wall_([(-a,y1),(x1,y1)],ZP,-.44,'Pw');wall_([(x1,y0),(-a,y0),(-a,-5.0),(a,-5.0)],ZP,-.44,'Pw')
    full=R+[(x1,y1),(x1,y0),(-a,y0),(-a,-5.0)];PO=[(1.3+3.75*cos(t),4.0+3.75*sin(t)) for t in np.linspace(0,2*pi,41)[:-1]];PB=[(1.3+3.45*cos(t),4.0+3.45*sin(t)) for t in np.linspace(0,2*pi,41)[:-1]];n=40
    sheet_([full,PO],ZP,'Pf');st=[(SX0+.005,SY0),(SX1,SY0),(SX1,SY1),(SX0+.005,SY1)];sheet_([full],-.445,'Pc',False)
    reg(new('basin',[Vector((*p,ZB)) for p in PB]+[Vector((*p,-4.5)) for p in PO]+[Vector((*p,ZP)) for p in PO],[(i+j,(i+1)%n+j,n+(i+1)%n+j,n+i+j) for i in range(n) for j in(0,n)]),'Pp',smooth=False);sheet_([PB],ZB,'Pp')
    L_(Tr(1.3,4.0,ZP),[(3.69,-.07),(3.69,.045),(4.09,.045),(4.09,0)],'goldm',40)
    stp=lambda i:(.1,2.5,.2,1.15+.38*i)
    for i in range(5):u=stp(4-i);B_(I4,*u,ZB,ZP-.24*(5-i),'Pp',bev=0)
    for x in(.1,2.5):tube(curve([(x,-.10,ZP),(x,-.05,ZP+.85),(x,.55,ZP+.80),(x,1.8,ZP-.35),(x,1.95,ZP-.9)],4),.024,'brass',5)
    # the stair: behind the war table, down towards starboard, to a landing behind the back wall; its door stands opposite the window
    STAIR.append(len(OBJ));h=(A1-A0)/21
    for i in range(21):x=A0+h*i;z=-(i+1)*3.9/21;reg(new('st',[Vector(p) for p in((x,YA,z+3.9/21),(x,YB,z+3.9/21),(x,YA,z),(x,YB,z),(x+h,YA,z),(x+h,YB,z))],[(0,2,3,1),(2,4,5,3)]),'stoned',smooth=False)
    for y in(YA,YB):wall_([(A0,y),(AH,y)],-.445,0,'stoned')
    wall_([(AH,YA),(AH,YB)],-.445,0,'stoned');tube([(A0,YB+.07,.95),(A1,YB+.07,-2.95)],.026,'brass',5);rail([(A0,YA+.04,0),(AH+.04,YA+.04,0),(AH+.04,YB-.04,0),(A0,YB-.04,0)]);STAIR.append(len(OBJ))
    wall_([(A0,YA),(LX,YA)],ZP,-.44,'Pw');wall_([(A0,YB),(A1,YB),(A1,LY),(LX,LY),(LX,YA)],ZP,-.44,'Pw');sheet_([[(A1-.02,LY),(LX,LY),(LX,YA),(A1-.02,YA)]],ZP,'Pf')
    sheet_([[(AH,YB),(A1,YB),(A1,YA),(AH,YA)]],-.445,'Pc',False);sheet_([[(A1,LY),(LX,LY),(LX,YA),(A1,YA)]],-.445,'Pc',False);globe(LX-.45,LY+.4,-1.1,.11,top=-.44)
    wall_([(XS+.16,front(XS,.80)[0].y+.05),(XS+.16,y1)],ZP,-.44,'Pw')
    Q=Tr(DX,-5.05,DZ)@Rz(-90)@Ry(90);L_(Q,[(1.06,-.06),(1.06,.06)],'goldm',32);[ring_(Q,1.09,z,.055,'goldm') for z in(-.07,.07)]
    # a niche in the dark stone, and in it a man who showers by candlelight
    n0,n1,nx,nz=NICHE
    wall_([(x1,y0),(x1,n0)],ZP,-.44,'stoned');wall_([(x1,n1),(x1,y1)],ZP,-.44,'stoned');wall_([(x1,n0),(x1,n1)],nz,-.44,'stoned')
    wall_([(x1,n0),(nx,n0),(nx,n1),(x1,n1)],ZP,nz,'Pw');sheet_([[(x1,n0),(x1,n1),(nx,n1),(nx,n0)]],nz,'stoned',False)
    tube([(x1+.01,n0,ZP),(x1+.01,n0,nz),(x1+.01,n1,nz),(x1+.01,n1,ZP)],.035,'goldm',5);B_(I4,x1-.05,x1+.05,n0,n1,ZP,ZP+.02,'goldm',bev=0)
    yS=SHOWER[1];tube(curve([(nx+.05,yS,-2.9),(nx+.08,yS,-1.95),(nx+.35,yS,-1.62),(SHOWER[0],yS,-1.64)],3),.022,'brass',5);L_(Tr(SHOWER[0],yS,-1.72),[(.02,.07),(.14,.0),(.14,-.02),(0,-.02)],'brass',12)
    for x,y,t_ in WAX:L_(Tr(x,y,ZP),[(.055,0),(.055,t_),(0,t_)],'towelw',7);L_(Tr(x,y,ZP+t_+.01),[(0,0),(.02,.03),(0,.11)],'flamep',5)
    # the long window
    for w in WINS:
        c,r,hw=w[1],w[3],w[4];o=[(c[0]+hw+r*cos(t),c[2]+r*sin(t)) for t in np.linspace(-pi/2,pi/2,11)]+[(c[0]-hw-r*cos(t),c[2]-r*sin(t)) for t in np.linspace(-pi/2,pi/2,11)];I=[];J=[]
        for k in range(len(o)):
            p,q=o[k],o[(k+1)%len(o)];m=3 if abs(p[0]-q[0])>1 else 1
            for j in range(m):x=p[0]+(q[0]-p[0])*j/m;z=p[1]+(q[1]-p[1])*j/m;I.append(Vector((*front(x,.86)[0][:2],z)));J.append(Vector((*front(x,-.02)[0][:2],z)))
        loft([[a_,b] for a_,b in zip(I,J)],'copperd',True);tube(I+[I[0]],.085,'goldm',6);tube(J+[J[0]],.11,'copperd',4)
    # the shower corner, bench, towels, loungers, lamps, candles
    for a_,b,c,d in((-5.05,-3.6,-1.50,-1.08),(4.5,6.1,-4.75,-4.3)):B_(I4,a_,b,c,d,ZP+.40,ZP+.47,'cedar',bev=0);[B_(I4,u,u+.07,c+.04,d-.04,ZP,ZP+.40,'cedar2',bev=0) for u in(a_+.1,b-.17)]
    for u in(-4.9,-4.4,-3.9):L_(Tr(u,-1.09,-3.12)@Matrix.Diagonal((1,.42,1,1)),[(.22,0),(.19,.35),(.15,.65),(.16,.84),(.05,.95),(0,.95)],'towelw',8)
    globe(-5.6,-3.1,-.95,.12,top=-.44);[(tube([(x,-4.85,ZP),(x,-4.85,ZP+1.7)],.02,'goldm',5),globe(x,-4.85,-2.1,.12)) for x in(-2.75,5.3)];[lounger(Tr(6.55,y,ZP)) for y in(-1.0,5.0)]
    for t in np.linspace(0,2*pi,13)[:-1]:
        x,y=1.3+5.0*cos(t),4.0+5.0*sin(t)
        if -2.9<x<6.9 and y<8.2:CAND.append((x,y));L_(Tr(x,y,ZP),[(.07,0),(.07,.16),(0,.16)],'towelw',8);L_(Tr(x,y,ZP+.17),[(0,0),(.02,.03),(0,.11)],'flamep',6)
    for t in np.linspace(.2,2*pi+.2,9)[:-1]:L_(aimz((1.3+3.70*cos(t),4.0+3.70*sin(t),-4.45),(-cos(t),-sin(t),.35)),[(.13,0),(.13,.02),(0,.02)],'aqua',10)
def hull_():
    lv=[(0,0),(.0,-1.15),(.06,-1.9),(.30,-3.0),(.9,-4.1),(2.1,-5.0),(4.2,-5.6),(6.6,-5.85)];Q=[[Vector((x,y,z)) for x,y in plan_(d,8)] for d,z in lv];n=len(Q[0]);reg(new('bargeb',[p for r in Q for p in r],[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(lv)-1) for j in range(n)]),'hull')
    b=[(A0-.1,YA),(A0-.1,YB-.1),(A1-.1,YB-.1),(A1-.1,LY-.1),(LX+.1,LY-.1),(LX+.1,YA)];wall_(b,-4.05,-.42,'hull');sheet_([b],-4.05,'hull',False)  # round the stair, seen from the other halls
CAND=[];STAIR=[];k0=len(OBJ);room_();suited();k1=len(OBJ);hull_();DOORK=len(OBJ)
D=Tr(DX,-4.86,DZ)@Rz(-90)@Ry(90);c_=lambda r,x=0,n=32:[(x+r*cos(t),r*sin(t)) for t in np.linspace(0,2*pi,n+1)[:-1]]
[put(sheet_([c_(1.03),c_(.31,-.50,18)[::-1]],z,'copperd',z>0),D) for z in(-.04,.04)];ring_(D,1.03,0,.045,'copperd');put(tube([(-.50+.31*cos(t),.31*sin(t),0) for t in np.linspace(0,2*pi,19)],.055,'goldm',5),D);[ring_(D,.98,z,.022,'goldm',24,3) for z in(-.045,.045)]
mine=OBJ[k0:];bpy.context.view_layer.update()
# ---- what each surface is: [kind, colour, gloss]. Kinds: 0 plain, 1 wall tiles, 2 floor tiles, 3 pool tiles, 4 ceiling with stars, 5 metal, 6 shines by itself
def col(n):return list(MATS[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
KIND={'Pw':1,'Pf':2,'Pp':3,'Pc':4,'goldm':5,'brass':5,'copperd':5,'flamep':6,'aqua':6,'gas':6}
ALB={'Pw':(.018,.03,.06),'Pf':(.03,.032,.045),'Pp':(.02,.10,.20),'Pc':(.012,.018,.045),'goldm':(.35,.22,.08),'brass':(.35,.24,.10),'copperd':(.25,.12,.06),'aqua':(.5,.9,1)}
MOVE={(-6.5,9.6,-1.3):(1.7,-6.55,-1.3),(-2.5,1.35,-1.0):(-4.9,2.15,-3.25),(4.8,-4.5,-2.0):(5.3,-4.5,-2.0),(-2.2,-4.5,-2.0):(-2.75,-4.5,-2.0),(1.1,-3.6,-1.1):(-1.4,-3.6,-1.1)}
for o in C.objects:
    if o.type=='LIGHT':
        for a_,b_ in MOVE.items():
            if (o.location-Vector(a_)).length<.06:o.location=b_;print('moved',a_,b_)
            if a_[1]==1.35 and (o.location-Vector(b_)).length<.01:o.data.energy=7*LK;o.data.color=(1,.60,.26);o.data.shadow_soft_size=.1
for i,(p,e,c,q) in enumerate(LIGHTS):
    for a_,b_ in MOVE.items():
        if (Vector(p)-Vector(a_)).length<.06:LIGHTS[i]=(b_,7,(1,.60,.26),.1) if a_[1]==1.35 else (b_,e,c,q)
light((-3.8,2.2,-3.3),5,(1,.60,.26),.08)
for p_,e_ in(((-3.3,-5.69,-.5),15),((.3,-6.3,-1.2),8)):  # a little more light on the stair than in the pictures, for the feet
    l=bpy.data.lights.new('l','POINT');l.energy=e_*LK;l.color=(1,.70,.40);l.shadow_soft_size=.15;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p_
for o in C.objects:
    if o.type=='MESH' and o not in mine:o.hide_render=True
    if o.type=='LIGHT' and o.data.type=='SUN':o.hide_render=True
dg=bpy.context.evaluated_depsgraph_get();V=[];Fc=[];NM=[];MT=[];SM=[];OW=[];names=sorted({o.data.materials[0].name.split('.')[0] for o in mine});GR=[]
for i,o in enumerate(mine):
    e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();b=len(V);V+=[tuple(o.matrix_world@v.co) for v in m.vertices];mn=next(k for k,v in MATS.items() if v==o.data.materials[0]);sm=len(m.polygons) and any(p.use_smooth for p in m.polygons);flip=o.matrix_world.determinant()<0
    for p in m.polygons:Fc.append([b+v for v in(p.vertices[::-1] if flip else p.vertices)]);MT.append(mn);SM.append(p.use_smooth);OW.append(i);GR.append(2 if k0+i>=DOORK else 1 if k0+i>=k1 else 3 if STAIR[0]<=k0+i<STAIR[1] else 0)
    e.to_mesh_clear();o.hide_render=True;o.hide_viewport=True
# every face looks to its open side: rays from both sides, the longer way wins
from mathutils.bvhtree import BVHTree
V=[Vector(v) for v in V];bv=BVHTree.FromPolygons(V,Fc);rg=np.random.default_rng(3);RD=[Vector(v).normalized() for v in rg.normal(size=(14,3))];turned_=0
vote={}
for i,f in enumerate(Fc):
    a_,b_,c_=V[f[0]],V[f[1]],V[f[2]];nn=(b_-a_).cross(c_-a_);ar=nn.length
    if ar<1e-9 or GR[i]==1:continue
    nn.normalize();m_=sum((V[j] for j in f),Vector())/len(f);w_=vote.setdefault(OW[i],[0,0])
    for s_ in(0,1):
        for d_ in RD:d2=d_ if d_.dot(nn)*(1-2*s_)>0 else -d_;h_=bv.ray_cast(m_+nn*(1-2*s_)*.0015,d2,40.);w_[s_]+=ar*(min(h_[3],4.) if h_[0] else .3)
for i,f in enumerate(Fc):  # all faces of a piece turn together
    if OW[i] in vote and vote[OW[i]][1]>vote[OW[i]][0]:Fc[i]=f[::-1];turned_+=1
print('turned',turned_)
me=bpy.data.meshes.new('pool');me.from_pydata(V,[],Fc);nm=sorted(set(MT));print('materials',nm)
for n in nm:
    q=bpy.data.materials.new('b_'+n);q.use_nodes=True;P=q.node_tree.nodes['Principled BSDF'];P.inputs['Base Color'].default_value=(*ALB.get(n,col(n)),1);P.inputs['Roughness'].default_value=.9
    if KIND.get(n)==6:P.inputs['Emission Strength'].default_value=0
    if n in('Pw','hull'):  # the same openings as in the pictures
        pass
    me.materials.append(q)
for p,m,s in zip(me.polygons,MT,SM):p.material_index=nm.index(m);p.use_smooth=s
po=bpy.data.objects.new('pool',me);C.objects.link(po)
# openings: the faces there are cut for real for the light only, by making them see-through
for n,W_ in(('Pw',WINS+[('o',(DX,-5.05,DZ),(0,1,0),1.06,.4)]),('hull',WINS)):
    if n in nm:MATS['b_'+n]=me.materials[nm.index(n)];pierce('b_'+n,'c_'+n,W_);me.materials[nm.index(n)]=MATS['c_'+n]
lid=bpy.data.meshes.new('lid');lid.from_pydata([(-9,-9,5),(5,-9,5),(5,-3,5),(-9,-3,5)],[],[(0,1,2,3)]);lo=bpy.data.objects.new('lid',lid);C.objects.link(lo)
print('TRI pool',sum(len(f)-2 for f in Fc),'hull',sum(len(f)-2 for f,g in zip(Fc,GR) if g==1),'door',sum(len(f)-2 for f,g in zip(Fc,GR) if g==2),flush=True)
bpy.context.view_layer.objects.active=po;bpy.ops.object.select_all(action='DESELECT');po.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=rad(50),island_margin=0);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
for p in me.polygons:  # the hull needs no light of its own
    if GR[p.index]==1:
        for l in p.loop_indices:me.uv_layers.active.data[l].uv=(.5+(me.uv_layers.active.data[l].uv.x-.5)*.02,.5+(me.uv_layers.active.data[l].uv.y-.5)*.02)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=3/2048,margin_method='FRACTION',shape_method='AABB',rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('bake',PX,PX,float_buffer=True,alpha=True)
for m in me.materials:t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;m.node_tree.nodes.active=t
S.render.engine='CYCLES';S.cycles.samples=int(os.environ.get('SPP',64));S.cycles.max_bounces=5;S.render.bake.use_pass_color=False;S.render.bake.use_pass_direct=S.render.bake.use_pass_indirect=True;S.render.bake.margin=6;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'});print('baked',flush=True)
a=np.empty(PX*PX*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(PX,PX,4)[::-1][...,:3].copy()
import oidn,ctypes,glob
def dn(a):
    lib=ctypes.CDLL(glob.glob(os.path.dirname(oidn.__file__)+'/lib.linux.x64/libOpenImageDenoise*')[0]);lib.oidnSetFilter1b.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool];a=np.ascontiguousarray(a);r=np.zeros_like(a);d=oidn.NewDevice();oidn.CommitDevice(d);f=oidn.NewFilter(d,'RT');oidn.SetSharedFilterImage(f,'color',a,oidn.FORMAT_FLOAT3,PX,PX);oidn.SetSharedFilterImage(f,'output',r,oidn.FORMAT_FLOAT3,PX,PX);lib.oidnSetFilter1b(f,b'hdr',True);oidn.CommitFilter(f);oidn.ExecuteFilter(f);print('dn',oidn.GetDeviceError(d));return r
a=dn(a);print('light',np.percentile(a,[5,50,95,99.5]).round(4));from PIL import Image
OUTD=os.path.join(HERE,'..');Image.fromarray((np.sqrt(np.clip(a,0,16)/16)*255+.5).astype(np.uint8)).save(OUTD+'/wheel_pool.jpg',quality=90,subsampling=0)
# ---- the file: three pieces (room, hull, door); corners in 1/1600 m, the page's axes (x, height, -y)
me.calc_loop_triangles();uv=me.uv_layers.active.data;cn=me.corner_normals;blob=b'';parts={}
for g,name in enumerate(('room','hull','door','stair')):
    key={};P_=[];I_=[]
    for t in me.loop_triangles:
        if GR[t.polygon_index]!=g:continue
        mn=MT[t.polygon_index]
        for l,v in zip(t.loops,t.vertices):
            c=me.vertices[v].co;n=cn[l].vector;u=uv[l].uv;q=(round(c.x*1600),round(c.z*1600),round(-c.y*1600),round(n.x*127),round(n.z*127),round(-n.y*127),round(u.x*65535),round((1-u.y)*65535),mn)
            if q not in key:key[q]=len(P_);P_.append(q)
            I_.append(key[q])
    A=np.array([p[:8] for p in P_]);cc=lambda m:[round(255*min(1,max(0,v))**.5) for v in col(m)];B=np.array([cc(p[8])+[KIND.get(p[8],0)*30+(1 if p[8] in('stoned','flamep') else 0)] for p in P_]);q={}
    for k,d in(('p',A[:,:3].astype(np.int16)),('nr',np.c_[A[:,3:6],A[:,0]*0].astype(np.int8)),('u',A[:,6:8].clip(0,65535).astype(np.uint16)),('c',B.astype(np.uint8)),('i',np.array(I_,np.uint16))):
        if k=='p':d=np.c_[d,d[:,0]*0].astype(np.int16)
        blob+=b'\0'*(-len(blob)%4);q[k]=len(blob);blob+=d.tobytes()
    parts[name]=dict(n=len(P_),t=len(I_)//3,**q);print(name,parts[name])
Ls=[[*(round(v,2) for v in(p[0],p[2],-p[1])),round(e,1),*c] for p,e,c,q in LIGHTS if p[2]<-.3 and abs(p[0])<8 and -7<p[1]<12]
json.dump(dict(parts=parts,top=16,lights=Ls,candles=[[round(float(x),2),round(float(y),2)] for x,y in CAND],outline=[[round(float(v),3) for v in p] for p in plan_(.80,11) if p[1]>=3.5],bin=base64.b64encode(blob).decode()),open(OUTD+'/wheel_pool.json','w'));print('lights',len(Ls),Ls)
if os.environ.get('SEE'):po.hide_render=False
