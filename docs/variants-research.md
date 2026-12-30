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
   Python package). Done: installed with picture, and since 2026-12-28 on the villa's table (`docs/adding-a-map.md`).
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

---

## Round 3 (2026-12-28 evening): American collapse maps, real results, table size

### 1. Best American collapse / balkanization map

Candidates found (setting, players, where, evidence):

| Map | Setting | Players | Evidence | Map data reachable? |
|---|---|---|---|---|
| **Fall of the American Empire IV** ("Empire4", by Vincent Mous per webDip and vDip) | 1999, US dissolved into Florida, Texas, California, New York union, "Heartland" (Chicago, Milwaukee, Minneapolis), plus Quebec, British Columbia, Mexico, Cuba, Peru | 10 | webDip 2,992 games played; vDip 273 games finished, average 28 turns (classic 48); 161 territories (24 land, 88 coast, 49 sea), 58 centres, 34 to win | Starting units: yes (diplom.org). Full adjacency: **not from here** (see below) |
| Fall of the American Empire: Civil War! | Same board, 2 players | 2 | vDip 2,555 finished (4th most played map on vDip) | Same as above |
| Unconstitutional (David E. Cohen) | 1780s: the US constitution never ratified; South Carolina, New York, Pennsylvania, Virginia, Western and Muskogee confederacies | 6 | In godip v0.6.5 with SVG map. No play data found | **Yes**: godip is GPL-3.0 Go source, readable from here |
| Gateway West (TJ Brooks, godip beta) | Missouri just a state, tribes vs settlers | not read | Marked "beta, can change without warning" | Yes, godip |
| American Conflict / USA / Who controls America / Divided States | vDip list only | 6 / 8 / 8 / 50 | 181 / 65 / 20 / 33 games finished | Not looked at |

Findings on Fall of the American Empire:
- **It is the one map with the modern "America falls apart" idea.** The others are 1780s or
  1800s. All the friends' interest is in this theme, so this is the pick.
- **Version history shows designer care.** The Pouch page for Empire4 lists what changed from
  the previous version to improve balance: British Columbia's home centres easier to defend,
  Chihuahua contestable by three powers (California, Mexico, Texas) instead of a freebie for
  Texas, Cuba's opening made more defensive, Peru given a choice between army and fleet at
  Venezuela and Panama. Source: diplom.org Empire4 page, undated (the variant dates from 1999).
- **Evidence of balance is only anecdotes.** One webDip game (finished Autumn 2011) ended in a
  three-way draw (New York 20 centres, Texas 20, Peru 7), with California, Florida, Heartland,
  Quebec and Cuba defeated and BC and Mexico resigned. A Smogon game (2029 to 2034 in-game dates)
  had Peru eliminated early; the host said it was "next to some very strong neighbors"; the thread title says New
  York won solo, which I could not confirm (it is on a page I could not read). No per-power statistics were found. No published criticism was found either; absence
  of evidence, not evidence of balance.
- **Rules beyond classic:** 34 centres to win; fleets cannot go directly from one Great Lake to
  another except Lake Michigan to Lake Huron; one-space canals (Panama, Ontario, Michigan, Upper
  Peninsula, Chicago, plus New York City to New York State) behave like Kiel. All of that is
  "special border" territory: the jDip importer ignores these, so Parley needs a small rule
  for it (the canals are probably expressible as map links; the Great Lakes are the awkward part).
- **Length:** vDip lists an average of 28 turns for finished FOTAE IV games, the shortest
  of the maps I checked (classic 48, Modern II 47, Ancient Mediterranean 82; vDip counts finished
  games only, units not defined on the page). Good for one sitting if that holds.
- **Map data.** I could read the starting units for all ten powers and the rules text. The
  province list and adjacencies live in the webDiplomacy and vDiplomacy PHP source (AGPL-3.0),
  which are other GitHub repositories than Parley; this thread is not allowed to read them,
  and the server cannot read GitHub (project notes). godip does not carry this map. Someone
  has to fetch `variants/FallOfTheAmericanEmpire` (or the vDip equivalent) for the builder, or
  Sean has to allow the repository. If that fails, the backup is **Unconstitutional** (6
  players, already in godip with SVG), which could be built right away.

**Recommendation:** build **Fall of the American Empire IV** (10 players), with
**Unconstitutional** (6 players, 1780s) as the data-ready second map. Do not wait on a
better map: none other exists at modern setting.

### 2. Real results per power

| Map | Per-power wins, draws, survival found? | Source |
|---|---|---|
| **Classic** | **Yes, three datasets** (below) | Pouch and a webDip forum scrape |
| Ancient Mediterranean | **None found** | |
| Modern Diplomacy II | **None found.** One forum page covers Modern2 *Gunboat* with samples of 23 and 56 games but gave no figures I could read | webDip forum, undated |
| World | None found | |
| Fall of the American Empire | None; two single games only (above) | |

**Classic dataset A: The Diplomatic Pouch, "The Statistician: What are the best powers to play?"**
(Zine F2006M, stored copy; games from Doug Massey's archive of email games on the judges;
only games ending in an 18-centre win or an agreed draw; no date range given).
Full-press games (4,516):

| Power | Wins | Wins or draws | Calhamer points |
|---|---|---|---|
| Austria | 5.92% | 27.28% | 12.43% |
| England | 6.46% | 35.09% | 15.18% |
| France | 7.48% | 39.30% | 17.09% |
| Germany | 6.39% | 30.42% | 13.59% |
| Italy | 4.56% | 28.35% | 11.57% |
| Russia | 8.17% | 31.75% | 15.27% |
| Turkey | 6.32% | 34.31% | 14.88% |

The same article also covers 1,320 incomplete-press games and 4,262 no-press games (France
13.21% wins and Italy 5.49% in no-press). Survival and elimination are not reported, so
"wins or draws" is the closest to survival, and it excludes games that did not end in a win
or an agreed draw (a selection effect).

**Classic dataset B: webDiplomacy forum scrape** (poster scraped the database "a year or so"
before posting; undated; 37,831 classic ranked games). Won / drawn:
England 7.85 / 23.29, France 9.50 / 24.22, Germany 7.94 / 19.22, Austria 6.81 / 15.99,
Italy 5.25 / 18.57, Russia 10.90 / 17.55, Turkey 10.80 / 23.29 (percent). A second set of 295
stronger-player games shows far fewer wins (2.0 to 4.7%) and more draws (34 to 50%), with
6 to 14 wins per power, so those are noise-level.

Pattern across A and B: Italy and Austria are the weakest, France and Russia the strongest
or near it; the exact order of the rest differs by dataset. Humans on webDip win outright
more often than the old email judges (7 to 11% vs 4.6 to 8%), which is expected for a
different pool and different rules on draws.

**Also useful, from vDip's variant pages (opened 2026-12-28; no per-power data, but a game-length
signal):** average length of finished games in turns: Classic 48.15 (2,018 games), Ancient
Mediterranean 82.29 (811), Modern II 46.99 (465), FOTAE IV 28.20 (273). So **Ancient
Mediterranean games run about 1.7 times as many turns as classic**, which matters for "one
sitting"; one forum poster (undated) mentions "interesting stalemate lines" for it.

**For the bot thread:** only Classic has numbers to check against. For Ancient Mediterranean
there are no published per-power results, so the bots' own results would be new data, and
bot play is a weak proxy for human balance (bots do not negotiate; they test the map and the
adjudicator, not the diplomacy).

### 3. "Too big for a headset table": was there evidence?

**No.** It was my judgment from province and player counts, with nothing measured, and I
should have said so. The sizes to judge from: classic has 75 territories and 7 players;
Ancient Mediterranean 79 and 5; Modern II 141 and 10; FOTAE IV 161 and 10. So a FOTAE board is
about twice classic's territories, and 10 seats is the real question (room, voice, and who
reaches the board), not the map by itself. The browser thread is measuring it; until
that is in, treat 10 players as a build-and-see, and 17 (World IX: 17 players) as unknown.
World also has far fewer finished games on vDip (38 for IX, 54 for X), so it is a poor first choice anyway.

---

## Round 4 (2026-12-28 evening): what makes a map or mode better than standard

Sean's bar: an extra map or mode must play as well as standard Diplomacy or better; theme or
player count alone is not enough. **Plain answer first: I found no source that shows any
variant is better than standard.** What exists is (a) what people keep playing, (b) reviewers
and designers saying why, and (c) how real groups end games in one sitting. Strength labels:
**strong** = several independent sources or hard numbers; **medium** = one solid source;
**weak** = a comment or two, or old and unverified.

### Corrections to earlier rounds

- **Colonial Diplomacy has online play counts after all:** vDiplomacy lists it with 268 finished
  games (and a 10-player "Colonial 1885" with 293). I wrote earlier that none were found.
- Other vDiplomacy finished-game counts opened today: Hundred 416, Sengoku 214 (and
  "Sengoku: Nagashino", 5 players, 101), Sail Ho II 211, Dark Ages 119, Cold War Redux (4) 139,
  Duo (2) 1,508, Pure 63. Machiavelli maps online are tiny: 24 ("The Balance of Power", 8
  players) and 12 ("To the Renaissance", 7 players). That is a fact about vDiplomacy's players,
  not about the game's quality: Machiavelli needs bookkeeping, which is what a computer fixes.

### 1. Rule variations people keep playing, and what they say

| Variation | Evidence it is kept | Reasons given | Cost or spoiler named | Strength |
|---|---|---|---|---|
| **Fog of war** (see only near your units) | vDip finished games: Fog of War 1,027 plus 1898 Fog of War 375 = 1,402, against 2,018 for plain Classic (vDip counts, 2026-12-28). It is vDip's own feature; webDip never got it ("code extremely messy", forum, Nov 2016) | "Adds a whole new level to the press" (one poster, 20 Nov 2016); players want it as an option; Oct 2018 posters want it together with anonymous newspaper press so you must work out what is true | None stated | **Counts: medium. Reasons: weak** (a handful of comments) |
| **Machiavelli** (money, bribes, assassination, famine, three seasons) | Commercial game since the 1970s. Wikipedia (page copy 2026-09-07): praised by *Moves* (1978); Jon Freeman rated it "Good" (1980); in *Hobby Games: The 100 Best* (2007). The Pouch author (Fall 2008): "the best" Diplomacy variant, "it is still Diplomacy, since success still depends on negotiation" | Drama and atmosphere: "drama is what keeps people playing" | **Length 4 to 12 hours** (Wikipedia). Freeman: many scenarios become long stalemates after an early land grab. Ed Ericson: "basically Diplomacy with some modifications". Ulberg and Curley: too much luck. Pouch author: "a lot to assimilate"; assassination is "the most misused" feature | **Medium for "well liked by reviewers and enthusiasts", weak for "better than standard"**. Four old reviews, one enthusiast. The length figure is the important cost |
| **Hidden powers** (Woolworth: five players each secretly run a public and a private power out of 10) | Appears as the designer's own "10.5" on a 1981 best-variants list, as #7 on Fred Davis' 1982 list (5 players, 39 centres), and Woolworth II-D on a 1988 list | Unspecified (the lists give "good maps, few stalemate lines, no extreme complexity") | None stated | **Weak.** Old, no modern play found, I could not read any account of how it plays |
| **Drafted or chosen starts** | "Classic - Pick your countries" is popular on vDip (1,539 finished, 2 to 3 players). Escalation (Edi Birsan, Pouch F1999R, no date on page): players place pieces alternately on an empty map, then pick three home centres; made for groups not exactly seven. A forum host proposed "Risk Auction" (draft three home centres, undated) | Escalation: "a unique game experience each time"; the page reports no playtests. A Tom's Hardware forum thread (stored copy, undated) calls it "an excellent game for four or five" (two posters) | Escalation page: no results or length reported | **Weak** for balance claims. Medium for "people choose their country" being popular |
| **Gunboat** (no talking) | Popular, tournaments, but it removes talking, so not an option for a voiced evening. David Hood (Diplomacy World, 2019): gunboat wins are rarer except there, "where the lack of negotiation makes it hard to lock down the stalemate line" | | | Skip |
| **"Touch" diplomacy** (you may only talk to players whose units touch yours) | One forum mention (2016). Listed on diplom.org as a variant for any map | | | **Weak.** Interesting only because proximity voice does something similar for free; no play evidence |

What the evidence does **not** show: that any of these is better than standard. Fog of
war is the only one with real, current, countable play (about 70% of Classic's finished games
on its home site), which is the best proxy for "works".

### 2. Keeping a game to one evening

Real practice, from sources opened today:

| Method | Who uses it | Detail | Costs named | Strength |
|---|---|---|---|---|
| **Fixed end year** | European tournaments (Wikipedia, 2026-12-28 copy); 1996 Pouch convention report: ended 1906 with 15-minute rounds; a Tildes post says face-to-face tournaments use 1908 for about 4 hours; Birsan's tournament guide lists most often 1907, 1909 or 1911 | Rank by centres at the end of that year | "Suicide stab in the final years". "Shorter deadlines bring earlier conflict, more agreed standoffs in Spring 1901 and more risk-taking"; "tournament play generally rewards the bold". The 1996 report notes it can reward stabbing a player for one centre who could retaliate later | **Strong** (4 sources) |
| **Fixed clock** | A North American tournament guide (boardgamers.org yearbook 1999): the game master stops play 6 to 8 hours after the round begins, the current set is finished, final centres are counted as if it were Fall, then 15 minutes to vote a draw. 20 minutes per season, 10 for builds. Bonus: 30 for a win, 14 for a 2-way draw, 6 for a 3-way, 2 for a 4-way. "Proven Win": a player who can reach 18 gets one extra move | Centres plus bonus | Not discussed | **Medium** (one event page, 1999) |
| **Clock plus doubled last year** | Lewis Pulsipher's "short-term Diplomacy" (blog, 29 June 2014): half an hour before the limit the current year becomes the last; one point per centre each year, last year doubled; most points wins; draws possible but much rarer | He says a full game takes 6 to 10 hours; lowering the win to 9 or 10 centres "still leaves the length uncertain", and gunboat "isn't even close to real Diplomacy" | Author names none | **Medium** (one designer) |
| **Lower victory threshold after a year** | "Regatta 2001" lowered the centres needed after 1907 (Diplomacy World #147, 2019) | | | **Weak** (one mention) |
| **Draw-based vs centre-based scoring** | European events rank by centres; American ones lean to draws (Birsan's guide) | Draw scoring favours playing for a draw; centre scoring for stabbing | A rule that rewards the smallest draw fast was used at one event (Regatta 2001) | **Medium** |

Pattern: the experienced advice is to **choose the end before the game starts** (the guide
says families and obligations decide it) and **score by centres at the end year**. No source I
found discusses Sean's specific worry (short games turning "obvious"). The closest is the
opposite warning: short games make play more aggressive and alliances shift fast. I could not
find evidence either way on whether that spoils the "magic".

### 3. Do people find Fall of the American Empire and Ancient Mediterranean good?

- **Fall of the American Empire (Empire4):** the one balance opinion I found is negative:
  Anneal on the webDiplomacy forum, 3 Oct 2017: "Empire4 is not very balanced and a few nations
  have severe disadvantages", others "fairly overpowered" (23 replies exist; I could not read
  them). Anecdotes: Peru eliminated early in a Smogon game (host: placed "next to some very
  strong neighbors"); a 2011 webDip game drawn three ways. Interest exists: a vDip poster (20 Mar 2018) said
  they'd love a three-player game. The designer rebalanced it over four versions. **Strength:
  weak, but pointing the same way.** I found no player praising its play.
- **Ancient Mediterranean:** the posts I could read call it "very different" and "needs study"
  (Smogon thread), "can be very difficult if unfamiliar with the mechanics" (same thread),
  "chill" (vDip, 14 Jan 2018), strategy differences between powers "less pronounced than in
  classic" (webDip post by mhsmith0, 27 Dec 2018), "some interesting stalemate lines" (Tom's
  Hardware thread, stored copy). Also the biggest non-classic count on webDip (14,877 games), so people
  clearly keep playing it. **Strength: weak on quality, strong on popularity.**
- **Next best American maps** have no quality evidence either (Unconstitutional, American
  Conflict).

### 4. What a vDiplomacy "turn" is

**A turn is one season, not a phase and not a year.** Evidence: (1) on a finished webDip
Ancient Mediterranean game (webDip game 352379) the final date reads "Autumn, 12" and the last
map link is `turn=23`: Spring of year 1 is turn 0, so Autumn of year 12 is turn 23 (24
turns, 12 years); (2) a webDip forum post (26 Sep 2017) speaks of "a game of Classic running for 14
turns (Fall 1907)": Spring 1901 to Fall 1907 is exactly 14 seasons. vDiplomacy is a fork of
webDiplomacy; I did not read its code. Retreat and build phases are not separate turns.
**Strength: medium-strong.**

Averages (vDip, finished games only, opened 2026-12-28), converted to game years at two turns per year:

| Map | Turns | Game years | Games |
|---|---|---|---|
| Classic | 48.15 | about 24 | 2,018 |
| Modern II | 46.99 | about 23.5 | 465 |
| Ancient Mediterranean | 82.29 | about 41 | 811 |
| Fall of the American Empire IV | 28.20 | about 14 | 273 |

Averages are pulled up by long games that run to a solo or an agreed draw, and the median is
unknown. **Reading for Sean:** at about 20 minutes a season live (the tournament guide's
figure), 14 game years is 9 hours or more; even Classic to 1907 is 14 turns, nearly 5 hours of
seasons alone. An evening game of any map needs a fixed end, not "play until someone wins".
Ancient Mediterranean's 41-year average also means it often does not end by itself.

### 5. Short pick

1. **An evening format as a built-in setting** (strongest evidence): choose an end year before
   starting (1907 for seven players as the tournament standard), score by centres at the end,
   double the last year (Pulsipher) or give a bonus for a solo; warn players about last-year
   stabs. This fixes the 82-turn problem for Ancient Mediterranean too. For Sean's "obvious
   games" worry, keep the start-up randomness other ways: below.
2. **Fog of war** (best current play evidence for any rule): vDip players keep playing it at
   about 70% of Classic's volume. It also suits VR (hidden board, the airship idea) and the
   10-player map, where nobody can track everything anyway. That last point is my reasoning,
   not found in a source.
3. **For the American map: a start that fixes the balance, not just a theme.** The one
   criticism found is exactly balance, so use the bot thread to measure per-power results on
   Empire4 before the first human night, and consider a chosen start (players draft or bid for
   their power, Escalation or "Pick your countries" style) as the cure. Evidence for the
   cure is weak; it is an idea to test with the bots, not a proven fix. Also keep the
   2-player "Civil War!" board (2,555 finished on vDip) as the only American variant with
   real, lasting play.

Honest limit: none of this proves "better than standard". It proves what is kept and what
groups do to fit an evening.

---

## Status check 2026-12-30 (what changed since the rounds above)

Checked against `main` after pull requests up to 25. Read this first; the rounds above are
dated and some of their "not built" lines are now wrong.

**Built since (from STATUS.md, DECISIONS.md, `docs/how-many-players.md`):**
- **Ancient Mediterranean** is in the villa (5 players, characters to choose, flat map, colour-blind checked).
- **Fall of the American Empire IV** is in the villa: 10 players, 161 spaces, 34 of 58 centres;
  canals, Great Lakes, Mississippi, St Lawrence and two land bridges are in the borders, "checked
  against webDiplomacy's own copy without a difference". This **supersedes** Round 3's
  "map data not reachable from here" and the Unconstitutional fallback. Two starts at the
  front door: a changed one (default) and the published one.
- **Fog of war** works in every world (`docs/fog-of-war.md`); on the airships a cloud covers
  the country where that player cannot see. This is Round 4's second pick, done.
- **An optional last year** ("evening format"), off by default: when it ends with no winner,
  most centres wins and ties share (Machiavelli: most cities, then the fuller treasury). This is
  Round 4's first pick, partly: the owner chose **no suggested last year on the American
  map** ("people will play until they are done"), and the doubled last year is not built.
- **Player counts measured** (`docs/how-many-players.md`, 28 Dec, simulated players): 10 and 17
  people were run; headset drawing 17 players: about 532,000 triangles a frame, against Meta's
  1.3 to 1.8 million for Quest 3 and 0.75 to 1 million for Quest 2. Round 3's "too big for
  a headset table" worry is therefore **not supported as stated**; the open issues are space round
  the table (1.7 m each at 10, 1.0 m at 17, "about 1.5 m feels private") and voice clarity at 17.
  Nothing was run on a real headset.

**What the bot tests changed about my American-map findings:**
- The changed start (Peru one unit fewer; Texas, Cuba and Heartland one more) came from bot games
  (DECISIONS.md, 2026-12-28). It was about as even as classic for the first 7 to 11 years; over
  a full game no better than the published start unless the bots turn on whoever is ahead.
  Fourteen other versions tried were not clearly better. This is consistent with the one
  criticism I found (a 2017 webDiplomacy forum post calling Empire4 unbalanced), but bots do
  not negotiate, so it is weak evidence about human games either way.
- `docs/map-balance.md`, which STATUS.md and `boards.js` cite for these numbers, is **not on
  `main` or any branch I can read**, so I could not check the bot numbers or see whether
  the Classic and Ancient Mediterranean figures in Round 3 were compared. Whoever holds that file
  should add it to the repository.

**Still true from earlier rounds:** per-power results exist only for Classic; no source shows any
variant better than standard; an Ancient Mediterranean game averages about 41 game years on
vDiplomacy, which is why an end rule matters there.

**Still not built, and the order is unchanged:** Colonial (needs the railroad and Suez rules),
1900 (source and two rules), Hundred (3 players; imports), France vs Austria (2 players),
Sengoku, Cold War. Machiavelli is done.

**Does this report still add anything?** Yes, three things the code does not hold: the
evidence ratings (what is known and how well), the rejected and unbuilt candidates with reasons,
and the per-power Classic numbers for checking bots. It is text only.
