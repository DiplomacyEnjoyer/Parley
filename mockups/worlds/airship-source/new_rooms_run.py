# Single rooms for the new 1901 airship, each on its own with the real land, sky and light round it: bar, bath, kites, harp, pigeons. Concept pictures only.
#   VIEW=bar SPP=16 SIZE=1600 python new_rooms_run.py view      -> /tmp/bld/out/nr_<view>.png      (views: the bottom line of each room in new_rooms.py)
# It takes liner3.py's hull, land and light, leaves that ship's own rooms out, and builds new_rooms.py instead. Setup: README.md. Extra people: rooms_cast.mjs -> /tmp/bld/cast2.json
import os
os.environ.setdefault('PRE','nr');os.environ.update(LIGHT='1',ROOM='saloon',MOOD='day')
HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(HERE);_r=open('liner3.py').read()
def cut(a,b,new):
    global _r;i=_r.index(a);j=_r.index(b,i);_r=_r[:i]+new+_r[j:]
cut("hall();gallery();vault();FR[0]='din';dining()","for o in OBJ:  # no open fire","")
cut("FR[0]='din';p=WP(13.6","# ---------------------------------------------------------------- the keel","")   # corridor and palm
cut("who('england:point',-2.45","print('ROOMS BUILT'","")
_r=_r.replace("def showextra(v):pass","def showextra(v):pass\nSHIP=list(OBJ);LAMPS0=[o for o in bpy.data.objects if o.type=='LIGHT']\n")
os.environ['HOOK']="exec(compile(open('liner_mood.py').read(),'mood','exec'));exec(compile(open('new_rooms.py').read(),'new_rooms','exec'))"
__file__=os.path.join(HERE,'liner3.py');exec(compile(_r,'liner3','exec'))
