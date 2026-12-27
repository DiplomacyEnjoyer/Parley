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
| `figures.js` | The people: simple hooded figures with a real mouth |
| `table.js` | Joins the real game, follows its position, moves the pieces |
| `headset.js` | The headset version (WebXR) |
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

**Rooms:** rules of `docs/vr-world-design.md` section 2. You enter an open room by a button at its door,
knock on a locked one, and the people inside see who it is and decide. An empty room is never locked.

**The game:** anyone can press "Start a game"; that person is its host. Everybody present takes the
country they picked. "Map and orders" opens the normal web client in a side panel, which must
stay loaded, because it is what seals and opens the player's orders. The table shows the
classic board only; other maps still play in the panel. `/villa/?g=GAME` opens a villa for an
existing game.

**Controls:** drag to look; WASD, arrow keys or a tap on the floor to walk; a thumb pad on touch screens; M mutes, C
whispers, Tab opens the map. Headset: left stick walks, right stick turns, A or X and B or Y
press the two buttons on the floating card.

## Putting it online

Browsers only allow the microphone on an https address (or localhost). The owner's own server was ruled
out on 2026-12-27: everything there runs under one login, next to his private files. So: a managed host.

Compared on 2026-12-27 (prices from the hosts' own pages; no account made, nothing bought):

| Host | Always on, with a lasting disk | Hard spending cap |
|---|---|---|
| **Railway (pick)** | $5 a month, which includes $5 of use; first 30 days free without a card | Yes, $10 is the lowest |
| **Render (runner-up)** | $7 + $0.25 per GB of disk; 5 GB of downloads included, then $0.15 per GB | None found for downloads |
| Northflank | about $12 | None found |
| Fly.io | not priced | None, says its own documentation |

What the host needs to know: build the `Dockerfile` from `main`, put a disk at `/data`, run one copy only
(meetings live in memory). It listens on the host's `PORT`. No other settings are required.

Measured in the real image, limited to 512 MB: about 50 MB of memory at rest and 120-130 MB after three players
and a game. A first visit to the villa downloads about 18.5 MB; later visits reuse the browser's copy.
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
entered VR, walked, turned and went into the shack.

**Not tested:** real people on different networks, a real headset, Safari, Firefox, a real phone,
echo without headphones, the relay setting, any real host, and more than three players at once.

**Missing:** giving orders inside a headset (leave VR for that), a map on your wrist, the seven country
costumes, joined-up old men (each player's old men look at that player), other worlds and the Italy board.
