# The lookout's telescope, working (trial, not in the game)

Sean, 2027-01-01, 19:27 UTC: the lookout is what casts off; he would like the telescope to work.

- `../worlds/wheel_scope.js` is the telescope; its head comment says how it is used and what it costs. It needs `S.warSites`, which `wheel_world.js` sets.
- `land.py` cuts the land out of NASA pictures (Blue Marble Next Generation, August 2004; Black Marble 2016; from NASA's GIBS service) and writes `places.json` (where each place lies, where fleets lie and armies camp; those by hand).
- `node gather.mjs <folder>` gathers the trial page; serve the folder and open it. The turn on it is invented.
- Why the lookout casts off: a long telescope needs stillness, and the wheel turns, its engines run and people walk. Let go on its cable, the lookout hangs still, and the telescope sees twice as near (`T.near(true)`).
- The observer stays put and the telescope turns, as in Loewy's equatorial coudé in Paris (small one 1882, large one 1891).
- Measured with Chromium's software renderer, one eye 1680 x 1760: the room 514 ms, with telescope and map desk 610 ms; one picture in the glass 64 to 73 ms, drawn 24 times a second once for both eyes. 17 more draw calls. Only the proportions mean anything; never tried on a headset.
- Not done: only Europe; the ride itself; what fog of war hides has to be left out of `clash` and the units by whoever fills them in, as for the war outside.
