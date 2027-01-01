// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
using Parley.Engine;
using Parley.Tools;
using Parley.Web;
using Xunit;

namespace Parley.Tests;

/// <summary>Putting a broken game right without leaving it: going back, correcting by hand, taking it back (Manners.cs).</summary>
public class RepairTests
{
    private readonly Manners M; private readonly WebGame W; private readonly GameFlow F; private readonly Game G; private float now = 100;

    public RepairTests() : this(RingMapGenerator.Generate(4)) { }
    private RepairTests(string pmap)
    {
        W = new WebGame { Id = "x", G = Game.FromPmap(pmap) }; G = W.G; F = G.Flow; M = W.Manners;
        for (int p = 0; p < G.Map.powerCount; p++) if (G.Rules.Playable(p)) { G.History.seatName[p] = "P" + p; W.Players["t" + p] = new Player { Name = "P" + p }; }
        F.waitForAbsent = false; F.readyMode = GameFlow.READY_NEVER; F.StartGame(now); Here();
        while (F.stage != GameFlow.STAGE_ORDERS) { F.ForceNext(now); F.Tick(now); }
        Tick();
    }
    private void Here(params int[] away) { for (int p = 0; p < G.Map.powerCount; p++) F.seatPresent[p] = G.History.seatName[p] != "" && !away.Contains(p); }
    private void Tick(float s = 0) { now += s; M.Tick(W, now); }
    private void Turn() { int n = G.History.count; for (int i = 0; i < 40 && G.History.count == n; i++) { now += 30; F.ForceNext(now); F.Tick(now); Here(); Tick(); } Assert.True(G.History.count > n); }
    private void Yes(params int[] who) { foreach (int p in who) Assert.Equal("", M.Answer(W, p, true, now)); }
    private BoardSpec Now(Func<EditUnit, EditUnit> change = null, int[] money = null)
    {
        var s = G.State;
        return new BoardSpec(s.year, s.season, s.phase, Enumerable.Range(0, s.unitCount).Select(u => new EditUnit(s.unitType[u], s.unitPower[u], s.unitLoc[u])).Select(change ?? (u => u)).Where(u => u != null).ToArray(), s.owner.Take(G.Map.provCount).ToArray(), money);
    }

    [Fact]
    public void GoingBackNeedsEverybodyAndCanBeTakenBack()
    {
        string start = G.History.body[0]; Turn(); Turn(); string late = G.History.body[2]; int turns = G.History.count;
        Assert.NotEqual("", M.AskRepair(W, "back", 0, now, 99));
        Assert.Equal("", M.AskRepair(W, "back", 0, now, 0));
        Yes(1, 2); Assert.Equal(turns, G.History.count);
        Yes(3); Assert.Equal(1, G.History.count); Assert.Equal(start, G.Codec.EncodeBody(G.State)); Assert.Equal(GameFlow.STAGE_READY, F.stage); Assert.False(F.readyAfterLoad);
        Assert.Equal("P2", G.History.seatName[2]);
        Here(); Tick(); Assert.Equal("", M.AskRepair(W, "undo", 2, now)); Yes(0, 1, 3);
        Assert.Equal(turns, G.History.count); Assert.Equal(late, G.Codec.EncodeBody(G.State)); Assert.Equal(GameFlow.STAGE_READY, F.stage);
    }

    [Fact]
    public void OneNoLeavesTheGameAlone()
    {
        Turn(); int n = G.History.count;
        M.AskRepair(W, "back", 0, now, 0); Yes(1); Assert.Equal("", M.Answer(W, 2, false, now));
        Assert.Null(M.Asked); Assert.Equal(n, G.History.count); Assert.DoesNotContain("P2", M.News);
    }

    [Fact]
    public void WhoIsAwayDoesNotBlockItButHalfTheTableCannotDoItAlone()
    {
        Turn(); M.AskRepair(W, "back", 0, now, 0); Yes(1, 2); Here(3); Tick(); Assert.Equal(1, G.History.count);
        Here(2, 3); Assert.NotEqual("", M.AskRepair(W, "undo", 0, now));
    }

    [Fact]
    public void ThePickedPlayerCorrectsTheBoardAndTheEarlierTurnsStay()
    {
        Turn(); Turn(); int turns = G.History.count; string first = G.History.body[0];
        var board = Now(u => u.L == G.State.unitLoc[0] ? null : u);
        Assert.Contains("picked", M.AskRepair(W, "board", 1, now, board: board));
        Assert.Equal("", M.AskRepair(W, "fix", 0, now, who: 1)); Yes(1, 2, 3); Assert.Equal(1, M.Fixer);
        Tick(); Assert.Equal(GameFlow.STAGE_PAUSED, F.stage);
        Tick(5); Assert.Equal(GameFlow.STAGE_PAUSED, F.stage); // it does not start again by itself
        Assert.Contains("nothing is different", M.AskRepair(W, "board", 1, now, board: Now()));
        Assert.Equal("", M.AskRepair(W, "board", 1, now, board: board)); Assert.Contains("removed", M.Asked.Changes);
        M.Answer(W, 3, false, now); Assert.Equal(1, M.Fixer); // still his to change
        int units = G.State.unitCount; M.AskRepair(W, "board", 1, now, board: board); Yes(0, 2, 3);
        Assert.Equal(units - 1, G.State.unitCount); Assert.Equal(turns, G.History.count); Assert.Equal(first, G.History.body[0]);
        Assert.Equal(-1, M.Fixer); Assert.Equal(GameFlow.STAGE_READY, F.stage); Assert.Contains("removed", W.Setup);
        // the archive of a corrected game can still be saved and loaded
        string saved = F.Archive(); var again = Game.FromPmap(RingMapGenerator.Generate(4)); Assert.True(again.Flow.LoadArchive(saved, 0), again.Flow.error);
        Here(); M.AskRepair(W, "undo", 0, now); Yes(1, 2, 3); Assert.Equal(units, G.State.unitCount);
    }

    [Fact]
    public void AnEarlierDateDropsTheTurnsAfterIt()
    {
        Turn(); Turn(); Turn(); var s = new BoardState(); s.Init(G.Map); G.Codec.DecodeBody(G.History.body[1], s);
        M.AskRepair(W, "fix", 0, now, who: 0); Yes(1, 2, 3);
        Assert.Equal("", M.AskRepair(W, "board", 0, now, board: Now(u => u.L == G.State.unitLoc[0] ? null : u) with { Year = s.year, Season = s.season, Phase = BoardState.PHASE_MOVE })); Yes(1, 2, 3);
        Assert.Equal(s.PhaseLabel(), G.State.PhaseLabel()); Assert.Equal(2, G.History.count);
    }

    [Fact]
    public void NobodyWaitsForEverForTheCorrection()
    {
        M.AskRepair(W, "fix", 0, now, who: 1); Yes(1, 2, 3); Tick();
        Here(1); Tick(); Tick(Manners.DropSeconds + 1); Assert.Equal(-1, M.Fixer); Here();
        M.AskRepair(W, "fix", 0, now, who: 1); Yes(1, 2, 3); Tick(); Assert.Equal(1, M.Fixer);
        foreach (int p in new[] { 0, 2, 3 }) M.SetBack(W, p, true, now); Tick(); Assert.Equal(GameFlow.STAGE_ORDERS, F.stage); Assert.Equal(-1, M.Fixer);
        M.AskRepair(W, "fix", 0, now, who: 1); Yes(1, 2, 3); Tick(); Assert.NotEqual("", M.StopFixing(0, now)); Assert.Equal("", M.StopFixing(1, now));
        Assert.Equal(GameFlow.STAGE_PAUSED, F.stage); for (int p = 0; p < 4; p++) M.SetBack(W, p, true, now); Tick(); Assert.Equal(GameFlow.STAGE_ORDERS, F.stage);
    }

    [Fact]
    public void InTheFogOneCanOnlyGoBack()
    {
        W.Fog = true; Turn();
        Assert.Contains("fog", M.AskRepair(W, "fix", 0, now, who: 0)); M.Fixer = 0; Assert.Contains("fog", M.AskRepair(W, "board", 0, now, board: Now()));
        M.Fixer = -1; Assert.Equal("", M.AskRepair(W, "back", 0, now, 0)); Assert.Null(M.Asked.Board); Yes(1, 2, 3); Assert.Equal(1, G.History.count);
    }

    [Fact]
    public void AGameThatEndedByMistakeGoesOn()
    {
        Turn(); var s = new BoardState(); s.Init(G.Map); s.CopyFrom(G.State); s.phase = BoardState.PHASE_FINISHED; s.winner = 2;
        F.LoadCode(G.Codec.EncodeState(s), now); Here(); Assert.Equal(GameFlow.STAGE_FINISHED, F.stage); Assert.False(G.Rules.IsOut(s, 0));
        Assert.Contains("no such turn", M.AskRepair(W, "back", 0, now, 0));
        Assert.Equal("", M.AskRepair(W, "fix", 0, now, who: 0)); Yes(1, 2, 3); Tick();
        Assert.Equal("", M.AskRepair(W, "board", 0, now, board: Now() with { Phase = BoardState.PHASE_MOVE })); Yes(1, 2, 3);
        Assert.Equal(GameFlow.STAGE_READY, F.stage); Assert.Equal(-1, G.State.winner);
    }

    [Fact]
    public void MachiavelliMoneyAndGarrisons() => new RepairTests(PurseBoard.Valleys).Purse();
    private void Purse()
    {
        var all = Enumerable.Range(0, G.Map.powerCount).Where(p => G.History.seatName[p] != "").ToArray(); int a = all[0]; var rest = all.Skip(1).ToArray();
        Assert.True(BoardEdit.Build(G, Now(), out string same, out string err), err); Assert.True(BoardEdit.Changes(G, same, out string none, out _)); Assert.StartsWith("No change", none);
        M.AskRepair(W, "fix", a, now, who: a); Yes(rest); Tick();
        var money = Enumerable.Range(0, G.Map.powerCount).Select(p => G.Purse.Treasury(G.State, p)).ToArray(); money[a] += 7;
        Assert.Contains("between", M.AskRepair(W, "board", a, now, board: Now(null, money.Select(_ => -1).ToArray())));
        Assert.Equal("", M.AskRepair(W, "board", a, now, board: Now(null, money))); Assert.Contains("ducats", M.Asked.Changes); Yes(rest);
        Assert.Equal(money[a], G.Purse.Treasury(G.State, a)); Assert.Equal(GameFlow.STAGE_READY, F.stage);
    }

    [Fact]
    public void MachiavelliSomebodyPutOutByMistakeComesBack() => new RepairTests(PurseBoard.Valleys).Out();
    private void Out()
    {
        var all = Enumerable.Range(0, G.Map.powerCount).Where(p => G.History.seatName[p] != "").ToArray(); int a = all[0], b = all[1]; var good = Now();
        var s = G.State; s.ext[2 + b * (2 + 3 * PurseRules.MAX_LOANS) + 1] |= 2; Assert.True(G.Rules.IsOut(s, b));
        for (int u = s.unitCount - 1; u >= 0; u--) if (s.unitPower[u] == b) s.RemoveUnit(G.Map, u);
        Assert.Equal("", M.AskRepair(W, "fix", a, now, who: a)); Assert.NotEqual("", M.Answer(W, 99, true, now)); Yes(all.Skip(1).ToArray()); // who is out is asked, too
        Assert.Equal("", M.AskRepair(W, "board", a, now, board: good)); Yes(all.Skip(1).ToArray());
        Assert.False(G.Rules.IsOut(G.State, b));
    }
}
