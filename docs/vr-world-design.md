# VR world design notes

These are the project owner's design notes for the VRChat world, recorded as given.
**Nothing here is built yet.** The engine and web client implement the turn flow
(section 1) so it can be tested before any Unity work; everything visual is for the
later Unity phase. Game mechanics come first; visuals and animation after the game works.

Where a note raises a question for hand tracking, it is flagged in section 4.

---

## 1. Turn flow

### Timers

- Movement phases start at **30 minutes** of negotiation for the first couple of turns,
  then switch to **15 minutes**.
- The schedule is configurable; it will be experimented with.
- Retreat and build phases get short timers (current values: DECISIONS.md §19).

### Clock

- In VR, a **big 3D countdown clock floats above everyone**, always ticking down.

### Board view

- Any player can pull up the current board at any time.
- It highlights **your own units** and **your possible moves**.

### Order sheet

- Any player can pull up their **private order sheet** at any time (for example, a
  button on the right hand).
- **Only that player can see it.**
- It lists all of your units, and for each one the possible orders, chosen by simple taps.
- You can work on it secretly throughout the turn while talking to people and looking
  at the map.

### Submit toggle

- Working on the sheet does not mean you are done. You are only done when you flip the
  **submit toggle**.
- You can flip it back off to keep editing.
- If every player is submitted before the timer runs out, the phase ends early.

### Timer reaching zero

- Whatever is on your sheet becomes your orders automatically.
- Units with nothing entered hold.

### Pausing

- There should be a way to pause the timer for real-world interruptions (bathroom,
  someone's connection, and so on), **not as a strategic tool**.
- Open question from the owner: how to stop a conspiring majority from abusing a vote
  to extend time; maybe it is just an honor-system thing among players.
- First version: the host can pause and resume. Alternatives are listed in
  DECISIONS.md §21 as an open question.

### End of phase

- When everyone has submitted or the clock hits zero, **a sound plays** (to be chosen
  later) signalling that the round is over and everyone should return to the map.
- Then a brief pause of a couple of seconds.

### Announcement

- The orders are **announced publicly, one country at a time, by an authoritative
  announcer voice**.
- This matters because players need to know what the people they negotiated with
  actually did.
- As each order is announced, **the pieces move toward where they were ordered**.
- When two orders conflict, **both pieces visibly move to the same place**.

### Adjudication

- It runs instantly afterwards and the board shows the result.

### Ready-up

- Before the next round's timer starts, **everyone has to click Ready**.
- That gives people a natural break to chat or step away.

---

## 2. The world

### The map

- A **big 3D map in the center of the main hall**, outside all the private talking rooms.
- In the style of the war-table maps in *Game of Thrones* / *House of the Dragon*, with
  **physical army and fleet pieces** on it.
- **Candidate terrain model (owner's pick, 2026-12-08):** "Europe with 4K heightmap" on
  Sketchfab,
  <https://sketchfab.com/3d-models/europe-with-4k-heightmap-8c98a1f966044571abe434f641035942>.
  Not downloaded or checked yet (Sketchfab was unreachable from the cloud session).
  Before using it:
  - **Licence:** confirm it is downloadable and under a licence that allows use in an
    uploaded VRChat world (CC0 or CC Attribution are fine; credit the author in the
    world and in `THIRD_PARTY.md`; "NonCommercial" or Editorial need a closer look).
    Keep the model file out of git unless the licence allows redistribution.
  - **Extent:** the classic board needs more than Europe proper. Likely missing: western
    Russia to the Urals (Moscow, St Petersburg, Sevastopol, Ukraine), Turkey and the
    Black Sea coast (Ankara, Smyrna, Armenia, Syria), North Africa (North Africa, Tunis)
    and the far north (Barents Sea). The owner expects to add parts of Russia.
  - **Quest budget:** a 4K heightmap mesh may be too heavy for a Quest; plan to decimate
    it and bake the relief into a normal map if needed.
  - **Alignment:** province borders and unit positions must be laid over the terrain;
    the classic board's coordinates come from the fetched map picture, so expect a
    one-off fitting step (map projection differences).

### Settings (owner's ideas, 2026-12-25)

Two alternative worlds for the same game:

1. **The mountaintop villa.** Serene and open-air, like the more developed Meta Quest home
   environments: a fantasy place high above a fjord, with canyon views and waterfalls. The
   board is a carved war table with pieces on it, like the ones the rulers stand around in
   *House of the Dragon* (not the *Game of Thrones* opening titles).
2. **The space station.** Players float above the Earth on a (mostly) glass-bottomed
   station and see the map by looking down at the planet, "because that's what you're
   arguing over". The owner's own worry: a lot of looking down may be hard on the neck; he
   still wants to see it. *Claude's suggestion:* keep the Earth below as the spectacle and
   float a tilted copy of the map at chest height for actual play.

   **Refined station, rough layout (2026-12-27; pictures shown, waiting for the owner).** Same calm
   timber look as the villa. No glass: the floor is open under the war table with a rail round it, and
   the front of the deck is open ribs, so Europe is also straight ahead and nobody has to look down.
   The owner on the first pass: "decent start but i'd like it to feel more luxurious like the villa".
   Second pass (shown 2026-12-27): a tall walnut and oak dome with a round opening, brass rails, green
   velvet sofas facing the Earth, a tree, a water wall; the bathhouse is a vaulted hammam with
   hand-made green tiles, arched showers and a hot pool. The rough model is over the Quest budget
   (about 313k triangles) and has to be slimmed in the full build.
   Lockable rooms (the owner wants at least two on each map; he is thinking about ideas):
   - **Bathhouse / locker room (owner's idea):** an old man in a towel on the bench, a few others
     showering, and a sign: "These men are deaf". Played straight, always covered up.
     *Claude's proposal:* a round window in the door to look in, a lock inside, and visitors flash a
     lamp instead of knocking, since nobody would hear it.
   - **Escape pod (Claude's placeholder, easy to swap):** when locked, it undocks and floats a little
     way off. Another option: the airlock, which nobody can open while it is running.

**The same villa for the Machiavelli variant (owner, 2026-12-27; built).** He wants to play every game in
every world by swapping the map. In the browser villa you now pick Europe 1901 or Italy 1454; the house, rooms and
old men stay the same. What that game needs on the table that Diplomacy does not, kept as small as possible:
- **Money, open to everyone:** a shallow tray on the rim for each player, one coin per ducat, with the sum written
  on it. A bribe is real coins crossing the table.
- **Garrisons:** a small tower standing on the city. Walled cities have four corner towers, so you can see where a
  garrison is possible; free cities' garrisons are pale.
- **Not built yet, only a small marker each:** siege (a ring round the city), famine (a bare stalk) and rebellion
  (a small red flag). Debts and assassin tokens can be lines on the player's own panel.
Armies are toy horses and fleets are galleys, as plain as the tanks and ships.

As an own world for that variant, *Claude's proposal* (mocked up, not yet approved): **the
palazzo**, a painted Renaissance hall open to a lagoon city, with a hoard of ducats in front
of each power. Its talking places are a **hidden study** behind a bookcase, watched through
the eyes of a portrait, and a **gondola** that pushes off so nobody can reach it.

**Look and speed (owner, 2026-12-25):** he wants it far more refined than the mockups in the
end, and it must run on a Quest (PC too, if possible). His idea, from the Meta Quest home:
only the space you stand in is real 3D, and the distance is a 3D-looking picture. So keep
near geometry and distant scenery separate. Research on 2026-12-25 confirmed that for older Quest
homes; nothing public says how the newest home's scenery is made. The findings, VRChat's
Quest limits and a plan for a refined villa are in `docs/quest-villa-plan.md`.

**The valley (owner, 2026-12-26):** like the surroundings of Rivendell, not the city: lush and green
rather than snow and cold mountains. Painted as our own design: steep wooded cliffs, many waterfalls,
golden mist. Later the same day he dropped the fjord: the villa sits high above a wooded valley with
at most a small river far below.
 See-through
water and glass must be replaced on the Quest, including the station's glass floor.

### Talking rooms (owner's rules, 2026-12-25)

These apply to the real world, not only to mockups.

- **You can find out who is in a room by going over and looking**: every room has some kind
  of window. Occupants are *not* visible from across the map.
- **You cannot hear them unless you are inside.**
- **The people inside can lock the room.** Then nobody enters unless they let that person
  in; nobody can secretly barge in.
- **The people inside can look out and see who is knocking.**
- Rooms may have **different mechanisms**, depending on what people are trying to do.
- **Exception, the sky jacuzzi:** deliberately public. Everyone can see who is in it from
  anywhere; you use it to show off that you are having a meeting.

| Room (owner) | Who can see in | Lock and knock (Claude's proposal, to be tried) |
|---|---|---|
| **Grotto / bathhouse** | Up close, through one gap in the waterfall (built: from the garden the gap only shows the back wall, because the bathers sit low) | The fall closes when locked; a visitor's lantern lights up the water and the gap widens; those inside part the water |
| **Sky jacuzzi** | Everyone, from anywhere | A ring of timber ribs rises out of the deck when locked, spaced so everyone can still see in; visitors ring a bell on a stone in full view |
| **Planning shack**, one light bulb | Up close, through its one small slatted window (built: a glow behind the slats hides the room from the terrace) | A bar across the door; the visitor knocks, and a cover inside slides up to show them through a slot. A sign outside is coral when locked, green when open |

Still to settle (Claude's notes): a room should unlock itself when the last person leaves,
so nobody is shut out; and a locked room must not be able to trap anyone inside. How VRChat
limits who hears whom has to be confirmed in Unity (see DECISIONS.md §14 on the audio
add-on). Section 4 item 5 (reaching rooms with hand tracking) applies to all of these.

### Bigger main room, voices and running jokes (owner's notes 2026-12-27; rough pictures shown, nothing approved)

The owner: the villa's main room "still feels a little small"; it should be comfortable for a very long
time, with **as many different places to talk as possible**, and it has to work for people who are
standing up in real life. "The priority always has to be how it runs."

- **Rough version** (`house-source/hall.py`): about 19 m across and 7 m high (the built room is about
  12 m across). A balcony over the back half looks down on the table; a curved stair leads up. Under it
  are a fireplace with facing benches, a curtained alcove, a tall bar to lean on, a round window seat,
  and a library behind a big hanging map. In front: a sunken fire pit, a stream with a bridge that runs
  off the edge, a hanging seat, a telescope and a rail to lean on. About 113,000 triangles unslimmed.
- **Sunken table** (`SUNK=1 python hall.py 4`): tried because the owner wants to see it. As he
  suspected, standing eyes end up further above the map, so it is more tiring. *Claude's proposal:*
  keep the pit for the fire, not for the map.
- **The map comes with you (owner):** a shortcut on the left hand, or a key, shows your own copy of the
  board, so nobody has to look down. The big hanging map does the same job for the whole room; it
  reuses the board's picture, so it costs next to nothing.
- **Closeness matters (owner):** the nearer you are, the louder you hear someone; a whisper does not
  cross the room. To be confirmed in Unity. *Claude's proposals:* a whisper setting that shortens your
  reach; curtains and the stream that swallow voices; two far-apart marks where a whisper carries from
  one to the other; a listening pipe from the balcony to one nook. All of these are rules, not scenery,
  so they add nothing to draw.
- **Army and fleet pieces (owner):** true to Diplomacy, very simple tanks and ships, small enough to
  read the names. Built in `house.js`: about 250 triangles or fewer each, one colour each, on a thin pale foot.
- **Deaf old men (owner):** they may turn up in several baths, in bathing suits, moving slightly.
  Tested in `mockups/worlds/old-man-test`: one man is about 2,500 triangles in one draw, and breathing,
  blinking, looking round and tapping a foot are worked out in the vertex shader, so there are no bones
  and no script. Not yet measured on a Quest.
- **Station, the core idea (owner):** you sit above Europe in space and can always look down at it. The
  first proposal, a council room with a giant eye for a window, was **turned down** (2026-12-27); the space
  jacuzzi is "kind of fun".

**Second round (owner's notes later on 2026-12-27; rough pictures shown)**

- **The war on the real Europe** ("very funny"): the real land painted as the Diplomacy map, with the
  owners' colours, names, burning front lines, and giant tanks, ships and smoke in the same places as on
  the board. One extra picture plus a few thousand triangles (`house-source/war2.py`, `orbit.py`).
- **Station, three new directions to pick from** (`orbit.py`): **A, living room adrift:** a torn-off
  floor with sofas and lamps, no walls, and small islands (a bath, a telephone box, a bus stop) that float
  further away when locked. **B, night shift:** a shabby 1970s control office with seven clocks; lockable
  rooms would be a broom cupboard and a supply room. **C, cargo hold:** a freighter with its loading door
  open and the table on crane chains; freight containers are the lockable rooms.
- **Fleets dock (owner):** a fleet in a land province lies in the water on that province's own coast, never
  inland, joined to it by a small quay. All 42 coastal provinces have a place (`Core.docks` in `board.js`,
  worked out by `dock.py`). Still to do in the real game: separate places for the two coasts of
  Spain, Bulgaria and St Petersburg.

**The bigger villa, built 2026-12-27 on the owner's go-ahead** (`house.js`, `house_rooms.js`, `near.py`, `men.py`)

- One open room about 19 m across (it was about 12 m) on a shoulder of the mountain: table at normal
  height, high roof, balcony you can walk up to, conversation pit, bridge to a lookout, a long bench and a
  counter to lean on. The only solid piece is the hearth.
- **The hanging map** in front of the hearth is a live copy of the board, so nobody has to look down. The
  turn clock hangs above it.
- **Hanging bench instead of a chair (owner):** he expects being moved into a seat to cause motion sickness.
  The bench hangs at 80 cm, so you lean on it when standing. Nothing moves you.
- The planning shack, the garden, the grotto and the sky jacuzzi are the same three lockable rooms and
  garden as before, joined to the new room.
- **Pieces (owner):** the thin foot under a piece now has the player's colour, not white.
- **Grotto look (owner's pick, 2026-12-27): steam and candles.** Honey-coloured rock terraces round a milky hot pool, no benches.
  He says it fits the villa best; build it like the pictures and bring him options before changing the design.
- **Shack window:** the slats lie flat, so faces can be read, and a warm glow hides the room until you stand right in front of it (2026-12-27).
- **The old men (owner)** sit in the grotto in small swimming trunks, behind a "These men are deaf" sign. **Owner
  (2026-12-27): all players must see them do the same thing.** So in the real game one player's headset decides
  (whom they look at, when they nod) and the others follow. The mockup has only one viewer.
  - They slowly turn to you when you come in, go back to what they were doing, and look again now and then.
    The one in the red trunks never stops staring. Neither does the rubber duck.
  - One nods wisely at random moments.
  - They all look at the entrance when it locks.
  - One slowly shakes his head after a **betrayal**. *Claude's proposed rule:* two players talked behind the
    same lock, and then ordered pieces into the same province. The mockup only checks the grotto.
- **Parked idea, not built: the creeping man.** He picks one player and comes closer very slowly while nobody
  looks. The owner likes it, but it would distract from the subtler jokes: "if anything it should only happen
  very very very seldomly".
- Weight: see `STATUS.md`. The men are about 5,400 triangles together.

**Station (owner, 2026-12-27, later): on hold.** None of A, B or C won him over. He is unsure about board
pieces and names on the real Earth, and leans towards a real-looking Earth with Europe in big view and a
real-looking war that changes with the game. **Every world needs about the same number of lockable talking
rooms**, and has to stay comfortably under the triangle advice.

### Movement

- **Little animations when armies and fleets move, and when a fleet convoys an army**,
  so it is not just blocks and colors.

### Battles

- A simple **puff of smoke with battle sounds and some small explosions**.
- Ideally this reflects things like three armies attacking one, if that is not too hard.
- Since adjudication resolves everything at once, these can play together.

### Personal board view and order sheet

- A **summonable personal board view** and **order sheet**, as described in section 1.
- These **must work with hand tracking alone (no controllers)**, with **big tap targets**.
- Anything in the design that would really need controllers must be flagged (section 4).

### Sound

- An **end-of-round sound**.
- An **announcer voice**.
- Both original; nothing copyrighted.

### Priorities

- **Game mechanics come first; visuals and animation after the game works.**

---

## 3. What the engine already provides for this

So the Unity phase does not have to invent it:

| Design note | Engine support |
|---|---|
| Timer schedule (30, 30, then 15 minutes) | `GameFlow.SetMoveSchedule`, saved in the game archive |
| Submit toggle, early finish, auto-submit at zero | `GameFlow` stages and `SetSubmitted` |
| Host pause and resume | `GameFlow.Pause` / `Resume` |
| End-of-phase sound, short pause | `GameFlow.STAGE_ANNOUNCE` begins with a configurable lead-in (`announceLeadSeconds`); the world plays the sound when the stage begins |
| Announcement, one country at a time | `Announcement` lists every order grouped by country, in a fixed order, with the text to speak, the unit, and where the piece should travel |
| "Pieces move toward where they were ordered", conflicts visibly meet | Each announced order carries the *intended* destination, before any result is known; two units ordered to one place both get that place |
| Result shown afterwards | Each announced order also carries its outcome (moved, bounced, dislodged, cut), and the list of contested places with how many units went for each (for the battle puffs) |
| Ready-up | `GameFlow.STAGE_READY`, `SetReady` |
| Board view highlights | `OptionGenerator` lists every legal order for a unit |
| Secret order sheet | Commit-and-reveal exchange: `OrderSeal` (DECISIONS.md §18) |

---

## 4. Hand-tracking review: what might really need controllers

Flags on the notes above, to settle in the Unity phase with a headset on:

1. **"A button on the right hand" to summon the sheet.** With hand tracking there are
   no buttons. VRChat maps a few hand gestures to inputs, but worlds cannot define new
   gestures, and the system pinch is already used for the menu and for grabbing. Safer
   options that need no controller: a **wrist-mounted panel** that appears when you turn
   your palm toward your face (worlds can read hand bone positions), a floating button
   that follows the player at waist height, or physical "summon" plinths around the hall.
   Needs testing: palm-facing detection must not trigger while someone gestures in
   conversation.
2. **Tapping orders.** Poking flat buttons with a fingertip works with hand tracking, but
   tracking is jittery at arm's length and when one hand covers the other. Targets should
   be large (at least about 5 cm across, with gaps), need no double-taps, long presses,
   drags or scrolling, and give a clear click sound and colour change on each tap. The
   three-tap order sequence (unit, order type, target) fits this.
3. **Tapping provinces on a personal board view.** Small provinces are hard to hit with a
   fingertip. The order sheet should therefore work **by lists alone** (unit → order →
   target from a list of big buttons), with the board view as a display that highlights
   what the list selection means, not as the only way to choose a target.
4. **The submit toggle** must be hard to flip by accident (a hand brushing the panel):
   a large, separate switch with a clear on/off state, placed away from the order buttons.
5. **Moving around the hall and into private rooms.** VRChat's hand-tracking locomotion
   is limited (teleport-style gestures); a large hall with many rooms costs hand-tracking
   players more effort than controller players. Consider teleport pads or a "go to room"
   list on the wrist panel so nobody is slower to reach a private conversation.
6. **Text entry** (pasting a game code to resume) needs VRChat's keyboard, which is slow
   with hand tracking. The resume flow already avoids it: saves travel in each player's
   own VRChat storage and the world offers "Resume game?" (DECISIONS.md §8).
7. **Private sheet visibility.** "Only that player can see it" is done by showing the
   panel only on the owner's own device (it is never networked), which works the same
   with hands or controllers. The orders themselves stay on the owner's device until
   everyone is locked in (DECISIONS.md §18).

Nothing in the notes strictly requires controllers. Items 1 and 3 are the ones most
likely to need a redesign once tried with real hands.
