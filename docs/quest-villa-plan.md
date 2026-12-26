# Plan: a refined villa that can run on a Quest

*2026-12-25. A proposal by Claude. The owner has not yet picked which world to refine
first; no rebuild starts until he does.*

## What the research found

A separate thread opened these pages on 2026-12-25; this is its summary, not a fresh check.

- **Older Quest homes:** real 3D up close, with a "2D 360° far-off background" behind it
  ([UploadVR, May 2023](https://uploadvr.com/quest-custom-home-skybox)). Meta asks for
  one 6144×3072 picture for custom backgrounds
  ([help page](https://www.meta.com/help/quest/609134957706371/)).
- **Newest home (Horizon OS v81, 2025):** one core room with four choices of scenery, and
  room lighting that changes to match
  ([UploadVR, Aug 2025](https://www.uploadvr.com/meta-quest-v81-ptc-home-overhaul/)).
  **No public source was found for how that scenery is drawn.** That it is still a flat
  picture is a guess.
- **VRChat on Quest**
  ([optimisation page](https://creators.vrchat.com/platforms/android/quest-content-optimization)):
  baked lighting with light probes, a skybox, textures up to 1024×1024, a world under
  100 MB, about 250,000 triangles in total with room left for avatars, no post-processing,
  avoid transparency (cutouts count), occlusion culling.
- **PC and Quest** ([cross-platform page](https://creators.vrchat.com/platforms/android/cross-platform-setup)):
  one Unity project and one world ID, built once for each. The Quest build may be simpler.

## Where the mockup stands

The villa mockup holds about 1.55 million triangles in 316 meshes, roughly six times the
whole budget. Three meshes make up about 900,000 of them, so the count is fixable. The live
shadows, bloom, moving haze and see-through water and glass all have to go.

## The approach: three layers

| Layer | What is in it | How it is made |
|---|---|---|
| **Near** (what you can walk to) | Terrace, table, three rooms, nearest rocks and trees | Real 3D, with light and shadow baked into textures |
| **Middle** (just out of reach) | The spur's cliff edge, the nearest fall | Simple real 3D, so it shifts correctly as you move your head |
| **Far** | Fjord, peaks, sky, distant falls | A picture on a dome, rendered once at full quality from the terrace |

The far picture can be much richer than the mockup, because it is only rendered once.
Spread it over several 1024 tiles, sharpest in the direction the terrace faces.

**First budget** (my split, to be tested): terrace and table 70,000 triangles; map 40,000;
pieces 25,000; three rooms 20,000 each; middle layer 15,000; dome 2,000. About 210,000,
which leaves some slack. **Measured 2026-12-26:** house 40,100; map 14,000; pieces and town
markers 6,100; planning shack 8,900; everything loaded 73,000. That leaves about 177,000 of the
advised 250,000 for the rest of the villa. Players are VRChat avatars and have their own limits.

**One time of day first.** Each extra one needs its own baked light and far picture.
I would take late sun, with night as a later addition.

## Replacing what is see-through

| In the mockup | On the Quest |
|---|---|
| Waterfall you look through (grotto) | Solid strands of falling water with real gaps between them. The strands slide together when the room is locked |
| Glass around the sky jacuzzi | No glass: a brass rail, and solid ribs that rise when it is locked, spaced so everyone can still see who is there |
| Jacuzzi and fjord water | Solid, with a painted reflection and gently moving ripples |
| Shack window | An open window with bars, no pane |
| Steam, smoke, glows | Very few, small, or painted in |

The same rule applies to the other worlds: the **station's glass floor** becomes open
framework with the Earth beyond it, and the palazzo's live water reflections become painted.

The owner's room rules do not change. "Cannot hear unless inside" is done with voice
settings, not with walls, so gaps do not leak sound.

## Making it look refined

Most of the gain comes from work done ahead of time: soft baked light and bounce, worn
edges and surface detail baked from high-detail models, hand-placed plants and props, and
better pieces and table carving. Bloom is not available on the Quest, so glow around lamps
is painted.

## Art direction (chosen 2026-12-25)

**A calm timber, plaster and stone mountain house.** Studied from pictures of Meta's v81 Immersive
Home and Lakeside Peak, but our own design. Large plain shapes with fat rounded edges; few
materials; blue fabric and one coral accent; one low sun with leaf shadows; hidden warm strip
light; a hazy blue distance. The board follows the same rule: spaces first, terrain barely there.

What does the work: all light and shadow is baked in Blender into one 2048 texture; the fjord
is one 6144-wide render on a dome; leaves are real shapes, not see-through cutouts; pieces
get soft painted contact shadows; the board's tile edges are painted light, not geometry.

## Steps

1. **One corner, finished. (Built 2026-12-25; the owner called it "an improvement". Slimmed 2026-12-26, with one talking room, the planning shack, added: about 73,000 triangles loaded in all.)** The war table, a slice of terrace and the far picture, at
   full intended quality and within budget. The owner judges the look before more is made.
2. **Try it on his Quest**, through Unity and a private VRChat upload. Pass: it holds the
   headset's refresh rate with several people present. This depends on the Unity setup on
   his Mac, which is still to do. A Quest browser version may be a quicker first look;
   that is untested.
3. **The rest of the terrace and the other two rooms. (Built 2026-12-26 with a garden terrace: about 140,000 triangles
   loaded in all, so about 110,000 of the advised 250,000 are left before avatars.)** The painted view is now a
   high green valley, not a fjord.
4. **PC extras:** real glass, bloom, moving shadows.

## Not known yet

- The baking works in the cloud (Blender as a Python module, about 35 minutes). The 2048 light
  texture and the fjord picture still have to be cut into 1024 pieces for VRChat on Quest.
- Which Quest model the owner has. The budget above suits a cautious target.
- How map names stay readable at 1024 per texture: tiles, or lettering as its own meshes.
