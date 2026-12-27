# The friends' video and clip page

`index.html` is the page of clips (no live 3D). `film.mp4` is the whole video at 720p; the 1080p file is in the project files, `diplomacy-share/`.

`node film.js <site folder> <characters folder> <out folder> <shot> 1920 1080` films one shot inside the villa page, frame by frame.
Add `0,.5,1` for stills at those moments. Shots: hall, board, faces, shackwalk, knock, bar, grotto, sky, fire, lookout, balcony.
Characters folder: `all-seven/` from the avatar work (`tryout.js`, seven `.glb` files and their `_swim.glb` versions in trunks). Needs Playwright, three.js is in the page.

Sean's notes (2026-12-27): small "Diplomacy VR" at the start, held briefly; show the board, the main space and the three private rooms, how you
get to each, looking in and the locks; quick looks at the rest; do not show the inside of the grotto with its old men, it is a surprise.

His notes on the second cut (2026-12-27, evening): people must walk, not glide; only one of them talks at a time, the others listen; the move into
the shack was odd; trunks and bare chests in the baths. All in the third cut. `F.say` is the script of who speaks when (it complains if two lines
overlap), `F.walk` moves somebody along a path at walking pace, and the walk itself comes from `tryout.js`.
Next: a short line "More levels" after the villa, then quick shots of the Iron Wheel and the airship with the war visible below.

`ending.sh <out.mp4> <file:start:seconds> ...` adds that ending to the villa shots, one argument per extra shot. The airship's shots are in the project
files (`airship/trailer/`), the villa's full-size shots in `diplomacy-share/shots/`. Used so far: ship over Italy `0.6:3.2`, then table to Italy
`0.2:4.8` as the last shot. The Iron Wheel goes between the "More levels" line and the airship.

Final order (2026-12-27, 67 s): Iron Wheel `1-war-from-the-hall` `0.4:4.0`, `2-council-over-the-war` `0.5:3.6` (project files,
`space-station/iron-wheel-world/clips/`), then the two airship shots above.
