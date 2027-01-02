# Decisions

Every judgement call made while you were away, in plain language: what I chose, why,
and what else I considered. Anything marked **YOUR CALL** is worth a look; none of it
blocks further work.

---

## 1. Working title: "Parley" (owner: keep it)

A parley is a talk between enemies under truce, which is what the side rooms are for.
It is short and easy to say in voice chat. **The owner decided the working title stays
"Parley".** It appears in the folder names, the code namespace (`Parley.Engine`) and the
`.pmap` file extension. Before publishing, a trademark search is still sensible:
"Parley" is a common word and other products use it.

## 2. The classic board is the default map, fetched at setup time (owner's decision)

**Owner's decision (second session):** the classic board must be the default map,
because the theme is part of why people play. It is not authored or drawn here; it is
taken at setup time from existing open-source fan projects, the same way the rule tests
already got their data. The owner accepts the low risk of using fan-distributed maps for now.

How it works:

- `scripts/fetch-reference-maps.sh` downloads the Python `diplomacy` package from PyPI,
  copies its DPjudge-format map files and its board pictures (SVG) into `third_party/`,
  converts the classic board (plus Modern and Ancient Mediterranean, which also have
  pictures) into `maps-local/*.pmap`, and matches each picture to the map province by
  province into `maps-local/*.art.json` (decision 17).
- The web client loads everything in `maps-local/` and preselects "Standard" when it is
  there. Without the script, only the generated Ring test maps are offered.
- Nothing downloaded or converted is committed. Licence status of each source:
  `THIRD_PARTY.md`.
- The Ring maps (decision 12) are kept as **test maps only**, not launch maps.

*Earlier position (first session), kept for the record:* I had declined to write out the
classic board myself, and still do not author or draw it; the fetch-at-setup approach
uses other people's existing published files instead.

What remains open: publishing a VRChat world containing the classic picture would
redistribute GPL artwork (THIRD_PARTY.md suggests options). The 1900 variant: see
`docs/variants-research.md` (when written).

## 3. Engine architecture: one codebase, written in the UdonSharp subset

The rules engine lives in `engine/Parley.Engine` as plain C# files that are meant to be
copied unchanged into the Unity project. Outside Unity they compile as an ordinary .NET
library, which is how the tests, simulator and web server use them.

How that works: each engine class derives from `UdonSharpBehaviour`. Outside Unity a
one-line stand-in for that class (`Shim/UdonSharpBehaviour.cs`, not copied to Unity)
makes them ordinary classes.

Rules I held the engine to (a test, `UdonSubsetTests`, enforces them by reading the
source):

- no generics or generic collections, no LINQ, no lambdas or delegates
- no try/catch/throw (errors are reported through an `error` text field and a `false` result)
- no interfaces, structs, enums, properties, static members, constructors, `ref`/`out`
- no recursion (the adjudicator and the convoy search use loops and explicit stacks)
- no `new` of engine classes (in Unity they are components wired together in the scene)
- only `int`, `bool`, `string`, `char`, `float` and flat arrays of them
- no reliance on integer overflow; no `foreach`; no string interpolation

This is stricter than current UdonSharp needs (it now supports enums, properties,
static methods and more), deliberately: the fewer features used, the fewer surprises on
the first import.

**What I could not verify.** VRChat's documentation sites were blocked from the machine
I ran on, so the UdonSharp facts come from web-search summaries and my own knowledge,
not from reading the current docs page by page, and I had no Unity to compile with.
Expect a short round of small fixes at first import (most likely candidates: a string
method that Udon does not expose). I kept such calls to a handful: `Split`, `Substring`,
`IndexOf`, `LastIndexOf`, `Trim`, `ToLower`, `Replace`, `ToString`.

*Alternatives considered:*
- **Write normal C# and translate to UdonSharp later.** Rejected: two versions drift,
  and the DATC result would not apply to the one that ships.
- **Wait for Soba** (VRChat's planned successor to Udon, with fuller C#). As of the
  August 2026 developer update it is still heading for a closed beta, may launch slower
  than Udon, and will not have generics at first. Not something to plan around; code in
  this subset should port to it easily.
- **Run the rules on a web server and have the world talk to it.** Rejected: VRChat
  worlds can download text but cannot send data out, so orders could not reach a server.

**Speed on Quest.** Udon runs very roughly several hundred times slower than normal C#.
Measured here: resolving a phase takes about 25 microseconds on the classic-size board
and about 100 microseconds with 17 powers. That suggests tens of milliseconds on Quest:
noticeable as a single hitch, not a freeze. Loading and parsing a map text at start-up
is the heavier job and may need spreading over several frames for the largest maps.
This must be measured in a real world; it is listed in STATUS.md as the first thing to
check in the Unity phase.

## 4. Map format: `.pmap`, a line-based text file

One file per map, readable and writable by hand, parsed by the engine itself with the
simplest possible string handling (so the VRChat world can load maps as text assets or
download them). It defines powers, provinces (inland / coastal / sea), named coasts,
who-can-move-where separately for armies and fleets, supply centres, home centres,
starting units, start year, victory target, build rule, and optional layout (label
position and outline per province) for boards and clients.

Nothing in the engine knows any map. Player count is the number of `power` lines.
Tested from 2 to 70 powers.

Each map gets a six-letter fingerprint computed from everything that affects the rules.
Game codes carry it, so a code cannot be loaded onto a map that has since changed.

*Alternatives:* JSON (VRChat has a JSON reader, but it produces generic containers that
are slow and clumsy in Udon); reusing a community format directly (decision 5 explains
why I import those instead).

Limits: 1900 places per map, links are two-way (a few exotic variants have one-way
links; not supported), no special rules beyond "build in any owned centre".

## 5. Importer: the DPjudge `.map` format first

I looked at the formats you listed:

| Source | Format | Verdict |
|---|---|---|
| DPjudge, and the Python `diplomacy` package | plain-text `.map` files | **Implemented.** Simple, documented, hundreds of variants exist in it, and the Python package ships 14 ready-made. |
| jDip | XML (provinces + adjacency + variant definition) | Good second importer: many classic-era variants. Not done yet. |
| webDiplomacy / vDiplomacy | PHP install scripts that fill a database, plus images | Largest variant library (vDiplomacy has 100+), but each map is program code, not data. Would need a small PHP-reading converter. Not done. |
| godip | maps written as Go source code | Would need to run Go to export. Lowest priority. |

The importer handles included base maps, unplayed and non-player powers, the
build-anywhere rule, impassable areas, and the format's letter-case conventions for
army-only and fleet-only links. All 14 maps in the reference package convert, load and
play through bot games (tests `MapTests.ReferenceMapsImport` and
`SimulationTests.ImportedMaps`).

Not carried over: variant-specific special rules other than build-anywhere (a warning is
printed), standing neutral armies, and visual layout (that format has none; the web
client lays imported maps out automatically, and the VR board will need positions added).

**Licences of third-party maps: check each one before putting it in a public world.**
Most community variants were made by hobbyists without any stated licence. The 14 in
the reference package are distributed inside an AGPL-3.0 project. Nothing imported is
committed here.

## 6. Rule interpretations

Where rulebooks differ, the engine follows the preference stated by the DATC's author
in version 3.0 (which matches the current 2023 rulebook in most places):

- A convoy with several possible routes fails only if every route is broken.
- Convoy paradoxes are settled by the Szykman rule (the convoy in the paradox fails).
- An army moving to a neighbouring province goes by sea only if the player says "via
  convoy" or orders one of their own fleets to convoy it. If it goes by sea and the
  convoy fails, it does not fall back to walking.
- A unit dislodged by a convoyed army may retreat to where that army came from.
- An impossible order (a fleet to an inland province, an army to somewhere no chain of
  fleets could reach) is void: the unit holds and can be supported in place.
- Too many build or disband orders: taken in order, the surplus ignored.
- A power that fails to disband loses the unit farthest from any centre it owns,
  counting steps over land and sea alike; fleets go before armies, then alphabetical
  order (the 2023 rule).
- Victory: the first power to hold the map's target number of centres (default: more
  than half) with more than anyone else.

The order panel only offers legal orders, so most "badly written order" questions cannot
arise in VR. The text parser used by tests and the web client applies the DATC's lenient
preferences (a missing coast is filled in when only one is possible, and so on).

## 7. How orders are resolved

The adjudicator uses the "decisions on partial information" method from chapter 5 of
the DATC: every order has a few yes/no questions (did the move succeed, was the support
cut, was the unit dislodged, did the convoy get through), each answered as soon as the
answers it depends on allow. If the remaining questions all wait on each other, the
engine finds a group of orders that depends on nothing outside itself and applies the
standard fallback: a convoy paradox fails the convoy; a ring of moves all succeed.

I wrote it from the DATC text. No code from jDip, godip, webDiplomacy, pydip or the
Python `diplomacy` package was copied (several are GPL/AGPL, which could not be mixed
into MPL code). The Python package's map files are used as test input only.

Result: **all 164 DATC v3.0 test cases pass** (165 checks: one case describes two
situations). The DATC's own licence allows its chapter 6 test cases to be copied, so
they are in `tests/datc/`.

**Second opinion.** Passing a test suite I encoded myself is not proof, so I also
compared the engine with an independent one: 20,000 random situations on the classic
reference board (positions from bot games; half sensible orders, half wild) were
resolved by both Parley and the open-source Python `diplomacy` package, run as a
separate program. **19,988 gave identical results. The other 12 are all one known
difference between rulebook editions**: when an army is sent to a neighbouring province
and its own power also orders a fleet to convoy it, Parley (following DATC 3.0 and the
2023 rulebook wording) uses the convoy and the army stays put if the convoy fails; the
other engine follows the older preference and lets it walk instead. No other
disagreement was found. Re-run with `parley crosscheck-export` and
`scripts/crosscheck.py`.

**Second session: whole games, every phase type, two more engines.** `parley
crosscheck-games` writes whole bot games (movement, retreats, builds, forced disbands,
solo victories). Each game is replayed from the start in another engine and the position,
dislodged units, centres and next phase are compared after every phase.

| Engine | Games | Phases | Movement | Retreats | Builds/disbands |
|---|---|---|---|---|---|
| Python `diplomacy` (`scripts/crosscheck_games.py`) | 400 | 14,896 | 8,299 / 8,306 | 2,525 / 2,525 | 3,880 / 4,065 |
| godip, the Diplicity engine (`tools/crosscheck-godip`) | 400 | 14,928 | 8,315 / 8,323 | 2,526 / 2,526 | 3,895 / 4,079 |

Every difference was examined:

- **Forced disbands** (all build/disband differences): when a power fails to order
  enough disbands, the rules pick the unit. Parley follows the 2023 rule (farthest from
  home, fleets first); both other engines use older rules. Unit counts and centres agree;
  only the choice of unit differs. In the half of the games where every disband is
  ordered explicitly, builds and disbands match **exactly** in both engines.
- **Convoy to a neighbouring province** (7 and 8 movement phases): the known
  rule-edition difference above.
- **One godip case** (1 phase in 14,928): a head-to-head battle where one move is
  supported by the owner of the unit it attacks. Parley bounces both units, which is what
  the DATC's definitions give (section 5: a move's *defend strength* counts all its
  supports; only the attack on the supporter's own unit leaves that support out; see also
  DATC 6.E.3 and 6.E.12). godip lets the other unit through. I believe this is a godip
  deviation, not a Parley bug; the Python engine agrees with Parley.

**Third session: re-run after the engine was restructured into rulesets (decision 23).**
The old and the new engine were given the same 20,000 situations and the same 400 whole
games: their answers are **byte-for-byte identical**. Against the other engines: Python
19,986 of 20,000 situations identical (13 the known convoy difference; 1 new case, below),
400 games with no unexplained difference in either the Python engine or godip; DATC 165
of 165. The one new case: a power supports a *foreign* army's convoyed attack on its
*own* fleet. Parley does not count that support towards dislodging the fleet (the rule
that you cannot help dislodge your own unit; DATC 6.D.10 and 6.D.11); the Python engine
does. Parley's answer is the DATC's, so I left it.

*jDip as a third adjudicator:* not done. Its engine is Java with no command-line
adjudication; a harness would need its classes. jDip's *data* is cross-checked instead
(its Standard board converts to exactly the DPjudge board).

**Owner's decision: keep the newest DATC ruling** (no walking fallback). Background:
that rule can surprise players. In VR the
panel makes the choice explicit (move over land / move by convoy), so it should rarely
bite. If you would rather have the older, more forgiving behaviour, it is a few lines
in `Adjudicator.PrepareOrders`, at the cost of four DATC cases (6.G.8, 6.G.11, 6.G.20
and the like) changing to their "version 2" answers.

## 8. Saves: where the game lives, and how it gets in and out of a VRChat world

What VRChat offers today (from search results; to be re-checked in the Unity phase):

| Mechanism | What it does | Fit |
|---|---|---|
| **Synced variables** | Every client in the instance holds the same text; a late joiner receives it. | The live copy during a session. Dies with the instance. |
| **Persistence: PlayerData** | Key/value storage per player per world on VRChat's servers, 100 KB per player, works on Quest and PC, and each player's data can be read by the others in the instance. | **The save.** |
| String loading | The world can download text from a web address. Read-only. | Good for loading maps and for importing a save someone has hosted; cannot save. |
| Input fields | A text box in the world. PC players can select, copy and paste. Quest players can paste via the VRChat keyboard but copying out is poor. | Export/import by hand. |
| World-wide storage | Does not exist: there is no storage shared by a world as a whole. | n/a |

**Design**

1. After every resolved phase, the instance owner's client produces the new game
   archive (decision 9) and syncs it to everyone. That covers crashes of individual
   players and late joiners.
2. **Every player's client then writes that archive into its own PlayerData.** So every
   participant personally carries the latest save on VRChat's servers, on Quest or PC.
3. When anyone opens a new instance (the old one died, the host left, or it is next
   week), the world looks at the PlayerData of everyone present, picks the newest
   archive it finds, and offers "Resume game: Fall 1905 on Ring of 7?" The game comes
   back paused, people are put back in their seats by name, and play continues. No one
   person, client or server is special.
4. Export: a panel shows the current game code and the full archive in a text box. A PC
   player copies it out with Ctrl+C. Import: paste into the box (works on both platforms).
5. Roll-back: the archive contains every phase; a panel lists them and the host (or a
   vote, your call) rolls back to any of them.

*Alternatives considered:* an external server holding saves (worlds cannot send data
out, so players would have to paste codes into a website by hand; kept only as the
manual export route); host-only persistence (fails your requirement the moment the host
is absent); QR codes on the wall for Quest export (possible later; a Quest player can
already rely on their own PlayerData copy, or on any PC player in the room).

**Limit to know about:** 100 KB per player. A normal 7-player game's full archive is
30 to 50 KB. A 17-player, 40-year game reached 102 KB. The game flow therefore has a
size budget (`maxArchiveChars`): when it is exceeded, the oldest phases' *orders* are
forgotten first, then the oldest positions. The current position is never dropped.
Suggested budget in VRChat: 60,000 characters.

**Owner's decision: resume and roll-back are host only, no voting.** Every client keeps
the save, so a dropped host never loses the game: in VR each player's PlayerData holds the
archive; in the web client every browser keeps a copy of the archive in its local storage
and offers "Resume it here" if a server has lost the game, and the host role passes to
another player when the host's browser goes away (decision 22). A player who leaves: their
units stand still (they hold, and can be attacked like anyone's), and someone else can
take over the seat.

## 9. Game code format

Two texts, both a single line using only letters, digits and `. - ; , + !` so they
survive Discord, Slack and VRChat text boxes (no characters those apps treat as
formatting, no spaces, no line breaks).

**Game code** (one position), e.g.
`P1.ring3.oqahgf.S1M.0A0Q0e-0Y0o12-0w1C1Q.0111000222000333000..Xk3P`

- `P1`: format version. Codes from another version are refused with a clear message.
- map id and map fingerprint: refused on the wrong map or a changed map.
- phase, every unit, every centre's owner, pending retreats, game result.
- four-character checksum: any single wrong character and any truncation is detected.
- Size: about 90 characters for 3 players, 145 for the classic board, 350 for 17 players.
- The same position always gives exactly the same code.

**Game archive** (whole game): header with map, timer settings and who sits where,
then one entry per phase (position plus the orders resolved in it), then a checksum.
Any entry can be extracted as a stand-alone game code. Loading validates every entry;
a damaged archive is refused whole.

*Alternative considered:* storing only the starting position and all orders, and
replaying to rebuild positions. Smaller, but a future rules fix could silently change
old games, and roll-back would need a long replay on a Quest. Positions are cheap, so
both are stored. The simulator does check after every phase that replaying the recorded
orders reproduces the stored position exactly.

A code names its map but does not contain it. The world (or web server) must have that
map installed.

## 10. Secret orders: tamper-proof (owner's decision) — see decision 18

The owner chose **tamper-proof, not trust-the-host**: nobody's machine, the host's
included, sees anyone else's orders until all are locked in. Built as commit-and-reveal
with salted SHA-256 seals; full design and edge cases in decision 18.

## 11. Game flow choices

See decisions 18 to 21 for the turn flow the owner designed (timer schedule, submit
toggle, sealing, announcement, ready-up, pause). Other choices:

- A seat is tied to the player's display name. Leaving keeps the seat; returning under
  the same name gets it back; an abandoned seat can be taken over by someone else. A
  newcomer taking over mid-phase starts the sheet afresh (they could not open the
  previous player's seal anyway).
- A player who has left is not waited for (switchable: `waitForAbsent`, for slow
  play-by-Discord games). Their units hold; missing disbands follow the standard rule.
- Powers nobody claimed simply hold (so 5 people can play a 7-power map).
- If the clock runs out while nobody at all is present, the game pauses instead of
  playing on in an empty room.
- A retreat or build phase in which nobody present has a decision moves straight on.
- After a resume or roll-back the game is paused with a full clock.
- Draw: ends the game when every surviving seated player votes for it. Votes reset each phase.
- The flow never reads a clock; the caller passes the time in. That makes it testable
  and lets the world use VRChat's shared network time.

## 12. Original maps: the "Ring" family

A ring-shaped continent around an inner sea with an island in the middle and an ocean
outside. Every player gets an identical slice ("realm") with three home centres and two
safe neutrals; between neighbours sits a contested "Narrows" that fleets can sail
through; the central island ("the Crown") can only be reached by convoy. Because every
slice is the same, the map is fair by construction **for any number of players**:
`parley gen-ring 9` makes a nine-player map. Committed: 2, 3, 4, 5, 6, 7, 8, 10, 12, 17
players, plus a variant where the Narrows has two separate coasts.

Names are invented (Alder, Brann, Corvin ...). Layout data is included, so these maps
draw properly in the web client and give the VR board real shapes to build from.

This is a first map, built to be fair and to exercise every rule. Whether it is *fun*
needs human play. Bot results: decision 13.

**Owner's decision:** the Ring maps stay as **test maps only**, not launch maps. The
classic board is the default (decision 2).

## 13. Bots are test equipment, not opponents

Per your "no AI opponents": the two bots exist only in the tools project. "random"
picks any legal order (finds crashes); "basic" grabs centres and supports its own
attacks (games finish, so win counts mean something). Neither is in the engine.

Read balance numbers with care: they measure how well a map suits *these simple bots*.
On the classic board the basic bot wins 41% as France and 1% as England, because it
rarely convoys; that says little about human play. On Ring of 5 the five identical
realms won 16% to 25% each over 300 games, which is the noise level to keep in mind.
The numbers are best used to compare seats within one map and to spot a seat that is
hopeless or dominant.

**Added 2026-12-28:** for judging maps, `parley balance` plays with bots that look ahead
(`ThinkingBots.cs`, also tools only). Their weights may be tuned for playing strength but never to
make Classic look like real results, because that comparison is the only check on the method.
Method, results and limits: `docs/map-balance.md`.

## 14. Licensing

- **Code: MPL 2.0** (`LICENSE`). It is a per-file licence: changes to these files must
  be shared, but they can sit in a Unity project next to the proprietary VRChat SDK and
  Unity engine without affecting them. That is the property you wanted.
- **Maps and art: CC BY-SA 4.0** (`LICENSE-ART`). The `.pmap` files carry this.

Things to be aware of (not legal advice):

1. **VRChat's Terms of Service.** Uploading a world grants VRChat a broad licence to
   that content. For your own work that is fine. For contributions from other people
   (MPL code, CC BY-SA art) you would be granting VRChat rights on their behalf.
   MPL and CC BY-SA both allow anyone to use and distribute, but VRChat's terms are
   worded more broadly than either. Common fix: a short contributor agreement or a line
   in CONTRIBUTING saying contributions may be uploaded to VRChat. **Owner: not needed
   yet.** Revisit before accepting outside contributions to anything that goes into the
   uploaded world.
2. **CC BY-SA and the scripted intro.** Music and voice under CC BY-SA require credit
   to be shown somewhere in the world; plan a credits board.
3. **UdonVoiceUtils** (for the private rooms): licence and Quest support not verified
   here; check both when you get to audio. If it is MIT (I believe so) it is compatible.
4. **Third-party maps:** decision 5. **DATC test cases:** free to copy per its licence.
5. **The name of the original game** appears in this repository only to describe rule
   compatibility and the test suite. Keep it out of the world's name, thumbnail and tags.

## 15. Web client: a small server running the real engine

For playing over Discord before VR exists. Details and instructions: `web/README.md`.

- **A server, not a static page.** Secret orders need somewhere neutral to sit until
  everyone has locked in. A small .NET server uses the engine directly, so the web game
  and the future VR game run identical rules code. *Alternative:* compile the engine to
  run inside the browser and pass codes around by hand; rejected because someone would
  have to collect everyone's secret orders manually each turn.
- **Order entry copies the VR tap sequence** (unit, order type, target; only legal
  options offered). So playing here also tests the option generator the VR panel will use.
- **The server is not trusted with orders** (second session). Each browser keeps its
  sheet in its own storage and sends only a seal; the server learns the orders when every
  seal is frozen, exactly as in VR (decision 18).
- **Hosting is on you.** Run it on your PC and share it through a free tunnel, or use
  the Dockerfile on any small server. The Dockerfile is written but untested.
- **Imported maps with a picture** (classic, Modern, Ancient Mediterranean) draw the
  real board; the rest are drawn as dots and lines by an automatic layout.
- Tested with an automated three-browser play-through (join, take seats, enter orders
  by clicking, lock in, resolve, view history, reload, resume from a code). Not yet
  played by humans.

## 16. Repository

The project lives at github.com/DiplomacyEnjoyer/Parley; work is pushed to `main` in
small steps. The leftover `initial-engine` branch is fully contained in `main` and
should be deleted, but this session's GitHub access was refused the deletion (HTTP 403
on `git push --delete`). Delete it from the GitHub web page (Branches, bin icon).

## 17. Classic board picture: the Python package's SVG

Candidates were the Python `diplomacy` package (`maps/svg/`), godip's classical variant,
and jDip's variant packs. **Chosen: the Python package's `standard.svg`**, because:

- it comes from the same package as the map data we already import, so province names
  match one to one (five sea areas use alternative names, resolved through the map
  file's own alias list);
- it is a clean SVG with a separate clickable outline per province, unit positions for
  every province and coast, label text and supply-centre markers: exactly what a board
  needs;
- it downloads from PyPI, which works where GitHub does not (this machine could not
  reach github.com; godip is reachable through the Go module proxy, jDip through
  SourceForge, both checked).

It is jDip's artwork (GPL), so the same file family covers jDip. The package also has
pictures for Modern and Ancient Mediterranean, which are installed too.

The converter (`parley import-svg`, `tools/Parley.Tools/SvgArt.cs`) keeps only plain
shapes and text, because the markup ends up inside the web page: no scripts, links,
images, styles or event handlers survive, and a test checks this.

## 18. Tamper-proof secret orders: commit and reveal

**The problem.** Orders are secret until everyone is done. If any one machine (the
instance owner's, a server) collects them, its owner can peek or change them.

**The design.**

1. While the clock runs, each player's sheet exists only on their own device.
2. Flipping **submit on** publishes a *seal*: SHA-256 of
   `PS1|salt|power|phaseKey|orders`. The salt is 32 random hex digits that never leave the
   device until step 4; `phaseKey` ties the seal to this exact position, so it cannot be
   replayed in another phase or game. Flipping submit off withdraws the seal.
3. When everyone present has submitted, or the clock runs out, seals are **frozen**.
4. Only then does each device publish its salt and orders ("opening"). Every device
   checks each opening against the frozen seal; a mismatch is refused. Because the seal
   was published before anyone's orders were visible, nobody can adapt their orders to
   anybody else's.
5. All devices resolve the phase themselves (the engine is deterministic) and keep the
   seals, salts and sheets, so anyone can re-check afterwards.

**What UdonSharp can use for hashing.** Udon does not expose .NET's cryptography
classes to world scripts, so hashing must be written in Udon itself; the community
library UdonHashLib (MIT) does exactly that, which confirms it works. (I could not read
VRChat's own documentation from this machine; this is from the library and earlier
research, to be confirmed at the first Unity import.) Parley has its own SHA-256 in
`OrderSeal.cs`, written to the engine's subset: it keeps each 32-bit word as two 16-bit
halves in ordinary `int`s, so nothing depends on integer overflow behaviour, which is
the riskiest thing to assume in Udon. Tested against published test vectors and against
.NET's SHA-256 on every length from 0 to 200 characters and on non-English text. The web
client uses a plain-JavaScript SHA-256 with the same input format.

*Speed:* a seal hashes about 100 characters; tens of thousands of times faster than
anything a player would notice even at Udon's speed.

**Edge cases.**

| Situation | What happens |
|---|---|
| Timer reaches zero, some players never flipped submit | Stage CLOSING: every device seals whatever is on its sheet automatically (5 seconds in VR, 10 in the web client, which polls). Units with nothing entered hold. |
| A device never seals (frozen headset) | After the grace period seals are frozen without it; that power's units hold; the announcement says "No orders received". |
| Disconnect between sealing and opening | Opening waits up to 20 seconds (`revealSeconds`) for players who are still present; players who have left are not waited for. Unopened seals are **not** used: those units hold, and the announcement says "Sealed orders were never opened". Rationale: nobody else can open the seal, and waiting indefinitely would let one player stall everyone. |
| The player comes back in time | Their device still has salt and sheet, and opens normally. |
| Somebody takes over the seat mid-phase | The old seal is discarded; the newcomer starts a fresh sheet. |
| Someone tries to open different orders | Refused ("these orders do not match the seal"); after the window their units hold. |
| Host override | The host can end any waiting stage early ("End the phase now", "Stop waiting for sheets"). This cannot reveal or change anyone's orders. |

*Alternative considered:* trust the instance owner (simpler; rejected by the owner).

**Third session:** this design was reviewed adversarially and hardened; see decision 24
and `docs/secret-orders-and-dice.md`. Seals now also name the run of the game, salts
must be 128 bits, and the host can no longer cut the opening short.

## 19. Timer schedule

Movement (negotiation) phases follow a schedule: **30 minutes for the first two, then
15 minutes**, as the owner described. The schedule is a list (`GameFlow.SetMoveSchedule`)
whose last entry repeats, saved in the game archive so a resumed game keeps its pace,
and editable by the host in the web client ("30, 30, 15"). The archive format changed
to store it; old `PA1` archives with a single number still load.

Retreat and build phases: **2 minutes for retreats, 3 for builds.** They involve no
negotiation; 2 minutes is enough to pick a retreat from a short list, and builds
sometimes need a word with an ally about which unit to build where. Both are settings.
A retreat or build phase in which nobody present has anything to decide ends at once.

## 20. End of phase, announcement, adjudication, ready-up

As the owner described:

- **End of phase** (everyone submitted, or zero): the world plays the end-of-round
  sound (sound to be chosen; the web client plays a placeholder chime), then a short
  pause (`announceLeadSeconds`, 3 s).
- **Announcement**: the engine's `Announcement` lists every order grouped **country by
  country** (in the map's power order), with the text the announcer reads (for example
  "Army Paris moves to Burgundy"), the unit's starting place and the **intended
  destination** (known before any result, so two pieces ordered to the same place both
  head there), plus each power's hand-in status. Timing: 1.5 s to name a country, 3 s per
  order, then 6 s of results; every device computes the same reading position from the
  same clock (`GameFlow.LocateAnnouncement`). In a 7-player opening (22 units) that is
  about 1 minute 30; it can be set to "fast" or "off".
- **Adjudication** runs instantly; the result (moved, bounced, cut, dislodged) is in the
  same list, plus every contested province with how many units went for it and how many
  supports counted, for the battle effects.
- **Ready-up**: before each negotiation clock starts, everyone present must press Ready.
  The host can start the clock anyway (for someone who stepped away). Players who have
  left are not waited for. The web client lets the game creator switch ready-up off.

## 21. Pausing, more time, and players who drop

**Decided by the owner (2026-12-28), for every game:** any player may ask for five more minutes, once per
turn, and it happens only if everybody agrees. Any player may ask for a pause, with no limit on how many or how
long, and again only if everybody agrees. Everybody taps in before the next round. Somebody whose headset dies carries
on as the same player from an ordinary browser.

**Filled in while building, easy to change (`web/Parley.Web/Manners.cs`):**

- *Everybody* means the players who are seated, still in the game and connected. A dropped player cannot block a vote.
- One question at a time; it lapses after 90 seconds. A "no" is not shown with a name, so refusing costs no goodwill.
- Each player may ask for time once per turn, and a turn gets it once.
- When a player drops, the clock waits by itself for up to three minutes, once per turn for each player. It runs again when
  they are back, or as soon as all the others prefer to go on.
- After a pause everybody taps Ready. If somebody never does, the others may go on without them once more than half are ready: after
  five minutes for a pause, two for the start of a round.
- An away player's seat is given to somebody new only by a vote: more than half yes, nobody no. The player's own code needs no vote.
- The host alone can stop the clock only when nobody else is playing.

*Alternatives considered:* host only (first version; relies on the host being fair); anyone pauses, anyone resumes; a budget of
minutes for each player; a majority (vDiplomacy extends a phase with two thirds); no waiting for a dropped player at all.

The VRChat version does not have these votes yet.

## 22. Web client: host handover and every browser keeps the save

If the host's browser has not checked in for 45 seconds (`PARLEY_AWAY_SECONDS`), the host
role passes to the present player who joined earliest (seated players first). Every
browser keeps the whole archive in its local storage after each phase; if a server
loses the game (or it is opened on another server), the page offers "Resume it here".
The private order sheet lives only in the browser it was written in; a player switching
devices mid-phase starts that phase's sheet again on the new device.

---

*Decisions 23 onward were made in the third session (the "hard design" session: pluggable
rules, tamper-proof orders and dice, the Renaissance money-and-bribes ruleset, fog of war,
VRChat sync).*

## 23. Rulesets are modules; the standard game is one of them

**What was asked:** the engine should not have the standard game baked in. A ruleset
should be able to define its seasons, unit types, money, secret spending, random events
and victory, so that the Renaissance game (decision 26) is an add-on and not a rewrite.

**How it is built.**

- `Ruleset.cs` is the only door through which the game flow reaches "the rules". It asks
  the same handful of questions of whichever module the board names: does this power
  have anything to decide, is this sheet readable, resolve the phase, are dice needed,
  can a player sit here, who is out.
- `StandardRules.cs` is the standard game as a module. It is short on purpose.
- `Adjudicator.cs` is now the **shared referee**: moving, supporting, cutting, convoying,
  dislodging and retreating. Every ruleset uses it, so the part of the engine that the
  DATC and the cross-checks verify is the same part a new ruleset runs on.
- The board file names its ruleset (`rules <id>`; none means standard) and describes the
  calendar as data: `seasons Spring Summer Fall* Winter` gives three movement seasons,
  the star marks the seasons after which centres change hands, the last name is the
  adjustment time. A three-season game on standard rules already works from that one line.
- What a ruleset can change, and where:

  | A ruleset defines | How |
  |---|---|
  | Seasons per year, phases | `seasons` line; the module's own `Resolve` decides what follows what |
  | Unit types, where they can stand | `MapData` (army, fleet, garrison in a walled city) |
  | Unit strength, one-off bonuses, forced holds | set in the referee before it resolves (`uStr`, `uBonus`) |
  | Money, loans, marks on units and provinces | spare room in `BoardState` (`ext`, `unitFlag`, `provFlag`), saved in game codes automatically |
  | Secret spending before movement | part of the same sealed sheet; the module resolves it first |
  | Random events | the `Dice` it is handed (decision 25) |
  | Victory | the module sets the winner |

- A walled city is modelled as **a space of its own inside its province**, where only a
  garrison can stand. Converting a unit into or out of a garrison is then simply a move
  between province and city, and the referee's existing, verified logic (bounces,
  supports, "cannot retreat to where the attacker came from") applies without special
  cases. This is also how the e-mail judges treated it.

**Standard games are untouched.** Board fingerprints and game codes of standard boards
are byte-for-byte what they were (a test pins this), so old saves load. All earlier
tests, the DATC and the cross-checks pass unchanged.

*Why a switch and not "real" plug-ins:* the engine keeps to a strict subset of UdonSharp
(decision 3) with no interfaces, inheritance or delegates. So `Ruleset.cs` is a plain
switch: adding a ruleset means writing its module and adding one line per method there.

*Alternatives considered:*
- **UdonSharp inheritance** (a base class with virtual methods; current UdonSharp does
  support it). Tidier, but it is exactly the kind of feature decision 3 avoids until the
  engine has been compiled in Unity once. Easy to switch to later.
- **A separate referee per ruleset.** Rejected: the Renaissance game would then run on
  movement code that the DATC never touched.
- **Putting the ruleset's description in code only.** The calendar and city data live in
  the board file instead, because every part of the engine already holds the map, and
  because it lets a map maker try a calendar without touching code.

**Limits to know about.** An adjustment phase can only follow the last season of the
year. The map file format gained optional lines (`rules`, `seasons`, `city`, `convoy
coastal`, `x ...`); files without them mean exactly what they did.

## 24. Tamper-proof orders, reviewed as an attacker would

The commit-and-reveal design of decision 18 was reviewed for ways a player or the host
could peek, change, withhold or replay. Full write-up, with a test per attack:
`docs/secret-orders-and-dice.md`. Summary of what changed:

| Found | Fix |
|---|---|
| The host could end the opening of sheets at a moment of their choosing, leaving a rival's units holding | A floor (`revealFloorSeconds`, 10 s) before the host may skip the stage |
| Handing a seat to a friend after the freeze wiped that seat's orders (a way to take them back) | Seat changes clear nothing once seals are frozen |
| A seal named the position but not the game: after a roll-back, or in another game on the same map, old seals and sheets fitted again | Seals are tied to a per-run random name (`GameFlow.timeline`) that changes on every start, load and roll-back |
| Nothing helped a device make a good salt; 64-bit salts were accepted | 128-bit minimum; a per-device entropy pool (`OrderSeal.Stir` / `NextSalt`) |
| Odd characters could hash differently on different devices | Sealed text must be plain ASCII |
| A host leaving mid-phase lost the phase | `GameFlow.LiveState` / `LoadLiveState`; opened sheets in a hand-over are re-checked against their seals |
| Checking a result meant checking each seal by hand | `GameFlow.VerifyLast` checks sheets, seals and dice seed in one call |

The hand-written SHA-256 was checked against the NIST examples (including the
million-letter one) and every block-boundary length. No fault found.

**What stays possible, and why I left it:** a player can refuse to open after seeing
the other sheets. Their units all hold, it is announced and counted. Preventing it
needs either a neutral party or private channels plus real public-key cryptography in
Udon; the options and their costs are in the write-up. *My recommendation:* keep the
current rule, and revisit "escrow shares" in the Unity phase if VRChat's private
network events prove usable.

*Alternative considered for the replay fix:* putting a game identifier into the
archive. Rejected because it changes the archive format, and a per-run name is
stronger anyway (it also covers roll-backs within one game).

**The web server** now saves the live state of the phase, so a restarted server
continues the same phase with the same clock; before, it came back paused.

## 25. Fair dice: built from everybody's sealed secrets

Rulesets with random events need dice nobody can predict or rig, the host included.

**Chosen:** the dice seed of a phase is a fingerprint of all the salts that were opened
in that phase. Each salt was fixed by its seal before any other was visible; the seed
needs all of them; one honest player is enough to make it unpredictable. Each roll is
a fixed function of the seed and the roll's name, so every device rolls for itself,
the order of rolls cannot cause disagreement, and anyone can re-check later
(`Dice.cs`, `GameFlow.DiceSeed`, `GameFlow.VerifyLast`). In a dice phase every player
present seals, even with an empty sheet.

**Known weakness, accepted:** refusing to open changes the seed, so a player can buy one
re-roll with their whole turn, publicly. Two design rules keep that expensive: an
attempt that needs dice (assassination) is on the sheet, so you cannot re-roll your
own; and dice are rolled **only when movement phases resolve**, when every living
power has a turn to lose. Events that belong "between" phases are rolled at the
preceding movement phase (decision 26 and `docs/machiavelli-rulings.md`).

*Alternatives considered:*
- **The host rolls.** Rejected: the host could re-roll privately until satisfied.
- **A separate commit-and-reveal round just for dice.** Same security as reusing the
  seals, one more round trip per phase, and a free re-roll for anyone with nothing at
  stake in that round.
- **A fine for not opening** instead of tying dice to movement phases. Punishes
  genuine crashes; kept in reserve.
- **Secret-sharing so that the others can open an absent player's secret.** The real
  fix; needs private channels (see decision 24).

## 26. "Purse and Dagger": the Renaissance ruleset

**What it is.** The mechanics of the board game *Machiavelli* as a ruleset module
(`PurseRules.cs`) on the pluggable engine of decision 23 and the dice of decision 25:
three campaigns a year, treasuries, loans, gifts, bribes and counter-bribes, garrisons
and sieges, rebellions, assassins, famine, plague, home countries, elimination, victory
by cities and home countries.

**Name.** The mode is called **Purse and Dagger**; internally `purse`. The original
game's name is its publisher's trademark and is used in this repository only to say
what the mode is compatible with (as with the standard game, decision 14). *Other
names considered:* "Signoria" (close to an existing board game), "Condottiere" (an
existing card game and the name of the AGPL web project), "Intrigue" (an existing
game). **YOUR CALL** if you prefer another; it appears in `PurseRules.Title()` and the docs.

**Sources.** Mechanics were taken from the rules text the e-mail judges published
(`rules.machiavelli`, nJudge 0.8.10 on SourceForge). diplom.org (the Diplomatic Pouch
articles and the newer rules files) could not be reached from this machine. Nothing was
copied: not the rulebook's wording, not the judge's code, not Condottieri's code (it is
AGPL-3.0, checked). Every unclear point and every deliberate difference is a numbered
ruling in `docs/machiavelli-rulings.md`.

**The board** is not drawn or written here. `scripts/fetch-reference-maps.sh` downloads
the judge's map file and starting position at setup time and
`parley import-njudge-mach` converts them into `maps-local/italy1454.pmap` (81
provinces, 35 walled cities, 8 powers and the autonomous garrisons, famine, plague and
income tables). Without a picture, the web client draws it as dots and lines. Status of
the files: THIRD_PARTY.md.

**The decisions that matter most** (all in the rulings document with reasons):

1. **Dice only when a campaign's sheets are opened.** Famine and income dice are rolled
   at the Fall campaign, plague at the Spring campaign. Slightly earlier than the board
   game, but it closes the free re-roll described in decision 25.
2. **Units are kept unless dismissed.** The judges demand an explicit "maintain" for
   every unit; in a live game an idle or absent player would lose their army. Here the
   treasury pays for everything it can, in board order.
3. **Expenses are public once opened.** With sealed sheets everyone sees every sheet at
   the reveal; there is no neutral party to keep failed bribes private.
4. **A rebellion cannot be put down in the campaign it starts**, or units standing
   idle would end rebellions before they did anything.
5. **Simplified:** straits (no permission order; convoys unaffected), convoy routes
   need not be written out, no fortresses, no per-power limits on special units, and
   one unclear rule about strength-2 units and sieges is left out.

**How it is tested.** 38 hand-written cases on a small original board
(`tests/purse/valleys.pmap`, `PurseTests.cs`), each a tricky situation with its ruling;
random play with consistency checks after every phase (`parley purse-sim`): no
impossible position, every position survives its game code, and replaying the recorded
sheets with the same dice gives the same position, over tens of thousands of phases on
both boards. There is no second implementation to cross-check against (Condottieri
could not be used), so **the rulings have not been compared with another engine**; a
human who knows the game should read `docs/machiavelli-rulings.md`.

*Alternative considered:* writing the ruleset as its own referee. Rejected (decision
23): garrisons-as-spaces lets the DATC-verified referee do all the fighting; the module
only decides what money does before and what cities, rebels and control do after.

## 27. Fog of War: honour system in VR, a neutral judge when it must be real

Full reasoning: `docs/fog-of-war.md`.

**The finding.** Secret orders can be made tamper-proof without a referee because they
are secret only until the reveal. Fog is secret for the whole game, and resolving a
turn needs every position and every order in one place. Whatever does that knows
everything. So real fog needs a referee that the players trust not to look, or
cryptography far beyond what Udon can run.

**Recommendation (YOUR CALL, nothing blocks on it):**

1. In the VR world, build fog as an **honour system**: every device holds the full
   position, each player is shown only what their power sees. Safe against everything
   but a deliberately modified client; cannot be proven either way. Label it honestly
   in the menu.
2. For games where it must be real, run them on the **web judge** hosted by a
   non-player; the server tells each browser only its own view. Not built yet (the
   engine rule is; the server filtering is perhaps a day's work).
3. Test in the Unity phase whether VRChat's owner-targeted network events are private.
   If so, a non-playing referee client in the instance could replace the web judge.

**Built:** the engine rule, `Visibility.cs` (what a power sees: its units and centres
and what touches them; which announcement lines it witnessed), with tests.

*Alternatives considered:* the host as referee (gives one player the whole map);
multi-party computation (possible on paper; minutes to hours per turn in Udon and
months of specialist work); each player keeping their own units secret and revealing
them to those in sight (deciding who is in sight is itself a computation on
everybody's secrets).

## 28. VRChat sync and recovery

Design only, for the Unity phase: `docs/vrchat-sync-design.md`. The decisions in it:

- **One hub keeps time; every device checks it.** The hub (owner of one object, at
  first the instance master) runs the game flow. Every other device runs the same
  engine on the same data and checks each phase: seals frozen as published, the phase
  closed fairly, sheets match seals, dice follow from the opened secrets, the result
  equals its own calculation. *Alternative considered:* no hub, every transition by
  agreement. Rejected: devices would disagree by fractions of a second about late
  seals; one checkable clock-keeper is simpler.
- **Each player's seal and opened sheet live in an object only that player can write.**
  The hub cannot forge them, and they survive the hub.
- **Two texts carry everything:** the archive (in pages, so a phase re-sends one page)
  and the live state of the phase in progress (`GameFlow.LiveState`, built in this
  session). A late joiner or a new hub needs nothing else.
- **Host drop:** the next device loads archive and live state and re-reads the players'
  objects. Worst case it resolves the last phase again, with an identical result.
- **Saves:** after every phase each seated player's device writes the archive to that
  player's own PlayerData. Next week the world compares the saves of whoever is
  present; the save most of them hold is offered. Suggested archive budget in VR:
  40,000 characters (PlayerData is about 100 KB per player and text may count double).
- **Accepted weakness:** a headset that restarts mid-phase loses its sheet and salt,
  because VRChat has no private storage. Before the freeze the player rewrites the
  sheet; after it, their units hold that turn.

Everything about VRChat's own behaviour in that document is from memory of its
documentation (the sites were unreachable) and is listed there as "to verify".

## 29. VR networking as built and tested in a simulated VRChat

`engine/Parley.Engine/NetNode.cs` is the world's networking, in the engine subset, with
no VRChat calls; `tools/Parley.Tools/VrSim.cs` simulates VRChat; the scenarios of
`docs/vr-network-scenarios.md` are `tests/Parley.Tests/NetScenarioTests.cs`. Building it
changed or settled these points of `docs/vrchat-sync-design.md`:

- **One synced string per object.** `hub` (who hosts, hub epoch, session start, seats,
  archive length and checksum, live state), `hubrec` (the last three resolutions),
  `page0`..`page31` (the archive in 2,000-character pieces), and one `slot:NAME` per
  player. The Unity adapter only copies strings in and out; it decides nothing.
- **Hub epochs.** Each new hub writes the previous epoch plus one; every device ignores a
  hub text older than one it has accepted. A send from a hub that has just been
  replaced can arrive late (C8) and is then ignored. If two devices take over at once
  with the same epoch, the one VRChat names as owner wins.
- **Every device re-resolves every phase.** The hub publishes, for each resolution, its
  live state and seats from just before resolving (`hubrec`). Each device loads that,
  re-opens every sheet against its seal, resolves, and compares the archive's length and
  checksum with the hub's. A device that missed more than three resolutions (away, or
  just arrived) catches up from the pages without checking those phases. It waits up to
  eight seconds for the record before doing that, because the record and the hub state
  travel in different objects.
- **Canonical board.** After each resolution every device decodes its board from the
  newest archived position. The engine lists units in the order it created them, and the
  order text in the archive follows that order, so a hub that started the game and a
  device that loaded it wrote the same orders in a different order. Found by the first
  simulated game.
- **Sending budget: 4 KB/s.** Players report VRChat throttling at 4-6 KB/s rather than the
  documented ~11 KB/s, so the harness holds every device to 4,000 bytes a second averaged
  over five seconds (text counted at two bytes a character). The node paces itself with a
  token bucket (3,600 bytes a second, bursts of 1.5 seconds' worth): the hub state goes
  first (at most once a second), then records, then archive pages of 1,000 characters.
  Measured in whole seven-player games: at most ~3.3 KB/s over five seconds, single
  seconds up to ~8 KB. If VRChat turns out to cut off single-second bursts, lower
  `burstSeconds`.
- **Resend, never assume.** Late joiners do not reliably receive synced values, so when
  anyone joins every device writes its slot again and the hub its state, records and all
  pages; and every 30 seconds each device rewrites its slot and the hub one page and its
  records. The harness drops 30% of a late joiner's initial values.
- **Ownership is polled.** `OnOwner` does nothing unless the owner changed, and the
  adapter calls it every tick with `Networking.GetOwner`, because the ownership event can
  be missing (the harness drops 30%) or come after `OnPlayerLeft`. A requested ownership
  takes effect only after a delay (the transfer must be acknowledged).
- **A sheet opened by a player who then left still counts.** The hub keeps the last
  copy of a departed player's slot and uses an opening in it. Without this, a hub that
  left mid-reveal would lose its own already-published sheet on the new hub.
- **The new hub re-resolves from the slots (C4).** If the old hub resolved and nobody
  received the result, the new hub resolves again from the openings in the slots, with
  the same result. If some devices did receive the old result and the new hub's differs
  in that last phase (possible only when a late opening reached the new hub but not the
  old one), they accept the new hub's result with the notice "the new host resolved the
  last phase again". A difference deeper than one phase is an alarm.
- **Ready during the announcement.** A device that caught up mid-announcement skips the
  reading and shows Ready early; a Ready pressed then counts. Harmless.
- **Saves and resume.** After each phase every seated device writes the archive into its
  player's PlayerData. Next session `ComputeOffers` groups the saves of the players
  present: one archive beginning the other means the same game and the longer wins; a
  conflicting save (edited, or another game) is its own offer, behind the offers more
  players hold. The host loads an offer (`HostLoad`), which comes back paused.

**Known limits, accepted for now (what players see):**

- *A player absent during a roll-back keeps the discarded future in their save.* At the
  next session that save extends the rolled-back line, so it would be offered as the
  newer game. Players see the old future offered first. Fix later by storing the run name
  (`GameFlow.timeline`) with the save and preferring the run most present players hold.
- *A seal frozen while its player was away is never opened* (B3, and B4 when the
  player leaves for good after sealing): their units hold and the announcement says
  "never opened". This is the accepted weakness of §28.
- *Clock:* times are float seconds since the session start that the first hub
  publishes. VRChat's millisecond server time can be any 32-bit number, negative
  included, and can wrap during a session; only differences are used, and the harness
  gives every seed another kind of clock.
- *Adversaries (E1-E8) are detected as the spec asks, with these limits:* the hub's
  forged seal (E1), early close (E2) and a forged seal written through a stolen slot
  (E7) are noticed only by the victim's own device, which then shares the alarm in its
  slot so every device shows it ("Bo: Ada froze a seal for England that this device
  never made"). A wrong result (E3) or rewritten history (E4) is noticed by every
  device, which keeps its own archive and stops following that hub until another device
  hosts. A sheet that does not match its seal (E5) or that is never opened (E6) is
  refused everywhere; those units hold and are counted as "never opened".
- *In the phase in which a device takes or gets back its seat, it does not alarm about
  a seal it does not know.* It cannot tell a seal it lost in a restart from one forged in
  its name (found by the harness: a restarted device first saw an older hub state without
  its seal). A hub forging a seal for a player who has just rejoined goes unnoticed for
  that one phase; the forged seal cannot be opened, so those units hold.
- *"Closed while I was still writing" (E2)* fires only when the hub said everyone had
  submitted, or listed this present player as absent. A host who closes on time while a
  slow device's seal is still on its way is not flagged: the device seals at the
  deadline by itself and has the five seconds of grace.
- *Long games (fixed 2026-12, with T1 of §30).* VR keeps only the current position and
  the two before it (`GameFlow.maxPositions = 3`; every device trims the same way at
  every resolution, so all hold the same archive), so the archive length no longer counts
  phases. Phases and resolutions are named by the position instead: the phase id is the
  run name, the date and the position's checksum; the live state carries the phase's
  place in the calendar (`GameCodec.PhaseOrder`, larger for every later phase, so a phase
  in which nothing moved still gets a new id) where it had the archive length; records
  are found by the position they were resolved from; seals are tied to the run and the
  position. Archives that share no position are ordered by date. Limit: two saves that
  share no position, with the same seats and timers, one wholly later than the other,
  count as the same game (a player who missed several phases); two different games of
  the same seating could be grouped wrongly. Storing the run name with the save (above)
  fixes this too.
- *Alarms are shared, not proven.* A device can claim any alarm in its own slot; the
  alarm names who raised it, and players judge. A lying device can cause doubt, not a
  wrong game.


**Changed by the full review (2026-12-27, `docs/network-review-2026-12-27.md`):**

- *Slots also say which hub (epoch and name) their player follows.* A new hub that never
  heard of a predecessor would otherwise pick a number the others ignore, for good.
- *A hub keeps asking for the record object and pages until it owns them.*
- *A new hub that is behind the others is replaced* after 5 seconds by a device that has
  the game (in seat order, two seconds apart). Before, the others waited for it.
- *A device that loses the hub accepts its successor's game* over whatever it resolved
  itself after losing the object.
- *Records name the hub that published them*, so an old hub's record is never held
  against the new hub's result.
- *A seat request ends when it is answered* (granted or refused).
- *The hub dropping an opened sheet is an alarm* on that player's device, unless the
  sheet was opened so late (under 8 seconds) that it may still have been on its way.
- *Sheets over 1,500 characters are refused* (a real one is about 7 a unit).

## 30. Design principle: the board is only the skeleton

Diplomacy is the talking and the relationships. The board is only the skeleton that
gives the talking something to be about. So two things matter, and little else:

1. The current position is never lost.
2. Players can set the board to whatever they agree on.

Old turns barely matter. Proving that nobody cheated in turn 2 is not worth the
complexity it costs.

Decisions of 2026-12-10 that follow from this:

- *Saves in VR keep only the current position plus the two before it.* The web client
  may keep the full history.
- *Phases and resolutions are identified by the position checksum,* not by the length
  of the history. This also removes the long-game problem noted in section 29.
- *The current game code is always visible:* on a VR wall panel, and as a line in the
  web client.
- *VR can load a pasted game code.*
- *The host can load a game code or a hand-edited position.* Everyone sees a summary of
  what changed, and play starts when everyone presses Ready. The web client gets a
  board editor for this.

Status: built (items T1-T5 in STATUS.md, 2026-12-18).


## 31. A browser version beside VRChat

Owner, 2026-12-27: it is hard enough to find seven people for Diplomacy, so it must be playable in as
many ways as possible. VR is the ideal form, but not everyone has a headset and batteries last about
two hours. So Parley also runs from a link, with the same rules engine, game and villa.

- *Voices go directly between browsers*, not through a paid service, and are not sent to people
  who should not hear them.
- *It extends the existing web client and server* rather than starting a new program, so a game can be
  played from the flat page, the villa and a headset at the same time.
- *The villa's files are used unchanged*, so improving the villa improves both.

Status: first version built, not yet tried by real people (`docs/browser-villa.md`).

## 32. Fog of war and the demo (2026-12-28)

**Fog of war** is optional, chosen at set-up (owner). You see your own things and everything touching them; the server never sends the rest, so there is
nothing to find in a modified browser. Calm ground under a ship means "unknown". Details and limits: `docs/fog-of-war.md`.

**The demo** (owner: walk around freely and test the mechanisms) runs the real server inside the browser rather than an imitation, so there is no second
version of the rules to keep in step, and it can also live on a page with no server. Its requests are shared through `web/Parley.Web/Api.cs`.

## 33. A game for one evening (2026-12-28)

Optional last year, off by default (suggested by the coordinator after the owner's worry about long games; the owner has not judged it yet). A normal win before the end still counts.
- *Diplomacy maps:* most centers when the year is over wins; equals share the win. No tie-breaker, because every simple one (who was ahead a year ago, fewest units) invites odd play.
- *Machiavelli:* most cities, then the fuller treasury, which includes that year's income; still equal shares.
- The builds of the last year are not asked for. In fog of war nobody learns who leads before the end.
- The doubled last year some tournaments use was left out to keep the scoring simple.

## 34. More maps in the villa (2026-12-28)

Owner: maps for different numbers of players, starting with Ancient Mediterranean for five; not every map needs its own characters.

- *One list of boards* (`villa/boards.js`). The door, table, folder, walls and characters read it, so a new map is new data, not new code.
- *Land shapes are drawn anew from Natural Earth*, never traced from another site's picture.
- *A power decides the color only.* Players choose their own costume, head and skin tone (owner).
- *Colors differ in light and dark as well as hue*, because the owner is red-green color-blind: dark red Rome, dark purple Carthage, light blue
  Greece, yellow Egypt, mid green Persia, each with a sign, and a figure on its pieces, as a second cue.
- *Europe and Italy keep the files they had*; the scripts still produce them unchanged.

## 35. Fall of the American Empire (2026-12-28)

- *Enlarged windows instead of bent shapes.* The owner wants true shapes and no clutter; 161 spaces do not fit otherwise. Same windows on table and flat map.
- *Our changed start is the default*, the published one stays as a choice (coordinator, easy to reverse). In bot games it was about as even as the classic board after 7 to 11 years. Over a full game it is
  no better than the published start, unless the bots turn on whoever is ahead, as people do: then it is more even. Fourteen other versions were not clearly better.
- *No last year is suggested* (owner): people play until they are done; it stays an option.
- *Our own outline* from Natural Earth's states and provinces; webDiplomacy's files served only to check the rules, outside the repository.

## 36. Free walking and real doors (2026-12-28)

The owner's words after his first walk: people should move freely "even if their legs are technically going through the furniture", "there shouldn't be buttons to move", an open door is
walked through, a closed one stops you, and at a locked one you knock "and someone will either let you in or don't".

- **One floor for the whole world**, without furniture, instead of one for the main room and one for each small room. (That the war table could be walked through was corrected the same night, see section 37.)
- **A door is open or locked.** There is no third state "closed but not locked": nobody outside hears anything either way, and a door that must be opened by a button would be one more button.
- **Let in means the door opens for that one person**, who then walks in; before, they were moved. The same for going out of a locked room, which stays locked for those who stay.
- **The view is never moved** by a door, on a screen or in a headset. One exception, on a screen only: a door bolted at the very moment you stand in it puts you back before it.
- **The lift to the airship's roof keeps its button.** The roof is 18 m above, on top of the hull.


## 37. Soft furniture, water one wades into, and the sign (2026-12-29)

The owner after ten seconds in the grotto: the wall map was blurred, a line of water flickered across the way in, and he walked on top of the water. And on furniture: not "walk right through",
but "easy to get around it", with "a wide tolerance", without anybody getting motion sick, and still "a real environment".

- **Furniture has a soft heart**, smaller than what one sees: one slows down over the last 22 cm and slides round. Chairs and other small things have none.
- **In a headset only the stick meets furniture.** Real steps and leaning are never held or corrected. Meta's advice for developers says a view that stops while the body moves disorients
  (developers.meta.com, "Locomotion: virtual environments", read 2026-12-29), so somebody may put his head into a table if he insists.
- **Water has a floor** about a meter down, reached gradually, in every pool of every world.
- **THESE MEN ARE DEAF hangs only inside**, on a side wall, out of view from the door. One meets the staring men first and finds the sign later. Nothing else mentions it.
- **One sharp picture for all wall maps**, instead of one for each room, so a headset holds a single large one.

## 38. On a screen one leans over the table (2026-12-29)

The owner, in a small window: the board at the main table is "still not visible enough", and "idk if the table should be a bit lower". Pictures side by side in a small window: a table 12 cm lower
changed almost nothing, because a screen shows only what is straight ahead and half the board lay below its edge.

- **Who comes up to the table and faces it looks down at it** (about 24 degrees) and the eyes come 22 cm higher, 30 cm when seated; who turns away looks level again (`villa/lean.js`).
  Anybody can still look wherever he likes: the turn happens once, and never goes further than that. People across the table stay in view.
- **Headsets are left alone**: there one looks down with one's own neck. The tables keep their normal height (he turned down a sunken one on 27 December).
- **In a window less than 620 pixels high the menu is smaller**, and the list of keys and the demo's buttons are folded away.

## 39. The names on the table turn to each reader (2026-12-29)

The owner, from the left side of the board: "i couldn't see the russia provinces clearly", and he doubted that "all the labels on it are comprehensible from all angles". The names were painted on the board for
somebody standing in the south. From the left they lay sideways, and Moscow's letters came out one or two pixels high in a small window. He wanted "various tricks" on the map as it is, before any other shapes.

- **Every player sees his own names**, turned to the one of eight sides he is on. Walking round, they change over softly in half a second. Nobody else notices; it costs one draw call.
- **They are larger the farther away they are, and stretched along the line of sight**, like letters painted on a road, so they look upright although they lie flat and stay part of the board.
- **Each name goes where its province has the most room seen from that side**, clear of the stars and, where it can, of the piece. Where the whole name would be too small, the short code stands there; small countries may write into the sea beside them.
- All of it is worked out beforehand (`mockups/worlds/map-source/names.py`, the `calm*_names.json` files); the browser only draws it (`Core.boardNames`).
- Still tight: the middle of Europe and the Balkans from the far side, and much of the American map. The flat map (E, or the folder) stays the place to read those.

## 40. One stands in the pools (2026-12-29)

The owner: "sitting is very awkward on quest i think? should all the pool stuff just be like deep enough where you're standing in it and it's like chest high as if you're sitting irl".

- **No seats in any water.** One wades in and stands with the water at the chest, beside the old men who really sit there; it looks the same.
- **Who plays from a real chair** gets a raised floor there, so that his eyes are as high above the water as everybody's. It goes by the height of his head on the way in, not by every nod.
- **Seats elsewhere stay for now**; he is only reconsidering them. No room needs them: every talking room can be used standing.

## 41. A lobby before the game (2026-12-29)

The owner: a lobby where all the players hear each other; one of them as host decides who plays with six, or the game suggests the best way; then the countries are drawn, announced, and the game starts.

- **The place itself is the lobby**, no extra room. Until the game begins every normal voice reaches everybody at more than half its strength. Whispering, talking low and shut rooms work as always.
- **The lobby is a page in the folder**, so nothing floats in view. It says who is here and suggests how to play with that many.
- **The suggestion:** on the classic board six leave out Italy and five leave out Italy and Germany (rulebook of 2023, p. 16, read by another thread). With fewer, the rulebook gives everybody several countries, which the game cannot do; the page says that its suggestion is a guess then. The Ancient Mediterranean and American boards go by the hardest starts in our bot games (`docs/map-balance.md`), Machiavelli by a guess, and the page says so.
- **A country nobody plays** keeps its pieces; they stand and defend. A friend who comes late can still take it.
- **The host** is whoever came first. They can change who is left out, switch the draw off (then everybody gets what they asked for at the door), hand the part on, and begin. Anybody can choose to watch. If the host leaves, whoever has been here longest takes over; a host who only lost the line gets it back.
- **The server draws** (`Meet.Begin`), not the host's browser, so nobody can steer it, and each player alone gets the key to his seat.
- **Announcement:** one country after the other, on the note, the clock at the table and the folder; each player takes on the looks of his country as he is called, one's own comes last. No clock runs until all have tapped Ready, on Machiavelli too.

## 42. Maps on the walls are live and sharp, and codes stay in sight (2026-12-29)

From the owner's notes on the demo, 20:00 to 20:17 UTC.

- **Every map anywhere is the live game.** No map is decoration; the airship's old charts became engravings (a ship, a balloon, gulls, a propeller). All wall maps hang from the start, so none pops in, and share one sharp picture (`villa/wallmaps.js`).
- **Classic uses the gentle shapes** (`calm_gentle*`) on the big table. The folder's map keeps the true shapes; he has not said anything about that.
- **Only bold three-letter codes lie on the table**, turned to the reader. Each has several places, and the one used is chosen by what stands there now, so no tank, boat or star ever covers one (`map-source/names.py`, `Core.boardNames`, check: `web/e2e/codes.js`). Some boats were moved to other docks for it (`map-source/harbour.py`).
- **Water** is one blue nothing else has, with lines along the shores and italic codes, so small seas are not taken for land.
- **The folder has a Close button** on screens; he could not find the way out.

## 43. A lift one rides, and a piano (2026-12-29)

The owner: "can the piano be semi-functional, and can the elevator actually do an elevator animation if you go into it?", only if both cost next to nothing; and that lifts are sometimes fine in a headset, "so we could try it".

- **The lift** (`villa/lift.js`): whoever stands in the cage for a moment is taken along. The curtain closes, it starts and stops gently and never goes faster than 1.7 metres a second, about 14 seconds in all. Others see the cage go. No button is needed.
- **Whoever wants no ride** presses "Be there at once", at any moment of the ride (F, the button, or a click while the mouse looks around), or sets it for good under More. It is the setting from the start where the device asks for less motion.
- **What it costs:** nothing at rest. The cage that moves is cut out of the ship's own model, and drawn only while somebody rides.
- **The piano** (`villa/piano.js`) plays by mouse, finger, or bare hands in a headset, and on the number keys. It carries as far as a voice and is not heard in the shut rooms. The server passes on only the number of the key.
- **What it costs:** 0.19 MB of real recordings (Salamander Grand Piano by Alexander Holm, CC BY 3.0, credited in `villa/sounds/README.md`), fetched only when somebody comes within six metres. Its five octaves are made out of eleven recorded notes.

## 44. Calmer codes, no seats at the table, a fall that always falls (2026-12-29)

From the owner's notes on the demo, 21:30 and 21:33 UTC.

- **Codes** looked "a little bit comically large" on some spaces. They now grow only a little with distance, are stretched at most 1.9 times instead of 2.5, and are smaller on the American board with its many spaces. Far ones are smaller to read in exchange; the folder's map stays the place for those. Numbers: `EM`, `GROW` and `LONG` in `map-source/names.py`.
- **Nobody sits at the big tables**, in any world: "you kind of can't see the whole game board". The chairs stay as furniture and stop nobody. For somebody who plays from a real chair in a headset, the floor there rises until their eyes are about as high as those of a standing person; the others see them standing on the floor.
- **The villa's waterfall always falls.** It no longer parts for an open grotto; one walks through it. How it shows that the grotto is locked: section 45.
- **The old men are always there** wherever they can be seen from. The check for it went over the whole floor of all four worlds.

## 45. The water itself is the grotto's door (2026-12-30)

The owner wanted to see that the grotto is closed; the lantern of the day before did not say it, and an iron gate "thematically doesn't make sense with a waterfall" (00:13 UTC). One must still be able to see through.

- **Open:** a light curtain of single strands, with the candlelight of the cave between them. The steam behind it hides who is inside from afar.
- **Locked:** one heavy white wall across the whole entrance, bulging forward and foaming at the foot. The two differ in shape and density, not only in color. It takes a second and a half to change.
- **Both** always fall, and both clear at eye height for whoever stands right at them. Locked, the water stops one, and there one knocks.
- **Sound:** a real recording of a small stream, within seven metres of the fall only, light when open, deeper and stronger when locked (`villa/water.js`). Never at the main table: the owner rejected steady water there.
- The lantern is gone. Check: `web/e2e/grotto.js`.

## 46. When the game itself goes wrong, the players put it right (2026-12-30)

The owner: a glitch must not ruin a game after seven hours. If everybody agrees that something went wrong, one of them sets the board, the season and the year right, and the game goes on, without anybody leaving or restarting anything (01:01 and 01:05 UTC).

- **Where:** in the folder, "More", "Something went wrong". It stays out of the way otherwise. The plain page has the same.
- **First choice: go back to an earlier turn.** One leafs through the turns on the map and proposes one. The others see that turn on their own maps before they answer. Nothing can be rebuilt wrongly this way.
- **Second: correct the board by hand.** The players pick one of them. The clock waits. That player changes pieces, owners, season and year (in Machiavelli also garrisons and money) by tapping the folder's map. Everybody then sees the new board with the changed places marked, and a list of the changes. One no hands it back to be changed.
- **The last correction can be taken back**, by the same vote.
- **Everybody's yes, each time.** Those who are out of the game are asked too, because being out may be the mistake. Whoever is away is not waited for, but more than half of the players still in the game must be here. After a change nobody's clock runs until all have pressed Ready.
- **Nobody can block it for ever:** if the one who corrects drops out for three minutes, the board stays as it was; the others can also go on without the correction.
- **Fog of war: only going back.** Whoever corrected the board would see everything. The server refuses it; the button is not there.
- **The host can no longer** go back or change the board alone once others are playing. Alone at the table it still works at once.
- **A finished game can be reopened** this way, since a glitch may have ended it.
- **A half-done correction survives** a restart of the server and a page reload on the same device.

Code: `Manners.cs` (votes), `BoardEdit.cs` (building and checking the board), `GameFlow.Correct` (keeps the earlier turns), `index.html` ("putting the game right"). Checks: `RepairTests.cs`, `web/e2e/repair.js` for both boards, `web/e2e/boardedit.js` for the plain page. The VRChat version does not have it yet.

## 47. Leonardo finally got a budget (2026-12-30)

The owner's words (01:07 to 01:44 UTC): "try and put in as much weird period invention stuff as we can", "Leonardo finally got a budget", then "build it and put it in and i'll decide what to take out", and that things like the viola can be played by hand like the piano. (45 and 46 are the grotto's water and the putting right of a broken game.)

- **Outside:** he picked "rows of screws" on the card: the linen hull full of hot air lifts, six of Leonardo's screws on struts beside it push and steer.
- **Inside, fourteen inventions.** Eleven are from Leonardo's own drawings or notes; the planets, the lion and the wax animals are only told of by people who wrote about him. What each does in the game is our idea. Sources and dates: https://claude.ai/artifact/NMka5cU5ZAqZSCzMh5kzX5.
- **They follow the game:** the water clock fills through the turn and its bronze man strikes the bell when time is up; the drums beat when the orders are opened; the lion opens its breast, full of lilies, at the end of a year; each power has a planet, larger with every city. The knights lift their visors to whoever comes close, the wheel that was to turn for ever takes a push and stops, and in the covered cart a lens throws the real war below onto the table (with the fog of war, beside the live flat map).
- **The viola organista** is played like the piano (`villa/piano.js`, `sound: 'strings'`), with real cello and viola recordings from the University of Iowa. It also gives the ship's music a body: `S.music` names its crank, lever and knob for the music player.
- **Nothing blocks a way:** all routes are as wide as before (within 5 cm).
- **What it costs:** see `mockups/worlds/airship-source/README.md`. Parts far away are neither moved nor drawn. Never tried on a headset.
- **To take one out:** delete its call at the end of `airship-source/inventions.py`, compute the light again, and drop its block in `mockups/worlds/leonardo_inventions.js`.

## 48. The music comes from a gramophone one can touch (2026-12-30)

The owner wants the "radios to be physical objects that can be adjusted in the main rooms" (01:01 UTC) and agreed with a gramophone for the 1901 worlds (01:05 UTC); on Leonardo's ship it will be his viola organista.

- **The station is everybody's, the volume is one's own.** Anybody in the main room may change or stop it, no vote; the others are told who did. All hear the same bar of the same record. No record repeats before all have played.
- **It gets quieter with distance**, and nothing carries into a room with a door.
- **The controls are on the object:** a slider, "Next" and "Stop" on a sloping desk, with a brass plate that names the station. The horn stands steeply so that it never covers them. On a screen the keys F, G, H and J do the same.
- **It stands off to the side, beside something it belongs to** (the owner, 2026-12-31): at the end of the long bench in the villa, between the bar and the sofa in the Iron Wheel, between two armchairs in the airship's lounge. Never near the board.
- **The made-up wind noise in all rooms is gone.** It came from the first mockup, was louder than the music, and the owner had rejected such sounds. Which real room sounds come instead is still open.
- The files are not in the repository: `scripts/fetch-music.sh` gets them; the demo carries six.

## 49. A board one walks on (2026-12-30)

A friend of the owner had the idea, and the owner asked to try it in one world: make the floor the board, so that one can walk about in it, with full names, larger small spaces where needed, and pieces that stay physical but stop nobody (07:37 UTC). "The whole environment should still look classy" (07:38 UTC). It must still be possible to see all of it.

- **Its own entry at the front door**, "The villa, map on the floor", beside the villa with the table, so that the two can be compared. Classic board only for now. Nothing in the other worlds changes.
- **The hall suits it best:** it is high, round and open, and has a balcony over half of it. The board is 9 by 8 metres, inlaid in the stone floor with a rim of walnut and brass. The table, its stools and two plants are gone; fire pit, gramophone and hanging map stay.
- **Every name in full.** 23 crowded spaces are half again as large or more, the most Belgium, about three times; the open Atlantic, the Norwegian Sea and North Africa pay for it. Who touches whom is checked against the rules: nothing changed. The folder's map keeps true shapes.
- **Names like on a printed map** (the owner, 2026-12-30, 17:43 UTC: the names that turned and moved aside, each by itself, looked "kind of messy"; 17:44 UTC: turning matters less on a floor, "because anyone can walk anywhere"). All names lie level, north up, and never move. Four sizes, by how large the space is. The piece stands in its own spot above the name with the star beside it, wherever there is room; else beside or under it.
- **Units in logical places** (same day, "like boats on the correct coast"): armies inside their land, fleets in the water at the middle of their land's own shore, Spain, Bulgaria and St Petersburg with a harbour on each coast (the floor had lost the second ones). Two tight spots: St Petersburg's southern fleet lies at the end of its narrow gulf, without a gangplank, and London's lies north of the strait so that Belgium's has room. Checked with a unit in every space: no name, star or other unit is covered.
- **What that costs:** whoever looks from the north reads upside down and has the pieces in front of the names. The way in and the middle of the balcony are on the south side.
- **Pieces** are a fifth smaller than at first, about 27 to 37 cm long and 12 cm high. One walks through them; they stop nobody.
- **Seeing everything:** the balcony's railing is curved glass in a shoe of brass here, because the wooden rail hid 11 to 27% of the board. Beside the stair the whole board is in plain view and in one picture; anywhere else along the railing 94% or more (mostly the edge of the balcony hides the rest). The game clock, whose back stood in the view, hangs beside the wall map here. On a screen the gaze goes down a little on the board, and over the rail on the balcony. In a headset nothing moves the view.
- **Open:** how fast it draws on a headset. The board now fills much of the view, and its drawing costs more than a plain floor. Names far across the board are small from eye height; the folder, the wall maps and the balcony are there for that.

**Second version, the same evening** (replaces the look, the sizes and the lettering above). The owner, 19:01 UTC: room larger, text coherent "like a map", "less like a playmat"; 20:46 UTC: picked "engraved in the stone" from three pictures; 20:47 UTC: the widened room of those pictures looked off from the balcony; 20:48 UTC: "it should look like how maps look".

- **Why the room looked off:** the villa's hall is held together by a round wooden floor under its round roof. That floor was gone, a rectangle lay loose in its place, and in the pictures only the floor had been widened, not the roof.
- **The whole house larger instead:** every part of it by 1.15, roof, trees and balcony included, so the proportions and the painted light stay those of the villa. The hall is 21 m across, the map right under the opening in the roof, with a compass ring in the slate of the sea round it and paving joints under the ribs of the roof. The fire pit is a little smaller and further out. In `places/floor.js` that is one number, `LARGE`; the model and its shaders keep the villa's measures.
- **Engraved, not laid on:** the map is the hall's own stone, cut; land is bare stone, owners are a tint along the borders, the sea is slate with lines along the shore. The seven colors are quieter and differ in brightness where red-green color-blind eyes need it (France and Russia, Austria and Italy).
- **Names first, as in an atlas:** the empty map is lettered first, level and in the middle of the widest part of each space, lands in capitals, seas in slanted small letters, a few fixed sizes by the size of the space. Then come harbours, stars and pieces, wherever the lettering leaves room. 
- **Pieces** are about 9 cm high now, because the map is smaller.
- **Real shapes, wider board** (the owner, 21:25 UTC: size "a little larger", ring and names good, but the enlarged spaces make Europe "feel a little weird to look at"; the board need not be square). The map no longer comes from the table's `calm` shapes. `map-source/floor_map.py` starts from the real coastline of `europe.json`, crops empty ocean, Africa and Russia, draws the whole map 15% wider than it is, and puts a soft magnifying glass on whole regions (Britain, Italy, the Low Countries, Denmark), never on single spaces. 8.1 by 6.5 m; the ring and hall are unchanged. All touching pairs match the rules; Denmark reaches Sweden across the Sound, and Gibraltar is held open for that. Now every name is level, also the Gulf of Bothnia; Edinburgh and Liverpool reach over their coast.
- **Other levels:** mock-ups only (project files, floor-board/other-levels): it fits the Iron Wheel (7.7 m), Leonardo's ship (Italy, 6.9 m) and, smaller, the 1900s airship (6.4 m).

Code: `villa/places/floor.js`, `mockups/worlds/house_floor.js`. Made by `map-source/floor_map.py`, `map-source/floor_names.py` and `house-source/floor.py` (the light). Check: `web/e2e/floor.js`.

## 50. Every locked room can be knocked at, and shows who knocks (2026-12-31)

The owner: "there should be the ability to knock and join and like see who's knocking, like no matter what, right?" (20:57 UTC). It holds for every room that can be locked, in every world, those still to be built too.

- **Whoever knocks is named to those inside, with the country; several at once are all named,** and any of the first two can be let in, or all kept waiting (a sign in a headset holds three buttons). Before, only the first was shown, without the country.
- **How visible the people inside are may differ from room to room.** Seen by everybody: sky jacuzzi, both baskets, bathing ball, Leonardo's bathhouse (its sides are open). Seen by whoever steps up to the window or the water: planning shack, grotto, engine car, ballast bath, the Iron Wheel's bathhouse, covered cart. Only one or two at a time through a small glass: shell, treaty vault (the least visible).
- **One room where nobody sees who is inside is possible,** the owner's choice; none is so now.
- `node web/e2e/knock.js <address> <world>` checks every room with three people knocking.

## 51. Nothing on the table's map stirs or fades (2026-12-31)

The owner about the table: "a weird effect where the map um, is like fades in and out, right? And I don't want anything like that. I just want like maybe the things to move on top of it" (21:43 UTC).
The cause, found in the battle trial: the three-letter codes made room for the pieces (42), and all of them faded out and in for it.

- **Each code now has one place for good, clear of every spot a piece can ever take.** So 42 still holds: no piece covers a code. Where space is short the letters are up to a third smaller.
- **Only for whoever walks round the table** the letters still turn towards them (39), where they lie, without fading. Nobody else sees that.
- Ownership colors still change on the map, softly, as they always did.
- `web/e2e/codes.js` checks it on all four maps: no code under a piece, not one letter moved while pieces come and go, hardly any two codes touching (none on the two main maps, 2 and 3 pairs on the two extra ones, over all eight sides).

## 52. The Iron Wheel's great war table, a large live map and a clock of falling cards (2026-12-31)

The owner did not want the walk-on map in the ships: "The board just feels like classier", but with "a really high quality large map somewhere in the room", which must not stand in front of the panorama, and with the time prominent in every room, above all right over the board (19:46 and 20:56 UTC).

- **A low, wide table:** the board is 4.6 m instead of 3.4 and lies 66 cm high, so that one looks down on it from every side. Classic carries the map of section 49 in the colors of an old atlas: near-black green sea, ivory land, brass lines, owners as a tint. The other boards keep their own look, only larger.
- **The names are printed into the map:** full names, always in the same place. Nothing on the map moves, turns or fades; only pieces and ownership change (his words at 21:43 UTC). From the north they therefore read upside down, as on any printed map.
- **The large live map** (2.85 m) hangs on the back wall beside the vault. At the gallery's edge it hid the Earth from below. The bench behind it is no longer offered as a seat.
- **The clock** is a black and brass lantern with four faces over the table, and a small one over the live map of each lockable room. Whole minutes, seconds only in the last one. Everything on it, also the word and the season, changes by a card that falls ("They should all be like things that flip", 21:28 UTC). Nothing moves in between. What players ask each other still appears on it, in the place of the season.
- **On the demo page only** until the owner says yes to the main game. **The first table is one switch away:** `GRAND` in `villa/places/wheel.js`, or `/villa/?w=wheel&table=first`.

**The date falls too, and is large (2027-01-01).** "The spring 1901 thing should also be a flip thing. You know, just like the numbers should be" (20:37 UTC). It did fall, but as one small plate nobody could make out. Now the season is a card with letters as tall as the year, and every digit of the year has a card of its own: from Spring to Fall only the season falls, at the new year the season and one digit, one after another from the left. What players ask each other is written across the same five cards. The villa, and the villa with the map in its floor, have this clock instead of the painted one (`wide`: season above the year, beside the minutes). The first airship and Leonardo's ship have no such clock: the first is being replaced, the second has its water clock.

**Wider, and one may walk on it (2027-01-01).** "Keep the table at 6.2 meters wide, but have ... little stairs and maybe 2 sides of it to walk up onto it if you want to ... But to keep it mainly as like a table for aesthetics" (01:57 UTC). This replaces the 4.6 m above:

- The board is 6.2 m wide and lies 54 cm high. Two small mahogany flights, each of two treads, stand at opposite corners (west side at the southern corner, east side at the northern one). Elsewhere the edge stops one, from below and from above, so nobody steps up or falls off by accident.
- The round carpet is gone, because the table had outgrown it. Its shadow was in the picture of the floor; four strips there show the same floor beside it, moved by whole tiles, so that the checkers run up to the table.
- On a screen one looks down a little while on the map, as in the villa with the map in its floor (`top` in the place file, docs/world-contract.md).

Code: `mockups/worlds/wheel_war.js` (table, map surface, frame), `mockups/worlds/flipclock.js` (the clock, for any world, with its colors as a parameter). Checks: `place.js`, `walk.js` and `knock.js` with `wheel`. Never on a real headset.

## 53. The orders are read by the voice of God, and pauses follow what an order means (2026-12-31)

The owner picked the voice of God and the pace "by importance", with "slowest" as an option, and wants people to grasp what each order means as it is announced. The game cannot know what was promised, so it judges by deeds.

- **Levels, with the silence after them** (by importance): quiet 0.45 s; a further support 1.1 s; an answer to something (a hold or a departure under an attack already read, a place two countries want, help for another country) 1.7 s; an attack 2.4 s; a first attack after at least two turns of peace 3.2 s; an attack on a country that helped, or was helped, in the last two turns 3.8 s. My numbers, not confirmed by the owner.
- **A pause gives nothing away.** It rests on the board before the turn, earlier turns and orders already read, never on what is still to come; in fog of war only on what that listener sees and hears.
- **In fog every player has a closed-up timetable.** Results start for all when the longest is through, plus up to five random seconds. Whoever waits knows that somebody heard more (docs/fog-of-war.md).
- **A fleet goes to a coast** (the owner's words): "to the coast of Norway", "to the south coast of Spain".
- **On the table** (`villa/aloud.js`): each order is drawn as a strip in the country's color while it is said, a light from above follows it, and a line at the foot of the screen (in a headset: the usual line of text) gives the words and the reason. The board, on the table and on the walls, stays as it was before the turn (`announce.aloud.before`, also for whoever comes in just then). Then everything happens at once: whoever got through goes, whoever was stopped turns back halfway, whoever was thrown out falls over. Battles with fire and smoke are another thread's work and not in yet.
- **The voice is put together from recorded phrases** ("Picardy supports" + "Burgundy to Belgium."), 1,014 for the classic map, one small file for each province, and only the turn's are fetched. Their words are exactly those of `Announcement.Spoken`, so change both or none (`mockups/reading/vocab.py`). Other maps get words and arrows without a voice. Each player can set the voice to loud, soft or off.
- **The host can skip to the results**, and choose "slowest" between turns (folder, More).
- **State:** in the main game since 2027-01-01, on the owner's yes. Every game that starts in a lobby reads "by importance" (`Meet.Announce`); games made on the ordinary page choose their own speed. In VRChat the fixed times stay.

- After a server restart in the middle of a reading, the reading goes on (`Aloud.PickUp`); nobody finds the new board early. `web/e2e/aloud.js` checks it, with and without fog.
- In fog, whoever is through early reads "The others are still hearing theirs." until the results come for all at once. In the demo nobody waits for the simulated players (`WebGame.Deaf`).
- The Sounds button also silences the voice, and the demo now starts with sounds on, like the real game (the music stays off until somebody turns it on).
- A board whose countries are not recorded (Machiavelli and the extra maps) has the captions and arrows, but no voice at all, rather than a voice for some lines only.

## 54. The end of a turn brings everybody back to the war table (2027-01-01)

The owner's wish: it must be very clear that the clock runs down; then about 30 seconds to come back; then whoever is missing is moved to the table and the orders are read.

- **One minute left:** a counting line on the screen, wherever one is, and a soft bell (`clock_low`, a cue he approved). It adds "Your orders are not in yet." for whoever that is true of. In a headset the same words appear, and the controllers buzz; the words do not count, because moving text in a headset is tiring.
- **The turn is over** (time up, or all orders in): up to 30 seconds (`web/Parley.Web/Gather.cs`), and less as soon as every player in the place stands at the table. All there already: no wait at all. Nobody who only looks on, has left, or plays on the ordinary page is waited for. Until the reading begins no order is sent to anybody's browser.
- **Then** each browser whose player is not at the table sets them down there in the dark of a short blink (`villa/muster.js`): out of lifts, up from seats, and out of locked rooms, whose doors open once they are empty. Nobody is held: after that one may walk away again. Whoever stands or sits in a real chair stays as they are; only the place around them changes.
- **A headset that is taken off** holds nobody up. Put back on while the orders are still read, it is at the table; later, it is where it was.
- "At the table" means: in the main room, on its level, at most about 3.4 m from the board.
- The number clocks count these 30 seconds too, by falling cards.
- Only with the paced readings (by importance, slowest). `web/e2e/muster.js` checks the rules and every lockable room in all five places.

## 55. The Iron Wheel's lookout casts off, and its telescope works (2027-01-01)

The owner picked it from pictures ("the lookout cast off ... straight ahead of the hall, and everyone at the table can watch"), kept the visitor at the gate, and loved the working telescope. In the demo only; the main game waits for his yes.

- **Casting off is the lock.** Whoever presses "Cast off" on the lookout locks it, and it hangs out in space on its cable, 23 m ahead and a little higher, in full sight of the table. Nobody can hear who is in it; anybody can see them. "Back to the ship" brings it home; so does its being empty.
- **Visitors** ring at the gate, as at every locked room, and are named with their country. Let in, they step into a glass bell that runs over on the cable. Whoever wants to go home alone is fetched by it.
- **The ride** never turns and never tilts; the ship stays in sight. "Be there at once" ends it for the one who asks; without rides (the same switch as the airship's lift) one is always there at once.
- **Nobody is really moved** (`villa/drift.js`): floors, doors and voices keep their places; only the picture is drawn from where the room or the bell hangs, for each player. So knocking, the live map, the clock and the end of a turn work out there as everywhere.
- **The telescope** (`mockups/worlds/telescope.js`, any world can use it; its header says how): touch a place on the lookout's live map, and it turns there. Everybody on the lookout sees the same land in its round glass, with the fires, camps and ships that are really there. Adrift it sees twice as near, because out there nothing shakes it. It is drawn from what the server sends each player, so fog of war gives nothing away; checked with France: fires and units only where France can see.
- Out there one looks back at the whole wheel, in a simple form of its own (`wheel_adrift.js`, colors through `ring`).
- The first lookout is still there: `ADRIFT = false` in `villa/places/wheel.js`, or `/villa/?w=wheel&lookout=first`.
- Checks: `web/e2e/drift.js`, and `knock.js`, `walk.js`, `place.js` for the wheel. Never tried on a real headset.

## 56. The ocean liner airship, and how its sidecar goes down (2027-01-01)

A fifth world, `?w=liner`, for the demo page only; the 1900s airship stays as it is and the main game waits for the owner's own yes.
Plan 1 of his picks: map room in a globe of glass at the bow, two stairs to a balcony, saloon on two floors, lockable bar and bath, pigeon post, sidecar, a loft behind a painting, a lift to the terrace on the balloon.

- **Sidecar.** Whoever locks it goes down 16 m in it, in sight of everybody at the hatch. Visitors ring there, those below read who it is, and an open cage of cane takes them down (the owner's pick, an elevator). Somebody who leaves alone is fetched by the same cage. Nothing really moves, only the picture is shifted, so no floor slides under anybody; "Be there at once" skips the ride, and whoever has asked for no rides never gets one. `villa/winch.js`, sister of `drift.js`. The cage's place on the car's floor stays free, and it waits up to five seconds for somebody standing there.
- **Large lettering.** The hanging map in the saloon is a drawing of its own with larger names (`*_far.json`), because everybody must be able to read it from across the room. By calculation the smallest names carry about 10 m.
- **Telescope.** On the balcony, the Iron Wheel's, smaller and on a wooden stand; it looks at the real places of the board from the height of the ship.
- **Triangles.** Faces that nobody can see from any place one can stand are taken out of the model (`cull.py`). Limit 190,000 with every piece on the table.

## 57. Every level lighter, and the sidecar looks like a sidecar again (2027-01-02)

The owner found every level of the demo page choppy on his computer, and the new airship crashed on his phone. Measured in software drawing and in Firefox 157, never on a real graphics chip or phone: the work for one
picture had not grown between versions, so no single change explains all of it. What was found and changed:
- **Airships:** sky, land, smoke and clouds were painted first and without a depth test, in full behind walls and floors, about 40 percent of each picture. Now they come last (render order 40 to 44) and only where they show.
- **Memory on a phone:** the wall map was 4096 wide with a second canvas as large, and every large picture stayed open after it had gone to the graphics chip. Now 2048 on a phone, the second canvas is let go, large pictures are closed after the first frame (`release` in lighter.js) and open one after the other (`Core.slim`). Villa about 530 to 295 MB by our count, the liner about 655 to 390.
- **The brake for slow machines** waited for 34 ms a picture, but a screen of 60 Hz drops to exactly 33.3, so it never pulled; and a change of window size undid it. Now pace.js: line at 21 ms, judged by the middle picture, and it also gets sharper again. It starts at 3 million points at most, 1.1 on a phone.
- **Telescope:** draws only for people on its own floor, and slowly unless one stands at it.

**The sidecar** had become a round basket when it moved to the round hatch. The owner wants it to look like a sidecar, a smaller companion of the ship's balloon. It is now drawn by the page (`Core.linerSidecar` in liner_winch.js): a long cotton hull with
seams and the balloon's eight tail lobes, a padded leather rim, a mahogany table with a larger map, four thin lines. The floor and hatch stay as they were, so at home the hull lies slack under the belly and fills out on the way down.

## 58. The speed fix went too far, and the demo page went back (2027-01-02)

- **All black airships were our fault.** `release` (57) closed pictures after their upload. When the browser took the graphics context away and gave it back, nothing could be uploaded again. Reproduced in Chrome and Firefox 157, and removed. Pictures stay open now. Counted again without it, a phone holds about 206 MB in the villa and 261 in the liner at the peak (our own count, not measured on a phone).
- **The owner still has the picture trailing seconds behind the mouse in every level** (Firefox 161, Mac with an Apple chip). His report shows 60 pictures a second, 5 ms each and about 30 ms from mouse to drawing, so the delay arises where the page cannot see it, or from the state of his Firefox. `villa/gate.js` (never more than one unfinished picture) did not help him. The cause is NOT found.
- **The demo page is back on the version of 2026-12-28** (commit 1fe3fbe), which runs fine for him after a restart of Firefox. The newer version has its own page for comparison. Nothing newer goes onto the demo page before he says so.
- **`demo/report.js`**: the button "Copy report" (demo only) writes down how the graphics run, and what ran during each stop over 200 ms. Nothing is sent.
- **pace.js** no longer lowers the sharpness after a few single long stops.
- **The airship's map table is flat again**, at its earlier size (3.4 m), with larger names; the owner disliked the large hollow one. Replaces that part of 56. *(Taken back the same day, see 59.)*
- **When only a part of the files is uploaded:** start the game from exactly the files listed on the page. The comparison page lacked `villa/people/mix.js` and showed a bare text field.

## 59. The owner's walk through the ocean liner airship, rounds 1 and 2 (2027-01-02)

- **Speed:** after a restart of Firefox the newer version runs smoothly for the owner, so it is back on the demo page. Separately, every reload kept about 600 MB in Firefox 161; `core.js` now hands everything back on leaving. On phones only, `villa/spare.js` closes pictures after upload and fetches them again after a lost graphics context.
- **Taken out on his word:** bartender and his sign, telescope, pigeons hanging in the air, the loft behind the painting. The cage of the sidecar's visitors comes up by itself. Simulated players no longer stand in tables.
- **Portraits:** serious state portraits, painted from the players' own figures (`airship-source/portrait_cast.mjs`, `portraits.py`, `portraits_oil.py`). Black velvet falls over the portrait of whoever is eliminated or has dropped out (`S.fallen` from `table.js`: `gone`, or `disorder`, which comes with pull request 34).
- **War table:** two to compare, both looking like the first one: a gentle hollow of 10 cm (stands there first) and a flat one with short names. Demo button "Change the war table". Replaces the large hollow table and the flat one of 58.
- **In the model, not yet baked:** wider saloon, finished bar, level floor in the map room right up to the glass (`FLATBOW`), pigeons in cages. `OPEN=0/1/2`: how the upper floor at the front opens; `BIG=1.25`: a rough look at a larger ship, pictures only. The light is calculated once the owner has picked the size, the front and the bath.
- **Order of pages:** every round goes onto the comparison page first, and onto the demo page only after the owner says it runs well.

## 60. The ocean liner airship grows behind the map room, with an engine room and a shower room (2027-01-02)

- **Size, on the owner's word:** the map room keeps its dimensions; everything behind the partition is 1.25 times as long and 1.2 times as wide, the upper ceiling 60 cm higher. Places stay written for the first plan and go through `villa/liner_size.js`; `airship-source/lux_big.py` does the same to the model. Back to the old size: see the head of liner_size.js.
- **Partition between map room and saloon, upstairs and down:** four to choose from in `airship-source/partition9.py` (`PART9=glass`, `curtain`, `portal`, `gates`). Built first with the glazed screen, his pick is open. Another one needs a new light calculation and, if its opening differs, `GATE` in `places/liner.js`.
- **Closed rooms:** the court is the ship's engine room, to port behind the saloon; the narrower shower room lies upstairs off the landing (`night_rooms.js`, `places/night.js`, `room_port9.py` for their openings). The old bath is gone. Whether a second stair leads from the saloon to the landing is the owner's open question.
- **Opera glasses** at every dining place (yes). **Captured flags** only with `?flags=1` (undecided). **Smoke between turns:** `front.js`, two lines in `liner.js` to take it out.
- **Nothing is drawn that cannot be seen from where one stands** (`S.seeFrom` in `liner.js`); the triangle check in `web/e2e/place.js` now counts what is drawn from the worst place. 181,000 with the Machiavelli board, 153,000 with Europe.
- **Simulated players** can find their way on two floors that lie above each other (`demo/company.js`). `put` in `villa.js` takes the height it is given, also out of a room on another floor.

## 61. The Iron Wheel's night pool, a room to walk into (2027-01-02)

The owner found the second round's picture "perfect" and the larger one wrong, so the pool is built as first drawn: round, one long window, a few candles, five old men who stare. Comparison page only; the main game and the demo page wait for his yes.

- **First view (owner, 2027-01-02, evening):** whoever comes in looks over the pool at the Earth. So the round door sits in the middle of the back wall, and the stair (first built where the port flower bed stood) goes down behind the war table, between it and the gallery. The old stair is closed and the floor there is whole again.
- **The shower niche** took the place of the sheet of falling water, which nobody understood: a tiled niche in the dark stone, one old man showering by candlelight. He is one of the five, moved, not a sixth.
- **Door:** round, with a small window. It locks; people knock and are let in by name, as everywhere. Live map and small clock on the back wall. One walks down steps into the water and stands.
- **Cost:** about 6,000 triangles for the room, its light calculated once. The pool and the ship above are never drawn together. With Italy on the table the whole world counts 189,964 of the 190,000 we allow (Europe 167,968): whatever comes next there needs savings first.
- **The lookout's belly** is flatter now (0.95 m), because it hangs before the window.
- **Two storeys above each other:** the list of pools in `places/wheel.js` also holds the one below; the hall must skip it, or whoever crosses the floor above it drops in (found with the simulated players, now checked by `web/e2e/walk.js`). `below` tells them about the stair.
- Walked through in Firefox 161 and Chromium: stair, door, water, lock, knock, let in, back up. Never tried on a phone or headset. `?w=wheel&pool=first` shows the ship without it.
