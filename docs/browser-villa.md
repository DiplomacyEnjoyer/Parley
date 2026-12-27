# The villa in a browser

Friends open a link, pick a name and a country, and stand in the villa together: on a Mac, a
PC, a phone, or in a headset's own browser. They hear each other louder up close, see mouths
move with speech, whisper, and lock themselves into the talking rooms. The real game lies on
the table. It runs next to VRChat, not instead of it (owner, 2026-12-27: as few hurdles as
possible to get people playing; VR stays the best seat).

Try it: `dotnet run --project web/Parley.Web`, then http://localhost:5080/villa/ in two windows.

## How it fits together

| File | Job |
|---|---|
| `web/Parley.Web/Meet.cs` | Who is there, where they stand, countries, doors. Introduces browsers to each other. Never sees a voice. |
| `wwwroot/villa/villa.js` | The meeting itself: front door, walking, people, doors, buttons |
| `voice.js` | Direct voice lines between browsers, loudness by distance, direction |
| `lips.js` | Turns a voice into a mouth shape |
| `figures.js` | The people: takes in what the others' browsers say, evens it out, and shows them |
| `people.js`, `people/` | The seven characters: models, poses and walk from the avatar work, tied to a live player |
| `table.js` | Joins the real game, follows its position, moves the pieces |
| `handmap.js` | The map that comes with you, on which you can give your orders |
| `headset.js` | The headset version (WebXR) |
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
nothing at 12 m. Whispering: full within 0.7 m, nothing beyond 2.2 m. Whisper is a button
because microphones even out loud and soft speech by themselves.

**Lips:** each browser listens to its own microphone and sends two numbers, how open and how
wide or round, with its position, 20 times a second. So lips are visible through the shack's window
while the voice is not sent. Checked with computer-spoken vowels: ah, eh, ee, oh and oo from a
German and a Spanish voice come out right. The English "oo", which is spoken further forward in
the mouth, comes out only slightly rounded. Not yet checked with real people.

**Bodies:** on the classic board each player is the character of their country. Everyone else (Machiavelli, people just
watching) is a hooded figure until there are more characters. Positions are shown about a tenth of a second late, which lets
people walk at an even pace over an uneven connection. The body sets off and stops softly, so it trails its player by up to
about 0.35 m on the move; the name tag and a headset player's hands move with the body. The head points where that player looks; the body turns after it. In a
headset the character's hands go where the player's hands are. In the grotto and the sky jacuzzi the characters wear
bathing trunks (empty the list `SWIM` in `people.js` to switch that off). Walking is 2 m/s, with Shift 3.4.

**Rooms:** rules of `docs/vr-world-design.md` section 2. You enter an open room by a button at its door,
knock on a locked one, and the people inside see who it is and decide. An empty room is never locked.

**The game:** anyone can press "Start a game"; that person is its host. Everybody present takes the
country they picked. "Map and orders" opens the normal web client in a side panel, which must
stay loaded, because it is what seals and opens the player's orders. `/villa/?g=GAME` opens a villa for an
existing game. A villa keeps its unfinished game while everybody is away, so the same invite link brings friends back to it.
For a new game before the old one is over, open `/villa/` without a code.

**Two games, one villa:** the front door asks for Diplomacy (Europe, 1901) or Machiavelli (Italy, 1454). The
first guest's choice holds for that villa; later guests find it already made, and the invite link carries it. Each
game loads only its own board. On the Machiavelli table, garrisons stand in their cities and the coin trays show what
the server says each player has. Other maps still play in the side panel, without a table.

**The map that comes with you** shows the board, the pieces, your orders as arrows, the clock and the buttons for what
you can do now, in both games, money included. Tap a unit, an order, a space. It holds no rules: it asks the web client in the
side panel what may be tapped (`handView()` in `index.html`) and passes taps on, so orders are sealed the same way.

**The old men** do the same for everybody. Nothing is sent for it: every browser works out what they do from the
server's clock and from who is in the grotto (`S.crowd` in `mockups/worlds/house_rooms.js`).

**Controls:** drag to look; WASD, arrow keys or a tap on the floor to walk; a thumb pad on touch screens; M mutes, C
whispers, E brings up the map that comes with you, Tab opens the full side panel. Headset: left stick walks, right stick
turns, A or X and B or Y press the two buttons on the floating card. Squeeze the grip of either hand and the map
appears above it; point with the other hand and pull the trigger; squeeze again to put it away.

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
(meetings live in memory). It listens on the host's `PORT`. No other settings are required.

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
near and far, whispering, lips, knocking, letting in, silence outside a locked room, starting
a game, a full turn that moves an army on the table, and coming back after a reload. A Quest 3 emulator (Meta's `iwer`)
entered VR, walked, turned and went into the shack; and on the map above the left hand started a game, ordered a move and
submitted it.

`web/e2e/villa-map.js` runs two players who play a winter and a spring of Machiavelli with nothing but that map (hiring, a
loan, two moves, a support), then stand in the grotto together while the old men are compared in both browsers.

`web/e2e/villa-speed.js` checks who gets which look and runs the speed test to its end, without drawing. The same test was also run in the
Quest 3 emulator with drawing on. Neither says anything about real speed.

**Not tested:** real people on different networks, a real headset, Safari, Firefox, a real phone,
echo without headphones, the relay setting, any real host, and more than three players at once.

**Missing:** characters for Machiavelli, sitting down, other worlds, and other maps on the table. Machiavelli's siege, famine and rebellion
are marked on the carried map but not on the table. Whether the small names on the carried map can be read in a real headset is unknown.
