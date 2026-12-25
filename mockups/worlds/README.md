# World mockups

3D scenes for the browser that show how the Parley worlds could look: the mountaintop
villa with its carved war table and three talking rooms with windows, locks and knocking,
the glass-floored space station, and a Renaissance palazzo for the Machiavelli variant (rules and
ideas: `docs/vr-world-design.md` §2). They play fixed samples of 1901 and 1454. It is not the
game engine and not a VRChat world.

Run it from this folder with any static server, e.g. `python3 -m http.server`.

| File | What it holds |
|---|---|
| `core.js` | Camera, light, haze, sound, the delegates |
| `board.js` | The relief map, pieces, the sample turns |
| `house.js`, `house_*`, `t_*`, `calm*` | **The refined villa corner**, the first scene built to Quest limits: 3D model, baked light, painted fjord, material tiles, and the calm board |
| `villa.js`, `rooms.js` | The place itself; the three rooms and their locks |
| `station.js`, `earth.jpg` | The space station; the globe picture is public-domain Natural Earth, recoloured |
| `palazzo.js`, `italy.js` | The palazzo, hidden study and gondola; the variant's powers, pieces and sample campaign with bribes |
| `app.js`, `index.html` | Buttons and captions |
| `europe*`, `italy*` | The baked maps, made by `map-source/` |

**The map is original.** Province shapes were laid out here from public-domain Natural
Earth districts, rivers and lakes and NOAA's public-domain ETOPO 2022 elevation. No existing
board picture was used. `map-source/ids.py` compares the borders with the classic board's
adjacency list: all match except Denmark-Sweden, which face each other across a strait.

The Italy board is laid out the same way and is a **visual mockup only**: its borders do not yet
match the variant's adjacency list everywhere (Pontremoli and the Venetian lagoon are
left out). Every move in the sample campaign is legal on both.

To rebuild: put the four Natural Earth 10m shapefiles beside the scripts, then run `dem.py`,
`ids.py europe`, `bake.py europe <output path>` (or `italy`).

## The refined corner (`house.js`)

About 246,000 triangles and 66 draws in the widest view, no live shadows, no post effects, nothing
see-through except the lettering of the wall clock. Never run on a headset yet.

Rebuild with Blender's Python module (`pip install bpy numba oidn`; paths at the top of each script point to `/tmp`):
`far.py 6144 24` renders the fjord, `post.py 1.0` develops it, `near.py bake 2048 256` models the terrace and
bakes its light, `dn.py` and `smooth.py` remove grain, `pack.py` writes the pictures. `calm.py` draws the
flat board from `europe_data.png` and checks its borders. About 35 minutes on four cores.

**The three first sketches are not Quest-ready.** They draw 200-365 objects and 0.6-1.5 million triangles a
frame, use bloom and live reflections, and have never been run on a headset. The real world
needs a light near space and a pre-rendered distance.
