# The rooms themselves. Run by new_rooms_run.py after the land, the sky and the light. Every room stands at the origin, its open side towards +y, and can move to either side of the ship.
# Only light things: aluminium tube, veneer, cane, canvas, silk, rope. One thin cage of metal carries the glass; the glass itself is left out, as in all our pictures.
_cam=c;_q=open('liner_rooms.py').read();_i=_q.index("_I.open('/tmp/bld/out/vis1");_j=_q.index("picture('winp'");_q=_q[:_i]+_q[_j:];exec(compile(_q[:_q.index('# ------------------------------------------------ the stair hall')],'kit','exec'))
exec(compile(open('inv_kit.py').read(),'inv','exec'))
'livemap' in MATS or picture('livemap','/tmp/bld/livemap.png',.6,.42)
_c.update(json.load(open('/tmp/bld/cast2.json')))
MAN0=man
metal('bar_',(.70,.70,.68),.32,.85);mat('rub1',(.70,.68,.60),.35);mat('rub2',(.27,.31,.28),.35);mat('leathb',(.16,.055,.025),.45);mat('wicker',(.50,.31,.13),.7);mat('wline',(.80,.78,.70),.8);mat('bk',(.012,.011,.011),.5);mat('wh',(.80,.79,.75),.55)
recolor('alu',(.66,.65,.62),.32,.85)
def glass_(n,c,r=.03):m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Transmission Weight'].default_value=.92;b.inputs['Roughness'].default_value=r;b.inputs['IOR'].default_value=1.3;MATS[n]=m
for n_9,c_9 in(('g_green',(.05,.30,.12)),('g_amber',(.75,.28,.04)),('g_red',(.50,.03,.03)),('g_blue',(.10,.30,.60))):glass_(n_9,c_9)
m=bpy.data.materials.new('g_clear');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.93,.96,.95,1);b.inputs['Alpha'].default_value=.30;b.inputs['Roughness'].default_value=.05;MATS['g_clear']=m
# ---- where each room goes, and how the hull hangs over it
for o in LAMPS0:o.data.energy=0
ENV=[o for o in HULLO if o.name.split('.')[0] in('env','envn','fin','rud')];_keep=set(ENV)
for o in SHIP+[x for x in HULLO]:
    if o not in _keep:o.hide_render=True
for o in ENV:
    for m in list(o.modifiers):o.modifiers.remove(m)
for o in ENV:
    if o.name.split('.')[0]=='env':[setattr(p,'use_smooth',True) for p in o.data.polygons]
ENV0=[(o,o.matrix_world.copy()) for o in ENV];ROOMV={};HULLV={}
SKYO=set(bpy.data.objects)
class place:  # everything built inside belongs to these views
    def __init__(s,views,hull=None):s.v,s.h=views.split(),hull
    def __enter__(s):s.l=set(bpy.data.objects);return s
    def __exit__(s,*e):
        bpy.context.view_layer.update();s.o=[o for o in bpy.data.objects if o not in s.l]
        for v in s.v:ROOMV[v]=ROOMV.get(v,[])+s.o;HULLV.setdefault(v,s.h)
    def cam(s,v,e,t,f,x=.35):CAMS[v]=(e,t,f,x)
def showextra(v):
    for k,L in ROOMV.items():
        for o in L:o.hide_render=True
    for o in ROOMV[v]:o.hide_render=False
    M=HULLV.get(v)
    for o,m in ENV0:
        o.hide_render=M is None
        if M is not None:o.matrix_world=M@m
    bpy.context.view_layer.update()
WANT=lambda *v:any(x in VIEWS for x in v)
BESIDE=Tr(0,-3.0,.35)@Rz(90)          # the hull runs along x behind and above a room on the ship's side
_yo=-88.;ASTERN=Tr(0,_yo,3.85-(HZC-hr(_yo-1.)))@Rz(180)   # the hull over the after end of the cabin, tail towards +y
# ---- the cage: ribs that bulge out and close overhead
PROF=spl([(.90,0),(.965,.5),(1.0,1.25),(.985,2.1),(.90,2.95),(.70,3.65),(.40,4.10),(.0,4.28)],5)
def pr_(z,P=PROF):return float(np.interp(z,[p[1] for p in P],[p[0] for p in P]))
PFL=spl([(.90,0),(.965,.5),(1.0,1.25),(.985,2.1),(.90,2.95),(.76,3.38),(.45,3.62),(.0,3.70)],5)   # the same wall, with the flat canvas ceiling a cabin under a hull has
def cage(a,b,n=14,hoops=(.5,2.25,3.15),top=3.15,skin='upper2',sill='mahog2',P=PROF,heavy=2,t0=0.,t1=pi,low=True):  # glass up to `top`, cloth above it
    at=lambda t,z,g=0:Vector(((a*pr_(z,P)-g)*cos(t),(b*pr_(z,P)-g)*sin(t),z));T=np.linspace(t0,t1,n+1);zt=P[-1][1]
    for i,t in enumerate(T):
        Z9=[p[1] for p in P];tube([at(t,z) for z in Z9],.026 if i%heavy==0 else .014,'alu',6)
        if i%heavy==0:tube([at(t,z,.10) for z in Z9 if z<zt-.25],.012,'alu',5);[tube([at(t,Z9[j]),at(t,Z9[j+1],.10)],.007,'alu',4) for j in range(len(Z9)-4)]
    F=np.linspace(t0,t1,61)
    for z in hoops:tube([at(t,z) for t in F],.022,'alu',6)
    def band(z0,z1,m,g=.0,k=5):Z9=np.linspace(z0,z1,k);V=[at(t,z,g) for t in F for z in Z9];return reg(new('cband',V,[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(60) for j in range(k-1)]),m)
    if low:band(0,.5,'mahog',.0);tube([at(t,.52,.02) for t in F],.045,sill,8);tube([at(t,.03,.02) for t in F],.03,sill,6)
    if top<zt:band(top,zt-.0005,skin,-.02,12)
    return at
def floor_(a,b,sz=.62,y0=-.05,m=('rub1','rub2'),ang=45):  # rubber tiles, as Cunard laid them in 1907: soft black and white, light in weight
    k=.90;P=[(a*k*cos(t),b*k*sin(t)) for t in np.linspace(0,pi,49)];slab([(a*k,y0)]+P+[(-a*k,y0)],-.05,-.001,m[0],0)
    from PIL import Image as I_;n=1600;c0,c1=[np.array({'rub1':(226,221,206),'rub2':(150,160,150),'ash':(190,150,100),'pale':(206,172,124)}[q],float) for q in m];X9,Y9=np.meshgrid((np.arange(n)+.5)/n*12-6,6-(np.arange(n)+.5)/n*12+2);u=(X9*cos(rad(ang))+Y9*sin(rad(ang)))/sz;v=(-X9*sin(rad(ang))+Y9*cos(rad(ang)))/sz;q=((np.floor(u)+np.floor(v))%2)[...,None];g=np.random.default_rng(1).normal(0,1,(64,64));g=np.asarray(I_.fromarray(g.astype(np.float32)).resize((n,n),3))[...,None]
    d=np.minimum(np.minimum(u%1,1-u%1),np.minimum(v%1,1-v%1))[...,None];im=np.where(q>0,c1,c0)+g*4;im=np.where(d<.012,im*.72,im);f='/tmp/bld/nr_floor_%s_%d_%d.png'%(m[1],sz*100,os.getpid());I_.fromarray(np.clip(im,0,255).astype(np.uint8)).save(f);nm='fl_'+m[1]+str(int(sz*100));nm in MATS or picture(nm,f,.34)
    V=[(a*k,y0)]+P+[(-a*k,y0)];return uvface([(x,y,.003) for x,y in V],nm,[((x+6)/12,(y+4)/12) for x,y in V])
def back(a,y=0,P=PROF,low='mahog',up='upper',dado=1.05,hole=None):  # the wall towards the ship: cloth above, veneer below, in the cage's own outline
    Z9=np.linspace(0,P[-1][1],40);out=[(a*pr_(z,P)+.03,z) for z in Z9];V=[(x,y-.02,z) for x,z in out]+[(-x,y-.02,z) for x,z in out[::-1]]
    if hole is None:reg(new('backw',V,[tuple(range(len(V)))]),up,smooth=False)
    else:wallh(Tr(0,y-.02,0),[(x,z) for x,_,z in V][::-1],circ(.245,0,1.56),(0,1.56),up,th=.004)
    w=a*.93
    B_(I4,-w,w,y-.02,y+.02,0,dado,low,bev=0);B_(I4,-a*.99,a*.99,y-.02,y+.05,dado,dado+.05,'mahog2',bev=.01);n=max(2,round(2*w/1.0))
    for i in range(n):c_=-w+2*w*(i+.5)/n;e=w/n-.07;B_(I4,c_-e,c_+e,y+.02,y+.035,.12,dado-.12,'mahog2',bev=.01)
    for z in(2.62,):tube([(-a*pr_(z,P),y+.02,z),(a*pr_(z,P),y+.02,z)],.022,'mahog2',6)
CZ=3.15   # where the glass ends and the canvas begins
def side(a,b,pitch=1.075,hoops=(.5,2.25,CZ),low=True,x0=None,x1=None,ends=True,roof=True,dado='mahog',up='upper'):  # one stretch of the cabin under the hull: its outer wall is glass on thin ribs and curves outwards, as on today's airship
    x0,x1=(-a if x0 is None else x0),(a if x1 is None else x1);at=lambda x,z,g=0:Vector((x,b*pr_(z)-g,z));Z9=[p[1] for p in PROF if p[1]<CZ]+[CZ];n=max(1,round((x1-x0)/pitch))
    for i,x in enumerate(np.linspace(x0,x1,n+1)):
        tube([at(x,z) for z in Z9],.026 if i%2==0 else .014,'alu',6)
        if i%2==0:tube([at(x,z,.11) for z in Z9],.012,'alu',5);[tube([at(x,Z9[j]),at(x,Z9[j+1],.11)],.007,'alu',4) for j in range(len(Z9)-1)]
    for z in hoops:tube([at(x0,z),at(x1,z)],.022,'alu',6)
    if low:
        V=[at(x,z) for x in(x0,x1) for z in np.linspace(0,.5,5)];reg(new('cband',V,[(j,5+j,6+j,1+j) for j in range(4)]),'mahog');tube([at(x0,.52,.02),at(x1,.52,.02)],.045,'mahog2',8)
    tube([at(x0,.03,.02),at(x1,.03,.02)],.03,'mahog2',6)
    if roof:
        Y9=np.linspace(-.02,b*pr_(CZ),14);zc=lambda y:3.78-.63*(max(0,y)/(b*pr_(CZ)))**2.2;V=[(x,y,zc(y)) for x in(x0,x1) for y in Y9];reg(new('croof',V,[(j,j+1,15+j,14+j) for j in range(13)]),'upper2')
        for x in np.linspace(x0,x1,n//2+1)[1:-1]:[tube([(x,y,zc(y)-.03) for y in Y9],.022,'alu',6),tube([(x,y,zc(y)-.17) for y in Y9[:-1]],.012,'alu',5)];[tube([(x,Y9[j],zc(Y9[j])-.03),(x,Y9[j+1],zc(Y9[j+1])-.17)],.007,'alu',4) for j in range(12)]
    if ends:
        for q in(-1,1):
            X=a*q;zc=lambda y:3.78-.63*(max(0,y)/(b*pr_(CZ)))**2.2;yg=b*.46   # cloth near the corridor, glass from there to the outer wall, so that one sees along the ship
            V=[(X,-.03,0),(X,b*.90,0),(X,b*.965,.5),(X,b*.985,1.05),(X,yg,1.05),(X,yg,zc(yg)),(X,yg/2,zc(yg/2)),(X,-.03,3.79)];reg(new('endw',V,[tuple(range(8))]),up,smooth=False)
            for y in np.linspace(yg,b*.99,4)[:-1]:tube([(X,y,1.08),(X,y,zc(y)-.02)],.022 if y==yg else .014,'alu',6)
            tube([(X,yg,2.25),(X,b*pr_(2.25),2.25)],.014,'alu',6)
            i0,i1=min(X,X-.03*q),max(X,X-.03*q);B_(I4,i0,i1,0,b*.90,0,1.05,dado,bev=0);B_(I4,min(X,X-.06*q),max(X,X-.06*q),0,b*.975,1.05,1.10,'mahog2',bev=.01)
            for k in range(4):B_(I4,min(X-.03*q,X-.045*q),max(X-.03*q,X-.045*q),.1+b*.225*k,.1+b*.225*k+b*.19,.12,.93,'mahog2',bev=.01)
    if ends:side(a,b,pitch,(2.25,CZ),True,a,a+9.,False,False);side(a,b,pitch,(2.25,CZ),True,-a-9.,-a,False,False)   # the neighbours' windows
    return at
def sq_(a,b,n=4.5):return lambda k,t,z:(lambda c_,s_,q:Vector((a*k*c_*q,b*k*s_*q,z)))(cos(t),sin(t),(abs(cos(t))**n+abs(sin(t))**n)**(-1/n))   # a rounded rectangle
def floorr(a,b,sz=.62):  # the light checkered floor
    floor_(a,b,sz);[bpy.data.objects.remove(OBJ.pop()) for _ in(0,1)];B_(I4,-a,a,-.05,b*.90,-.05,-.001,'rub1',bev=0);V=[(-a,-.05),(a,-.05),(a,b*.90),(-a,b*.90)];return uvface([(x,y,.003) for x,y in V],'fl_rub2'+str(int(sz*100)),[((x+6)/12,(y+4)/12) for x,y in V])
def backr(a,y=0,hole=None,low='mahog',up='upper'):
    V=[(-a,0),(a,0),(a,3.8),(-a,3.8)]
    if hole:wallh(Tr(0,y-.02,0),V[::-1],circ(.245,0,1.56),(0,1.56),up,th=.004)
    else:reg(new('backw',[(x,y-.02,z) for x,z in V],[(0,1,2,3)]),up,smooth=False)
    B_(I4,-a,a,y-.02,y+.02,0,1.05,low,bev=0);B_(I4,-a,a,y-.02,y+.05,1.05,1.10,'mahog2',bev=.01);n=round(2*a)
    for i in range(n):c_=-a+2*a*(i+.5)/n;e=a/n-.07;B_(I4,c_-e,c_+e,y+.02,y+.035,.12,.93,'mahog2',bev=.01)
    tube([(-a,y+.02,2.62),(a,y+.02,2.62)],.022,'mahog2',6)
def plate(M,t,w,h,s):B_(M,-w/2,w/2,-h/2,h/2,0,.02,'enam',bev=0);B_(M,-w/2-.02,w/2+.02,-h/2-.02,h/2+.02,-.01,.012,'ink',bev=0);text(t,M@Tr(0,.035,.022),s,'ink','sign',.002)
def knockdoor(M,who_=None,locked=True,w=1.0,h=2.15):  # a light door with a round window, a shutter only the inside can slide, a bolt and a little lamp that lights when somebody knocks
    put(tube([(-w/2-.05,.03,0),(-w/2-.05,.03,h+.05),(w/2+.05,.03,h+.05),(w/2+.05,.03,0)],.04,'mahog2',6),M);zc,R=1.56,.24
    k=40;ring=[(R*cos(t),zc+R*sin(t)) for t in np.linspace(0,2*pi,k+1)[:-1]];o_=[(max(-w/2,min(w/2,cos(t)*9)),0) for t in np.linspace(0,2*pi,k+1)[:-1]]
    def ray(t):c,s=cos(t),sin(t);q=min((w/2)/max(abs(c),1e-6),((h-zc) if s>0 else zc)/max(abs(s),1e-6));return (c*q,zc+s*q)
    ou=[ray(t) for t in np.linspace(0,2*pi,k+1)[:-1]]+[(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)];V=[M@Vector((x,.05,z)) for x,z in ring+ou[:k]];F=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    for cx_,cz_ in ou[k:]:
        t=math.atan2(cz_-zc,cx_)%(2*pi);i=int(t/(2*pi)*k);V.append(M@Vector((cx_,.05,cz_)));F.append((k+i,len(V)-1,k+(i+1)%k))
    reg(new('dleaf',V,F),'mahog2',smooth=False);L_(M@Tr(0,.05,zc)@Rx(-90),[(R+.05,0),(R+.05,.03),(R,.04),(R-.005,0)],'brass2',36);B_(M,-w/2+.12,w/2-.12,.05,.068,.15,1.05,'mahog',bev=.01)
    D=M@Tr(R+.03,.095,zc)@Rz(globals().get('SHUT',70));L_(D@Tr(R,0,0)@Rx(-90),[(R+.02,0),(R+.02,.015),(0,.018)],'mahog2',30);L_(D@Tr(R,0.02,0)@Rx(-90),[(.03,0),(.02,.03),(0,.035)],'brass2',12)  # the shutter, swung open
    if locked:put(tube([(-w/2-.05,.11,1.15),(w/2+.02,.11,1.15)],.022,'brass2',8),M);[B_(M,x-.03,x+.03,.05,.14,1.09,1.21,'brass2',bev=.008) for x in(-w/2+.08,w/2-.08)]
    L_(M@Tr(0,.14,h+.16),[(0,-.07),(.05,-.05),(.06,.02),(.03,.07),(0,.08)],'dimglow',14);tube([M@Vector((0,.02,h+.26)),M@Vector((0,.14,h+.25))],.012,'brass2',5)
    if who_:p=M@Vector((0,-.42,0));t=M@Vector((0,4,0));who(who_,p.x,p.y,p.z,(t.x,t.y));glow(M@Vector((.12,-.03,1.75)),1.6,(1,.85,.65),.05);o=uvface([M@Vector(q) for q in((-.9,-.95,-.2),(.9,-.95,-.2),(.9,-.95,2.6),(-.9,-.95,2.6))],'upper',[(0,0)]*4)
# ---------------------------------------------------------------- the bar
def bar():
    a,b=3.3,4.6;at=side(a,b);floorr(a,b);backr(a,hole=1)   # 6.6 m along the ship, as in the floor plans
    # the counter bends with the cage; the bartender stands behind it, before the glass
    E=sq_(a,b);t0,t1=rad(22),rad(158);T=np.linspace(t0,t1,49);k0,k1=.555,.665
    reg(new('ctop',[E(k,t,z) for t in T for k,z in((k0-.02,1.03),(k0-.02,1.08),(k1+.01,1.08),(k1+.01,1.03))],[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(48) for j in range(4)]+[(0,1,2,3),(195,194,193,192)]),'mahog2',smooth=False);tube([E(k0-.025,t,1.055) for t in T],.042,'leathb',8)
    V=[E(k0+.035,t,z) for t in T for z in(.12,1.03)];reg(new('cfront',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(48)]),'mahog')
    for t in np.linspace(t0,t1,15):tube([E(k0+.028,t,0),E(k0+.028,t,1.03)],.02,'alu',6);tube([E(k1-.01,t,0),E(k1-.01,t,1.03)],.014,'alu',5)
    for c_ in range(14):  # woven cane panels
        u0,u1=np.linspace(t0,t1,15)[c_]+.016,np.linspace(t0,t1,15)[c_+1]-.016
        q=lambda s,z:E(k0+.024,u0+(u1-u0)*s,z)
        reg(new('cane',[q(s,z) for s in(0,.5,1) for z in(.26,.92)],[(0,2,3,1),(2,4,5,3)]),'wicker')
        for d in range(-3,8):
            for sg in(1,-1):
                P_=[(s,.26+.66*((d/7.+s*.75) if sg>0 else (d/7.+(1-s)*.75))) for s in np.linspace(0,1,9)];P_=[q(s,z)+Vector((0,-.006,0)) for s,z in P_ if .26<=z<=.92]
                if len(P_)>1:tube(P_,.0045,'pale_' if 'pale_' in MATS else 'silkp',3)
        tube([q(0,.26),q(1,.26),q(1,.92),q(0,.92),q(0,.26)],.010,'brass2',4)
    tube([E(k0-.055,t,.20) for t in T],.022,'bar_',8);[tube([E(k0-.055,t,.20),E(k0+.02,t,.20)],.012,'bar_',5) for t in np.linspace(t0+.05,t1-.05,8)]
    # bottles low along the sill, so that the sun comes through them and nobody's view is lost
    r=np.random.default_rng(4);BO=[[(.045,0),(.048,.02),(.048,.17),(.018,.23),(.016,.30),(0,.30)],[(.055,0),(.060,.10),(.035,.18),(.015,.20),(.015,.27),(0,.27)],[(.04,0),(.04,.20),(.014,.25),(.013,.34),(0,.34)],[(.05,0),(.05,.13),(.02,.16),(.02,.20),(0,.20)]]
    ys=b*pr_(.56);B_(I4,-a+.05,a-.05,ys-.32,ys-.03,.555,.58,'mahog2',bev=.005);tube([(-a+.05,ys-.33,.66),(a-.05,ys-.33,.66)],.008,'brass2',5)
    for x in np.arange(-a+.2,a-.15,.135):
        if r.random()<.84:k=r.integers(4);p=Vector((x,ys-.17,.58));L_(Tr(*p),BO[k],['g_green','g_amber','g_red','g_blue','g_green','g_amber'][r.integers(6)],14);L_(Tr(p.x,p.y,p.z+BO[k][-1][1]),[(.014,0),(.014,.022),(0,.022)],'silkp',8)
    # on the counter: glasses, a siphon, a shaker, olives, the bell
    GL=dict(coupe=[(.034,0),(.034,.004),(.005,.01),(.004,.085),(.05,.12),(.056,.145),(.053,.145),(.045,.12),(0,.095)],tumbler=[(.034,0),(.038,.09),(.035,.09),(.031,.01),(0,.01)],flute=[(.03,0),(.03,.004),(.004,.01),(.004,.09),(.024,.13),(.027,.22),(.025,.22),(.02,.13),(0,.10)])
    def drink(t,k,kind,fill=None):p=E(k,t,1.08);L_(Tr(*p),GL[kind],'g_clear',16);fill and L_(Tr(*p),dict(coupe=[(.046,.122),(.050,.134),(0,.134)],tumbler=[(.030,.012),(.034,.055),(0,.055)],flute=[(.019,.13),(.024,.20),(0,.20)])[kind],fill,14)
    for t,k,n,f in((52,.60,'coupe','g_amber'),(75,.585,'tumbler','g_amber'),(112,.59,'flute','g_amber'),(118,.63,'flute','g_amber'),(133,.60,'coupe','g_red'),(97,.64,'tumbler',None),(94,.645,'tumbler',None),(91,.64,'tumbler',None),(36,.60,'flute','g_amber')):drink(rad(t),k,n,f)
    M=Tr(*E(.63,rad(66),1.08));L_(M,[(.05,0),(.055,.02),(.055,.20),(.025,.25),(0,.25)],'g_blue',18);L_(M@Tr(0,0,.25),[(.028,0),(.028,.05),(.018,.07),(0,.07)],'bar_',14);put(tube([(0,0,.30),(.06,0,.31),(.085,0,.26)],.009,'bar_',6),M);put(tube([(0,0,.31),(-.05,0,.33)],.008,'bar_',6),M)
    M=Tr(*E(.63,rad(125),1.08));L_(M,[(.035,0),(.048,.16),(.040,.19),(.022,.23),(.022,.26),(0,.27)],'bar_',18)
    M=Tr(*E(.62,rad(146),1.08));L_(M,[(.16,0),(.165,.02),(.03,.04),(.025,.14),(.19,.17),(.20,.20),(0,.17)],'bar_',26);[ball(M,(.10*cos(x),.10*sin(x),.215),.042,'citrus',12) for x in(0,1.1,2.2,3.3,4.4,5.5)];ball(M,(0,0,.25),.045,'citrus',12)
    # the beer pump, one light column with three ivory handles
    M=Tr(*E(.625,rad(30),1.08))@Rz(-60);B_(M,-.19,.19,-.06,.06,.0,.05,'mahog',bev=.01);[L_(M@Tr(x,0,.05),[(.02,0),(.018,.16),(.028,.18),(.02,.20),(.010,.21),(.013,.34),(0,.36)],['brass2','enam','brass2'][0],12) for x in(-.13,0,.13)];[L_(M@Tr(x,0,.27),[(.012,0),(.02,.06),(.014,.16),(0,.17)],'enam',12) for x in(-.13,0,.13)]
    # cane bar stools out of the way, two
    for t in(40,140):
        p=E(.45,rad(t),0);L_(Tr(p.x,p.y,.70),[(0,0),(.17,0),(.19,.03),(.17,.07),(0,.08)],'leathb',22);[tube([(p.x+.10*cos(q),p.y+.10*sin(q),.70),(p.x+.21*cos(q),p.y+.21*sin(q),0)],.014,'wicker',6) for q in(.8,2.4,3.9,5.5)];hp_(Tr(p.x,p.y,.28),(0,0,0),.168,.010,'wicker')
    plate(Tr(-a+.03,1.55,1.86)@Rz(90)@Rx(90),'THE BARTENDER\nDOES NOT SPEAK\nENGLISH',1.05,.58,.13)
    # the way in, the live map beside it, the cards of the clock
    knockdoor(Tr(-.0,0,0),'germany:stand');h_=bigmap(Tr(2.15,.07,1.18)@Rz(180),1.45);clock_(Tr(0,.12,2.95),k=.42)
    for x in(-2.0,):  # a mirror in a light frame, which brings the sky to this side too
        B_(I4,x-.75,x+.75,.03,.05,1.25,2.45,'mirr',bev=0);tube([(x-.75,.055,1.25),(x+.75,.055,1.25),(x+.75,.055,2.45),(x-.75,.055,2.45),(x-.75,.055,1.25)],.028,'gilt',6)
    [lampw(Tr(x,.03,1.95)) for x in(-.95,.95)]
    # the bartender
    p=E(.775,rad(81),0);bartender(p.x,p.y,(1.3,0))
    return E
def bartender(x,y,to):
    o=who('bar:polish',x,y,0,to);M=o.matrix_world.copy();me=o.data;n=len(me.vertices);co=np.zeros(n*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);at_=me.color_attributes['c'];c=np.zeros(n*4,np.float32);at_.data.foreach_get('color',c);c=c.reshape(-1,4)
    L_=c[:,:3].max(1);dyed=(c[:,0]>.05)&(c[:,1]<.25*c[:,0])&(abs(c[:,0]-c[:,2])<.3*c[:,0]);z=co[:,2];lum=np.clip(c[:,0],0,1)
    jacket=dyed&(z<1.46)&(z>.80);trous=dyed&(z<=.80);hat=(z>1.60)&(dyed|(L_<.02)&(z>1.66))
    for m_,k in((jacket,(.84,.83,.79)),(trous,(.03,.03,.035))):c[m_,:3]=np.array(k)*lum[m_,None]
    at_.data.foreach_set('color',c.ravel())
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(hat)[0]],context='VERTS');bm.to_mesh(me);bm.free()
    H=_c['bar:polish']['hand'];hd=lambda k:Vector((-H[k][0],H[k][2],H[k][1]));h0=hd('Head')
    print('BARMAN',h0,hd('LeftHand'),hd('RightHand'),'hat',hat.sum(),'z',z.max(),flush=True)
    l,r_=hd('LeftHand'),hd('RightHand');G=M@Tr(l.x+.02,l.y+.09,l.z-.02)@Rx(-15);_lathe_g=[(.034,0),(.040,.12),(.037,.12),(.031,.012),(0,.012)];put(lathe(_lathe_g,'g_clear',n=18),G)
    V=[];nn=12;rr=np.random.default_rng(3)
    for i in range(nn):
        for j in range(nn):u,v=i/(nn-1)-.5,j/(nn-1);V.append(M@Vector((r_.x+.05+u*.22*(1-.4*v)+.01*sin(v*9+u*20),r_.y+.085+.03*cos(u*18),r_.z+.05-v*.30)))
    reg(new('towel',V,[(i*nn+j,(i+1)*nn+j,(i+1)*nn+j+1,i*nn+j+1) for i in range(nn-1) for j in range(nn-1)]),'wh')
    for s in(-1,1):put(reg(new('bow',[(0,.0,.0),(s*.075,.01,.04),(s*.075,.01,-.04)],[(0,1,2)]),'bk',smooth=False),M@Tr(0,h0.y+.118,h0.z+.0))
    return o
if WANT('bar','barback','knock'):
    with place('bar barback knock',BESIDE) as P_:
        E=bar()
        for n_9,t,k,to in(('england:table',133,.455,(-.5,4)),('russia:welcome',102,.43,(.6,4.))):p=E(k,rad(t),0);who(n_9,p.x,p.y,0,to)
        [glow((x,1.2,3.1),16,(1,.86,.66),.4) for x in(-1.6,1.6)];glow((0,2.9,3.0),12,(1,.9,.75),.5)
        P_.cam('bar',(1.55,.85,1.74),(-.55,3.15,1.48),102,.15);P_.cam('knock',(.32,1.35,1.70),(.0,.0,1.52),62,.45);P_.cam('barback',(2.05,3.66,1.78),(-1.35,.75,1.42),102,.6)

def floorhole(a,b,cy_,R,z=0,y0=-.05,nm=None,m='ash'):  # the same floor with a round hole
    k=.90;P=[Vector((a*k*cos(t),b*k*sin(t))) for t in np.linspace(0,pi,61)];P=[Vector((a*k,y0))]+P+[Vector((-a*k,y0))];O_=Vector((0,cy_));K=144;V=[];n=len(P)
    for i in range(K):
        t=2*pi*i/K;d=Vector((cos(t),sin(t)));best=None
        for u,v in zip(P,P[1:]+P[:1]):
            e=v-u;den=d.x*e.y-d.y*e.x
            if abs(den)>1e-9:
                w=u-O_;q=(w.x*e.y-w.y*e.x)/den;h_=(w.x*d.y-w.y*d.x)/den
                if q>0 and -1e-6<=h_<=1+1e-6:best=q if best is None else min(best,q)
        V+=[(*(O_+d*R),z),(*(O_+d*best),z)]
    o=new('fhole',V,[(2*i,2*i+1,2*((i+1)%K)+1,2*((i+1)%K)) for i in range(K)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',((V[l.vertex_index][0]+6)/12,(V[l.vertex_index][1]+4)/12)) for l in o.data.loops];o.data.materials.append(MATS[nm or m]);OBJ.append(o)
    for y,s in((y0,1),):  # the two far corners the rays round off
        for sx in(-1,1):reg(new('fc',[(sx*a*k,y0,z-.002),(sx*a*k*.6,y0,z-.002),(sx*a*k,y0+1.2,z-.002)],[(0,1,2)]),'rub1',smooth=False)
mat('tcanv',(.74,.66,.48),.75);mat('steamw',(.95,.95,.93),.9);mat('tgreen',(.16,.34,.27),.35);mat('tcream',(.82,.80,.70),.35)
def watery(n,c_,a_):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c_,1);b.inputs['Alpha'].default_value=a_;b.inputs['Roughness'].default_value=.08;nz=m.node_tree.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=3;bu=m.node_tree.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.35;bu.inputs['Distance'].default_value=.05;m.node_tree.links.new(nz.outputs[0],bu.inputs['Height']);m.node_tree.links.new(bu.outputs[0],b.inputs['Normal']);MATS[n]=m
watery('bathw',(.10,.42,.42),.72);watery('fallw',(.80,.92,.93),.38)
def tap(M,h_=.3):put(tube([(0,0,0),(0,0,h_),(0,.10,h_+.06),(0,.18,h_-.02)],.016,'brass2',7),M)
# ---------------------------------------------------------------- the bathhouse: the ship's water ballast, with something to do in it
def saddle(M):  # Vigor's horse-action saddle of the 1890s: springs between boards, one's own weight does the trotting
    B_(M,-.30,.30,-.50,.50,0,.07,'mahog',bev=.02)
    for z in(.34,.60,.86):B_(M,-.24,.24,-.40,.40,z-.03,z,'mahog2',bev=.015)
    for z0,z1 in((.07,.31),(.34,.57),(.60,.83)):[coil(M@Tr(x,y,0),.055,z0,z1,4,.009,'isteel',14,5) for x in(-.15,.15) for y in(-.28,0,.28)]
    o=put(lathe([(0,-.5),(.10,-.48),(.155,-.3),(.15,0),(.13,.25),(.10,.42),(0,.46)],'leathb',n=22),M@Tr(0,0,.93)@Rx(-90)@Matrix.Diagonal((1.15,.62,1,1)));tube([M@Vector(p) for p in((0,.42,.86),(0,.50,1.10),(0,.52,1.32))],.022,'bar_',7);tube([M@Vector(p) for p in((-.26,.52,1.32),(.26,.52,1.32))],.022,'bar_',7);[tube([M@Vector((s*.20,.52,1.32)),M@Vector((s*.28,.52,1.32))],.032,'leathb',8) for s in(-1,1)]
    for s in(-1,1):tube([M@Vector(p) for p in((s*.18,.08,.93),(s*.25,.34,.64))],.012,'leathb',5);put(tube([(s*.25-.07,.36,.50),(s*.25-.06,.36,.62),(s*.25+.06,.36,.62),(s*.25+.07,.36,.50),(s*.25-.07,.36,.50)],.012,'bar_',5),M)
    B_(M,-.40,.40,.28,.56,.07,.10,'mahog',bev=.01)
def steamcab(M):  # a steam cabinet: veneer and canvas, and only the head looks out
    w=.42;H=1.20
    for s in(-1,1):B_(M,s*w-.015,s*w+.015,-w,w,.06,H,'mahog2',bev=0);B_(M,min(s*w,s*(w+.03)),max(s*w,s*(w+.03)),-w+.09,w-.09,.16,H-.12,'tcanv',bev=.01)
    B_(M,-w,w,-w-.015,-w+.015,.06,H,'mahog2',bev=0)
    for s in(-1,1):B_(M,min(s*.005,s*w),max(s*.005,s*w),w-.015,w+.015,.06,H,'mahog2',bev=0);B_(M,min(s*.07,s*(w-.07)),max(s*.07,s*(w-.07)),w+.015,w+.035,.16,H-.12,'tcanv',bev=.01);L_(M@Tr(s*.045,w+.03,.68)@Rx(-90),[(.022,0),(.026,.03),(0,.045)],'brass2',12)
    k=32;V=[];[V.extend((M@Vector((.155*cos(t),.155*sin(t)-.12,H+.01)),M@Vector((max(-w-.03,min(w+.03,cos(t)*1.0)),max(-w-.03,min(w+.04,sin(t)*1.0)),H+.01)))) for t in np.linspace(0,2*pi,k+1)[:-1]];reg(new('cabtop',V,[(2*i,2*i+1,2*((i+1)%k)+1,2*((i+1)%k)) for i in range(k)]),'mahog',smooth=False)
    tube([M@Vector((.17*cos(t),-.12+.17*sin(t),H+.045+.012*sin(5*t))) for t in np.linspace(0,2*pi,33)],.048,'wh',8)   # a towel round the neck
    tube([M@Vector(p) for p in((-w,-.1,.25),(-w-.16,-.1,.25),(-w-.16,-.5,.25))],.022,'copper',7);[L_(M@Tr(x,y,0),[(.035,0),(.03,.06),(0,.06)],'mahog',10) for x in(-.36,.36) for y in(-.36,.36)]
def needle(M):  # a needle shower: half a cage of thin pipes that spray from every side
    for t in(200,246,294,340):x,y=.52*cos(rad(t)),.52*sin(rad(t));put(tube([(x,y,.05),(x,y,2.12)],.020,'brass2',8),M)
    for z in np.linspace(.35,1.85,8):put(tube([(.52*cos(t),.52*sin(t),z) for t in np.linspace(rad(200),rad(340),20)],.013,'brass2',6),M)
    put(tube([(0,-.52,2.12),(0,-.30,2.28),(0,0,2.28),(0,0,2.20)],.02,'brass2',7),M);L_(M@Tr(0,0,2.10),[(0,.10),(.03,.09),(.15,.02),(.15,0),(0,0)],'brass2',24);L_(M,[(.62,0),(.64,.09),(.58,.09),(.57,.03),(0,.03)],'tcanv',32);hp_(M,(0,0,.09),.61,.025,'ash')
    g=np.random.default_rng(2)
    for i in range(34):q=.13*g.random()**.5;t=g.uniform(0,2*pi);z=g.uniform(1.75,2.05);put(tube([(q*cos(t),q*sin(t),z),(q*1.25*cos(t),q*1.25*sin(t),z-.16)],.003,'fallw',3),M)
def tub(T,WZ=.30,BOT=-.88):
    # a bag of rubbered canvas that hangs through the floor from a hoop: the ship's spare water
    L_(T,[(1.80,0),(1.86,.22),(1.80,.46),(1.70,.48),(1.66,.40),(1.66,-.3),(1.56,-.66),(1.30,BOT+.03),(0,BOT)],'tcanv',56);hp_(T,(0,0,.46),1.76,.055,'ash',n=56);hp_(T,(0,0,.22),1.87,.03,'ash',n=56);hp_(T,(0,0,.04),1.82,.03,'ash',n=56)
    [put(tube([(1.82*cos(t),1.82*sin(t),.03),(1.89*cos(t),1.89*sin(t),.22),(1.82*cos(t),1.82*sin(t),.44)],.016,'ash',5),T) for t in np.linspace(0,2*pi,33)[:-1]];L_(T,[(1.665,WZ),(0,WZ)],'bathw',56)
    for i,(y0,y1,z) in enumerate(((-2.45,-2.10,.16),(-2.15,-1.80,.32))):B_(T,-.55,.55,y0,y1,z-.03,z,'ash',bev=.008);[tube([T@Vector((x,(y0+y1)/2,0)),T@Vector((x,(y0+y1)/2,z-.02))],.022,'alu',6) for x in(-.48,.48)]
    for s in(-1,1):tube([T@Vector(p) for p in((s*.62,-2.2,0),(s*.62,-2.2,.95),(s*.62,-1.9,1.22),(s*.62,-1.45,1.05),(s*.62,-1.35,.2))],.022,'bar_',7)
    for i in range(3):B_(T,-.45,.45,-1.60+.26*i,-1.36+.26*i,.12-.28*i,.15-.28*i,'ash',bev=.008)
def bath2():
    a,b=4.9,5.7;at=cage(a,b,18,P=PFL);back(a,P=PFL,low='tgreen',up='tcream',hole=1);ty,R=2.75,1.72;floor_(a,b);[bpy.data.objects.remove(OBJ.pop()) for _ in(0,1)];floorhole(a,b,ty,R,.003,nm='fl_rub262')
    T=Tr(0,ty,0);WZ=.30;BOT=-.88
    tub(T,WZ,BOT)
    # two bags of water under the crown, and the pull that lets it go
    for s in(-1,1):
        M=Tr(s*2.15,1.5,3.16)@Rz(90)@Rx(90);L_(M@Matrix.Translation((0,0,-1.0)),spl([(0,0),(.20,.05),(.36,.25),(.40,.9),(.38,1.6),(.22,1.94),(0,2.0)],4),'tcanv',26);[put(tube([(.42*cos(t),.42*sin(t),z) for t in np.linspace(0,2*pi,25)],.016,'rope',5),M) for z in(-.5,0,.5)];[tube([(s*2.15+d,1.5,3.5),(s*2.15+d,1.5,3.62)],.010,'rope',4) for d in(-.5,.5)]
    tube([(-1.2,1.5,3.05),(-.5,1.55,2.95),(0,1.9,2.85),(0,2.15,2.72)],.05,'brass2',9);tube([(1.2,1.5,3.05),(.5,1.55,2.95),(0,1.9,2.85)],.05,'brass2',9);L_(Tr(0,2.18,2.66)@Rx(24),[(.05,.10),(.11,0),(.09,0),(0,.03)],'brass2',18)
    V=[];[V.extend(((.075*cos(t),2.20+.06*sin(t),2.64),(.045*cos(t),2.33+.035*sin(t),1.6),(.06*cos(t),2.40+.05*sin(t),WZ))) for t in np.linspace(0,2*pi,13)[:-1]];reg(new('pour',V,[(3*i+j,3*((i+1)%12)+j,3*((i+1)%12)+j+1,3*i+j+1) for i in range(12) for j in(0,1)]),'fallw');[hp_(Tr(0,2.40,WZ+.008),(0,0,0),q,.010,'fallw',n=28) for q in(.20,.34)]
    for x in(1.15,):tube([(x,1.35,3.2),(x,1.35,1.72)],.009,'rope',5);L_(Tr(x,1.35,1.52),[(0,0),(.028,.01),(.032,.10),(.02,.18),(.03,.2),(0,.22)],'enam',16)
    # a foot bath along the glass, with the best view aboard
    E=lambda k,t,z:Vector((a*k*cos(t),b*k*sin(t),z));Q=np.linspace(rad(122),rad(163),22);K=[(.755,.0),(.745,.30),(.765,.30),(.772,.06),(.870,.06),(.878,.30),(.895,.30),(.89,0)];reg(new('trough',[E(k,t,z) for t in Q for k,z in K],[(8*i+j,8*i+j+1,8*i+9+j,8*i+8+j) for i in range(21) for j in range(7)]+[tuple(range(8)),tuple(range(168,176))]),'tcanv',smooth=False);reg(new('tw',[E(k,t,.235) for t in Q for k in(.768,.875)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(21)]),'bathw');[tube([E(k,t,.31) for t in Q],.022,'ash',6) for k in(.752,.888)]
    BN=[E(k,t,z) for t in Q for k,z in((.59,.43),(.59,.47),(.70,.47),(.70,.43))];reg(new('bn',BN,[(4*i+j,4*i+4+j,4*i+4+(j+1)%4,4*i+(j+1)%4) for i in range(21) for j in range(4)]+[(0,1,2,3),(87,86,85,84)]),'ash',smooth=False);[tube([E(k,t,0),E(k,t,.44)],.018,'alu',6) for k in(.60,.69) for t in(rad(125),rad(142),rad(160))]
    eye=(-.2,.75,1.7)
    for t,kd_ in((130,'bench'),(144,'suit')):p=E(.66,rad(t),0);d=E(.9,rad(t),0);MAN0(kd_,Tr(p.x,p.y,0)@Rz(math.degrees(math.atan2(-(d.x-p.x),d.y-p.y)))@Tr(0,0,0),eye)
    # right: the saddle and the steam cabinet; left by the wall: the needle shower
    M=Tr(3.15,2.75,0)@Rz(24);saddle(M);MAN0('suit',M@Tr(0,-.10,.47),eye);M=Tr(3.35,1.02,0)@Rz(78);steamcab(M);MAN0('bench',M@Tr(0,-.17,.03),eye);M=Tr(-3.3,.80,0)@Rz(-28);needle(M);MAN0('shower',M@Tr(0,0,.03),eye)
    MAN0('bath',T@Tr(1.10,.55,WZ-.10)@Rz(100),eye);MAN0('duck',T@Tr(-.45,-.35,WZ)@Rz(40),None)
    for s in(-1,1):
        T9=np.linspace(0,rad(13),6);Z9=np.linspace(.5,2.25,9);V=[at(t if s>0 else pi-t,z,.03) for t in T9 for z in Z9];reg(new('bay',V,[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(5) for j in range(8)]),'tcream')
    plate(Tr(a*.972,.70,1.92)@Rz(-83)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125)
    knockdoor(Tr(0,0,0),'italy:stand');bigmap(Tr(1.72,.07,1.18)@Rz(180),1.25);clock_(Tr(0,.12,2.92),k=.40);[lampw(Tr(x,.03,1.98)) for x in(-.85,.85)]
    B_(I4,-2.5,-1.3,.03,.06,1.55,1.60,'ash',bev=.01);[B_(I4,x-.19,x+.19,.06,.13,.95,1.60,m_,bev=.03) for x,m_ in((-2.25,'wh'),(-1.8,'tgreen'),(-1.45,'wh'))]
    # the belly, seen from below
    k9=[(.90,0),(.80,-.16),(.55,-.28),(.38,-.32)]
if WANT('bath','bathback','gags'):
    with place('bath bathback gags',ASTERN) as P_:
        bath2()
        for n_9,x,y,to in(('england_swim:lapel',-.75,3.25,(.3,2.3)),('turkey_swim:lapel',.45,3.75,(-.4,2.6)),('france_swim:welcome',-.95,2.15,(.3,3.3))):who(n_9,x,y,-.84,to)
        [glow((x,1.4,2.9),22,(1,.88,.70),.4) for x in(-1.9,1.9)];glow((0,3.0,3.2),14,(1,.93,.8),.5)
        P_.cam('bath',(-.55,.42,1.78),(.95,3.5,1.02),104,.15);P_.cam('gags',(.75,.55,1.68),(3.6,1.75,1.18),88,.25);P_.cam('bathback',(.35,5.0,1.75),(.1,.6,1.18),104,.40)

# ---------------------------------------------------------------- the small bathhouse: the same things in one short stretch of the cabin's side, one door off the saloon
def sbath():
    a,b=2.7,4.6;side(a,b,1.08,dado='tgreen',up='tcream');backr(a,hole=1,low='tgreen',up='tcream');floorr(a,b);[bpy.data.objects.remove(OBJ.pop()) for _ in(0,1)]
    X,Y=.55,2.85;s_=.74;WZ=.30
    P9=[(-a,-.05),(a,-.05),(a,b*.90),(-a,b*.90)];K=144;V=[];R=1.72*s_
    for i in range(K):
        t=2*pi*(i+.5)/K;c_,z_=cos(t),sin(t);q=min(((a-X) if c_>0 else (a+X))/max(abs(c_),1e-6),((b*.9-Y) if z_>0 else (Y+.05))/max(abs(z_),1e-6));V+=[(X+c_*R,Y+z_*R),(X+c_*q,Y+z_*q)]
    F=[(2*i,2*i+1,2*((i+1)%K)+1,2*((i+1)%K)) for i in range(K)]
    for cx_,cy_ in P9:  # the corners
        i=int((math.atan2(cy_-Y,cx_-X)%(2*pi))/(2*pi)*K-.5)%K;V.append((cx_,cy_));F.append((2*i+1,len(V)-1,2*((i+1)%K)+1))
    o=new('fhole',[(x,y,.003) for x,y in V],F);u=o.data.uv_layers.new(name='u');[setattr(u.data[l.index],'uv',((V[l.vertex_index][0]+6)/12,(V[l.vertex_index][1]+4)/12)) for l in o.data.loops];o.data.materials.append(MATS['fl_rub262']);OBJ.append(o)
    T=Tr(X,Y,0);tub(T@Matrix.Diagonal((s_,s_,1,1)),WZ)
    M=Tr(X,1.25,3.16)@Rz(90)@Rx(90);L_(M@Tr(0,0,-1.0),spl([(0,0),(.20,.05),(.34,.25),(.38,.9),(.36,1.6),(.22,1.94),(0,2.0)],4),'tcanv',26);[put(tube([(.40*cos(t),.40*sin(t),z) for t in np.linspace(0,2*pi,25)],.016,'rope',5),M) for z in(-.5,0,.5)];[tube([(X+d,1.25,3.45),(X+d,1.25,3.75)],.010,'rope',4) for d in(-.5,.5)]
    tube([(X,1.55,3.0),(X,1.85,2.95),(X,2.05,2.85),(X,2.12,2.72)],.045,'brass2',9);L_(Tr(X,2.13,2.66)@Rx(20),[(.05,.10),(.10,0),(.08,0),(0,.03)],'brass2',18)
    V=[];[V.extend(((X+.06*cos(t),2.15+.05*sin(t),2.64),(X+.04*cos(t),2.24+.03*sin(t),1.6),(X+.05*cos(t),2.30+.04*sin(t),WZ))) for t in np.linspace(0,2*pi,13)[:-1]];reg(new('pour',V,[(3*i+j,3*((i+1)%12)+j,3*((i+1)%12)+j+1,3*i+j+1) for i in range(12) for j in(0,1)]),'fallw');[hp_(Tr(X,2.30,WZ+.008),(0,0,0),q,.010,'fallw',n=28) for q in(.16,.28)]
    tube([(-.75,1.9,3.45),(-.75,1.9,1.72)],.009,'rope',5);L_(Tr(-.75,1.9,1.52),[(0,0),(.028,.01),(.032,.10),(.02,.18),(.03,.2),(0,.22)],'enam',16)
    eye=(-.5,1.0,1.7)
    M=Tr(-1.95,3.05,0)@Rz(8);saddle(M);MAN0('suit',M@Tr(0,-.10,.47),eye);M=Tr(2.17,.62,0)@Rz(62);steamcab(M);MAN0('bench',M@Tr(0,-.17,.03),eye);M=Tr(-2.0,.72,0)@Rz(-28);needle(M);MAN0('shower',M@Tr(0,0,.03),eye)
    MAN0('bath',T@Tr(.72,.52,WZ-.10)@Rz(110),eye);MAN0('duck',T@Tr(-.35,-.85,WZ)@Rz(40),None)
    plate(Tr(a-.03,1.45,2.02)@Rz(-90)@Rx(90),'THESE MEN\nARE DEAF',.98,.40,.125)
    knockdoor(Tr(0,0,0),'italy:stand');bigmap(Tr(1.16,.07,1.30)@Rz(180),.95);clock_(Tr(0,.12,2.92),k=.40);[lampw(Tr(x,.03,2.05)) for x in(-.75,)]
if WANT('sbath','sbathback'):
    with place('sbath sbathback',BESIDE) as P_:
        sbath()
        for n_9,x,y,to in(('england_swim:lapel',-.10,3.10,(1.2,2.9)),('france_swim:welcome',.95,2.20,(.2,3.2))):who(n_9,x,y,-.84,to)
        [glow((x,1.2,2.9),14,(1,.88,.70),.4) for x in(-1.5,1.7)]
        P_.cam('sbath',(-.45,.40,1.76),(.35,3.4,.98),106,.3);P_.cam('sbathback',(-.55,4.02,1.80),(.35,.9,1.15),104,.5)
# ---------------------------------------------------------------- the same room from outside, on the side of the ship
if WANT('bathout'):
    with place('bathout',ASTERN) as P_:
        bath2();a=4.9;LX=22
        for q in(-1,1):  # the cabin runs on forward: the same ribs, sill and glass on both sides
            for i in range(21):
                y=-1.05*i;P9=[(a*pr_(z,PFL),z) for z in np.linspace(0,CZ,9)];tube([(q*x,y,z) for x,z in P9],.026 if i%2==0 else .014,'alu',6)
            for z in(.5,2.25,CZ):tube([(q*a*pr_(z,PFL),0,z),(q*a*pr_(z,PFL),-LX,z)],.022,'alu',6)
            V=[(q*a*pr_(z,PFL),y,z) for y in(0,-LX) for z in(0,.25,.5)];reg(new('lowb',V,[(0,1,4,3),(1,2,5,4)]),'mahog')
            [leafy(q*3.6,y,.1,9,.8,.1,.3,int(40-y),'leaf') for y in(-4,-9,-14)]
        kk=pr_(CZ,PFL);zh=lambda x,y:ASTERN.translation.z+HZC-sqrt_(max(.1,hr(_yo-y)**2-x*x))   # canvas joins the cabin to the hull all the way round
        O9=[((a*kk),y,1,0) for y in np.linspace(-LX,-.5,20)]+[(a*kk*cos(t),5.7*kk*sin(t),cos(t),sin(t)) for t in np.linspace(0,pi,41)]+[(-a*kk,y,-1,0) for y in np.linspace(-.5,-LX,20)];V=[]
        for x,y,nx_,ny_ in O9:V+=[(x,y,CZ),(x+.35*nx_,y+.35*ny_,CZ+.35),(x+1.3*nx_,y+1.3*ny_,max(CZ+.7,zh(x+1.3*nx_,y+1.3*ny_)+.12))]
        reg(new('fair',V,[(3*i+j,3*i+3+j,3*i+4+j,3*i+1+j) for i in range(len(O9)-1) for j in(0,1)]),'hullc')
        B_(I4,-a*.9,a*.9,-LX,-.1,-.06,0,'rub1',bev=0);B_(I4,-a*.85,a*.85,-LX,-.1,3.45,3.5,'upper2',bev=0);[glow((0,y,2.9),40,(1,.85,.62),.3) for y in(-4,-10,-16)]
        k9=[(.905,.02),(.84,-.12),(.66,-.26),(.0,-.38)];T9=np.linspace(0,pi,49);V=[(a*k*cos(t),5.7*k*sin(t),z) for t in T9 for k,z in k9];reg(new('belly',V,[(4*i+j,4*i+4+j,4*i+5+j,4*i+1+j) for i in range(48) for j in range(3)]),'hullc');V=[(q*a*k,y,z) for y in(0,-LX) for q,(k,z) in [(-1,p) for p in k9]+[(1,p) for p in k9[-2::-1]]];reg(new('belly2',V,[(i,i+1,8+i,7+i) for i in range(6)]),'hullc')
        L_(Tr(2.9,1.6,-.50),[(.09,0),(.09,.40),(0,.40)],'brass2',14);g=np.random.default_rng(6)
        for i in range(1100):
            q=g.random();z=-.50-q*13;w=.10+.95*q**1.2;x=2.9+g.normal(0,w*.5);y=1.6+g.normal(0,w*.5)+2.6*q**1.6;tube([(x,y,z),(x,y+.10*q,z-.5-.9*q)],.005+.010*g.random(),'fallw',3)
        for n_9,x,y,to in(('england_swim:lapel',-.75,3.25,(.3,2.3)),('turkey_swim:lapel',.45,3.75,(-.4,2.6))):who(n_9,x,y,-.84,to)
        who('germany:stand',3.3,-2.6,0,(9,-2));who('russia:lapel',3.2,-6.2,0,(9,-7));who('france:lapel',3.3,-7.3,0,(3,-5))
        P_.cam('bathout',(13.5,12.5,-1.6),(.6,-2.2,1.7),66,-.05)
# ---------------------------------------------------------------- the kite basket: Cody's man-lifting kites of 1901, flown from the back of the ship
mat('kcl',(.86,.80,.66),.8);mat('kred',(.60,.10,.05),.8)
def kite(M,s=1.,acc='kred'):  # two boxes on four long sticks, with wings
    M=M@Matrix.Scale(s,4);X,Zh,Y=1.15,.72,2.1
    for x in(-X,X):
        for z in(-Zh,Zh):tube([M@Vector((x,-Y,z)),M@Vector((x,Y,z))],.030*s,'ash',6)
    for y0,y1,w in((Y-1.25,Y,2.5),(-Y,-Y+1.05,1.55)):
        for z,m in((Zh,'kcl'),(-Zh,'kcl')):
            W=X+(w if z>0 else w*.55);V=[(-X,y0,z),(X,y0,z),(X,y1,z),(-X,y1,z)];put(reg(new('kt',V,[(0,1,2,3)]),m,smooth=False),M)
            for q in(-1,1):tip=(q*(X+w),y1-.05,Zh+.55) if z>0 else (q*(X+w*.6),y1-.05,-Zh-.45);put(reg(new('kw',[(q*X,y0,z),(q*X,y1,z),tip,(q*(X+w*.45),y0+.15,z+(.12 if z>0 else -.10))],[(0,1,2,3)]),acc if z>0 else m,smooth=False),M);tube([M@Vector((q*X*.0,y1-.05,0)),M@Vector(tip)],.024*s,'ash',5)
        for x in(-X,X):put(reg(new('ks',[(x,y0,-Zh),(x,y1,-Zh),(x,y1,Zh),(x,y0,Zh)],[(0,1,2,3)]),'kcl',smooth=False),M)
        for z in(-Zh,Zh):tube([M@Vector((-X,y1,z)),M@Vector((X,y1,z))],.02*s,'ash',5)
def basketcar(M,rx=1.75,ry=1.30,h=1.06,low=.0):  # an oval wicker basket with a leather rim
    k=56;P=lambda q,z:[M@Vector((rx*q*cos(t),ry*q*sin(t),z)) for t in np.linspace(0,2*pi,k+1)[:-1]]
    R9=[(.0,0),(.88,0),(.92,.05),(.965,.5),(1.0,h),(.96,h),(.925,.5),(.87,.06),(0,.06)];V=[];[V.extend(P(max(q,.001),z)) for q,z in R9];reg(new('bsk',V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(R9)-1) for j in range(k)]),'wicker')
    for z,q in zip(np.linspace(.10,h-.08,12),np.interp(np.linspace(.10,h-.08,12),[.05,.5,h],[.92,.965,1.0])):tube(P(q+.006,z)+P(q+.006,z)[:1],.022,'wicker',5)
    for t in np.linspace(0,2*pi,49)[:-1]:tube([M@Vector((rx*q*cos(t),ry*q*sin(t),z)) for q,z in((.935,.05),(.98,.5),(1.015,h))],.014,'wicker',4)
    tube(P(.985,h+.02)+P(.985,h+.02)[:1],.065,'leathb',9);return lambda t,q=.985,z=h:M@Vector((rx*q*cos(t),ry*q*sin(t),z))
if WANT('kite','kiteout'):
    HK=Tr(0,112,-58)@Rz(0)   # the ship ahead and below
    with place('kite kiteout',HK) as P_:
        at=basketcar(I4);RG=Vector((0,-.35,4.6))
        for t in(40,140,220,320):tube([at(rad(t),.985,1.06),RG],.016,'rope',6)
        L_(Matrix.Translation(RG),[(0,-.10),(.07,0),(0,.10)],'bar_',14)
        top=Vector((0,55,-25.2));LINE=[top.lerp(RG,i/24)-Vector((0,0,2.4*sin(pi*i/24))) for i in range(25)];tube(LINE,.022,'rope',6)
        K1=Vector((0,-7,13.5));tube([RG,K1+Vector((0,1.6,-1.0))],.018,'rope',5)
        for p,s,a in((K1,1.35,14),(Vector((1.0,-19,25)),1.15,16),(Vector((-.5,-31,36.5)),1.15,16),(Vector((1.0,-44,48)),1.15,18)):kite(Matrix.Translation(p)@Rx(a),s)
        tube([K1+Vector((0,-2,1)),(1,-19,24),(-.5,-31,35.5),(1,-44,47)],.016,'rope',5)
        # the map at elbow height, on a cane stand; the messenger that runs up the line with a caller's card, and its bell
        L_(I4,[(.26,.06),(.24,.10),(.07,.20),(.06,.85),(.22,.98)],'wicker',20);B_(I4,-.62,.62,-.56,.56,.98,1.015,'mahog2',bev=.02);uvface([(x,y,1.021) for x,y in((-.56,-.51),(.56,-.51),(.56,.51),(-.56,.51))],'livemap',[(0,0),(1,0),(1,1),(0,1)])
        q=LINE[23]-Vector((0,0,0));B9=at(rad(62),.985,1.06);tube([B9,B9+Vector((0,0,1.05)),B9+Vector((0,.18,1.05))],.014,'bar_',6);L_(Matrix.Translation(B9+Vector((0,.18,.86))),[(.10,0),(.085,.02),(.05,.10),(.02,.14),(0,.15)],'brass2',20)
        m9=LINE[21];B_(Matrix.Translation(m9+Vector((.0,0,-.02))),-.17,.17,-.01,.01,-.26,0,'card',bev=0);L_(Matrix.Translation(m9)@Rx(65),[(.03,-.10),(.05,0),(.03,.10)],'brass2',12)
        for n_9,x,y,to in(('england:lean',-1.18,.18,(.5,.0)),('austria:lapel',.30,.90,(-.5,-.2)),('italy:welcome',1.16,.02,(-.4,.4))):who(n_9,x,y,.06,to)
        # the deck on the ship's back where one boards, with the winch
        D=Tr(0,55,-25.9);B_(D,-2.2,2.2,-3.4,3.4,-.9,.0,'ash',bev=.02);railing([D@Vector(p) for p in((-2.1,-3.3,0),(2.1,-3.3,0),(2.1,3.3,0),(-2.1,3.3,0),(-2.1,-3.3,0))],1.0,'alu');L_(D@Tr(-.6,0,.55)@Ry(90),[(.5,0),(.5,.08),(.3,.08),(.3,1.1),(.5,1.1),(.5,1.2)],'mahog2',22);who('russia:welcome',1.2,54,-25.9,(0,0))
        P_.cam('kite',(.35,-1.02,1.86),(-.12,4.0,.55),98,.05);P_.cam('kiteout',(-22,-20,4.5),(4.0,8,7.4),84,.0)
# ---------------------------------------------------------------- the roof terrace of today's airship, with a wind harp at its forward end
def planks(x0,x1,y0,y1,w=.19):
    r=np.random.default_rng(12)
    B_(I4,x0,x1,y0,y1,-.10,-.022,'brown_',bev=0)
    for m_,c9 in(('pl0',(.50,.35,.20)),('pl1',(.56,.40,.235)),('pl2',(.44,.305,.17))):mat(m_,c9,.6)
    for x in np.arange(x0,x1-.01,w):
        y=y0-r.uniform(0,2)
        while y<y1:L=r.uniform(2.2,3.6);B_(I4,x+.004,x+w-.004,max(y,y0),min(y+L,y1)-.006,-.022,.0,'pl%d'%r.integers(3),bev=0);y+=L
if WANT('harp','harpout'):
    with place('harp harpout',Tr(0,18,-32.95)) as P_:
        X,Y0,Y1=2.7,-4.4,4.6;planks(-X,X,Y0,Y1);[B_(I4,min(q*X,q*(X+.06)),max(q*X,q*(X+.06)),Y0,Y1,-.75,.03,'mahog2',bev=.01) for q in(-1,1)];B_(I4,-X,X,Y0-.06,Y0,-.75,.03,'mahog2',bev=.01);B_(I4,-X,X,Y1,Y1+.06,-.75,.03,'mahog2',bev=.01)
        for P9 in([(-.75,Y0,0),(-X,Y0,0),(-X,Y1-.1,0)],[(.75,Y0,0),(X,Y0,0),(X,Y1-.1,0)]):railing(P9,1.0,'alu')
        # the harp: a bent frame of ash right across the bow end, its sound box is the rail, the wind plays it
        zt=lambda x:1.05+2.0*(1-(abs(x)/X)**2.6)**.5;XX=X*np.sin(np.linspace(-pi/2,pi/2,49));tube([(x,Y1,zt(x)) for x in XX],.060,'mahog2',9);tube([(x,Y1-.06,zt(x)) for x in XX],.010,'gilt',4)
        B_(I4,-X-.05,X+.05,Y1-.14,Y1+.12,.80,1.05,'mahog2',bev=.03);[tube([(x,Y1,0),(x,Y1,.8)],.03,'mahog2',7) for x in(-X,-X/3,X/3,X)];[tube([(x,Y1,.04),(x,Y1,.8)],.010,'alu',4) for x in np.arange(-X+.16,X,.16)]
        for x in np.arange(-X+.45,X-.3,.9):L_(Tr(x,Y1-.142,.925)@Rx(90),[(.075,0),(.077,.006),(.060,.008),(.055,.0015),(0,.0015)],'gilt',22);L_(Tr(x,Y1-.144,.925)@Rx(90),[(.05,.001),(0,.001)],'brown_',18)
        for k,x in enumerate(np.linspace(-X+.14,X-.14,44)):
            tube([(x,Y1,1.05),(x,Y1,zt(x)-.03)],.0032+.0022*abs(sin(k*.37)),'gilt',4);L_(Tr(x,Y1-.02,1.05),[(.010,0),(.010,.05),(0,.055)],'brass2',8)
        # a cane sofa on either side to lean on, plants, the map at elbow height
        tz9=1.0;B_(Tr(0,1.2,0),-.66,.66,-.60,.60,tz9-.035,tz9,'mahog2',bev=.02);uvface([(x,1.2+y,tz9+.004) for x,y in((-.58,-.53),(.58,-.53),(.58,.53),(-.58,.53))],'livemap',[(0,0),(1,0),(1,1),(0,1)]);[tube([(x*.55,1.2+y*.5,tz9-.03),(x*.62,1.2+y*.57,0)],.022,'alu',7) for x in(-1,1) for y in(-1,1)]
        for q in(-1,1):
            for y in(-1.4,-3.5):tubw(q*2.3,y,.27,.42);leafy(q*2.3,y,.40,12,.75,.10,.3,int(50+y*3+q),'leaf')
            armch(Tr(q*2.15,-2.45,0)@Rz(-90*q+180),'wicker')
        for n_9,x,y,to in(('turkey:welcome',-1.25,1.45,(.6,2.0)),('russia:lapel',1.25,1.9,(-1,1.4)),('germany:folded',.35,2.65,(0,1))):who(n_9,x,y,0,to)
        B_(I4,-.7,.7,Y0-1.9,Y0-.06,-.14,0,'ash',bev=.01);[railing([(q*.68,Y0-1.8,0),(q*.68,Y0-.1,0)],1.0,'alu') for q in(-1,1)];B_(I4,-.95,.95,Y0-3.9,Y0-1.9,-.6,2.1,'tcanv',bev=.08);B_(I4,-.5,.5,Y0-1.91,Y0-1.87,.04,1.95,'mahog2',bev=.01)
        P_.cam('harp',(-1.0,-1.75,1.74),(.30,2.6,1.62),90,.05);P_.cam('harpout',(-10.5,-7.5,4.6),(.3,.6,.7),58,-.05)
# ---------------------------------------------------------------- the pigeon post
if WANT('pigeon','pigeonout'):
    _z=open('inventions1900.py').read();exec(compile(_z[_z.index('def pigeon('):_z.index('PHOTO=[];loft(')],'pg','exec'));_p9=_z[_z.index('def photo('):_z.index('for q,i in PHOTO')];exec(compile(_p9,'ph','exec'));PHOTO=[]
    def flying(M,f):  # a pigeon on the wing with a letter tube on its leg
        B=M;ball(B,(0,0,0),.070,'ipig',16,(.92,1.75,.88));ball(B,(0,.135,.030),.041,'ipig2',14,(.92,1.1,1));tb(B,[(0,.07,.0),(0,.12,.02)],.045,'ipig3',10,0);bx(B@Tr(0,-.17,.0),-.05,.05,-.08,.05,-.005,.005,'ipig2',.003);lt(B@Tr(0,.17,.026)@Rx(-100),[(.010,0),(.006,.014),(0,.026)],'igun',8)
        for s in(-1,1):
            V=[(s*.03,.07,.03),(s*.03,-.07,.03),(s*.22,-.10,.03+f*.14),(s*.22,.10,.05+f*.14),(s*.47,-.10,.02+f*.24),(s*.43,.05,.04+f*.26)];put(reg(new('wg',V,[(0,1,2,3),(3,2,4,5)]),'ipig',smooth=False),B);put(reg(new('wg2',[(s*.20,-.06,.032+f*.13),(s*.20,-.13,.030+f*.125),(s*.48,-.13,.018+f*.24),(s*.46,-.07,.024+f*.245)],[(0,1,2,3)]),'ipig2',smooth=False),B)
        rd(B,(.02,-.06,-.075),(.02,.0,-.075),.012,'ired',8)
    with place('pigeon pigeonback',BESIDE) as P_:
        a,b=3.9,4.5;at=side(a,b,hoops=(CZ,),low=False);floorr(a,b);backr(a)
        for z,r_,m_ in((1.02,.045,'mahog2'),(.10,.02,'alu')):tube([at(-a,z,.03),at(a,z,.03)],r_,m_,8)
        for t in np.arange(-a+.1,a,.13):tube([at(t,.10,.03),at(t,1.0,.03)],.007,'wicker',4)
        loft(Tr(-1.95,.60,0)@Matrix.Scale(1.25,4)@Tr(0,0,-.10));print('PH',len(PHOTO))
        for q,i in PHOTO:print_(q,-.107,.107,-.162,-.014,photo('ph%d'%i,'/tmp/bld/liner_eu.jpg',(1700+420*i,1100+120*(i%2),2100+420*i,1370+120*(i%2))))
        # a high writing shelf along the rail, with thin paper, and the tubes
        yr=b*pr_(1.02)-.06;B_(I4,1.15,a-.05,yr-.60,yr,1.02,1.055,'mahog2',bev=.01);[tube([(x,yr-.52,0),(x,yr-.52,1.02)],.018,'alu',6) for x in(1.25,2.5,a-.15)]
        for x,y,g_ in((1.5,-.3,10),(2.0,-.38,-20),(2.1,-.2,35),(2.8,-.3,5),(3.3,-.35,-12)):B_(Tr(x,yr+y,1.055)@Rz(g_),-.07,.07,-.10,.10,0,.005,'card',bev=0)
        for x in(1.75,3.05):p=Vector((x,yr-.14,1.055));L_(Matrix.Translation(p),[(.035,0),(.04,.03),(.02,.05),(.02,.06),(0,.055)],'g_blue',14);tube([p+Vector((0,0,.04)),p+Vector((.06,-.05,.24))],.004,'wh',4)
        bigmap(Tr(2.25,.07,1.18)@Rz(180),1.45);clock_(Tr(.25,.12,2.92),k=.36)
        for t,f,z in((-.95,20,0),(-1.35,-30,0),(-2.3,60,0),(.55,150,0),(.1,10,0)):p=at(t,1.055,.03);pigeon(Matrix.Translation(p)@Rz(90+f),t==-1.35)
        for p,g_,f in(((-.6,6.3,2.15),-25,1.),((.9,7.4,2.6),15,-.4),((-2.6,7.6,1.65),40,.6),((2.2,9.5,2.05),-10,.9),((.3,3.5,2.25),0,.9)):flying(Tr(*p)@Rz(g_)@Rx(12),f)
        who('italy:welcome',-.45,2.75,0,(-.2,6));who('austria:table',1.75,yr-.85,0,(1.9,9));who('russia:lapel',-1.75,2.0,0,(-.3,2.6));[glow((x,1.2,2.9),14,(1,.88,.7),.4) for x in(-1.6,1.6)]
        P_.cam('pigeon',(1.0,.42,1.78),(-.15,3.6,1.45),98,.15);P_.cam('pigeonback',(.55,2.30,1.74),(-1.75,.75,1.28),92,.85)
if WANT('top','topout','dock','aloft'):exec(compile(open('new_terrace.py').read(),'terrace','exec'))
if WANT('sau','sauback','tur','turback','gym','gymback','loc','locback','shk0','shk1','shk2'):exec(compile(open('new_baths.py').read(),'baths','exec'))
if WANT('sal','salback','pal','palback','noc','nocback'):_b9=open('new_baths.py').read();exec(compile(_b9[:_b9.index("if WANT('loc'")],'baths','exec'));exec(compile(open('new_baths2.py').read(),'baths2','exec'))
c=_cam
