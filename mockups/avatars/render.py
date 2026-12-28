"""Pictures of the avatars. python render.py <shot> [scale] [samples]  -> /tmp/avatars/<shot>.png"""
import sys
from math import atan2, cos, pi, radians, sin

import bpy
import numpy as np
from mathutils import Vector

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
import cast
import kit

OUT = "/tmp/avatars"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
ORDER = ["england", "france", "germany", "italy", "austria", "russia", "turkey"]


def stage(samples, size):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.6
    scene.render.use_persistent_data = True
    w = scene.world = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.74, 0.86, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55

    def light(kind, loc, target, energy, colour, size=1.0):
        d = bpy.data.lights.new("l", kind)
        d.energy, d.color = energy, colour
        if kind == "AREA":
            d.size = size
        else:
            d.angle = radians(size)
        o = bpy.data.objects.new("l", d)
        o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(o)

    light("SUN", (-4, -6, 6), (0, 0, 0), 3.0, (1, 0.86, 0.68), 4)
    light("AREA", (5, -4, 2.5), (0, 0, 1), 90, (0.75, 0.86, 1), 4)
    light("AREA", (0, 4.5, 4.5), (0, 0, 1), 160, (1, 0.9, 0.75), 4)


def floor_and_wall(width=9, back=2.2, wall="#d8cbb2"):
    f = kit.Figure("set")
    # plaster sweep
    prof = [(-12, 0), (back - 0.8, 0)] + [(back - 0.8 + 0.8 * sin(a), 0.8 - 0.8 * cos(a)) for a in np.linspace(0, pi / 2, 12)[1:]] + [(back, 7)]
    v = [(x, y, z) for y, z in prof for x in (-20, 20)]
    f.mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)], (wall, 0.95, 0.0))
    return f


def camera(loc, target, lens):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    o = bpy.data.objects.new("c", c)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)
    scene.camera = o


def save(name):
    scene.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    print("saved", name, flush=True)


def hide_below(f, z):
    """Cut a figure into a bust."""
    import bmesh

    for ob in f.groups.pop("hand", []):
        bpy.data.objects.remove(ob)
    for group, obs in f.groups.items():
        for ob in obs:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
            if group == "arm":  # a raised forearm would float
                for side in (1, -1):
                    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(side * 0.34, 0, 0), plane_no=(side, 0, 0), clear_outer=True)
            bm.to_mesh(ob.data)
            bm.free()


def lineup(silhouette=False):
    slots = [("england", -2.42), ("france", -1.68), ("germany", -0.86), ("russia", 0.04), ("italy", 0.96), ("austria", 1.74), ("turkey", 2.68)]
    mood = dict(england="smile", france="oo", germany="aa", italy="oh", austria="smile", russia="smile", turkey="aa")
    for n, x in slots:
        f = cast.CAST[n](mood[n])
        f.root.location = (x, 0.045 * x * x * -1 + 0.1, 0.0)
        f.root.rotation_euler = (0, 0, -x * 0.09)
        print(n, f.tris, flush=True)


def reshaper(neck, head, body, leg, slim):
    """Same character, other proportions: smaller head, longer legs, narrower build. Returns a point mover."""
    knee0, knee1 = 0.09, 0.60

    def move(z):
        return z * body + leg * min(1, max(0, (z - knee0) / (knee1 - knee0)))

    def collar(z):  # the collar follows the smaller head
        return 1 - (1 - head * 1.06) * min(1, max(0, (z - neck + 0.07) / 0.07)) if head < 0.94 else 1

    def point(p, in_head):
        x, y, z = p
        if in_head:
            return x * head, y * head, move(neck) + (z - neck) * head
        return x * body * slim * collar(z), y * body * slim * collar(z), move(z)

    return point


def reshape(f, *shape):
    point = reshaper(f.neck, *shape)
    if "hand" in f.groups:  # a sceptre reaching past the collar must not be pinched by it
        move = lambda p: (p[0] * shape[1] * shape[3], p[1] * shape[1] * shape[3], point((0, 0, p[2]), False)[2])
        for ob in f.groups["hand"]:
            for v in ob.data.vertices:
                v.co = move(v.co)
    for group, obs in f.groups.items():
        for ob in obs if group != "hand" else ():
            for v in ob.data.vertices:
                v.co = point(v.co, group == "head")


BUILDS = [("cartoon", 1, 1, 0, 1), ("between", 0.80, 1.07, 0.14, 0.95), ("human", 0.64, 1.10, 0.27, 0.86)]


def row(figs, gap):
    for i, f in enumerate(figs):
        f.root.location.x = (i - (len(figs) - 1) / 2) * gap


if __name__ == "__main__":
    shot = sys.argv[1]
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 0.4
    spp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    if shot == "lineup":
        stage(spp, (int(2400 * scale), int(1150 * scale)))
        floor_and_wall()
        lineup()
        camera((0.16, -9.6, 1.45), (0.16, 0, 0.96), 52)
        save(shot)
    elif shot in ("russians", "neighbours", "builds"):
        n = 2 if shot == "neighbours" else 3
        stage(spp, (int((1700 if n == 2 else 2200) * scale), int(1400 * scale)))
        floor_and_wall()
        if shot == "russians":
            figs = [cast.RUSSIANS[k](m) for k, m in (("tsar", "smile"), ("cossack", "aa"), ("mystic", "oh"))]
        elif shot == "neighbours":
            figs = [cast.italy("smile"), cast.turkey("aa")]
        else:
            figs = [cast.germany("smile") for _ in BUILDS]
            for f, b in zip(figs, BUILDS):
                reshape(f, *b[1:])
        print([f.tris for f in figs])
        row(figs, 1.12)
        top = 1.02 if shot == "builds" else 0.94
        camera((0.2, -8, 1.4), (0, 0, top), 80 if n == 3 else 86)
        save(shot)
    elif shot.startswith("1454"):  # the eight rulers of the Italy board: 1454, 1454_flat (outlines), 1454_faces or 1454_heads (no hats)
        import cast_1454

        order = ["venice", "milan", "florence", "papacy", "austria", "naples", "france", "turks"]
        only = sys.argv[4].split(",") if len(sys.argv) > 4 else order
        figs = [cast_1454.CAST[n]() for n in only]
        for f in figs:
            print(f.root.name, f.tris, flush=True)
            reshape(f, *BUILDS[1][1:])
            # a stooping man's head shrinks towards his neck, not towards the middle of his body
            off = BUILDS[1][2] * BUILDS[1][4] - BUILDS[1][1]
            for ob in f.groups["head"]:
                ob.location.y = f.head.neck_y * off
                if shot == "1454_heads" and ob["part"] == "hat":
                    ob.hide_render = True
            if shot in ("1454_faces", "1454_heads"):  # busts: no outstretched arms or cloaks
                for ob in f.groups.get("arm", []) + [o for o in f.groups["body"] if o["part"] == "cape"]:
                    ob.hide_render = True
            f.root.scale = [getattr(f, "size", 1.0)] * 3
            f.root.rotation_euler.y = radians(getattr(f, "lean", 0))
        if shot in ("1454_faces", "1454_heads"):
            stage(spp, (int(2400 * scale), int(1500 * scale)))
            floor_and_wall(back=9)
            for i, f in enumerate(figs):
                lift = f.neck * 1.07 + 0.14
                hide_below(f, lift - 0.10)
                f.root.scale, f.root.rotation_euler.y = (1, 1, 1), 0
                f.root.location = ((i % 4 - 1.5) * 0.92, 0, 5 - (i // 4) * 1.02 - lift)
            camera((0, -9, 4.78), (0, 0, 4.66), 86)
        else:
            stage(spp, (int((400 * len(figs) + 100) * scale), int(1150 * scale)))
            floor_and_wall()
            row(figs, 1.20)
            if shot == "1454_flat":
                black = bpy.data.materials.new("black")
                black.use_nodes = True
                out = black.node_tree.nodes["Material Output"]
                glow = black.node_tree.nodes.new("ShaderNodeEmission")
                glow.inputs[0].default_value = (0, 0, 0, 1)
                black.node_tree.links.new(glow.outputs[0], out.inputs[0])
                for f in figs:
                    for ob in (o for g in f.groups.values() for o in g):
                        ob.data.materials.clear()
                        ob.data.materials.append(black)
            wide = 1.20 * len(figs) + 0.50
            camera((0.14, -9.6, 1.5), (0.06, 0, 1.02), 36 * 9.6 / wide)
        save(shot)
    elif shot == "mix":  # the set for the extra maps: python render.py mix [scale] [samples] body-head-colour,...
        import cast_mix

        figs = [cast_mix.build(b, h, "#" + c, m) for (b, h, c), m in zip((q.split("-") for q in sys.argv[4].split(",")), ["smile", "aa", "smile", "oh", "smile", "ee"] * 3)]
        for f in figs:
            print(f.root.name, f.tris, flush=True)
            reshape(f, *BUILDS[1][1:])
        stage(spp, (int((400 * len(figs) + 100) * scale), int(1150 * scale)))
        floor_and_wall()
        row(figs, 1.20)
        camera((0.14, -9.6, 1.5), (0.06, 0, 1.02), 36 * 9.6 / (1.20 * len(figs) + 0.50))
        save(os.environ.get("NAME", shot))
    elif shot == "faces":
        stage(spp, (int(2400 * scale), int(1500 * scale)))
        floor_and_wall(back=9)
        for i, n in enumerate(ORDER):
            row, col = (0, i) if i < 4 else (1, i - 4)
            f = cast.CAST[n](sys.argv[4] if len(sys.argv) > 4 else ["smile", "oo", "aa", "oh", "ee", "smile", "aa"][i])
            neck = f.neck
            f.root.location = ((col - 1.5 + 0.5 * row) * 0.86, -row * 0.0, 5 - row * 0.98 - neck)
            hide_below(f, neck - 0.15)
        camera((0, -9, 4.85), (0, 0, 4.72), 88)
        save(shot)
    elif shot in cast.CAST:
        stage(spp, (int(1100 * abs(scale)), int(1500 * abs(scale))))
        floor_and_wall()
        f = cast.CAST[shot](sys.argv[4] if len(sys.argv) > 4 else "smile")
        print(shot, f.tris)
        if scale < 0:
            camera((0, -4.2, f.neck + 0.2), (0, 0, f.neck + 0.2), 260)
        else:
            camera((0.5, -4.2, 1.35), (0, 0, 0.93), 62)
        save(shot)
