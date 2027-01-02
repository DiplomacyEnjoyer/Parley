# The liner airship with only things a light ship could carry: veneer, silk, wicker, cane, paper cards and aluminium lattice; no steel door, no iron, no brass tubs. Concept pictures only.
#   LIGHT=1 ROOM=saloon MOOD=day PRE=light HOOK="exec(open('liner_mood.py').read())" VIEW=hall,aft python liner3.py view     (VIEW=over: the dining room, VIEW=loft: the sailmaker's loft; each alone)
mat('pearl',(.80,.86,.84),.12);mat('card',(.88,.82,.68),.6);mat('navy',(.022,.045,.13),.5);mat('shade_',(.85,.55,.28),.7,1.6);mat('silkp',(.80,.70,.50),.5);recolor('wicker',(.50,.31,.13),.7)
def bbx(o):q=[o.matrix_world@Vector(c) for c in o.bound_box];return [min(p[i] for p in q) for i in range(3)],[max(p[i] for p in q) for i in range(3)]
def hide_(f):
    for o in list(OBJ):
        if o.type=='MESH' and o.data.vertices and not o.name.startswith('who'):
            a,b=bbx(o);m=o.data.materials[0].name.split('.')[0] if o.data.materials and o.data.materials[0] else ''
            if f(a,b,m,o):o.hide_render=True
_txt=bpy.data.fonts.load('/tmp/bld/sign.ttf')
def words_(M,t,h_,m):
    cu=bpy.data.curves.new('t','FONT');cu.body=t;cu.font=_txt;cu.size=h_;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.001;cu.offset=h_*.012;o=bpy.data.objects.new('t',cu);C.objects.link(o);o.matrix_world=M;cu.materials.append(MATS[m]);return o
def clock_(M,t='24',s='SPRING 1901',k=1.):  # falling number cards in a thin veneer case; M: middle of the case, it faces -y and +y
    M=M@Matrix.Scale(k,4);B_(M,-.88,.88,-.20,.20,-.52,.50,'mahog2',bev=.03);[B_(M,-.97,.97,-.25,.25,z,z+.05,'mahog',bev=.015) for z in(-.56,.49)]
    for q in(0,180):
        F_=M@Rz(q);B_(F_,-.80,.80,-.212,-.20,-.46,.44,'navy',bev=0);put(tube([(x,-.215,z) for x,z in((-.80,-.46),(.80,-.46),(.80,.44),(-.80,.44),(-.80,-.46))],.012,'gilt',5),F_)
        for x,d in zip((-.36,.36),t):
            for z0,z1 in((.005,.36),(-.355,-.005)):B_(F_,x-.30,x+.30,-.235,-.212,z0+.045,z1+.045,'card',bev=.012)
            words_(F_@Tr(x,-.237,.048)@Rx(90),d,.74,'navy');[B_(F_,x+s_*.31-.012,x+s_*.31+.012,-.24,-.212,.0,.09,'gilt',bev=0) for s_ in(-1,1)]
        words_(F_@Tr(0,-.216,-.385)@Rx(90),s,.105,'card')
def tubw(x,y,r,h_):L_(Tr(x,y,0),[(r*.72,0),(r*.80,.04),(r*1.0,h_*.6),(r*1.05,h_),(r*.93,h_),(r*.9,h_-.05),(0,h_-.05)],'wicker',22);[tube([(x+r*q*cos(t),y+r*q*sin(t),z) for t in np.linspace(0,2*pi,25)],.016,'wicker',5) for q,z in((.82,.05),(1.0,h_*.6),(1.05,h_))]
recolor('alu',(.62,.61,.58),.34,.85)
if VIEWS[0] in('hall','aft'):
    YW=-6.32
    hide_(lambda a,b,m,o:(b[1]<-4.4 and a[1]<-6.25 and not o.name.startswith(('drape','swag','corn'))) or (4.0<a[0] and b[0]<6.75 and -6.4<a[1] and b[1]<-3.7 and m in('white2','smoked','brass')) or (m=='brass' and a[0]<-6.2 and b[1]>-6 and a[2]>2.5) or (m in('white2','smoked') and -6.6<a[1] and b[1]<-4.9 and b[2]<4.6) or (m in('white2','smoked','alu') and a[1]<-6 and b[1]<-4.9))
    hide_(lambda a,b,m,o:m=='iron' and a[0]>-3.5 and b[0]<3.5 and a[1]>-3 and b[1]<3.5)
    hide_(lambda a,b,m,o:abs((a[0]+b[0])/2)>5.6 and 5.7<(a[1]+b[1])/2<7.1 and b[2]<.62 and b[0]-a[0]<1.1 and m not in('drape','wicker'));[tubw(x*6.3,6.4,.34,.48) for x in(-1,1)]
    # the table keeps its top and stands on lattice girders, like the ship itself
    for x in(-1.45,1.45):
        for y in(-1.0,1.0):girder((x,y,0),(x,y,.80),(-.16 if x>0 else .16,0,0),.20,4,.017)
    for y in(-1.0,1.0):tube([(-1.45,y,.12),(1.45,y,.12)],.017,'alu',6)
    # the back wall: thin veneer on a frame, mother-of-pearl lines, and the live map right across it
    B_(I4,-8.3,8.3,YW-.06,YW,0,6.5,'upper',bev=0);B_(I4,-8.3,8.3,YW,YW+.03,0,3.62,'mahog',bev=0);B_(I4,-8.3,8.3,YW,YW+.10,3.60,3.74,'mahog2',bev=.02);tube([(-8.2,YW+.10,3.72),(8.2,YW+.10,3.72)],.02,'gilt',5)
    w=4.7;h_=bigmap(Tr(0,YW+.12,.82)@Rz(180),w)
    for x,w_ in((-2.62,.22),(2.62,.22)):B_(I4,x-w_/2,x+w_/2,YW,YW+.14,0,5.3,'mahog2',bev=.02);L_(Tr(x,YW+.10,5.28),[(.14,0),(.20,.10),(.24,.16),(0,.18)],'gilt',18)
    for s in(-1,1):
        xd=s*3.95
        for z0,z1 in((.18,2.18),):  # a light door: a spruce frame, veneer below, painted silk above
            B_(I4,xd-.55,xd+.55,YW+.02,YW+.07,.02,2.36,'mahog2',bev=.02);B_(I4,xd-.40,xd+.40,YW+.06,YW+.085,.16,.92,'mahog',bev=.015);M=Tr(xd,YW+.065,1.62)@Rx(-90)@Matrix.Diagonal((.72,1,1,1));L_(M,[(.52,0),(.52,.03),(.46,.045)],'gilt',30);L_(M,[(.46,.02),(0,.02)],'silkp',30);L_(Tr(xd-s*.44,YW+.10,1.05),[(0,-.03),(.03,0),(0,.03)],'brass2',12)
        put(tube([(xd-.60,YW+.06,0),(xd-.60,YW+.06,2.42),(xd+.60,YW+.06,2.42),(xd+.60,YW+.06,0)],.035,'mahog2',6),I4)
        for x0,x1,z0,z1 in((s*3.02,s*3.24,.2,3.4),(s*4.66,s*5.55,.2,1.0),(s*4.66,s*5.55,1.15,3.4),(s*3.36,s*4.54,2.60,3.4),(s*5.75,s*7.4,.2,1.0),(s*5.75,s*7.4,1.15,3.4)):
            x0,x1=min(x0,x1),max(x0,x1);B_(I4,x0,x1,YW+.02,YW+.045,z0,z1,'mahog2',bev=.012);tube([(x0+.06,YW+.05,z0+.06),(x1-.06,YW+.05,z0+.06),(x1-.06,YW+.05,z1-.06),(x0+.06,YW+.05,z1-.06),(x0+.06,YW+.05,z0+.06)],.006,'pearl',4)
        for x0,x1 in((s*3.0,s*4.2),(s*4.4,s*5.6)):B_(I4,min(x0,x1),max(x0,x1),YW,YW+.03,3.98,4.95,'upper2',bev=.02)
        p=Vector((s*2.62,YW+.42,2.55));tube([(s*2.62,YW+.1,2.40),(s*2.62,YW+.4,2.36),p-Vector((0,0,.08))],.014,'brass2',6);L_(Matrix.Translation(p),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',16);glow(p+Vector((0,.2,0)),14)
        palm(s*7.0,-5.3,2.3,14,1.35,int(44+s),.4);tubw(s*7.0,-5.3,.36,.5);[leafy(s*7.0,-5.3,.46,8,.6,.09,.25,int(900+s*3+j),'leaf2') for j in range(2)]
        for y,a in((-3.9,-s*70),(4.9,-s*100+0),(3.4,-s*85)):armch(Tr(s*7.0,y,0)@Rz(a+180),'wicker')
        tubw(s*7.15,5.65,.22,.42);leafy(s*7.15,5.65,.40,10,.5,.09,.25,int(60+s),'leaf')
        glow((s*3.4,-2.4,5.2),16,(1,.86,.66),.3)
    glow((0,-2.8,5.3),22,(1,.88,.70),.3)
    zc=4.32;clock_(Tr(0,.35,zc));[tube([(x,.35,zc+.52),(x,.35,cz(x)-.03)],.012,'gilt',5) for x in(-.7,.7)]
    CAMS['hall']=((-1.5,-5.1,1.95),(.18,4,2.60),99,EXP);CAMS['aft']=((2.3,5.9,1.9),(-.75,-4,2.15),90,EXP)
if VIEWS[0] in('hall','aft'):
    CAMS['gal']=((7.05,-4.9,3.72+1.68),(-1.6,3.6,.9),88,EXP);CAMS['bridge']=((-.9,10.3,1.85),(.5,17,1.45),98,EXP)
    CAMS['f0']=CAMS['f1']=CAMS['f2']=CAMS['f3']=CAMS['f4']=((5.5,-3.9,3.72+1.72),(-1.5,2.4,.0),92,EXP)
    if any(v[0]=='f' for v in VIEWS):  # floors to choose from, painted by liner_floors.py
        FLR=[]
        for k in(1,2,3,4):
            picture('floor%d'%k,'/tmp/bld/floor_%d.png'%k,{1:.22,2:.45,3:.40,4:.20}[k]);P=[(-8.2,-10.2,.022),(8.2,-10.2,.022),(8.2,9.6,.022),(-8.2,9.6,.022)];hx=[];o=new('floorx',[(x*.985 if 0 else x,y,z) for x,y,z in P],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',c_) for i,c_ in enumerate(((0,0),(1,0),(1,1),(0,1)))];o.data.materials.append(MATS['floor%d'%k]);FLR.append(o)
        def showextra(v):
            for k,o in enumerate(FLR):o.hide_render=v!='f%d'%(k+1)
if 'bath' in VIEWS:
    for o in bpy.data.objects:
        if o.name.startswith('keelc'):o.hide_render=True  # the keel's outer skin runs through the room
    glow((-.6,-33.2,2.7),60,(1,.86,.66),.3)
if 'bath' in VIEWS:  # the bath carries the ship's water ballast: a tub of rubbered canvas in ash hoops, tiles only painted on
    recolor('copper',(.80,.72,.56),.7,0.);FR[0]='gar';M=WM(-24,0)@Tr(-.2,.1,0);[put(tube([(q*cos(t),q*sin(t),z) for t in np.linspace(0,2*pi,49)],.035,'ash',6),M) for q,z in((1.79,.12),(1.82,.40),(1.80,.73))];[put(tube([(1.80*cos(t),1.80*sin(t),0),(1.86*cos(t),1.86*sin(t),.38),(1.82*cos(t),1.82*sin(t),.74)],.022,'ash',5),M) for t in np.linspace(0,2*pi,25)[:-1]]
    e=M@Vector((0,0,0));print('BATH',e,SB);CAMS['bath']=((e.x-3.0,-30.75,1.85),(e.x+.55,e.y-.35,.95),94,.35)
if VIEWS[0]=='over':
    recolor('smoked',(.20,.080,.032),.25);recolor('ebony',(.42,.25,.11),.5);recolor('leatherg',(.55,.38,.19),.75)
    FR[0]='din';ya,yb=-27.6,-16.32;Xw=8.15
    # silk with ginkgo leaves between thin veneer, a painted sky, and little electric lamps with silk shades in place of open flames
    if 'silk_' not in MATS:picture('silk_','/tmp/bld/ceil_silk.png',.55)
    picture('oval_','/tmp/bld/ceil_oval.png',.75)
    def panel(x0,x1,y,z0,z1,m,k=2.6):
        V=[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)];o=new('panel',V,[(3,2,1,0)]);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([(V[l.vertex_index][0]/k,V[l.vertex_index][2]/k) for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS[m]);OBJ.append(o);put(tube([(x0,y-.01,z0),(x1,y-.01,z0),(x1,y-.01,z1),(x0,y-.01,z1),(x0,y-.01,z0)],.022,'gilt',5),I4)
    B_(I4,-8.3,8.3,yb,yb+.05,0,4.7,'mahog2',bev=0);B_(I4,-8.3,8.3,yb-.04,yb,.94,1.02,'mahog',bev=.01)
    for x0,x1 in((-1.2,.9),(1.2,3.3),(3.6,5.7),(6.0,7.6)):panel(x0,x1,yb-.02,1.2,3.5,'silk_');B_(I4,x0,x1,yb-.02,yb,.16,.82,'mahog',bev=.015)
    ceilz=4.12;B_(I4,-8.3,8.3,ya,yb,ceilz,ceilz+.04,'upper2',bev=0);B_(I4,-8.3,8.3,yb-.10,yb,3.70,ceilz,'upper',bev=.02);tube([(-8.2,yb-.11,3.72),(8.2,yb-.11,3.72)],.025,'gilt',6)
    a_,b_,xc,yc=1.7,4.3,5.2,-22.;n=64;V=[(xc,yc,ceilz-.02)]+[(xc+a_*cos(2*pi*i/n),yc+b_*sin(2*pi*i/n),ceilz-.02) for i in range(n)];o=new('oval',V,[(0,1+(i+1)%n,1+i) for i in range(n)]);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([(.5+(V[l.vertex_index][0]-xc)/a_/2.05,.5+(V[l.vertex_index][1]-yc)/b_/2.05) for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS['oval_']);OBJ.append(o)
    for q,r_ in((1,.07),(1.08,.025)):tube([(xc+a_*q*cos(t),yc+b_*q*sin(t),ceilz-.03) for t in np.linspace(0,2*pi,73)],r_,'gilt',8)
    hide_(lambda a,b,m,o:o.name.startswith('globe') or (m in('lamp','globe','gas','brass') and a[2]>2.2 and a[1]>-27 and b[1]<-16.5) or (m=='alu' and a[2]>3.75 and b[1]<-16 and a[1]>-28))
    _fl=[]
    hide_(lambda a,b,m,o:m=='lamp' and .9<a[2]<1.4 and -27<a[1]<-16.5 and (_fl.append(((a[0]+b[0])/2,(a[1]+b[1])/2)) or True));print('FLAMES',_fl)
    for x_,y_ in _fl:
        M=Tr(x_,y_,.886);L_(M,[(.045,.30),(.115,.30),(.065,.47),(.060,.47)],'shade_',20);p=M@Vector((0,0,.37));glow(p,3.5,(1,.72,.40),.05)
    for y in(-18.5,-22,-25.5):glow((5.2,y,3.5),26,(1,.86,.66),.4);glow((1.5,y,3.2),14,(1,.86,.66),.4)
    CAMS['over']=((2.7,-23.6,1.95),(8.3,-19.0,1.35),96,.40)

if VIEWS[0]=='loft':  # between two gas cells, up in the hull: the sailmaker keeps patching them, and four people can talk behind a laced canvas door
    Z0=400.;T_=Tr(0,0,Z0);k1=len(OBJ);YE=3.3
    def gmat(n,c,e):  # goldbeater's skin: thousands of small pieces, light comes through
        m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes;l=m.node_tree.links;b=q['Principled BSDF'];u=q.new('ShaderNodeUVMap');u.uv_map='u';br=q.new('ShaderNodeTexBrick');l.new(u.outputs[0],br.inputs['Vector']);br.inputs['Scale'].default_value=1.;br.inputs['Brick Width'].default_value=.40;br.inputs['Row Height'].default_value=.27;br.inputs['Mortar Size'].default_value=.007;br.inputs['Mortar Smooth'].default_value=.6
        br.inputs['Color1'].default_value=(*c,1);br.inputs['Color2'].default_value=(c[0]*.93,c[1]*.88,c[2]*.80,1);br.inputs['Mortar'].default_value=(c[0]*.88,c[1]*.80,c[2]*.68,1);l.new(br.outputs[0],b.inputs['Base Color']);l.new(br.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e;b.inputs['Roughness'].default_value=.30;nz=q.new('ShaderNodeTexNoise');mp9=q.new('ShaderNodeMapping');mp9.inputs['Scale'].default_value=(1.7,.45,1);l.new(u.outputs[0],mp9.inputs[0]);l.new(mp9.outputs[0],nz.inputs['Vector']);nz.inputs['Detail'].default_value=1;bu=q.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.8;bu.inputs['Distance'].default_value=.22;l.new(nz.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal']);MATS[n]=m;m.cycles.emission_sampling='NONE'
    gmat('gcell',(.82,.72,.54),.05)
    bul=lambda y,z:1.22+.20*((z-1.7)/1.0)**2*(1.2 if z<1.7 else .42)+.030*y*y
    wr=lambda y,z,s:1.7*(.030*sin(y*4.1+1.2*sin(z*1.3)+s)*(.6+max(0,z-2.2)*.7+max(0,1.0-z)*.8)+.016*sin(y*9.7+z*1.4+s)*(1+max(0,z-2.5))+.02*sin(z*2.3+y*.7))
    for s in(-1,1):
        Y_=np.linspace(-6,6,150);Z_=np.linspace(-1.2,7.2,70);V=[];uv=[]
        for z in Z_:
            for y in Y_:
                w_=wr(y,z,s);V.append((s*(bul(y,z)+w_),y,z));uv.append((y+z*.02,z))
        nY=len(Y_);o=new('gc',V,[(i*nY+j,i*nY+j+1,(i+1)*nY+j+1,(i+1)*nY+j) for i in range(len(Z_)-1) for j in range(nY-1)]);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([uv[l.vertex_index] for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS['gcell']);[setattr(p,'use_smooth',True) for p in o.data.polygons];OBJ.append(o)
        for k in range(-12,13):  # the cord net that holds the cell in its frame
            for d in(-1,1):
                L9=[(k*1.1+d*(z-2)*.62,z) for z in np.linspace(-1,7,34)];L9=[(s*(bul(y,z)+wr(y,z,s)-.012),y,z) for y,z in L9 if -5.5<y<5.5]
                if len(L9)>2:tube(L9,.007,'rope',4)
    # the catwalk: spruce boards on lattice girders, an arch of girders every three metres
    for i in range(9):B_(I4,-1.02+.227*i,-1.02+.227*i+.215,-6,YE,-.04,0,'ash',bev=.004)
    recolor('ash',(.46,.30,.15),.5)
    for x in(-.98,.98):girder((x,-6,-.10),(x,YE,-.10),(0,0,-.26),.22,20,.017)
    for y in(-2.6,.4,YE-.02):
        for s in(-1,1):girder((s*1.20,y,-.3),(s*1.20,y,2.55),(s*.16,0,0),.20,8,.016);girder((s*1.20,y,2.55),(0,y,3.75),(s*.05,0,.17),.20,5,.016)
    sk=bpy.data.materials.new('skin');sk.use_nodes=True;b=sk.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.9,.86,.76,1);b.inputs['Emission Color'].default_value=(1,.84,.60,1);b.inputs['Emission Strength'].default_value=2.2;MATS['skin']=sk
    B_(I4,-4,4,-6,6,7.0,7.05,'skin',bev=0);[girder((-4,y,6.7),(4,y,6.7),(0,0,.2),.25,16,.02) for y in(-4.5,-1.5,1.5,4.5)];[tube([(x,-6,6.85),(x,6,6.85)],.03,'alu',5) for x in(-1.6,0,1.6)]
    # the end: canvas on a light frame, with a laced door and a small round window that opens only from inside
    mat('canv',(.74,.66,.50),.9);wallh(Tr(0,YE+.05,0),[(-5,-2),(5,-2),(5,7.1),(-5,7.1)],circ(.20,.68,1.62),(.68,1.62),'canv',th=.02);B_(I4,-5,5,-6,YE+.05,-1.3,-1.25,'canv',bev=0);B_(I4,-5,5,-6.05,-6,-1.3,7.1,'canv',bev=0)
    dx=.68
    put(tube([(dx-.42,YE,0),(dx-.42,YE,2.06),(dx+.42,YE,2.06),(dx+.42,YE,0)],.03,'ash',6),I4);tube([(-1.4,YE,2.12),(1.4,YE,2.12)],.03,'ash',6)
    for k in range(13):z=.12+.145*k;tube([(dx-.36,YE-.03,z),(dx-.48,YE-.05,z+.07),(dx-.36,YE-.03,z+.145)],.007,'rope',4)
    M=Tr(dx,YE-.0,1.62)@Rx(90);L_(M,[(.25,0),(.25,.04),(.20,.05)],'ash',28);M2=Tr(dx+.21,YE-.02,1.62)@Rz(-105)@Tr(.20,0,0)@Rx(90);L_(M2,[(.21,0),(.21,.02),(0,.02)],'ash',24)
    L_(Tr(dx-.03,YE-.05,1.30),[(0,.02),(.045,.01),(.05,-.02),(.03,-.04),(.035,-.07),(.045,-.09),(0,-.09)][::-1],'brass2',16)
    who('france:welcome',dx,YE+.50,.12,(dx-.5,-4))          # who knocks stands behind the window with a lamp
    # the live map on a frame, the bench with silk and needle, rolls of skin
    w=1.30;h_=bigmap(Tr(-.60,YE-.06,1.62),w)
    zb=.86;B_(I4,-.36,.36,-.55,1.55,zb-.035,zb,'ash',bev=.01);[tube([(x*.30,y,zb-.03),(x*.42,y,0)],.02,'ash',6) for x in(-1,1) for y in(-.4,1.4)];[tube([(-.36,y,.3),(.36,y,.3)],.014,'ash',5) for y in(-.4,1.4)]
    r=np.random.default_rng(3);V=[];nn=22
    for i in range(nn):
        for j in range(nn):
            x=-.42+.84*i/(nn-1);y=-.30+1.0*j/(nn-1);e_=max(0,abs(x)-.36);V.append((x,y,zb+.012+.012*sin(x*17+y*9)+.010*sin(y*23)-e_*3.2))
    o=reg(new('cl',V,[(i*nn+j,(i+1)*nn+j,(i+1)*nn+j+1,i*nn+j+1) for i in range(nn-1) for j in range(nn-1)]),'silkp')
    for k,(x,y) in enumerate(((-.15,1.15),(.06,1.2),(-.05,1.33))):put(L_(I4,[(0,-.3),(.055,-.3),(.055,.3),(0,.3)],['silkp','canv','paperw'][k],14),Tr(x,y,zb+.06+(.09 if k==2 else 0))@Ry(90)@Tr(0,0,0))
    L_(Tr(.2,.82,zb),[(0,.05),(.03,.05),(.035,0),(0,0)][::-1],'ash',14);L_(Tr(.22,-.42,zb),[(.05,0),(.05,.03),(.012,.05),(.012,.10),(.05,.12),(.05,.26),(.03,.29),(0,.29)],'dimglow' if 0 else 'brass2',16)
    who('england:lean',-.80,.15,0,(.2,.3));who('russia:lapel',.80,.55,0,(-.3,.2));who('austria:table',.02,2.35,0,(.0,-.6));who('turkey:lapel',.78,-.55,0,(-.4,.6))
    for o in OBJ[k1:]:o.matrix_world=T_@o.matrix_world
    for p,e,c_ in(((.3,-4.6,3.2),12,(1,.86,.66)),((-.3,-.4,3.6),46,(1,.84,.60)),((dx+.25,YE+.12,1.35),3.,(1,.70,.38)),((-.5,2.0,2.9),12,(1,.88,.7))):glow(Vector(p)+Vector((0,0,Z0)),e,c_,.35)
    CAMS['loft']=((.10,-3.1,Z0+1.95),(.02,2.2,Z0+1.62),86,.12)
