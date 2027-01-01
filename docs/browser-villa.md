# The villa in a browser

Friends open a link, pick a name and a country, and stand in the villa together: on a Mac, a
PC, a phone, or in a headset's own browser. They hear each other louder up close, see mouths
move with speech, whisper, and lock themselves into the talking rooms. The real game lies on
the table. It runs next to VRChat, not instead of it (owner, 2026-12-27: as few hurdles as
possible to get people playing; VR stays the best seat).

Try it: `dotnet run --project web/Parley.Web`, then http://localhost:5080/villa/ in two windows.

## The demo: alone, with simulated players

`/villa/?demo`, or the button "Try it alone, with simulated players" on the front door. You walk around, open the folder, give orders and run
turns; seven or eight simulated players walk, sit, lock themselves in, knock, vote and drop out. Every world, both games, fog of war if you tick it.

It is not a copy of the game but **the game's own server, compiled to run inside the browser** (`web/Parley.Demo`, about 7 MB, in a worker).
The pages are the same files; their requests are answered by that worker instead of a real server. So what works in the demo works by the same code in a real game.

| Piece | Job |
|---|---|
| `web/Parley.Web/Api.cs` | The game's requests, shared by the real server and the demo |
| `web/Parley.Demo/` | Stand-ins for the web server, and `Company.cs`: the simulated players' orders, readiness and votes |
| `wwwroot/demo/` | `demo.js` (the switch, the extra buttons), `worker.js`, `company.js` (their bodies) |
| `scripts/build-demo.sh [folder]` | Builds it; the `Dockerfile` does this too. Without it the button does not show |
| `scripts/demo-page.mjs OUT` | Makes a page that needs no server at all, small enough for a private claude.ai page |

Left out: voices, other people, sounds (none approved yet). The simulated players' orders are legal but not clever, and turns are read out faster than in a real game.
Nothing is kept: reloading starts afresh.

**Storage may be refused.** On 2026-12-28 the demo page did not start for the owner in Firefox: "Walk in" only loaded the same screen again. With other
sites' cookies blocked, a page in a frame gets an error for merely naming `localStorage`, and `villa.js` stopped before it took over the button.
`wwwroot/start.js` now runs first on every page: it keeps such data in memory instead, and says on the front door what went wrong, with one line to
read out. Checked in Firefox 162 with those cookies blocked, on a copy of the page. Always try a new page in real Firefox too.

**No import map.** The storage trouble was real but was not what stopped the owner's browser. claude.ai asks browsers to fetch one of its own modules ahead of
the page (a `Link: rel=modulepreload` header), and Firefox (157 tried) then ignores the page's import map, so `import 'three'` failed and nothing started.
So every import is a relative path now, also in `vendor/three/addons` (changed there: `from 'three'` to `from '../../three.module.min.js'`; do the same when updating three.js).
To test such a page: serve it with that header, in the same Firefox version.

## How it fits together

| File | Job |
|---|---|
| `web/Parley.Web/Meet.cs` | Who is there, where they stand, countries, doors. Introduces browsers to each other. Never sees a voice. |
| `wwwroot/villa/villa.js` | The meeting itself: front door, walking, people, doors, buttons |
| `voice.js` | Direct voice lines between browsers, loudness by distance, direction |
| `lips.js` | Turns a voice into a mouth shape |
| `figures.js` | The people: takes in what the others' browsers say, evens it out, and shows them |
| `boards.js` | The games the villa can hold: names, colors, files and signs of each board, in one place |
| `people.js`, `people/` | The characters of the two boards and, in `people/mix/`, the mix-and-match men every other map gets by itself: models, poses and walk from the avatar work, tied to a live player |
| `table.js` | Joins the real game, follows its position, moves the pieces |
| `handmap.js` | The map that comes with you, on which you can give your orders |
| `flatmap.js`, `flatface.js` | The clear flat map with its true shapes, and the live game drawn on it |
| `water.js` | The sound of the waterfall that is the grotto's door |
| `wallmaps.js` | The same flat map on a wall of the shack, the grotto and the sky jacuzzi |
| `whisper.js` | Hears from the sound of a voice whether its owner is whispering |
| `seats.js` | Where one can sit, and how it is offered |
| `guide.html` | The one-minute guide for friends (`/villa/guide.html`), linked from the front door |
| `headset.js` | The headset version (WebXR), with hands or controllers |
| `lighter.js` | The lighter look that a Quest gets by itself |
| `speed.js` | The speed readout and the one-minute speed test |
| `mockups/worlds/` | The villa's model, light and scripts, **used as they are** and served at `/world/` |
| `wwwroot/vendor/three/` | three.js 0.170.0 (MIT), kept here so no outside service has to be up |

**Voices go straight from browser to browser** (WebRTC, one line per pair), so there is no voice
service and no bill. Seven people means six lines each, which speech is light enough for. If
games ever get much bigger than that, a voice service is the next step.

**A locked room is really private from other players.** Each browser only sends its owner's voice to
people who could hear it: same room, near enough, not muted. Someone outside a door receives no
sound at all, so there is nothing to turn up. The limit: it trusts the server about who is in which
room, and each player's own browser to leave outsiders out.

**Loudness** (`loudness()` in `voice.js`): full within 1.5 m, about a third across the table,
nothing at 12 m. Whispering: full within 0.7 m, nothing beyond 2.2 m. There is
no whisper button (owner, 2026-12-28): you whisper by whispering. Microphones even out loud and soft speech by themselves, so
`whisper.js` listens for the tone that a speaking voice has and a whisper lacks. On made-up whispers it was right 95 to 100% of the time,
on computer-spoken talk 96 to 99%. Never tried on a real person.

**Lips:** each browser listens to its own microphone and sends two numbers, how open and how
wide or round, with its position, 20 times a second. So lips are visible through the shack's window
while the voice is not sent. Checked with computer-spoken vowels: ah, eh, ee, oh and oo from a
German and a Spanish voice come out right. The English "oo", which is spoken further forward in
the mouth, comes out only slightly rounded. Not yet checked with real people.

**Bodies:** each player is the character of their country on both boards, unless they choose one of their own at the front door (`chooser.js`): a costume, a head and a
skin tone, with a small live mirror, remembered in the browser. The color is never a choice, it follows the country. Owner's rule: no game may hand out a skin tone; who has not
chosen is a marble statue. The choice travels as `look` (`suit-boss-tan`) in the hello and in everybody's card; `Meet.cs` checks its shape, `goodLook` in `people/mix.js` checks that it exists.
On a board without characters of its own everybody chooses. On the Italian one the name tag and the front door also show a sign for each power,
because color must never be the only cue (owner). People just watching are hooded figures. Every ship, army and map piece of an Italian power carries its figure too (`Core.FLAGS` in board.js, `FIGURES` in emblems.js). Positions are shown about a tenth of a second late, which lets
people walk at an even pace over an uneven connection. The body sets off and stops softly, so it trails its player by up to
about 0.35 m on the move; the name tag and a headset player's hands move with the body. The head points where that player looks; the body turns after it. In a
headset the character's hands go where the player's hands are. In the grotto and the sky jacuzzi the characters wear
bathing trunks and a towel in their color round the neck. In the water the towel is off and lies folded on the edge beside their place (`bathe` in `figures.js`). Walking is 2 m/s, with Shift 3.4.

**Rooms:** rules of `docs/vr-world-design.md` section 2. You walk into an open room, and your voice changes rooms as you cross the threshold.
A locked door stops you: there you can knock, the people inside read who it is and for which country (all of them, if several knock), and if they let you in the door opens for you alone. Inside you can lock it, or go out through a locked door, which closes behind you.
Large furniture stops you softly and you slide round it; small things let you through; in a headset your own steps are never held (`walk.js`, `docs/world-contract.md`). You wade down into every pool and stand in it with the water at your chest; nobody sits there. A room's wall map hangs there from 9 m away, 4096 points wide (2560 on a headset), one picture for all rooms. The airship's lift to the roof is the one way that still needs a button: it is a shaft.
An empty room is never locked.

**The lobby and the game:** until a game begins, everybody hears everybody and the folder shows the lobby (`villa/lobby.js`; rules in DECISIONS.md,
section 41). The host presses "Draw countries and begin"; the server gives out the seats (`Meet.Begin`) and the game starts at once, waiting for all to be
ready. Whoever comes later joins by name and may take a country without a player. `spare` in `villa/boards.js` says whom to leave out first. Test: `web/e2e/lobby.js`.
"Full game page" opens the normal web client in a side panel, which must stay loaded, because it is what seals and opens the player's orders.
`/villa/?g=GAME` opens a villa for an existing game. A villa keeps its unfinished game while everybody is away, so the same invite link brings
friends back to it. For a new game before the old one is over, open `/villa/` without a code.

**Two games, one villa:** the front door asks for Diplomacy (Europe, 1901) or Machiavelli (Italy, 1454). The
first guest's choice holds for that villa; later guests find it already made, and the invite link carries it. Each
game loads only its own board. On the Machiavelli table, garrisons stand in their cities and the coin trays show what
the server says each player has.

**Ancient Mediterranean (2026-12-28):** a third game at the front door, for five players: Rome, Carthage, Greece, Egypt and Persia. It has the
big table, the flat map in the folder and on the walls, and the mix-and-match characters, and it works in the demo. Only in the villa so far, not
aboard the ships. Everything a board needs is one entry in `villa/boards.js`; the steps for the next map are in `docs/adding-a-map.md`.
Other maps still play in the side panel, without a table.

**The panel** (map and orders) is out of sight until it is called. It is private: it is drawn only in your own browser. Left is the flat
map with supply centers as stars and your orders as arrows, right the order sheet, the clock and what you can do now, in both games, money
included. Tap a unit, and the places it may move to light up and are listed as large buttons, next to Hold, Support and Convoy. Tap a lit
place and the order is written. If a tap could mean two things (move there, or support the unit there), it asks. "Hold" is only ever the
order; "Move" is the word for moving, never "attack". The panel holds no rules: it asks the web client in the side panel what may be tapped
(`handView()` in `index.html`) and passes taps on, so orders are sealed the same way.

In a headset the panel lies at chest height, tilted like an open folder, so that faces stay visible above it (owner, 2026-12-28). It sinks a little when
somebody short or seated is in front of you (`MAP` and `faces` in `headset.js`). It takes presses only from somebody whose head is bowed towards it, and only from a
finger that goes into it, not one that sweeps by: gestures while talking pass through it. The others see the player's character holding a closed
folder (`folder` in `figures.js`); all that is sent is whether the panel is open.

**Something went wrong** (owner, 2026-12-30; `DECISIONS.md` section 46). Under "More" the players can go back to an earlier turn or pick one of them to correct the board
by hand, on everybody's yes. Votes: `Manners.cs`; the pages: "putting the game right" in `index.html`; check: `web/e2e/repair.js`.

**Asking for time, pausing, dropping out** (owner, 2026-12-28; rules in `web/Parley.Web/Manners.cs`, reasons in `DECISIONS.md` section 21). "More" in the
panel holds what is not an order: five more minutes (once per turn, everybody's yes), a pause (any number, everybody's yes), the draw vote, name
tags and moving to another device. A question comes with two soft notes, a light tap in the controllers, one line on the table's clock and a Yes and a No in the folder; on
a screen there are two keys as well. Nobody is told who said no. When somebody drops, the clock waits up to three minutes by itself.

**Carrying on from another device** (`wwwroot/carry.js`). The folder shows a short address (`/back`) and a code of eight characters. The browser locks the player's
order sheet with that code before it leaves the device, so the server keeps a copy that it cannot read, and it knows only a proof of the code, never the code. Whoever has the code has
the seat, so the folder says to keep it private. The old device is signed out and can take the seat back. Without the code a player comes in with the same name and country and
the others vote; a sheet that was sealed but never opened then counts as no orders for that turn.

**Other worlds:** a world is one file in `wwwroot/villa/places`; the rules are in `docs/world-contract.md`, the check is `web/e2e/place.js`.

**Flat maps in the small rooms** show only what everybody may know, and are drawn only while you are in that room.

**Sitting down** is offered near a seat (table stools, fire pit, benches, garden fire bowl, shack, jacuzzi; list in `seats.js`). Avoiding motion
sickness comes first (owner, 2026-12-28). In a headset the picture goes dark for about a fifth of a second and you are over the seat, at your own real height and
still looking the same way; nothing slides, and the head always moves the view one to one. Only the body the others see sits. Really walking 65 cm away, or
travelling, stands you up. In a pool the floor is raised for somebody who plays from a real chair until his eyes are as high above the water as the others' (`bathing` in `headset.js`); the others still see him stand. A
note and the guide warn that there is no real seat. Every place works without sitting. On a screen the view still glides to the seat.

**Name tags** are off until a player turns them on for themselves: N on a computer, "Show name tags" on the panel (when the sheet has six rows or fewer)
everywhere. One line, never the same word twice.

**The old men** do the same for everybody. Nothing is sent for it: every browser works out what they do from the
server's clock and from who is in the grotto (`S.crowd` in `mockups/worlds/house_rooms.js`).

**Controls, computer:** WASD or arrow keys walk, the mouse looks, E calls the panel, F uses doors and seats, M mutes, Esc shows the menu.
**Phone:** a thumb pad to walk, drag to look, a few buttons at the edge.
**Headset:** the controls and why they were chosen are described at the top of `headset.js` and, for players, in `guide.html`. With bare hands one
gesture calls the panel and the same one puts it away; pinch to choose, or touch the panel with a fingertip; pinch at the floor to go there. Others see you hurry over on foot. Nothing floats in view otherwise.

## Trying it on a headset

A headset that does its own drawing (Quest, Pico) gets **the lighter look** by itself, told by its browser's name: a smaller sky,
smaller baked light, 90% of the usual width and height, 72 pictures a second, no sky sheen on dull surfaces, two sheets of
steam instead of five, tighter candle glows, and the far scenery painted last. Computers keep the full look, also with a headset on a
cable. The villa's pictures take about 140 MB of graphics memory instead of 216. `?look=light` or `?look=full` forces either one.

**The speed test.** Send a tester `https://<address>/villa/?speed`. That opens a villa of their own. They type a name, come in,
press Enter VR, and press A for "Start the test". For about a minute seven stand-in characters walk and talk in the main room and
then stand in the grotto, while the tester looks around. Then the card says one line, such as "Smooth. Main room 72 of 72, grotto 70 of 72."
After leaving VR the same line is on the page with a "Copy the result" button, which adds the headset, the look and how much of the
time was our own work. In any villa, pressing the left stick in switches the readout on and off. Nothing is sent anywhere.

Smooth means at least 97% of the pictures came and under 3% were late. Below 88% it says "Too slow". If our own work is a small number of
milliseconds, the graphics are what is slow, not the scripts.

## Putting it online

Browsers only allow the microphone on an https address (or localhost). The owner's own server was ruled
out on 2026-12-27: everything there runs under one login, next to his private files. So: a managed host.

Compared on 2026-12-27 (prices from the hosts' own pages; no account made, nothing bought):

| Host | Always on, with a lasting disk | Hard spending cap |
|---|---|---|
| **Railway (pick)** | $0 on the Free plan (sleeps when idle, see below); $5 a month on Hobby. First 30 days are a trial without a card | Free: stops when the month's $5 of use is gone. Hobby: yes, $10 is the lowest |
| **Render (runner-up)** | $7 + $0.25 per GB of disk; 5 GB of downloads included, then $0.15 per GB | None found for downloads |
| Northflank | about $12 | None found |
| Fly.io | not priced | None, says its own documentation |

What the host needs to know: build the `Dockerfile` from `main`, put a disk at `/data`, run one copy only
(meetings live in memory). It listens on the host's `PORT`. No other settings are required. Steps for a phone or laptop: `docs/railway-steps.md`.

**Railway's Free plan is enough** (its limits, read 2026-12-27: 0.5 GB of memory, 1 processor, a 0.5 GB disk, $5 of use a month, no
card; asleep after 5 to 10 minutes without outgoing traffic, awake while someone is connected). Measured in the program's image
with those memory and processor limits:

| | |
|---|---|
| Memory | about 50 MB just started; 154 MB after seven simulated players talked and played three phases; level at 162 MB in a longer run at 4.5 times the normal traffic |
| Processor | about 3% of one core with seven players, 0.2% with nobody |
| Outgoing data | about 90 KB a second with seven players (voices do not pass through) |
| Asleep and awake | answers about 0.6 s after its container starts here; game, phase, clock and sealed orders survive, also after a hard kill |

At Railway's listed prices that is roughly 10 cents for a three-hour evening with seven players, first downloads included, and under $2 for a
month in which it never sleeps. While the server sleeps the clock of a phase stands still: fine for an evening, but a game with days per
turn would run slow. Not tried on Railway itself.

 A first visit to the villa downloads about 18.5 MB; later visits reuse the browser's copy.
The program runs as root inside its container, because these hosts mount the disk owned by root.

| Setting | Meaning |
|---|---|
| `PORT` | Port to listen on when `PARLEY_URL` is not set |
| `PARLEY_STUN` | Server that tells browsers their own public address (default: Cloudflare's free one) |
| `PARLEY_TURN`, `PARLEY_TURN_SECRET` | Relay for networks that block direct lines: a coturn server with `use-auth-secret`, e.g. `turn:example.org:3478` |

Without a relay, two people whose networks both refuse direct lines cannot hear each other. The
page says so above their heads ("no sound") and keeps trying.

## Tested, and not tested

`web/e2e/villa.js` runs three simulated players who really speak (sound files as microphones): hearing
near and far, really whispering (made-up whispers), lips, knocking, letting in, silence outside a locked room, starting
a game, a full turn that moves an army on the table, and coming back after a reload. A Quest 3 emulator (Meta's `iwer`)
entered VR, walked, turned and went into the shack; and on the map above the left hand started a game, ordered a move and
submitted it.

`web/e2e/villa-map.js` runs two players who play a winter and a spring of Machiavelli with nothing but the panel (hiring, a
loan, two moves, a support), then stand in the grotto together while the old men are compared in both browsers.

`web/e2e/villa-speed.js` checks who gets which look and runs the speed test to its end, without drawing. The same test was also run in the
Quest 3 emulator with drawing on. Neither says anything about real speed.

**Dress rehearsals (2026-12-28):** seven simulated players on both boards, on slow and lossy lines, with stalls, dropouts, a host who
vanishes and rooms in use. No game was lost or out of step. A player on WebKit (the engine Safari is built on, but not Safari itself)
played two turns against a Chromium player, without voices: that build has none.

**The demo on Safari's engine (2026-12-28):** WebKitGTK 2.52, at 1280 x 800 and at iPhone size, all four worlds and both games: comes in, walks, opens the
folder, gives an order by touching the map and plays full turns, without errors. That is Safari's engine on Linux, not Safari or an iPhone. A phone's page holds
about 180 to 240 MB of pictures on the graphics chip (counted in Chromium at iPhone size), after its largest pictures were made a size smaller.

**The panel's worst turn:** 17 against 17 units, every legal order (708) could be given; five full turns with an aim that shakes by 8 mm gave
0.2 wrong taps by the list and 1 on the map, all of which the panel pointed out before submitting. In Machiavelli at 16 against 16, all 216 unit orders could be given.

**Not tested:** real people on different networks, a real headset or real hands, Safari itself, Firefox, a real phone,
echo without headphones, the relay setting, and any real host.

**Missing:** the remaining maps on the table. Machiavelli's siege, famine and rebellion
are marked on the carried map but not on the table. Whether the small names on the carried map can be read in a real headset is unknown.

On the 1900s airship one rides a lift to the roof (or is there at once: under More) and can play the piano; `web/e2e/lift.js` checks both. All sounds of the piano are in `villa/sounds/`, with their credit.
