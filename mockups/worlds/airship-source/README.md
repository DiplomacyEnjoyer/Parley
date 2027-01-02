# The two airships

The 1900s airship and Leonardo da Vinci's linen ship, both playable worlds of the browser game (`docs/world-contract.md`). The owner wants to be able to change them, so:

| To change | Edit | Then |
|---|---|---|
| Walls, rooms, furniture | `ship.py` or `leonardo.py` | compute the light again (below), pack |
| Where one can walk, views, doors, old men | `level`, `views`, `rooms`, `men` in `../airship.js` or `../leonardo.js` | nothing |
| Seats, standing places, flat maps, words at the doors | `web/Parley.Web/wwwroot/villa/places/airship.js` or `leonardo.js` | nothing |

Then `node web/e2e/place.js http://localhost:5080 airship /tmp/pics` (or `leonardo`) checks the world on both maps.

`node web/e2e/doors.js http://localhost:5080 airship` (or `leonardo`) measures every entrance: nothing may cross the way, at least 90 cm clear, and something visible closes it when it is locked.
Run it after moving any wall, rail or door (the owner, 28 Dec 2026: one should simply be able to walk in).

**Room to move** (the owner, 28 Dec 2026: the airship was too cramped to move or get upstairs). Main halls keep about 1.1 m or more clear,
bridges and small doors about 0.9 to 1.1 m, stairs are 1.3 m wide at 30 degrees with a flat place at both ends. When you move furniture, change it in the
model (`ship.py`, `leonardo.py`) and in the place file (`web/Parley.Web/wwwroot/villa/places/`): `cores` are the soft, smaller cores that stop a
player (about 25 cm smaller than the piece on every side), `pools` the water one can wade into, `floor` everything one can stand on, tub steps included.

- `ship.py` builds the whole ship and renders any place in it. `IT=1` puts it above Italy with the Machiavelli board. `plan.py` draws the labelled floor plan.
- Setup: `../hotel-source/README.md`, then `war3.py`, `board3.py` and `sky.py` there. `/tmp/w/site` must point at the villa branch's `mockups/worlds`
  (claude/project-thread-612w2j), whose old men wear small trunks; `/tmp/it` needs that folder's `calm_italy.json`, `italy.json` and `calm_italy_data.png`.

| Place | What it is for |
|---|---|
| War room | Table at normal height, glass nose, one lower step at the windows so nobody blocks the view; telescopes, engine controls, a bell |
| Balcony | Looks down on the table; big hanging map; speaking tube to the engine car |
| Lounge | Two sofas round an open well in the floor with the war below; aluminium piano; bar; rails to lean on |
| Open deck | Deck chairs, plants, signal lamp, ballast levers |
| Silk hall | Walkway inside the hull under the gas bags |
| Roof terrace | On top of the hull; reached by a small lift that teleports behind a curtain |
| **Basket** (lockable) | The public one, like the villa's sky jacuzzi: in view of the table. The last piece of gangway folds up |
| **Engine car** (lockable) | Down an open gangway; the engine covers your voice; porthole in the door, red lamp when locked |
| **Ballast bath** (lockable) | The ship's spare water, heated, with the deaf old men; porthole and handwheel in the door; visitors flash a lamp |

Size: about 370 m2 to walk in, estimated from the drawing's sizes; the villa has 322 m2 by sampling `ground()` in `house.js`, plus its three small rooms.
Triangles as modelled: about 138,000 with the old men and the table, without people, land (about 20,000, far fewer would do) or slimming. Never run on a headset.
There are over 2,000 loose shapes, which a real build has to merge. Glass is left out: only the frames are there, so there is nothing see-through to draw.

The land is one bent picture (`bowl` in `ship.py`): its edge is raised to eye level, so the war shows on every side without looking down.

## The live version

World menu of the page (`../index.html`): "The airship" and "The airship over Italy, 1454". Code: `../airship.js`; pieces: `../pieces.js`.

1. `VIEW=bake IT=1 SPP=96 python ship.py view` or `VIEW=bake SPP=80 python leonardo.py view` works out the light (`bake.py`), about fifteen to twenty-five minutes on four cores. Big surfaces get two light pictures, rods and small things carry their light on their corners. Doors and folding bridges are parts of their own (`moving`).
2. `python pack.py [leonardo]` writes `<ship>_model.json` and `<ship>_inside.jpg`, `_outside.jpg`, `_table.jpg`.
3. `python land.py` (Italy), `python europe.py` (all of Europe) and `python weather.py` write the land, clouds, smoke and the wall maps. Satellite pictures: NASA GIBS (Landsat WELD, Blue Marble, OSM water mask); the sources are named at the top of each script.
4. `python borders.py` works out where the borders of both boards run on the real Earth (`airship_italy.json`, `airship_europe.json`).
5. `python page.py <folder>` gathers the files for the airship's own page.

`Core.landBelow` in `airship.js` draws the land: bent up like a bowl so the war is at eye level all round, and it really moves (`S.land.at`: lon, lat, head, speed, wind).
`Core.warBelow` decides what burns, from the board: borders where one power's armies face another power, hardest where orders have just collided; cities that were just taken; burnt land stays. `landBelow().fires` paints it.
`Core.shipWorld` in `airship.js` is what every ship shares (model, table, locks, walking); `Core.airship` and `../leonardo.js` describe one ship each.
Walking: `level` in each ship's description gives the floors; `pack.py` adds which 10 cm squares are taken by furniture or railings (`solid`), so both always match the shapes.

**The voyage** (`FOGGY` and `VOYAGE` in `Core.shipWorld`). The ship and its passengers never move; the country slides by on a closed round of an hour (an hour and a half over Europe in the fog), so a
long game never leaves the board. The ship keeps its heading, because a turning horizon makes people sick. The place comes from the shared clock, so all aboard are over the same country.
`S.sail(false)` stops it for one player. Until 28 Dec the ship flew straight on instead, about 10 degrees an hour over Europe, and every player somewhere else. `S.land.film = true` switches the voyage off for filming.

**Cloud in the fog of war** (`Core.veilBelow`). `borders.py` writes `airship_cells_<board>.png`, which says which space lies where on Earth, and `weather.py . veil` the cloud itself (`airship_veil.webp`).
The list of hidden spaces (`S.board.hidden`) becomes a small soft picture, only when it changes, and the land's shader lays the cloud on. Fires between two hidden spaces are left out.

*For the Iron Wheel* (not built): the mask, the cloud picture and the list of hidden spaces carry over as they are, but its Earth is a painted sky picture (`uSky`), not a net with longitudes.
So its sky shader must first work out where each line of sight meets the Earth, the reverse of `see()` in `wheel_world.js`, and must leave out what the far side of the wheel covers (`uRing`, as `mask` does for the fires).
Then `Core.veilBelow(K, Z)` gives the `head` and `u` for that shader, `veiled(colour, vec2(lon, lat), drift)` lays the cloud on, `step(dt, S.board.hidden)` keeps it up to date, and fires between two hidden spaces are skipped
as in `Core.warBelow`. The cloud must be dark on the night side, and probably finer (`zoom`), because the Earth is seen from much farther away.

Trailer shots: `../../hype/airfilm.js` and `airfilm.sh`.

Loaded in all, 27 Dec: about 212,000 triangles, of which 100,000 the ship, 68,000 the seven characters, 23,000 to 29,000 the board and pieces, 15,000 land and sky. About 100 draw calls in the war room. `ship.py` keeps rods, turned shapes and rounded edges light by itself (top of the file).

Not done yet: never tried on a headset.

## Grander airship: four directions (28 December, concept pictures only)

`grand.py` (shared parts, land, camera) and `grand_ships.py` (the four rough ships) answer the owner's note that the airship is not as expansive or grand as the villa and the Iron Wheel. Run `TAKE=drum|nave|hull|garden VIEW=main,bath,outside SPP=28 SIZE=1280 python grand.py view`; pictures land in `/tmp/bld/out/g_<ship>_<view>.png`, about a minute each.

- `drum`: round hall like an opera house, table on an island over an opening to the war, domed bath with star-shaped holes. Suggested pick.
- `nave`: long glasshouse with a strip of open floor, glass bath pavilion with changing tents.
- `hull`: the hall is the inside of the hull with a glass nose; copper baths that spill into each other.
- `garden`: open-air park between two hulls; pools that run over into the sky.

The owner turned all four down (28 December): it has to keep the logic of a real airship, a traveling space below the hull. The current page still shows the first ship.

## A Leonardo da Vinci airship for the Italian game (28 December)

`leonardo.py`, same places and about the same sizes as `ship.py`. `LIFT=linen` (suggested: a linen hull full of hot air, whose fire also heats the bath) or `LIFT=screws` (three aerial screws, no hull); `VIEW=outside,table,eye,lounge,bath,cart,deck`. It borrows the shared start and the landscape from `grand.py`. About 134k triangles without the land, not slimmed.

From his drawings: aerial screw (Manuscript B, 83v), jointed wing (Codex Atlanticus, 846v), parachute (Codex Atlanticus, 1058v), covered war cart, and the boughs with gold cord he painted in the Sala delle Asse. The linen hull is our own invention: he never drew a balloon as far as we found.

## Inventions of the 1900s for the airship and the Iron Wheel (30 December, pictures to choose from)

## The liner airship (30 December 2026, concept pictures only)

The owner asked for an airship with the mood of the Iron Wheel's rooms, laid out like an ocean liner under a hull that still looks as if it could fly. Not approved for building; the airship in the game is unchanged.
The first version kept the wheel's greenhouse arches and he turned those down (it is in git at 26934a2). This second version keeps the rooms but builds them like an airship.

`liner.py` takes the wheel's own rooms out of `../hotel-source/wheelworld.py` and sets them in a row. `patch()` lists every change to them; `FR[0]` says where along the ship a room is set down.
The structure is in a few helpers: `girder` (thin lattice), `windows` (glass that leans out, with a sill to lean on), `ceiling` and `crossgirders` (canvas between girders), `board_wall` (canvas with boards to waist height). `hall`, `wing`, `tub` and `bath` replace the wheel's versions.
The hull sits right on the rooms (`HZC`), joined to them by cloth (`eave`). The dining room reaches out to the starboard edge (`WX`), so the long table looks straight down on the war.

`liner_extra.py` holds five optional places, each seen only in its own picture and in `VIEW=outx`: bridge, smoking room, cloud car, aeroplane on its hook, nose room. Where the ideas come from (read 30 December 2026):
smoking room: https://www.airships.net/hindenburg/interiors/ ; cloud car: https://en.wikipedia.org/wiki/Spy_basket ; aeroplane: https://en.wikipedia.org/wiki/Parasite_aircraft ; nose: https://airshipsonline.com/sheds/mast-technical-information/ ; bridge: https://www.airships.net/?p=4391 . They date from 1916 to 1936, so later than the rest of the ship.

    node liner_cast.mjs                     # the seven characters in their poses -> /tmp/bld/cast.json (three 0.170, tryout.js beside it as tryout.mjs)
    python liner_land.py                    # land with a sparse war -> /tmp/bld/liner_it.jpg, liner_eu.jpg
    VIEW=out,hall,plan SPP=16 SIZE=2200 python liner.py view && python liner_names.py plan.jpg

About 608,000 triangles with land, characters and all five optional places, not slimmed: far too many for a headset as it stands. The hull holds about 108,000 m3, roughly 121 tonnes of gross hydrogen lift by our own sum; nobody has worked out whether it would fly. Render larger than needed and shrink the picture, or the thin bars look grainy.

### Third version, and the comparison with the airship in the game (30 December 2026, evening)

The owner found the second version strange (flat deck and telescope in front) and asked for a functional airship. `liner3.py` starts from the ship. After seeing the comparison he asked for no gold nose and no green stripe (too modern for 1901), the form of the airship in the game, and everything that hangs off that ship taken into one natural sequence under the hull.
So the hull uses the profile (`hp`) of `ship.py`; one closed cabin (`hw(y)` is half its breadth) is cut into the belly and runs on into a keel (`kd` depth, `kw` half-breadth) with engine rooms, an engineers' cabin and the sidecar's berth. `STOW=1` draws the sidecar stowed. Precedent: LZ 1 of 1900, cotton skin, propellers on the hull, keel after its first flight (https://en.wikipedia.org/wiki/Zeppelin_LZ_1, read 30 December 2026). The rooms in the keel exist only from outside. About 263,000 triangles with land and characters, still concept pictures only.

    VIEW=side,three,low,front,close,hall,over,bridge SPP=14 SIZE=1900 python liner3.py view    # -> /tmp/bld/out/v3_<view>.png
    VIEW=oside SIZE=1900 python liner3.py view && python compare_sheet.py v3                   # the ship and cabin with names (oside must run alone)
    PRE=v3s STOW=1 VIEW=dock python liner3.py view && VIEW=dock python liner3.py view && python compare_sheet.py dock

`compare.py` sets the game's real ship (from `ship.py`) beside the second version, same camera and light, the game's ship enlarged to the same length; its first lines say how to run it. `compare_sheet.py side|pairs` makes the labeled sheets.

### The main hall made grand (31 December 2026)

The owner found the plain white ceiling with rafters boring and the hall not grand or luxurious enough next to the Iron Wheel; he likes daylight and really likes the sidecar. `liner_ceilings.py` paints the ceilings (star chart from rounded real star positions, stained glass, ginkgo silk, clouds) into /tmp/bld; `liner_mood.py` runs as a HOOK of `liner3.py` and refits the hall: `ROOM=stars|glass|nouveau|saloon|plain`, `MOOD=day|dusk|night`. `VIEW=ride` is the seat in the lowered sidecar over a sea of cloud (true volume, slow). Pictures only; weight of the fittings not worked out.

    python liner_ceilings.py
    ROOM=stars MOOD=day PRE=stars_day HOOK="exec(open('liner_mood.py').read())" VIEW=hall SPP=24 SIZE=1700 python liner3.py view    # -> /tmp/bld/out/stars_day_hall.png

### The liner saloon with its live map, and the larger sidecar (31 December 2026, evening)

The owner picked the liner saloon in daylight, with the table plus a large upright live map and a prominent clock, and asked for a sidecar for at least four with a lock, a map all can see, and a choice between riding down and being there at once; he doubts that seats suit people who are really standing. `livemap.mjs` draws the game's own flat map (sample turn) for all maps in the pictures. `MAP=1` hangs two of them in the saloon, one for each side of the table. `liner_sidecar.py` holds the larger car (9.1 m long, 3.3 m broad) in three versions (`CAR=table|seats|ends`), its berth and the stages of the ride; it runs at the end of `liner_mood.py`. The berth's ceiling reaches about 1.4 m into the hull above the keel, so the gas cells there would have to be shorter. Pictures only, never tried in a headset.

    node livemap.mjs                                                          # -> /tmp/bld/livemap.png
    MAP=1 ROOM=saloon MOOD=day PRE=saloon_day HOOK="exec(open('liner_mood.py').read())" VIEW=hall,aft SPP=24 SIZE=1700 python liner3.py view
    CAR=table ROOM=saloon MOOD=day PRE=car_table HOOK="exec(open('liner_mood.py').read())" VIEW=cin,cabove,cout,berth,door,d1,d2,d3,d4 python liner3.py view
    python liner_sidecar_sheet.py                                             # sheets -> project files, airship/liner-saloon-and-sidecar/

### Grand but light, and visitors for the sidecar (31 December 2026, night)

The owner wants the ship grand but materially believable for something that has to be light (no steel vault door), its own thing rather than a copy of the Iron Wheel, the map on the back side so it never blocks the view, and the falling number cards as clock in the ship's colors. `LIGHT=1` runs `liner_light.py` after `liner_mood.py`: aluminium lattice columns and table legs, veneer with mother-of-pearl lines, wicker, silk; the after gallery, iron stair, message pipes, vault and brass tubs are hidden behind a new back wall that carries the map. `VIEW=over` is the dining room, `VIEW=loft` a private room between two gas cells (goldbeater's skin, a canvas door that laces shut, a round window the people inside open to see who knocks). Each needs its own run. `VISIT=1` (a second little car) or `VISIT=lift` (a cage on guide wires) shows how a visitor reaches the lowered sidecar.
Sources read on 31 December 2026: mahogany panels with mother-of-pearl inlay in LZ 7 of 1910, https://www.airships.net/delag-passenger-zeppelins ; wicker chair from a DELAG cabin, https://www.zeppelin-museum.de/en/discover/lz-10-schwaben-the-first-successful-delag-airship ; aluminium furniture, fabric-covered light walls and silk wallpaper in the Hindenburg (1936), https://www.airships.net/hindenburg/interiors/ ; gas cells of goldbeater's skin, https://en.wikipedia.org/wiki/Zeppelin . No source was found for a sailmaker's workshop aboard: that is our idea.

    LIGHT=1 ROOM=saloon MOOD=day PRE=light HOOK="exec(open('liner_mood.py').read())" VIEW=hall,aft SPP=24 SIZE=1700 python liner3.py view
    VISIT=lift CAR=table ROOM=saloon MOOD=day PRE=vislift HOOK="exec(open('liner_mood.py').read())" VIEW=cvis,peek,side2 python liner3.py view
    python liner_light_sheet.py

## The whole new airship, next to the old one

Asked for on 2026-12-31: pictures of today's airship beside the new one, with every room, passage, lock and hidden place, on a plan and in pictures, and a few floors to choose from. Pictures only, still no build.

- `liner_rooms.py`: rough interiors of the places that had only an outside or a name so far (stair hall with the painting that is a door, writing cabin, pantry, lobby, passage in the keel, engine room, engineers' cabin). `VIEW=stair,secret,write,pantry,lobby,pass,engine,cabin`.
- `liner_light.py`: `VIEW=hall,gal,bridge,f0,f1,f2,f3,f4` for the gallery, the bridge and the floors in one view (f0 = the Iron Wheel's checkers); `VIEW=over,bath` for the bathhouse with its tub of canvas in ash hoops.
- `liner_floors.py`: paints the four floors (`/tmp/bld/floor_1..4.png`), run it first.
- `liner_rooms_plan.py out.jpg`: the floor plan. `liner_whole_sheet.py`: the sheets, into the project folder `airship/liner-whole-ship/`.

The bathhouse still has the outer skin of the keel running through it in the model; the picture hides it, a build has to cut it out.
The sailmaker's loft is only a suggestion for a hidden room.

## Openness first: three shapes and floors from real ships (2027-01-01)

`open_floors.py` paints the five floors, `open_ship.py` renders `SHAPE=A|B|C FLOOR=bw|beige|dots|blue|green VIEW=whole,near,inside,back,gallery,dine,well`, `open_sheet.py` makes the sheets in the project folder `airship/open-airship/`.
A: cage under the nose, gallery = walk round the outside. B: cage on ropes under a netted balloon, gallery = deck on the roof of the dining room. C: two cages joined by an open bridge, after the two cars of LZ 1 (1900).
Map room cage: half width 7.2 m, about 18 m long, 7.2 m high, thin aluminium bars about 1.1 m apart. Dining room: half width 5.6 to 6.4 m.
Floors (pages opened 2027-01-01): Mauretania 1907 black and white rubber (cabinliners.com/mauretania-first.html); Titanic 1912 beige checkers and blue and white (Wikipedia, First-class facilities of the Titanic), cream with black medallions (Wikipedia, Grand Staircase of the Titanic, sentence without a footnote); Olympic 1911 green and cream (luxurylinerrow.com/product/olympic-floor-tiles/). None is older than 1907. Tile sizes and marbling are ours, and so is the pattern of the blue floor.
Pictures only, nothing in the game. Lift not worked out, never in a headset.

## Today's cabin under older balloons, and a layout where everything is close (2027-01-01)

Sean turned the three open shapes down. `old_hull.py` keeps the ship of the game (ship.py, cabin untouched) and swaps only the balloon: `HULL=zep|santos|france VIEW=wide,near`. `old_hull_sheet.py` sets them next to the real ones (sheet in `airship/old-hulls/`). Pictures of the real ships come from Wikimedia Commons: LZ 1 Flug 1900.jpg, Santos-Dumont dirigeable 1901.jpg, and the painted postcard "La France. Dirigeable de (Charles) Renard et (Arthur Constantin) Krebs" (DPLA, public domain); save them as /tmp/ph/lz1a.jpg, sd2.jpg, fr2.jpg.
`near_plans.py` draws three floor plans with the walk from the war table in seconds at the villa's 2 m/s (`cam.pace`). Plans only: no 3D model of them yet, and whether the rooms fit under the belly is not checked in detail.

## Plan 1, "balcony in the middle" (picked by Sean 2027-01-01)

`plan_one.py` is the 3D model of plan 1 from `near_plans.py`, built on today's airship under an older balloon (`HULL=zep|santos|france`): glass globe, a stair on either side, balcony with an opera box, saloon, bar, small bath, pigeon post, sidecar, walkway in the hull, lift, loft behind a painting, roof terrace, kite basket. `FLEX=opera|booth|bow` changes the place where one talks in full view of the war table. `new_rooms.py` and `new_terrace.py` are copies from branch `claude/project-thread-ud9jfh` (that thread owns them).

    VIEW=under,saloon,walk SPP=16 SIZE=1600 PRE=fin python3 plan_one.py view
    VIEW=cut,cutb SPP=10 SIZE=3200 PRE=big python3 plan_one.py view     # the ship sawn open, for the cutaway
    python3 plan_one_sheets.py plan|cut|flex|way                          # the sheets, to /mnt/project-files/airship/plan-one/

The lift to the roof replaces the stair that the first plan drew by mistake: the climb is 17 m. Concept only: about 133,000 triangles, no game code, weight never worked out, never in a headset.


## Smaller balloons (2027-01-01, second try)

Sean found the 150 m hull far too big for the part where people are. `balloons.py` puts six smaller ones (68 to 94 m, 13 to 14 m thick) over plan 1: `BAL=santos|zep|deutsch|paris|umbrella|planked|old VIEW=three,aft,near SPP=16 SIZE=1600 python3 balloons.py view`, and `VIEW=side` alone; `balloons_sheet.py` makes the sheets (project files `airship/balloons/`). First run `open_floors.py`, it draws the floor.
The saloon with two levels and the closed deck with bedrooms and kitchen are stand-ins for the outside (`TALL`); the redesign thread draws the real ones. The walkway and the loft are left out. Ville de Paris (62 m, tail of gas-filled tubes) after en.wikipedia.org/wiki/La_Ville_de_Paris_(airship); the tail of the first passenger Zeppelins is drawn from memory, no photo could be opened. None of the six is big enough to lift such a ship.
## Plan 1 as an ocean liner (2027-01-01)
`plan_lux.py` refits `plan_one.py`: saloon two storeys high (balconies at 3.95 m, vault 7.1 m) with the live map as a tapestry, dining along the port glass, piano, armchairs, telescope and wireless desk to starboard, a landing with closed doors to kitchen and cabins, no bare rafters, no opening in the floor. About 189,000 triangles before slimming.
Order: `liner_ceilings.py`, `plan_lux_art.py` (portraits, tapestry), `plan_lux_floors.py` (FLOOR=1 compass star, 2 wooden checkers, 3 green and cream, 4 walnut and brass), `VIEW=saloon,dine,flr,star,gal,table,land SPP=16 SIZE=1600 python3 plan_lux.py view`, `plan_lux_sheets.py plan|floors|sidebyside`. `inventions1900.py` and `inv_kit.py` are copies from branch `claude/project-thread-lp6n13`. The bath stays empty here: see `new_baths.py` on branch `claude/project-thread-ud9jfh`.
Precedents, pages read 2027-01-01: LZ 7 Deutschland, 1910, mahogany panels with mother-of-pearl inlay (airships.net/delag-passenger-zeppelins); Hindenburg, 1936, aluminium furniture, silk wallpaper, fabric over foam (airships.net/hindenburg/interiors/).
## Leonardo's inventions (in the game, 2026-12-30)

Nothing here is in the game. Sources, dates and what was dropped: project files `ship-inventions/sources.md`.

- `inv_kit.py`: shared shapes and materials.
- `inventions1900.py`: the ten for the airship. Only runs with `INV=1`: `INV=1 VIEW=cat,barber SPP=24 SIZE=1000 python ship.py view`. The names of the views are in `INVCAMS`; `plan0,plan1,plan2` are the three decks from above.
- `../hotel-source/wheel_inventions.py`: the eleven for the Iron Wheel: `SHOTS=organ,dog SPP=24 SIZE=1000 python wheel_inventions.py`; `SHOTS=plan` is the view from above.
- `inv_boards.py`: puts the pictures on boards with captions, and the numbers on the plans: `OUT=folder python inv_boards.py`.
- Furniture that stands where an invention goes is hidden, not deleted. The room left for walking has not been measured.

1. Light: `IT=1 VIEW=bake INV=1 FORM=row LM=2048 SPP=80 python leonardo.py view` (about 25 minutes on 4 processors).
2. `python lean.py leonardo` takes points out of thin rods nobody can miss. It keeps the light, and can be run again with other limits from the full copy it keeps.
3. `python pack.py leonardo`, then `node web/e2e/place.js`, `doors.js`, `walk.js` and `inventions.js`.

Parts that move are built with `mv('m_...')` round their own axis, get one flat light, and are moved by `mockups/worlds/leonardo_inventions.js`. The planets and the picture in the covered cart are drawn by the page itself.
**Cost:** the ship went from 93,867 to 123,171 triangles and from 105 to 152 pieces to draw. Everything in the scene with the Italy map is 188,037 triangles, just under our own limit of 190,000 (`place.js`), so the next addition needs something taken out. Parts far away are not drawn. Never tried on a headset.
**To take one out:** delete its call at the end of `inventions.py`, do steps 1 to 3, and drop its block in `leonardo_inventions.js` (and its `cores` line in `places/leonardo.js`).
**The viola organista for the music player:** `S.music = { at, volume, next, stop, play(on) }`, meshes `music-volume`, `music-next`, `music-stop`, origin on the axis they turn on.
## Smaller balloons (2027-01-01, second try)

Sean found the 150 m hull far too big for the part where people are. `balloons.py` puts six smaller ones (68 to 94 m, 13 to 14 m thick) over plan 1: `BAL=santos|zep|deutsch|paris|umbrella|planked|old VIEW=three,aft,near SPP=16 SIZE=1600 python3 balloons.py view`, and `VIEW=side` alone; `balloons_sheet.py` makes the sheets (project files `airship/balloons/`). First run `open_floors.py`, it draws the floor.
The saloon with two levels and the closed deck with bedrooms and kitchen are stand-ins for the outside (`TALL`); the redesign thread draws the real ones. The walkway and the loft are left out. Ville de Paris (62 m, tail of gas-filled tubes) after en.wikipedia.org/wiki/La_Ville_de_Paris_(airship); the tail of the first passenger Zeppelins is drawn from memory, no photo could be opened. None of the six is big enough to lift such a ship.
## Single rooms for the new airship: bar, bathhouse, new ideas

Asked for on 2027-01-01. Pictures only, no build. Every room is a stretch of the normal cabin line with today's curved glazed wall (`side()` in `new_rooms.py`), its door in the inner long wall, so it can sit one door off the saloon on either side. Hanging cages were turned down.

- `new_rooms_run.py`: takes `liner3.py`'s hull, land and light, leaves its rooms out and runs `new_rooms.py`. Views: `bar,barback,knock` (6.6 x 4.6 m), `sbath,sbathback` (small bath, 5.4 x 4.6 m), `bath,bathback,gags,bathout` (large bath in the rounded stern, 9.8 x 5.7 m), `pigeon,pigeonback`, `harp,harpout` (roof terrace), `kite,kiteout`. A view `net` is left over from a dropped idea.
- `rooms-cast/rooms_cast.mjs`: the extra poses and the bartender, to `/tmp/bld/cast2.json`. It needs three 0.170. `tryout.mjs` and `mix.mjs` beside it are copies of the characters' own files; `tryout.mjs` has two extra poses, `polish` and `ride`.
- `new_rooms_sheet.py`: the sheets, into the project folder `airship/new-rooms/`.
- `inv_kit.py`, `inventions1900.py` come from branch `claude/project-thread-lp6n13` (pigeons, loft).

Sources opened on 2027-01-01: Cody's man-lifting kites, 1901, https://en.wikipedia.org/wiki/Sam_Cody ; Vigor's Horse-Action Saddle, 1890s, https://thequackdoctor.com/index.php/vigors-horse-action-saddle ; wind harp, https://en.wikipedia.org/wiki/Aeolian_harp ; cabinet baths, https://www.victorianturkishbath.org/3TOPICS/AtoZArts/CabinetSF.htm ; needle bath (the page's pictures are of 1908 and 1921), https://clickamericana.com/topics/home-garden/what-is-a-needle-bath ; pigeons on Andree's balloon, 1897, https://explorersweb.com/pigeon-hoax-andrees-arctic-balloon-expedition/

Not measured: triangles, weight, walking room. Never in a headset.

    VIEW=bar SPP=16 SIZE=1400 python new_rooms_run.py view      # -> /tmp/bld/out/nr_bar.png
    python new_rooms_sheet.py

The roof terrace was redrawn the same day (Sean: it should look more natural on the balloon): `new_terrace.py`, views `top,topout,dock,aloft`. An oval of 5.5 x 9 m is cut out of the crown of the cotton hull, the cloth is laced to its rim, the deck lies where the cloth meets the long sides; harp on the forward rim, lift of 1.3 x 1.5 m under a canvas hood aft, kite basket moored on the starboard side with its winch. The older views `harp,harpout,kite,kiteout` stay for comparison. The layout is plan 1 of `near_plans.py` (branch `claude/project-thread-s7yyhk`), where small bath, bar and pigeon post have their places.

### Three luxurious baths (2027-01-01, later)

Sean found the bath too open and the joke a repeat of the villa's. `new_baths.py` draws three closed rooms of 6.6 x 4.6 m with real panes: `sau,sauback` (cedar sauna, tiers, medals, stove heated by the engine's exhaust), `tur,turback` (liner's Turkish bath, pool, jockey's scale, bench on rails, sign THESE MEN ARE BALLAST), `gym,gymback` (white and gold, three spring horses drive the propeller, sign THESE MEN ARE THE ENGINE). No verdict yet.

Sources opened 2027-01-01: blue-green tiles, carved teak, bronze lamps and crimson ceiling with gilded beams in the Titanic's cooling room, electric horse and camels in the gymnasium (1912), https://en.wikipedia.org/wiki/First-class_facilities_of_the_Titanic ; Zander's machines, steam engines from 1868, https://flashbak.com/dr-gustaf-zander-victorian-exercise-machines-456732/ ; the first Zeppelin of 1900 was pitched by moving a weight between its nacelles, https://en.wikipedia.org/wiki/Zeppelin . The men as ballast or engine, and the stove, are our ideas.

Verdict the same evening: one plain cedar room with the pool, no generals, no medals, only the DEAF sign. That is `locker()` in `new_baths.py`, views `loc,locback` and `shk0,shk1,shk2` (a man shaking his head). Measured as drawn: about 28,000 triangles for the room, 1,522 per old man; about 18,000 of the room are tubes (shower, rails, frames) and can be thinned. The steam is a picture effect only.


### The picked balloon with the real rooms (2027-01-01)
Sean picked Ville de Paris. `LUX=1 VIEW=three,aft,near SPP=16 SIZE=1600 python3 balloons.py view` puts the rooms of `plan_lux.py` under it (run the scripts named in "Plan 1 as an ocean liner" first); `STRIPE=1` adds the brown side band. `balloon_light.py` makes `balloon_light.blend`, the outside for the headset, and prints its triangles and whether anything reaches into the rooms.

## Light rooms for the headset

`light_rooms.py` rebuilds five rooms from their drawings with few triangles and no pictures: `bath` 8,225, `bar` 8,909 (2,600 of them the bartender), `terrace` 6,722, `pigeon` 1,245 (since 2 Jan: three birds behind bars, groups `birds` and `flying` gone), `kite` 2,170 (men of the page not counted). Results: `light_rooms/<room>.blend` (shapes in named groups) and `.json` (where map, clock, sign, lamps, men, hinges and pool go).

- Change and rebuild: `BUILD=bath VIEW=none python3 light_rooms_run.py view` (about 20 seconds). `BATH` and `TERRACE` at the top of `light_rooms.py` hold what is likely to change; the shapes come from `locker()` in `new_baths.py`, `bar()` in `new_rooms.py` and `new_terrace.py`. It prints the triangles per group and `BACKS`, sheets that show their undrawn side to somebody standing in the room.
- Look at it: `VIEW=loc,locback,bar,barback,pigeon,top,dock SPP=16 SIZE=1200 python3 light_rooms_run.py view`.
- Put it into a ship: `light_rooms_load.py`, `light_room(name, M, skip=('horse',))`.

## Second round for the built ship (2027-01-01, evening)

- `oil.py` paints the picture in front of the loft (`/tmp/bld/oil.png`) from the project's own balloon picture. Run it before `pack.py liner`.
- `cull.py` takes out what nobody can see from any place one can stand, the lowered sidecar included. `CULLONLY=1` stops before the light and only counts.
- The sidecar ('car' in `MOVE`) is a part of its own, without pole or roof: the page draws its cable and the visitors' cage (`liner_winch.js`) and moves both.
- `VX=4.1` makes the saloon wider, `WALL`, `OPEN` are trials from the comparison sheets. `wallpapers.py` paints the four wallpapers.
## The bath, larger (1 Jan 2027, 20:37 UTC)

The cedar room (`locker()`) was "tight" and "cluttered". `new_baths2.py` draws three looks on one plan, 6.8 m long, 4.1 m deep at the ends and 5.3 m in the middle of a glass bay: `sal` (white, gold, mahogany, like the saloon), `pal` (green tiles, mahogany arches), `noc` (black marble, one round window). The pool is 1.14 m of water with steps of 23 cm; its bottom hangs 1.28 m below the floor. Views `sal,salback,pal,palback,noc,nocback` of `new_rooms_run.py`; sheets: `new_baths2_sheet.py`.

## Four creepier rooms for the old men (2 Jan 2027)

The three larger baths were rejected (07:15 UTC): small, "economized", none of the mood of the villa's grotto or the Iron Wheel's night pool. `new_baths3.py` draws four rooms in low light, views `sho,sho2` (round shower room, 7.5 m), `cab,cab2` (two rows of steam boxes, 5.1 x 9.2 m, my pick), `tri,tri2` (tiers over a glowing grate, 8.6 x 5.2 x 5.4 m), `war,war2` (ballast pool with a glass floor, 9.2 x 7.4 m). Sheet: `new_baths3_sheet.py`. Pictures only: the steam is a volume, far too dear for a headset.
Today's place on the ship is 6.8 m long, 4.4 to 5.7 m deep, 3.7 m high: a shower room of 5.5 m or about ten steam boxes fit, the other two need a larger ship.
For a Quest: water as a few sheets with a scrolling streak texture, steam as five to eight large faint cards that fade out near the eye, plus a baked haze in the wall light; no particles, no volume.
Sources read on 2 Jan 2027: VRChat, avoid transparency, about 250,000 triangles a world, https://creators.vrchat.com/platforms/android/quest-content-optimization ; Meta on particles and overdraw, https://developers.meta.com/horizon/documentation/web/webxr-perf-bp/ ; fog planes that fade near the player, https://blog.unity.com/games/shadowgun-optimizing-for-mobile-sample-level ; bath cabinet with a hole for the head, patent of 5 Aug 1902, https://patents.google.com/patent/US706476 ; head outside the cabinet from about 1860, https://www.victorianturkishbath.org/3TOPICS/AtoZArts/CabinetSF.htm ; water-cooled engines of the 1900 Zeppelin, https://en.wikipedia.org/wiki/Zeppelin_LZ_1 . That waste heat or cooling water feeds the rooms is our idea.

## The court and the shower room, to walk into (2 Jan 2027)

Picked to try out by Sean at 07:54 UTC; steam boxes and the pool over the war are out. Both are closed rooms with their own light, set down at the middle of a door opening of 1.1 x 2.1 m, so they can be swapped without a new light calculation for the ship.
- `python3 night_men.py` (the men, thinned piece by piece) and `python3 night_rooms.py court|shower 192` (shape and light, under a minute each) write `../night_*.json|jpg|png`. `../night_rooms.js` draws a room, `web/Parley.Web/wwwroot/villa/places/night.js` has floor, spots, obstacles, map, clock, sign and lamp; its numbers repeat those of `night_rooms.py`, and `node web/e2e/night.mjs` checks that they agree and that one can walk from the door to every spot.
- Both stay (Sean, 08:18 UTC). The court is the ship's ENGINE ROOM: under the grate a crankshaft with four cranks turns .55 times a second in front of the fire, two exhaust pipes go up beside the door, three gauges hang over it. 8.1 x 5.8 m, 3.5 m above and 1.08 m below the saloon's floor (four steps down), 15 men; under the grate it reaches down to -1.56.
- Shower room, oval, 3.46 m high, 8 men: `shower` is 8.0 x 5.8 m, `upper` is 7.6 x 4.2 m for the old loft upstairs (`night_rooms.py upper 192`, kind `upper` in `night.js`).
- Places on the larger ship, in the page's coordinates: `night('court', { at: [-1.45, 0, 25.63], ry: Math.PI / 2, zone: 'bath' })`, `night('upper', { at: [.6, 3.95, 25.6], ry: Math.PI, zone: 'shower' })`. `node two_floors.js out.jpg` draws the plan of both floors and counts the steps.
- Sound, `web/.../villa/night_sound.js`: the engine is four soft low beats to a turn, made by our own code, nothing recorded; the showers use `sounds/water.mp3`, muffled. Heard only inside, and a trace of it near the open door. Measured, never listened to.
- Triangles with men, door, water and steam: court 11,386, either shower room 9,040. Drawings in view 12 to 18, and 6 to 11, with map, clock and sign stand-ins.
- See-through layers, counted per pixel in four views each: court 0.5 to 0.9 on average inside (1.7 looking down into the grate), 3 at most; shower room 0.9 to 1.9 on average, 6 at most inside, 7 through the locked door's surroundings. The haze itself is worked out in the surface shaders (distance and the lamp's halo) and costs no layer.
- Steam cards lose their size when one comes near, so they cost nothing then. Water: one sheet per man with two sliding pictures of threads, one drawing for all.
- Looked at in Chromium on a software renderer only; never on a headset, and not yet inside the ship.

