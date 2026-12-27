"""Write the avatars as plain vertex-coloured triangles for the villa page. python export.py <out.json> [name,name]

With names, each of those gets a body and one head per mouth shape, for a talking test."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
import cast

MOOD = dict(england="smile", france="oo", germany="aa", italy="oh", austria="smile", russia="smile", turkey="aa")


def pack(objects):
    P, N, C = [], [], []
    for ob in objects:
        me = ob.data
        normals = me.corner_normals
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            node = me.materials[t.material_index].node_tree.nodes["Principled BSDF"]
            col = [round(c, 4) for c in node.inputs["Base Color"].default_value[:3]]
            for vi, li in zip(t.vertices, t.loops):
                v, n = me.vertices[vi].co, normals[li].vector
                P += [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]
                N += [round(n.x, 3), round(n.z, 3), round(-n.y, 3)]
                C += col
    return dict(p=P, n=N, c=C)


out = {}
if len(sys.argv) > 2:
    for name in sys.argv[2].split(","):
        for mouth in cast.MOUTHS:
            f = cast.CAST[name](mouth, **({"yaw": 0} if name != "russia" else {}))
            head = f.groups.pop("head")
            out[f"{name}_{mouth}"] = pack(head)
            if mouth == "rest":
                out[f"{name}_body"] = pack(sum(f.groups.values(), []))
else:
    for name, build in cast.CAST.items():
        out[name] = pack(sum(build(MOOD[name]).groups.values(), []))
    from render import BUILDS, reshape

    for label, *shape in BUILDS:
        f = cast.germany("smile")
        reshape(f, *shape)
        out["build_" + label] = pack(sum(f.groups.values(), []))
json.dump(out, open(sys.argv[1], "w"))
