# Puts a light room into a ship.  exec(open('light_rooms_load.py').read());  R=light_room('bath',Tr(-1.2,-21.8,0)@Rz(90),skip=('horse',))
# -> R['groups'][name]: its shapes, already in OBJ and placed;  R['spots']: where the map, clock, sign, lamps, men go (room coordinates; multiply by M);  R['hinge']['door'] and ['shutter']: the hinge as a matrix.
# Materials of the ship with the same name are used (mahog, gilt, upper ...); the others come with the room.
import os,json
def light_room(name,M,skip=(),only=None,rename={},own=False,folder=None):
    d=folder or os.path.join(globals().get('HERE','.'),'light_rooms');f=os.path.join(d,name)
    with bpy.data.libraries.load(f+'.blend',link=False) as (a,b):b.objects=list(a.objects)
    S_=json.load(open(f+'.json'));R_={}
    for o in b.objects:
        g=o['g']
        if g in skip or(only and g not in only):bpy.data.objects.remove(o);continue
        for i,m in enumerate(o.data.materials):
            n=m.name.split('.')[0];n=n[3:] if n.startswith('lr_') else n;n=rename.get(n,n)
            if own:continue
            MATS.setdefault(n,m)
            o.data.materials[i]=MATS[n]
        for m in o.data.materials:
            if m.name.startswith('lr_') and not own:m.name=m.name.split('.')[0][3:]
        bpy.context.collection.objects.link(o);o.matrix_world=M@o.matrix_world;OBJ.append(o);R_.setdefault(g,[]).append(o)
    H=S_.get('hinge',{});return dict(groups=R_,spots=S_,hinge={k:M@Matrix.Translation(v) for k,v in H.items()},M=M)
