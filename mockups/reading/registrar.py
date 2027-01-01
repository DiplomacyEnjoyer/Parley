"""The Registrar of the Wheel: the very old, very tall man who stands by the board and reads the orders.
   Made with the kit of the seven players (../avatars), in black and ivory because he belongs to nobody.
     python registrar.py picture <out.png> [mouth] [face]     python registrar.py rig <folder>"""
import os, sys
from math import cos, pi, radians, sin
import bpy, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../avatars"))
import cast, kit
from cast import BRASS, INK, MOUTHS, WHITE, Head, arm, ell, blend, legs
from kit import Figure

BLACK, SATIN, IVORY, SILVER, HAIR, SKIN = "#2b2a30", ("#3c3a44", 0.35, 0.0), "#efe6d0", ("#c9ced6", 0.30, 0.55), "#e9e6e0", "#e3c1a8"


def registrar(mouth="rest", **kw):
    f = Figure("registrar")
    legs(f, "#232228", INK, top=0.74, spread=0.068, r=(0.074, 0.052, 0.044))
    coat = f.loft([(0.66, 0.136, 0.112, 0.008), (0.80, 0.134, 0.110, 0.004), (0.96, 0.128, 0.106, 0.0), (1.12, 0.144, 0.112, -0.002),
                   (1.265, 0.168, 0.108, 0.004), (1.325, 0.128, 0.090, 0.010), (1.365, 0.068, 0.066, 0.012)], BLACK, n=20)
    f.hug(coat)
    f.part = "cape"  # the tails of the coat, down to the calves
    for s in (1, -1):
        f.tube([(s * 0.064, 0.098, 0.78), (s * 0.072, 0.122, 0.54), (s * 0.062, 0.128, 0.24)], [0.082, 0.074, 0.040], BLACK, n=10, sides=10, flat=0.25, up=(0, 1, 0))
    f.part = ""
    f.patch(0.70, 1.30, lambda t: -24 + 2 * t, lambda t: 24 - 2 * t, "#d9cdb2", rows=14, lift=0.006)          # ivory waistcoat
    f.patch(1.10, 1.325, lambda t: -3 - 17 * t, lambda t: 3 + 17 * t, WHITE, rows=6, cols=6, lift=0.011)      # stiff shirt front
    for s in (1, -1):
        f.band([(s * 24, 0.70), (s * 22, 0.96), (s * 24, 1.12), (s * 33, 1.23), (s * 50, 1.32)], 0.026, SATIN, n=18, lift=0.012)
    for z in (0.76, 0.84, 0.92, 1.00):
        f.button(0, z, 0.009, SILVER)
    f.loft([(1.318, 0.082, 0.082, 0.002), (1.392, 0.078, 0.080, 0.002)], WHITE, n=4)                            # high collar
    for s in (1, -1):                                                                                          # white tie
        f.tube([(s * 0.004, -0.096, 1.328), (s * 0.034, -0.102, 1.332), (s * 0.056, -0.096, 1.330)], [0.008, 0.020, 0.021], IVORY, n=6, sides=8, flat=0.4, up=(0, 1, 0))
    f.ball((0, -0.102, 1.329), 0.011, IVORY)
    # the chain of his office: flat silver links over the shoulders and the seal of the Wheel
    for s in (1, -1):
        f.band([(s * 60, 1.30), (s * 50, 1.235), (s * 35, 1.140), (s * 20, 1.062), (s * 4, 1.030)], 0.012, SILVER, n=22, lift=0.021)
        for a, z in ((57, 1.285), (50, 1.245), (43, 1.20), (35, 1.155), (26, 1.112), (16, 1.074), (6, 1.036)):
            f.button(s * a, z, 0.0185, SILVER)
    f.button(0, 0.998, 0.040, SILVER); f.button(0, 0.998, 0.030, ("#23222a", 0.4, 0.0)); f.button(0, 0.998, 0.010, SILVER)
    # one arm behind his back, the other holds the pointer
    arm(f, (0.136, 0, 1.262), (0.262, 0.030, 1.010), (0.120, 0.130, 0.860), 0.049, BLACK, -1, WHITE, (0, 1, 0), None, "relax", WHITE, 1.10)
    arm(f, (-0.136, 0, 1.262), (-0.250, -0.030, 1.030), (-0.190, -0.230, 1.010), 0.049, BLACK, 1, WHITE, (0.3, 0, -1), (0.1, -1, 0), "fist", WHITE, 1.10)
    H = Head(f, (0, 0.000, 1.392), SKIN, mouth, jaw=0.80, chin=0.036, long=0.026, cheek=0.46, nose=(0.023, 0.078, 0.036), nose_drop=0.022, eye=0.86, lid=(0.44, 0.44), look=(0, -0.2),
             brow=HAIR, brow_z=-0.004, brow_tilt=(0.75, 0.75), brow_r=0.017, blush=None, lip="#a9786c", **{"yaw": 0, **kw})
    for s in (1, -1):
        # white whiskers that stand away from the cheeks, and the last hair round the back of a bald head
        f.tube([(s * 0.163, -0.020, 0.262), (s * 0.176, -0.036, 0.200), (s * 0.170, -0.056, 0.135), (s * 0.142, -0.074, 0.078), (s * 0.120, -0.076, 0.040)],
               [0.012, 0.030, 0.040, 0.028, 0.004], HAIR, n=13, sides=8, flat=0.7, up=(0, 1, 0), group="head")
        e = H.at(s * 0.062, 0.244, 0.020)                                                                     # small spectacles, low on the nose
        f.ring(e, 0.034, 0.0385, 0.004, SILVER, group="head")
        f.tube([e + [s * 0.038, 0.002, 0.004], (s * 0.150, -0.090, 0.252), (s * 0.182, -0.010, 0.250)], [0.0030], SILVER, n=8, sides=4, group="head")
        f.part = "brow"  # lines under the eyes and beside the nose: he is very old
        f.part = ""
        line = [H.at(s * x, z, -0.0008) for x, z in ((0.040, 0.172), (0.064, 0.142), (0.074, 0.104))]
        f.tube(line, [0.0015, 0.0034, 0.0012], "#b98f78", n=7, sides=4, group="head")
    for z in (0.352, 0.374):
        f.tube([H.at(x, z - 0.4 * x * x, -0.0008) for x in (-0.070, -0.035, 0, 0.035, 0.070)], [0.0010, 0.0028, 0.0028, 0.0028, 0.0010], "#c39c85", n=9, sides=4, group="head")
    b, r = H.at(-0.03, 0.262, 0.012), H.at(0.03, 0.262, 0.012)
    f.tube([b, (b + r) / 2 + [0, -0.004, 0.007], r], [0.0030], SILVER, n=7, sides=4, group="head")
    horse = [(0.182 * cos(a), 0.010 + 0.166 * sin(a), 0.215 + 0.045 * sin(a)) for a in np.linspace(radians(2), radians(178), 13)]
    f.tube(horse, [0.018, 0.046, 0.058, 0.050, 0.058, 0.046, 0.018], HAIR, n=22, sides=8, flat=0.62, up=(0, 0, 1), group="head")
    return f


cast.CAST["registrar"] = registrar
cast.FIGURES["registrar"] = (0.140, 0.110, 0.104, 0.74, 0.060)

if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if sys.argv[1] == "picture":
        import render
        out, mouth, face = sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "rest", len(sys.argv) > 4
        render.stage(24, (600, 800)); render.floor_and_wall(wall="#6b6258")
        f = registrar(mouth); print("triangles", f.tris)
        render.camera(*(((0.7, -4.0, f.neck + .25), (0, 0, f.neck + .13), 190) if face else ((1.0, -5.2, 1.5), (0, 0, 0.98), 62)))
        bpy.context.scene.render.filepath = out; bpy.ops.render.render(write_still=True)
    else:
        import rig
        os.makedirs(sys.argv[2], exist_ok=True); body, bones = rig.build("registrar", sys.argv[2])
        print(len(body.data.polygons), "triangles"); assert len(body.data.polygons) <= rig.BUDGET; rig.export("registrar", sys.argv[2], unity=False)
