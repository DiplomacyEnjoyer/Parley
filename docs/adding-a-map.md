# Adding a map to the villa

How a new Diplomacy map gets a table board, a flat map, colors and players in the browser villa. Worked out while making
Ancient Mediterranean (2026-12-28), which is the example throughout: `mockups/worlds/map-source/ancmed.py`.
Europe and Italy are older and were made differently; leave them alone.

## Before you start

- **The rules.** The map must already play in the plain web client: a `.pmap` in `maps/` or `maps-local/`
  (`scripts/fetch-reference-maps.sh` brings the known variants). That file says who touches whom, and every step below is checked against it.
- **Tools:** Python with `numpy scipy numba pillow shapely pyproj pyshp rasterio fonttools brotli fast_simplification`.
- **Ground:** a working folder outside the repository (here `/tmp/geo`) with Natural Earth's 1:10m land, lakes, rivers and admin files
  (naturalearthdata.com, public domain) and the relief `dem.npy` from `dem.py`.
- **Whose shapes?** Ours come from Natural Earth. Look at the original map picture only to see which area is which; never trace or commit it.

## The steps

1. **Describe the map**: copy `ancmed.py` to `<id>.py`, with `<id>` the map's id in the rules. It holds only facts:
   the part of the world, real places for every land and sea (each bit of ground goes to the nearest one, measured over land or over water),
   and the exceptions below.
2. **`python3 plan.py <id> /tmp/geo`** divides the world and lists `MISSING` (neighbours that do not touch) and `EXTRA` (strangers that do).
   Look at `/tmp/geo/<id>_plan.png`, move or add places, and repeat until both lists say none. This is most of the work.
3. **`python3 make.py <id> /tmp/geo`** smooths it, finds room for names, pieces and centers, docks for fleets, and writes
   `mockups/worlds/calm_<id>*`. It checks the neighbours again on the finished picture. After a change to names or pieces only: `make.py <id> /tmp/geo names`. `harbour.py` sets where boats lie (one dock for each coast of a province), `names.py` finds several places for each code so that no piece covers it, and `node web/e2e/codes.js` checks that in the browser with real pieces. `piece` in the map's json is how large the pieces are.
4. **Colors** go into `POWERS`. Color is never the only cue, but it must work alone too: compare every pair as seen by red-, green- and
   blue-blind eyes, at full strength and as a tint on paper, and against the sea. Make them differ in light and dark:
   the first try, a bright red Rome and a green Persia of the same lightness, looked like two browns on the table through a red-green filter;
   a dark red solved it. Test on a picture of the lit table too, where everything is darker. With ten players, lean on the signs.
   Every power also gets a **figure** on its ships and armies: `{'flag': ['cross', '#ffffff']}` as its third entry, from `Core.FLAGS` in `board.js`
   (post, half, wedge, disc, bars, band, checks, diamond, saltire, crescent, cross). The same entry can hold `'map'`, the color of its land on the
   table, for a color on which neither dark nor light names read well.
5. **`python3 flat.py calm_<id> <id> 0 0 1 1`** makes the flat map for the folder and the walls (`villa/flat_<id>.json`). It prints which names
   lie partly under a star or piece if every space is full, and which are written as three letters.
   The four numbers cut off empty ocean; keep the result's height near 0.9135 of its width, because the folder has that shape.
6. **One entry in `web/Parley.Web/wwwroot/villa/boards.js`**, with the same names and colors. The front door, the table, the folder, the
   walls and the characters all read it. Any number of powers; leave `cast` out, and the players choose costume, head
   and skin tone themselves; only the color follows the power. `start`, `rounds` and `ends` set the choices for a game of one evening.
   `spare` and `why` say which powers the lobby leaves out first when there are fewer players, and where that comes from.
   With `signs: true`, draw one sign for each power in `people/emblems.js`, with the same `flag` as in the Python file.
7. **The demo:** add the map to the lists in `scripts/build-demo.sh` and `wwwroot/demo/worker.js`. The simulated players need nothing.

## The exceptions a map can need (all in `<id>.py`)

| Setting | For |
|---|---|
| `'_'` in `LAND` and `SEA` | Land nobody plays on (sand colored) and water nobody sails on |
| `WATERS` | Water that belongs to a land space, like the sea round the Balearic Islands |
| `STROKES` | A narrow place that would vanish at this size: the Strait of Messina, the isthmus of Corinth |
| `LINKS` | Two spaces that touch only across a strait: a dotted line on both maps |
| `CORNERS` | Four seas that meet in one point and may all be crossed: a small ring |
| `RIVERS`, `HARBOURS` | A river to draw, and where a fleet lies in a space that has only that river |
| `PIECE`, `MARK` | Size of pieces and center markers on the table |
| `FLAT` | The flat map: `short` names, `size` of pieces and centers, `islands` too small for their own marker, `coasts` for a space with two |
| `PLAN` | The arrows drawn on the plan in the shack |
| `windows` in `FLAT` | A crowded part drawn again, larger, on empty ocean, on the table and on the flat map (`of`: which part, `at`: where and how wide, `set`: its sizes). Names, pieces and centers of those spaces stand only there; the true place shows just the color. After step 5 run `flat.py calm_<id> <id> 0 0 1 1 0 <n>` once for each window, from 0 |
| `PUT` | A space too small for the usual way, placed by hand: name, piece, direction and size of a ship (`empire.py`) |
| `names` in `FLAT` | A name on the flat map put by hand |

**A map of whole states and provinces** (Fall of the American Empire, 161 spaces): `empire_plan.py` takes the place of `plan.py`. It joins real
states and provinces, cuts the few that the game divides, and repairs borders until they match the rules. Then steps 3 to 7 as usual.

## Check it

```
dotnet run --project web/Parley.Web                              then open /villa/?b=<id>
node web/e2e/place.js http://localhost:5080 villa /tmp/shots     stands in the villa with every board in boards.js
node web/e2e/playtest.js <id>                                    whole games through the plain client
node web/e2e/fog.js http://localhost:5080 <id>                   the fog gives nothing away
```

Then look: every space full of pieces, from a seat and from above; the folder at its real size; the demo for a full year; and all of it through a color blindness filter.

## What does not work yet

- **Two coasts on the big table.** The flat map puts a fleet on the right coast (`coasts`); the table has one dock for each space.
- **The three ships.** The war below them is drawn for Europe and Italy only, so other boards are offered in the villa alone (`boards` in `places/index.js`).
- Nothing here has been tried on a real headset.
