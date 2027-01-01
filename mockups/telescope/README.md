# The lookout's telescope

Since 2027-01-01 it works in the game (demo page only until the owner says yes for the main game): DECISIONS.md 55. This folder is the first trial page, kept as it was: its code belongs to commit ef63ed0~1, before `wheel_scope.js` became `telescope.js` and `land/` moved to `../worlds/scope/`. `land.py` still makes the land; Italy's places in `scope/places.json` were added afterwards.

Sean, 2027-01-01, 19:27 UTC: the lookout is what casts off; he would like the telescope to work.

- `../worlds/telescope.js` (then `wheel_scope.js`) is the telescope; its head comment says how it is used and what it costs. It needs `S.warSites`, which `wheel_world.js` sets.
- `land.py` cuts the land out of NASA pictures (Blue Marble Next Generation, August 2004; Black Marble 2016; from NASA's GIBS service) and writes `places.json` (where each place lies, where fleets lie and armies camp; those by hand).
- `node gather.mjs <folder>` gathers the trial page; serve the folder and open it. The turn on it is invented.
- Why the lookout casts off: a long telescope needs stillness, and the wheel turns, its engines run and people walk. Let go on its cable, the lookout hangs still, and the telescope sees twice as near (`T.near(true)`).
- The observer stays put and the telescope turns, as in Loewy's equatorial coudé in Paris (small one 1882, large one 1891).
- Measured with Chromium's software renderer, one eye 1680 x 1760: the room 514 ms, with telescope and map desk 610 ms; one picture in the glass 64 to 73 ms, drawn 24 times a second once for both eyes. 17 more draw calls. Only the proportions mean anything; never tried on a headset.
- What fog of war hides has to be left out of `clash` and the units by whoever fills them in, as for the war outside.

## In VRChat on a Quest (read 2027-01-01; nothing built or tried there)

- Allowed: cameras in worlds ("be careful with overuse"), no shader restriction for worlds, `VRCGraphics.Blit` and `DrawMeshInstanced` from Udon (on Quest, Blit needs `ZTest Always` or a target without depth). Sources: creators.vrchat.com, pages quest-content-limitations, quest-content-optimization, vrc-graphics.
- Against it: advice to avoid transparency, and smoke, fires and the glass's picture are transparent shapes; about 250,000 triangles for a whole world; textures of 1024 at most; 100 MB for the whole world.
- Land squares there, by sum: 96 of 800 x 800 are 61 million points, so about 15 MB as ASTC 8x8 or 27 MB as ASTC 6x6, before VRChat's own compression.
- Plan: first a live picture drawn a few times a second and only for players on the lookout. If that is too heavy, draw it once per look: fires, ships and smoke are there but stand still, and it costs nothing afterwards.
