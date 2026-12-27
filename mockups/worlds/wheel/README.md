# The Iron Wheel in the browser

A page to walk around in (`index.html`, `wheel.js`) and a camera that films shots of it (`film.js`). The light is baked, the Earth and the far side of the wheel are one painted picture,
and only the fires, the gun flashes and the people move. Main areas are meant to be close to final; bathhouse, shell, vault and bathing ball are rough on purpose.

Setup of the sources: `../hotel-source/README.md`. Then, in `../hotel-source` (Blender's Python module, numba, oidn, tbb):

1. `LOOK=dusk W=6000 python earthview.py`, then `CROP=1 W=12000 LOOK=dusk python earthview.py`: the Earth (LOOK=day also works). Needs about 10 GB of memory; run nothing beside it.
2. `python wheelbuild.py env`, `SPP=16 python wheelbuild.py ring`: what polished things mirror, and the far side of the wheel.
3. `python wheelbuild.py bake 4096 24`: model and light, seven zones, about 20 minutes on four cores. A last argument such as `R` bakes only that zone and does not write the model; `HPGDKRM count` writes only the model. If the model of a zone changes, bake that zone again.
4. `LD_LIBRARY_PATH=/usr/local/lib python wheelpack.py <packed>` (one zone at a time if memory is short: a last argument such as `H`, `f` or `e`).
5. `sh site.sh <packed> <avatars/all-seven> <three.js of the villa> <site>`: the finished page.

`node film.js <packed> <avatars/all-seven> <out> war|council|table|lookout 1920 1080` films a shot in about 90 seconds; add `0,.5,1` for stills.

Not done: slimming (about 192,000 triangles without the characters, who add about 70,000; the advice is 250,000 in all), a headset test, locks and other interaction in the rooms.
