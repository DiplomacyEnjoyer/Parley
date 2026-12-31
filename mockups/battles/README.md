# Battles when the turn resolves: a trial

The owner's idea of 31 December 2026: once the orders have been read, everything resolves at once, and big battles are seen and heard where they happen.
Not in the game yet. `node mockups/battles/gather.mjs <empty folder>`, then serve that folder. `?w=wheel` opens the Iron Wheel.

| Version | What happens | Length |
|---|---|---|
| `thunder` | two lines of guns along the border fire at each other; the sound arrives later the further away it is | 15 s |
| `blow` | one explosion for each battle, from the smallest to the largest | 13 s |
| `table` | guns outside, and smoke and flashes between the pieces | 12 s |

The code is `mockups/worlds/battles.js`; `airship.js` and `wheel_world.js` only hand out two things it needs (`S.land.PLACE`, `S.below`).

- **Fog of war:** a battle in a province the player cannot see is dropped before anything is made of it: no light, smoke or sound. The moment lasts equally long for everybody. The strengths `a` and `d` must count only orders this player was told.
- **Headsets:** at most two more things to draw, and none at all once it is calm. Nothing shakes and the room's light never flickers.
- **To put it in the game:** `play()` wants a list of battles. Today the page is told each order and its result, but nothing sets `clash` in the game's own table (`villa/table.js`), so the war below does not yet know where orders collided. The list has to be made from the announcement the server sends to that player (`Views.cs`, `announce.lines`), never from the whole board. Turn the music down meanwhile.
- The page's turn is invented. Machiavelli and the extra maps are not tried.
