# Battles when the turn resolves: a trial

The owner's idea of 31 December 2026: once the orders have been read, everything resolves at once, and big battles are seen and heard where they happen.
Not in the game yet. `node mockups/battles/gather.mjs <empty folder>`, then serve that folder. `?w=wheel` opens the Iron Wheel, `?w=villa` the villa.

All battles start together. The larger ones last a second or two longer, and each is decided on the table when its own guns fall silent.

| Where | Version | What happens | Decided after |
|---|---|---|---|
| ships | `thunder` | three kinds of battle. A front: two lines of guns in salvos. At sea (the province is a sea): broadsides, water columns, and the beaten side loses a ship. A town that falls (attack stronger): shelled ever faster until its stores blow up. The sound arrives up to 2.4 s later, the further the later | 6 to 8 s |
| ships | `blow` | one to three great explosions for each battle | 6 to 7 s |
| ships | `table` | guns outside, and smoke and flashes between the pieces | 6 to 8 s |
| villa | `smoke` | small guns, smoke and flashes between the pieces | 3 to 4 s |
| villa | `pow` | a comic sign pops up over every battle | 3 to 4 s |
| villa | `sabres` | crossed sabres, the old map sign for a battle, with a little smoke | 3 to 4 s |

The code is `mockups/worlds/battles.js`; `airship.js` and `wheel_world.js` only hand out two things it needs (`S.land.PLACE`, `S.below`).

- **Fog of war:** a battle in a province the player cannot see is dropped before anything is made of it: no light, smoke or sound. The moment lasts equally long for everybody. The strengths `a` and `d` must count only orders this player was told.
- **Headsets:** at most three more things to draw, and none at all once it is calm. Nothing shakes and the room's light never flickers.
- **To put it in the game:** `play()` wants a list of battles. Today the page is told each order and its result, but nothing sets `clash` in the game's own table (`villa/table.js`), so the war below does not yet know where orders collided. The list has to be made from the announcement the server sends to that player (`Views.cs`, `announce.lines`), never from the whole board. Turn the music down meanwhile.
- The page's turn is invented. Machiavelli and the extra maps are not tried.

The map on the table never fades: `Core.printedNames = true`, set before the world is built, prints every name once, clear of the places pieces can take. Without it the codes move out of the way of the pieces, and all of them fade out and in for that. The game itself still does the latter.
