# "A villa space station, a little bit evil": four quick takes, one test picture each. Nothing here is a finished model.
# TAKE=orbit|garden|water|loggia [SPP=24] [SIZE=1280] python takes.py view   (setup: see README; orbit also needs /tmp/v/h.glb, the villa's model)
import os
TK=os.environ.get('TAKE','orbit');os.environ['SCENE']='lounge' if TK in('garden','loggia') else 'night';os.environ.setdefault('SPP','24');os.environ.setdefault('SIZE','1280')
_t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hotel.py')).read();exec(compile(_t[:_t.index('# ======================================================== the lounge')],'hotel.py','exec'))
EL,DD_,XC,XP,SUNV,SUNE,SUNC=-20,1.70,None,.5,(-.70,.42,.42),None,None;nz_=np.random.default_rng(7)
for n in('basalt','trav','smoked','ebony'):mat(n,(.5,.5,.5))
textured('basalt','#4a4744','t_stone.jpg',1.8,.32);textured('trav','#d8c8ae','t_stone.jpg',1.7,.5);textured('smoked','#5b3d2a','t_oak.jpg',1.5,.4);textured('ebony','#33231b','t_oak.jpg',1.3,.35)
mat('blackw',(.004,.006,.008),.03);mat('cyp',(.022,.052,.022),.9);mat('lawn',(.10,.21,.045),.95);mat('ox',(.20,.018,.016),.85);mat('fl',(1,.40,.09),.5,16);mat('pale',(.80,.76,.69),.7);mat('strip',(1,.72,.42),.5,7);mat('pooll',(.05,.38,.42),.1,.5);mat('bronze',(.30,.17,.07),.3);MATS['bronze'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.9
def with_(sw,f):  # build something in other materials
    old={k:MATS[k] for k in sw};MATS.update({k:MATS[v] for k,v in sw.items()});f();MATS.update(old)
def cypress(x,y,z=0,h=4.5,r=.55,s=0,n=14):
    q=np.random.default_rng(int(abs(x*31+y*17)*10)+s);V=[];F=[];K=16
    for j in range(K+1):
        t=j/K;w=r*sin(pi*min(1,t**.62))**.75*(1-.25*t)
        for i in range(n):a=2*pi*i/n+j*.35;k=w*q.uniform(.78,1.15);V.append((x+k*cos(a),y+k*sin(a),z+.15+t*h+q.uniform(-.06,.06)))
    for j in range(K):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    reg(new('cyp',V,F),'cyp',smooth=False)
def seats(m,top,r=2.75,rot=0,h=.44):
    for i in range(7):x,y=P(r,rad(rot+i*360/7));M=At(x,y,0,-(rot+i*360/7));B_(M,-.25,.25,-.21,.21,0,h-.09,m,bev=.02);B_(M,-.26,.26,-.22,.22,h-.09,h,top,bev=.035,seg=3)
def orbit():  # 1: the villa he already likes, moved into orbit: same rooms, darker wood and stone, at night
    global EYE,AT,FV,XP,EL
    for k,(c,r) in dict(plaster=((.23,.20,.17),.8),fabric=((.17,.016,.014),.9),coral=((.40,.05,.03),.9),linen=((.36,.31,.25),.9),blossom=((.36,.03,.035),.8),aqua=((.012,.05,.06),.05),pool=((.012,.05,.06),.05)).items():mat(k,c,r)
    MATS['oak']=MATS['smoked'];MATS['walnut']=MATS['ebony'];textured('stone','#7d756a','t_stone.jpg',1.5,.38);mat('flame',(1,.42,.10),.5,14)
    bpy.ops.import_scene.gltf(filepath='/tmp/v/h.glb');im={o.name:o for o in bpy.data.objects if o.type=='MESH' and o.name in('house','roof','water','grounds','ribs','gate','shell','inside')}
    for n,o in im.items():
        for i,m in enumerate(o.data.materials):
            if m and m.name.split('.')[0]=='wallmap':continue
            if m:o.data.materials[i]=MATS.get(m.name.split('.')[0],MATS['stone'])
        if n=='grounds':  # leave the mountain behind
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<-2.2 or f.calc_center_median().y>24],context='FACES');bm.to_mesh(o.data);bm.free()
        OBJ.append(o)
    with_(dict(),lambda:board([(-BW/2,-BD/2,.879),(BW/2,-BD/2,.879),(BW/2,BD/2,.879),(-BW/2,BD/2,.879)]));ps_(.88)
    EYE,AT,FV=(2.6,-5.6,2.0),(-.3,3.4,1.85),90;XP=1.15;EL=-15;light((0,0,4.6),430,(1,.78,.55),.7);light((0,6.05,.35),110,(1,.45,.16),.3);light((-7,1,3.0),150,(1,.76,.52),.7);light((6.5,0,3.0),150,(1,.76,.52),.7)
    for x,y,m in((-2.5,.4,'p5'),(-.2,2.5,'p3'),(4.7,5.6,'p4')):person(x,y,0,m)
def ps_(z):  # only the pieces of the war table
    k=len(OBJ);table()
    for o in OBJ[k:k+4]:bpy.data.objects.remove(o)
    del OBJ[k:k+4]
    for o in list(bpy.data.objects):
        if o.name.startswith('board') and abs((o.matrix_world@o.data.vertices[0].co).z-.873)<1e-3:bpy.data.objects.remove(o)
    for o in OBJ[k:]:o.location.z+=z-.874
def garden():  # 2: Elysium: gardens and white villas on the inside of a great wheel, in full sun, over a burning Europe
    global EYE,AT,FV,EL,XP,SUNV,SUNE
    R0,Y0,Y1=62.,-40.,78.;na,ny=220,90;V=[];F=[];col=[];g=lambda u,v:sum(sin(u*f+p)*cos(v*f*1.3+p*2)/f for f,p in((.09,1),(.21,4),(.47,2)))
    on=lambda s,y,h=0:Vector(((R0-h)*sin(s/R0),y,R0-(R0-h)*cos(s/R0)))
    for j in range(ny+1):
        for i in range(na):
            s=(i/na-.5)*2*pi*R0;y=Y0+(Y1-Y0)*j/ny;V.append(on(s,y,-(s*s/(2*R0)+.35)*min(1,max(0,(17-abs(s))/3))*min(1,max(0,(13-y)/3))));riv=abs(y-34-9*sin(s*.045)-4*sin(s*.11));pth=min(abs((s*.8+y*.5)%31-15.5),abs((s*.5-y*.9)%37-18.5));n_=g(s,y)*.1
            c=np.array([.085,.185,.040])*(1+1.6*n_)+np.array([.05,.03,0])*max(0,n_)
            if pth<.8:c=np.array([.58,.52,.41])
            if riv<3.2:c=np.array([.045,.20,.27])
            elif riv<4.1:c=np.array([.60,.55,.45])
            if j>=ny-1:c=np.array([.74,.71,.65])
            col.append((*np.clip(c,0,1),1))
    for j in range(ny):
        for i in range(na):F.append((j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i))
    o=new('land',V,F);bm=bmesh.new();bm.from_mesh(o.data);bm.to_mesh(o.data);bm.free();o.visible_shadow=False;o.data.flip_normals();at=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.array(col,np.float32).ravel());reg(o,'men')
    F_=lambda s,y,a=0:Matrix.Translation(on(s,y))@Ry(-math.degrees(s/R0))@Rz(a)
    for s0 in(0,):
        V=[];n=na
        for r_,y in((R0+1.5,Y1-.4),(R0-1.6,Y1-.4),(R0-1.6,Y1+2.2),(R0+1.5,Y1+2.2)):V+=[Vector((r_*sin(2*pi*i/n),y,R0-r_*cos(2*pi*i/n))) for i in range(n)]
        reg(new('rim',V,[(k*n+i,k*n+(i+1)%n,((k+1)%4)*n+(i+1)%n,((k+1)%4)*n+i) for k in range(4) for i in range(n)]),'pale')
    q=nz_
    for i in range(520):
        s=q.uniform(-pi,pi)*R0;y=q.uniform(-8,74)
        if abs(s)<13 and y<24 or abs(y-34-9*sin(s*.045)-4*sin(s*.11))<5.2:continue
        M=F_(s,y);h=q.uniform(3.2,6.5)
        if i%3==0:o=lathe([(.0,0),(.62,.5),(.72,1.5),(.5,h*.7),(0,h)],'cyp',n=7)
        else:o=lathe([(.0,.8),(1.5,1.4),(2.0,2.4),(1.6,3.5),(0,4.2)],'leaf3' if i%2 else 'leaf',n=8)
        o.matrix_world=M
    for i,(s,y,a) in enumerate(((-34,18,20),(-47,52,-15),(30,60,10),(39,16,-25),(-72,30,30),(66,48,5),(88,18,0),(-98,56,0),(-20,62,-30),(52,68,15),(-60,66,0),(110,50,20),(-125,30,10),(140,44,0),(78,72,0))):  # neighbours: low white villas
        M=F_(s,y,a);B_(M,-5,5,-3,3,0,3.1,'white',bev=0);B_(M,-6,6,-4,4,3.1,3.45,'pale',bev=0);B_(M,-2,6.6,-1.5,3.4,3.45,6.1,'white',bev=0);B_(M,-2.6,7.2,-2.1,4,6.1,6.4,'pale',bev=0);B_(M,-4.4,4.4,-3.06,-2.98,.35,2.6,'ink',bev=0);B_(M,-5,3,-9.5,-5.5,.02,.14,'pooll',bev=0)
    # our own terrace, open to the sky
    slab(sq(10.5,8.6,5,72),-.4,.0,'trav',.06,2);slab(sq(3.4,3.2,2,64),.0,.012,'pale',0);with_(dict(shell='pale'),table);seats('pale','ox')
    for x in(-9.3,9.3):[cypress(x,y,0,5.4,.62) for y in(1,4,7)]
    put(slab(sq(4.6,1.5,6,48),.0,.10,'pale',.03,2,hole=sq(4.25,1.15,6,48)),Tr(0,6.2,0));put(slab(sq(4.27,1.17,6,48),.0,.06,'pooll',0),Tr(0,6.2,0))
    for x,y,m in((-2.6,.7,'p2'),(2.55,-.5,'p6'),(6.2,4.4,'p4')):person(x,y,0,m)
    EYE,AT,FV=(-1.9,-6.6,2.25),(.25,4,3.2),94;EL=3;XP=-.1;SUNV=(-.35,-.45,.62);SUNE=4.6
def water():  # 3: a low dark house, a sheet of black water, and the war burning in it upside down
    global EYE,AT,FV,XP,EL
    for k in('ebony','smoked'):MATS[k].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    B_(I4,-15,15,-11,4.2,-.5,0,'basalt',bev=.0);B_(I4,-15,15,4.2,4.5,-.5,.03,'bronze',bev=0);o=reg(new('w',[(-30,4.5,-.03),(30,4.5,-.03),(30,27,-.03),(-30,27,-.03)],[(0,1,2,3)]),'blackw',smooth=False)
    B_(I4,-12.5,12.5,-11,5.6,3.35,3.72,'basalt',bev=.02);B_(I4,-12.45,12.45,-10.9,5.5,3.30,3.352,'ebony',bev=0)
    for x in np.arange(-12,12.1,1.2):B_(I4,x-.035,x+.035,-10.9,5.5,3.22,3.31,'smoked',bev=0)
    for x0,x1,y0,y1 in((-9.0,-8.5,-10.5,1.5),(8.5,9.0,-10.5,1.5)):B_(I4,x0,x1,y0,y1,0,3.35,'basalt',bev=.01)
    for x in(-5.2,5.2):tube([(x,4.0,0),(x,4.0,3.35)],.07,'bronze',12)
    B_(I4,-8.45,-8.40,-8,1.2,.10,.13,'strip',bev=0);B_(I4,8.40,8.45,-8,1.2,.10,.13,'strip',bev=0)
    with_(dict(shell='ebony'),table);seats('basalt','ox');B_(I4,-1.9,1.9,-.04,.04,2.60,2.68,'bronze',bev=.01);B_(I4,-1.85,1.85,-.03,.03,2.592,2.60,'strip',bev=0)
    for x in(-1.6,1.6):tube([(x,0,2.68),(x,0,3.3)],.008,'bronze',5)
    for s in(-1,1):  # fire along the water, benches, cypresses standing in the pool
        B_(I4,min(s*6.0,s*8.3),max(s*6.0,s*8.3),3.1,3.5,0,.34,'basalt',bev=.02)
        for i in range(16):x=s*(6.2+i*.13);lathe(spl([(.0,.0),(.06,.05),(.04,.16),(.0,.26+.12*nz_.random())],3),'fl',(x,3.3,.30),n=7)
        light((s*7.1,3.2,.75),26,(1,.42,.14),.3)
        for i in range(3):B_(I4,s*11.5-.7,s*11.5+.7,8.3+5*i,9.7+5*i,-.4,.12,'basalt',bev=.02);cypress(s*11.5,9+5*i,0,6.2,.7)
        B_(I4,min(s*6.6,s*8.4),max(s*6.6,s*8.4),-3.2,.8,.12,.42,'ox',bev=.06,seg=3);B_(I4,min(s*6.7,s*8.4),max(s*6.7,s*8.4),-3.1,.7,0,.14,'ebony',bev=0)
    for x,y,m in((-2.5,-.3,'p1'),(2.5,.7,'p3'),(-4.0,3.5,'p4'),(-3.3,3.6,'p6')):person(x,y,0,m)
    light((0,0,2.45),42,(1,.72,.44),.5);light((0,-4.4,1.7),16,(1,.7,.42),.5);light((-6,-2,1.6),16,(1,.7,.42),.5);light((6,-2,1.6),16,(1,.7,.42),.5);EYE,AT,FV=(-.75,-5.6,2.15),(.12,5,1.45),86;XP=1.1;EL=-13
def loggia():  # 4: seven plain arches of pale stone, everything exactly symmetrical, low red sun
    global EYE,AT,FV,XP,SUNV,SUNE,SUNC,EL
    W,D0,D1,H=11.2,-9.5,6.6,6.0;B_(I4,-W-.5,W+.5,D0,D1+2.6,-.4,0,'trav',bev=.0)
    for i in range(6):y=D0+1.5+i*2.8;B_(I4,-W,W,y,y+.16,-.01,.004,'basalt',bev=0)
    for x in(-4.6,4.6):B_(I4,x-.08,x+.08,D0,D1+2.6,-.01,.005,'basalt',bev=0)
    def arcade(M,n,p,H,m='trav',a=1.12,sp0=3.1,th=.75):
        for i in range(n):  # one bay at a time: an outline with an arch cut out
            hw=p/2;pts=[(-hw,0),(-a,0)]+[(-a*cos(t),sp0+a*sin(t)) for t in np.linspace(0,pi,17)]+[(a,0),(hw,0),(hw,H),(-hw,H)];put(slab(pts,0,th,m,0),M@Tr((i-(n-1)/2)*p,0,0)@Rx(90))
    arcade(Tr(0,D1+.75,0),7,3.2,H,'pale');arcade(Tr(-W+.0,-1.45,0)@Rz(90),5,3.2,H,'pale');arcade(Tr(W-.75,-1.45,0)@Rz(90),5,3.2,H,'pale')
    B_(I4,-W-1,W+1,D0,D1+1.1,H,H+.5,'trav',bev=0)
    for i in range(8):x=-W+i*3.2;B_(I4,x-.14,x+.14,D0,D1,H-.38,H,'ebony',bev=0)
    with_(dict(shell='trav'),table);seats('trav','ox');slab(sq(3.9,3.5,8,64),.0,.014,'ox',0)
    for s in(-1,1):
        for y in(-6.2,-1.45,3.3):lathe(fillet([(0,0),(.42,0),(.60,.55),(.55,.62),(.48,.60),(.46,.50),(0,.50)],.03),'basalt',(s*8.6,y,0),n=26);cypress(s*8.6,y,.45,3.6,.44)
        L_(Tr(s*4.6,4.7,0),fillet([(0,0),(.30,0),(.10,.12),(.08,.85),(.46,1.05),(.50,1.14),(0,1.10)],.03),'bronze',28)
        for i in range(8):a=i*.8;lathe(spl([(.0,.0),(.08,.05),(.05,.2),(.0,.34+.14*sin(i*2.3))],3),'fl',(s*4.6+cos(a)*.17*(i>0),4.7+sin(a)*.17*(i>0),1.1),n=7)
        light((s*4.6,4.7,1.7),28,(1,.42,.14),.3)
    for x,y,m in((-2.6,0,'p7'),(2.6,0,'p2'),(0,4.9,'p4')):person(x,y,0,m)
    EYE,AT,FV=(0,-8.6,1.95),(0,4,2.05),84;XP=.55;SUNV=(-.80,.34,.27);SUNE=5.2;SUNC=(1,.50,.24);light((0,-3,5.2),75,(1,.78,.58),1.);EL=-14
{'orbit':orbit,'garden':garden,'water':water,'loggia':loggia}[TK]()
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();print(TK,'TRIANGLES',sum(len(p.vertices)-2 for o in OBJ for p in o.evaluated_get(dg).data.polygons))
SC='take';t_=_t[_t.index('# ======================================================== the Earth, far enough'):]
for a,b in(('el=rad(-20)','el=rad(EL)'),("Vector((-.70,.42,.42)) if SC!='outside'","Vector(SUNV) if SC!='outside'"),("get(SC,.4)","get(SC,XP)"),("'/tmp/bld/out/h_%s.png'%SC","'/tmp/bld/out/t_%s.png'%TK"),("c=bpy.data.cameras.new('c')","su.energy=SUNE or su.energy;su.color=SUNC or su.color;c=bpy.data.cameras.new('c')")):assert t_.count(a)==1,a;t_=t_.replace(a,b)
exec(compile(t_,'earth','exec'))
