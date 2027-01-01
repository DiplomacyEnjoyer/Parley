# The bath, the bar, the pigeon post, the roof terrace and the kite basket, light enough for a headset. Each is built at the origin from the drawings in new_rooms.py, new_baths.py and new_terrace.py
# and saved as light_rooms/<room>.blend + .json. Run by light_rooms_run.py (BUILD=bath,bar,...). light_rooms_load.py puts them into a ship.  Metres; the door is at x 0, y 0, the window wall towards +y.
# What makes them light: rods with 3 to 6 sides, no rounded edges under 2 cm, no glass or steam, no pictures (floors and boards are plain faces in two or three tones). Maps, clocks, signs, lamps and men are only noted in the .json.
import re
# ================================================================ what one may want to change in the bath before the verdict. Any group can also be left out when loading: skip=('horse',)
BATH=dict(horse=True,shower=True,lockers=True,bench=True,pool=True,inner_steps=((-.34,.22),(-.06,-.12),(.22,-.46)))   # inner_steps: how far each step in the water reaches (x) and how high it is (z)
TERRACE=dict(gate=(.4,1.4),lift=(1.55,-2.6),winch=(-.95,-3.15))      # as in plan_lux.py
# ================================================================ the kit, light
SRC={f:open(f).read() for f in('new_rooms.py','new_baths.py','new_terrace.py','inventions1900.py')}
_f=globals();_full={k:_f[k] for k in('tube','lathe','box','slab','pillow')};_of={}
def lean(p,tol):
    p=[Vector(q) for q in p];keep={0,len(p)-1};todo=[(0,len(p)-1)]
    while todo:
        a,b=todo.pop();d=p[b]-p[a];best,at=tol,None
        for i in range(a+1,b):
            t=max(0,min(1,(p[i]-p[a]).dot(d)/d.length_squared)) if d.length_squared>1e-12 else 0;e=(p[i]-p[a]-d*t).length
            if e>best:best,at=e,i
        if at:keep.add(at);todo+=[(a,at),(at,b)]
    return [p[i] for i in sorted(keep)]
class _No:  # a shape too small to see
    matrix_world=Matrix();data=None
THIN=[.0095]
def ltube(pts,r,mat,n=8):
    if callable(r):r=max(r(.3),r(.6))
    if r<THIN[0]:return _No()
    k=3 if r<.021 else 4 if r<.05 else 5 if r<.09 else 6;return _full['tube'](lean(pts,max(.004,r*.35)),r*(1.12 if k==3 else 1.05),mat,min(n,k))
def llathe(prof,mat,at=(0,0,0),n=22,sx=1,sy=1):
    R=max(q[0] for q in prof)
    if R<.016 and prof[-1][1]-prof[0][1]<.12:return _No()
    k=5 if R<.035 else 6 if R<.07 else 8 if R<.13 else 12 if R<.30 else 16 if R<.6 else 24;return _full['lathe']([tuple(q)[:2] for q in lean([(*q,0) for q in prof],max(.004,R*.03))],mat,at,min(n,k),sx,sy)
def lbox(x0,x1,y0,y1,z0,z1,m,bev=.02,seg=2):return _full['box'](x0,x1,y0,y1,z0,z1,m,bev if bev>=.028 else 0,1)
def lslab(pts,z0,z1,mat,bev=.03,seg=3,hole=None):return _full['slab'](pts,z0,z1,mat,bev if bev>=.028 else 0,1,hole)
def both(o,t=.006):  # cloth that is seen from both sides gets a second face
    if o.data is None:return o
    b=bmesh.new();b.from_mesh(o.data);b.normal_update();g=bmesh.ops.duplicate(b,geom=b.verts[:]+b.edges[:]+b.faces[:]);F=[q for q in g['geom'] if isinstance(q,bmesh.types.BMFace)];V=[q for q in g['geom'] if isinstance(q,bmesh.types.BMVert)];N={v:v.normal.copy() for v in b.verts};[setattr(v,'co',v.co-N[v]*t) for v in V];bmesh.ops.reverse_faces(b,faces=F);b.to_mesh(o.data);b.free();return o
SPOT={};GR=[None];SHOWN={}
def G(n):GR[0]=n
def note_(k,**q):SPOT.setdefault(k,[]).append({a:(list(map(list,v)) if isinstance(v,Matrix) else [round(float(x),3) for x in v] if isinstance(v,(tuple,list,Vector)) else v) for a,v in q.items()})
def simple(n,c,r=.6,e=0.,met=0.):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    MATS[n]=m
DROP={'pane','g_clear','livemap','fallw','hotw','bathw','vap','haze'}
def checks(x0,x1,y0,y1,s,m0,m1,hole=None,turn=0.):  # a floor of tiles in two tones, as plain faces; hole: an outline cut out of it
    from mathutils import geometry as g_;V2=Vector;P=[];E=[]
    def line(a,b):P.extend((V2(a),V2(b)));E.append((len(P)-2,len(P)-1))
    Q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];[line(a,b) for a,b in zip(Q,Q[1:]+Q[:1])]
    if hole:k=len(P);P.extend(V2(p[:2]) for p in hole);E.extend((k+i,k+(i+1)%len(hole)) for i in range(len(hole)))
    c,s_=cos(rad(turn)),sin(rad(turn));L=9.
    for i in range(-30,31):
        for ax in(0,1):
            a,b=((i*s,-L),(i*s,L)) if ax else((-L,i*s),(L,i*s));a,b=[(p[0]*c-p[1]*s_,p[0]*s_+p[1]*c) for p in(a,b)];t0,t1=0.,1.;ok=True   # clip the joint to the room
            for d,lo,hi,o in((b[0]-a[0],x0,x1,a[0]),(b[1]-a[1],y0,y1,a[1])):
                if abs(d)<1e-9:ok&=lo<o<hi;continue
                u,v=sorted(((lo-o)/d,(hi-o)/d));t0,t1=max(t0,u),min(t1,v)
            if ok and t1-t0>1e-3:line(*[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in(t0,t1)])
    v,_,f,*_r=g_.delaunay_2d_cdt(P,E,[],0,1e-5)
    inh=lambda p:hole and sum((a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0] for a,b in zip(hole,hole[1:]+hole[:1]))%2
    F={m0:[],m1:[]}
    for q in f:
        p=(sum(v[i].x for i in q)/len(q),sum(v[i].y for i in q)/len(q))
        if inh(p):continue
        u,w=p[0]*c+p[1]*s_,-p[0]*s_+p[1]*c;F[m1 if int(math.floor(u/s)+math.floor(w/s))%2 else m0].append(q)
    for m,q in F.items():
        o=new('floor',[(p.x,p.y,0) for p in v],q);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[x for x in b.verts if not x.link_faces],context='VERTS');bmesh.ops.dissolve_limit(b,angle_limit=.01,verts=b.verts[:],edges=b.edges[:]);b.to_mesh(o.data);b.free();reg(o,m,smooth=False)
DW,DH=.505,2.17
def doorwall(x0,x1,h,m,y=0.,th=.02):[quad_([(a,y,c),(b,y,c),(b,y,d),(a,y,d)],m) for a,b,c,d in((x0,-DW,0,h),(DW,x1,0,h),(-DW,DW,DH,h))]
def quad_(P,m):return reg(new('wall',[tuple(p) for p in P],[tuple(range(len(P)))]),m,smooth=False)
def ldoor(M,who_=None,locked=True,w=1.0,h=2.15):  # the same door: frame, leaf with a round window, shutter, bolt, the lamp that lights when somebody knocks
    g=GR[0];G('shell');put(ltube([(-w/2-.05,.03,0),(-w/2-.05,.03,h+.05),(w/2+.05,.03,h+.05),(w/2+.05,.03,0)],.04,'mahog2',6),M);L_(M@Tr(0,.10,h+.16),[(0,-.07),(.055,-.04),(.055,.04),(0,.08)],'dimglow',8);[B_(M,s*(w/2+.05)-.03,s*(w/2+.05)+.03,.06,.14,1.09,1.21,'brass2',bev=0) for s in(-1,1)]
    G('door');zc,R,k=1.56,.24,16;ring=[(R*cos(t),zc+R*sin(t)) for t in np.linspace(0,2*pi,k+1)[:-1]]
    for y,s in((.05,1),(.012,-1)):  # the leaf has two sides, with a round hole
        A=[2*pi*i/k for i in range(k)]+[math.atan2(z-zc,x)%(2*pi) for x in(-w/2,w/2) for z in(.01,h)];A=sorted(set(round(a,6) for a in A));V=[]
        for a in A:c_,s_=cos(a),sin(a);q=min((w/2)/max(abs(c_),1e-6),((h-zc) if s_>0 else zc-.01)/max(abs(s_),1e-6));V+=[M@Vector((R*c_,y,zc+R*s_)),M@Vector((c_*q,y,zc+s_*q))]
        n=len(A);reg(new('leaf',V,[tuple(q)[::s] for i in range(n) for q in[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1)]]),'mahog2',smooth=False)
    [quad_([M@Vector((x,y,z)) for y,z in(((.012,.01),(.05,.01),(.05,h),(.012,h)) if x<0 else((.05,.01),(.012,.01),(.012,h),(.05,h)))],'mahog2') for x in(-w/2,w/2)]
    for y,a in((.05,-90),(.012,90)):L_(M@Tr(0,y,zc)@Rx(a),[(R+.05,0),(R+.05,.03),(R-.005,.035),(R-.005,-.02)],'brass2',16)
    B_(M,-w/2+.12,w/2-.12,.05,.064,.15,1.05,'mahog',bev=0);B_(M,w/2-.16,w/2-.06,.05,.10,1.02,1.06,'brass2',bev=0)
    G('bolt');put(ltube([(-w/2-.09,.10,1.15),(w/2+.09,.10,1.15)],.022,'brass2',6),M)
    G('shutter');L_(M@Tr(0,.088,zc)@Rx(-90),[(0,0),(R+.02,0),(R+.02,.014),(0,.016)],'mahog2',16);L_(M@Tr(-R+.05,.10,zc)@Rx(-90),[(.022,0),(.022,.03),(0,.035)],'brass2',6)
    SPOT['opens']=dict(door='inwards, 0 to +95 degrees about z',shutter='0 (closed) to -110 degrees about z');SPOT['hinge']=dict(door=[-w/2,.03,0],shutter=[R+.03,.095,zc]);SPOT['door']=dict(width=w,height=h,window=[0,zc,R]);G(g)
def lclock(M,t='24',s='',k=1.):  # the case only; the page draws the falling cards
    M=M@Matrix.Scale(k,4);B_(M,-.88,.88,-.20,.20,-.52,.50,'mahog2',bev=0);[B_(M,-.97,.97,-.25,.25,z,z+.05,'mahog',bev=0) for z in(-.56,.49)];B_(M,-.80,.80,-.205,.205,-.46,.44,'navy',bev=0);note_('clock',M=M,cards='x -0.36 and 0.36, 0.60 x 0.72, on both faces, y -0.215 and 0.215')
def lmap(M,w,kind='mahog2'):
    h_=w*.9131;b=.09
    for a_ in((-w/2-b,-w/2,-b,h_+b),(w/2,w/2+b,-b,h_+b),(-w/2,w/2,-b,0),(-w/2,w/2,h_,h_+b)):B_(M,a_[0],a_[1],-.035,.055,a_[2],a_[3],kind,bev=0)
    put(ltube([(-w/2,-.03,0),(w/2,-.03,0),(w/2,-.03,h_),(-w/2,-.03,h_),(-w/2,-.03,0)],.014,'gilt',5),M);quad_([M@Vector(p) for p in((-w/2,.004,0),(w/2,.004,0),(w/2,.004,h_),(-w/2,.004,h_))],'navy');note_('map',M=M,w=w,h=h_,faces='-y of M; M is the middle of the lower edge');return h_
def lplate(M,t,w,h,s):B_(M,-w/2-.02,w/2+.02,-h/2-.02,h/2+.02,-.01,.012,'ink',bev=0);quad_([M@Vector((x,y,.0135)) for x,y in((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))],'enam');note_('sign',M=M,text=t,w=w,h=h,letter=s)
def lflat(P,m,uv):  # a flat live map on a table is noted, not built
    if m=='livemap':q=[Vector(p) for p in P];note_('flatmap',corners=[round(c,3) for p in q for c in p]);return quad_(P,'navy')
    return quad_(P,m)
def lman(kind,M,look=None,*a,**k):note_('men',kind=kind,M=M,look=look)
def lwho(n,x,y,z=0.,to=None,*a,**k):note_('people',who=n,at=(x,y,z),to=to);return _No()
def lglow(p,e,c=(1,.62,.30),q=.12):note_('lamps',at=p,e=e,c=c,r=q)
def lcoil(M,r,z0,z1,turns,w,m,k=14,n=5):return put(_full['tube']([(r*cos(2*pi*i/5),r*sin(2*pi*i/5),z0+(z1-z0)*i/15) for i in range(16)],w*1.55,m,3),M)
def lball(M,p,r,m,n=20,s=(1,1,1),R=None):return put(llathe([(0,-r),(r*.72,-r*.70),(r,0),(r*.72,r*.70),(0,r)],m,n=6 if r<.1 else 8),M@Tr(*p)@(R or Matrix())@Matrix.Diagonal((*s,1)))
LIGHT=dict(tube=ltube,lathe=llathe,box=lbox,slab=lslab,_T=ltube,_L=llathe,knockdoor=ldoor,clock_=lclock,bigmap=lmap,plate=lplate,uvface=lflat,MAN0=lman,oldman=lman,man=lman,who=lwho,glow=lglow,coil=lcoil,ball=lball,
    vapour=lambda:None,watch=lambda s,z=2.35,y=1.9,k=.42:lclock(Tr(s*(3.3-.12),y,z)@Rz(90),k=k),text=lambda *a,**k:None,picture=lambda *a,**k:None,stonepic=lambda *a:None)
def src(f,a,b,*subs):  # a piece of a drawing's code with some lines changed; every change must find its place
    s=SRC[f];i=s.index(a);s=s[i:s.index(b,i+1)] if b else s[i:]
    for q in subs:
        x,y=q[:2];n=q[2] if len(q)>2 else 1;assert s.count(x)==n,(f,s.count(x),x[:90]);s=s.replace(x,y)
    return s
# ================================================================ walls of the bar: the same glass on thin ribs, one rod instead of a truss
def lside(a,b,pitch=1.1,hoops=(2.25,),low=True):
    at=lambda x,z,g=0:Vector((x,b*pr_(z)-g,z));Z9=[0,.5,.9,1.3,1.7,2.1,2.5,2.85,CZ];G('glasswall')
    for i,x in enumerate(np.linspace(-a,a,round(2*a/pitch)+1)):_full['tube']([at(x,z) for z in Z9],.034 if i%2==0 else .022,'gilt',4)
    for z in hoops:ltube([at(-a,z),at(a,z)],.022,'gilt',4)
    ltube([at(-a,CZ),at(a,CZ)],.05,'mahog2',5)
    if low:V=[at(x,z) for x in(a,-a) for z in(0,.25,.5)];reg(new('cband',V,[(j,3+j,4+j,1+j) for j in range(2)]),'mahog');both(OBJ[-1]);ltube([at(-a,.52,.02),at(a,.52,.02)],.05,'mahog2',6)
    return at
def lshell(a,b,door=True,h=3.69):
    G('shell');y1=b*.90;ys=b*pr_(CZ);zc=lambda y:3.68-.53*(max(0,y)/ys)**2.2;Y9=np.linspace(0,ys,7);V=[(x,y,zc(y)) for x in(-a,a) for y in Y9];reg(new('roof',V,[(j,j+1,8+j,7+j) for j in range(6)]),'upper2')
    for x in(-a*.5,0,a*.5):_full['tube']([(x,y,zc(y)-.02) for y in Y9],.05,'mahog2',4)
    for q in(-1,1):
        X=a*q;quad_([(X,0,0)]+[(X,b*pr_(z),z) for z in(0,.5,1.25,2.1,CZ)]+[(X,y,zc(y)) for y in Y9[::-1][1:]],'upper');panels(Tr(X,0,0)@Rz(90*q),0 if q>0 else -y1,y1 if q>0 else 0,4);ltube([(X,0,2.62),(X,b*.97,2.62)],.022,'gilt',5)
    doorwall(-a,a,h,'upper');[panels(I4,x0,x1,3) for x0,x1 in((-a,-DW-.04),(DW+.04,a))];[ltube([(x0,.02,2.62),(x1,.02,2.62)],.022,'gilt',5) for x0,x1 in((-a,a),)]
def panels(M,x0,x1,n,h=1.05):  # the mahogany dado of the saloon: one sheet, raised panels, a rail
    quad_([M@Vector(p) for p in((x0,.02,0),(x1,.02,0),(x1,.02,h),(x0,.02,h))],'mahog');B_(M,x0,x1,0,.05,h,h+.05,'mahog2',bev=0);w=(x1-x0)/n
    for i in range(n):quad_([M@Vector(p) for p in((x0+w*i+.07,.032,.14),(x0+w*(i+1)-.07,.032,.14),(x0+w*(i+1)-.07,.032,h-.12),(x0+w*i+.07,.032,h-.12))],'mahog2')
def build_bar():
    simple('wglass',(.80,.84,.84),.08)
    for n,c in(('g_green',(.05,.20,.09)),('g_amber',(.55,.22,.04)),('g_red',(.40,.03,.03)),('g_blue',(.12,.28,.50))):simple(n,c,.06)
    exec(compile(src('new_rooms.py','def bar():','def bartender(',
        ("at=side(a,b);floorr(a,b);backr(a,hole=1)","at=lside(a,b);lshell(a,b);checks(-a,a,0,b*.90,.62,'rub1','rub2',turn=45);G('counter')"),
        ("np.linspace(t0,t1,49)","np.linspace(t0,t1,25)"),("range(48)","range(24)",2),("(195,194,193,192)","(99,98,97,96)"),
        ("ys=b*pr_(.56);","G('bottles');ys=b*pr_(.56);"),(".135):\n        if r.random()<.84",".20):\n        if r.random()<.90"),
        ("    # on the counter: glasses","    G('glasses')\n    # on the counter: glasses"),("    # the beer pump","    G('counter')\n    # the beer pump"),("    # cane bar stools","    G('stools')\n    # cane bar stools"),
        ("    plate(Tr(-a+.03","    G('fit');plate(Tr(-a+.03"),("    # the way in","    G('fit')\n    # the way in"),("'mirr',bev=0)","'mirr',bev=0);note_('mirror',at=(x,.05,1.25),w=1.5,h=1.2)"),("'g_clear'","'wglass'"),
        ("p=E(.775,rad(81),0);bartender(p.x,p.y,(1.3,0))","p=E(.775,rad(81),0);note_('bartender',at=p,to=(1.3,0));G('bartender');lbarman(p.x,p.y,(1.3,0))")),'bar_light','exec'),_f);MATS['g_clear']=MATS['wglass'];bar();[both(o,.02) for o in OBJ if o.name.startswith('cfront')];[both(o,.004) for o in OBJ if o.name.split('.')[0] in('towel','bow')]
def lbarman(x,y,to):  # he stands still and polishes: one light shape in a few plain colors
    k=set(bpy.data.objects);_f['who']=_of['who'];_f['lathe']=_full['lathe'];o=bartender(x,y,to);_f['who']=lwho;_f['lathe']=llathe
    for q in set(bpy.data.objects)-k:
        if q is o:OBJ.append(q) if q not in OBJ else 0
    md=o.modifiers.new('d','DECIMATE');bpy.context.view_layer.update();n=sum(len(p.vertices)-2 for p in o.data.polygons);md.ratio=min(1,2600/n);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);o.modifiers.clear();at_=me.color_attributes.get('c');print('BARMAN',n,'->',len(me.polygons),at_ and at_.domain)
    c=np.zeros(len(at_.data)*4,np.float32);at_.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];fc=np.array([c[[me.loops[l].vertex_index if at_.domain=='POINT' else l for l in p.loop_indices]].mean(0) for p in me.polygons]);r=np.random.default_rng(1);cen=fc[r.choice(len(fc),7,replace=False)].copy()
    for _ in range(25):
        d=((fc[:,None]**.5-cen[None]**.5)**2).sum(-1);a=d.argmin(1);cen=np.array([fc[a==i].mean(0) if (a==i).any() else cen[i] for i in range(7)])
    me.materials.clear()
    for i in range(7):n_='barman%d'%i;simple(n_,tuple(float(v) for v in cen[i]),.7);me.materials.append(MATS[n_])
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.polygons.foreach_set('material_index',a.astype(np.int32));o.data=me
def build_bath():
    for n,c in(('stone0',(.49,.455,.375)),('stone1',(.43,.40,.33))):simple(n,c,.35)
    simple('cedk',(.17,.088,.036),.7);simple('water3',(.06,.36,.36),.06,.25);simple('fall',(.75,.86,.88),.2);MATS['hotw']=MATS['water3'];holed.__defaults__=(.0,.42,False);boards.__defaults__=(.135,True,1);_f.update(tiled=lambda *a,**k:None)
    exec(compile(src('new_baths.py','def cedarshell(','def sauna(',("np.linspace(0,yc,32)","np.linspace(0,yc,19)"),("range(31)","range(18)"),("wallh(Tr(0,-.02,0),[(A3,0),(-A3,0),(-A3,H3+.05),(A3,H3+.05)][::-1],circ(.245,0,1.56),(0,1.56),'ced1',th=.004)","doorwall(-A3,A3,H3+.05,'cedk',-.02);G('shell')"),
        ("hole=rrect(-2.75,2.75,.92,2.95,.55);holed(","hole=rrect(-2.75,2.75,.92,2.95,.55,5);G('glasswall');holed("),("    # the boards over the same wall","    G('shell')\n    # the boards over the same wall"),("    r=np.random.default_rng(2)","    G('glasswall');r=np.random.default_rng(2)"),("    # inner wall, ceiling","    G('shell')\n    # inner wall, ceiling"),
        ("topc('ced0',H3+.3);",""),("endwalls('ced1')","endwalls('cedk')"),("range(18)]),'ced1')","range(18)]),'cedk')")),'cedar_light','exec'),_f)
    exec(compile(src('new_baths.py','def locker():',"watery('hotw'",("N=40","N=24",2),("    Pq=[V2(p)","    checks(-A3,A3,0,B3*.92,.55,'stone0','stone1',hole=[p[:2] for p in el(.05,0)]);G('pool')\n    if 0:Pq=[V2(p)"),("    uo=new(","    if 0:uo=new("),
        ("    for i,z in enumerate((.18,.36))","    for i_,(x_,z_) in enumerate(BATH['inner_steps']):B_(I4,x_-.28,x_,2.42,3.0,-.80,z_,'ced2',bev=0)\n    for i,z in enumerate((.18,.36))"),
        ("    # left of the door","    G('bench')\n    # left of the door"),("    w=.478\n","    G('lockers');w=.478\n"),("    # the shower in the corner","    G('shower')\n    # the shower in the corner"),("    saddle(Tr(-1.42","    G('horse');saddle(Tr(-1.42"),("P0=Tr(-2.95,2.45,0)","G('shower');P0=Tr(-2.95,2.45,0)"),
        ("    plate(Tr(-A3","    G('fit');plate(Tr(-A3"),("reg(new('wat',el(-.04,.38),[tuple(range(N))]),'hotw',smooth=False)","G('water');reg(new('wat',el(-.04,.38),[tuple(range(N))]),'hotw',smooth=False);G('pool')")),'locker_light','exec'),_f)
    exec(compile(src('new_rooms.py','def needle(M)','def tub(',("np.linspace(.35,1.85,8)","np.linspace(.35,1.85,6)"),("    for i in range(34):","    for i in range(9):t=2*pi*i/9;q=.10;put(_full['tube']([(q*cos(t),q*sin(t),2.08),(q*1.5*cos(t),q*1.5*sin(t),.05)],.005,'fall',3),M)\n    for i in range(0):")),'needle_light','exec'),_f)
    locker();lman('bench',Tr(-1.45,.50,.47),(-.75,2.05,1.72));[both(o,.004) for o in OBJ if o.name.startswith('coat')];SPOT['pool']=dict(middle=[.86,2.90],half=[1.48,.98],power=2.6,rim=.55,water=.38,bottom=-.80,outer_steps=[dict(x=[-1.52,-1.21],y=[2.3,3.1],z=.18),dict(x=[-1.22,-.91],y=[2.3,3.1],z=.36)],inner_steps=[dict(x=[a-.28,a],y=[2.42,3.0],z=z) for a,z in BATH['inner_steps']])
    SPOT['caller']='whoever knocks is seen through the round window, x 0, z 1.56, from both sides';SPOT['headshake']='the last man of the list, on the upper bench, or the man nearest to somebody: now and then the man nearest to somebody slowly shakes his head, 2.4 seconds, 14 degrees to either side'
def lpigeon(M,cam=True,k=0):  # about 60 triangles
    B=M@Tr(0,0,.135);put(_full['lathe']([(0,-.15),(.05,-.09),(.072,0),(.058,.08),(0,.125)],'ipig',n=6),B@Rx(-62));put(_full['lathe']([(0,-.045),(.040,0),(0,.05)],'ipig2',n=5),B@Tr(0,.075,.155));put(_full['lathe']([(.05,0),(.034,.09)],'ipig3',n=5),B@Tr(0,.055,.05)@Rx(-12));quad_([B@Vector(p) for p in((-.035,-.09,-.03),(.035,-.09,-.03),(.045,-.23,-.085),(-.045,-.23,-.085))],'ipig2');quad_([B@Vector(p) for p in((-.008,.115,.155),(.008,.115,.155),(0,.145,.145))],'igun')
def build_pigeon():
    _z=SRC['inventions1900.py'];_f['PHOTO']=[];_f['pigeon']=lpigeon;exec(compile(src('inventions1900.py','def loft(M)','PHOTO=[];loft(',(".0045,'ibrass',5) for k in range(8)",".011,'ibrass',3) for k in range(0,8)"),(".003,'irope',4,6)",".010,'irope',3)")),'loft_light','exec'),_f)
    a,b=3.9,4.5;at=lambda x,z,g=0:Vector((x,b*pr_(z)-g,z));G('rail');[ltube([at(-a,z,.03),at(a,z,.03)],r_,m_,8) for z,r_,m_ in((1.02,.045,'mahog2'),(.10,.02,'gilt'))];[_full['tube']([at(t,.10,.03),at(t,1.0,.03)],.012,'gilt',3) for t in np.arange(-a+.15,a,.15)]
    G('loft');loft(Tr(-1.95,.60,0)@Matrix.Scale(1.25,4));[quad_([q@Vector(p) for p in((.107,.004,-.162),(-.107,.004,-.162),(-.107,.004,-.014),(.107,.004,-.014))],'sepia') for q,i in PHOTO]
    body=src('new_rooms.py','        # a high writing shelf',"        who('italy:welcome',-.45",("        # a high writing shelf","        G('shelf')\n        # a high writing shelf"),("        bigmap(Tr(2.25","        G('fit');bigmap(Tr(2.25"),("        for t,f,z in((-.95","        G('birds')\n        for t,f,z in((-.95"),("        for p,g_,f in((","        G('flying')\n        for p,g_,f in((")).replace('\n        ','\n').strip()
    exec(compile(src('new_rooms.py','    def flying(M,f)','    with place(',("rd(B,(.02,-.06,-.075),(.02,.0,-.075),.012,'ired',8)","B_(B,.01,.03,-.06,0,-.085,-.065,'ired',bev=0)")).replace('\n    ','\n').strip().replace("bx(B@Tr(0,-.17,.0),-.05,.05,-.08,.05,-.005,.005,'ipig2',.003)","both(quad_([B@Vector(p) for p in((-.04,-.11,0),(.04,-.11,0),(.055,-.25,0),(-.055,-.25,0))],'ipig2'))"),'flying','exec'),_f);_w=_f['flying']
    def fl(M,f):
        k=len(OBJ);_w(M,f);[both(o) for o in OBJ[k:] if o.name.startswith('wg')]
    _f['flying']=fl;_f.update(a=a,b=b,at=at);exec(compile(body,'pigeon_light','exec'),_f);SPOT['note']='the shelf, x 1.15 to 3.85 along the rail at 1.02, is where one writes the secret note'
def build_terrace():
    t_=TERRACE;_f['hz_']=None;s=src('new_terrace.py','from mathutils','def kites(',("crown();T=np.linspace(0,2*pi,121)","T=np.linspace(0,2*pi,65)"),("range(120)","range(64)",2),("np.linspace(0,2*pi,105)[:-1]]","np.linspace(0,2*pi,61)[:-1]]",1),("np.linspace(0,2*pi,105)[:-1]+pi/104","np.linspace(0,2*pi,61)[:-1]+pi/60"),(".0075,'rope',4)",".011,'rope',3)"),
        ("B9=.155","B9=.19"),("B_(I4,x+.003,x+B9-.003,p,q-.005,-.022,0,'pl%d'%r.integers(3),bev=0)","quad_([(x+.002,p,0),(x+B9-.002,p,0),(x+B9-.002,q-.004,0),(x+.002,q-.004,0)],'pl%d'%r.integers(3))"),("    # the wind harp","    G('deck');quad_([(*ov(t,.985),-.03) for t in T[:-1]],'brown_')\n    G('harp')\n    # the wind harp"),
        ("    # lacing: the cloth","    G('lacing')\n    # lacing: the cloth"),("    # the deck: thin laid","    G('deck')\n    # the deck: thin laid"),("np.linspace(pi/2,-pi/2,61)","np.linspace(pi/2,-pi/2,29)"),("range(60)","range(28)"),("(243,242,241,240)","(115,114,113,112)"),
        ("tube([(x,y,z0),(x,y,top(t)-.03)],.003+.002*abs(sin(k*.37)),'gilt',4)","_full['tube']([(x,y,z0),(x,y,top(t)-.03)],.0055,'gilt',3)"),("np.linspace(H0+.05,H1-.05,46)","np.linspace(H0+.05,H1-.05,40)"),("    # thin stanchions","    G('rail')\n    # thin stanchions"),("*9));A=","*4.5));A="),("for s in(0,.25,.5,.75)","for s in(0,.5)"),("(.62,.011,'rope'),(.32,.011,'rope')","(.50,.013,'rope')"),
        ("    # today's little open lift","    G('lift')\n    # today's little open lift"),("LY=-3.35;M=Tr(0,LY,0)","LX,LY=%r;M=Tr(LX,LY,0)"%(t_['lift'],)),(".008,'brass2',4) for y in np.arange(-.58,.6,.145)",".012,'brass2',3) for y in np.arange(-.58,.6,.19)"),("P=[(.84*np","P=[(LX+.84*np"),("np.linspace(0,pi,33)","np.linspace(0,pi,13)"),("[(33*a+i,33*a+i+1,33*a+34+i,33*a+33+i) for a in range(5) for i in range(32)]","[(13*a+i,13*a+i+1,13*a+14+i,13*a+13+i) for a in range(5) for i in range(12)]"),("'tcanv');glow((0,LY","'tcanv');both(OBJ[-1],.02);glow((LX,LY"),
        ("    # the map at elbow height","    G('stand')\n    # the map at elbow height"),("    armch(Tr(-1.75,-1.75,0)@Rz(60),'wicker')","    G('chair');armch(Tr(-1.75,-1.35,0)@Rz(90),'wicker')"),("    # the winch for the kite","    G('winch')\n    # the winch for the kite"),("M=Tr(1.62,-2.45,0);","M=Tr(%r,%r,0);"%t_['winch']),("for k in range(11)]","for k in range(0)];L_(M@Tr(-.24,0,.48)@Ry(90),[(.13,0),(.145,.24),(.13,.48)],'rope',10)"),
        ("G=[(*ov(t),top(t)) for t in HT];G[0]=(*G[0][:2],rimz(G[0][0]));G[-1]=(*G[-1][:2],rimz(G[-1][0]));tube(G,","A9=[(*ov(t),top(t)) for t in HT];A9[0]=(*A9[0][:2],rimz(A9[0][0]));A9[-1]=(*A9[-1][:2],rimz(A9[-1][0]));tube(A9,"))
    s=s[:s.index('def crown()')]+s[s.index('def rimz(x)'):];exec(compile(s,'terrace_light','exec'),_f);G('rim');terrace(gate=t_['gate']);SPOT['oval']=dict(half=[2.75,4.5],power=2.3,deck=0,note='rim height follows the crown of a 24-sided balloon of radius 8.8 m');SPOT['winch']=[t_['winch'][0],t_['winch'][1],.48];SPOT['lift']=dict(middle=list(t_['lift']),size=[1.3,1.5]);SPOT['gate']=list(t_['gate'])
def lbasketcar(M,rx=1.75,ry=1.30,h=1.06,low=.0):  # staves in two tones and three hoops read as wickerwork from any distance
    k=28;P=lambda q,z:[M@Vector((rx*q*cos(t),ry*q*sin(t),z)) for t in np.linspace(0,2*pi,k+1)[:-1]]
    for a,b in(((.90,0),(.965,.5)),((.965,.5),(1.0,h))):
        for d in(0,1):  # outside, then inside
            A,B=P(a[0]-.05*d,a[1]+.03*d),P(b[0]-.05*d,b[1])
            for c in(0,1):reg(new('bsk',A+B,[((i,(i+1)%k,k+(i+1)%k,k+i) if not d else(k+i,k+(i+1)%k,(i+1)%k,i)) for i in range(k) if (i+(a[1]>0))%2==c]),'wicker' if c else 'wicker2',smooth=False)
    quad_(P(.86,.03),'wicker');quad_(P(.90,0)[::-1],'wicker')
    for z,q in((.05,.925),(.5,.975),(.80,.995)):ltube(P(q,z)+P(q,z)[:1],.022,'wicker2',4)
    ltube(P(.985,h+.02)+P(.985,h+.02)[:1],.065,'leathb',6);return lambda t,q=.985,z=h:M@Vector((rx*q*cos(t),ry*q*sin(t),z))
def build_kite():
    simple('wicker2',(.40,.235,.09),.75);_f['basketcar']=lbasketcar;exec(compile(src('new_rooms.py','def kite(M','def basketcar('),'kite','exec'),_f);_k=_f['kite']
    def kt(M,s=1.,acc='kred'):
        n=len(OBJ);_k(M,s,acc);[both(o,.02) for o in OBJ[n:] if o.name[:2] in('kt','kw','ks')]
    _f['kite']=kt;THIN[0]=.0;exec(compile(src('new_terrace.py','def kites(',"DM=Tr(4.22"),'kites','exec'),_f);G('car');RG=basket(I4);G('kites');kites(0,RG);SPOT['ring']=list(RG);SPOT['floor']=.06;SPOT['inside']=[1.75*.86,1.30*.86];THIN[0]=.0095
ALL=dict(bath=build_bath,bar=build_bar,pigeon=build_pigeon,terrace=build_terrace,kite=build_kite)
OUTW=dict(kite=())
def face_in(o,ref):  # open sheets show one side only: turn it to the people
    b=bmesh.new();b.from_mesh(o.data)
    if any(not e.is_manifold for e in b.edges):
        fl=[f for f in b.faces if f.normal.dot(ref-f.calc_center_median())<0]
        if fl:bmesh.ops.reverse_faces(b,faces=fl)
    b.to_mesh(o.data);b.free()
def right_out(me):  # closed shapes that were built inside out
    b=bmesh.new();b.from_mesh(me)
    if all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(b,faces=b.faces[:]);b.to_mesh(me)
    b.free()
INSIDE={'bd','wall','endc','holed','back9','roof','floor','bsheet','tin','tbt','wat','margin','coam','cane','coat'}
EYES=dict(bath=[(0,.7,1.7),(-.7,2.1,1.7),(1.1,2.9,.85),(2.2,1.4,1.7),(-2.2,2.9,1.7)],bar=[(0,.7,1.7),(-2.3,1.3,1.7),(2.3,1.3,1.7),(0,3.6,1.7),(1.8,3.3,1.7)],pigeon=[(0,1.5,1.7),(-2,2.6,1.7),(2.4,2.8,1.7),(-3.4,2,1.7)],terrace=[(0,0,1.7),(1,-1.5,1.7),(-1.6,-2.6,1.7),(0,3.2,1.7),(2,.9,1.7),(5.,.9,1.5)],kite=[(1,0,1.7),(-1,.3,1.7),(0,-.8,1.7),(3,0,.5),(0,-3,1.7),(0,4,0.)])
def backs(nm,L):  # from where people stand: does any sheet show the side that the page does not draw?
    from mathutils.bvhtree import BVHTree as T_;V=[];F=[];W=[]
    for o in L:
        if o['g'] in('bartender',):continue
        k=len(V);V+=[v.co.copy() for v in o.data.vertices]
        for p in o.data.polygons:F.append([k+i for i in p.vertices]);W.append((o['g'],o.name.split('.')[0],o.data.materials[p.material_index].name[3:]))
    t=T_.FromPolygons(V,F);N=6000;C9={}
    for e in EYES[nm]:
        for i in range(N):
            z=1-2*(i+.5)/N;q=(1-z*z)**.5;a=i*2.399963;d=Vector((q*cos(a),q*sin(a),z));h=t.ray_cast(Vector(e),d)
            if h[0] is not None and h[1].dot(d)>.02:C9[W[h[2]]]=C9.get(W[h[2]],0)+1
    print('BACKS',nm,sorted(C9.items(),key=lambda q:-q[1])[:16])
def build(nm):
    global SPOT
    k=set(bpy.data.objects);n0=len(OBJ);SPOT=_f['SPOT']={};_f['GR'][0]='fit';saved={q:_f.get(q) for q in LIGHT};_of.update(saved);_f.update(LIGHT);tag={};mark=[n0]
    _g=_f['G']
    def G2(n):
        for o in OBJ[mark[0]:]:tag[o.name]=GR[0]
        mark[0]=len(OBJ);GR[0]=n
    _f['G']=G2;ALL[nm]();G2(None);_f['G']=_g;_f.update({q:v for q,v in saved.items() if v is not None});bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();keep=[];cnt={};cm={}
    ref=Vector(dict(bath=(.0,2.2,1.6),bar=(0,1.9,1.9),pigeon=(0,2.,1.9),terrace=(0,0,1.8),kite=(0,0,1.6))[nm]);HID={'door','bolt','shutter','flying','kites'}
    for o in OBJ[n0:]:
        if o.type!='MESH' or not o.data.materials or o.data.materials[0].name.split('.')[0] in DROP and o.data.materials[0] is not MATS.get('water3'):continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=False,depsgraph=dg);me.transform(o.matrix_world)
        if o.matrix_world.determinant()<0:me.flip_normals()
        right_out(me)
        while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
        for a in[a.name for a in me.color_attributes]:me.color_attributes.remove(me.color_attributes[a])
        q=bpy.data.objects.new(o.name.split('.')[0],me);g=tag[o.name];q['g']=g
        if g not in HID and q.name.split('.')[0] in INSIDE:face_in(q,Vector((0,-9,.6)) if q.name.startswith('cane') else ref)
        for i,m in enumerate(me.materials):
            n_=[k9 for k9,v9 in MATS.items() if v9 is m];n_=n_[0] if n_ else m.name.split('.')[0];n_={'hotw':'water3'}.get(n_,n_);z='lr_'+n_
            if z not in bpy.data.materials:
                b=m.node_tree.nodes['Principled BSDF'].inputs;c_=tuple(b['Base Color'].default_value)[:3] if not b['Base Color'].links else {'ash':(.46,.30,.15)}.get(n_,(.5,.5,.5));w_=bpy.data.materials.new(z);w_.use_nodes=True;y=w_.node_tree.nodes['Principled BSDF'].inputs;y['Base Color'].default_value=(*c_,1);y['Roughness'].default_value=b['Roughness'].default_value;y['Metallic'].default_value=b['Metallic'].default_value
                if b['Emission Strength'].default_value>0:y['Emission Color'].default_value=(*c_,1);y['Emission Strength'].default_value=b['Emission Strength'].default_value
            me.materials[i]=bpy.data.materials[z]
        t=sum(len(p.vertices)-2 for p in me.polygons);cnt[g]=cnt.get(g,0)+t;n9=g+':'+q.name.split('.')[0]+':'+me.materials[0].name[3:];cm[n9]=cm.get(n9,0)+t;keep.append(q)
    backs(nm,keep)
    os.makedirs('light_rooms',exist_ok=True);bpy.data.libraries.write('light_rooms/%s.blend'%nm,set(keep),compress=True);SPOT['triangles']=cnt
    json.dump(SPOT,open('light_rooms/%s.json'%nm,'w'),indent=0,default=float);print('ROOM',nm,sum(cnt.values()),'triangles',cnt,len(keep),'shapes',len({m.name for q in keep for m in q.data.materials}),'materials');print('MOST',sorted(cm.items(),key=lambda q:-q[1])[:26],flush=True)
    for o in set(bpy.data.objects)-k:bpy.data.objects.remove(o)
    del OBJ[n0:]
