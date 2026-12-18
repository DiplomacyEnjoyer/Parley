// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Engine;
using Parley.Tools;
using Parley.Web;
using Xunit;

namespace Parley.Tests;

/// <summary>The web client's board editor: server-side checks and loading into a running game.</summary>
public class BoardEditTests
{
    private static Game Ring() => Game.FromPmap(RingMapGenerator.Generate(3));
    private static int Land(Game g) { for (int p = 0; p < g.Map.landCount; p++) if (g.Map.provType[p] != MapData.SEA) return g.Map.provHome[p] >= 0 ? p : p; return 0; }

    private static BoardSpec Spec(Game g, params EditUnit[] units) => new(g.State.year, g.State.season, BoardState.PHASE_MOVE, units, new int[g.Map.provCount].Select(_ => -1).ToArray());

    [Fact]
    public void RejectsTwoUnitsInOneProvince()
    {
        var g = Ring();
        int l = g.Map.locProv.ToList().IndexOf(Land(g));
        Assert.False(BoardEdit.Build(g, Spec(g, new EditUnit(MapData.ARMY, 0, l), new EditUnit(MapData.ARMY, 1, l)), out _, out string err));
        Assert.Contains("two units", err);
    }

    [Fact]
    public void RejectsBadPlacesAndOwners()
    {
        var g = Ring();
        Assert.False(BoardEdit.Build(g, Spec(g, new EditUnit(MapData.ARMY, 0, 9999)), out _, out _));
        Assert.False(BoardEdit.Build(g, Spec(g, new EditUnit(MapData.ARMY, 9, 0)), out _, out _));
        Assert.False(BoardEdit.Build(g, Spec(g, new EditUnit(7, 0, 0)), out _, out _));
        var bad = Spec(g) with { Season = 99 };
        Assert.False(BoardEdit.Build(g, bad, out _, out _));
        var owners = Spec(g) with { Owners = Enumerable.Repeat(99, g.Map.provCount).ToArray() };
        Assert.False(BoardEdit.Build(g, owners, out _, out _));
        Assert.False(BoardEdit.Build(g, Spec(g) with { Phase = BoardState.PHASE_RETREAT }, out _, out _));
    }

    [Fact]
    public void RejectsFleetInland()
    {
        var g = Ring();
        for (int l = 0; l < g.Map.locCount; l++)
            if (!g.Map.CanStand(MapData.FLEET, l) && g.Map.CanStand(MapData.ARMY, l))
            {
                Assert.False(BoardEdit.Build(g, Spec(g, new EditUnit(MapData.FLEET, 0, l)), out _, out string err));
                Assert.Contains("fleet cannot be in", err);
                return;
            }
    }

    [Fact]
    public void LoadsAgreedBoardAndWaitsForReady()
    {
        var g = Ring(); var f = g.Flow;
        f.StartGame(0);
        var s = g.State;
        // same position, moved on one year, one extra centre owned by power 1
        int sc = -1; for (int p = 0; p < g.Map.provCount; p++) if (g.Map.provSc[p] && s.owner[p] != 1) { sc = p; break; }
        var owners = Enumerable.Range(0, g.Map.provCount).Select(p => s.owner[p]).ToArray(); owners[sc] = 1;
        var units = Enumerable.Range(0, s.unitCount).Select(u => new EditUnit(s.unitType[u], s.unitPower[u], s.unitLoc[u])).ToArray();
        var spec = new BoardSpec(s.year + 1, s.season, BoardState.PHASE_MOVE, units, owners);
        Assert.True(BoardEdit.Build(g, spec, out string code, out string err), err);
        Assert.True(BoardEdit.Load(g, code, 5, out string summary, out err), err);
        Assert.Equal(GameFlow.STAGE_READY, f.stage);
        Assert.False(f.readyAfterLoad);
        Assert.Equal(code, f.CurrentCode());
        Assert.Contains("Date:", summary);
        Assert.Contains(g.Map.provName[sc], summary);
        Assert.Equal(1, s.owner[sc]);
    }

    [Fact]
    public void BadCodeLeavesGameUntouched()
    {
        var g = Ring(); var f = g.Flow; f.StartGame(0);
        string before = f.CurrentCode(); int stage = f.stage;
        Assert.False(BoardEdit.Load(g, "P1.nonsense", 1, out _, out string err));
        Assert.NotEqual("", err);
        Assert.Equal(before, f.CurrentCode()); Assert.Equal(stage, f.stage); Assert.False(f.readyAfterLoad);
    }
}
