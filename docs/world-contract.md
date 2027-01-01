# What a world needs to be played in

The browser game (`web/Parley.Web/wwwroot/villa/`) runs in any world that brings one file:
`wwwroot/villa/places/<id>.js`. `places/villa.js` is the working example. Everything about people, voices,
locks, orders, clocks, hands and sitting is shared and lives outside the world; a world never touches it.
Scene code, models and pictures stay in `mockups/worlds/` and are served at `/world/`.

```js
export default {
  id: 'airship', name: 'the airship', boards: ['europe', 'italy'],   // ids from villa/boards.js; leave `boards` out for a world that takes every board
  scripts: ['/world/airship.js'],                 // classic scripts that add to Core, loaded in this order
  load: (Core, THREE, addons, game, step) => ..., // promise: your model and pictures; `build` finds them in A.near, beside the board's own. step() after each file moves
                                                  // the bar. `once: true` if the files are the same for both boards
  build: (Core, K, kit, A, font, game) => S,      // the scene, see below
  arrive: [[x, z], ...], face: [x, y, z],         // 12 places to appear, 0.9 m apart, and what one looks at
  rooms: { bath: { ... } }, seats: [ ... ], walls: { bath: { ... } },
  light: [[r,g,b], [r,g,b], [x,y,z]],             // on people: from all sides, the main light, where it comes from
  table: 2.15,                                    // nobody walks closer than this to the middle of the war table
  test: 'bath',                                   // the heaviest room, for the one-minute speed test
  floor: p => ...,                                // where one can walk, see below
  trips: [{ go: 'The lift, up', to: [x, y, z] }], // optional: ways that are not walked, for the checks. Whatever can be walked is walked, also spiral stairs.
  lift: { at: [x, z], half: [x, z], tall, levels: [y, y], curtain: { mat, from, by } }, // optional: a cage that stands in the model at both levels; villa/lift.js rides it. floor() must let one into it.
  drift: { room, winch: true },                   // optional: a lockable room that is let down below the ship when it is locked, and a cage that takes visitors after it (villa/winch.js; the liner's sidecar). The world sets S.adrift = { look, bell, off, car: [x, z, r], cage: [x, z, r], pose }, see liner_winch.js
  span: 29,                                       // optional: how far from the door the demo's simulated players walk (16 m)
  piano: { at: [x, y, z], yaw },                   // optional: a piano that can be played (villa/piano.js); its keyboard has the measures of piano() in airship-source/ship.py; `sound: 'strings'` for bowed strings (villa/sounds)
  music: { at: [x, y, z], yaw, hush, reach },      // optional: a gramophone (villa/gramophone.js, drawn in code) that plays records for everyone near it (villa/music.js). `at` is its foot, `hush(x, z)` (0..1) quiets areas such as outside the hall, `reach` in metres (22). A world with its own instrument sets `S.music` instead, see below
  largest: { inside: 1536 },                      // optional: widest size of the pictures in `A.near` in the lighter Quest look
  lighten: (K, S) => {},                          // optional: what else a Quest can do without
};
```

Metres, y up, the war table's middle at x = 0, z = 0 and the main floor at y = 0.

**The scene `S`** (what `Core.house()` returns, less the mockup's cameras):

| | |
|---|---|
| `S.board` | `Core.board(...)`, the shared table. Same size and height as the villa's (about 0.86 m high), clear floor of at least 1.2 m all round |
| `S.floor` (mockup pages only) | one mesh (`material.visible = false` is fine) of everything one can travel to by pointing, all floors and stairs |
| `S.ground(p)` | the floor with furniture and closed rooms cut out: only the simulated players of the demo and the mockup pages go by it. The floor's height under a point, or null where one cannot stand. `p.y` is the **eyes'** height, so with one floor above another pick the one under `p.y`. Stairs and ramps: a height that changes smoothly |
| `S.rooms[key]` | `{ people: [], vis: [], locked, guest, k: 0, use: '' }`. The game sets `locked` and `guest` (somebody knocks); the world moves the door, bar or shutter to match, inside its own tick |
| `S.label, S.time, S.paused` | set by the game, for the clock at the table |
| `S.purses` | Italy only: the coin trays, as in `house.js` |
| `S.crowd` | set by the game: `{ me(), time(), people() }`. Old men and other extras follow only this, so that all players see the same without anything being sent |
| `S.adrift` | optional, set by a world with a room that goes away from the ship: the groups that move and how they are drawn. Nobody really moves: the picture is shifted for whoever rides |
| `S.sail(on)`, `S.sailing` | optional, set by a world whose view drifts by (the airships): stops or resumes it for this player alone. With it the folder shows the button to stop the drift. Move the view, never the player or the room, and take the place from `S.crowd.time()` |
| `S.stage, S.year, S.turn, S.turnTime` | set by the game: its stage (`STAGES` in `table.js`), the year, a number that grows with every phase, and how many seconds this phase lasts in all |
| `S.music` | optional: the object the music comes from: `{ at, volume: { mesh, axis, from, to }, next: { mesh, axis, rest, pulled }, stop: { same }, play(on) }`; angles in radians about the mesh's own axis (`mockups/worlds/leonardo_inventions.js`) |
| `S.tris` | triangles |

**A room** (two or three of them, each lockable; keys of 3 to 12 small letters):

```js
bath: {
  name: 'the bathhouse',
  door: [x, y, z],                                // the middle of its threshold, on the floor, about 0.3 m before the door leaf
  inside: p => ...,                               // everything beyond that threshold (p.y counts). There your voice changes rooms, and there a locked door stops you
  shut: 'The door is bolted. ...',                // when it is locked: say what can be seen from outside
  out: [x, z], outY: 0, exit: [x, y, z],          // where one waits outside; where the sign to leave hangs, inside
  via: [x, y, z], look: [x, y, z], back: [x, y, z], // on the way through; what one looks at inside; and after leaving
  y: 0, ground: p => ..., spots: [[x, z], ...],   // its floor, and at least 8 standing places 0.7 m apart
                                                  // (the first is where one lands)
  seen: head => true,                             // from where outside are the people in it drawn? (through a window, or false)
  light: [[..], [..], [..]],                      // as above, for people in here
  swim: true, bell: true                          // optional: bathing trunks; a bell instead of a knock
}
```

The game does the rest: nobody hears into a room, not even an open one; the people inside see who knocks and decide.
**Walking** (`villa/walk.js`; the owner's rules of 2026-12-28): one walks everywhere, without a button, and through every open door.
`floor(p)` in the place file is the one floor of the whole world, its rooms and the ways to them included: the height under a point (`p.y` is the eyes' height),
or null where there is none. Furniture and tables are **not** cut out of it; they are `cores`, below. Null is only for outer walls, edges one could
fall off, the solid part under a stair, handrails along one, whatever is solid at head height, and the few things as good as a wall (a hearth, a hole in the floor). Heights change softly; a step of more than 33 cm is an
edge. Make bridges 0.8 m wide or more, let them reach well into the floor at both ends, and make an opening at least 0.9 m wide and 1.9 m high.
One slides along whatever stops one, and is led into an opening up to 1.2 m to the side. A locked door cuts the floor at the threshold for everybody but those it
is being opened for: whoever knocked and was let in, or whoever inside chose "Go out". `S.rooms[key].locked` is false while it stands open for them.
Locked, a room must be closed by things one can see. `node web/e2e/walk.js <address> <world>` walks a player everywhere and lists each spot that holds them.
Every room that can be locked must also be one where people knock and are let in, whatever its shape (DECISIONS.md 50): give it `door`, `out` and `via` so that somebody outside can stand within 1.7 m of `door`. `node web/e2e/knock.js <address> <world>` tries it.

**A board in the floor** (`flat: { at: [x, z], w, d, rail }`, `files: { europe: 'calm_floor' }`; `places/floor.js`): one walks on it, there is no table, and `cores` holds furniture only. `rail` is how far a balcony's rail is from the middle.

**A table one may walk on** (`top: { at, w, d, y }`; `places/wheel.js`): `floor` gives its height on it and on the steps that lead up; the table's entry in `cores` gets a `y` so low that it only touches people on the floor.

**The first entry of `cores` is the big table**: on a screen, whoever comes up to it and faces it leans over the board (`villa/lean.js`).

**Furniture** (`cores`; the owner's rule of 2026-12-28, 23:46 UTC): a large piece stops you, but softly. Give the heart of each, clearly smaller than what one sees and rounded:
`{ at: [x, z], r }`, `{ at, w, d, yaw, r }` or `{ line: [[x, z], ..], r }`, with `y` for the floor it stands on if that is not 0. Coming near one slows down and slides round it. Chairs,
stools, lamps and plants get none. In a headset only the stick meets them: a real step or a lean is never held, pushed or shifted, because a view that stops while the body moves makes people sick.

**Water** (`pools`): `{ zone, at: [x, z], r, y: the surface, rim, wide, climb, floor, run }`; the floor goes down in it bit by bit (`tub`, `wade` in `walk.js`) to 1.1 m under the surface (`DEEP`), which is chest-high for somebody standing, within about 60 cm of the edge; there are no seats in the water. It goes down,
over steps where there is a rim. The game slows the pace, hides what is under the water and leaves the towel on the edge. Never drop the view suddenly.

**Up close:** people stand 30 cm from your walls. No two surfaces in the same plane, no baked picture coarser than about 5 mm where one can put the nose to it, nothing at head height
sticking into the way. `bleed.py` in `house-source` mends dark crumbs along edges of baked light.

**Seats:** `{ zone: '' or room key, x, y, z, yaw, look: [x, y, z], out: [x, floor, z] }`, `y` the top of the seat. At least eight in the main
room. Seats must stand still: nothing that swings or turns, also no moving floor (motion sickness comes first).

**Wall maps:** one in every lockable room: `{ at: [x, y, z], w: width, yaw, lean, light: '#e9d8bd', legs? }`. The game draws the map; the
world leaves a bare spot of about 1.7 by 1.4 m (at least 0.95 wide), middle at 1.5 to 1.7 m, readable from the seats.

**Limits**

| | |
|---|---|
| Triangles | about 140,000 for the whole world like the villa, 150,000 at the most in view. Eight players add up to 80,000 |
| Download | up to about 18 MB, like the villa, half of it before the room can appear |
| Pictures in graphics memory | about 200 MB, and 140 MB in the lighter Quest look (`lighten`, or smaller files) |
| Light | all of it baked. No live shadows, no bloom needed to look right, few see-through layers over each other |
| Moving | nothing the size of the view moves close by, and the horizon stays level. The ground may slide past slowly, far below |

**Rules from the owner:** nothing floats in view; color is never the only cue; no jokes on signs besides THESE MEN ARE DEAF, and that one only inside the room where the old men sit, on a side wall: from the door one sees them staring and not the sign (`Core.deafSign`), and nothing outside or in any text hints at it; the panel is the
campaign folder in every world, and comes from the game; friends' pages say "Diplomacy".

**Trying it:** `dotnet run --project web/Parley.Web`, then `http://localhost:5080/villa/?w=<id>` (`&b=italy` for the other board).
`node web/e2e/place.js http://localhost:5080 <id>` checks a world against this page.

Then add the world to the list in `places/index.js`; the front door shows the choice as soon as there are two. The first guest decides, the
invite link carries it, and a game goes on in the world where it was started.


## Music in the room (`music`, `S.music`)

One module, `villa/music.js`, runs the music of every world; what differs is the object. The place file's `music: {...}` makes a horn gramophone
(`villa/gramophone.js`); a world that draws its own instrument (Leonardo's viola organista) puts the same shape on the scene as `S.music` instead:

```js
S.music = {
  at: [x, y, z],                                         // where the sound comes from, in world metres
  volume: { mesh, axis: 'x', from, to },                 // a slider: `mesh` slides along its axis between `from` and `to` (its parent's metres); pointing at the slot sets the level, for this player only
  next:   { mesh, axis: 'z', rest, pulled },             // a button or lever, pushed in from `rest` to `pulled`: the next station for the whole room
  stop:   { mesh, axis: 'z', rest, pulled },             // the same: stop the music for the whole room
  // a crank or lever that turns instead of sliding: add `turn: true` to that control; `from`, `to`, `rest` and `pulled` are then radians on mesh.rotation.
  // such a lever also needs `touch: [x, y, z]`, the world place of its knob, because its own place is the foot it turns about.
  // a turning volume also needs `ends: [[x, y, z], [x, y, z]]`: where one touches it for quiet and for loud, in world metres (left to right for whoever stands there)
  name: 'the gramophone', show(text) {},                 // its name for the card; optional: shows the station on the object
  play(on, loud, dt) {},                                 // optional, every frame: animate while it plays (`loud` 0..1 is how loud it is for this player)
  hush: (x, z) => 1, reach: 22                           // optional, as in the place file
};
```

How it works (docs in the files' headers): the server (`Meet.cs`, message `music`) keeps the station, a seed that fixes the order of the records, and the moment it began, and tells late arrivals in `welcome`;
every browser works out the same record and bar from those (`order`, `whatsOn`), so only the choice is ever sent. Anybody out in the open may change it, with no vote; everybody is told who did.
The volume and the distance are each player's own. Nothing is fetched until a record plays for somebody within reach; then one file at a time, streamed by an `<audio>` element and never decoded whole.
The records are listed in `villa/music/library.json` (title, composer, length, a fixed volume factor, licence, source address) and fetched by `scripts/fetch-music.sh` (the Dockerfile runs it); `villa/music/README.md` says whose they are.
Touch: a mouse click or tap, a controller or a fingertip on the buttons and the slider; the card at the bottom also offers Next station, Stop, Louder and Quieter.
Check: `scripts/fetch-music.sh --demo`, then `node web/e2e/music.js http://localhost:5080 villa` (also `airship`, `wheel`).

## The end of a turn

When the orders are about to be read, everybody who is not at the war table is set down on one of the spots in `arrive` (`villa/muster.js`, DECISIONS.md 54). So every spot in `arrive` must have a clear view of the board, and there must be one for each player. A room that moves (a sidecar, a lookout that drifts off) must be a room in `rooms` like any other, or offer `off()` as `lift.js` does: from that call on, whoever rode in it is somewhere else, and it goes home by itself.

## A telescope, and a room that casts off

`Core.telescope` (`mockups/worlds/telescope.js`; its header lists every option) makes a telescope in any world. The world sets `S.scope`, `S.warSites` (`[[id, lon, lat, strength], ...]`, where it burns) and calls `S.scope.refresh()` after each change of the war.
The place file loads `/world/telescope.js`, puts a live map on the desk (`walls`) and adds `scope: { zone: 'lookout', at: [x, y, z] }`: in which room it stands (`''` for the main room) and where its map is. Touch, mouse, and the message to the others come from `villa/scope.js`. The land is in `mockups/worlds/scope/` (`places.json` has Europe and Italy).

`S.adrift` (`mockups/worlds/wheel_adrift.js`) and `drift: { room, part }` in the place file make a lockable room that leaves the ship, with a visitor's bell; the rules are in `villa/drift.js`. Such a room has `gate: 'gate'` for its words. Both are optional.
