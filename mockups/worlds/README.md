# World mockups

3D scenes for the browser that show how the Parley worlds could look: the mountaintop
villa with its carved war table and three talking rooms with windows, locks and knocking,
and the glass-floored space station (rules and ideas: `docs/vr-world-design.md` §2). It plays a fixed sample of 1901. It is not the
game engine and not a VRChat world.

Run it from this folder with any static server, e.g. `python3 -m http.server`.

| File | What it holds |
|---|---|
| `core.js` | Camera, light, haze, sound, the delegates |
| `board.js` | The relief map, pieces, the sample turns |
| `villa.js`, `rooms.js` | The place itself; the three rooms and their locks |
| `station.js`, `earth.jpg` | The space station; the globe picture is public-domain Natural Earth, recoloured |
| `app.js`, `index.html` | Buttons and captions |
| `europe*` | The baked map, made by `map-source/` |

**The map is original.** Province shapes were laid out here from public-domain Natural
Earth districts, rivers and lakes and NOAA's public-domain ETOPO 2022 elevation. No existing
board picture was used. `map-source/ids.py` compares the borders with the classic board's
adjacency list: all match except Denmark-Sweden, which face each other across a strait.
To rebuild: put the four Natural Earth 10m shapefiles beside the scripts, then run `dem.py`,
`ids.py europe`, `bake.py europe <output path>`.
