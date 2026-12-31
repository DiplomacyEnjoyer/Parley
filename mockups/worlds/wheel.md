# The Iron Wheel

A world for the browser game: `/villa/?w=wheel`, or `&b=italy` for the Italian game. What the game needs from a world is in `docs/world-contract.md`.

| File | What it is |
|---|---|
| `web/Parley.Web/wwwroot/villa/places/wheel.js` | rooms and their doors, seats, wall maps, places to appear, light on people |
| `wheel_world.js` | the scene: ship, doors, war table, clock, old men, the war below, where one can walk |
| `wheel_war.js` | the great war table with its map, the frame of the large map on the back wall, and what of the first table leaves the model. Used only with `GRAND` in `villa/places/wheel.js` (DECISIONS.md 51) |
| `flipclock.js` | the clocks of falling cards; any world can use them |
| `pieces.js`, `purses.js`, `men.js` | shared with other worlds: pieces, open purses, the deaf old men |
| `wheel_model.json`, `wheel_H/K/P/G/D/R.jpg`, `wheel_table.jpg` | the ship and its light: hall, roof irons, gallery and lookout, garden and bathing ball, dining room, bathhouse with shell and vault; the light on the table |
| `wheel_plan.json` | doors, old men, and where furniture is in the way (one bit for every 10 cm) |
| `wheel_far.jpg`, `wheel_ring.png` | the Earth in peace with the far side of the wheel in front of it, and where that far side is |
| `wheel_war.json` | towns and points along the borders of both boards, from the airship's files |

Only the doors, the pieces, the clock, the old men, the wall maps and the war move. The war is up to 3,600 fires, 420 glows and 260 guns, placed again whenever the board changes
(`S.war`). The wheel does not feel as if it turns: the view stands still.

## Changing it

* **Seats, words on doors, who can be seen, where a map hangs, light on people:** `places/wheel.js` only. No new light needed.
* **Furniture, walls, doors:** `hotel-source/wheelworld.py`, one function for each part. Then, in `hotel-source` (setup in its README; about 25 minutes on four cores):
  1. `LOOK=dusk python wheelbuild.py bake 4096 24 HPGDKRM` works out model and light. With one letter it does only that part, but does not write the model; if the model of a part changes, that part's light must be done again.
  2. `LOOK=dusk LD_LIBRARY_PATH=/usr/local/lib python wheelpack.py ..` writes the files (one part at a time if memory is short: `H` .. `M`, `f` distance, `e` what brass mirrors, `g` model and plan).
* **The Earth:** `PEACE=1 LOOK=dusk W=12000 CROP=1 python earthview.py` (about 10 GB of memory; run nothing beside it), `SPP=16 python wheelbuild.py ring`, then `wheelpack.py .. f`.

Check with `node web/e2e/place.js http://localhost:5080 wheel /tmp/pics`.

## Size

About 109,000 triangles for the ship and 7,000 for the old men; table and pieces come on top, as in the villa. Pictures are cut in two steps, for computers and for headsets
(`largest` in `places/wheel.js`). Never tried on a real headset.
