# Community variants: research and shortlist

*Second session. What is most played and liked, where it is hosted, whether it can be
downloaded with art, and its licence status. Then which ones Parley imports.*

## How this was researched, and its limits

- **Checked directly from this machine:** the Python `diplomacy` package (PyPI), godip
  (through the Go module proxy), and jDip 1.6.8 (SourceForge). Their files were downloaded,
  listed, converted and played with bots.
- **Could not be reached from this machine:** webDiplomacy, vDiplomacy, github.com and
  diplom.org pages directly. Facts about those come from web-search summaries and from
  general knowledge, and are marked as such. No current play-count ranking was found;
  popularity below is from community articles and the sites' own variant lists, not from
  numbers.

## Where variants live

| Project | Variants | Format | Art | Licence | Reachable here |
|---|---|---|---|---|---|
| **webDiplomacy** | Classic plus ~10 (World, Ancient Mediterranean, Modern II, Known World 901, Fall of the American Empire, 1v1 maps...) | PHP install scripts and database rows; map images are PNGs with coordinates | Yes (bitmaps) | Site code AGPL-3.0; variant maps from their authors, mostly no stated licence | No |
| **vDiplomacy** | 90 to 100+ (the largest library) | Same as webDiplomacy (it is a fork) | Yes (bitmaps) | Same | No |
| **godip** (Diplicity app) | 24: Classical, Ancient Mediterranean, Canton, Chaos, Classical Crowded, Cold War, Empires and Coalitions, Europe 1939, Fleet Rome, France-Austria, Hundred, Italy-Germany, North Sea Wars, Pure, Sengoku, 2020, Unconstitutional, Vietnam War, Western World 901, Year 1908, Youngstown Redux and others | Go source code (map graph built in code) | **Yes, SVG** per variant, with flags | **GPL-3.0** (checked) | Yes, via proxy.golang.org |
| **jDip** | 14 packs, ~25 variants: Standard and its family (1898, Crowded, Fleet Rome, Shift-Left/Right/Around, 5- and 6-player), Hundred, Youngstown, Chaos, Sail Ho!, Milan, Asia, Imperium, Loeb9, Octarine, Root Z, Modern, Pure | XML (adjacency + variant definitions) | **Yes, SVG** (jDip-style: clickable provinces, unit spots) | **GPL** (jDip itself; variant maps from their authors) | Yes, SourceForge |
| **Python `diplomacy`** | 14: Standard, Modern, Ancient Mediterranean, Colonial, World, Pure, and small/test maps | DPjudge `.map` text | SVG for 4 (Standard, Modern, Ancient Med, Pure) | Package **AGPL-3.0**; maps from DPjudge authors; SVGs are jDip's (GPL) | Yes, PyPI |
| **DPjudge** | Hundreds (the historical judge library, including **1900**) | DPjudge `.map` text | Some (PostScript/bitmaps) | Varies; mostly unstated | No (GitHub) |

## What is most played and most liked

1. **Classic (Standard).** By far the most played everywhere. Done: the default map.
2. **1900** (Baron Powell). The most acclaimed classic-map improvement: same rules,
   redrawn map to fix balance (France and Russia strong, Austria and Italy weak in
   classic), one special rule ("Russian Steamroller"), starts 1900, still 18 centres to
   win. Described as one of the most popular variants on the judges and played in postal
   and tournament play; webDiplomacy forum users call it "tried-and-true and critically
   acclaimed". Powell himself later wrote that he cannot claim 1900 is clearly better
   balanced than classic (Germany may be a little strong). *Sources: Diplomatic Pouch
   articles, webDiplomacy forum (via search).* **Not available from any source reachable
   here**: it is on DPjudge (`.map`, which Parley already imports), vDiplomacy (PHP), and
   as a PDF map on diplom.org. No open licence found.
3. **Ancient Mediterranean.** Five powers, widely hosted (webDiplomacy, vDiplomacy, godip,
   Python package). Done: installed with picture.
4. **Modern / Modern II.** Ten powers on a modern Europe. Installed with picture.
5. **World / Known World 901 / Western World 901.** Large maps (World has 17 powers).
   World and Colonial import from the Python package (no picture); Western World 901 is in godip.
6. **Hundred.** Three players; the usual answer to "only three of us tonight". Installed
   (jDip) with picture. Also in godip.
7. **Youngstown (Redux).** Ten powers, Europe plus Asia. jDip's original installed with
   picture; the Redux version is in godip.
8. **Chaos.** 34 players, each with one centre; party-size. jDip and godip. Starts with a
   build phase, which Parley maps cannot express yet.
9. **Small-group maps:** Cold War (2 players, godip), Sail Ho! (4, installed), Pure (7
   provinces, installed), France-Austria and Italy-Germany (2, godip).
10. **Fog of War and Gunboat** are popular *rule modes* (hidden map, no talking), not maps.

## Recommended shortlist for Parley

Chosen for: popularity, player counts that suit a VR group (2 to 10 people), art
available, and no special rules Parley cannot play.

| Priority | Variant | Players | Source | Status |
|---|---|---|---|---|
| 1 | Classic | 7 | Python package (data + jDip SVG) | **Installed, default** |
| 2 | 1900 | 7 | DPjudge `.map` (importer exists) | **Blocked here:** source not reachable; special "Russian Steamroller" rule not supported. Next session: fetch DPjudge's 1900 map from GitHub at setup and check the importer's warnings. |
| 3 | Hundred | 3 | jDip | **Installed** with picture |
| 4 | Ancient Mediterranean | 5 | Python package | **Installed** with picture |
| 5 | Modern | 10 | Python package | **Installed** with picture |
| 6 | Youngstown | 10 | jDip | **Installed** with picture |
| 7 | Sail Ho! | 4 | jDip | **Installed** with picture |
| 8 | Cold War | 2 | godip | Not yet: needs the godip exporter (below) |
| 9 | Western World 901 | 7 | godip | Not yet: godip exporter |
| 10 | Chaos | 34 | jDip / godip | Not yet: needs "start with a build phase" |

Also installed because they cost nothing once the importer existed: 1898, Fleet Rome,
Milan, Asia, Loeb9, Root Z (jDip, all with pictures; all play through bot games).
Not installed: Imperium (no home centres; needs special build rules), Octarine (data
error in the pack: a fleet starts inland), Chaos (build-phase start).

## Importers

| Format | Covers | State |
|---|---|---|
| DPjudge `.map` | Python package's 14 maps; DPjudge library including 1900 | Done (first session) |
| jDip XML + SVG | jDip's packs | **Done.** jDip's Standard converts to exactly the same board as the DPjudge Standard, link for link (test `JdipStandardIsTheSameBoardAsDpjudgeStandard`) |
| jDip-style SVG pictures | Python package and jDip | **Done** (`parley import-svg`) |
| godip | 24 variants with SVG | Not yet. Plan: a small Go program run at setup that loads godip and writes each variant's graph, centres, units and SVG as JSON; then a C# converter. godip's SVGs are a different layout from jDip's, so the picture matcher needs a second mode. |
| webDiplomacy / vDiplomacy | 100+ variants | Not planned: maps are PHP code plus bitmaps; sources unreachable here |

## Licence summary

None of these variants carries an open-content licence for the map itself. They are
distributed inside GPL/AGPL software and have been shared freely by their authors for
decades. Parley fetches them at setup and never commits them (THIRD_PARTY.md). Using them
in a published VRChat world needs a per-variant check: ask the author where one can be
found (Powell for 1900, for example), or redraw the art over the adjacency data.

---

## Update 2026-12-28: which maps to add next (for the friends game)

*Third session, two rounds. Question: which popular or well-regarded maps should join the
game, judged by player count, live play in one sitting with voices, readability on a table in
a headset, and a theme that can carry its own characters and room. Research only.*

### What was checked, and its limits

- **Opened 2026-12-28:** webDiplomacy and vDiplomacy variant pages (play counts); diplom.org
  variant directories and its 1900 pages; the Diplomatic Pouch's 1996 article on Hundred;
  the Pouch's "what are the best variants" appendix (lists from 1981 to 1988); a 2008 post
  recommending 8 to 10 player variants; Wikipedia's Diplomacy and Colonial Diplomacy pages;
  a Diplicity announcement (2020); podcast episode summaries; two forum threads.
- **There are no ratings or rankings anywhere I could reach.** "Popular" means games played
  (two sites, counted differently, so compare within a site only). "Well regarded" means
  individual writers and a few awards, and most of it is old (1981 to 2008). Several forum and
  podcast pages show no dates; that is said where it matters.
- **Not opened:** godip's own site, DPjudge, Backstabbr, Reddit. Their list is from earlier sessions.

### Games played

| Map | Players | webDip played | vDip finished | Loads today? |
|---|---|---|---|---|
| Classic | 7 | 1,502,639 | 2,018 | Yes (default) |
| Ancient Mediterranean | 5 | 14,877 | 811 | Yes, with picture |
| Modern Diplomacy II | 10 | 4,684 | not in top 12 | Modern yes (II unchecked) |
| World Diplomacy IX | 17 | 3,202 | not in top 12 | World yes, no picture |
| Fall of the American Empire IV | 10 | 2,992 | 2-player "Civil War!" 2,555 | No |
| Zeus 5 | 7 | 86 | vDip "World War II" (5p) 766 | No |
| Chaos | 34 | 366 | | No (start-with-builds) |
| Known World 901 | 15 | 26 | | No |

Two-player maps on the classic board: France vs Austria (webDip 42,946; vDip 3,634), Germany
vs Italy (25,629; 2,397), England vs Turkey (vDip 2,640). Cold War (2p): webDip 1,387; vDip 3,450.

### Well regarded or conceptually interesting, one by one

**Seven players (most of his nights)**

- **Classic** is the benchmark; everything below is "a change from classic".
- **Colonial Diplomacy** (7: Britain, Russia, Japan, Holland, Turkey, China, France; Asia, late
  1800s). Twist: a Trans-Siberian railroad only Russia can use, and the Suez Canal as the single
  choke point between the Red Sea and the Mediterranean. It is the only variant here with
  outside awards: a commercial game, Origins Award for best pre-20th-century board game 1995
  and a Games 100 award (Wikipedia, page copy 2026-09-04). It loads today (no picture) **but only as a bare map**: checked against the
  Python package's `colonial.map` (a 1870 start): it has no rules lines, so the Trans-Siberian
  railroad does not exist and Egypt is an ordinary coastal province (fleets can step Med to Egypt
  to Red Sea, but there is no real canal rule and no canal convoy). Parley's importer would also
  ignore any rule it does not know. Railroad and Suez need new engine rules; without the
  railroad Russia loses its defining power. The package's start may also differ from the board game.
  Caveat: webDiplomacy lists it as disabled, so I found no online play counts. No game-length data
  found. Criticisms found: a review by Shaun Derrick (reprinted from Spring Offensive 34, undated,
  written from the map without playing) says France is easy to eliminate, Turkey's position is
  dodgy, too many unnecessary provinces, two thirds of centres in the east, price a rip-off. A
  Turkey strategy article (Mike Oliveri, undated) calls Turkey "swattable". Live in a room:
  seven clear characters, two obvious conversation topics (the railroad, the canal).
- **1900** (Baron Powell, 7). Classic Europe extended into North Africa and the Middle East,
  39 centres, a Suez rule, a Russian extra-unit rule. diplom.org calls it very popular on the
  DPjudge servers; the designer says balance is still unproven (Germany and Russia look
  strongest, Turkey weakest). Best fit for a seven-person night among classic players, but it
  **does not load** (source not reachable, extra rules not supported).
- **Fleet Rome, Milan, Asia, Loeb9, Root Z**: tiny tweaks or reskins that already load
  ("Milan" is the classic map with a changed Italian start (not Machiavelli)). Low interest.
- **Sengoku** (8, Japan from 1570). A 2008 post names it a possible favourite: "clear map and
  a good theme", with garrisoned neutral centres (Arkenstone Publishing, 21 Dec 2008). A podcast
  reviewed it in Feb 2017 but the summary says nothing about the verdict. Not loaded (godip).
- **Heptarchy / Fall of Rome / Hoplite Wars / Excalibur** (7 each, diplom.org one-liners
  only): British Isles, a no-convoy Rome, ancient Greece with garrisons, 450 AD Britain.
  No quality evidence found. Theme candidates only.

**Three to five players**

- **Ancient Mediterranean** (5: Rome, Egypt, Carthage, Greece, Persia). Most played non-classic
  map on both sites. One 2018 post says strategies are less different between powers than in
  classic; a forum thread says it can be hard if you do not know the mechanics. Loads.
- **Hundred** (3: England, France, Burgundy; about 1415 to 1430, the Hundred Years' War), by
  Andy Schwarz, 1996. **Theme checked** in the author's own 1996 article: 17 centres, a land
  bridge between Calais and London, and solo wins are more likely than draws. Early results
  were Burgundy 5 wins, France 3, England 2, one draw (11 games). A 2018 podcast player
  describes timing his stabs on England and France to win a solo and still names two things he
  dislikes. A tense, stab-heavy three-player game, good for a thin night. Loads.
- **Sail Ho!** (4): loads. One forum poster found it too fleet-heavy.
- **Escalation, Chromatic, Roulette** (4 to 5): recommended in a forum thread (undated stored
  copy), none load, not examined.

**Bigger tables (8 to 10)**

- **Youngstown** (10): described as "the most popular variant ever" (1981 list, repeated on
  diplom.org), with a weak midgame in the same list; a 2008 writer calls the map hard to read.
  Loads. Too big for a headset table.
- **U.S.A. (8)**, **South American Supremacy (8)**: a 2008 writer's favourites; not loaded.

**Unusual ideas (rules, not maps)**

These change how the table talks, which matters most in a voiced room. All need engine work;
none exist yet except the first two (the project already has secret orders and fog of war).

- **Woolworth Diplomacy** (5 players, each secretly runs a public and a private power, out of
  10). Ranked 10.5th in a 1981 list by its own designer and 7th on a 1982 list. Hidden identities
  are made for a voiced room: you cannot tell who is on whose side.
- **Fog of war / Gunboat**: already popular as modes (vDip: Fog of War 1,027 games). No
  voice in gunboat, so it would be a different night.
- **Regicide** (a named capital that gives bonuses and builds) and **Risk Auction** (draft
  home centres, vDip) came from one forum thread (undated). Quick to explain.
- **Payola / Intimate Diplomacy** (bid money for units or mercenary powers) and
  **Deluge** (seas rise yearly): described only in one-liners. A live auction is strong at a table.
- **Double Diplomacy** (two players per power): good with a thin crowd of twelve to fourteen.
- **Chaos** (34): a party mode, not a table.

### Revised order

My first order put the five-player map first. Since most of his nights are around seven,
the order now splits by group size:

1. **Seven players: Colonial and 1900 are tied, and both need engine work first.** Colonial
   loads as a bare map but needs the railroad and Suez rules (award, strong theme, 1995 board
   game). **1900** (needs its source fetched and two rules built). Colonial has the awards and the
   fresher theme; 1900 is the one classic players actually ask for. Pick by taste.
2. **Five players, now: Ancient Mediterranean.**
3. **Three players, now: Hundred.**
4. **Two players: France vs Austria** (the most played small map).
5. **Experiments later:** Woolworth-style hidden powers, Sengoku, Cold War, a Roman or Greek
   map for a second Machiavelli-style cast (Diadokhoi: six players, after Alexander).

**Too big for a headset table:** World (17), Youngstown, Modern, Fall of the American Empire (10).

### Characters

One themed cast per map for maps with named powers (Colonial, Ancient Med, Hundred,
Sengoku). For the duels, reuse the seven country avatars. For anything unnamed or modern,
a shared pool of about ten pick-any avatars.
