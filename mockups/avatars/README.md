# Country avatars (concept)

The seven players of 1901 as soft 1900s caricatures, for Sean to react to. The seven are concept models; `finished/` holds them as working avatars.

| File | What it holds |
|---|---|
| `kit.py` | Shape tools: blended blobs, tubes, coats, trim that follows a surface, hands |
| `cast.py` | The seven characters, their board colours and eight mouth shapes |
| `render.py` | `render.py lineup`, `faces`, `russians` (three candidates), `neighbours` (Italy and Turkey), `builds` (three proportions), or `render.py turkey 0.5 24 aa` (scale, samples, mouth) |
| `export.py` | Vertex-coloured triangles as JSON, for placing them in the villa page (three.js axes) |

Needs `pip install bpy scikit-image`; pictures go to `/tmp/avatars`.

**Size now:** 10,500 to 15,100 triangles each. VRChat's Quest ranks (page dated 2026-10-21, read 2026-12-27): Good is at
most 10,000 triangles and one material, Medium at most 15,000 and two. Aim for 10,000. Sleeves, hands, feathers and pearls are the places to save.

## Working avatars (`rig.py`)

`python rig.py germany <folder>` builds one mesh, one material, 41 humanoid bones (two joints per finger), VRChat's 15 mouth
shapes (`vrc.v_*`), `Blink` and `Smile`, in the in-between proportions, and stops if it goes over 10,000 triangles.
Germany: 9,956 triangles. Results in `finished/germany/`: the `.fbx` (picture inside, for Unity) and the `.glb` (colours on the points, for the browser).
The `.fbx` was read back into Blender without loss. **Never opened in Unity, VRChat or a headset.** In Unity: rig type Humanoid, a VRChat
mobile toon shader, lip sync "Viseme Blend Shape", eyelids "Blink".

`page/index.html` with `tryout.js` is the try-out page: he says typed lines, follows a voice recording, blinks, looks and poses.
It also needs `germany.json` (`[{"glb": "<base64 of the .glb>"}]`) and `germany.mp4`, the clip shown where live 3D will not start.
`tryout.js` works on any avatar from `rig.py`, so the browser game can use it (`hear()` turns live sound into mouth shapes).

All seven are built this way (9,400 to 10,000 triangles each), in `finished/`. `tryout.js` holds standing, leaning and seated poses. Only Germany's mouth shapes were checked one by one.

**Walking:** in `tryout.js`, for the browser game and the video. Move `A.root`, call `A.step(dt, t)`; feet on the floor stay put (checked at 1.0 and
1.2 m/s: about 2 mm of slide per step). The hips follow one even wave; tying their height to the legs' reach made him jerk (Sean noticed, 2026-12-27). `A.follow()` drives a remote player, `GAITS` holds how each man walks. VRChat brings its own walk for
humanoid avatars, so none of this goes there.

**Trunks:** `python rig.py england_swim <folder>`, and the same for the others. Same head and hat, bare chest, striped trunks in the board colour,
and a towel in that colour (`towel()`); 9,330 to 9,950 triangles, so swapping bodies adds nothing to what a headset draws. The towel's triangles come last in the file and their number is
stored with the model (`towel`), so the browser takes it off in the water by drawing fewer of them. Built by `swimmer()` in `cast.py`. Striped one-pieces were tried first; Sean
wanted bare chests, at most tank tops (2026-12-27). The models are in `web/.../villa/people/`.

**Sean, 2026-12-27:** England, France, Germany and Austria-Hungary look great. Italy and Turkey needed different faces (redone).
Russia must be a man (`RUSSIANS` in `cast.py`). He picked the tsar and the in-between proportions (`BUILDS` in `render.py`) the same day.

## The eight for the Italy board (`cast_1454.py`)

Working avatars are in `finished/<name>_1454/`, made with `python rig.py <name>_1454 <folder>`: 9,500 to 10,000 triangles,
one material, 41 bones, 15 mouth shapes plus smile and blink. `turks` is the rules' `turkey`. Walks are in `GAITS` in
`tryout.js`. Never opened in Unity, VRChat or a headset. `<name>_1454_swim`: bare-chested, trunks, a towel in his colour.

- Colour: each man is mainly the colour of his pieces (`BOARD`). The same eight are in `web/.../villa/flatmap.js`, `villa.js`,
  `people/emblems.js` and `mockups/worlds/italy.js`: change them everywhere or nowhere. Sean sees red and green poorly, so
  they were picked by measuring every pair as red-blind and green-blind people see them (Machado 2009, CIEDE2000): light
  against dark first, hue second. That was not enough for him (Naples and France, Florence and the then brown unowned land), so on
  28 December they were pulled further apart, unowned land became gray, and every ship, army and map piece got a figure besides
  its colour: cross, checks, band, bars, diamond, saltire, crescent, and the Pope plain (`FIGURES` in `emblems.js`, `Core.FLAGS`
  in `mockups/worlds/board.js`; a power gets one with `flag: [figure, colour]`). Each power also has a sign on the name tag.
- Eyes, standing: 1.40 m (Pope) to 1.73 m (Florence); the table top is at 0.85 m. A Pope at 0.86 m could not see the map.
- Working versions carry their props on the belt or back, so both hands are free. Venice has no oar.

Pictures: `python render.py 1454|1454_flat|1454_heads|1454_faces [scale] [samples] [names,comma,separated]`: all of them,
black outlines, faces without hats, faces with hats.

Sean, 28 December: distinct characters first, history second; players are a power, not a person. So these are types, and
some lean on real men: Milan on Francesco Sforza, Florence on Cosimo de' Medici, the Papacy on Julius II (pope 1503-13, the
"Warrior Pope"), Austria on Emperor Frederick III (the "Arch-Sleepyhead"), Naples on Alfonso V, the Turks on Mehmed II.
Venice's masked merchant and France's vain king are invented. The strictly 1454 round is in git, commit "Rough characters
for the 1454 Italy board".

## Mix-and-match men for the extra maps

Sean, 28 December 2026: the extra maps don't need casts of their own, "random avatars that can change the color you're playing as".
Six bodies (toga, suit, robe, general, poncho, overalls), ten heads (laurel, boss, prophet, captain, cowboy, builder, fool, legionary, magnate, flyer)
and one pair of trunks with a towel; any head fits any body, so 60 men. They live in `cast_mix.py`.

- `python mix_rig.py <folder> [body_toga head_fool ...]` builds the halves, at most 5,000 triangles each, so no man goes over 10,000. Results: `finished/mix/` and `villa/people/mix/` (5.3 MB together; a player's browser loads only the halves in his room).
- A half has no colours of its own. Each point holds an ink number and how much light it gets; `mix.js` works out the ink from the player's colour (and the head's skin) and makes one mesh of the two halves, one draw call per man.
- In the villa the players choose costume, head and skin tone themselves at the front door (`villa/chooser.js`), as `suit-boss-tan`; the tones are `TONES` in `mix.js`. Never tie a man to a power, and never give anybody a skin tone they did not pick (Sean, 28 December). Who has not chosen is made of marble; `manOf(n)` is only for old browsers.
- `NAME=x python render.py mix 0.55 24 toga-laurel-d23b2e,...` draws rough pictures without building the halves.
- Checked: all heads, all bodies, walking, talking, trunks, and seventeen round the table in the browser on a computer. Not checked on a headset. No Unity version yet.
