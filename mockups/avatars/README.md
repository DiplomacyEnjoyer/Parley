# Country avatars (concept)

The seven players of 1901 as soft 1900s caricatures, for Sean to react to. Concept models, not finished avatars.

| File | What it holds |
|---|---|
| `kit.py` | Shape tools: blended blobs, tubes, coats, trim that follows a surface, hands |
| `cast.py` | The seven characters, their board colours and eight mouth shapes |
| `render.py` | `render.py lineup`, `faces`, `russians` (three candidates), `neighbours` (Italy and Turkey), `builds` (three proportions), or `render.py turkey 0.5 24 aa` (scale, samples, mouth) |
| `export.py` | Vertex-coloured triangles as JSON, for placing them in the villa page (three.js axes) |

Needs `pip install bpy scikit-image`; pictures go to `/tmp/avatars`.

**Size now:** 10,500 to 15,100 triangles each. VRChat's Quest ranks (page dated 2026-10-21, read 2026-12-27): Good is at
most 10,000 triangles and one material, Medium at most 15,000 and two. Aim for 10,000. Sleeves, hands, feathers and pearls are the places to save.

**Still to do for real avatars:** one mesh and one material each, a skeleton, finger bones, the mouths as blend shapes
on one head (here every mouth is a separate head), neutral standing pose, moving eyes and brows, Quest test.

**Sean, 2026-12-27:** England, France, Germany and Austria-Hungary look great. Italy and Turkey needed different faces (redone).
Russia must be a man (`RUSSIANS` in `cast.py`; the tsar stands in until he picks). Proportions not decided: `BUILDS` in `render.py`.
