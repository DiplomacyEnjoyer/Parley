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
- Order sheet, **lists only, no tapping on the board**: unit → Hold / Move / Support /
  Convoy → target; retreat phase; build and disband phase. Orders list on the left.
- Large separate Submit toggle, Ready, host Pause/Resume, End phase, Host here.
- Status line with the clock, a hint line that shows notices and alarms.
- Wall panel with the current game code (`NetNode.WallCode()`) so anyone can photograph it.

## Known gaps

- **Purse and Dagger orders** (money, loans, bribes, conversions, besieging) have no
  panel yet. The Renaissance map loads and the engine runs it, but players cannot yet
  compose its orders in VR. Standard-rules maps (any `.pmap` using the standard ruleset)
  are fully covered.
- Pasting a game code (`HostLoadCode`) has no button; typing is slow in VR. Resume
  from saves works. The setup summary after a load is shown in the hint line.
- The announcement is text only (the status line); no voice, piece movement or battle puffs.
- The panel is fixed in the world, not on a wrist (design note 4, items 1 and 3).
- The pool sizes are 128 provinces, 96 units, 24 players. Bigger maps need bigger pools.
- Persistence calls (`PlayerData.SetString`, `TryGetString`, `OnPlayerRestored`,
  `OnPlayerDataUpdated`) are from memory of the Persistence SDK; check them first.
- `Networking.GetOwner` is polled every second per object; if that is slow on a Quest, poll
  only the objects that matter (hub, hubrec) and use ownership events for the rest.

## First things to try in Unity (after `docs/unity-setup.md` tests 0 and 1)

1. Import `Assets/Parley/Scripts` next to the engine files (add `PositionDiff.cs` to the list
   in setup section 3).
2. Menu **Parley > Build world objects**; set **Map File** on the Parley object.
3. ClientSim Play: you should see the lobby list, be able to sit and, as host, start.
4. Then a private upload and a join from the Quest.
