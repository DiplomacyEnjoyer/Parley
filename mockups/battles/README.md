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

## Between turns: what the last turns left behind

`front.html`, `front_try.js` and `gather_front.mjs <empty folder>` make a second page: the liner airship over the land, the war as it was before and as it is now (`mockups/worlds/front.js`, explained at its top). The owner picked smoke without lights on 2027-01-02.
To take it over: load `front.js` after `airship.js`, give it `battle_smoke.webp`, `after_smoke.webp` and `battle_places.json`, and call `Core.frontLine(K, S, { smoke, after, places }).look('after')` once the ship stands; `F.sound(await Core.battleFiles(...), audioContext)` if the shells should be heard. In `airship.js` only `uCalm` (the land without lights) and `land.columns` (the old columns, hidden) are new.
The pictures of smoke come from `after.py`. Nothing burns where a player cannot see, and a change seen only because a province went dark does not count as a fight.
In the real game nobody tells the scenery where orders merely collided, so smoke rises where a place changed hands or a piece was driven out, and a little along the fronts. Somebody who joins later, or reloads, starts without the memory of earlier turns.
Cost, as screens painted over by columns and bursts, the ship left out (390 x 780), worst turn: at the glass 0.24 against 0.36 before, below the ship 0.30 against 0.20 (on average 0.19 in both). One draw more.
The Iron Wheel has its own war (`wheel_world.js`) and is not changed.
