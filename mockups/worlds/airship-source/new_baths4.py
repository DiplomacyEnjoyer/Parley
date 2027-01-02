# One creepy room instead of two, made for this airship, and a bartender who is one of the staring men. For the verdict of 2 Jan 2027, 18:36 UTC (a sauna, fewer men than the court, it must belong in the ship). Rough pictures. Run by new_rooms.py after new_baths3.py.
# Creepier experiments in new_baths5.py. Views: pod,pod2 (under the balloon, upstairs) . sun,sun2 (sun bath at the stern, beside the back deck) . stare (the bar)
emis('porth',(.22,.48,.95),1.3);emis('seamw',(1,.50,.18),1.6);mat('enamw',(.84,.82,.76),.28);mat('slatw',(.80,.77,.69),.45);tilep('t_white',(226,222,208),(150,146,132),8,8,.10)
def ring4(E,k0,k1,z0,z1,m,T,seat=True):  # one curved bench of slats with a closed front
    n=len(T);reg(new('fr4',[E(k0,t,z) for t in T for z in(z0,z1-.03)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]),m[1],smooth=False)
    for i in range(6):
        a,b=[k0+(k1-k0)*(i+q)/6 for q in(.04,.90)];V=[E(k,t,z) for t in T for k,z in((a,z1-.03),(a,z1),(b,z1),(b,z1-.03))];reg(new('sl4',V,[(4*j+q,4*j+(q+1)%4,4*j+4+(q+1)%4,4*j+4+q) for j in range(n-1) for q in range(4)]),m[0],smooth=False)
    tube([E(k0-.004,t,z1-.02) for t in T],.022,m[2],6)
def wallin(E,T,Z,m):  # a wall of revolution-like panels between two heights, k may change with the height
    n,q=len(T),len(Z);return reg(new('wl4',[E(k,t,z) for t in T for k,z in Z],[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(n-1) for j in range(q-1)]),m)
# ---- the men as they are since 19:17 UTC: never a cap, a linen towel instead of trunks, skin that shines with sweat; `dman` takes the place of man()
_sw=MATS['men'].copy();_sw.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.34;MATS['sweat']=_sw;mat('linen',(.80,.77,.70),.9)
def part4(k,part,X,m='sweat',s=1.):
    g=MEN[k][part];de=lambda q,t:np.frombuffer(base64.b64decode(q),t);p=de(g['p'],np.int16).reshape(-1,3)/8192*s;V=[(x,-z,y) for x,y,z in p];F=de(g['i'],np.uint16).reshape(-1,3);rgb=(de(g['c'],np.uint8).reshape(-1,4)/255.)[:,:3]**2
    if part=='body':
        r,b_,z=rgb[:,0],rgb[:,2],np.array([v[2] for v in V]);skin=(rgb[:,1]/(r+1e-6)>.33)&(rgb[:,1]/(r+1e-6)<.95)&(b_<rgb[:,1]*1.02);cl=~skin;rgb=rgb.copy();lum=rgb[cl].max(1) if cl.any() else np.ones(1);rgb[cl]=np.array([.78,.75,.68])*np.clip(lum/max(1e-6,np.percentile(lum,90)),.25,1)[:,None]
    o=new('man',V,[tuple(map(int,f)) for f in F]);o.data.color_attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([rgb,np.ones((len(V),1))],1).astype(np.float32).ravel());reg(o,m);o.matrix_world=X;return o
def aim4(X,look,lim=1.25):l=X.inverted()@Vector(look);return X@Matrix.Rotation(max(-lim,min(lim,math.atan2(-l.x,l.y))),4,'Z')@Matrix.Rotation(max(-.4,min(.4,math.atan2(l.z-.17,math.hypot(l.x,l.y)))),4,'X')
def dman(k,M,look,towel=True):
    part4(k,'body',M);part4('bench','head',aim4(M@Tr(*(MEN[k]['neck'])),look))
    if towel and k!='shower':  # the towel lies over the lap and hangs down in front
        n=9;Q=[(.13,.60),(.25,.625),(.37,.60),(.435,.53),(.445,.42),(.44,.30)];V=[M@Vector((-.215+.43*i/(n-1),y+.012*sin(i*2.1)+(.012 if j>2 else 0),z+(.028*abs(sin(pi*i/(n-1)*2)) if j<3 else .012*sin(i*3+j)))) for i in range(n) for j,(y,z) in enumerate(Q)];reg(new('tow',V,[(i*6+j,(i+1)*6+j,(i+1)*6+j+1,i*6+j+1) for i in range(n-1) for j in range(5)]),'linen')
m=bpy.data.materials.new('mist4');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;g_=N.new('ShaderNodeNewGeometry');x_=N.new('ShaderNodeSeparateXYZ');r_=N.new('ShaderNodeMapRange');[setattr(r_.inputs[i],'default_value',q) for i,q in((1,2.2+.95 if 0 else .95),(2,1.75),(3,.42),(4,0))];L.new(g_.outputs['Position'],x_.inputs[0]);L.new(x_.outputs['Z'],r_.inputs[0]);N['Principled BSDF'].inputs['Base Color'].default_value=(.9,.92,.92,1);N['Principled BSDF'].inputs['Roughness'].default_value=1;L.new(r_.outputs[0],N['Principled BSDF'].inputs['Alpha']);MATS['mist4']=m
emis('coal',(1,.16,.03),3.2);mat('stone4',(.10,.095,.09),.85);mat('iron4',(.035,.034,.034),.5)
def stones4(M,r0,r1,z,n,seed=2):  # hot stones, heaped over embers
    g=np.random.default_rng(seed);L_(M@Tr(0,0,z-.05),[(r1,0),(r1*.9,.03),(r0,.04)],'coal',32)
    for i in range(n):
        t=g.uniform(0,2*pi);q=r0+(r1-r0)*g.random()**.6;s_=g.uniform(.05,.085);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
        for v in bm.verts:v.co=v.co*g.uniform(.72,1.12)
        me=bpy.data.meshes.new('rk');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('rk',me);C.objects.link(o);reg(o,'stone4',smooth=False);o.matrix_world=M@Tr(q*cos(t),q*sin(t),z+.02+.13*(1-(q-r0)/(r1-r0))*g.random())@Rz(g.uniform(0,360))@Rx(g.uniform(0,90))@Matrix.Diagonal((s_*g.uniform(.9,1.5),s_,s_*g.uniform(.55,.85),1))
def ladle4(M):L_(M,[(.0,.0),(.13,0),(.155,.25),(.145,.25),(.12,.02)],'mahog2',22);[L_(M@Tr(0,0,z),[(.14+z*.06,0),(.146+z*.06,.0),(.146+z*.06,.02)],'gilt',22) for z in(.05,.19)];put(tube([(.0,0,.2),(.10,.05,.36),(.27,.13,.60)],.011,'mahog2',6),M)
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
    L_(M,[(.62,0),(.62,.10),(.50,.12),(.50,.16)],'soot',40);[tube([(.46*cos(t),c_[1]+.46*sin(t),.14),(.46*cos(t),c_[1]+.46*sin(t),.62)],.018,'soot',5) for t in np.linspace(0,2*pi,25)];L_(M,[(.40,.12),(.40,.60)],'ember',36);L_(M,[(.18,.60),(.18,1.0),(.18,2.75),(.24,2.95),(.50,3.18),(.72,3.24)],'copper',40)
    for z in(1.0,1.75,2.5):L_(M@Tr(0,0,z),[(.18,-.03),(.205,-.02),(.205,.02),(.18,.03)],'brass2',36)
    stones4(M,.22,.47,.66,130);ladle4(Tr(1.0,1.15,0));glow((0,c_[1]-.75,.35),9,(1,.34,.09),.35);glow((0,c_[1]+.75,.35),9,(1,.34,.09),.35);glow((0,1.0,2.7),7,(1,.66,.36),.3);glow((0,3.2,2.75),7,(1,.66,.36),.3)
    eye=(.3,.9,1.66)
    for k,z,t,kd in((.865,.86,26,0),(.865,.86,62,1),(.865,.86,118,0),(.865,.86,154,1),(.67,.43,44,1),(.67,.43,90,0),(.67,.43,136,1)):
        t=rad(t);p=E(k,t,0);dman(('bench','suit')[kd],Tr(p.x,p.y,z-.46)@Rz(math.degrees(math.atan2(p.y-1.3,p.x))+90),eye)
    bigmap(Tr(-1.75,.08,1.12)@Rz(180),1.5);clock_(Tr(-1.75,.12,2.62),k=.36);plate(Tr(1.45,.03,1.75)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125);steam(-a,a,.05,b,.05,3.2,.07)
def gap5():[B_(I4,p,q,-.04,.05,z0,z1,'mahog2',bev=0) for p,q,z0,z1 in((-.57,-.49,0,2.2),(.49,.57,0,2.2),(-.57,.57,2.14,2.21))]
def knockwall4(a,H):
    gap5()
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
    M=Tr(0,1.85,0);L_(M,[(.50,0),(.50,.07),(.42,.10),(.42,.30)],'enamw',40);L_(M,[(.30,.10),(.34,.62)],'coal',32);[tube([(.43*cos(t),1.85+.43*sin(t),.28),(.45*cos(t),1.85+.45*sin(t),.72)],.013,'gilt',5) for t in np.linspace(0,2*pi,29)];[tube([(r*cos(t),1.85+r*sin(t),z) for t in np.linspace(0,2*pi,41)],.022,'gilt',7) for r,z in((.43,.30),(.455,.72))]
    stones4(M,.0,.43,.70,95);ladle4(Tr(.95,1.35,0));glow((0,1.3,.5),3.5,(1,.34,.10),.3);glow((0,2.4,.5),3.5,(1,.34,.10),.3)
    V=[E(k+.004,t,z) for t in T for k,z in((.985,.95),(1.0,1.35),(1.0,1.75))];o=reg(new('mist',V,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(len(T)-1) for j in range(2)]),'mist4')
    eye=(.0,.5,1.66)
    for i in range(7):t=rad(18+24*i);p=E(.79,t,0);dman('suit',Tr(p.x,p.y,.16)@Rz(math.degrees(math.atan2(p.y-.6,p.x))+90),eye)
    bigmap(Tr(-1.95,.08,1.15)@Rz(180),1.5);clock_(Tr(0,.12,2.85),k=.42);plate(Tr(1.55,.03,1.75)@Rz(180)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125);[glow((x,1.6,3.3),12,(1,.95,.86),.6) for x in(-1.6,1.6)]
def suited(x,y,to,look,jacket=(.03,.03,.035),z=0,hs=1.22,pad=False):  # the same old man in clothes: a dinner jacket, white shirt, black bow tie
    o=who('bar:polish',x,y,z,to);M=o.matrix_world.copy();me=o.data;n=len(me.vertices);co=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);at_=me.color_attributes['c'];c=np.zeros(n*4,np.float32);at_.data.foreach_get('color',c);c=c.reshape(-1,4)
    dyed=(c[:,0]>.05)&(c[:,1]<.25*c[:,0])&(abs(c[:,0]-c[:,2])<.3*c[:,0]);zz=co[:,2];lum=np.clip(c[:,0],0,1);H=_c['bar:polish']['hand'];h0=Vector((-H['Head'][0],H['Head'][2],H['Head'][1]))
    for m_,k in((dyed&(zz>.80),jacket),(dyed&(zz<=.80),(.03,.03,.035))):c[m_,:3]=np.array(k)*lum[m_,None]
    at_.data.foreach_set('color',c.ravel());bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(zz>h0.z+.035)[0]],context='VERTS');bm.to_mesh(me);bm.free()
    L9,R9=[M@Vector((-H[k][0],H[k][2],H[k][1])) for k in('LeftHand','RightHand')]
    if pad:  # he writes down what he hears
        Q=Matrix.Translation(L9+M.to_3x3()@Vector((.03,.10,.06)))@M.to_3x3().to_4x4()@Rx(28);B_(Q,-.085,.085,-.12,.12,0,.012,'wh',bev=0);B_(Q,-.09,.09,-.125,.125,-.01,0,'bk',bev=0);put(tube([(0,0,0),(-.05,.05,.15)],.007,'gilt',5),Matrix.Translation(R9+M.to_3x3()@Vector((0,.07,.0)))@M.to_3x3().to_4x4())
    X=aim4(M@Tr(0,h0.y-.005,h0.z-.02),look,1.1);part4('bench','head',X,'men',hs);L_(M@Tr(0,h0.y-.005,h0.z-.10),[(.085,0),(.082,.13),(0,.13)],'wh',20)
    for s in(-1,1):put(reg(new('bow',[(0,.0,.0),(s*.085,.012,.045),(s*.085,.012,-.045)],[(0,1,2)]),'bk',smooth=False),M@Tr(0,h0.y+.125,h0.z-.02))
    return o
if WANT('pod','pod2'):
    with place('pod pod2',Tr(0,-4.2,2.2)@Rz(90)) as P_:
        mat('tcanv2',(.78,.62,.40),.85);r_pod();who('england_swim:lapel',-1.75,1.5,0,(.8,1.9));who('austria_swim:welcome',1.75,1.35,0,(-1,1.5));P_.cam('pod',(.55,.28,1.68),(-.10,3.3,1.42),104,.75);P_.cam('pod2',(-2.0,3.05,2.1),(.55,.5,1.25),102,.75)
if WANT('sun','sun2'):
    with place('sun sun2',ASTERN) as P_:
        r_sun();who('england_swim:lapel',-1.60,1.5,0,(.8,1.6));who('austria_swim:welcome',1.65,1.45,0,(-.9,1.6));P_.cam('sun',(.25,.22,1.70),(-.05,3.6,1.30),104,.05);P_.cam('sun2',(2.05,2.9,1.72),(-.9,.5,1.25),100,.1)
if WANT('stare'):
    def bartender(x,y,to):suited(x,y,to,(1.25,1.15,1.70),(.80,.79,.75))
    plate=lambda *a:None
    with place('stare',BESIDE) as P_:
        E=bar()
        for n_9,t,k,to in(('england:table',133,.455,(-.5,4)),('russia:welcome',102,.43,(.6,4.))):p=E(k,rad(t),0);who(n_9,p.x,p.y,0,to)
        [glow((x,1.2,3.1),16,(1,.86,.66),.4) for x in(-1.6,1.6)];glow((0,2.9,3.0),12,(1,.9,.75),.5);P_.cam('stare',(1.25,1.15,1.70),(-.25,3.3,1.42),84,.15)
