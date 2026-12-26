import bpy,sys,math,time,numpy as np,numba as nb
from mathutils import Vector
from nz import *
W=int(sys.argv[1]);SPP=int(sys.argv[2]);CLIP=sys.argv[3] if len(sys.argv)>3 else ''
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
WL=-290. # the river, far below the house
SUN=(math.radians(31),math.radians(-74)) # elevation, azimuth from +Y (view) toward +X
sd=Vector((math.sin(SUN[1])*math.cos(SUN[0]),math.cos(SUN[1])*math.cos(SUN[0]),math.sin(SUN[0])))
@nb.njit(fastmath=True)
def axis(y): return 95*np.sin(y/520+.5)+45*np.sin(y/210+2)-40
@nb.njit(fastmath=True)
def H(x,y):
    ax=axis(max(y,-200.)); d=abs(x-ax)+fbm(x/170,y/170,4)*105; w=150+30*np.sin(y/330+1)+max(0.,y-900)*.05-max(0.,y-3300)*.4
    e=max(0.,d-w); er=eroded(x/620+3.3,y/620+1.2,9,.55); rg=ridge(x/900+7,y/900+2,7)
    wall=ss(0,60,e)*150+ss(110,165,e)*125+ss(230,300,e)*120+ss(330,640,e)*120+max(0.,e-160)**.86*.66  # cliffs in steps, with wooded ledges between
    h=WL+6+.17*min(d+40.,w+40.)+wall*(.50+.62*rg+.8*er)*.86
    # rounded buttresses on the walls
    b=ridge(x/150+2,y/150+5,3); h+=ss(6,120,e)*(b-.35)*66*(1-ss(350,900,e)*.4); h+=ss(10,90,e)*(1-ss(500,1400,e)*.6)*(ridge(x/46+1,y/46,4)-.4)*25
    # big peaks down the valley
    for px,py,ph,pr in ((-900.,2500.,620.,1200.),(1050.,3000.,820.,1500.),(-1700.,3900.,1000.,1700.),(1900.,2000.,560.,1200.),(330.,5400.,1500.,2300.),(-2400.,1300.,520.,1100.),(2900.,4100.,900.,1700.)):
        r=np.sqrt((x-px)**2+(y-py)**2)/pr
        if r<1: h+=ph*(1.45 if py>2400 else 1.)*(1-r)**1.35*(.62+.75*ridge(x/640+px,y/640,6))*ss(0,700,e if py<5000 else max(e,(y-4300.)*.7))
    # behind and beside the house
    h+=ss(4,40,e)*(1-ss(700,1500,e))*(ridge(x/88+4,y/88+2,4)-.4)*42
    # a wooded floor, with one small river winding through it
    dr=abs(x-ax-38*np.sin(y/150.)-16*np.sin(y/61.+1)); h=max(h,WL+5+.03*dr); rv=ss(7.,30.,dr); h=h*rv+(WL-3)*(1-rv)
    hs=np.sqrt(x*x+y*y); near=ss(420,90,hs); h=h*(1-near)+min(h,-60.)*near
    return h
@nb.njit(parallel=True,fastmath=True)
def grid(X,Y):
    Z=np.empty(X.shape)
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]): Z[i,j]=H(X[i,j],Y[i,j])
    return Z
def mesh(n,V,F,mat=None,smooth=True):
    m=bpy.data.meshes.new(n);V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel());k=F.shape[1];m.loops.add(F.size);m.loops.foreach_set('vertex_index',F.ravel());m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32));m.update(calc_edges=True)
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    o=bpy.data.objects.new(n,m);C.objects.link(o)
    if mat:m.materials.append(mat)
    return o
def quads(a,b):
    i=np.arange(a*b).reshape(a,b);return np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
HZ=(.56,.71,.78);HW=(1.02,.95,.66) # mist: cool away from the sun, golden towards it
def haze(m,amt=1.):
    t=m.node_tree;N=t.nodes;L=t.links;out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0];src=out.inputs[0].links[0].from_socket
    lp=N.new('ShaderNodeLightPath');g=N.new('ShaderNodeNewGeometry');sx=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sx.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,b)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:L.new(v,n.inputs[i])
        return n.outputs[0]
    low=M('EXPONENT',M('MULTIPLY',M('MAXIMUM',M('ADD',sx.outputs[2],-WL),0.),-1/260.))
    d=M('MULTIPLY',lp.outputs['Ray Length'],M('MULTIPLY',M('ADD',M('MULTIPLY',low,.00020),.000040),-amt));k=M('MULTIPLY',M('SUBTRACT',1.,M('EXPONENT',d)),lp.outputs['Is Camera Ray'])
    e=N.new('ShaderNodeEmission');vm=N.new('ShaderNodeVectorMath');vm.operation='DOT_PRODUCT';vm.inputs[1].default_value=tuple(-sd);L.new(g.outputs['Incoming'],vm.inputs[0]);wr=N.new('ShaderNodeMapRange');wr.interpolation_type='SMOOTHSTEP';wr.inputs[1].default_value=-.15;wr.inputs[2].default_value=.95;L.new(vm.outputs['Value'],wr.inputs[0]);cm=N.new('ShaderNodeMix');cm.data_type='RGBA';L.new(wr.outputs[0],cm.inputs[0]);cm.inputs[6].default_value=HZ+(1,);cm.inputs[7].default_value=HW+(1,);L.new(cm.outputs[2],e.inputs[0]);e.inputs[1].default_value=.92;mx=N.new('ShaderNodeMixShader');L.new(k,mx.inputs[0]);L.new(src,mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],out.inputs[0])
# polar grid: dense where the terrace looks
nA=1700;nR=1100;t=np.linspace(-1,1,nA);ang=np.pi*(t*.55+.45*np.sign(t)*np.abs(t)**3);R=35+6400*np.linspace(0,1,nR)**2.6+np.linspace(0,1,nR)*420
aa,rr=np.meshgrid(ang,R);X=np.sin(aa)*rr;Y=np.cos(aa)*rr;Z=grid(X,Y)
gy=np.gradient(Z,axis=0)/np.gradient(rr,axis=0);gx=np.gradient(Z,axis=1)/(np.gradient(aa,axis=1)*rr);slope=np.hypot(gx,gy)
def nodes(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');return m,t,o
def attrmat(name,rough=1.):
    m,t,o=nodes(name);b=t.nodes.new('ShaderNodeBsdfDiffuse');a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';t.links.new(a.outputs[0],b.inputs[0]);t.links.new(b.outputs[0],o.inputs[0]);return m
@nb.njit(parallel=True,fastmath=True)
def nzg(X,Y,s,o):
    Z=np.empty(X.shape)
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]): Z[i,j]=fbm(X[i,j]/s,Y[i,j]/s,o)
    return Z
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,k): return a*(1-k[...,None])+np.asarray(b)*k[...,None]
n1=nzg(X,Y,260,3);n3=nzg(X,Y,38,4)
strata=nzg(Z*1.0+X*.12,Y*.05+Z*.0,26,3)
col=np.ones(X.shape+(3,))*np.array((.200,.178,.135))
col*= (1+.9*strata+.45*n3)[...,None]; col=mix(col,(.300,.250,.170),sm(-.1,.25,n1)*.6)
green=(1-sm(1.9,3.9,slope+n3*2.6))*(1-sm(900,1250,Z+n1*400)); g=mix(np.ones(X.shape+(3,))*np.array((.060,.115,.028)),(.190,.205,.050),sm(-.12,.22,n1+n3*.5)); col=col*(1-green[...,None])+g*green[...,None]
snow=sm(900,1180,Z+n1*300-slope*60)*(1-sm(1.2,2.1,slope))*.8; col=mix(col,(.86,.89,.94),snow)
shore=1-sm(WL+1,WL+7,Z); col=mix(col,(.12,.11,.10),shore*.6)
T=mesh('land',np.stack([X,Y,Z],-1).reshape(-1,3),quads(nR,nA),attrmat('land'))
_t=T.data.materials[0].node_tree;_N=_t.nodes;_g=_N.new('ShaderNodeNewGeometry');_prev=None
for _s,_z,_d in ((.045,.28,9.),(.17,.35,2.6),(.02,3.5,5.)):
    _m=_N.new('ShaderNodeMapping');_m.inputs['Scale'].default_value=(_s,_s,_s*_z);_t.links.new(_g.outputs['Position'],_m.inputs[0]);_x=_N.new('ShaderNodeTexNoise');_x.inputs['Scale'].default_value=1;_x.inputs['Detail'].default_value=5;_t.links.new(_m.outputs[0],_x.inputs['Vector']);_b=_N.new('ShaderNodeBump');_b.inputs['Strength'].default_value=.8;_b.inputs['Distance'].default_value=_d;_t.links.new(_x.outputs[0],_b.inputs['Height'])
    if _prev:_t.links.new(_prev.outputs[0],_b.inputs['Normal'])
    _prev=_b
_t.links.new(_prev.outputs[0],[n for n in _N if n.type=='BSDF_DIFFUSE'][0].inputs['Normal'])
ca=T.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.concatenate([np.clip(col,0,1),np.ones(X.shape+(1,))],-1).astype(np.float32).ravel())
# water
m,t2,o=nodes('water');b=t2.nodes.new('ShaderNodeBsdfPrincipled');b.inputs['Base Color'].default_value=(.016,.105,.090,1);b.inputs['Roughness'].default_value=.10;b.inputs['IOR'].default_value=1.33
tc=t2.nodes.new('ShaderNodeNewGeometry');bn=None
for sc,st in ((.02,.35),(.09,.22)):
    nt=t2.nodes.new('ShaderNodeTexNoise');nt.inputs['Scale'].default_value=sc;nt.inputs['Detail'].default_value=3;t2.links.new(tc.outputs['Position'],nt.inputs['Vector']);bp=t2.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.10/sc*.1;t2.links.new(nt.outputs[0],bp.inputs['Height']);
    if bn:t2.links.new(bn.outputs[0],bp.inputs['Normal'])
    bn=bp
t2.links.new(bn.outputs[0],b.inputs['Normal']);t2.links.new(b.outputs[0],o.inputs[0])
mesh('water',[(-9000,-9000,WL),(9000,-9000,WL),(9000,9000,WL),(-9000,9000,WL)],[(0,1,2,3)],m)
# conifers: three rounded, layered shapes, scattered as instances
def tree(k,seed):
    r=np.random.default_rng(seed);V=[];F=[];Cc=[];n=9
    def ring(z,rad,c,j=.12):
        i0=len(V)
        for i in range(n):
            a=i/n*2*np.pi+seed;q=rad*(1+j*(r.random()-.5)*2);V.append((np.cos(a)*q,np.sin(a)*q,z));Cc.append(c)
        return i0
    L=6+k
    for l in range(L):
        f=l/L;z0=.10+.80*f;rad=(.20-.02*k)*(1-f)**.85+.02;c=np.array((.030,.062,.030))*(.7+.9*f)
        a=ring(z0-.03,rad,c*.8);b2=ring(z0+.05,rad*.72,c*1.25);t3=ring(z0+.86/L*1.35,rad*.18,c*1.5,0)
        for p,q in((a,b2),(b2,t3)):
            for i in range(n):F.append((p+i,p+(i+1)%n,q+(i+1)%n,q+i))
    o=mesh('tree%d'%seed,V,F,TM);ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.concatenate([np.array(Cc),np.ones((len(Cc),1))],1).astype(np.float32).ravel());return o
def broad(seed,cols):
    r=np.random.default_rng(seed);V=[];F=[];Cc=[]
    for b in range(8):
        a=b*2.4;q=.19*(b/7)**.6;cx,cy,cz=np.cos(a)*q,np.sin(a)*q,.62-.30*(b/7)+r.uniform(-.05,.08);R=r.uniform(.17,.23);k0=len(V);c=np.array(cols[b%len(cols)])*r.uniform(.8,1.2)
        for i in range(6):
            t=np.pi*i/5
            for j in range(8):p=2*np.pi*j/8;d=1+r.uniform(-.13,.13);V.append((cx+R*d*np.sin(t)*np.cos(p),cy+R*d*np.sin(t)*np.sin(p),cz+R*.85*d*np.cos(t)));Cc.append(c*(.55+.75*(cz+R*np.cos(t)-.2)))
        for i in range(5):
            for j in range(8):F.append((k0+i*8+j,k0+(i+1)*8+j,k0+(i+1)*8+(j+1)%8,k0+i*8+(j+1)%8))
    o=mesh('tree%d'%seed,V,F,TM);ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.concatenate([np.array(Cc),np.ones((len(Cc),1))],1).astype(np.float32).ravel());return o
TM=attrmat('trees');_t=TM.node_tree;_b=[n for n in _t.nodes if n.type=='BSDF_DIFFUSE'][0];_o=[n for n in _t.nodes if n.type=='OUTPUT_MATERIAL'][0];_l=_t.nodes.new('ShaderNodeBsdfTranslucent');_t.links.new(_b.inputs[0].links[0].from_socket,_l.inputs[0]);_m=_t.nodes.new('ShaderNodeMixShader');_m.inputs[0].default_value=.38;_t.links.new(_b.outputs[0],_m.inputs[1]);_t.links.new(_l.outputs[0],_m.inputs[2]);_t.links.new(_m.outputs[0],_o.inputs[0])
r=np.random.default_rng(5);N=4200000;ra=r.uniform(-np.pi,np.pi,N);rd=60+3300*r.random(N)**.62;x=np.sin(ra)*rd;y=np.cos(ra)*rd
@nb.njit(parallel=True,fastmath=True)
def ev(x,y):
    o=np.empty((len(x),3))
    for i in nb.prange(len(x)):
        h=H(x[i],y[i]);o[i,0]=h;o[i,1]=np.hypot(H(x[i]+6,y[i])-h,H(x[i],y[i]+6)-h)/6;o[i,2]=fbm(x[i]/150,y[i]/150,3)
    return o
q=ev(x,y);p=(1-sm(2.1,3.7,q[:,1]))*sm(WL+2.5,WL+5,q[:,0])*(1-sm(620,900,q[:,0]+q[:,2]*300))*sm(-.50,-.22,q[:,2]+.12);keep=r.random(N)<p*.74;x,y,q=x[keep],y[keep],q[keep];print('trees',len(x))
up=sm(-60,260,q[:,0]+q[:,2]*350);kind=np.where(r.random(len(x))<.16+.74*up,r.integers(0,3,len(x)),3+np.minimum(3,(r.random(len(x))**1.9*4).astype(int)))
LEAF=[[(.050,.110,.026),(.070,.135,.030)],[(.095,.160,.032),(.075,.130,.026)],[(.150,.185,.036),(.120,.165,.032)],[(.250,.205,.045),(.200,.190,.040)]]
for k in range(7):
    s=kind==k;n=s.sum();h=((11+12*r.random(n)) if k<3 else (8.5+6.5*r.random(n)))*(1-.35*sm(200,700,q[s,0]));a=r.uniform(0,7,n);e=np.sqrt(h*h)/2;c=np.stack([x[s],y[s],q[s,0]-.6],-1);V=np.stack([c+np.stack([np.cos(a+j*np.pi/2)*e*2**.5,np.sin(a+j*np.pi/2)*e*2**.5,0*a],-1) for j in range(4)],1).reshape(-1,3);par=mesh('scat%d'%k,V,np.arange(n*4).reshape(-1,4));t=tree(k,11+k) if k<3 else broad(20+k,LEAF[k-3]);t.parent=par;par.instance_type='FACES';par.use_instance_faces_scale=True;par.instance_faces_scale=1.;par.show_instancer_for_render=False
# waterfalls down the walls
m,t2,o=nodes('fall');df=t2.nodes.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.92,.95,1,1);em=t2.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.75,.87,1,1);em.inputs[1].default_value=.35;ad=t2.nodes.new('ShaderNodeAddShader');t2.links.new(df.outputs[0],ad.inputs[0]);t2.links.new(em.outputs[0],ad.inputs[1]);tr=t2.nodes.new('ShaderNodeBsdfTransparent');mx=t2.nodes.new('ShaderNodeMixShader');nt=t2.nodes.new('ShaderNodeTexNoise');uvn=t2.nodes.new('ShaderNodeVertexColor');uvn.layer_name='Col';nt.inputs['Scale'].default_value=7;nt.inputs['Detail'].default_value=5;mp=t2.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,.10,1);t2.links.new(uvn.outputs[0],mp.inputs[0]);t2.links.new(mp.outputs[0],nt.inputs['Vector']);sp=t2.nodes.new('ShaderNodeSeparateColor');t2.links.new(uvn.outputs[0],sp.inputs[0]);ma=t2.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';t2.links.new(nt.outputs[0],ma.inputs[0]);ma.inputs[1].default_value=2.2;t2.links.new(sp.outputs[2],ma.inputs[2]);cl=t2.nodes.new('ShaderNodeMapRange');cl.inputs[1].default_value=1.35;cl.inputs[2].default_value=2.6;cl.inputs[4].default_value=.86;t2.links.new(ma.outputs[0],cl.inputs[0]);t2.links.new(cl.outputs[0],mx.inputs[0]);t2.links.new(tr.outputs[0],mx.inputs[1]);t2.links.new(ad.outputs[0],mx.inputs[2]);t2.links.new(mx.outputs[0],o.inputs[0])
def fall(side,y0,wd):
    pts=[];x=axis(y0)+side*60.;dx=side*2.
    path=[]
    for i in range(420):
        h=H(x,y0+6*np.sin(i*.05));path.append((x,y0+6*np.sin(i*.05),h));x+=dx
    path=np.array(path);on=path[:,2]>WL+48;path=path[on]
    top=np.argmax(path[:,2]>WL+(260 if wd<9 else 390));path=path[:max(top,30)]
    # hang free: keep the outermost line
    V=[];F=[];Cc=[];z=path[:,2];z=np.maximum.accumulate(z);L=len(path)
    for i,(px,py,_) in enumerate(path):
        f=1-i/L;w=wd*.95*(.26+.62*f**1.3)*(1+.35*math.sin(i*.31+y0)+.2*math.sin(i*.13))
        for j,u in enumerate((-1,-.5,0,.5,1)):
            V.append((px-side*(5+3*(1-u*u)),py+u*w,z[i]+1.5));Cc.append((u*.5+.5+y0,(z[i]-WL)/40,1-abs(u)**2*1.2,1))
    F=quads(L,5);o=mesh('fall',V,F,m);ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.array(Cc,np.float32).ravel())
for s,y0,w in((1,430,7),(1,560,11),(1,640,5),(-1,760,12),(1,1010,9),(1,1250,15),(-1,1130,9),(-1,1700,16),(-1,430,8),(-1,560,5),(1,1750,18),(-1,2300,20),(1,2500,20),(1,180,5),(1,-60,6)):fall(s,float(y0),w)
# puffy, sculpted clouds
m,t2,o=nodes('cloud');df=t2.nodes.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.96,.96,.97,1);tl=t2.nodes.new('ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(.96,.95,.95,1);mx=t2.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.22;t2.links.new(df.outputs[0],mx.inputs[1]);t2.links.new(tl.outputs[0],mx.inputs[2]);lw=t2.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;pw=t2.nodes.new('ShaderNodeMapRange');pw.inputs[1].default_value=.55;pw.inputs[2].default_value=.98;t2.links.new(lw.outputs[1],pw.inputs[0]);tr=t2.nodes.new('ShaderNodeBsdfTransparent');m2=t2.nodes.new('ShaderNodeMixShader');t2.links.new(pw.outputs[0],m2.inputs[0]);t2.links.new(mx.outputs[0],m2.inputs[1]);t2.links.new(tr.outputs[0],m2.inputs[2]);t2.links.new(m2.outputs[0],o.inputs[0]);CM=m
def cloud(az,el,dist,size,seed):
    r=np.random.default_rng(seed);mb=bpy.data.metaballs.new('mb%d'%seed);mb.resolution=mb.render_resolution=.11;mb.threshold=.35;ob=bpy.data.objects.new('cl',mb);C.objects.link(ob)
    for i in range(34):
        u=r.normal(0,.95);e=mb.elements.new();h=max(.0,1.25-abs(u)*.55);e.co=(u*1.5,r.normal(0,.45),r.random()**1.4*h*1.3);e.radius=(.55+.5*r.random())*(1.15-.25*abs(u))
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));bpy.data.objects.remove(ob)
    v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);nn=np.empty_like(v).ravel();me.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3)
    d=nz3(v.astype(np.float64)*1.0+seed);flat=sm(-.5,.25,v[:,2]);v=v+nn*(d[:,None]*.34)*(.3+.7*flat[:,None]);v[:,2]=np.where(v[:,2]<-.15,-.15+(v[:,2]+.15)*.25,v[:,2]);me.vertices.foreach_set('co',v.ravel());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.materials.clear();me.materials.append(CM);o=bpy.data.objects.new('cloud',me);C.objects.link(o)
    a=math.radians(az);o.location=(math.sin(a)*dist,math.cos(a)*dist,math.tan(math.radians(el))*dist);o.rotation_euler=(0,0,-a);o.scale=(size,size,size*.85);o.visible_shadow=False
@nb.njit(fastmath=True)
def nz3(v):
    o=np.empty(len(v))
    for i in range(len(v)):
        x,y,z=v[i];s=0.;a=.6;f=1.3
        for k in range(5): s+=a*(abs(n2(x*f+k,z*f)[0])+abs(n2(y*f+9,z*f+k)[0]));f*=2.05;a*=.52
        o[i]=s
    return o
for i,(a,e,d,s) in enumerate(((-34,17,6800,700),(-9,13,8600,760),(27,16,7800,900),(56,20,6400,620),(-68,24,6000,600),(7,27,7600,360),(82,20,7000,500),(-100,10,7000,600),(125,12,7000,620),(170,10,7000,700),(-145,13,7000,600),(38,24,7000,260),(-48,27,7000,240))): cloud(a,e,d,s,40+i)
# light
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];sk=nt.nodes.new('ShaderNodeTexSky');sk.sky_type='MULTIPLE_SCATTERING';sk.sun_disc=False;sk.sun_elevation=SUN[0];sk.sun_rotation=SUN[1];sk.altitude=600;N=nt.nodes;L=nt.links;tcw=N.new('ShaderNodeTexCoord');sxw=N.new('ShaderNodeSeparateXYZ');L.new(tcw.outputs['Generated'],sxw.inputs[0]);mr=N.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHERSTEP';mr.inputs[1].default_value=0;mr.inputs[2].default_value=.42;mr.inputs[3].default_value=.88;mr.inputs[4].default_value=0;L.new(sxw.outputs[2],mr.inputs[0]);sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs[3].default_value=.10;L.new(sk.outputs[0],sc.inputs[0]);mm=N.new('ShaderNodeMix');mm.data_type='RGBA';L.new(mr.outputs[0],mm.inputs[0]);L.new(sc.outputs[0],mm.inputs[6]);mm.inputs[7].default_value=(.90,.84,.70,1);L.new(mm.outputs[2],bg.inputs[0]);lpw=N.new('ShaderNodeLightPath');stn=N.new('ShaderNodeMapRange');stn.inputs[3].default_value=2.0;stn.inputs[4].default_value=1.;L.new(lpw.outputs['Is Camera Ray'],stn.inputs[0]);L.new(stn.outputs[0],bg.inputs[1])
su=bpy.data.lights.new('sun','SUN');su.energy=4.9;su.color=(1,.81,.55);su.angle=.012;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.type='PANO';c.panorama_type='EQUIRECTANGULAR';co.location=(0,0,1.65);co.rotation_euler=(math.pi/2,0,0);c.clip_end=30000;c.clip_start=10
S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.cycles.transparent_max_bounces=12;S.render.resolution_x=W;S.render.resolution_y=W//2;S.render.film_transparent=False
if CLIP:
    a,b,c2,d=map(float,CLIP.split(','));S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=a,b,c2,d
vl=S.view_layers[0];vl.use_pass_z=True;vl.use_pass_diffuse_color=True
S.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(S.render.image_settings,'media_type') else 'IMAGE'
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER';import os;S.render.filepath=os.environ.get('OUT','/tmp/bld/out/far.exr')
[haze(m,.35 if m.name=='cloud' else 1.) for m in list(bpy.data.materials)]
t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)
