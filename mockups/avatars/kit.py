"""Shape kit for the country avatars: blended blobs, swept tubes, lofted coats and patches that hug a surface.

Metres, z up, characters face -y. Everything ends up as plain low-poly meshes with one colour each.
"""
from math import cos, pi, sin

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes

DETAIL = 1.0  # rig.py lowers this to fit the headset budget


def fewer(count, least):
    return max(least, round(count * DETAIL)) if DETAIL < 1 else count


def material(hex_colour, rough=0.72, metal=0.0):
    key = f"{hex_colour}/{rough}/{metal}"
    if key not in bpy.data.materials:
        rgb = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        node = mat.node_tree.nodes["Principled BSDF"]
        node.inputs["Base Color"].default_value = (*lin, 1)
        node.inputs["Roughness"].default_value = rough
        node.inputs["Metallic"].default_value = metal
    return bpy.data.materials[key]


GOLD = ("#d9a441", 0.38, 0.45)


def mat_of(colour):
    return material(*colour) if isinstance(colour, tuple) else material(colour)


def spline(points, n):
    """Catmull-Rom through points (any dimension), n samples."""
    p = np.array(points, float)
    if len(p) == 2:
        t = np.linspace(0, 1, n)[:, None]
        return p[0] * (1 - t) + p[1] * t
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for u in np.linspace(0, len(p) - 3 - 1e-9, n):
        i = int(u)
        t = u - i
        a, b, c, d = p[i : i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out)


# --- signed distance blobs -------------------------------------------------------------

def ell(c, r):
    c, r = np.array(c, float), np.array(r, float)

    def f(X):
        q = (X - c) / r
        k0 = np.linalg.norm(q, axis=-1)
        k1 = np.linalg.norm(q / r, axis=-1)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-9)

    f.box = (c - r, c + r)
    return f


def cap(a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float)
    rb = ra if rb is None else rb

    def f(X):
        u = b - a
        t = np.clip(((X - a) @ u) / (u @ u), 0, 1)
        return np.linalg.norm(X - a - t[..., None] * u, axis=-1) - (ra + (rb - ra) * t)

    m = max(ra, rb)
    f.box = (np.minimum(a, b) - m, np.maximum(a, b) + m)
    return f


def blend(parts, k):
    def f(X):
        d = parts[0](X)
        for p in parts[1:]:
            q = p(X)
            h = np.clip(0.5 + 0.5 * (d - q) / k, 0, 1)
            d = d * (1 - h) + q * h - k * h * (1 - h)
        return d

    f.box = (np.min([p.box[0] for p in parts], 0) - k / 3, np.max([p.box[1] for p in parts], 0) + k / 3)
    return f


def carve(a, b, k=0.006):
    """a with b taken out."""

    def f(X):
        da, db = a(X), -b(X)
        h = np.clip(0.5 - 0.5 * (da - db) / k, 0, 1)
        return da * (1 - h) + db * h + k * h * (1 - h)

    f.box = a.box
    return f


def front_y(f, x, z, y0=-0.5, y1=0.0):
    """y where a ray from the front first meets the blob."""
    ys = np.linspace(y0, y1, 600)
    d = f(np.stack([np.full(600, x), ys, np.full(600, z)], -1))
    hit = np.argmax(d < 0)
    return ys[hit] if d[hit] < 0 else y1


class Figure:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.tris = 0
        self.groups = {}
        self.frame = Matrix()
        self.part = ""  # what is being built, so rig.py knows which bone moves it
        self.joints = {}

    def mesh(self, verts, faces, colour, smooth=True, group="body"):
        me = bpy.data.meshes.new("m")
        me.from_pydata([tuple(self.frame @ Vector(v)) for v in verts], [], [tuple(map(int, f)) for f in faces])
        me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
        me.materials.append(mat_of(colour))
        me.update()
        # solid shapes must face outwards: game engines do not draw the back of a triangle
        bm = bmesh.new()
        bm.from_mesh(me)
        if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("m", me)
        ob.parent = self.root
        ob["part"] = self.part
        bpy.context.scene.collection.objects.link(ob)
        self.tris += sum(len(p.vertices) - 2 for p in me.polygons)
        self.groups.setdefault(group, []).append(ob)
        return ob

    def blob(self, f, colour, tris, h=0.008, inside=None, inside_colour=None, group="body"):
        """Mesh a blob and thin it. Faces whose centre lies in `inside` get the second colour."""
        lo, hi = f.box[0] - 3 * h, f.box[1] + 3 * h
        axes = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]
        X = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
        v, fa, _, _ = marching_cubes(f(X).astype(np.float32), 0, spacing=(h,) * 3)
        me = bpy.data.meshes.new("t")
        me.from_pydata((v + lo).tolist(), [], fa[:, ::-1].tolist())
        tmp = bpy.data.objects.new("t", me)
        bpy.context.scene.collection.objects.link(tmp)
        mod = tmp.modifiers.new("d", "DECIMATE")
        tight = DETAIL if DETAIL < 0.8 and self.part != "face" else 1  # the face keeps its points: it has to talk
        mod.ratio = min(1, tris * tight / len(fa))
        thin = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp)
        bm = bmesh.new()
        bm.from_mesh(thin)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(thin)
        bm.free()
        ob = self.mesh([p.co for p in thin.vertices], [p.vertices for p in thin.polygons], colour, group=group)
        if inside:
            ob.data.materials.append(mat_of(inside_colour))
            inv = self.frame.inverted()
            centres = np.array([inv @ p.center for p in ob.data.polygons])
            ob.data.polygons.foreach_set("material_index", (inside(centres) < 0.002).astype(np.int32))
        return ob

    def tube(self, points, radii, colour, n=14, sides=8, flat=1.0, up=(0, 0, 1), group="body", least=4):
        """Sweep a round (or flattened) section along a smooth line; radii are spread evenly over it."""
        n, sides = fewer(n, min(n, least)), fewer(sides, min(sides, 5))
        P = spline(points, n)
        R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        verts, faces = [], []
        side = np.cross(T[0], up)
        if np.linalg.norm(side) < 1e-3:
            side = np.cross(T[0], (1, 0, 0))
        for i in range(n):
            side = side - T[i] * (side @ T[i])
            side /= np.linalg.norm(side)
            other = np.cross(side, T[i])
            for j in range(sides):
                a = 2 * pi * j / sides
                verts.append(P[i] + R[i] * (cos(a) * side + flat * sin(a) * other))
        for i in range(n - 1):
            for j in range(sides):
                a, b = i * sides + j, i * sides + (j + 1) % sides
                faces.append((a, b, b + sides, a + sides))
        for end, tip in ((0, -1), (n - 1, 1)):
            verts.append(P[end] + T[end] * tip * R[end] * 0.55)
            c = len(verts) - 1
            for j in range(sides):
                a, b = end * sides + j, end * sides + (j + 1) % sides
                faces.append((c, b, a) if tip < 0 else (c, a, b))
        return self.mesh(verts, faces, colour, group=group)

    def loft(self, rings, colour, n=14, seg=26, folds=0, fold_depth=0.0, square=0.0, bend=None, group="body", least=6):
        """Stack of ovals: rings are (z, half width, half depth, y shift). `folds` ripples the lower half."""
        n, seg = fewer(n, min(n, least)), fewer(seg, 14)
        S = spline(rings, n)
        verts, faces = [], []
        for i, (z, rx, ry, y) in enumerate(S):
            t = 1 - i / (n - 1)
            for j in range(seg):
                a = 2 * pi * j / seg
                c, s = cos(a), sin(a)
                q = (abs(c) ** (2 + 4 * square) + abs(s) ** (2 + 4 * square)) ** (-1 / (2 + 4 * square))
                w = q * (1 + fold_depth * max(0, t * 1.6 - 0.6) * cos(folds * a))
                v = np.array([rx * c * w, y + ry * s * w, z])
                verts.append(bend(v) if bend else v)
        for i in range(n - 1):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                faces.append((a, b, b + seg, a + seg))
        faces.append(tuple(range(seg))[::-1])
        faces.append(tuple(range((n - 1) * seg, n * seg)))
        ob = self.mesh(verts, faces, colour, group=group)
        # flat ends keep a crisp edge
        for p in list(ob.data.polygons)[-2:]:
            p.use_smooth = False
        ob.data.set_sharp_from_angle(angle=1.1)
        return ob

    def hug(self, *objects):
        """Remember a surface that ribbons, patches and buttons are laid on."""
        V, F = [], []
        for ob in objects:
            b = len(V)
            V += [v.co.copy() for v in ob.data.vertices]
            F += [tuple(b + i for i in p.vertices) for p in ob.data.polygons]
        self.tree = BVHTree.FromPolygons(V, F)

    def on(self, deg, z, lift=0.0, y=0.0):
        """Point on the remembered surface; 0 degrees is the front, positive is screen right."""
        a = deg * pi / 180
        out = Vector((sin(a), -cos(a), 0))
        start = Vector((0, y, z))
        hit = self.tree.ray_cast(start + out * 2, -out, 3)
        if hit[0] is None:
            return start + out * 0.1, out
        return hit[0] + hit[1] * lift, hit[1]

    def patch(self, z0, z1, left, right, colour, rows=12, cols=8, lift=0.008, group="body"):
        """Cloth panel between two edges given as degrees for t from 0 (bottom) to 1 (top)."""
        verts, faces = [], []
        for i in range(rows):
            t = i / (rows - 1)
            z = z0 + (z1 - z0) * t
            a, b = left(t), right(t)
            for j in range(cols):
                s = j / (cols - 1)
                edge = 0.0 if j in (0, cols - 1) or i in (0, rows - 1) else lift
                verts.append(self.on(a + (b - a) * s, z, edge if edge else -0.004)[0])
        for i in range(rows - 1):
            for j in range(cols - 1):
                a = i * cols + j
                faces.append((a, a + 1, a + 1 + cols, a + cols))
        return self.mesh(verts, faces, colour, group=group)

    def band(self, path, width, colour, n=24, lift=0.010, thick=0.35, sides=6, group="body"):
        """Flat ribbon over the surface through (degrees, z) points."""
        P = spline(path, n)
        pts, nor = zip(*[self.on(a, z, lift * 0.4) for a, z in P])
        pts = np.array(pts)
        T = np.gradient(pts, axis=0)
        verts, faces = [], []
        for i in range(n):
            t = Vector(T[i]).normalized()
            w = t.cross(nor[i]).normalized()
            m = nor[i]
            p = Vector(pts[i])
            verts += [p - w * width - m * lift, p - w * width * 0.86 + m * lift, p + w * width * 0.86 + m * lift, p + w * width - m * lift]
        for i in range(n - 1):
            for j in range(3):
                a = i * 4 + j
                faces.append((a, a + 1, a + 5, a + 4))
        return self.mesh(verts, faces, colour, group=group)

    def ball(self, c, r, colour, seg=9, rings=5, group="body"):
        r = (r,) * 3 if np.isscalar(r) else r
        if not self.part.startswith("pupil"):
            seg, rings = fewer(seg, 6), fewer(rings, 4)
        verts = [(c[0], c[1], c[2] - r[2])]
        for i in range(1, rings):
            b = -pi / 2 + pi * i / rings
            for j in range(seg):
                a = 2 * pi * j / seg
                verts.append((c[0] + r[0] * cos(b) * cos(a), c[1] + r[1] * cos(b) * sin(a), c[2] + r[2] * sin(b)))
        verts.append((c[0], c[1], c[2] + r[2]))
        faces = [(0, 1 + (j + 1) % seg, 1 + j) for j in range(seg)]
        for i in range(rings - 2):
            for j in range(seg):
                a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
                faces.append((a, b, b + seg, a + seg))
        top = len(verts) - 1
        faces += [(top, top - seg + j, top - seg + (j + 1) % seg) for j in range(seg)]
        return self.mesh(verts, faces, colour, group=group)

    def button(self, deg, z, r=0.013, colour=GOLD):
        p, n = self.on(deg, z, 0.004)
        self.ball(p, (r, r * 0.7, r), colour, 8, 5)

    def ring(self, c, rx, rz, r, colour, tilt=0.0, n=28, sides=6, group="body"):
        """Closed hoop facing the front."""
        pts = [Vector(c) + Vector((rx * cos(a), tilt * sin(a), rz * sin(a))) for a in np.linspace(0, 2 * pi, n)]
        return self.tube(pts, [r], colour, n=n, sides=sides, up=(0, 1, 0), group=group)


def hand(fig, wrist, along, palm, colour, pose="relax", side=1):
    """Hand at `wrist`, fingers running `along`, palm facing `palm`; side 1 puts the thumb on +x of the local frame."""
    y = Vector(along).normalized()
    z = Vector(palm)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = Vector(wrist)
    parts = [ell((0, 0.045, 0), (0.045, 0.052, 0.026))]
    fingers = {}
    curl = {"rest": 0.10, "relax": 0.45, "open": 0.05, "fist": 1.5, "pinch": 0.0}[pose]
    for i in range(4):
        bx = (-0.031 + 0.0207 * i) * side
        a = np.array([bx, 0.080 - 0.004 * abs(i - 1.6), 0.0])
        ln = 0.036 if i in (1, 2) else 0.030
        if pose == "pinch":
            b = a * [0.62, 1, 1] + [0, 0.032, 0.010]
            c = np.array([bx * 0.22, 0.143, 0.030])
        else:
            spread = 0.30 * (i - 1.5) * side * (1 if pose == "open" else 0.3)
            d1 = np.array([sin(spread) * cos(curl), cos(curl) * cos(spread), sin(curl)])
            d2 = np.array([sin(spread) * cos(2 * curl), cos(2 * curl), sin(2 * curl)])
            b = a + d1 * ln
            c = b + d2 * ln * 0.85
        parts += [cap(a, b, 0.0138, 0.013), cap(b, c, 0.013, 0.0115)]
        fingers[("Little", "Ring", "Middle", "Index")[i]] = (a, b, c)
    base = np.array([0.030 * side, 0.025, 0.006])
    if pose == "pinch":
        thumb = [base, np.array([0.034 * side, 0.080, 0.030]), np.array([0.006 * side, 0.136, 0.038])]
    elif pose == "fist":
        thumb = [base, np.array([0.050 * side, 0.060, 0.026]), np.array([0.020 * side, 0.082, 0.044])]
    else:
        thumb = [base, np.array([0.058 * side, 0.052, 0.012]), np.array([0.072 * side, 0.086, 0.016])]
    parts += [cap(thumb[0], thumb[1], 0.018, 0.015), cap(thumb[1], thumb[2], 0.015, 0.012)]
    fingers["Thumb"] = tuple(thumb)
    fig.joints[fig.part] = {f: [np.array(M @ Vector(p)) for p in q] for f, q in fingers.items()}
    old, fig.frame = fig.frame, fig.frame @ M
    fig.blob(blend(parts, 0.010), colour, 330, h=0.0045, group="hand")
    fig.frame = old
