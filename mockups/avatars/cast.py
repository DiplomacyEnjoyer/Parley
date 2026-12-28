"""The seven players of 1901 as soft, friendly caricatures. Each function builds one Figure at the origin.

A mouth shape is (half width, height open, smile, pucker). The same head is rebuilt for each shape;
in the finished avatars these become blend shapes on one mesh.
"""
from math import cos, pi, radians, sin

import numpy as np
from mathutils import Euler, Matrix, Vector

from kit import GOLD, Figure, blend, cap, carve, ell, front_y, hand, mat_of

# Board colours of the villa's calm map.
BOARD = dict(england="#56599a", france="#5fa3c9", germany="#54565c", italy="#6d9a5f",
             austria="#b04a3a", russia="#a58ab0", turkey="#dda23c")
CREAM, INK, WHITE, BRASS = "#efe4cc", "#25232a", "#f3eee2", GOLD

MOUTHS = dict(
    rest=(0.046, 0.007, 0.9, 0.0),
    smile=(0.068, 0.046, 2.3, 0.0),
    aa=(0.058, 0.080, 0.6, 0.0),
    ee=(0.076, 0.034, 1.8, 0.0),
    oh=(0.038, 0.062, 0.0, 1.0),
    oo=(0.021, 0.026, 0.0, 1.6),
    mm=(0.048, 0.003, 0.4, 0.0),
    ff=(0.050, 0.014, 0.8, 0.0),
)


def lathe_y(y):
    return lambda r: [(*q[:3], q[3] + y) for q in r]


# rig.py sets this: arms straight out, head level, and eyelids that can close.
FOR_RIG = False


def side_of(x):
    return "Left" if x > 0 else "Right"  # the character's own left


class Head:
    def __init__(self, fig, neck, skin, mouth="smile", yaw=0, tilt=0, nod=0, jaw=1.0, chin=0.0, long=0.0,
                 nose=(0.034, 0.040, 0.034), nose_drop=0.0, cheek=1.0, eye=1.0, lid=0.25, look=(0, 0), lip=None,
                 brow="#5a4636", brow_z=0.0, brow_tilt=(0, 0), brow_r=0.013, blush="#d98a70", ears=True, lashes=False):
        self.fig, self.skin = fig, skin
        fig.head = self
        if FOR_RIG:
            yaw = tilt = nod = 0
        fig.neck, self.neck_y = neck[2], neck[1]
        fig.frame = Matrix.Translation(neck) @ Euler((radians(-nod), radians(tilt), radians(yaw))).to_matrix().to_4x4()
        w, op, smile, pucker = MOUTHS[mouth]
        drop = op * 0.42
        parts = [
            ell((0, 0, 0.235), (0.172, 0.166, 0.180 + long)),
            ell((0, -0.018, 0.125 - drop * 0.5), (0.142 * jaw, 0.135, 0.112 + drop * 0.5)),
            ell((0, -0.075, 0.062 - drop - chin), (0.062 * jaw, 0.062, 0.048)),
            ell((0.088, -0.085, 0.158), (0.058 * cheek, 0.058 * cheek, 0.050)),
            ell((-0.088, -0.085, 0.158), (0.058 * cheek, 0.058 * cheek, 0.050)),
        ]
        if ears:
            for s in (1, -1):
                parts.append(ell((s * 0.176, 0.005, 0.205), (0.022, 0.036, 0.050)))
        bare = blend(parts, 0.035)
        self.bare = bare
        ny = front_y(bare, 0, 0.190)
        self.nose_y = ny
        nose_f = ell((0, ny - 0.012, 0.192 - nose_drop), nose)
        bridge = cap((0, ny + 0.012, 0.245), (0, ny - 0.006, 0.200 - nose_drop), 0.016, 0.022)
        whole = blend([blend(parts, 0.035), bridge, nose_f], 0.018)

        # Mouth: a bowl cut into the face, a little curved so the corners go up.
        zm = 0.104 - drop * 0.35
        self.mouth_z = zm
        ym = front_y(bare, 0, zm)
        self.ym = ym
        self.w, self.op, self.smile = w, op, smile
        bowl0 = ell((0, ym + 0.004, 0), (w, 0.060, max(op, 0.004) / 2 + 0.002))

        def bowl(X):
            Y = X.copy()
            Y[..., 2] = X[..., 2] - zm - smile * X[..., 0] ** 2 * 2.2 + smile * 0.002
            return bowl0(Y)

        fig.part = "face"
        self.nose = nose_f
        fig.blob(carve(whole, bowl, 0.004), skin, 1500, h=0.0062, inside=bowl, inside_colour="#5b1f22", group="head")
        fig.part = "neck"
        fig.tube([(0, 0.012, -0.10), (0, 0.004, 0.0), (0, 0.0, 0.09)], [0.070, 0.062, 0.066], skin, n=6, sides=14, group="head")

        def lip_at(a, grow=0.0):
            x = (w + grow) * cos(a)
            z = zm + (op / 2 + 0.002 + grow) * sin(a) + smile * 2.2 * x * x - smile * 0.002
            return np.array([x, front_y(bare, x, z) - 0.001 - pucker * 0.012, z])

        fig.part = "lip"
        lip = lip or "#b0604f"
        fig.tube([lip_at(a, 0.002) for a in np.linspace(0, 2 * pi, 30)], [0.0075 + 0.004 * pucker], lip, n=30, sides=6, up=(0, 1, 0), group="head")
        if op > 0.02:
            fig.part = "teeth"
            arc = np.linspace(pi * 0.86, pi * 0.14, 9)
            fig.tube([lip_at(a, -0.006) + [0, 0.014, -0.002] for a in arc], [0.004, 0.0085, 0.0095, 0.0085, 0.004], WHITE, n=12, sides=6, flat=1.0, group="head")
            fig.part = "tongue"
            fig.ball((0, ym + 0.022, zm - op * 0.36), (w * 0.62, 0.026, op * 0.20 + 0.003), "#cf6f68", 12, 6, group="head")

        # Eyes with a pupil, a glint and a skin lid.
        for s in (1, -1):
            ex, ez = s * 0.064, 0.252
            ey = front_y(bare, ex, ez)
            r = np.array([0.037, 0.026, 0.045]) * eye
            c = np.array([ex, ey + 0.010, ez])
            fig.part = "eyewhite"
            fig.ball(c, r, ("#fbf8f0", 0.35, 0.0), 16, 10, group="head")
            fig.part = "pupil" + side_of(s)
            fig.joints["Eye" + side_of(s)] = c + [0, 0.020, 0]
            gx, gz = (0, 0) if FOR_RIG else look
            p = c + r * np.array([gx * 0.5 - s * 0.12, 0, gz * 0.5])
            k = 1 - ((p[0] - c[0]) / r[0]) ** 2 - ((p[2] - c[2]) / r[2]) ** 2
            py = c[1] - r[1] * np.sqrt(max(k, 0.05))
            fig.ball((p[0], py + 0.002, p[2]), np.array([0.018, 0.007, 0.022]) * eye, ("#2a201d", 0.25, 0.0), 12, 6, group="head")
            fig.ball((p[0] + 0.006, py - 0.0045, p[2] + 0.009), np.array([0.0045, 0.0018 if FOR_RIG else 0.0045, 0.0045]) * eye, ("#ffffff", 0.3, 0.0), 6, 4, group="head")
            lo = lid if np.isscalar(lid) else lid[0 if s < 0 else 1]
            fig.part = "lid"
            shell = ell(c, r * 1.13)
            cut = c[2] + r[2] * (1 - 2 * lo)

            def lid_f(X, shell=shell, cut=cut):
                return np.maximum(shell(X), cut - X[..., 2])

            lid_f.box = shell.box
            if FOR_RIG:
                self.lid_mesh(c, r, np.arcsin(1 - 2 * lo), mix(skin, INK, 0.07))
            else:
                fig.blob(lid_f, skin, 110, h=0.0045, group="head")
            if lashes:
                pts = []
                for a in np.linspace(155, 18, 8):  # along the top of the eye, with a flick at the outer corner
                    x, z = c[0] + s * r[0] * 1.10 * cos(radians(a)), c[2] + r[2] * 1.08 * sin(radians(a))
                    pts.append((x, front_y(bare, x, z) - 0.012 * sin(radians(a)) - 0.002, z))
                pts.append(np.array(pts[-1]) + [s * 0.012, 0.004, 0.006])
                fig.tube(pts, [0.003, 0.0055, 0.006, 0.0025], INK, n=14, sides=5, group="head")
            fig.part = "brow"
            bt = brow_tilt[0 if s < 0 else 1]
            bz = 0.312 + brow_z
            pts = []
            for u in (0, 0.5, 1):
                x = s * (0.028 + 0.078 * u)
                z = bz + 0.010 * sin(pi * u) + bt * (u - 0.5) * 0.04
                pts.append((x, front_y(bare, x, z) - 0.004, z))
            fig.tube(pts, [brow_r * 0.75, brow_r * 1.15, brow_r * 0.5], brow, n=8, sides=6, group="head")
            fig.part = "blush"
            if blush:
                x, z = s * 0.108, 0.166
                fig.ball((x, front_y(bare, x, z) + 0.0155, z), (0.036, 0.018, 0.024), mix(skin, blush, 0.45), 14, 6, group="head")

        fig.part = ""

    def lid_mesh(self, c, r, edge, skin, across=9, down=6):
        """Upper lid as a curved sheet over the eye; `shut` is where each point goes in a blink."""
        verts, shut, faces = [], [], []
        R = r * [1.14, 1.55, 1.14]
        for last, out in ((edge, verts), (radians(-52), shut)):
            for i in range(down):
                phi = radians(112) + (last - radians(112)) * i / (down - 1)
                for j in range(across):
                    t = pi * (0.03 + 0.94 * j / (across - 1))
                    out.append(tuple(c + R * [cos(t), -sin(t) * cos(phi), sin(t) * sin(phi)]))
        for i in range(down - 1):
            for j in range(across - 1):
                a = i * across + j
                faces.append((a, a + 1, a + 1 + across, a + across))
        ob = self.fig.mesh(verts, faces, skin, group="head")
        ob["shut"] = [x for v in shut for x in self.fig.frame @ Vector(v)]

    def at(self, x, z, lift=0.0):
        return np.array([x, front_y(self.bare, x, z) - lift, z])

    def moustache(self, colour, pts, radii, flat=0.8, n=14):
        """pts are (x, z, lift) for the right half; mirrored."""
        self.fig.part = "moustache"
        for s in (1, -1):
            P = [(s * x, front_y(self.bare, min(abs(x), 0.14) * s, max(z, 0.09)) - l, z) for x, z, l in pts]
            self.fig.tube(P, radii, colour, n=n, sides=8, flat=flat, up=(0, 1, 0), group="head")
        self.fig.part = ""


def mix(a, b, t):
    pick = lambda h: [int(h[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(p * (1 - t) + q * t):02x}" for p, q in zip(pick(a), pick(b)))


def ramp(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def beard(H, colour, thick=0.018, extra=(), cheek=0.150, side=0.26, tris=750, blend_k=0.03):
    """Beard that hugs the jaw, leaves the mouth free and can grow longer through `extra` blobs."""
    full = blend([H.bare, *extra], blend_k) if extra else H.bare

    def f(X):
        x, z = np.abs(X[..., 0]), X[..., 2]
        d = full(X) - thick * (1 - 0.55 * ramp(0.10, 0.24, z))
        d = np.maximum(d, z - (cheek + (side - cheek) * ramp(0.085, 0.165, x)))
        d = np.maximum(d, X[..., 1] + 0.040)  # stop in front of the ears
        zm = H.mouth_z + H.smile * 2.2 * x * x
        hole = (np.sqrt((x / (H.w + 0.016)) ** 2 + ((z - zm) / (H.op / 2 + 0.017)) ** 2) - 1) * 0.022
        return np.where(X[..., 1] < 0, np.maximum(d, -hole), d)

    lo, hi = full.box
    f.box = (lo - thick, np.array([hi[0] + thick, -0.03, side + 0.01]))
    H.fig.part = "beard"
    H.fig.blob(f, colour, tris, h=0.0068, group="head")
    H.fig.part = ""


def lift_hat(f, by=0.020):
    f.frame = f.frame @ Matrix.Translation((0, 0, by))


def arm(fig, S, E, W, r, colour, side, skin, palm, along=None, pose="relax", cuff=None, cuff_r=1.25):
    """Sleeve through shoulder, elbow and wrist, with a cuff and a hand."""
    S, E, W = map(np.array, (S, E, W))
    name = side_of(S[0])
    if FOR_RIG:  # straight out, palms down, thumbs forward
        out = np.sign(S[0])
        reach = np.clip(S[2] / 1.0, 0.92, 1.12)
        E, W = S + [out * 0.235 * reach, 0.004, 0], S + [out * 0.455 * reach, 0, 0]
        fig.joints["Arm" + name] = (S, E, W)
        S = S - [out * 0.050, 0, 0]
        along, palm, pose, side = (out, 0, 0), (0, 0, -1), "rest", -out
    fig.part = "sleeve" + name
    fig.tube([S, S * 0.45 + E * 0.55, E, E * 0.45 + W * 0.55, W], [r * 1.15, r, r * 0.92, r * 0.84, r * 0.80], colour, n=16, sides=12, group="arm")
    d = (W - E) / np.linalg.norm(W - E)
    fig.part = "hand" + name
    if cuff:
        fig.tube([W - d * 0.055, W + d * 0.006], [r * cuff_r * 0.95, r * cuff_r], cuff, n=4, sides=12, group="hand")
    hand(fig, W + d * 0.004, d if along is None else along, palm, skin, pose, side)
    fig.part = ""


def legs(fig, trousers, boots, top=0.52, spread=0.095, r=(0.092, 0.075, 0.060), tall=0.0, turn=0.25, shine=0.4):
    for s in (1, -1):
        x = s * spread
        fig.part = "leg" + side_of(s)
        fig.joints["Leg" + side_of(s)] = (np.array([x, 0, top]), np.array([x, -0.006, 0.5 * top + 0.03]), np.array([x * 1.06, 0.008, 0.075]), np.array([x * 1.06 + s * turn * 0.10, -0.110, 0.030]))
        fig.tube([(x * 0.85, 0, top), (x, 0.0, 0.28), (x * 1.06, 0.008, 0.055)], r, trousers, n=8, sides=12)
        b = (boots, shine, 0.0)
        if tall:
            fig.tube([(x * 1.06, 0.008, 0.05), (x * 1.03, 0.004, tall * 0.6), (x, 0, tall)], [r[2] * 1.05, r[2] * 1.16, r[1] * 1.22], b, n=7, sides=12)
        f = blend([ell((x * 1.06, 0.012, 0.045), (0.058, 0.068, 0.045)), ell((x * 1.06 + s * turn * 0.10, -0.092, 0.036), (0.056, 0.084, 0.038))], 0.04)

        def flat_sole(X, f=f):
            return np.maximum(f(X), 0.004 - X[..., 2])

        flat_sole.box = f.box
        fig.blob(flat_sole, b, 220, h=0.009)
    fig.part = ""


def epaulettes(fig, z, x, colour=BRASS, w=0.075):
    for s in (1, -1):
        fig.ball((s * x, 0, z), (w, 0.070, 0.022), colour, 14, 6)
        for a in np.linspace(-1.9, 1.9, 11):
            px, py = s * (x + w * 0.86 * cos(a)), 0.062 * sin(a)
            fig.tube([(px, py, z - 0.004), (px + s * 0.006, py * 1.08, z - 0.050)], [0.0095, 0.0085], colour, n=3, sides=5)


def medal(fig, deg, z, ribbon, r=0.021):
    fig.band([(deg, z + 0.055), (deg, z + 0.012)], 0.013, ribbon, n=4, lift=0.006)
    fig.button(deg, z - 0.008, r)


# --- England ---------------------------------------------------------------------------

def england(mouth="smile", **kw):
    f = Figure("england")
    c = BOARD["england"]
    skin, hair = "#eab498", "#a8683c"
    legs(f, "#8b8790", INK, top=0.66, spread=0.075, r=(0.080, 0.060, 0.050))
    coat = f.loft([(0.60, 0.150, 0.125, 0.010), (0.72, 0.152, 0.128, 0.005), (0.86, 0.140, 0.118, 0.0), (1.02, 0.160, 0.124, 0.0),
                   (1.15, 0.172, 0.115, 0.004), (1.215, 0.135, 0.095, 0.008), (1.255, 0.072, 0.070, 0.010)], c, n=18)
    f.hug(coat)
    # tails
    f.part = "cape"
    for s in (1, -1):
        f.tube([(s * 0.070, 0.105, 0.70), (s * 0.074, 0.125, 0.50), (s * 0.066, 0.135, 0.31)], [0.085, 0.070, 0.036], c, n=9, sides=10, flat=0.25, up=(0, 1, 0))
    f.part = ""
    f.patch(0.655, 1.20, lambda t: -30 + 6 * t, lambda t: 30 - 6 * t, "#e9d9b4", rows=14, lift=0.007)
    f.patch(1.02, 1.215, lambda t: -4 - 16 * t, lambda t: 4 + 16 * t, WHITE, rows=6, cols=6, lift=0.012)
    for s in (1, -1):
        f.band([(s * 29, 0.66), (s * 27, 0.90), (s * 27, 1.05), (s * 34, 1.14), (s * 50, 1.215)], 0.025, "#444780", n=18, lift=0.012)
    for z in (0.72, 0.79, 0.86, 0.93):
        f.button(0, z, 0.011)
    for s in (1, -1):  # bow tie
        f.tube([(s * 0.004, -0.098, 1.200), (s * 0.040, -0.104, 1.203), (s * 0.066, -0.098, 1.203)], [0.010, 0.024, 0.026], INK, n=6, sides=8, flat=0.4, up=(0, 1, 0))
    f.ball((0, -0.104, 1.201), 0.013, INK)
    f.tube([(-0.02, -0.128, 0.80), (0.03, -0.142, 0.755), (0.095, -0.118, 0.80)], [0.0045], BRASS, n=9, sides=5)  # watch chain
    arm(f, (0.150, 0.0, 1.150), (0.275, 0.030, 0.930), (0.128, -0.150, 1.020), 0.056, c, -1, WHITE, (-0.2, 1, 0), (-1, -0.12, 0.25), "fist", WHITE, 1.05)
    arm(f, (-0.150, 0.0, 1.150), (-0.235, 0.010, 0.900), (-0.245, -0.050, 0.690), 0.056, c, 1, WHITE, (1, 0.1, 0), None, "relax", WHITE, 1.05)
    H = Head(f, (0, 0.006, 1.235), skin, mouth, jaw=0.90, chin=0.014, long=0.008, nose=(0.027, 0.050, 0.030), lid=(0.34, 0.16), look=(0.1, 0),
             brow=hair, brow_z=0.004, brow_tilt=(-0.5, 0.3), cheek=0.9, **{"tilt": -3, "yaw": 8, **kw})
    for s in (1, -1):  # mutton chops
        f.tube([(s * 0.166, -0.030, 0.255), (s * 0.172, -0.052, 0.185), (s * 0.150, -0.085, 0.115), (s * 0.108, -0.118, 0.082)],
               [0.018, 0.034, 0.045, 0.020], hair, n=12, sides=8, flat=0.75, up=(0, 1, 0), group="head")
    H.moustache(hair, [(0.004, 0.158, 0.006), (0.040, 0.152, 0.010), (0.075, 0.138, 0.004)], [0.012, 0.016, 0.005])
    e = H.at(0.064, 0.252, 0.028)
    f.ring(e, 0.046, 0.051, 0.0055, BRASS, group="head")
    f.tube([e + [0.045, 0.004, -0.018], (0.135, -0.150, 0.150), (0.120, -0.135, 0.020), (0.090, -0.120, -0.085)], [0.0028], BRASS, n=14, sides=4, group="head")
    f.loft([(0.15, 0.10, 0.06, 0.105), (0.25, 0.168, 0.12, 0.060), (0.36, 0.174, 0.165, 0.004)], hair, n=8, seg=22, group="head")
    lift_hat(f)
    hat(f, "#2d2c44", c)
    return f


def hat(f, felt, ribbon):
    felt = (felt, 0.42, 0.0)
    f.loft([(0.352, 0.170, 0.165, 0), (0.42, 0.163, 0.158, 0), (0.54, 0.158, 0.153, 0), (0.635, 0.176, 0.170, 0), (0.655, 0.176, 0.170, 0)], felt, n=12, group="head")
    f.loft([(0.362, 0.174, 0.169, 0), (0.41, 0.169, 0.164, 0)], ribbon, n=3, group="head")
    curl = lambda v: np.array([v[0], v[1], v[2] + 0.9 * max(0, abs(v[0]) - 0.17) ** 1.5 * 3])
    f.loft([(0.338, 0.235, 0.220, 0), (0.345, 0.252, 0.235, 0), (0.356, 0.250, 0.233, 0), (0.362, 0.17, 0.165, 0)], felt, n=7, bend=curl, group="head")


# --- France ----------------------------------------------------------------------------

def france(mouth="smile", **kw):
    f = Figure("france")
    c = BOARD["france"]
    skin, hair = "#f0c0a0", "#4a2f24"
    legs(f, WHITE, INK, top=0.50, spread=0.085, r=(0.090, 0.066, 0.052), tall=0.26)
    coat = f.loft([(0.47, 0.158, 0.132, 0.006), (0.60, 0.172, 0.150, 0.0), (0.74, 0.178, 0.160, -0.004), (0.88, 0.186, 0.152, -0.004),
                   (0.97, 0.168, 0.120, 0.002), (1.025, 0.120, 0.090, 0.006), (1.055, 0.078, 0.074, 0.008)], c, n=18)
    f.hug(coat)
    f.part = "cape"
    for s in (1, -1):
        f.tube([(s * 0.082, 0.120, 0.56), (s * 0.088, 0.135, 0.40), (s * 0.078, 0.140, 0.25)], [0.090, 0.075, 0.040], c, n=9, sides=10, flat=0.25, up=(0, 1, 0))
    f.part = ""
    f.patch(0.485, 1.02, lambda t: -34 + 6 * t, lambda t: 34 - 6 * t, WHITE, rows=14, lift=0.008)
    for s in (1, -1):
        f.band([(s * 34, 0.49), (s * 31, 0.68), (s * 34, 0.88), (s * 42, 1.0)], 0.024, "#35607f", n=16, lift=0.011)
        for z in (0.56, 0.66, 0.76, 0.86):
            f.button(s * (32 if z < 0.8 else 34), z, 0.013)
    f.loft([(1.005, 0.108, 0.098, 0.004), (1.075, 0.100, 0.094, 0.004)], "#35607f", n=4)
    for z, w, y in ((0.935, 0.062, -0.150), (0.975, 0.056, -0.136), (1.012, 0.046, -0.118)):
        f.ball((0, y, z), (w, 0.024, 0.030), WHITE, 12, 6)
    f.band([(-52, 0.975), (-20, 0.83), (18, 0.66), (48, 0.53)], 0.022, "#c4473b", n=22, lift=0.016)
    epaulettes(f, 0.985, 0.185)
    medal(f, 50, 0.80, "#c4473b", 0.019)
    # one hand in the waistcoat, the other behind the back
    arm(f, (-0.165, 0.0, 0.930), (-0.300, -0.010, 0.735), (-0.085, -0.172, 0.755), 0.058, c, 1, skin, (0, 1, 0), (1, 0.35, 0), "relax", "#35607f", 1.2)
    if not FOR_RIG:  # waistcoat pushed out by the hand
        f.tube([(-0.020, -0.170, 0.680), (-0.012, -0.178, 0.760), (-0.022, -0.168, 0.835)], [0.012, 0.026, 0.012], WHITE, n=8, sides=8, flat=0.7, up=(1, 0, 0))
    arm(f, (0.165, 0.0, 0.930), (0.310, 0.040, 0.750), (0.200, 0.140, 0.600), 0.058, c, 1, skin, (0, 1, 0), None, "relax", "#35607f", 1.2)
    H = Head(f, (0, 0.004, 1.050), skin, mouth, jaw=0.94, nose=(0.030, 0.052, 0.030), nose_drop=-0.004, lid=0.36, look=(-0.1, 0.05),
             brow=hair, brow_z=0.002, brow_tilt=(-0.3, 0.35), brow_r=0.011, **{"yaw": -6, "nod": 2, "tilt": 3, **kw})
    H.moustache(hair, [(0.004, 0.160, 0.006), (0.045, 0.148, 0.010), (0.090, 0.150, 0.010), (0.128, 0.182, 0.026), (0.118, 0.205, 0.040)],
                [0.010, 0.015, 0.010, 0.006, 0.004], n=18)
    chin = 0.045 - MOUTHS[mouth][1] * 0.75
    f.part = "strap"
    f.tube([H.at(0, chin + 0.012, -0.002), H.at(0, chin - 0.012, 0.006), (0, -0.140, chin - 0.052)], [0.016, 0.017, 0.004], hair, n=8, sides=8, group="head")
    f.part = ""
    for s in (1, -1):
        f.tube([(s * 0.158, -0.050, 0.31), (s * 0.160, -0.062, 0.245), (s * 0.150, -0.072, 0.190)], [0.022, 0.020, 0.007], hair, n=7, sides=8, group="head")
    f.loft([(0.17, 0.11, 0.05, 0.12), (0.26, 0.152, 0.09, 0.09), (0.36, 0.16, 0.12, 0.04)], hair, n=7, seg=20, group="head")
    lift_hat(f)
    # bicorne: two crescents, worn sideways so the outline is wide
    felt = ("#2b3350", 0.6, 0.0)
    for y0, y1, lift in ((-0.150, -0.075, 0.0), (0.150, 0.085, 0.02)):
        verts, faces, n, m = [], [], 25, 7
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            x = 0.330 * u
            low = 0.335 - 0.045 * abs(u) ** 2.2
            high = low + (0.245 + lift) * (1 - abs(u) ** 2.3) ** 0.85 + 0.012
            for j in range(m):
                t = j / (m - 1)
                belly = (y0 * (1 - t) ** 0.8 + y1 * t ** 1.2) * (1 - abs(u) ** 2.5) ** 0.6 * 1.18
                verts.append((x, belly, low + (high - low) * t))
        for i in range(n - 1):
            for j in range(m - 1):
                a = i * m + j
                faces.append((a, a + m, a + m + 1, a + 1) if y0 < 0 else (a, a + 1, a + m + 1, a + m))
        f.mesh(verts, faces, felt, group="head")
        rim = [verts[i * m + m - 1] for i in range(n)]
        f.tube(rim, [0.012], BRASS, n=n * 2, sides=6, group="head")
    f.loft([(0.300, 0.172, 0.165, 0.0), (0.42, 0.170, 0.120, 0.0), (0.56, 0.07, 0.050, 0.0)], felt, n=8, seg=24, group="head")
    for r, col, dy in ((0.046, "#c4473b", 0), (0.034, WHITE, 0.006), (0.020, "#35579a", 0.012)):
        f.ball((0.115, -0.150 - dy, 0.465), (r, 0.012, r), col, 16, 6, group="head")
    return f


# --- Germany ---------------------------------------------------------------------------

def germany(mouth="smile", **kw):
    f = Figure("germany")
    c = BOARD["germany"]
    skin, hair = "#e8a98c", "#6b5140"
    legs(f, "#3d3e45", INK, top=0.50, spread=0.115, r=(0.105, 0.082, 0.064), tall=0.27)
    coat = f.loft([(0.33, 0.262, 0.215, 0.0), (0.46, 0.246, 0.200, 0.0), (0.62, 0.228, 0.188, 0.0), (0.80, 0.246, 0.196, 0.0),
                   (0.96, 0.262, 0.180, 0.0), (1.055, 0.225, 0.140, 0.004), (1.105, 0.130, 0.105, 0.006)], c, n=20, square=0.35)
    f.hug(coat)
    belt = f.loft([(0.600, 0.236, 0.197, 0.0), (0.655, 0.236, 0.196, 0.0)], (INK, 0.4, 0.0), n=3, square=0.35)
    f.hug(belt)
    f.band([(-9, 0.628), (9, 0.628)], 0.036, BRASS, n=5, lift=0.010)
    f.hug(coat)
    for s in (1, -1):
        for z in (0.40, 0.50, 0.72, 0.82, 0.92):
            f.button(s * (17 + (z - 0.4) * 9), z, 0.017)
        f.band([(s * 3, 0.95), (s * 14, 1.03), (s * 30, 1.075)], 0.036, "#6d7079", n=10, lift=0.013)
        f.tube([(s * 0.13, 0, 1.095), (s * 0.255, 0, 1.050)], [0.034, 0.040], BRASS, n=5, sides=8, flat=0.35, up=(0, 1, 0))
    f.loft([(1.065, 0.150, 0.130, 0.0), (1.150, 0.128, 0.118, 0.0)], "#6d7079", n=4)
    medal(f, 0, 0.885, WHITE, 0.024)
    medal(f, 38, 0.885, "#8f3f38", 0.019)
    medal(f, 47, 0.885, CREAM, 0.019)
    for s in (1, -1):  # fists on the hips
        arm(f, (s * 0.225, 0, 1.000), (s * 0.425, 0.040, 0.810), (s * 0.270, -0.085, 0.690), 0.072, c, -s, WHITE, (-s * 0.3, 1, 0), (-s, -0.25, -0.25), "fist", "#6d7079", 1.18)
    H = Head(f, (0, 0.0, 1.120), skin, mouth, jaw=1.10, cheek=1.12, nose=(0.040, 0.040, 0.036), lid=0.24, brow=hair, brow_tilt=(0.75, 0.75), brow_r=0.017,
             **{"nod": 3, **kw})
    H.moustache(hair, [(0.004, 0.156, 0.010), (0.050, 0.146, 0.016), (0.098, 0.160, 0.020), (0.134, 0.206, 0.028), (0.142, 0.262, 0.034)],
                [0.017, 0.026, 0.021, 0.014, 0.004], n=20)
    f.loft([(0.20, 0.13, 0.06, 0.105), (0.28, 0.176, 0.12, 0.05), (0.36, 0.17, 0.15, 0.01)], hair, n=7, seg=20, group="head")
    lift_hat(f)
    # spiked helmet
    steel = ("#33343b", 0.30, 0.1)
    f.loft([(0.322, 0.194, 0.190, 0.0), (0.38, 0.192, 0.188, 0.0), (0.45, 0.172, 0.168, 0.0), (0.505, 0.120, 0.116, 0.0), (0.528, 0.030, 0.030, 0.0)], steel, n=16, group="head")
    f.loft([(0.322, 0.199, 0.195, 0.0), (0.345, 0.199, 0.195, 0.0)], BRASS, n=3, group="head")
    peak = lambda v: np.array([v[0], v[1], v[2] - 0.30 * max(0, -v[1] - 0.14) - 0.45 * max(0, v[1] - 0.14)])
    f.loft([(0.318, 0.200, 0.262, 0.0), (0.326, 0.204, 0.268, 0.0), (0.334, 0.190, 0.190, 0.0)], steel, n=6, bend=peak, group="head")
    f.loft([(0.515, 0.062, 0.062, 0), (0.535, 0.056, 0.056, 0), (0.550, 0.028, 0.028, 0), (0.575, 0.024, 0.024, 0), (0.66, 0.012, 0.012, 0), (0.715, 0.002, 0.002, 0)], BRASS, n=14, seg=14, group="head")
    f.ball((0, 0, 0.560), 0.034, BRASS, 14, 8, group="head")
    # plain sunburst plate
    verts, k = [(0, -0.206, 0.420)], 24
    for i in range(k):
        a, r = 2 * pi * i / k, 0.066 if i % 2 else 0.044
        z = 0.420 + r * sin(a)
        verts.append((r * cos(a), -0.192 + max(0, z - 0.40) * 0.42, z))
    f.mesh(verts, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], BRASS, smooth=False, group="head")
    f.part = "strap"
    for s in (1, -1):
        f.tube([(s * 0.190, -0.03, 0.325), (s * 0.176, -0.075, 0.18), (s * 0.120, -0.105, 0.045), (0, -0.115, 0.000 - MOUTHS[mouth][1] * 0.5)], [0.009], BRASS, n=14, sides=6, group="head")
    return f


# --- Italy -----------------------------------------------------------------------------

def italy(mouth="smile", **kw):
    f = Figure("italy")
    c = BOARD["italy"]
    skin, hair = "#dea27c", "#231d20"
    legs(f, "#4c5a5e", INK, top=0.56, spread=0.088, r=(0.092, 0.070, 0.056), tall=0.20)
    coat = f.loft([(0.52, 0.178, 0.142, 0.0), (0.62, 0.160, 0.130, 0.0), (0.74, 0.158, 0.128, 0.0), (0.92, 0.200, 0.148, -0.004),
                   (1.04, 0.206, 0.132, 0.0), (1.105, 0.150, 0.100, 0.006), (1.140, 0.080, 0.076, 0.008)], c, n=18)
    f.hug(coat)
    for z in (0.76, 0.84, 0.92, 1.00):
        f.button(8, z, 0.014)
    sash = f.loft([(0.630, 0.170, 0.140, 0.0), (0.670, 0.166, 0.139, 0.0), (0.725, 0.165, 0.137, 0.0)], CREAM, n=6)
    f.tube([(-0.105, -0.118, 0.675), (-0.128, -0.142, 0.56), (-0.120, -0.140, 0.44)], [0.026, 0.036, 0.044], CREAM, n=8, sides=8, flat=0.35, up=(0, 1, 0))
    f.tube([(-0.100, -0.120, 0.675), (-0.090, -0.150, 0.58), (-0.078, -0.150, 0.49)], [0.022, 0.030, 0.036], CREAM, n=8, sides=8, flat=0.35, up=(0, 1, 0))
    f.ball((-0.105, -0.128, 0.678), (0.030, 0.024, 0.030), CREAM)
    f.part = "cape"
    # short cape hanging from the shoulders, in one piece with soft folds
    drop, turn, cloth, shell = np.linspace(0, 1, 9), np.linspace(-1.35, 1.35, 19), [], []
    for thick in (0.0, 0.010):
        for t in drop:
            w, d = np.interp(t, (0, 0.14, 0.45, 1), (0.160, 0.224, 0.236, 0.275)), np.interp(t, (0, 0.14, 0.45, 1), (0.112, 0.150, 0.172, 0.205))
            for a in turn:
                r = 1 + 0.075 * t * cos(a * 7) - thick / w
                cloth.append((w * r * sin(a), 0.012 + d * r * cos(a), 1.115 - 0.58 * t - 0.02 * t * cos(a * 7)))
    m, k = len(turn), len(drop) * len(turn)
    for i in range(len(drop) - 1):
        for j in range(m - 1):
            q = i * m + j
            shell += [(q, q + 1, q + m + 1, q + m), (k + q, k + q + m, k + q + m + 1, k + q + 1)]
    rim = [j for j in range(m)] + [i * m + m - 1 for i in range(1, len(drop))] + [k - 1 - j for j in range(1, m)] + [i * m for i in range(len(drop) - 2, 0, -1)]
    shell += [(q, k + q, k + n, n) for q, n in zip(rim, rim[1:] + rim[:1])]
    f.mesh(cloth, shell, "#3f5f42")
    f.part = ""
    f.tube([(-0.128, -0.080, 1.090), (0.0, -0.128, 1.045), (0.128, -0.080, 1.090)], [0.008], BRASS, n=12, sides=6)
    f.loft([(1.085, 0.118, 0.106, 0.004), (1.165, 0.104, 0.098, 0.004)], "#3f5f42", n=4)
    # the famous gesture
    arm(f, (-0.185, 0.0, 1.020), (-0.290, -0.050, 0.800), (-0.265, -0.215, 0.960), 0.060, c, 1, skin, (0.25, 0.9, 0.1), (0.10, -0.25, 1), "pinch", "#3f5f42", 1.2)
    arm(f, (0.185, 0.0, 1.020), (0.345, 0.040, 0.850), (0.205, -0.075, 0.700), 0.060, c, -1, skin, (-0.4, 1, 0), (-1, -0.25, -0.35), "fist", "#3f5f42", 1.2)
    H = Head(f, (0, 0.004, 1.140), skin, mouth, jaw=0.86, cheek=0.72, chin=0.030, long=0.012, nose=(0.024, 0.056, 0.030), nose_drop=0.010, lid=(0.40, 0.22), look=(-0.25, 0),
             brow=hair, brow_tilt=(-0.3, 0.7), brow_z=0.002, brow_r=0.012, blush="#cc7f60", **{"yaw": -10, "tilt": -5, **kw})
    drop = MOUTHS[mouth][1] * 0.42
    f.part = "strap"
    f.blob(blend([ell((0, -0.108, 0.028 - drop), (0.046, 0.034, 0.030))], 0.01), skin, 160, h=0.007, group="head")  # proud chin
    f.part = ""
    for s in (1, -1):  # long pointed sideburns
        f.tube([(s * 0.160, -0.045, 0.310), (s * 0.158, -0.066, 0.235), (s * 0.138, -0.088, 0.165), (s * 0.112, -0.112, 0.135)], [0.024, 0.024, 0.019, 0.004], hair, n=9, sides=7, flat=0.7, group="head")
    f.loft([(0.15, 0.10, 0.06, 0.105), (0.25, 0.170, 0.12, 0.060), (0.36, 0.172, 0.15, 0.012)], hair, n=8, seg=22, group="head")
    f.tube([(0.120, -0.110, 0.372), (0.075, -0.170, 0.352), (0.030, -0.180, 0.322), (0.046, -0.186, 0.300)], [0.018, 0.022, 0.014, 0.004], hair, n=10, sides=7, group="head")  # one loose curl
    # wide hat, tipped to one side, with a waterfall of cockerel feathers
    old = f.frame
    f.frame = old @ Matrix.Translation((0, 0, 0.352)) @ Euler((radians(3), radians(-9), 0)).to_matrix().to_4x4()
    black = ("#2a2b30", 0.45, 0.0)
    f.loft([(0.0, 0.175, 0.170, 0), (0.07, 0.172, 0.167, 0), (0.125, 0.140, 0.136, 0), (0.150, 0.050, 0.050, 0)], black, n=10, group="head")
    f.loft([(-0.004, 0.262, 0.250, 0), (0.004, 0.275, 0.262, 0), (0.014, 0.270, 0.257, 0), (0.020, 0.17, 0.165, 0)], black, n=7, group="head")
    f.loft([(0.016, 0.180, 0.175, 0), (0.052, 0.178, 0.173, 0)], c, n=3, group="head")
    rng = np.random.default_rng(4)
    for i in range(26):
        u = i / 25
        y0 = -0.120 + 0.24 * u
        tone = ["#1f3a34", "#2d5a46", "#24262d", "#3f7358"][i % 4]
        out, down = 0.30 + 0.10 * rng.random(), 0.10 + 0.32 * rng.random()
        fy = (u - 0.55) * 0.42
        f.tube([(-0.130, y0 * 0.6, 0.075), (-0.215, y0 + fy * 0.3, 0.175 + 0.05 * rng.random()), (-out, y0 + fy * 0.8, 0.09 - 0.1 * down),
                (-out - 0.045 + 0.05 * rng.random(), y0 + fy * 1.1, -down)], [0.007, 0.022, 0.032, 0.005], (tone, 0.45, 0.0), n=9, sides=5, flat=0.35, up=(0, 1, 0), group="head")
    f.ball((-0.176, -0.055, 0.060), (0.020, 0.030, 0.030), BRASS, group="head")
    f.frame = old
    return f


# --- Austria-Hungary -------------------------------------------------------------------

def austria(mouth="smile", **kw):
    f = Figure("austria")
    c = BOARD["austria"]
    skin, hair = "#f0bda6", "#f1ede4"
    legs(f, "#e8dcc2", INK, top=0.48, spread=0.092, r=(0.095, 0.070, 0.056), tall=0.25)
    coat = f.loft([(0.43, 0.196, 0.172, -0.008), (0.52, 0.214, 0.206, -0.024), (0.64, 0.222, 0.222, -0.034), (0.78, 0.208, 0.186, -0.020),
                   (0.92, 0.196, 0.144, -0.004), (0.995, 0.150, 0.110, 0.0), (1.035, 0.082, 0.078, 0.0)], c, n=18)
    f.hug(coat)
    for i, z in enumerate((0.55, 0.635, 0.72, 0.805, 0.885)):  # hussar cords
        w = 30 + 5 * i
        for s in (1, -1):
            f.band([(0, z), (s * w * 0.5, z + 0.004), (s * w, z + 0.010)], 0.0095, BRASS, n=9, lift=0.012)
            f.button(s * w, z + 0.010, 0.016)
        f.button(0, z, 0.013)
    fur = "#e9e0d0"
    f.loft([(0.418, 0.204, 0.180, -0.008), (0.435, 0.218, 0.196, -0.010), (0.462, 0.212, 0.192, -0.012)], fur, n=6)
    f.loft([(0.985, 0.122, 0.110, 0.0), (1.055, 0.106, 0.100, 0.0)], "#7f2f27", n=4)
    f.part = "cape"
    # fur-edged jacket slung from one shoulder
    f.tube([(0.10, 0.075, 1.00), (0.215, 0.090, 0.92), (0.290, 0.105, 0.74), (0.285, 0.115, 0.56)], [0.06, 0.12, 0.13, 0.135], "#7f2f27", n=11, sides=14, flat=0.45, up=(0, 1, 0))
    f.tube([(0.165, 0.115, 0.545), (0.285, 0.060, 0.535), (0.405, 0.115, 0.545), (0.285, 0.170, 0.545), (0.165, 0.115, 0.545)], [0.024], fur, n=22, sides=7)
    f.tube([(0.07, 0.015, 1.015), (0.19, -0.020, 0.985), (0.300, 0.010, 0.900)], [0.024, 0.032, 0.026], fur, n=9, sides=8)
    f.part = ""
    # hands folded on the belly
    for s in (1, -1):
        arm(f, (s * 0.175, 0, 0.935), (s * 0.315, -0.040, 0.720), (s * 0.095, -0.262, 0.655), 0.058, c, s, skin, (0, 1, 0.1), (-s, -0.10, -0.12), "relax", BRASS, 1.1)
    H = Head(f, (0, -0.004, 1.035), skin, mouth, jaw=1.0, cheek=1.1, nose=(0.038, 0.044, 0.040), nose_drop=0.006, lid=0.40, look=(0.1, 0), brow=hair,
             brow_tilt=(-0.7, -0.7), brow_r=0.018, blush="#dd8a78", **{"yaw": 6, "tilt": 4, "nod": 3, **kw})
    # enormous whiskers joined to the moustache, with the chin left bare
    H.moustache(hair, [(0.004, 0.158, 0.010), (0.050, 0.152, 0.018), (0.100, 0.150, 0.016), (0.145, 0.165, 0.004)], [0.018, 0.028, 0.030, 0.034], n=14)
    whisk = MOUTHS[mouth][1] * 0.25
    for s in (1, -1):
        blob = blend([ell((s * 0.182, -0.022, 0.215), (0.030, 0.045, 0.065)), ell((s * 0.190, -0.050, 0.135), (0.052, 0.062, 0.075)),
                      ell((s * 0.182, -0.075, 0.060 - whisk), (0.056, 0.058, 0.070)), ell((s * 0.215, -0.060, 0.010 - whisk), (0.042, 0.040, 0.055)),
                      ell((s * 0.158, -0.090, -0.005 - whisk), (0.036, 0.036, 0.052)), ell((s * 0.232, -0.045, 0.085), (0.035, 0.040, 0.050))], 0.022)
        f.blob(blob, hair, 420, h=0.0075, group="head")
    f.loft([(0.16, 0.12, 0.05, 0.110), (0.25, 0.174, 0.11, 0.06), (0.35, 0.172, 0.15, 0.012)], hair, n=7, seg=20, group="head")
    lift_hat(f)
    # tall shako with a plume
    f.loft([(0.335, 0.184, 0.178, 0), (0.42, 0.176, 0.170, 0), (0.540, 0.158, 0.153, 0.01), (0.560, 0.158, 0.153, 0.01)], c, n=10, group="head")
    f.loft([(0.335, 0.189, 0.183, 0), (0.368, 0.187, 0.181, 0)], BRASS, n=3, group="head")
    f.loft([(0.535, 0.164, 0.159, 0.01), (0.566, 0.164, 0.159, 0.01)], BRASS, n=3, group="head")
    peak = lambda v: np.array([v[0], v[1], v[2] - 0.45 * max(0, -v[1] - 0.14)])
    f.loft([(0.328, 0.180, 0.245, -0.01), (0.336, 0.184, 0.250, -0.01), (0.344, 0.170, 0.170, 0)], (INK, 0.3, 0.0), n=6, bend=peak, group="head")
    f.tube([(-0.165, -0.085, 0.53), (0, -0.215, 0.425), (0.165, -0.085, 0.53)], [0.008], BRASS, n=14, sides=6, group="head")
    f.ball((0, -0.168, 0.515), (0.030, 0.014, 0.030), BRASS, group="head")
    f.tube([(0, -0.150, 0.540), (0, -0.150, 0.66), (0.015, -0.158, 0.78), (0.050, -0.175, 0.83)], [0.020, 0.046, 0.050, 0.018], WHITE, n=12, sides=10, group="head")
    return f


# --- Russia (three candidates) ------------------------------------------------------------

RUSSIA, PLUM, FUR = BOARD["russia"], "#6a4f7e", "#efe7da"


def russia_tsar(mouth="smile", **kw):
    """The last tsar: neat brown beard, kind tired eyes, plain officer's cap and tunic."""
    f = Figure("russia_tsar")
    c, skin, hair = RUSSIA, "#efbfa3", "#80532f"
    legs(f, "#3f3a4c", INK, top=0.56, spread=0.085, r=(0.090, 0.068, 0.054), tall=0.29)
    coat = f.loft([(0.50, 0.196, 0.160, 0.0), (0.60, 0.176, 0.144, 0.0), (0.70, 0.158, 0.130, 0.0), (0.84, 0.176, 0.140, -0.002),
                   (0.99, 0.186, 0.128, 0.0), (1.065, 0.140, 0.098, 0.006), (1.105, 0.080, 0.076, 0.008)], c, n=18)
    f.hug(coat)
    f.loft([(0.680, 0.171, 0.143, 0.0), (0.728, 0.171, 0.143, 0.0)], (INK, 0.4, 0.0), n=3)
    f.ball((0, -0.146, 0.704), (0.030, 0.012, 0.024), BRASS)
    for z in (0.79, 0.86, 0.93, 1.00):
        f.button(0, z, 0.012)
    f.band([(-46, 1.030), (-15, 0.915), (18, 0.80), (42, 0.735)], 0.030, "#5f8fc0", n=20, lift=0.013)
    f.button(34, 0.905, 0.028, (WHITE, 0.4, 0.0))
    f.button(34, 0.905, 0.015)
    medal(f, -30, 0.855, "#d9a441", 0.018)
    f.loft([(1.050, 0.112, 0.102, 0.004), (1.128, 0.100, 0.096, 0.004)], PLUM, n=4)
    epaulettes(f, 1.030, 0.180, w=0.066)
    arm(f, (0.165, 0, 0.980), (0.275, 0.020, 0.765), (0.120, -0.170, 0.780), 0.056, c, -1, WHITE, (0, 1, 0), (-1, -0.15, 0.05), "fist", PLUM, 1.15)
    arm(f, (-0.165, 0, 0.980), (-0.245, 0.015, 0.740), (-0.250, -0.050, 0.540), 0.056, c, 1, WHITE, (1, 0.1, 0), None, "relax", PLUM, 1.15)
    H = Head(f, (0, 0.004, 1.105), skin, mouth, jaw=0.90, cheek=0.85, nose=(0.027, 0.044, 0.030), lid=0.30, brow=hair, brow_tilt=(-0.9, -0.9), brow_r=0.012, look=(0.05, 0), blush=None,
             **{"yaw": 5, "nod": 2, **kw})
    d = MOUTHS[mouth][1] * 0.42
    beard(H, hair, 0.017, [ell((0, -0.092, 0.020 - d), (0.062, 0.052, 0.058))], cheek=0.128, side=0.27)
    H.moustache("#8f6038", [(0.004, 0.156, 0.008), (0.045, 0.150, 0.018), (0.088, 0.136, 0.018), (0.122, 0.144, 0.014)], [0.014, 0.023, 0.017, 0.004])
    f.loft([(0.15, 0.10, 0.06, 0.105), (0.25, 0.174, 0.12, 0.055), (0.36, 0.172, 0.150, 0.012)], hair, n=8, seg=22, group="head")
    lift_hat(f)
    f.loft([(0.330, 0.180, 0.174, 0), (0.392, 0.180, 0.174, 0)], PLUM, n=4, group="head")
    slope = lambda v: np.array([v[0], v[1], v[2] - 0.22 * (v[1] + 0.05) * ramp(0.40, 0.46, v[2])])
    f.loft([(0.390, 0.181, 0.175, 0), (0.420, 0.215, 0.208, 0), (0.452, 0.248, 0.238, 0), (0.472, 0.238, 0.228, 0), (0.486, 0.150, 0.145, 0), (0.488, 0.02, 0.02, 0)], c, n=16, seg=30, bend=slope, group="head")
    f.tube([(0.246 * cos(a), 0.236 * sin(a), 0.452 - 0.22 * (0.236 * sin(a) + 0.05)) for a in np.linspace(0, 2 * pi, 26)], [0.006], PLUM, n=36, sides=5, group="head")
    peak = lambda v: np.array([v[0], v[1], v[2] - 0.55 * max(0, -v[1] - 0.14)])
    f.loft([(0.326, 0.178, 0.242, -0.012), (0.334, 0.182, 0.247, -0.012), (0.342, 0.168, 0.168, 0)], (INK, 0.25, 0.0), n=6, bend=peak, group="head")
    f.tube([(-0.170, -0.068, 0.345), (0, -0.186, 0.352), (0.170, -0.068, 0.345)], [0.007], BRASS, n=12, sides=6, group="head")
    for k, col in ((0.026, BRASS), (0.017, WHITE), (0.009, INK)):
        f.ball((0, -0.176 - (0.026 - k) * 0.5, 0.375), (k * 0.8, 0.010, k), col, 12, 6, group="head")
    return f


def russia_cossack(mouth="smile", **kw):
    """A bear of a general: fur hat, cartridge tubes and a beard like a hedge."""
    f = Figure("russia_cossack")
    c, skin, hair, pelt = RUSSIA, "#e9ab8e", "#a4572c", "#4b3a35"
    legs(f, "#3f3a4c", INK, top=0.46, spread=0.120, r=(0.108, 0.086, 0.068), tall=0.26)
    coat = f.loft([(0.20, 0.318, 0.270, 0.0), (0.38, 0.272, 0.232, 0.0), (0.58, 0.226, 0.192, 0.0), (0.76, 0.256, 0.206, -0.004),
                   (0.93, 0.274, 0.186, 0.0), (1.03, 0.226, 0.140, 0.004), (1.085, 0.120, 0.100, 0.006)], c, n=20)
    f.hug(coat)
    f.patch(0.72, 1.07, lambda t: -3 - 20 * t, lambda t: 3 + 20 * t, PLUM, rows=8, cols=6, lift=0.008)
    f.loft([(0.560, 0.238, 0.204, 0.0), (0.600, 0.238, 0.204, 0.0)], (INK, 0.4, 0.0), n=3)
    f.ball((0, -0.208, 0.580), (0.036, 0.014, 0.028), BRASS)
    f.hug(coat)
    for s in (1, -1):  # rows of cartridge tubes
        for i in range(5):
            a = s * (27 + 6.5 * i)
            f.band([(a, 0.895), (a, 0.985)], 0.013, "#e8dfd0", n=4, lift=0.018)
            f.button(a, 0.992, 0.012)
        f.band([(s * 24, 0.885), (s * 40, 0.885), (s * 56, 0.885)], 0.008, BRASS, n=9, lift=0.020)
    f.tube([(0.320 * cos(a), 0.272 * sin(a), 0.205) for a in np.linspace(0, 2 * pi, 25)], [0.028], pelt, n=36, sides=7)
    # arms folded
    arm(f, (0.235, 0, 0.960), (0.360, -0.060, 0.745), (0.020, -0.268, 0.770), 0.074, c, -1, skin, (0, 1, 0), (-1, 0.12, 0.10), "relax", pelt, 1.12)
    arm(f, (-0.235, 0, 0.960), (-0.360, -0.060, 0.760), (-0.010, -0.305, 0.815), 0.074, c, 1, skin, (0, 1, 0), (1, 0.20, 0.05), "relax", pelt, 1.12)
    H = Head(f, (0, 0, 1.100), skin, mouth, jaw=1.08, cheek=1.25, nose=(0.046, 0.046, 0.040), lid=0.22, brow=hair, brow_tilt=(0.5, 0.5), brow_r=0.021, blush="#d4735a", **{"yaw": -4, "nod": 2, **kw})
    d = MOUTHS[mouth][1] * 0.42
    tufts = [ell((0, -0.105, 0.000 - d), (0.125, 0.080, 0.090)), ell((0.105, -0.075, 0.050 - d), (0.085, 0.075, 0.095)), ell((-0.105, -0.075, 0.050 - d), (0.085, 0.075, 0.095)),
             ell((0.050, -0.125, -0.080 - d), (0.066, 0.055, 0.085)), ell((-0.050, -0.125, -0.080 - d), (0.066, 0.055, 0.085))]
    beard(H, hair, 0.026, tufts, cheek=0.142, side=0.28, tris=900)
    H.moustache("#b8683a", [(0.004, 0.156, 0.014), (0.060, 0.148, 0.034), (0.118, 0.122, 0.040), (0.160, 0.104, 0.050)], [0.022, 0.036, 0.030, 0.006], n=14)
    f.loft([(0.15, 0.12, 0.06, 0.105), (0.25, 0.178, 0.12, 0.055), (0.36, 0.176, 0.155, 0.012)], hair, n=8, seg=22, group="head")
    lift_hat(f)
    rng = np.random.default_rng(3)
    wool = [ell((0, 0, 0.440), (0.196, 0.190, 0.120)), ell((0, 0, 0.530), (0.200, 0.194, 0.085))]
    for i in range(46):
        a, z = i * 2.39996, 0.352 + 0.235 * (i / 45)
        q = 0.182 if z < 0.56 else 0.150
        wool.append(ell((q * cos(a), q * 0.97 * sin(a), z + 0.01 * rng.random()), (0.040, 0.040, 0.038)))
    f.blob(blend(wool, 0.012), pelt, 1300, h=0.009, group="head")
    f.ball((0, -0.232, 0.455), (0.034, 0.016, 0.044), BRASS, 14, 6, group="head")
    f.ball((0, -0.246, 0.455), (0.019, 0.010, 0.026), WHITE, 12, 6, group="head")
    return f


def russia_mystic(mouth="smile", **kw):
    """The adviser nobody invited: long hair, longer beard, eyes that never blink."""
    f = Figure("russia_mystic")
    robe_c = mix(RUSSIA, PLUM, 0.55)
    c, skin, hair = RUSSIA, "#e3b79c", "#2e2524"
    f.loft([(0.30, 0.05, 0.05, 0), (0.05, 0.05, 0.05, 0)][::-1], INK, n=3)
    robe = f.loft([(0.030, 0.270, 0.240, 0.0), (0.20, 0.245, 0.215, 0.0), (0.50, 0.196, 0.166, 0.0), (0.76, 0.158, 0.130, 0.0), (0.98, 0.172, 0.124, 0.0),
                   (1.10, 0.150, 0.104, 0.004), (1.165, 0.082, 0.078, 0.008)], robe_c, n=22, seg=40, folds=9, fold_depth=0.045)
    f.hug(robe)
    f.band([(0, 0.06), (0, 0.40), (0, 0.74)], 0.010, RUSSIA, n=16, lift=0.012)
    f.loft([(0.735, 0.172, 0.143, 0), (0.765, 0.176, 0.147, 0), (0.795, 0.172, 0.142, 0)], RUSSIA, n=5)
    for x, z in ((-0.045, 0.43), (-0.012, 0.37)):  # rope ends
        f.tube([(-0.030, -0.148, 0.765), (x, -0.176, 0.60), (x, -0.205, z)], [0.012, 0.011, 0.019], RUSSIA, n=8, sides=6)
    f.tube([(-0.105, -0.075, 1.115), (-0.070, -0.150, 0.98), (0, -0.176, 0.865), (0.070, -0.150, 0.98), (0.105, -0.075, 1.115)], [0.006], BRASS, n=20, sides=5)
    f.ball((0, -0.182, 0.845), (0.036, 0.012, 0.036), BRASS, 14, 6)
    arm(f, (0.150, 0, 1.050), (0.285, -0.020, 0.850), (0.305, -0.190, 1.020), 0.056, robe_c, -1, skin, (0, -1, 0.1), (0.05, -0.10, 1), "open", robe_c, 1.75)
    arm(f, (-0.150, 0, 1.050), (-0.275, -0.010, 0.850), (-0.085, -0.190, 0.835), 0.056, robe_c, 1, skin, (0, 1, 0), (1, -0.1, 0.25), "relax", robe_c, 1.75)
    H = Head(f, (0, 0.004, 1.165), skin, mouth, jaw=0.86, cheek=0.62, long=0.012, nose=(0.027, 0.054, 0.034), nose_drop=0.012, eye=1.10, lid=0.03, brow=hair, brow_tilt=(0.55, 0.55), brow_r=0.013, brow_z=0.014,
             blush=None, **{"nod": 6, **kw})
    d = MOUTHS[mouth][1] * 0.42
    beard(H, hair, 0.018, [ell((0, -0.100, 0.000 - d), (0.078, 0.056, 0.090)), ell((0.022, -0.118, -0.110 - d), (0.042, 0.036, 0.110)), ell((-0.026, -0.118, -0.090 - d), (0.040, 0.036, 0.110))],
          cheek=0.128, side=0.26, tris=900)
    H.moustache(hair, [(0.004, 0.156, 0.008), (0.045, 0.148, 0.018), (0.086, 0.115, 0.020), (0.100, 0.070, 0.022)], [0.013, 0.022, 0.019, 0.005])
    f.loft([(0.10, 0.14, 0.06, 0.110), (0.25, 0.180, 0.13, 0.055), (0.36, 0.174, 0.168, 0.010), (0.425, 0.095, 0.095, 0.006)], hair, n=10, seg=24, group="head")
    for s in (1, -1):  # curtains of hair from a centre parting
        f.tube([(s * 0.006, -0.130, 0.412), (s * 0.088, -0.140, 0.380), (s * 0.168, -0.075, 0.290), (s * 0.186, -0.040, 0.150), (s * 0.176, -0.045, 0.010), (s * 0.170, -0.060, -0.090)],
               [0.028, 0.044, 0.046, 0.050, 0.048, 0.014], hair, n=18, sides=9, flat=0.8, group="head")
    return f


# --- Turkey ----------------------------------------------------------------------------

def turkey(mouth="smile", **kw):
    f = Figure("turkey")
    c = BOARD["turkey"]
    skin, hair, trim = "#d99f78", "#8d8780", "#f0e5cf"
    legs(f, "#2f4a50", INK, top=0.40, spread=0.115, r=(0.105, 0.085, 0.066))
    vest = f.loft([(0.36, 0.236, 0.212, -0.006), (0.50, 0.258, 0.246, -0.022), (0.66, 0.262, 0.250, -0.026), (0.82, 0.240, 0.200, -0.010),
                   (0.95, 0.200, 0.145, 0.0), (1.02, 0.120, 0.100, 0.0), (1.055, 0.080, 0.076, 0.0)], "#2f5f63", n=16)
    f.hug(vest)
    f.patch(0.86, 1.035, lambda t: -3 - 17 * t, lambda t: 3 + 17 * t, WHITE, rows=6, cols=6, lift=0.010)
    for z in (0.70, 0.765, 0.83):
        f.button(0, z, 0.014)
    f.hug(vest)
    f.patch(0.485, 0.645, lambda t: -80, lambda t: 80, "#a8443a", rows=6, cols=20, lift=0.020)
    for z in (0.525, 0.565, 0.605):
        f.band([(-60, z), (0, z - 0.012), (60, z)], 0.006, BRASS, n=16, lift=0.024)
    # grand open coat: a shell with a gap at the front
    rings = spline_rings([(0.13, 0.320, 0.285, 0.02), (0.30, 0.306, 0.280, 0.006), (0.50, 0.292, 0.276, -0.008), (0.68, 0.288, 0.268, -0.016), (0.84, 0.264, 0.216, -0.004),
                          (0.96, 0.224, 0.160, 0.0), (1.035, 0.140, 0.116, 0.0)], 16)
    verts, faces, seg = [], [], 40
    edge = {1: [], -1: []}
    for i, (z, rx, ry, y) in enumerate(rings):
        gap = radians(34 - 12 * (i / 15) ** 2)
        for j in range(seg):
            a = gap + (2 * pi - 2 * gap) * j / (seg - 1)
            w = 1 + 0.030 * max(0, 1 - i / 9) * cos(9 * a)
            verts.append((rx * w * sin(a), y - ry * w * cos(a), z))
        edge[1].append(verts[-seg])
        edge[-1].append(verts[-1])
    for i in range(15):
        for j in range(seg - 1):
            a = i * seg + j
            faces.append((a, a + 1, a + 1 + seg, a + seg))
    shell = f.mesh(verts, faces, c)
    f.mesh([Vector(v) * 0.985 for v in verts], [q[::-1] for q in faces], "#b57d25")
    for s in (1, -1):
        f.tube(edge[s], [0.030, 0.032, 0.034, 0.030], trim, n=22, sides=8)
        for k in (3, 5, 7):
            p = Vector(edge[s][k + 2])
            f.tube([p + Vector((s * 0.03, -0.010, 0)), p + Vector((s * 0.075, 0.012, 0.004))], [0.008], BRASS, n=4, sides=6)
            f.ball(p + Vector((s * 0.085, 0.016, 0.004)), 0.014, BRASS)
    hem = [verts[j] for j in range(seg)]
    f.tube(hem, [0.027], trim, n=44, sides=7)
    ring = [(0.150 * sin(a), 0.010 - 0.118 * cos(a), 1.030 - 0.030 * cos(a)) for a in np.linspace(radians(24), radians(336), 15)]
    f.tube(ring, [0.036, 0.044, 0.044, 0.036], trim, n=24, sides=9)
    # arms wide: welcome, sit down, have coffee
    for s in (1, -1):
        arm(f, (s * 0.200, 0, 0.930), (s * 0.385, -0.030, 0.760), (s * 0.490, -0.190, 0.905), 0.074, c, s, skin, (-s * 0.35, -0.55, 0.75), (s * 0.55, -0.55, 0.45), "open", trim, 1.32)
    H = Head(f, (0, 0.0, 1.045), skin, mouth, jaw=1.14, cheek=1.25, nose=(0.044, 0.044, 0.040), nose_drop=0.002, lid=0.30, brow="#55504c", brow_tilt=(-0.8, -0.8), brow_z=0.004,
             brow_r=0.019, blush="#c97c5a", **{"tilt": -4, "yaw": -4, **kw})
    beard(H, hair, 0.024, [ell((0, -0.085, 0.030 - MOUTHS[mouth][1] * 0.42), (0.098, 0.075, 0.062))], cheek=0.140, side=0.27)
    H.moustache("#6d6762", [(0.004, 0.158, 0.012), (0.050, 0.152, 0.026), (0.095, 0.138, 0.026), (0.128, 0.128, 0.024)], [0.019, 0.030, 0.024, 0.006], n=14)
    f.loft([(0.15, 0.12, 0.06, 0.105), (0.25, 0.176, 0.12, 0.055), (0.36, 0.174, 0.155, 0.012)], hair, n=8, seg=22, group="head")
    lift_hat(f)
    f.loft([(0.338, 0.180, 0.174, 0), (0.45, 0.160, 0.155, 0), (0.560, 0.138, 0.134, 0.0), (0.572, 0.130, 0.126, 0.0)], "#8e2f2f", n=10, group="head")
    f.tube([(0, 0, 0.572), (0, 0, 0.592)], [0.010, 0.007], INK, n=3, sides=6, group="head")
    f.tube([(0, 0, 0.586), (0.080, -0.030, 0.592), (0.150, -0.055, 0.555), (0.172, -0.062, 0.470)], [0.006], INK, n=12, sides=6, group="head")
    f.tube([(0.171, -0.062, 0.480), (0.174, -0.063, 0.440), (0.178, -0.064, 0.375)], [0.012, 0.019, 0.026], INK, n=6, sides=9, group="head")
    f.ball((0.171, -0.062, 0.478), 0.017, BRASS, group="head")
    return f


def spline_rings(rings, n):
    from kit import spline

    return spline(rings, n)


CAST = dict(england=england, france=france, germany=germany, italy=italy, austria=austria, russia=russia_tsar, turkey=turkey)
RUSSIANS = dict(tsar=russia_tsar, cossack=russia_cossack, mystic=russia_mystic)


# --- Bathing suits ------------------------------------------------------------------------

# shoulder half width, waist half width, belly depth, top of the legs, leg thickness
FIGURES = dict(england=(0.150, 0.118, 0.105, 0.66, 0.066), france=(0.160, 0.150, 0.150, 0.50, 0.076), germany=(0.215, 0.205, 0.188, 0.50, 0.092),
               italy=(0.182, 0.130, 0.112, 0.56, 0.076), austria=(0.172, 0.190, 0.205, 0.48, 0.076), russia=(0.164, 0.136, 0.122, 0.56, 0.072),
               turkey=(0.205, 0.228, 0.238, 0.45, 0.094))


def striped(ob, start, step, other):
    """Paint every second band of a mesh in another colour, counting from the height `start`."""
    ob.data.materials.append(mat_of(other))
    ob.data.polygons.foreach_set("material_index", [int((p.center.z - start) // step) % 2 for p in ob.data.polygons])


def towel(f, name):
    """A towel of his colour round the neck: it shows from every side. The browser takes it off in the water (rig.py keeps it apart)."""
    c, n, y, w = BOARD[name], f.neck, f.head.neck_y, FIGURES[name][0]
    f.part = "towel"
    front = [f.on(s * 24, n - d, 0.020)[0] for s in (-1, 1) for d in (0.36, 0.24, 0.13)]
    L, R = front[:3], front[3:][::-1]
    path = [*L, (-w * 0.62, y * 0.8 - 0.010, n - 0.022), (-w * 0.34, y + 0.082, n - 0.006), (0, y + 0.104, n - 0.004), (w * 0.34, y + 0.082, n - 0.006), (w * 0.62, y * 0.8 - 0.010, n - 0.022), *R]
    f.tube(path, [0.036, 0.040, 0.044, 0.048, 0.048, 0.048, 0.048, 0.048, 0.044, 0.040, 0.036], c, n=30, sides=8)
    f.part = ""
    return f


def swimmer(name, mouth="smile", plain=False, **kw):
    """The same head and hat on a bare-chested body in striped trunks of his country's colour."""
    import bpy

    f = CAST[name](mouth, **kw)
    H = f.head
    for group in [g for g in f.groups if g != "head"]:
        for ob in f.groups.pop(group):
            f.tris -= sum(len(p.vertices) - 2 for p in ob.data.polygons)
            bpy.data.objects.remove(ob)
    f.frame = Matrix()
    c, skin, n = BOARD[name], H.skin, f.neck
    w, waist, belly, top, leg = FIGURES[name]
    ny = H.neck_y if plain else 0.0  # some of the Italians carry their heads in front of them
    if plain:
        f.lean = 0
    # rings sit exactly on the stripe edges, so seat and legs share one set of stripes
    hem, end = top - 0.135, n - 0.025
    line = spline_rings([(top - 0.09, waist * 0.90, belly * 0.84, 0.0), (top + 0.05, waist * 1.02, belly * 0.98, -0.008), (top + 0.20, waist, belly, -0.012 - belly * 0.06),
                         (n - 0.24, (w + waist) / 2 * 1.02, belly * 0.88, -0.006 + ny * 0.15), (n - 0.12, w, min(belly, 0.125), ny * 0.45), (n - 0.055, w * 0.74, 0.094, 0.004 + ny * 0.75), (end, w * 0.50, 0.078, 0.006 + ny * 0.9)], 80)
    ring = lambda z, by=1.0: (z, np.interp(z, line[:, 0], line[:, 1]) * by, np.interp(z, line[:, 0], line[:, 2]) * by, np.interp(z, line[:, 0], line[:, 3]))
    torso = f.loft([ring(z) for z in np.linspace(top + 0.03, end, 13)], skin, n=13, seg=26, least=10)
    step = 0.050
    seat = f.loft([ring(hem + step * i, 1.045) for i in range(1, 6)], c, n=5, seg=24, least=5)
    if not plain:
        striped(seat, hem, step, CREAM)
    f.loft([ring(hem + step * 5 - 0.004, 1.06), ring(hem + step * 5 + 0.020, 1.06), ring(hem + step * 5 + 0.030, 1.02)], ("#d8a93c" if name.startswith("papacy") else CREAM) if plain else c, n=3, seg=24, least=3)  # waistband
    f.hug(torso)
    f.loft([(n - 0.040, w * 0.56, 0.086, 0.005 + ny * 0.85), (n + 0.010, 0.066, 0.066, 0.004 + ny)], skin, n=4, seg=14)
    for s in (1, -1):
        S = (s * (w - 0.004), ny * 0.4, n - 0.105)
        r = 0.046 + 0.05 * (w - 0.15)
        arm(f, S, (s * (w + 0.12), 0, n - 0.32), (s * (w + 0.10), -0.08, n - 0.52), r, skin, -s, skin, (-s, 0, 0))
        f.part = "sleeve" + side_of(s)
        out = np.array([1, 0, 0]) * s if FOR_RIG else np.array([s * 0.49, 0, -0.87])
        f.tube([np.array(S) - out * 0.07, np.array(S) - out * 0.01, np.array(S) + out * 0.05, np.array(S) + out * 0.13], [r * 1.10, r * 1.26, r * 1.20, r * 0.96], skin, n=7, sides=12)  # shoulder
        # bare legs and feet, with the trunks down to mid-thigh
        x = s * waist * 0.50
        f.part = "leg" + side_of(s)
        knee = 0.5 * top + 0.03
        f.joints[f.part] = (np.array([x, 0, top]), np.array([x, -0.006, knee]), np.array([x * 1.04, 0.008, 0.075]), np.array([x * 1.04 + s * 0.025, -0.110, 0.030]))
        f.tube([(x, 0, top - 0.02), (x, 0, knee + 0.06), (x, -0.004, knee), (x, 0.010, knee * 0.62), (x * 1.04, 0.008, 0.045)], [leg, leg * 0.80, leg * 0.70, leg * 0.70, leg * 0.42], skin, n=12, sides=12)
        thigh = f.tube([(x, 0, hem), (x, 0, hem + 4 * step)], [leg * 1.12, leg * 1.18, leg * 1.14], c, n=5, sides=14, least=5)
        if not plain:
            striped(thigh, hem, step, CREAM)
        toes = [ell((x * 1.04 + s * 0.022 + t * 0.017, -0.128 + abs(t - s * -1.2) * 0.007, 0.020), (0.011, 0.018, 0.013)) for t in (-2, -1, 0, 1, 2)]
        foot = blend([ell((x * 1.04, 0.012, 0.040), (0.040, 0.050, 0.040)), ell((x * 1.04 + s * 0.016, -0.066, 0.028), (0.042, 0.068, 0.028)), *toes], 0.018)
        flat = lambda X, foot=foot: np.maximum(foot(X), 0.003 - X[..., 2])
        flat.box = foot.box
        f.blob(flat, skin, 260, h=0.0065)
    f.part = ""
    if name == "england":  # bow tie
        for s in (1, -1):
            f.tube([(s * 0.004, -0.092, n - 0.030), (s * 0.040, -0.098, n - 0.028), (s * 0.066, -0.092, n - 0.028)], [0.010, 0.024, 0.026], INK, n=6, sides=8, flat=0.4, up=(0, 1, 0))
        f.ball((0, -0.098, n - 0.029), 0.013, INK)
    return f


DRESSED = list(CAST)
for _n in DRESSED:
    CAST[_n + "_swim"] = lambda mouth="smile", _n=_n, **kw: towel(swimmer(_n, mouth, **kw), _n)
