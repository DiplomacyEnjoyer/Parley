# Shapes shared by the period inventions of the 1900s airship (inventions1900.py) and the Iron Wheel (../hotel-source/wheel_inventions.py). Rough pictures to choose from (30 Dec 2026); nothing is slimmed or in the game.
# Run with exec after a ship's own kit. Every object is built at the origin, its front towards +y, and placed by the matrix M.
V_=Vector;_T=globals().get('_tube',tube);_L=globals().get('_lathe',lathe)
def metal_(n,c,r,m=.85):mat(n,c,r);MATS[n].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m
metal_('ibrass',(.72,.47,.17),.27,.9);metal_('icopper',(.66,.28,.13),.30,.9);metal_('isteel',(.52,.53,.55),.28,.9);metal_('igun',(.10,.11,.12),.38,.7)
for n,c,r in(('imahog',(.20,.062,.028),.32),('idark',(.055,.026,.016),.4),('ivoryk',(.84,.80,.68),.3),('iblack',(.012,.012,.014),.35),('ired',(.42,.030,.022),.5),('igreen',(.03,.13,.085),.45),('ifelt',(.05,.20,.12),.95),('ipaper',(.82,.76,.62),.9),('isack',(.50,.37,.20),.95),('icat',(.21,.20,.19),.9),('icat2',(.09,.085,.08),.9),('iwhite',(.80,.78,.73),.6),('ipig',(.30,.33,.39),.7),('ipig2',(.13,.14,.18),.6),('ipig3',(.10,.24,.18),.35),('ipink',(.66,.27,.20),.6),('ilinen',(.84,.80,.70),.85),('iwillow',(.55,.36,.17),.7),('ileath',(.25,.105,.045),.55),('idog',(.060,.036,.022),.95),('irope',(.55,.45,.30),.9),('iglassy',(.70,.80,.78),.08)):mat(n,c,r)
mat('iglow',(1,.80,.45),.5,14);mat('ieye',(.62,.75,.10),.2,.3);mat('ispark',(.62,.74,1),.5,60)
def clear(n,c,a):  # thin glass one can see through
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*c,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03;w=N.new('ShaderNodeLayerWeight');w.inputs[0].default_value=a;x=N.new('ShaderNodeMixShader');L.new(w.outputs[1],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(g.outputs[0],x.inputs[2]);L.new(x.outputs[0],N['Material Output'].inputs[0]);MATS[n]=m
clear('iglass',(.93,.97,.96),.25);clear('iradglass',(.72,1,.74),.3)
def cv(p,k=6):  # a smooth line through points in space
    p=[V_(q) for q in p];p=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]];o=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for i in range(k):t=i/k;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-2]]
def tb(M,p,r,m,n=8,s=0):return put(_T(cv(p,s) if s else p,r,m,n),M)
def lt(M,prof,m,n=28):return put(_L(prof,m,n=n),M)
def rd(M,p,q,r,m,n=20,b=.15):  # a solid rod with rounded edges between two points
    p,q=V_(p),V_(q);d=q-p;l=d.length;e=min(r*b,l*.2);return lt(M@Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),[(0,0),(r-e,0),(r,e),(r,l-e),(r-e,l),(0,l)],m,n)
def ball(M,p,r,m,n=20,s=(1,1,1),R=None):return lt(M@Tr(*p)@(R or Matrix())@Matrix.Diagonal((*s,1)),[(r*sin(t),-r*cos(t)) for t in np.linspace(0,pi,n//2+2)],m,n)
def hp_(M,c,r,w,m,ax='z',n=36,k=8,a0=0,a1=2*pi):  # a round ring
    f=dict(z=lambda a:(r*cos(a),r*sin(a),0),y=lambda a:(r*cos(a),0,r*sin(a)),x=lambda a:(0,r*cos(a),r*sin(a)))[ax];return tb(M@Tr(*c),[f(a) for a in np.linspace(a0,a1,n+1)],w,m,k)
def horn(M,L,r0,r1,m,p=2.6,n=36,mi=None):  # a flared trumpet along +z
    g=[(r0+(r1-r0)*(i/18)**p,L*i/18) for i in range(19)];lt(M,g,m,n);hp_(M,(0,0,L),r1,max(.006,r1*.035),m)
    if mi:lt(M,[(q*.965,z) for q,z in g],mi,n)
def bx(M,x0,x1,y0,y1,z0,z1,m,b=.012):return B_(M,x0,x1,y0,y1,z0,z1,m,bev=b)
def coil(M,r,z0,z1,turns,w,m,k=14,n=5):return tb(M,[(r*cos(2*pi*i/k),r*sin(2*pi*i/k),z0+(z1-z0)*i/(turns*k)) for i in range(int(turns*k)+1)],w,m,n)
def aim(p,d):return Matrix.Translation(V_(p))@V_(d).to_track_quat('Z','Y').to_matrix().to_4x4()
def dial(M,r,m='ibrass'):lt(M,[(0,0),(r,0),(r,.03),(r*.88,.04),(r*.86,.025)],m,28);lt(M,[(r*.87,.026),(0,.026)],'ivoryk',28);[tb(M,[(r*.62*cos(a),r*.62*sin(a),.028),(r*.78*cos(a),r*.78*sin(a),.028)],r*.02,'iblack',4) for a in np.linspace(-.7,pi+.7,11)];tb(M,[(0,0,.032),(r*.6*cos(1.1),r*.6*sin(1.1),.032)],r*.03,'iblack',4)
def bulb(M,p,r=.03,m='iglow'):ball(M,p,r,m,12,(1,1,1.25))
def bolt(a,b,seed,j=.16,n=14,w=.006,fork=2):  # one spark, with side branches
    q=np.random.default_rng(seed);a,b=V_(a),V_(b);L=(b-a).length;P=[a.lerp(b,i/n)+V_(q.normal(0,j*L*sin(pi*i/n)**.7*.35,3)) for i in range(n+1)];tb(I4,P,lambda t:w*(1-.6*t),'ispark',4)
    if fork:
        for i in q.integers(3,n-2,fork):bolt(P[i],P[i]+(b-a)*.35+V_(q.normal(0,.30*L,3)),seed*7+int(i),j,8,w*.6,0)
def pin(x,y,m,z=0,sit=0):person(x,y,0,m,z)
