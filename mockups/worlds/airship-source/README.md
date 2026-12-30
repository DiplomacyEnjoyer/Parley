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

## Leonardo's inventions (in the game, 2026-12-30)

`inventions.py` builds fourteen of his inventions into the linen ship; `leonardo.py` runs it for the game (`FORM=row`, `INV=1` are the defaults of `VIEW=bake`). `FORM=tail` and `cork` are the two outsides that were not picked.

1. Light: `IT=1 VIEW=bake INV=1 FORM=row LM=2048 SPP=80 python leonardo.py view` (about 25 minutes on 4 processors).
2. `python lean.py leonardo` takes points out of thin rods nobody can miss. It keeps the light, and can be run again with other limits from the full copy it keeps.
3. `python pack.py leonardo`, then `node web/e2e/place.js`, `doors.js`, `walk.js` and `inventions.js`.

Parts that move are built with `mv('m_...')` round their own axis, get one flat light, and are moved by `mockups/worlds/leonardo_inventions.js`. The planets and the picture in the covered cart are drawn by the page itself.
**Cost:** the ship went from 93,867 to 123,171 triangles and from 105 to 152 pieces to draw. Everything in the scene with the Italy map is 188,037 triangles, just under our own limit of 190,000 (`place.js`), so the next addition needs something taken out. Parts far away are not drawn. Never tried on a headset.
**To take one out:** delete its call at the end of `inventions.py`, do steps 1 to 3, and drop its block in `leonardo_inventions.js` (and its `cores` line in `places/leonardo.js`).
**The viola organista for the music player:** `S.music = { at, volume, next, stop, play(on) }`, meshes `music-volume`, `music-next`, `music-stop`, origin on the axis they turn on.
