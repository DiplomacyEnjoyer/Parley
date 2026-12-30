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
| `house.js`, `house_*`, `t_*`, `calm*` | **The refined villa**, the first scene built to Quest limits: 3D model, baked light, painted fjord, material tiles, and the calm board |
| `villa.js`, `rooms.js` | The place itself; the three rooms and their locks |
| `station.js`, `earth.jpg` | The space station; the globe picture is public-domain Natural Earth, recoloured |
| `palazzo.js`, `italy.js` | The palazzo, hidden study and gondola; the variant's powers, pieces and sample campaign with bribes |
| `app.js`, `index.html` | Buttons and captions |
| `europe*`, `italy*` | The baked maps, made by `map-source/` |

**The map is original.** Province shapes were laid out here from public-domain Natural
Earth districts, rivers and lakes and NOAA's public-domain ETOPO 2022 elevation. No existing
board picture was used. `map-source/ids.py` compares the borders with the classic board's
adjacency list: all match except Denmark-Sweden, which face each other across a strait.

There are two Italy boards. The palazzo's (`italy*`) is a **visual mockup only**: its borders do not
match the variant's list everywhere. **The villa's (`calm_italy*`) is exact**: all 81 spaces, and two spaces
touch on the picture exactly when a piece may move between them (222 pairs, none missing, none extra,
counted on the finished picture). `map-source/rules.py` does it: it starts from our own outline, enlarges the
crowded north, and nudges the borders until the neighbours are right. It reads the list of neighbours from the
git-ignored `third_party/njudge/`; no board picture was used. `italy_plan.npy` is the chosen result.
Piombino includes Elba, so that it reaches the western sea. Every move in the sample campaign is legal.

To rebuild: put the four Natural Earth 10m shapefiles beside the scripts, then run `dem.py`,
`ids.py europe`, `bake.py europe <output path>` (or `italy`).

## The refined villa (`house.js`)

**Two games, one house.** `app.js` lists "The villa" (Europe 1901, seven players) and "The villa, Italy 1454"
(eight players). `Core.house` takes the powers, pieces, turns, clock, wall map, room guests and docks from the
map on the table. Italy adds horses and galleys, towers for garrisons, cities with corner towers when they are
walled (gold in the middle if they earn money), and a coin tray per player on the rim. Whole world with Italy:
about 171,000 triangles, with Europe about 158,000 (both with the steam and candles grotto, itself 14,600).

Before the bigger grotto and Italy: about 150,000 triangles loaded in total (it was about 140,000 before the main room grew), and at most about 138,000
in 126 draws in the views measured. Main room 37,400 and its roof 4,500; garden, cliff, floating rock and the
mountain under them 50,900; grotto inside 7,700; jacuzzi ribs 2,100; planning shack 6,700; map 14,000; town
markers 3,300; pieces 5,700; the old men and the duck 5,400; falling water 4,000; the seven characters 67,700 (at most about 219,000 with them); the rest is stand-in people for Italy,
sky and small parts. No live shadows, no post effects. Only the grotto has see-through parts: five steam sheets and the candle glows, both one draw each. Never run on a headset yet.

`house.js` keeps a `ground(p)` function: the height of the floor at any spot, or nothing where you cannot stand.
Tap to walk uses it, also on the stairs, the bridge and in the pit.

**The grotto** (`house_rooms.js`): the waterfall is solid strands. They slide aside when it is unlocked, and part
round one gap at eye height. Inside is the look Sean picked (steam and candles, 2026-12-27): `house-source/grotto/cave.py`
makes the rock terraces, the candles and one picture that holds both colour and candlelight. The pool mirrors a small
painted strip of the cave wall. You walk on the first ledge, not in the pool. **The sky jacuzzi:**
a ring of timber ribs rises when it is locked; everyone can see in from anywhere.

**The characters** (`cast.js`): Europe's seven stand at the table, sit in the rooms and knock at the doors, one body each, walking when their place
moves. Files: `cast_<name>.json`, plus `_swim` for the four who bathe (only one outfit is in the scene at a time). To change a look, make new files
with `house-source/cast_pack.py <folder of .glb files> .` Italy 1454 keeps plain stand-ins.

**The planning shack** has a slatted window with a warm glow behind it: from the terrace it hides who is inside, and from right in front of it
you see in. The bar inside locks the door, a visitor knocks, the cover on the door slides up to show
who it is, and the sign outside is coral when locked, green when open.

Rebuild with Blender's Python module (`pip install bpy numba oidn scikit-image`; paths at the top of each script point to `/tmp`):
`far.py 6144 24` renders the valley, `post.py 1.0` develops it, `near.py bake 2048 192` models everything near
and bakes four light maps, `men.py` makes the old men of the grotto, `dn.py` removes grain, `pack.py` writes the pictures. `calm.py` draws the
flat board from `europe_data.png` and checks its borders; `slab.py 14000` then thins it into `calm_mesh.json`. For Italy: `calm_italy.py ../map-source/italy_plan.npy`, `slab.py 14000 calm_italy`, `dock.py calm_italy` (paste its table into `board.js`). `run.sh` does the light steps. About an hour on four cores.
For the grotto only: `join.py` puts the `villa_*.py` parts together, `near.py bake 2048 160 X` bakes the grounds, `cave.py 2048 72` the cave (10 minutes),
`graft.py old.glb near.glb out.glb grotto.glb` joins them with the house as it was, and `pack_grotto.py <site>` writes the model and its two light
pictures, which only work together.

**The three first sketches are not Quest-ready.** They draw 200-365 objects and 0.6-1.5 million triangles a
frame, use bloom and live reflections, and have never been run on a headset. The real world
needs a light near space and a pre-rendered distance.

## Ancient Mediterranean and later maps

`calm_gentle*` is the classic board with the small lands enlarged a little, so that each has room for a bold three-letter name, a piece and its star
(Sean, 29 Dec 2026: "gentle", not more). `map-source/gentle.py` makes it from `calm.json` and its pictures, which stay as they are, so the true shapes are one file name away.
No land grows to more than about twice its area; the ocean and North Africa pay. The script checks that the same 206 pairs of spaces touch as before and in the rules.
Its json also holds `docks` (use these, not `Core.docks`) and for every space `a: [x, y, size]`, the place and largest letter size for its three-letter name.

`calm_ancmed*` is made by `map-source/plan.py`, `make.py` and `flat.py` from the facts in `map-source/ancmed.py`. Unlike the first two boards, it carries its
own powers, colors, starting pieces, docks and rivers in `calm_ancmed.json`; `Core.own` in `board.js` reads them. A power's `map` color, if it has one, is used for
its land on the table instead of the piece color, to keep names readable. Steps: `docs/adding-a-map.md`.
