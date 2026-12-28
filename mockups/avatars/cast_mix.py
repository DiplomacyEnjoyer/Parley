"""Characters for the extra maps: any body with any head, in whatever colour the player has.

Sean, 28 December: not every map needs its own men; "random avatars that we mix and match", which change to the colour you
play. A body returns where its neck is; a head is built onto any neck. All of them are mainly the player's colour, hat
included, so that nobody has to look for it.
"""
from math import cos, pi, radians, sin

import numpy as np

import cast
from cast import BRASS, CREAM, INK, MOUTHS, WHITE, Head, arm, beard, epaulettes, hat, legs, medal, mix, side_of
from cast_1454 import box, drape, fur_collar, tipped
from kit import Figure, ell

LEATHER, STEEL = "#6b4630", ("#aeb4ba", 0.30, 0.55)


# --- Bodies ---------------------------------------------------------------------------------------

def toga(f, c, skin):
    """Senator: bare legs, sandals and far too much cloth."""
    legs(f, skin, LEATHER, top=0.52, spread=0.090, r=(0.080, 0.062, 0.046))
    gown = f.loft([(0.240, 0.215, 0.185, 0.0), (0.42, 0.200, 0.172, 0.0), (0.62, 0.196, 0.172, -0.010), (0.80, 0.206, 0.170, -0.012), (0.95, 0.206, 0.136, 0.0), (1.03, 0.140, 0.100, 0.0), (1.065, 0.080, 0.076, 0.0)], c, n=20, folds=11, fold_depth=0.05, seg=44)
    f.hug(gown)
    deep = mix(c, INK, 0.35)
    for k, lift in enumerate((0.020, 0.032, 0.044)):  # folds slung from the left shoulder to the right hip
        f.band([(150, 0.98 - 0.05 * k), (75, 1.00 - 0.05 * k), (36, 0.92 - 0.06 * k), (0, 0.80 - 0.07 * k), (-40, 0.66 - 0.06 * k), (-90, 0.58 - 0.05 * k), (-140, 0.62 - 0.05 * k), (-180, 0.78 - 0.05 * k), (-210, 0.98 - 0.05 * k)], 0.036, deep if k != 1 else c, n=42, lift=lift)
    f.band([(-179, 0.262), (-120, 0.262), (-60, 0.262), (0, 0.262), (60, 0.262), (120, 0.262), (179, 0.262)], 0.014, BRASS, n=44, lift=0.010)
    f.ball((0.130, -0.118, 0.985), (0.034, 0.018, 0.034), BRASS, 12, 6)
    for s, p in ((1, ((0.330, -0.010, 0.760), (0.200, -0.160, 0.860))), (-1, ((-0.340, 0.0, 0.900), (-0.420, -0.060, 1.110)))):
        arm(f, (s * 0.180, 0, 0.960), *p, 0.058, skin, -s, skin, (0, -1, 0.2), (0, -0.2, 1) if s < 0 else None, "open" if s < 0 else "fist", BRASS, 1.10)
        f.part = "sleeve" + side_of(s)
        S, E = np.array((s * 0.180, 0, 0.960)), np.array(p[0])
        if cast.FOR_RIG:
            E = S + [s * 0.235, 0, 0]
        f.tube([S * 1.1 - E * 0.1, S * 0.6 + E * 0.4, S * 0.35 + E * 0.65], [0.082, 0.090, 0.094], c, n=6, sides=14, group="arm")
        f.part = ""
    return 0, 0.004, 1.060


def general(f, c, skin):
    """More medals than battles."""
    legs(f, mix(c, INK, 0.55), INK, top=0.50, spread=0.105, r=(0.098, 0.069, 0.063), tall=0.27)
    coat = f.loft([(0.36, 0.236, 0.196, 0.0), (0.48, 0.222, 0.186, 0.0), (0.62, 0.208, 0.180, -0.006), (0.80, 0.226, 0.186, -0.008), (0.95, 0.240, 0.166, 0.0), (1.045, 0.200, 0.128, 0.004), (1.095, 0.115, 0.096, 0.006)], c, n=20, square=0.3)
    f.hug(f.loft([(0.600, 0.217, 0.190, -0.005), (0.655, 0.217, 0.191, -0.006)], (INK, 0.4, 0.0), n=3, square=0.3))
    f.band([(-9, 0.628), (9, 0.628)], 0.034, BRASS, n=5, lift=0.010)
    f.hug(coat)
    for s in (1, -1):
        for z in (0.42, 0.52, 0.74, 0.84, 0.94):
            f.button(s * (13 + (z - 0.4) * 8), z, 0.016)
    f.band([(58, 1.00), (28, 0.90), (-6, 0.78), (-40, 0.67)], 0.026, CREAM, n=22, lift=0.014)
    epaulettes(f, 1.045, 0.205)
    for i, z in enumerate((0.915, 0.820)):
        for j, d in enumerate((-22, -33, -44)):
            medal(f, d, z, ("#8f3f38", CREAM, "#35579a")[(i + j) % 3], 0.017)
    f.loft([(1.060, 0.132, 0.116, 0.0), (1.135, 0.116, 0.108, 0.0)], mix(c, INK, 0.45), n=4)
    for s in (1, -1):
        arm(f, (s * 0.206, 0, 0.985), (s * 0.390, 0.040, 0.800), (s * 0.245, -0.085, 0.685), 0.066, c, -s, WHITE, (-s * 0.3, 1, 0), (-s, -0.25, -0.25), "fist", mix(c, INK, 0.45), 1.18)
    return 0, 0.0, 1.105


def suit(f, c, skin):
    """Statesman or salesman, hard to say."""
    legs(f, c, INK, top=0.62, spread=0.080, r=(0.084, 0.066, 0.056))
    coat = f.loft([(0.55, 0.178, 0.148, 0.0), (0.68, 0.170, 0.144, 0.0), (0.82, 0.164, 0.136, 0.0), (0.98, 0.186, 0.136, 0.0), (1.10, 0.190, 0.118, 0.004), (1.165, 0.140, 0.098, 0.006), (1.200, 0.076, 0.072, 0.008)], c, n=20)
    f.hug(coat)
    f.patch(0.84, 1.175, lambda t: -3 - 19 * t, lambda t: 3 + 19 * t, WHITE, rows=9, cols=8, lift=0.008)
    deep = mix(c, INK, 0.45)
    f.band([(0, 1.165), (0, 1.12)], 0.018, deep, n=4, lift=0.020)
    f.band([(0, 1.120), (0, 0.98), (0, 0.84)], 0.021, deep, n=12, lift=0.018)
    for s in (1, -1):
        f.band([(s * 5, 0.82), (s * 15, 0.96), (s * 27, 1.09), (s * 44, 1.165)], 0.028, mix(c, INK, 0.18), n=16, lift=0.014)
    for z in (0.76, 0.68):
        f.button(3, z, 0.012, INK)
    f.band([(33, 1.000), (44, 1.004)], 0.015, WHITE, n=5, lift=0.012)
    arm(f, (0.164, 0, 1.100), (0.290, 0.010, 0.880), (0.360, -0.170, 0.940), 0.056, c, -1, skin, (0, 0, 1), (0.3, -1, 0.1), "open", WHITE, 1.04)
    arm(f, (-0.164, 0, 1.100), (-0.255, 0.010, 0.860), (-0.255, -0.040, 0.650), 0.056, c, 1, skin, (1, 0.1, 0), None, "relax", WHITE, 1.04)
    return 0, 0.006, 1.190


def poncho(f, c, skin):
    """Has come a long way and is not saying why."""
    legs(f, "#7a5c42", LEATHER, top=0.52, spread=0.105, r=(0.088, 0.070, 0.056), tall=0.24, turn=0.4)
    f.loft([(0.460, 0.160, 0.140, 0.0), (0.70, 0.160, 0.140, 0.0), (0.90, 0.150, 0.120, 0.0)], CREAM, n=6)
    corner = lambda v: np.array([v[0], v[1], v[2] - 0.13 * max(0, abs(cos(np.arctan2(v[1], v[0]))) ** 0.5 * -1 + 1) * min(1, max(0, (1.0 - v[2]) / 0.4))])
    cloth = f.loft([(0.520, 0.330, 0.262, 0.0), (0.66, 0.300, 0.236, 0.0), (0.82, 0.264, 0.200, 0.0), (0.95, 0.220, 0.156, 0.0), (1.030, 0.140, 0.112, 0.0), (1.070, 0.090, 0.088, 0.0)], c, n=18, folds=9, fold_depth=0.04, seg=44)
    f.hug(cloth)
    turn = [d for d in range(-180, 181, 15)]
    f.band([(d, 0.585) for d in turn], 0.018, CREAM, n=60, lift=0.008)
    f.band([(d, 0.665 + (0.022 if i % 2 else -0.022)) for i, d in enumerate(turn)], 0.013, mix(c, INK, 0.5), n=74, lift=0.008)
    f.band([(d, 0.745) for d in turn], 0.018, CREAM, n=60, lift=0.008)
    f.tube([(0.095 * sin(a), -0.092 * cos(a), 1.060 - 0.012 * cos(a)) for a in np.linspace(0, 2 * pi, 17)], [0.034], mix(c, INK, 0.35), n=24, sides=8)  # neckerchief
    arm(f, (0.180, 0, 0.930), (0.360, 0.030, 0.780), (0.300, -0.120, 0.640), 0.060, c, -1, skin, (-0.5, 0.4, 0), None, "fist", LEATHER, 1.15)
    arm(f, (-0.180, 0, 0.930), (-0.345, -0.010, 0.760), (-0.330, -0.120, 0.570), 0.060, c, 1, skin, (0.5, 0.4, 0), None, "relax", LEATHER, 1.15)
    return 0, 0.0, 1.075


def robe(f, c, skin):
    """Prophet, monk or tax collector."""
    legs(f, LEATHER, LEATHER, top=0.42, spread=0.080, r=(0.060, 0.055, 0.050))
    gown = f.loft([(0.040, 0.262, 0.226, 0.0), (0.26, 0.244, 0.214, 0.0), (0.52, 0.222, 0.204, -0.010), (0.70, 0.212, 0.196, -0.014), (0.86, 0.212, 0.166, -0.004), (0.96, 0.156, 0.120, 0.0), (1.010, 0.086, 0.082, 0.0)], c, n=22, folds=10, fold_depth=0.045, seg=44)
    f.hug(gown)
    f.loft([(0.560, 0.236, 0.214, -0.011), (0.600, 0.234, 0.213, -0.012)], CREAM, n=3)
    for x, z in ((0.040, 0.250), (0.075, 0.320)):  # the ends of the cord
        f.tube([(x, -0.226, 0.580), (x + 0.004, -0.236, 0.44), (x + 0.010, -0.234, z)], [0.011], CREAM, n=8, sides=6)
        f.ball((x + 0.010, -0.236, z), 0.021, CREAM, 8, 5)
    deep = mix(c, INK, 0.35)
    f.tube([(0.150 * sin(a), 0.020 - 0.128 * cos(a), 0.965 - 0.050 * cos(a)) for a in np.linspace(0, 2 * pi, 19)], [0.052], deep, n=28, sides=10)  # hood lying on the shoulders
    f.ball((0, 0.165, 0.930), (0.115, 0.062, 0.110), deep, 16, 10)
    for s in (1, -1):
        S, E, W = (s * 0.180, 0, 0.880), (s * 0.330, -0.020, 0.690), (s * 0.120, -0.230, 0.720)
        arm(f, S, E, W, 0.066, c, s, skin, (0, 1, 0.1), (-s, -0.10, 0.10), "relax", deep, 1.55)
    return 0, 0.0, 1.005


def overalls(f, c, skin):
    """The only one here who has ever mended anything."""
    legs(f, c, LEATHER, top=0.54, spread=0.105, r=(0.108, 0.086, 0.074), turn=0.35)
    shirt = mix(c, "#ffffff", 0.55)
    trunk = f.loft([(0.450, 0.205, 0.182, 0.0), (0.58, 0.218, 0.200, -0.012), (0.72, 0.216, 0.196, -0.014), (0.80, 0.212, 0.180, -0.008)], c, n=11)
    chest = f.loft([(0.770, 0.210, 0.182, -0.009), (0.90, 0.214, 0.156, -0.004), (0.99, 0.176, 0.120, 0.0), (1.040, 0.090, 0.082, 0.0)], shirt, n=10)
    f.hug(trunk, chest)
    f.patch(0.76, 0.945, lambda t: -36 + 4 * t, lambda t: 36 - 4 * t, c, rows=8, cols=10, lift=0.012)
    f.patch(0.80, 0.890, lambda t: -15, lambda t: 15, mix(c, INK, 0.25), rows=5, cols=6, lift=0.020)
    for s in (1, -1):
        f.band([(s * 30, 0.92), (s * 38, 0.985), (s * 80, 1.005), (s * 140, 0.96), (s * 165, 0.80)], 0.022, c, n=22, lift=0.014)
        f.button(s * 30, 0.920, 0.018)
    f.band([(-7, 0.875), (-7, 0.945)], 0.007, BRASS, n=4, lift=0.024)  # a folding rule in the pocket
    for s in (1, -1):
        arm(f, (s * 0.186, 0, 0.930), (s * 0.350, 0.030, 0.760), (s * 0.330, -0.130, 0.620), 0.064, shirt, -s, skin, (-s * 0.5, 0.4, 0), None, "fist", c, 1.18)
    f.loft([(1.005, 0.116, 0.104, 0.0), (1.055, 0.098, 0.092, 0.0)], shirt, n=4)
    return 0, 0.0, 1.050


# --- Heads ----------------------------------------------------------------------------------------

TONES = dict(fair="#efbfa2", warm="#d99b74", brown="#a86c48", dark="#7a4b33")


def laurel(f, at, c, skin, mouth, **kw):
    H = Head(f, at, skin, mouth, jaw=0.96, cheek=0.86, chin=0.014, nose=(0.030, 0.074, 0.042), nose_drop=0.010, lid=0.34, brow="#8d877d", brow_tilt=(0.3, -0.4), brow_r=0.012, blush=None, **kw)
    grey = "#b9b4aa"
    f.loft([(0.16, 0.10, 0.05, 0.105), (0.25, 0.174, 0.11, 0.062), (0.31, 0.172, 0.12, 0.050)], grey, n=6, seg=20, group="head")
    f.part = "hat"
    for i in range(22):  # leaves in the player's colour, open over the forehead
        a = radians(-68 + 316 * i / 21)
        p = np.array([0.188 * cos(a), 0.180 * sin(a), 0.335 + 0.012 * (i % 2)])
        d = np.array([-sin(a), cos(a), 0]) * (1 if i > 10 else -1)
        o = np.array([cos(a), sin(a), 0])
        f.tube([p, p + d * 0.035 + o * 0.022 + [0, 0, 0.030], p + d * 0.075 + o * 0.030 + [0, 0, 0.062]], [0.010, 0.030, 0.003], c, n=5, sides=6, flat=0.45, up=tuple(o), group="head")
    f.tube([(0.186 * cos(a), 0.178 * sin(a), 0.335) for a in np.linspace(0, 2 * pi, 25)], [0.018], c, n=36, sides=7, group="head")


def cowboy(f, at, c, skin, mouth, **kw):
    hair = "#8a5a34"
    H = Head(f, at, skin, mouth, jaw=1.04, cheek=0.84, chin=0.012, nose=(0.032, 0.054, 0.034), lid=(0.46, 0.34), brow=hair, brow_tilt=(0.5, 0.5), brow_r=0.013, blush=None, **kw)
    H.moustache(hair, [(0.004, 0.158, 0.012), (0.054, 0.146, 0.022), (0.098, 0.102, 0.022), (0.108, 0.040, 0.014)], [0.018, 0.028, 0.022, 0.006], n=18)
    f.loft([(0.17, 0.11, 0.05, 0.11), (0.26, 0.174, 0.11, 0.060), (0.36, 0.172, 0.150, 0.010)], hair, n=7, seg=20, group="head")
    f.part = "hat"
    brim = lambda v: np.array([v[0], v[1], v[2] + 1.9 * max(0, abs(v[0]) - 0.19) ** 1.35 - 0.16 * max(0, -v[1] - 0.19)])
    f.loft([(0.336, 0.190, 0.184, 0), (0.340, 0.350, 0.310, 0), (0.350, 0.362, 0.320, 0), (0.360, 0.350, 0.310, 0), (0.362, 0.18, 0.174, 0)], c, n=10, seg=36, bend=brim, group="head")
    dent = lambda v: np.array([v[0] * (1 - 0.25 * max(0, v[2] - 0.45) / 0.13 * max(0, -v[1]) / 0.12), v[1], v[2] - (0.045 * cos(min(1, abs(v[0]) / 0.07) * pi / 2) if v[2] > 0.54 else 0)])
    f.loft([(0.345, 0.186, 0.180, 0), (0.44, 0.176, 0.172, 0), (0.545, 0.150, 0.156, 0), (0.590, 0.110, 0.120, 0), (0.600, 0.030, 0.036, 0)], c, n=13, bend=dent, group="head")
    f.loft([(0.362, 0.191, 0.185, 0), (0.405, 0.187, 0.181, 0)], mix(c, INK, 0.55), n=3, group="head")


def magnate(f, at, c, skin, mouth, **kw):
    hair = "#e6e1d6"
    H = Head(f, at, skin, mouth, jaw=1.12, cheek=1.22, nose=(0.042, 0.046, 0.040), lid=0.30, brow=hair, brow_tilt=(-0.4, 0.4), brow_r=0.015, **kw)
    for s in (1, -1):
        f.tube([(s * 0.166, -0.030, 0.255), (s * 0.176, -0.052, 0.185), (s * 0.158, -0.085, 0.115), (s * 0.110, -0.118, 0.080)], [0.018, 0.036, 0.050, 0.020], hair, n=12, sides=8, flat=0.75, up=(0, 1, 0), group="head")
    H.moustache(hair, [(0.004, 0.158, 0.010), (0.050, 0.150, 0.016), (0.100, 0.140, 0.012)], [0.014, 0.022, 0.008])
    e = H.at(0.064, 0.252, 0.030)
    f.ring(e, 0.048, 0.053, 0.0060, BRASS, group="head")
    f.loft([(0.15, 0.10, 0.06, 0.105), (0.25, 0.168, 0.12, 0.060), (0.36, 0.174, 0.165, 0.004)], hair, n=8, seg=22, group="head")
    f.part = "hat"
    hat(f, c, mix(c, INK, 0.6))


def legionary(f, at, c, skin, mouth, **kw):
    H = Head(f, at, skin, mouth, jaw=1.10, cheek=0.86, chin=0.012, nose=(0.034, 0.050, 0.032), lid=0.26, brow="#2e2622", brow_tilt=(1.0, 1.0), brow_r=0.015, blush=None, **kw)
    beard(H, mix(skin, "#2e2622", 0.55), 0.007, cheek=0.130, side=0.24)
    f.part = "hat"
    f.loft([(0.250, 0.196, 0.110, 0.088), (0.32, 0.196, 0.190, 0.006), (0.41, 0.186, 0.182, 0.004), (0.48, 0.140, 0.138, 0.004), (0.520, 0.040, 0.040, 0.004)], (c, 0.32, 0.30), n=14, seg=30, group="head")
    f.tube([(0.200 * cos(a), 0.004 + 0.200 * sin(a), 0.335) for a in np.linspace(pi, 2 * pi, 15)], [0.013], BRASS, n=22, sides=6, group="head")
    for s in (1, -1):  # cheek plates
        f.tube([(s * 0.188, -0.030, 0.315), (s * 0.186, -0.066, 0.220), (s * 0.158, -0.100, 0.115)], [0.040, 0.046, 0.022], STEEL, n=8, sides=8, flat=0.3, up=(s, -0.4, 0), group="head")
    for k in range(15):  # the brush, from brow to nape
        a = radians(48 + 118 * k / 14)
        p = np.array([0, -0.186 * cos(a) + 0.004, 0.330 + 0.192 * sin(a)])
        o = np.array([0, -cos(a), sin(a)])
        f.tube([p, p + o * 0.070, p + o * 0.135], [0.026, 0.038, 0.034], CREAM if k % 2 else mix(CREAM, INK, 0.15), n=4, sides=7, up=(1, 0, 0), group="head")


def builder(f, at, c, skin, mouth, **kw):
    hair = "#241b1c"
    H = Head(f, at, skin, mouth, jaw=1.16, cheek=1.04, nose=(0.040, 0.042, 0.036), lid=0.28, brow=hair, brow_tilt=(0.2, 0.2), brow_r=0.018, blush=None, **kw)
    beard(H, hair, 0.016, cheek=0.140, side=0.28)
    H.moustache(hair, [(0.004, 0.156, 0.008), (0.054, 0.146, 0.014), (0.098, 0.120, 0.012)], [0.012, 0.020, 0.008])
    f.loft([(0.17, 0.11, 0.05, 0.11), (0.26, 0.176, 0.12, 0.055), (0.36, 0.174, 0.155, 0.010)], hair, n=7, seg=20, group="head")
    f.part = "hat"
    f.loft([(0.330, 0.204, 0.204, 0), (0.40, 0.200, 0.200, 0), (0.48, 0.164, 0.166, 0), (0.525, 0.090, 0.092, 0), (0.535, 0.020, 0.020, 0)], (c, 0.35, 0.0), n=13, group="head")
    peak = lambda v: np.array([v[0], v[1] - 0.075 * max(0, -v[1] / 0.21) ** 2, v[2] - 0.05 * max(0, -v[1] / 0.21) ** 2])
    f.loft([(0.326, 0.200, 0.200, 0), (0.328, 0.226, 0.226, 0), (0.338, 0.228, 0.228, 0), (0.346, 0.200, 0.200, 0)], (c, 0.35, 0.0), n=7, bend=peak, group="head")
    for x in (-0.075, 0, 0.075):
        f.tube([(x, -0.196 * cos(a) * (1 - abs(x)), 0.345 + (0.200 - abs(x) * 0.25) * sin(a)) for a in np.linspace(0.25, pi - 0.25, 11)], [0.016], (mix(c, "#ffffff", 0.25), 0.35, 0.0), n=16, sides=6, group="head")


def prophet(f, at, c, skin, mouth, **kw):
    white = "#dcd7cc"
    H = Head(f, at, skin, mouth, jaw=0.90, cheek=0.76, nose=(0.030, 0.062, 0.044), nose_drop=0.012, lid=(0.20, 0.20), brow=white, brow_tilt=(-0.7, -0.7), brow_r=0.022, brow_z=0.006, blush=None, **kw)
    d = MOUTHS[mouth][1] * 0.42
    beard(H, white, 0.024, [ell((0, -0.100, 0.010 - d), (0.115, 0.066, 0.090)), ell((0, -0.135, -0.120 - d), (0.090, 0.046, 0.120)), ell((0, -0.150, -0.250 - d), (0.040, 0.032, 0.090))], cheek=0.140, side=0.28, tris=1000)
    H.moustache(white, [(0.004, 0.156, 0.014), (0.056, 0.140, 0.028), (0.100, 0.080, 0.036), (0.112, 0.000, 0.034)], [0.014, 0.026, 0.022, 0.005])
    f.loft([(-0.020, 0.130, 0.050, 0.110), (0.12, 0.180, 0.080, 0.090), (0.25, 0.188, 0.13, 0.050), (0.36, 0.180, 0.160, 0.010)], white, n=9, seg=22, group="head")
    f.part = "hat"  # headcloth wound once round
    f.loft([(0.330, 0.196, 0.190, 0), (0.42, 0.186, 0.182, 0), (0.49, 0.130, 0.128, 0), (0.515, 0.030, 0.030, 0)], c, n=10, group="head")
    for tilt, z, col in ((0.18, 0.360, c), (-0.18, 0.360, mix(c, INK, 0.3)), (0.0, 0.330, c)):
        f.tube([(0.196 * cos(a), 0.190 * sin(a), z + tilt * 0.2 * cos(a)) for a in np.linspace(0, 2 * pi, 25)], [0.034], col, n=34, sides=8, group="head")
    f.tube([(0.150, 0.130, 0.34), (0.200, 0.160, 0.20), (0.205, 0.130, 0.02)], [0.030, 0.042, 0.050], c, n=9, sides=7, flat=0.25, up=(1, 0.6, 0), group="head")


def boss(f, at, c, skin, mouth, **kw):
    hair = "#1f1a1c"
    H = Head(f, at, skin, mouth, jaw=1.02, cheek=1.0, chin=0.010, nose=(0.034, 0.050, 0.034), lid=(0.36, 0.36), brow=hair, brow_tilt=(0.5, -0.3), brow_r=0.013, blush=None, **kw)
    H.moustache(hair, [(0.004, 0.160, 0.006), (0.036, 0.156, 0.008), (0.066, 0.146, 0.004)], [0.006, 0.009, 0.003])
    for s in (1, -1):
        e = H.at(s * 0.064, 0.246, 0.034)
        f.ring(e, 0.054, 0.046, 0.0085, INK, group="head")
        f.tube([e + [s * 0.054, 0.004, 0.004], (s * 0.178, -0.040, 0.262), (s * 0.184, 0.020, 0.262)], [0.0055], INK, n=8, sides=5, group="head")
    f.tube([H.at(-0.012, 0.250, 0.036), H.at(0.012, 0.250, 0.036)], [0.007], INK, n=3, sides=5, group="head")
    f.loft([(0.17, 0.11, 0.05, 0.11), (0.26, 0.174, 0.12, 0.055), (0.36, 0.174, 0.155, 0.010)], hair, n=7, seg=20, group="head")
    f.part = "hat"
    snap = lambda v: np.array([v[0], v[1], v[2] - 0.22 * max(0, -v[1] - 0.17) + 0.18 * max(0, v[1] - 0.17)])
    f.loft([(0.336, 0.188, 0.182, 0), (0.340, 0.276, 0.268, 0), (0.350, 0.284, 0.276, 0), (0.358, 0.276, 0.268, 0), (0.360, 0.18, 0.174, 0)], c, n=9, seg=32, bend=snap, group="head")
    dent = lambda v: np.array([v[0], v[1], v[2] - (0.040 * cos(min(1, abs(v[0]) / 0.06) * pi / 2) if v[2] > 0.50 else 0)])
    f.loft([(0.345, 0.184, 0.178, 0), (0.43, 0.172, 0.172, 0), (0.510, 0.140, 0.152, 0), (0.545, 0.096, 0.108, 0), (0.550, 0.030, 0.034, 0)], c, n=12, bend=dent, group="head")
    f.loft([(0.360, 0.189, 0.183, 0), (0.412, 0.183, 0.180, 0)], INK, n=3, group="head")


def captain(f, at, c, skin, mouth, **kw):
    hair = "#a5542c"
    H = Head(f, at, skin, mouth, jaw=1.06, cheek=1.12, nose=(0.040, 0.044, 0.038), lid=(0.62, 0.22), brow=hair, brow_tilt=(0.6, -0.5), brow_r=0.018, **kw)
    d = MOUTHS[mouth][1] * 0.42
    beard(H, hair, 0.026, [ell((0, -0.085, 0.000 - d), (0.125, 0.075, 0.075))], cheek=0.130, side=0.28, tris=900)
    f.loft([(0.10, 0.13, 0.05, 0.11), (0.25, 0.180, 0.12, 0.055), (0.36, 0.176, 0.155, 0.010)], hair, n=8, seg=20, group="head")
    f.part = "hat"
    f.loft([(0.325, 0.190, 0.184, 0), (0.395, 0.192, 0.186, 0)], INK, n=4, group="head")
    f.loft([(0.385, 0.192, 0.186, 0), (0.44, 0.236, 0.228, -0.004), (0.475, 0.230, 0.222, 0.0), (0.495, 0.150, 0.146, 0.010), (0.500, 0.030, 0.030, 0.010)], c, n=11, group="head")
    peak = lambda v: np.array([v[0], v[1], v[2] - 0.45 * max(0, -v[1] - 0.15)])
    f.loft([(0.328, 0.150, 0.150, -0.030), (0.330, 0.176, 0.205, -0.050), (0.340, 0.176, 0.205, -0.050), (0.344, 0.150, 0.150, -0.030)], (INK, 0.25, 0.0), n=6, bend=peak, group="head")
    f.tube([(0.196 * cos(a), 0.190 * sin(a) - 0.004, 0.345) for a in np.linspace(pi, 2 * pi, 13)], [0.009], BRASS, n=18, sides=5, group="head")
    f.ball((0, -0.200, 0.405), (0.034, 0.014, 0.034), BRASS, 12, 6, group="head")


def flyer(f, at, c, skin, mouth, **kw):
    hair = "#3a2a20"
    H = Head(f, at, skin, mouth, jaw=0.92, cheek=0.90, chin=0.012, nose=(0.028, 0.048, 0.030), lid=0.16, brow=hair, brow_tilt=(-0.5, -0.2), brow_r=0.011, blush=None, **kw)
    H.moustache(hair, [(0.004, 0.158, 0.006), (0.048, 0.150, 0.010), (0.092, 0.160, 0.012), (0.116, 0.186, 0.022)], [0.008, 0.012, 0.007, 0.003], n=16)
    f.part = "hat"
    f.loft([(0.080, 0.150, 0.070, 0.095), (0.20, 0.192, 0.120, 0.066), (0.30, 0.194, 0.172, 0.020), (0.38, 0.186, 0.180, 0.004), (0.45, 0.130, 0.128, 0.004), (0.478, 0.030, 0.030, 0.004)], c, n=16, seg=30, group="head")
    for s in (1, -1):
        f.tube([(s * 0.186, -0.020, 0.330), (s * 0.198, -0.030, 0.220), (s * 0.176, -0.060, 0.080), (s * 0.150, -0.080, -0.010)], [0.034, 0.050, 0.030, 0.008], c, n=10, sides=8, flat=0.35, up=(s, -0.3, 0), group="head")
        f.ball((s * 0.072, -0.182, 0.372), (0.062, 0.030, 0.046), BRASS, 16, 8, group="head")  # goggles pushed up
        f.ball((s * 0.072, -0.198, 0.374), (0.050, 0.026, 0.036), ("#bfe0e6", 0.10, 0.2), 16, 8, group="head")
    f.tube([(0.196 * cos(a), 0.190 * sin(a), 0.365) for a in np.linspace(-0.9, pi + 0.9, 21)], [0.016], LEATHER, n=26, sides=6, flat=0.6, up=(0, 0, 1), group="head")


def fool(f, at, c, skin, mouth, **kw):
    H = Head(f, at, skin, mouth, jaw=0.90, cheek=1.16, chin=0.026, nose=(0.032, 0.070, 0.032), nose_drop=-0.010, lid=(0.10, 0.34), brow="#5a3524", brow_tilt=(-0.9, 0.6), brow_z=0.012, brow_r=0.010, blush="#c96a55", **kw)
    f.part = "hat"
    pale = CREAM
    f.loft([(0.060, 0.150, 0.070, 0.092), (0.20, 0.194, 0.120, 0.064), (0.32, 0.194, 0.182, 0.010), (0.41, 0.166, 0.162, 0.004), (0.450, 0.060, 0.060, 0.004)], c, n=15, seg=30, group="head")
    for k, (x, y, col) in enumerate(((1, -0.2, c), (-1, -0.2, mix(c, INK, 0.35)), (0, 1, pale))):
        o = np.array([x, y, 0.0])
        P = [o * 0.070 + [0, 0, 0.385], o * 0.170 + [0, 0, 0.500], o * 0.300 + [0, 0, 0.500], o * 0.360 + [0, 0, 0.350]]
        f.tube(P, [0.110, 0.088, 0.052, 0.012], col, n=14, sides=12, group="head")
        f.ball(P[-1] + [0, 0, -0.024], 0.034, BRASS, 12, 8, group="head")


BODIES = dict(toga=toga, general=general, suit=suit, poncho=poncho, robe=robe, overalls=overalls)
HEADS = dict(laurel=(laurel, "warm"), cowboy=(cowboy, "fair"), magnate=(magnate, "fair"), legionary=(legionary, "brown"), builder=(builder, "dark"), prophet=(prophet, "warm"),
             boss=(boss, "brown"), captain=(captain, "fair"), flyer=(flyer, "dark"), fool=(fool, "warm"))


def build(body, head, colour, mouth="smile", skin=None, **kw):
    f = Figure(f"{body}_{head}")
    make, tone = HEADS[head]
    skin = skin or TONES[tone]
    at = BODIES[body](f, colour, skin)
    make(f, at, colour, skin, mouth, **kw)
    return f
