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
