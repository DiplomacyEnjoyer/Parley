# Which maps are balanced? A test with bots

*2026-12-28. The owner's question: can AI tell us which maps are actually balanced?*

**Short answer: partly.** Bots can show that a map is lopsided, who sits badly on it, and
whether a change to the start helps. They cannot say who will win among people, how long an
evening lasts, or whether a map is fun. On the classic board, the only one with published
results per power, they get about half the picture right.

## What to trust

| Players | Map | Verdict |
|---|---|---|
| 3 | **Hundred** | The most even real map tested. Burgundy has an edge (about 1.4 to 1.5 times its fair share). |
| 4 | Sail Ho! | Avoid: South is ahead in about four games out of five. |
| 5 | **Ancient Mediterranean** | Usable, less even than Classic. Persia and Rome do best, Egypt and Greece badly. |
| 7 | **Classic** | The yardstick. Colonial is less even, and lacks its special rules here. |
| 10 | **Fall of the American Empire, changed start** | The pick for ten. As even as Classic for the first ten years or so; over a full game less even, but much of that gap closes when players gang up on the leader. Texas and Heartland are hard seats throughout. |
| 10 | Modern, Youngstown | Less even than Classic. Modern squeezes Germany and Ukraine out; Youngstown's Italy leads four times its share. |
| 17 | none | World is the least even board after Youngstown and Sail Ho!: Frozen Antarctica and Kenya lead, Libya and South Africa almost never do. |

## How it works

`parley balance` plays whole games on our own rules engine, 1,600 per map. Every turn each
player thinks of ten sets of orders and the table plays the turn against itself twelve times to
see which hold up (`tools/Parley.Tools/ThinkingBots.cs`). No AI service is involved. The
bots cannot talk, so every map is played by four kinds of table:

- *selfish*: everybody for themselves;
- *watchful*: the same, but everybody minds a power that comes close to winning;
- *allied*: neighbours pair up for some years at a time;
- *diplomatic*: everybody fights one neighbour at a time and keeps the peace with the rest.

A **share** of 1.0 is exactly fair. "**Really compete**" turns the shares into one number: 100%
if every power is ahead equally often, 14% on a seven-player map if one power always is.

    ./scripts/fetch-reference-maps.sh        # once
    ./scripts/test-balance.sh                # every map below; half an hour on four cores
    ./scripts/test-balance.sh my.pmap        # one new map; 1 to 5 minutes

## Checking the method

1. **A perfectly even board comes out even.** On our symmetric Ring of 7 every power ends
   within 10% of fair. Early leads there strayed up to about 25%, so ignore differences that small.
2. **The players are not foolish.** One of them against a table of the older quick bots wins
   about 75 to 95% of the points, depending on the board (three boards, 100 games each). The quick bots gave France 41% and England
   1% of the wins on Classic. The new player's weights were chosen by playing strength
   on Ring of 5, Ring of 7 and Ancient Mediterranean. Classic results had been seen for a
   weaker version, but were not used to choose them.
3. **Against real games on Classic: partly right.** Real numbers from
   the maps report (4,516 email games, The Diplomatic Pouch; 37,831 webDiplomacy games; both undated):

| Power | Bots: share | People: share of the points (Pouch) | People: won or drew (Pouch) |
|---|---|---|---|
| Turkey | 1.96 | 1.04 | 34% |
| France | 1.57 | 1.20 | 39% |
| Italy | 1.52 | 0.81 | 28% |
| England | 1.09 | 1.06 | 35% |
| Russia | 0.53 | 1.07 | 32% |
| Germany | 0.23 | 0.95 | 30% |
| Austria | 0.10 | 0.87 | 27% |

- Right: France, Turkey and England above Germany and Austria.
- Wrong: Italy, one of the weakest for people, comes out strong; Russia, which wins most
  among people, comes out weak.
- The order agrees fairly well with how often people win *or draw* (rank correlation 0.64 on
  the Pouch games, 0.79 on webDiplomacy) but hardly with how often they win (0.04 and 0.29). With seven
  powers the first of these could still be luck (about 1 chance in 14).
- **The bots exaggerate enormously.** People keep each other in check; bots do not. Austria's
  0.10 is 0.87 among people. So a low share means "a harder seat", not "hopeless".
- More thinking time does not repair the order: with three times the thought, Italy
  came out even stronger.

So this document compares maps **with Classic played by the same bots**. A map much less even than
Classic there is a warning. A map as even as Classic is a good sign, not a proof. Only Classic could be
checked, and bots favour corners and edges, so a map with many corners may look worse than it is.

## The maps next to Classic

| Map | Powers | Really compete, after 9 years | when play stops | Knocked out by year 10 | Changes of leader in 12 years | Year-5 leader ends up best | Two games differ after year 3 |
|---|---|---|---|---|---|---|---|
| Ring of 7 (symmetric, as a check) | 7 | 99% | 100% | 0.7 | 1.5 | 39% | 24% |
| Hundred | 3 | 91% | 90% | 0.0 | 1.2 | 69% | 33% |
| Sail Ho! | 4 | 38% | 38% | 0.8 | 0.7 | 78% | 32% |
| Ancient Mediterranean | 5 | 63% | 61% | 0.8 | 1.2 | 57% | 26% |
| **Classic** | 7 | 77% | 66% | 1.1 | 1.6 | 40% | 29% |
| Colonial | 7 | 56% | 56% | 0.5 | 1.6 | 29% | 30% |
| Modern | 10 | 57% | 45% | 1.8 | 1.6 | 37% | 30% |
| Youngstown | 10 | 43% | 38% | 0.9 | 2.0 | 40% | 27% |
| Fall of the American Empire | 10 | 55% | 47% | 1.5 | 1.6 | 26% | 24% |
| the same, changed start (see below) | 10 | 82% | 48% | 1.2 | 2.0 | 27% | 26% |
| World | 17 | 45% | 39% | 3.6 | 1.8 | 27% | 36% |

"When play stops" is a win, three years without change, or 30 years. "Two games differ" is the part of the centers with
another owner when two random games are compared.

- **Knockouts:** hardly anybody is out by year 5 on any map (World: about one of 17).
  By year 10 it is about one player on Classic, two on Modern and on the American map, and
  three to four on World.
- **Lead changes and variety:** no map stands out clearly. Small maps are settled sooner: on Hundred, Sail Ho! and Ancient
  Mediterranean the leader after year 5 usually stays ahead; on Classic and the big maps mostly not.
- **Stalemates:** the bots got stuck in 4% of Classic games and 0 to 3% elsewhere. Do not read much into it: they do not
  build stalemate lines on purpose or agree to draws, as people do.
- **Length: do not use the bots' figures.** They finish Ancient Mediterranean sooner than Classic (year 13 against 19) and the
  American map later (25), the reverse of real online games (about 41, 24 and 14 years, vDiplomacy, from the maps research).

## Making games shorter

"Really compete" when the most centers after a fixed number of years wins. Seven, nine and eleven years are the usual
tournament endings of Classic (1907, 1909, 1911).

| Map | 7 years | 9 years | 11 years | no early end |
|---|---|---|---|---|
| Ring of 7 (symmetric, as a check) | 99% | 99% | 99% | 100% |
| Hundred | 92% | 91% | 91% | 90% |
| Sail Ho! | 39% | 38% | 39% | 38% |
| Ancient Mediterranean | 64% | 63% | 62% | 61% |
| **Classic** | 77% | 77% | 76% | 66% |
| Colonial | 50% | 56% | 58% | 56% |
| Modern | 59% | 57% | 54% | 45% |
| Youngstown | 43% | 43% | 43% | 38% |
| Fall of the American Empire | 55% | 55% | 56% | 47% |
| the same, changed start (see below) | 84% | 82% | 76% | 48% |
| World | 46% | 45% | 45% | 39% |

- The owner expects his friends to play until they are done, so this is for whoever wants a sure finish time.
- **Of the two ways, a fixed end is the better one.** It gives a known finish time, and on most maps it is as even as a full game or more even.
  One player is alone in front in 80 to 90% of games; agree on a tie-break.
- On Classic, 7, 9 and 11 years are equally even (76 to 77%).
- **Fewer centers to win** also works, but the length still varies. Played for real with 14 instead of 18, Classic was won in year 16
  instead of 19 and Ancient Mediterranean in year 9 instead of 13, with balance about unchanged.
- In the fixed-end figures the bots did not know the end was coming. People will, and will grab centers in the last year.

## Fall of the American Empire: a small change that helps

With the published start, Peru sits alone in South America and leads more than three times its share of the games after nine years.
Cuba and Texas are squeezed. Changes tried (first run 300 games each, then the promising ones again with fresh games, 1,200 each):

| Start | Really compete after 9 years: first run | fresh games |
|---|---|---|
| Published | 60% | 57% |
| Peru starts with two units; Cali is neutral | 75% | 72% |
| Texas, Cuba and Heartland get a fourth unit and home center (Louisiana, Dominican Republic, Missouri) | 69% | not repeated |
| **Both** | **84%** | **81%** |
| Both, and Nova Scotia is no center | 77% | not repeated |

Classic scores 77% on the same measure. Texas is still the hardest seat (about a third of its share), and New York the best (about twice).
It is our own change, not the author's, and nobody has played it.

### Played to the end

The owner's friends will play until somebody wins or they stop, not to a fixed year, so the start was judged again over full games
(up to 30 years). There the changed start is hardly more even than the published one: Quebec, British Columbia and New York win slowly from the edges.

**Part of that is the bots.** A fifth kind of table, *united*, stops all other fighting and turns on whoever is clearly ahead, as people do
(`parley balance <map> 200 1 united 30`). "Really compete" when play stops:

| Map | Four usual tables | United table |
|---|---|---|
| Classic | 66% | 58% |
| American map, published start | 46 to 47% | 58 to 62% |
| American map, changed start | 45 to 48% | 66 to 72% |

With a united table the changed start is at least as even as Classic, and more even than the published one. What stays is that Texas and Heartland are
knocked out in 70 to 90% of games at every kind of table. Classic has such a seat too: the bots lose Austria in 85% of games, and among people it still
gets 0.87 of a fair share.

**Fourteen other versions were tried** over full games (300 to 400 games each); the best three and the current one again with 1,200 fresh games each:

| Start | When play stops | United table | After 9 years | Knocked out: Texas / Heartland |
|---|---|---|---|---|
| **Current changed start** | 48% | 66% | 82% | 87% / 78% |
| Heartland's extra unit in Manitoba instead of Missouri, Texas's in Nuevo Leon instead of Louisiana | 52% | 73% | 67% | 82% / 66% |
| Current, plus a fifth unit for Heartland (Manitoba) and Texas (Nuevo Leon) | 53% | 69% | 68% | 85% / 66% |
| The same, and Quebec, British Columbia and New York start with two units | 62% | 70% | 52% | 84% / 54% |

**Conclusion: keep the current changed start.** The small changes gain about as much as luck could explain at the end and cost much more early on. They mostly
hand Quebec's advantage to British Columbia. The last one does help at the end, but it is no small change (five units against two) and the first
ten years become lopsided. No start rescued Texas, not even with six units. Fewer centers to win (28 instead of 34) did not help either.

`scripts/test-balance.sh` builds this start as `out/balance/maps/empire-changed.pmap`.

## What only people can tell

Who gets ganged up on, whether alliances hold, how long turns take, whether ten people around one table can negotiate, and
whether a map is fun. After a few real games, compare how the powers did with this page.

## Each power's share

Share of the points (a win counts 1, a draw is split between the survivors), average of the four tables, lowest and highest in
brackets, and how often the power leads after nine years. Results that agree at all four tables do not depend on one guess about how people behave.

**Hundred:** Burgundy 1.48 (1.21 to 1.67), leads 1.45; England 0.82 (0.67 to 1.01), leads 0.79; France 0.70 (0.66 to 0.78), leads 0.76.

**Sail Ho!:** South 3.15 (2.75 to 3.42), leads 3.19; North 0.39 (0.24 to 0.70), leads 0.38; East 0.30 (0.18 to 0.45), leads 0.26; West 0.16 (0.08 to 0.24), leads 0.17.

**Ancient Mediterranean:** Persia 2.25 (1.86 to 2.59), leads 2.16; Rome 1.47 (1.12 to 1.76), leads 1.61; Carthage 0.94 (0.76 to 1.27), leads 0.76; Egypt 0.18 (0.09 to 0.27), leads 0.19; Greece 0.16 (0.04 to 0.38), leads 0.28.

**Classic:** Turkey 1.96 (0.98 to 2.84), leads 1.75; France 1.57 (1.32 to 1.94), leads 1.46; Italy 1.52 (0.85 to 1.97), leads 1.36; England 1.09 (1.05 to 1.15), leads 1.12; Russia 0.53 (0.41 to 0.68), leads 0.75; Germany 0.23 (0.19 to 0.26), leads 0.46; Austria 0.10 (0.06 to 0.15), leads 0.09.

**Colonial:** Turkey 2.25 (2.03 to 2.53), leads 0.81; Britain 1.56 (1.39 to 1.94), leads 1.98; Japan 1.41 (1.12 to 1.73), leads 2.37; Holland 0.75 (0.53 to 1.03), leads 1.52; Russia 0.61 (0.38 to 0.84), leads 0.22; China 0.28 (0.21 to 0.33), leads 0.08; France 0.14 (0.07 to 0.26), leads 0.03.

**Modern:** Egypt 3.22 (2.00 to 4.28), leads 2.38; Russia 1.77 (1.65 to 2.04), leads 2.38; Britain 1.76 (1.30 to 2.30), leads 1.69; Spain 1.54 (1.36 to 1.79), leads 1.42; Turkey 0.98 (0.65 to 1.48), leads 1.01; Poland 0.22 (0.17 to 0.27), leads 0.29; France 0.22 (0.10 to 0.32), leads 0.34; Italy 0.13 (0.03 to 0.40), leads 0.27; Ukraine 0.09 (0.06 to 0.13), leads 0.15; Germany 0.07 (0.01 to 0.18), leads 0.07.

**Youngstown:** Italy 2.91 (2.41 to 3.36), leads 4.04; Japan 1.30 (1.07 to 1.50), leads 1.56; England 1.19 (1.16 to 1.27), leads 1.64; India 1.12 (0.78 to 1.56), leads 0.93; France 0.75 (0.47 to 1.04), leads 0.43; Turkey 0.72 (0.39 to 0.94), leads 0.62; Germany 0.54 (0.46 to 0.78), leads 0.56; China 0.54 (0.28 to 0.84), leads 0.04; Austria 0.50 (0.19 to 0.76), leads 0.11; Russia 0.42 (0.22 to 0.75), leads 0.07.

**Fall of the American Empire:** Quebec 2.51 (1.11 to 3.00), leads 1.35; British Columbia 1.88 (1.29 to 2.28), leads 1.35; Peru 1.57 (1.39 to 1.86), leads 3.29; New York 1.37 (1.20 to 1.56), leads 1.50; Mexico 0.82 (0.61 to 0.98), leads 0.40; California 0.66 (0.50 to 0.83), leads 0.69; Florida 0.44 (0.26 to 0.74), leads 0.65; Heartland 0.37 (0.29 to 0.47), leads 0.50; Texas 0.19 (0.15 to 0.26), leads 0.16; Cuba 0.19 (0.05 to 0.40), leads 0.10.

**the same, changed start:** Quebec 1.96 (1.21 to 2.24), leads 1.46; New York 1.78 (1.05 to 2.17), leads 1.93; British Columbia 1.70 (1.30 to 2.07), leads 1.36; Peru 1.36 (1.13 to 1.70), leads 0.47; Mexico 0.95 (0.79 to 1.24), leads 0.95; California 0.63 (0.39 to 0.93), leads 0.95; Florida 0.56 (0.49 to 0.64), leads 1.03; Cuba 0.56 (0.25 to 1.35), leads 0.72; Heartland 0.34 (0.27 to 0.38), leads 0.89; Texas 0.17 (0.11 to 0.25), leads 0.24.

**World:** Kenya 2.14 (1.67 to 2.38), leads 3.43; Russia 1.88 (1.28 to 2.12), leads 0.57; Frozen Antarctica 1.78 (1.51 to 2.03), leads 3.94; Pacific Russia 1.57 (0.97 to 1.91), leads 1.20; United States 1.43 (1.11 to 1.77), leads 1.78; Western Canada 1.40 (0.86 to 1.60), leads 1.75; Brazil 1.26 (1.05 to 1.45), leads 1.17; Near East 1.14 (0.95 to 1.40), leads 0.23; Oz 0.71 (0.53 to 0.88), leads 0.68; India 0.71 (0.60 to 1.00), leads 0.32; Ghana 0.66 (0.40 to 1.21), leads 0.31; China 0.56 (0.32 to 1.14), leads 0.37; Europe 0.47 (0.14 to 1.37), leads 0.10; Argentina 0.45 (0.28 to 0.63), leads 0.51; Quebec 0.44 (0.34 to 0.63), leads 0.50; Libya 0.21 (0.13 to 0.36), leads 0.06; South Africa 0.19 (0.08 to 0.41), leads 0.08.

## Known limits

- Nothing outside Classic could be checked: the maps research found no results per power for any other map.
- Colonial is tested without its Trans-Siberian railroad and Suez rules.
- On big boards most games ran out of years (World: 5% won outright).
- Known World 901 was left out: the importer drops its standing neutral armies, so it would be a different game.
- The bots never support or convoy another power's units.
- The test only knows the standard rules, so not Machiavelli ("Purse and Dagger"), and not fog of war.
