# The hush and the voice that runs the house: a trial about mood

The owner (2027-01-01) likes the voice of God that reads the orders and wondered how the new airship and the Iron Wheel could lean into it. Nothing here is in the game, and no ship was changed.

- `hush.js`: while the orders are read, the ship and the land go dark and light falls on the real place outside that the voice has just named. The war table keeps its light. It changes shaders that are drawn anyway; the only new thing drawn is one soft square for the shaft of light (airship). `H.k` is how dark, `H.at('gal', 1)` is where the light falls. In the fog of war it must only ever be given places the player is told of.
- `scene.js`, `index.html`, `shots.js`: the scene and what happens when. `sh gather.sh /tmp/mood` links everything into one folder (the battles come from branch `claude/project-thread-uuqn2e`).
- `node film.js /tmp/mood <out> airship 1600 900 1 0/3` (and 1/3, 2/3) draws the film; `still.js` draws single pictures, also of the Iron Wheel.
- `lines.json`, `say.py`: new lines in the same voice, copied from its recordings in the game (Qwen3-TTS 1.7B Base, Apache 2.0). `sound.py` makes the sound of the film, `house.py` plays the new lines one after another.
- `veil.py`: pictures of the absent guest, on top of `plan_lux.py`.

Music in the film: Chopin, Waltz in A minor, op. posth., from the game's own library (Musopen, CC0 by its page). The glasses are made by a script. For the film two of three fires are left out, so that the new battles show.
Checked by a speech recogniser and by looking at the pictures; nobody has listened, and nothing was tried on a headset.

## Round 2 and what came of it (2027-01-02)

`empire.py` and `wheel_empire.js` draw the five things of the second round (pictures only). The owner took the opera glasses; the war-game chest, the instrument from Peking and the medals are out.
He is undecided about the captured flags and has not seen them in the ship.

`../worlds/liner_empire.js` is the light version for the airship, to be loaded before `liner.js` and called at the end of `Core.liner`:

    Core.linerGlasses(K, { x, y, seats });                          // on. seats: z of each plate's middle; x = 24 cm towards the window from the table's edge to the room (-4.32 today)
    S.trophies = Core.linerFlags(K, S, { edge, y, z: [aft, fore] }); // OFF until S.trophies.on = true; for the owner e.g. behind ?flags=1

Defaults fit the saloon of 2027-01-02, before it grew. All eight glasses: 1 draw call, 3,296 triangles. Flags: 1 draw call, 158 triangles each, 3,476 for all 22 home centers, one picture of 1024 x 320; nothing moves.
A flag hangs for every home center in foreign hands that the player may see (fog of war), keeps its place, and is taken down when the center is won back. `S.trophies.show = [['par', 'france'], ...]` shows a fixed set for trying out.
Checked in the page with still.js, not on a headset.
