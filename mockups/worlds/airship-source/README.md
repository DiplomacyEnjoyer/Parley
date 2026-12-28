# The airship world (2026-12-27)

The owner picked the plain airship in the sky as a world of its own, on the villa's level of detail, with about the same space to
walk in and things to do. It should look light, because weight was at a premium. He likes the layout and said to start building: the
main areas (war room, balcony, lounge, open deck, hull) are built with finished light; **the small rooms (basket, engine car, ballast
bath) are still rough on purpose**, so that he can change them. No seat or lift ever moves the player.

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

1. `VIEW=bake IT=1 LM=2048 SPP=24 python ship.py` works out the light (`bake.py`), about ten minutes on four cores. Big surfaces get two light pictures, rods and small things carry their light on their corners.
2. `python pack.py` writes `airship_model.json`, `airship_inside.jpg`, `airship_outside.jpg`, `airship_table.jpg`.
3. `python land.py` (Italy), `python europe.py` (all of Europe) and `python weather.py` write the land, clouds, smoke and the wall maps. Satellite pictures: NASA GIBS (Landsat WELD, Blue Marble, OSM water mask); the sources are named at the top of each script.
4. `python borders.py` works out where the borders of both boards run on the real Earth (`airship_italy.json`, `airship_europe.json`).
5. `python page.py <folder>` gathers the files for the airship's own page.

`Core.landBelow` in `airship.js` draws the land: bent up like a bowl so the war is at eye level all round, and it really moves (`S.land.at`: lon, lat, head, speed, wind).
`Core.warBelow` decides what burns, from the board: borders where one power's armies face another power, hardest where orders have just collided; cities that were just taken; burnt land stays. `landBelow().fires` paints it.
Walking: `ground()` in `airship.js` gives the floors; `pack.py` adds which 10 cm squares are taken by furniture or railings (`solid`), so both always match the shapes.
Trailer shots: `../../hype/airfilm.js` and `airfilm.sh`.

Loaded in all, 27 Dec: about 212,000 triangles, of which 100,000 the ship, 68,000 the seven characters, 23,000 to 29,000 the board and pieces, 15,000 land and sky. About 100 draw calls in the war room. `ship.py` keeps rods, turned shapes and rounded edges light by itself (top of the file).

Not done yet: never tried on a headset; the land is an 8k picture; the three lockable rooms have no doors that work and are rough on purpose until the owner has given notes; no old men in the live bath.

To do when work on the airship starts again (paused by the owner, 28 Dec): **a live flat map in each small room**. He wants one in every small discussion room of every world.
Begun in `../flatmap.js` (follows the board: colours, pieces, season; no orders) and hung in `airship.js` (`S.maps`). Seen in still pictures only, and not on the airship's page yet.
Known faults: the basket's map faces outwards, so turn it round; the pieces' badges and the names are too small to read from the seats; turns have not been played on it.

## Grander airship: four directions (28 December, concept pictures only)

`grand.py` (shared parts, land, camera) and `grand_ships.py` (the four rough ships) answer the owner's note that the airship is not as expansive or grand as the villa and the Iron Wheel. Run `TAKE=drum|nave|hull|garden VIEW=main,bath,outside SPP=28 SIZE=1280 python grand.py view`; pictures land in `/tmp/bld/out/g_<ship>_<view>.png`, about a minute each.

- `drum`: round hall like an opera house, table on an island over an opening to the war, domed bath with star-shaped holes. Suggested pick.
- `nave`: long glasshouse with a strip of open floor, glass bath pavilion with changing tents.
- `hull`: the hall is the inside of the hull with a glass nose; copper baths that spill into each other.
- `garden`: open-air park between two hulls; pools that run over into the sky.

The owner turned all four down (28 December): it has to keep the logic of a real airship, a traveling space below the hull. The current page still shows the first ship.

## A Leonardo da Vinci airship for the Italian game (28 December, concept pictures only)

`leonardo.py`, same places and about the same sizes as `ship.py`. `LIFT=linen` (suggested: a linen hull full of hot air, whose fire also heats the bath) or `LIFT=screws` (three aerial screws, no hull); `VIEW=outside,table,eye,lounge,bath,cart,deck`. It borrows the shared start and the landscape from `grand.py`. About 134k triangles without the land, not slimmed.

From his drawings: aerial screw (Manuscript B, 83v), jointed wing (Codex Atlanticus, 846v), parachute (Codex Atlanticus, 1058v), covered war cart, and the boughs with gold cord he painted in the Sala delle Asse. The linen hull is our own invention: he never drew a balloon as far as we found.
