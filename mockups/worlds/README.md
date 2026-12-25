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

**Not Quest-ready.** These scenes draw 200-365 objects and 0.6-1.5 million triangles a
frame, use bloom and live reflections, and have never been run on a headset. The real world
needs a light near space and a pre-rendered distance.
