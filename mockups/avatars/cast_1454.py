"""The eight rulers of the Italy board, 1454, in the same style as the seven of 1901. Rough figures for judging looks.

Main colour = the villa's Italy board. The looks follow period or near-period portraits (see README); where a sitter
wore another colour (Sforza's cap and Charles's doublet were red), the board colour wins so nobody is mistaken for Florence.
"""
from math import cos, pi, radians, sin

import numpy as np
from mathutils import Euler, Matrix, Vector

from cast import BRASS, CREAM, INK, MOUTHS, WHITE, Head, arm, beard, legs, mix, side_of
from kit import Figure, ell, spline

BOARD = dict(venice="#dda23c", milan="#6d9a5f", florence="#b04a3a", papacy="#a58ab0",
             naples="#c98490", france="#6c9fd2", austria="#5a5c63", turks="#62aaa1")
STEEL = ("#aeb4ba", 0.30, 0.55)
SABLE = "#5a4132"


def shoes(f, colour, x=0.075, y=-0.150, spread=0.02):
    """Toes under a long gown, with short hidden legs."""
    legs(f, colour, colour, top=0.40, spread=x, r=(0.060, 0.055, 0.050), turn=spread * 10)
    for s in (1, -1):
        f.ball((s * (x + spread), y, 0.036), (0.050, 0.075, 0.034), colour, 12, 6)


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


def tipped(f, z, about=(0, 0, 0)):
    old = f.frame
    f.frame = old @ Matrix.Translation((0, 0, z)) @ Euler([radians(a) for a in about]).to_matrix().to_4x4()
    return old


def nape(f, colour):
    f.loft([(0.15, 0.10, 0.06, 0.105), (0.25, 0.174, 0.12, 0.055), (0.36, 0.172, 0.150, 0.012)], colour, n=8, seg=22, group="head")


# --- Venice: Doge Francesco Foscari ---------------------------------------------------------

def venice(mouth="smile", **kw):
    """Eighty years old, thirty of them as doge, and still not giving up the hat."""
    f = Figure("venice")
    c, dark, skin, ermine = BOARD["venice"], "#b57a24", "#e6b394", "#f1ebdf"
    shoes(f, "#8a2f2a")
    gown = f.loft([(0.030, 0.310, 0.265, 0.02), (0.20, 0.285, 0.245, 0.01), (0.50, 0.232, 0.200, 0.0), (0.76, 0.205, 0.168, -0.006), (0.92, 0.188, 0.138, -0.010),
                   (0.985, 0.130, 0.105, -0.010), (1.010, 0.080, 0.078, -0.010)], c, n=20, folds=11, fold_depth=0.045, seg=44)
    f.hug(gown)
    for i, z in enumerate((0.10, 0.22, 0.34, 0.46, 0.58)):  # big woven flowers
        for d in range(-90 + 18 * (i % 2), 91, 36):
            spot(f, d, z, 0.034, dark)
            spot(f, d, z, 0.016, "#8a2f2a", 0.008)
    cape = f.loft([(0.740, 0.258, 0.210, -0.006), (0.80, 0.250, 0.198, -0.008), (0.90, 0.216, 0.160, -0.010), (0.975, 0.150, 0.118, -0.010), (1.020, 0.096, 0.090, -0.010)], ermine, n=12)
    f.hug(cape)
    for z, off in ((0.775, 0), (0.845, 11), (0.915, 0)):
        for d in range(-88 + off, 92, 22):
            p, _ = f.on(d, z, 0.003)
            f.ball(p, (0.0075, 0.006, 0.014), INK, 6, 4)
    for z in (0.775, 0.840, 0.905, 0.965):  # big round golden buttons
        f.button(0, z, 0.021)
    for s in (1, -1):
        E, W = (s * 0.290, -0.050, 0.690), (s * 0.060, -0.262, 0.655)
        arm(f, (s * 0.170, 0, 0.880), E, W, 0.052, c, s, skin, (0, 1, 0.1), (-s, -0.12, -0.05), "relax")
        bell(f, E, W, 0.062, 0.095, c, ermine)
    H = Head(f, (0, -0.030, 1.000), skin, mouth, jaw=0.96, cheek=0.90, chin=0.018, nose=(0.034, 0.078, 0.042), nose_drop=0.016, lid=0.42, look=(-0.3, 0), brow="#efe9df",
             brow_tilt=(-0.7, -0.7), brow_r=0.018, blush=None, **{"yaw": 30, "nod": -2, "tilt": 0, **kw})
    for s in (1, -1):  # deep lines of age
        f.tube([H.at(s * 0.052, 0.178, 0.001), H.at(s * 0.082, 0.140, 0.001), H.at(s * 0.086, 0.100, 0.0)], [0.003, 0.0045, 0.002], mix(skin, "#8a4a38", 0.35), n=7, sides=5, group="head")
    # white linen cap with strings, under the horned hat
    f.loft([(0.10, 0.120, 0.070, 0.085), (0.20, 0.196, 0.140, 0.052), (0.31, 0.196, 0.178, 0.012), (0.37, 0.182, 0.172, 0.0)], ermine, n=10, seg=26, group="head")
    f.part = "strap"
    for s in (1, -1):
        f.tube([(s * 0.180, -0.040, 0.24), (s * 0.176, -0.060, 0.12), (s * 0.150, -0.100, -0.010)], [0.026, 0.018, 0.006], ermine, n=9, sides=7, flat=0.5, up=(0, 1, 0), group="head")
    f.part = ""
    # corno ducale: rises to a rounded horn at the back
    horn = lambda v: np.array([v[0], v[1], v[2] + 0.45 * max(0, min(v[2], 0.52) - 0.40) * (v[1] / 0.17)])
    f.loft([(0.335, 0.192, 0.186, 0), (0.41, 0.196, 0.192, 0), (0.475, 0.184, 0.180, 0.012), (0.530, 0.142, 0.128, 0.052), (0.590, 0.098, 0.080, 0.098), (0.640, 0.070, 0.058, 0.120), (0.672, 0.026, 0.022, 0.120)], c, n=18, bend=horn, group="head")
    f.loft([(0.332, 0.200, 0.194, 0), (0.405, 0.202, 0.196, 0)], BRASS, n=3, group="head")
    for a in np.linspace(-pi * 0.92, -pi * 0.08, 7):
        f.ball((0.203 * cos(a), 0.197 * sin(a), 0.369), 0.015, ("#9c3030", 0.25, 0.0), 8, 5, group="head")
    return f


# --- Milan: Francesco Sforza ------------------------------------------------------------------

def milan(mouth="smile", **kw):
    """The hired soldier who kept the city. Built like the gate he came in through."""
    f = Figure("milan")
    c, dark, skin, hair = BOARD["milan"], "#3f5f42", "#d99f7d", "#4a3a30"
    legs(f, STEEL, STEEL[0], top=0.52, spread=0.125, r=(0.108, 0.084, 0.066), tall=0.30)
    for s in (1, -1):
        f.ball((s * 0.128, -0.050, 0.310), (0.066, 0.052, 0.060), STEEL, 14, 8)  # knee plates
    skirt = f.loft([(0.380, 0.300, 0.250, 0.0), (0.50, 0.262, 0.216, 0.0), (0.64, 0.226, 0.186, 0.0)], c, n=9, folds=12, fold_depth=0.10, seg=48)
    chest = f.loft([(0.630, 0.226, 0.186, 0.0), (0.74, 0.240, 0.204, -0.012), (0.88, 0.272, 0.216, -0.014), (1.00, 0.262, 0.174, -0.004), (1.075, 0.200, 0.126, 0.004), (1.115, 0.120, 0.100, 0.006)], c, n=16, square=0.25)
    belt = f.loft([(0.610, 0.240, 0.200, 0.0), (0.660, 0.238, 0.200, 0.0)], ("#5c4030", 0.5, 0.0), n=3)
    f.hug(belt)
    f.band([(-8, 0.635), (8, 0.635)], 0.032, BRASS, n=5, lift=0.010)
    f.hug(chest)
    f.patch(0.70, 1.06, lambda t: -44 + 6 * t, lambda t: 44 - 6 * t, STEEL, rows=12, cols=12, lift=0.022)  # breastplate
    f.band([(-46, 0.70), (0, 0.685), (46, 0.70)], 0.014, BRASS, n=16, lift=0.020)
    f.loft([(1.060, 0.150, 0.126, 0.004), (1.150, 0.122, 0.114, 0.004)], dark, n=4)
    for s in (1, -1):
        for k, (r, z) in enumerate(((0.098, 1.010), (0.090, 0.955))):  # shoulder plates
            f.ball((s * (0.262 + 0.018 * k), 0, z), (r, r * 1.02, r * 0.72), STEEL, 16, 8)
        arm(f, (s * 0.240, 0, 0.990), (s * 0.440, 0.030, 0.800), (s * 0.275, -0.090, 0.680), 0.074, c, -s, STEEL, (-s * 0.3, 1, 0), (-s, -0.25, -0.25), "fist", STEEL, 1.22)
    # sword on the hip
    f.tube([(0.300, 0.020, 0.600), (0.375, 0.110, 0.330), (0.420, 0.170, 0.130)], [0.024, 0.020, 0.010], ("#4a3329", 0.5, 0.0), n=6, sides=8, flat=0.5)
    f.tube([(0.300, 0.020, 0.600), (0.285, -0.004, 0.680)], [0.013], INK, n=3, sides=7)
    f.tube([(0.235, -0.030, 0.605), (0.365, 0.060, 0.600)], [0.011], BRASS, n=3, sides=7)
    f.ball((0.283, -0.008, 0.695), 0.022, BRASS)
    H = Head(f, (0, 0.0, 1.120), skin, mouth, jaw=1.22, cheek=1.05, nose=(0.044, 0.070, 0.042), nose_drop=0.012, lid=0.36, look=(-0.2, 0), brow=hair, brow_tilt=(0.6, 0.6), brow_r=0.017,
             blush=None, **{"yaw": -18, "nod": 3, **kw})
    d = MOUTHS[mouth][1] * 0.42
    f.part = "strap"
    f.ball((0, -0.066, 0.024 - d), (0.118, 0.068, 0.046), skin, 16, 8, group="head")  # second chin
    f.part = ""
    nape(f, hair)
    for s in (1, -1):  # curls below the cap
        for a, z in ((0.03, 0.270), (0.07, 0.225), (0.115, 0.200)):
            f.ball((s * (0.190 - a * 0.35), a, z), (0.034, 0.036, 0.036), hair, 10, 6, group="head")
    # tall cap that widens to a flat top
    old = tipped(f, 0.332, (-7, 9, 0))
    f.loft([(0.0, 0.186, 0.180, 0), (0.06, 0.196, 0.190, 0), (0.17, 0.246, 0.238, 0), (0.205, 0.266, 0.256, 0), (0.222, 0.252, 0.243, 0), (0.226, 0.05, 0.05, 0)], c, n=14, group="head")
    f.loft([(-0.004, 0.196, 0.190, 0), (0.052, 0.200, 0.194, 0)], dark, n=3, group="head")
    f.frame = old
    return f


# --- Florence: Cosimo de' Medici ----------------------------------------------------------------

def florence(mouth="smile", **kw):
    """Holds no office at all, only everybody's money."""
    f = Figure("florence")
    c, dark, skin, hair = BOARD["florence"], "#7f2f27", "#d8a988", "#cfc7bb"
    shoes(f, INK, x=0.062, y=-0.115)
    gown = f.loft([(0.030, 0.208, 0.178, 0.01), (0.20, 0.190, 0.162, 0.006), (0.55, 0.156, 0.132, 0.0), (0.85, 0.152, 0.124, -0.004), (1.02, 0.166, 0.118, -0.006),
                   (1.110, 0.128, 0.098, -0.006), (1.150, 0.076, 0.074, -0.006)], c, n=20, folds=10, fold_depth=0.055, seg=40)
    f.hug(gown)
    for i, z in enumerate(np.linspace(0.70, 1.06, 7)):
        f.button(0, z, 0.0095, dark)
    f.loft([(0.640, 0.163, 0.138, -0.001), (0.672, 0.163, 0.138, -0.001)], (INK, 0.45, 0.0), n=3)
    fur_collar(f, 1.112, 0.112, 0.094, 0.022, SABLE, -0.004, dip=0.016)
    # purse held out on one finger, the other hand counting
    E, W = (-0.250, 0.0, 0.850), (-0.215, -0.205, 0.905)
    arm(f, (-0.140, 0, 1.050), E, W, 0.048, c, 1, skin, (0.1, 0.1, 1), (0.05, -1, 0.05), "open")
    bell(f, E, W, 0.054, 0.078, c, SABLE)
    sack = np.array([-0.208, -0.290, 0.940])
    f.part = "hand" + side_of(-1)
    f.tube([sack + [0, 0, z] for z in (0.0, 0.045, 0.110, 0.150, 0.175)], [0.052, 0.086, 0.064, 0.022, 0.042], "#b98a54", n=12, sides=14, group="hand")
    f.tube([sack + [0.022 * cos(a), 0.022 * sin(a), 0.150] for a in np.linspace(0, 2 * pi, 10)], [0.006], dark, n=12, sides=5, group="hand")
    for x, y, z in ((-0.060, -0.02, 0.004), (0.058, -0.030, 0.004), (0.045, -0.050, 0.012)):
        f.ball(sack + [x, y, z], (0.019, 0.019, 0.006), BRASS, 12, 4, group="hand")
    f.part = ""
    E, W = (0.275, 0.0, 0.850), (0.115, -0.172, 0.915)
    arm(f, (0.140, 0, 1.050), E, W, 0.048, c, -1, skin, (0, 1, 0), (-1, -0.05, 0.22), "relax")
    bell(f, E, W, 0.054, 0.078, c, SABLE)
    H = Head(f, (0, -0.014, 1.140), skin, mouth, jaw=0.80, cheek=0.66, chin=0.022, long=0.012, nose=(0.031, 0.092, 0.042), nose_drop=0.026, lid=(0.30, 0.44), look=(-0.4, -0.1), brow="#8a8076",
             brow_tilt=(-0.4, 0.5), brow_r=0.012, blush=None, **{"yaw": -30, "nod": -4, "tilt": 3, **kw})
    for s in (1, -1):
        f.tube([H.at(s * 0.050, 0.180, 0.001), H.at(s * 0.078, 0.140, 0.001), H.at(s * 0.078, 0.095, 0.0)], [0.003, 0.005, 0.002], mix(skin, "#7a4434", 0.38), n=7, sides=5, group="head")
        f.tube([(s * 0.164, -0.020, 0.300), (s * 0.176, -0.020, 0.235), (s * 0.166, 0.010, 0.175)], [0.024, 0.026, 0.012], hair, n=7, sides=8, group="head")
    nape(f, hair)
    # soft round cap with a thick roll
    f.loft([(0.345, 0.182, 0.176, 0), (0.42, 0.190, 0.184, 0.012), (0.475, 0.160, 0.156, 0.022), (0.500, 0.060, 0.060, 0.026)], c, n=10, group="head")
    f.tube([(0.186 * cos(a), 0.180 * sin(a), 0.358 + 0.012 * sin(a)) for a in np.linspace(0, 2 * pi, 22)], [0.032], dark, n=34, sides=9, group="head")
    return f


# --- The Papacy: Nicholas V -----------------------------------------------------------------------

def papacy(mouth="smile", **kw):
    """Small, pale, quick, and never without a book. The hat is most of him."""
    f = Figure("papacy")
    c, dark, skin, alb = BOARD["papacy"], "#6a4f7e", "#f2d6c4", "#f3eee2"
    shoes(f, "#8a2f2a", x=0.060, y=-0.150)
    f.hug(f.loft([(0.030, 0.196, 0.172, -0.012), (0.30, 0.172, 0.152, -0.010), (0.60, 0.146, 0.126, -0.006), (0.80, 0.142, 0.110, -0.004), (0.880, 0.085, 0.078, 0.0)], alb, n=16, folds=12, fold_depth=0.06, seg=44))
    f.band([(0, 0.05), (0, 0.40), (0, 0.80)], 0.030, BRASS, n=14, lift=0.006)
    for z in (0.14, 0.27, 0.40):
        p, _ = f.on(0, z, 0.012)
        f.tube([p - Vector((0, 0, 0.034)), p + Vector((0, 0, 0.034))], [0.008], dark, n=2, sides=6)
        f.tube([p + Vector((-0.022, 0, 0.010)), p + Vector((0.022, 0, 0.010))], [0.008], dark, n=2, sides=6)
    # cope: a great stiff cloak, open down the front
    rings = spline([(0.030, 0.330, 0.270, 0.03), (0.30, 0.290, 0.245, 0.02), (0.55, 0.246, 0.206, 0.006), (0.74, 0.210, 0.158, 0.0), (0.850, 0.140, 0.110, 0.0), (0.885, 0.098, 0.092, 0.0)], 16)
    verts, faces, seg, edge = [], [], 40, {1: [], -1: []}
    for i, (z, rx, ry, y) in enumerate(rings):
        gap = radians(36 - 24 * (i / 15) ** 1.5)
        for j in range(seg):
            a = gap + (2 * pi - 2 * gap) * j / (seg - 1)
            w = 1 + 0.035 * max(0, 1 - i / 10) * cos(9 * a)
            verts.append((rx * w * sin(a), y - ry * w * cos(a), z))
        edge[1].append(verts[-seg])
        edge[-1].append(verts[-1])
    faces = [(i * seg + j, i * seg + j + 1, i * seg + j + 1 + seg, i * seg + j + seg) for i in range(15) for j in range(seg - 1)]
    f.mesh(verts, faces, c)
    f.mesh([Vector(v) * 0.985 for v in verts], [q[::-1] for q in faces], dark)
    for s in (1, -1):
        f.tube(edge[s], [0.022], BRASS, n=22, sides=8, flat=0.6)
    f.tube([verts[j] for j in range(seg)], [0.014], BRASS, n=44, sides=6)
    f.ball((0, -0.128, 0.815), (0.036, 0.016, 0.036), BRASS, 14, 6)
    f.ball((0, -0.143, 0.815), (0.016, 0.010, 0.016), ("#9c3030", 0.25, 0.0), 10, 5)
    # one hand blessing, the other hugging a book
    E, W = (-0.255, -0.030, 0.640), (-0.262, -0.190, 0.790)
    arm(f, (-0.135, 0, 0.790), E, W, 0.044, alb, 1, skin, (0.1, -1, 0.1), (-0.05, -0.15, 1), "open", BRASS, 1.2)
    E, W = (0.250, -0.030, 0.620), (0.085, -0.228, 0.590)
    arm(f, (0.135, 0, 0.790), E, W, 0.044, alb, 1, skin, (0, 1, 0.1), (-1, -0.12, 0.05), "relax", BRASS, 1.2)
    f.part = "hand" + side_of(1)
    box(f, (0.050, -0.205, 0.620), (0.170, 0.046, 0.215), (0, 9, 0), "#8a2f2a")
    box(f, (0.054, -0.205, 0.620), (0.168, 0.034, 0.200), (0, 9, 0), CREAM)
    f.part = ""
    H = Head(f, (0, -0.004, 0.880), skin, mouth, jaw=0.84, cheek=0.76, chin=0.004, lip="#c98a7a", nose=(0.024, 0.044, 0.028), lid=0.10, look=(0.15, 0.1), eye=1.10, brow="#5a4a44", brow_tilt=(-0.5, -0.5), brow_z=0.010,
             brow_r=0.010, blush=None, **{"yaw": 14, "tilt": -4, "nod": 3, **kw})
    f.loft([(0.17, 0.11, 0.05, 0.110), (0.25, 0.172, 0.11, 0.06), (0.36, 0.172, 0.150, 0.012)], "#6b5a50", n=7, seg=20, group="head")
    for s in (1, -1):  # ribbons at the back of the tiara
        f.tube([(s * 0.095, 0.150, 0.34), (s * 0.150, 0.165, 0.18), (s * 0.185, 0.150, 0.00)], [0.022, 0.028, 0.032], dark, n=8, sides=6, flat=0.25, up=(0, 1, 0), group="head")
    # tall triple crown
    f.loft([(0.335, 0.180, 0.174, 0), (0.44, 0.188, 0.182, 0), (0.58, 0.176, 0.170, 0), (0.70, 0.136, 0.132, 0), (0.79, 0.072, 0.070, 0), (0.820, 0.016, 0.016, 0)], WHITE, n=18, group="head")
    for z, r, k in ((0.340, 0.186, 10), (0.480, 0.190, 10), (0.610, 0.172, 8)):
        f.loft([(z, r, r * 0.97, 0), (z + 0.034, r * 1.01, r * 0.98, 0)], BRASS, n=3, group="head")
        for i in range(k):
            a = 2 * pi * i / k - pi / 2
            p = np.array([r * 1.01 * cos(a), r * 0.98 * sin(a), z + 0.030])
            f.tube([p, p + [-0.008 * cos(a), -0.008 * sin(a), 0.044]], [0.017, 0.004], BRASS, n=3, sides=6, group="head")
    f.ball((0, 0, 0.835), 0.024, BRASS, 12, 7, group="head")
    f.tube([(0, 0, 0.850), (0, 0, 0.915)], [0.008], BRASS, n=2, sides=6, group="head")
    f.tube([(-0.024, 0, 0.890), (0.024, 0, 0.890)], [0.008], BRASS, n=2, sides=6, group="head")
    return f


# --- Naples: Alfonso the Magnanimous --------------------------------------------------------------

def naples(mouth="smile", **kw):
    """A king from Spain who took Naples, reads Livy on campaign and cuts his hair under a bowl."""
    f = Figure("naples")
    c, dark, skin, hair = BOARD["naples"], "#8f4a5a", "#dda685", "#4a3028"
    legs(f, STEEL, STEEL[0], top=0.50, spread=0.100, r=(0.094, 0.074, 0.058), tall=0.27)
    for s in (1, -1):
        f.ball((s * 0.103, -0.044, 0.285), (0.058, 0.046, 0.054), STEEL, 14, 8)
    tabard = f.loft([(0.335, 0.248, 0.196, 0.0), (0.46, 0.222, 0.176, 0.0), (0.62, 0.186, 0.150, 0.0), (0.78, 0.208, 0.164, -0.006), (0.91, 0.216, 0.146, -0.002), (0.985, 0.158, 0.110, 0.004), (1.025, 0.092, 0.086, 0.006)],
                    c, n=18, folds=8, fold_depth=0.07, seg=44)
    f.hug(tabard)
    for d in (-42, 42):
        f.band([(d * 1.05, 0.345), (d, 0.62), (d * 1.05, 0.93)], 0.013, BRASS, n=18, lift=0.008)
    for i in range(16):  # gold hem
        a, b = i * 22.5, (i + 1) * 22.5
        f.band([(a, 0.350), ((a + b) / 2, 0.350), (b, 0.350)], 0.014, BRASS, n=4, lift=0.008)
    f.loft([(0.600, 0.198, 0.162, 0.0), (0.642, 0.198, 0.162, 0.0)], ("#5c4030", 0.5, 0.0), n=3)
    f.ball((0, -0.165, 0.621), (0.032, 0.013, 0.027), BRASS)
    # open book, his own badge, on the chest
    for s in (1, -1):
        f.patch(0.705, 0.885, lambda t: min(0, s * 31), lambda t: max(0, s * 31), "#7a3040", rows=5, cols=6, lift=0.010)
        f.patch(0.718, 0.874, lambda t: min(s * 1.5, s * 28), lambda t: max(s * 1.5, s * 28), WHITE, rows=6, cols=6, lift=0.022)
    f.loft([(0.975, 0.128, 0.108, 0.004), (1.060, 0.106, 0.100, 0.004)], STEEL, n=4)
    # cape thrown back
    f.part = "cape"
    f.loft([(0.200, 0.275, 0.050, 0.215), (0.50, 0.246, 0.046, 0.185), (0.80, 0.210, 0.040, 0.150), (0.94, 0.165, 0.050, 0.100), (0.990, 0.110, 0.045, 0.080)], dark, n=12, folds=9, fold_depth=0.08, seg=40)
    f.part = ""
    for s in (1, -1):
        f.ball((s * 0.205, 0, 0.930), (0.080, 0.080, 0.062), STEEL, 16, 8)
    # mace held up like a sceptre
    E, W = (-0.330, -0.020, 0.760), (-0.350, -0.185, 0.860)
    arm(f, (-0.190, 0, 0.910), E, W, 0.058, STEEL, 1, STEEL, (1, 0, 0), (0, -1, 0.12), "fist", STEEL, 1.22)
    g = np.array([-0.335, -0.262, 0.872])
    f.part = "hand" + side_of(-1)
    f.tube([g + [0, 0, -0.150], g + [0.0, 0, 0.330]], [0.014], BRASS, n=4, sides=8, group="hand")
    f.ball(g + [0, 0, -0.158], 0.021, BRASS, group="hand")
    f.tube([g + [0, 0, z] for z in (0.300, 0.350, 0.400, 0.440)], [0.022, 0.046, 0.036, 0.010], BRASS, n=9, sides=10, group="hand")
    for i in range(6):
        a = pi * i / 3
        f.tube([g + [0.030 * cos(a), 0.030 * sin(a), 0.300], g + [0.066 * cos(a), 0.066 * sin(a), 0.350], g + [0.028 * cos(a), 0.028 * sin(a), 0.420]], [0.008, 0.012, 0.006], STEEL, n=6, sides=5, group="hand")
    f.part = ""
    arm(f, (0.190, 0, 0.910), (0.350, 0.035, 0.735), (0.215, -0.075, 0.625), 0.058, STEEL, -1, STEEL, (-0.4, 1, 0), (-1, -0.25, -0.35), "fist", STEEL, 1.22)
    H = Head(f, (0, 0.0, 1.035), skin, mouth, jaw=1.04, cheek=0.90, chin=0.012, nose=(0.033, 0.094, 0.046), nose_drop=0.016, lid=0.32, look=(-0.1, 0), brow=hair, brow_tilt=(0.2, 0.2),
             brow_z=-0.006, brow_r=0.013, blush=None, **{"yaw": -22, "nod": 4, **kw})
    bob(f, hair, 0.075, wide=0.206, back=0.190, open_at=66, fringe=0.338)
    old = tipped(f, 0.372, (4, 0, 0))
    crown(f, 0.0, 0.196, 10)
    f.frame = old
    return f


# --- France: Charles VII ---------------------------------------------------------------------------

def france(mouth="smile", **kw):
    """The well-served king: enormous shoulders, all of them padding, and a long sad face."""
    f = Figure("france")
    c, dark, skin = BOARD["france"], "#2f4f86", "#efc6aa"
    legs(f, dark, "#7a5238", top=0.62, spread=0.072, r=(0.072, 0.054, 0.042), turn=0.15)
    for s in (1, -1):  # pointed shoes
        f.tube([(s * 0.085, -0.120, 0.034), (s * 0.098, -0.205, 0.026), (s * 0.106, -0.280, 0.040)], [0.036, 0.022, 0.005], "#7a5238", n=7, sides=8)
    skirt = f.loft([(0.560, 0.178, 0.148, 0.0), (0.66, 0.160, 0.134, 0.0), (0.745, 0.134, 0.114, 0.0)], c, n=9, folds=16, fold_depth=0.09, seg=56)
    chest = f.loft([(0.740, 0.134, 0.114, 0.0), (0.84, 0.166, 0.140, -0.006), (0.97, 0.232, 0.160, -0.006), (1.055, 0.230, 0.136, 0.0), (1.110, 0.140, 0.100, 0.004), (1.140, 0.080, 0.076, 0.006)], c, n=16)
    f.hug(chest)
    for d in (-26, -13, 13, 26):  # pleats running down to the waist
        f.band([(d * 1.1, 1.05), (d * 1.05, 0.92), (d * 0.8, 0.76)], 0.007, mix(c, dark, 0.45), n=12, lift=0.006)
    f.loft([(0.725, 0.142, 0.122, 0.0), (0.762, 0.142, 0.122, 0.0)], ("#5c4030", 0.5, 0.0), n=3)
    f.ball((0, -0.124, 0.744), (0.022, 0.010, 0.022), BRASS)
    fur_collar(f, 1.110, 0.112, 0.094, 0.030, SABLE, 0.0, dip=0.018)
    fur_collar(f, 0.566, 0.176, 0.148, 0.021, SABLE, 0.0, dip=0.0)
    for s in (1, -1):
        # sleeves like bolsters, hands folded low
        f.part = "sleeve" + side_of(s)
        S, E, W = (s * 0.205, 0, 1.010), (s * 0.375, -0.020, 0.800), (s * 0.085, -0.225, 0.700)
        f.tube([(s * 0.180, 0, 1.050), (s * 0.300, 0, 1.010), (s * 0.360, -0.006, 0.900), (s * 0.350, -0.030, 0.800)], [0.070, 0.128, 0.122, 0.074], c, n=12, sides=14, group="arm")
        arm(f, S, E, W, 0.058, c, s, skin, (0, 1, 0.1), (-s, -0.10, -0.12), "relax", SABLE, 1.35)
    H = Head(f, (0, 0.002, 1.115), skin, mouth, jaw=0.86, cheek=0.80, long=0.004, lip="#c0826e", chin=0.006, nose=(0.038, 0.080, 0.054), nose_drop=0.036, lid=0.46, look=(0.1, -0.2), eye=0.92, brow="#a5876c",
             brow_tilt=(-1.2, -1.2), brow_r=0.009, blush=None, **{"yaw": 20, "tilt": 4, "nod": -2, **kw})
    for s in (1, -1):  # bags under the eyes
        f.tube([H.at(s * 0.036, 0.205, 0.0), H.at(s * 0.066, 0.196, 0.001), H.at(s * 0.096, 0.208, 0.0)], [0.002, 0.0055, 0.002], mix(skin, "#8a5a55", 0.30), n=7, sides=5, group="head")
    # broad hat with an upturned brim and gold zigzags
    old = tipped(f, 0.330, (3, 0, 0))
    f.loft([(0.0, 0.180, 0.174, 0), (0.09, 0.212, 0.204, 0), (0.18, 0.212, 0.204, 0), (0.232, 0.150, 0.146, 0), (0.246, 0.040, 0.040, 0)], dark, n=12, group="head")
    f.loft([(-0.010, 0.200, 0.192, 0), (0.006, 0.292, 0.278, 0), (0.050, 0.340, 0.322, 0), (0.078, 0.328, 0.310, 0), (0.048, 0.262, 0.250, 0), (0.030, 0.205, 0.198, 0)], dark, n=16, seg=32, group="head")
    zig = lambda r, z0, z1, k, sq=0.965: [(r(z) * cos(a), r(z) * sq * sin(a), z) for i, a in enumerate(np.linspace(-pi / 2, 1.5 * pi, 2 * k + 1)) for z in [z0 if i % 2 else z1]]
    for r, z0, z1, k in ((lambda z: 0.215, 0.100, 0.180, 10), (lambda z: 0.294 + (z - 0.006) * 1.10, 0.006, 0.052, 14)):
        P = zig(r, z0, z1, k)
        for a, b in zip(P, P[1:]):
            f.tube([a, b], [0.0068], BRASS, n=2, sides=5, group="head")
    f.frame = old
    return f


# --- Austria: Emperor Frederick III ------------------------------------------------------------------

def austria(mouth="smile", **kw):
    """The Holy Roman Empire's arch-sleepyhead, as his own century called him, under its heaviest crown."""
    f = Figure("austria")
    c, dark, skin, hair = BOARD["austria"], "#3a3b42", "#ecbfa2", "#c79a58"
    shoes(f, INK, x=0.080, y=-0.190)
    gown = f.loft([(0.030, 0.296, 0.245, 0.02), (0.25, 0.262, 0.218, 0.01), (0.55, 0.222, 0.184, 0.0), (0.85, 0.214, 0.160, -0.004), (1.00, 0.214, 0.138, -0.002), (1.080, 0.150, 0.105, 0.002), (1.120, 0.080, 0.076, 0.004)],
                  c, n=20, folds=10, fold_depth=0.05, seg=44)
    f.hug(gown)
    f.patch(0.05, 0.86, lambda t: -11, lambda t: 11, dark, rows=14, lift=0.005)
    for s in (1, -1):
        f.band([(s * 13, 0.05), (s * 13, 0.50), (s * 14, 0.86)], 0.042, SABLE, n=18, lift=0.016)
    for i, z in enumerate((0.12, 0.26, 0.40, 0.54, 0.68)):  # dull gold brocade
        for d in (-86, -58, -34, 34, 58, 86):
            spot(f, d, z + 0.05 * (abs(d) == 58), 0.024, "#8c7a4c")
    cape = f.loft([(0.850, 0.262, 0.202, -0.002), (0.92, 0.262, 0.188, -0.002), (1.02, 0.222, 0.148, 0.0), (1.095, 0.140, 0.112, 0.002), (1.130, 0.100, 0.094, 0.002)], SABLE, n=11)
    f.hug(cape)
    f.band([(-62, 1.045), (-38, 0.955), (0, 0.900), (38, 0.955), (62, 1.045)], 0.013, BRASS, n=26, lift=0.012)
    f.ball((0, -0.226, 0.862), (0.026, 0.012, 0.032), BRASS, 12, 6)
    # sceptre lowered like a walking stick, orb hugged like a pillow
    E, W = (-0.335, 0.0, 0.800), (-0.335, -0.150, 0.700)
    arm(f, (-0.190, 0, 0.990), E, W, 0.058, c, 1, skin, (1, 0, 0), (0, -1, 0), "fist")
    bell(f, E, W, 0.064, 0.088, c, SABLE)
    g = np.array([-0.322, -0.232, 0.700])
    f.part = "hand" + side_of(-1)
    f.tube([(g[0], g[1], 0.02), (g[0], g[1], 1.020)], [0.013], BRASS, n=3, sides=8, group="hand")
    f.ball((g[0], g[1], 1.035), 0.030, BRASS, 12, 7, group="hand")
    for a in range(4):
        q = np.array([0.028 * cos(a * pi / 2), 0.028 * sin(a * pi / 2), 0])
        f.tube([(g[0], g[1], 1.050), np.array([g[0], g[1], 1.090]) + q * 1.3, (g[0], g[1], 1.130)], [0.008, 0.013, 0.005], BRASS, n=5, sides=6, group="hand")
    f.part = ""
    E, W = (0.330, -0.010, 0.790), (0.130, -0.235, 0.725)
    arm(f, (0.190, 0, 0.990), E, W, 0.058, c, 1, skin, (0, 0.5, 1), (-1, -0.15, 0.05), "relax")
    bell(f, E, W, 0.064, 0.088, c, SABLE)
    f.part = "hand" + side_of(1)
    orb = np.array([0.045, -0.262, 0.815])
    f.ball(orb, 0.066, BRASS, 18, 10, group="hand")
    f.tube([orb + [0.068 * cos(a), 0.068 * sin(a), 0] for a in np.linspace(0, 2 * pi, 16)], [0.007], ("#9c3030", 0.3, 0.0), n=20, sides=5, group="hand")
    f.tube([orb + [0, 0, 0.060], orb + [0, 0, 0.130]], [0.009], BRASS, n=2, sides=6, group="hand")
    f.tube([orb + [-0.028, 0, 0.105], orb + [0.028, 0, 0.105]], [0.009], BRASS, n=2, sides=6, group="hand")
    f.part = ""
    H = Head(f, (0, 0.0, 1.120), skin, mouth, jaw=1.08, cheek=0.90, chin=0.034, long=0.010, blush=None, lip="#bd8069", nose=(0.033, 0.086, 0.044), nose_drop=0.020, lid=(0.72, 0.90), look=(0, -0.5), brow="#a57c42",
             brow_tilt=(-0.5, -0.9), brow_z=0.012, brow_r=0.017, **{"yaw": 16, "tilt": 9, "nod": -2, **kw})
    bob(f, hair, -0.045, wide=0.200, back=0.186, open_at=58, flare=1.16)
    # closed imperial crown over a dark red cap
    old = tipped(f, 0.350, (0, 0, 0))
    f.loft([(0.0, 0.186, 0.180, 0), (0.08, 0.194, 0.188, 0), (0.17, 0.168, 0.162, 0), (0.225, 0.100, 0.098, 0), (0.240, 0.03, 0.03, 0)], "#7d2b30", n=12, group="head")
    crown(f, 0.0, 0.198, 8, high=0.075)
    f.tube([(0, -0.196, 0.050), (0, -0.215, 0.150), (0, -0.130, 0.255), (0, 0, 0.292), (0, 0.130, 0.255), (0, 0.215, 0.150), (0, 0.196, 0.050)], [0.020], BRASS, n=22, sides=7, flat=0.5, up=(1, 0, 0), group="head")
    f.tube([(-0.198, 0, 0.050), (-0.215, 0, 0.150), (-0.130, 0, 0.255), (0, 0, 0.290), (0.130, 0, 0.255), (0.215, 0, 0.150), (0.198, 0, 0.050)], [0.020], BRASS, n=22, sides=7, group="head")
    f.ball((0, 0, 0.318), 0.028, BRASS, 12, 7, group="head")
    f.tube([(0, 0, 0.335), (0, 0, 0.405)], [0.009], BRASS, n=2, sides=6, group="head")
    f.tube([(-0.027, 0, 0.378), (0.027, 0, 0.378)], [0.009], BRASS, n=2, sides=6, group="head")
    f.frame = old
    return f


# --- The Turks: Mehmed the Conqueror --------------------------------------------------------------------

def turks(mouth="smile", **kw):
    """Twenty-two, took Constantinople last year, and wonders what else is open."""
    f = Figure("turks")
    c, dark, skin, hair = BOARD["turks"], "#2f6a66", "#e6b48e", "#5b3522"
    shoes(f, "#b8862f", x=0.085, y=-0.165)
    kaftan = f.loft([(0.060, 0.262, 0.214, 0.01), (0.30, 0.226, 0.184, 0.0), (0.58, 0.176, 0.146, 0.0), (0.72, 0.170, 0.140, 0.0), (0.90, 0.206, 0.146, -0.004), (1.01, 0.206, 0.128, 0.0), (1.075, 0.140, 0.098, 0.006), (1.110, 0.078, 0.074, 0.008)],
                    c, n=20, folds=9, fold_depth=0.05, seg=44)
    f.hug(kaftan)
    f.patch(0.075, 0.99, lambda t: -14 + 4 * t, lambda t: 14 - 4 * t, "#e3c98e", rows=16, lift=0.007)
    for z in np.linspace(0.70, 0.94, 5):  # frog fastenings
        f.band([(-20, z), (0, z - 0.004), (20, z)], 0.008, BRASS, n=9, lift=0.014)
        f.button(0, z, 0.012)
    for r, d0, z0 in ((0.026, 40, 0.42), (0.026, -40, 0.42), (0.026, 34, 0.22), (0.026, -34, 0.22), (0.022, 62, 0.32), (0.022, -62, 0.32)):  # tulip dots on the cloth
        spot(f, d0, z0, r * 1.3, dark)
        spot(f, d0, z0, r * 0.6, "#e3c98e", 0.008)
    f.loft([(0.610, 0.186, 0.156, 0.0), (0.672, 0.184, 0.154, 0.0)], "#b8453a", n=4)
    f.tube([(0.070, -0.160, 0.700), (-0.040, -0.182, 0.610)], [0.013, 0.011], STEEL, n=3, sides=7)  # dagger in the sash
    f.ball((0.078, -0.158, 0.712), 0.019, BRASS)
    # broad fur collar lying open on the shoulders
    fur = "#6b4630"
    f.tube([(-0.070, -0.150, 0.900), (-0.128, -0.106, 1.000), (-0.120, 0.030, 1.075), (0, 0.092, 1.095), (0.120, 0.030, 1.075), (0.128, -0.106, 1.000), (0.070, -0.150, 0.900)],
           [0.022, 0.050, 0.058, 0.056, 0.058, 0.050, 0.022], fur, n=26, sides=10)
    f.tube([(0.0, -0.076, 1.050), (0, -0.040, 1.120)], [0.036, 0.040], skin, n=2, sides=8)
    # one fist on the hip, the other hand closing on the world
    E, W = (0.345, 0.020, 0.820), (0.215, -0.070, 0.690)
    arm(f, (0.185, 0, 0.990), E, W, 0.058, dark, -1, skin, (-0.4, 1, 0), (-1, -0.25, -0.35), "fist", BRASS, 1.12)
    E, W = (-0.310, -0.060, 0.800), (-0.320, -0.235, 0.930)
    arm(f, (-0.185, 0, 0.990), E, W, 0.058, dark, 1, skin, (0.45, -0.2, 0.9), (0.05, -0.75, 0.65), "open", BRASS, 1.12)
    for s in (1, -1):  # short outer sleeves
        f.part = "sleeve" + side_of(s)
        f.tube([(s * 0.170, 0, 1.000), (s * 0.240, 0.004, 0.930), (s * 0.292, 0.0 if s > 0 else -0.030, 0.852)], [0.074, 0.078, 0.092], c, n=8, sides=14, group="arm")
    f.part = ""
    H = Head(f, (0, 0.002, 1.110), skin, mouth, jaw=0.86, cheek=0.74, chin=0.010, nose=(0.028, 0.092, 0.046), nose_drop=0.034, lid=0.28, look=(-0.1, 0), brow=hair, brow_tilt=(0.3, 0.9),
             brow_z=0.004, brow_r=0.012, blush=None, **{"yaw": -24, "nod": 4, "tilt": -2, **kw})
    d = MOUTHS[mouth][1] * 0.42
    beard(H, hair, 0.013, [ell((0, -0.098, 0.010 - d), (0.044, 0.044, 0.060))], cheek=0.118, side=0.28)
    H.moustache(hair, [(0.004, 0.154, 0.006), (0.044, 0.148, 0.012), (0.090, 0.126, 0.012)], [0.009, 0.014, 0.005])
    nape(f, hair)
    # great white turban wound round a red ribbed cap
    old = tipped(f, 0.350, (-4, 0, 0))
    f.loft([(0.10, 0.140, 0.136, 0), (0.28, 0.118, 0.114, 0), (0.365, 0.066, 0.064, 0), (0.390, 0.018, 0.018, 0)], "#b8453a", n=9, group="head")
    f.loft([(-0.015, 0.186, 0.180, 0), (0.05, 0.285, 0.272, 0), (0.14, 0.326, 0.310, 0), (0.23, 0.285, 0.272, 0), (0.285, 0.165, 0.158, 0)], WHITE, n=12, seg=32, group="head")
    for k, (tilt, z, r) in enumerate(((0.40, 0.095, 0.312), (-0.40, 0.095, 0.312), (0.24, 0.185, 0.302), (-0.24, 0.185, 0.302), (0.0, 0.040, 0.268))):
        f.tube([(r * cos(a), r * 0.955 * sin(a), z + tilt * 0.24 * cos(a) + 0.018 * sin(a) * (1 if k % 2 else -1)) for a in np.linspace(0, 2 * pi, 26)],
               [0.030], WHITE if k % 2 else "#e6dfcf", n=40, sides=7, group="head")
    f.frame = old
    return f


CAST = dict(venice=venice, milan=milan, florence=florence, papacy=papacy, naples=naples, france=france, austria=austria, turks=turks)
