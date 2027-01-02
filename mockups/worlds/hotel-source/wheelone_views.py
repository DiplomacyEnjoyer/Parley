bpy.context.view_layer.update()
for o in C.objects:
    if o.type=='LIGHT' and o.data.type=='POINT':o.visible_transmission=False
_s=globals().get('SHM',Matrix());sl=lambda *q:tuple(_s@Vector(q))
V3=dict(hens=((-8.1,-.1,1.05),(-10.7,-1.45,.30),58,.7),out1=((-36,-60,37),(3,12,-1),58,.35),out2=((34,-46,13),(-1,2,0),50,.35),out3=((-30,40,-9),(-1,2,-1),56,.7),
 stair=((-4.7,2.2,2.25),(-6.7,7.2,-1.0),82,.6),back=((1.5,8.9,2.9),(-.9,-8,2.9),78,.6),hall=((-1.0,-6.9,5.1),(-1.2,5,1.5),92,.6),gate=(tuple(WP(14.3,-.3,1.8)),tuple(WP(21,.0,1.7)),82,.6),
 bath=((tuple(BC+Vector((-1.05,-2.25,1.50))) if BATH=='plain' else EYEB) if not OLD else(0,0,0),(tuple(BC+Vector((-.28,1.5,.45))) if BATH=='plain' else(-2.75,11.5,-3.2)) if not OLD else(0,0,1),104,.45),gal=((.4,-6.9,5.1),(-3.3,-11.2,4.75),78,.6),shell=(sl(-.95,-1.45,1.72),sl(.35,1.3,1.35),100,.8),
 bath2=(tuple(BC+Vector((-1.95,-1.15,1.62))) if not OLD else (0,0,0),tuple(BC+Vector((2.2,.2,.55))) if not OLD else (0,0,1),100,.45),face=((.05,301.25,1.66),(0,300,1.60),40,.5),hid=((-5.3,5.72,-2.1),(-3.9,2.6,-2.7),84,.7),hidin=((-.62,-.55,-2.15),(-3.9,1.9,-2.85),92,.9),organ=((.3,-6.3,5.2),(2.4,-9.3,5.05),84,.6),scrub=((-3.35,3.9,1.55),(-4.9,2.3,.6),60,.6),voice=((-2.5,-11.9,1.6),(-3.35,-12.65,.9),54,.4),mirror=(sl(-.55,.05,1.72),sl(-1.6,1.25,1.66),62,.7),guns=((-3.9,-.75,-2.1),(-3.1,.75,-1.25),58,.5),
 suits=(tuple(WP(15.6,-1.2,1.7)),tuple(WP(19,1.4,1.2)),62,.7),fly=((-5.35,7.6,-1.75),(-4.0,4.9,-2.65),80,.6),mars=((3.1,-7.5,5.0),(4.15,-9.1,4.5),50,.45),post=((4.0,-6.7,5.15),(5.85,-9.2,4.95),64,.7),cavor=((3.1,1.7,1.8),(5.9,4.3,1.95),58,.6),sun=((4.0,-15.0,5.5),(11.2,-11.3,3.0),62,.4),moon=((6.4,-7.5,5.05),(72,26,30),46,.9))
if os.environ.get('POOL'):
    V3.update(pool=(PEYE,(.9,8,-2.65 if POOL!='glass' else -2.45),92,.75),pback=((5.4,10.2,-2.15),(-2.2,-1.5,-2.9),92,.55),pstair=((-6.5,6.6,-.55),(.5,7.6,-3.2),98,.55),pwater=((.8,8.2 if POOL!='night' else 5.5,-3.35),(1.1,16,-2.55),92,.5),sec1=((.2,-.6,-2.2),(-3.4,1.5,-2.5),74,.55),sec2=((-6.9,1.9,-2.15),(-3.4,1.2,-2.55),88,.6),
     suitsg=((-1.9,-6.75,5.0),(-3.6,-10.2,4.45),96,.6),pshow=((-2.5,-4.3,-2.2),(-7.0,-2.5,-2.65),84,.6),outfloat=(tuple(FE),tuple(FA),86,.45))
if os.environ.get('ROUND')=='3':
    V3.update(pool=(PEYE,(.7,8,-2.75),96,.75),pdown=((.7,1.3,-1.45),(.7,5.6,-5.0),92,.75),pdoor=((-6.95,9.15,-2.05),(-4.6,10.7,-2.75),96,.85),pknock=((-4.15,9.85,-2.72),(-6.0,10.17,-2.72),66,.85),pback=((4.6,10.6,-2.1),(-2.6,-.6,-3.0),96,.75),pwater=((.2,4.2,-3.3),(.9,13,-2.35),96,.6),
     lock=((-2.55,-12.0,5.0),(-4.1,-15.6,4.5),96,.7),deckv=((-3.0,-15.5,5.3),(-4.0,-30,8.0),66,.6),ringv=((-9.0,-46.5,13.6),(-2.2,-31,9.2),74,.45),suitsg=((-1.9,-6.75,5.0),(-3.6,-10.2,4.45),96,.6))
if os.environ.get('ROUND')=='4':
    V3.update(pback=((5.4,10.2,-2.15),(-2.2,-1.5,-2.9),92,.55),pknock=((-4.5,10.02,-2.30),(-6.0,10.17,-2.42),60,.85),pleft=((3.6,8.9,-2.15),(-6.0,7.2,-2.75),80,.75),outmap=(tuple(FE),tuple(FA),98,.6))
if os.environ.get('ROUND')=='5':V3.update(DVIEWS)
if os.environ.get('BAKEPOOL'):exec(open(os.path.join(HERE,'wheelpoolbake.py')).read());raise SystemExit
import time
if os.environ.get('RAY'):
    dg=bpy.context.evaluated_depsgraph_get();e,a,f,x=V3['bath2'];M_=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_matrix();w_=math.tan(rad(f)/2)
    for px,py in((170,252),(180,262),(165,240)):
        d=M_@Vector(((px/400-1)*w_,(1-py/225)*w_*9/16,-1));h=S.ray_cast(dg,Vector(e),d);h[0] and print('RAY',px,py,h[4].name,h[4].data.materials[0].name,[round(q,2) for q in h[1]])
    raise SystemExit
if os.environ.get('PROBE'):
    dg=bpy.context.evaluated_depsgraph_get()
    for y in np.arange(-6,5,1.5):print('G',y,[ (lambda h:(h[4].data.materials[0].name[:6],round(h[1].z,2)) if h[0] else 0)(S.ray_cast(dg,Vector((x,y,1.5)),Vector((0,0,-1)))) for x in np.arange(-13,-4.5,1.2)])
    raise SystemExit
X=int(os.environ.get('SIZE',1600));S.cycles.samples=int(os.environ.get('SPP',32));S.render.resolution_x,S.render.resolution_y=X,X*9//16;S.cycles.transparent_max_bounces=24;S.render.use_persistent_data=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);C.objects.link(co);S.camera=co;c.clip_end=5000;c.clip_start=.05
if PLANV:
    for o in ROOF:o.hide_render=True
    c.type='ORTHO';co.rotation_euler=(0,0,0);so.rotation_euler=Vector((-.35,.25,.9)).to_track_quat('Z','Y').to_euler();su.color=(1,.96,.9);su.energy=3.2;so.data.use_shadow=True;S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';S.view_settings.exposure=.7
    for l in list(W_.node_tree.links):
        if l.to_node.name=='Background':W_.node_tree.links.remove(l)
    W_.node_tree.nodes['Background'].inputs[0].default_value=(.6,.66,.75,1);W_.node_tree.nodes['Background'].inputs[1].default_value=1.2
    hid=lambda o:o.name.startswith(('moon','who','sis','box.0')) and False
    for n_,x_,y_,w_,h_,zc in (('main',0,0,24,36,2.5),('down',0,-1.7,17,31,-.60)) if os.environ.get('ROUND')=='5' else((('out',-3.5,-25.5,26,42,20.),) if os.environ.get('ROUND')=='3' else ())+(('main',0,1.7,46,38,2.9),('up',0,-9.2,17,15,5.35),(('down',-2.6,5.5,12,16,-2.0) if not os.environ.get('POOL') else ('down',0,4.0,17,19,-2.0))):
        c.ortho_scale=max(w_,h_);co.location=(x_,y_,60);c.clip_start=60-zc;c.clip_end=75;S.render.resolution_x,S.render.resolution_y=int(w_*50),int(h_*50);H_=[]
        if n_!='down':H_=[o for o in C.objects if o.type=='MESH' and not o.hide_render and min((o.matrix_world@Vector(b)).z for b in o.bound_box)>zc]
        for o in C.objects:
            if o.type=='MESH' and (o.name.startswith('moon') or (n_=='down' and min((o.matrix_world@Vector(b)).z for b in o.bound_box)>-1.0 )) and not o.hide_render:H_.append(o)
        for o in H_:o.hide_render=True
        S.render.filepath='/tmp/bld/out/pl_%s%s.png'%(n_,os.environ.get('TAG','') if os.environ.get('ROUND')=='5' else '');bpy.ops.render.render(write_still=True);print('done plan',n_,flush=True)
        for o in H_:o.hide_render=False
for v in VIEWS:
    if v=='plan':continue
    t0=time.time();e,a,f,x=V3[v];co.location=e;c.angle=rad(f);S.view_settings.exposure=x;co.rotation_euler=(Vector(a)-Vector(e)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f"/tmp/bld/out/o_{v}{'_old' if OLD else ''}{'_'+BATH if v=='bath' else ''}{os.environ.get('TAG','')}.png";bpy.ops.render.render(write_still=True);print('done',v,round(time.time()-t0),flush=True)
