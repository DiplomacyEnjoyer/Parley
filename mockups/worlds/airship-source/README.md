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
3. `python land.py` and `python weather.py` write the land, the war on it, clouds, smoke and the wall maps. Satellite pictures: NASA GIBS (Landsat WELD for Italy, Blue Marble for the rest); the sources are named at the top of `land.py`.

`Core.landBelow` in `airship.js` draws the land: bent up like a bowl so the war is at eye level all round, and it really moves (`S.land.at`: lon, lat, head, speed, wind).
Trailer shots: `../../hype/airfilm.js` and `airfilm.sh`.

Not done yet: 146,000 triangles, about 210 draw calls and an 8k land picture, none of it slimmed or tried on a headset; the Diplomacy version flies over the
same burning Italy until a sharp picture of all Europe is made; the fires do not follow the game yet; the three lockable rooms have no doors that work; no old men in the live bath.
