# Second idea for the station: a secret council in an eye. The big window is an eye, the Earth is its iris, and the war glows on the real Europe.
# Run: python council.py 0,1 (council room)  |  TUB=1 python council.py 2 (space jacuzzi)
import os
_s=open('/tmp/bld/station.py').read();exec(compile(_s[:_s.index('# ================= the hall')],'station.py','exec'))
_b=_s.index('def beam(');exec(_s[_b:_s.index('sp=lambda',_b)]);sp=lambda p,k=6:spl(p,k)
_h=open('/tmp/bld/hall.py').read();exec(_h[_h.index('for k,c in((\'p1\''):_h.index('def cushion')]);exec(_h[_h.index('def ND(a'):_h.index('BZ=3.05')]);exec(_h[_h.index('def board('):_h.index('z=TZ+.872')])
TUB=bool(os.environ.get('TUB'));BW,BD=3.40,3.12;n=96;ring=lambda r,c=(0,0):[(c[0]+r*sin(2*pi*i/n),c[1]+r*cos(2*pi*i/n)) for i in range(n)][::-1]
mat('shell',(.50,.47,.42),.45);mat('shell2',(.19,.20,.22),.5);mat('deckm',(.035,.045,.060),.35);mat('amber',(1,.50,.14),.5,6);mat('cyan',(.25,.75,1),.5,5);mat('coralglow',(1,.25,.12),.5,6);mat('aqua',(.04,.40,.44),.08,.35)
for k in range(1,8):
    b=MATS['p%d'%k].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value;mat('g%d'%k,tuple(min(1,q*2.6+.03) for q in b[:3]),.5,4)
if not TUB:
    HR=7.2;slab(ring(HR+.3),-.3,0,'deckm',.0)
    for r in(2.75,4.9):arc(r,r+.03,0,2*pi-.001,-.02,.006,'amber',0,n=96,cap=False)
    for i in range(24):a=2*pi*(i+.5)/24;x,y=P(5.95,a);put(box(-.012,.012,-.95,.95,-.01,.005,'shell2',0),Matrix.Translation((x,y,0))@Matrix.Rotation(-a,4,'Z'))
    # ribs and panels, full of small working lights
    r=np.random.default_rng(9)
    for i in range(26):
        a=rad(42+i*(276/25));beam([(HR-.05,0),(HR-.02,1.4),(HR-.35,2.9),(HR-1.4,4.1),(HR-3.2,4.85),(HR-5.4,5.15)],.20,.34,'shell',a)
        if i==25:break
        am=a+rad(276/50);M=ND(math.degrees(am),HR);w=.66
        put(box(-w,w,.0,.1,.15,1.0,'shell2',.02),M);put(box(-w,w,-.03,.1,1.12,1.95,'shell',.03),M);put(box(-w,w,.0,.1,2.05,2.8,'shell2',.02),M)
        for _ in range(r.integers(5,16)):x,z=r.uniform(-w+.1,w-.1),r.uniform(2.12,2.72);put(box(x-.016,x+.016,-.012,.0,z-.010,z+.010,['amber','amber','cyan','coralglow'][r.integers(4)],0),M)
        if i%4==1:put(box(-w+.12,w-.12,-.045,-.03,1.24,1.83,'ink',.0),M);[put(box(-w+.18,-w+.18+r.uniform(.2,.85),-.05,-.045,1.30+.08*k,1.33+.08*k,'amber' if k%3 else 'cyan',0),M) for k in range(6)]
        put(box(-w,w,-.02,.02,1.03,1.07,'amber',0),M) if i%2 else None
    lathe([(HR+.1,0),(HR+.1,1.5),(HR-.2,3.0),(HR-1.25,4.25),(HR-3.1,5.0),(1.9,5.32)],'shell2',(0,0,0),n=72) if 0 else None
    V=[];F=[];pr=[(HR+.1,0),(HR+.1,1.5),(HR-.2,3.0),(HR-1.25,4.25),(HR-3.1,5.0),(0,5.3)];k=60
    for i in range(k+1):a=rad(40+280*i/k);V+=[(*P(q,a),z) for q,z in pr]
    F=[(i*6+j,i*6+j+1,i*6+7+j,i*6+6+j) for i in range(k) for j in range(5)];reg(new('shellw',V,F),'shell2')
    lathe([(2.3,5.12),(0,5.12)],'ink',(0,0,0),n=40);lathe([(1.7,5.0),(1.75,4.9),(2.2,4.9),(2.25,5.1)],'shell',(0,0,0),n=64);lathe([(1.62,4.97),(1.70,4.97)],'amber',(0,0,0),n=64)
    # the eye: layered lids round one big opening
    YF=5.05
    def eye(a,h,p=2.):return [(a*cos(2*pi*i/n),h*1.06*(1-abs(cos(2*pi*i/n))**p)*(1 if i<n/2 else -1)) for i in range(n)]
    def lid(o,i_,y,th,m,bev=.03):q=slab(o,0,th,m,bev,2,hole=i_);q.matrix_world=Matrix.Translation((0,y,2.62))@Matrix.Rotation(pi/2,4,'X')
    se=[(8.2*abs(cos(t))**.55*(1 if cos(t)>=0 else -1),4.6*abs(sin(t))**.55*(1 if sin(t)>=0 else -1)) for t in [2*pi*(i+.0)/n for i in range(n)]]
    lid(se,eye(5.55,2.42),YF+.7,.12,'shell2',0);lid(eye(5.85,2.62),eye(5.20,2.20),YF+.55,.30,'shell',.05);lid(eye(5.45,2.36),eye(4.95,2.02),YF+.75,.30,'walnut',.04);lid(eye(5.24,2.235),eye(5.19,2.195),YF+.235,.02,'amber',0)
    # the map, tipped towards the council so nobody looks down
    TM=Matrix.Translation((0,.35,.86))@Matrix.Rotation(rad(22),4,'X')
    put(slab(sq(BW/2+.20,BD/2+.20,7,72),-.10,.03,'shell',.05,3,hole=sq(BW/2-.008,BD/2-.008,30,72)),TM);put(slab(sq(BW/2+.21,BD/2+.21,7,72),-.05,-.03,'amber',0),TM);put(slab(sq(BW/2+.03,BD/2+.03,30,40),-.06,-.01,'ink',0),TM);board([TM@Vector((x,y,.015)) for x,y in((-BW/2,-BD/2),(BW/2,-BD/2),(BW/2,BD/2),(-BW/2,BD/2))])
    lathe(fillet([(0,0),(1.1,0),(.95,.10),(.35,.30),(.30,.75),(0,.8)],.08,3),'shell2',(0,.4,0),n=40)
    # seven places: a lectern to lean on, a tall hood behind, a light in your own colour
    for k,a in enumerate((108,132,156,180,204,228,252)):
        M=ND(a,4.15);g='g%d'%(k+1);put(box(-.42,.42,-.55,-.25,0,1.0,'shell2',.05,3),M);o=box(-.50,.50,-.28,.28,-.04,.04,'shell',.03,3);put(o,M@Matrix.Translation((0,-.42,1.05))@Matrix.Rotation(rad(-16),4,'X'));put(box(-.36,.36,-.565,-.55,.45,.49,g,0),M)
        pts=[(-.52,0),(-.52,2.2),(-.30,2.72),(0,2.95),(.30,2.72),(.52,2.2),(.52,0)][::-1];o=slab(pts,0,.10,'shell',.03,2);put(o,M@Matrix.Translation((0,.95,0))@Matrix.Rotation(pi/2,4,'X'));o=slab([(x*.8,y*.95+.05) for x,y in pts],0,.02,'p%d'%(k+1),.0);put(o,M@Matrix.Translation((0,.84,0))@Matrix.Rotation(pi/2,4,'X'));put(box(-.05,.05,.80,.83,2.40,2.50,g,0),M)
        if k in(1,2,4,5):x,y=P(4.45,rad(a));person(x,y,0,'p%d'%(k+1))
else:
    # the space jacuzzi: a small round tub at the end of an arm, with the war going on underneath
    lathe(fillet([(0,-1.25),(1.0,-1.2),(1.95,-.55),(2.25,-.05),(2.22,.10),(1.72,.10),(1.70,.0),(1.62,-.5),(0,-.6)],.10,3),'shell',(0,0,0),n=72);lathe([(1.73,-.06),(0,-.06)],'aqua',(0,0,0),n=60);arc(2.24,2.27,0,2*pi-.001,-.11,-.07,'amber',0,n=72,cap=False);arc(1.70,2.24,0,2*pi-.001,.08,.115,'walnut',.02,n=72,cap=False)
    for i in ():a=0;tube([Vector((*P(2.24,a),0)),Vector((*P(2.5,a),1.0)),Vector((*P(2.1,a),2.2)),Vector((*P(.9,a),2.85)),Vector((0,0,2.95))] if 0 else [Vector((*P(2.24*q,a),z)) for q,z in((1,.0),(1.08,.6),(1.06,1.2),(.92,1.9),(.62,2.45),(.25,2.72),(0,2.78))],.030,'shell',8)
    r=np.random.default_rng(3)
    for i in range(60):q=1.62*r.random()**.5;x,y=P(q,r.uniform(0,2*pi));s=r.uniform(.025,.075);o=lathe([(sin(t),-cos(t)) for t in np.linspace(0,pi,7)],'puff',n=9);o.matrix_world=Matrix.Translation((x,y,-.05))@Matrix.Diagonal((s,s,s*.45,1))
    tube([Vector((0,-2.1,-.4)),Vector((0,-4,-.6)),Vector((0,-9,-.4))],.42,'shell2',16)
    # an old man, up to his chest, in a bathing cap and with a duck
    M=T_(1.02,.62,-1.02,rad(118)+pi*0);oldman(M);face  # his own face comes with him
    figure([('e',(0,.03,1.53),(.128,.138,.105))],'coral',.01,.012,M)
    D=Matrix.Translation((-.25,.75,.0))@Matrix.Rotation(rad(200),4,'Z')@Matrix.Scale(1.25,4);mat('duck',(.95,.62,.05),.4);figure([('e',(0,0,.03),(.075,.10,.055)),('e',(0,.055,.125),(.05,.05,.05)),('e',(0,-.10,.065),(.03,.05,.03))],'duck',.03,.007,D);figure([('e',(0,.110,.118),(.024,.030,.011))],'coral',.01,.005,D)
# ---- the Earth, with the war painted over the real Europe ----
if TUB:E0=Vector((0,-1.6,1.3));dr=Vector((-.08,1,-.30)).normalized();DD,ang=80.,31;LA,LO=27,17
else:E0=Vector((0,-3.6,1.7));dr=Vector((0,1,.115)).normalized();DD,ang=90.,19.;LA,LO=43,16
Rr=DD*sin(rad(ang));Cn=E0+dr*DD;nu=-dr;up=Vector((0,0,1));nt=(up-nu*nu.dot(up)).normalized();ne=nt.cross(nu);la,lo=rad(LA),rad(LO);n0=Vector((cos(la)*cos(lo),cos(la)*sin(lo),sin(la)));e0=Vector((-sin(lo),cos(lo),0));t0=n0.cross(e0);Mx=Matrix((ne,nt,nu)).transposed()@Matrix((e0,t0,n0));V=[];F=[];UV=[];a,b=256,128
for j in range(b+1):
    for i in range(a+1):f=pi*(j/b-.5);l=2*pi*(i/a-.5);V.append(Cn+Mx@Vector((cos(f)*cos(l),cos(f)*sin(l),sin(f)))*Rr);UV.append((i/a,j/b))
for j in range(b):
    for i in range(a):q=j*(a+1)+i;F.append((q,q+1,q+a+2,q+a+1))
o=new('earth',V,F);u=o.data.uv_layers.new(name='u')
for lp in o.data.loops:u.data[lp.index].uv=UV[lp.vertex_index]
o.data.polygons.foreach_set('use_smooth',[True]*len(F));m=bpy.data.materials.new('earth');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b_=N['Principled BSDF'];b_.inputs['Roughness'].default_value=.6;im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load('/tmp/w/site/earth.jpg');hs=N.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.8;hs.inputs['Value'].default_value=.42;L.new(im.outputs[0],hs.inputs['Color'])
tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.vector_type='POINT';sx,sy=360/115,180/60;mp.inputs['Scale'].default_value=(sx,sy,1);mp.inputs['Location'].default_value=(-(-40+180)/360*sx,-(20+90)/180*sy,0);L.new(tc.outputs['UV'],mp.inputs[0]);wr=N.new('ShaderNodeTexImage');wr.image=bpy.data.images.load('/tmp/bld/war.png');wr.extension='CLIP';L.new(mp.outputs[0],wr.inputs[0])
lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.22;m2=N.new('ShaderNodeMix');m2.data_type='RGBA';L.new(lw.outputs[1],m2.inputs[0]);L.new(hs.outputs[0],m2.inputs[6]);m2.inputs[7].default_value=(.16,.42,.95,1);L.new(m2.outputs[2],b_.inputs['Base Color'])
ad=N.new('ShaderNodeMix');ad.data_type='RGBA';ad.blend_type='ADD';ad.inputs[0].default_value=1;pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=3.;L.new(lw.outputs[1],pw.inputs[0]);rm=N.new('ShaderNodeMix');rm.data_type='RGBA';rm.inputs[6].default_value=(0,0,0,1);rm.inputs[7].default_value=(.10,.30,.75,1);L.new(pw.outputs[0],rm.inputs[0]);L.new(wr.outputs[0],ad.inputs[6]);L.new(rm.outputs[2],ad.inputs[7]);L.new(ad.outputs[2],b_.inputs['Emission Color']);b_.inputs['Emission Strength'].default_value=2.2;o.data.materials.append(m)
sd=Vector((-.80,-.42,.55)).normalized();su=bpy.data.lights.new('sun','SUN');su.energy=2.6;su.color=(1,.93,.82);su.angle=.02;so=bpy.data.objects.new('sun',su);C.objects.link(so);so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;exec(_s[_s.index("N=w.node_tree.nodes;L=w.node_tree.links;v=N.new"):_s.index("\nS.render.engine='CYCLES'")])
for p,e,c,q in((((0,-2.4,4.6),120,(1,.70,.42),1.),((0,4.3,2.6),90,(.40,.62,1),1.6),((0,-.6,3.6),130,(1,.86,.70),.5),((-5.4,-2.4,2.6),34,(1,.60,.30),.4),((5.4,-2.4,2.6),34,(1,.60,.30),.4),((0,-6.2,2.8),30,(1,.60,.30),.4)) if not TUB else (((0,.2,-.02),16,(.3,.9,1),.7),((0,-.6,2.4),34,(1,.76,.5),.35))):l=bpy.data.lights.new('l','POINT');l.energy=e;l.color=c;l.shadow_soft_size=q;o=bpy.data.objects.new('l',l);C.objects.link(o);o.location=p
S.render.engine='CYCLES';S.cycles.max_bounces=5;S.cycles.sample_clamp_indirect=2.;S.cycles.use_denoising=True;S.cycles.samples=int(os.environ.get('SPP',24));S.render.resolution_x,S.render.resolution_y=1120,630;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=900
CAM=(((-2.5,3.6,1.95),(.55,-4.4,1.65),94),((-.75,-3.6,1.72),(.1,3,1.95),88),((-.55,-1.60,1.42),(.12,2.4,.10),92))
for i in map(int,sys.argv[1].split(',')):
    e,a,f=CAM[i];co.location=e;c.angle=rad(f);co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath='/tmp/bld/out/c%d.png'%i;bpy.ops.render.render(write_still=True)
