# Four ways to make the airship as grand and as wide as the villa and the Iron Wheel. Cheap test pictures for the owner to choose from (28 Dec); nothing here is a finished model.
# TAKE=nave|hull|garden|drum VIEW=main,bath,outside [SPP=24] [SIZE=1280] python grand.py view     Setup as for ship.py. Metres; +Y is the nose, +X starboard; the war table stands at the origin.
#   nave    a glasshouse as long as a railway station, hung under the hull
#   hull    the hall is the inside of the hull itself, and the whole nose is glass
#   garden  two hulls carry a park in the open air between them
#   drum    a round hall like an opera house; the table stands on an island over the war
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));TAKE=os.environ.get('TAKE','nave');VIEWS=os.environ.get('VIEW','main,bath,outside').split(',');os.environ.setdefault('IT','1')
_ship=open(os.path.join(HERE,'ship.py')).read();TAKE_=TAKE;_f=os.path.join(HERE,'ship.py');__file__=_f;exec(compile(_ship[:_ship.index('# ================================================================ sizes')],'ship.py','exec'));TAKE=TAKE_;VIEWS=os.environ.get('VIEW','main,bath,outside').split(',')
if IT:ps_=ps_it
# ---------------------------------------------------------------- materials and shapes they share
mat('ironw',(.80,.80,.75),.42);mat('tilew',(.80,.78,.70),.28);mat('tileg',(.10,.30,.25),.25);mat('tileb',(.05,.24,.32),.25);mat('tilet',(.10,.42,.42),.22);mat('grass',(.13,.24,.05),.95);mat('gravel',(.66,.56,.42),.95);mat('stone',(.74,.67,.55),.7);mat('hedge',(.05,.13,.035),.95);mat('gilt',(.72,.50,.18),.32,.0);mat('terra',(.52,.20,.09),.7);mat('rose',(.70,.16,.18),.7);mat('steamy',(.9,.9,.88),.9)
two_sided('amber',(.80,.70,.52),(1,.62,.26),.55);two_sided('hullc',(.82,.80,.73),(1,.80,.52),.20)
def sea_(n,c,sc,k):  # water with small waves
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.06;t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=3;co_=N.new('ShaderNodeNewGeometry');L.new(co_.outputs['Position'],t.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=k;u.inputs['Distance'].default_value=.05;L.new(t.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);MATS[n]=m
sea_('pool',(.05,.42,.42),2.2,.35);sea_('fall',(.45,.80,.86),6.,1.);[setattr(MATS['fall'].node_tree.nodes['Principled BSDF'].inputs[k],'default_value',v) for k,v in(('Transmission Weight',.6),('Roughness',.15))]
def chequer(x0,x1,y0,y1,s,a,b,ok=lambda x,y:True,z=.0,turn=0):  # floor tiles in two colours
    c_,s_=cos(rad(turn)),sin(rad(turn));q=max(abs(v) for v in(x0,x1,y0,y1))*1.5 if turn else 0;R0,R1=((-q,q),(-q,q)) if turn else((x0,x1),(y0,y1));VV={0:[],1:[]};FF={0:[],1:[]}
    for i in range(int((R0[1]-R0[0])/s)+1):
        for j in range(int((R1[1]-R1[0])/s)+1):
            u,v=R0[0]+i*s,R1[0]+j*s;P_=[(u+p,v+r) for p,r in((0,0),(s,0),(s,s),(0,s))];P_=[(x*c_-y*s_,x*s_+y*c_) for x,y in P_];mx,my=sum(p[0] for p in P_)/4,sum(p[1] for p in P_)/4
            if not(x0<=mx<=x1 and y0<=my<=y1 and ok(mx,my)):continue
            k=(i+j)%2;n=len(VV[k]);VV[k]+=[(*p,z) for p in P_];FF[k].append((n,n+1,n+2,n+3))
    for k,m in((0,a),(1,b)):VV[k] and reg(new('tiles',VV[k],FF[k]),m,smooth=False)
def girder(A,B,r=.05,m='ironw',step=1):  # a light curved girder between two lines of points
    tube(A,r,m,6);tube(B,r,m,6)
    for i in range(0,len(A)-1,step):p,q=(A[i],B[min(i+step,len(B)-1)]) if (i//step)%2 else (B[i],A[min(i+step,len(A)-1)]);tube([p,q],r*.5,m,4)
def column(x,y,z0,z1,m='ironw',r=.09):L_(Tr(x,y,z0),[(r*2.2,0),(r*2.2,.10),(r*1.4,.22),(r,.30),(r*.9,z1-z0-.55),(r*1.3,z1-z0-.45),(r*2.4,z1-z0-.12),(r*2.6,z1-z0)],m,12)
def balus(pts,z,m='ironw',top='smoked',gap=.42,h=1.0):
    pts=[Vector((*p[:2],z)) for p in pts];up=Vector((0,0,h));tube([p+up for p in pts],.045,top,6);tube([p+Vector((0,0,.12)) for p in pts],.018,m,4)
    for a,b in zip(pts,pts[1:]):
        n=max(1,round((b-a).length/gap))
        for i in range(n):
            p=a.lerp(b,i/n);tube([p,p+up],.014,m,4)
            if i%2==0:q=a.lerp(b,min(1,(i+1)/n));tube([p+Vector((0,0,.12)),(p+q)/2+Vector((0,0,.5)),q+Vector((0,0,.12))],.010,m,4)
def garden(x,y,z,k=0,s=1.,pot='terra'):  # a big palm in a tub with green round its foot
    L_(Tr(x,y,z),[(0,0),(.42*s,0),(.55*s,.6*s),(.62*s,.62*s),(.62*s,.72*s),(.50*s,.72*s),(.46*s,.62*s),(0,.62*s)],pot,18);palm(x,y,2.6*s,15,1.7*s,k,z+.55*s);leafy(x,y,z+.62*s,9,.6*s,.10,.2,k*7+3,'leaf2')
def fern(x,y,z,k,s=1.):leafy(x,y,z,12,.85*s,.13,.35,k,['leaf','leaf2','leaf3'][k%3])
def table_(chairs=True):
    slab(sq(BW/2+.42,BD/2+.42,7,72),.79,.885,'smoked',.025,2,hole=sq(BW/2-.008,BD/2-.008,30,72));slab(sq(BW/2+.03,BD/2+.03,30,40),.79,.85,'smoked',0);slab(sq(BW/2+.012,BD/2+.012,30,72),.88,.889,'brass',0,hole=sq(BW/2-.004,BD/2-.004,30,72));ps_(.88);board([(-BW/2,-BD/2,.880),(BW/2,-BD/2,.880),(BW/2,BD/2,.880),(-BW/2,BD/2,.880)])
    for s in(-1,1):
        for t in(-1,1):L_(Tr(s*1.35,t*1.2,0),[(.16,0),(.16,.05),(.06,.12),(.05,.5),(.12,.72),(.16,.80)],'brass',14)
    for x,y,a in((-1.0,-1.80,0),(1.0,-1.80,0),(-1.94,.35,-90),(1.94,-.55,90),(1.94,.75,90),(-.85,1.80,180),(.85,1.80,180)):chairb(At(x,y,0,a)@Tr(0,-.52,0),'smoked','wicker')
def crowd(*L):
    for x,y,z,m in L:person(x,y,z,m)
person0=person
def person(x,y,z,m):person0(x,y,0,m,z)
def ship(R,L,y,z,k=22,m='hullc',m2='silverc',cut=None,bands=15,rr=.10,x=0,n=66):  # the outer hull; cut says which cloth to leave out, returns its radius along y
    hp=[(0,-.5),(.16,-.495),(.42,-.46),(.72,-.38),(.93,-.26),(1,-.10),(1,.08),(.93,.22),(.72,.35),(.40,.45),(.12,.495),(0,.5)];hs=spl([(r*R,q*L) for r,q in hp],6);M=Tr(x,y,z)@Rx(90);o=put(lathe(hs,m,n=n,full=True),M);f=lambda Y:float(np.interp(y-Y,[q[1] for q in hs],[q[0] for q in hs]))
    if cut:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[q for q in bm.faces if cut(M@q.calc_center_median())],context='FACES');bm.to_mesh(o.data);bm.free()
    for i in range(k):a=2*pi*(i+.5)/k;put(_tube([((r+.02)*cos(a),(r+.02)*sin(a),q) for r,q in hs[2:-3:2]],rr,m2,4),M)
    for Y in np.linspace(y+.47*L,y-.47*L,bands):r=f(Y)+.02;_tube([(x+r*sin(t),Y,z-r*cos(t)) for t in np.linspace(0,2*pi,65)],rr*1.2,m2,4)
    for i in range(4):
        s=R*.95;V=[(-.2,s*.9,0),(-.2,-s*.7,0),(-.2,-s,s*.5),(-.2,-s*.85,s*.95),(-.2,-s*.2,s*1.0)];V=V+[(-a,b,c) for a,b,c in V];put(reg(new('fin',V,[(4,3,2,1,0),(5,6,7,8,9)]+[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)]),'cream3',smooth=False),Tr(x,y-L*.385,z)@Ry(90*i+(45 if x else 0))@Tr(0,0,R*.36))
    return f
def engine_(x,y,z,to,s=1.4):  # an engine car on struts
    M=Tr(x,y,z)@Rx(90);put(_lathe(spl([(0,-2.9*s),(.5*s,-2.7*s),(1.0*s,-1.9*s),(1.15*s,-.6*s),(1.1*s,.8*s),(.5*s,2.35*s),(0,2.6*s)],4),'silverc',n=22),M);prop(Tr(x,y-3*s,z)@Rx(90),2.4*s)
    for d in(-1.3,1.3):[_tube([(x,y+d*s,z),(to[0],y+d*1.6*s,to[1]+e)],.12*s,'silverc',5) for e in(-1.5,1.5)]
def sign_(M,w=1.35):M=M@Matrix.Scale(w/1.35,4);B_(M,-1.35,1.35,-.27,.27,0,.03,'white2',bev=0);[B_(M,*q,0,.05,'gilt',bev=0) for q in((-1.4,1.4,.27,.32),(-1.4,1.4,-.32,-.27),(-1.4,-1.35,-.27,.27),(1.35,1.4,-.27,.27))];text('THESE MEN ARE DEAF',M@Tr(0,0,.035),.235,'inkb')
def tree(x,y,z,s=1.,k=0,fruit='p7'):  # a clipped orange tree: a cloud of leaves on a trunk
    tube([(x,y,z),(x+.05,y,z+1.2*s),(x,y,z+2.2*s)],.08*s,'bark',7);r_=np.random.default_rng(k+5)
    for i in range(9):a=i*2.4;d=.85*s*(i/9)**.5;e=.5*s*cos(i*1.7);leafy(x+d*cos(a),y+d*sin(a),z+2.7*s+e,16,.75*s,.16,.1,k*11+i,('leaf','leaf3','leaf')[i%3])
    for i in range(11):a=i*2.4;L_(Tr(x+1.1*s*cos(a),y+1.1*s*sin(a),z+2.75*s+.55*s*sin(i*2.1)),[(0,-.08),(.08,0),(0,.08)],fruit,8)
def hedge(a,b,z,w=.34,h=.8):  # a clipped hedge, rounded on top
    a,b=Vector((*a,z)),Vector((*b,z));d=(b-a).normalized();q=Vector((-d.y,d.x,0));o=[(-w,0),(-w,h*.8),(-w*.7,h),(w*.7,h),(w,h*.8),(w,0)];V=[p+q*u+Vector((0,0,v)) for p in(a-d*(w-.03),b+d*(w-.03)) for u,v in o];n=len(o);reg(new('hedge',V,[(n+i,n+i+1,i+1,i) for i in range(n-1)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]),'hedge',smooth=False)
    for i in range(int((b-a).length/.45)+1):p=a+d*.45*i;leafy(p.x,p.y,z+h*.62,7,.40,.12,.1,i,'leaf')
def cabin(x,y,z,a,k,m2='sea'):  # a striped canvas changing tent
    M=At(x,y,z,a);n=16;r=.95
    for c in range(2):
        V=[];F=[]
        for i in range(n):
            if i%2!=c:continue
            p=[(r*cos(2*pi*(i+u)/n),r*sin(2*pi*(i+u)/n)) for u in(0,1)];j=len(V);V+=[(*p[0],0),(*p[1],0),(*p[1],2.1),(*p[0],2.1),(p[1][0]*1.12,p[1][1]*1.12,2.05),(p[0][0]*1.12,p[0][1]*1.12,2.05),(0,0,3.1)];F+=[(j,j+1,j+2,j+3),(j+5,j+4,j+6)]
        put(reg(new('tent',V,F),('sail',m2)[c],smooth=False),M)
    L_(M@Tr(0,0,3.05),[(0,0),(.07,.08),(0,.2)],'gilt',10)
def beam(p,d,r,to):  # a soft shaft of sunlight
    if 'beam' not in MATS:
        m=bpy.data.materials.new('beam');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();ou=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.90,.70,1);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');mx.inputs[0].default_value=.016;L.new(tr.outputs[0],mx.inputs[1]);L.new(em.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],ou.inputs[0]);MATS['beam']=m
    p=Vector(p);d=Vector(d).normalized();q=p+d*((p.z-to)/-d.z);o=tube([p,q],r,'beam',10)
    for k in OBJ[-1:]:k.visible_shadow=False;k.visible_diffuse=False
OUT=[];CAMS={};SUN=(-.62,.30,.52);LAMPS=[]
exec(compile(open(os.path.join(HERE,'grand_ships.py')).read(),'grand_ships.py','exec'))
{'nave':nave,'hull':hull_,'garden':garden_,'drum':drum}[TAKE]()
# ---------------------------------------------------------------- land, sun and pictures: as in ship.py
FIRES=json.load(open('/tmp/bld/sky_it.json' if IT else '/tmp/bld/sky_eu.json'))+([(16.5,39.4),(15.7,40.4),(14.,37.6),(14.9,37.1),(12.9,37.8),(8.9,39.3),(9.2,40.6),(9.6,36.6),(10.3,35.6),(17.6,40.6),(8.3,36.2)] if IT else [])  # a few more in the south, so the war is there on every side
_air=_air.replace("json.load(open('/tmp/bld/'+SKY['pos']))",'FIRES').replace('.30*far','.45*far').replace('1.06*far','1.30*far').replace('r_.uniform(.16,.42)','r_.uniform(.30,.80)')
i=_ship.index('EYE=(0,0,1.6)');j=_ship.index("if VIEWS[0]=='bake':exec");PLAN=False;exec(compile(_ship[i:j],'land.py','exec'))
fr=bpy.data.materials.new('fire');fr.use_nodes=True;fr.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.20,.02,1);fr.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.7
for i,(lo,la) in enumerate(FIRES):
    for k in range(5):p=geo(rad(lo+.05*sin(k*2.4+i)*k**.5),rad(la+.04*cos(k*2.4+i)*k**.5),1);bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=h*(.012-.0015*k),location=p);q=bpy.context.object;q.data.materials.append(fr);q.visible_shadow=False
S.render.engine='CYCLES';S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=16;S.cycles.sample_clamp_indirect=3.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));X=int(os.environ.get('SIZE',1280));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.use_persistent_data=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_start=.05;c.clip_end=40000
import time
for v in VIEWS:
    e,t,f,x,*sn=CAMS[v];so.rotation_euler=(-Vector(sn[0] if sn else SUN)).to_track_quat('-Z','Y').to_euler();t0=time.time();co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.view_settings.exposure=x;S.render.filepath='/tmp/bld/out/g_%s_%s.png'%(TAKE,v);bpy.ops.render.render(write_still=True);print('VIEW',TAKE,v,round(time.time()-t0,1),flush=True)
