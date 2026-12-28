"""Turn a character into a working avatar: one mesh, one material, a humanoid skeleton, mouth shapes and a blink.

python rig.py germany <output folder>   -> <name>.fbx (Unity, VRChat), <name>.glb (browser), <name>_colours.png
"""
import json
import os
import sys
from math import pi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import kit

BUILD = "between"  # Sean's pick, 2026-12-27
BUDGET = 10000  # VRChat's limit for "Good" on Quest
# mouth shape: half width, height open, smile, pucker. The names are the ones VRChat's auto-detect looks for.
VISEMES = dict(
    PP=(0.044, 0.001, 0.4, 0.4), FF=(0.050, 0.013, 0.8, 0.0), TH=(0.052, 0.026, 0.8, 0.0), DD=(0.053, 0.032, 0.9, 0.0),
    kk=(0.050, 0.038, 0.8, 0.0), CH=(0.036, 0.036, 0.2, 1.1), SS=(0.062, 0.021, 1.4, 0.0), nn=(0.051, 0.027, 0.9, 0.0),
    RR=(0.038, 0.031, 0.2, 0.8), aa=(0.058, 0.084, 0.6, 0.0), E=(0.067, 0.050, 1.3, 0.0), ih=(0.071, 0.034, 1.7, 0.0),
    oh=(0.039, 0.064, 0.0, 1.0), ou=(0.023, 0.029, 0.0, 1.7))
REST = (0.048, 0.003, 0.9, 0.0)
SMILE = (0.070, 0.006, 2.5, 0.0)
OPEN = (0.058, 0.080, 0.6, 0.0)  # what cast.py builds as "aa"; every other shape is bent from it


def ramp(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- mouth shapes -------------------------------------------------------------------------

class Mouth:
    """Bends head points from the open mouth the head was built with to any other mouth."""

    def __init__(self, cast, build):
        self.build, self.cast, self.bare = build, cast, {}

    def surface(self, shape):
        """The face without a mouth, with the jaw where this shape puts it. (blob, mouth height, y of the lips)"""
        if shape not in self.bare:
            self.cast.MOUTHS["probe"] = shape
            head = self.build("probe").head
            self.bare[shape] = (head.bare, head.mouth_z, head.ym)
        return self.bare[shape]

    def bend(self, P, part, shape):
        w0, h0, s0, _ = OPEN
        w1, h1, s1, pucker = shape
        b0, z0, y0 = self.surface(OPEN)
        b1, z1, y1 = self.surface(shape)
        h0, h1 = h0 / 2 + 0.002, h1 / 2 + 0.002
        curve = lambda s, x: s * 2.2 * x * x - s * 0.002
        x, y, z = P.T
        u, v = x / w0, (z - z0 - curve(s0, x)) / h0
        rho, a = np.hypot(u, v), np.arctan2(v, u)

        def lip(w, h, s, zm):
            lx = w * np.cos(a)
            return lx, zm + h * np.sin(a) + curve(s, lx)

        lx0, lz0 = lip(w0, h0, s0, z0)
        lx1, lz1 = lip(w1, h1, s1, z1)
        away = np.hypot(x - lx0, z - lz0) * (rho > 1)
        near = 1 - ramp(0.004, 0.070, away)
        fall = (OPEN[1] - shape[1]) * 0.42  # the jaw closes by this much
        jaw = ramp(0.125, 0.050, z)
        Q = P.copy()
        out_x = x + (lx1 - lx0) * near
        out_z = z + (lz1 - lz0) * near + fall * jaw * (1 - near)
        if part == "moustache":
            lift = np.maximum(0, lz1 - lz0) * near * 0.5 + (lz1 - lz0) * near * 0.25
            Q[:, 2] = z + lift
            return Q
        if part == "strap":
            Q[:, 2] = z + fall * jaw
            return Q
        inside = (rho < 1) & (part in ("face", "teeth", "tongue"))
        in_x = u * w1
        in_z = z1 + v * h1 + curve(s1, in_x)
        Q[:, 0] = np.where(inside, in_x, out_x)
        Q[:, 2] = np.where(inside, in_z, out_z)
        front = (y < -0.03) & (z < 0.175)
        if part in ("teeth", "tongue"):
            Q[:, 1] = y + (y1 - y0)
            if part == "tongue" and shape == VISEMES["TH"]:
                Q[:, 1] -= 0.022
            return Q
        # keep each point at its old distance from the face while the jaw moves under it
        keep = b0(P)
        for _ in range(4):
            d = b1(Q)
            step = np.where(front & ~inside, d - keep, 0)
            Q[:, 1] += np.clip(step, -0.02, 0.02)
        Q[:, 1] = np.where(inside, y + (y1 - y0), Q[:, 1])
        Q[:, 1] -= 0.012 * pucker * near * front
        return Q


# --- skeleton -----------------------------------------------------------------------------

def skeleton(f, move):
    """Bone name -> (parent, head, tail), already in the final proportions."""
    B = {}
    body = lambda p: Vector(move(p, False))
    head = lambda p: Vector(move(p, True))
    n, ahead = f.neck, f.head.neck_y
    low = f.joints["LegLeft"][0][2] + 0.065
    waist, ribs = low + 0.19 * (n - low), low + 0.46 * (n - low)
    B["Hips"] = (None, body((0, 0, low)), body((0, 0, waist)))
    B["Spine"] = ("Hips", body((0, 0, waist)), body((0, 0, ribs)))
    B["Chest"] = ("Spine", body((0, 0, ribs)), body((0, 0, n - 0.045)))
    B["Neck"] = ("Chest", body((0, 0.004, n - 0.045)), head((0, ahead, n + 0.020)))
    B["Head"] = ("Neck", head((0, ahead, n + 0.020)), head((0, ahead, n + 0.400)))
    for s in ("Left", "Right"):
        k = 1 if s == "Left" else -1
        eye = np.array(f.joints["Eye" + s]) + [0, ahead, n]
        B[s + "Eye"] = ("Head", head(eye), head(eye + [0, 0, 0.05]))
        S, E, W = f.joints["Arm" + s]
        B[s + "Shoulder"] = ("Chest", body((k * 0.050, 0, S[2] + 0.01)), body(S))
        B[s + "UpperArm"] = (s + "Shoulder", body(S), body(E))
        B[s + "LowerArm"] = (s + "UpperArm", body(E), body(W))
        B[s + "Hand"] = (s + "LowerArm", body(W), body(W + [k * 0.075, 0, 0]))
        for finger, (a, b, c) in f.joints["hand" + s].items():
            B[f"{s}{finger}Proximal"] = (s + "Hand", body(a), body(b))
            B[f"{s}{finger}Intermediate"] = (f"{s}{finger}Proximal", body(b), body(c))
        hip, knee, ankle, toe = f.joints["Leg" + s]
        B[s + "UpperLeg"] = ("Hips", body(hip), body(knee))
        B[s + "LowerLeg"] = (s + "UpperLeg", body(knee), body(ankle))
        B[s + "Foot"] = (s + "LowerLeg", body(ankle), body(toe))
    return B


def segment_distance(P, a, b):
    a, b = np.array(a), np.array(b)
    t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * (b - a), axis=1)


def weights(part, group, P, B):
    """Bone name -> weight per point."""
    one = np.ones(len(P))
    x, y, z = P.T
    at = lambda bone: B[bone][1]
    if part.startswith("pupil"):
        return {part[5:] + "Eye": one}
    if part == "neck":
        t = ramp(at("Neck").z, at("Head").z + 0.02, z)
        return {"Head": t, "Neck": 1 - t}
    if group == "head":
        return {"Head": one}
    if part in ("belt", "back"):  # worn things do not bend
        return {"Hips" if part == "belt" else "Chest": one}
    for s in ("Left", "Right"):
        k = 1 if s == "Left" else -1
        if part == "sleeve" + s:
            sx = k * x
            up = ramp(k * at(s + "UpperArm").x - 0.045, k * at(s + "UpperArm").x + 0.045, sx)
            low = ramp(k * at(s + "LowerArm").x - 0.035, k * at(s + "LowerArm").x + 0.035, sx)
            hand = ramp(k * at(s + "Hand").x - 0.010, k * at(s + "Hand").x + 0.030, sx)
            return {s + "Shoulder": 1 - up, s + "UpperArm": up * (1 - low), s + "LowerArm": low * (1 - hand), s + "Hand": hand}
        if part == "hand" + s:
            bones = [b for b in B if b.startswith(s) and ("Proximal" in b or "Intermediate" in b)]
            wrist, palm = at(s + "Hand"), B[s + "Hand"][2]
            D = np.stack([np.maximum(0, segment_distance(P, wrist, palm) - 0.022)] + [segment_distance(P, *B[b][1:]) for b in bones], 1)
            W = 1 / (D + 0.003) ** 5
            W[k * x < k * wrist.x, 1:] = 0
            names = [s + "Hand"] + bones
            keep = np.argsort(-W, 1)[:, :3]
            mask = np.zeros_like(W)
            np.put_along_axis(mask, keep, 1, 1)
            W = W * mask
            W /= W.sum(1, keepdims=True)
            cuff = ramp(k * wrist.x + 0.012, k * wrist.x - 0.020, k * x)
            out = {b: W[:, i] * (1 - cuff) for i, b in enumerate(names)}
            out[s + "LowerArm"] = cuff
            return out
        if part == "leg" + s:
            knee, ankle = at(s + "LowerLeg").z, at(s + "Foot").z
            low, foot = ramp(knee + 0.045, knee - 0.045, z), ramp(ankle + 0.030, ankle - 0.015, z)
            hip = ramp(at(s + "UpperLeg").z - 0.06, at(s + "UpperLeg").z + 0.04, z)
            return {"Hips": hip, s + "UpperLeg": (1 - hip) * (1 - low), s + "LowerLeg": low * (1 - foot), s + "Foot": foot}
    # coat and everything on it: hips, spine, chest, with the skirt following the legs a little
    spine = ramp(at("Hips").z + 0.02, at("Spine").z + 0.08, z)
    chest = ramp(at("Spine").z + 0.03, at("Chest").z + 0.06, z)
    neck = ramp(at("Neck").z, at("Neck").z + 0.05, z) * 0.6
    skirt = ramp(at("LeftUpperLeg").z + 0.02, at("LeftUpperLeg").z - 0.22, z) * 0.75
    if part == "cape":
        skirt = skirt * 0
    left = ramp(-0.09, 0.09, x)
    hips = 1 - spine
    knee = at("LeftLowerLeg").z
    shin = ramp(knee + 0.06, knee - 0.06, z)  # only a floor-length coat gets this far
    return {"Hips": hips * (1 - skirt), "LeftUpperLeg": hips * skirt * left * (1 - shin), "RightUpperLeg": hips * skirt * (1 - left) * (1 - shin),
            "LeftLowerLeg": hips * skirt * left * shin, "RightLowerLeg": hips * skirt * (1 - left) * shin,
            "Spine": spine * (1 - chest), "Chest": spine * chest * (1 - neck), "Neck": spine * chest * neck}


# --- everything together ------------------------------------------------------------------

def shade(P, N, F):
    """How open each point is to the light, from 0.5 (tucked away) to 1."""
    tree = BVHTree.FromPolygons(P.tolist(), F.tolist())
    i = np.arange(64) + 0.5
    c, a = 1 - 2 * i / 64, i * 2.399963
    D = np.stack([np.sqrt(1 - c * c) * np.cos(a), np.sqrt(1 - c * c) * np.sin(a), c], 1)
    out = np.empty(len(P))
    for j, (p, n) in enumerate(zip(P, N)):
        facing = D @ n
        o = Vector(p + n * 0.006)
        free = sum(f for d, f in zip(D, facing) if f > 0.05 and tree.ray_cast(o, Vector(d), 0.35)[0] is None)
        out[j] = free / facing[facing > 0.05].sum()
    return 0.5 + 0.5 * np.clip(out * 1.15, 0, 1)


def most(w, limit=4):
    """Keep the four strongest bones of every point; headsets read no more."""
    W = np.stack(list(w.values()), 1)
    W = np.where(np.argsort(np.argsort(-W, 1), 1) < limit, W, 0)
    return {b: W[:, i] for i, b in enumerate(w)}


def size(name, detail, half=None):
    import cast
    import cast_1454  # adds the Italy board's eight

    kit.DETAIL = detail
    f = cast.CAST[name]("aa")
    n = f.tris if half is None else sum(len(p.vertices) - 2 for g, obs in f.groups.items() if (g == "head") == (half == "head") for ob in obs for p in ob.data.polygons)
    for obs in f.groups.values():
        for ob in obs:
            bpy.data.objects.remove(ob)
    return n


def assemble(name, half=None, budget=BUDGET):
    import cast
    import cast_1454
    from render import BUILDS, reshaper

    cast.FOR_RIG = True
    cast.MOUTHS["aa"] = OPEN
    detail = next(d for d in np.arange(0.94, 0.40, -0.04) if size(name, d, half) <= budget)
    kit.DETAIL = detail
    print(f"{name}: detail {detail:.2f}")
    f = cast.CAST[name]("aa")
    mouth = Mouth(cast, cast.CAST[name])
    shape = next(b[1:] for b in BUILDS if b[0] == BUILD)
    bend, own, ahead = reshaper(f.neck, *shape), getattr(f, "size", 1.0), f.head.neck_y
    head, trunk, _, slim = shape

    def move(p, in_head, arm=False):
        """Final place of a point: in-between proportions, a head that shrinks towards its own neck, his own height."""
        q = np.array(bend(p, in_head))
        if in_head:
            q[1] += ahead * (trunk * slim - head)
        elif arm:  # wide sleeves are not pinched by the collar
            q[:2] = np.array(p[:2]) * trunk * slim
        return q * own

    B = skeleton(f, move)

    keys = {"vrc.v_" + v.lower(): s for v, s in VISEMES.items()}
    keys["Smile"] = SMILE
    V, F, C, SEG, PARTS, W = [], [], [], [], [], []
    K = {k: [] for k in [*keys, "Blink"]}
    base = 0
    for group, obs in f.groups.items():
        for ob in obs:
            part = ob["part"]
            P = np.array([v.co for v in ob.data.vertices])
            local = P - [0, ahead, f.neck]
            talks = part in ("face", "lip", "teeth", "tongue", "moustache", "strap", "beard")
            rest = mouth.bend(local, part, REST) if talks else local
            put = lambda q: np.array([move(p, group == "head", group in ("arm", "hand")) for p in q + [0, ahead, f.neck]])
            R = put(rest)
            V.append(R)
            for key in K:
                q = rest
                if talks and key in keys:
                    q = mouth.bend(local, part, keys[key])
                if part == "lid" and key == "Blink":
                    q = np.array(ob["shut"]).reshape(-1, 3) - [0, ahead, f.neck]
                K[key].append(put(q) if q is not rest else R)
            W.append({b: w for b, w in weights(part, group, R, B).items()})
            me = ob.data
            me.calc_loop_triangles()
            for t in me.loop_triangles:
                F.append([base + i for i in t.vertices])
                C.append(me.materials[t.material_index].name)
            SEG.append(len(P))
            PARTS.append(part)
            base += len(P)
    V, F = np.concatenate(V), np.array(F)
    K = {k: np.concatenate(q) for k, q in K.items()}
    return f, B, V, F, C, SEG, PARTS, W, K


def build(name, out, half=None, budget=BUDGET, paint=None):
    """half: keep only the "head" or the "body" of him (mix_rig.py puts them together again)."""
    f, B, V, F, C, SEG, PARTS, W, K = assemble(name, half, budget)
    tint = paint(f) if paint else None
    # a towel comes off in the water: its triangles go last, so the browser can simply stop drawing before them
    loose = np.repeat([p == "towel" for p in PARTS], SEG)[F[:, 0]]
    order = np.argsort(loose, kind="stable")
    F, C, towel = F[order], [C[i] for i in order], int(loose.sum())
    where = [g for g, obs in f.groups.items() for _ in obs]
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)

    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.set_sharp_from_angle(angle=1.1)
    me.update()
    normals = np.array([v.normal for v in me.vertices])
    light = shade(V, normals, F)
    if towel:  # and the skin under it is as bright as the rest
        under = shade(V, normals, F[:-towel])
        off = np.ones(len(V), bool)
        off[F[-towel:].ravel()] = False
        light = np.where(off, under, light)
    start = 0
    for part, n in zip(PARTS, SEG):  # a lid sits tucked away when open but in full light when shut
        if part == "lid":
            light[start : start + n] = 0.96
        start += n

    if half:  # the light above was worked out on the whole man
        mine = [(g == "head") == (half == "head") for g in where]
        point = np.repeat(mine, SEG)
        tri = point[F[:, 0]]
        F, C = (np.cumsum(point) - 1)[F[tri]], [c for c, k in zip(C, tri) if k]
        V, light, normals, K = V[point], light[point], normals[point], {k: q[point] for k, q in K.items()} if half == "head" else {}
        SEG, W = [n for n, k in zip(SEG, mine) if k], [w for w, k in zip(W, mine) if k]
        me = bpy.data.meshes.new(name)
        me.from_pydata(V.tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(F))
        me.set_sharp_from_angle(angle=1.1)
        me.update()

    # one small picture: a column per colour, darker towards the bottom
    names = sorted(set(C))
    cell, high = 8, 32
    side = 256
    img = bpy.data.images.new(name + "_colours", side, high)
    px = np.ones((high, side, 4), np.float32)
    lin = {}
    for i, c in enumerate(names):
        lin[c] = np.array(bpy.data.materials[c].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3])
        for r in range(high):
            v = lin[c] * (r + 0.5) / high
            px[r, i * cell : (i + 1) * cell, :3] = np.where(v < 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(out, name + "_colours.png")
    img.file_format = "PNG"
    img.save()

    uv = me.uv_layers.new(name="UVMap")
    ink = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        c = C[p.index]
        for li in p.loop_indices:
            s = light[me.loops[li].vertex_index]
            uv.data[li].uv = ((names.index(c) + 0.5) * cell / side, np.clip(s, 0.5 / high, 1 - 0.5 / high))
            ink.data[li].color = (names.index(c) / 255, s, 0, 1) if tint else (*(lin[c] * s), 1)

    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Roughness"].default_value = 0.75
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs[0], node.inputs["Base Color"])
    me.materials.append(mat)
    body = bpy.data.objects.new("Body", me)
    if tint:
        body["inks"] = json.dumps([tint[c] for c in names])
    if towel:
        body["towel"] = towel
    bpy.context.scene.collection.objects.link(body)

    arm = bpy.data.armatures.new("Armature")
    rig = bpy.data.objects.new("Armature", arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for b, (parent, h, t) in B.items():
        e = arm.edit_bones.new(b)
        e.head, e.tail = h, t
        if parent:
            e.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")

    start = 0
    groups = {b: body.vertex_groups.new(name=b) for b in B}
    for n, w in zip(SEG, W):
        w = most(w)
        total = sum(w.values())
        for b, q in w.items():
            for i in np.nonzero(q / total > 0.004)[0]:
                groups[b].add([int(start + i)], float(q[i] / total[i]), "REPLACE")
        start += n
    body.parent = rig
    body.modifiers.new("Armature", "ARMATURE").object = rig

    body.shape_key_add(name="Basis")
    # Unity throws away a shape that moves nothing, so silence moves one hidden point by a hair
    quiet = V.copy()
    quiet[0, 2] += 0.00005
    for key, P in ({"vrc.v_sil": quiet, **K} if K else {}).items():
        sk = body.shape_key_add(name=key)
        sk.data.foreach_set("co", P.ravel().astype(np.float32))
        sk.value = 0
    return body, rig


def export(name, out, unity=True):
    path = os.path.join(out, name)
    if unity:
        bpy.ops.export_scene.fbx(filepath=path + ".fbx", object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False, path_mode="COPY", embed_textures=True,
                                 apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", colors_type="NONE")
    # the browser copy carries its colours on the points, so there is no picture to load
    mat = bpy.data.materials[name]
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    attr = nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Color"
    links.new(attr.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
    bpy.ops.export_scene.gltf(filepath=path + ".glb", export_format="GLB", export_animations=False, export_morph_normal=False, export_try_sparse_sk=True, export_texcoords=False, export_extras=True)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    who, where = sys.argv[1], sys.argv[2]
    os.makedirs(where, exist_ok=True)
    body, rig = build(who, where)
    tris = len(body.data.polygons)
    bones = max(len(v.groups) for v in body.data.vertices)
    print(f"{who}: {tris} triangles, {len(body.data.vertices)} points, {len(rig.data.bones)} bones, at most {bones} bones per point, {len(body.data.shape_keys.key_blocks) - 1} shapes")
    assert tris <= BUDGET, "over the Quest budget"
    assert bones <= 4 and len(body.data.materials) == 1
    export(who, where)
