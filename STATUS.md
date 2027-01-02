# Status

*Last updated at the end of the third session (the "hard design" session). All five
tasks you set were worked through in order; what is finished, what is partly finished
and what is left is listed below. Everything is committed and on `main`.*

## Browser version (2026-12-27)

The owner wants Parley playable from a link on a Mac, PC, phone or headset, next to VRChat.
A first version works with simulated players: meet in the villa, voices by distance, whisper, moving
mouths, three lockable rooms, and the real game on the table with orders in a side panel.
Added later that day: a map that comes with you (above a hand in a headset, the E key at a keyboard) on which you
can give all your orders, so nobody has to leave VR; Machiavelli on the Italy board, chosen at the front door; and old men who do the
same for every player. Tested with simulated players and a headset emulator only.
Known flaw in an old test: `playtest.js valleys` fails when the dice murder a ruler and the rebellion breaks out in Redkeep. Seen in untouched code too.
Then: the seven country characters as the players' bodies, walking and looking where their player does, and the steam and candles
grotto. Never seen on a headset or phone; about 10,000 triangles for each character in view.
Then, for a first try on a real headset: a lighter look that a Quest gets by itself, and a one-minute speed test with one line to read
out (`/villa/?speed`). Needs an https address first; real speed on a headset is still unknown.
How it works, what is untested and what is missing: `docs/browser-villa.md`.
The Docker image is built and tested (three simulated players, saved games survive a restart).
The villa files no longer use the picture setting that probably stopped the page in the owner's browser.
It fits Railway's Free plan ($0; measured, not yet tried there), and games survive the server going to sleep.
**Waiting on the owner:** whether and where to host it (`docs/browser-villa.md`); he may not want an ongoing cost.
Then a first try with a friend, and one in his Quest's browser.

**2026-12-29, evening, on the demo page and, on the owner's yes (30 Dec, 00:14 UTC), on `main` (pull request 26):** gentler shapes on the classic table with bold three-letter codes no piece ever covers, water that is
clearly water, sharp live maps on all walls, a Close button on the folder, the lobby with one's own name, a lift one rides and a piano one plays in the 1900s airship, no seats at the big tables, a waterfall that always falls (DECISIONS.md 38 to 44).
**2026-12-30, on `main` on the owner's word ("build it and put it in and i'll decide what to take out"):** Leonardo's ship has rows of his screws outside and fourteen of his inventions inside; the viola organista is played by hand like the piano (DECISIONS.md 47).
**2027-01-02, comparison page only:** the ocean liner airship with a larger saloon, a partition to the map room, engine room, shower room, opera glasses (DECISIONS.md 59 and 60). **Waiting on the owner:** which partition, the stair to the shower room, lift, stern deck, kite, wallpaper, war table; his yes for the demo page and the main game.
**2027-01-01, on the demo page only:** the Iron Wheel's lookout casts off with who is in it, a bell brings visitors, and its telescope works (DECISIONS.md 55). **Waiting on the owner:** his verdict, and his yes for the main game.
Tested with simulated players only. **Waiting on the owner:** which inventions to take out. The organista is ready for the music player (`S.music`), not yet wired.
**2026-12-30, on branch `claude/project-thread-pzbi3j`, not on `main`:** the villa once more with the map laid into the floor of the hall, to walk on, with full names
(DECISIONS.md 49, `web/e2e/floor.js`). Simulated players only, never on a headset. **Waiting on the owner:** his verdict, floor or table; then the other boards and worlds.
Known gap: units that must retreat are shown in the folder only, not on the big table.
**On `main` since 2026-12-31 on the owner's word ("all that can go in", pull request 27):** the waterfall itself shows whether the grotto is locked: a sheer curtain when open, a heavy white fall when locked, with its sound (DECISIONS.md 45).
With it: a gramophone in the villa, the Iron Wheel and the 1900s airship, off to the side beside a bench, a sofa and two armchairs (DECISIONS.md 48). Heard only through measuring, never by a person; never touched in a real headset.
Music and hosting (checked by the sound thread against docs.railway.com/pricing/plans, 2026-12-30): all 130 records are about 1.1 GB in the server's image; Railway's Free plan allows 4 GB. Four players listening for four hours cost about $0.09 of the $5 a month. Every deploy fetches the records from archive.org again; if that fails, records are missing but the game runs.
Also: in every room that can be locked, those inside read the name and country of everybody who knocks (DECISIONS.md 50, with how visible each room is). Tested with simulated players only. Waiting on the owner: whether one room should hide who is inside.
Also: the codes on every table stay put and never fade when pieces move (DECISIONS.md 51).
Also: the players can put a broken game right without leaving it: go back a turn, or one of them corrects the board by hand, always on everybody's yes; only going back in fog of war (DECISIONS.md 46). Not yet in the VRChat version.
Being built by other threads: a gramophone in the 1901 worlds (own volume, one piece of music for the whole room) and Leonardo's viola organista on his ship.
**2027-01-01, on `main` on the owner's yes:** the orders are read aloud by the voice of God, each shown on the table as it is read, with longer silences after likely betrayals; then everything happens at once (DECISIONS.md 53). "Slowest" can be chosen in the folder under More. Machiavelli and the extra maps show the words without a voice.
With it, the end of a turn: the last minute is announced in every room, then up to 30 seconds to walk to the war table, then whoever is missing is set down there (DECISIONS.md 54). The order sheet says "to the coast of Norway" for fleets, and a faint made-up hiss in the rooms is gone.
Tested with simulated players, in Firefox and with a headset emulator; never on a real headset, and nobody has listened to the whole voice. Not in the VRChat version. **Waiting on the owner:** how it feels in a real game.
**Only on the demo page, on its own branch:** the Iron Wheel's new war table, large map and card clock, and the villa's map on the floor; they wait for his verdict.
**Waiting on the owner:** his verdict on the demo, and whether the folder's map should stay on true shapes.

**2026-12-31, same branch, for the demo page only:** the Iron Wheel with a great low war table (6.2 m since 2027-01-01, with small stairs at two corners to walk on it; full names printed into the map), a large live map on the back wall and a clock of falling cards (DECISIONS.md 52). The first table is one switch away. **Waiting on the owner:** how the table reads.
**2027-01-01, same branch, for the demo page only:** on every clock the season and the year now change by falling cards too, in the villa as well (DECISIONS.md 52). For the new airship a real war table with a hollow top is ready as a patch for the airship's branch; **waiting on the owner:** whether he likes it.

**2026-12-28, the owner's own design rules for the villa, built:** nothing floats in view; one hand gesture (or E) opens and closes one private
panel with the flat map and the order sheet; whispering by really whispering; everything by bare hands in a headset; sitting down at the
table, the fires and in the jacuzzi; a live flat map on a wall of all three small rooms; a one-minute guide for friends (`/villa/guide.html`).
Later the same day: the panel is a folder held at chest height that never covers a face, and the others see you holding it closed; the eight Machiavelli
powers have their own characters, with a sign besides their color; seats keep your own eye height and every move there happens in a moment of dark, so the
view is never dragged along; name tags are off until a player turns them on for themselves; a scrap of a whisper no longer slips across the room.
**Then, on the owner's request:** votes for five more minutes and for a pause, a clock that waits when a player drops, and carrying on as the same
player from another device with a short code, orders included (`DECISIONS.md` section 21). The villa is now one of several possible worlds (`docs/world-contract.md`).
To do: the same votes in the VRChat version.
**Speed and memory in every level, and the new sidecar (2027-01-02, demo page only):** DECISIONS.md 57 and 58. NOT solved: the picture still trailed behind the mouse for the owner, so the demo page is back on the version of 2026-12-28. Cause unknown; the newer version waits on its own page for his comparison.

**The ocean liner airship (2027-01-01, demo page only):** a fifth world the owner designed step by step (DECISIONS.md 56). **Waiting on him:** saloon wider or as it is, which wallpaper, the larger bath, and his yes before it goes into the main game. Never on a headset.
**Demo and three ships (same day):** `/villa/?demo`, or "Try it alone, with simulated players" at the front door: every world (villa, airship, Iron Wheel, Leonardo's flying
ship), both games, no friends needed. It is the real server running inside the browser, and also exists as a private page without any server.
**How many people fit (same day):** up to 24 can come in; 10 fit well, 17 run but are cramped (`docs/how-many-players.md`). No voice relay and no larger hall yet.
**Characters of your own (same day):** players choose their character at the front door; towels round the neck on dry ground; every Machiavelli piece carries a figure besides its color.
Tested with simulated players, not on a headset.
**Roomier airships (night of 28 Dec):** both ships were too cramped for the owner. Wider stairs, bridges and doors, furniture moved out of the way, a higher tent
roof over the stairs on Leonardo's ship, a wider silk hall, steps into both baths. Simulated players only.
**Free walking and real doors (same day, after the owner's first walk through the demo):** walls, edges and locked doors stop you, and one slides along them. No buttons to move: one walks through open doors, over bridges and up stairs, and the voice changes rooms at the threshold; at a locked door one knocks and is let in or not
(`villa/walk.js`). A simulated player walked through every room of all four worlds, also with headset controls (`web/e2e/walk.js`). Only the airship's roof lift still has a button.
**The owner's second round of notes (29 Dec):** large furniture stops you again, softly, and never holds a real step in a headset; one wades into every pool; sharp wall maps; no flickering
water at the grotto; THESE MEN ARE DEAF only inside, on a side wall; and a tour of all four worlds up close that found and mended the shack's door frame and corner, the bathhouse tiles, beams and
maps one could put one's head into (`DECISIONS.md` section 37). On the demo page and, on his yes, on `main` since 29 Dec (pull request 25). Never seen on a real headset.
**One evening (same day):** an optional last year, chosen at the front door, in the folder or on the plain web page: when it is over and nobody has won, most
centers wins and equals share; in Machiavelli most cities, then the fuller treasury (`Ruleset.CloseAtYear`, `web/e2e/evening.js`). Off by default; not yet in the VRChat
version, and a game resumed from a code or archive has no last year.
**Fog of war (same day):** an option at set-up, in every world; the server sends each player only what they may see (`docs/fog-of-war.md`).
**Clouds and drift on the airships (28 Dec, evening):** in the fog of war closed cloud lies over the real country wherever that player cannot see, and the country drifts by very slowly, with a button to stop it.
Checked by `web/e2e/veil.js`, never on a headset. Not in the Iron Wheel yet; how it could be is in `mockups/worlds/airship-source/README.md`.
**Open entrances on both ships (28 Dec, late):** no bar crosses a way in any more, both baskets have a real opening, every way in is at least 90 cm wide and visibly closed when locked. Checked by `web/e2e/doors.js`.
**Waiting on the owner:** the Railway sign-up (`docs/railway-steps.md`), and his verdict after walking around in the demo.
Tested: hardest possible turn on both boards, seven or eight simulated players with bad connections and dropouts, one WebKit player (Safari's
engine, not Safari itself). Unproven: real headsets, hands, voices, phones and networks. Details: `docs/browser-villa.md`.

**2026-12-29, names and pools:** the names on the table turn to whichever side you stand on, larger the farther away they are, on all four maps; in every pool one stands with the water at the chest, and nobody sits there
(DECISIONS.md, sections 39 and 40). On the demo page and on `main` (pull request 26). Then the lobby before the game (section 41):
all hear each other, the game suggests how to play with the people present, the host changes it or begins, the countries are drawn and called out. Also on `main`.

**2026-12-29, the board is easier to see on a screen:** at the main table you now look down and lean over it by yourself, in all four worlds, standing and seated; small windows get a smaller menu.
The tables are as high as before and headsets are untouched (DECISIONS.md, section 38). On the demo page and on `main` (pull request 26). Simulated players and a headset emulator only.

## Which maps are balanced (2026-12-28)

Tested with bots that look ahead, 1,600 games per map: `docs/map-balance.md`; repeat with `scripts/test-balance.sh`. The method is only partly right on
Classic (Italy too strong, Russia too weak, all gaps exaggerated), so maps are compared with Classic, not judged alone. Hundred is the most even real map;
Ancient Mediterranean and Modern are less even than Classic; World is not recommended. Fall of the American Empire is lopsided as published, but as even as
Classic for about ten years with the changed start (the one now in the game). Over full games the edges win slowly, less so when players turn on the leader;
fourteen other versions were tried and none was clearly better, so **that start stays**.
Not covered: Machiavelli and fog of war.

## Ancient Mediterranean in the villa (2026-12-28)

Five players (Rome, Carthage, Greece, Egypt, Persia) at the villa's table, beside Europe and Italy, and in the solo demo: big board, flat map, colors,
a figure on every piece, and characters the players choose. The 79 spaces touch exactly as the rules say, on both maps. The colors were compared through red-blind, green-blind and
blue-blind filters. The Python scripts that make it take one file of facts per map; the steps are in `docs/adding-a-map.md`.
Not aboard the ships yet, not in VRChat, and never seen in a real headset. Merged on his yes (2026-12-28). **Waiting on the owner:** his look at it.

## Fall of the American Empire in the villa (2026-12-28)

Ten players on 161 spaces, from Alaska to Peru, 34 of 58 centers to win. The borders carry its special rules (canals, Great Lakes, Mississippi, St Lawrence, two
land bridges), checked against webDiplomacy's own copy without a difference. The crowded parts (Florida, western Great Lakes, northeast, islands) are drawn
again, larger, on the empty Pacific, on the table and on the flat map. Two starts at the front door: ours, changed after the bot tests (Peru one unit
fewer; Texas, Cuba and Heartland one more), and the published one. Ours was more even in the bots' first ten years or so, and over a full game only when they turn on whoever is ahead (`docs/map-balance.md`).
No last year is suggested: the owner says people will play until they are done. Fog of war works. Whole ten-player games pass in the plain client.
Not aboard the ships, not in VRChat, never seen in a real headset, never played by people. Merged on his yes (2026-12-28). **Waiting on the owner:** his look at it.

## Flat order map (2026-12-28)

A drawn map for the carried panel and the walls of the small rooms, for Europe and Italy: `web/Parley.Web/wwwroot/villa/flatmap.js`, with
its shapes from `mockups/worlds/map-source/flat.py`. True shapes (the owner's pick), supply centers as stars, only provinces with a center take
a color (as on Backstabbr), your orders as arrows. The spaces that touch are exactly the neighbours in the rules, on both maps.
The big tables have matching star markers, placed by `map-source/stars.py`. Wired into the panel and the small rooms the same day; never seen in a real headset.
The panel and the map are dressed as a leather **campaign folder** (the owner's pick, 2026-12-28, the same in every world): everything about its look is
painted in code by `villa/folder.js`; the others see the closed folder, whose cover is always the same. The two looks not picked are in `mockups/panel-looks/`.

## Where things stand (2026-12-27)

**Everything finished so far is on `main`:** the Mac guide (PR #2), to-do items T0-T5 (#3), the Unity
scripts (#4), the networking review and its fixes (#6), the browser version (#5), and draw voting in VR.
Start any new work from `main`.

- **Networking review (T7): done.** `docs/network-review-2026-12-27.md`. The failing test seeds were flaws
  in the tests, not holes in the sealed orders (so T8/C7 is closed too). Eight real bugs were fixed, the worst a
  clock that broke on most VRChat server times.
- **Draw voting in VR: done, not tried in Unity.** A "Vote draw" button on the order panel; everybody sees
  "draw votes: 3 of 7". The game ends drawn when every player still in the game has voted in the same
  phase. A host cannot declare a draw alone: the other headsets raise an alarm and keep the game.
- **Panel repairs, found on the way:** "Leave my seat" did nothing; a watcher had no way to take over an
  absent player's seat; the lower buttons lay outside the clickable area.
- **Last test run:** 513 unit tests passed; 51 network scenarios x 200 seeds, 10,200 of 10,200 passed.
- **Unity scripts (T9): written, never run in Unity.** They compile only against stand-ins for the Unity
  types. What they do and lack: `docs/unity-scripts.md`.
- **Next, needs the owner:** open the project on the Mac (`docs/unity-setup.md` tests 0 and 1, then the
  scripts) and paste any errors back. On the first two-headset test, compare the server time on both
  (table in `docs/vrchat-sync-design.md`).

## World mockups (2026-12-25)

`mockups/worlds/` holds browser mockups of three rooms: the villa, the space station and a
palazzo for the Machiavelli variant, each with a sample game. They are for showing people
the idea, not VRChat worlds, and have not been run on a Quest. The owner calls them decent
as mockups and wants the real thing much more refined and fast enough for a Quest. The
Europe board in them is original and public-domain based, so it could replace the GPL board
picture. Ideas and room rules: `docs/vr-world-design.md` §2.
Plan for a Quest-ready villa: `docs/quest-villa-plan.md`. **The refined villa is built** (`mockups/worlds/house.js`, `house_rooms.js`): the war table,
a garden terrace with a fire, a grotto behind a waterfall, a floating sky jacuzzi and the planning
shack, above a lush, high valley like the surroundings of Rivendell (the owner dropped the fjord on
2026-12-26). That version was about 140,000 triangles; VRChat advises about 250,000 for a whole
world. It has not run on a Quest. The owner: "looks great!" (2026-12-27). A rough check in his Quest's
browser is still open. **New pieces** (simple tanks and ships) are on the link.
Fleets now dock on their province's coast.
**The villa's main room is rebuilt bigger and open (2026-12-27, his go-ahead)**, with the old men in the
grotto (`docs/vr-world-design.md` §2). Everything loaded is now about 150,000 triangles. **The space station
is on hold**: he wants to rethink its look. **Waiting on the owner:** his verdict on the new villa.
**The same villa now also takes the Machiavelli variant (2026-12-27):** the Italy board is redrawn in the villa's
flat style with borders that match the rules exactly (222 pairs), with horses, galleys, garrison towers and open coin
trays; about 171,000 triangles in all, not run on a Quest. Siege, famine and rebellion markers are still to do.
**The grotto is rebuilt in the look he picked, steam and candles (2026-12-27).** **The friends' video is recut (2026-12-27)** to his notes, with the
seven country characters (`mockups/hype`); and again the same day: they walk, one speaks at a time, and they wear trunks in the baths. **The same seven are in the villa
page** (`mockups/worlds/cast.js`, one `cast_<name>.json` each), about 219,000 triangles in all against VRChat's advice of 250,000. Next: a
"More levels" ending with the Iron Wheel and the airship.
The page is labelled "Diplomacy" for his friends and starts without outside files.
The first sketches of all worlds stay as options.


## Owner decisions and to-do list (2026-12-10; read this first)

*From a conversation with the owner after the networking session. No code changed in it;
these decisions override older text below where they conflict.*

**Design principle (owner):** Diplomacy is the talking and the relationships; the board
is only the skeleton. What matters is that the **current position is never lost** and
that the players can **set the board to whatever they agree on**. Old turns barely
matter. Proving that nobody cheated in turn 2 is not worth complexity. Write this into
DECISIONS.md as a new section.

**Owner's hardware:** an **M4 Mac mini** and a **Quest**. No Windows PC. So:
- Unity setup goes Mac-first: Unity 2022 (the version VRChat pins), likely the Intel
  editor under Rosetta, and **ALCOM** (community replacement for VRChat's Creator
  Companion) instead of VCC. Apple Silicon support for the World SDK is unconfirmed;
  treat "does it compile and upload from the Mac" as Test 0.
- VRChat itself does not run on a Mac: test with Unity's ClientSim, then private
  Android uploads joined from the Quest. Two-player tests need a friend.
- Fallback if the Mac fails: an hourly cloud Windows PC (AirGPU/Vagon/Paperspace,
  about $0.65-1.70/hr; ~$15-35 to reach a first playtest), monthly plan (Shadow) only
  for long design work.

**To do, in order:**
1. **Saves keep only the current position plus the two before it** (not the whole
   game). VR PlayerData saves become ~1 KB. The web client may keep full history.
2. **Fix D6 properly:** identify phases and resolutions by the position (checksum),
   never by `history.count` / `timeline.count`; with item 1 trimming happens every
   phase, so this is required. Start from `docs/wip/net-trimming-wip.patch` and its
   noted problems. Re-run the 200-seed suite.
3. **Current game code always visible:** a wall panel in VR and a line in the web
   client, so anyone can photograph it.
4. **VR loads a pasted game code** (`NetNode` only loads archives now; engine has
   `GameFlow.LoadCode`). Add a scenario test in `VrSim`.
5. **Agreed board setup:** host loads a code or a hand-edited position (board editor in
   the **web client** only, about a day); everyone sees a summary of what changed;
   play starts when everyone presses Ready.
6. **Rewrite `docs/unity-setup.md` for the Mac** (ALCOM, Rosetta, Quest uploads,
   ClientSim) with a short cloud-Windows section; add the missing `NetNode.cs` to its
   list of engine files.
7. **Code review of the networking** (separate session, `/code-review`), after 1-5.
8. C7 (slow former hub lags ~2 min after "host here"): low priority, harmless.
9. Then step 2 below: Unity scene scripts for the bare-bones world.

**Art:** owner's candidate terrain model is noted in `docs/vr-world-design.md` §2 (check
licence, extent beyond Europe, Quest budget). Graphics come after a first playtest and
are optional polish.

**Progress (2026-12-18, merged 2026-12-27):**
T0-T5 are DONE and tested without Unity or any account: T0 DECISIONS §30; T1 VR saves keep
the current position plus two before it (~0.6 KB after 12 game years, was ~9 KB; the web
client keeps full history); T2 phases and resolutions identified by the position, never by
history length (200-seed suite: 7,790 of 7,800 passed; the 10 failures are C7 x4, E7 x2,
C1 seed 50, E5 x2 and are the same kind as before (C7 = T8), see DECISIONS §29); T3 current
code always visible (web line with Copy, `NetNode.WallCode()` for the wall panel); T4
`NetNode.HostLoadCode` (VR loads a pasted code); T5 setup summary (`PositionDiff`), loaded
games wait in the Ready stage, web board editor (`web/Parley.Web/BoardEdit.cs`, host button
"Edit the board"). Limits: VR roll-back goes back at most two phases; the editor handles
Orders and Builds phases, not Purse and Dagger boards; the Unity scene must wire
`PositionDiff` (see `tools/Parley.Tools/Game.cs`). T6-T9 followed on
2026-12-27; see "Where things stand" at the top.

**Still open for the owner:** pausing rule (DECISIONS §21); delete the `initial-engine`
branch on GitHub.

## Handoff (networking session)

*Updated at the end of the networking session (step 1 of the plan below). The owner's
goal: a **minimum VR world for the classic board**, so friends can playtest in VRChat.*

**State:** `main` builds; all tests pass (`dotnet test`; the scenario tests need
`./scripts/fetch-reference-maps.sh` once for the classic board, else they fall back to
`ring7`). Rules engine proven (DATC 165/165; Python engine and godip agree). The web
client plays the full turn flow. Nothing exists in Unity yet.

**Step 1 is done: networking + simulated VRChat.**

- `engine/Parley.Engine/NetNode.cs`: one headset's networking, engine subset (checked by
  `UdonSubsetTests`), no VRChat calls. Inputs: `Step(serverMs)`, `OnReceive(object, text)`,
  `OnOwner`, `OnPlayerJoined/Left`, `OnPlayerData`, `OnSaveResult`, local actions
  (`SetSheet`, `SubmitOn/Off`, `PressReady`, `RequestSeat`, `HostStart/Pause/Resume/
  ForceNext/Load/RollBack`, `HostHere`). Outputs: `outId/outText` (objects to write),
  `ownWant` (ownership requests), `saveOut` (PlayerData), `alarms`, `heard` (other
  devices' alarms), `notices`, `ComputeOffers` (resume offers).
- `tools/Parley.Tools/VrSim.cs`: the simulated VRChat ("harness"), with the spec's
  invariants checked continuously (agreement, engine truth, secrecy spy, liveness, no
  silent loss, saves, alarms). Bad devices are scripted per test (`Script`,
  `OutFilter`, `ForceOwner`).
- `tests/Parley.Tests/NetScenarioTests.cs`: **every scenario of the spec passes: A1-A7,
  B1-B7 (B6 inside D1), C1-C8, D1-D8, E1-E8, F1-F3.** 3 seeds each in a normal
  `dotnet test`; `PARLEY_NET_SEEDS=200 dotnet test --filter NetScenario` runs the spec's
  200 (see the result line below).
- Design changes and accepted limits: **DECISIONS §29** (read it). Bugs the simulation
  found and fixed: archive order text differed between a hub that started a game and a
  device that loaded it; pages broke the bandwidth budget; a demoted hub followed its own
  stale copy; a hub dropped a sheet opened by a player who then left; devices skipped the
  announcement when the record arrived after the hub state.
- The fake VRChat includes the gotchas another session found by web search (recorded in
  `docs/vrchat-sync-design.md`): 4 KB/s budget, late joiners missing initial values,
  missing ownership events, delayed ownership acknowledgement, stale owner overwrites.
- Measured (seven players): at most ~3.3 KB/s per device over five seconds (budget
  4 KB/s), single seconds up to ~8 KB; largest send ~5.4 KB (`hubrec`); save ~19 KB after
  12 game years; a 36,000-character archive is published to all devices at the hub's pace.
- Not done, on purpose: the other session also asked this one to start the review
  session itself. Starting sessions was not in the owner's instructions to this session,
  so it was left for the owner or the scheduled manager.

**200-seed run** (`PARLEY_NET_SEEDS=200`, 39 scenarios, 7,800 runs, ~27 min): 7,791
passed on the build of commit 2348f54. The 9 failures and what happened to them:

- B5 seed 158 (false "closed while still writing" on a device that rejoined during the
  phase): **fixed**; B3, B5 and E2 now pass all 200 seeds.
- C7 seeds 59, 84, 187 (after "host here", the slow former hub lags the new hub by about
  two minutes before catching up): **open**. Storing pages and records that arrive while
  a device still believes it is hub changed which seeds fail (now 4, 39, 73, 175) but did
  not cure it. Reproduce: `PARLEY_NET_SEEDS=4 dotnet test --filter NetScenarioTests.C7`.
  Suspects: the epoch tie when the new hub never received the old hub's epoch, and the
  slow device's late view of the owner.
- D6 seeds 25, 124: **open, and bigger than it looked.** Once the archive is trimmed of
  old *positions* (only after ~40,000 characters, i.e. very long games; D6 forces it with
  a 4,000-character budget), `history.count` stops growing, so (a) `NetNode.PhaseId()`
  (`timeline.count`) repeats from phase to phase, (b) the hub's "did I resolve?" test
  (`count == preCount + 1`) fails and no records are published, so checkers fall back to
  unchecked catch-up, and (c) the harness's own resolution detection misses them. D6
  passes today only because it does not demand much progress after the resume. An
  unfinished fix (phase id with the position's checksum, resolution = newest position
  changed, records matched by position) is in `docs/wip/net-trimming-wip.patch`; with it,
  checkers sometimes trim one position less than the hub and lag (cause not found), and
  C7 seed 4 got worse, so it was not applied. Fix this before anyone plays a long game.

**Next:** a separate Opus session reviews the networking (`/code-review`), starting with
the two open items above; then step 2.

**Next steps after that, in order, with the model each needs:**

2. **Unity-side scene scripts** for the minimum world (Sonnet): a dumb adapter that feeds
   `NetNode` from VRChat (one synced string per object, see DECISIONS §29), flat board,
   list-based order sheet with big tap targets, submit toggle, Ready, clock,
   announcement as text. See `docs/vr-world-design.md` §4 for hand-tracking limits.
3. **`docs/unity-setup.md`** exists (added by another session); check it against the
   adapter once written.
4. **Owner, on their own computer:** open in Unity, compile, fix errors with a Sonnet
   session (escalate a stuck Udon problem to Opus); measure speed on a Quest; check the
   table at the end of `docs/vrchat-sync-design.md`.
5. Private upload; playtest with friends. Visuals afterwards.

**Out of scope for now:** Renaissance ruleset, fog of war, more variants, 1900.

**Open for the owner:** pausing rule (DECISIONS §21); delete the `initial-engine` branch
on GitHub by hand.

---

## Read this first

1. **The engine now has pluggable rulesets.** The standard game is one module; nothing
   about standard play changed (old and new engine give byte-for-byte identical
   answers on 20,000 situations and 400 whole games; DATC 165/165; old saves load).
2. **The tamper-proof orders were attacked on paper and in tests, and hardened.** Seven
   real weaknesses were found and fixed; one cannot be fixed without a referee (a
   player can refuse to open their sheet after seeing the others': their units hold,
   it is announced and counted). Plain-language write-up:
   `docs/secret-orders-and-dice.md`.
3. **There are fair dice.** Built from every player's sealed secret; the host cannot
   steer or predict them; anyone can re-check every roll from the saved game.
4. **The Renaissance game is playable**, under the name **"Purse and Dagger"**
   (the original's name is a trademark; tell me if you want another). Money, loans,
   bribes, garrisons, sieges, rebellions, assassins, famine, plague. Run
   `./scripts/fetch-reference-maps.sh` and pick the map "Italy 1454" in the web
   client. It is drawn as dots and lines: there is no board picture.
5. **Please read `docs/machiavelli-rulings.md` if you know the game.** There is no
   second implementation to check against, so the rulings are my reading of the
   e-mail judges' rules. Five of them differ on purpose (dice timing, automatic
   upkeep, public expenses and treasuries, rebellions take a full campaign). They are
   marked **(differs)**.
6. **Fog of War:** real hidden information is not possible inside VRChat without a
   referee machine. Recommendation and options in `docs/fog-of-war.md`. The engine
   rule for "who sees what" is built; nothing else is.
7. **VRChat sync design** is written (`docs/vrchat-sync-design.md`) but rests on my
   memory of VRChat's documentation, which was unreachable. Its last section lists
   what to verify first in Unity.
8. Still open from before: delete the old `initial-engine` branch on GitHub by hand;
   how pausing should work (DECISIONS §21).

## The five tasks

| Task | State | Where |
|---|---|---|
| 1. Pluggable rules | **Done, tested** | `Ruleset.cs`, `StandardRules.cs`, shared `Adjudicator.cs`; calendar and cities come from the map file; DECISIONS §23; `RulesetTests` |
| 2. Harden secret orders; fair dice | **Done, tested** | `OrderSeal.cs`, `Dice.cs`, `GameFlow` (run names, reveal floor, `LiveState`, `VerifyLast`); `docs/secret-orders-and-dice.md`; DECISIONS §24, §25; `AdversaryTests` |
| 3. Renaissance ruleset | **Done, tested**, with listed simplifications | `PurseRules.cs`; importer `parley import-njudge-mach`; `docs/machiavelli-rulings.md`; DECISIONS §26; `PurseTests` (38 cases), `parley purse-sim`; web client and browser playtest |
| 4. Fog of War | **Design done; engine rule built; no fog game mode yet** | `docs/fog-of-war.md`; `Visibility.cs`; DECISIONS §27 |
| 5. VRChat sync and recovery | **Design done** (unverified against VRChat's docs) | `docs/vrchat-sync-design.md`; DECISIONS §28 |

## How it was tested

| What | Result |
|---|---|
| `dotnet test` | 354 tests pass |
| DATC v3.0 | 165 of 165 |
| Old engine against new, same inputs | Identical output on 20,000 situations and 400 whole games |
| Python `diplomacy` engine | 19,986 of 20,000 situations identical; the 14 others are rule-edition differences (DECISIONS §7); 400 games, no unexplained difference |
| godip | 400 games, no unexplained difference |
| Sealed orders under attack | `AdversaryTests`: one test per attack (replay, host cutting the reveal short, seat hand-over, weak salts, forged hand-over, lying host, withholding) |
| SHA-256 | NIST vectors including the million-letter message; every block-boundary length against the standard library |
| Renaissance ruleset | 38 hand-written cases; random play: tens of thousands of phases on two boards with no impossible position, every position surviving its game code, and exact replay from the archive including dice |
| Browser playtest (`node web/e2e/playtest.js standard ring5 valleys`) | 123 checks, none failed: the earlier whole-game tests, plus a year of the Renaissance ruleset through the page (loan, bribe, assassination attempt on shared dice, conversions by tapping, a server restart in mid-campaign) |

Not re-run this session: the browser playtest on Modern and Ancient Mediterranean
(they use the same code paths as the classic board).

## Left to do (for any model or person)

Renaissance ruleset:

- [ ] A human who knows the game reads `docs/machiavelli-rulings.md`.
- [ ] Simplified on purpose, listed there: straits (no permission order, convoys not
      blocked), no fortresses, no per-power limits on special units, one unclear
      strength-2 siege rule left out.
- [ ] Web client: no way yet to choose the options (famine, plague, loans, assassins,
      special units, adjacency) when creating a game; the board's defaults are used.
      `PurseRules.startOptions` is the switch. Special units cannot be built from the page.
- [ ] Web client: the Italy board has no picture; a hand-made layout (`xy` lines) would
      make it far more readable than the automatic one.
- [ ] Bots for it are random only (test equipment).

Fog of War:

- [ ] Web judge fog mode: filter `Views.State` and `Views.HistoryEntry` through
      `Visibility`, add a game setting, withhold code and archive from players, publish
      everything at the end for the audit. About a day.

Sealed orders:

- [ ] "Escrow shares" (so that the other players can open the sheet of someone who
      dropped) if VRChat's owner-targeted events prove private. See the write-up.

Carried over from before: 1900 variant; godip variants; variants that start with a
build phase; a human playtest of the web client; the Unity phase itself.

## Notes for whoever continues

- **Adding a ruleset:** write a module shaped like `StandardRules.cs` or `PurseRules.cs`,
  add a `KIND_` and one line per method in `Ruleset.cs`, wire it in
  `tools/Parley.Tools/Game.cs`. Extra state goes into `BoardState.ext`, `unitFlag`,
  `provFlag` and is saved in game codes automatically when the map has a `rules` line.
- **Dice:** ask `Dice.Roll(sides, label)` with a label unique within the phase. Only use
  dice in a phase where `UsesDice` is true, and only in phases where every player has
  something to lose (see DECISIONS §25).
- **A walled city is an extra province entry** (type `CITY`, index at or above
  `map.landCount`). Loops meant for real provinces should stop at `landCount`.
- `GameFlow.Init` now takes the ruleset and the dice; `tools/Parley.Tools/Game.cs` shows
  the wiring. The archive keeps each dice phase's seed after the sheets
  (`GameHistory.OrdersAt`, `SeedAt`).
- Reference material for the Renaissance rules is fetched into `third_party/njudge/`
  (rules text included, for reading; not committed).
- Web server: `PARLEY_MAPS` adds map folders (the playtest uses it for `tests/purse`);
  `PLAYTEST_SERVER_LOG=<file>` keeps the server's output during a playtest.
- This session ran on a branch (`claude/youthful-pasteur-9satoz`) that was
  fast-forwarded to `main` after each verified step; no other session was active.

---

## Status at the end of the second session (kept for reference)

### Read this first (second session)

1. **The classic board is now the default map.** Run `./scripts/fetch-reference-maps.sh`
   once; it downloads the map and its picture from the open-source Python `diplomacy`
   package and installs them. Step by step: README, "Getting the classic map working".
   Nothing downloaded is committed; licences in THIRD_PARTY.md.
2. **The turn flow is your design**: timer schedule (30, 30, then 15 minutes), private
   order sheet, submit toggle, early finish, automatic hand-in at zero, host pause,
   end-of-round sound, announcement country by country, instant adjudication, ready-up.
   Built in the engine and playable in the web client.
3. **Secret orders are tamper-proof.** Sheets never leave a player's device until every
   sheet is sealed (SHA-256 commit and reveal). The web server cannot see orders early either.
4. **One thing for you to do by hand:** delete the old `initial-engine` branch on GitHub
   (Branches page, bin icon). It is fully merged into `main`; this session was not
   allowed to delete branches.
5. **One open question:** how pausing should work in the end (DECISIONS §21).
6. **Variants:** research and shortlist in `docs/variants-research.md`. Ten community
   variants with pictures now install from jDip. 1900 could not be fetched from here.

### Done and tested (second session)

| Piece | State | How it is tested |
|---|---|---|
| Map format, any map / any player count | Done | 11 generated maps and 14 imported community maps; 2 to 70 powers |
| Rules engine | Done | **DATC v3.0: all 164 cases pass.** Cross-checked against the Python engine on 20,000 random movement situations (DECISIONS §7) |
| Map importer (DPjudge `.map`) | Done | All 14 reference maps convert, load and play |
| Map importer (jDip variant packs, with pictures) | Done | jDip's Standard converts to exactly the DPjudge board; 10 variants installed and played by bots (`JdipTests`) |
| Cross-checks against other engines, all phase types | Done | Whole games replayed in the Python engine and in godip: 400 games, ~15,000 phases each; only documented rule-edition differences (DECISIONS §7) |
| Dockerfile | Built and run | Serves 23 maps with the classic board as default |
| Classic board picture in the web client | Done | `parley import-svg` matches the picture to the map; classic, Modern, Ancient Mediterranean all match 100%; test checks coverage and that no unsafe markup survives |
| Game codes and full-history archive | Done | Round-trip, damage detection; archive now stores the timer schedule |
| Legal-option generation | Done | "Options offered = orders the referee accepts", thousands of orders, 4 maps |
| Turn flow (schedule, submit toggle, early finish, auto hand-in, pause, announcement, ready-up) | Done | `TurnFlowTests`: 21 scenarios including every sealed-order edge case |
| Sealed orders (`OrderSeal`, SHA-256 in the UdonSharp subset) | Done | Test vectors; matches .NET SHA-256 on 200+ inputs; cheating attempts refused |
| Announcement data (orders by country, intended moves, results, battles) | Done | Movement, retreat and build phases |
| Web client on the new flow | Working | `web/e2e/playtest.js`: whole multi-player games through the page (details below) |
| UdonSharp-subset guard | Done | Covers the new engine files too |

Test count then: 280.

### Automated playtest (`web/e2e/playtest.js`)

Plays through the web page with one browser per player plus one API-only "cheating"
client, per map: ready-up; timer running out with partial sheets; early finish; submit
toggled on/off; host pause and resume; a player dropping (units hold) and rejoining by
personal link; a client trying to open different orders than it sealed (refused);
secrecy of everything the server sends and stores; the host dropping (host role moves
on); roll-back; resume from a game code; the server losing the game and a browser
resuming it from its own copy; random play through retreats and builds.

Results: **classic board, Modern, Ancient Mediterranean and Ring of 5 pass every check**
(152 checks in the last full run, about 20 minutes). An earlier intermittent timeout on
the 10-power maps was a race in the test itself (it sometimes started waiting after the
phase had already ended), now fixed. Timeouts print the page's state if one ever recurs.

### Decisions you made in the second session (recorded in DECISIONS.md)

Classic map default, fetched at setup (§2); resume and roll-back host only, every client
keeps the save (§8); tamper-proof orders (§10, §18); newest DATC convoy ruling (§7);
name stays "Parley" (§1); contributor terms not needed yet (§14); Ring maps are test
maps only (§12).

### Next steps as they stood then

- [x] Step 0: build and tests pass. Branch deletion blocked (see above).
- [x] Classic map data and art, default in the web client, README steps, THIRD_PARTY.md.
- [x] Turn flow and tamper-proof orders (engine and web client).
- [x] VR design notes: `docs/vr-world-design.md`.
- [x] Automated playtesting through the web client (`web/e2e/playtest.js`).
- [x] Variant research (`docs/variants-research.md`); jDip importer (10 variants with pictures).
- [x] Cross-checks against the Python engine and godip, all phase types.
- [x] Dockerfile built and run.

Left for next time:

- [ ] 1900: fetch DPjudge's `1900.map` at setup (GitHub was unreachable here) and check
      what its special rule needs.
- [ ] godip variants (Cold War, Western World 901, Youngstown Redux, ...): a Go exporter
      at setup plus a picture matcher for godip's SVG layout (docs/variants-research.md).
- [ ] Variants that start with a build phase (Chaos).
- [ ] Human playtest of the web client.

Unity/VRChat phase (unchanged; see docs/vr-world-design.md for the owner's design):

- [ ] Import the engine into Unity with the VRChat SDK; get it compiling under UdonSharp;
      confirm that hand-written SHA-256 runs (DECISIONS §18); measure speed on Quest.
- [ ] Board, order sheet with hand tracking, clock, announcer, network sync of seals, PlayerData saves.

### Notes for whoever continues this (human or another model)

- The engine must stay inside the subset listed in DECISIONS §3. `UdonSubsetTests` will
  tell you when you step outside. Put anything fancy in `tools/`.
- Engine classes are never created with `new` inside the engine: in Unity they are
  components wired in the scene. `tools/Parley.Tools/Game.cs` shows the wiring
  (GameFlow now also needs an `OrderSeal` and an `Announcement`).
- `tools/Parley.Tools/SealedDevice.cs` plays one well-behaved device in sealed-order tests.
- Game codes must stay canonical. Run `parley sim` on a few maps after touching the
  adjudicator or codec.
- If the code or archive format changes incompatibly, bump `P1` / `PA1`.
- The fetched maps and pictures in `third_party/` and `maps-local/` are other people's
  work; never commit them (git ignores both folders).
- Web server for testing: `PARLEY_DATA` (save folder), `PARLEY_URL`, `PARLEY_AWAY_SECONDS`
  (how fast a silent browser counts as away; set low in automated tests).
