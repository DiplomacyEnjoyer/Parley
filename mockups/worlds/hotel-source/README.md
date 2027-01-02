# Space station concepts

**The white hotel below was turned down by the owner (2026-12-27).** He wants a villa space station, closest to Elysium, with many of the
villa's features and slightly evil, without gothic chairs. The only sign is THESE MEN ARE DEAF, in capitals, with no other jokes.

`takes.py` holds four quick test pictures for that, one each (`TAKE=orbit|garden|water|loggia`): his villa in darker wood, in orbit; gardens and
white villas inside a great wheel; a low dark house on black water; seven plain stone arches. No design is chosen, and nothing is a finished model.
`orbit` needs the villa's model at `/tmp/v/h.glb` (decoded from `house_model.json`). It uses the Earth and the war from the files below.

**Current brief (2026-12-27): "Elysium, but built in 1901".** A real spaceship, as people around 1901 could have imagined it, where the rulers of the
world live in luxury and calmly plan the war. `periods.py` draws seven rough ideas, each from inside (`TAKE=garden|secession|shell|brick|blinds|observatory|liner`)
and outside (`x_` in front). None is chosen. The rooms with their view are 36k to 124k triangles as modelled, without private rooms or slimming, never run on a headset.

`airships.py` adds three airships the owner asked for the same day: `TAKE=zep` in the sky above the war (`zepit`: the same room above Italy, for Machiavelli),
`steam`, `space`, with `x_` in front for the outside (not `zepit`). `sky.py` makes the land seen from the sky and the smoke; it needs sharper NASA pictures, listed at its top.
Italy's war is invented; its board shows the starting owners. 38k to 67k triangles for a room, without the land, private rooms or slimming.

**The owner picked the Iron Wheel (2026-12-27)** as a world of its own, at the villa's size and level of detail. `wheelworld.py` is a first proposal by Claude:
the whole walkable stretch as one rough model (`TAKE=plan`, `hall`, `gallery`, `garden`, `tub`, `bath`, `dining`, `dinner`, `shell`, `vault`, `prow`, `outside`); `wheelplan.py` puts
names on the plan. It needs `house_men.json` from the villa branch as `/tmp/men2.json`. About 193k triangles unslimmed, plus 31k for the rest of the wheel, which should become a
painted backdrop. **Since 2026-12-28 it is a world for the game: see `../wheel.md`.** The airship in the sky is a separate world with its own thread.

# The orbital hotel (turned down; concept pictures, 2026-12-27)

A new look for the space station, proposed by Claude and not yet approved by the owner: a calm white hotel in orbit,
one long opening onto a real-looking Europe, and deadpan handwritten signs. Rough pictures only, not a playable scene.

- `war3.py` draws the war on the real Europe from who owns what and where the units stand. By day: smoke, burnt
  front lines, ships' wakes. By night: city lights in each power's colour, dark near the front, and fires. No pieces, no names.
  The three sample positions are invented (the middle one matches the board on the table).
- `board3.py` draws the board on the table. `hotel.py` builds and renders the rooms (`SCENE=lounge|night|desk|bath|tub|lift|outside`).
  `wargif.py` makes the moving picture of the war changing.
- Lockable rooms: the bathhouse with the deaf old men, the space jacuzzi (public, like the villa's), the lift that parks between floors.
- Triangles as modelled, before any slimming: lounge 94k, lift 37k, bathhouse 30k, jacuzzi 26k, outside of the ring 23k. The Earth is one
  sphere (32k here, far fewer would do) with one picture for day and one for night. Never run on a headset.

Needs Blender's Python module (`pip install bpy scipy scikit-image pyproj`), the files of `../house-source` copied to `/tmp/bld`, a link
`/tmp/w/site` to `mockups/worlds`, the fonts Jost (`sign.ttf`, `light.ttf`) and Caveat Brush (`hand.ttf`) in `/tmp/bld`, both open-licensed, and in `/tmp/nasa`
these NASA GIBS pictures (`gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi`): `BlueMarble_NextGeneration` (`bm.jpg`, `bmw.jpg`), `VIIRS_Black_Marble` 2016-01-01
(`nl.jpg`, `nlw.jpg`), `MODIS_Terra_CorrectedReflectance_TrueColor` 2023-05-28 (`clouds.jpg`, `clw.jpg`). The first of each pair covers 40W-75E, 20-75N at 4096x1959, the second the whole globe at 4096x2048.

## Drifting off, and a hidden room (1 January 2027, test pictures only)

The owner asked for something like the airship's sidecar on the Iron Wheel: a few people drift off into space for a private talk. `wheeldrift.py` changes the model in memory and leaves `wheelworld.py` alone. `PLAN=shell`: the docked shell with a
glass nose casts off. `PLAN=look`: the lookout itself casts off. In both, people stand round one live map, the craft hangs on a cable and never turns (so nobody gets sick), and a visitor comes along the cable in a glass bell and knocks at the gate.
`PLAN=hide` (with `OPEN=1` for the open door): a room behind the large wall map. The map is meant as theatre gauze: solid from the lit hall, see-through from the dark room, so those inside see who knocks. Its glass faces away from the gallery, so nobody can look in from there.
For it the bottles under the gallery move about 1.5 m and the map about 1.7 m; the gramophone at [1.12, 0, 9.35] would also have to move. The war table is only drawn plainly here. Needs `/tmp/bld/livemap.png` and `cast.json` from `livemap.mjs` and `liner_cast.mjs` on claude/project-thread-s7yyhk, and `sky.py` run before `earthview.py`.
`python wheeldrift_sheet.py` makes the sheets in the project files, space-station/drift-and-hidden-room/. Nothing is built.

## One ship: new outside, rooms, bath, hidden room and devices (2027-01-01, pictures only)

`wheelone.py` changes the model of `wheelworld.py` in memory (it also loads `wheeldrift.py`, `wheel_inventions.py` and `../airship-source/inv_kit.py`); nothing in the game changes. Setup (NASA pictures, Earth, characters) as for `wheeldrift.py`.

    VIEW=face SIZE=500 python wheelone.py      # first: the face shown in the mirror
    VIEW=out2,bath,hid SIZE=1300 SPP=16 python wheelone.py
    VIEW=plan python wheelone.py               # alone, it changes the camera for later views
    VIEW=out1 OLD=1 python wheelone.py         # today's ship
    VIEW=fly DOOR=0 TAG=shut python wheelone.py # hidden door closed
    python wheelone_sheet.py <folder>

Views and cameras are in `wheelone_views.py`. Render `bath` and `bath2` separately: the old men look at the camera. Lines starting with `TRI` in the output are triangle counts before slimming. Sources: project files, `space-station/one-ship/sources.md`.

### Second round: pool hall, secret room, going outside, lighter devices (2027-01-01, evening)

`wheelpool.py` is loaded by `wheelone.py` when `POOL=glass|night|hotel` is set. No bathing ball, no small bath.

    POOL=glass LOOK=day VIEW=pool,pback,pwater,pstair,pshow,sec1,sec2 TAG=_glass SIZE=1300 SPP=16 python wheelone.py
    POOL=night VIEW=pool TAG=_night ... ; POOL=hotel LOOK=day VIEW=pool TAG=_hotel ...
    POOL=glass LOOK=day VIEW=out1,out3,outfloat TAG=_r2 ... ; POOL=glass VIEW=suitsg,organ,scrub,voice,mirror TAG=_s ... ; POOL=glass LOOK=day VIEW=plan ...
    python wheelpool_sheet.py <folder>

`SLIM=0` shows the devices before the automatic reduction (`RATIO`). Windows are openings in the materials (`pierce`), not in the meshes; a build for the game needs real openings. Sources: project files, `space-station/pool-and-going-outside/sources.md`.

## Third round of the Iron Wheel (2 January 2027): wheelnight.py

`POOL=night ROUND=3` loads `wheelnight.py` after `wheelpool.py`: the larger round night pool (no secret room), its lockable round door (`GATE=0` shut, with somebody knocking), a window in the pool's floor (`FLOORW=1`), and the shell as an airlock (`LOCKI`, `LOCKO`: opening angle of the inner and outer door) with a cable and a brass ring outside. Views: pool, pback, pdown, pdoor, pknock, suitsg, lock, deckv, ringv; render `plan` on its own. Sheets: `python wheelnight_sheet.py <folder>` (files `o_<view>_f.png`). Pictures only.

## Fourth round of the Iron Wheel (2 January 2027, later): wheelfour.py

`POOL=night ROUND=4` goes back to the second round's night pool (Sean: "perfect"), adds only the lockable door (`GATE=0` shut and somebody knocking, the default is shut) and closes the wall behind the water. The pool's bottom is 30 cm narrower all round, because the hull curves in there. `OUTMAP=arm|helmet|folder` with view `outmap`: three ways to have the map at the ring. Sheets: `python wheelfour_sheet.py <folder>`. Pictures only.

`wheel_clear.jpg` (the Earth in peace without the far wheel, seen once the lookout has cast off): `PEACE=1 LOOK=dusk W=8192 python3 earthview.py`, then rows 40 to 175 degrees and columns 80 to 280 degrees of `/tmp/bld/pano_dusk_peace.npy`, times 1.5, `sqrt(x / 8)`, 3584 x 2419, JPEG. Not in `wheelpack.py` yet: a new light or view means making it again by hand.

## The night pool as a room to walk into (2 January 2027): wheelpoolbake.py, wheelpooltrim.py

A light model of the approved night pool, with its light calculated once: `env SIZE=640 SPP=220 BAKEPOOL=2048 POOL=night ROUND=4 VIEW=pool python3.13 wheelone.py` (about 10 minutes; `BAKEPOOL=512 SPP=8` for a quick look),
then `python3.13 wheelpooltrim.py`, which takes out faces nobody can see. They write `../wheel_pool.json` and `../wheel_pool.jpg`; `../wheel_pool.js` draws them, with the tiles, stars, water, highlights, door and men made in the page.
Every face must look at its open side before the light is calculated, or it comes out black: the script turns them. The bake needs the `oidn` package.
In the page: `villa/places/wheel.js`, `NIGHT`; `?w=wheel&pool=first` shows the ship without it.

## The dark pool over the whole lower deck, three designs (2 January 2027, evening): wheeldark.py

Pictures only, after the owner turned down the stair behind the war table and the man showering in a frame by candlelight. `python3.13 dark_men.py` first (new poses, /tmp/bld/dark_men.json), then
`SIZE=1400 SPP=28 POOL=night ROUND=5 DARK=rest|columns|club VIEW=first,... TAG=_<design> python3.13 wheelone.py`; render `VIEW=plan` on its own; then `python3 wheeldark_sheet.py <folder>`. The views are at the end of wheeldark.py.
It prints triangles: room, men (about 1,200 each, not slimmed), and the stair. Stairs and rooms can be combined differently. Below, the hall need not be drawn, and the other way round.
