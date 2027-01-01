# Three luxurious bathhouses, 6.6 x 4.6 m, as large as the bar. Run by new_rooms.py (views sau,sauback · tur,turback · gym,gymback). Closed rooms: thick window frames and real panes, solid end walls, a proper ceiling.
from mathutils import geometry as _geo
V2=Vector
def pane(n,tint,refl=.55,mist=0.,z0=.9):  # clear glass that mirrors a little and is misted at the foot
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;o=N['Material Output'];N.remove(N['Principled BSDF']);t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(*tint,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.03
    f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=1.45;k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=refl;L.new(f.outputs[0],k.inputs[0]);a=N.new('ShaderNodeMixShader');L.new(k.outputs[0],a.inputs[0]);L.new(t.outputs[0],a.inputs[1]);L.new(g.outputs[0],a.inputs[2]);last=a
    if mist:
        q=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(q.outputs['Position'],s.inputs[0]);nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.4;r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=z0;r.inputs[2].default_value=z0+.75;r.inputs[3].default_value=mist;r.inputs[4].default_value=0;L.new(s.outputs[2],r.inputs[0]);u=N.new('ShaderNodeMath');u.operation='MULTIPLY';L.new(r.outputs[0],u.inputs[0]);L.new(nz.outputs[0],u.inputs[1]);d=N.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(.85,.88,.88,1);b=N.new('ShaderNodeMixShader');L.new(u.outputs[0],b.inputs[0]);L.new(a.outputs[0],b.inputs[1]);L.new(d.outputs[0],b.inputs[2]);last=b
    L.new(last.outputs[0],o.inputs[0]);MATS[n]=m
pane('pane',(.95,.98,.97),.8,.55);[pane('st%d'%i,c9,.5) for i,c9 in enumerate(((.12,.45,.42),(.85,.55,.14),(.62,.10,.08),(.90,.85,.66),(.14,.28,.55)))]
from PIL import Image as _I3, ImageDraw as _ID3
def tilepic(f,kind):
    n=1024;im=_I3.new('RGB',(n,n));d=_ID3.Draw(im);g=np.random.default_rng(3);q=4;s=n//q
    for i in range(q):
        for j in range(q):
            x,y=i*s,j*s;v=g.integers(-7,8);cx,cy=x+s/2,y+s/2
            if kind=='star':   # an eight-pointed star in each tile, as in the bath houses the liners copied
                d.rectangle((x,y,x+s,y+s),fill=(22+v,104+v,104+v));P=lambda r,a:[(cx+r*s*cos(rad(a+90*k)),cy+r*s*sin(rad(a+90*k))) for k in range(4)]
                for xx,yy in((x,y),(x+s,y),(x,y+s),(x+s,y+s)):d.polygon([(xx-s*.19,yy),(xx,yy-s*.19),(xx+s*.19,yy),(xx,yy+s*.19)],fill=(206,178,112))
                for a in(45,0):d.polygon(P(.47,a),fill=(216,204,172))
                for a in(45,0):d.polygon(P(.39,a),fill=(16+v,72+v,92+v))
                for a in(45,0):d.polygon(P(.20,a),fill=(196,150,66))
                d.ellipse((cx-s*.07,cy-s*.07,cx+s*.07,cy+s*.07),fill=(150,40,30))
            else:
                d.rectangle((x,y,x+s,y+s),fill=(44+v,138+v,130+v))
            d.line((x,y,x+s,y),fill=(12,60,62),width=5);d.line((x,y,x,y+s),fill=(12,60,62),width=5)
    im.save(f)
for k9 in('star','plain'):tilepic('/tmp/bld/nr_tile_%s_%d.png'%(k9,os.getpid()),k9);picture('t_'+k9,'/tmp/bld/nr_tile_%s_%d.png'%(k9,os.getpid()),.13)
for i,c9 in enumerate(((.52,.315,.15),(.47,.275,.125),(.57,.355,.175))):mat('ced%d'%i,c9,.5)
mat('crim',(.30,.022,.020),.55);mat('teakd',(.20,.085,.035),.35);mat('ivor',(.80,.76,.66),.4);mat('hotst',(.20,.19,.18),.9);metal('copp',(.72,.33,.16),.25);mat('lampr',(.9,.25,.08),.4,5.);mat('lampg',(1.,.62,.22),.4,6.);mat('cloth_r',(.38,.03,.03),.9);mat('enamw',(.85,.84,.79),.15)
A3,B3,H3=3.3,4.6,3.42;out=lambda z:B3*(pr_(z) if z<1.3 else 1-.155*max(0,(z-1.3)/(H3-1.3))**2.1)   # the outer wall keeps the ship's curve and ends in a ceiling
def holed(x0,x1,z0,z1,holes,m,g=.0,dz=.16,inside=False):  # a wall on that curve with openings, or (inside) the panes in them
    P=[];E_=[]
    def loop(Q):
        k=len(P);P.extend(V2(q) for q in Q);E_.extend((k+i,k+(i+1)%len(Q)) for i in range(len(Q)))
    nz=max(2,round((z1-z0)/dz));Zs=np.linspace(z0,z1,nz+1);loop([(x0,z) for z in Zs]+[(x1,z) for z in Zs[::-1]])
    for h in holes:loop(h)
    for x in np.arange(x0+.2,x1-.1,.3):P.extend(V2((x,z)) for z in Zs[1:-1])
    def inp(p,h):
        c_=False;j=len(h)-1
        for i in range(len(h)):
            if (h[i][1]>p[1])!=(h[j][1]>p[1]) and p[0]<(h[j][0]-h[i][0])*(p[1]-h[i][1])/(h[j][1]-h[i][1])+h[i][0]:c_=not c_
            j=i
        return c_
    v,_,f,*_r=_geo.delaunay_2d_cdt(P,E_,[],0,1e-5);keep=[]
    for q in f:
        c_=(sum(v[i].x for i in q)/3,sum(v[i].y for i in q)/3)
        if any(inp(c_,h) for h in holes)==inside:keep.append(q)
    return reg(new('holed',[(p.x,out(p.y)+g,p.y) for p in v],keep),m,smooth=False)
def on3(x,z,g=.0):return (x,out(z)-g,z)
def frame(h,r,m,g=.02):return tube([on3(x,z,g) for x,z in h+h[:1]],r,m,8)
def rrect(x0,x1,z0,z1,r,n=7):  # an opening with round corners, points dense enough to follow the curve
    Q=[]
    for cx,cz_,a in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):Q+=[(cx+r*cos(rad(a+90*i/n)),cz_+r*sin(rad(a+90*i/n))) for i in range(n+1)]
    R=[]
    for p,q in zip(Q,Q[1:]+Q[:1]):k=max(1,int(math.dist(p,q)/.2));R+=[(p[0]+(q[0]-p[0])*i/k,p[1]+(q[1]-p[1])*i/k) for i in range(k)]
    return R
def horseshoe(c_,w,z0,zs,za):  # a Moorish arch: straight jambs, then a pointed horseshoe
    R=[(c_-w/2,z) for z in np.linspace(z0,zs,8)][::-1];R+=[(c_+x,z0) for x in np.linspace(-w/2,w/2,7)[1:-1]];R+=[(c_+w/2,z) for z in np.linspace(z0,zs,8)]
    T=np.linspace(0,1,10);side_=[(c_+w*(.5+.075*sin(pi*min(1,t*1.6)))*cos(t*pi/2)**.75 if t<1 else c_,zs+.03+(za-zs-.03)*(sin(t*pi/2)**1.25)) for t in T]
    R+=side_[:-1]+[(c_,za)]+[(2*c_-x,z) for x,z in side_[:-1]][::-1];return R
def boards(x0,x1,z0,z1,f,w=.135,horizontal=True,seed=1):  # lining boards; f(u,z) gives the point on the wall
    r=np.random.default_rng(seed)
    for z in np.arange(z0,z1-.01,w):
        u=x0-r.uniform(0,1.2)
        while u<x1:
            e=u+r.uniform(1.4,2.6);a_,b_=max(u,x0),min(e,x1);u=e
            if b_-a_>.03:zt=min(z+w-.006,z1);reg(new('bd',[f(a_,z),f(b_-.004,z),f(b_-.004,zt),f(a_,zt)],[(0,1,2,3)]),'ced%d'%r.integers(3),smooth=False)
def tiled(pts,m,s=1.0):  # a flat tiled quad; pts: corners in order, size from its edges
    a_,b_=(Vector(pts[1])-Vector(pts[0])).length/s,(Vector(pts[3])-Vector(pts[0])).length/s;return uvface(pts,m,[(0,0),(a_,0),(a_,b_),(0,b_)])
def drape_(x,s,m='navy',z1=3.02,zt=1.20,w=.62):  # a tied-back curtain hanging before the window wall; s: the side it is tied to
    n,k=34,16;V=[]
    for j in range(k+1):
        z=z1+(.10-z1)*j/k;q=abs(z-zt)/(z1-zt) if z>zt else abs(z-zt)/(zt-.1)*.45;ww=w*(.34+.66*min(1,q)**.8)
        for i in range(n+1):u=i/n;V.append((x-s*ww*u,out(max(z,.45))-.13-.045*sin(u*2*pi*5+j*.05)-.02*(1-q),z))
    reg(new('drp',V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)]),m);tube([(x+s*.02,out(zt)-.05,zt+.12),(x-s*w*.2,out(zt)-.21,zt),(x-s*w*.38,out(zt)-.08,zt+.03)],.022,'gilt',6)
def cornice(m='gilt',z=H3,ends=True):
    for dz,r9 in((-.05,.045),(-.13,.02)):tube([(-A3,out(z+dz)-.05,z+dz),(A3,out(z+dz)-.05,z+dz)],r9,m,8);tube([(-A3,.05,z+dz),(A3,.05,z+dz)],r9,m,8);[tube([(s*(A3-.05),.0,z+dz),(s*(A3-.05),out(z+dz),z+dz)],r9,m,8) for s in(-1,1)]
def endwalls(m,low=None,dado=1.05):
    for s in(-1,1):
        Z=np.linspace(0,H3+.1,16);V=[(s*A3,-.03,0)]+[(s*A3,out(z),z) for z in Z]+[(s*A3,-.03,H3+.1)];reg(new('endc',V,[tuple(range(len(V)))]),m,smooth=False)
        if low:
            x0,x1=sorted((s*A3,s*(A3-.03)));B_(I4,x0,x1,0,out(.3),0,dado,low,bev=0);B_(I4,min(s*A3,s*(A3-.06)),max(s*A3,s*(A3-.06)),0,out(1.),dado,dado+.05,'mahog2',bev=.01)
            for k in range(4):B_(I4,*sorted((s*(A3-.03),s*(A3-.045))),.1+1.03*k,.1+1.03*k+.9,.12,dado-.12,'mahog2',bev=.01)
def topc(m,z=H3+.02):B_(I4,-A3-.05,A3+.05,-.05,out(H3)+.1,z,z+.04,m,bev=0)
def clad(m):B_(I4,-A3-.1,A3+.1,-.10,B3+.15,-.12,-.05,m,bev=0)
def oldman(kind,M,to,medals=0,cap=None,num=None):
    k=set(bpy.data.objects);MAN0(kind,M,to);bpy.context.view_layer.update();new_=[o for o in bpy.data.objects if o not in k and o.type=='MESH'];W=M.inverted();P=[];F_=[]
    for o in new_:
        R=W@o.matrix_world;P+=[R@v.co for v in o.data.vertices]
    nz_={'bench':1.27,'suit':1.27,'shower':1.47,'bath':.42}[kind]
    def chest(x,z):
        q=[p for p in P if abs(p.x-x)<.045 and abs(p.z-z)<.05 and p.z<nz_-.06];return max(q,key=lambda p:p.y) if q else None
    if medals:  # a row of decorations pinned on nothing at all
        for i in range(medals):
            x=.045+.062*i;p=chest(x,nz_-.20)
            if p:
                y=p.y+.012;r9=['cloth_r','navy','wh'][i%3];put(reg(new('rib',[(x-.022,y,p.z+.055),(x+.022,y,p.z+.055),(x+.016,y+.012,p.z-.005),(x-.016,y+.012,p.z-.005)],[(0,1,2,3)]),r9,smooth=False),M);L_(M@Tr(x,y+.008,p.z-.03)@Rx(-90),[(.030,0),(.030,.008),(.014,.014),(0,.014)],'gilt',10 if i%2 else 6)
    if cap:
        H=[p for p in P if p.z>nz_+.12];top=max(p.z for p in H);return top
    return None
def watch(s,z=2.35,y=1.9,k=.42):  # the turn clock, on an end wall
    clock_(Tr(s*(A3-.12),y,z)@Rz(90),k=k)
# ---------------------------------------------------------------- 1. the sauna: a closed cedar room, benches in tiers like a theatre, one great window on the war
def cedarshell(duck=True):
    hole=rrect(-2.75,2.75,.92,2.95,.55);holed(-A3,A3,0,H3+.02,[hole],'ced0');clad('mahog');endwalls('ced1')
    # the boards over the same wall, cut at the window by a broad frame
    for s in(-1,1):boards(-.02,out(.5)-.04,.02,H3,lambda u,z,s=s:(s*(A3-.012),min(u,out(z)-.01),z),seed=4+s)
    r=np.random.default_rng(2)
    for z in np.arange(0,H3,.135):
        zz=z+.0675;ins=[x for x in hole if abs(x[1]-zz)<.2];seg=[(-A3,A3)]
        if .92<zz<2.95:
            e=.55;dx=0 if .92+e<zz<2.95-e else e-(e*e-(min(zz-.92,2.95-zz)-e)**2)**.5;seg=[(-A3,-2.75+dx-.02),(2.75-dx+.02,A3)]
        for p,q in seg:reg(new('bd',[(p,out(z)-.012,z+.003),(q,out(z)-.012,z+.003),(q,out(z+.13)-.012,z+.13),(p,out(z+.13)-.012,z+.13)],[(0,1,2,3)]),'ced%d'%r.integers(3),smooth=False)
    frame(hole,.085,'mahog2',.03);frame(hole,.022,'gilt',.11);holed(-A3,A3,0,H3+.02,[hole],'pane',inside=True)
    for x in(-.95,.95):tube([on3(x,z,.02) for z in np.linspace(.92,2.95,14)],.034,'mahog2',8);tube([on3(x,z,.052) for z in np.linspace(.96,2.91,14)],.008,'gilt',5)
    B_(I4,-2.9,2.9,out(.9)-.22,out(.9)+.02,.80,.86,'mahog2',bev=.015)
    # inner wall, ceiling: a shallow barrel of boards with three mahogany bows
    wallh(Tr(0,-.02,0),[(A3,0),(-A3,0),(-A3,H3+.05),(A3,H3+.05)][::-1],circ(.245,0,1.56),(0,1.56),'ced1',th=.004)
    for z in np.arange(0,H3,.135):
        for p,q in(((-A3,-.58),(.58,A3)) if z<2.2 else((-A3,A3),)):reg(new('bd',[(p,.0,z+.003),(q,.0,z+.003),(q,.0,z+.13),(p,.0,z+.13)],[(0,1,2,3)]),'ced%d'%r.integers(3),smooth=False)
    yc=out(H3);zc=lambda y:H3-.12+.30*(1-(2*y/yc-1)**2)
    Y9=np.linspace(0,yc,32)
    for a_,b_ in zip(Y9,Y9[1:]):reg(new('bd',[(-A3,a_+.003,zc(a_)),(A3,a_+.003,zc(a_)),(A3,b_-.003,zc(b_)),(-A3,b_-.003,zc(b_))],[(0,1,2,3)]),'ced%d'%r.integers(3),smooth=False)
    topc('ced0',H3+.3);reg(new('back9',[p for y in Y9 for p in((-A3,y,zc(y)+.02),(A3,y,zc(y)+.02))],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(31)]),'ced1')
    for x in(-A3+.05,-1.1,1.1,A3-.05):tube([(x,y,zc(y)-.03) for y in Y9],.05,'mahog2',8);tube([(x,y,zc(y)-.085) for y in Y9],.010,'gilt',5)
    # the floor: pale duckboards over warm tile
    if duck:tiled([(-A3,-.02,0),(A3,-.02,0),(A3,B3*.92,0),(-A3,B3*.92,0)],'t_plain',1.3)
    if not duck:return
    for x in np.arange(-2.9,2.95,.118):B_(I4,x,x+.095,1.75,4.02,.03,.055,'ash',bev=0)
    for y in(1.95,2.9,3.85):B_(I4,-2.9,2.95,y-.03,y+.03,.003,.03,'mahog',bev=0)
def sauna():
    cedarshell()
    # two tiers on either side of the door, like the stalls of an opera
    for s in(-1,1):
        x0,x1=sorted((s*.78,s*(A3-.02)))
        for y0,y1,z in((.86,1.50,.47),(.02,.84,.94)):
            [B_(I4,x0,x1,y,y+.095,z-.035,z,'ced%d'%(i%3),bev=.006) for i,y in enumerate(np.arange(y0,y1-.05,.107))];B_(I4,x0,x1,y1-.05,y1-.02,z-.14,z-.03,'mahog2',bev=.006);tube([(x0,y1-.015,z-.085),(x1,y1-.015,z-.085)],.010,'gilt',5)
            [B_(I4,x-.03,x+.03,y1-.12,y1-.06,0,z-.03,'mahog2',bev=.005) for x in np.linspace(x0+.06,x1-.06,4)]
        for z in np.arange(1.12,1.75,.14):B_(I4,x0+.05,x1-.05,.02,.045,z,z+.10,'ced2',bev=.008)   # a back to lean on
        xe=s*.78;B_(I4,xe-.03,xe+.03,.02,1.50,0,.50,'mahog2',bev=.01);B_(I4,xe-.03,xe+.03,.02,.84,.5,1.0,'mahog2',bev=.01);tube([(xe,1.46,.5),(xe,1.44,.92),(xe,.86,1.40),(xe,.06,1.40)],.022,'brass2',7)
    eye=(.1,3.0,1.7)
    for kd_,x,t_,md in(('bench',-2.75,1,3),('bench',-1.25,1,4),('bench',-2.0,0,2),('bench',1.25,0,3),('bench',2.0,1,4)):
        oldman(kd_,Tr(x,(.52 if t_ else 1.16),.47 if t_ else 0),eye,md)
    # the stove: no fire under a balloon, so the hot exhaust of the engine goes through copper coils under a basket of stones
    M=Tr(A3-.50,2.55,0);B_(M,-.42,.42,-.48,.48,.0,.10,'mahog',bev=.01);L_(M,[(.38,.10),(.40,.16),(.36,.20),(.36,.74),(.41,.80),(.41,.86),(.34,.88),(0,.84)],'copp',28);[hp_(M,(0,0,z),.375,.022,'brass2',n=30) for z in(.28,.40,.52,.64)]
    g=np.random.default_rng(8)
    for i in range(46):q=.30*g.random()**.5;t=g.uniform(0,6.28);ball(M,(q*cos(t),q*sin(t),.90+.16*(1-(q/.31)**2)*g.random()+.02),g.uniform(.05,.085),'hotst',8,s=(1,g.uniform(.7,1.2),.75))
    [tube([(A3-.14,2.55+d,.45),(A3-.10,2.55+d,1.0),(A3-.10,2.55+d,zc(2.55)-.02)],.045,'copp',9) for d in(-.13,.13)];[hp_(Tr(A3-.10,2.55+d,z),(0,0,0),.05,.012,'brass2',n=16) for d in(-.13,.13) for z in(1.1,2.0,2.9)]
    tube([(A3-.98,2.0,.0),(A3-.98,2.0,.72),(A3-.98,3.10,.72),(A3-.98,3.10,0)],.020,'brass2',7)
    # a pail with its ladle; the needle shower in the other corner; the rider at the window; the pull cord
    P0=Tr(1.75,3.55,.055);L_(P0,[(.15,0),(.185,.30),(.17,.30),(.14,.02),(0,.02)],'ced2',20);[hp_(P0,(0,0,z),.155+.10*z,.010,'brass2',n=22) for z in(.07,.23)];tube([P0@Vector(p) for p in((-.18,0,.29),(-.12,0,.50),(.12,0,.50),(.18,0,.29))],.008,'brass2',5);tube([P0@Vector((.02,0,.20)),P0@Vector((.14,.06,.62))],.011,'ash',6)
    M=Tr(-1.72,3.0,.05)@Rz(0);saddle(M);oldman('suit',M@Tr(0,-.10,.47),(-1.72,9,1.5),4)
    steamcab(Tr(-A3+.50,2.35,0)@Rz(-90));MAN0('bench',Tr(-A3+.50,2.35,0)@Rz(-90)@Tr(0,-.17,.03),eye)
    plate(Tr(-A3+.03,1.20,2.22)@Rz(90)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125)
    bigmap(Tr(A3-.05,1.15,1.72)@Rz(-90)@Rz(0),.95);watch(1,2.92,1.15,.40);knockdoor(Tr(0,0,0),'italy:stand')
    for x in(-2.0,2.0):lampw(Tr(x,.0,2.45));glow((x,.45,2.45),5,(1,.72,.42),.10)
    glow((0,2.2,3.0),15,(1,.80,.55),.5);glow((A3-.5,2.55,1.35),5,(1,.45,.20),.2)
def mist_(d=.045,box=(-A3,A3,0,4.2,0,3.4)):  # a thin haze for the steam
    m=bpy.data.materials.new('haze');m.use_nodes=True;N=m.node_tree.nodes;N.remove(N['Principled BSDF']);v=N.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=d;v.inputs['Anisotropy'].default_value=.3;m.node_tree.links.new(v.outputs[0],N['Material Output'].inputs['Volume']);MATS['haze']=m;B_(I4,box[0]+.02,box[1]-.02,box[2]+.02,box[3]-.02,box[4]+.01,box[5]-.02,'haze',bev=0)
# ---------------------------------------------------------------- 2. the Turkish bath, after the cooling room of the great liners: blue-green tiles, crimson ceiling with gilded beams, bronze lanterns
def turkish():
    cs=(-2.15,0.,2.15);W_=1.62;HO=[horseshoe(c_,W_,.80,2.05,3.08) for c_ in cs];o=holed(-A3,A3,0,H3+.02,HO,'t_plain')
    u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(o.data.vertices[l.vertex_index].co.x/1.0,o.data.vertices[l.vertex_index].co.z/1.0)) for l in o.data.loops]
    clad('mahog')
    g=np.random.default_rng(9)
    for c_,h in zip(cs,HO):
        frame(h,.060,'gilt',.03);frame([(c_+(x-c_)*1.10,max(.72,1.94+(z-1.94)*1.045)) for x,z in h],.020,'teakd',.012)
        lo=[(x,min(z,2.06)) for x,z in h if z<=2.06];lo=[p for i,p in enumerate(lo) if i==0 or p!=lo[i-1]];up=[(c_-W_/2-.02+.0,2.06)]+[p for p in h if p[1]>2.07]
        # clear below, leaded colours in the arch
        low=rrect(c_-W_/2+.01,c_+W_/2-.01,.81,2.06,.01,1);holed(-A3,A3,0,H3+.02,[low],'pane',inside=True);B_(I4,c_-W_/2,c_+W_/2,out(2.06)-.05,out(2.06)+.0,2.04,2.09,'gilt',bev=.01);tube([on3(c_,z,.02) for z in np.linspace(.8,2.06,8)],.020,'gilt',6)
        C0=(c_,2.08);arc=[p for p in h if p[1]>2.07];R0=.34
        fan=[(c_+R0*cos(t),2.09+R0*sin(t)) for t in np.linspace(0,pi,len(arc))]
        arc=sorted(arc,key=lambda p:math.atan2(p[1]-2.08,p[0]-c_));mid=[((a_[0]+b_[0])/2,(a_[1]+b_[1])/2) for a_,b_ in zip(arc,fan)]
        for i in range(len(arc)-1):
            for Qa,Qb,cc in((fan,mid,i%2),(mid,arc,3 if i%2 else 2*(i%4==0) or 4)):reg(new('stg',[on3(*p) for p in(Qa[i],Qa[i+1],Qb[i+1],Qb[i])],[(0,1,2,3)]),'st%d'%cc,smooth=False)
            tube([on3(*fan[i],.005),on3(*mid[i],.005),on3(*arc[i],.005)],.007,'brown_',4)
        reg(new('sth',[on3(*C0)]+[on3(*p) for p in fan],[(0,i,i+1) for i in range(1,len(fan))]),'st1',smooth=False)
        for L9 in(fan,mid):tube([on3(*p,.005) for p in L9],.008,'brown_',4)
    for s in(-1,1):
        x=s*(A3-.01);Z=np.linspace(0,H3+.05,14);V=[(x,-.02,0)]+[(x,out(z),z) for z in Z]+[(x,-.02,H3+.05)];uvface(V,'t_plain',[(p[1]/1.,p[2]/1.) for p in V]);x=s*(A3-.016);tiled([(x,0,1.0),(x,out(1.),1.0),(x,out(1.25),1.25),(x,0,1.25)],'t_star',.99)
        uvface([(x,0,2.55),(x,out(2.55),2.55),(x,out(2.95),2.95),(x,0,2.95)],'crim',[(0,0)]*4);[tube([(x,0,z),(x,out(z),z)],.014,'gilt',5) for z in(1.0,1.25)]
        for y in np.arange(.14,out(2.9)-.08,.235):
            q=x-s*.012;tube([(q,y-.09,2.58),(q,y-.09,2.74),(q,y-.05,2.84),(q,y,2.90),(q,y+.05,2.84),(q,y+.09,2.74),(q,y+.09,2.58)],.010,'gilt',4)
    wallh(Tr(0,-.02,0),[(A3,0),(-A3,0),(-A3,H3+.05),(A3,H3+.05)][::-1],circ(.245,0,1.56),(0,1.56),'teakd',th=.004)
    for a_,b_ in((-A3,-.62),(.62,A3)):tiled([(a_,.005,0),(b_,.005,0),(b_,.005,2.55),(a_,.005,2.55)],'t_plain',1.0);tiled([(a_,.012,1.0),(b_,.012,1.0),(b_,.012,1.25),(a_,.012,1.25)],'t_star',.99);[tube([(a_,.014,z),(b_,.014,z)],.014,'gilt',5) for z in(1.0,1.25)];uvface([(a_,.012,2.55),(b_,.012,2.55),(b_,.012,2.95),(a_,.012,2.95)],'crim',[(0,0)]*4)
    tiled([(-.62,.005,2.25),(.62,.005,2.25),(.62,.005,2.55),(-.62,.005,2.55)],'t_plain',1.0)
    for z in(2.55,2.95):tube([(-A3,.03,z),(A3,.03,z)],.030,'gilt',7);[tube([(s*(A3-.03),0,z),(s*(A3-.03),out(z),z)],.030,'gilt',7) for s in(-1,1)]
    for x in np.arange(-A3+.14,A3,.235):  # a carved frieze of little gilded arches
        tube([(x-.09,.03,2.58),(x-.09,.03,2.74),(x-.05,.03,2.84),(x,.03,2.90),(x+.05,.03,2.84),(x+.09,.03,2.74),(x+.09,.03,2.58)],.010,'gilt',4);L_(Tr(x,.02,2.72)@Rx(-90),[(.032,0),(.02,.014),(0,.016)],'gilt',8)
    # ceiling: deep crimson between gilded beams
    topc('crim',H3)
    for x in np.linspace(-A3,A3,7):B_(I4,x-.07,x+.07,0,out(H3),H3-.13,H3,'teakd',bev=.01);tube([(x,0,H3-.14),(x,out(H3),H3-.14)],.020,'gilt',6)
    for y in(.06,1.32,2.58,out(H3)-.06):B_(I4,-A3,A3,y-.06,y+.06,H3-.11,H3,'teakd',bev=.01);tube([(-A3,y,H3-.12),(A3,y,H3-.12)],.016,'gilt',6)
    for i in range(6):
        for j in range(3):L_(Tr(-A3+.55+1.1*i,.69+1.26*j,H3)@Rx(180),[(.16,0),(.17,.015),(.06,.03),(.05,.06),(0,.07)],'gilt',8)
    def lantern(x,y,z,lit='lampg'):
        tube([(x,y,H3-.05),(x,y,z+.34)],.007,'brass2',4);M=Tr(x,y,z);L_(M,[(0,-.02),(.05,0),(.03,.03),(.10,.06),(.14,.16),(.10,.25),(.045,.29),(.05,.31),(0,.36)],'brass2',8);L_(M,[(.105,.065),(.148,.16),(.105,.245)],lit,8);[tube([M@Vector((r9*cos(t),r9*sin(t),z9)) for r9,z9 in((.10,.06),(.158,.16),(.10,.25))],.007,'brass2',4) for t in np.linspace(0,2*pi,9)[:-1]];glow((x,y,z-.10),5,(1,.62,.30),.12)
    for x,y,l_ in((-2.2,1.5,'lampg'),(2.2,1.5,'lampg'),(0,2.0,'lampr'),(-2.2,3.1,'lampr'),(2.2,3.1,'lampr')):lantern(x,y,2.42,l_)
    # floor and pool: an eight-sided tank let into the floor, steps on the door side
    PX_,PY_=0,2.72;R1=(1.55,1.14);oct_=lambda k,z:[(PX_+R1[0]*k*cos(t)*1.0,PY_+R1[1]*k*sin(t),z) for t in np.linspace(pi/8,2*pi+pi/8,9)[:-1]]
    Pq=[V2((x,y)) for x,y in((-A3,-.02),(A3,-.02),(A3,B3*.92),(-A3,B3*.92))]+[V2(p[:2]) for p in oct_(1.12,0)];v,_,f,*_r=_geo.delaunay_2d_cdt(Pq,[(i,(i+1)%4) for i in range(4)]+[(4+i,4+(i+1)%8) for i in range(8)],[],0,1e-5)
    keep=[q for q in f if not all(i>=4 for i in q)];uo=new('flt',[(p.x,p.y,0) for p in v],keep);ul=uo.data.uv_layers.new(name='u');[setattr(ul.data[l.index],'uv',(v[l.vertex_index].x/1.24,v[l.vertex_index].y/1.24)) for l in uo.data.loops];uo.data.materials.append(MATS['t_floor']);OBJ.append(uo)
    rings=[(1.12,0),(1.12,.34),(1.0,.34),(1.0,-.92)];V=[p for k,z in rings for p in oct_(k,z)];reg(new('pool1',V[8:],[(8*a+i,8*a+(i+1)%8,8*a+8+(i+1)%8,8*a+8+i) for a in range(1) for i in range(8)]),'teakd',smooth=False)
    for (k0,z0),(k1,z1),m in((rings[0],rings[1],'t_star'),(rings[2],rings[3],'t_plain')):
        a_,b_=oct_(k0,z0),oct_(k1,z1);[tiled([a_[i],a_[(i+1)%8],b_[(i+1)%8],b_[i]],m,.68 if m=='t_star' else 1.) for i in range(8)]
    reg(new('pbot',oct_(1.0,-.92),[tuple(range(8))]),'tgreen',smooth=False);reg(new('pwat',oct_(1.0,.20),[tuple(range(8))]),'bathw',smooth=False);tube(oct_(1.0,.35)+oct_(1.0,.35)[:1],.022,'gilt',6);tube(oct_(1.12,.35)+oct_(1.12,.35)[:1],.030,'gilt',6)
    for y0,z in((PY_-R1[1]*1.04-.42,.17),):B_(I4,-.45,.45,y0,y0+.34,0,z,'teakd',bev=.01)
    for s in(-1,1):tube([(s*.5,1.14,.0),(s*.5,1.14,.95),(s*.5,1.5,1.15),(s*.5,1.78,.95),(s*.5,1.80,.1)],.022,'brass2',7)
    # a lion's head lets the ballast water in; the cord lets it out
    M=Tr(0,out(.62)-.10,.66)@Rx(90);ball(M,(0,0,.02),.13,'gilt',16);hp_(M,(0,0,0),.15,.04,'gilt',n=18);ball(M,(0,-.05,.13),.05,'gilt',10);tube([(0,out(.6)-.24,.60),(0,out(.6)-.42,.44),(0,out(.6)-.48,.21)],.030,'fallw',8)
    tube([(-.60,1.72,H3-.1),(-.60,1.72,1.72)],.009,'rope',5);L_(Tr(-.60,1.72,1.52),[(0,0),(.028,.01),(.032,.10),(.02,.18),(.03,.2),(0,.22)],'enam',16)
    # the men are the ship's trim: one is being weighed on a jockey's scale, the others wait on a bench that runs on rails
    eye=(-.2,1.6,1.7)
    for y in(.62,1.02):B_(I4,-A3+.05,-.80,y-.022,y+.022,.0,.045,'brass2',bev=.004)
    X0,X1=-2.95,-1.05;M=I4
    for x in(X0+.2,X1-.2):[L_(Tr(x,y-.03,.13)@Rx(-90),[(.12,0),(.12,.015),(.095,.018),(.095,.05),(.03,.055),(.03,.07),(0,.07)],'brass2',18) for y in(.62,1.02)]
    B_(M,X0,X1,.50,1.10,.22,.31,'teakd',bev=.02);B_(M,X0+.03,X1-.03,.42,1.08,.33,.45,'cloth_r',bev=.045);B_(M,X0,X1,.30,.40,.24,1.22,'teakd',bev=.02);B_(M,X0+.06,X1-.06,.395,.44,.52,1.14,'cloth_r',bev=.02);tube([(X0-.01,.35,1.25),(X1+.01,.35,1.25)],.028,'gilt',7)
    for x in(X0,X1):tube([(x,.42,.95),(x,.95,.92),(x,1.05,.80),(x,1.05,.30)],.026,'gilt',7)
    for i,x in enumerate((-2.55,-2.0,-1.45)):
        oldman(('bench','suit','bench')[i],Tr(x,.72,0),eye);L_(Tr(x,.03,2.02)@Rx(-90),[(.13,0),(.13,.014),(.11,.018),(0,.018)],'gilt',26);text(str(i+1),Tr(x,.052,2.02)@Rx(90)@Ry(180),.16,'ink','sign',.002)
    sx,sy=2.15,.82   # the scale
    B_(Tr(sx,sy,0),-.62,.62,-.34,.34,0,.09,'mahog',bev=.02);L_(Tr(sx,sy-.18,.09),[(.07,0),(.05,.06),(.035,.2),(.035,1.9),(.055,1.94),(.03,2.02),(0,2.06)],'brass2',18);tl=.085;tube([(sx-.62,sy-.18,1.92+tl),(sx,sy-.18,1.98),(sx+.62,sy-.18,1.92-tl*.2)],.024,'brass2',8)
    for s,zb in((-1,.42),(1,.36)):
        x=sx+s*.62;zt=1.92+(tl if s<0 else -tl*.2)
        if s>0:
            [tube([(x,sy-.18,zt),(x+dx,sy-.08+dy,zb+.06)],.008,'brass2',4) for dx in(-.27,.27) for dy in(-.22,.26)];B_(Tr(x,sy-.06,zb),-.29,.29,-.25,.29,.0,.06,'cloth_r',bev=.02)
        else:
            [tube([(x,sy-.18,zt),(x+.22*cos(t),sy-.10+.22*sin(t),zb+.08)],.007,'brass2',4) for t in(.5,2.6,4.7)];L_(Tr(x,sy-.10,zb),[(0,0),(.20,.02),(.25,.08),(.235,.08),(.19,.035),(0,.02)],'brass2',24);[L_(Tr(x+dx,sy-.10+dy,zb+.03),[(r9,0),(r9,h9),(r9*.4,h9+.01),(r9*.3,h9+.05),(0,h9+.055)],'brass2',14) for dx,dy,r9,h9 in((-.06,.05,.075,.16),(.09,-.02,.055,.12),(.02,-.11,.05,.10),(.10,.10,.035,.07))]
    oldman('bench',Tr(sx+.62,sy-.02,-.03),eye)
    oldman('bath',Tr(.95,3.05,.10)@Rz(120),eye);MAN0('duck',Tr(-.55,2.45,.20)@Rz(40),None)
    M=Tr(A3-.62,3.30,0)@Rz(90);needle(M);oldman('shower',M@Tr(0,0,.03),eye)
    steamcab(Tr(-A3+.52,2.65,0)@Rz(-90));MAN0('bench',Tr(-A3+.52,2.65,0)@Rz(-90)@Tr(0,-.17,.03),eye)
    plate(Tr(-A3+.03,1.45,2.02)@Rz(90)@Rx(90),'THESE MEN\nARE BALLAST',1.06,.42,.125)
    bigmap(Tr(A3-.06,1.95,1.25)@Rz(-90),1.05);watch(1,2.50,1.95,.36);knockdoor(Tr(0,0,0),'italy:stand')
    glow((0,2.3,2.9),26,(1,.84,.64),.5)
def gymends():
    for o in [o for o in OBJ if o.name.startswith('endc') and o.data.vertices[0].co.x>0]:OBJ.remove(o);bpy.data.objects.remove(o)
    cy,cz_,r9=3.02,2.45,.62;P=[V2((-.03,0)),V2((-.03,H3+.1))]+[V2((out(z),z)) for z in np.linspace(H3+.1,0,16)];n=len(P);k=40;P+=[V2((cy+r9*cos(2*pi*i/k),cz_+r9*sin(2*pi*i/k))) for i in range(k)];v,_,f,*_r=_geo.delaunay_2d_cdt(P,[(i,(i+1)%n) for i in range(n)]+[(n+i,n+(i+1)%k) for i in range(k)],[],1,1e-5)
    reg(new('endr',[(A3,p.x,p.y) for p in v],[q for q in f if math.hypot(sum(v[i].x for i in q)/3-cy,sum(v[i].y for i in q)/3-cz_)>r9*.985]),'upper',smooth=False);C9=[(A3-.02,cy+r9*cos(t),cz_+r9*sin(t)) for t in np.linspace(0,2*pi,41)];tube(C9,.045,'gilt',8);reg(new('endp',C9[:-1],[tuple(range(40))]),'pane',smooth=False)
    M=Tr(A3+1.15,3.02,2.62)@Rz(0)   # the propeller of laminated wood
    for a9 in(35,215):
        W=M@Rx(a9);V=[];[V.extend((W@Vector((.05*sin(t9),y9,-w9)),W@Vector((-.05*sin(t9),y9,w9)))) for y9,w9,t9 in((.08,.07,1.2),(.4,.13,.9),(.9,.17,.6),(1.3,.13,.4),(1.5,.04,.3))];reg(new('bld9',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)]),'mahog2')
    L_(M@Ry(90),[(0,-.1),(.12,-.08),(.12,.08),(0,.16)],'brass2',20)
    for s in(-1,1):
        x=s*(A3-.012);q=[(x,.25,1.22),(x,2.25 if s>0 else 3.9,1.22),(x,2.25 if s>0 else 3.9,3.1),(x,.25,3.1)];uvface(q,'silk_',[(y/2.1,z/2.1) for _,y,z in q]);tube(q+q[:1],.022,'gilt',6)
# ---------------------------------------------------------------- 3. the gymnasium bath: white and gold under a painted sky, and the riders turn the ship's propeller
def gymbath():
    xs=np.linspace(-A3,A3,5);HO=[rrect(a_+.13,b_-.13,.62,3.02,.28,5) for a_,b_ in zip(xs,xs[1:])];holed(-A3,A3,0,H3+.02,HO,'enamw');clad('mahog');endwalls('upper','mahog');gymends()
    for h in HO:frame(h,.045,'gilt',.02)
    holed(-A3,A3,0,H3+.02,HO,'pane',inside=True);[tube([on3(x,2.35,.015) for x in(a_+.13,b_-.13)],.018,'gilt',6) for a_,b_ in zip(xs,xs[1:])]
    B_(I4,-A3,A3,out(.5)-.14,out(.5)+.02,.50,.57,'mahog2',bev=.015);V=[(x,out(z)-.03,z) for x in(-A3,A3) for z in(0,.17,.34,.5)];reg(new('lwb',V,[(i,4+i,5+i,1+i) for i in range(3)]),'mahog',smooth=False)
    for x in xs[1:-1]:tube([on3(x,z,.06) for z in np.linspace(.57,3.1,12)],.032,'enamw',8);L_(Tr(x,out(3.1)-.06,3.08),[(.04,0),(.09,.10),(.12,.16),(.12,.19),(0,.19)],'gilt',14)
    backr(A3,hole=1,low='mahog',up='upper');floorr(A3,B3);topc('upper2');cornice()
    # the painted sky in a gilded oval
    n=72;rx,ry,yc=2.45,1.35,1.98;V=[(0,yc,H3+.0)]+[(rx*cos(2*pi*i/n),yc+ry*sin(2*pi*i/n),H3-.0) for i in range(n)];'oval_' in MATS or picture('oval_','/tmp/bld/ceil_oval.png',.75);o=new('oval',V,[(0,1+(i+1)%n,1+i) for i in range(n)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',(.5+V[l.vertex_index][0]/rx*.48,.5+(V[l.vertex_index][1]-yc)/ry*.48)) for l in o.data.loops];o.data.materials.append(MATS['oval_']);OBJ.append(o);[tube([(rx*q*cos(t),yc+ry*q*sin(t),H3-.03) for t in np.linspace(0,2*pi,73)],r9,'gilt',8) for q,r9 in((1,.055),(1.09,.02))]
    for x,s in((-A3+.06,-1),(A3-.06,1)):drape_(x,s)
    # three sprung horses at the window; each drives a belt, the belts a shaft, the shaft the propeller outside
    sy,sz=3.02,2.62;tube([(-2.75,sy,sz),(A3+1.15,sy,sz)],.030,'bar_',10)
    for x in(-2.7,-.95,.85,2.75):tube([(x,sy,sz),(x,sy,H3)],.020,'brass2',6);L_(Tr(x-.05,sy,sz)@Ry(90),[(.055,0),(.055,.10),(0,.10)],'brass2',14)
    def wheel(x,y,z,r,w=.09):
        M=Tr(x-w/2,y,z)@Ry(90);L_(M,[(r-.03,0),(r,.0),(r+.006,w/2),(r,w),(r-.03,w),(r-.03,0)],'mahog2',36);[tube([M@Vector((.03*cos(t),.03*sin(t),w/2)),M@Vector(((r-.02)*cos(t),(r-.02)*sin(t),w/2))],.012,'brass2',5) for t in np.linspace(0,2*pi,7)[:-1]];L_(M,[(0,-.01),(.045,-.01),(.045,w+.01),(0,w+.01)],'brass2',14)
    def belt(x,y0,z0,r0,y1,z1,r1):
        P=[];d=math.atan2(z1-z0,y1-y0);L_n=math.dist((y0,z0),(y1,z1));b=math.acos((r0-r1)/L_n);P+=[(y0+r0*cos(t),z0+r0*sin(t)) for t in np.linspace(d+b,d+2*pi-b,20)]+[(y1+r1*cos(t),z1+r1*sin(t)) for t in np.linspace(d-b,d+b,14)];P+=P[:1]
        reg(new('belt',[(x+dx,y,z) for y,z in P for dx in(-.03,.03)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)]),'leathb')
    for k,x in enumerate((-1.95,-.05,1.85)):
        M=Tr(x,2.95,0);saddle(M);oldman('suit' if k!=1 else 'bench',M@Tr(0,-.10,.47),(x*.2,0,1.6) if k==1 else (x+(.8 if k else -.8),.2,1.7),0);xb=x+.47;wheel(xb,sy,.42,.30);belt(xb,sy,.42,.306,sy,sz,.137);wheel(xb,sy,sz,.13);tube([(x+.2,sy,.42),(xb+.05,sy,.42)],.020,'bar_',7)
    # the propeller on its bracket, seen through the end pane
    bx=A3+1.15
    # steam cabinets in a pair, the needle shower, a round plunge with the water cord
    eye=(0,1.6,1.7)
    for y in(.62,):
        M=Tr(-A3+.55,y+.02,0)@Rz(-62);steamcab(M);MAN0('bench',M@Tr(0,-.17,.03),eye)
    M=Tr(-A3+.50,1.72,0)@Rz(-90);steamcab(M);MAN0('suit',M@Tr(0,-.17,.03),eye)
    M=Tr(A3-.72,.74,0)@Rz(28);needle(M);oldman('shower',M@Tr(0,0,.03),eye)
    L_(Tr(A3-.72,.74,2.50),[(.0,0),(.30,.02),(.34,.08),(.34,.60),(.30,.66),(0,.68)],'copp',30);[hp_(Tr(A3-.72,.74,z),(0,0,0),.345,.014,'brass2',n=30) for z in(2.60,3.08)]
    tube([(A3-1.35,1.0,H3-.05),(A3-1.35,1.0,1.75)],.009,'rope',5);L_(Tr(A3-1.35,1.0,1.55),[(0,0),(.028,.01),(.032,.10),(.02,.18),(.03,.2),(0,.22)],'enam',16)
    plate(Tr(-A3+.03,1.45,2.15)@Rz(90)@Rx(90),'THESE MEN ARE\nTHE ENGINE',1.35,.52,.15)
    bigmap(Tr(-1.45,.07,1.28)@Rz(180),1.10);clock_(Tr(0,.12,2.90),k=.40);knockdoor(Tr(0,0,0),'italy:stand');[lampw(Tr(x,.03,2.02)) for x in(.82,)]
    B_(Tr(1.45,.10,0),-.28,.28,-.03,.03,1.45,1.50,'mahog2',bev=.01);[B_(Tr(1.45+d,.15,0),-.11,.11,-.03,.03,.92,1.50,m_,bev=.02) for d,m_ in((-.13,'wh'),(.13,'navy'))]
    for x in(-A3+.42,A3-.42):tubw(x,3.72,.24,.40);leafy(x,3.72,.38,16,.95,.10,.55,int(20+x),'leaf')
    [glow((x,1.5,3.1),12,(1,.88,.68),.4) for x in(-1.6,1.6)]

def floorpic(f):
    n=1024;im=_I3.new('RGB',(n,n),(226,218,198));d=_ID3.Draw(im);q=4;s_=n//q
    for i in range(q+1):
        for j in range(q+1):
            x,y=i*s_,j*s_;r9=s_*.20;d.polygon([(x-r9,y),(x,y-r9),(x+r9,y),(x,y+r9)],fill=(104,142,132))
            for dx,dy in((1,0),(0,1)):d.line((x+dx*r9,y+dy*r9,x+dx*(s_-r9),y+dy*(s_-r9)),fill=(186,176,152),width=5)
    im.save(f)
floorpic('/tmp/bld/nr_tfl_%d.png'%os.getpid());picture('t_floor','/tmp/bld/nr_tfl_%d.png'%os.getpid(),.28)
# ---------------------------------------------------------------- 4. the one to keep: a cedar locker room with a sauna bench and a hot pool, where some old men happen to be
def stonepic(f):
    n=1024;im=_I3.new('RGB',(n,n));d=_ID3.Draw(im);g=np.random.default_rng(6);q=8;s_=n//q
    for i in range(q):
        for j in range(q):v=int(g.integers(-9,10));d.rectangle((i*s_,j*s_,i*s_+s_,j*s_+s_),fill=(186+v,180+v,164+v),outline=(140,134,120),width=3)
    im.save(f)
def locker():
    cedarshell(False);stonepic('/tmp/bld/nr_st_%d.png'%os.getpid());picture('t_stone','/tmp/bld/nr_st_%d.png'%os.getpid(),.35)
    cx,cy,rx,ry=.86,2.90,1.52,1.02;el=lambda k,z,N=40,n=2.6:[(cx+(rx+k)*np.sign(cos(t))*abs(cos(t))**(2/n),cy+(ry+k)*np.sign(sin(t))*abs(sin(t))**(2/n),z) for t in np.linspace(0,2*pi,N+1)[:-1]]
    Pq=[V2(p) for p in((-A3,-.02),(A3,-.02),(A3,B3*.92),(-A3,B3*.92))]+[V2(p[:2]) for p in el(.05,0)];n4=len(Pq)-4;v,_,f,*_r=_geo.delaunay_2d_cdt(Pq,[(i,(i+1)%4) for i in range(4)]+[(4+i,4+(i+1)%n4) for i in range(n4)],[],0,1e-5);keep=[q for q in f if not all(i>=4 for i in q)]
    uo=new('flt',[(p.x,p.y,0) for p in v],keep);ul=uo.data.uv_layers.new(name='u');[setattr(ul.data[l.index],'uv',(v[l.vertex_index].x/1.6,v[l.vertex_index].y/1.6)) for l in uo.data.loops];uo.data.materials.append(MATS['t_stone']);OBJ.append(uo)
    # the pool: a big cedar tub let into the floor, one bench deep, warm water to the chest
    N=40;O0,O1,I1,I0=el(.10,0),el(.10,.50),el(-.04,.50),el(-.04,-.80)
    for k in range(N):
        j=(k+1)%N;reg(new('stv',[O0[k],O0[j],O1[j],O1[k]],[(0,1,2,3)]),'ced%d'%(k%3),smooth=False)
    reg(new('tin',I1+I0,[(k,(k+1)%N,N+(k+1)%N,N+k) for k in range(N)]),'ced1');reg(new('tbt',I0,[tuple(range(N))]),'ced0',smooth=False)
    rm=el(.15,.50)+el(.15,.55)+el(-.07,.55)+el(-.07,.50);reg(new('trim',rm,[(a_*N+k,a_*N+(k+1)%N,((a_+1)%4)*N+(k+1)%N,((a_+1)%4)*N+k) for a_ in range(4) for k in range(N)]),'mahog2',smooth=False)
    for z in(.14,.36):Q=el(.11,z);tube(Q+Q[:1],.013,'brass2',5)
    reg(new('wat',el(-.04,.38),[tuple(range(N))]),'hotw',smooth=False)
    for i,z in enumerate((.18,.36)):x=-1.52+.30*i;B_(I4,x,x+.31,2.30,3.10,z-.04,z,'ced2',bev=0);[B_(I4,x+.02,x+.29,y,y+.03,0,z-.04,'mahog2',bev=0) for y in(2.34,3.03)]
    for y in(2.26,3.14):tube([(-1.30,y,0),(-1.30,y,.95),(-.72,y,1.28),(-.42,y,1.16),(-.40,y,.42)],.020,'brass2',6)
    # left of the door: two tiers of bench. right: lockers, a changing bench, hats
    x0,x1=-A3+.02,-.78
    for y0,y1,z in((.80,1.42,.47),(.02,.78,.94)):
        [B_(I4,x0,x1,y,y+.135,z-.035,z,'ced%d'%(i%3),bev=0) for i,y in enumerate(np.arange(y0,y1-.05,.15))];B_(I4,x0,x1,y1-.05,y1-.02,z-.14,z-.03,'mahog2',bev=0);[B_(I4,x-.03,x+.03,y1-.12,y1-.06,0,z-.03,'mahog2',bev=0) for x in(x0+.06,(x0+x1)/2,x1-.06)]
    for z in np.arange(1.14,1.75,.19):B_(I4,x0+.05,x1-.05,.02,.045,z,z+.13,'ced2',bev=0)
    B_(I4,x1-.03,x1+.03,.02,1.42,0,.50,'mahog2',bev=0);B_(I4,x1-.03,x1+.03,.02,.78,.5,1.0,'mahog2',bev=0)
    w=.478
    for i in range(5):
        a_=.86+i*w;B_(I4,a_,a_+w,.02,.42,0,.10,'mahog',bev=0)
        if i==3:   # one stands open: a tailcoat on its hook
            for p in((a_,a_+.02,.02,.44,.1,1.98),(a_+w-.02,a_+w,.02,.44,.1,1.98),(a_,a_+w,.02,.04,.1,1.98)):B_(I4,*p,'mahog',bev=0)
            M=Tr(a_+.01,.44,0)@Rz(100);B_(M,0,w-.02,-.012,.012,.12,1.96,'ced1',bev=0);V=[(a_+w/2+x,.24+y,z) for z,h_ in((1.66,.05),(1.58,.17),(1.1,.13),(.55,.16)) for x,y in((-h_,0),(-h_*.5,.07),(h_*.5,.07),(h_,0))];reg(new('coat',V,[(4*r9+c9,4*r9+c9+1,4*r9+c9+5,4*r9+c9+4) for r9 in range(3) for c9 in range(3)]),'bk')
        else:
            B_(I4,a_,a_+w,.02,.42,.10,1.98,'mahog',bev=0);B_(I4,a_+.015,a_+w-.015,.42,.44,.12,1.96,'ced%d'%(i%3),bev=0);[B_(I4,a_+.09,a_+w-.09,.44,.452,z,z+.03,'mahog',bev=0) for z in(1.56,1.63,1.70,.34,.41,.48)];L_(Tr(a_+w/2,.44,1.38)@Rx(-90),[(.045,0),(.045,.008),(0,.008)],'brass2',12);L_(Tr(a_+w-.07,.44,1.08)@Rx(-90),[(.014,0),(.02,.03),(0,.04)],'brass2',8)
        if i in(0,1,3):L_(Tr(a_+w/2,.24,2.03),[(0,.0),(.17,.0),(.175,.012),(.105,.014),(.10,.14),(.112,.19),(0,.19)],'bk',16);L_(Tr(a_+w/2,.24,2.045),[(.107,0),(.105,.035)],'navy' if i else 'cloth_r',16)
        elif i==2:L_(Tr(a_+w/2,.24,2.03),[(0,0),(.15,.0),(.155,.015),(.10,.016),(.095,.07),(.06,.115),(0,.125)],'bk',16)
    B_(I4,.84,3.27,.0,.46,1.98,2.03,'mahog2',bev=0);B_(I4,1.25,3.05,.86,1.18,.43,.47,'ced2',bev=0);[B_(I4,x-.03,x+.03,.90,1.14,0,.43,'mahog2',bev=0) for x in(1.4,2.9)]
    B_(Tr(1.50,1.02,.47),-.17,.17,-.13,.13,0,.07,'wh',bev=.02);B_(Tr(1.50,1.02,.54),-.16,.16,-.12,.12,0,.06,'wh',bev=.02)
    # the shower in the corner by the window, the fake horse beside it, a pail
    M=Tr(-2.60,3.42,0)@Rz(-150);needle(M);eye=(-.35,1.6,1.68);oldman('shower',M@Tr(0,0,.03),eye)
    saddle(Tr(-1.42,3.62,0)@Matrix.Scale(.94,4));P0=Tr(-2.95,2.45,0);L_(P0,[(.15,0),(.185,.30),(.17,.30),(.14,.02),(0,.02)],'ced2',14);[hp_(P0,(0,0,z),.155+.10*z,.010,'brass2',n=16,k=5) for z in(.07,.23)]
    oldman('suit',Tr(2.35,1.00,0),(1.0,3.9,1.75));oldman('bath',Tr(1.95,3.35,.28)@Rz(125),eye);oldman('bench',Tr(-2.55,1.10,0),(1.0,3.9,1.75))
    for x,m_ in((-3.0,'wh'),(-2.72,'wh')):pass
    plate(Tr(-A3+.03,2.02,2.15)@Rz(90)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125);bigmap(Tr(A3-.05,1.95,1.30)@Rz(-90),1.10);watch(1,2.62,1.95,.38);knockdoor(Tr(0,0,0),'italy:stand')
    for x in(-2.0,):lampw(Tr(x,.0,2.45));glow((x,.45,2.45),5,(1,.72,.42),.10)
    lampw(Tr(2.05,.0,2.62));glow((2.05,.5,2.7),5,(1,.72,.42),.10)
    glow((0,2.2,3.0),22,(1,.84,.64),.5)
watery('hotw',(.16,.50,.47),.66)
def vapour():  # thin steam over the pool
    m=bpy.data.materials.new('vap');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.remove(N['Principled BSDF']);v=N.new('ShaderNodeVolumeScatter');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=2.1;t.inputs['Detail'].default_value=3;g_=N.new('ShaderNodeNewGeometry');L.new(g_.outputs['Position'],t.inputs['Vector']);r=N.new('ShaderNodeMapRange');[setattr(r.inputs[i],'default_value',q) for i,q in((1,.46),(2,.75),(3,0),(4,1.3))];L.new(t.outputs[0],r.inputs[0]);s_=N.new('ShaderNodeSeparateXYZ');L.new(g_.outputs['Position'],s_.inputs[0]);h=N.new('ShaderNodeMapRange');[setattr(h.inputs[i],'default_value',q) for i,q in((1,.4),(2,1.5),(3,1.),(4,0.))];L.new(s_.outputs[2],h.inputs[0]);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';L.new(r.outputs[0],k.inputs[0]);L.new(h.outputs[0],k.inputs[1]);L.new(k.outputs[0],v.inputs['Density']);L.new(v.outputs[0],N['Material Output'].inputs['Volume']);MATS['vap']=m;B_(I4,-.5,2.2,2.0,3.9,.40,1.5,'vap',bev=0)
if WANT('loc','locback','shk0','shk1','shk2'):
    HM=Tr(0,-3.0,2.0)@Rz(90)
    def tris(L):dg=bpy.context.evaluated_depsgraph_get();return sum(len(p.vertices)-2 for o in L if o.type=='MESH' for p in o.evaluated_get(dg).data.polygons)
    with place('loc locback shk0 shk1 shk2',HM) as P_:
        locker();k0=[o for o in bpy.data.objects if o not in P_.l];k1=set(bpy.data.objects);MAN0('bench',Tr(0,0,-50),(0,1,0));bpy.context.view_layer.update();mn=[o for o in bpy.data.objects if o not in k1];print('TRIS room with 4 men and the caller',tris(k0),'one old man',tris(mn));[bpy.data.objects.remove(o) for o in mn];vapour()
        CN={}
        for o in k0:
            if o.type=='MESH':n9=o.name.split('.')[0];CN[n9]=CN.get(n9,0)+tris([o])
        print('TRIS by part',sorted(CN.items(),key=lambda q:-q[1])[:22])
    for v9,to9 in(('loc locback shk0',(-.75,2.05,1.72)),('shk1',(-2.6,2.2,1.45)),('shk2',(.1,1.0,1.40))):
        with place(v9,HM) as Q_:MAN0('bench',Tr(-1.45,.50,.47),to9)
    with place('loc locback',HM) as Q_:
        who('england_swim:lapel',.25,2.95,-.80,(1.3,2.6));who('austria_swim:welcome',1.05,2.45,-.80,(.1,3.1))
    P_.cam('loc',(-.05,.55,1.80),(-.10,3.6,1.34),108,.65);P_.cam('locback',(1.05,3.95,1.80),(-.55,.6,1.22),108,.8)
    for i in(0,1,2):P_.cam('shk%d'%i,(-.75,2.05,1.72),(-1.60,.55,1.62),56,.8)
NB=(-2.75,)
for nm,fn in(('sau',sauna),('tur',turkish),('gym',gymbath)):
    if WANT(nm,nm+'back'):
        with place('%s %sback'%(nm,nm),Tr(0,-3.0,2.0)@Rz(90)) as P_:
            fn()
            if nm=='sau':[who(n_,x,y,.055 if 1 else 0,to) for n_,x,y,to in(('england_swim:lapel',-.65,2.45,(1.2,2.9)),('turkey_swim:lapel',.95,2.35,(-.65,2.45)))]
            if nm=='tur':[who(n_,x,y,-.90,to) for n_,x,y,to in(('england_swim:lapel',-.55,3.05,(.6,2.6)),('france_swim:welcome',.35,2.35,(-.5,3.)))]
            if nm=='gym':[who(n_,x,y,0,to) for n_,x,y,to in(('england_swim:lapel',-.95,2.1,(1.2,1.9)),('france_swim:welcome',.30,2.05,(-1.2,2.1)))]
            C9={'sau':(((-.10,.85,1.80),(.18,3.6,1.38),106,.75),((-.10,4.0,1.80),(-.05,.8,1.32),108,.75)),'tur':(((-.70,.35,1.80),(.30,3.6,1.35),104,.55),((.35,3.9,1.85),(-.25,.5,1.25),106,1.05)),'gym':(((-.35,.35,1.80),(.25,3.4,1.50),106,.35),((1.72,1.50,1.80),(-1.6,1.35,1.50),100,.7))}[nm]
            P_.cam(nm,*C9[0]);P_.cam(nm+'back',*C9[1])
