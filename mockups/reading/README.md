# The reading of the orders

A page to try how the end of a turn feels: 34 orders of one invented turn are read one by one and drawn on the Iron Wheel's great war table, then all of them resolve at once with the battles on the Earth below (`../battles`). Nothing here is in the game.

Sean picked the voice of God (2026-12-31); the page now compares four speeds of it (`PACE` in read.js: only the silences differ, `target` finds whom an order is aimed at). The Registrar is off the page, his code still works.

The two versions first shown: **the voice of God** (nobody there, a beam from above falls on the piece that is named) and **the Registrar** (a very old man who always stands by the table, points, and speaks with moving lips). A third thing to try is the fog of war: orders the player cannot see are neither said, shown nor hinted at.

- `turn.py` writes `turn.json`: the turn, checked with the adjudicator of the python package `diplomacy`.
- `registrar.py` draws the Registrar with the kit of the seven players (`../avatars`): `python registrar.py picture a.png`, `python registrar.py rig <folder>`; the .glb goes base64 into `cast_registrar.json`.
- `voices.py god|registrar 1` has Qwen3-TTS 1.7B VoiceDesign (Apache 2.0, runs on a computer without a graphics card) read the whole turn in one go, so that the voice stays the same man. `cut.py` cuts that into single lines, adds the hall, and reports every word it could not recognise. `check.py` listens to single lines again.
- `read.js` is the page. One list of moments against one clock drives voice, words and table, so they cannot come apart; without sound everything still plays, with the words on screen.
- `gather.mjs <empty folder>` puts the page together.

What the real game would need:
- Recorded parts instead of whole lines: 75 names of places, 7 countries and a handful of verbs per voice, put together for any order.
- In fog of war everybody at the table hears something else for a different length of time. All should wait for the longest reading, or the length of the silence tells what was hidden. Not solved here.
- In VR the page's captions become a small line at the player's own map. Never tried on a headset.
