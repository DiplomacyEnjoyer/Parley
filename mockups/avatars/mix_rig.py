"""The mix-and-match set as halves the browser can put together: any head on any body, in any colour.

python mix_rig.py <output folder> [part ...]   -> body_toga.glb, head_laurel.glb, ...

A half carries no finished colours. Each point says which ink it has and how much light falls on it; the inks are listed with
the model as [plain, player, skin], three times red-green-blue: colour = plain + player * his colour + skin * his skin.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

import cast
import cast_1454  # noqa: F401  the trunks come from there
import cast_mix as M
import kit
import rig

KEY, FLESH = "#fe0180", "#80fe01"  # colours nobody uses, so that every ink has a name of its own
BLACK, WHITE = "#000000", "#ffffff"
HEAD_BUDGET, BODY_BUDGET = 5000, 5000  # together what rig.py allows one man
cast.FOR_RIG = True
now = [KEY, FLESH]


def dressed(body, head):
    return lambda mouth="smile", **kw: M.build(body, head, now[0], mouth, now[1], **kw)


def bather(mouth="smile", **kw):
    cast.BOARD["mix"] = now[0]
    return cast_1454.bather("mix", mouth, **kw)


cast.CAST["mix"] = dressed("suit", "boss")
cast.FIGURES["mix"] = (0.186, 0.176, 0.150, 0.60, 0.078)
cast.CAST["body_trunks"] = bather
for b in M.BODIES:
    cast.CAST["body_" + b] = dressed(b, "boss")
for h in M.HEADS:
    cast.CAST["head_" + h] = dressed("suit", h)


def slots(name):
    """The colour of every piece, in the order they are built."""
    kit.DETAIL = 0.4
    f = cast.CAST[name]("aa")
    out = [m.name for obs in f.groups.values() for ob in obs for m in ob.data.materials]
    for obs in f.groups.values():
        for ob in obs:
            bpy.data.objects.remove(ob)
    return out


def inks(name):
    seen, keep = [], now[:]
    for now[:] in ([KEY, FLESH], [BLACK, BLACK], [WHITE, BLACK], [BLACK, WHITE]):
        seen.append(slots(name))
    now[:] = keep
    rgb = lambda m: [int(m[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    out = {}
    for key, plain, player, skin in zip(*seen):
        a, b, c = rgb(plain), rgb(player), rgb(skin)
        out[key] = [round(v, 4) for v in (*a, *(q - p for p, q in zip(a, b)), *(q - p for p, q in zip(a, c)))]
        for i, k in enumerate(rgb(key)):  # and it must give the right answer for a colour it has not seen
            got = out[key][i] + out[key][3 + i] * rgb(KEY)[i] + out[key][6 + i] * rgb(FLESH)[i]
            assert abs(got - k) < 0.012, (name, key, got, k)
    return out


if __name__ == "__main__":
    where, parts = sys.argv[1], sys.argv[2:] or ["body_trunks", *("body_" + b for b in M.BODIES), *("head_" + h for h in M.HEADS)]
    os.makedirs(where, exist_ok=True)
    for part in parts:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        half, own = part.split("_")
        tints = inks(part)
        body, arm = rig.build(part, where, half, HEAD_BUDGET if half == "head" else BODY_BUDGET, lambda f: tints)
        if half == "head":
            body["skin"] = M.TONES[M.HEADS[own][1]]
        rig.export(part, where, unity=False)
        os.remove(os.path.join(where, part + "_colours.png"))
        print(f"{part}: {len(body.data.polygons)} triangles, {len(body.data.vertices)} points, {len(tints)} inks", flush=True)
