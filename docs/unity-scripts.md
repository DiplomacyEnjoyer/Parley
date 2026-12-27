# Unity scene scripts (bare-bones world)

**Status: written, never run in Unity.** There is no Unity or UdonSharp where these were
written. What *was* checked: all four files compile as ordinary C# together with the
engine against hand-made stand-ins for the Unity and VRChat types, so the calls into the
engine (names, argument lists) are right. What was **not** checked: that UdonSharp accepts
them, that the VRChat calls marked `[VRC?]` exist as written, and that anything works on
screen. Expect one round of compile errors; paste them to a chat as `docs/unity-setup.md`
section 3 describes.

Files (`unity/Assets/Parley/Scripts/`):

| File | What it does |
|---|---|
| `ParleyWorld.cs` | The adapter. Starts the engine from a map text file, runs `NetNode.Step` ten times a second, forwards joins/leaves/ownership/received text/PlayerData to it, carries out its writes, ownership requests and saves, and drives the private order panel, the wall code panel and a generated board. |
| `ParleySync.cs` | One synced string (manual sync). Fixed ones: `hub`, `hubrec`, `page0..63`. A pool of 24 slot objects carries "slot:NAME"; a player claims one by taking ownership and writing the id. |
| `ParleyButton.cs` | A panel button: kind plus index, calls back into `ParleyWorld.OnButton`. |
| `Editor/ParleyWorldBuilder.cs` | Menu **Parley > Build world objects**: creates and wires every object (engine components, 90 synced objects, panels, board pool), so nothing is dragged by hand. |

## Not tied to one map

The map is a text file in `ParleyWorld.mapFile` (a `.pmap` renamed to `.pmap.txt` so Unity
imports it as text). Powers, provinces, ruleset, starting units and board layout (the
`xy` and `size` lines) all come from it, so swapping the file swaps the board. The board is
generated: a disc per province from its `xy`, a block per unit, owner colours. No art.

## What the panel does today

- Lobby: tap a power to sit, leave seat, host start, "Resume" offers from saves.
- Order sheet, **lists only, no tapping on the board**: unit -> Hold / Move / Support /
  Convoy -> target; retreat phase; build and disband phase. Orders list on the left.
- **Purse and Dagger** (same panel, chosen by the map's ruleset): unit orders also get
  Convert, Besiege and Lift siege; a "Money and expenses" menu for repaying the bank, giving
  ducats, borrowing for one or two years and up to four expenses (relief, pacify, counter-bribe,
  bribes, autonomous garrison, rebellion, assassination) with amounts that start at the
  engine's minimum bribe; in the adjustment phase, disband and build lists (normal class only,
  no special unit classes yet). Target lists use the engine's own checks (`MinBribe`,
  `RebellionCost`, `BuildOk`, chits); the engine still voids anything not allowed, for example
  a bribe without a unit next to it when that option is on. Written from `PurseRules.cs`;
  not played.
- Watching a running game: take over the seat of a player who is away, or a free one.
- **Vote draw / Undo draw**, shown only to a seated, surviving player while a vote counts. The
  status line shows "draw votes: 3 of 7" to everybody. The game ends drawn when all of them have
  voted; votes lapse when the phase ends.
- Large separate Submit toggle, Ready, host Pause/Resume, End phase, Host here.
- **Load code (host):** an input field on the panel that VRChat's keyboard types into, and a
  Load code button (`HostLoadCode`). Slow with hand tracking, so Resume from saves stays the main way.
- Status line with the clock (and ducats in Purse and Dagger), a hint line with notices and alarms.
- Wall panel with the current game code (`NetNode.WallCode()`) so anyone can photograph it.

## Checked against the VRChat docs (27 Dec, a research pass; summarised pages, not the SDK itself)
- Confirmed: `PlayerData` setters (key, value) for the local player only, getters take a player
  (`TryGetString`), `OnPlayerRestored(VRCPlayerApi)`, `OnPlayerDataUpdated(VRCPlayerApi, PlayerData.Info[])`,
  anyone in the instance can read another player's data, 100 KB per player, wait for
  `OnPlayerRestored` before writing. `UdonBehaviourSyncMode` attribute, `RequestSerialization`,
  `OnOwnershipTransferred(VRCPlayerApi)`, `Networking.SetOwner`, manual sync up to ~280 KB per
  serialization, `out` parameters, `UdonSharpUndo.AddComponent`, `ApplyProxyModifications`,
  UI button events may call `SendCustomEvent`.
- **Still to check in Unity:** namespace of `PlayerData` (I wrote `VRC.SDK3.Persistence`),
  `UdonSharpEditorUtility.GetBackingUdonBehaviour`, `VRC.SDK3.Components.VRCUiShape`,
  `Networking.GetOwner` and `GetServerTimeInMilliseconds`, string methods (`StartsWith`,
  `Substring`, `Split`, `Replace`), `Text`, `Renderer.material.color`, `Transform.localPosition`.
  Use VRChat SDK > Udon Sharp > Class Exposure Tree; red = not exposed.
- UI canvases must stay on the Default layer (the UI layer only works with the VRChat menu open).

## Known gaps

- The announcement is text only (the status line); no voice, piece movement or battle puffs.
- The panel is fixed in the world, not on a wrist (design note 4, items 1 and 3).
- Purse and Dagger: special unit classes (militia, elite, professional) cannot be built from the
  panel; the amount lists are suggestions, not all legal values.
- The pool sizes are 128 provinces, 96 units, 24 players. Bigger maps need bigger pools.
- `Networking.GetOwner` is polled every second per object; if that is slow on a Quest, poll
  only the objects that matter (hub, hubrec) and use ownership events for the rest.
- The editor builder was never compiled (it needs Unity); the other three files compile as plain C#.

## First things to try in Unity (after `docs/unity-setup.md` tests 0 and 1)

1. Import `Assets/Parley/Scripts` next to the engine files (add `PositionDiff.cs` to the list
   in setup section 3).
2. Menu **Parley > Build world objects**; set **Map File** on the Parley object.
3. ClientSim Play: you should see the lobby list, be able to sit and, as host, start.
4. Then a private upload and a join from the Quest.
