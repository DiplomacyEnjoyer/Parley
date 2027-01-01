# Bar, bath, pigeon post and terrace (light_rooms/, made by light_rooms.py) in their places aboard. Run by lux_build.py.
exec(open(os.path.join(HERE,'light_rooms_load.py')).read())
SPOTS={}
def put_room(name,M,g,door=None,**k):
    R=light_room(name,M,**k);SPOTS[name]=dict(M=[list(r) for r in M],**R['spots'])
    for n,L in R['groups'].items():
        if door and n in('door','bolt','shutter'):continue
        GRP.setdefault(g,[]).extend(L)
    if door:MOVE[door]=(R['hinge']['door'],[o for n in('door','bolt','shutter') for o in R['groups'].get(n,[])])
    for l in R['spots'].get('lamps',[]):light(M@Vector(l['at']),l['e'],l['c'],l['r'])
    return R
put_room('bath',Tr(-1.2,-21.8,0)@Rz(90),'bath','dbath');put_room('bar',Tr(1.2,-21.8,0)@Rz(-90),'bar','dbar')
put_room('pigeon',Tr(3.45,-25.24,0)@Rz(180),'pigeon',only=('loft','birds'))
_t=rad(38);_n=Vector((cos(_t)/5.6,-sin(_t)/4.6,0)).normalized();_p=Vector((5.6*cos(_t),-26.4-4.6*sin(_t),0))-_n*.42
put_room('pigeon',Matrix.Translation(_p)@Rz(math.degrees(math.atan2(-_n.x,_n.y)))@Tr(-2.5,-4.2,0),'pigeon',only=('shelf','flying'))
put_room('terrace',Tr(0,-17.6,TD),'terrace')
json.dump(SPOTS,open('/tmp/bld/out/liner_spots.json','w'))
for o in [o for L in(GRP['bath'],GRP['bar'],GRP['pigeon'],GRP['terrace']) for o in L]:
    lo,hi=bb(o)
bpy.context.view_layer.update()
for k in('bath','bar','pigeon','terrace'):
    B9=[bb(o) for o in GRP[k]];print('ROOM',k,[round(min(b[0][i] for b in B9),2) for i in range(3)],[round(max(b[1][i] for b in B9),2) for i in range(3)])
