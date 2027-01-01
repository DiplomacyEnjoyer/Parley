# Sets the airship of the game (ship.py) beside the liner airship (liner.py): the same camera, light and land. Concept pictures only.
#   python compare.py save                                    the game's ship -> /tmp/bld/current.blend
#   PAIR=side,low,front,hull [FIX=1] HOOK="exec(open('compare.py').read())" VIEW=out python liner.py view     -> /tmp/bld/out/cmp_<view>_<ship>.png
import sys,os
if 'CAMS' not in globals():
    t=open('ship.py').read();i=t.index('# ================================================================ people, only for scale');sys.argv=['ship.py','view'];os.environ['VIEW']='bake'
    P=os.path.abspath('ship.py');ex={'__file__':P,'__name__':'ship'};exec(compile(t[:i],P,'exec'),ex)
    import bpy
    ex['part'](None)
    for k,L in ex['GRP'].items():
        for o in L:o['g']=k
    G={}
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.hide_render and len(o.data.vertices):G.setdefault('join' if o.name.startswith('join') else o.get('g','rest'),[]).append(o)
    for k,L in G.items():  # one mesh for each part, or appending takes for ever
        for o in L:o.data=o.data.copy() if o.data.users>1 else o.data
        with bpy.context.temp_override(active_object=L[0],object=L[0],selected_objects=L,selected_editable_objects=L):bpy.ops.object.join()
        L[0].name='game_'+k;L[0]['g']=k
    [im.pack() for im in bpy.data.images if im.filepath and os.path.exists(bpy.path.abspath(im.filepath))]
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/bld/current.blend');print('SAVED',{k:len(v) for k,v in G.items()});raise SystemExit
# ---- inside liner.py, land and sun are ready
with bpy.data.libraries.load('/tmp/bld/current.blend') as (a,b):b.objects=[n for n in a.objects if n.startswith('game_')]
CUR=[o for o in b.objects if o and o.type=='MESH'];[C.objects.link(o) for o in CUR];bpy.context.view_layer.update()
MINE=[o for o in OBJ];HULLM=OBJ[_up:JOINI]+OBJ[ENGI:_up+len(UPPER)];HULLC=[o for o in CUR if o.get('g')=='hull' and True]
XS=[o for q in XV.values() for o in q]
base={o:o.matrix_world.copy() for o in CUR};rend={o:o.hide_render for o in CUR}
def place(k):  # k=1: true size. k=206/120: as long as the liner, hull middles together
    T=Matrix.Translation((0,HY,HZC))@Matrix.Scale(k,4)@Matrix.Translation((0,38.,-12.2)) if k!=1 else Matrix.Translation((0,0,0))
    for o in CUR:o.matrix_world=T@base[o]
def show(ship,hull=False):
    for o in MINE+WHO+BANDO:o.hide_render=ship!='liner' or (hull and o not in SH)
    for o in XS+NOSET:o.hide_render=True
    for o in CUR:o.hide_render=rend[o] or ship!='game' or (hull and o not in SC_)
LAND_=[o for o in bpy.data.objects if o.name.split('.')[0] in('land','land2','beyond','col','Sphere')];SH,SC_=set(HULLM),set(HULLC);K=206/120
def cam(e,t,f,w=1900,h=1069,ortho=0):
    co.location=e;co.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();c.type='ORTHO' if ortho else 'PERSP';c.ortho_scale=ortho or 1;c.angle=rad(f) if not ortho else c.angle;S.render.resolution_x,S.render.resolution_y=w,h;S.view_settings.exposure=0
q=float(os.environ.get('Q','1'))
P_=dict(side=((-150,-52,17),(0,-52,17),0,K),low=((-98,104,-26),(0,-34,16),60,K),front=((0,175,9),(0,0,17.5),27,K),hull=((-128,100,2),(0,-38,17),60,K),true=((-150,-52,17),(0,-52,17),0,1))
for v in os.environ.get('PAIR','side').split(','):
    for ship in('game','liner'):
        e,t,f,k=P_[v];place(k);cam(e,t,f,int(1900*q),int((620 if v=='side' else 1069)*q),226 if v=='side' else 0)
        show(ship,v=='hull');S.render.film_transparent=v=='side';S.render.image_settings.color_mode='RGBA' if v=='side' else 'RGB';[setattr(o,'hide_render',v=='side') for o in LAND_];S.render.filepath='/tmp/bld/out/cmp_%s_%s.png'%(v,ship);t0=time.time();bpy.ops.render.render(write_still=True);print('PAIR',v,ship,round(time.time()-t0),flush=True)
raise SystemExit
