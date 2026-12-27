# The orbital hotel (concept pictures, 2026-12-27)

A new look for the space station, proposed by Claude and not yet approved by the owner: a calm white hotel in orbit,
one long opening onto a real-looking Europe, and deadpan handwritten signs. Rough pictures only, not a playable scene.

- `war3.py` draws the war on the real Europe from who owns what and where the units stand. By day: smoke, burnt
  front lines, ships' wakes. By night: city lights in each power's colour, dark near the front, and fires. No pieces, no names.
  The three sample positions are invented (the middle one matches the board on the table).
- `board3.py` draws the board on the table. `hotel.py` builds and renders the rooms (`SCENE=lounge|night|desk|bath|tub|lift|outside`).
  `wargif.py` makes the moving picture of the war changing.
- Lockable rooms: the bathhouse with the deaf old men, the space jacuzzi (public, like the villa's), the lift that parks between floors.
- Triangles as modelled, before any slimming: lounge 94k, lift 37k, bathhouse 30k, jacuzzi 26k, outside of the ring 23k. The Earth is one
  sphere (32k here, far fewer would do) with one picture for day and one for night. Never run on a headset.

Needs Blender's Python module (`pip install bpy scipy scikit-image pyproj`), the files of `../house-source` copied to `/tmp/bld`, a link
`/tmp/w/site` to `mockups/worlds`, the fonts Jost (`sign.ttf`, `light.ttf`) and Caveat Brush (`hand.ttf`) in `/tmp/bld`, both open-licensed, and in `/tmp/nasa`
these NASA GIBS pictures (`gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi`): `BlueMarble_NextGeneration` (`bm.jpg`, `bmw.jpg`), `VIIRS_Black_Marble` 2016-01-01
(`nl.jpg`, `nlw.jpg`), `MODIS_Terra_CorrectedReflectance_TrueColor` 2023-05-28 (`clouds.jpg`, `clw.jpg`). The first of each pair covers 40W-75E, 20-75N at 4096x1959, the second the whole globe at 4096x2048.
