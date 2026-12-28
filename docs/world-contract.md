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
  trips: [{ near: p => ..., title: 'The lift.', go: 'Go up to the roof', to: [x, y, z], look: [x, y, z] }], // optional: a lift or ladder.
                                                  // A button takes you there at once; `to` is on the floor
  largest: { inside: 1536 },                      // optional: widest size of the pictures in `A.near` in the lighter Quest look
  lighten: (K, S) => {},                          // optional: what else a Quest can do without
};
```

Metres, y up, the war table's middle at x = 0, z = 0 and the main floor at y = 0.

**The scene `S`** (what `Core.house()` returns, less the mockup's cameras):

| | |
|---|---|
| `S.board` | `Core.board(...)`, the shared table. Same size and height as the villa's (about 0.86 m high), clear floor of at least 1.2 m all round |
| `S.floor` | one mesh (`material.visible = false` is fine) of everything one can travel to by pointing, all floors and stairs |
| `S.ground(p)` | the floor's height under a point, or null where one cannot stand. `p.y` is the **eyes'** height, so with one floor above another pick the one under `p.y`. Stairs and ramps: a height that changes smoothly |
| `S.rooms[key]` | `{ people: [], vis: [], locked, guest, k: 0, use: '' }`. The game sets `locked` and `guest` (somebody knocks); the world moves the door, bar or shutter to match, inside its own tick |
| `S.label, S.time, S.paused` | set by the game, for the clock at the table |
| `S.purses` | Italy only: the coin trays, as in `house.js` |
| `S.crowd` | set by the game: `{ me(), time(), people() }`. Old men and other extras follow only this, so that all players see the same without anything being sent |
| `S.sail(on)`, `S.sailing` | optional, set by a world whose view drifts by (the airships): stops or resumes it for this player alone. With it the folder shows the button to stop the drift. Move the view, never the player or the room, and take the place from `S.crowd.time()` |
| `S.tris` | triangles |

**A room** (two or three of them, each lockable; keys of 3 to 12 small letters):

```js
bath: {
  name: 'the bathhouse', go: 'Go in',             // words on the card and on the button
  shut: 'The door is bolted. ...',                // when it is locked: say what can be seen from outside
  near: p => ...,                                 // standing at its door outside (p.y counts)
  out: [x, z], outY: 0, exit: [x, y, z],          // where one waits outside; where the sign to leave hangs, inside
  via: [x, y, z], look: [x, y, z], back: [x, y, z], // on the way through; what one looks at inside; and after leaving
  y: 0, ground: p => ..., spots: [[x, z], ...],   // its floor, and at least 8 standing places 0.7 m apart
                                                  // (the first is where one lands)
  seen: head => true,                             // from where outside are the people in it drawn? (through a window, or false)
  light: [[..], [..], [..]],                      // as above, for people in here
  swim: true, bell: true, sits: true              // optional: bathing trunks; a bell instead of a knock; nobody stands in here
}
```

The game does the rest: nobody hears into a room, not even an open one; the people inside see who knocks and decide.
Entering is a short move in the dark or a glide, so a door needs no walkable opening. The room must be closed by things one can see.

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

**Rules from the owner:** nothing floats in view; color is never the only cue; no jokes on signs besides THESE MEN ARE DEAF; the panel is the
campaign folder in every world, and comes from the game; friends' pages say "Diplomacy".

**Trying it:** `dotnet run --project web/Parley.Web`, then `http://localhost:5080/villa/?w=<id>` (`&b=italy` for the other board).
`node web/e2e/place.js http://localhost:5080 <id>` checks a world against this page.

Then add the world to the list in `places/index.js`; the front door shows the choice as soon as there are two. The first guest decides, the
invite link carries it, and a game goes on in the world where it was started.
