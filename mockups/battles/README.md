# Battles when the turn resolves: a trial

The owner's idea of 31 December 2026: once the orders have been read, everything resolves at once, and big battles are seen and heard where they happen.
Not in the game yet. `node mockups/battles/gather.mjs <empty folder>`, then serve that folder. `?w=wheel` opens the Iron Wheel, `?w=villa` the villa.

All battles start together. The larger ones last a second or two longer, and each is decided on the table when its own guns fall silent (6 to 8 s on the ships, 3 to 4 s in the villa).

| Version | Where |
|---|---|
| `outside` | the country below the airship, the Earth below the Iron Wheel |
| `both` | that, and the same battles in small over their places on the board |
| `board` | the board alone: the villa |

What a battle looks like follows from its place and its end, and those of one sort take turns, so that neighbors differ (`kinds` and `script` in `battles.js`):

| Kind | When | What one sees |
|---|---|---|
| `sea` | the province is a sea | two lines of ships firing, columns of water, and a ship that burns; it blows up if its side lost. The only one with water |
| `town` | the attack is stronger | fires, then the powder store goes up in one great ball |
| `stores` | the same, every second time | fires, then five blasts one after another |
| `earth` | the front holds | heavy shells throw up earth along the line |
| `air` | the front holds | rows of shrapnel bursting in the air |
| `guns` | the front holds | guns firing in salvos under their own pale smoke |

Nothing lands on the wrong side of a shore: `battle_places.json` (made by `places.py`) says where there is water and where land. So far only for the board of Europe.

They are much larger than life on purpose (Sean, 2026-12-31): real explosions would hardly show from up there. What counts is that they are not all the same and that none is wrong for its place.

The explosions are eight short moving pictures from a small simulation of hot air (`smoke.py`), packed into `battle_smoke.webp` (2048 x 2048; red: light, green: fire, blue: thickness). To change one, change its start in `make`, run `smoke.py <kind> <folder>` (it needs numba and scipy) and then `smoke.py sheet <folder> battle_smoke.webp`.

The code is `mockups/worlds/battles.js`; `airship.js` and `wheel_world.js` only hand out two things it needs (`S.land.PLACE`, `S.below`).

- **Fog of war:** a battle in a province the player cannot see is dropped before anything is made of it: no light, smoke or sound. The moment lasts equally long for everybody. The strengths `a` and `d` must count only orders this player was told.
- **Headsets:** at most two more things to draw, and none at all once it is calm. Nothing shakes and the room's light never flickers.
- **To put it in the game:** `play()` wants a list of battles. Today the page is told each order and its result, but nothing sets `clash` in the game's own table (`villa/table.js`), so the war below does not yet know where orders collided. The list has to be made from the announcement the server sends to that player (`Views.cs`, `announce.lines`), never from the whole board. Turn the music down meanwhile.
- The page's turn is invented. Machiavelli and the extra maps are not tried.

The map on the table never fades: every name has one place for good (`board.js`), in the game too.

## Between turns: no more blinking lights

`front.html`, `front_try.js` and `gather_front.mjs <empty folder>` make a second page: the liner airship over the land, with today's fighting and three other ways to show it (`mockups/worlds/front.js`, explained at its top).
To take one over: load `front.js` after `airship.js`, give it `battle_smoke.webp` and `battle_places.json`, and call `Core.frontLine(K, S, { smoke, places }).look('blasts')` once the ship stands. The only change in `airship.js` is `uCalm` in the land's shader: 0 is today, 1 takes away the gun flashes and the flicker.
Cost, as screens painted over by columns and explosions at the worst moment, the ship left out (390 x 780): at the glass 0.34 today, 0.27, 0.11 and 0.22 for the three; below the ship 0.25 today, 0.28 (before its columns were made smaller), 0.25 and 0.05. One draw more, at most 40 squares.
The Iron Wheel has its own war (`wheel_world.js`) and is not changed.
