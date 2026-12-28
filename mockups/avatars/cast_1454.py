"""The eight rulers of the Italy board, 1454, in the same style as the seven of 1901. Rough figures for judging looks.

Sean, 28 December: easy to tell apart comes before period accuracy. So each man has his own height, build, posture, face
and one big prop, and must be recognisable as a black shape and from the face without the hat.

Later the same day he freed the choice of men: the board only names powers, so the characters may be anyone. Main colour =
the villa's Italy board. The strictly historical round is in git before this change.
"""
from math import cos, pi, radians, sin

import numpy as np
from mathutils import Euler, Matrix, Vector

import cast
from cast import BRASS, CREAM, INK, MOUTHS, WHITE, Head, arm, beard, legs, mix, side_of
from kit import Figure, ell, spline

# The same eight as the map and the pieces, picked by measuring every pair as red-blind and green-blind people see them
# (Sean is one of them): light against dark first, hue second. Change them everywhere or nowhere.
BOARD = dict(venice="#ffdb2e", milan="#5a9c0a", florence="#9e0f0f", papacy="#fbf8ee",
             naples="#4a0d66", france="#3d84f7", austria="#171a1a", turks="#10bcc9")
STEEL = ("#aeb4ba", 0.30, 0.55)
SABLE = "#5a4132"
MOUTHS.update(sad=(0.050, 0.008, -2.4, 0.0), smirk=(0.060, 0.010, 1.8, 0.0))


def shoes(f, colour, x=0.075, y=-0.150, spread=0.02):
    """Toes under a long gown, with short hidden legs."""
    legs(f, colour, colour, top=0.40, spread=x, r=(0.060, 0.055, 0.050), turn=spread * 10)
    for s in (1, -1):
        f.part = "leg" + side_of(s)
        f.ball((s * (x + spread), y, 0.036), (0.050, 0.075, 0.034), colour, 12, 6)
    f.part = ""


def fur_collar(f, z, rx, ry, r, colour, y=0.0, gap=0, dip=0.030):
    ring = [(rx * sin(a), y - ry * cos(a), z - dip * cos(a)) for a in np.linspace(radians(gap), radians(360 - gap), 17)]
    f.tube(ring, [r], colour, n=28, sides=9)


def bell(f, E, W, r0, r1, colour, lining):
    """Wide hanging sleeve from the elbow to the wrist."""
    E, W = np.array(E, float), np.array(W, float)
    f.part = "sleeve" + side_of(E[0])
    f.tube([E, E * 0.5 + W * 0.5 - [0, 0, 0.010], W - (W - E) * 0.08 - [0, 0, 0.022]], [r0, (r0 + r1) / 2, r1], colour, n=7, sides=14, flat=0.8, group="arm")
    d = (W - E) * 0.02
    f.tube([W - (W - E) * 0.09 - [0, 0, 0.022], W - (W - E) * 0.05 - [0, 0, 0.022] + d], [r1 * 1.06, r1 * 1.05], lining, n=3, sides=14, flat=0.8, group="arm")
    f.part = ""


def box(f, centre, size, turn, colour, group="hand"):
    M = Matrix.Translation(centre) @ Euler([radians(a) for a in turn]).to_matrix().to_4x4()
    v = [M @ Vector([k * s / 2 for k, s in zip(c, size)]) for c in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    f.mesh(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], colour, smooth=False, group=group)


def bob(f, colour, low, wide=0.196, back=0.175, open_at=62, fringe=None, flare=1.0):
    """Hair hanging straight round the back and sides of the head down to `low`."""
    verts, faces, rows, cols = [], [], 11, 29
    for shell in (0.0, 0.026):
        for i in range(rows):
            t = i / (rows - 1)
            z = 0.395 + (low - 0.395) * t
            grow = 0.90 + 0.12 * min(1, t * 3) + (flare - 1) * t
            curl = -0.030 * max(0, t - 0.82) / 0.18
            for j in range(cols):
                a = radians(open_at + (360 - 2 * open_at) * j / (cols - 1))
                w = 1 + 0.018 * cos(a * 11) * t
                verts.append(((wide * grow * w + curl - shell) * sin(a), 0.008 - (back * grow * w + curl - shell) * cos(a), z))
    k = rows * cols
    for i in range(rows - 1):
        for j in range(cols - 1):
            q = i * cols + j
            faces += [(q, q + cols, q + cols + 1, q + 1), (k + q, k + q + 1, k + q + cols + 1, k + q + cols)]
    rim = list(range(cols)) + [i * cols + cols - 1 for i in range(1, rows)] + [k - 1 - j for j in range(1, cols)] + [i * cols for i in range(rows - 2, 0, -1)]
    faces += [(q, n, k + n, k + q) for q, n in zip(rim, rim[1:] + rim[:1])]
    f.mesh(verts, faces, colour, group="head")
    f.loft([(0.335, 0.186, 0.176, 0.006), (0.40, 0.165, 0.158, 0.006), (0.436, 0.085, 0.080, 0.006)], colour, n=6, group="head")
    if fringe:
        H = f.head
        pts = [H.at(x, fringe + 0.10 * x * x, 0.008) for x in np.linspace(-0.150, 0.150, 9)]
        f.tube(pts, [0.026], colour, n=18, sides=8, flat=0.6, up=(0, 1, 0), group="head")


def spot(f, deg, z, r, colour, lift=0.004):
    """Round flat pattern woven into the cloth."""
    wide = f.on(deg, z)[0].xy.length
    turn = lambda k: r * cos(2 * pi * k / 12) / wide * 57.3
    verts = [f.on(deg, z, lift)[0]] + [f.on(deg + turn(k), z + r * sin(2 * pi * k / 12), lift)[0] for k in range(12)]
    f.mesh(verts, [(0, 1 + k, 1 + (k + 1) % 12) for k in range(12)], colour)


def crown(f, z, r, points=8, colour=BRASS, high=0.065, gems=("#a03a3a", "#35579a")):
    f.loft([(z, r, r * 0.97, 0), (z + 0.045, r * 1.02, r * 0.99, 0)], colour, n=3, group="head")
    for i in range(points):
        a = 2 * pi * i / points - pi / 2
        p = np.array([r * 1.02 * cos(a), r * 0.99 * sin(a), z + 0.040])
        f.tube([p, p + [0, 0, high * 0.6], p + [0, 0, high]], [0.030, 0.026, 0.005], colour, n=6, sides=7, flat=0.4, up=(cos(a), sin(a), 0), group="head")
        f.ball(p + [0, 0, high + 0.004], 0.011, colour, 8, 5, group="head")
        f.ball((r * 1.05 * cos(a), r * 1.02 * sin(a), z + 0.022), 0.012, (gems[i % len(gems)], 0.25, 0.0), 8, 5, group="head")


def drape(f, top, bottom, colour, lining, folds=5, deep=0.030, group="body"):
    """Cloak hung between two curves, with its lining towards the front."""
    rows, cols = 12, 33
    A, B = spline([np.array(p, float) for p in top], cols), spline([np.array(p, float) for p in bottom], cols)
    out, inn, faces = [], [], []
    for i in range(rows):
        t = i / (rows - 1)
        for j in range(cols):
            p = A[j] * (1 - t) + B[j] * t + [0, 0.05 * sin(pi * t) + deep * t * cos(2 * pi * folds * j / (cols - 1)), 0]
            out.append(p + [0, 0.012, 0])
            inn.append(p)
    for i in range(rows - 1):
        for j in range(cols - 1):
            q = i * cols + j
            faces.append((q, q + 1, q + cols + 1, q + cols))
    f.mesh(out, faces, colour, group=group)
    f.mesh(inn, [q[::-1] for q in faces], lining, group=group)


def cushion(f, wide, high, deep, colour, piping, group="hand"):
    """Plump pillow standing up in the current frame."""
    n = 13
    U = np.sin(np.linspace(-pi / 2, pi / 2, n))
    for side in (1, -1):
        v = [(wide * u * (1 - 0.10 * (1 - w * w)), -side * deep * ((1 - u * u) * (1 - w * w)) ** 0.42, high * w * (1 - 0.10 * (1 - u * u))) for u in U for w in U]
        q = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
        f.mesh(v, q if side < 0 else [k[::-1] for k in q], colour, group=group)
    edge = [(u, -1) for u in U] + [(1, w) for w in U[1:]] + [(u, 1) for u in U[::-1][1:]] + [(-1, w) for w in U[::-1][1:]]
    f.tube([(wide * u * (1 - 0.10 * (1 - w * w)), 0, high * w * (1 - 0.10 * (1 - u * u))) for u, w in edge], [0.012], piping, n=60, sides=6, group=group)
    for x in (-wide, wide):
        for z in (-high, high):
            f.ball((x, 0, z), 0.030, piping, 10, 6, group=group)


def tipped(f, z, about=(0, 0, 0)):
    old = f.frame
    f.frame = old @ Matrix.Translation((0, 0, z)) @ Euler([radians(a) for a in about]).to_matrix().to_4x4()
    return old


def nape(f, colour):
    f.loft([(0.15, 0.10, 0.06, 0.105), (0.25, 0.174, 0.12, 0.055), (0.36, 0.172, 0.150, 0.012)], colour, n=8, seg=22, group="head")


# --- Venice: the masked merchant ------------------------------------------------------------

def venice(mouth="smirk", **kw):
    """Carnival never quite ended. He knows your name, you do not know his, and the oar is just for balance."""
    f = Figure("venice")
    c, dark, skin, white = BOARD["venice"], "#6a2f2a", "#dfa585", "#f5f1e8"
    f.size, f.lean = 1.02, -4
    legs(f, c, INK, top=0.58, spread=0.075, r=(0.074, 0.054, 0.042), tall=0.0, turn=0.6)
    for s in (1, -1):  # buckled shoes
        f.part = "leg" + side_of(s)
        f.ball((s * 0.110, -0.150, 0.066), (0.026, 0.014, 0.020), BRASS, 10, 5)
        f.tube([(s * 0.079 + 0.056 * cos(a), 0.056 * sin(a), 0.330) for a in np.linspace(0, 2 * pi, 12)], [0.014], dark, n=16, sides=6)
    f.part = ""
    coat = f.loft([(0.490, 0.186, 0.148, 0.0), (0.66, 0.142, 0.118, 0.0), (0.76, 0.124, 0.106, 0.0), (0.92, 0.158, 0.122, -0.006), (1.03, 0.160, 0.110, -0.002), (1.085, 0.100, 0.086, 0.0), (1.110, 0.070, 0.070, 0.0)], c, n=18)
    f.hug(coat)
    for i in range(6):  # harlequin diamonds
        z = 0.63 + 0.075 * i
        for d in range(-75 + 25 * (i % 2), 76, 50):
            v = [f.on(d + a, z + h, 0.006)[0] for a, h in ((-12, 0), (0, -0.036), (12, 0), (0, 0.036))]
            f.mesh(v, [(0, 1, 2, 3)], dark if i % 2 else white, smooth=False)
    # cloak: one side swept out like a wing
    f.part = "cape"
    if cast.FOR_RIG:
        drape(f, [(-0.165, -0.020, 1.040), (-0.090, 0.090, 1.080), (0.090, 0.090, 1.080), (0.165, -0.020, 1.040)],
              [(-0.330, 0.060, 0.150), (-0.120, 0.215, 0.100), (0.120, 0.215, 0.100), (0.330, 0.060, 0.150)], c, mix(c, "#8a5a10", 0.22), folds=6)
    else:
        drape(f, [(-0.165, -0.020, 1.040), (-0.090, 0.090, 1.080), (0.090, 0.090, 1.080), (0.260, 0.030, 1.060), (0.545, -0.125, 1.085)],
              [(-0.300, 0.080, 0.140), (-0.100, 0.200, 0.070), (0.150, 0.210, 0.080), (0.400, 0.130, 0.200), (0.680, 0.020, 0.420)], c, mix(c, "#8a5a10", 0.22), folds=6)
    f.part = ""
    fur_collar(f, 1.075, 0.118, 0.100, 0.030, c, 0.0, dip=0.020)
    f.ball((0, -0.128, 1.052), 0.024, BRASS, 12, 7)
    arm(f, (0.140, 0, 1.010), (0.330, -0.020, 0.960), (0.460, -0.120, 1.075), 0.048, c, -1, white, (0, 0.3, -1), (1, -0.25, 0.15), "fist", dark, 1.3)
    arm(f, (-0.140, 0, 1.010), (-0.290, -0.020, 0.840), (-0.315, -0.180, 0.950), 0.048, c, 1, white, (1, 0, 0), (0, -1, 0.05), "fist", dark, 1.3)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(-1)
        x, y = -0.300, -0.260
        f.tube([(x, y, 0.010), (x, y, 1.300)], [0.016], "#8a5a34", n=5, sides=8, group="hand")
        for z0, z1, col in ((1.24, 1.36, white), (1.36, 1.48, dark), (1.48, 1.60, white), (1.60, 1.72, dark)):
            k = lambda z: np.interp(z, (1.24, 1.36, 1.55, 1.72), (0.022, 0.060, 0.076, 0.070))
            f.tube([(x, y, z0), (x, y, (z0 + z1) / 2), (x, y, z1)], [k(z0), k((z0 + z1) / 2), k(z1)], col, n=4, sides=10, flat=0.18, up=(0, 1, 0), group="hand")
        f.part = ""
    else:  # worn, so that his hands are free
        pass
    H = Head(f, (0, -0.010, 1.110), skin, mouth, jaw=0.80, cheek=0.70, chin=0.034, nose=(0.024, 0.030, 0.030), lid=(0.30, 0.16), look=(0.3, 0), brow=white, brow_r=0.004, blush=None, lip="#a8503f",
             **{"yaw": 26, "nod": 2, "tilt": -5, **kw})

    # white half mask with a beak; the mouth stays free so he can still talk
    def shell(X):
        x, z = np.abs(X[..., 0]), X[..., 2]
        d = H.bare(X) - 0.015
        d = np.maximum(d, 0.150 + 0.30 * x - z)
        d = np.maximum(d, z - 0.345)
        d = np.maximum(d, X[..., 1] + 0.030)
        eye = (np.sqrt(((x - 0.064) / 0.043) ** 2 + ((z - 0.250) / 0.036) ** 2) - 1) * 0.036
        return np.maximum(d, -eye)

    lo, hi = H.bare.box
    shell.box = (lo - 0.02, np.array([hi[0] + 0.02, -0.02, 0.36]))
    f.part = "mask"
    f.blob(shell, white, 900, h=0.0062, group="head")
    y0 = H.nose_y
    f.tube([(0, y0 + 0.020, 0.285), (0, y0 - 0.050, 0.262), (0, y0 - 0.150, 0.205), (0, y0 - 0.215, 0.120)], [0.026, 0.044, 0.032, 0.006], white, n=14, sides=10, group="head")
    for s in (1, -1):  # gilt eyebrows painted on
        f.tube([H.at(s * 0.024, 0.300, 0.014), H.at(s * 0.070, 0.326, 0.016), H.at(s * 0.128, 0.322, 0.014)], [0.004, 0.009, 0.002], BRASS, n=9, sides=6, group="head")
    f.part = "hood"
    bob(f, dark, -0.020, wide=0.200, back=0.186, open_at=70, flare=1.0)
    f.part = "hat"
    old = tipped(f, 0.350, (-2, -5, 0))
    felt = c

    def cocked(v):
        a, rad = np.arctan2(v[1], v[0]), np.hypot(v[0], v[1])
        k = (1 - cos(3 * (a + pi / 2))) / 2 * min(1, max(0, (rad - 0.19) / 0.13))
        return np.array([v[0] * (1 - 0.30 * k), v[1] * (1 - 0.30 * k), v[2] + 0.150 * k])

    f.loft([(0.0, 0.186, 0.180, 0), (0.08, 0.180, 0.174, 0), (0.135, 0.130, 0.126, 0), (0.150, 0.040, 0.040, 0)], felt, n=9, group="head")
    f.loft([(-0.006, 0.190, 0.184, 0), (-0.002, 0.330, 0.330, 0), (0.008, 0.345, 0.345, 0), (0.014, 0.332, 0.332, 0), (0.012, 0.190, 0.184, 0)], felt, n=16, seg=48, bend=cocked, group="head")
    f.tube([cocked(np.array([0.345 * cos(a), 0.345 * sin(a), 0.008])) for a in np.linspace(0, 2 * pi, 49)], [0.012], dark, n=80, sides=6, group="head")
    f.frame, f.part = old, ""
    return f


# --- Milan: Francesco Sforza ------------------------------------------------------------------

def milan(mouth="sad", **kw):
    """The hired soldier who kept the city. A gate with a face, and a sword to match."""
    f = Figure("milan")
    c, dark, skin, hair = BOARD["milan"], "#3f5f42", "#cf9270", "#2e2622"
    f.size = 1.06
    legs(f, dark, c, top=0.40, spread=0.165, r=(0.120, 0.098, 0.076), tall=0.20, turn=0.45)
    f.loft([(0.255, 0.335, 0.280, 0.0), (0.36, 0.312, 0.258, 0.0), (0.48, 0.290, 0.236, 0.0)], c, n=8, folds=12, fold_depth=0.09, seg=48)
    chest = f.loft([(0.470, 0.290, 0.238, 0.0), (0.60, 0.316, 0.262, -0.014), (0.78, 0.366, 0.274, -0.020), (0.92, 0.360, 0.226, -0.010), (1.00, 0.265, 0.165, 0.0), (1.045, 0.150, 0.125, 0.0)], c, n=16, square=0.35)
    f.hug(f.loft([(0.445, 0.316, 0.266, 0.0), (0.515, 0.316, 0.266, -0.002)], ("#5c4030", 0.5, 0.0), n=3, square=0.3))
    f.hug(chest)
    f.patch(0.53, 0.98, lambda t: -30 + 6 * t, lambda t: 30 - 6 * t, STEEL, rows=12, cols=12, lift=0.022)
    for s in (1, -1):
        for k, (r, z) in enumerate(((0.145, 0.945), (0.128, 0.860), (0.110, 0.790))[: 1 if cast.FOR_RIG else 3]):  # shoulder plates like roof tiles
            f.ball((s * (0.372 + 0.022 * k), 0, z), (r, r * 1.02, r * 0.66), c if k != 1 else dark, 16, 8)
        arm(f, (s * 0.350, 0, 0.900), (s * 0.480, -0.120, 0.650), (s * 0.052, -0.375, 0.655 + 0.045 * s), 0.088, c, -s, STEEL, (-s, 0.25, 0), (-s * 0.35, -1, 0.05), "fist", STEEL, 1.15)
    if not cast.FOR_RIG:
        # great sword, point down
        f.part = "hand" + side_of(1)
        y = -0.455
        f.tube([(0, y, 0.004), (0, y, 0.040), (0, y, 0.30), (0, y, 0.555)], [0.004, 0.030, 0.044, 0.048], ("#c9ced3", 0.25, 0.5), n=9, sides=8, flat=0.22, up=(0, 1, 0), group="hand")
        f.tube([(-0.170, y, 0.585), (0, y, 0.560), (0.170, y, 0.585)], [0.022, 0.018, 0.022], BRASS, n=8, sides=8, group="hand")
        f.tube([(0, y, 0.560), (0, y, 0.800)], [0.021], INK, n=3, sides=8, group="hand")
        f.ball((0, y, 0.825), 0.038, BRASS, 12, 7, group="hand")
        f.part = ""
    else:  # worn, so that his hands are free
        f.part = "back"
        y = 0.330
        at = lambda t: (0.300 * (1 - 2 * t), y, 0.260 + 0.800 * t)
        f.tube([at(0), at(0.10), at(0.70)], [0.006, 0.046, 0.050], "#4a3329", n=6, sides=8, flat=0.35, up=(0, 1, 0))
        f.tube([at(0.70), at(0.98)], [0.021], INK, n=3, sides=8)
        f.tube([(-0.250, y, 0.770), (0.010, y, 0.880)], [0.021], BRASS, n=3, sides=8)
        f.ball(at(1.02), 0.038, BRASS, 10, 6)
        f.part = ""
    H = Head(f, (0, -0.050, 0.965), skin, mouth, jaw=1.42, cheek=0.95, chin=-0.004, nose=(0.058, 0.060, 0.040), nose_drop=0.006, lid=(0.30, 0.46), look=(0, 0), eye=0.78, brow=hair, brow_tilt=(1.1, 1.1),
             brow_z=-0.018, brow_r=0.024, blush=None, lip="#a8644e", **{"yaw": -6, "nod": 2, **kw})
    beard(H, mix(skin, hair, 0.42), 0.005, cheek=0.120, side=0.235)  # stubble you could strike a match on
    f.tube([H.at(0.030, 0.318, 0.006), H.at(0.0, 0.312, 0.008), H.at(-0.030, 0.318, 0.006)], [0.018], hair, n=5, sides=6, group="head")
    f.tube([H.at(0.112, 0.235, 0.0), H.at(0.100, 0.190, 0.001), H.at(0.106, 0.140, 0.006)], [0.003, 0.0065, 0.003], "#f0c3ad", n=7, sides=5, group="head")  # scar
    f.loft([(0.19, 0.13, 0.07, 0.110), (0.27, 0.180, 0.13, 0.055), (0.37, 0.180, 0.160, 0.010), (0.425, 0.120, 0.110, 0.010)], hair, n=9, seg=22, group="head")
    for s in (1, -1):
        for a, z in ((0.02, 0.290), (0.06, 0.245), (0.105, 0.220)):
            f.ball((s * (0.196 - a * 0.35), a, z), (0.036, 0.038, 0.036), hair, 10, 6, group="head")
    f.part = "hat"
    old = tipped(f, 0.345, (-7, 9, 0))
    f.loft([(0.0, 0.190, 0.184, 0), (0.05, 0.202, 0.196, 0), (0.12, 0.256, 0.248, 0), (0.150, 0.282, 0.272, 0), (0.166, 0.266, 0.256, 0), (0.170, 0.05, 0.05, 0)], c, n=14, group="head")
    f.loft([(-0.004, 0.198, 0.192, 0), (0.042, 0.208, 0.202, 0)], dark, n=3, group="head")
    f.frame, f.part = old, ""
    return f


# --- Florence: Cosimo de' Medici ----------------------------------------------------------------

def florence(mouth="smirk", **kw):
    """Holds no office at all, only everybody's money. All shin, nose and spectacles."""
    f = Figure("florence")
    c, dark, skin, hair = BOARD["florence"], "#7f2f27", "#d2a07c", "#b9b0a5"
    f.size = 1.05
    legs(f, c, INK, top=0.68, spread=0.062, r=(0.052, 0.043, 0.034), turn=0.35)
    for s in (1, -1):  # long flat shoes
        f.part = "leg" + side_of(s)
        f.tube([(s * 0.078, -0.120, 0.030), (s * 0.098, -0.210, 0.024), (s * 0.108, -0.265, 0.022)], [0.036, 0.026, 0.008], INK, n=6, sides=8, flat=0.7)
    f.part = ""
    gown = f.loft([(0.470, 0.150, 0.130, 0.02), (0.64, 0.128, 0.112, 0.012), (0.82, 0.106, 0.094, 0.004), (0.98, 0.116, 0.098, -0.010), (1.12, 0.128, 0.098, -0.034), (1.190, 0.090, 0.080, -0.055), (1.220, 0.056, 0.056, -0.065)],
                  c, n=18, folds=8, fold_depth=0.08, seg=40)
    f.hug(gown)
    for z in np.linspace(0.86, 1.13, 6):
        f.button(0, z, 0.009, dark)
    f.loft([(0.800, 0.116, 0.104, 0.005), (0.830, 0.115, 0.103, 0.004)], (INK, 0.45, 0.0), n=3)
    fur_collar(f, 1.190, 0.086, 0.076, 0.024, SABLE, -0.052, dip=0.012)
    # sack that pulls one shoulder down
    W = np.array([-0.255, -0.070, 0.690])
    arm(f, (-0.108, -0.02, 1.090), (-0.220, 0.010, 0.890), W, 0.040, c, 1, skin, (1, 0.1, 0), (0, -0.15, -1), "fist", SABLE, 1.5)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(-1)
        g = np.array([W[0] + 0.020, W[1] - 0.012, 0])
        f.tube([g + [0, 0, z] for z in (0.150, 0.215, 0.330, 0.450, 0.520, 0.555)], [0.090, 0.158, 0.170, 0.090, 0.028, 0.052], "#b98a54", n=16, sides=16, group="hand")
        f.tube([g + [0.034 * cos(a), 0.034 * sin(a), 0.522] for a in np.linspace(0, 2 * pi, 10)], [0.009], dark, n=12, sides=5, group="hand")
        f.tube([g + [0.030, 0, 0.535], g + [0.0, 0, 0.625], g + [-0.030, 0, 0.535]], [0.008], dark, n=8, sides=5, group="hand")
        for x, y, z in ((0.10, -0.165, 0.014), (0.16, -0.13, 0.014), (0.13, -0.20, 0.014)):  # it leaks
            f.ball(g * [1, 1, 0] + [x, y, z], (0.034, 0.034, 0.010), BRASS, 14, 4, group="hand")
        f.part = ""
    else:  # worn, so that his hands are free
        f.part = "belt"
        g = np.array([-0.150, 0.110, 0.0])
        f.tube([g + [0, 0, z] for z in (0.560, 0.600, 0.680, 0.750, 0.785, 0.805)], [0.050, 0.086, 0.088, 0.046, 0.016, 0.028], "#b98a54", n=11, sides=12)
        f.tube([g + [0.020 * cos(a), 0.020 * sin(a), 0.787] for a in np.linspace(0, 2 * pi, 8)], [0.007], dark, n=9, sides=5)
        f.part = ""
    # one coin, held up to the light
    E, W = (0.265, -0.020, 0.930), (0.250, -0.200, 1.130)
    arm(f, (0.108, -0.02, 1.090), E, W, 0.040, c, 1, skin, (-0.5, -0.4, 0.1), (0, -0.25, 1), "pinch", SABLE, 1.5)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(1)
        f.ball((0.236, -0.255, 1.305), (0.046, 0.010, 0.046), (BRASS, 0.25, 0.3) if isinstance(BRASS, str) else BRASS, 18, 6, group="hand")
        f.part = ""
    else:  # worn, so that his hands are free
        pass
    H = Head(f, (0, -0.130, 1.230), skin, mouth, jaw=0.68, cheek=0.55, chin=0.036, long=0.020, nose=(0.024, 0.116, 0.036), nose_drop=0.032, lid=(0.40, 0.26), look=(0.5, 0.1), eye=0.86, brow="#7d746a",
             brow_tilt=(0.3, -0.6), brow_z=0.016, brow_r=0.010, blush=None, lip="#b07560", **{"yaw": 24, "nod": -5, "tilt": 3, **kw})
    for s in (1, -1):
        f.tube([H.at(s * 0.046, 0.178, 0.001), H.at(s * 0.074, 0.140, 0.001), H.at(s * 0.072, 0.080, 0.0)], [0.003, 0.0055, 0.002], mix(skin, "#7a4434", 0.42), n=7, sides=5, group="head")
        f.tube([(s * 0.160, 0.010, 0.330), (s * 0.186, 0.020, 0.260), (s * 0.176, 0.050, 0.190)], [0.026, 0.036, 0.012], hair, n=7, sides=8, group="head")
        e = H.at(s * 0.064, 0.236, 0.034)
        f.ring(e, 0.054, 0.054, 0.0075, INK, group="head")
        f.tube([e + [s * 0.054, 0.004, 0.004], (s * 0.172, -0.050, 0.260), (s * 0.180, 0.020, 0.262)], [0.0045], INK, n=8, sides=5, group="head")
    f.tube([H.at(-0.014, 0.236, 0.036), H.at(0, 0.250, 0.034), H.at(0.014, 0.236, 0.036)], [0.006], INK, n=6, sides=5, group="head")
    f.loft([(0.17, 0.10, 0.05, 0.110), (0.25, 0.172, 0.11, 0.065), (0.33, 0.150, 0.11, 0.050)], hair, n=7, seg=20, group="head")
    f.part = "hat"
    # flat wide cap with its long scarf hanging down one side
    old = tipped(f, 0.0, (0, 5, 0))
    f.loft([(0.350, 0.182, 0.176, 0), (0.390, 0.224, 0.216, 0.008), (0.425, 0.214, 0.206, 0.012), (0.445, 0.100, 0.096, 0.014)], c, n=10, group="head")
    f.tube([(0.184 * cos(a), 0.178 * sin(a), 0.358) for a in np.linspace(0, 2 * pi, 22)], [0.026], dark, n=34, sides=9, group="head")
    f.tube([(-0.150, 0.080, 0.385), (-0.232, 0.090, 0.300), (-0.222, 0.075, 0.100), (-0.200, 0.040, -0.140)], [0.040, 0.044, 0.040, 0.046], c, n=12, sides=8, flat=0.35, up=(0, 1, 0), group="head")
    f.frame, f.part = old, ""
    return f


# --- The Papacy: the warrior pope -----------------------------------------------------------------------

def papacy(mouth="ee", **kw):
    """After Julius II, the warrior pope: short, furious, armour under the robes, and the keys of heaven used as a club."""
    f = Figure("papacy")
    c, dark, skin, alb = BOARD["papacy"], "#d6b46a", "#f6d3bf", "#f3eee2"
    f.size, light = 1.17, mix(c, "#cfc6b2", 0.55)
    shoes(f, "#8a2f2a", x=0.070, y=-0.170)
    f.hug(f.loft([(0.030, 0.205, 0.182, -0.012), (0.24, 0.228, 0.206, -0.014), (0.48, 0.226, 0.208, -0.016), (0.68, 0.180, 0.160, -0.008), (0.790, 0.092, 0.088, 0.0)], light, n=16))
    f.patch(0.45, 0.755, lambda t: -34, lambda t: 34, STEEL, rows=9, cols=10, lift=0.022)  # breastplate
    f.band([(-34, 0.455), (0, 0.435), (34, 0.455)], 0.016, BRASS, n=14, lift=0.018)
    f.band([(0, 0.05), (0, 0.22), (0, 0.42)], 0.034, BRASS, n=14, lift=0.006)
    for z in (0.15, 0.30):
        p, _ = f.on(0, z, 0.012)
        f.tube([p - Vector((0, 0, 0.036)), p + Vector((0, 0, 0.036))], [0.009], "#8a2f2a", n=2, sides=6)
        f.tube([p + Vector((-0.024, 0, 0.010)), p + Vector((0.024, 0, 0.010))], [0.009], "#8a2f2a", n=2, sides=6)
    # cope: a great stiff cloak, open down the front
    rings = spline([(0.030, 0.292, 0.250, 0.03), (0.24, 0.288, 0.254, 0.02), (0.48, 0.266, 0.234, 0.004), (0.68, 0.206, 0.180, 0.0), (0.775, 0.134, 0.120, 0.0), (0.810, 0.104, 0.100, 0.0)], 16)
    verts, seg, edge = [], 40, {1: [], -1: []}
    for i, (z, rx, ry, y) in enumerate(rings):
        gap = radians(30 - 16 * (i / 15) ** 1.5)
        for j in range(seg):
            a = gap + (2 * pi - 2 * gap) * j / (seg - 1)
            verts.append((rx * sin(a), y - ry * cos(a), z))
        edge[1].append(verts[-seg])
        edge[-1].append(verts[-1])
    faces = [(i * seg + j, i * seg + j + 1, i * seg + j + 1 + seg, i * seg + j + seg) for i in range(15) for j in range(seg - 1)]
    f.mesh(verts, faces, c)
    f.mesh([Vector(v) * 0.985 for v in verts], [q[::-1] for q in faces], dark)
    for s in (1, -1):
        f.tube(edge[s], [0.020], BRASS, n=22, sides=8, flat=0.6)
    f.tube([verts[j] for j in range(seg)], [0.014], BRASS, n=44, sides=6)
    # the key, carried like a club
    arm(f, (-0.160, -0.02, 0.690), (-0.340, -0.030, 0.560), (-0.355, -0.180, 0.670), 0.054, c, 1, STEEL, (1, 0, 0), (0, -1, 0.05), "fist", BRASS, 1.2)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(-1)
        old = f.frame
        f.frame = Matrix.Translation((-0.340, -0.260, 0.675)) @ Euler((0, radians(-13), 0)).to_matrix().to_4x4()
        f.tube([(0, 0, -0.130), (0, 0, 0.660)], [0.024], BRASS, n=4, sides=10, group="hand")
        for x, z in ((-0.056, -0.185), (0.056, -0.185), (0, -0.270)):
            f.ring((x, 0, z), 0.052, 0.052, 0.019, BRASS, group="hand")
        for z in (-0.105, 0.400):
            f.ball((0, 0, z), (0.040, 0.040, 0.022), BRASS, 12, 6, group="hand")
        for z, w in ((0.460, 0.140), (0.545, 0.180), (0.630, 0.140)):
            box(f, (-w / 2 - 0.010, 0, z), (w, 0.034, 0.050), (0, 0, 0), BRASS)
        box(f, (-0.055, 0, 0.545), (0.070, 0.030, 0.190), (0, 0, 0), BRASS)
        f.frame, f.part = old, ""
    else:  # worn, so that his hands are free
        f.part = "belt"
        old = f.frame
        f.frame = Matrix.Translation((-0.268, 0.130, 0.270)) @ Euler((0, 0, radians(80))).to_matrix().to_4x4()
        f.tube([(0, 0, -0.110), (0, 0, 0.180)], [0.020], BRASS, n=3, sides=8)
        for x, z in ((-0.044, 0.225), (0.044, 0.225), (0, 0.290)):
            f.ring((x, 0, z), 0.040, 0.040, 0.015, BRASS, n=14)
        for z, w in ((-0.090, 0.110), (-0.030, 0.080)):
            box(f, (-w / 2, 0, z), (w, 0.030, 0.038), (0, 0, 0), BRASS, "body")
        f.frame, f.part = old, ""
    arm(f, (0.160, -0.02, 0.690), (0.365, 0.010, 0.540), (0.245, -0.130, 0.420), 0.054, c, -1, STEEL, (-0.4, 1, 0), (-1, -0.25, -0.2), "fist", BRASS, 1.2)
    white = "#b7b2aa"  # his hair is grey, so that it shows against the white cope
    H = Head(f, (0, -0.010, 0.800), "#e9b093", mouth, jaw=1.12, cheek=1.20, chin=-0.004, nose=(0.046, 0.050, 0.042), nose_drop=0.002, lid=(0.26, 0.20), look=(-0.2, 0), eye=0.95, brow=white, brow_tilt=(1.6, 1.6),
             brow_z=-0.012, brow_r=0.026, blush=None, **{"yaw": -8, "tilt": -3, "nod": 1, **kw})
    d = MOUTHS[mouth][1] * 0.42
    beard(H, white, 0.026, [ell((0, -0.100, 0.010 - d), (0.125, 0.070, 0.080)), ell((0, -0.140, -0.110 - d), (0.110, 0.050, 0.110)), ell((0, -0.160, -0.215 - d), (0.050, 0.036, 0.070))], cheek=0.140, side=0.28, tris=1100)
    H.moustache(white, [(0.004, 0.152, 0.014), (0.060, 0.144, 0.030), (0.112, 0.110, 0.034), (0.140, 0.070, 0.040)], [0.018, 0.030, 0.024, 0.006])
    f.loft([(-0.030, 0.120, 0.050, 0.100), (0.10, 0.172, 0.075, 0.100), (0.25, 0.184, 0.12, 0.055), (0.36, 0.176, 0.152, 0.012)], white, n=9, seg=22, group="head")
    f.part = "hat"
    for s in (1, -1):
        f.tube([(s * 0.095, 0.150, 0.36), (s * 0.170, 0.165, 0.20), (s * 0.215, 0.150, 0.00)], [0.022, 0.028, 0.032], dark, n=8, sides=6, flat=0.25, up=(0, 1, 0), group="head")
    old = tipped(f, 0.030, (0, -3, 0))
    f.loft([(0.335, 0.180, 0.174, 0), (0.43, 0.190, 0.184, 0), (0.55, 0.178, 0.172, 0), (0.66, 0.130, 0.126, 0), (0.73, 0.068, 0.066, 0), (0.755, 0.016, 0.016, 0)], c, n=18, group="head")
    for z, r, k in ((0.340, 0.188, 10), (0.462, 0.194, 10), (0.580, 0.172, 8)):
        f.loft([(z, r, r * 0.97, 0), (z + 0.038, r * 1.01, r * 0.98, 0)], BRASS, n=3, group="head")
        for i in range(k):
            a = 2 * pi * i / k - pi / 2
            p = np.array([r * 1.01 * cos(a), r * 0.98 * sin(a), z + 0.034])
            f.tube([p, p + [-0.008 * cos(a), -0.008 * sin(a), 0.040]], [0.020, 0.004], BRASS, n=3, sides=6, group="head")
    f.ball((0, 0, 0.770), 0.026, BRASS, 12, 7, group="head")
    f.tube([(0, 0, 0.785), (0, 0, 0.860)], [0.009], BRASS, n=2, sides=6, group="head")
    f.tube([(-0.027, 0, 0.832), (0.027, 0, 0.832)], [0.009], BRASS, n=2, sides=6, group="head")
    f.frame, f.part = old, ""
    return f


# --- Naples: Alfonso the Magnanimous --------------------------------------------------------------

def naples(mouth="aa", **kw):
    """His cloth is darker and redder than his pieces: in the villa's light it then looks like them, and not like France's blue.
    Never without his Livy, and reads it to you whether you asked or not. Pigeon chest, bowl haircut."""
    f = Figure("naples")
    c, dark, skin, hair = "#38063f", "#1f0324", "#dba07c", "#241b1c"
    f.size = 1.08
    legs(f, "#e3b840", dark, top=0.44, spread=0.165, r=(0.078, 0.064, 0.050), tall=0.17, turn=0.5)
    for s in (1, -1):  # striped pumpkin breeches
        f.ball((s * 0.122, 0, 0.430), (0.128, 0.132, 0.108), c, 18, 9)
        for a in np.linspace(0, 2 * pi, 8, endpoint=False):
            q = np.array([cos(a), sin(a)])
            f.tube([(s * 0.122 + 0.118 * q[0] * k, 0.122 * q[1] * k, 0.430 + dz) for k, dz in ((0.62, 0.088), (1.10, 0.0), (0.62, -0.088))], [0.012, 0.024, 0.012], "#e3b840", n=7, sides=6)
    chest = f.loft([(0.460, 0.172, 0.148, 0.0), (0.53, 0.158, 0.140, -0.006), (0.66, 0.220, 0.206, -0.046), (0.79, 0.238, 0.206, -0.046), (0.88, 0.180, 0.136, -0.016), (0.935, 0.092, 0.086, 0.0)], c, n=16)
    f.hug(chest)
    for z in (0.60, 0.67, 0.74, 0.81):
        f.button(0, z, 0.015)
    for s in (1, -1):
        f.band([(s * 27, 0.55), (s * 27, 0.70), (s * 36, 0.86)], 0.034, "#e3b840", n=14, lift=0.010)
    f.loft([(0.500, 0.172, 0.154, -0.003), (0.535, 0.170, 0.152, -0.005)], ("#5c4030", 0.5, 0.0), n=3)
    f.loft([(0.895, 0.150, 0.135, 0.0), (0.925, 0.176, 0.160, 0.0), (0.955, 0.150, 0.135, 0.0)], WHITE, n=6, folds=0)
    # cape caught by a wind that only he feels
    f.part = "cape"
    if cast.FOR_RIG:
        drape(f, [(-0.170, 0.010, 0.890), (0.0, 0.110, 0.910), (0.170, 0.010, 0.890)], [(-0.300, 0.130, 0.230), (0, 0.240, 0.200), (0.300, 0.130, 0.230)], c, dark, folds=5)
    else:
        drape(f, [(-0.160, 0.010, 0.890), (0.0, 0.110, 0.910), (0.170, 0.010, 0.890)], [(-0.120, 0.180, 0.330), (0.220, 0.230, 0.230), (0.640, 0.200, 0.420)], c, dark, folds=4)
    f.part = ""
    # one hand to the heavens
    arm(f, (0.190, 0, 0.840), (0.360, -0.010, 0.900), (0.440, -0.060, 1.120), 0.056, c, -1, skin, (-0.35, -1, 0), (0.25, -0.1, 1), "open", WHITE, 1.35)
    # the other holds the book open
    arm(f, (-0.190, 0, 0.840), (-0.350, -0.040, 0.690), (-0.390, -0.200, 0.790), 0.056, c, 1, skin, (0, -0.2, 1), (-0.1, -1, 0.2), "open", WHITE, 1.35)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(-1)
        for s in (1, -1):
            box(f, (-0.405 + s * 0.082, -0.270, 0.880), (0.165, 0.022, 0.235), (-28, 0, s * 16), "#8a2f2a")
            box(f, (-0.405 + s * 0.080, -0.286, 0.888), (0.152, 0.024, 0.215), (-28, 0, s * 16), WHITE)
        f.part = ""
    else:  # worn, so that his hands are free
        f.part = "belt"
        box(f, (0.215, -0.070, 0.420), (0.060, 0.150, 0.190), (0, 0, 14), "#8a2f2a", "body")
        box(f, (0.217, -0.074, 0.420), (0.042, 0.152, 0.174), (0, 0, 14), WHITE, "body")
        f.part = ""
    H = Head(f, (0, -0.012, 0.930), skin, mouth, jaw=1.00, cheek=0.92, chin=0.004, nose=(0.032, 0.088, 0.044), nose_drop=0.012, lid=(0.12, 0.12), look=(0.3, 0.7), brow=hair, brow_tilt=(-0.6, -0.6),
             brow_z=0.012, brow_r=0.014, blush=None, **{"yaw": 10, "nod": 9, "tilt": 5, **kw})
    drop = MOUTHS[mouth][1]
    H.moustache(hair, [(0.004, 0.158, 0.006), (0.050, 0.152, 0.012), (0.094, 0.166, 0.014), (0.112, 0.200, 0.026)], [0.009, 0.013, 0.009, 0.003], n=16)
    f.part = "strap"
    k = 0.045 - drop * 0.75
    f.tube([H.at(0, k + 0.014, -0.002), H.at(0, k - 0.014, 0.008), (0, -0.165, k - 0.070)], [0.026, 0.026, 0.004], hair, n=8, sides=8, group="head")
    f.part = ""
    bob(f, hair, 0.090, wide=0.214, back=0.196, open_at=64, fringe=0.352, flare=1.12)
    f.part = "hat"
    old = tipped(f, 0.378, (-3, -5, 0))
    crown(f, 0.0, 0.200, 7, high=0.120)
    f.frame, f.part = old, ""
    return f


# --- France: the vain king -----------------------------------------------------------------------

def france(mouth="oo", **kw):
    """Young, padded, plumed and in love. She is in the mirror. It is him."""
    f = Figure("france")
    c, dark, skin, hair = BOARD["france"], "#1d3f80", "#f6cdb4", "#9a4f2a"
    legs(f, c, dark, top=0.60, spread=0.062, r=(0.066, 0.046, 0.035), turn=0.7)
    for s in (1, -1):
        f.part = "leg" + side_of(s)
        f.tube([(s * 0.064 + 0.052 * cos(a), 0.052 * sin(a), 0.395) for a in np.linspace(0, 2 * pi, 12)], [0.013], WHITE, n=16, sides=6)
        for k in (1, -1):  # garter bows
            f.tube([(s * 0.085, -0.058, 0.395), (s * 0.085 + k * 0.036, -0.066, 0.408), (s * 0.085 + k * 0.050, -0.060, 0.385)], [0.006, 0.020, 0.012], WHITE, n=6, sides=7, flat=0.5, up=(0, 1, 0))
        f.tube([(s * 0.068, 0.030, 0.060), (s * 0.068, 0.036, 0.004)], [0.028, 0.018], "#b04a3a", n=3, sides=8)  # red heels
        f.ball((s * 0.128, -0.120, 0.074), (0.034, 0.018, 0.024), c, 10, 6)
    f.part = ""
    f.loft([(0.560, 0.206, 0.174, 0.0), (0.72, 0.162, 0.138, 0.0), (0.815, 0.112, 0.098, 0.0)], WHITE, n=8, folds=14, fold_depth=0.11, seg=56)
    chest = f.loft([(0.810, 0.110, 0.098, 0.0), (0.89, 0.150, 0.136, -0.016), (0.99, 0.200, 0.156, -0.024), (1.055, 0.184, 0.124, -0.012), (1.105, 0.100, 0.090, 0.0), (1.130, 0.066, 0.066, 0.0)], c, n=16)
    f.hug(chest)
    f.patch(0.83, 1.07, lambda t: -8 - 14 * t, lambda t: 8 + 14 * t, WHITE, rows=9, cols=7, lift=0.012)
    for z in (0.87, 0.93, 0.99):
        f.button(0, z, 0.013)
    f.loft([(0.796, 0.120, 0.108, 0.0), (0.828, 0.120, 0.108, 0.0)], BRASS, n=3)
    # sleeves like bolsters, slashed with gold
    for s in (1, -1):
        f.part = "sleeve" + side_of(s)
        P, R = [(s * 0.150, 0, 1.040), (s * 0.275, 0, 1.050), (s * 0.370, 0, 0.950), (s * 0.350, -0.010, 0.835)], [0.070, 0.150, 0.150, 0.066]
        if cast.FOR_RIG:
            P, R = [(s * 0.130, 0, 1.000), (s * 0.220, 0, 1.000), (s * 0.330, 0, 1.000), (s * 0.440, 0, 1.000)], [0.070, 0.128, 0.128, 0.056]
        f.tube(P, R, c, n=13, sides=14, group="arm")
        for a in (-0.9, -0.1, 0.7):
            q = [np.array(p) + [s * r * 1.03 * sin(a) * 0.7, -r * 1.03 * cos(a), r * sin(a) * 0.7] for p, r in zip(spline(P, 7)[1:-1], np.interp(np.linspace(0, 1, 7), np.linspace(0, 1, 4), R)[1:-1])]
            f.tube(q, [0.004, 0.017, 0.004], WHITE, n=10, sides=6, flat=0.6, up=(0, 1, 0), group="arm")
    E, W = (-0.365, -0.050, 0.810), (-0.330, -0.215, 0.960)
    arm(f, (-0.190, 0, 1.000), E, W, 0.044, c, 1, skin, (1, 0, 0), (0, -1, 0.2), "fist", WHITE, 1.55)
    arm(f, (0.190, 0, 1.000), (0.375, 0.030, 0.800), (0.200, -0.060, 0.720), 0.044, c, -1, skin, (-0.3, 0.6, 0.6), (-1, -0.5, -0.4), "relax", WHITE, 1.55)
    if not cast.FOR_RIG:
        # hand mirror
        f.part = "hand" + side_of(-1)
        old = f.frame
        f.frame = Matrix.Translation((-0.312, -0.300, 0.975)) @ Euler((radians(-6), 0, radians(28))).to_matrix().to_4x4()
        f.tube([(0, 0, -0.095), (0, 0, 0.110)], [0.017, 0.013], BRASS, n=5, sides=8, group="hand")
        f.ball((0, 0, 0.235), (0.118, 0.014, 0.140), BRASS, 24, 8, group="hand")
        f.ball((0, -0.006, 0.235), (0.098, 0.014, 0.119), ("#dfeaf2", 0.08, 0.6), 24, 8, group="hand")
        f.ball((0, 0.006, 0.235), (0.098, 0.014, 0.119), ("#dfeaf2", 0.08, 0.6), 24, 8, group="hand")
        f.ball((0, 0, 0.385), 0.022, BRASS, 10, 6, group="hand")
        f.frame, f.part = old, ""
    else:  # worn, so that his hands are free
        f.part = "belt"
        f.tube([(-0.205, -0.050, 0.600), (-0.205, -0.050, 0.520)], [0.012], BRASS, n=3, sides=6)
        f.ball((-0.205, -0.050, 0.430), (0.070, 0.012, 0.084), BRASS, 16, 6)
        f.ball((-0.205, -0.055, 0.430), (0.057, 0.012, 0.070), "#dfeaf2", 16, 6)
        f.part = ""
    # ruff like a serving plate
    ruffle = lambda v: np.array([v[0], v[1], v[2] + 0.018 * cos(12 * np.arctan2(v[1], v[0])) * min(1, max(0, (np.hypot(v[0], v[1]) - 0.09) / 0.10))])
    f.loft([(1.085, 0.080, 0.080, 0), (1.092, 0.225, 0.205, -0.01), (1.108, 0.236, 0.215, -0.01), (1.124, 0.225, 0.205, -0.01), (1.130, 0.080, 0.080, 0)], WHITE, n=7, seg=72, bend=ruffle)
    H = Head(f, (0, -0.008, 1.125), skin, mouth, jaw=0.88, cheek=1.02, chin=0.006, long=0.004, nose=(0.024, 0.066, 0.026), nose_drop=-0.012, lid=(0.56, 0.44), look=(-0.7, -0.1), eye=1.10, brow="#7a3d20",
             brow_tilt=(-0.2, 1.2), brow_z=0.024, brow_r=0.008, blush=None, lip="#bd6a58", **{"yaw": -24, "tilt": 5, "nod": 7, **kw})
    d = MOUTHS[mouth][1] * 0.42
    beard(H, hair, 0.012, [ell((0, -0.100, 0.014 - d), (0.040, 0.044, 0.056))], cheek=0.108, side=0.27)
    H.moustache(hair, [(0.004, 0.158, 0.006), (0.044, 0.154, 0.010), (0.082, 0.176, 0.012)], [0.008, 0.011, 0.003])
    # ringlets
    f.loft([(-0.010, 0.130, 0.050, 0.105), (0.12, 0.168, 0.075, 0.100), (0.25, 0.186, 0.13, 0.055), (0.37, 0.186, 0.170, 0.010), (0.435, 0.110, 0.104, 0.010)], hair, n=9, seg=24, group="head")
    for s in (1, -1):
        for a, x, r0 in ((-0.050, 0.180, 0.038), (0.020, 0.200, 0.046), (0.090, 0.176, 0.044)):
            f.tube([(s * (x + 0.002 * k), a, 0.330 - 0.028 * k) for k in range(12)], [r0 * (0.66 if k % 2 else 1.0) * (1 - 0.02 * k) for k in range(12)], hair, n=24, sides=7, group="head")
        f.ball(H.at(s * 0.075, 0.350, 0.012), (0.044, 0.034, 0.030), hair, 10, 6, group="head")
    f.part = "hat"
    old = tipped(f, 0.350, (-6, -13, 0))
    droop = lambda v: np.array([v[0], v[1], v[2] + 0.9 * max(0, v[0] - 0.16) ** 1.3])
    f.loft([(0.0, 0.180, 0.174, 0), (0.08, 0.186, 0.180, 0), (0.115, 0.150, 0.146, 0), (0.125, 0.040, 0.040, 0)], dark, n=9, group="head")
    f.loft([(-0.004, 0.186, 0.180, 0), (0.004, 0.330, 0.300, 0), (0.014, 0.342, 0.310, 0), (0.022, 0.330, 0.300, 0), (0.024, 0.186, 0.180, 0)], dark, n=12, seg=36, bend=droop, group="head")
    f.loft([(0.020, 0.190, 0.184, 0), (0.050, 0.190, 0.184, 0)], BRASS, n=3, group="head")
    for col, lift, reach, y in ((c, 0.300, 0.500, 0.020), (WHITE, 0.230, 0.540, -0.080), (c, 0.150, 0.500, -0.150)):
        f.tube([(-0.100, y, 0.060), (0.020, y, 0.060 + lift * 0.8), (0.240, y + 0.03, 0.060 + lift), (0.420, y + 0.05, 0.040 + lift * 0.7), (reach, y + 0.05, lift * 0.35)], [0.016, 0.060, 0.082, 0.068, 0.020], col, n=18, sides=9, flat=0.35, up=(0, 1, 0), group="head")
    f.ball((-0.110, -0.150, 0.040), (0.034, 0.020, 0.034), BRASS, 12, 6, group="head")
    f.frame, f.part = old, ""
    return f


# --- Austria: Emperor Frederick III ------------------------------------------------------------------

def austria(mouth="oh", **kw):
    """The Holy Roman Empire's arch-sleepyhead, as his own century called him. Do not wake before the vote."""
    f = Figure("austria")
    c, dark, skin, hair = BOARD["austria"], "#141a19", "#ecb99b", "#c79a58"
    f.lean, f.size, fur = 5, 1.10, "#3b4644"
    shoes(f, INK, x=0.100, y=-0.260)
    gown = f.loft([(0.040, 0.345, 0.300, 0.02), (0.20, 0.372, 0.328, 0.0), (0.42, 0.362, 0.325, -0.010), (0.64, 0.300, 0.262, -0.010), (0.82, 0.236, 0.186, -0.004), (0.93, 0.150, 0.125, 0.0), (0.970, 0.090, 0.090, 0.0)],
                  c, n=20, folds=10, fold_depth=0.03, seg=44)
    f.hug(gown)
    for i, z in enumerate((0.16, 0.30, 0.44, 0.58)):
        for d in (-160, -135, -112, -90, -66, -42, -20, 20, 42, 66, 90, 112, 135, 160):
            spot(f, d, z + 0.06 * (abs(d) in (66, 20)), 0.022, BRASS)
    f.tube([(0.350 * cos(a), 0.02 + 0.306 * sin(a), 0.060) for a in np.linspace(0, 2 * pi, 24)], [0.040], fur, n=44, sides=9)
    f.loft([(0.700, 0.318, 0.262, -0.004), (0.78, 0.302, 0.236, -0.004), (0.90, 0.226, 0.170, 0.0), (0.980, 0.120, 0.112, 0.0)], fur, n=11)
    # both arms round a pillow with the eagle's own colours
    for s in (1, -1):
        arm(f, (s * 0.225, -0.01, 0.830), (s * 0.400, -0.130, 0.600), (s * 0.150, -0.405, 0.610 - 0.05 * s), 0.070, c, s, skin, (0, 1, 0.1), (-s, -0.10, 0.05), "relax", fur, 1.3)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(1)
        old = f.frame
        f.frame = Matrix.Translation((0.030, -0.350, 0.700)) @ Euler((radians(-8), radians(-10), 0)).to_matrix().to_4x4()
        cushion(f, 0.215, 0.165, 0.125, "#efe6d2", c)
        f.frame, f.part = old, ""
    else:  # worn, so that his hands are free
        f.part = "back"  # the pillow travels as a rucksack
        old = f.frame
        f.frame = Matrix.Translation((0, 0.330, 0.640)) @ Euler((radians(-8), 0, 0)).to_matrix().to_4x4()
        cushion(f, 0.200, 0.150, 0.105, "#efe6d2", c, "body")
        f.frame, f.part = old, ""
    H = Head(f, (0, -0.075, 0.970), skin, mouth, jaw=1.08, cheek=1.10, chin=0.020, long=0.012, lip="#bd8069", nose=(0.036, 0.070, 0.040), nose_drop=0.016, lid=0.48 if cast.FOR_RIG else 1.0, eye=1.05, brow="#a57c42",
             brow_tilt=(-0.9, -0.9), brow_z=0.022, brow_r=0.014, blush=None, **{"yaw": 4, "tilt": 17, "nod": -7, **kw})
    if not cast.FOR_RIG:
        for ob in [o for o in f.groups["head"] if o["part"].startswith("pupil")]:  # nobody at home
            ob.hide_render = True
        for s in (1, -1):  # closed eyes
            f.tube([H.at(s * (0.064 + x), 0.232 - 0.016 * (1 - (x / 0.036) ** 2), 0.024 if abs(x) < 0.03 else 0.012) for x in np.linspace(-0.036, 0.036, 7)], [0.0055], "#6b4630", n=10, sides=5, group="head")
    H.moustache(hair, [(0.004, 0.160, 0.008), (0.050, 0.152, 0.018), (0.092, 0.110, 0.020), (0.104, 0.030, 0.016), (0.100, -0.030, 0.004)], [0.013, 0.021, 0.019, 0.014, 0.004], n=18)
    bob(f, hair, -0.030, wide=0.208, back=0.192, open_at=60, flare=1.22)
    f.part = "hat"
    # the crown has started to slide
    old = tipped(f, 0.352, (-3, 11, 0))
    f.loft([(0.0, 0.188, 0.182, 0), (0.08, 0.200, 0.194, 0), (0.17, 0.176, 0.170, 0), (0.225, 0.104, 0.102, 0), (0.240, 0.03, 0.03, 0)], c, n=12, group="head")
    crown(f, 0.0, 0.202, 8, high=0.075)
    for q in ((0, 1), (1, 0)):
        P = [(-0.202, 0.050), (-0.222, 0.150), (-0.136, 0.262), (0, 0.300), (0.136, 0.262), (0.222, 0.150), (0.202, 0.050)]
        f.tube([(q[0] * r, q[1] * r, z) for r, z in P], [0.021], BRASS, n=22, sides=7, group="head")
    f.ball((0, 0, 0.326), 0.030, BRASS, 12, 7, group="head")
    f.tube([(0, 0, 0.345), (0, 0, 0.420)], [0.010], BRASS, n=2, sides=6, group="head")
    f.tube([(-0.030, 0, 0.390), (0.030, 0, 0.390)], [0.010], BRASS, n=2, sides=6, group="head")
    f.frame, f.part = old, ""
    return f


# --- The Turks: Mehmed the Conqueror --------------------------------------------------------------------

def turks(mouth="smirk", **kw):
    """Twenty-two, took Constantinople last year with the biggest guns there were, and kept a souvenir."""
    f = Figure("turks")
    c, dark, skin, hair = BOARD["turks"], "#0b7580", "#dba47a", "#4a2a1a"
    f.size = 1.04
    legs(f, mix(c, "#ffffff", 0.25), "#b8453a", top=0.50, spread=0.110, r=(0.076, 0.086, 0.046), turn=0.5)
    for s in (1, -1):  # full trousers gathered at the ankle, curled shoes
        f.part = "leg" + side_of(s)
        f.loft([(0.110, 0.055, 0.055, 0), (0.17, 0.100, 0.100, 0), (0.30, 0.106, 0.106, 0), (0.46, 0.070, 0.070, 0)], mix(c, "#ffffff", 0.25), n=10, seg=18, folds=8, fold_depth=0.05, bend=lambda v, s=s: v + np.array([s * 0.126, 0, 0]))
        f.tube([(s * 0.165, -0.130, 0.034), (s * 0.186, -0.210, 0.034), (s * 0.196, -0.250, 0.075), (s * 0.192, -0.225, 0.100)], [0.044, 0.026, 0.013, 0.006], "#b8453a", n=10, sides=8)
    f.part = "cape"
    f.loft([(0.120, 0.300, 0.060, 0.190), (0.35, 0.250, 0.056, 0.160), (0.60, 0.180, 0.050, 0.100), (0.72, 0.140, 0.040, 0.070)], c, n=10, folds=9, fold_depth=0.07, seg=40)  # coat tails
    f.part = ""
    kaftan = f.loft([(0.440, 0.232, 0.190, 0.0), (0.54, 0.176, 0.146, 0.0), (0.64, 0.146, 0.122, 0.0), (0.80, 0.196, 0.148, -0.010), (0.94, 0.244, 0.152, -0.008), (1.03, 0.214, 0.128, 0.0), (1.085, 0.120, 0.094, 0.004), (1.110, 0.074, 0.072, 0.006)],
                    c, n=20, folds=9, fold_depth=0.06, seg=44)
    f.hug(kaftan)
    for z in np.linspace(0.70, 0.92, 4):
        f.band([(-24, z), (0, z - 0.004), (24, z)], 0.010, BRASS, n=9, lift=0.014)
        f.button(0, z, 0.013)
    f.loft([(0.585, 0.166, 0.142, 0.0), (0.660, 0.160, 0.138, 0.0)], "#b8453a", n=4)
    fur = "#6b4630"
    f.tube([(-0.080, -0.158, 0.900), (-0.140, -0.110, 1.000), (-0.128, 0.030, 1.075), (0, 0.092, 1.095), (0.128, 0.030, 1.075), (0.140, -0.110, 1.000), (0.080, -0.158, 0.900)],
           [0.024, 0.054, 0.062, 0.060, 0.062, 0.054, 0.024], fur, n=26, sides=10)
    # cannonball balanced on one hand
    E, W = (-0.390, -0.040, 0.840), (-0.400, -0.180, 1.010)
    arm(f, (-0.215, 0, 0.985), E, W, 0.060, dark, 1, skin, (0.1, -0.1, 1), (-0.05, -1, 0.25), "open", BRASS, 1.12)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(-1)
        f.ball((-0.408, -0.245, 1.155), 0.118, ("#34343a", 0.45, 0.2), 22, 12, group="hand")
        f.part = ""
    else:  # worn, so that his hands are free
        f.part = "belt"
        f.ball((-0.200, -0.075, 0.480), 0.066, "#34343a", 14, 8)
        f.tube([(-0.165, -0.075, 0.620), (-0.195, -0.075, 0.540)], [0.010], BRASS, n=2, sides=5)
        f.part = ""
    # curved sword swung out to the side
    E, W = (0.420, 0.010, 0.840), (0.400, -0.120, 0.660)
    arm(f, (0.215, 0, 0.985), E, W, 0.060, dark, -1, skin, (-1, 0, 0), (0, -0.9, -0.3), "fist", BRASS, 1.12)
    if not cast.FOR_RIG:
        f.part = "hand" + side_of(1)
        f.tube([(0.360, -0.200, 0.720), (0.392, -0.200, 0.600)], [0.017], INK, n=3, sides=8, group="hand")
        f.ball((0.354, -0.200, 0.738), 0.026, BRASS, 10, 6, group="hand")
        f.tube([(0.330, -0.200, 0.585), (0.456, -0.200, 0.612)], [0.015], BRASS, n=3, sides=7, group="hand")
        f.tube([(0.394, -0.200, 0.590), (0.440, -0.200, 0.430), (0.510, -0.200, 0.290), (0.640, -0.200, 0.200)], [0.026, 0.032, 0.044, 0.004], ("#c9ced3", 0.25, 0.5), n=14, sides=8, flat=0.22, up=(0, 1, 0), group="hand")
        f.part = ""
    else:  # worn, so that his hands are free
        f.part = "belt"
        f.tube([(0.150, -0.130, 0.640), (0.200, -0.040, 0.590)], [0.016], INK, n=2, sides=6)
        f.tube([(0.200, -0.040, 0.590), (0.255, 0.080, 0.470), (0.270, 0.200, 0.380), (0.250, 0.320, 0.360)], [0.028, 0.032, 0.036, 0.008], "#b8453a", n=10, sides=7, flat=0.4)
        f.ball((0.140, -0.150, 0.655), 0.024, BRASS, 8, 5)
        f.part = ""
    for s in (1, -1):
        f.part = "sleeve" + side_of(s)
        P = [(s * 0.150, 0, 0.985), (s * 0.250, 0, 0.985), (s * 0.370, 0, 0.985)] if cast.FOR_RIG else [(s * 0.185, 0, 1.000), (s * 0.280, 0.0, 0.950), (s * 0.350, -0.010, 0.880)]
        f.tube(P, [0.078, 0.088, 0.104], c, n=8, sides=14, group="arm")
    f.part = ""
    H = Head(f, (0, 0.002, 1.110), skin, mouth, jaw=0.88, cheek=0.76, chin=0.014, nose=(0.028, 0.096, 0.044), nose_drop=0.026, lid=(0.42, 0.24), look=(-0.4, 0), brow=hair, brow_tilt=(0.9, 1.3),
             brow_z=0.002, brow_r=0.017, blush=None, lip="#a8604c", **{"yaw": -16, "nod": 7, "tilt": -3, **kw})
    d = MOUTHS[mouth][1] * 0.42
    beard(H, hair, 0.018, [ell((0, -0.108, 0.000 - d), (0.052, 0.050, 0.080))], cheek=0.130, side=0.30)
    H.moustache(hair, [(0.004, 0.152, 0.008), (0.060, 0.146, 0.020), (0.120, 0.150, 0.026), (0.168, 0.178, 0.050)], [0.010, 0.018, 0.012, 0.003], n=16)
    f.loft([(0.17, 0.11, 0.06, 0.105), (0.26, 0.174, 0.12, 0.055), (0.36, 0.168, 0.150, 0.012), (0.420, 0.090, 0.085, 0.010)], hair, n=9, seg=22, group="head")
    f.part = "hat"
    old = tipped(f, 0.350, (-4, 0, 0))
    f.loft([(0.10, 0.150, 0.146, 0), (0.32, 0.120, 0.116, 0), (0.440, 0.070, 0.068, 0), (0.470, 0.018, 0.018, 0)], "#b8453a", n=9, group="head")
    f.loft([(-0.015, 0.190, 0.184, 0), (0.06, 0.330, 0.314, 0), (0.16, 0.392, 0.372, 0), (0.27, 0.340, 0.324, 0), (0.335, 0.190, 0.182, 0)], c, n=14, seg=34, group="head")
    for k, (tilt, z, r) in enumerate(((0.44, 0.110, 0.366), (-0.44, 0.110, 0.366), (0.28, 0.215, 0.358), (-0.28, 0.215, 0.358), (0.0, 0.040, 0.306))):
        f.tube([(r * cos(a), r * 0.955 * sin(a), z + tilt * 0.24 * cos(a) + 0.018 * sin(a) * (1 if k % 2 else -1)) for a in np.linspace(0, 2 * pi, 26)],
               [0.034], WHITE if k == 1 else c, n=40, sides=7, group="head")
    f.ball((0, -0.372, 0.180), (0.030, 0.018, 0.036), ("#9c3030", 0.25, 0.0), 12, 7, group="head")
    f.tube([(0, -0.372, 0.200), (0.010, -0.385, 0.330), (0.050, -0.375, 0.430)], [0.014, 0.034, 0.006], "#b8453a", n=9, sides=8, flat=0.4, up=(0, 1, 0), group="head")  # plume
    f.frame, f.part = old, ""
    return f


CAST = dict(venice=venice, milan=milan, florence=florence, papacy=papacy, naples=naples, france=france, austria=austria, turks=turks)

# as rig.py knows them: the two boards both have a France and an Austria
cast.CAST.update({n + "_1454": build for n, build in CAST.items()})
cast.BOARD.update({n + "_1454": c for n, c in BOARD.items()})

# in trunks: shoulders, waist, belly, top of the legs, leg thickness (see cast.FIGURES)
cast.FIGURES.update({n + "_1454": v for n, v in dict(
    venice=(0.150, 0.112, 0.100, 0.60, 0.060), milan=(0.290, 0.250, 0.230, 0.42, 0.100), florence=(0.118, 0.098, 0.088, 0.68, 0.048), papacy=(0.165, 0.172, 0.172, 0.34, 0.070),
    naples=(0.200, 0.165, 0.170, 0.46, 0.072), france=(0.155, 0.112, 0.100, 0.60, 0.054), austria=(0.195, 0.215, 0.225, 0.46, 0.080), turks=(0.215, 0.160, 0.145, 0.54, 0.080)).items()})


def bather(name, mouth="smile", **kw):
    """Bare-chested in plain trunks, with a towel of his colour round the neck: it shows from every side."""
    f = cast.swimmer(name, mouth, plain=True, **kw)
    c, n, y, w = cast.BOARD[name], f.neck, f.head.neck_y, cast.FIGURES[name][0]
    f.part = "towel"
    front = [f.on(s * 24, n - d, 0.020)[0] for s in (-1, 1) for d in (0.36, 0.24, 0.13)]
    L, R = front[:3], front[3:][::-1]
    path = [*L, (-w * 0.62, y * 0.8 - 0.010, n - 0.022), (-w * 0.34, y + 0.082, n - 0.006), (0, y + 0.104, n - 0.004), (w * 0.34, y + 0.082, n - 0.006), (w * 0.62, y * 0.8 - 0.010, n - 0.022), *R]
    f.tube(path, [0.036, 0.040, 0.044, 0.048, 0.048, 0.048, 0.048, 0.048, 0.044, 0.040, 0.036], c, n=30, sides=8)
    f.part = ""
    return f


for _n in list(CAST):
    cast.CAST[_n + "_1454_swim"] = lambda mouth="smile", _n=_n + "_1454", **kw: bather(_n, mouth, **kw)
