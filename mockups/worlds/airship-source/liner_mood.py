# The main hall of the third liner airship (liner3.py) refitted in dark wood, brass and velvet, in three moods; and the view from inside the lowered sidecar. Concept pictures only.
#   ROOM=stars|glass|nouveau|saloon|plain MOOD=day|dusk|night PRE=mood_day HOOK="exec(open('liner_mood.py').read())" VIEW=hall|ride SPP=40 SIZE=1900 python liner3.py view
# The ceilings come from liner_ceilings.py. The structure is untouched: thin veneer and cloth on the same light frame. Runs after the ship, the land and the sky are there.
MOOD=os.environ.get('MOOD','day');ROOM=os.environ.get('ROOM','stars')
def recolor(n,c,r=None,met=None):
    b=MATS[n].node_tree.nodes['Principled BSDF']
    for l in list(b.inputs['Base Color'].links):MATS[n].node_tree.links.remove(l)
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=0
    if r is not None:
        for l in list(b.inputs['Roughness'].links):MATS[n].node_tree.links.remove(l)
        b.inputs['Roughness'].default_value=r
    if met is not None:b.inputs['Metallic'].default_value=met
mat('mahog',(.115,.036,.014),.30);mat('mahog2',(.17,.056,.022),.26);mat('drape',(.022,.105,.070),.85);mat('wine_',(.20,.014,.018),.85);mat('leath',(.075,.020,.012),.40);mat('shadeg',(.012,.075,.045),.25);mat('dimglow',(1,.62,.28),.5,5.);mat('dial',(.80,.72,.55),.5)
metal('brass2',(.72,.46,.17),.24)
LIGHT=bool(os.environ.get('LIGHT'));_hall=VIEWS[0] in('hall','aft','over')   # LIGHT=1: liner_light.py, the same saloon built only of light things
# wood low, wood raised, cloth of the drapes, wall above the windows, its raised panels, metal, thin structure
PAL=dict(stars=((.13,.043,.017),(.20,.068,.026),(.23,.018,.022),(.74,.66,.50),(.84,.77,.62)),glass=((.115,.036,.014),(.17,.056,.022),(.022,.105,.070),(.115,.036,.014),(.17,.056,.022)),
 nouveau=((.21,.098,.042),(.29,.14,.060),(.27,.175,.055),(.21,.098,.042),(.29,.14,.060)),saloon=((.17,.066,.026),(.26,.105,.040),(.030,.060,.17),(.82,.78,.68),(.88,.85,.77)),plain=((.115,.036,.014),(.17,.056,.022),(.022,.105,.070),(.115,.036,.014),(.17,.056,.022)))[ROOM]
mat('upper',PAL[3],.45);mat('upper2',PAL[4],.40);metal('gilt',(.80,.52,.18),.30);metal('mirr',(.80,.82,.80),.06,1.)
if _hall:
    recolor('mahog',PAL[0],.30);recolor('mahog2',PAL[1],.26);recolor('drape',PAL[2],.85);recolor('sail',(.30,.185,.085) if ROOM=='plain' else (.74,.68,.55),.75);recolor('alu',(.55,.34,.13),.35,.8);recolor('ash',PAL[0],.30);MATS['enc'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].links and [MATS['enc'].node_tree.links.remove(l) for l in list(MATS['enc'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].links)];MATS['enc'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.16
k0=len(OBJ);HALLL=[]
def glow(p,e,c=(1,.62,.30),q=.12):l=bpy.data.lights.new('m','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('m',l);C.objects.link(o);o.location=p;o.visible_camera=False;return o
def refit():
    for o in OBJ:  # the three high globes go
        if len(o.data.vertices)<400 and o.data.materials and o.type=='MESH':
            bb=[o.matrix_world@Vector(v) for v in o.bound_box];m=sum(bb,Vector())/8
            if any(abs(m.x-x)<.1 and abs(m.y-y)<.1 for x,y in((-2.0,-.8),(2.0,-.8),(0,2.2))) and m.z>2.9:o.hide_render=True
    inside=lambda i:-9.8<OUT3[i][1]<9.3 if VIEWS[0]!='over' else -27.4<OUT3[i][1]<-16.5
    pt=lambda i,t,inw:at3(i,t)-N3[i].to_3d()*inw
    # velvet at every third post, tied back with brass, under a wooden cornice
    for i in range(n3):
        if not inside(i):continue
        a,b=OUT3[i],OUT3[(i+1)%n3]
        if inside((i+1)%n3):
            q=[pt(i,1.,.30),pt((i+1)%n3,1.,.30)]
            reg(new('corn',[q[0]+Vector((0,0,.10)),q[1]+Vector((0,0,.10)),q[1]-Vector((0,0,.10)),q[0]-Vector((0,0,.10))],[(0,1,2,3)]),'mahog2',smooth=False);tube([q[0]-Vector((0,0,.10)),q[1]-Vector((0,0,.10))],.022,'brass2',5)
            V=[];K=9
            for k in range(K):
                p=q[0].lerp(q[1],k/(K-1))+N3[i].to_3d()*.05;V+=[p-Vector((0,0,.08)),p-Vector((0,0,.24+.13*sin(pi*k/(K-1))))+N3[i].to_3d()*(.03*cos(k*2.2))]
            reg(new('swag',V,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(K-1)]),'drape')
        if i%3==1:
            d=(Vector(OUT3[(i+1)%n3])-Vector(OUT3[i-1])).normalized().to_3d();T=np.linspace(0,.97,15);U=np.linspace(-1,1,25);V=[]
            for t in T:
                w=float(np.interp(t,[0,.30,.55,1],[.36,.17,.33,.44]))
                for u in U:V.append(pt(i,t,.20+.055*sin(u*11))+d*(u*w))
            n=len(U);reg(new('drape',V,[(r*n+c_,r*n+c_+1,(r+1)*n+c_+1,(r+1)*n+c_) for r in range(len(T)-1) for c_ in range(n-1)]),'drape')
            tube([pt(i,.30,.10)-d*.19,pt(i,.30,.29)-d*.10,pt(i,.30,.29)+d*.10,pt(i,.30,.10)+d*.19],.022,'brass2',6)
            if i%6==1:  # a small lamp on the post
                p=pt(i,.66,.42);tube([pt(i,.60,.2),pt(i,.58,.42),p-Vector((0,0,.08))],.016,'brass2',6);L_(Matrix.Translation(p),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',16);HALLL.append(glow(p-N3[i].to_3d()*.16,9))
    # panelling above the windows and over the way to the bridge
    for s in(-1,1):
        X_=hw(0)+LN+.02
        if ROOM=='nouveau':break
        B_(I4,min(s*X_,s*(X_-.04)),max(s*X_,s*(X_-.04)),-9.9,9.4,3.66,5.36,'upper',bev=0)
        for y in np.arange(-9.2,9.4,1.55):B_(I4,min(s*(X_-.04),s*(X_-.09)),max(s*(X_-.04),s*(X_-.09)),y-.62,y+.62,3.90,5.10,'upper2',bev=.02)
        for z in(3.74,5.26):tube([(s*(X_-.07),-9.9,z),(s*(X_-.07),9.4,z)],.035,'gilt' if z<4 else 'upper2',6)
    XW=hw(9.5)+.4;B_(I4,-XW,XW,9.40,9.45,2.96,6.0,'upper',bev=0)
    for x in np.arange(-6.2,6.3,1.55):
        if abs(x)>.7:B_(I4,x-.62,x+.62,9.35,9.40,3.30,min(5.15,5.9-abs(x)*.12),'upper2',bev=.02)
    B_(I4,-XW,XW,9.28,9.45,2.90,3.04,'upper2',bev=.02);tube([(-XW,9.27,2.92),(XW,9.27,2.92)],.02,'gilt',6)
    [B_(I4,min(x*7.72,x*8.13),max(x*7.72,x*8.13),9.12,9.44,2.95,5.5,'upper2',bev=.02) for x in(-1,1)];B_(I4,-hw(9.5)-LN-.05,hw(9.5)+LN+.05,9.38,9.45,3.58,5.6,'upper',bev=0);M=Tr(0,9.34,-90) if LIGHT else Tr(0,9.34 if not os.environ.get('MAP') else 7.86,4.55 if ROOM!='plain' and not os.environ.get('MAP') else 5.68 if os.environ.get('MAP') else 4.25)@Rx(90)@Matrix.Scale(.72 if os.environ.get('MAP') else 1,4);L_(M,[(.74,0),(.74,.05),(.66,.10),(.60,.07)],'brass2',40);L_(M,[(.61,.04),(0,.04)],'dial',40)   # the ship's clock
    for k in range(12):a=pi*k/6;put(tube([(.46*sin(a),.46*cos(a),.05),(.55*sin(a),.55*cos(a),.05)],.013,'smoked',4),M)
    for a,l_,r in((rad(-52),.30,.022),(rad(18),.46,.014)):put(tube([(0,0,.06),(l_*sin(a),l_*cos(a),.06)],r,'smoked',5),M)
    for x in(-2.0,2.0,-5.1,5.1):
        p=Vector((x,9.12,3.55));tube([(x,9.35,3.4),(x,9.15,3.38),p-Vector((0,0,.08))],.016,'brass2',6);L_(Matrix.Translation(p),[(.05,-.08),(.10,-.02),(.115,.06),(.08,.17),(.05,.20)],'dimglow',16);HALLL.append(glow(p-Vector((0,.2,0)),10))
    if ROOM not in('plain','glass'):return plants()
    # a low lamp over the war: three green shades on a brass bar
    zb=2.78;tube([(-1.75,.35,zb),(1.75,.35,zb)],.026,'brass2',8)
    for x in(-1.5,1.5):tube([(x,.35,zb),(x,.35,6.1)],.014,'brass2',5)
    for x in(-1.25,0,1.25):
        tube([(x,.35,zb),(x,.35,2.62)],.018,'brass2',6);L_(Tr(x,.35,2.30),[(.36,0),(.35,.035),(.22,.20),(.09,.28),(.05,.34),(0,.35)],'shadeg',28);L_(Tr(x,.35,2.30),[(.355,.004),(.21,.19),(.08,.26)],'dial',28);L_(Tr(x,.35,2.36),[(0,-.05),(.055,-.03),(.07,.03),(.04,.09)],'dimglow',14)
        l=bpy.data.lights.new('spot','SPOT');l.energy=150;l.color=(1,.70,.38);l.spot_size=rad(118);l.spot_blend=.6;l.shadow_soft_size=.10;o=bpy.data.objects.new('spot',l);C.objects.link(o);o.location=(x,.35,2.33);HALLL.append(o)
    plants()
def plants():
    if LIGHT:return
    if os.environ.get('MAP'):return plants_map()
    # planting in wooden boxes and two leather chairs away from the table
    for s in(-1,1):
        B_(I4,min(s*1.7,s*5.6),max(s*1.7,s*5.6),8.35,9.15,0,.46,'mahog',bev=.02);B_(I4,min(s*1.75,s*5.55),max(s*1.75,s*5.55),8.40,9.10,.44,.47,'soil',bev=0)
        r=np.random.default_rng(5+s)
        for i in range(13):leafy(s*r.uniform(1.95,5.4),r.uniform(8.5,9.0),.45,9,r.uniform(.5,.85),.10,.42,int(700+i+50*s),['leaf','leaf3','leaf2'][i%3])
        for y,h_ in((5.4,2.9),(2.4,2.3)):palm(s*6.75,y,h_,14,1.55,int(40+y*3+s),.4);tub_(s*6.75,y,.36,.5);[leafy(s*6.75,y,.46,8,.6,.09,.25,int(900+y*5+s*3+j),'leaf2') for j in range(2)]
    for x,y,a in((5.0,6.7,205),(3.1,7.1,165)):armch(Tr(x,y,0)@Rz(a),'leath')
    L_(Tr(4.1,6.5,0),[(.18,0),(.03,.04),(.03,.55),(.30,.58),(.30,.61),(0,.61)],'mahog2',22);L_(Tr(4.05,6.5,.61),[(.07,0),(.08,.1),(.03,.17),(.03,.24),(0,.25)],'dimglow' if 0 else 'brass2',14)
def bigmap(M,w,kind='mahog2'):  # the live map, upright: M's origin is the middle of its lower edge, it faces -y
    h_=w*.9131;o=new('bigmap',[tuple(M@Vector(p)) for p in((-w/2,0,0),(w/2,0,0),(w/2,0,h_),(-w/2,0,h_))],[(0,1,2,3)]);u=o.data.uv_layers.new(name='u');[setattr(u.data[i],'uv',c_) for i,c_ in enumerate(((0,0),(1,0),(1,1),(0,1)))]
    if 'livemap' not in MATS:picture('livemap','/tmp/bld/livemap.png',.6,.42)
    o.data.materials.append(MATS['livemap']);OBJ.append(o);b=.09
    B_(M,-w/2-.02,w/2+.02,.012,.06,-.02,h_+.02,'mahog',bev=0)
    for a_ in((-w/2-b,-w/2,-b,h_+b),(w/2,w/2+b,-b,h_+b),(-w/2,w/2,-b,0),(-w/2,w/2,h_,h_+b)):B_(M,a_[0],a_[1],-.035,.06,a_[2],a_[3],kind,bev=.012)
    put(tube([(-w/2,-.03,0),(w/2,-.03,0),(w/2,-.03,h_),(-w/2,-.03,h_),(-w/2,-.03,0)],.012,'gilt',5),M);return h_
def plants_map():  # the saloon with its large upright map: one walks round it on either side to the bridge
    w=3.9;h_=bigmap(Tr(0,7.9,1.60),w)
    for x in(-1.35,1.35):tube([(x,7.93,1.60+h_+.08),(x,7.93,cz(x))],.022,'gilt',6)
    B_(I4,-1.95,1.95,7.55,8.25,0,.50,'mahog',bev=.02);B_(I4,-1.9,1.9,7.6,8.2,.48,.51,'soil',bev=0);r=np.random.default_rng(8)
    for i in range(15):leafy(r.uniform(-1.75,1.75),r.uniform(7.7,8.1),.49,9,r.uniform(.45,.75),.10,.40,int(740+i),['leaf','leaf3','leaf2'][i%3])
    for x in(-1.2,0,1.2):glow((x,7.0,5.0),12,(1,.84,.62),.25)
    h_=bigmap(Tr(0,-4.95,2.42)@Rz(180),3.0);[tube([(x,-4.98,2.42+h_+.08),(x,-4.98,cz(x))],.022,'gilt',6) for x in(-1.2,1.2)];glow((0,-4.0,5.6),12,(1,.84,.62),.25)   # the same map again behind those who stand on the far side
    for s in(-1,1):
        for y,ph in((5.4,2.9),(2.4,2.3)):palm(s*6.75,y,ph,14,1.55,int(40+y*3+s),.4);tub_(s*6.75,y,.36,.5);[leafy(s*6.75,y,.46,8,.6,.09,.25,int(900+y*5+s*3+j),'leaf2') for j in range(2)]
        armch(Tr(s*5.0,7.6,0)@Rz(180+s*28),'leath')
def tone(names,tint,haze,k):  # the shining land and smoke
    for m in bpy.data.materials:
        if m.name.split('.')[0].rstrip('0123') not in names or not m.use_nodes:continue
        for n in m.node_tree.nodes:
            if n.type=='EMISSION':n.inputs[1].default_value=k
            if n.type=='MIX' and n.blend_type=='MULTIPLY':n.inputs[7].default_value=(*tint,1)
            elif n.type=='MIX':
                n.inputs[7].default_value=(*haze,1)
                if not n.inputs[6].links:n.inputs[6].default_value=(*haze,1)
def sky(stops,cloud,k,stars=0):
    ec=cr.color_ramp.elements
    while len(ec)>1:ec.remove(ec[-1])
    ec[0].position=stops[0][0];ec[0].color=(*stops[0][1],1)
    for p,c_ in stops[1:]:e_=ec.new(p);e_.color=(*c_,1)
    mc.inputs[7].default_value=(*cloud,1);N['Background'].inputs[1].default_value=k
    if stars:
        vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=95;L.new(tc.outputs['Generated'],vo.inputs['Vector']);r_1=N.new('ShaderNodeMapRange');r_1.inputs[1].default_value=.02;r_1.inputs[2].default_value=.07;r_1.inputs[3].default_value=stars;r_1.inputs[4].default_value=0;L.new(vo.outputs['Distance'],r_1.inputs[0])
        r_2=N.new('ShaderNodeMapRange');r_2.inputs[1].default_value=.05;r_2.inputs[2].default_value=.3;L.new(sx.outputs[2],r_2.inputs[0]);m1=N.new('ShaderNodeMath');m1.operation='MULTIPLY';L.new(r_1.outputs[0],m1.inputs[0]);L.new(r_2.outputs[0],m1.inputs[1])
        ad=N.new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs[0].default_value=1;L.new(mc.outputs[2],ad.inputs[6]);L.new(m1.outputs[0],ad.inputs[7]);L.new(ad.outputs[2],N['Background'].inputs[0])
def burning(k,g):  # the war after dark: lines of fires, each with a glow on the land round it
    m=bpy.data.materials.new('embers');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.30,.05,1);b.inputs['Emission Strength'].default_value=k;m.cycles.emission_sampling='NONE'
    w_=bpy.data.materials.new('fireglow');w_.use_nodes=True;n=w_.node_tree.nodes;l=w_.node_tree.links;n.clear();ou=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.23,.035,1);tr=n.new('ShaderNodeBsdfTransparent');ad=n.new('ShaderNodeAddShader');uv=n.new('ShaderNodeUVMap');uv.uv_map='u'
    vm=n.new('ShaderNodeVectorMath');vm.operation='DISTANCE';vm.inputs[1].default_value=(.5,.5,0);l.new(uv.outputs[0],vm.inputs[0]);mr_=n.new('ShaderNodeMapRange');mr_.inputs[1].default_value=0;mr_.inputs[2].default_value=.5;mr_.inputs[3].default_value=1;mr_.inputs[4].default_value=0;l.new(vm.outputs['Value'],mr_.inputs[0]);pw=n.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.6;l.new(mr_.outputs[0],pw.inputs[0]);mu_=n.new('ShaderNodeMath');mu_.operation='MULTIPLY';mu_.inputs[1].default_value=g;l.new(pw.outputs[0],mu_.inputs[0]);l.new(mu_.outputs[0],em.inputs[1]);l.new(em.outputs[0],ad.inputs[0]);l.new(tr.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],ou.inputs[0]);w_.cycles.emission_sampling='NONE'
    r=np.random.default_rng(11);V=[];F=[]
    more=[] if MOOD=='day' else [(x,46.6+.9*sin(x*1.3)+(x-3)*.05) for x in np.arange(3,20,1.1)]+[(x,48.9+.6*sin(x*1.7)) for x in np.arange(2,22,2.1)]+[(-1,44.5),(0.5,45.4),(1.6,46.1),(19.5,44.4),(21,45.0),(22.3,45.8)]   # two more fronts toward the horizon, where the windows show them
    for i,(lo,la) in enumerate(json.load(open('/tmp/bld/liner_col.json'))+more):
        a=r.uniform(0,pi)
        for j in range(16):
            u=(j-7.5)*.045+r.normal(0,.02);lo_,la_=rad(lo+u*cos(a)+r.normal(0,.05)),rad(la+u*sin(a)*.75+r.normal(0,.035));q=h*r.uniform(.0016,.0045)*(1 if MOOD=='day' else 2.0);p=geo(lo_,la_,1.5);b_=len(V);V+=[p+Vector(d)*q for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1.6),(0,0,-1))];F+=[tuple(b_+t for t in f) for f in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
        for j in range(2):
            d=r.uniform(.12,.26);lo_,la_=lo+r.normal(0,.09),la+r.normal(0,.07);sheet('fg',[geo(rad(lo_+x*d*1.35),rad(la_+y*d),2+j) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],w_)
    o=new('embers',V,F);o.data.materials.append(m);o.visible_shadow=False
def picture(n,img,rough=.8,shine=0.,scale=1.):
    m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree.nodes;b=q['Principled BSDF'];t=q.new('ShaderNodeTexImage');t.image=bpy.data.images.load(img);u=q.new('ShaderNodeUVMap');u.uv_map='u';l=m.node_tree.links
    if scale!=1:mp_=q.new('ShaderNodeMapping');mp_.inputs['Scale'].default_value=(scale,)*3;l.new(u.outputs[0],mp_.inputs[0]);l.new(mp_.outputs[0],t.inputs[0])
    else:l.new(u.outputs[0],t.inputs[0])
    l.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
    if shine:l.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=shine
    MATS[n]=m;return m
CX=8.12;CY0,CY1=-10.,9.42;cz=lambda x:5.36+.98*(1-(x/CX)**2)   # the ceiling: a low vault, as the canvas was
def vault_(x0,x1,y0,y1,m,dz=0,uv=None,nx=24,ny=4,z=None):
    zf=z or cz;V=[];U=[]
    for j in range(ny+1):
        for i in range(nx+1):x,y=x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny;V.append((x,y,zf(x)+dz));U.append(uv(x,y) if uv else (i/nx,j/ny))
    o=new('ceil3',V,[(j*(nx+1)+i,(j+1)*(nx+1)+i,(j+1)*(nx+1)+i+1,j*(nx+1)+i+1) for j in range(ny) for i in range(nx)]);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([U[l.vertex_index] for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS[m]);[setattr(p,'use_smooth',True) for p in o.data.polygons];OBJ.append(o);return o
def rib(y,m='gilt',w=.10,d=.10,x0=-CX,x1=CX,dz=0):  # a flat moulding across the vault
    X_=np.linspace(x0,x1,30);V=[];[V.extend(((x,y-w,cz(x)-.004+dz),(x,y-w*.7,cz(x)-d+dz),(x,y+w*.7,cz(x)-d+dz),(x,y+w,cz(x)-.004+dz))) for x in X_];reg(new('rib',V,[(4*i+k,4*i+k+1,4*i+k+5,4*i+k+4) for i in range(29) for k in range(3)]),m,smooth=False)
def lrib(x,m='gilt',r=.05,y0=CY0,y1=CY1,dz=-.03):tube([(x,y0,cz(x)+dz),(x,y1,cz(x)+dz)],r,m,6)
def chandelier(x,y,z,n=8,r=.62):
    tube([(x,y,z+.5),(x,y,cz(x))],.022,'gilt',6);L_(Tr(x,y,z-.12),[(0,-.12),(.06,-.08),(.03,0),(.11,.10),(.16,.20),(.05,.32),(.03,.60),(0,.62)],'gilt',18);tube([(x+r*.98*cos(t),y+r*.98*sin(t),z+.05) for t in np.linspace(0,2*pi,41)],.02,'gilt',6)
    for i in range(n):
        a=2*pi*i/n;c_,s_=cos(a),sin(a);tube([(x+c_*q,y+s_*q,z+h_) for q,h_ in((.08,.06),(.25,-.08),(.46,-.09),(r,.04),(r,.10))],.016,'gilt',6);L_(Tr(x+c_*r,y+s_*r,z+.10),[(.05,0),(.065,.02),(.03,.03)],'gilt',12);L_(Tr(x+c_*r,y+s_*r,z+.13),[(.025,0),(.075,.05),(.085,.11),(.05,.18),(0,.20)],'dimglow',14)
        tube([(x+c_*q,y+s_*q,z+h_) for q,h_ in((r*.9,.05),(r*.45,.24),(.04,.48))],.008,'gilt',4)
    HALLL.append(glow((x,y,z-.25),38,(1,.72,.42),.45))
def oldceiling():
    for o in OBJ:
        if o.type!='MESH' or not len(o.data.vertices):continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];m=sum(bb,Vector())/8
        if -10.3<m.y<9.7 and min(v.z for v in bb)>4.85 and max(v.z for v in bb)<6.9 and abs(m.x)<8.4 and o.data.materials and o.data.materials[0].name.split('.')[0] in('sail','alu'):o.hide_render=True
def cove(e=16,c=(1,.80,.56)):  # lamps hidden on the cornice, washing the ceiling
    for s in(-1,1):
        for y in np.arange(-8.5,9,2.9):HALLL.append(glow((s*7.35,y,4.95),e*.8,c,.45))
def room():
    if ROOM=='plain':return
    oldceiling();X9=np.linspace(-CX,CX,30);V=[];[V.extend(((x,9.39,5.2),(x,9.39,cz(x)+.02))) for x in X9];reg(new('lunette',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(29)]),'upper',smooth=False)
    if ROOM!='glass':  # soft light down on the war table
        l=bpy.data.lights.new('sky','AREA');l.shape='DISK';l.size=1.6;l.energy=120;l.color=(1,.80,.56);o=bpy.data.objects.new('sky',l);C.objects.link(o);o.location=(0,.35,4.3);o.visible_camera=False;l.spread=rad(95);HALLL.append(o)
    if ROOM=='stars':
        picture('stars_','/tmp/bld/ceil_stars.png',.7,.35 if MOOD=='day' else .12);vault_(-CX,CX,CY0,CY1,'stars_',0,lambda x,y:((x+CX)/(2*CX),(y-CY0)/(CY1-CY0)),40,8)
        for s in(-1,1):
            tube([(s*8.0,CY0,5.30),(s*8.0,CY1,5.30)],.11,'gilt',8);tube([(s*7.86,CY0,5.20),(s*7.86,CY1,5.20)],.045,'gilt',6)
            for y in np.arange(-9.95,9.5,1.55):B_(I4,min(s*7.98,s*8.12),max(s*7.98,s*8.12),y-.13,y+.13,3.72,5.24,'upper2',bev=.02);[tube([(s*7.965,y+d,3.95),(s*7.965,y+d,5.0)],.012,'gilt',4) for d in(-.06,0,.06)];L_(Tr(s*7.97,y,5.05)@Ry(-90*s),[(.13,0),(.12,.05),(.05,.08),(0,.09)],'gilt',14)
        tube([(x,9.32,cz(x)-.12) for x in np.linspace(-CX,CX,30)],.11,'gilt',8);cove(20);[chandelier(x,y,4.35,8,.55) for x,y in((-4.4,4.6),(4.4,4.6))]
    if ROOM=='glass':
        picture('glass_','/tmp/bld/ceil_glass.png',.25,1.25);X_=2.75
        vault_(-CX,-X_,CY0,CY1,'upper2');vault_(X_,CX,CY0,CY1,'upper2');[vault_(-X_,X_,a,b,'upper2') for a,b in((CY0,-6.6),(8.2,CY1))]
        zg=lambda x:cz(x)+.42;vault_(-X_,X_,-6.6,8.2,'glass_',0,lambda x,y:((x+X_)/(2*X_),(y+6.6)/14.8),30,6,zg)
        for s in(-1,1):
            B_(I4,min(s*X_,s*(X_+.10)),max(s*X_,s*(X_+.10)),-6.7,8.3,cz(X_)-.14,zg(X_)+.05,'mahog2',bev=.02);tube([(s*(X_+.12),-6.7,cz(X_)-.10),(s*(X_+.12),8.3,cz(X_)-.10)],.05,'gilt',7);lrib(s*5.4,'gilt',.03)
        for y in(-6.65,8.25):V=[];X9=np.linspace(-X_,X_,20);[V.extend(((x,y,cz(x)-.12),(x,y,zg(x)+.05))) for x in X9];reg(new('kerb',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(19)]),'mahog2',smooth=False);tube([(x,y,cz(x)-.10) for x in X9],.05,'gilt',7)
        for y in np.linspace(-6.6,8.2,7)[1:-1]:tube([(x,y,zg(x)-.03) for x in np.linspace(-X_,X_,16)],.035,'brass2',6)
        for y in np.arange(-9.2,9.4,2.33):
            for s in(-1,1):rib(y,'mahog2',.13,.16,*( (X_+.1,CX) if s>0 else (-CX,-X_-.1)))
        l=bpy.data.lights.new('sky','AREA');l.shape='RECTANGLE';l.size=5;l.size_y=14;l.energy=170;l.color=(1,.86,.62);o=bpy.data.objects.new('sky',l);C.objects.link(o);o.location=(0,.8,6.1);o.visible_camera=False;HALLL.append(o);cove(5)
    if ROOM=='nouveau':
        picture('silk_','/tmp/bld/ceil_silk.png',.55);vault_(-CX,CX,CY0,CY1,'silk_',0,lambda x,y:(x/2.6,y/2.6),40,4)
        for s in(-1,1):
            X_=s*8.0
            V=[];Y_=(-9.9,9.4);o=new('silkw',[(s*8.015,a,z) for a in Y_ for z in(3.78,5.30)],[(0,1,3,2)]);u=o.data.uv_layers.new(name='u');UU=[(a/2.6,z/2.6) for a in Y_ for z in(3.78,5.30)];u.data.foreach_set('uv',np.array([UU[l.vertex_index] for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS['silk_']);OBJ.append(o)
            for y in np.arange(-8.55,9.4,3.1):   # a stem grows from the window post, forks at the cornice and runs out over the vault
                tube([(X_-s*.12,y,3.62),(X_-s*.14,y,4.5),(X_-s*.22,y,5.15)],lambda t:.13-.03*t,'mahog2',9)
                for g in(-1,0,1):
                    P9=spl([(7.80,0),(7.2,.10*g),(6.1,.55*g),(4.6,1.18*g),(3.3,1.50*g),(2.35,1.52*g)] if g else [(7.80,0),(6.0,0),(4.4,0)],6)
                    pts=[(s*a,y+b_,cz(a)-.05) for a,b_ in P9];tube(pts,lambda t:.085-.05*t,'mahog2',8);tube([(p[0],p[1],p[2]-.075+.04*i/len(pts)) for i,p in enumerate(pts)],.014,'gilt',5)
                    e_=pts[-1];L_(Tr(e_[0],e_[1],e_[2]),[(.10,0),(.11,-.03),(.05,-.07),(0,-.08)] if g else [(.07,0),(.075,-.02),(0,-.06)],'gilt',14)
                p=Vector((s*7.05,y,4.62));tube([(X_-s*.14,y,4.4),(X_-s*.45,y,4.95),(p.x-s*.02,y,5.05),(p.x,y,p.z+.12)],.022,'gilt',6)   # a lily lamp bending from the stem
                L_(Matrix.Translation(p),[(.02,.14),(.05,.06),(.09,-.02),(.17,-.12),(.19,-.13)],'dimglow',16);HALLL.append(glow(p-Vector((0,0,.25)),14))
        for s in(-1,1):tube([(s*2.35,CY0,cz(2.35)-.05),(s*2.35,CY1,cz(2.35)-.05)],.055,'mahog2',8);tube([(s*2.25,CY0,cz(2.35)-.06),(s*2.25,CY1,cz(2.35)-.06)],.016,'gilt',5)
        cove(11,(1,.84,.62))
    if ROOM=='saloon':
        picture('oval_','/tmp/bld/ceil_oval.png',.75);vault_(-CX,CX,CY0,CY1,'upper2',0,None,40,4)
        a_,b_,yc=3.9,6.6,.6;n=64;V=[(0,yc,cz(0)-.03)]+[(a_*k/8*cos(2*pi*i/n),yc+b_*k/8*sin(2*pi*i/n),cz(a_*k/8*cos(2*pi*i/n))-.03) for k in range(1,9) for i in range(n)];o=new('oval',V,[(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+(k-1)*n+i,1+(k-1)*n+(i+1)%n,1+k*n+(i+1)%n,1+k*n+i) for k in range(1,8) for i in range(n)]);u=o.data.uv_layers.new(name='u');u.data.foreach_set('uv',np.array([(.5+V[l.vertex_index][0]/a_/2.05,.5+(V[l.vertex_index][1]-yc)/b_/2.05) for l in o.data.loops],np.float32).ravel());o.data.materials.append(MATS['oval_']);OBJ.append(o)
        for q,r_ in((1,.12),(1.07,.04),(.96,.03)):tube([(a_*q*cos(t),yc+b_*q*sin(t),cz(a_*q*cos(t))-.06) for t in np.linspace(0,2*pi,73)],r_,'gilt',8)
        for y in np.arange(-8.55,9.4,3.1):
            for s in(-1,1):rib(y,'upper',.12,.14,*((5.72,CX) if s>0 else (-CX,-5.72)));tube([(s*x,y,cz(x)-.15) for x in np.linspace(5.72,CX,8)],.02,'gilt',5)
        zf,xi=3.72,5.75   # the gallery round the hall: a light floor on slim columns
        for s in(-1,1):
            B_(I4,min(s*xi,s*8.05),max(s*xi,s*8.05),-6.2,9.4,zf-.12,zf,'mahog',bev=0);B_(I4,min(s*(xi-.06),s*xi),max(s*(xi-.06),s*xi),-6.2,9.4,zf-.34,zf+.04,'upper2',bev=.01);[tube([(s*(xi-.07),-6.2,z),(s*(xi-.07),9.4,z)],.018,'gilt',5) for z in(zf-.30,zf)]
            tube([(s*xi,-6.2,zf+.98),(s*xi,9.4,zf+.98)],.04,'mahog2',8)
            for y in np.arange(-6.1,9.4,.155):tube([(s*xi,y,zf+.04),(s*xi,y+.035,zf+.35),(s*xi,y-.035,zf+.66),(s*xi,y,zf+.95)],.010,'gilt',4)
            for y in(-5.45,-2.35,.75,3.85,6.95):
                if LIGHT:
                    girder((s*xi,y,.0),(s*xi,y,zf-.12),(s*.17,0,0),.20,9,.017);girder((s*xi,y,zf),(s*xi,y,cz(xi)-.05),(s*.13,0,0),.15,6,.014)
                    for zc_,q_ in((zf-.12,1.),(cz(xi)-.05,.8)):L_(Tr(s*xi+s*.05,y,zc_-.30),[(.10*q_,0),(.12*q_,.03),(.10*q_,.06),(.15*q_,.18),(.23*q_,.27),(.23*q_,.30)],'gilt',18)
                    L_(Tr(s*xi+s*.05,y,0),[(.17,0),(.17,.05),(.14,.09),(0,.09)],'gilt',18);continue
                for z0,z1,r_ in((0,zf-.12,.085),(zf,cz(xi)-.05,.065)):L_(Tr(s*xi,y,z0),[(r_*2.1,0),(r_*2.1,.07),(r_*1.5,.14),(r_,.22),(r_*.86,(z1-z0)*.6),(r_*.8,z1-z0-.42)],'upper2',18);L_(Tr(s*xi,y,z1-.42),[(r_*.85,0),(r_*1.25,.03),(r_*1.0,.08),(r_*1.5,.24),(r_*2.4,.36),(r_*2.4,.42)],'gilt',18)
            for y in(-3.9,-.8,2.3,5.4,8.4):  # pictures of the sea on the upper wall, a globe before each
                B_(I4,min(s*7.93,s*7.98),max(s*7.93,s*7.98),y-.55,y+.55,4.05,5.0,'gilt',bev=.02);B_(I4,min(s*7.90,s*7.93),max(s*7.90,s*7.93),y-.47,y+.47,4.12,4.93,'mirr',bev=0)
        if LIGHT:pass
        elif os.environ.get('MAP'):[chandelier(x,y,4.75,8,.62) for x in(-3.6,3.6) for y in(-1.6,3.6)]   # the place over the table stays free for the game clock
        else:chandelier(0,-2.6,4.75,12,.95);chandelier(0,3.9,4.55,12,.95)
        cove(12,(1,.86,.66))
LAND=('land','beyond');SMO=('smoke',)
if _hall:refit();room()
LK=1.
if MOOD=='day':  # late afternoon sun, gold and long shadows
    su.color=(1,.88,.70);su.energy=5.5;so.rotation_euler=Vector((-.80,.30,.36)).to_track_quat('Z','Y').to_euler();LK=.9
    burning(4,.30);EXP=.50
if MOOD=='dusk':  # the sun is just gone
    su.color=(1,.40,.16);su.energy=.55;so.rotation_euler=Vector((-.90,.42,.10)).to_track_quat('Z','Y').to_euler()
    tone(LAND,(.20,.17,.25),(.42,.17,.11),.75);tone(SMO,(.42,.22,.18),(.42,.17,.11),.7);sky([(0,(.95,.30,.07)),(.07,(.62,.17,.10)),(.17,(.20,.085,.16)),(.5,(.014,.020,.075))],(.50,.16,.12),.62,.25);burning(16,2.6);EXP=.45
if MOOD=='night':
    su.color=(.55,.70,1);su.energy=.22;so.rotation_euler=Vector((-.62,.50,.48)).to_track_quat('Z','Y').to_euler()
    tone(LAND,(.040,.062,.115),(.012,.020,.042),.75);tone(SMO,(.10,.07,.075),(.012,.020,.042),.6);sky([(0,(.018,.032,.066)),(.12,(.007,.013,.032)),(.5,(.002,.004,.012))],(.035,.05,.085),.8,1.6);burning(20,2.0);EXP=.75
for m in bpy.data.materials:m.cycles.emission_sampling='NONE' if m.name!='dimglow' else 'AUTO'
for o in HALLL:o.data.energy*=LK
CAMS['hall']=((-1.75,-5.4,1.95),(.35,4,2.72),97,EXP) if not os.environ.get('MAP') else ((-1.6,-4.55,1.98),(.30,4,2.72),99,EXP);CAMS['aft']=((2.9,5.3,1.9),(-1.4,-4,1.95),92,EXP)
if _hall:
    for o in bpy.data.objects:  # the old, higher lights of this room
        if o.type=='LIGHT' and o.name.startswith('l') and -9<o.location.y<9:o.data.energy*=.25

if 'ride' in VIEWS or CAR:  # over the shoulder of nobody: you sit in the rear seat of the sidecar, the ship above, a sea of cloud below
    recolor('ash',(.13,.043,.017),.35)
    b=0
    v=bpy.data.materials.new('mist');v.use_nodes=True;n=v.node_tree.nodes;l=v.node_tree.links;n.clear();ou=n.new('ShaderNodeOutputMaterial');pv=n.new('ShaderNodeVolumePrincipled');l.new(pv.outputs[0],ou.inputs['Volume']);pv.inputs['Color'].default_value=(.97,.97,.98,1);pv.inputs['Anisotropy'].default_value=.35
    ge=n.new('ShaderNodeNewGeometry');t1=n.new('ShaderNodeTexNoise');t1.inputs['Scale'].default_value=.0075;t1.inputs['Detail'].default_value=6;t1.inputs['Roughness'].default_value=.58;l.new(ge.outputs['Position'],t1.inputs['Vector'])
    xz=n.new('ShaderNodeSeparateXYZ');l.new(ge.outputs['Position'],xz.inputs[0]);TOPZ,BOT=-34.,-104.
    hh=n.new('ShaderNodeMapRange');hh.inputs[1].default_value=BOT;hh.inputs[2].default_value=TOPZ;hh.inputs[3].default_value=.40;hh.inputs[4].default_value=.74;l.new(xz.outputs[2],hh.inputs[0])
    sb=n.new('ShaderNodeMath');sb.operation='SUBTRACT';l.new(t1.outputs[0],sb.inputs[0]);l.new(hh.outputs[0],sb.inputs[1]);ml=n.new('ShaderNodeMath');ml.operation='MULTIPLY';ml.use_clamp=True;ml.inputs[1].default_value=6.;l.new(sb.outputs[0],ml.inputs[0]);m2=n.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=.16;l.new(ml.outputs[0],m2.inputs[0]);l.new(m2.outputs[0],pv.inputs['Density'])
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,350 if not CAR else 120,(TOPZ+BOT)/2));q=bpy.context.object;q.scale=(1700,1500 if not CAR else 1900,TOPZ-BOT);q.data.materials.append(v);q.visible_shadow=False
    S.cycles.volume_step_rate=2.;S.cycles.volume_max_steps=160;S.cycles.volume_bounces=2
    for y in(-1.2,1.2):pass
    for i in range(6):glow((0,14-9*i,2.6),60,(1,.74,.45),.3)
    CAMS['ride']=((.22,CY-1.34,CC.z+1.02),(-.45,CY+3.2,CC.z+1.82),103,{'day':.0,'dusk':.7,'night':.9}[MOOD])

if LIGHT:exec(compile(open(os.path.join(os.path.dirname(os.path.abspath('liner3.py')),'liner_light.py')).read(),'light','exec'))
if VIEWS[0] in('stair','write','lobby','pass','engine','cabin','pantry','secret'):exec(compile(open(os.path.join(os.path.dirname(os.path.abspath('liner3.py')),'liner_rooms.py')).read(),'rooms','exec'))
if CAR:exec(compile(open(os.path.join(os.path.dirname(os.path.abspath('liner3.py')),'liner_sidecar.py')).read(),'sidecar','exec'))
