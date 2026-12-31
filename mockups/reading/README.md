# The reading of the orders

A page to try how the end of a turn feels: 34 orders of one invented turn are read one by one and drawn on the Iron Wheel's great war table, then all of them resolve at once with the battles on the Earth below (`../battles`). Nothing here is in the game.

Sean picked the voice of God and the pace "By importance", with "Slowest" as an option (2026-12-31). Only the silences differ (`PACE` in read.js). The Registrar is off the page, his code still works.

`weigh.js` decides what an order means to somebody, from orders alone: this turn as far as it has been read, and up to three turns before (`past.json` for the sample turn). The game's own engine has the same rule (`OrderWeight.cs`); both are checked with `tests/reading/weigh_cases.json` (`node weigh.test.mjs`).

The two versions first shown: **the voice of God** (nobody there, a beam from above falls on the piece that is named) and **the Registrar** (a very old man who always stands by the table, points, and speaks with moving lips). A third thing to try is the fog of war: orders the player cannot see are neither said, shown nor hinted at.

- `turn.py` writes `turn.json`: the turn, checked with the adjudicator of the python package `diplomacy`.
- `registrar.py` draws the Registrar with the kit of the seven players (`../avatars`): `python registrar.py picture a.png`, `python registrar.py rig <folder>`; the .glb goes base64 into `cast_registrar.json`.
- `voices.py god|registrar 1` has Qwen3-TTS 1.7B VoiceDesign (Apache 2.0, runs on a computer without a graphics card) read the whole turn in one go, so that the voice stays the same man. `cut.py` cuts that into single lines, adds the hall, and reports every word it could not recognise. `check.py` listens to single lines again.
- `lines.py` speaks every line on its own in that same voice (Qwen3-TTS 1.7B Base, Apache 2.0, given a stretch of the first reading, `ref.json`), several takes each; `mix.py` keeps only takes in which a speech recogniser hears exactly the right words and that begin and end in silence, and makes `god.mp3`. Cutting one long reading had put "Brest" at the end of the line before. The Registrar's recording still comes from `cut.py`.
- `read.js` is the page. One list of moments against one clock drives voice, words and table, so they cannot come apart; without sound everything still plays, with the words on screen.
- `gather.mjs <empty folder>` puts the page together.

What the real game would need:
- Recorded parts instead of whole lines: 75 names of places, 7 countries and a handful of verbs per voice, put together for any order.
- The timetable for each listener, also in fog, is built (`Reading.cs`, `web/Parley.Web/Aloud.cs`); the villa does not show or speak it yet.
- In VR the page's captions become a small line at the player's own map. Never tried on a headset.
