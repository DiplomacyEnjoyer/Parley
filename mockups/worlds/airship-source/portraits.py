# State portraits of the seven rulers, painted from their own figures (portrait_cast.mjs first).   python3 portraits.py england,france,... [SIZE=900 SPP=48] -> /tmp/pt/<name>_raw.png ; then portraits_oil.py
import bpy,json,sys,os,math
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians as rad
import numpy as np
A=json.load(open('/tmp/pt/cast.json'));OUT='/tmp/pt/'
def mat(n,c,r=.6,m=0.,vc=False,sheen=0,em=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;b.inputs['Sheen Weight'].default_value=sheen
    if em:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=em
    if vc:a=M.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='c';M.node_tree.links.new(a.outputs[0],b.inputs['Base Color'])
    return M
def scene(n):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection;q=A[n]
    def obj(name,V,F,m,smooth=True,sub=0):
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],F);o=bpy.data.objects.new(name,me);C.objects.link(o);me.materials.append(m)
        if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
        return o
    def lathe(x,y,z,P,m,k=40):return obj('l',[(x+r*cos(2*pi*i/k),y+r*sin(2*pi*i/k),z+h) for r,h in P for i in range(k)],[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(P)-1) for i in range(k)],m)
    def box(x0,x1,y0,y1,z0,z1,m):o=obj('b',[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],m,False);b=o.modifiers.new('b','BEVEL');b.width=.008;b.segments=2;return o
    def rod(a,b,r,m,k=14):
        a,b=Vector(a),Vector(b);d=(b-a);R=d.to_track_quat('Z','Y').to_matrix().to_4x4();o=lathe(0,0,0,[(0,0),(r,0),(r,d.length),(0,d.length)],m,k);o.matrix_world=Matrix.Translation(a)@R;return o
    red,green=mat('red',DRAPE[n],.75,sheen=.6),mat('cloth',(.018,.045,.032),.8,sheen=.4);gold,steel,wood=mat('gold',(.62,.37,.10),.34,1),mat('steel',(.5,.5,.5),.25,1),mat('wood',(.075,.026,.012),.35);stone,paper,dark=mat('stone',(.27,.235,.19),.8),mat('paper',(.52,.42,.27),.8),mat('dark',(.05,.036,.026),.9);black=mat('black',(.012,.011,.012),.3);inkr,inkb=mat('inkr',(.35,.03,.02),.5),mat('inkb',(.03,.05,.16),.5)
    # the man
    R=Matrix.Rotation(rad(q['turn']),4,'Z');T=lambda p:R@Vector((p[0],-p[2],p[1]));P=np.array(q['p']).reshape(-1,3);o=obj('man',[T(p) for p in P],[tuple(q['i'][i:i+3]) for i in range(0,len(q['i']),3)],mat('man',(1,1,1),.58,vc=True))
    c=o.data.color_attributes.new('c','FLOAT_COLOR','POINT');k=np.array(q['c']).reshape(-1,3);g=k.mean(1,keepdims=True);k=(g+(k-g)*.86)*np.array([.90,.84,.76]);c.data.foreach_set('color',np.c_[k,np.ones(len(k))].ravel().astype('f'))
    hr,hl,hd=T(q['handR']),T(q['handL']),T(q['head'])
    sword=n in('germany','austria')
    # a table with the map of Europe; his hand lies on it
    tz=(hr.z-.055) if not sword else .78;tx=hr.x-.28 if not sword else -.60;ty=hr.y-.04 if not sword else .05
    box(tx-.55,tx+.38,ty-.30,ty+.34,tz-.05,tz,wood)
    V=[];nn=60;per=[(tx-.56+.95*t,ty-.31) for t in np.linspace(0,1,nn)]+[(tx+.39,ty-.31+.66*t) for t in np.linspace(0,1,nn)]
    for j in range(9):
        for i,(x,y) in enumerate(per):f=.022*sin(i*.62)*(j/8)*(1+.4*sin(i*.17));V.append((x+(f if i>=nn else 0)+(.02*j/8 if i>=nn else 0),y+(f-.02*j/8 if i<nn else 0),tz+.006-(tz-.02)*j/8))
    obj('cl',V,[(j*120+i,j*120+i+1,(j+1)*120+i+1,(j+1)*120+i) for j in range(8) for i in range(119)],green);obj('top',[(tx-.56,ty-.31,tz+.006),(tx+.39,ty-.31,tz+.006),(tx+.39,ty+.35,tz+.006),(tx-.56,ty+.35,tz+.006)],[(0,1,2,3)],green,False)
    if os.path.exists('/tmp/bld/livemap.png'):
        mp=mat('map',(1,1,1),.8);im=mp.node_tree.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load('/tmp/bld/livemap.png');hs=mp.node_tree.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.45;hs.inputs['Value'].default_value=.75;mp.node_tree.links.new(im.outputs[0],hs.inputs['Color']);mp.node_tree.links.new(hs.outputs[0],mp.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        V=[];UV=[]
        for j in range(13):
            for i in range(17):u,v=i/16,j/12;h=.010+.012*max(0,sin(u*7+v*2))**2+max(0,.18-v)*0;V.append((tx-.46+.80*u+.05*v,ty-.27+.52*v,tz+h));UV.append((u,v))
        o=obj('mp',V,[(j*17+i,j*17+i+1,(j+1)*17+i+1,(j+1)*17+i) for j in range(12) for i in range(16)],mp);uv=o.data.uv_layers.new()
        for l in o.data.loops:uv.data[l.index].uv=UV[l.vertex_index]
    for i,(x,y) in enumerate(((-.34,-.10),(-.27,-.16),(-.22,-.05))):lathe(tx+x,ty+y,tz+.018,[(0,0),(.020,0),(.022,.008),(.011,.016),(.009,.040),(.014,.050),(0,.062)],inkr if i<2 else inkb,16)   # the pieces: for him it is a game
    lathe(tx-.36,ty+.18,tz+.01,[(0,0),(.05,0),(.055,.02),(.02,.035),(.014,.16),(.03,.18),(.03,.19),(0,.19)],gold,20);lathe(tx-.36,ty+.18,tz+.20,[(0,0),(.014,0),(.013,.15),(0,.155)],paper,14)
    if sword:   # both hands on the hilt, the point on the floor
        m=(hr+hl)/2;f=Vector((m.x*1.02,m.y-.12,0));t=Vector((m.x,m.y-.095,m.z-.02))
        if n=='germany':rod(f,t,.021,steel);rod(f,f+Vector((0,0,.1)),.022,gold);rod(t,t+Vector((0,.01,.10)),.016,gold);rod(t-Vector((.085,0,0)),t+Vector((.085,0,0)),.012,gold)
        else:rod(f,t+Vector((0,0,.02)),.014,wood);lathe(t.x,t.y,t.z+.02,[(0,0),(.02,0),(.03,.03),(.024,.055),(0,.065)],gold,18)
    # column, curtain, and behind the parapet a far country with smoke over it
    cx=.78;lathe(cx,1.25,0,[(.34,0),(.34,.5),(.27,.52),(.25,.60),(.22,.66),(.205,1.4),(.19,3.6)],stone,48);box(cx-.37,cx+.37,.9,1.6,0,.48,stone);box(-3,3,1.05,1.3,0,.80,stone);box(-3,3,1.0,1.36,.80,.88,stone)
    V=[];nu,nv=130,30
    for j in range(nv+1):
        v=j/nv
        for i in range(nu+1):
            u=i/nu;w=.95-.62*sin(pi*min(1,v*1.18))**1.3*.95 if 0 else .98-.50*math.exp(-((v-.56)/.20)**2)-.20*max(0,v-.56);x=-1.42+w*u*1.05;y=.82+.055*sin(u*44+2*sin(v*3))*(.5+.5*w)+.03*sin(u*17+v*4);V.append((x,y,3.1-3.1*v))
    obj('cur',V,[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)],red);rod((-1.42,.74,1.36),(-.93,.72,1.30),.026,gold)
    box(-3,3,-3,1.0,-.05,0,wood);sk=bpy.data.materials.new('sky');sk.use_nodes=True;t=sk.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');ou=t.nodes.new('ShaderNodeOutputMaterial');g=t.nodes.new('ShaderNodeValToRGB');tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3.2;nz.inputs['Detail'].default_value=7;ad=t.nodes.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.26
    t.links.new(tc.outputs['Generated'],sp.inputs[0]);mp2=t.nodes.new('ShaderNodeMapping');mp2.inputs['Scale'].default_value=(1,1,2.1);mp2.inputs['Location'].default_value=(A_K[n]*3.7,0,0);t.links.new(tc.outputs['Generated'],mp2.inputs[0]);t.links.new(mp2.outputs[0],nz.inputs['Vector']);t.links.new(nz.outputs['Fac'],ad.inputs[0]);t.links.new(sp.outputs['Z'],ad.inputs[2]);t.links.new(ad.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],ou.inputs[0]);e.inputs[1].default_value=.55
    cr=g.color_ramp;cr.elements[0].position=.30;cr.elements[0].color=(.020,.022,.016,1);cr.elements[1].position=1.0;cr.elements[1].color=(.030,.034,.040,1)
    for p_,c_ in((.385,(.045,.040,.026,1)),(.40,(.34,.17,.06,1)),(.50,(.30,.19,.10,1)),(.66,(.10,.085,.07,1)),(.82,(.05,.05,.052,1))):x=cr.elements.new(p_);x.color=c_
    obj('sky',[(-4,5,-1.2),(4,5,-1.2),(4,5,4.6),(-4,5,4.6)],[(0,1,2,3)],sk,False)
    # the war, far away: a dark country under the sunset and smoke standing over it
    rng=np.random.default_rng(3+A_K[n]);land=mat('land',(.030,.030,.020),1,em=.55);V=[(x,4.7,z) for x in np.linspace(-4,4,60) for z in(-1,.99+.05*sin(x*2.1+A_K[n])+.03*sin(x*5.3))];obj('land',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(59)],land,False)
    def smk(c,a):
        M=bpy.data.materials.new('smk');M.use_nodes=True;t=M.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');tr=t.nodes.new('ShaderNodeBsdfTransparent');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);lw=t.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;ma=t.nodes.new('ShaderNodeMapRange');ma.interpolation_type='SMOOTHSTEP';ma.inputs[1].default_value=0;ma.inputs[2].default_value=.75;ma.inputs[3].default_value=a;ma.inputs[4].default_value=0
        t.links.new(lw.outputs['Facing'],ma.inputs[0]);t.links.new(ma.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0]);return M
    sm=[smk((.050,.040,.034),.26),smk((.085,.058,.040),.20)];fire=smk((1.5,.45,.08),.8);S.cycles.transparent_max_bounces=40
    for x0 in(-.62,-.18+.2*rng.random(),.50):
        for i in range(26):u=i/25;rr=.06+.24*u**.8;bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=rr,location=(x0+.55*u**1.5+.05*rng.normal(),4.5-.01*i,1.02+1.05*u+.02*rng.normal()));o=bpy.context.object;o.data.materials.append(sm[i%2]);bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.05,location=(x0,4.35,1.02));bpy.context.object.scale=(1.8,1,.5);bpy.context.object.data.materials.append(fire)
    def area(p,to,e,c,s):l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=c;l.size=s;o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    area((-1.9,-1.9,3.2),hd,105,(1,.86,.66),.55);area((2.0,-.2,2.3),(0,0,1.3),9,(.62,.72,1),.9);area((1.3,-3,1.4),(0,0,1.1),9,(1,.80,.6),2.2);area((.9,.9,2.6),hd+Vector((0,0,.1)),30,(1,.72,.45),.4)
    S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.075,.05,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.lens_unit='FOV';c.sensor_fit='VERTICAL'
    top=max((T(p).z for p in P));lo=.52;h=(top+.17-lo);dist=4.6;c.angle=2*math.atan(h/2/dist);mid=(top+.17+lo)/2;co.location=(-.10,-dist,mid-.12);co.rotation_euler=(Vector((-.10,0,mid))-co.location).to_track_quat('-Z','Y').to_euler()
    X=int(os.environ.get('SIZE',900));S.render.engine='CYCLES';S.cycles.samples=int(os.environ.get('SPP',48));S.cycles.use_denoising=True;S.cycles.max_bounces=4;S.cycles.transparent_max_bounces=40;S.render.resolution_y=X;S.render.resolution_x=round(X/1.26);S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.55;S.render.filepath=OUT+n+'_raw.png';bpy.ops.render.render(write_still=True)
DRAPE=dict(england=(.16,.012,.02),france=(.018,.03,.12),germany=(.14,.012,.016),russia=(.13,.075,.016),italy=(.15,.012,.02),austria=(.016,.055,.035),turkey=(.02,.06,.065))
A_K={n:i for i,n in enumerate(('england','france','germany','russia','italy','austria','turkey'))}
for n in sys.argv[1].split(','):scene(n);print('DONE',n)
